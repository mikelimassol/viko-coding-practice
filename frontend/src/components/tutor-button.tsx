"use client";

import { Dialog, DialogActions } from "./dialog";
import { Button } from "./ui";

type Props = { enabled: boolean; open: boolean; onClick: () => void };

/**
 * Opens and closes the tutor drawer. Without a key it looks switched off, but a click
 * still answers, with the popup that says how to turn it on.
 */
export function TutorButton({ enabled, open, onClick }: Props) {
  return (
    <button
      type="button"
      aria-disabled={!enabled}
      aria-expanded={enabled ? open : undefined}
      aria-controls={enabled ? "tutor-drawer" : undefined}
      title={enabled ? undefined : "AI tutor not configured"}
      onClick={onClick}
      className="rounded-lg border border-control/60 bg-surface px-3 py-1.5 text-sm font-medium whitespace-nowrap shadow-xs transition hover:border-accent aria-disabled:opacity-50 aria-expanded:border-accent aria-expanded:bg-accent-soft"
    >
      AI tutor
    </button>
  );
}

export function TutorOffDialog({ onClose }: { onClose: () => void }) {
  return (
    <Dialog title="AI tutor is not configured" onClose={onClose}>
      <p className="mt-2">
        AI tutor is not configured. Set <code>LLM_API_KEY</code> in <code>.env</code> and restart the app.
      </p>
      <DialogActions>
        <Button variant="primary" onClick={onClose}>
          OK
        </Button>
      </DialogActions>
    </Dialog>
  );
}
