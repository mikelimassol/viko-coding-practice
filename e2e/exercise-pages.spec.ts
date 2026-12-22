import { existsSync, readdirSync } from "node:fs";
import type { Locator } from "@playwright/test";
import { editor, EXERCISES, expect, expectCode, paste, read, results, test } from "./fixtures.ts";

const slugs = readdirSync(EXERCISES, { withFileTypes: true })
  .filter((entry) => entry.isDirectory() && !/^[._]/.test(entry.name))
  .map((entry) => entry.name);

/** The first Markdown or HTML that was not turned into elements. */
const leftover = (prose: Locator) =>
  prose.evaluate((text) => {
    const copy = text.cloneNode(true) as Element;
    copy.querySelectorAll("code").forEach((code) => code.remove());
    return copy.textContent?.match(/\*\*|\]\(|\]\[|^\s*#+ |\|\s*-{3}|```|<\/?[a-z]+ ?\/?>/m)?.[0] ?? null;
  });

for (const slug of slugs) {
  test(slug, async ({ page }) => {
    const exercise = JSON.parse(read(slug, "exercise.json"));
    const samples: unknown[] = JSON.parse(read(slug, "samples.json"));
    // Tall enough for CodeMirror to draw the longest starter, because it only draws what is on screen.
    await page.setViewportSize({ width: 1280, height: 2400 });
    await page.goto(`/problem/?slug=${slug}`);

    await expect(page.getByRole("heading", { level: 1, name: exercise.title, exact: true })).toBeVisible();
    const description = page.getByRole("tabpanel");
    await expect(description.locator(".prose")).not.toBeEmpty();
    expect(await leftover(description.locator(".prose"))).toBeNull();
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

    await page.getByRole("button", { name: "Show solution" }).click();
    const dialog = page.getByRole("dialog");
    await dialog.getByRole("button", { name: "Show solution" }).click();
    if (existsSync(new URL(`${slug}/dry_run.json`, EXERCISES))) {
      const dryRun = dialog.getByRole("region", { name: "Dry run" });
      for (const number of samples.keys()) {
        const sample = dialog.getByRole("button", { name: `Sample ${number + 1}`, exact: true });
        await sample.click();
        await expect(sample).toHaveAttribute("aria-pressed", "true");
        await expect(dryRun.getByRole("heading").first()).toBeVisible();
        await page.screenshot({ path: `screenshots/${slug}-dry-run-${number + 1}.png`, animations: "disabled" });
      }
      await dialog.getByRole("button", { name: "Explanation" }).click();
    }
    await expect(dialog.getByRole("heading", { level: 3 })).toHaveCount(6);
    expect(await leftover(dialog.locator(".prose"))).toBeNull();
    if (slug === "lowest-price-stack") await page.screenshot({ path: "screenshots/solution.png" });
    await dialog.getByRole("button", { name: "Close" }).click();

    // The page is taller than its content here, so the screenshot shows nearly everything.
    await page.screenshot({ path: `screenshots/${slug}.png` });

    // Below the width for columns, the page shows one part at a time.
    await page.setViewportSize({ width: 960, height: 900 });
    await page.getByRole("group", { name: "Show" }).getByRole("button", { name: "Code" }).click();
    // A paste leaves the editor at the cursor's line.
    const cursorLine = editor(page).locator(".cm-activeLine");
    await cursorLine.scrollIntoViewIfNeeded();
    await expect(cursorLine).toBeInViewport();
  });
}
