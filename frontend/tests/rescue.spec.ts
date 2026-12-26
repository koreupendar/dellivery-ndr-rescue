import { test, expect, Page } from "@playwright/test";
async function button(page: Page, label: string) {
  await page.getByRole("button", { name: label, exact: true }).first().click();
}
async function enter(page: Page) {
  await page.goto("/");
  await expect(page.getByText("Open your workspace")).toBeVisible();
  await button(page, "Explore demo");
  await expect(
    page.getByRole("heading", { name: "Recovery overview" }),
  ).toBeVisible();
}
async function chat(page: Page) {
  await enter(page);
  await button(page, "DL7842913601");
  await button(page, "Customer chat");
  await expect(page.locator(".chat .messages")).toBeVisible();
}
test("overview and queue", async ({ page }) => {
  await page.goto("/");
  await page.screenshot({ path: "test-results/login.png" });
  await enter(page);
  await page.screenshot({ path: "test-results/desk.png" });
  await button(page, "View queue");
  await page.getByPlaceholder("Search AWB, brand or city").fill("DL7842913601");
  await expect(page.locator("tbody tr")).toHaveCount(1);
  await button(page, "DL7842913601");
  await button(page, "Take over");
  await page.getByLabel("Agent message").fill("How can I help?");
  await button(page, "Send reply");
  await expect(
    page.getByText("How can I help?", { exact: false }),
  ).toBeVisible();
  await button(page, "Resume assistant");
  await button(page, "Take over");

  await button(page, "Mark as resolved");
  await expect(page.getByLabel("Resolution action")).toBeFocused();
  await page.getByLabel("Resolution action").selectOption("resolve");
  await button(page, "Review resolution");
  await button(page, "Confirm resolution");
  await expect(
    page.getByRole("status").filter({ hasText: "Carrier status unchanged" }),
  ).toBeVisible();
  await expect(page.getByLabel("Agent message")).toHaveCount(0);
  await button(page, "Close case");
  await button(page, "Brands");
  await page.getByLabel("Brand display name").fill("Pilot Store");
  await page
    .locator("input[type=file]")
    .setInputFiles("test-results/login.png");
  await expect(page.getByText("Preview ready. Save to apply.")).toBeVisible();
  await button(page, "Save changes");
  await expect(page.getByText("Changes saved")).toBeVisible();
  await button(page, "Analytics");
  await expect(page.getByText("Cost and measurement")).toBeVisible();
  await expect(page.getByText("Rescued · action proxy")).toBeVisible();
  await expect(page.getByTestId("sample-cost")).toHaveText("₹0.00");
  await expect(page.getByTestId("period-cost")).toHaveText("₹0.00");
  await expect(page.getByLabel("Free-tier estimate")).toContainText(
    "152 simulated rescues",
  );
  await page.getByLabel("Cost (₹)").fill("24");
  await page.getByLabel("Confirmed rescues").fill("3");
  await expect(page.getByText("₹8.00 per rescue")).toBeVisible();
  const logout = page.waitForResponse((r) => r.url().endsWith("/api/logout"));
  await button(page, "Sign out");
  expect((await logout).status()).toBe(200);
  await expect(page.getByText("Open your workspace")).toBeVisible();
  await page.reload();
  await expect(page.getByText("Open your workspace")).toBeVisible();
});
test("mobile reschedule and explicit confirmation", async ({ page }) => {
  await page.setViewportSize({ width: 390, height: 844 });
  await chat(page);
  await page.screenshot({ path: "test-results/mobile.png" });
  await button(page, "Reschedule");
  await expect(
    page.getByRole("button", { name: "Reschedule", exact: true }),
  ).toHaveCount(0);
  await page.locator(".choices button").first().click();
  await button(page, "Morning");
  await button(page, "Yes, confirm");
  await expect(page.locator(".closure")).toContainText("Resolved");
  await expect(page.locator(".messages")).toContainText("has been rescheduled");
});
test("address correction", async ({ page }) => {
  await chat(page);
  await button(page, "Update address");
  for (const [field, value] of [
    ["House number and street", "42 Palm Road"],
    ["Landmark", "School"],
    ["Pincode", "560038"],
  ])
    await page.getByLabel(field, { exact: true }).fill(value);
  await button(page, "Check address");
  await button(page, "Yes, confirm");
  await expect(page.locator(".messages")).toContainText("has been updated");
});
test("payment pending", async ({ page }) => {
  await chat(page);
  await button(page, "Pay online");
  await button(page, "Yes, confirm");
  await expect(page.locator(".closure")).toContainText("Payment pending");
});
test("refusal", async ({ page }) => {
  await chat(page);
  await button(page, "Return order");
  await button(page, "Not ordered");
  await button(page, "Yes, confirm");
  await expect(page.locator(".messages")).toContainText(
    "return to sender is confirmed",
  );
});
test("language, handoff and STOP", async ({ page }) => {
  await chat(page);
  await page.getByLabel("Language", { exact: true }).selectOption("hi");
  await button(page, "सहायता लें");
  await expect(page.getByText(/बॉट रुका है/)).toBeVisible();
  await page.getByRole("textbox", { name: "संदेश", exact: true }).fill("STOP");
  await button(page, "संदेश भेजें");
  await expect(page.locator(".closure")).toContainText("संदेश बंद");
});

test("expired customer link clears session", async ({ page }) => {
  await page.goto("/#chat/invalid/expired");
  await expect(page.getByRole("alert")).toContainText("expired");
  await page.reload();
  await expect(
    page.getByText("Open your private chat link again."),
  ).toBeVisible();
});

test("staff requests a return and customer confirms", async ({ page }) => {
  await enter(page);
  await button(page, "DL7842913601");
  await button(page, "Take over");
  await button(page, "Mark as resolved");
  await page.getByLabel("Resolution action").selectOption("rto");
  await page.getByLabel("Return reason").selectOption("Wrong product");
  await button(page, "Review resolution");
  await button(page, "Ask customer to confirm");
  await expect(page.getByText(/Awaiting customer confirmation/)).toBeVisible();
  await button(page, "Customer chat");
  await button(page, "Yes, confirm");
  await expect(page.locator(".closure")).toContainText("Resolved");
});
