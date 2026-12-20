import { useSearchParams } from "next/navigation";
import { useState } from "react";

type Format<T> = {
  /** The filters of a page opened without any. */
  none: T;
  parse: (search: string) => T;
  serialise: (filters: T) => string;
};

/**
 * Filters kept in the URL. The state leads and the URL follows, so typing never waits for
 * the router. The one change that comes from outside is the header link, which opens the
 * page without filters.
 */
export function useUrlFilters<T>({ none, parse, serialise }: Format<T>) {
  const search = useSearchParams().toString();
  const [filters, setFilters] = useState(() => parse(search));
  const [seenSearch, setSeenSearch] = useState(search);

  if (search !== seenSearch) {
    setSeenSearch(search);
    if (search === "") setFilters(none);
  }

  function change(changes: Partial<T>) {
    const next = { ...filters, ...changes };
    setFilters(next);
    const query = serialise(next);
    window.history.replaceState(null, "", query ? `?${query}` : window.location.pathname);
  }

  return [filters, change] as const;
}
