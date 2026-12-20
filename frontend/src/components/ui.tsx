import type { ComponentProps, ReactNode } from "react";
import { STATUSES, VERDICTS } from "@/lib/labels";
import type { CaseStatus, ExerciseStatus, Verdict } from "@/lib/types";

const BUTTONS = {
  primary: "border-accent bg-accent text-white hover:opacity-90",
  secondary: "border-control bg-white hover:border-accent",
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
      className={`rounded-md border px-3 py-1.5 text-sm font-semibold aria-disabled:cursor-not-allowed aria-disabled:opacity-50 ${BUTTONS[variant]}`}
    />
  );
}

const TONES = {
  good: "bg-accent-soft text-accent",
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
  return <span className={`inline-block rounded px-2 py-0.5 text-sm font-semibold whitespace-nowrap ${tone}`}>{children}</span>;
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
    <p role="alert" className="rounded-md border border-error bg-white px-3 py-2 text-sm text-error">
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
