"use client";

import { useSyncExternalStore, type ReactNode } from "react";
import { Group, Panel, Separator, useDefaultLayout } from "react-resizable-panels";

/** The width from which the panes sit side by side: Tailwind's `lg`. */
const WIDE = "(min-width: 64rem)";

function subscribe(listener: () => void) {
  const query = window.matchMedia?.(WIDE);
  query?.addEventListener("change", listener);
  return () => query?.removeEventListener("change", listener);
}

type Pane = {
  id: string;
  /** A percentage. A double click on the handle beside the pane goes back to it. */
  size?: string;
  /** In pixels. */
  min: number;
  /** Whether a narrow screen, which has room for one pane, shows this one. */
  shown: boolean;
  content: ReactNode;
};

type Props = {
  /** Names the sizes that this browser remembers, one set for each combination of panes. */
  id: string;
  direction: "horizontal" | "vertical";
  /** What a screen reader calls the handles. */
  handleLabel: string;
  panes: Pane[];
};

/**
 * Panes with handles between them that a mouse, a finger or the arrow keys can move. On a
 * narrow screen the handles go and globals.css shows one pane at a time. The panes stay
 * mounted either way, so nothing in them is lost when the width changes.
 */
export function Resizable({ id, direction, handleLabel, panes }: Props) {
  const wide = useSyncExternalStore(
    subscribe,
    () => window.matchMedia?.(WIDE).matches ?? true,
    () => true,
  );
  const { defaultLayout, onLayoutChanged } = useDefaultLayout({
    id,
    panelIds: panes.map((pane) => pane.id),
    onlySaveAfterUserInteractions: true,
  });

  return (
    <Group
      id={id}
      orientation={direction}
      disabled={!wide}
      defaultLayout={defaultLayout}
      onLayoutChanged={onLayoutChanged}
    >
      {panes.flatMap((pane, index) => [
        index > 0 && (
          <Separator
            key={`${pane.id}-handle`}
            aria-label={handleLabel}
            className={`group flex shrink-0 items-center justify-center rounded-full max-lg:hidden ${direction === "horizontal" ? "w-3" : "h-3"}`}
          >
            <span
              className={`rounded-full bg-control/50 transition group-hover:bg-accent group-data-[separator=active]:bg-accent ${direction === "horizontal" ? "h-10 w-1" : "h-1 w-10"}`}
            />
          </Separator>
        ),
        <Panel
          key={pane.id}
          id={pane.id}
          defaultSize={pane.size}
          minSize={pane.min}
          data-shown={pane.shown}
          className="flex min-h-0 min-w-0 flex-col"
        >
          {pane.content}
        </Panel>,
      ])}
    </Group>
  );
}
