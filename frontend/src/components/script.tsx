import { errorText, python, stepText } from "@/lib/format";
import type { ScriptStep, StepResult } from "@/lib/types";

/** A class-based case as lines of Python. With results, the first line that failed is marked. */
export function Script({ steps }: { steps: (ScriptStep | StepResult)[] }) {
  const failed = steps.findIndex((step) => "status" in step && step.status !== "passed" && step.status !== "not_run");
  return (
    <ol className="overflow-hidden rounded-lg bg-canvas py-1 text-sm">
      {steps.map((step, index) => (
        <li
          key={index}
          aria-current={index === failed ? "step" : undefined}
          className={`border-l-4 px-2 ${index === failed ? "border-error bg-surface py-1" : "border-transparent"}`}
        >
          <code className="whitespace-pre-wrap [overflow-wrap:anywhere]">{stepText(step)}</code>
          {index === failed && <p className="mt-1 font-mono text-error">{outcome(step as StepResult)}</p>}
        </li>
      ))}
    </ol>
  );
}

function outcome({ status, error, raised, actual }: StepResult): string {
  if (status === "timeout") return "Ran out of time";
  if (raised) return errorText(raised);
  return error ? "Nothing was raised" : `Returned ${python(actual)}`;
}
