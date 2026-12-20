"use client";

import { Dialog, DialogActions } from "./dialog";
import { Button } from "./ui";

type Props = { title: string; message: string; onReplace: () => void; onClose: () => void };

/** Asks before the code in the editor is replaced. */
export function ReplaceCodeDialog({ title, message, onReplace, onClose }: Props) {
  return (
    <Dialog title={title} onClose={onClose}>
      <p className="mt-2">{message}</p>
      <DialogActions>
        <Button onClick={onClose}>Cancel</Button>
        <Button
          variant="primary"
          onClick={() => {
            onReplace();
            onClose();
          }}
        >
          Replace my code
        </Button>
      </DialogActions>
    </Dialog>
  );
}
