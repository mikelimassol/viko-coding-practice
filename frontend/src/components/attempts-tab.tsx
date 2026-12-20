"use client";

import { useState } from "react";
import { KINDS } from "@/lib/labels";
import { useAttempts } from "@/lib/use-attempts";
import { AttemptView } from "./attempt-view";
import { Checkbox } from "./fields";
import { LoadMore } from "./load-more";
import { TimeAgo } from "./time-ago";
import { Button, ErrorMessage, VerdictBadge } from "./ui";

type Props = {
  slug: string;
  /** A new version refreshes the list. */
  version: number;
  onLoad: (code: string) => void;
  onCompare: (code: string) => void;
};

/** The attempts at one exercise: submits, and runs too when asked for. */
export function AttemptsTab({ slug, version, onLoad, onCompare }: Props) {
  const [withRuns, setWithRuns] = useState(false);
  const [openId, setOpenId] = useState<number | null>(null);
  // Going back puts the focus on the attempt that was open.
  const [lastId, setLastId] = useState<number | null>(null);
  const attempts = useAttempts({ slug, kind: withRuns ? undefined : "submit" }, version);
  const { items, error } = attempts;

  if (openId !== null) {
    return (
      <AttemptView
        id={openId}
        backLabel="Back to attempts"
        onBack={() => setOpenId(null)}
        actions={({ code }) => (
          <>
            <Button onClick={() => onLoad(code)}>Load into editor</Button>
            <Button onClick={() => onCompare(code)}>Compare with current</Button>
          </>
        )}
      />
    );
  }
  return (
    <>
      <Checkbox label="Include runs" checked={withRuns} onChange={setWithRuns} />
      {error && <ErrorMessage>{error.message}</ErrorMessage>}
      {!items && !error && <p className="text-muted">Loading attempts…</p>}
      {items?.length === 0 && (
        <p className="text-muted">
          {withRuns ? "No attempts yet. Run or submit your code to record one." : "No submits yet. Submit your code to record one."}
        </p>
      )}
      {items && items.length > 0 && (
        <ul className="divide-y divide-line">
          {items.map((item) => (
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
                <span>{KINDS[item.kind]}</span>
                <span className="text-muted">
                  {item.passedCount} of {item.totalCount} passed
                </span>
                <span className="text-muted">{item.durationMs} ms</span>
                <span className="ml-auto text-muted">
                  <TimeAgo timestamp={item.createdAt} />
                </span>
              </button>
            </li>
          ))}
        </ul>
      )}
      <LoadMore attempts={attempts} />
    </>
  );
}
