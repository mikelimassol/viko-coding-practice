"use client";

import type { ReactNode } from "react";
import type { AttemptDetail } from "@/lib/types";
import { useApi } from "@/lib/use-api";
import { CodeEditor } from "./code-editor";
import { Results } from "./results";
import { TimeAgo } from "./time-ago";
import { Button, ErrorMessage } from "./ui";

type Props = {
  id: number;
  backLabel: string;
  onBack: () => void;
  /** What can be done with the attempt, shown above its code. */
  actions: (attempt: AttemptDetail) => ReactNode;
  /** Names the problem, where the page doesn't already. */
  heading?: (attempt: AttemptDetail) => ReactNode;
};

/** One stored attempt, read-only: its results and the code that was judged. */
export function AttemptView({ id, backLabel, onBack, actions, heading }: Props) {
  const { data, error } = useApi<AttemptDetail>(`/api/attempts/${id}`);
  return (
    <div className="space-y-4">
      <Button autoFocus onClick={onBack}>
        {backLabel}
      </Button>
      {error && <ErrorMessage>{error.message}</ErrorMessage>}
      {!data && !error && <p className="text-muted">Loading attempt…</p>}
      {data && (
        <>
          {heading?.(data)}
          <p className="text-sm text-muted">
            {data.kind === "run" ? "Run" : "Submitted"} <TimeAgo timestamp={data.createdAt} />
          </p>
          <Results attempt={data} />
          <div className="flex flex-wrap gap-2">{actions(data)}</div>
          <div className="max-h-96 overflow-auto rounded-md border border-line">
            <CodeEditor value={data.code} />
          </div>
        </>
      )}
    </div>
  );
}
