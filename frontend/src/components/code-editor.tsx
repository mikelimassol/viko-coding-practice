"use client";

import { python } from "@codemirror/lang-python";
import { indentUnit } from "@codemirror/language";
import CodeMirror, { EditorView } from "@uiw/react-codemirror";

/** Python, and the look that every view of code shares. */
export const CODE_STYLE = [
  python(),
  indentUnit.of("    "),
  EditorView.theme({
    "&": { fontSize: "14px" },
    "&.cm-focused": { outline: "2px solid var(--color-accent)", outlineOffset: "-2px" },
    ".cm-scroller": { fontFamily: "var(--font-mono)", lineHeight: "1.55" },
  }),
];
const EDITABLE = [
  ...CODE_STYLE,
  EditorView.contentAttributes.of({
    "aria-label": "Code",
    "aria-description": "Tab indents. To leave the editor, press Escape and then Tab.",
  }),
];
// Focusable, so the keyboard can scroll it.
const READ_ONLY = [...CODE_STYLE, EditorView.contentAttributes.of({ "aria-label": "Code", tabindex: "0" })];

/** A Python editor, or a read-only view of code when there is no `onChange`. */
export function CodeEditor({ value, onChange }: { value: string; onChange?: (value: string) => void }) {
  return (
    <CodeMirror
      value={value}
      onChange={onChange}
      editable={Boolean(onChange)}
      readOnly={!onChange}
      extensions={onChange ? EDITABLE : READ_ONLY}
      height="100%"
      className="h-full"
    />
  );
}
