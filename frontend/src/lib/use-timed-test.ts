import { useCallback, useEffect, useState } from "react";
import { api } from "./api";
import type { TimedRun } from "./types";

/** An open test. `deadline` is on this browser's clock, worked out from the time the server says is left. */
export type TimedTest = { slug: string; title: string; deadline: number; over: boolean };

const fromRun = ({ slug, title, remainingMs }: TimedRun): TimedTest => ({
  slug,
  title,
  deadline: Date.now() + remainingMs,
  over: false,
});

/** A test that the server has just closed because of its limit can look open here for a moment longer. */
const CLOCK_SLACK_MS = 2000;

/**
 * The user's open timed test: undefined while loading, null when there is none. When the
 * limit passes it stays, with `over` set, until `clear`.
 */
export function useTimedTest() {
  const [test, setTest] = useState<TimedTest | null | undefined>(undefined);

  const reload = useCallback(() => {
    api<{ timedRun: TimedRun | null }>("/api/timed-run").then(
      ({ timedRun }) =>
        setTest((before) => {
          if (timedRun) return fromRun(timedRun);
          const ranOut = before && Date.now() >= before.deadline - CLOCK_SLACK_MS;
          return ranOut ? { ...before, over: true } : null;
        }),
      // Practice goes on without the clock if it can't be read.
      () => setTest((before) => before ?? null),
    );
  }, []);
  useEffect(reload, [reload]);

  const deadline = test && !test.over ? test.deadline : null;
  useEffect(() => {
    if (deadline === null) return;
    const timer = setTimeout(
      () => setTest((before) => before && { ...before, over: true }),
      Math.max(0, deadline - Date.now()),
    );
    return () => clearTimeout(timer);
  }, [deadline]);

  async function start(slug: string, minutes: number) {
    const run = await api<TimedRun>(`/api/exercises/${slug}/timed-run`, {
      method: "POST",
      json: { timeLimitSeconds: minutes * 60 },
    });
    setTest(fromRun(run));
  }

  async function end() {
    await api("/api/timed-run/end", { method: "POST" });
    setTest(null);
  }

  const clear = useCallback(() => setTest(null), []);
  return { test, reload, start, end, clear };
}
