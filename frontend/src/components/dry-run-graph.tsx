import type { DryRunEdge, DryRunNode, Tone } from "@/lib/types";

const HEIGHT = 32;
const LEVEL = 64;
const NOTE = 16;
/** The width of one letter of the code font at 14 px. */
const LETTER = 8.5;

const FILLS: Record<Tone, string> = {
  plain: "fill-canvas",
  grey: "fill-canvas",
  blue: "fill-blue-soft",
  green: "fill-good-soft",
  red: "fill-error-soft",
  amber: "fill-warn-soft",
};
const TEXTS: Record<Tone, string> = {
  plain: "fill-ink",
  grey: "fill-muted",
  blue: "fill-blue",
  green: "fill-good",
  red: "fill-error",
  amber: "fill-warn",
};
const LINES: Record<Tone, string> = {
  plain: "stroke-control",
  grey: "stroke-line",
  blue: "stroke-blue",
  green: "stroke-good",
  red: "stroke-error",
  amber: "stroke-warn",
};

type Point = { x: number; y: number };
type Props = { name: string; label?: string; nodes: DryRunNode[]; edges: DryRunEdge[] };

/** Where the line from `from` reaches the edge of the box around `to`. */
export function border(from: Point, to: Point, width: number): Point {
  const [dx, dy] = [from.x - to.x, from.y - to.y];
  const part = Math.min(dx ? width / 2 / Math.abs(dx) : 1, dy ? HEIGHT / 2 / Math.abs(dy) : 1, 1);
  return { x: to.x + dx * part, y: to.y + dy * part };
}

/** Boxes with lines between them, and words on the lines. */
export function DryRunGraph({ name, label, nodes, edges }: Props) {
  const width = Math.max(40, ...nodes.map(({ text }) => text.length * LETTER + 16), ...nodes.map(({ note }) => note.length * 6.5));
  const column = width + 8;
  const middles = nodes.map(({ x, y }) => ({ x: x * column + width / 2 + 1, y: y * LEVEL + HEIGHT / 2 + 1 }));
  const right = Math.max(0, ...middles.map(({ x }) => x)) + width / 2 + 1;
  const bottom = Math.max(0, ...middles.map(({ y }) => y)) + HEIGHT / 2 + (nodes.some(({ note }) => note) ? NOTE : 1);

  return (
    <svg role="img" aria-label={`${name}: ${label ?? nodes.map(({ text }) => text).join(", ")}`} width={right} height={bottom} className="mx-auto block">
      {edges.map(({ start, end, tone, arrow }, index) => {
        const tip = border(middles[start], middles[end], width);
        return (
          <g key={index} className={LINES[tone]} fill="none" strokeWidth={tone === "plain" || tone === "grey" ? 1 : 2}>
            <line x1={middles[start].x} y1={middles[start].y} x2={tip.x} y2={tip.y} />
            {arrow && <path d="M-8,-4 L0,0 L-8,4" transform={`translate(${tip.x},${tip.y}) rotate(${angle(middles[start], middles[end])})`} />}
          </g>
        );
      })}
      {nodes.map(({ text, tone, strike, note }, index) => {
        const { x, y } = middles[index];
        return (
          <g key={index} textAnchor="middle" dominantBaseline="central">
            <rect x={x - width / 2} y={y - HEIGHT / 2} width={width} height={HEIGHT} rx={8} className={`stroke-line ${FILLS[tone]}`} />
            <text x={x} y={y} textDecoration={strike ? "line-through" : undefined} className={`font-mono text-sm ${TEXTS[tone]}`}>
              {text}
            </text>
            {note && <Words x={x} y={y + HEIGHT / 2 + 9} text={note} tone="grey" />}
          </g>
        );
      })}
      {edges.map(({ start, end, label: word, tone }, index) => {
        if (!word) return null;
        const [from, to] = [middles[start], middles[end]];
        return <Words key={index} x={(from.x + to.x) / 2} y={(from.y + to.y) / 2} text={word} tone={tone} />;
      })}
    </svg>
  );
}

/** Small words with an outline in the colour of the page, so that a line behind them doesn't cross them out. */
function Words({ x, y, text, tone }: Point & { text: string; tone: Tone }) {
  return (
    <text x={x} y={y} textAnchor="middle" dominantBaseline="central" paintOrder="stroke" strokeWidth={5} className={`stroke-surface text-xs ${TEXTS[tone]}`}>
      {text}
    </text>
  );
}

function angle(from: Point, to: Point): number {
  return (Math.atan2(to.y - from.y, to.x - from.x) * 180) / Math.PI;
}
