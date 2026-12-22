import { pythonLanguage } from "@codemirror/lang-python";
import { highlightCode, tagHighlighter } from "@lezer/highlight";
import type { ReactNode } from "react";
import { CODE_COLOURS } from "./code-theme";

// Each kind of word is marked with its place in the list of colours.
const HIGHLIGHTER = tagHighlighter(CODE_COLOURS.map(({ tag }, index) => ({ tag, class: String(index) })));

/** A few lines of Python in the editor's colours, without an editor. */
export function CodeSnippet({ code }: { code: string }) {
  const parts: ReactNode[] = [];
  highlightCode(
    code,
    pythonLanguage.parser.parse(code),
    HIGHLIGHTER,
    (text, kind) => {
      const { color, fontStyle } = CODE_COLOURS[Number(kind.split(" ")[0])] ?? {};
      parts.push(kind ? <span key={parts.length} style={{ color, fontStyle }}>{text}</span> : text);
    },
    () => parts.push("\n"),
  );
  return (
    <pre tabIndex={0} aria-label="Code" className="overflow-x-auto rounded-lg bg-canvas px-3 py-2 text-[0.8125rem] leading-relaxed">
      {parts}
    </pre>
  );
}
