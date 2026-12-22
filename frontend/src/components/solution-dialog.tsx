"use client";

import { useState } from "react";
import type { DryRun, ExerciseDetail } from "@/lib/types";
import { useApi } from "@/lib/use-api";
import { CodeEditor } from "./code-editor";
import { CopyButton } from "./copy-button";
import { Dialog, DialogActions } from "./dialog";
import { DryRuns } from "./dry-runs";
import { Prose } from "./prose";
import { Switcher } from "./switcher";
import { Button, ErrorMessage } from "./ui";

type Solution = { code: string; explanation: string; dryRuns: DryRun[] };
type View = "Dry run" | "Explanation";

/** Shows the reference solution and how it works, but only after a confirm step. */
export function SolutionDialog({ exercise, onClose }: { exercise: ExerciseDetail; onClose: () => void }) {
  const [confirmed, setConfirmed] = useState(false);
  const [chosen, setChosen] = useState<View>("Dry run");
  const { data, error } = useApi<Solution>(confirmed ? `/api/exercises/${exercise.slug}/solution` : null);
  const hasDryRuns = data !== undefined && data.dryRuns.length > 0;
  const view = hasDryRuns ? chosen : "Explanation";

  if (!confirmed) {
    return (
      <Dialog title="Show the solution?" onClose={onClose}>
        <p className="mt-2">You will see a complete answer to this problem. Your own code stays as it is.</p>
        <DialogActions>
          <Button onClick={onClose}>Cancel</Button>
          <Button variant="primary" onClick={() => setConfirmed(true)}>
            Show solution
          </Button>
        </DialogActions>
      </Dialog>
    );
  }
  return (
    <Dialog title="Solution" wide onClose={onClose}>
      {error && <ErrorMessage>{error.message}</ErrorMessage>}
      {!data && !error && <p className="mt-4 text-muted">Loading solution…</p>}
      {data && (
        <div className="mt-4 grid max-h-[70vh] gap-6 overflow-auto lg:grid-cols-[2fr_3fr] lg:overflow-visible">
          <div className="min-w-0 overflow-auto rounded-lg border border-line lg:max-h-[70vh]">
            <CodeEditor value={data.code} />
          </div>
          <div className="flex min-w-0 flex-col gap-3 lg:max-h-[70vh]">
            {hasDryRuns && <Switcher label="Show" options={["Dry run", "Explanation"]} current={view} onChange={setChosen} />}
            <section key={view} aria-label={view} tabIndex={0} className="min-h-0 pr-2 lg:overflow-auto">
              {view === "Dry run" ? (
                <DryRuns exercise={exercise} dryRuns={data.dryRuns} />
              ) : (
                <Prose>{data.explanation}</Prose>
              )}
            </section>
          </div>
        </div>
      )}
      <DialogActions>
        {data && <CopyButton text={data.code} />}
        <Button onClick={onClose}>Close</Button>
      </DialogActions>
    </Dialog>
  );
}
