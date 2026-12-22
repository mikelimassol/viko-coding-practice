// @vitest-environment jsdom
import { act, cleanup, fireEvent, render, screen, waitFor, within } from "@testing-library/react";
import { afterEach, beforeEach, expect, test, vi } from "vitest";
import { stubApi } from "./test-api";
import { attempt, EXERCISE, sample } from "./test-exercise";
import { Workspace } from "./workspace";

const navigation = vi.hoisted(() => ({ search: "slug=echo" }));
vi.mock("next/navigation", () => ({ useSearchParams: () => new URLSearchParams(navigation.search) }));
// CodeMirror needs real layout; Playwright covers it.
vi.mock("./diff-view", () => ({
  DiffView: ({ before, after }: Record<"before" | "after", { label: string; code: string }>) => (
    <p>{`${before.label}: ${before.code} | ${after.label}: ${after.code}`}</p>
  ),
}));
vi.mock("./code-editor", () => ({
  CodeEditor: ({ value, onChange }: { value: string; onChange?: (value: string) => void }) => (
    <textarea aria-label="Code" value={value} readOnly={!onChange} onChange={(event) => onChange?.(event.target.value)} />
  ),
}));

const GET = "GET /api/exercises/echo";
const RUN = "POST /api/exercises/echo/run";
const SUBMIT = "POST /api/exercises/echo/submit";
const DRAFT = "PUT /api/exercises/echo/draft";
const STATUS = "GET /api/runner/status";
const ATTEMPTS = "GET /api/attempts?slug=echo&kind=submit&limit=20";
const TIMED = "GET /api/timed-run";
const SETUP = "Code runner unavailable: Docker is not reachable. Start Docker and run scripts/start-mac.sh (it builds the runner image).";

type Routes = Parameters<typeof stubApi>[0];
const stub = (routes: Routes = {}) =>
  stubApi({
    [GET]: () => Response.json(EXERCISE),
    [STATUS]: () => Response.json({ available: true, reason: null }),
    [TIMED]: () => Response.json({ timedRun: null }),
    [DRAFT]: () => new Response(null, { status: 204 }),
    [RUN]: () => Response.json(attempt()),
    [SUBMIT]: () => Response.json(attempt({ kind: "submit" })),
    [ATTEMPTS]: () => Response.json({ items: [], nextBefore: null }),
    ...routes,
  });

beforeEach(() => {
  navigation.search = "slug=echo";
});

afterEach(() => {
  cleanup();
  vi.unstubAllGlobals();
});

const editor = () => screen.findByLabelText<HTMLTextAreaElement>("Code");
const click = (name: string) => fireEvent.click(screen.getByRole("button", { name }));
const button = (name: string) => screen.getByRole("button", { name });
// aria-disabled rather than disabled, so a button keeps the focus while it is off.
const isOff = (name: string) => button(name).getAttribute("aria-disabled") === "true";

async function open(routes?: Routes) {
  const calls = stub(routes);
  render(<Workspace />);
  const code = await editor();
  return { calls, code };
}

test("shows the prompt, examples, sample cases, attribution and starter", async () => {
  const { code } = await open();
  expect(code.value).toBe(EXERCISE.starter);
  expect(screen.getByRole("heading", { level: 1, name: "Echo" })).toBeTruthy();
  expect(screen.getByRole("table")).toBeTruthy();
  expect(screen.getByRole("heading", { name: "Examples" })).toBeTruthy();
  expect(screen.queryByRole("heading", { name: "Constraints" })).toBeNull();
  expect(screen.getByText("shout('a')")).toBeTruthy();
  expect(screen.getByRole("link", { name: "Exercism" }).getAttribute("href")).toBe("https://example.com/echo");
  expect(screen.getByText(/Wikipedia/)).toBeTruthy();
});

test("shows a class-based sample as lines of Python", async () => {
  const samples = [{ script: [{ run: "lst = LinkedList()" }, { run: "lst.pop()", expected: null }] }];
  await open({ [GET]: () => Response.json({ ...EXERCISE, samples }) });
  expect(screen.getByText("lst = LinkedList()")).toBeTruthy();
  expect(screen.getByText("lst.pop() # expected None")).toBeTruthy();
});

test("opens the saved draft, even an empty one", async () => {
  const { code } = await open({ [GET]: () => Response.json({ ...EXERCISE, draft: "" }) });
  expect(code.value).toBe("");
});

test.each(["", "slug=nope"])("says when there is no such problem (%j)", async (search) => {
  navigation.search = search;
  stub();
  render(<Workspace />);
  expect(await screen.findByText("No such problem")).toBeTruthy();
});

test("runs the current code and shows the result", async () => {
  const { calls, code } = await open();
  fireEvent.change(code, { target: { value: "new code" } });
  click("Run");
  expect(isOff("Running…")).toBe(true);
  expect(isOff("Submit")).toBe(true);
  expect(await screen.findByText("Accepted")).toBeTruthy();
  expect(calls.find((call) => call.key === RUN)?.body).toEqual({ code: "new code" });
  expect(screen.getByText("Saved")).toBeTruthy();
  expect(isOff("Run")).toBe(false);
  expect(screen.getByText("Attempted")).toBeTruthy();
});

test("running keeps the focus and announces the verdict", async () => {
  await open();
  const live = screen.getByTestId("verdict");
  expect(live.getAttribute("role")).toBe("status");
  button("Run").focus();
  click("Run");
  expect(document.activeElement).toBe(button("Running…"));
  await waitFor(() => expect(live.textContent).toBe("Accepted, 2 of 2 cases passed"));
  expect(document.activeElement).toBe(button("Run"));
});

test("an accepted submit marks the problem as solved", async () => {
  await open();
  click("Submit");
  expect(await screen.findByText("Solved")).toBeTruthy();
});

test.each([
  ["runs", {}, RUN],
  ["submits", { shiftKey: true }, SUBMIT],
])("the keyboard shortcut %s once", async (_name, keys, route) => {
  const { calls, code } = await open();
  fireEvent.keyDown(code, { key: "Enter", metaKey: true, ...keys });
  fireEvent.keyDown(code, { key: "Enter", ctrlKey: true, ...keys });
  await screen.findByText("Accepted");
  expect(calls.filter((call) => call.key.startsWith("POST")).map((call) => call.key)).toEqual([route]);
});

test("an unavailable runner disables Run and Submit until it is back", async () => {
  let available = false;
  const { calls, code } = await open({
    [STATUS]: () => Response.json({ available, reason: available ? null : "Docker is not reachable" }),
  });
  expect(await screen.findByText(SETUP)).toBeTruthy();
  expect(isOff("Run")).toBe(true);
  expect(isOff("Submit")).toBe(true);
  fireEvent.keyDown(code, { key: "Enter", metaKey: true });
  click("Run");
  available = true;
  click("Check again");
  await waitFor(() => expect(isOff("Run")).toBe(false));
  expect(screen.queryByText(SETUP)).toBeNull();
  expect(calls.some((call) => call.key === RUN)).toBe(false);
});

test("a run that fails says why, checks the runner again and still saves the code", async () => {
  const { calls, code } = await open({ [RUN]: () => Response.json({ detail: SETUP }, { status: 503 }) });
  fireEvent.change(code, { target: { value: "kept" } });
  click("Run");
  expect((await screen.findByRole("alert")).textContent).toContain(SETUP);
  await waitFor(() => expect(calls.find((call) => call.key === DRAFT)?.body).toEqual({ code: "kept" }));
  expect(calls.filter((call) => call.key === STATUS)).toHaveLength(2);
});

test("reset asks first, then restores and saves the starter", async () => {
  const { calls, code } = await open({ [GET]: () => Response.json({ ...EXERCISE, draft: "mine" }) });
  click("Reset");
  click("Cancel");
  expect(code.value).toBe("mine");
  click("Reset");
  click("Replace my code");
  expect(code.value).toBe(EXERCISE.starter);
  await waitFor(() => expect(calls.find((call) => call.key === DRAFT)?.body).toEqual({ code: EXERCISE.starter }));
});

test("show solution asks first, then shows it without touching the code", async () => {
  const dryRuns = EXERCISE.samples.map(() => ({ sections: [{ title: "Look", code: null, figures: [{ type: "text", text: "Hi" }] }] }));
  const { calls, code } = await open({ [`${GET}/solution`]: () => Response.json({ code: "def echo(v): return v", explanation: "## Idea\n\nGive it back.", dryRuns }) });
  fireEvent.click(await screen.findByRole("button", { name: "Show solution" }));
  expect(calls.some((call) => call.key.endsWith("/solution"))).toBe(false);
  const dialog = screen.getByRole("dialog");
  fireEvent.click(within(dialog).getByRole("button", { name: "Show solution" }));
  await waitFor(() => expect(within(dialog).getByLabelText<HTMLTextAreaElement>("Code").value).toBe("def echo(v): return v"));
  expect(within(dialog).getByRole("heading", { name: "Look" })).toBeTruthy();
  fireEvent.click(within(dialog).getByRole("button", { name: "Explanation" }));
  expect(within(dialog).getByRole("heading", { name: "Idea" })).toBeTruthy();
  expect(within(dialog).getByText("Give it back.")).toBeTruthy();
  expect(within(dialog).getByRole("button", { name: "Copy" })).toBeTruthy();
  fireEvent.click(within(dialog).getByRole("button", { name: "Close" }));
  expect(screen.queryByRole("dialog")).toBeNull();
  expect(code.value).toBe(EXERCISE.starter);
});

test("sends unsaved code when the page is hidden or left", async () => {
  const { calls, code } = await open();
  fireEvent.change(code, { target: { value: "one" } });
  await act(async () => void window.dispatchEvent(new Event("pagehide")));
  fireEvent.change(code, { target: { value: "two" } });
  cleanup();
  expect(calls.filter((call) => call.key === DRAFT).map((call) => call.body)).toEqual([{ code: "one" }, { code: "two" }]);
});

test("a failed save says so and can be retried", async () => {
  let up = false;
  const { code } = await open({ [DRAFT]: () => new Response(up ? null : "", { status: up ? 204 : 500 }) });
  fireEvent.change(code, { target: { value: "x" } });
  expect(screen.getByText("Saving…")).toBeTruthy();
  expect(await screen.findByText("Not saved", {}, { timeout: 2000 })).toBeTruthy();
  up = true;
  click("Save now");
  expect(await screen.findByText("Saved")).toBeTruthy();
});

test("the Attempts tab lists attempts, refreshes after a run and opens one read-only", async () => {
  const stored = attempt({ kind: "submit", verdict: "wrong_answer", passedCount: 1, code: "old code", sampleResults: [sample({ status: "wrong_answer", actual: 9 })] });
  let items: object[] = [];
  const { code } = await open({
    [ATTEMPTS]: () => Response.json({ items, nextBefore: null }),
    "GET /api/attempts/7": () => Response.json(stored),
  });
  fireEvent.click(screen.getByRole("tab", { name: "Attempts" }));
  expect(await screen.findByText(/No submits yet/)).toBeTruthy();
  items = [stored];
  click("Submit");
  const panel = within(screen.getByRole("tabpanel"));
  fireEvent.click(await panel.findByRole("button", { name: /Wrong answer.*Submit.*1 of 2/ }));
  expect((await panel.findByLabelText<HTMLTextAreaElement>("Code")).value).toBe("old code");
  expect(panel.getByText("9")).toBeTruthy();
  expect(code.value).toBe(EXERCISE.starter);
  const back = panel.getByRole("button", { name: "Back to attempts" });
  expect(document.activeElement).toBe(back);
  fireEvent.click(back);
  expect(document.activeElement).toBe(panel.getByRole("button", { name: /Wrong answer/ }));
});

const ALL_ATTEMPTS = "GET /api/attempts?slug=echo&limit=20";

async function openAttempt(routes: Routes = {}) {
  const stored = attempt({ kind: "submit", code: "old code" });
  const opened = await open({
    [ATTEMPTS]: () => Response.json({ items: [stored], nextBefore: null }),
    "GET /api/attempts/7": () => Response.json(stored),
    ...routes,
  });
  fireEvent.click(screen.getByRole("tab", { name: "Attempts" }));
  fireEvent.click(await screen.findByRole("button", { name: /Accepted.*Submit/ }));
  await screen.findByRole("button", { name: "Load into editor" });
  return opened;
}

test("the Attempts tab shows runs only when asked to", async () => {
  await open({
    [ATTEMPTS]: () => Response.json({ items: [attempt({ id: 2, kind: "submit" })], nextBefore: null }),
    [ALL_ATTEMPTS]: () => Response.json({ items: [attempt({ id: 3 }), attempt({ id: 2, kind: "submit" })], nextBefore: null }),
  });
  fireEvent.click(screen.getByRole("tab", { name: "Attempts" }));
  await screen.findByRole("button", { name: /Accepted.*Submit/ });
  expect(screen.queryByRole("button", { name: /Accepted.*Run/ })).toBeNull();
  fireEvent.click(screen.getByLabelText("Include runs"));
  expect(await screen.findByRole("button", { name: /Accepted.*Run/ })).toBeTruthy();
  expect(screen.getByRole("button", { name: /Accepted.*Submit/ })).toBeTruthy();
});

test("an attempt is loaded into the editor and saved, but only after asking", async () => {
  const { calls, code } = await openAttempt();
  click("Load into editor");
  click("Cancel");
  expect(code.value).toBe(EXERCISE.starter);
  click("Load into editor");
  click("Replace my code");
  expect(code.value).toBe("old code");
  expect(screen.queryByRole("dialog")).toBeNull();
  await waitFor(() => expect(calls.find((call) => call.key === DRAFT)?.body).toEqual({ code: "old code" }));
});

test("an attempt is compared with the code in the editor", async () => {
  const { calls, code } = await openAttempt();
  fireEvent.change(code, { target: { value: "new code" } });
  click("Compare with current");
  expect(screen.getByText("This attempt: old code | Your current code: new code")).toBeTruthy();
  fireEvent.keyDown(window, { key: "Enter", metaKey: true });
  expect(calls.some((call) => call.key === RUN)).toBe(false);
  click("Close");
  fireEvent.change(code, { target: { value: "old code" } });
  click("Compare with current");
  expect(screen.getByText(/is the same as this attempt/)).toBeTruthy();
});

test("the arrow keys move between tabs", async () => {
  await open();
  fireEvent.keyDown(screen.getByRole("tab", { name: "Description" }), { key: "ArrowRight" });
  expect(screen.getByRole("tab", { name: "Attempts" }).getAttribute("aria-selected")).toBe("true");
  expect(document.activeElement).toBe(screen.getByRole("tab", { name: "Attempts" }));
});

const pressed = () => within(screen.getByRole("group", { name: "Show" })).getByRole("button", { pressed: true }).textContent;

test("on a narrow screen, a run moves to the results and loading an attempt to the code", async () => {
  await openAttempt();
  expect(pressed()).toBe("Problem");
  click("Run");
  expect(pressed()).toBe("Results");
  await screen.findByText("The sample cases pass. Submit to check the hidden cases too.");
  click("Load into editor");
  click("Replace my code");
  expect(pressed()).toBe("Code");
});

test("the columns, and the editor and results, have handles between them", async () => {
  await open();
  expect(screen.getByRole("separator", { name: "Resize the columns" })).toBeTruthy();
  expect(screen.getByRole("separator", { name: "Resize the editor and the results" })).toBeTruthy();
});
