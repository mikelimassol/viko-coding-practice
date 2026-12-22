import type { ComponentProps, ReactNode } from "react";
import { DIFFICULTIES, STATUSES, VERDICTS } from "@/lib/labels";
import type { CaseStatus, Difficulty, ExerciseStatus, Verdict } from "@/lib/types";

const BUTTONS = {
  primary: "border-accent bg-accent text-on-accent shadow-xs hover:opacity-90",
  secondary: "border-control/60 bg-surface shadow-xs hover:border-accent hover:bg-accent-soft",
};

type ButtonProps = ComponentProps<"button"> & { variant?: keyof typeof BUTTONS };

/** A disabled button stays focusable, so switching it off never drops the keyboard's place. */
export function Button({ variant = "secondary", disabled = false, onClick, ...props }: ButtonProps) {
  return (
    <button
      type="button"
      {...props}
      aria-disabled={disabled}
      onClick={disabled ? undefined : onClick}
      className={`rounded-lg border px-3 py-1.5 text-sm font-medium whitespace-nowrap transition aria-disabled:cursor-not-allowed aria-disabled:opacity-50 ${BUTTONS[variant]}`}
    />
  );
}

const TONES = {
  good: "bg-good-soft text-good",
  warn: "bg-warn-soft text-warn",
  bad: "bg-error-soft text-error",
  quiet: "bg-canvas text-muted",
};

export function verdictTone(verdict: Verdict | CaseStatus): string {
  if (verdict === "accepted" || verdict === "passed") return TONES.good;
  if (verdict === "timeout" || verdict === "memory_exceeded") return TONES.warn;
  return verdict === "not_run" || verdict === "runner_error" ? TONES.quiet : TONES.bad;
}

function Badge({ tone, children }: { tone: string; children: ReactNode }) {
  return <span className={`inline-block rounded-full px-2.5 py-0.5 text-xs font-medium whitespace-nowrap ${tone}`}>{children}</span>;
}

const DIFFICULTY_COLOURS: Record<Difficulty, string> = { easy: "text-good", medium: "text-warn", hard: "text-error" };

export function DifficultyLabel({ difficulty }: { difficulty: Difficulty }) {
  return <span className={`text-sm font-medium ${DIFFICULTY_COLOURS[difficulty]}`}>{DIFFICULTIES[difficulty]}</span>;
}

export function VerdictBadge({ verdict }: { verdict: Verdict | CaseStatus }) {
  return <Badge tone={verdictTone(verdict)}>{VERDICTS[verdict]}</Badge>;
}

export function StatusBadge({ status }: { status: ExerciseStatus }) {
  if (status === "not_started") return <span className="text-sm text-muted">{STATUSES[status]}</span>;
  return <Badge tone={status === "solved" ? TONES.good : TONES.warn}>{STATUSES[status]}</Badge>;
}

/** Marks an exercise that is often asked in interviews. */
export function FavouriteBadge() {
  return <Badge tone={TONES.quiet}>Favourite</Badge>;
}

export function ErrorMessage({ children }: { children: ReactNode }) {
  return (
    <p role="alert" className="rounded-lg border border-error bg-surface px-3 py-2 text-sm text-error">
      {children}
    </p>
  );
}

export function External({ href, children }: { href?: string; children?: ReactNode }) {
  return (
    <a href={href} target="_blank" rel="noreferrer" className="text-accent underline">
      {children}
    </a>
  );
}
