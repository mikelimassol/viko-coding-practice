// @vitest-environment jsdom
import { cleanup, fireEvent, render, screen, waitFor } from "@testing-library/react";
import { afterEach, beforeEach, expect, test, vi } from "vitest";
import { resetSession } from "@/lib/session";
import { AuthForm } from "./auth-form";
import { signedIn, stubApi } from "./test-api";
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

function fill(label: string, value: string) {
  fireEvent.change(screen.getByLabelText(label), { target: { value } });
}

test("signs in and opens the problem library", async () => {
  const calls = stubApi({ "POST /api/auth/sign-in": signedIn });
  render(<AuthForm mode="sign-in" />);
  fill("Email", "  ada@example.com ");
  fill("Password", "secret password");
  fireEvent.click(screen.getByRole("button", { name: "Sign in" }));
  await waitFor(() => expect(router.replace).toHaveBeenCalledWith("/"));
  expect(calls[0].body).toEqual({ email: "ada@example.com", password: "secret password" });
});

test.each([
  ["The email or password is not right.", 401],
  ["Too many failed sign-ins. Try again in 15 minutes.", 429],
])("shows the server's reason when sign-in fails: %s", async (detail, status) => {
  stubApi({ "POST /api/auth/sign-in": () => Response.json({ detail }, { status }) });
  render(<AuthForm mode="sign-in" />);
  fill("Email", "ada@example.com");
  fill("Password", "wrong");
  fireEvent.click(screen.getByRole("button", { name: "Sign in" }));
  expect((await screen.findByRole("alert")).textContent).toBe(detail);
  expect(router.replace).not.toHaveBeenCalled();
});

test("asks for both fields before signing in", () => {
  const calls = stubApi({});
  render(<AuthForm mode="sign-in" />);
  fill("Email", "   ");
  fireEvent.click(screen.getByRole("button", { name: "Sign in" }));
  expect(screen.getByText("Enter your email")).toBeTruthy();
  expect(screen.getByText("Enter your password")).toBeTruthy();
  expect(screen.getByLabelText("Email").getAttribute("aria-invalid")).toBe("true");
  expect(calls).toEqual([]);
});

test("checks the sign-up details before creating the account", () => {
  const calls = stubApi({});
  render(<AuthForm mode="sign-up" />);
  fill("Email", "ada");
  fill("Password", "short");
  fireEvent.click(screen.getByRole("button", { name: "Create account" }));
  expect(screen.getByText("Enter an email like name@example.com")).toBeTruthy();
  expect(screen.getByText("Use at least 8 characters")).toBeTruthy();
  expect(calls).toEqual([]);
});

test("refuses a password longer than 128 characters", () => {
  const calls = stubApi({});
  render(<AuthForm mode="sign-up" />);
  fill("Email", "ada@example.com");
  fill("Password", "x".repeat(129));
  fireEvent.click(screen.getByRole("button", { name: "Create account" }));
  expect(screen.getByText("Use at most 128 characters")).toBeTruthy();
  expect(calls).toEqual([]);
});

test("creates an account and opens the problem library", async () => {
  const calls = stubApi({ "POST /api/auth/sign-up": () => Response.json({ id: 1, email: "ada@example.com" }, { status: 201 }) });
  render(<AuthForm mode="sign-up" />);
  fill("Email", "ada@example.com");
  fill("Password", "long enough");
  fireEvent.click(screen.getByRole("button", { name: "Create account" }));
  await waitFor(() => expect(router.replace).toHaveBeenCalledWith("/"));
  expect(calls[0].body).toEqual({ email: "ada@example.com", password: "long enough" });
});

test("links to sign-up from sign-in only while sign-up is open", () => {
  const { rerender } = render(<AuthForm mode="sign-in" signUpOpen={false} />);
  expect(screen.queryByRole("link", { name: "Create one" })).toBeNull();
  rerender(<AuthForm mode="sign-in" signUpOpen />);
  expect(screen.getByRole("link", { name: "Create one" }).getAttribute("href")).toMatch(/^\/signup\/?$/);
});
