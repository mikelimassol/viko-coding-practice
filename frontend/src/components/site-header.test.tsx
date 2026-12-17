// @vitest-environment jsdom
import { cleanup, render, screen } from "@testing-library/react";
import { afterEach, expect, test } from "vitest";
import { SiteHeader } from "./site-header";

afterEach(cleanup);

test("links to the problem library", () => {
  render(<SiteHeader />);
  expect(screen.getByRole("link", { name: "Problems" }).getAttribute("href")).toBe("/");
});
