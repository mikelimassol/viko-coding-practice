/** The API's JSON shapes (backend/api/schemas.py and backend/services/models.py). */

export type Difficulty = "easy" | "medium" | "hard";
export type ExerciseStatus = "solved" | "attempted" | "not_started";
export type Kind = "run" | "submit";
export type Verdict =
  | "accepted"
  | "wrong_answer"
  | "runtime_error"
  | "timeout"
  | "memory_exceeded"
  | "syntax_error"
  | "runner_error";
export type CaseStatus = "passed" | "wrong_answer" | "runtime_error" | "timeout" | "memory_exceeded" | "not_run";

export type ExerciseSummary = {
  slug: string;
  title: string;
  difficulty: Difficulty;
  topics: string[];
  pattern: string | null;
  status: ExerciseStatus;
};

export type Source = {
  name: string;
  url: string;
  license: string;
  originalSource: string | null;
  originalSourceUrl: string | null;
};

export type SampleCase = { args: Record<string, unknown>; expected: unknown; function: string | null };

export type ExerciseDetail = ExerciseSummary & {
  prompt: string;
  examples: { input: string; output: string; explanation: string | null }[];
  constraints: string[];
  entrypoint: string;
  starter: string;
  samples: SampleCase[];
  draft: string | null;
  source: Source | null;
  timeLimitMs: number;
};

export type SampleResult = {
  index: number;
  status: CaseStatus;
  function: string;
  args: Record<string, unknown>;
  expected: unknown;
  actual: unknown;
  error: { type: string; message: string; line: number | null; traceback: string } | null;
  stdout: string;
  durationMs: number | null;
};

export type HiddenSummary = {
  total: number;
  passed: number;
  failed: number;
  errors: number;
  timeouts: number;
  notRun: number;
  firstFailure: number | null;
};

export type AttemptSummary = {
  id: number;
  slug: string;
  title: string;
  difficulty: Difficulty;
  kind: Kind;
  verdict: Verdict;
  passedCount: number;
  totalCount: number;
  durationMs: number;
  createdAt: string;
};

export type AttemptDetail = AttemptSummary & {
  code: string;
  sampleResults: SampleResult[];
  hiddenSummary: HiddenSummary | null;
  syntaxError: { message: string; line: number | null; column: number | null } | null;
};

export type RunnerStatus = { available: boolean; reason: string | null };
