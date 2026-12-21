import { expect, paste, results, test } from "./fixtures.ts";

const CASES = [
  { name: "a wrong answer", code: "def find(search_list, value):\n    return 0\n", verdict: "Wrong answer" },
  {
    name: "a timeout",
    code: "def find(search_list, value):\n    while True:\n        pass\n",
    verdict: "Time limit exceeded",
  },
  { name: "a syntax error", code: "def find(search_list, value:\n    return 0\n", verdict: "Syntax error" },
];

for (const { name, code, verdict } of CASES) {
  test(`Submit reports ${name}`, async ({ page }) => {
    await page.goto("/problem/?slug=binary-search");
    await paste(page, code);
    await page.getByRole("button", { name: "Submit" }).click();
    await expect(results(page).getByText(verdict, { exact: true }).first()).toBeVisible();
    await page.getByRole("tab", { name: "Attempts" }).click();
    await expect(page.getByRole("tabpanel").getByText(verdict).first()).toBeVisible();
  });
}

test("with the runner down, Run and Submit are off and the page says how to fix it", async ({ page }) => {
  await page.route("**/api/runner/status", (route) =>
    route.fulfill({ json: { available: false, reason: "Docker is not running" } }),
  );
  let judged = false;
  await page.route("**/api/exercises/*/run", (route) => {
    judged = true;
    return route.continue();
  });
  await page.goto("/problem/?slug=binary-search");
  await expect(
    page.getByText(
      "Code runner unavailable: Docker is not running. Start Docker and run scripts/start-mac.sh (it builds the runner image).",
    ),
  ).toBeVisible();
  const run = page.getByRole("button", { name: "Run", exact: true });
  await expect(run).toHaveAttribute("aria-disabled", "true");
  await expect(page.getByRole("button", { name: "Submit" })).toHaveAttribute("aria-disabled", "true");
  await run.click({ force: true });
  await page.keyboard.press("ControlOrMeta+Enter");
  await expect(page.getByRole("button", { name: "Show solution" })).toBeEnabled();
  expect(judged).toBe(false);
});
