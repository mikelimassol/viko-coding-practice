import { expect, test } from "vitest";
import { callText, python, timeAgo } from "./format";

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
