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
