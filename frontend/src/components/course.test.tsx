// @vitest-environment jsdom
import { cleanup, fireEvent, render, screen, within } from "@testing-library/react";
import { afterEach, expect, test, vi } from "vitest";
import type { Course } from "@/lib/types";
import { CoursePage } from "./course";
import { stubApi } from "./test-api";

const exercise = (slug: string, status: "solved" | "attempted" | "not_started", difficulty = "easy" as const) => ({
  slug,
  title: slug.replace("-", " "),
  difficulty,
  status,
});

const COURSE: Course = {
  chapters: [
    {
      pattern: "stack",
      title: "Stacks",
      lesson: "## When to use it\n\nWhen the **latest** thing comes first.",
      exercises: [exercise("matching-brackets", "solved"), exercise("next-warmer", "attempted")],
      solved: 1,
    },
    {
      pattern: "heaps",
      title: "Heaps",
      lesson: "## When to use it\n\nTop k.",
      exercises: [exercise("top-tags", "not_started")],
      solved: 0,
    },
  ],
  next: exercise("next-warmer", "attempted"),
};

afterEach(() => {
  cleanup();
  vi.unstubAllGlobals();
});

test("the course shows overall and chapter progress, and Continue opens the next unsolved problem", async () => {
  stubApi({ "GET /api/course": () => Response.json(COURSE) });
  render(<CoursePage />);
  expect(await screen.findByText("1 of 3 solved")).toBeTruthy();
  const progress = screen.getByRole("progressbar", { name: "Course progress" }) as HTMLProgressElement;
  expect([progress.value, progress.max]).toEqual([1, 3]);
  const continueLink = screen.getByRole("link", { name: "Continue: next warmer" });
  // next/link drops the trailing slash outside a Next build.
  expect(continueLink.getAttribute("href")).toMatch(/^\/problem\/?\?slug=next-warmer$/);

  const stacks = screen.getByRole("region", { name: "1. Stacks" });
  expect(within(stacks).getByText("1 of 2 solved")).toBeTruthy();
  expect(within(stacks).getByText("Solved")).toBeTruthy();
  expect(within(stacks).getByText("Attempted")).toBeTruthy();
  expect(within(stacks).getByRole("link", { name: "matching brackets" }).getAttribute("href")).toMatch(
    /^\/problem\/?\?slug=matching-brackets$/,
  );
  const heaps = screen.getByRole("region", { name: "2. Heaps" });
  expect(within(heaps).getByText("0 of 1 solved")).toBeTruthy();
  expect(within(heaps).getByText("Not started")).toBeTruthy();
});

test("a lesson opens and closes on request, as formatted text", async () => {
  stubApi({ "GET /api/course": () => Response.json(COURSE) });
  render(<CoursePage />);
  const stacks = await screen.findByRole("region", { name: "1. Stacks" });
  const toggle = within(stacks).getByRole("button", { name: "Read the lesson" });
  expect(toggle.getAttribute("aria-expanded")).toBe("false");
  expect(within(stacks).queryByText("latest")).toBeNull();
  fireEvent.click(toggle);
  expect(toggle.getAttribute("aria-expanded")).toBe("true");
  expect(within(stacks).getByRole("heading", { name: "When to use it" })).toBeTruthy();
  expect(within(stacks).getByText("latest").tagName).toBe("STRONG");
  fireEvent.click(within(stacks).getByRole("button", { name: "Hide the lesson" }));
  expect(within(stacks).queryByText("latest")).toBeNull();
});

test("with everything solved there is no Continue, but a note", async () => {
  stubApi({ "GET /api/course": () => Response.json({ ...COURSE, next: null }) });
  render(<CoursePage />);
  expect(await screen.findByText("You have solved every problem in the course.")).toBeTruthy();
  expect(screen.queryByRole("link", { name: /Continue/ })).toBeNull();
});

test("a failure to load says why", async () => {
  stubApi({ "GET /api/course": () => Response.json({ detail: "Try again later." }, { status: 500 }) });
  render(<CoursePage />);
  expect((await screen.findByRole("alert")).textContent).toBe("Try again later.");
});
