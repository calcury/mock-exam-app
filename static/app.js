const STORAGE_KEY = "comp1048_mock_exam_dbi2";
const COURSE_KEY = "mock_exam_active_course_v1";

const CATEGORIES = [
  { id: "all", label: "All" },
  { id: "html", label: "HTML" },
  { id: "flask", label: "Flask" },
  { id: "sql-create", label: "SQL CREATE" },
  { id: "sql-select", label: "SQL SELECT" },
  { id: "sql-dml", label: "UPDATE/DELETE" },
];

const state = {
  courses: [],
  courseId: "comp1048",
  courseMeta: null,
  questions: [],
  username: "",
  category: "all",
  difficulty: "",
  activeId: null,
  drafts: {},
  status: {}, // id -> "pass" | "fail"
  results: {}, // id -> last judge JSON response
  history: {}, // id -> { stack, index, inputType, lastEditAt }
  draftSyncTimers: new Map(),
  lastDeleted: { name: "", at: 0 },
};

function courseStorageKey(courseId = state.courseId) {
  return courseId === "comp1048" ? STORAGE_KEY : `${STORAGE_KEY}:${courseId}`;
}

function getHistory(id, initialValue = "") {
  if (!state.history[id]) {
    state.history[id] = {
      stack: [{ value: initialValue, start: initialValue.length, end: initialValue.length }],
      index: 0,
    };
  }
  return state.history[id];
}

function rememberEditorSelection(id, editor) {
  const h = getHistory(id, editor.value);
  const current = h.stack[h.index];
  if (current.value !== editor.value) return;
  if (current.start !== editor.selectionStart || current.end !== editor.selectionEnd) {
    h.inputType = "";
  }
  current.start = editor.selectionStart;
  current.end = editor.selectionEnd;
  current.direction = editor.selectionDirection;
}

function recordHistory(id, editor, inputType) {
  const { value, selectionStart: start, selectionEnd: end, selectionDirection: direction } = editor;
  const h = getHistory(id, value);
  const current = h.stack[h.index];
  if (current.value === value) return;

  const now = Date.now();
  const canGroup = ["insertText", "deleteContentBackward", "deleteContentForward"].includes(inputType);
  const shouldCoalesce = canGroup && h.inputType === inputType && now - h.lastEditAt < 400;
  const entry = { value, start, end, direction };

  if (shouldCoalesce) {
    h.stack[h.index] = entry;
  } else {
    h.stack.splice(h.index + 1, h.stack.length, entry);
    if (h.stack.length > 200) h.stack.shift();
    h.index = h.stack.length - 1;
  }
  h.inputType = inputType;
  h.lastEditAt = now;
}

function stepEditorHistory(q, editor, delta) {
  const h = getHistory(q.id, editor.value);
  const entry = h.stack[h.index + delta];
  if (!entry) return;
  h.index += delta;
  h.inputType = "";
  editor.value = entry.value;
  editor.setSelectionRange(entry.start, entry.end, entry.direction);
  revealEditorCaret(editor);
  saveEditorDraft(q, editor);
}

const el = (id) => document.getElementById(id);

const seenAchievementToasts = new Set();
const achievementToastQueue = [];
let activeAchievementToast = null;
let achievementToastTimer = null;
let achievementToastElapsed = 0;
let achievementToastStarted = 0;
let achievementToastPaused = false;
let achievementCollectionRequest = 0;

function formatAchievementDate(value) {
  const date = new Date(value);
  return Number.isNaN(date.getTime()) ? "" : date.toLocaleDateString();
}

function achievementCard(item, unlocked = false, hidden = false, progress = null) {
  const card = document.createElement("article");
  card.className = `achievement-card${unlocked ? "" : " locked"}${hidden ? " hidden-achievement" : ""}`;
  const icon = document.createElement("span");
  icon.className = "achievement-card-icon";
  icon.setAttribute("aria-hidden", "true");
  icon.textContent = hidden && !unlocked ? "?" : item.icon;
  const copy = document.createElement("div");
  copy.className = "achievement-card-copy";
  if (hidden && !unlocked) {
    card.setAttribute("aria-label", "Locked hidden achievement");
  } else {
    const title = document.createElement("strong");
    title.textContent = `${item.name_zh} · ${item.name}`;
    const description = document.createElement("span");
    description.textContent = item.description;
    const meta = document.createElement("small");
    meta.className = `achievement-rarity rarity-${item.rarity}`;
    meta.textContent = item.rarity + (unlocked ? ` · ${formatAchievementDate(item.unlocked_at)}` : "");
    copy.append(title, description, meta);
    if (progress && typeof progress.target === "number" && progress.target > 0) {
      const pct = unlocked ? 100 : Math.max(0, Math.min(100, progress.pct || 0));
      const wrap = document.createElement("div");
      wrap.className = "ach-progress-wrap";
      const track = document.createElement("div");
      track.className = "ach-progress-track";
      const fill = document.createElement("div");
      fill.className = "ach-progress-fill";
      fill.style.width = `${pct}%`;
      track.append(fill);
      const label = document.createElement("span");
      label.className = "ach-progress-text";
      label.textContent = progress.label
        ? `${progress.label} · ${pct}%`
        : `${progress.current} / ${progress.target} · ${pct}%`;
      wrap.append(track, label);
      copy.append(wrap);
    }
  }
  card.append(icon);
  if (!hidden || unlocked) card.append(copy);
  return card;
}

async function loadAchievementCollection() {
  const requestId = ++achievementCollectionRequest;
  const username = state.username;
  const courseId = state.courseId;
  const status = el("achievements-status");
  const content = el("achievements-content");
  content.hidden = true;
  status.hidden = false;
  status.textContent = username ? "Loading achievements…" : "Sign in to view achievements.";
  if (!username) return;
  try {
    const course = encodeURIComponent(courseId);
    const [definitionsResponse, unlockedResponse] = await Promise.all([
      fetch(`/api/achievements/definitions?course=${course}`),
      fetch(`/api/achievements?course=${course}`),
    ]);
    if (!definitionsResponse.ok || !unlockedResponse.ok) {
      throw new Error(unlockedResponse.status === 401 ? "Sign in again to view achievements." : "Could not load achievements.");
    }
    const [definitionsData, unlockedData] = await Promise.all([
      definitionsResponse.json(), unlockedResponse.json(),
    ]);
    if (requestId !== achievementCollectionRequest || username !== state.username ||
        courseId !== state.courseId || unlockedData.username !== username) return;
    const unlocked = unlockedData.unlocked || [];
    const progressMap = unlockedData.progress || {};
    const earned = new Map(unlocked.map(item => [`${item.code}:${item.scope_key}`, item]));
    const global = el("achievements-global");
    const scoped = el("achievements-course");
    const hidden = el("achievements-hidden");
    global.replaceChildren();
    scoped.replaceChildren();
    hidden.replaceChildren();
    for (const item of definitionsData.definitions || []) {
      if (item.hidden) {
        hidden.append(achievementCard(item, false, true));
        continue;
      }
      const award = earned.get(`${item.code}:${item.scope === "global" ? "global" : courseId}`);
      const card = achievementCard(award || item, Boolean(award), false, progressMap[item.code] || null);
      (item.scope === "global" ? global : scoped).append(card);
    }
    for (const item of unlocked.filter(award => award.rarity === "secret")) {
      // Replace one generic locked slot; locked hidden metadata never enters client state.
      const placeholder = hidden.querySelector(".hidden-achievement.locked");
      if (placeholder) placeholder.replaceWith(achievementCard(item, true, true, progressMap[item.code] || null));
    }
    el("achievements-course-title").textContent = `${state.courseMeta?.code || courseId} achievements`;
    content.hidden = false;
    status.hidden = true;
  } catch (error) {
    if (requestId === achievementCollectionRequest && username === state.username && courseId === state.courseId) {
      status.textContent = error.message || "Could not load achievements.";
    }
  }
}

function finishAchievementToast() {
  if (!activeAchievementToast) return;
  clearInterval(achievementToastTimer);
  achievementToastTimer = null;
  achievementToastPaused = false;
  achievementToastQueue.shift();
  activeAchievementToast = null;
  const toast = el("achievement-toast");
  toast.hidden = true;
  toast.style.animation = "";
  toast.classList.remove("showing", "leaving");
  showNextAchievementToast();
}

function pauseAchievementToast() {
  if (!activeAchievementToast || achievementToastPaused) return;
  achievementToastElapsed += performance.now() - achievementToastStarted;
  clearInterval(achievementToastTimer);
  achievementToastTimer = null;
  achievementToastPaused = true;
  const toast = el("achievement-toast");
  toast.style.animation = "none";
  toast.classList.remove("leaving");
}

function resumeAchievementToast() {
  if (!activeAchievementToast || !achievementToastPaused) return;
  if (el("achievement-toast").matches(":hover, :focus-within")) return;
  achievementToastPaused = false;
  const toast = el("achievement-toast");
  toast.style.animation = "";
  if (achievementToastElapsed >= 4500) toast.classList.add("leaving");
  achievementToastStarted = performance.now();
  achievementToastTimer = setInterval(tickAchievementToast, 40);
}

function resetAchievementToasts() {
  clearInterval(achievementToastTimer);
  achievementToastTimer = null;
  achievementToastQueue.length = 0;
  activeAchievementToast = null;
  achievementToastPaused = false;
  const toast = el("achievement-toast");
  toast.hidden = true;
  toast.style.animation = "";
  toast.style.bottom = "";
  toast.classList.remove("showing", "leaving");
}

function positionAchievementToast() {
  const toast = el("achievement-toast");
  toast.style.bottom = "";
  if (!activeAchievementToast || !window.matchMedia("(max-width: 760px)").matches) return;
  const run = el("run-btn").getBoundingClientRect();
  const baseline = Number.parseFloat(getComputedStyle(toast).bottom);
  const toastTop = window.innerHeight - baseline - toast.offsetHeight;
  if (run.top < window.innerHeight - baseline && run.bottom > toastTop && run.bottom > 0) {
    toast.style.bottom = `${window.innerHeight - run.top + 12}px`;
  }
}

function tickAchievementToast() {
  if (!activeAchievementToast || achievementToastPaused) return;
  const elapsed = achievementToastElapsed + performance.now() - achievementToastStarted;
  el("achievement-toast-progress").style.transform = `scaleX(${Math.max(0, 1 - elapsed / 5000)})`;
  if (elapsed >= 4500) el("achievement-toast").classList.add("leaving");
  if (elapsed >= 5000) finishAchievementToast();
}

function showNextAchievementToast() {
  if (activeAchievementToast || !achievementToastQueue.length) return;
  activeAchievementToast = achievementToastQueue[0];
  const toast = el("achievement-toast");
  toast.style.animation = "";
  toast.classList.remove("showing", "leaving");
  el("achievement-toast-icon").textContent = activeAchievementToast.icon;
  el("achievement-toast-name").textContent = `${activeAchievementToast.name_zh} · ${activeAchievementToast.name}`;
  el("achievement-toast-description").textContent = activeAchievementToast.description;
  el("achievement-toast-progress").style.transform = "scaleX(1)";
  toast.style.setProperty("--toast-accent", `var(--rarity-${activeAchievementToast.rarity}, var(--accent))`);
  achievementToastElapsed = 0;
  achievementToastPaused = false;
  toast.hidden = false;
  positionAchievementToast();
  void toast.offsetWidth;
  toast.classList.add("showing");
  achievementToastStarted = performance.now();
  achievementToastTimer = setInterval(tickAchievementToast, 40);
  if (toast.matches(":hover, :focus-within")) pauseAchievementToast();
}

function enqueueAchievementToasts(items, username) {
  if (username !== state.username) return;
  for (const item of items) {
    const key = `${username}:${item.code}:${item.scope_key}:${item.unlocked_at}`;
    if (seenAchievementToasts.has(key)) continue;
    seenAchievementToasts.add(key);
    achievementToastQueue.push(item);
  }
  showNextAchievementToast();
}

function loadPersisted(courseId = state.courseId) {
  try {
    const raw = localStorage.getItem(courseStorageKey(courseId));
    if (!raw) {
      state.drafts = {};
      state.status = {};
      state.results = {};
      state.history = {};
      state.category = "all";
      state.difficulty = "";
      state.activeId = null;
      // Reuse the account from the previous bank so cloud sync can load new attempts.
      const previous = courseId === "comp1048" ? "comp1048_mock_exam_v1" : "comp1048_mock_exam_v1:" + courseId;
      const previousState = localStorage.getItem(previous);
      if (previousState) state.username = JSON.parse(previousState).username || state.username;
      return;
    }
    const data = JSON.parse(raw);
    if (data.username) state.username = data.username;
    state.drafts = data.drafts || {};
    state.status = data.status || {};
    state.results = data.results || {};
    state.history = data.history || {};
    state.category = data.category || "all";
    state.difficulty = data.difficulty || "";
    state.activeId = data.activeId || null;
  } catch (_) {}
}

function compactHistory() {
  const out = {};
  for (const [id, h] of Object.entries(state.history)) {
    if (!h || !Array.isArray(h.stack) || !h.stack.length) continue;
    const keep = 30;
    const startIdx = Math.max(0, Math.min(h.index, h.stack.length - keep));
    out[id] = {
      stack: h.stack.slice(startIdx, startIdx + keep),
      index: h.index - startIdx,
    };
  }
  return out;
}

function persist() {
  try {
    localStorage.setItem(COURSE_KEY, state.courseId);
    localStorage.setItem(
      courseStorageKey(state.courseId),
      JSON.stringify({
        username: state.username,
        drafts: state.drafts,
        status: state.status,
        results: state.results,
        history: compactHistory(),
        category: state.category,
        difficulty: state.difficulty,
        activeId: state.activeId,
      })
    );
  } catch (_) {}
}

function filteredQuestions() {
  return state.questions.filter((q) => {
    if (state.category !== "all" && q.category !== state.category) return false;
    if (state.difficulty && q.difficulty !== state.difficulty) return false;
    return true;
  });
}

function updateProgress() {
  const total = state.questions.length;
  const passed = state.questions.filter((q) => state.status[q.id] === "pass").length;
  const failed = state.questions.filter((q) => state.status[q.id] === "fail").length;
  if (state.courseMeta?.strictRetry) {
    el("progress-text").textContent = `✓ ${passed} 对 · × ${failed} 错 / ${total}`;
  } else {
    el("progress-text").textContent = `${passed} / ${total} passed`;
  }
  el("progress-bar").max = total;
  el("progress-bar").value = passed;
}

const DIFF_LABEL = {
  Foundation: "Easy",
  "Exam-style": "Medium",
  Hard: "Hard",
  Boss: "Ultra",
};

const CAT_TAG_LABEL = {
  html: "HTML",
  flask: "Flask",
  "sql-create": "CREATE",
  "sql-select": "SELECT",
  "sql-dml": "UPDATE/DEL",
  "cf-mcq": "MCQ",
  "cf-fill": "FILL",
  "cf-short": "SHORT",
  "cf-paper": "PAPER",
  "cf-t1": "Q1·进制",
  "cf-t2": "Q2·布尔",
  "cf-t3": "Q3·ALU",
  "cf-t4": "Q4·浮点",
  "cf-t5": "Q5·时序",
  "cf-t6": "Q6·设计",
  "cf-t7": "Q7·缓存",
};

function activeCategories() {
  const custom = state.courseMeta?.categories;
  return Array.isArray(custom) && custom.length ? custom : CATEGORIES;
}

function renderCategories() {
  const wrap = el("cat-tabs");
  wrap.innerHTML = "";
  for (const cat of activeCategories()) {
    const count =
      cat.id === "all"
        ? state.questions.length
        : state.questions.filter((q) => q.category === cat.id).length;
    const btn = document.createElement("button");
    btn.type = "button";
    btn.className = "cat-tab" + (state.category === cat.id ? " active" : "");
    const dotHtml = cat.id === "all" ? "" : `<span class="cat-dot cat-dot-${cat.id}"></span>`;
    btn.innerHTML = `<span class="cat-tab-label">${dotHtml}${cat.label}</span><span>${count}</span>`;
    btn.addEventListener("click", () => {
      state.category = cat.id;
      const list = filteredQuestions();
      if (list.length && !list.some((q) => q.id === state.activeId)) {
        selectQuestion(list[0].id);
      }
      persist();
      renderCategories();
      renderList();
    });
    wrap.appendChild(btn);
  }
}

function renderList() {
  const list = el("question-list");
  list.innerHTML = "";
  const items = filteredQuestions();
  if (!items.length) {
    const p = document.createElement("p");
    p.className = "muted";
    p.style.padding = "12px";
    p.textContent = "No questions match this filter.";
    list.appendChild(p);
    return;
  }
  for (const q of items) {
    const st = state.status[q.id];
    const btn = document.createElement("button");
    btn.type = "button";
    btn.className = "q-item" + (q.id === state.activeId ? " active" : "");
    const dot = document.createElement("span");
    dot.className = "q-status-dot" + (st === "pass" ? " pass" : st === "fail" ? " fail" : "");
    dot.textContent = st === "pass" ? "✓" : st === "fail" ? "×" : "";

    const main = document.createElement("div");
    main.className = "q-item-main";
    const title = document.createElement("div");
    title.className = "q-item-title";
    title.textContent = `${q.code} · ${q.title}`;
    const sub = document.createElement("div");
    sub.className = "q-item-sub";
    const catTag = document.createElement("span");
    catTag.className = `cat-tag cat-tag-${q.category}`;
    catTag.textContent = CAT_TAG_LABEL[q.category] || q.category;
    const diffPill = document.createElement("span");
    diffPill.className = `diff-pill diff-${q.difficulty}`;
    diffPill.textContent = DIFF_LABEL[q.difficulty] || q.difficulty;
    sub.append(catTag, diffPill);

    main.appendChild(title);
    main.appendChild(sub);
    btn.appendChild(dot);
    btn.appendChild(main);
    btn.addEventListener("click", () => selectQuestion(q.id));
    list.appendChild(btn);
  }
}

function renderTableElement(headers, rows) {
  const table = document.createElement("table");
  table.className = "data-table";
  const thead = document.createElement("thead");
  const hr = document.createElement("tr");
  for (const h of headers) {
    const th = document.createElement("th");
    th.textContent = h;
    hr.appendChild(th);
  }
  thead.appendChild(hr);
  table.appendChild(thead);

  const tbody = document.createElement("tbody");
  for (const row of rows) {
    const tr = document.createElement("tr");
    for (const cell of row) {
      const td = document.createElement("td");
      td.textContent = cell === null || cell === undefined ? "NULL" : String(cell);
      tr.appendChild(td);
    }
    tbody.appendChild(tr);
  }
  table.appendChild(tbody);
  return table;
}

function updateLineNumbers() {
  const editor = el("editor");
  const count = Math.max(1, editor.value.split("\n").length);
  const nums = [];
  for (let i = 1; i <= count; i++) nums.push(i);
  el("line-numbers").textContent = nums.join("\n");
}

const SECTION_META = {
  html: "SECTION A – Web Programming",
  flask: "SECTION A – Web Programming",
  "sql-select": "SECTION B – Relational Database and SQL",
  "sql-dml": "SECTION B – Relational Database and SQL",
  "sql-create": "SECTION C – SQL and Database Design",
  "cf-mcq": "PART 1 – Multiple Choice",
  "cf-fill": "PART 2 – Short Calculations & Fill-in",
  "cf-short": "PART 3 – Concepts & Short Answer",
  "cf-paper": "PART 4 – Design & Handwritten Diagrams",
  "cf-t1": "PART 1 – Q1: Number Systems & Encoding",
  "cf-t2": "PART 1 – Q2: Boolean Algebra & Logic Gates",
  "cf-t3": "PART 1 – Q3: Adders, ALU & Fetch-Execute",
  "cf-t4": "PART 2 – Q4: Shifts & IEEE 754 Floating Point",
  "cf-t5": "PART 2 – Q5: Sequential Analysis & Timing",
  "cf-t6": "PART 2 – Q6: Sequential & FSM Design",
  "cf-t7": "PART 2 – Q7: Memory Hierarchy & Cache",
};

const ANSWER_TYPES = {
  html: "HTML document", flask: "Flask route", template: "Jinja template",
  sql: "SQLite", short: "Short answer", rows: "Query output",
  mcq: "Multiple choice", fill: "Fill in the blank", paper: "Handwritten (self-grade)",
};

const EDITOR_INDENTS = { html: 2, template: 2, flask: 4, sql: 4 };
const EDITOR_PAIRS = { "(": ")", "[": "]", "{": "}", '"': '"', "'": "'" };
const HTML_VOID_TAGS = new Set("area base br col embed hr img input link meta param source track wbr".split(" "));

function gradeLabel(q) {
  if (q.kind === "mcq" || q.kind === "fill") return "Check Answer";
  if (q.kind === "paper") return "Self-Grade Below";
  return q.kind === "short" ? "Check key points" : q.kind === "rows" ? "Check rows" : "Run & Grade";
}

function getCurrentAnswerValue(q) {
  if (!q) return "";
  if (q.kind === "mcq") {
    const checked = [...el("mcq-panel").querySelectorAll("input:checked")].map((i) => i.value);
    return checked.sort().join(",");
  }
  if (q.kind === "fill") {
    return el("fill-input").value;
  }
  return el("editor").value;
}

function renderMcqOptions(q, savedValue) {
  const wrap = el("mcq-panel");
  wrap.innerHTML = "";
  const hint = document.createElement("div");
  hint.className = "mcq-hint";
  hint.textContent = q.multi ? "多选题：请选择所有正确选项" : "单选题：请选择一个选项";
  wrap.appendChild(hint);

  const selected = new Set(
    (savedValue || "")
      .split(/[,;\s]+/)
      .map((s) => s.trim().toLowerCase())
      .filter(Boolean)
  );

  for (const opt of q.options || []) {
    const label = document.createElement("label");
    label.className = "mcq-option" + (selected.has(opt.key.toLowerCase()) ? " selected" : "");
    const input = document.createElement("input");
    input.type = q.multi ? "checkbox" : "radio";
    input.name = `mcq-${q.id}`;
    input.value = opt.key;
    input.checked = selected.has(opt.key.toLowerCase());
    input.addEventListener("change", () => {
      for (const row of wrap.querySelectorAll(".mcq-option")) {
        row.classList.toggle("selected", row.querySelector("input").checked);
      }
      const val = getCurrentAnswerValue(q);
      state.drafts[q.id] = val;
      persist();
      scheduleCloudDraftSave(q.id, val);
    });
    const keySpan = document.createElement("span");
    keySpan.className = "mcq-key";
    keySpan.textContent = opt.key.toUpperCase() + ".";
    const textSpan = document.createElement("span");
    textSpan.textContent = opt.text;
    label.append(input, keySpan, textSpan);
    wrap.appendChild(label);
  }
}

function renderHtmlPreview(code, scroll = false) {
  const panel = el("preview-panel");
  let frame = el("html-preview");
  if (panel.hidden) {
    // The embedded browser can leave a reused srcdoc frame blank after hiding it.
    const freshFrame = frame.cloneNode(false);
    freshFrame.removeAttribute("srcdoc");
    frame.replaceWith(freshFrame);
    frame = freshFrame;
    panel.hidden = false;
  }
  const trimmed = (code || "").trim();
  frame.srcdoc = trimmed
    ? code
    : `<!DOCTYPE html><html><body style="font-family:system-ui,sans-serif;color:#64748b;padding:16px;margin:0;">Preview is empty. Write some HTML in the editor above.</body></html>`;
  if (scroll) {
    panel.scrollIntoView({ behavior: "smooth", block: "nearest" });
  }
}

function hideHtmlPreview() {
  el("preview-panel").hidden = true;
}

function updateEditorAfterEdit() {
  updateLineNumbers();
  if (!el("preview-panel").hidden && activeQuestion()?.kind === "html") {
    renderHtmlPreview(el("editor").value);
  }
}

function renderJudgeResult(q, data) {
  const badge = el("score-badge");
  badge.textContent = `${data.score} / ${data.total} checks ${data.passed ? "PASSED" : "FAILED"}`;
  if (q.kind === "short") badge.textContent = data.score + " / " + data.total + " key points matched";
  badge.className = "score-badge " + (data.passed ? "pass" : "fail");

  const out = el("checks-out");
  out.innerHTML = "";
  if (q.kind === "short") {
    const note = document.createElement("p");
    note.className = "muted";
    note.textContent = "Keyword feedback only. Compare your explanation with the sample answer.";
    out.appendChild(note);
  }
  for (const c of data.checks || []) {
    const row = document.createElement("div");
    row.className = "check-row " + (c.passed ? "pass" : "fail");
    const icon = document.createElement("span");
    icon.className = "check-icon";
    icon.textContent = c.passed ? "✓" : "×";
    const body = document.createElement("div");
    const title = document.createElement("div");
    title.textContent = c.name;
    body.appendChild(title);
    if (c.detail) {
      const d = document.createElement("div");
      d.className = "check-detail";
      d.textContent = c.detail;
      body.appendChild(d);
    }
    row.append(icon, body);
    out.appendChild(row);
  }

  const sqlOut = el("sql-tables-out");
  sqlOut.innerHTML = "";
  if (data.resultTable || data.expectedTable) {
    sqlOut.hidden = false;
    if (data.resultTable) {
      const lbl = document.createElement("div");
      lbl.className = "table-card-title";
      lbl.textContent = "Your Output";
      sqlOut.appendChild(lbl);
      sqlOut.appendChild(renderTableElement(data.resultTable.headers, data.resultTable.rows));
    }
    if (!data.passed && data.expectedTable) {
      const lbl = document.createElement("div");
      lbl.className = "table-card-title";
      lbl.style.marginTop = "8px";
      lbl.textContent = "Expected Output";
      sqlOut.appendChild(lbl);
      sqlOut.appendChild(renderTableElement(data.expectedTable.headers, data.expectedTable.rows));
    }
  } else {
    sqlOut.hidden = true;
  }

  if (q.kind === "html") {
    renderHtmlPreview(state.drafts[q.id] ?? el("editor").value, false);
  } else {
    hideHtmlPreview();
  }
}

function selectQuestion(id) {
  const q = state.questions.find((item) => item.id === id);
  if (!q) return;
  state.activeId = id;
  persist();

  el("q-meta").innerHTML = "";
  const codeTag = document.createElement("strong");
  codeTag.textContent = q.code;
  const catTag = document.createElement("span");
  catTag.className = `cat-tag cat-tag-${q.category}`;
  catTag.textContent = CAT_TAG_LABEL[q.category] || q.category;
  const diff = document.createElement("span");
  diff.className = `diff-pill diff-${q.difficulty}`;
  diff.textContent = DIFF_LABEL[q.difficulty] || q.difficulty;
  const src = document.createElement("span");
  src.textContent = q.source;
  el("q-meta").append(codeTag, catTag, diff, src);

  el("q-title").textContent = q.title;

  const marks = q.marks;
  const qNum = q.code;
  el("q-marks").textContent = `[${marks} Marks]`;
  el("q-marks-foot").textContent = `[Total: ${marks} marks]`;
  el("q-section-line").textContent = SECTION_META[q.section === "C" ? "sql-create" : q.category];
  el("q-number").textContent = `${qNum}.`;

  const [lead, ...bullets] = q.prompt.split("\n");
  el("q-prompt").textContent = lead;
  const bulletsEl = el("q-bullets");
  bulletsEl.innerHTML = "";
  if (bullets.length) {
    bulletsEl.hidden = false;
    for (const b of bullets) {
      const li = document.createElement("li");
      li.textContent = b;
      bulletsEl.appendChild(li);
    }
  } else {
    bulletsEl.hidden = true;
  }

  el("target").hidden = !q.figure;
  el("target-title").textContent = q.tab || "Figure · browser view";
  if (q.figure) el("target-page").srcdoc = "<!doctype html>" + q.figure;
  el("target-page").style.height = q.figure?.includes("<ul>") ? "280px" : "200px";
  if (q.schema) {
    el("schema-section").hidden = false;
    el("q-schema").textContent = q.schema;
  } else {
    el("schema-section").hidden = true;
  }

  const sampleDetails = el("sample-details");
  const sampleWrap = el("q-sample-tables");
  sampleWrap.innerHTML = "";
  if (q.sampleTables && q.sampleTables.length) {
    sampleDetails.hidden = false;
    sampleDetails.open = q.kind === "rows";
    for (const tbl of q.sampleTables) {
      const box = document.createElement("div");
      box.style.marginBottom = "10px";
      const lbl = document.createElement("div");
      lbl.className = "table-card-title";
      lbl.textContent = tbl.name;
      box.appendChild(lbl);
      box.appendChild(renderTableElement(tbl.headers, tbl.rows));
      sampleWrap.appendChild(box);
    }
  } else {
    sampleDetails.hidden = true;
  }

  el("solution-details").open = false;
  el("q-solution").textContent = q.solution || "";

  el("q-note").textContent = q.note || "";
  el("q-note").hidden = !q.note;
  el("answer-kind").textContent = ANSWER_TYPES[q.kind];
  const editor = el("editor");
  editor.placeholder = q.kind === "short" ? "Answer in English…" :
    q.kind === "rows" ? "One row per line, with | between columns…" : "Write complete code here…";
  const indentWidth = EDITOR_INDENTS[q.kind];
  editor.style.tabSize = indentWidth ?? 4;
  el("editor-keyboard-help").hidden = !indentWidth;
  if (indentWidth) editor.setAttribute("aria-describedby", "editor-keyboard-help");
  else editor.removeAttribute("aria-describedby");
  if (!el("run-btn").disabled) el("run-btn").textContent = gradeLabel(q);
  el("editor-filename").textContent = q.filename;
  const initialDraft = state.drafts[q.id] ?? "";
  editor.value = initialDraft;
  getHistory(q.id, initialDraft);
  el("save-status").textContent = initialDraft ? "Saved locally" : "";
  updateLineNumbers();

  const isMcq = q.kind === "mcq";
  const isFill = q.kind === "fill";
  const isPaper = q.kind === "paper";
  el("editor-wrap").hidden = isMcq || isFill || isPaper;
  el("mcq-panel").hidden = !isMcq;
  el("fill-panel").hidden = !isFill;
  el("paper-panel").hidden = !isPaper;
  el("run-btn").hidden = isPaper;
  el("solution-details").hidden = isPaper;
  if (isMcq) {
    renderMcqOptions(q, initialDraft);
  } else if (isFill) {
    el("fill-input").value = initialDraft;
  } else if (isPaper) {
    el("paper-solution-box").hidden = true;
    el("paper-solution-box").textContent = q.solution || "";
    el("paper-pass-btn").hidden = true;
    el("paper-fail-btn").hidden = true;
    el("paper-reveal-btn").hidden = false;
  }

  el("preview-btn").hidden = q.kind !== "html";
  const allowManual = q.kind === "short" || q.kind === "paper" || Boolean(state.courseMeta?.allowManualOverrideAll);
  el("manual-grade-btns").hidden = !allowManual;
  el("manual-pass-btn").textContent = state.courseMeta?.strictRetry ? "✓ 强行判对" : "✓ 判对";
  el("manual-fail-btn").textContent = state.courseMeta?.strictRetry ? "× 标为错题" : "× 判错";

  if (state.results[q.id]) {
    renderJudgeResult(q, state.results[q.id]);
  } else {
    hideHtmlPreview();
    el("sql-tables-out").hidden = true;
    el("sql-tables-out").innerHTML = "";
    const badge = el("score-badge");
    badge.className = "score-badge";
    badge.textContent =
      state.status[q.id] === "pass"
        ? "Previously passed"
        : state.status[q.id] === "fail"
        ? "Needs work"
        : "Not run yet";
    if (state.status[q.id] === "pass") badge.classList.add("pass");
    if (state.status[q.id] === "fail") badge.classList.add("fail");
    el("checks-out").innerHTML =
      '<p class="muted">Click <strong>Run &amp; Grade</strong> (or press <kbd>Ctrl + Enter</kbd>) to execute and verify your code.</p>';
  }

  if (q.kind === "short" && !state.results[q.id]) {
    const hint = document.createElement("p");
    hint.className = "muted";
    hint.textContent = "Key terms are checked automatically. Compare your reasoning with the sample answer.";
    el("checks-out").replaceChildren(hint);
  } else if (q.kind === "rows" && !state.results[q.id]) {
    el("checks-out").textContent = "Work out the output by hand from the printed relations. Include repeated rows.";
  }
  document.querySelector(".content").scrollTop = 0;
  renderList();
}

function activeQuestion() {
  return state.questions.find((q) => q.id === state.activeId);
}

function scheduleCloudDraftSave(id, code) {
  const { courseId: course, username, draftSyncTimers } = state;
  if (!username) return;
  const key = JSON.stringify([username, course, id]);
  clearTimeout(draftSyncTimers.get(key));
  draftSyncTimers.set(key, setTimeout(() => {
    draftSyncTimers.delete(key);
    fetch("/api/draft", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ course, username, id, code }),
    }).catch(() => {});
  }, 800));
}

async function performLogin(username) {
  const errEl = el("login-error");
  errEl.hidden = true;
  const res = await fetch("/api/login", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ course: state.courseId, username }),
  });
  const data = await res.json();
  if (!res.ok) {
    errEl.textContent = data.error || "Login failed.";
    errEl.hidden = false;
    return false;
  }

  if (state.username && state.username !== data.username) resetAchievementToasts();
  state.username = data.username;
  el("user-display").textContent = data.username;
  const prog = data.progress || {};
  state.drafts = prog.drafts || {};
  state.status = prog.status || {};
  state.results = prog.results || {};
  state.history = {};
  persist();
  updateProgress();
  renderCategories();
  renderList();
  if (state.activeId && state.questions.some((q) => q.id === state.activeId)) {
    selectQuestion(state.activeId);
  } else if (state.questions.length) {
    selectQuestion(state.questions[0].id);
  }
  if (el("achievements-modal").open) loadAchievementCollection();
  return true;
}

async function openLeaderboard() {
  const modal = el("leaderboard-modal");
  if (!modal.open) modal.showModal();
  const tbody = el("leaderboard-tbody");
  tbody.innerHTML = '<tr><td colspan="8" class="muted">Loading…</td></tr>';
  try {
    const res = await fetch(`/api/leaderboard?course=${encodeURIComponent(state.courseId)}`);
    const data = await res.json();
    const totals = data.totals || { eazy: 0, medium: 0, hard: 0, ultra: 0, total: 0, points: 0 };
    el("leaderboard-summary").textContent =
      `Scoring: Easy=1 · Medium=2 · Hard=3 · Ultra=4 | Max: ${totals.points} pts (${totals.total} questions)`;
    tbody.innerHTML = "";
    const rows = data.leaderboard || [];
    if (!rows.length) {
      tbody.innerHTML = '<tr><td colspan="8" class="muted">No users yet.</td></tr>';
      return;
    }
    for (const r of rows) {
      const tr = document.createElement("tr");
      if (r.username === state.username) tr.className = "lb-me";
      tr.innerHTML = `
        <td>${r.rank}</td>
        <td></td>
        <td>${r.eazy} / ${totals.eazy}</td>
        <td>${r.medium} / ${totals.medium}</td>
        <td>${r.hard} / ${totals.hard}</td>
        <td>${r.ultra} / ${totals.ultra}</td>
        <td>${r.total} / ${totals.total}</td>
        <td><strong>${r.points} pts</strong></td>
      `;
      tr.children[1].textContent = r.username + (r.username === state.username ? " (you)" : "");
      tbody.appendChild(tr);
    }
  } catch (err) {
    tbody.innerHTML = `<tr><td colspan="8" class="muted">Failed to load leaderboard.</td></tr>`;
  }
}

async function submitManualGrade(newStatus) {
  const q = activeQuestion();
  if (!q) return;
  const allowManual = q.kind === "short" || q.kind === "paper" || Boolean(state.courseMeta?.allowManualOverrideAll);
  if (!allowManual) return;
  const code = getCurrentAnswerValue(q);
  state.drafts[q.id] = code;
  try {
    const res = await fetch("/api/manual-grade", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({
        course: state.courseId,
        id: q.id,
        status: newStatus,
        code,
        username: state.username,
      }),
    });
    const data = await res.json();
    if (!res.ok) throw new Error(data.error || "Manual grade failed");
    state.status[q.id] = newStatus;
    state.results[q.id] = data;
    persist();
    updateProgress();
    renderList();
    renderJudgeResult(q, data);
  } catch (err) {
    el("checks-out").innerHTML = `<div class="check-row fail"><span class="check-icon">×</span><div>${err.message}</div></div>`;
  }
}

async function runAndGrade() {
  const q = activeQuestion();
  if (!q) return;
  const code = getCurrentAnswerValue(q);
  const gradedUsername = state.username;
  const gradedCourse = state.courseId;
  state.drafts[q.id] = code;
  persist();

  const btn = el("run-btn");
  if (btn.disabled) return;
  btn.disabled = true;
  btn.textContent = "Grading…";

  try {
    const res = await fetch("/api/grade", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({
        course: gradedCourse,
        id: q.id,
        code,
        username: gradedUsername,
      }),
    });
    const data = await res.json();
    if (!res.ok) throw new Error(data.error || "Server error");

    if (data.lockedFail) {
      state.status[q.id] = "fail";
    } else if (state.status[q.id] !== "pass") {
      if (!(state.courseMeta?.strictRetry && state.status[q.id] === "fail")) {
        state.status[q.id] = data.passed ? "pass" : "fail";
      }
    }
    state.results[q.id] = data;
    persist();
    updateProgress();
    renderList();
    if (q.id === state.activeId) renderJudgeResult(q, data);
    if (gradedUsername === state.username && gradedCourse === state.courseId) {
      enqueueAchievementToasts(data.newly_unlocked || [], gradedUsername);
      if (el("achievements-modal").open) loadAchievementCollection();
    }
  } catch (err) {
    el("checks-out").innerHTML = `<div class="check-row fail"><span class="check-icon">×</span><div>${err.message}</div></div>`;
  } finally {
    btn.disabled = false;
    btn.textContent = gradeLabel(activeQuestion());
  }
}

function stepQuestion(delta) {
  const list = filteredQuestions();
  const idx = list.findIndex((q) => q.id === state.activeId);
  if (idx === -1 || !list.length) return;
  const next = list[(idx + delta + list.length) % list.length];
  selectQuestion(next.id);
}

function formatTimer(sec) {
  const h = String(Math.floor(sec / 3600)).padStart(2, "0");
  const m = String(Math.floor((sec % 3600) / 60)).padStart(2, "0");
  const s = String(sec % 60).padStart(2, "0");
  return `${h}:${m}:${s}`;
}

function renderCoverageModal() {
  const tbody = el("mastery-tbody");
  tbody.innerHTML = "";
  const sections = activeCategories().filter((c) => c.id !== "all");
  let grandTotal = 0;
  let grandPassed = 0;

  for (const sec of sections) {
    const qs = state.questions.filter((q) => q.category === sec.id);
    const stats = {
      Foundation: { pass: 0, total: 0 },
      "Exam-style": { pass: 0, total: 0 },
      Hard: { pass: 0, total: 0 },
      Boss: { pass: 0, total: 0 },
    };
    let secPass = 0;
    for (const q of qs) {
      const d = stats[q.difficulty];
      if (d) d.total += 1;
      if (state.status[q.id] === "pass") {
        secPass += 1;
        if (d) d.pass += 1;
      }
    }
    const pct = qs.length ? Math.round((secPass / qs.length) * 100) : 0;
    grandTotal += qs.length;
    grandPassed += secPass;

    const tr = document.createElement("tr");
    tr.innerHTML = `
      <td><span class="cat-tag cat-tag-${sec.id}">${CAT_TAG_LABEL[sec.id] || sec.label}</span></td>
      <td>
        <div class="mastery-bar-wrap">
          <div class="mastery-bar"><div class="mastery-bar-fill" style="width:${pct}%"></div></div>
          <span class="mastery-pct">${pct}%</span>
        </div>
      </td>
      <td>${stats.Foundation.pass} / ${stats.Foundation.total}</td>
      <td>${stats["Exam-style"].pass} / ${stats["Exam-style"].total}</td>
      <td>${stats.Hard.pass} / ${stats.Hard.total}</td>
      <td>${stats.Boss.pass} / ${stats.Boss.total}</td>
      <td><strong>${secPass} / ${qs.length}</strong></td>
    `;
    tbody.appendChild(tr);
  }

  const grandPct = grandTotal ? Math.round((grandPassed / grandTotal) * 100) : 0;
  el("coverage-overall").textContent =
    `Overall Mastery: ${grandPassed} / ${grandTotal} passed (${grandPct}%)`;
}

function saveEditorDraft(q, editor) {
  state.drafts[q.id] = editor.value;
  persist();
  scheduleCloudDraftSave(q.id, editor.value);
  el("save-status").textContent = "Saved locally";
  updateEditorAfterEdit();
}

function lineStartAt(value, offset) {
  return offset === 0 ? 0 : value.lastIndexOf("\n", offset - 1) + 1;
}

function revealEditorCaret(editor) {
  const caret = editor.selectionDirection === "backward" ? editor.selectionStart : editor.selectionEnd;
  const prefix = editor.value.slice(0, caret);
  const style = getComputedStyle(editor);
  const lineHeight = parseFloat(style.lineHeight);
  const top = (prefix.split("\n").length - 1) * lineHeight;
  const bottom = top + lineHeight + parseFloat(style.paddingTop) + parseFloat(style.paddingBottom);
  if (top < editor.scrollTop) editor.scrollTop = top;
  else if (bottom > editor.scrollTop + editor.clientHeight) editor.scrollTop = bottom - editor.clientHeight;
  if (/^[ \t]*$/.test(prefix.slice(lineStartAt(editor.value, caret)))) editor.scrollLeft = 0;
}

function spacesToTabStop(prefix, width) {
  const column = prefix.length - prefix.lastIndexOf("\t") - 1;
  return width - column % width;
}

function indentEditorLines(editor, width, outdent) {
  const { value, selectionStart: start, selectionEnd: end } = editor;
  const from = lineStartAt(value, start);
  if (start === end && !outdent) {
    return { text: " ".repeat(spacesToTabStop(value.slice(from, start), width)) };
  }

  // A selection ending at column zero leaves that final line alone.
  const nextBreak = value.indexOf("\n", Math.max(start, end - 1));
  const to = nextBreak === -1 ? value.length : nextBreak;
  let offset = from;
  let startShift = 0;
  let endShift = 0;
  const lines = value.slice(from, to).split("\n").map(line => {
    const leadingSpaces = line.match(/^ */)[0].length;
    const removed = outdent ? Math.min(width, leadingSpaces + Number(line[leadingSpaces] === "\t")) : 0;
    const added = outdent ? 0 : width;
    if (start >= offset) startShift += added - Math.min(removed, start - offset);
    if (end >= offset) endShift += added - Math.min(removed, end - offset);
    offset += line.length + 1;
    return " ".repeat(added) + line.slice(removed);
  });
  return { text: lines.join("\n"), from, to, start: start + startShift, end: end + endShift,
    direction: editor.selectionDirection };
}

function editorNewline(kind, width, before, after, start, end) {
  const leading = before.match(/^[ \t]*/)[0];
  const line = before.trimEnd();
  const last = line.at(-1);
  const continuation = last && "([{".includes(last);
  const pythonBlock = kind === "flask" &&
    /^\s*(?:async\s+)?(?:class|def|if|elif|else|for|while|try|except|finally|with|match|case)\b.*:\s*(?:#.*)?$/.test(line);
  const tag = (kind === "html" || kind === "template") && !line.endsWith("/>")
    ? line.match(/<([a-z][\w:-]*)(?:[^<>"']|"[^"]*"|'[^']*')*>$/i)?.[1].toLowerCase()
    : null;
  const htmlBlock = tag && !HTML_VOID_TAGS.has(tag);
  if (!leading && !continuation && !pythonBlock && !htmlBlock) return null;

  const indent = leading + (continuation || pythonBlock || htmlBlock ? " ".repeat(width) : "");
  const gap = after.match(/^[ \t]*/)[0].length;
  const next = after.slice(gap);
  const closesBlock = (continuation && next.startsWith(EDITOR_PAIRS[last])) ||
    (htmlBlock && next.toLowerCase().startsWith(`</${tag}>`));
  const newline = "\n" + indent;
  return { text: closesBlock ? newline + "\n" + leading : newline,
    to: closesBlock ? end + gap : end, start: start + newline.length };
}

function codeEditorEdit(editor, q, key) {
  if (key.length !== 1 && key !== "Enter" && key !== "Backspace") return null;
  const width = EDITOR_INDENTS[q.kind];
  const { value, selectionStart: start, selectionEnd: end } = editor;
  const before = value.slice(lineStartAt(value, start), start);
  if (key === "Enter") return editorNewline(q.kind, width, before, value.slice(end), start, end);

  const previous = value[start - 1];
  const next = value[end];
  const selected = start !== end;
  if (key === "Backspace" && !selected) {
    if (Object.hasOwn(EDITOR_PAIRS, previous) && EDITOR_PAIRS[previous] === next) {
      return { text: "", from: start - 1, to: end + 1 };
    }
    if (/^[ \t]+$/.test(before)) {
      const trailingSpaces = before.match(/ *$/)[0].length;
      const remove = trailingSpaces ? (trailingSpaces - 1) % width + 1 : 1;
      return { text: "", from: start - remove };
    }
  }

  const closing = Object.hasOwn(EDITOR_PAIRS, key) ? EDITOR_PAIRS[key] : null;
  if (selected && closing) {
    return { text: key + value.slice(start, end) + closing, start: start + 1, end: end + 1,
      direction: editor.selectionDirection };
  }
  if (!selected && key === next && Object.values(EDITOR_PAIRS).includes(key)) {
    return { text: "", from: end + 1, to: end + 1 };
  }
  if (closing && (!next || /[\s)\]}>,;:]/.test(next)) &&
      (key !== closing || !previous || /[\s([{=,:]/.test(previous))) {
    return { text: key + closing, start: start + 1 };
  }
  return null;
}

function applyEditorEdit(q, editor, edit) {
  const { text, from = editor.selectionStart, to = editor.selectionEnd,
    start = from + text.length, end = start, direction = "none" } = edit;
  if (editor.value.slice(from, to) === text) {
    editor.setSelectionRange(start, end, direction);
    return;
  }
  rememberEditorSelection(q.id, editor);
  editor.setRangeText(text, from, to);
  editor.setSelectionRange(start, end, direction);
  revealEditorCaret(editor);
  recordHistory(q.id, editor, "");
  saveEditorDraft(q, editor);
}

function initEditorEvents(editor) {
  let allowTabFocus = false;

  editor.addEventListener("beforeinput", e => {
    const q = activeQuestion();
    if (!q) return;
    if (e.cancelable && (e.inputType === "historyUndo" || e.inputType === "historyRedo")) {
      e.preventDefault();
      stepEditorHistory(q, editor, e.inputType === "historyUndo" ? -1 : 1);
    } else {
      rememberEditorSelection(q.id, editor);
    }
  });

  const finishInput = (e) => {
    const q = activeQuestion();
    if (!q || e.isComposing) return;
    recordHistory(q.id, editor, e.inputType || "");
    saveEditorDraft(q, editor);
  };
  editor.addEventListener("input", finishInput);
  editor.addEventListener("compositionend", finishInput);

  editor.addEventListener("scroll", () => {
    el("line-numbers").scrollTop = editor.scrollTop;
  });
  editor.addEventListener("blur", () => { allowTabFocus = false; });

  editor.addEventListener("keydown", (e) => {
    const q = activeQuestion();
    if (!q || e.isComposing || e.keyCode === 229) return;

    const releaseTab = allowTabFocus && e.key === "Tab";
    allowTabFocus = e.key === "Escape";
    if (releaseTab) return;

    const mod = e.ctrlKey || e.metaKey;
    const lowerKey = e.key.toLowerCase();
    if (mod && e.key === "Enter") {
      e.preventDefault();
      runAndGrade();
      return;
    }
    if (mod && !e.altKey && (lowerKey === "z" || lowerKey === "y")) {
      e.preventDefault();
      stepEditorHistory(q, editor, lowerKey === "y" || e.shiftKey ? 1 : -1);
      return;
    }

    const width = EDITOR_INDENTS[q.kind];
    if (!width || mod || e.altKey) return;
    const edit = e.key === "Tab" ? indentEditorLines(editor, width, e.shiftKey) : codeEditorEdit(editor, q, e.key);
    if (!edit) return;
    e.preventDefault();
    applyEditorEdit(q, editor, edit);
  });
}

function initEvents() {
  const editor = el("editor");
  initEditorEvents(editor);

  el("run-btn").addEventListener("click", runAndGrade);
  el("manual-pass-btn").addEventListener("click", () => submitManualGrade("pass"));
  el("manual-fail-btn").addEventListener("click", () => submitManualGrade("fail"));
  el("fill-input").addEventListener("input", () => {
    const q = activeQuestion();
    if (!q || q.kind !== "fill") return;
    state.drafts[q.id] = el("fill-input").value;
    persist();
    scheduleCloudDraftSave(q.id, el("fill-input").value);
  });
  el("fill-input").addEventListener("keydown", (e) => {
    if (e.key === "Enter") {
      e.preventDefault();
      runAndGrade();
    }
  });
  el("paper-reveal-btn").addEventListener("click", () => {
    el("paper-solution-box").hidden = false;
    el("paper-pass-btn").hidden = false;
    el("paper-fail-btn").hidden = false;
    el("paper-reveal-btn").hidden = true;
  });
  el("paper-pass-btn").addEventListener("click", () => submitManualGrade("pass"));
  el("paper-fail-btn").addEventListener("click", () => submitManualGrade("fail"));
  el("preview-btn").addEventListener("click", () => {
    const q = activeQuestion();
    if (!q || q.kind !== "html") return;
    renderHtmlPreview(editor.value, true);
  });
  el("preview-refresh").addEventListener("click", () => {
    renderHtmlPreview(editor.value, false);
  });
  el("preview-close").addEventListener("click", hideHtmlPreview);
  el("clear-btn").addEventListener("click", () => {
    const q = activeQuestion();
    if (!q) return;
    applyEditorEdit(q, editor, { text: "", from: 0, to: editor.value.length });
    el("save-status").textContent = "Cleared";
    editor.focus();
  });
  el("prev-btn").addEventListener("click", () => stepQuestion(-1));
  el("next-btn").addEventListener("click", () => stepQuestion(1));
  el("diff-filter").addEventListener("change", (e) => {
    state.difficulty = e.target.value;
    const list = filteredQuestions();
    if (list.length && !list.some(q => q.id === state.activeId)) selectQuestion(list[0].id);
    persist();
    renderList();
  });

  window.addEventListener("beforeunload", persist);
  window.addEventListener("pagehide", persist);

  const modal = el("coverage-modal");
  el("coverage-btn").addEventListener("click", () => {
    renderCoverageModal();
    modal.showModal();
  });
  el("coverage-close").addEventListener("click", () => modal.close());

  const lbModal = el("leaderboard-modal");
  el("leaderboard-btn").addEventListener("click", openLeaderboard);
  el("leaderboard-refresh").addEventListener("click", openLeaderboard);
  el("leaderboard-close").addEventListener("click", () => lbModal.close());

  const achievementsModal = el("achievements-modal");
  el("achievements-btn").addEventListener("click", () => {
    if (!achievementsModal.open) achievementsModal.showModal();
    loadAchievementCollection();
  });
  el("achievements-close").addEventListener("click", () => achievementsModal.close());
  const achievementToast = el("achievement-toast");
  el("achievement-toast-close").addEventListener("click", (event) => {
    event.currentTarget.blur();
    finishAchievementToast();
  });
  achievementToast.addEventListener("mouseenter", pauseAchievementToast);
  achievementToast.addEventListener("mouseleave", resumeAchievementToast);
  achievementToast.addEventListener("focusin", pauseAchievementToast);
  achievementToast.addEventListener("focusout", (event) => {
    if (!achievementToast.contains(event.relatedTarget)) resumeAchievementToast();
  });
  window.addEventListener("resize", positionAchievementToast);
  window.addEventListener("scroll", positionAchievementToast, { passive: true });
  document.querySelector(".content").addEventListener("scroll", positionAchievementToast, { passive: true });

  const loginModal = el("login-modal");
  loginModal.addEventListener("cancel", (e) => {
    if (!state.username) e.preventDefault();
  });
  el("switch-user-btn").addEventListener("click", () => {
    el("login-username").value = state.username || "";
    el("login-error").hidden = true;
    loginModal.showModal();
  });
  const deleteModal = el("delete-user-modal");
  const deleteInput = el("delete-confirm-input");
  const deleteSubmit = el("delete-user-submit");
  const deleteError = el("delete-user-error");

  function syncDeleteButton() {
    const typed = deleteInput.value.trim().toLowerCase();
    const target = (state.username || "").trim().toLowerCase();
    deleteSubmit.disabled = !target || typed !== target;
  }

  el("delete-user-btn").addEventListener("click", () => {
    if (!state.username) return;
    el("delete-target-name").textContent = state.username;
    deleteInput.value = "";
    deleteError.hidden = true;
    syncDeleteButton();
    deleteModal.showModal();
    deleteInput.focus();
  });
  deleteInput.addEventListener("input", () => {
    deleteError.hidden = true;
    syncDeleteButton();
  });
  el("delete-user-cancel").addEventListener("click", () => deleteModal.close());
  el("delete-user-form").addEventListener("submit", async (e) => {
    e.preventDefault();
    const confirmUsername = deleteInput.value.trim();
    try {
      const res = await fetch("/api/user/delete", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          username: state.username,
          confirmUsername,
        }),
      });
      const data = await res.json();
      if (!res.ok) {
        deleteError.textContent = data.error || "Delete failed.";
        deleteError.hidden = false;
        return;
      }
      for (const timer of state.draftSyncTimers.values()) clearTimeout(timer);
      state.draftSyncTimers.clear();
      const deletedName = data.deleted || state.username;
      state.lastDeleted = { name: deletedName.toLowerCase(), at: Date.now() };
      localStorage.removeItem(courseStorageKey(state.courseId));
      state.username = "";
      state.drafts = {};
      state.status = {};
      state.results = {};
      state.history = {};
      el("user-display").textContent = "Guest";
      persist();
      updateProgress();
      renderCategories();
      renderList();
      if (state.activeId) selectQuestion(state.activeId);
      deleteModal.close();
      el("login-username").value = "";
      el("login-error").textContent = `已永久删除账号 "${deletedName}"。请输入其他账号登录。`;
      el("login-error").hidden = false;
      loginModal.showModal();
      setTimeout(() => {
        el("login-username").value = "";
        el("login-username").focus();
      }, 120);
    } catch (err) {
      deleteError.textContent = err.message || "Delete failed.";
      deleteError.hidden = false;
    }
  });

  el("login-form").addEventListener("submit", async (e) => {
    e.preventDefault();
    const uname = el("login-username").value.trim();
    if (
      uname &&
      state.lastDeleted.name &&
      uname.toLowerCase() === state.lastDeleted.name &&
      Date.now() - state.lastDeleted.at < 30000
    ) {
      if (!confirm(`账号 "${uname}" 刚刚被删除，确定要重新创建吗？`)) {
        el("login-username").value = "";
        return;
      }
    }
    const ok = await performLogin(uname);
    if (ok) {
      state.lastDeleted = { name: "", at: 0 };
      loginModal.close();
    }
  });
}

async function loadCourse(courseId) {
  state.courseId = courseId;
  loadPersisted(courseId);

  const res = await fetch(`/api/questions?course=${encodeURIComponent(courseId)}`);
  const data = await res.json();
  state.courseMeta = data.course || null;
  state.questions = data.questions || [];
  if (state.courseMeta) {
    el("brand-title").textContent = state.courseMeta.code + " Mock Exam Lab";
    el("brand-sub").textContent = state.courseMeta.subtitle + " · " + state.questions.length + " questions";
    el("exam-module").textContent = state.courseMeta.examHeader || state.courseMeta.code;
    el("exam-uni").textContent = "UNNC · " + state.courseMeta.title.replace(/^[^·]+·\s*/, "");
    document.title = state.courseMeta.code + " " + state.courseMeta.shortName + " Mock Exam";
  }

  const covBody = el("coverage-tbody");
  covBody.replaceChildren();
  for (const q of state.questions) {
    const tr = document.createElement("tr");
    const jump = document.createElement("button");
    jump.className = "btn-ghost btn-sm";
    jump.textContent = q.code;
    jump.addEventListener("click", () => {
      el("coverage-modal").close();
      state.category = q.category;
      state.difficulty = "";
      el("diff-filter").value = "";
      renderCategories();
      selectQuestion(q.id);
      el("question-list").querySelector(".active")?.scrollIntoView({block: "nearest"});
    });
    tr.insertCell().append(jump);
    tr.insertCell().textContent = q.topic;
    tr.insertCell().textContent = q.source;
    covBody.appendChild(tr);
  }

  el("diff-filter").value = state.difficulty;
  renderCategories();
  updateProgress();
  if (state.questions.length) {
    const startId =
      state.activeId && state.questions.some((q) => q.id === state.activeId)
        ? state.activeId
        : state.questions[0].id;
    selectQuestion(startId);
  }

  if (state.username) {
    el("user-display").textContent = state.username;
    await performLogin(state.username);
  } else {
    el("login-modal").showModal();
  }
}

const THEME_KEY = "mock_exam_theme_v1";

function applyTheme(mode) {
  const m = mode === "light" || mode === "dark" ? mode : "system";
  const prefersDark =
    window.matchMedia && window.matchMedia("(prefers-color-scheme: dark)").matches;
  const resolved = m === "system" ? (prefersDark ? "dark" : "light") : m;
  document.documentElement.dataset.theme = resolved;
  document.documentElement.dataset.themeMode = m;
  try {
    localStorage.setItem(THEME_KEY, m);
  } catch (_) {}
  const sel = el("theme-select");
  if (sel && sel.value !== m) sel.value = m;
}

function initTheme() {
  const saved = localStorage.getItem(THEME_KEY) || "system";
  applyTheme(saved);
  const sel = el("theme-select");
  if (sel) {
    sel.value = saved === "light" || saved === "dark" ? saved : "system";
    sel.addEventListener("change", () => applyTheme(sel.value));
  }
  if (window.matchMedia) {
    const mq = window.matchMedia("(prefers-color-scheme: dark)");
    const onSystemChange = () => {
      if ((localStorage.getItem(THEME_KEY) || "system") === "system") {
        applyTheme("system");
      }
    };
    if (mq.addEventListener) mq.addEventListener("change", onSystemChange);
    else if (mq.addListener) mq.addListener(onSystemChange);
  }
}

async function init() {
  initTheme();
  initEvents();

  const savedCourse = localStorage.getItem(COURSE_KEY);
  const cRes = await fetch("/api/courses");
  const cData = await cRes.json();
  state.courses = cData.courses || [];
  const defaultCourse = cData.defaultCourse || "comp1048";
  const initialCourse =
    savedCourse && state.courses.some((c) => c.id === savedCourse)
      ? savedCourse
      : defaultCourse;

  const sel = el("course-select");
  sel.innerHTML = "";
  for (const c of state.courses) {
    const opt = document.createElement("option");
    opt.value = c.id;
    opt.textContent = `${c.code} ${c.shortName}`;
    sel.appendChild(opt);
  }
  sel.value = initialCourse;
  sel.addEventListener("change", () => loadCourse(sel.value));

  await loadCourse(initialCourse);
}

init();
