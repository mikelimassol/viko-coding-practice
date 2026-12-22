// @vitest-environment jsdom
import { cleanup, fireEvent, render, screen, waitFor } from "@testing-library/react";
import { afterEach, beforeEach, expect, test, vi } from "vitest";
import { resetSession } from "@/lib/session";
import { SiteHeader } from "./site-header";
import { signedIn, signedOut, stubApi } from "./test-api";
import { router } from "./test-router";

vi.mock("next/navigation", () => ({ useRouter: () => router, usePathname: () => "/" }));

beforeEach(() => {
  router.replace.mockReset();
  resetSession();
});

afterEach(() => {
  cleanup();
  vi.unstubAllGlobals();
});

test("shows the library link, the email and Sign out to a signed-in user", async () => {
  stubApi({ "GET /api/auth/me": signedIn });
  render(<SiteHeader />);
  expect((await screen.findByRole("link", { name: "Problems" })).getAttribute("href")).toBe("/");
  expect(screen.getByRole("link", { name: "Submissions" }).getAttribute("href")).toMatch(/^\/submissions\/?$/);
  expect(screen.getByRole("link", { name: "Course" }).getAttribute("href")).toMatch(/^\/course\/?$/);
  expect(screen.getByText("ada@example.com")).toBeTruthy();
});

test("shows only the name to a signed-out visitor", async () => {
  const calls = stubApi({ "GET /api/auth/me": signedOut });
  render(<SiteHeader />);
  await waitFor(() => expect(calls).toHaveLength(1));
  expect(screen.getByText("Viko Coding Practice")).toBeTruthy();
  expect(screen.queryByRole("button", { name: "Sign out" })).toBeNull();
});

test("signs out and opens the login page", async () => {
  const calls = stubApi({
    "GET /api/auth/me": signedIn,
    "POST /api/auth/sign-out": () => new Response(null, { status: 204 }),
  });
  render(<SiteHeader />);
  fireEvent.click(await screen.findByRole("button", { name: "Sign out" }));
  await waitFor(() => expect(router.replace).toHaveBeenCalledWith("/login/"));
  expect(calls.at(-1)?.key).toBe("POST /api/auth/sign-out");
  expect(screen.queryByText("ada@example.com")).toBeNull();
});
