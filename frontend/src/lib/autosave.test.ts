import { afterEach, beforeEach, expect, test, vi } from "vitest";
import { stubApi } from "@/components/test-api";
import { DraftSaver } from "./autosave";

const PUT = "PUT /api/exercises/echo/draft";
const done = () => new Response(null, { status: 204 });

beforeEach(() => vi.useFakeTimers());

afterEach(() => {
  vi.useRealTimers();
  vi.unstubAllGlobals();
});

/** A draft endpoint whose answers the test releases one at a time. */
function heldApi() {
  const answers: ((response: Response) => void)[] = [];
  const calls = stubApi({ [PUT]: () => new Promise((resolve) => answers.push(resolve)) });
  return { calls, answers };
}

const settle = () => vi.advanceTimersByTimeAsync(0);
const codes = (calls: { body: unknown }[]) => calls.map((call) => (call.body as { code: string }).code);

test("saves once, 800 ms after the last edit", async () => {
  const calls = stubApi({ [PUT]: done });
  const saver = new DraftSaver("echo", "start");
  saver.edit("a");
  await vi.advanceTimersByTimeAsync(799);
  saver.edit("ab");
  await vi.advanceTimersByTimeAsync(799);
  expect(calls).toEqual([]);
  expect(saver.status).toBe("saving");
  await vi.advanceTimersByTimeAsync(1);
  expect(codes(calls)).toEqual(["ab"]);
  expect(saver.status).toBe("saved");
});

test("does not save code that is already saved", async () => {
  const calls = stubApi({ [PUT]: done });
  const saver = new DraftSaver("echo", "start");
  saver.edit("a");
  saver.edit("start");
  expect(saver.status).toBe("saved");
  await vi.advanceTimersByTimeAsync(1000);
  saver.flush();
  expect(calls).toEqual([]);
});

test("sends one save at a time, with the newest code last", async () => {
  const { calls, answers } = heldApi();
  const saver = new DraftSaver("echo", "start");
  saver.edit("a");
  await vi.advanceTimersByTimeAsync(800);
  saver.edit("b");
  await vi.advanceTimersByTimeAsync(800);
  saver.edit("c");
  await vi.advanceTimersByTimeAsync(800);
  expect(codes(calls)).toEqual(["a"]);
  answers[0](done());
  await settle();
  expect(codes(calls)).toEqual(["a", "c"]);
  expect(saver.status).toBe("saving");
  answers[1](done());
  await settle();
  expect(saver.status).toBe("saved");
});

test("undoing an edit while its save is in flight saves the undo too", async () => {
  const { calls, answers } = heldApi();
  const saver = new DraftSaver("echo", "start");
  saver.edit("a");
  await vi.advanceTimersByTimeAsync(800);
  saver.edit("start");
  expect(saver.status).toBe("saving");
  answers[0](done());
  await settle();
  expect(codes(calls)).toEqual(["a", "start"]);
});

test("reports a failed save and retries on request", async () => {
  let up = false;
  const calls = stubApi({ [PUT]: () => (up ? done() : new Response("", { status: 500 })) });
  const saver = new DraftSaver("echo", "start");
  saver.edit("a");
  await vi.advanceTimersByTimeAsync(800);
  expect(saver.status).toBe("failed");
  up = true;
  await saver.save();
  expect(saver.status).toBe("saved");
  expect(codes(calls)).toEqual(["a", "a"]);
});

test("flushes at once, outliving the page, even behind a save in flight", async () => {
  const { calls } = heldApi();
  const saver = new DraftSaver("echo", "start");
  saver.edit("a");
  saver.flush();
  expect(codes(calls)).toEqual(["a"]);
  expect(vi.mocked(fetch).mock.calls[0][1]).toMatchObject({ keepalive: true });
  saver.flush();
  expect(codes(calls)).toEqual(["a"]);
  saver.edit("b");
  saver.flush();
  expect(codes(calls)).toEqual(["a", "b"]);
});

test("judging waits for a save in flight, then counts as the save", async () => {
  const { calls, answers } = heldApi();
  const saver = new DraftSaver("echo", "start");
  saver.edit("a");
  await vi.advanceTimersByTimeAsync(800);
  const send = vi.fn(async () => "result");
  const judged = saver.judge(send);
  await settle();
  expect(send).not.toHaveBeenCalled();
  answers[0](done());
  expect(await judged).toBe("result");
  expect(send).toHaveBeenCalledWith("a");

  saver.edit("b");
  await saver.judge(send);
  expect(send).toHaveBeenLastCalledWith("b");
  expect(saver.status).toBe("saved");
  await vi.advanceTimersByTimeAsync(1000);
  expect(codes(calls)).toEqual(["a"]);
});

test("code typed while judging is saved, and is not mistaken for the judged code", async () => {
  const calls = stubApi({ [PUT]: done });
  const saver = new DraftSaver("echo", "start");
  saver.edit("judged");
  let finish: (value: string) => void = () => {};
  const judged = saver.judge(() => new Promise<string>((resolve) => (finish = resolve)));
  await settle();
  saver.edit("newer");
  await vi.advanceTimersByTimeAsync(800);
  expect(codes(calls)).toEqual(["newer"]);
  finish("result");
  await judged;
  expect(saver.status).toBe("saved");
  saver.edit("judged");
  await vi.advanceTimersByTimeAsync(800);
  expect(codes(calls)).toEqual(["newer", "judged"]);
});

test("a failed judgement still saves the code", async () => {
  const calls = stubApi({ [PUT]: done });
  const saver = new DraftSaver("echo", "start");
  saver.edit("a");
  await expect(saver.judge(() => Promise.reject(new Error("503")))).rejects.toThrow("503");
  await settle();
  expect(codes(calls)).toEqual(["a"]);
  expect(saver.status).toBe("saved");
});

test("tells subscribers when the status changes", () => {
  stubApi({ [PUT]: done });
  const saver = new DraftSaver("echo", "start");
  const listener = vi.fn();
  const stop = saver.subscribe(listener);
  saver.edit("a");
  saver.edit("ab");
  expect(listener).toHaveBeenCalledOnce();
  stop();
});
