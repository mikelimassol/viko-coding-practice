import { editor, expect, expectCode, paste, read, results, test } from "./fixtures.ts";

const SOLUTION = read("binary-search", "solution.py");

test("a problem goes from the starter to solved, and the draft survives a reload", async ({ page }) => {
  await page.goto("/");
  await page.getByLabel("Search titles").fill("binary");
  await page.getByRole("link", { name: "Binary Search", exact: true }).click();
  await expectCode(page, read("binary-search", "starter.py"));

  await page.getByRole("button", { name: "Submit" }).click();
  await expect(results(page).getByText(/^(Wrong answer|Runtime error)$/).first()).toBeVisible();

  await paste(page, SOLUTION);
  await page.getByRole("button", { name: "Submit" }).click();
  await expect(results(page).getByText("Accepted")).toBeVisible();
  await expect(page.getByText("Solved", { exact: true })).toBeVisible();

  await page.reload();
  await expectCode(page, SOLUTION);
  await expect(page.getByText("Solved", { exact: true })).toBeVisible();

  await page.getByRole("tab", { name: "Attempts" }).click();
  await expect(page.getByRole("tabpanel").getByRole("listitem")).toHaveCount(2);
  await page.getByRole("button", { name: /Accepted/ }).click();
  await expect(page.getByRole("tabpanel").getByText(/hidden cases passed/)).toBeVisible();

  await page.getByRole("link", { name: "Problems" }).click();
  await expect(page.getByRole("row", { name: /Binary Search(?! Tree)/ }).getByText("Solved")).toBeVisible();
});

test("a class-based problem marks the step that failed, then is accepted", async ({ page }) => {
  await page.goto("/problem/?slug=linked-list");
  await expect(results(page).getByText("lst.pop() # expected 7", { exact: true })).toBeVisible();

  await page.getByRole("button", { name: "Run", exact: true }).click();
  const failed = results(page).locator("[aria-current=step]").first();
  await expect(failed).toContainText("lst.pop()");
  await expect(failed).toContainText("Returned None");

  await paste(page, read("linked-list", "solution.py"));
  await page.getByRole("button", { name: "Submit" }).click();
  await expect(results(page).getByText("Accepted")).toBeVisible();
  await expect(results(page).locator("[aria-current=step]")).toHaveCount(0);
});

test("typing is saved without running", async ({ page }) => {
  await page.goto("/problem/?slug=binary-search");
  await paste(page, "answer = 42");
  await expect(page.getByText("Saving…")).toBeVisible();
  await expect(page.getByText("Saved", { exact: true })).toBeVisible();
  await page.reload();
  await expectCode(page, "answer = 42");
});

test("code typed just before leaving is saved", async ({ page }) => {
  await page.goto("/problem/?slug=binary-search");
  await paste(page, "answer = 43");
  // The first reload leaves the page, which saves. Its own answer can be older than that save.
  await page.reload();
  await page.reload();
  await expectCode(page, "answer = 43");
});

test("the shortcuts run and submit without changing the code", async ({ page }) => {
  await page.goto("/problem/?slug=binary-search");
  await paste(page, SOLUTION);
  await page.keyboard.press("ControlOrMeta+Enter");
  await expect(results(page).getByText("2 of 2 cases passed")).toBeVisible();
  await page.keyboard.press("ControlOrMeta+Shift+Enter");
  await expect(results(page).getByText(/hidden cases passed/)).toBeVisible();
  await expectCode(page, SOLUTION);
});

test("Python indents by four spaces, and the keyboard can leave the editor", async ({ page }) => {
  await page.goto("/problem/?slug=binary-search");
  await paste(page, "def f():");
  await page.keyboard.press("Enter");
  await page.keyboard.type("pass");
  await expectCode(page, "def f():\n    pass");
  // The first Escape may only dismiss the completions that typing brought up.
  await page.keyboard.press("Escape");
  await page.keyboard.press("Escape");
  await page.keyboard.press("Tab");
  await expect(editor(page)).not.toBeFocused();
});

test("code that fails to load reports later samples as not run, with its output", async ({ page }) => {
  await page.goto("/problem/?slug=binary-search");
  await paste(page, 'print("loading")\n1 / 0\ndef find(search_list, value): pass');
  await page.getByRole("button", { name: "Run", exact: true }).click();
  await expect(results(page).getByText(/ZeroDivisionError: .*\(line 2\)/)).toBeVisible();
  await expect(results(page).getByText("Not run")).toBeVisible();
  await expect(results(page).getByText("loading", { exact: true })).toBeVisible();
});

test("Show solution asks first, can be copied, and Escape closes it", async ({ page, context }) => {
  await context.grantPermissions(["clipboard-read", "clipboard-write"]);
  await page.goto("/problem/?slug=binary-search");
  await page.getByRole("button", { name: "Show solution" }).click();
  const dialog = page.getByRole("dialog");
  await dialog.getByRole("button", { name: "Show solution" }).click();
  await expect(dialog.locator(".cm-content")).toContainText("def find");
  await dialog.getByRole("button", { name: "Copy" }).click();
  await expect(dialog.getByRole("button", { name: "Copied" })).toBeVisible();
  expect(await page.evaluate(() => navigator.clipboard.readText())).toBe(SOLUTION);
  await page.keyboard.press("Escape");
  await expect(dialog).toBeHidden();
  await expectCode(page, read("binary-search", "starter.py"));
});
