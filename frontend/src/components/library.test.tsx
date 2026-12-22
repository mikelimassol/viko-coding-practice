// @vitest-environment jsdom
import { cleanup, fireEvent, render, screen, within } from "@testing-library/react";
import { afterEach, beforeEach, expect, test, vi } from "vitest";
import { Library } from "./library";
import { stubApi } from "./test-api";

const navigation = vi.hoisted(() => ({ search: "" }));
vi.mock("next/navigation", () => ({ useSearchParams: () => new URLSearchParams(navigation.search) }));

const exercise = (slug: string, rest: object) => ({
  slug,
  title: slug,
  difficulty: "easy",
  topics: ["strings"],
  pattern: "arrays-hashing",
  favourite: false,
  status: "not_started",
  bestTimeSeconds: null,
  ...rest,
});
const ITEMS = [
  exercise("Anagram", { status: "solved", bestTimeSeconds: 425 }),
  exercise("Change", { difficulty: "medium", topics: ["dynamic-programming"], pattern: "dp-1d", status: "attempted" }),
  exercise("Pangram", { favourite: true }),
];

beforeEach(() => {
  navigation.search = "";
  localStorage.clear();
  window.history.replaceState(null, "", "/");
  stubApi({ "GET /api/exercises": () => Response.json({ items: ITEMS }) });
});

afterEach(() => {
  cleanup();
  vi.unstubAllGlobals();
});

const titles = () => screen.queryAllByRole("link").map((link) => link.textContent);
const choose = (label: string, value: string) => fireEvent.change(screen.getByLabelText(label), { target: { value } });

test("lists every exercise with its status and a link to its workspace", async () => {
  render(<Library />);
  const row = (await screen.findByRole("link", { name: "Change" })).closest("tr")!;
  expect(titles()).toEqual(["Anagram", "Change", "Pangram"]);
  expect(screen.getAllByText(/^Best/).map((best) => best.textContent)).toEqual(["Best 7:05"]);
  for (const text of ["Attempted", "Medium", "Dynamic programming"]) expect(within(row).getByText(text)).toBeTruthy();
  expect(screen.getByRole("link", { name: "Change" }).getAttribute("href")).toMatch(/^\/problem\/?\?slug=Change$/);
});

test.each([
  ["Difficulty", "medium", ["Change"], "?difficulty=medium"],
  ["Topic", "strings", ["Anagram", "Pangram"], "?topic=strings"],
  ["Pattern", "dp-1d", ["Change"], "?pattern=dp-1d"],
  ["Search titles", "GRAM", ["Anagram", "Pangram"], "?q=GRAM"],
])("filters by %s and keeps it in the URL", async (label, value, expected, search) => {
  render(<Library />);
  await screen.findByRole("link", { name: "Change" });
  choose(label, value);
  expect(titles()).toEqual(expected);
  expect(window.location.search).toBe(search);
});

test("starts from the filters in the URL and ignores unknown ones", async () => {
  navigation.search = "q=gram&difficulty=easy&pattern=nonsense&topic=nonsense";
  render(<Library />);
  await screen.findByRole("link", { name: "Anagram" });
  expect(titles()).toEqual(["Anagram", "Pangram"]);
});

test("shows only the favourites, together with the other filters, and keeps it in the URL", async () => {
  render(<Library />);
  const favourite = (await screen.findByRole("link", { name: "Pangram" })).closest("tr")!;
  expect(within(favourite).getByText("Favourite")).toBeTruthy();
  expect(screen.getAllByText("Favourite")).toHaveLength(1);
  fireEvent.click(screen.getByLabelText("Interview favourites"));
  expect(titles()).toEqual(["Pangram"]);
  expect(window.location.search).toBe("?favourites=true");
  choose("Difficulty", "medium");
  expect(titles()).toEqual([]);
  fireEvent.click(screen.getByRole("button", { name: "Clear filters" }));
  expect(titles()).toEqual(["Anagram", "Change", "Pangram"]);
  expect(window.location.search).toBe("");
});

test("starts with only the favourites when the URL says so", async () => {
  navigation.search = "favourites=true";
  render(<Library />);
  await screen.findByRole("link", { name: "Pangram" });
  expect(titles()).toEqual(["Pangram"]);
});

test("offers to clear filters that match nothing", async () => {
  navigation.search = "q=zzz";
  render(<Library />);
  fireEvent.click(await screen.findByRole("button", { name: "Clear filters" }));
  expect(titles()).toEqual(["Anagram", "Change", "Pangram"]);
  expect(window.location.search).toBe("");
});

test("remembers the filters for the next visit, until they are cleared", async () => {
  render(<Library />);
  await screen.findByRole("link", { name: "Change" });
  expect(screen.queryByRole("button", { name: "Clear filters" })).toBeNull();
  choose("Topic", "strings");
  fireEvent.click(screen.getByLabelText("Interview favourites"));
  fireEvent.click(screen.getByLabelText("Group by pattern"));

  cleanup();
  window.history.replaceState(null, "", "/");
  render(<Library />);
  await screen.findByRole("link", { name: "Pangram" });
  expect(titles()).toEqual(["Pangram"]);
  expect(window.location.search).toBe("?topic=strings&favourites=true&group=pattern");
  fireEvent.click(screen.getByRole("button", { name: "Clear filters" }));

  cleanup();
  window.history.replaceState(null, "", "/");
  render(<Library />);
  await screen.findByRole("link", { name: "Change" });
  expect(titles()).toEqual(["Anagram", "Pangram", "Change"]);
  expect(window.location.search).toBe("?group=pattern");
});

test("a link with filters shows its own, and does not replace the remembered ones", async () => {
  localStorage.setItem("library-filters", "difficulty=medium");
  navigation.search = "q=gram";
  render(<Library />);
  await screen.findByRole("link", { name: "Anagram" });
  expect(titles()).toEqual(["Anagram", "Pangram"]);
  expect(localStorage.getItem("library-filters")).toBe("difficulty=medium");
});

test("keeps the filters when the header link drops them from the URL", async () => {
  navigation.search = "q=change";
  const { rerender } = render(<Library />);
  await screen.findByRole("link", { name: "Change" });
  navigation.search = "";
  rerender(<Library />);
  expect(titles()).toEqual(["Change"]);
  expect(window.location.search).toBe("?q=change");
});

test("groups by pattern with solved counts for the whole pattern", async () => {
  navigation.search = "q=pangram";
  render(<Library />);
  await screen.findByRole("link", { name: "Pangram" });
  fireEvent.click(screen.getByLabelText("Group by pattern"));
  const group = screen.getByRole("region", { name: "Arrays & hashing" });
  expect(within(group).getByText("1 of 2 solved")).toBeTruthy();
  expect(titles()).toEqual(["Pangram"]);
  expect(screen.queryByRole("region", { name: "1-D dynamic programming" })).toBeNull();
  expect(window.location.search).toBe("?q=pangram&group=pattern");
});

test("solved counts cover only the favourites while those are shown", async () => {
  navigation.search = "favourites=true&group=pattern&q=pangram";
  render(<Library />);
  const group = await screen.findByRole("region", { name: "Arrays & hashing" });
  expect(within(group).getByText("0 of 1 solved")).toBeTruthy();
  expect(screen.getAllByText("0 of 1 solved")).toHaveLength(2);
  fireEvent.click(screen.getByLabelText("Interview favourites"));
  expect(within(group).getByText("1 of 2 solved")).toBeTruthy();
  expect(screen.getByText("1 of 3 solved")).toBeTruthy();
});

test("shows why the list could not be loaded", async () => {
  stubApi({ "GET /api/exercises": () => Response.json({ detail: "Database down" }, { status: 503 }) });
  render(<Library />);
  expect((await screen.findByRole("alert")).textContent).toContain("Database down");
});
