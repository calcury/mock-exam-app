const assert = require("node:assert/strict");
const { readFileSync } = require("node:fs");
const path = require("node:path");
const test = require("node:test");
const vm = require("node:vm");

const source = readFileSync(path.join(__dirname, "static/app.js"), "utf8").replace(/\ninit\(\);\s*$/, "\n");

function createEditor(value, kind = "html") {
  const listeners = new Map();
  const editor = {
    value,
    selectionStart: value.length,
    selectionEnd: value.length,
    selectionDirection: "none",
    scrollTop: 0,
    clientHeight: 100,
    addEventListener(name, handler) { listeners.set(name, handler); },
    setSelectionRange(start, end, direction = "none") {
      this.selectionStart = start;
      this.selectionEnd = end;
      this.selectionDirection = direction;
    },
    setRangeText(text, from, to) { this.value = this.value.slice(0, from) + text + this.value.slice(to); },
  };
  const context = vm.createContext({
    editor,
    kind,
    getComputedStyle: () => ({ lineHeight: "20px", paddingTop: "12px", paddingBottom: "12px" }),
  });
  vm.runInContext(source, context);
  vm.runInContext(`
    state.activeId = "question";
    state.questions = [{id: "question", kind}];
    getHistory("question", editor.value);
    saveEditorDraft = () => {};
    initEditorEvents(editor);
  `, context);

  function press(key, modifiers = {}) {
    let handled = false;
    listeners.get("keydown")({ key, ...modifiers, preventDefault() { handled = true; } });
    return handled;
  }
  return { editor, press };
}

test("indents a backward selection without including the next line and restores it on undo", () => {
  const { editor, press } = createEditor("first\nsecond\nthird");
  editor.setSelectionRange(0, 13, "backward");
  press("Tab");
  assert.equal(editor.value, "  first\n  second\nthird");
  assert.deepEqual([editor.selectionStart, editor.selectionEnd, editor.selectionDirection], [2, 17, "backward"]);
  press("Tab", { shiftKey: true });
  assert.equal(editor.value, "first\nsecond\nthird");
  press("z", { metaKey: true });
  assert.equal(editor.value, "  first\n  second\nthird");
  assert.deepEqual([editor.selectionStart, editor.selectionEnd, editor.selectionDirection], [2, 17, "backward"]);
});

test("enters a Python block, reveals the caret, and backspaces a whole indentation level", () => {
  const prefix = "pass\n".repeat(25);
  const { editor, press } = createEditor(prefix + "if ready:", "flask");
  press("Enter");
  assert.equal(editor.value, prefix + "if ready:\n    ");
  assert.ok(editor.scrollTop > 0);
  press("Backspace");
  assert.equal(editor.value, prefix + "if ready:\n");
  press("z", { ctrlKey: true });
  assert.equal(editor.value, prefix + "if ready:\n    ");
});

test("pairs delimiters, steps over a closer, and lets composition and focus navigation through", () => {
  const { editor, press } = createEditor("print", "flask");
  assert.equal(press("("), true);
  assert.equal(editor.value, "print()");
  assert.equal(editor.selectionStart, 6);
  assert.equal(press(")"), true);
  assert.equal(editor.selectionStart, 7);
  assert.equal(press("Enter", { isComposing: true }), false);
  assert.equal(press("Escape"), false);
  assert.equal(press("Tab"), false);
  assert.equal(createEditor("notes", "short").press("Tab"), false);
});
