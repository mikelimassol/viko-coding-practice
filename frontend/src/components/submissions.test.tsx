// @vitest-environment jsdom
import { cleanup, fireEvent, render, screen, waitFor, within } from "@testing-library/react";
import { afterEach, beforeEach, expect, test, vi } from "vitest";
import { Submissions } from "./submissions";
import { stubApi } from "./test-api";
import { attempt, EXERCISE } from "./test-exercise";

const navigation = vi.hoisted(() => ({ search: "" }));
vi.mock("next/navigation", () => ({ useSearchParams: () => new URLSearchParams(navigation.search) }));
vi.mock("./code-editor", () => ({ CodeEditor: ({ value }: { value: string }) => <pre>{value}</pre> }));

const ZONE = encodeURIComponent(Intl.DateTimeFormat().resolvedOptions().timeZone);
const PROGRESS = `GET /api/progress?tz=${ZONE}`;
const SUBMITS = "GET /api/attempts?kind=submit&limit=20";
const submit = (id: number, rest: object = {}) => attempt({ id, kind: "submit", title: `Echo ${id}`, ...rest });
const page = (items: object[], nextBefore: number | null = null) => () => Response.json({ items, nextBefore });

type Routes = Parameters<typeof stubApi>[0];
function open(routes: Routes = {}) {
  const calls = stubApi({
    [PROGRESS]: () =>
      Response.json({
        solvedByDifficulty: { easy: 2, medium: 1, hard: 0 },
        totalByDifficulty: { easy: 60, medium: 90, hard: 48 },
        submits: 12,
        streakDays: 1,
      }),
    "GET /api/exercises": () =>
      Response.json({
        items: [
          { ...EXERCISE, status: "solved" },
          { ...EXERCISE, slug: "untried", title: "Untried" },
        ],
      }),
    [SUBMITS]: page([submit(9), submit(8)]),
    ...routes,
  });
  render(<Submissions />);
  return calls;
}

const titles = () => screen.queryAllByRole("button", { name: /^Echo/ }).map((button) => button.textContent);
const choose = (label: string, value: string) => fireEvent.change(screen.getByLabelText(label), { target: { value } });

beforeEach(() => {
  navigation.search = "";
  localStorage.clear();
  window.history.replaceState(null, "", "/submissions/");
});

afterEach(() => {
  cleanup();
  vi.unstubAllGlobals();
});

test("shows the progress and the submits", async () => {
  open();
  const progress = within(await screen.findByLabelText("Progress"));
  for (const text of ["2 of 60", "1 of 90", "0 of 48", "12", "1 day"]) expect(progress.getByText(text)).toBeTruthy();
  await screen.findByRole("button", { name: "Echo 9" });
  expect(titles()).toEqual(["Echo 9", "Echo 8"]);
  expect(screen.queryByRole("button", { name: "Load more" })).toBeNull();
});

test("filters, keeps the filters in the URL and offers only problems with attempts", async () => {
  open({
    "GET /api/attempts?slug=echo&kind=submit&limit=20": page([submit(8)]),
    "GET /api/attempts?slug=echo&verdict=timeout&kind=submit&limit=20": page([submit(7)]),
    "GET /api/attempts?slug=echo&verdict=timeout&limit=20": page([]),
  });
  await screen.findByRole("option", { name: "Echo" });
  expect(screen.queryByRole("option", { name: "Untried" })).toBeNull();
  choose("Problem", "echo");
  await waitFor(() => expect(titles()).toEqual(["Echo 8"]));
  choose("Verdict", "timeout");
  await waitFor(() => expect(titles()).toEqual(["Echo 7"]));
  choose("Show", "all");
  expect(await screen.findByText("No attempts match these filters.")).toBeTruthy();
  expect(window.location.search).toBe("?slug=echo&verdict=timeout&kind=all");
  fireEvent.click(screen.getByRole("button", { name: "Clear filters" }));
  await waitFor(() => expect(titles()).toEqual(["Echo 9", "Echo 8"]));
  expect(window.location.search).toBe("");
});

test("remembers the filters for the next visit", async () => {
  const routes = { "GET /api/attempts?verdict=timeout&kind=submit&limit=20": page([submit(7)]) };
  open(routes);
  await screen.findByRole("button", { name: "Echo 9" });
  choose("Verdict", "timeout");
  await waitFor(() => expect(titles()).toEqual(["Echo 7"]));

  cleanup();
  window.history.replaceState(null, "", "/submissions/");
  open(routes);
  await waitFor(() => expect(titles()).toEqual(["Echo 7"]));
  expect(window.location.search).toBe("?verdict=timeout");
});

test("starts from the filters in the URL and ignores unknown ones", async () => {
  navigation.search = "slug=gone&verdict=nonsense&kind=run";
  open({ "GET /api/attempts?slug=gone&kind=run&limit=20": page([submit(5)]) });
  expect(await screen.findByRole("button", { name: "Echo 5" })).toBeTruthy();
  expect(screen.getByLabelText<HTMLSelectElement>("Problem").value).toBe("gone");
  expect(screen.getByLabelText<HTMLSelectElement>("Verdict").value).toBe("");
});

test("loads more until the last page, and can retry a page that failed", async () => {
  let up = false;
  open({
    [SUBMITS]: page([submit(9), submit(8)], 8),
    [`${SUBMITS}&before=8`]: () =>
      up ? page([submit(3)])() : Response.json({ detail: "Database down" }, { status: 503 }),
  });
  fireEvent.click(await screen.findByRole("button", { name: "Load more" }));
  expect((await screen.findByRole("alert")).textContent).toContain("Database down");
  up = true;
  fireEvent.click(screen.getByRole("button", { name: "Load more" }));
  await waitFor(() => expect(titles()).toEqual(["Echo 9", "Echo 8", "Echo 3"]));
  expect(screen.queryByRole("button", { name: "Load more" })).toBeNull();
  expect(screen.queryByRole("alert")).toBeNull();
});

test("opens an attempt with a link to the workspace, and goes back to the same list", async () => {
  open({
    [SUBMITS]: page([submit(9)], 9),
    [`${SUBMITS}&before=9`]: page([submit(3)]),
    "GET /api/attempts/3": () => Response.json(submit(3, { code: "old code" })),
  });
  fireEvent.click(await screen.findByRole("button", { name: "Load more" }));
  fireEvent.click(await screen.findByRole("button", { name: "Echo 3" }));
  expect(await screen.findByText("old code")).toBeTruthy();
  expect(screen.getByRole("heading", { level: 1, name: "Echo 3" })).toBeTruthy();
  expect(screen.getByRole("link", { name: "Open in workspace" }).getAttribute("href")).toMatch(/^\/problem\/?\?slug=echo$/);
  fireEvent.click(screen.getByRole("button", { name: "Back to submissions" }));
  expect(titles()).toEqual(["Echo 9", "Echo 3"]);
  expect(document.activeElement?.textContent).toBe("Echo 3");
});

test("says when there is nothing yet", async () => {
  open({ [SUBMITS]: page([]) });
  expect(await screen.findByText(/No submits yet/)).toBeTruthy();
  expect(screen.queryByRole("button", { name: "Clear filters" })).toBeNull();
});
