"use client";

import Link from "next/link";
import { useState } from "react";
import { VERDICTS } from "@/lib/labels";
import type { ExerciseSummary, Kind, Verdict } from "@/lib/types";
import { useApi } from "@/lib/use-api";
import { useAttempts } from "@/lib/use-attempts";
import { useUrlFilters } from "@/lib/use-url-filters";
import { AttemptView } from "./attempt-view";
import { Select } from "./fields";
import { LoadMore } from "./load-more";
import { ProgressSummary } from "./progress-summary";
import { SubmissionsTable } from "./submissions-table";
import { Button, ErrorMessage } from "./ui";

/** An empty `kind` shows submits, which is what most visits are for. */
type Filters = { slug: string; verdict: string; kind: "" | "run" | "all" };

const NO_FILTERS: Filters = { slug: "", verdict: "", kind: "" };
const ATTEMPT_VERDICTS: Verdict[] = [
  "accepted",
  "wrong_answer",
  "runtime_error",
  "timeout",
  "memory_exceeded",
  "syntax_error",
  "runner_error",
];
const API_KINDS: Record<Filters["kind"], Kind | undefined> = { "": "submit", run: "run", all: undefined };

function parse(search: string): Filters {
  const params = new URLSearchParams(search);
  const verdict = params.get("verdict") ?? "";
  const kind = params.get("kind");
  return {
    slug: params.get("slug") ?? "",
    verdict: ATTEMPT_VERDICTS.some((known) => known === verdict) ? verdict : "",
    kind: kind === "run" || kind === "all" ? kind : "",
  };
}

function serialise(filters: Filters): string {
  return new URLSearchParams(Object.entries(filters).filter(([, value]) => value)).toString();
}

/** Every attempt at every problem, with a summary of the progress so far. */
export function Submissions() {
  const [filters, change] = useUrlFilters({ none: NO_FILTERS, parse, serialise });
  const [openId, setOpenId] = useState<number | null>(null);
  // Going back puts the focus on the attempt that was open.
  const [lastId, setLastId] = useState<number | null>(null);
  const { data: exercises } = useApi<{ items: ExerciseSummary[] }>("/api/exercises");
  const attempts = useAttempts({ slug: filters.slug, verdict: filters.verdict, kind: API_KINDS[filters.kind] });
  const { items, error } = attempts;

  if (openId !== null) {
    return (
      <AttemptView
        id={openId}
        backLabel="Back to submissions"
        onBack={() => setOpenId(null)}
        heading={({ title }) => <h1 className="text-2xl font-semibold tracking-tight">{title}</h1>}
        actions={({ slug }) => (
          <Link href={`/problem/?slug=${slug}`} className="text-accent underline">
            Open in workspace
          </Link>
        )}
      />
    );
  }

  // Only problems with attempts, and the one in the URL, so the list always shows its choice.
  const problems = (exercises?.items ?? [])
    .filter(({ slug, status }) => status !== "not_started" || slug === filters.slug)
    .map(({ slug, title }): [string, string] => [slug, title])
    .sort(([, a], [, b]) => a.localeCompare(b));
  if (filters.slug && !problems.some(([slug]) => slug === filters.slug)) problems.push([filters.slug, filters.slug]);
  const filtered = serialise(filters) !== "";

  return (
    <>
      <h1 className="text-2xl font-semibold tracking-tight">Submissions</h1>
      <div className="mt-6">
        <ProgressSummary />
      </div>
      <div className="mt-6 flex flex-wrap items-end gap-4">
        <Select label="Problem" value={filters.slug} options={problems} onChange={(slug) => change({ slug })} />
        <Select
          label="Verdict"
          value={filters.verdict}
          options={ATTEMPT_VERDICTS.map((verdict) => [verdict, VERDICTS[verdict]])}
          onChange={(verdict) => change({ verdict })}
        />
        <Select
          label="Show"
          value={filters.kind}
          first="Submits"
          options={[
            ["run", "Runs"],
            ["all", "Submits and runs"],
          ]}
          onChange={(kind) => change({ kind: kind as Filters["kind"] })}
        />
      </div>
      <div className="mt-6">
        {error && <ErrorMessage>{error.message}</ErrorMessage>}
        {!items && !error && <p className="text-muted">Loading submissions…</p>}
        {items?.length === 0 &&
          (filtered ? (
            <div className="space-y-3">
              <p>No attempts match these filters.</p>
              <Button onClick={() => change(NO_FILTERS)}>Clear filters</Button>
            </div>
          ) : (
            <p>No submits yet. Submit a solution to a problem and it shows up here.</p>
          ))}
        {items && items.length > 0 && (
          <SubmissionsTable
            items={items}
            focusId={lastId}
            onOpen={(id) => {
              setOpenId(id);
              setLastId(id);
            }}
          />
        )}
        <LoadMore attempts={attempts} />
      </div>
    </>
  );
}
