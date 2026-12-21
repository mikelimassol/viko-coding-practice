import { expect, paste, read, results, test } from "./fixtures.ts";

// run.sh starts the app without LLM_API_KEY, so the tutor is off.
test("without a key the tutor is greyed out and explains itself, and the rest still works", async ({ page }) => {
  const tutorRequests: string[] = [];
  page.on("request", (request) => {
    if (request.url().includes("/tutor") && !request.url().endsWith("/api/tutor/status")) tutorRequests.push(request.url());
  });
  await page.goto("/problem/?slug=binary-search");
  const tutor = page.getByRole("button", { name: "AI tutor" });
  await expect(tutor).toHaveAttribute("aria-disabled", "true");
  await expect(tutor).toHaveAttribute("title", "AI tutor not configured");

  // Playwright waits for an aria-disabled button to turn on; a person can click it as it is.
  await tutor.click({ force: true });
  const popup = page.getByRole("dialog", { name: "AI tutor is not configured" });
  await expect(popup).toContainText("Set LLM_API_KEY in .env and restart the app.");
  await popup.getByRole("button", { name: "OK" }).click();
  await expect(popup).toBeHidden();
  await expect(page.getByRole("complementary", { name: "AI tutor" })).toHaveCount(0);

  await page.getByRole("button", { name: "Run", exact: true }).click();
  await expect(results(page).getByText(/^(Wrong answer|Runtime error)$/).first()).toBeVisible();
  await paste(page, read("binary-search", "solution.py"));
  await page.getByRole("button", { name: "Submit" }).click();
  await expect(results(page).getByText("Accepted")).toBeVisible();

  await page.getByRole("button", { name: "Show solution" }).click();
  const solution = page.getByRole("dialog", { name: "Show the solution?" });
  await solution.getByRole("button", { name: "Show solution" }).click();
  await expect(page.getByRole("dialog", { name: "Solution" }).locator(".cm-content")).toContainText("def find");
  expect(tutorRequests).toEqual([]);
});
