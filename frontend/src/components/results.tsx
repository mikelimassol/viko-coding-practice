import type { ComponentProps } from "react";
import { callText, errorText, position, python } from "@/lib/format";
import { VERDICTS } from "@/lib/labels";
import type { AttemptDetail, HiddenSummary, SampleResult } from "@/lib/types";
import { Script } from "./script";
import { VerdictBadge, verdictTone } from "./ui";

/** What a Run or Submit found: one just judged, or a stored attempt. */
export function Results({ attempt }: { attempt: AttemptDetail }) {
  const { verdict, kind, durationMs, syntaxError, sampleResults, hiddenSummary } = attempt;
  return (
    <div className="space-y-4">
      <div className={`rounded-lg px-4 py-3 ${verdictTone(verdict)}`}>
        <strong className="text-lg">{VERDICTS[verdict]}</strong>
        <span className="ml-3 text-sm">
          {passedText(attempt)} in {durationMs} ms
        </span>
      </div>
      {kind === "run" && verdict === "accepted" && (
        <p className="text-sm text-muted">The sample cases pass. Submit to check the hidden cases too.</p>
      )}
      {verdict === "runner_error" && (
        <p className="text-sm">The runner returned output that could not be read. Run the code again.</p>
      )}
      {syntaxError && (
        <p className="font-mono text-sm text-error">
          {syntaxError.message}
          {position(syntaxError.line, syntaxError.column)}
        </p>
      )}
      {sampleResults.map((result) => (
        <SampleCaseResult key={result.index} result={result} />
      ))}
      {hiddenSummary && <HiddenCases summary={hiddenSummary} />}
    </div>
  );
}

export function passedText({ passedCount, totalCount }: AttemptDetail): string {
  return `${passedCount} of ${totalCount} cases passed`;
}

function SampleCaseResult({ result }: { result: SampleResult }) {
  const { status, steps, stdout } = result;
  const error = result.error ?? firstRaised(result);
  const failed = status !== "passed" && status !== "not_run";
  return (
    <details open={failed} className="rounded-xl border border-line bg-surface shadow-xs">
      <summary className="flex cursor-pointer items-center justify-between gap-3 px-3 py-2 text-sm">
        <span className="font-semibold">Sample {result.index + 1}</span>
        <VerdictBadge verdict={status} />
      </summary>
      <dl className="space-y-3 border-t border-line p-3">
        {steps ? <ScriptOutput steps={steps} /> : <CallOutput result={result} />}
        {result.error && <Output label="Error" text={errorText(result.error)} />}
        {error?.traceback && <Output label="Traceback" text={error.traceback} />}
        {stdout && <Output label="Printed" text={stdout} />}
      </dl>
    </details>
  );
}

/** The exception behind a failing script, whose traceback is shown under the script. */
function firstRaised({ steps }: SampleResult) {
  return steps?.find((step) => step.status !== "passed")?.raised ?? null;
}

function CallOutput({ result }: { result: SampleResult }) {
  const { status, args, expected, actual } = result;
  return (
    <>
      <Output label="Call" text={callText(result.function ?? "", args)} />
      <Output label="Expected" text={python(expected)} />
      {(status === "passed" || status === "wrong_answer") && <Output label="Returned" text={python(actual)} />}
    </>
  );
}

export function ScriptOutput({ steps }: ComponentProps<typeof Script>) {
  return (
    <div>
      <dt className="text-sm text-muted">Test</dt>
      <dd>
        <Script steps={steps} />
      </dd>
    </div>
  );
}

export function Output({ label, text }: { label: string; text: string }) {
  return (
    <div>
      <dt className="text-sm text-muted">{label}</dt>
      <dd>
        <pre className="max-h-64 overflow-auto rounded-lg bg-canvas px-2 py-1 text-sm whitespace-pre-wrap [overflow-wrap:anywhere]">
          {text}
        </pre>
      </dd>
    </div>
  );
}

function HiddenCases({ summary }: { summary: HiddenSummary }) {
  const counts = [
    [summary.failed, summary.failed === 1 ? "wrong answer" : "wrong answers"],
    [summary.errors, summary.errors === 1 ? "error" : "errors"],
    [summary.timeouts, "timed out"],
    [summary.notRun, "not run"],
  ] as const;
  const problems = counts.filter(([count]) => count > 0).map(([count, label]) => `${count} ${label}`);
  return (
    <div className="rounded-xl border border-line bg-surface shadow-xs px-3 py-2 text-sm">
      <p className="font-semibold">
        {summary.passed} of {summary.total} hidden cases passed
      </p>
      {problems.length > 0 && (
        <p className="mt-1 text-muted">
          {problems.join(", ")}.
          {summary.firstFailure !== null && ` The first failure is hidden case ${summary.firstFailure}.`}
        </p>
      )}
    </div>
  );
}
