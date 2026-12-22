"use client";

import { DIFFICULTIES } from "@/lib/labels";
import type { Difficulty, Progress } from "@/lib/types";
import { useApi } from "@/lib/use-api";
import { ErrorMessage } from "./ui";

/** Solved exercises per difficulty, submits and the streak, whose days follow the browser's time zone. */
export function ProgressSummary() {
  const detected = Intl.DateTimeFormat().resolvedOptions().timeZone;
  // What a browser answers when it can't tell; the API knows no such zone.
  const zone = detected === "Etc/Unknown" ? "UTC" : detected;
  const { data, error } = useApi<Progress>(`/api/progress?tz=${encodeURIComponent(zone)}`);

  if (error) return <ErrorMessage>{error.message}</ErrorMessage>;
  if (!data) return <p className="text-muted">Loading progress…</p>;
  const { solvedByDifficulty, totalByDifficulty, submits, streakDays } = data;
  const facts = [
    ...(Object.entries(DIFFICULTIES) as [Difficulty, string][]).map(([difficulty, label]) => [
      `${label} solved`,
      `${solvedByDifficulty[difficulty]} of ${totalByDifficulty[difficulty]}`,
    ]),
    ["Submits", String(submits)],
    ["Streak", streakDays === 1 ? "1 day" : `${streakDays} days`],
  ];
  return (
    <dl aria-label="Progress" className="flex flex-wrap gap-x-10 gap-y-3 rounded-xl border border-line bg-surface shadow-xs px-4 py-3">
      {facts.map(([label, value]) => (
        <div key={label}>
          <dt className="text-sm text-muted">{label}</dt>
          <dd className="text-lg font-semibold">{value}</dd>
        </div>
      ))}
    </dl>
  );
}
