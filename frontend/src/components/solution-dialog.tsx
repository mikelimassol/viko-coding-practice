"use client";

import { useState } from "react";
import { useApi } from "@/lib/use-api";
import { CodeEditor } from "./code-editor";
import { CopyButton } from "./copy-button";
import { Dialog, DialogActions } from "./dialog";
import { Prose } from "./prose";
import { Button, ErrorMessage } from "./ui";

/** Shows the reference solution and how it works, but only after a confirm step. */
export function SolutionDialog({ slug, onClose }: { slug: string; onClose: () => void }) {
  const [confirmed, setConfirmed] = useState(false);
  const { data, error } = useApi<{ code: string; explanation: string | null }>(confirmed ? `/api/exercises/${slug}/solution` : null);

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
        <div className="mt-4 grid max-h-[70vh] gap-6 overflow-auto lg:grid-cols-2 lg:overflow-visible">
          <div className="min-w-0 overflow-auto rounded-md border border-line lg:max-h-[70vh]">
            <CodeEditor value={data.code} />
          </div>
          {data.explanation && (
            <section aria-label="Explanation" tabIndex={0} className="min-w-0 pr-2 lg:max-h-[70vh] lg:overflow-auto">
              <Prose>{data.explanation}</Prose>
            </section>
          )}
        </div>
      )}
      <DialogActions>
        {data && <CopyButton text={data.code} />}
        <Button onClick={onClose}>Close</Button>
      </DialogActions>
    </Dialog>
  );
}
