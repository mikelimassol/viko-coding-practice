"use client";

import { useEffect, useId, useRef, type ReactNode } from "react";

type DialogProps = { title: string; wide?: boolean; onClose: () => void; children: ReactNode };

/** A modal that is open while mounted. The browser traps focus, closes on Esc and restores focus. */
export function Dialog({ title, wide = false, onClose, children }: DialogProps) {
  const ref = useRef<HTMLDialogElement>(null);
  const titleId = useId();

  useEffect(() => {
    const dialog = ref.current;
    dialog?.showModal();
    return () => dialog?.close();
  }, []);

  return (
    <dialog
      ref={ref}
      aria-labelledby={titleId}
      onCancel={onClose}
      className={`m-auto max-w-[calc(100vw-2rem)] rounded-2xl border border-line bg-surface p-5 text-ink shadow-2xl sm:p-6 ${wide ? "w-[72rem]" : "w-[44rem]"}`}
    >
      <h2 id={titleId} className="text-lg font-semibold">
        {title}
      </h2>
      {children}
    </dialog>
  );
}

export function DialogActions({ children }: { children: ReactNode }) {
  return <div className="mt-6 flex flex-wrap justify-end gap-3">{children}</div>;
}
