import { createRequire } from 'node:module';
const require = createRequire('D:/video-lab/package.json');
const { chromium } = require('playwright');
const b = await chromium.launch();
const p = await b.newPage({ viewport: { width: 1366, height: 768 }, deviceScaleFactor: 2, colorScheme: 'light' });
await p.goto('https://www.satpudacore.in/download', { waitUntil: 'networkidle' });
const t = p.locator('button[aria-label*="light theme"], button:has-text("light theme")');
if (await t.count()) { await t.first().click(); await p.waitForTimeout(600); }
await p.screenshot({ path: 'shots/web_download.png' });
await p.goto('https://www.satpudacore.in/medical', { waitUntil: 'networkidle' });
const demo = p.locator('text=Free demo').first();
if (await demo.count()) await demo.scrollIntoViewIfNeeded();
await p.waitForTimeout(500);
await p.screenshot({ path: 'shots/web_medical_demo.png' });
await b.close(); console.log('web shots ok');
