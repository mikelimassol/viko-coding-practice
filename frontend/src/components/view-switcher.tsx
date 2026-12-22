export type View = "problem" | "code" | "results" | "tutor";

const NAMES: Record<View, string> = { problem: "Problem", code: "Code", results: "Results", tutor: "Tutor" };

type Props = {
  views: View[];
  current: View;
  /** Looks switched off, but a click still answers, like the AI tutor button. */
  tutorOff: boolean;
  onChange: (view: View) => void;
};

/** Picks the part of the workspace that a narrow screen shows. A wide one shows them all. */
export function ViewSwitcher({ views, current, tutorOff, onChange }: Props) {
  return (
    <div role="group" aria-label="Show" className="flex gap-1 rounded-xl border border-line bg-surface p-1 shadow-xs lg:hidden">
      {views.map((view) => (
        <button
          key={view}
          type="button"
          aria-pressed={view === current}
          aria-disabled={view === "tutor" && tutorOff}
          onClick={() => onChange(view)}
          className="flex-1 rounded-lg px-2 py-2 text-sm font-medium text-muted transition aria-disabled:opacity-50 aria-pressed:bg-accent-soft aria-pressed:text-accent"
        >
          {NAMES[view]}
        </button>
      ))}
    </div>
  );
}
