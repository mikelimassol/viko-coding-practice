// @vitest-environment jsdom
import { cleanup, render, screen } from "@testing-library/react";
import { afterEach, expect, test } from "vitest";
import { Results } from "./results";
import { attempt, sample } from "./test-exercise";

afterEach(cleanup);

const cases = () => screen.getAllByRole("group") as HTMLDetailsElement[];

test("shows the verdict and the count", () => {
  render(<Results attempt={attempt()} />);
  expect(screen.getByText("Accepted")).toBeTruthy();
  expect(screen.getByText("2 of 2 cases passed in 6 ms")).toBeTruthy();
});

test("says a passing run only covers the samples", () => {
  const { rerender } = render(<Results attempt={attempt()} />);
  expect(screen.getByText(/Submit to check the hidden cases/)).toBeTruthy();
  rerender(<Results attempt={attempt({ kind: "submit" })} />);
  expect(screen.queryByText(/Submit to check the hidden cases/)).toBeNull();
});

test("opens the failing case and shows what differed and what was printed", () => {
  const wrong = sample({ index: 1, status: "wrong_answer", args: { value: null }, expected: [true], actual: "x", stdout: "hi\n" });
  render(<Results attempt={attempt({ verdict: "wrong_answer", passedCount: 1, sampleResults: [sample(), wrong] })} />);
  expect(cases().map((item) => item.open)).toEqual([false, true]);
  for (const text of ["echo(None)", "[True]", "'x'"]) expect(screen.getByText(text)).toBeTruthy();
  expect(screen.getByText("hi", { exact: false })).toBeTruthy();
});

test("shows an exception with its traceback, and cases that were not run", () => {
  const error = { type: "NameError", message: "name 'x' is not defined", line: 2, traceback: "Traceback: line 2" };
  const results = [
    sample({ status: "runtime_error", actual: null, error }),
    sample({ index: 1, status: "not_run", actual: null }),
  ];
  render(<Results attempt={attempt({ verdict: "runtime_error", passedCount: 0, sampleResults: results })} />);
  expect(screen.getByText("NameError: name 'x' is not defined (line 2)")).toBeTruthy();
  expect(screen.getByText("Traceback: line 2")).toBeTruthy();
  expect(screen.getByText("Not run")).toBeTruthy();
  expect(screen.queryByText("Returned")).toBeNull();
});

test("shows where a syntax error is", () => {
  const syntaxError = { message: "invalid syntax", line: 3, column: 7 };
  render(<Results attempt={attempt({ verdict: "syntax_error", passedCount: 0, syntaxError })} />);
  expect(screen.getByText("invalid syntax (line 3, column 7)")).toBeTruthy();
});

test("summarises the hidden cases by count only", () => {
  const hiddenSummary = { total: 9, passed: 4, failed: 1, errors: 0, timeouts: 1, notRun: 3, firstFailure: 5 };
  render(<Results attempt={attempt({ kind: "submit", verdict: "wrong_answer", hiddenSummary })} />);
  expect(screen.getByText("4 of 9 hidden cases passed")).toBeTruthy();
  expect(screen.getByText("1 wrong answer, 1 timed out, 3 not run. The first failure is hidden case 5.")).toBeTruthy();
});
