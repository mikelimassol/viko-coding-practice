import { useCallback, useEffect, useState } from "react";
import { api, type ApiError } from "./api";

type Answer<T> = { path: string; data?: T; error?: ApiError };

/**
 * Loads `path` and keeps its answer until another path replaces it; null loads nothing.
 * `reload` asks again, and so does a new `version`, keeping the old answer until then.
 */
export function useApi<T>(path: string | null, version = 0) {
  const [answer, setAnswer] = useState<Answer<T> | null>(null);
  const [reloads, setReloads] = useState(0);

  useEffect(() => {
    if (path === null) return;
    let current = true;
    api<T>(path).then(
      (data) => current && setAnswer({ path, data }),
      (error: ApiError) => current && setAnswer({ path, error }),
    );
    return () => {
      current = false;
    };
  }, [path, version, reloads]);

  const reload = useCallback(() => setReloads((count) => count + 1), []);
  const fresh = answer?.path === path ? answer : null;
  return { data: fresh?.data, error: fresh?.error, reload };
}
