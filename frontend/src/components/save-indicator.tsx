"use client";

import { useSyncExternalStore } from "react";
import type { DraftSaver } from "@/lib/autosave";
import { Button } from "./ui";

/** Whether the code is saved, and a way to try again when it is not. */
export function SaveIndicator({ saver }: { saver: DraftSaver }) {
  const status = useSyncExternalStore(saver.subscribe, saver.getStatus, saver.getStatus);
  return (
    <div className="flex items-center gap-2 text-sm text-muted">
      <span role="status" className={status === "failed" ? "font-semibold text-error" : undefined}>
        {{ saved: "Saved", saving: "Saving…", failed: "Not saved" }[status]}
      </span>
      {status === "failed" && <Button onClick={() => saver.save()}>Save now</Button>}
    </div>
  );
}
