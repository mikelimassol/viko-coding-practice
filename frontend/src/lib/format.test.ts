import { expect, test } from "vitest";
import { callText, clockTime, python, timeAgo, stepText } from "./format";

test.each([
  [null, "None"],
  [true, "True"],
  [[1, "a", false], "[1, 'a', False]"],
  [{ a: 1, b: [null] }, "{'a': 1, 'b': [None]}"],
  ["it's", `"it's"`],
  [`it's "x"`, `'it\\'s "x"'`],
  ["a\n\t\\", "'a\\n\\t\\\\'"],
  ["\u0000", "'\\x00'"],
  [{ __repr__: "<object>" }, "<object>"],
  [{ $list: [1, "a", 3] }, "1 → 'a' → 3"],
  [{ $list: [1] }, "1 → None"],
  [{ $list: [] }, "None"],
  [{ $list: [3, 0, 2], $cycleAt: 1 }, "3 → 0 → 2 → (back to node 2)"],
  [[{ $list: [1, 4] }, { $list: [2, 3] }], "[1 → 4, 2 → 3]"],
  [{ $tree: [1, null, 2] }, "tree [1, None, 2]"],
  [{ $tree: [] }, "None"],
  // What a user returns can have any shape.
  [{ $list: 5 }, "{'$list': 5}"],
  [{ $tree: null }, "{'$tree': None}"],
])("writes %j as Python", (value, text) => expect(python(value)).toBe(text));

test("writes a case as a call, in signature order", () => {
  expect(callText("find", { search_list: [1, 2], value: 2 })).toBe("find([1, 2], 2)");
});

test.each([
  [5, "just now"],
  [60, "1 minute ago"],
  [7200, "2 hours ago"],
  [86400 * 3, "3 days ago"],
])("%d seconds ago", (seconds, text) => {
  const now = Date.parse("2026-12-18T12:00:00Z");
  expect(timeAgo(new Date(now - seconds * 1000).toISOString(), now)).toBe(text);
});

test("writes a script step with what it should give", () => {
  expect(stepText({ run: "lst.push(1)" })).toBe("lst.push(1)");
  expect(stepText({ run: "lst.pop()", expected: 1 })).toBe("lst.pop()  # expected 1");
  expect(stepText({ run: "lst.head()", expected: null })).toBe("lst.head()  # expected None");
  expect(stepText({ run: "lst.pop()", error: { type: "IndexError", message: "List is empty" } })).toBe(
    "lst.pop()  # raises IndexError('List is empty')",
  );
  expect(stepText({ run: "game.roll(11)", error: { type: "Exception", message: null } })).toBe(
    "game.roll(11)  # raises any exception",
  );
  expect(stepText({ run: "a.b()", error: { type: "KeyError", message: null } })).toBe("a.b()  # raises KeyError");
});

test.each([
  [0, "0:00"],
  [65, "1:05"],
  [3599, "59:59"],
  [3600, "1:00:00"],
  [7325, "2:02:05"],
])("writes %d seconds as a clock", (seconds, text) => expect(clockTime(seconds)).toBe(text));
