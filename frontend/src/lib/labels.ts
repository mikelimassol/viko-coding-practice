import type { CaseStatus, Difficulty, ExerciseStatus, Kind, Verdict } from "./types";

export const DIFFICULTIES: Record<Difficulty, string> = { easy: "Easy", medium: "Medium", hard: "Hard" };

/** How long a timed test should take, in minutes. */
export const RECOMMENDED_MINUTES: Record<Difficulty, number> = { easy: 15, medium: 25, hard: 40 };

export const STATUSES: Record<ExerciseStatus, string> = {
  solved: "Solved",
  attempted: "Attempted",
  not_started: "Not started",
};

export const KINDS: Record<Kind, string> = { run: "Run", submit: "Submit" };

export const VERDICTS: Record<Verdict | CaseStatus, string> = {
  accepted: "Accepted",
  passed: "Passed",
  wrong_answer: "Wrong answer",
  runtime_error: "Runtime error",
  timeout: "Time limit exceeded",
  memory_exceeded: "Memory limit exceeded",
  syntax_error: "Syntax error",
  runner_error: "Runner error",
  not_run: "Not run",
};

/** Every pattern, in the order they are usually studied (PLAN.md §4). */
export const PATTERNS: Record<string, string> = {
  "arrays-hashing": "Arrays & hashing",
  "two-pointers": "Two pointers",
  "sliding-window": "Sliding window",
  stack: "Stack",
  "binary-search": "Binary search",
  "linked-lists": "Linked lists",
  trees: "Trees",
  tries: "Tries",
  heaps: "Heaps",
  backtracking: "Backtracking",
  graphs: "Graphs",
  "advanced-graphs": "Advanced graphs",
  "dp-1d": "1-D dynamic programming",
  "dp-2d": "2-D dynamic programming",
  greedy: "Greedy",
  intervals: "Intervals",
  "math-geometry": "Math & geometry",
  "bit-manipulation": "Bit manipulation",
};

/** "dynamic-programming" as "Dynamic programming". */
export function topicLabel(topic: string): string {
  const text = topic.replaceAll("-", " ");
  return text.charAt(0).toUpperCase() + text.slice(1);
}
