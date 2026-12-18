// @vitest-environment jsdom
import { cleanup, render, screen, waitFor } from "@testing-library/react";
import { afterEach, beforeEach, expect, test, vi } from "vitest";
import { resetSession } from "@/lib/session";
import { AuthGate } from "./auth-gate";
import { signedIn, signedOut, stubApi } from "./test-api";
import { router } from "./test-router";

const navigation = vi.hoisted(() => ({ pathname: "/" }));

vi.mock("next/navigation", () => ({ useRouter: () => router, usePathname: () => navigation.pathname }));

beforeEach(() => {
  router.replace.mockReset();
  resetSession();
  navigation.pathname = "/";
});

afterEach(() => {
  cleanup();
  vi.unstubAllGlobals();
});

test("shows a page to a signed-in user", async () => {
  stubApi({ "GET /api/auth/me": signedIn });
  render(<AuthGate>Problems</AuthGate>);
  expect(await screen.findByText("Problems")).toBeTruthy();
});

test("sends a signed-out visitor to the login page and shows nothing", async () => {
  stubApi({ "GET /api/auth/me": signedOut });
  render(<AuthGate>Problems</AuthGate>);
  await waitFor(() => expect(router.replace).toHaveBeenCalledWith("/login/"));
  expect(screen.queryByText("Problems")).toBeNull();
});

test.each(["/login/", "/signup/", "/login"])("lets anyone open %s", (pathname) => {
  navigation.pathname = pathname;
  stubApi({ "GET /api/auth/me": signedOut });
  render(<AuthGate>Form</AuthGate>);
  expect(screen.getByText("Form")).toBeTruthy();
  expect(router.replace).not.toHaveBeenCalled();
});
