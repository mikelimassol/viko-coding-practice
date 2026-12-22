import { useSearchParams } from "next/navigation";
import { useEffect, useState } from "react";

type Format<T> = {
  /** Where this browser remembers the filters. */
  storageKey: string;
  parse: (search: string) => T;
  serialise: (filters: T) => string;
};

/**
 * Filters kept in the URL and remembered by this browser. The state leads and the URL
 * follows, so typing never waits for the router. A page opened without filters, such as
 * from the header link, gets the last ones back. A link with filters shows its own, and
 * they are remembered only once one of them is changed.
 */
export function useUrlFilters<T>({ storageKey, parse, serialise }: Format<T>) {
  const search = useSearchParams().toString();
  const [filters, setFilters] = useState(() => parse(search || (localStorage.getItem(storageKey) ?? "")));
  const query = serialise(filters);

  useEffect(() => {
    if (search === "" && query) showInUrl(query);
  }, [search, query]);

  function change(changes: Partial<T>) {
    const next = { ...filters, ...changes };
    setFilters(next);
    localStorage.setItem(storageKey, serialise(next));
    showInUrl(serialise(next));
  }

  return [filters, change] as const;
}

function showInUrl(query: string) {
  window.history.replaceState(null, "", query ? `?${query}` : window.location.pathname);
}
