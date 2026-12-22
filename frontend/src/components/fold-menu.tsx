"use client";

import { useEffect, useId, useRef, useState, type ReactNode } from "react";

/** From which width the contents are simply part of the page. Written out in full, so Tailwind finds the classes. */
const UNFOLDS = {
  md: { button: "md:hidden", contents: "md:contents" },
  lg: { button: "lg:hidden", contents: "lg:contents" },
};

type Props = { label: string; unfolds: keyof typeof UNFOLDS; children: ReactNode };

/**
 * Links or buttons that sit in the page when there is room and behind a menu button when
 * there is not. They are in the page once, whichever way they are shown.
 */
export function FoldMenu({ label, unfolds, children }: Props) {
  const [open, setOpen] = useState(false);
  const root = useRef<HTMLDivElement>(null);
  const button = useRef<HTMLButtonElement>(null);
  const id = useId();

  useEffect(() => {
    if (!open) return;
    const onPointerDown = (event: PointerEvent) => {
      if (!root.current?.contains(event.target as Node)) setOpen(false);
    };
    const onKeyDown = (event: KeyboardEvent) => {
      if (event.key !== "Escape") return;
      setOpen(false);
      button.current?.focus();
    };
    document.addEventListener("pointerdown", onPointerDown);
    document.addEventListener("keydown", onKeyDown);
    return () => {
      document.removeEventListener("pointerdown", onPointerDown);
      document.removeEventListener("keydown", onKeyDown);
    };
  }, [open]);

  return (
    <div ref={root} className={`relative ${UNFOLDS[unfolds].contents}`}>
      <button
        ref={button}
        type="button"
        aria-expanded={open}
        aria-controls={id}
        onClick={() => setOpen(!open)}
        className={`rounded-lg border border-control/60 bg-surface px-3 py-1.5 text-sm font-medium shadow-xs ${UNFOLDS[unfolds].button}`}
      >
        {label}
      </button>
      {/* Choosing something closes the menu. */}
      <div
        id={id}
        onClick={() => setOpen(false)}
        className={`absolute top-full right-0 z-30 mt-2 w-max max-w-[calc(100vw-2rem)] min-w-48 flex-col items-stretch gap-3 rounded-xl border border-line bg-surface p-3 shadow-lg ${open ? "flex" : "hidden"} ${UNFOLDS[unfolds].contents}`}
      >
        {children}
      </div>
    </div>
  );
}
