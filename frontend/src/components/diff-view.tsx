"use client";

import { MergeView } from "@codemirror/merge";
import { defaultHighlightStyle, syntaxHighlighting } from "@codemirror/language";
import { EditorState, EditorView, lineNumbers } from "@uiw/react-codemirror";
import { useEffect, useRef } from "react";
import { CODE_STYLE } from "./code-editor";

type Side = { label: string; code: string };

const side = ({ label, code }: Side) => ({
  doc: code,
  extensions: [
    CODE_STYLE,
    syntaxHighlighting(defaultHighlightStyle),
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

  return (
    <>
      <div aria-hidden className="grid grid-cols-2 text-sm text-muted">
        <span>{beforeLabel}</span>
        <span>{afterLabel}</span>
      </div>
      <div ref={ref} className="mt-1 max-h-[60vh] overflow-auto rounded-md border border-line" />
    </>
  );
}
