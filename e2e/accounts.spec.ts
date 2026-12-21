import { test, expect } from "@playwright/test";
import { randomUUID } from "node:crypto";

test("a new user signs up, signs out, is kept out, and signs back in", async ({ page }) => {
  const email = `${randomUUID()}@example.com`;
  const password = randomUUID();

  await page.goto("/");
  await expect(page).toHaveURL(/\/login\/?$/);
  await page.getByRole("link", { name: /Sign up|Create/ }).click();
  await expect(page.getByRole("heading", { name: "Create your account" })).toBeVisible();
  await page.getByLabel("Email").fill(email);
  await page.getByLabel("Password").fill(password);
  await page.getByRole("button", { name: "Create account" }).click();
  await expect(page.getByText(email)).toBeVisible();

  await page.reload();
  await expect(page.getByText(email)).toBeVisible();

  await page.getByRole("button", { name: "Sign out" }).click();
  await expect(page).toHaveURL(/\/login\/?$/);
  await page.goto("/submissions/");
  await expect(page).toHaveURL(/\/login\/?$/);
  await expect(page.getByRole("heading", { name: "Sign in" })).toBeVisible();

  await page.getByLabel("Email").fill(email);
  await page.getByLabel("Password").fill("not-the-password");
  await page.getByRole("button", { name: "Sign in" }).click();
  await expect(page.getByText("The email or password is not right.")).toBeVisible();

  await page.getByLabel("Password").fill(password);
  await page.getByRole("button", { name: "Sign in" }).click();
  await expect(page.getByText(email)).toBeVisible();
});

test("the sign-up page says when sign-up is closed", async ({ page }) => {
  // The e2e stack keeps sign-up open, so each test can have its own user; the gate itself
  // is covered against PostgreSQL by the backend's integration tests.
  await page.route("**/api/auth/status", (route) => route.fulfill({ json: { signupOpen: false } }));
  await page.goto("/signup/");
  await expect(page.getByRole("heading", { name: "Sign-up is closed" })).toBeVisible();
  await expect(page.getByRole("button", { name: "Create account" })).toHaveCount(0);
  await page.getByRole("link", { name: "Sign in" }).click();
  await expect(page).toHaveURL(/\/login\/?$/);
});
