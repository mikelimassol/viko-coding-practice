"use client";

import { useEffect, useState } from "react";
import { clockTime } from "@/lib/format";

/** The time left of a timed test. */
export function Countdown({ deadline }: { deadline: number }) {
  const [now, setNow] = useState(() => Date.now());
  useEffect(() => {
    const timer = setInterval(() => setNow(Date.now()), 250);
    return () => clearInterval(timer);
  }, []);

  const seconds = Math.max(0, Math.ceil((deadline - now) / 1000));
  return (
    <span
      role="timer"
      aria-label="Time left"
      className={`rounded px-2 py-0.5 font-mono font-semibold ${seconds <= 60 ? "bg-error-soft text-error" : "bg-warn-soft text-warn"}`}
    >
      {clockTime(seconds)}
    </span>
  );
}
