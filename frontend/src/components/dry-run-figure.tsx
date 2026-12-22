import type { ReactNode } from "react";
import type { DryRunCell, DryRunFigure, Tone } from "@/lib/types";
import { DryRunGraph } from "./dry-run-graph";
import { DryRunTree } from "./dry-run-tree";
import { Prose } from "./prose";

const BOXES: Record<Tone, string> = {
  plain: "bg-canvas text-ink",
  grey: "bg-canvas text-muted",
  blue: "bg-blue-soft text-blue",
  green: "bg-good-soft text-good",
  red: "bg-error-soft text-error",
  amber: "bg-warn-soft text-warn",
};

const WORDS: Record<Tone, string> = {
  plain: "",
  grey: "text-muted",
  blue: "text-blue",
  green: "text-good",
  red: "text-error",
  amber: "text-warn",
};

/** One drawing, table or paragraph of a dry run. */
export function Figure({ figure }: { figure: DryRunFigure }) {
  switch (figure.type) {
    case "text":
      return <Prose>{figure.text}</Prose>;
    case "code":
      return (
        <pre className="rounded-lg bg-canvas px-3 py-2 text-sm whitespace-pre-wrap [overflow-wrap:anywhere]">{figure.text}</pre>
      );
    case "table":
      return <Table columns={figure.columns} rows={figure.rows} />;
    case "legend":
      return (
        <ul aria-label="Colours" className="flex flex-wrap gap-2">
          {figure.cells.map(({ text, tone }) => (
            <li key={text} className={`rounded-full px-2.5 py-0.5 text-xs font-medium ${BOXES[tone]}`}>
              {text}
            </li>
          ))}
        </ul>
      );
    case "row":
      return (
        <Drawing label={figure.label}>
          <Row {...figure} />
        </Drawing>
      );
    case "grid":
      return (
        <Drawing label={figure.label}>
          <div className="w-fit space-y-1">
            {figure.rows.map((cells, index) => (
              <div key={index} className="flex gap-1">
                {cells.map((cell, at) => (
                  <Box key={at} cell={cell} className="size-9 shrink-0" />
                ))}
              </div>
            ))}
          </div>
        </Drawing>
      );
    case "tree":
      return (
        <Drawing label={figure.label}>
          <DryRunTree nodes={figure.nodes} />
        </Drawing>
      );
    case "graph":
      return (
        <Drawing label={figure.label}>
          <DryRunGraph name="Graph" nodes={figure.nodes} edges={figure.edges} />
        </Drawing>
      );
  }
}

function Drawing({ label, children }: { label: string; children: ReactNode }) {
  return (
    <figure className="rounded-xl border border-line p-3">
      <figcaption className="mb-2 text-sm text-muted">{label}</figcaption>
      <div className="overflow-x-auto">{children}</div>
    </figure>
  );
}

function Box({ cell, className }: { cell: DryRunCell; className: string }) {
  const Text = cell.strike ? "s" : "span";
  return (
    <span className={`flex items-center justify-center rounded-lg font-mono text-sm ${BOXES[cell.tone]} ${className}`}>
      <Text>{cell.text}</Text>
    </span>
  );
}

function Row({ cells, joiner, result }: Extract<DryRunFigure, { type: "row" }>) {
  return (
    <>
      {cells.length === 0 && <p className="text-sm text-muted">Empty</p>}
      {/* A long row goes on in the next line, with boxes of the same width. */}
      <div className="grid grid-cols-[repeat(auto-fit,minmax(2.75rem,1fr))] gap-1.5">
        {cells.map((cell, index) => (
          <span key={index} className="flex min-w-0 gap-1.5">
            {index > 0 && joiner && <span className="flex h-9 items-center text-sm text-muted">{joiner}</span>}
            <span className="flex flex-1 flex-col gap-0.5">
              <Box cell={cell} className="min-h-9 px-2 text-center [overflow-wrap:anywhere]" />
              {cell.note && <span className="text-center text-xs text-muted">{cell.note}</span>}
            </span>
          </span>
        ))}
      </div>
      {result.length > 0 && (
        <p className="mt-2 flex flex-wrap justify-center gap-x-2 font-mono">
          {result.map((cell, index) => (
            <span key={index} className={`${WORDS[cell.tone]} ${index === result.length - 1 ? "font-bold" : ""}`}>
              {cell.text}
            </span>
          ))}
        </p>
      )}
    </>
  );
}

function Table({ columns, rows }: { columns: string[]; rows: string[][] }) {
  return (
    <div className="overflow-x-auto">
      <table className="w-full text-left text-sm">
        <thead className="border-b border-line text-muted">
          <tr>
            {columns.map((name) => (
              <th key={name} scope="col" className="py-2 pr-4 font-medium">
                {name}
              </th>
            ))}
          </tr>
        </thead>
        <tbody className="divide-y divide-line">
          {rows.map((row, index) => (
            <tr key={index}>
              {row.map((value, at) => (
                <td key={at} className="py-2 pr-4 font-mono">
                  {value}
                </td>
              ))}
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  );
}
