"use client";

import Link from "next/link";
import { useSearchParams } from "next/navigation";
import { useState } from "react";
import { DIFFICULTIES, PATTERNS, topicLabel } from "@/lib/labels";
import type { ExerciseSummary } from "@/lib/types";
import { useApi } from "@/lib/use-api";
import { Button, ErrorMessage, FavouriteBadge, StatusBadge } from "./ui";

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
  const search = useSearchParams().toString();
  const [filters, setFilters] = useState(() => parse(search));
  const [seenSearch, setSeenSearch] = useState(search);
  const { data, error } = useApi<{ items: ExerciseSummary[] }>("/api/exercises");

  // The state leads and the URL follows, so typing never waits for the router. The one
  // change that comes from outside is the header link, which opens the page without filters.
  if (search !== seenSearch) {
    setSeenSearch(search);
    if (search === "") setFilters(NO_FILTERS);
  }

  function change(changes: Partial<Filters>) {
    const next = { ...filters, ...changes };
    setFilters(next);
    const query = serialise(next);
    window.history.replaceState(null, "", query ? `?${query}` : window.location.pathname);
  }

  if (error) return <ErrorMessage>{error.message}</ErrorMessage>;
  if (!data) return <p className="text-muted">Loading problems…</p>;

  const { items } = data;
  const topics = [...new Set(items.flatMap((item) => item.topics))].sort();
  // Topics come from the data, so one from an old link can only be checked here.
  const topic = topics.includes(filters.topic) ? filters.topic : "";
  const patterns = Object.keys(PATTERNS).filter((pattern) => items.some((item) => item.pattern === pattern));
  const shown = items.filter(
    (item) =>
      (!filters.difficulty || item.difficulty === filters.difficulty) &&
      (!topic || item.topics.includes(topic)) &&
      (!filters.pattern || item.pattern === filters.pattern) &&
      (!filters.favourites || item.favourite) &&
      item.title.toLowerCase().includes(filters.q.trim().toLowerCase()),
  );

  return (
    <>
      <div className="flex flex-wrap items-baseline justify-between gap-2">
        <h1 className="text-2xl font-semibold">Problems</h1>
        <p className="text-muted">{solvedCount(items)}</p>
      </div>
      <div className="mt-6 flex flex-wrap items-end gap-4">
        <label className="min-w-48 flex-1 text-sm font-semibold">
          Search titles
          <input
            type="search"
            value={filters.q}
            onChange={(event) => change({ q: event.target.value })}
            className="mt-1 block w-full rounded-md border border-control bg-white px-3 py-2 font-normal"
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
      <p aria-live="polite" className="mt-4 text-sm text-muted">
        {shown.length === items.length ? `${items.length} problems` : `${shown.length} of ${items.length} problems`}
      </p>
      {shown.length === 0 ? (
        <div className="mt-6 space-y-3">
          <p>No problems match these filters.</p>
          <Button onClick={() => change({ ...NO_FILTERS, grouped: filters.grouped })}>Clear filters</Button>
        </div>
      ) : filters.grouped ? (
        <Groups shown={shown} all={items} />
      ) : (
        <ProblemTable items={shown} />
      )}
    </>
  );
}

function solvedCount(items: ExerciseSummary[]): string {
  return `${items.filter((item) => item.status === "solved").length} of ${items.length} solved`;
}

type SelectProps = { label: string; value: string; options: [string, string][]; onChange: (value: string) => void };

function Select({ label, value, options, onChange }: SelectProps) {
  return (
    <label className="text-sm font-semibold">
      {label}
      <select
        value={value}
        onChange={(event) => onChange(event.target.value)}
        className="mt-1 block rounded-md border border-control bg-white px-3 py-2 font-normal"
      >
        <option value="">All</option>
        {options.map(([option, text]) => (
          <option key={option} value={option}>
            {text}
          </option>
        ))}
      </select>
    </label>
  );
}

type CheckboxProps = { label: string; checked: boolean; onChange: (checked: boolean) => void };

function Checkbox({ label, checked, onChange }: CheckboxProps) {
  return (
    <label className="flex items-center gap-2 py-2 text-sm font-semibold">
      <input
        type="checkbox"
        checked={checked}
        onChange={(event) => onChange(event.target.checked)}
        className="size-4 accent-accent"
      />
      {label}
    </label>
  );
}

/** One table per pattern. The solved count covers the whole pattern, whatever the filters hide. */
function Groups({ shown, all }: { shown: ExerciseSummary[]; all: ExerciseSummary[] }) {
  return Object.entries(PATTERNS).map(([pattern, label]) => {
    const items = shown.filter((item) => item.pattern === pattern);
    if (items.length === 0) return null;
    return (
      <section key={label} aria-label={label} className="mt-8">
        <div className="flex items-baseline justify-between">
          <h2 className="text-lg font-semibold">{label}</h2>
          <p className="text-sm text-muted">{solvedCount(all.filter((item) => item.pattern === pattern))}</p>
        </div>
        <ProblemTable items={items} />
      </section>
    );
  });
}

function ProblemTable({ items }: { items: ExerciseSummary[] }) {
  return (
    <div className="mt-2 overflow-x-auto rounded-md border border-line bg-white">
      <table className="w-full table-fixed text-left">
        <thead className="border-b border-line text-sm text-muted">
          <tr>
            <th scope="col" className="px-4 py-2 font-normal">Title</th>
            <th scope="col" className="w-32 px-4 py-2 font-normal">Status</th>
            <th scope="col" className="w-28 px-4 py-2 font-normal">Difficulty</th>
            <th scope="col" className="hidden px-4 py-2 font-normal sm:table-cell">Topics</th>
          </tr>
        </thead>
        <tbody className="divide-y divide-line">
          {items.map((item) => (
            <tr key={item.slug}>
              <td className="px-4 py-2.5">
                <Link href={`/problem/?slug=${item.slug}`} className="font-semibold text-accent hover:underline">
                  {item.title}
                </Link>
                {item.favourite && (
                  <>
                    {" "}
                    <FavouriteBadge />
                  </>
                )}
              </td>
              <td className="px-4 py-2.5">
                <StatusBadge status={item.status} />
              </td>
              <td className="px-4 py-2.5 text-sm">{DIFFICULTIES[item.difficulty]}</td>
              <td className="hidden px-4 py-2.5 text-sm text-muted sm:table-cell">
                {item.topics.map(topicLabel).join(", ")}
              </td>
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  );
}
