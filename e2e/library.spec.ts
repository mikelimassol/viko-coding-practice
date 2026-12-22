import { readFileSync } from "node:fs";
import { EXERCISES, expect, test } from "./fixtures.ts";

const FAVOURITES: string[] = JSON.parse(readFileSync(new URL("favourites.json", EXERCISES), "utf8"));

test("the favourites can be shown alone, and stay after a reload", async ({ page }) => {
  await page.goto("/");
  const rows = page.getByRole("row").filter({ has: page.getByRole("link") });
  await expect(rows.filter({ hasText: "Favourite" })).toHaveCount(FAVOURITES.length);
  await page.getByLabel("Interview favourites").check();
  await expect(rows).toHaveCount(FAVOURITES.length);

  await page.getByLabel(/^Pattern/).selectOption("intervals");
  await expect(page.getByRole("link", { name: "Join Recordings" })).toBeVisible();
  await expect(page.getByRole("link", { name: "Cancel Fewest Bookings" })).toHaveCount(0);

  await page.reload();
  await expect(page.getByLabel("Interview favourites")).toBeChecked();
  await expect(page.getByRole("link", { name: "Rooms Needed" })).toBeVisible();
  await expect(page.getByRole("link", { name: "Cancel Fewest Bookings" })).toHaveCount(0);
  await page.screenshot({ path: "screenshots/library-favourites.png" });
  await page.setViewportSize({ width: 375, height: 812 });
  await page.screenshot({ path: "screenshots/library-favourites-phone.png" });
});

test("the filters are remembered until they are cleared", async ({ page, context }) => {
  await page.goto("/");
  await page.getByLabel(/^Pattern/).selectOption("intervals");
  await page.getByLabel(/^Difficulty/).selectOption("medium");
  await page.getByLabel("Group by pattern").check();
  const link = page.getByRole("link", { name: "Join Recordings" });
  await link.click();
  await expect(page.getByRole("heading", { level: 1, name: "Join Recordings" })).toBeVisible();

  const problems = page.getByRole("link", { name: "Problems", exact: true });
  await problems.click();
  await expect(page.getByLabel(/^Pattern/)).toHaveValue("intervals");
  await expect(page.getByLabel(/^Difficulty/)).toHaveValue("medium");
  await expect(page).toHaveURL(/pattern=intervals/);
  // The link to the page that is already open changes nothing.
  await problems.click();
  await expect(page).toHaveURL(/pattern=intervals/);
  await expect(page.getByLabel(/^Pattern/)).toHaveValue("intervals");

  const tab = await context.newPage();
  await tab.goto("/");
  await expect(tab.getByLabel(/^Pattern/)).toHaveValue("intervals");
  await expect(tab.getByLabel("Group by pattern")).toBeChecked();
  await tab.screenshot({ path: "screenshots/library-filtered.png" });
  await tab.getByRole("button", { name: "Clear filters" }).click();
  await expect(tab.getByLabel(/^Pattern/)).toHaveValue("");
  await tab.goto("/");
  await expect(tab.getByRole("link", { name: "Join Recordings" })).toBeVisible();
  await expect(tab.getByLabel(/^Pattern/)).toHaveValue("");
  await expect(tab.getByRole("button", { name: "Clear filters" })).toHaveCount(0);
});
