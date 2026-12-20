import { expect, expectCode, paste, read, test } from "./fixtures.ts";

const SOLUTION = read("binary-search", "solution.py");
const STARTER = read("binary-search", "starter.py");

test("an old attempt is compared with the current code, then loaded into the editor", async ({ page }) => {
  await page.request.post("/api/exercises/binary-search/submit", { data: { code: SOLUTION } });
  await page.request.put("/api/exercises/binary-search/draft", { data: { code: STARTER } });
  await page.goto("/problem/?slug=binary-search");
  await expectCode(page, STARTER);
  await page.getByRole("tab", { name: "Attempts" }).click();
  await page.getByRole("button", { name: /Accepted/ }).click();

  await page.getByRole("button", { name: "Compare with current" }).click();
  const dialog = page.getByRole("dialog");
  await expect(dialog.getByRole("textbox", { name: "This attempt" })).toContainText("while low <= high");
  await expect(dialog.getByRole("textbox", { name: "Your current code" })).toContainText("pass");
  await expect(dialog.locator(".cm-changedLine").first()).toBeVisible();
  await page.screenshot({ path: "screenshots/compare.png" });
  await page.keyboard.press("Escape");
  await expect(dialog).toBeHidden();

  await page.getByRole("button", { name: "Load into editor" }).click();
  await page.screenshot({ path: "screenshots/attempt.png" });
  await page.getByRole("button", { name: "Replace my code" }).click();
  await expect(page.getByText("Saved", { exact: true })).toBeVisible();
  await page.reload();
  await expectCode(page, SOLUTION);
});

test("runs join the Attempts tab only when asked for, and the list refreshes", async ({ page }) => {
  await page.goto("/problem/?slug=binary-search");
  await page.getByRole("tab", { name: "Attempts" }).click();
  await expect(page.getByText(/No submits yet/)).toBeVisible();
  await paste(page, SOLUTION);
  await page.getByRole("button", { name: "Run", exact: true }).click();
  await expect(page.getByTestId("verdict")).toHaveText(/Accepted/);
  await expect(page.getByText(/No submits yet/)).toBeVisible();
  await page.getByLabel("Include runs").check();
  const rows = page.getByRole("tabpanel").getByRole("listitem");
  await expect(rows).toHaveCount(1);
  await page.getByRole("button", { name: "Submit" }).click();
  await expect(rows).toHaveCount(2);
});

test("the submissions page shows progress, filters, more pages and the way back to a problem", async ({ page }) => {
  // Code with a syntax error needs no container, so many attempts are quick to make.
  for (let count = 0; count < 21; count += 1) {
    await page.request.post("/api/exercises/anagram/submit", { data: { code: "def (:" } });
  }
  await page.request.post("/api/exercises/binary-search/submit", { data: { code: SOLUTION } });

  await page.goto("/");
  await page.getByRole("link", { name: "Submissions" }).click();
  const progress = page.getByLabel("Progress");
  await expect(progress).toContainText("22");
  await expect(progress).toContainText("1 day");
  const rows = page.getByRole("row").filter({ has: page.getByRole("button") });
  await expect(rows).toHaveCount(20);
  await page.screenshot({ path: "screenshots/submissions.png" });
  await page.getByRole("button", { name: "Load more" }).click();
  await expect(rows).toHaveCount(22);

  await page.getByLabel("Verdict").selectOption("accepted");
  await expect(rows).toHaveCount(1);
  await page.reload();
  await expect(rows).toHaveCount(1);
  await page.setViewportSize({ width: 375, height: 812 });
  await page.screenshot({ path: "screenshots/submissions-phone.png" });
  await page.setViewportSize({ width: 1280, height: 720 });
  await page.getByRole("button", { name: "Binary Search", exact: true }).click();
  await expect(page.getByText(/hidden cases passed/)).toBeVisible();
  await page.screenshot({ path: "screenshots/submission-detail.png" });
  await page.getByRole("link", { name: "Open in workspace" }).click();
  await expect(page.getByRole("heading", { level: 1, name: "Binary Search" })).toBeVisible();
});
