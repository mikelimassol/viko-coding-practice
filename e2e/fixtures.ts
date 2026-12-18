import { test as base, expect, type Page } from "@playwright/test";
import { randomUUID } from "node:crypto";
import { readFileSync } from "node:fs";

export const EXERCISES = new URL("../exercises/", import.meta.url);

export const read = (slug: string, file: string) => readFileSync(new URL(`${slug}/${file}`, EXERCISES), "utf8");

/** A page signed in as a new user. The test fails if its console reports an error. */
export const test = base.extend({
  page: async ({ page }, use) => {
    const errors: string[] = [];
    page.on("console", (message) => message.type() === "error" && errors.push(message.text()));
    page.on("pageerror", (error) => errors.push(String(error)));
    // The suite needs no network: Exercism's images are replaced with a blank one.
    await page.route("https://assets.exercism.org/**", (route) =>
      route.fulfill({ contentType: "image/svg+xml", body: '<svg xmlns="http://www.w3.org/2000/svg"/>' }),
    );
    const email = `${randomUUID()}@example.com`;
    const answer = await page.request.post("/api/auth/sign-up", { data: { email, password: randomUUID() } });
    expect(answer.status()).toBe(201);
    await use(page);
    expect(errors).toEqual([]);
  },
});

export { expect };

export const editor = (page: Page) => page.getByRole("textbox", { name: "Code" });

/** The editor's text, for code short enough to be rendered in full. */
export async function expectCode(page: Page, code: string) {
  await expect(async () => {
    const lines = await editor(page).locator(".cm-line").allTextContents();
    expect(lines.join("\n")).toBe(code);
  }).toPass({ timeout: 15_000 });
}

/** Replaces the editor's content by pasting, as a person would. */
export async function paste(page: Page, code: string) {
  await editor(page).click();
  await page.keyboard.press("ControlOrMeta+A");
  await editor(page).evaluate((element, text) => {
    const clipboardData = new DataTransfer();
    clipboardData.setData("text/plain", text);
    element.dispatchEvent(new ClipboardEvent("paste", { clipboardData, bubbles: true, cancelable: true }));
  }, code);
}

export const results = (page: Page) => page.getByRole("region", { name: "Results" });
