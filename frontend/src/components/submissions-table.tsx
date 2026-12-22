import { KINDS } from "@/lib/labels";
import type { AttemptSummary } from "@/lib/types";
import { TimeAgo } from "./time-ago";
import { DifficultyLabel, VerdictBadge } from "./ui";

type Props = { items: AttemptSummary[]; focusId: number | null; onOpen: (id: number) => void };

/** One row per attempt; the problem's title opens it. */
export function SubmissionsTable({ items, focusId, onOpen }: Props) {
  return (
    <div className="overflow-x-auto rounded-xl border border-line bg-surface shadow-xs">
      <table className="w-full text-left text-sm max-md:block">
        <thead className="border-b border-line text-muted max-md:hidden">
          <tr>
            {["Problem", "Difficulty", "Verdict", "Type", "Passed", "Runtime", "When"].map((name) => (
              <th key={name} scope="col" className="px-4 py-2 font-normal">
                {name}
              </th>
            ))}
          </tr>
        </thead>
        <tbody className="divide-y divide-line max-md:block">
          {items.map((item) => (
            <tr
              key={item.id}
              className="transition hover:bg-canvas max-md:flex max-md:flex-wrap max-md:items-center max-md:gap-x-3 max-md:gap-y-1.5 max-md:px-4 max-md:py-3"
            >
              <td className="max-md:w-full md:min-w-40 md:px-4 md:py-3">
                <button
                  type="button"
                  autoFocus={item.id === focusId}
                  onClick={() => onOpen(item.id)}
                  className="text-left text-base font-medium hover:text-accent hover:underline"
                >
                  {item.title}
                </button>
              </td>
              <td className="md:px-4 md:py-3">
                <DifficultyLabel difficulty={item.difficulty} />
              </td>
              <td className="md:px-4 md:py-3">
                <VerdictBadge verdict={item.verdict} />
              </td>
              <td className="md:px-4 md:py-3">{KINDS[item.kind]}</td>
              <td className="md:px-4 md:py-3 whitespace-nowrap">
                {item.passedCount} of {item.totalCount}
                {/* The column heading says it on a wide screen. */}
                <span className="md:hidden"> passed</span>
              </td>
              <td className="md:px-4 md:py-3 whitespace-nowrap">{item.durationMs} ms</td>
              <td className="md:px-4 md:py-3 whitespace-nowrap text-muted">
                <TimeAgo timestamp={item.createdAt} />
              </td>
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  );
}
