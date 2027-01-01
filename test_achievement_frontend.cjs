const assert = require("node:assert/strict");
const { readFileSync } = require("node:fs");
const path = require("node:path");
const test = require("node:test");
const vm = require("node:vm");

class Element {
  constructor() {
    this.children = [];
    this.className = "";
    this.hidden = false;
    this.style = { transform: "", setProperty() {} };
    this.classList = {
      add: (...names) => { this.className = [...new Set([...this.className.split(" ").filter(Boolean), ...names])].join(" "); },
      remove: (...names) => { this.className = this.className.split(" ").filter(name => !names.includes(name)).join(" "); },
    };
  }
  set textContent(value) { this._text = value; this.children = []; }
  get textContent() { return (this._text || "") + this.children.map(child => child.textContent).join(""); }
  setAttribute(name, value) { this[name] = value; }
  append(...children) { for (const child of children) { child.parent = this; this.children.push(child); } }
  replaceChildren(...children) { this.children = []; this.append(...children); }
  querySelector(selector) {
    const classes = selector.split(".").filter(Boolean);
    return this.children.find(child => classes.every(name => child.className.split(" ").includes(name)));
  }
  replaceWith(replacement) {
    const index = this.parent.children.indexOf(this);
    this.parent.children[index] = replacement;
    replacement.parent = this.parent;
  }
  matches() { return false; }
  get offsetWidth() { return 340; }
  get offsetHeight() { return 108; }
}

function harness() {
  const ids = new Map();
  const get = id => {
    if (!ids.has(id)) ids.set(id, new Element());
    return ids.get(id);
  };
  let now = 0;
  let intervalId = 0;
  const intervals = new Map();
  const context = vm.createContext({
    document: { getElementById: get, createElement: () => new Element() },
    performance: { now: () => now },
    setInterval: fn => { intervals.set(++intervalId, fn); return intervalId; },
    clearInterval: id => intervals.delete(id),
    window: { innerHeight: 667, matchMedia: () => ({ matches: false }) },
    getComputedStyle: () => ({ bottom: "16px" }),
    fetch: async () => { throw new Error("Unexpected request"); },
    console,
  });
  const source = readFileSync(path.join(__dirname, "static/app.js"), "utf8").replace(/\ninit\(\);\s*$/, "\n");
  vm.runInContext(source, context);
  vm.runInContext('state.username = "ada"; state.courseId = "comp1048"; state.courseMeta = {code:"COMP1048"}', context);
  return { context, get, intervals, advance(ms) { now += ms; context.tickAchievementToast(); } };
}

function award(code, scope = "global", rarity = "common") {
  return { code, name: code, name_zh: "中文", description: "Description", icon: "🌱",
    rarity, scope, scope_key: scope === "global" ? "global" : "comp1048",
    unlocked_at: "2027-01-01T00:00:00+00:00" };
}

test("collection separates global and course badges, and conceals locked secrets", async () => {
  const h = harness();
  const first = award("first_steps");
  const course = award("course_welcome", "course");
  const secret = award("lucky_discovery", "global", "secret");
  secret.icon = "🎲";
  const requested = [];
  h.context.fetch = async url => {
    requested.push(url);
    return { ok: true, json: async () => url.includes("definitions")
      ? { definitions: [{ ...first, unlocked_at: null }, { ...course, unlocked_at: null },
          { hidden: true, icon: "?" }, { hidden: true, icon: "?" }] }
      : { username: "ada", unlocked: [first, secret] } };
  };
  await h.context.loadAchievementCollection();
  assert.deepEqual(requested, ["/api/achievements/definitions?course=comp1048", "/api/achievements?course=comp1048"]);
  assert.match(h.get("achievements-global").textContent, /🌱.*中文.*first_steps.*Description.*common.*2027/);
  assert.match(h.get("achievements-course").textContent, /course_welcome/);
  assert.match(h.get("achievements-hidden").textContent, /🎲.*lucky_discovery/);
  assert.match(h.get("achievements-hidden").textContent, /\?/);
  const locked = h.get("achievements-hidden").children.find(child => child.className.includes("locked"));
  assert.equal(locked.textContent, "?");
  assert.equal(locked.children.length, 1);
  assert.equal(h.get("achievements-content").hidden, false);
});

test("collection reports API errors without showing stale content", async () => {
  const h = harness();
  h.context.fetch = async () => ({ ok: false, status: 500 });
  await h.context.loadAchievementCollection();
  assert.equal(h.get("achievements-content").hidden, true);
  assert.match(h.get("achievements-status").textContent, /Could not load/);
});

test("toast queue is FIFO, pauses, dismisses, and deduplicates events", () => {
  const h = harness();
  const a = award("first_steps");
  const b = award("course_welcome", "course");
  const c = award("lucky_discovery", "global", "secret");
  h.context.enqueueAchievementToasts([a, b, c], "ada");
  assert.match(h.get("achievement-toast-name").textContent, /first_steps/);
  assert.equal(h.intervals.size, 1);
  h.advance(2000);
  assert.equal(h.get("achievement-toast-progress").style.transform, "scaleX(0.6)");
  h.context.pauseAchievementToast();
  assert.equal(h.intervals.size, 0);
  h.advance(10000);
  assert.match(h.get("achievement-toast-name").textContent, /first_steps/);
  h.context.resumeAchievementToast();
  h.advance(3000);
  assert.match(h.get("achievement-toast-name").textContent, /course_welcome/);
  h.context.finishAchievementToast();
  assert.match(h.get("achievement-toast-name").textContent, /lucky_discovery/);
  h.context.enqueueAchievementToasts([a, b, c], "ada");
  h.advance(5000);
  assert.equal(h.get("achievement-toast").hidden, true);
  assert.equal(h.intervals.size, 0);
});

test("grading keeps its result handling and queues only backend unlocks", async () => {
  const h = harness();
  const unlocked = award("first_steps");
  h.get("editor").value = "answer";
  vm.runInContext(`
    state.activeId = "q1";
    activeQuestion = () => ({id: "q1"});
    persist = () => {};
    updateProgress = () => {};
    renderList = () => {};
    renderJudgeResult = () => {};
    gradeLabel = () => "Run & Grade";
  `, h.context);
  h.context.fetch = async (url, options) => {
    assert.equal(url, "/api/grade");
    assert.deepEqual(JSON.parse(options.body), {
      course: "comp1048", id: "q1", code: "answer", username: "ada",
    });
    return { ok: true, json: async () => ({ passed: true, newly_unlocked: [unlocked] }) };
  };
  await h.context.runAndGrade();
  assert.equal(vm.runInContext('state.status.q1', h.context), "pass");
  assert.equal(vm.runInContext('state.results.q1.passed', h.context), true);
  assert.match(h.get("achievement-toast-name").textContent, /first_steps/);
  assert.equal(h.get("run-btn").disabled, false);
  assert.equal(h.get("run-btn").textContent, "Run & Grade");
});

test("mobile toast moves above the grading button only when they overlap", () => {
  const h = harness();
  h.context.window.matchMedia = () => ({ matches: true });
  h.get("run-btn").getBoundingClientRect = () => ({ top: 529, bottom: 561 });
  h.context.enqueueAchievementToasts([award("first_steps")], "ada");
  assert.equal(h.get("achievement-toast").style.bottom, "150px");
  h.get("run-btn").getBoundingClientRect = () => ({ top: 300, bottom: 332 });
  h.context.positionAchievementToast();
  assert.equal(h.get("achievement-toast").style.bottom, "");
});
