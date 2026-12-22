"use client";

import Link from "next/link";
import { clockTime } from "@/lib/format";
import { DIFFICULTIES, PATTERNS, topicLabel } from "@/lib/labels";
import type { ExerciseSummary } from "@/lib/types";
import { useApi } from "@/lib/use-api";
import { useUrlFilters } from "@/lib/use-url-filters";
import { Checkbox, Select } from "./fields";
import { Button, DifficultyLabel, ErrorMessage, FavouriteBadge, StatusBadge } from "./ui";

type Filters = {
  difficulty: string;
  topic: string;
  pattern: string;
  q: string;
  favourites: boolean;
  grouped: boolean;
};

const NO_FILTERS: Filters = { difficulty: "", topic: "", pattern: "", q: "", favourites: false, grouped: false };

function parse(search: string): Filters {
  const params = new URLSearchParams(search);
  const known = (name: string, labels: Record<string, string>) => {
    const value = params.get(name) ?? "";
    return value in labels ? value : "";
  };
  return {
    difficulty: known("difficulty", DIFFICULTIES),
    topic: params.get("topic") ?? "",
    pattern: known("pattern", PATTERNS),
    q: params.get("q") ?? "",
    favourites: params.get("favourites") === "true",
    grouped: params.get("group") === "pattern",
  };
}

function serialise({ favourites, grouped, ...filters }: Filters): string {
  const params = new URLSearchParams(Object.entries(filters).filter(([, value]) => value));
  if (favourites) params.set("favourites", "true");
  if (grouped) params.set("group", "pattern");
  return params.toString();
}

/** The problem list. Filtering happens here, because the whole library is one small answer. */
export function Library() {
  const [filters, change] = useUrlFilters({ storageKey: "library-filters", parse, serialise });
  const { data, error } = useApi<{ items: ExerciseSummary[] }>("/api/exercises");

  if (error) return <ErrorMessage>{error.message}</ErrorMessage>;
  if (!data) return <p className="text-muted">Loading problems…</p>;

  const { items } = data;
  const topics = [...new Set(items.flatMap((item) => item.topics))].sort();
  // Topics come from the data, so one from an old link can only be checked here.
  const topic = topics.includes(filters.topic) ? filters.topic : "";
  const patterns = Object.keys(PATTERNS).filter((pattern) => items.some((item) => item.pattern === pattern));
  // The favourites are a list of their own, so the solved counts follow that switch. The
  // other filters only narrow the view.
  const counted = filters.favourites ? items.filter((item) => item.favourite) : items;
  const shown = counted.filter(
    (item) =>
      (!filters.difficulty || item.difficulty === filters.difficulty) &&
      (!topic || item.topics.includes(topic)) &&
      (!filters.pattern || item.pattern === filters.pattern) &&
      item.title.toLowerCase().includes(filters.q.trim().toLowerCase()),
  );

  // Grouping hides nothing, so it is not something to clear.
  const filtered = serialise({ ...filters, grouped: false }) !== "";

  return (
    <>
      <div className="flex flex-wrap items-baseline justify-between gap-2">
        <h1 className="text-2xl font-semibold tracking-tight">Problems</h1>
        <p className="text-muted">{solvedCount(counted)}</p>
      </div>
      <div className="mt-6 flex flex-wrap items-end gap-4">
        <label className="w-full text-sm font-semibold">
          Search titles
          <input
            type="search"
            value={filters.q}
            onChange={(event) => change({ q: event.target.value })}
            className="mt-1 block w-full rounded-lg border border-control bg-surface px-3 py-2 font-normal"
          />
        </label>
        <Select
          label="Difficulty"
          value={filters.difficulty}
          options={Object.entries(DIFFICULTIES)}
          onChange={(difficulty) => change({ difficulty })}
        />
        <Select
          label="Topic"
          value={topic}
          options={topics.map((option) => [option, topicLabel(option)])}
          onChange={(value) => change({ topic: value })}
        />
        <Select
          label="Pattern"
          value={filters.pattern}
          options={patterns.map((pattern) => [pattern, PATTERNS[pattern]])}
          onChange={(pattern) => change({ pattern })}
        />
        <div className="flex flex-wrap gap-x-4">
          <Checkbox
            label="Interview favourites"
            checked={filters.favourites}
            onChange={(favourites) => change({ favourites })}
          />
          <Checkbox label="Group by pattern" checked={filters.grouped} onChange={(grouped) => change({ grouped })} />
        </div>
      </div>
      <div className="mt-4 flex min-h-10 flex-wrap items-center gap-x-4 gap-y-2">
        <p aria-live="polite" className="text-sm text-muted">
          {shown.length === items.length ? `${items.length} problems` : `${shown.length} of ${items.length} problems`}
        </p>
        {filtered && <Button onClick={() => change({ ...NO_FILTERS, grouped: filters.grouped })}>Clear filters</Button>}
      </div>
      {shown.length === 0 ? (
        <p className="mt-6">No problems match these filters.</p>
      ) : filters.grouped ? (
        <Groups shown={shown} counted={counted} />
      ) : (
        <ProblemTable items={shown} />
      )}
    </>
  );
}

function solvedCount(items: ExerciseSummary[]): string {
  return `${items.filter((item) => item.status === "solved").length} of ${items.length} solved`;
}

/** One table per pattern. Its solved count covers everything in `counted`, even what the filters hide. */
function Groups({ shown, counted }: { shown: ExerciseSummary[]; counted: ExerciseSummary[] }) {
  return Object.entries(PATTERNS).map(([pattern, label]) => {
    const items = shown.filter((item) => item.pattern === pattern);
    if (items.length === 0) return null;
    return (
      <section key={label} aria-label={label} className="mt-8">
        <div className="flex items-baseline justify-between">
          <h2 className="text-lg font-semibold">{label}</h2>
          <p className="text-sm text-muted">{solvedCount(counted.filter((item) => item.pattern === pattern))}</p>
        </div>
        <ProblemTable items={items} />
      </section>
    );
  });
}

function ProblemTable({ items }: { items: ExerciseSummary[] }) {
  return (
    <div className="mt-2 overflow-x-auto rounded-xl border border-line bg-surface shadow-xs">
      <table className="w-full table-fixed text-left max-md:block">
        <thead className="border-b border-line text-sm text-muted max-md:hidden">
          <tr>
            <th scope="col" className="px-4 py-2 font-normal">Title</th>
            <th scope="col" className="w-32 px-4 py-2 font-normal">Status</th>
            <th scope="col" className="w-28 px-4 py-2 font-normal">Difficulty</th>
            <th scope="col" className="hidden px-4 py-2 font-normal md:table-cell">Topics</th>
          </tr>
        </thead>
        <tbody className="divide-y divide-line max-md:block">
          {items.map((item) => (
            <tr
              key={item.slug}
              className="transition hover:bg-canvas max-md:flex max-md:flex-wrap max-md:items-center max-md:gap-x-3 max-md:gap-y-1.5 max-md:px-4 max-md:py-3"
            >
              <td className="max-md:w-full md:px-4 md:py-3">
                <Link href={`/problem/?slug=${item.slug}`} className="font-medium hover:text-accent hover:underline">
                  {item.title}
                </Link>
                {item.favourite && (
                  <>
                    {" "}
                    <FavouriteBadge />
                  </>
                )}
              </td>
              <td className="max-md:flex max-md:items-center max-md:gap-3 md:px-4 md:py-3">
                <StatusBadge status={item.status} />
                {item.bestTimeSeconds !== null && (
                  <span className="block text-sm md:mt-1 whitespace-nowrap text-muted">Best {clockTime(item.bestTimeSeconds)}</span>
                )}
              </td>
              <td className="md:px-4 md:py-3">
                <DifficultyLabel difficulty={item.difficulty} />
              </td>
              <td className="hidden px-4 py-3 text-sm text-muted md:table-cell">
                {item.topics.map(topicLabel).join(", ")}
              </td>
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  );
}
