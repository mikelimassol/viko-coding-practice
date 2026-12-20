// @vitest-environment jsdom
import { cleanup, fireEvent, render, screen, waitFor } from "@testing-library/react";
import { afterEach, expect, test, vi } from "vitest";
import { stubApi } from "./test-api";
import { attempt, EXERCISE } from "./test-exercise";
import { Workspace } from "./workspace";

vi.mock("next/navigation", () => ({ useSearchParams: () => new URLSearchParams("slug=echo") }));
vi.mock("./diff-view", () => ({ DiffView: () => null }));
vi.mock("./code-editor", () => ({
  CodeEditor: ({ value, onChange }: { value: string; onChange?: (value: string) => void }) => (
    <textarea aria-label="Code" value={value} readOnly={!onChange} onChange={(event) => onChange?.(event.target.value)} />
  ),
}));

const TIMED = "GET /api/timed-run";
const START = "POST /api/exercises/echo/timed-run";
const END = "POST /api/timed-run/end";
const SUBMIT = "POST /api/exercises/echo/submit";
const DRAFT = "PUT /api/exercises/echo/draft";
const run = (rest: object = {}) => ({ slug: "echo", title: "Echo", timeLimitSeconds: 900, remainingMs: 900_000, ...rest });
const running = (rest: object = {}) => ({ [TIMED]: () => Response.json({ timedRun: run(rest) }) });

type Routes = Parameters<typeof stubApi>[0];
async function open(routes: Routes = {}, exercise: object = {}) {
  const calls = stubApi({
    "GET /api/exercises/echo": () => Response.json({ ...EXERCISE, ...exercise }),
    "GET /api/runner/status": () => Response.json({ available: true, reason: null }),
    [TIMED]: () => Response.json({ timedRun: null }),
    [START]: () => Response.json(run(), { status: 201 }),
    [END]: () => new Response(null, { status: 204 }),
    [SUBMIT]: () => Response.json(attempt({ kind: "submit", timedSeconds: 425 })),
    [DRAFT]: () => new Response(null, { status: 204 }),
    ...routes,
  });
  render(<Workspace />);
  const code = await screen.findByLabelText<HTMLTextAreaElement>("Code");
  return { calls, code };
}

const click = async (name: string) => fireEvent.click(await screen.findByRole("button", { name }));
const absent = (name: string) => expect(screen.queryByRole("button", { name })).toBeNull();
const sent = (calls: { key: string }[], key: string) => calls.filter((call) => call.key === key);

afterEach(() => {
  cleanup();
  vi.unstubAllGlobals();
});

test("starting asks for the limit, then restores the starter and hides Show solution", async () => {
  const { calls, code } = await open({}, { draft: "mine" });
  await click("Start timed test");
  const limit = screen.getByLabelText<HTMLInputElement>("Time limit in minutes");
  expect(limit.value).toBe("15");
  expect(screen.getByText(/Recommended for easy problems: 15 minutes/)).toBeTruthy();
  expect(screen.getByText(/Your code is replaced/)).toBeTruthy();
  expect(code.value).toBe("mine");
  fireEvent.change(limit, { target: { value: "20" } });
  await click("Replace my code and start");
  expect((await screen.findByRole("timer")).textContent).toBe("15:00");
  expect(calls.find((call) => call.key === START)?.body).toEqual({ timeLimitSeconds: 1200 });
  expect(code.value).toBe(EXERCISE.starter);
  await waitFor(() => expect(sent(calls, DRAFT)).toHaveLength(1));
  expect(screen.queryByRole("dialog")).toBeNull();
  absent("Show solution");
  absent("Start timed test");
});

test("the recommended time follows the difficulty, and an untouched starter needs no warning", async () => {
  await open({}, { difficulty: "hard" });
  await click("Start timed test");
  expect(screen.getByLabelText<HTMLInputElement>("Time limit in minutes").value).toBe("40");
  expect(screen.queryByText(/Your code is replaced/)).toBeNull();
  expect(screen.getByRole("button", { name: "Start" })).toBeTruthy();
});

test.each(["0", "", "1.5", "241"])("refuses a limit of %j minutes", async (value) => {
  const { calls } = await open();
  await click("Start timed test");
  fireEvent.change(screen.getByLabelText("Time limit in minutes"), { target: { value } });
  await click("Start");
  expect(screen.getByRole("alert").textContent).toContain("from 1 to 240");
  expect(sent(calls, START)).toHaveLength(0);
});

test("a start that fails keeps the code and says why", async () => {
  const { code } = await open(
    { [START]: () => Response.json({ detail: "Another timed test is still running." }, { status: 409 }) },
    { draft: "mine" },
  );
  await click("Start timed test");
  await click("Replace my code and start");
  expect((await screen.findByRole("alert")).textContent).toContain("still running");
  expect(code.value).toBe("mine");
});

test("a reload goes on with the time that is left", async () => {
  await open(running({ remainingMs: 125_000 }));
  expect((await screen.findByRole("timer")).textContent).toBe("2:05");
  absent("Show solution");
});

test("Show solution stays hidden until it is known whether a test is running", async () => {
  let answer: (response: Response) => void = () => undefined;
  await open({ [TIMED]: () => new Promise<Response>((resolve) => (answer = resolve)) });
  absent("Show solution");
  answer(Response.json({ timedRun: null }));
  expect(await screen.findByRole("button", { name: "Show solution" })).toBeTruthy();
});

test("a solved test shows its time and the best time, and brings Show solution back", async () => {
  await open(running(), { bestTimeSeconds: 500 });
  await screen.findByRole("timer");
  expect(screen.getByText("Best time 8:20")).toBeTruthy();
  await click("Submit");
  expect(await screen.findByText("Timed test solved in 7:05.")).toBeTruthy();
  expect(screen.getByText("Best time 7:05")).toBeTruthy();
  expect(screen.queryByRole("timer")).toBeNull();
  expect(screen.getByRole("button", { name: "Show solution" })).toBeTruthy();
});

test("a slower test keeps the best time", async () => {
  await open(running(), { bestTimeSeconds: 60 });
  await screen.findByRole("timer");
  await click("Submit");
  await screen.findByText("Timed test solved in 7:05.");
  expect(screen.getByText("Best time 1:00")).toBeTruthy();
});

test("Get help asks first, then ends the test and keeps the code", async () => {
  const { calls, code } = await open(running());
  fireEvent.change(code, { target: { value: "half done" } });
  await click("Get help");
  await click("Back to the test");
  expect(sent(calls, END)).toHaveLength(0);
  await click("Get help");
  await click("End the test");
  expect(await screen.findByRole("button", { name: "Show solution" })).toBeTruthy();
  expect(sent(calls, END)).toHaveLength(1);
  expect(screen.queryByRole("timer")).toBeNull();
  expect(code.value).toBe("half done");
});

test("when time runs out, Keep going returns to normal practice with the code kept", async () => {
  const { code } = await open(running({ remainingMs: 200 }));
  fireEvent.change(code, { target: { value: "half done" } });
  expect(await screen.findByText("Time is up")).toBeTruthy();
  expect(screen.queryByRole("timer")).toBeNull();
  absent("Show solution");
  await click("Keep going");
  expect(screen.queryByText("Time is up")).toBeNull();
  expect(screen.getByRole("button", { name: "Show solution" })).toBeTruthy();
  expect(code.value).toBe("half done");
});

test("a submit still being judged when time runs out can solve the test", async () => {
  let answer: (response: Response) => void = () => undefined;
  await open({ ...running({ remainingMs: 200 }), [SUBMIT]: () => new Promise<Response>((resolve) => (answer = resolve)) });
  await screen.findByRole("timer");
  await click("Submit");
  await waitFor(() => expect(screen.queryByRole("timer")).toBeNull());
  expect(screen.queryByText("Time is up")).toBeNull();
  answer(Response.json(attempt({ kind: "submit", timedSeconds: 900 })));
  expect(await screen.findByText("Timed test solved in 15:00.")).toBeTruthy();
  expect(screen.queryByText("Time is up")).toBeNull();
});

test("a test of another problem shows a link to it and leaves this one as it is", async () => {
  await open(running({ slug: "other", title: "Other" }));
  expect((await screen.findByRole("link", { name: "Other" })).getAttribute("href")).toMatch(/^\/problem\/?\?slug=other$/);
  expect(screen.getByRole("button", { name: "Show solution" })).toBeTruthy();
  absent("Start timed test");
  expect(screen.queryByRole("timer")).toBeNull();
});
