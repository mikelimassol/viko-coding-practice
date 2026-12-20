import { useState } from "react";
import { api, ApiError } from "./api";
import type { AttemptPage, Kind } from "./types";
import { useApi } from "./use-api";

const PAGE_SIZE = 20;

type Filters = { slug?: string; verdict?: string; kind?: Kind };

/** The pages after `first`. A refreshed or filtered list has another first page, so these no longer count. */
type Later = { first: AttemptPage; pages: AttemptPage[]; loading: boolean; error: string | null };

/** The attempts that match, newest first and a page at a time. A new `version` starts again. */
export function useAttempts(filters: Filters, version = 0) {
  const params = new URLSearchParams(Object.entries(filters).filter(([, value]) => value));
  params.set("limit", String(PAGE_SIZE));
  const { data: first, error } = useApi<AttemptPage>(`/api/attempts?${params}`, version);
  const [stored, setStored] = useState<Later | null>(null);

  const later = first && stored?.first === first ? stored : null;
  const pages = first ? [first, ...(later?.pages ?? [])] : [];
  const nextBefore = pages.at(-1)?.nextBefore ?? null;

  async function loadMore() {
    if (!first || nextBefore === null || later?.loading) return;
    const before = later?.pages ?? [];
    // An answer for a list that has been replaced is dropped.
    const settle = (next: Omit<Later, "first" | "loading">) =>
      setStored((now) => (now?.first === first ? { ...next, first, loading: false } : now));
    setStored({ first, pages: before, loading: true, error: null });
    try {
      const page = await api<AttemptPage>(`/api/attempts?${params}&before=${nextBefore}`);
      settle({ pages: [...before, page], error: null });
    } catch (failure) {
      settle({ pages: before, error: failure instanceof ApiError ? failure.message : "Something went wrong. Try again." });
    }
  }

  return {
    items: first && pages.flatMap((page) => page.items),
    error,
    hasMore: nextBefore !== null,
    loadMore,
    loadingMore: later?.loading ?? false,
    moreError: later?.error ?? null,
  };
}
