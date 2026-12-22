"use client";

import { useState, type FormEvent } from "react";
import { ApiError } from "@/lib/api";
import { DIFFICULTIES, RECOMMENDED_MINUTES } from "@/lib/labels";
import type { Difficulty } from "@/lib/types";
import { Dialog, DialogActions } from "./dialog";
import { Button, ErrorMessage } from "./ui";

const MAX_MINUTES = 240;

type Props = {
  difficulty: Difficulty;
  /** Whether there is code that starting over would replace. */
  replacesCode: boolean;
  onStart: (minutes: number) => Promise<void>;
  onClose: () => void;
};

/** Asks for the time limit, and says what starting a test does. */
export function StartTestDialog({ difficulty, replacesCode, onStart, onClose }: Props) {
  const recommended = RECOMMENDED_MINUTES[difficulty];
  const [minutes, setMinutes] = useState(String(recommended));
  const [error, setError] = useState<string | null>(null);
  const [starting, setStarting] = useState(false);

  async function start(event: FormEvent) {
    event.preventDefault();
    if (starting) return;
    const limit = Number(minutes);
    if (!Number.isInteger(limit) || limit < 1 || limit > MAX_MINUTES) {
      return setError(`Enter a whole number of minutes from 1 to ${MAX_MINUTES}.`);
    }
    setStarting(true);
    try {
      await onStart(limit);
      onClose();
    } catch (failure) {
      setError(failure instanceof ApiError ? failure.message : "Something went wrong. Try again.");
      setStarting(false);
    }
  }

  return (
    <Dialog title="Start a timed test" onClose={onClose}>
      <form onSubmit={start} noValidate className="mt-2 space-y-4">
        <p>
          Solve the problem on your own before the time runs out. Show solution is hidden until the test ends.
          {replacesCode && " Your code is replaced with the starter code."}
        </p>
        <label className="block text-sm font-semibold">
          Time limit in minutes
          <input
            type="number"
            inputMode="numeric"
            min={1}
            max={MAX_MINUTES}
            autoFocus
            value={minutes}
            onChange={(event) => setMinutes(event.target.value)}
            className="mt-1 block w-28 rounded-lg border border-control bg-surface px-3 py-2 font-normal"
          />
        </label>
        <p className="text-sm text-muted">
          Recommended for {DIFFICULTIES[difficulty].toLowerCase()} problems: {recommended} minutes.
        </p>
        {error && <ErrorMessage>{error}</ErrorMessage>}
        <DialogActions>
          <Button onClick={onClose}>Cancel</Button>
          <Button type="submit" variant="primary" disabled={starting}>
            {replacesCode ? "Replace my code and start" : "Start"}
          </Button>
        </DialogActions>
      </form>
    </Dialog>
  );
}
