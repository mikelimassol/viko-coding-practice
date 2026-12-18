import type { RunError, ScriptStep } from "./types";

const ESCAPES: Record<string, string> = { "\\": "\\\\", "\n": "\\n", "\r": "\\r", "\t": "\\t" };

function pythonString(text: string): string {
  const quote = text.includes("'") && !text.includes('"') ? '"' : "'";
  const escaped = text.replace(/[\\\u0000-\u001f\u007f]/g, (character) => {
    return ESCAPES[character] ?? `\\x${character.charCodeAt(0).toString(16).padStart(2, "0")}`;
  });
  return quote + (quote === "'" ? escaped.replaceAll("'", "\\'") : escaped) + quote;
}

/** Writes a JSON value the way Python would print it. */
export function python(value: unknown): string {
  if (value === null || value === undefined) return "None";
  if (typeof value === "boolean") return value ? "True" : "False";
  if (typeof value === "string") return pythonString(value);
  if (Array.isArray(value)) return `[${value.map(python).join(", ")}]`;
  if (typeof value === "object") {
    // The harness sends the repr of anything that has no JSON form.
    if ("__repr__" in value && Object.keys(value).length === 1) return String(value.__repr__);
    return `{${Object.entries(value).map(([key, item]) => `${pythonString(key)}: ${python(item)}`).join(", ")}}`;
  }
  return String(value);
}

/** Writes a case as the call it makes; `args` is already in signature order. */
export function callText(name: string, args: Record<string, unknown>): string {
  return `${name}(${Object.values(args).map(python).join(", ")})`;
}

/** Writes a script step as its line of Python, with what it should give. */
export function stepText(step: ScriptStep): string {
  if (step.error) {
    const { type, message } = step.error;
    if (type === "Exception") return `${step.run}  # raises any exception`;
    return `${step.run}  # raises ${type}${message === null ? "" : `(${python(message)})`}`;
  }
  return "expected" in step ? `${step.run}  # expected ${python(step.expected)}` : step.run;
}

/** Writes a place in the code, such as " (line 3, column 7)". */
export function position(line: number | null, column: number | null = null): string {
  const parts = [line !== null && `line ${line}`, column !== null && `column ${column}`].filter(Boolean);
  return parts.length > 0 ? ` (${parts.join(", ")})` : "";
}

export function errorText({ type, message, line }: RunError): string {
  return `${type}${message && `: ${message}`}${position(line)}`;
}

const UNITS: [Intl.RelativeTimeFormatUnit, number][] = [
  ["day", 86400],
  ["hour", 3600],
  ["minute", 60],
];
const relative = new Intl.RelativeTimeFormat("en");

export function timeAgo(timestamp: string, now = Date.now()): string {
  const seconds = (now - Date.parse(timestamp)) / 1000;
  const unit = UNITS.find(([, size]) => seconds >= size);
  return unit ? relative.format(-Math.floor(seconds / unit[1]), unit[0]) : "just now";
}
