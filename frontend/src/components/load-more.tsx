import type { useAttempts } from "@/lib/use-attempts";
import { Button, ErrorMessage } from "./ui";

/** The button under a list of attempts that has more pages. */
export function LoadMore({ attempts }: { attempts: ReturnType<typeof useAttempts> }) {
  return (
    <div className="mt-4 space-y-3">
      {attempts.moreError && <ErrorMessage>{attempts.moreError}</ErrorMessage>}
      {attempts.hasMore && (
        <Button onClick={attempts.loadMore} disabled={attempts.loadingMore}>
          {attempts.loadingMore ? "Loading…" : "Load more"}
        </Button>
      )}
    </div>
  );
}
