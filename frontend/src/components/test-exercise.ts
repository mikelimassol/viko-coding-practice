import type { AttemptDetail, CaseStatus, ExerciseDetail, SampleResult, StepResult } from "@/lib/types";

/** An exercise and its attempts for component tests. */
export const EXERCISE: ExerciseDetail = {
  slug: "echo",
  title: "Echo",
  difficulty: "easy",
  topics: ["strings"],
  pattern: "arrays-hashing",
  favourite: false,
  status: "not_started",
  bestTimeSeconds: null,
  prompt: "Return the **value**.\n\n| In | Out |\n|---|---|\n| 1 | 1 |",
  examples: [{ input: "echo(1)", output: "1", explanation: null }],
  constraints: [],
  entrypoint: "echo",
  starter: "def echo(value): pass",
  samples: [
    { args: { value: 1 }, expected: 1, function: null },
    { args: { value: "a" }, expected: "a", function: "shout" },
  ],
  draft: null,
  source: {
    name: "Exercism",
    url: "https://example.com/echo",
    license: "MIT",
    originalSource: "Wikipedia",
    originalSourceUrl: null,
  },
};

export const sample = (rest: Partial<SampleResult> = {}): SampleResult => ({
  index: 0,
  status: "passed",
  function: "echo",
  steps: null,
  args: { value: 1 },
  expected: 1,
  actual: 1,
  error: null,
  stdout: "",
  ...rest,
});

/** The result of a script case. */
export const script = (steps: StepResult[], status: CaseStatus): SampleResult =>
  sample({ status, function: null, args: {}, steps, expected: null, actual: null });

export const attempt = (rest: Partial<AttemptDetail> = {}): AttemptDetail => ({
  id: 7,
  slug: "echo",
  title: "Echo",
  difficulty: "easy",
  kind: "run",
  verdict: "accepted",
  passedCount: 2,
  totalCount: 2,
  durationMs: 6,
  createdAt: new Date().toISOString(),
  code: "def echo(value): return value",
  sampleResults: [sample(), sample({ index: 1 })],
  hiddenSummary: null,
  syntaxError: null,
  timedSeconds: null,
  ...rest,
});
