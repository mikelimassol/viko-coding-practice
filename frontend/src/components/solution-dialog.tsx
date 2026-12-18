"use client";

import { useState } from "react";
import { useApi } from "@/lib/use-api";
import { CodeEditor } from "./code-editor";
import { CopyButton } from "./copy-button";
import { Dialog, DialogActions } from "./dialog";
import { Button, ErrorMessage } from "./ui";

/** Shows the reference solution, but only after a confirm step. */
export function SolutionDialog({ slug, onClose }: { slug: string; onClose: () => void }) {
  const [confirmed, setConfirmed] = useState(false);
  const { data, error } = useApi<{ code: string }>(confirmed ? `/api/exercises/${slug}/solution` : null);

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
    <Dialog title="Solution" onClose={onClose}>
      <div className="mt-4 max-h-[60vh] overflow-auto rounded-md border border-line">
        {error && <ErrorMessage>{error.message}</ErrorMessage>}
        {data && <CodeEditor value={data.code} />}
        {!data && !error && <p className="p-3 text-muted">Loading solution…</p>}
      </div>
      <DialogActions>
        {data && <CopyButton text={data.code} />}
        <Button onClick={onClose}>Close</Button>
      </DialogActions>
    </Dialog>
  );
}
