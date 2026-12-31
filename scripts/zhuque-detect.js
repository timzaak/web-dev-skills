#!/usr/bin/env node
/**
 * Zhuque (matrix.tencent.com/ai-detect) AI-flavor check for drafted docs
 * (t-doc step 6, gate: protocols/doc-ai-flavor-gate.md). For this manual web flow,
 * every submission needs a Tencent captcha: the script fills the text and
 * clicks submit, the USER completes the captcha popup, then it scrapes the
 * sentence-level verdict.
 *
 * Requires: node, playwright-core (npm install playwright-core), and a
 * Playwright chromium build (npx playwright-core install chromium, or set
 * PLAYWRIGHT_CHROMIUM_PATH).
 *
 * Usage: node zhuque-detect.js <text-file> [--out result.json] [--wait-minutes 10]
 * Exit codes: 0 result scraped, 2 setup/runtime error or timeout. Quota is
 * consumed only after the captcha succeeds, so timeouts can be rerun.
 */

const fs = require("fs");
const os = require("os");
const path = require("path");

function chromiumPath() {
  if (process.env.PLAYWRIGHT_CHROMIUM_PATH) return process.env.PLAYWRIGHT_CHROMIUM_PATH;
  const base = path.join(os.homedir(), ".cache", "ms-playwright");
  const dirs = fs.readdirSync(base).filter((d) => d.startsWith("chromium-")).sort();
  if (!dirs.length) throw new Error(`no playwright chromium under ${base}; run: npx playwright-core install chromium`);
  return path.join(base, dirs[dirs.length - 1], "chrome-linux64", "chrome");
}

function arg(name, fallback) {
  const i = process.argv.indexOf(name);
  return i > 0 ? process.argv[i + 1] : fallback;
}

async function extract(page) {
  return page.evaluate(() => {
    const segs = [...document.querySelectorAll('.txt-segment-box [class*="txt-segmentType"]')].map((s) => ({
      type: (s.className.match(/txt-segmentType-(\w+)/) || [])[1],
      text: s.textContent.trim(),
    }));
    const alert = document.querySelector(".el-alert__description");
    return { segs, alertText: alert ? alert.textContent.trim() : "" };
  });
}

(async () => {
  const file = process.argv[2];
  if (!file || !fs.existsSync(file)) {
    console.error(`ERROR file not found: ${file}`);
    console.error("Next: pass a markdown/text file with 350+ chars of Chinese prose.");
    process.exit(2);
  }
  const text = fs.readFileSync(file, "utf-8").trim();
  if (text.length < 350) {
    console.error(`ERROR only ${text.length} chars; Zhuque requires 350+.`);
    process.exit(2);
  }
  const outFile = arg("--out", "zhuque-result.json");
  const waitMs = (parseFloat(arg("--wait-minutes", "10")) || 10) * 60 * 1000;

  let chromium;
  try {
    chromium = require("playwright-core").chromium;
  } catch {
    console.error("ERROR playwright-core not installed in the current tree.");
    console.error("Next: npm install playwright-core (repo-local), or run the check manually at https://matrix.tencent.com/ai-detect");
    process.exit(2);
  }

  const browser = await chromium.launch({
    executablePath: chromiumPath(),
    headless: false,
    args: ["--no-sandbox", "--disable-dev-shm-usage", "--window-size=1400,860", "--ozone-platform-hint=auto"],
  });
  try {
    const page = await (await browser.newContext({ locale: "zh-CN" })).newPage();
    await page.goto("https://matrix.tencent.com/ai-detect/ai_gen_txt", { timeout: 45000, waitUntil: "networkidle" });
    await page.waitForTimeout(3500);
    await page.keyboard.press("Escape");
    await page.keyboard.press("Escape");
    await page.waitForTimeout(1000);
    if (await page.locator("button.clear-btn:not([disabled])").count()) {
      await page.click("button.clear-btn");
      await page.waitForTimeout(1200);
    }
    const ta = page.locator("textarea.el-textarea__inner");
    await ta.waitFor({ state: "visible", timeout: 15000 });
    await ta.fill(text);
    await page.waitForTimeout(700);
    await page.bringToFront();
    await page.locator("button.submit-btn").click();
    console.log("SUBMITTED — complete the captcha popup in the browser window to continue.");
    const before = JSON.stringify((await extract(page)).segs);
    const deadline = Date.now() + waitMs;
    let result = null;
    while (Date.now() < deadline) {
      await page.waitForTimeout(5000);
      const now = await extract(page);
      const btnText = await page.locator("button.submit-btn").innerText().catch(() => "");
      const processing = btnText.includes("检测中");
      if (!processing && JSON.stringify(now.segs) !== before) { result = now; break; }
    }
    if (!result) {
      console.error(`ERROR no result within ${waitMs / 60000} minutes (captcha not completed or site slow).`);
      console.error("Next: rerun this script; quota is only consumed after the captcha succeeds.");
      process.exit(2);
    }
    fs.writeFileSync(outFile, JSON.stringify(result, null, 2));
    const byType = {};
    for (const s of result.segs) byType[s.type] = (byType[s.type] || 0) + s.text.length;
    const total = Object.values(byType).reduce((a, b) => a + b, 0) || 1;
    console.log(`RESULT ${file}: ${result.alertText}`);
    console.log(`SEGMENTS danger=${byType.danger || 0} warning=${byType.warning || 0} success=${byType.success || 0} chars (of ${total})`);
    console.log(`SAVED ${path.resolve(outFile)}`);
  } finally {
    await browser.close();
  }
})().catch((e) => {
  console.error(`ERROR ${e.message.split("\n")[0]}`);
  console.error("Next: check the selectors in scripts/zhuque-detect.js against the current Zhuque page, or run the check manually.");
  process.exit(2);
});
