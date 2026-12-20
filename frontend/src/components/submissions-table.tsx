import { DIFFICULTIES, KINDS } from "@/lib/labels";
import type { AttemptSummary } from "@/lib/types";
import { TimeAgo } from "./time-ago";
import { VerdictBadge } from "./ui";

type Props = { items: AttemptSummary[]; focusId: number | null; onOpen: (id: number) => void };

/** One row per attempt; the problem's title opens it. */
export function SubmissionsTable({ items, focusId, onOpen }: Props) {
  return (
    <div className="overflow-x-auto rounded-md border border-line bg-white">
      <table className="w-full text-left text-sm">
        <thead className="border-b border-line text-muted">
          <tr>
            {["Problem", "Difficulty", "Verdict", "Type", "Passed", "Runtime", "When"].map((name) => (
              <th key={name} scope="col" className="px-4 py-2 font-normal">
                {name}
              </th>
            ))}
          </tr>
        </thead>
        <tbody className="divide-y divide-line">
          {items.map((item) => (
            <tr key={item.id}>
              <td className="min-w-40 px-4 py-2.5">
                <button
                  type="button"
                  autoFocus={item.id === focusId}
                  onClick={() => onOpen(item.id)}
                  className="text-left text-base font-semibold text-accent hover:underline"
                >
                  {item.title}
                </button>
              </td>
              <td className="px-4 py-2.5">{DIFFICULTIES[item.difficulty]}</td>
              <td className="px-4 py-2.5">
                <VerdictBadge verdict={item.verdict} />
              </td>
              <td className="px-4 py-2.5">{KINDS[item.kind]}</td>
              <td className="px-4 py-2.5 whitespace-nowrap">
                {item.passedCount} of {item.totalCount}
              </td>
              <td className="px-4 py-2.5 whitespace-nowrap">{item.durationMs} ms</td>
              <td className="px-4 py-2.5 whitespace-nowrap text-muted">
                <TimeAgo timestamp={item.createdAt} />
              </td>
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  );
}
