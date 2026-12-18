import { afterEach, expect, test, vi } from "vitest";
import { ApiError, api, onUnauthorized } from "./api";

afterEach(() => vi.unstubAllGlobals());

test("sends JSON with the session cookie and returns the parsed body", async () => {
  const fetch = vi.fn(async () => Response.json({ ok: true }));
  vi.stubGlobal("fetch", fetch);
  expect(await api("/api/thing", { method: "POST", json: { a: 1 } })).toEqual({ ok: true });
  expect(fetch).toHaveBeenCalledWith("/api/thing", {
    method: "POST",
    credentials: "include",
    headers: { "Content-Type": "application/json" },
    body: '{"a":1}',
  });
});

test("returns nothing for 204", async () => {
  vi.stubGlobal("fetch", vi.fn(async () => new Response(null, { status: 204 })));
  expect(await api("/api/thing", { method: "DELETE" })).toBeUndefined();
});

test("throws the server's message with the status", async () => {
  vi.stubGlobal("fetch", vi.fn(async () => Response.json({ detail: "Not found" }, { status: 404 })));
  const error = await api("/api/thing").catch((caught: unknown) => caught);
  expect(error).toBeInstanceOf(ApiError);
  expect(error).toMatchObject({ message: "Not found", status: 404 });
});

test("throws a generic message when the server gives none", async () => {
  vi.stubGlobal("fetch", vi.fn(async () => new Response("oops", { status: 500 })));
  await expect(api("/api/thing")).rejects.toMatchObject({ status: 500, message: "Something went wrong. Try again." });
});

test("turns a validation error into its message", async () => {
  const detail = [{ loc: ["body", "code"], msg: "Value error, code is over 20480 bytes", type: "value_error" }];
  vi.stubGlobal("fetch", vi.fn(async () => Response.json({ detail }, { status: 422 })));
  await expect(api("/api/thing")).rejects.toMatchObject({ status: 422, message: "Code is over 20480 bytes" });
});

test("reports an unreachable server as status 0", async () => {
  vi.stubGlobal("fetch", vi.fn(async () => Promise.reject(new TypeError("offline"))));
  await expect(api("/api/thing")).rejects.toMatchObject({ status: 0 });
});

test("tells listeners about a 401 unless the caller handles it", async () => {
  const listener = vi.fn();
  const stop = onUnauthorized(listener);
  vi.stubGlobal("fetch", vi.fn(async () => Response.json({ detail: "Sign in to continue." }, { status: 401 })));
  await expect(api("/api/thing", { quiet401: true })).rejects.toMatchObject({ status: 401 });
  expect(listener).not.toHaveBeenCalled();
  await expect(api("/api/thing")).rejects.toMatchObject({ status: 401 });
  expect(listener).toHaveBeenCalledOnce();
  stop();
});
