"use client";

import { useState } from "react";
import { ApiError } from "@/lib/api";
import { Dialog, DialogActions } from "./dialog";
import { Button, ErrorMessage } from "./ui";

/** Asks before a timed test is given up for help. */
export function GetHelpDialog({ onEnd, onClose }: { onEnd: () => Promise<void>; onClose: () => void }) {
  const [error, setError] = useState<string | null>(null);

  async function end() {
    try {
      await onEnd();
      onClose();
    } catch (failure) {
      setError(failure instanceof ApiError ? failure.message : "Something went wrong. Try again.");
    }
  }

  return (
    <Dialog title="End the test and get help?" onClose={onClose}>
      <p className="mt-2">
        The test is marked as not finished and no time is recorded. Your code stays as it is, and Show solution comes back.
      </p>
      {error && <ErrorMessage>{error}</ErrorMessage>}
      <DialogActions>
        <Button onClick={onClose}>Back to the test</Button>
        <Button variant="primary" onClick={end}>
          End the test
        </Button>
      </DialogActions>
    </Dialog>
  );
}

/** Says that the limit has passed. Closing it goes on with normal practice. */
export function TimeUpDialog({ onClose }: { onClose: () => void }) {
  return (
    <Dialog title="Time is up" onClose={onClose}>
      <p className="mt-2">
        The test is marked as not finished. You can keep going without the clock: your code stays as it is, and Show
        solution comes back.
      </p>
      <DialogActions>
        <Button variant="primary" onClick={onClose}>
          Keep going
        </Button>
      </DialogActions>
    </Dialog>
  );
}
