// Run via backend/scripts/browser_carrier.py only. No trace, screenshots or links on disk.
const { chromium } = require("playwright");
async function run() {
  const { origin, id, token, kind } = JSON.parse(
    require("node:fs").readFileSync(0, "utf8"),
  );
  if (!/^http:\/\/127\.0\.0\.1:\d+$/.test(origin)) throw Error();
  const browser = await chromium.launch();
  try {
    const page = await browser.newPage({
      viewport: { width: 390, height: 844 },
    });
    page.setDefaultTimeout(40000);
    await page.route("**/*", (route) =>
      new URL(route.request().url()).origin === origin
        ? route.continue()
        : route.abort(),
    );
    await page.goto(origin + "/#chat/" + id + "/" + token);
    const click = (name) =>
      page.getByRole("button", { name, exact: true }).click();
    await page.locator(".composer").waitFor();
    if (kind === "reattempt") {
      await click("Reschedule");
      await page.locator(".choices button").nth(1).click();
      await click("Morning");
    } else if (kind === "address") {
      await click("Update address");
      for (const [field, value] of [
        ["House number and street", "42 Test Road"],
        ["Landmark", "School"],
        ["City", "Bengaluru"],
        ["Pincode", "560038"],
      ])
        await page.getByLabel(field, { exact: true }).fill(value);
      await click("Check address");
    } else if (kind === "payment-mode") await click("Pay online");
    else if (kind === "rto") {
      await click("Return order");
      await click("Not ordered");
    } else if (kind === "opt-out") {
      await page
        .getByRole("textbox", { name: "Message", exact: true })
        .fill("STOP");
      await click("Send message");
    } else throw Error();
    if (kind !== "opt-out") await click("Yes, confirm");
    await page.locator(".closure").waitFor();
  } finally {
    await browser.close();
  }
}
run().catch((e) => {
  console.error("Browser action failed", e.name);
  process.exitCode = 1;
});
