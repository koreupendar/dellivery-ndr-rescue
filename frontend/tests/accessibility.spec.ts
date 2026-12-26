import { test, expect } from "@playwright/test";
import AxeBuilder from "@axe-core/playwright";

test("WCAG A and AA checks across the desk and mobile chat", async ({
  page,
}) => {
  test.setTimeout(150000);
  const findings: string[] = [];
  async function check(view: string) {
    const result = await new AxeBuilder({ page })
      .withTags(["wcag2a", "wcag2aa", "wcag21a", "wcag21aa", "wcag22aa"])
      .analyze();
    for (const v of result.violations) {
      const examples = new Set(
        v.nodes.map(
          (n) =>
            n.failureSummary?.match(
              /foreground color: [^,]+, background color: [^,]+/,
            )?.[0] || String(n.target),
        ),
      );
      findings.push(
        view + " " + v.id + " " + Array.from(examples).slice(0, 8).join(", "),
      );
    }
  }
  await page.goto("/");
  const click = (name: string) =>
    page.getByRole("button", { name, exact: true }).first().click();
  await expect(page.getByText("Open your workspace")).toBeVisible();
  await check("login");
  await click("Explore demo");
  await expect(page.getByText("Recent cases")).toBeVisible();
  await check("overview");
  await click("Analytics");
  await expect(page.getByText("Cost and measurement")).toBeVisible();
  await check("analytics");
  await click("Brands");
  await expect(page.getByLabel("Brand display name")).toBeVisible();
  await check("brands");
  await click("Overview");
  await click("View queue");
  await page.getByPlaceholder("Search AWB, brand or city").fill("DL7842913601");
  await check("queue");
  await click("DL7842913601");
  await expect(page.getByText("Customer chat", { exact: true })).toBeVisible();
  await check("drawer");
  await click("Customer chat");
  await page.setViewportSize({ width: 390, height: 844 });
  await expect(page.locator(".chat .messages")).toBeVisible();
  await check("chat");
  await click("Update address");
  await expect(page.locator(".address")).toBeVisible();
  await check("address");
  expect(findings).toEqual([]);
});
