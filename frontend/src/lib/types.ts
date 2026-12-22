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
  pattern: string;
  favourite: boolean;
  status: ExerciseStatus;
  /** The shortest timed test that was solved. */
  bestTimeSeconds: number | null;
};

export type Source = {
  name: string;
  url: string;
  license: string;
  originalSource: string | null;
  originalSourceUrl: string | null;
};

/** One line of a script. `expected` is left out when the value is not checked, because null means None. */
export type ScriptStep = { run: string; expected?: unknown; error?: { type: string; message: string | null } | null };
export type ValueCase = { args: Record<string, unknown>; expected: unknown; function: string | null };
export type SampleCase = ValueCase | { script: ScriptStep[] };

export type ExerciseDetail = ExerciseSummary & {
  prompt: string;
  examples: { input: string; output: string; explanation: string | null }[];
  constraints: string[];
  entrypoint: string;
  starter: string;
  samples: SampleCase[];
  draft: string | null;
  source: Source | null;
};

export type RunError = { type: string; message: string; line: number | null; traceback: string };
export type StepResult = ScriptStep & { status: CaseStatus; actual: unknown; raised: RunError | null };

/** A script case has `steps`; any other case calls `function` with `args`. */
export type SampleResult = {
  index: number;
  status: CaseStatus;
  function: string | null;
  args: Record<string, unknown>;
  steps: StepResult[] | null;
  expected: unknown;
  actual: unknown;
  error: RunError | null;
  stdout: string;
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

/** One page of the history. `nextBefore` asks for the next one, and is null on the last. */
export type AttemptPage = { items: AttemptSummary[]; nextBefore: number | null };

export type AttemptDetail = AttemptSummary & {
  code: string;
  sampleResults: SampleResult[];
  hiddenSummary: HiddenSummary | null;
  syntaxError: { message: string; line: number | null; column: number | null } | null;
  /** How long the timed test took, only in the answer to the submit that solved one. */
  timedSeconds: number | null;
};

/** A timed test that is still running. */
export type TimedRun = { slug: string; title: string; timeLimitSeconds: number; remainingMs: number };

export type Progress = {
  solvedByDifficulty: Record<Difficulty, number>;
  totalByDifficulty: Record<Difficulty, number>;
  submits: number;
  streakDays: number;
};

export type RunnerStatus = { available: boolean; reason: string | null };

export type TutorStatus = { enabled: boolean };
export type TutorAction = "hint" | "review" | "mock" | "chat" | "solution";
export type TutorMessage = { id: number; role: "user" | "assistant"; action: TutorAction; content: string; createdAt: string };

export type CourseExercise = { slug: string; title: string; difficulty: Difficulty; status: ExerciseStatus };
export type CourseChapter = { pattern: string; title: string; lesson: string; exercises: CourseExercise[]; solved: number };
export type Course = { chapters: CourseChapter[]; next: CourseExercise | null };

export type Tone = "plain" | "grey" | "blue" | "green" | "red" | "amber";
export type DryRunCell = { text: string; tone: Tone; strike: boolean; note: string };
/** A box of a graph. Its place is counted in boxes. */
export type DryRunNode = DryRunCell & { x: number; y: number };
/** A line between two boxes, given by their positions in the list. */
export type DryRunEdge = { start: number; end: number; label: string; tone: Tone; arrow: boolean };
export type DryRunFigure =
  | { type: "row"; label: string; cells: DryRunCell[]; joiner: string; result: DryRunCell[] }
  | { type: "grid"; label: string; rows: DryRunCell[][] }
  | { type: "tree"; label: string; nodes: (DryRunCell | null)[] }
  | { type: "graph"; label: string; nodes: DryRunNode[]; edges: DryRunEdge[] }
  | { type: "table"; columns: string[]; rows: string[][] }
  | { type: "text" | "code"; text: string }
  | { type: "legend"; cells: DryRunCell[] };
/** The solution drawn step by step on one sample case. */
export type DryRun = { sections: { title: string; code: string | null; figures: DryRunFigure[] }[] };
