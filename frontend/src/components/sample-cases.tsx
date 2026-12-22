import { callText, python } from "@/lib/format";
import type { ExerciseDetail } from "@/lib/types";
import { Output, ScriptOutput } from "./results";

/** What Run will check, shown until there is a result. */
export function SampleCases({ exercise }: { exercise: ExerciseDetail }) {
  return exercise.samples.map((sample, index) => (
    <div key={index} className="rounded-xl border border-line bg-surface shadow-xs p-3">
      <h2 className="text-sm font-semibold">Sample {index + 1}</h2>
      <dl className="mt-2 space-y-2">
        {"script" in sample ? (
          <ScriptOutput steps={sample.script} />
        ) : (
          <>
            <Output label="Call" text={callText(sample.function ?? exercise.entrypoint, sample.args)} />
            <Output label="Expected" text={python(sample.expected)} />
          </>
        )}
      </dl>
    </div>
  ));
}
