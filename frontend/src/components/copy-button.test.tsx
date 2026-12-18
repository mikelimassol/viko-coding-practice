// @vitest-environment jsdom
import { cleanup, fireEvent, render, screen } from "@testing-library/react";
import { afterEach, expect, test, vi } from "vitest";
import { CopyButton } from "./copy-button";

afterEach(() => {
  cleanup();
  vi.unstubAllGlobals();
});

function stubClipboard(writeText: (text: string) => Promise<void>) {
  vi.stubGlobal("navigator", { clipboard: { writeText } });
}

test("copies the text and says so", async () => {
  const writeText = vi.fn(async () => {});
  stubClipboard(writeText);
  render(<CopyButton text="def f(): pass" />);
  fireEvent.click(screen.getByRole("button", { name: "Copy" }));
  expect(await screen.findByRole("button", { name: "Copied" })).toBeTruthy();
  expect(writeText).toHaveBeenCalledWith("def f(): pass");
});

test("says when the browser refuses", async () => {
  stubClipboard(async () => {
    throw new Error("denied");
  });
  render(<CopyButton text="x" />);
  fireEvent.click(screen.getByRole("button", { name: "Copy" }));
  expect(await screen.findByRole("button", { name: "Could not copy" })).toBeTruthy();
});

test("goes back to Copy after a moment", async () => {
  stubClipboard(async () => {});
  render(<CopyButton text="x" />);
  fireEvent.click(screen.getByRole("button", { name: "Copy" }));
  await screen.findByRole("button", { name: "Copied" });
  expect(await screen.findByRole("button", { name: "Copy" }, { timeout: 3000 })).toBeTruthy();
});
