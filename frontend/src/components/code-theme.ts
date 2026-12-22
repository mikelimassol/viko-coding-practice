import { HighlightStyle, syntaxHighlighting } from "@codemirror/language";
import { tags } from "@lezer/highlight";
import { EditorView } from "@uiw/react-codemirror";

/** The look of each kind of word. */
export const CODE_COLOURS = [
  { tag: [tags.keyword, tags.operatorKeyword, tags.modifier], color: "var(--code-keyword)" },
  { tag: [tags.string, tags.special(tags.string)], color: "var(--code-string)" },
  { tag: [tags.number, tags.bool, tags.null], color: "var(--code-number)" },
  { tag: tags.comment, color: "var(--code-comment)", fontStyle: "italic" },
  {
    tag: [tags.function(tags.variableName), tags.function(tags.propertyName), tags.className],
    color: "var(--code-name)",
  },
];

/** Every colour is a CSS variable, so code follows light and dark mode with the rest of the page. */
export const CODE_THEME = [
  EditorView.theme({
    "&": { fontSize: "var(--code-size)", backgroundColor: "var(--color-surface)", color: "var(--color-ink)" },
    "&.cm-focused": { outline: "2px solid var(--color-accent)", outlineOffset: "-2px" },
    ".cm-scroller": { fontFamily: "var(--font-mono)", lineHeight: "1.55" },
    ".cm-content": { caretColor: "var(--color-ink)" },
    ".cm-cursor, .cm-dropCursor": { borderLeftColor: "var(--color-ink)" },
    ".cm-gutters": { backgroundColor: "transparent", color: "var(--color-muted)", border: "none" },
    ".cm-activeLine, .cm-activeLineGutter": {
      backgroundColor: "color-mix(in srgb, var(--color-accent) 7%, transparent)",
    },
    ".cm-selectionBackground, &.cm-focused > .cm-scroller > .cm-selectionLayer .cm-selectionBackground": {
      backgroundColor: "color-mix(in srgb, var(--color-accent) 28%, transparent)",
    },
    ".cm-selectionMatch, &.cm-focused .cm-matchingBracket": {
      backgroundColor: "color-mix(in srgb, var(--color-accent) 20%, transparent)",
    },
    ".cm-tooltip, .cm-panels": {
      backgroundColor: "var(--color-surface)",
      color: "var(--color-ink)",
      borderColor: "var(--color-line)",
    },
    ".cm-tooltip-autocomplete > ul > li[aria-selected]": {
      backgroundColor: "var(--color-accent)",
      color: "var(--color-on-accent)",
    },
  }),
  syntaxHighlighting(HighlightStyle.define(CODE_COLOURS)),
];
