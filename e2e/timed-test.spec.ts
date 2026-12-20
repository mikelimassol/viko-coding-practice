import { expect, expectCode, paste, read, test } from "./fixtures.ts";

const SOLUTION = read("binary-search", "solution.py");
const STARTER = read("binary-search", "starter.py");
const URL = "/problem/?slug=binary-search";

test("a timed test is started, survives a reload and is solved, with a best time", async ({ page }) => {
  await page.request.put("/api/exercises/binary-search/draft", { data: { code: SOLUTION } });
  await page.goto(URL);
  await page.getByRole("button", { name: "Start timed test" }).click();
  await page.getByLabel("Time limit in minutes").fill("10");
  await page.screenshot({ path: "screenshots/timed-start.png" });
  await page.getByRole("button", { name: "Replace my code and start" }).click();
  const timer = page.getByRole("timer");
  await expect(timer).toHaveText(/^(10:00|9:5\d)$/);
  await expectCode(page, STARTER);
  await expect(page.getByText("Saved", { exact: true })).toBeVisible();

  await page.reload();
  await expect(timer).toHaveText(/^9:\d\d$/);
  await expect(page.getByRole("button", { name: "Show solution" })).toHaveCount(0);
  await page.screenshot({ path: "screenshots/timed-running.png" });

  await paste(page, SOLUTION);
  await page.getByRole("button", { name: "Submit" }).click();
  await expect(page.getByText(/^Timed test solved in 0:\d\d\.$/)).toBeVisible();
  await expect(page.getByText(/^Best time 0:\d\d$/)).toBeVisible();
  await expect(page.getByRole("button", { name: "Show solution" })).toBeVisible();
  await page.screenshot({ path: "screenshots/timed-solved.png" });
  await page.goto("/?q=binary+search");
  await expect(page.getByText(/^Best 0:\d\d$/)).toBeVisible();
  await page.screenshot({ path: "screenshots/library-best-time.png" });
});

test("a test that runs over is not finished, and practice goes on", async ({ page }) => {
  await page.request.post("/api/exercises/binary-search/timed-run", { data: { timeLimitSeconds: 3 } });
  await page.goto(URL);
  await expect(page.getByRole("timer")).toBeVisible();
  await paste(page, SOLUTION);
  await expect(page.getByRole("dialog")).toContainText("Time is up");
  await page.screenshot({ path: "screenshots/timed-up.png" });
  await page.getByRole("button", { name: "Keep going" }).click();
  await expectCode(page, SOLUTION);
  await page.getByRole("button", { name: "Submit" }).click();
  await expect(page.getByText("Solved", { exact: true })).toBeVisible();
  await expect(page.getByText(/Best time/)).toHaveCount(0);
  await expect(page.getByRole("button", { name: "Start timed test" })).toBeVisible();
});

test("Get help ends the test, and another problem links to a running one", async ({ page }) => {
  await page.request.post("/api/exercises/binary-search/timed-run", { data: { timeLimitSeconds: 600 } });
  await page.goto("/problem/?slug=anagram");
  await page.getByRole("link", { name: "Binary Search" }).click();
  await page.getByRole("button", { name: "Get help" }).click();
  await page.getByRole("button", { name: "End the test" }).click();
  await expect(page.getByRole("button", { name: "Show solution" })).toBeVisible();
  await page.reload();
  await expect(page.getByRole("button", { name: "Start timed test" })).toBeVisible();
  await expect(page.getByRole("timer")).toHaveCount(0);
});
