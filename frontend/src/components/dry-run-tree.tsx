import type { DryRunCell, Tone } from "@/lib/types";

const COLUMN = 72;
const LEVEL = 60;
const [WIDTH, HEIGHT] = [66, 32];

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

type Node = { cell: DryRunCell; parent: Node | null; left?: Node; right?: Node; x: number; y: number };

/** Gives every node its place: a column of its own, from left to right, and its level. */
export function layOut(cells: (DryRunCell | null)[]): Node[] {
  const nodes: Node[] = [];
  const add = (cell: DryRunCell | null | undefined, parent: Node | null) => {
    if (!cell) return undefined;
    const node: Node = { cell, parent, x: 0, y: parent ? parent.y + 1 : 0 };
    nodes.push(node);
    return node;
  };
  let next = 0;
  add(cells[next++], null);
  // `nodes` grows as it is read, so the children are taken level by level.
  for (const node of nodes) {
    node.left = add(cells[next++], node);
    node.right = add(cells[next++], node);
  }
  let column = 0;
  const place = (node?: Node) => {
    if (!node) return;
    place(node.left);
    node.x = column++;
    place(node.right);
  };
  place(nodes[0]);
  return nodes;
}

/** A binary tree, whose cells come level by level with null for a missing child. */
export function DryRunTree({ nodes: cells }: { nodes: (DryRunCell | null)[] }) {
  const nodes = layOut(cells);
  if (nodes.length === 0) return <p className="text-sm text-muted">Empty</p>;
  const width = nodes.length * COLUMN;
  const height = Math.max(...nodes.map(({ y }) => y)) * LEVEL + HEIGHT;
  const middle = ({ x, y }: Node) => ({ x: x * COLUMN + COLUMN / 2, y: y * LEVEL + HEIGHT / 2 });

  return (
    <svg role="img" aria-label={`Tree: ${cells.map((cell) => cell?.text ?? "None").join(", ")}`} width={width} height={height} className="mx-auto block">
      {nodes.map(({ parent, ...node }, index) => {
        if (!parent) return null;
        const [from, to] = [middle(parent), middle({ parent, ...node })];
        return <line key={index} x1={from.x} y1={from.y} x2={to.x} y2={to.y} className="stroke-control" />;
      })}
      {nodes.map((node, index) => {
        const { x, y } = middle(node);
        const { text, tone, strike } = node.cell;
        return (
          <g key={index}>
            <rect x={x - WIDTH / 2} y={y - HEIGHT / 2} width={WIDTH} height={HEIGHT} rx={8} className={`stroke-line ${FILLS[tone]}`} />
            <text
              x={x}
              y={y}
              textAnchor="middle"
              dominantBaseline="central"
              textDecoration={strike ? "line-through" : undefined}
              className={`font-mono text-sm ${TEXTS[tone]}`}
            >
              {text}
            </text>
          </g>
        );
      })}
    </svg>
  );
}
