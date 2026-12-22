"use client";

import { useState } from "react";
import { callText, python } from "@/lib/format";
import type { DryRun, ExerciseDetail } from "@/lib/types";
import { CodeSnippet } from "./code-snippet";
import { Figure } from "./dry-run-figure";
import { Output, ScriptOutput } from "./results";
import { Switcher } from "./switcher";

/** The solution at work on each sample case, one case at a time. */
export function DryRuns({ exercise, dryRuns }: { exercise: ExerciseDetail; dryRuns: DryRun[] }) {
  const names = dryRuns.map((_, index) => `Sample ${index + 1}`);
  const [name, setName] = useState(names[0]);
  const index = names.indexOf(name);
  const sample = exercise.samples[index];

  return (
    <div className="space-y-6">
      <Switcher label="Test case" options={names} current={name} onChange={setName} />
      <dl className="space-y-2">
        {"script" in sample ? (
          <ScriptOutput steps={sample.script} />
        ) : (
          <>
            <Output label="Call" text={callText(sample.function ?? exercise.entrypoint, sample.args)} />
            <Output label="Expected" text={python(sample.expected)} />
          </>
        )}
      </dl>
      {dryRuns[index].sections.map(({ title, code, figures }) => (
        <section key={`${name} ${title}`} className="space-y-3">
          <h3 className="font-semibold">{title}</h3>
          {code && <CodeSnippet code={code} />}
          {figures.map((figure, at) => (
            <Figure key={at} figure={figure} />
          ))}
        </section>
      ))}
    </div>
  );
}
