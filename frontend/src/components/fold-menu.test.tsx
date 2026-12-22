// @vitest-environment jsdom
import { cleanup, fireEvent, render, screen } from "@testing-library/react";
import { afterEach, expect, test } from "vitest";
import { FoldMenu } from "./fold-menu";

afterEach(cleanup);

const menu = () => screen.getByRole("button", { name: "More" });
const isOpen = () => menu().getAttribute("aria-expanded") === "true";

test.each([
  ["choosing something", () => fireEvent.click(screen.getByRole("button", { name: "Reset" }))],
  ["Escape", () => fireEvent.keyDown(document.body, { key: "Escape" })],
  ["a press elsewhere", () => fireEvent.pointerDown(document.body)],
])("%s closes the menu", (_name, close) => {
  render(
    <FoldMenu label="More" unfolds="lg">
      <button type="button">Reset</button>
    </FoldMenu>,
  );
  expect(isOpen()).toBe(false);
  fireEvent.click(menu());
  expect(isOpen()).toBe(true);
  close();
  expect(isOpen()).toBe(false);
});
