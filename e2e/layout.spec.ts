import type { Locator, Page } from "@playwright/test";
import { editor, expect, expectCode, paste, read, results, test } from "./fixtures.ts";

const URL = "/problem/?slug=binary-search";
const SOLUTION = read("binary-search", "solution.py");
const PHONE = { width: 375, height: 812 };

const columns = (page: Page) => page.getByRole("separator", { name: "Resize the columns" });
const left = async (handle: Locator) => (await handle.boundingBox())!.x;

async function drag(page: Page, handle: Locator, x: number, y: number) {
  const box = (await handle.boundingBox())!;
  const [startX, startY] = [box.x + box.width / 2, box.y + box.height / 2];
  await page.mouse.move(startX, startY);
  await page.mouse.down();
  await page.mouse.move(startX + x, startY + y, { steps: 5 });
  await page.mouse.up();
}

/** Turns the tutor on in the browser only, so no provider is called. */
async function fakeTutor(page: Page) {
  await page.route("**/api/tutor/status", (route) => route.fulfill({ json: { enabled: true } }));
  await page.route("**/tutor/messages", (route) => route.fulfill({ json: { items: [] } }));
}

const fits = (page: Page) =>
  page.evaluate(() => document.documentElement.scrollWidth <= document.documentElement.clientWidth);

/** Whether something ends above the bar that a phone has at the bottom of the screen. */
async function clear(page: Page, part: Locator) {
  const [box, run] = [await part.boundingBox(), await page.getByRole("button", { name: "Run", exact: true }).boundingBox()];
  return box!.y + box!.height < run!.y;
}

test("the columns are dragged, remembered, moved by keyboard and reset", async ({ page }) => {
  await page.goto(URL);
  const handle = columns(page);
  const start = await left(handle);
  await drag(page, handle, 200, 0);
  expect(Math.abs((await left(handle)) - start - 200)).toBeLessThan(5);

  await page.reload();
  expect(Math.abs((await left(handle)) - start - 200)).toBeLessThan(5);

  await handle.focus();
  await page.keyboard.press("ArrowLeft");
  expect(await left(handle)).toBeLessThan(start + 190);

  await handle.dblclick();
  await expect(async () => expect(Math.abs((await left(handle)) - start)).toBeLessThan(5)).toPass();

  const rows = page.getByRole("separator", { name: "Resize the editor and the results" });
  const top = (await rows.boundingBox())!.y;
  await drag(page, rows, 0, -100);
  expect(Math.abs((await rows.boundingBox())!.y - top + 100)).toBeLessThan(5);
});

test("the tutor is a third column with widths of its own", async ({ page }) => {
  await fakeTutor(page);
  await page.goto(URL);
  const alone = await left(columns(page));
  await page.getByRole("button", { name: "AI tutor" }).click();
  await expect(columns(page)).toHaveCount(2);
  const second = columns(page).nth(1);
  const start = await left(second);
  await drag(page, second, -80, 0);
  await page.screenshot({ path: "screenshots/layout-tutor.png" });

  await page.reload();
  expect(Math.abs((await left(second)) - start + 80)).toBeLessThan(5);
  await page.getByRole("complementary", { name: "AI tutor" }).getByRole("button", { name: "Close" }).click();
  await expect(columns(page)).toHaveCount(1);
  expect(Math.abs((await left(columns(page))) - alone)).toBeLessThan(5);
});

test("a phone shows one part of the workspace at a time", async ({ page }) => {
  await page.setViewportSize(PHONE);
  await fakeTutor(page);
  await page.goto(URL);
  const show = page.getByRole("group", { name: "Show" });
  await expect(page.getByRole("tabpanel")).toBeVisible();
  await expect(columns(page)).toBeHidden();
  await expect(editor(page)).toBeHidden();
  await page.screenshot({ path: "screenshots/phone-problem.png" });

  await show.getByRole("button", { name: "Code" }).click();
  await paste(page, SOLUTION);
  await expect(page.getByRole("tabpanel")).toBeHidden();
  expect(await clear(page, editor(page).locator("xpath=ancestor::*[contains(@class, 'cm-editor')]"))).toBe(true);
  await page.screenshot({ path: "screenshots/phone-code.png" });

  await page.getByRole("button", { name: "Submit" }).click();
  await expect(results(page).getByText("Accepted")).toBeVisible();
  await page.screenshot({ path: "screenshots/phone-results.png" });

  await show.getByRole("button", { name: "Tutor" }).click();
  expect(await clear(page, page.getByRole("button", { name: "Send" }))).toBe(true);
  await page.screenshot({ path: "screenshots/phone-tutor.png" });
  await show.getByRole("button", { name: "Code" }).click();

  await expect(page.getByRole("button", { name: "Reset" })).toBeHidden();
  await page.getByRole("button", { name: "More" }).click();
  await page.screenshot({ path: "screenshots/phone-more.png" });
  await page.getByRole("button", { name: "Reset" }).click();
  await page.getByRole("button", { name: "Replace my code" }).click();
  await expectCode(page, read("binary-search", "starter.py"));
  expect(await fits(page)).toBe(true);
});

test("the code and its undo history survive a change of width", async ({ page }) => {
  await page.goto(URL);
  await paste(page, SOLUTION);
  await page.setViewportSize(PHONE);
  await page.getByRole("button", { name: "Code" }).click();
  await expectCode(page, SOLUTION);
  await editor(page).focus();
  await page.keyboard.press("ControlOrMeta+Z");
  await expectCode(page, read("binary-search", "starter.py"));
});

for (const scheme of ["light", "dark"] as const) {
  test(`every page fits a phone and a desktop in ${scheme} mode`, async ({ page }) => {
    await page.emulateMedia({ colorScheme: scheme });
    await page.request.post("/api/exercises/binary-search/submit", { data: { code: SOLUTION } });
    await page.request.post("/api/exercises/two-bucket/submit", { data: { code: "pass" } });
    for (const [size, viewport] of Object.entries({ phone: PHONE, desktop: { width: 1440, height: 900 } })) {
      await page.setViewportSize(viewport);
      for (const [name, path] of Object.entries({
        library: "/",
        course: "/course/",
        submissions: "/submissions/",
        workspace: URL,
      })) {
        await page.goto(path);
        await expect(page.getByRole("heading", { level: 1 })).toBeVisible();
        if (name === "submissions") await expect(page.getByRole("button", { name: "Binary Search" })).toBeVisible();
        expect(await fits(page), `${name} on a ${size}`).toBe(true);
        await page.screenshot({ path: `screenshots/${name}-${size}-${scheme}.png` });
      }
    }
  });
}

test("the header folds into a menu on a phone", async ({ page }) => {
  await page.setViewportSize(PHONE);
  await page.goto("/");
  await expect(page.getByRole("link", { name: "Course", exact: true })).toBeHidden();
  await page.getByRole("button", { name: "Menu" }).click();
  // The test's email is long.
  await expect(page.getByText(/@example\.com$/)).toBeInViewport({ ratio: 1 });
  await page.screenshot({ path: "screenshots/phone-menu.png" });
  await page.getByRole("link", { name: "Course", exact: true }).click();
  await expect(page.getByRole("heading", { name: "Essentials course" })).toBeVisible();
  await expect(page.getByRole("link", { name: "Course", exact: true })).toBeHidden();
});
