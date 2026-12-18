"use client";

import { useState } from "react";
import { timeAgo } from "@/lib/format";
import type { AttemptDetail, AttemptSummary } from "@/lib/types";
import { useApi } from "@/lib/use-api";
import { CodeEditor } from "./code-editor";
import { Results } from "./results";
import { Button, ErrorMessage, VerdictBadge } from "./ui";

/** The latest attempts at one exercise; a new `version` refreshes the list. */
export function AttemptsTab({ slug, version }: { slug: string; version: number }) {
  const [openId, setOpenId] = useState<number | null>(null);
  // Going back puts the focus on the attempt that was open.
  const [lastId, setLastId] = useState<number | null>(null);
  const { data, error } = useApi<{ items: AttemptSummary[] }>(`/api/attempts?slug=${slug}&limit=20`, version);

  if (openId !== null) return <Attempt id={openId} onBack={() => setOpenId(null)} />;
  if (error) return <ErrorMessage>{error.message}</ErrorMessage>;
  if (!data) return <p className="text-muted">Loading attempts…</p>;
  if (data.items.length === 0) return <p className="text-muted">No attempts yet. Run or submit your code to record one.</p>;
  return (
    <ul className="divide-y divide-line">
      {data.items.map((item) => (
        <li key={item.id}>
          <button
            type="button"
            autoFocus={item.id === lastId}
            onClick={() => {
              setOpenId(item.id);
              setLastId(item.id);
            }}
            className="flex w-full flex-wrap items-center gap-x-4 gap-y-1 px-2 py-2.5 text-left text-sm hover:bg-canvas"
          >
            <VerdictBadge verdict={item.verdict} />
            <span>{item.kind === "run" ? "Run" : "Submit"}</span>
            <span className="text-muted">
              {item.passedCount} of {item.totalCount} passed
            </span>
            <span className="text-muted">{item.durationMs} ms</span>
            <time dateTime={item.createdAt} title={new Date(item.createdAt).toLocaleString()} className="ml-auto text-muted">
              {timeAgo(item.createdAt)}
            </time>
          </button>
        </li>
      ))}
    </ul>
  );
}

function Attempt({ id, onBack }: { id: number; onBack: () => void }) {
  const { data, error } = useApi<AttemptDetail>(`/api/attempts/${id}`);
  return (
    <div className="space-y-4">
      <Button autoFocus onClick={onBack}>Back to attempts</Button>
      {error && <ErrorMessage>{error.message}</ErrorMessage>}
      {!data && !error && <p className="text-muted">Loading attempt…</p>}
      {data && (
        <>
          <Results attempt={data} />
          <div className="max-h-96 overflow-auto rounded-md border border-line">
            <CodeEditor value={data.code} />
          </div>
        </>
      )}
    </div>
  );
}
