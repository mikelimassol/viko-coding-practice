// @vitest-environment jsdom
import { cleanup, fireEvent, render, screen, waitFor, within } from "@testing-library/react";
import { afterEach, beforeEach, expect, test, vi } from "vitest";
import { stubApi } from "./test-api";
import { EXERCISE } from "./test-exercise";
import { Workspace } from "./workspace";

vi.mock("next/navigation", () => ({ useSearchParams: () => new URLSearchParams("slug=echo") }));
vi.mock("./diff-view", () => ({ DiffView: () => null }));
vi.mock("./code-editor", () => ({
  CodeEditor: ({ value, onChange }: { value: string; onChange?: (value: string) => void }) => (
    <textarea aria-label="Code" value={value} readOnly={!onChange} onChange={(event) => onChange?.(event.target.value)} />
  ),
}));

const STATUS = "GET /api/tutor/status";
const MESSAGES = "GET /api/exercises/echo/tutor/messages";
const ASK = "POST /api/exercises/echo/tutor";
const CLEAR = "DELETE /api/exercises/echo/tutor/messages";
const RUN = "POST /api/exercises/echo/run";
const TIMED = "GET /api/timed-run";
const END = "POST /api/timed-run/end";
const NOW = "2026-12-21T10:00:00Z";
const message = (id: number, role: "user" | "assistant", content: string, action = "hint") => ({
  id,
  role,
  action,
  content,
  createdAt: NOW,
});

type Routes = Parameters<typeof stubApi>[0];
async function open(enabled: boolean, routes: Routes = {}) {
  const calls = stubApi({
    "GET /api/exercises/echo": () => Response.json(EXERCISE),
    "GET /api/runner/status": () => Response.json({ available: true, reason: null }),
    [TIMED]: () => Response.json({ timedRun: null }),
    [STATUS]: () => Response.json({ enabled }),
    [MESSAGES]: () => Response.json({ items: [message(1, "user", "Give me a hint."), message(2, "assistant", "Think **small**.")] }),
    [ASK]: (init) => {
      const { action, message: text } = JSON.parse(String(init.body));
      return Response.json({
        items: [message(3, "user", text ?? "Give me a hint.", action), message(4, "assistant", `Answer to ${action}`, action)],
      });
    },
    [CLEAR]: () => new Response(null, { status: 204 }),
    "PUT /api/exercises/echo/draft": () => new Response(null, { status: 204 }),
    ...routes,
  });
  render(<Workspace />);
  await screen.findByLabelText("Code");
  return calls;
}

const tutorButton = () => screen.findByRole("button", { name: "AI tutor" });

const sent = (calls: { key: string; body: unknown }[], key: string) => calls.filter((call) => call.key === key);
const drawer = () => screen.queryByRole("complementary", { name: "AI tutor" });

beforeEach(() => localStorage.clear());
afterEach(() => {
  cleanup();
  vi.unstubAllGlobals();
});

test("without a key the button looks off, and a click shows how to turn it on and sends nothing", async () => {
  const calls = await open(false);
  const button = await tutorButton();
  expect(button.getAttribute("aria-disabled")).toBe("true");
  expect(button.getAttribute("title")).toBe("AI tutor not configured");
  fireEvent.click(button);
  const dialog = screen.getByRole("dialog", { name: "AI tutor is not configured" });
  expect(dialog.textContent).toContain("AI tutor is not configured. Set LLM_API_KEY in .env and restart the app.");
  expect(drawer()).toBeNull();
  fireEvent.click(within(dialog).getByRole("button", { name: "OK" }));
  expect(screen.queryByRole("dialog")).toBeNull();
  expect(calls.filter((call) => call.key.includes("/tutor") && call.key !== STATUS)).toEqual([]);
  expect(drawer()).toBeNull();
});

test("the button opens and closes the drawer, which this browser remembers", async () => {
  await open(true);
  const button = await tutorButton();
  expect(button.getAttribute("aria-disabled")).toBe("false");
  expect(button.getAttribute("aria-expanded")).toBe("false");
  fireEvent.click(button);
  expect(button.getAttribute("aria-expanded")).toBe("true");
  expect(await screen.findByText("small")).toBeTruthy();
  expect(screen.getByText("Give me a hint.")).toBeTruthy();
  expect(localStorage.getItem("tutor-open")).toBe("true");
  fireEvent.click(button);
  expect(drawer()).toBeNull();
  expect(localStorage.getItem("tutor-open")).toBe("false");
});

test("a remembered open drawer comes back on the next visit", async () => {
  localStorage.setItem("tutor-open", "true");
  await open(true);
  await tutorButton();
  expect(drawer()).toBeTruthy();
  fireEvent.click(within(drawer()!).getByRole("button", { name: "Close" }));
  expect(drawer()).toBeNull();
});

test("a hint is sent with the code as it is now, and the answer joins the conversation", async () => {
  localStorage.setItem("tutor-open", "true");
  let answer: (response: Response) => void = () => undefined;
  const calls = await open(true, { [ASK]: () => new Promise((resolve) => (answer = resolve)) });
  await screen.findByText("small");
  fireEvent.change(screen.getByLabelText("Code"), { target: { value: "def echo(value): return 1" } });
  fireEvent.click(screen.getByRole("button", { name: "Hint" }));
  expect(await screen.findByText("The tutor is thinking…")).toBeTruthy();
  expect(screen.getByRole("button", { name: "Review" }).getAttribute("aria-disabled")).toBe("true");
  expect(sent(calls, ASK)[0].body).toEqual({ action: "hint", code: "def echo(value): return 1" });
  answer(Response.json({ items: [message(3, "user", "Give me a hint."), message(4, "assistant", "Look at `value`.")] }));
  expect(await screen.findByText("value")).toBeTruthy();
  expect(screen.queryByText("The tutor is thinking…")).toBeNull();
  expect(screen.getAllByText("Give me a hint.")).toHaveLength(2);
});

test("Enter sends a chat message and Shift+Enter does not, nor does Ctrl+Enter run the code", async () => {
  localStorage.setItem("tutor-open", "true");
  const calls = await open(true);
  await screen.findByText("small");
  const box = screen.getByLabelText("Message to the tutor");
  fireEvent.keyDown(box, { key: "Enter" });
  expect(sent(calls, ASK)).toHaveLength(0);
  fireEvent.change(box, { target: { value: "  Why a loop?  " } });
  fireEvent.keyDown(box, { key: "Enter", shiftKey: true });
  fireEvent.keyDown(box, { key: "Enter", ctrlKey: true });
  expect(sent(calls, ASK)).toHaveLength(0);
  expect(sent(calls, RUN)).toHaveLength(0);
  fireEvent.keyDown(box, { key: "Enter" });
  expect(await screen.findByText("Answer to chat")).toBeTruthy();
  expect(sent(calls, ASK)[0].body).toEqual({ action: "chat", code: EXERCISE.starter, message: "Why a loop?" });
  expect((box as HTMLTextAreaElement).value).toBe("");
});

test("a failed request says why and keeps the message to send again", async () => {
  localStorage.setItem("tutor-open", "true");
  await open(true, {
    [ASK]: () => Response.json({ detail: "The AI tutor failed: the provider refused LLM_API_KEY. Try again." }, { status: 502 }),
  });
  await screen.findByText("small");
  const box = screen.getByLabelText<HTMLTextAreaElement>("Message to the tutor");
  fireEvent.change(box, { target: { value: "Help" } });
  fireEvent.click(screen.getByRole("button", { name: "Send" }));
  expect((await screen.findByRole("alert")).textContent).toContain("refused LLM_API_KEY");
  expect(box.value).toBe("Help");
});

test("a full solution is asked for only after a confirm step", async () => {
  localStorage.setItem("tutor-open", "true");
  const calls = await open(true);
  await screen.findByText("small");
  fireEvent.click(screen.getByRole("button", { name: "Ask AI for a full solution" }));
  const dialog = screen.getByRole("dialog", { name: "Ask for a full solution?" });
  fireEvent.click(within(dialog).getByRole("button", { name: "Cancel" }));
  expect(sent(calls, ASK)).toHaveLength(0);
  fireEvent.click(screen.getByRole("button", { name: "Ask AI for a full solution" }));
  fireEvent.click(screen.getByRole("button", { name: "Ask for a solution" }));
  expect(await screen.findByText("Answer to solution")).toBeTruthy();
  expect(sent(calls, ASK)[0].body).toEqual({ action: "solution", code: EXERCISE.starter });
});

test("New conversation deletes the messages", async () => {
  localStorage.setItem("tutor-open", "true");
  const calls = await open(true);
  await screen.findByText("small");
  fireEvent.click(screen.getByRole("button", { name: "New conversation" }));
  await waitFor(() => expect(screen.queryByText("small")).toBeNull());
  expect(sent(calls, CLEAR)).toHaveLength(1);
  expect(screen.getByText(/Ask for a hint, a review/)).toBeTruthy();
  expect(screen.getByRole("button", { name: "New conversation" }).getAttribute("aria-disabled")).toBe("true");
});

test("a timed test hides the tutor, and Get help brings it back", async () => {
  localStorage.setItem("tutor-open", "true");
  const run = { slug: "echo", title: "Echo", timeLimitSeconds: 900, remainingMs: 900_000 };
  await open(true, {
    [TIMED]: () => Response.json({ timedRun: run }),
    [END]: () => new Response(null, { status: 204 }),
  });
  await screen.findByRole("timer");
  expect(screen.queryByRole("button", { name: "AI tutor" })).toBeNull();
  expect(drawer()).toBeNull();
  fireEvent.click(screen.getByRole("button", { name: "Get help" }));
  fireEvent.click(screen.getByRole("button", { name: "End the test" }));
  expect(await screen.findByRole("button", { name: "AI tutor" })).toBeTruthy();
  expect(drawer()).toBeTruthy();
});
