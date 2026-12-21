import { expect, paste, read, results, test } from "./fixtures.ts";

test("Continue opens the next unsolved problem, and solving it moves the course on", async ({ page }) => {
  await page.goto("/");
  await page.getByRole("link", { name: "Course" }).click();
  await expect(page.getByRole("heading", { name: "Essentials course" })).toBeVisible();
  await expect(page.getByText(/^0 of \d+ solved$/).first()).toBeVisible();

  const arrays = page.getByRole("region", { name: "1. Arrays and hashing" });
  await arrays.getByRole("button", { name: "Read the lesson" }).click();
  await expect(arrays.getByRole("heading", { name: "Common mistakes" })).toBeVisible();

  await page.getByRole("link", { name: /^Continue: / }).click();
  await expect(page).toHaveURL(/slug=gift-card-pair/);
  await paste(page, read("gift-card-pair", "solution.py"));
  await page.getByRole("button", { name: "Submit" }).click();
  await expect(results(page).getByText("Accepted")).toBeVisible();

  await page.getByRole("link", { name: "Course" }).click();
  await expect(arrays.getByText("1 of 4 solved")).toBeVisible();
  await expect(arrays.getByText("Solved", { exact: true })).toBeVisible();
  await page.getByRole("link", { name: /^Continue: / }).click();
  await expect(page).toHaveURL(/slug=same-mix-drinks/);
});
