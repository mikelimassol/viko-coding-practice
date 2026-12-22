"use client";

import { useState, type KeyboardEvent, type ReactNode } from "react";

export function Tabs({ tabs }: { tabs: { name: string; content: ReactNode }[] }) {
  const [selected, setSelected] = useState(0);

  function onKeyDown(event: KeyboardEvent<HTMLDivElement>) {
    const step = { ArrowRight: 1, ArrowLeft: -1 }[event.key];
    if (!step) return;
    const next = (selected + step + tabs.length) % tabs.length;
    setSelected(next);
    event.currentTarget.querySelectorAll<HTMLElement>("[role=tab]")[next].focus();
  }

  return (
    <div className="flex min-h-0 min-w-0 flex-1 flex-col rounded-xl border border-line bg-surface shadow-xs">
      <div role="tablist" aria-label="Problem" onKeyDown={onKeyDown} className="flex border-b border-line">
        {tabs.map(({ name }, index) => (
          <button
            key={name}
            type="button"
            role="tab"
            id={`tab-${name}`}
            aria-selected={index === selected}
            aria-controls="tab-panel"
            tabIndex={index === selected ? 0 : -1}
            onClick={() => setSelected(index)}
            className="-mb-px border-b-2 border-transparent px-4 py-2.5 text-sm font-semibold text-muted aria-selected:border-accent aria-selected:text-ink"
          >
            {name}
          </button>
        ))}
      </div>
      <div
        role="tabpanel"
        id="tab-panel"
        aria-labelledby={`tab-${tabs[selected].name}`}
        tabIndex={0}
        className="min-h-0 flex-1 overflow-y-auto p-4 sm:p-5"
      >
        {tabs[selected].content}
      </div>
    </div>
  );
}
