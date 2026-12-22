// @vitest-environment jsdom
import { cleanup, fireEvent, render, screen } from "@testing-library/react";
import { afterEach, expect, test } from "vitest";
import type { DryRunCell, Tone } from "@/lib/types";
import { DryRuns } from "./dry-runs";
import { layOut } from "./dry-run-tree";
import { EXERCISE } from "./test-exercise";

afterEach(cleanup);

const cell = (text: string, tone: Tone = "plain", strike = false): DryRunCell => ({ text, tone, strike, note: text === "2" ? "left" : "" });

test("shows one sample at a time, with its call and its drawings", () => {
  render(
    <DryRuns
      exercise={EXERCISE}
      dryRuns={[
        {
          sections: [
            {
              title: "First",
              code: "return value  # done",
              figures: [
                { type: "row", label: "A sum", cells: [cell("2", "blue"), cell("3", "red", true)], joiner: "×", result: [cell("= 2")] },
                { type: "table", columns: ["Index"], rows: [["0"]] },
                { type: "text", text: "**Before** me" },
                { type: "legend", cells: [cell("Left out", "red")] },
              ],
            },
          ],
        },
        { sections: [{ title: "Second", code: null, figures: [{ type: "tree", label: "A tree", nodes: [cell("1"), null, cell("4")] }] }] },
      ]}
    />,
  );
  expect(screen.getByRole("heading", { name: "First" })).toBeTruthy();
  expect(screen.getByText("echo(1)")).toBeTruthy();
  expect(screen.getByText("A sum")).toBeTruthy();
  expect(screen.getByText("return").closest("pre")?.textContent).toBe("return value  # done");
  expect(screen.getByText("3").tagName).toBe("S");
  expect(screen.getByText("left")).toBeTruthy();
  expect(screen.getByText("= 2")).toBeTruthy();
  expect(screen.getByRole("columnheader", { name: "Index" })).toBeTruthy();
  expect(screen.getByText("Before").tagName).toBe("STRONG");

  fireEvent.click(screen.getByRole("button", { name: "Sample 2" }));
  expect(screen.queryByRole("heading", { name: "First" })).toBeNull();
  expect(screen.getByText("shout('a')")).toBeTruthy();
  expect(screen.getByRole("img", { name: "Tree: 1, None, 4" })).toBeTruthy();
});

test("a tree gives every node a column between its two sides", () => {
  // 10 over 20 and 0, where 0 has only a left child.
  const nodes = layOut([cell("10"), cell("20"), cell("0"), null, null, cell("50")]);
  expect(nodes.map(({ cell: { text }, x, y }) => [text, x, y])).toEqual([
    ["10", 1, 0],
    ["20", 0, 1],
    ["0", 3, 1],
    ["50", 2, 2],
  ]);
});
