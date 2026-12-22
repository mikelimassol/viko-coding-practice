import type { DryRunCell } from "@/lib/types";
import { DryRunGraph } from "./dry-run-graph";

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
  const edges = nodes.flatMap(({ parent }, end) => (parent ? [{ start: nodes.indexOf(parent), end, label: "", tone: "plain" as const, arrow: false }] : []));
  return <DryRunGraph name="Tree" label={cells.map((cell) => cell?.text ?? "None").join(", ")} nodes={nodes.map(({ cell, x, y }) => ({ ...cell, x, y }))} edges={edges} />;
}
