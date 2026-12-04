import { chromium } from "playwright";
import fs from "node:fs";
import path from "node:path";

const root = path.resolve(process.cwd(), "..", "screenshots");
fs.mkdirSync(root, { recursive: true });

const browser = await chromium.launch({ headless: true });
try {
  const desktop = await browser.newPage({
    viewport: { width: 1440, height: 1100 },
    deviceScaleFactor: 1
  });
  await desktop.goto("http://127.0.0.1:3000", { waitUntil: "networkidle" });
  await desktop.screenshot({ path: path.join(root, "dashboard-desktop.png"), fullPage: true });

  const mobile = await browser.newPage({
    viewport: { width: 390, height: 844 },
    deviceScaleFactor: 1,
    isMobile: true
  });
  await mobile.goto("http://127.0.0.1:3000", { waitUntil: "networkidle" });
  await mobile.screenshot({ path: path.join(root, "dashboard-mobile.png"), fullPage: true });
} finally {
  await browser.close();
}
