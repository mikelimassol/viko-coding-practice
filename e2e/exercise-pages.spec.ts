import { readdirSync } from "node:fs";
import { editor, EXERCISES, expect, expectCode, paste, read, results, test } from "./fixtures.ts";

const slugs = readdirSync(EXERCISES, { withFileTypes: true })
  .filter((entry) => entry.isDirectory() && !/^[._]/.test(entry.name))
  .map((entry) => entry.name);

for (const slug of slugs) {
  test(slug, async ({ page }) => {
    const exercise = JSON.parse(read(slug, "exercise.json"));
    const samples: unknown[] = JSON.parse(read(slug, "samples.json"));
    // Tall enough for CodeMirror to draw the longest starter, because it only draws what is on screen.
    await page.setViewportSize({ width: 1280, height: 2400 });
    await page.goto(`/problem/?slug=${slug}`);

    await expect(page.getByRole("heading", { level: 1, name: exercise.title, exact: true })).toBeVisible();
    const description = page.getByRole("tabpanel");
    await expect(description.locator(".prompt")).not.toBeEmpty();
    // Markdown or HTML that was not turned into elements.
    expect(await description.locator(".prompt").evaluate((prompt) => {
      const copy = prompt.cloneNode(true) as Element;
      copy.querySelectorAll("code").forEach((code) => code.remove());
      return copy.textContent?.match(/\*\*|\]\(|\]\[|^\s*#+ |\|\s*-{3}|```|<\/?[a-z]+ ?\/?>/m)?.[0] ?? null;
    })).toBeNull();
    for (const image of await description.getByRole("img").all()) await expect(image).toBeVisible();
    for (const example of exercise.examples) {
      await expect(description.getByText(example.input, { exact: true }).first()).toBeVisible();
      await expect(description.getByText(example.output, { exact: true }).first()).toBeVisible();
    }
    for (const constraint of exercise.constraints) await expect(description.getByText(constraint)).toBeVisible();
    if (exercise.source) {
      await expect(description.getByRole("link", { name: exercise.source.name, exact: true })).toHaveAttribute(
        "href",
        exercise.source.url,
      );
    }
    await expectCode(page, read(slug, "starter.py"));
    await expect(results(page).getByRole("heading", { name: /^Sample \d+$/ })).toHaveCount(samples.length);

    await paste(page, read(slug, "solution.py"));
    await page.getByRole("button", { name: "Run", exact: true }).click();
    await expect(results(page).getByText(`${samples.length} of ${samples.length} cases passed`)).toBeVisible();
    await expect(results(page).getByText("Accepted")).toBeVisible();

    // Below the two-column width the page is one long column, so nothing is scrolled away.
    await page.setViewportSize({ width: 960, height: 900 });
    // A paste leaves the editor at the cursor's line.
    const cursorLine = editor(page).locator(".cm-activeLine");
    await cursorLine.scrollIntoViewIfNeeded();
    await expect(cursorLine).toBeInViewport();
    await page.screenshot({ path: `screenshots/${slug}.png`, fullPage: true });
  });
}
