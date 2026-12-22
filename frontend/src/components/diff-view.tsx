"use client";

import { MergeView } from "@codemirror/merge";
import { EditorState, EditorView, lineNumbers } from "@uiw/react-codemirror";
import { useEffect, useRef } from "react";
import { CODE_STYLE } from "./code-editor";

type Side = { label: string; code: string };

const side = ({ label, code }: Side) => ({
  doc: code,
  extensions: [
    CODE_STYLE,
    lineNumbers(),
    EditorView.lineWrapping,
    EditorState.readOnly.of(true),
    EditorView.editable.of(false),
    // Focusable, so the keyboard can scroll it.
    EditorView.contentAttributes.of({ "aria-label": label, tabindex: "0" }),
  ],
});

/** Two versions of some code side by side, with the differences marked. */
export function DiffView({ before, after }: { before: Side; after: Side }) {
  const ref = useRef<HTMLDivElement>(null);
  const [beforeLabel, beforeCode, afterLabel, afterCode] = [before.label, before.code, after.label, after.code];

  useEffect(() => {
    const view = new MergeView({
      a: side({ label: beforeLabel, code: beforeCode }),
      b: side({ label: afterLabel, code: afterCode }),
      parent: ref.current!,
    });
    return () => view.destroy();
  }, [beforeLabel, beforeCode, afterLabel, afterCode]);

  // On a phone the two sides keep a readable width and scroll sideways.
  return (
    <div className="mt-2 max-h-[60vh] overflow-auto rounded-lg border border-line">
      <div className="min-w-[40rem]">
        <div aria-hidden className="grid grid-cols-2 px-2 py-1 text-sm text-muted">
          <span>{beforeLabel}</span>
          <span>{afterLabel}</span>
        </div>
        <div ref={ref} />
      </div>
    </div>
  );
}
