// @vitest-environment jsdom
import { act, cleanup, renderHook, waitFor } from "@testing-library/react";
import { afterEach, beforeEach, expect, test, vi } from "vitest";
import { ADA, signedIn, signedOut, stubApi } from "@/components/test-api";
import { api } from "./api";
import { isSignUpOpen, resetSession, signIn, signOut, signUp, useSession } from "./session";

beforeEach(() => resetSession());

afterEach(() => {
  cleanup();
  vi.unstubAllGlobals();
});

test("is unknown until the server says who is signed in", async () => {
  stubApi({ "GET /api/auth/me": signedIn });
  const { result } = renderHook(() => useSession());
  expect(result.current).toBeUndefined();
  await waitFor(() => expect(result.current).toEqual(ADA));
});

test("is signed out when the server has no session", async () => {
  stubApi({ "GET /api/auth/me": signedOut });
  const { result } = renderHook(() => useSession());
  await waitFor(() => expect(result.current).toBeNull());
});

test("signing in, up and out update every user of the session", async () => {
  const calls = stubApi({
    "GET /api/auth/me": signedOut,
    "POST /api/auth/sign-in": signedIn,
    "POST /api/auth/sign-up": signedIn,
    "POST /api/auth/sign-out": () => new Response(null, { status: 204 }),
  });
  const { result } = renderHook(() => useSession());
  await waitFor(() => expect(result.current).toBeNull());

  await act(() => signIn("ada@example.com", "secret password"));
  expect(result.current).toEqual(ADA);
  expect(calls.at(-1)).toEqual({
    key: "POST /api/auth/sign-in",
    body: { email: "ada@example.com", password: "secret password" },
  });
  await act(() => signOut());
  expect(result.current).toBeNull();
  await act(() => signUp("ada@example.com", "secret password"));
  expect(result.current).toEqual(ADA);
  expect(calls.at(-1)?.key).toBe("POST /api/auth/sign-up");
});

test("a check that answers after signing in does not sign the user out", async () => {
  let answerCheck: (response: Response) => void = () => {};
  stubApi({
    "GET /api/auth/me": () => new Promise((resolve) => (answerCheck = resolve)),
    "POST /api/auth/sign-in": signedIn,
  });
  const { result } = renderHook(() => useSession());
  await act(() => signIn("ada@example.com", "secret password"));
  await act(async () => answerCheck(signedOut()));
  expect(result.current).toEqual(ADA);
});

test("a 401 from any other call signs the user out", async () => {
  stubApi({ "GET /api/auth/me": signedIn, "GET /api/exercises": signedOut });
  const { result } = renderHook(() => useSession());
  await waitFor(() => expect(result.current).toEqual(ADA));
  await act(() => api("/api/exercises").catch(() => undefined));
  expect(result.current).toBeNull();
});

test("a wrong password does not count as the session ending", async () => {
  stubApi({
    "GET /api/auth/me": signedIn,
    "POST /api/auth/sign-in": () => Response.json({ detail: "The email or password is not right." }, { status: 401 }),
  });
  const { result } = renderHook(() => useSession());
  await waitFor(() => expect(result.current).toEqual(ADA));
  await act(() => signIn("ada@example.com", "wrong").catch(() => undefined));
  expect(result.current).toEqual(ADA);
});

test("reports whether sign-up is open", async () => {
  stubApi({ "GET /api/auth/status": () => Response.json({ signupOpen: false }) });
  expect(await isSignUpOpen()).toBe(false);
});
