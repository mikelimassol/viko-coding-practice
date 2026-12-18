// @vitest-environment jsdom
import { cleanup, render, screen, waitFor } from "@testing-library/react";
import { afterEach, beforeEach, expect, test, vi } from "vitest";
import { resetSession } from "@/lib/session";
import { AuthPage } from "./auth-page";
import { signedIn, signedOut, stubApi } from "./test-api";
import { router } from "./test-router";

vi.mock("next/navigation", () => ({ useRouter: () => router }));

beforeEach(() => {
  router.replace.mockReset();
  resetSession();
});

afterEach(() => {
  cleanup();
  vi.unstubAllGlobals();
});

const status = (signupOpen: boolean) => () => Response.json({ signupOpen });

test("sends a signed-in visitor to the library", async () => {
  stubApi({ "GET /api/auth/me": signedIn, "GET /api/auth/status": status(false) });
  render(<AuthPage mode="sign-in" />);
  await waitFor(() => expect(router.replace).toHaveBeenCalledWith("/"));
});

test("shows the sign-up form while sign-up is open", async () => {
  stubApi({ "GET /api/auth/me": signedOut, "GET /api/auth/status": status(true) });
  render(<AuthPage mode="sign-up" />);
  expect(await screen.findByRole("heading", { name: "Create your account" })).toBeTruthy();
  expect(screen.getByRole("button", { name: "Create account" })).toBeTruthy();
});

test("says sign-up is closed and links to sign in", async () => {
  stubApi({ "GET /api/auth/me": signedOut, "GET /api/auth/status": status(false) });
  render(<AuthPage mode="sign-up" />);
  expect(await screen.findByRole("heading", { name: "Sign-up is closed" })).toBeTruthy();
  expect(screen.getByRole("link", { name: "Sign in" }).getAttribute("href")).toMatch(/^\/login\/?$/);
  expect(screen.queryByRole("button", { name: "Create account" })).toBeNull();
});

test("the sign-in page offers sign-up only while it is open", async () => {
  stubApi({ "GET /api/auth/me": signedOut, "GET /api/auth/status": status(true) });
  render(<AuthPage mode="sign-in" />);
  expect(await screen.findByRole("link", { name: "Create one" })).toBeTruthy();
  cleanup();
  resetSession();
  stubApi({ "GET /api/auth/me": signedOut, "GET /api/auth/status": status(false) });
  render(<AuthPage mode="sign-in" />);
  expect(await screen.findByRole("button", { name: "Sign in" })).toBeTruthy();
  expect(screen.queryByRole("link", { name: "Create one" })).toBeNull();
});
