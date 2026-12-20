"use client";

import { DiffView } from "./diff-view";
import { Dialog, DialogActions } from "./dialog";
import { Button } from "./ui";

type Props = { attempt: string; current: string; onClose: () => void };

/** The differences between an attempt's code and the code in the editor. */
export function CompareDialog({ attempt, current, onClose }: Props) {
  return (
    <Dialog wide title="Compare with current" onClose={onClose}>
      <div className="mt-4">
        {attempt === current ? (
          <p>The code in the editor is the same as this attempt.</p>
        ) : (
          <DiffView before={{ label: "This attempt", code: attempt }} after={{ label: "Your current code", code: current }} />
        )}
      </div>
      <DialogActions>
        <Button onClick={onClose}>Close</Button>
      </DialogActions>
    </Dialog>
  );
}
