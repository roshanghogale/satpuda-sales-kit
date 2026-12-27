// Measure every .page of a booklet HTML: bottom edge (mm) of each .blk relative to its page. Used by build.py to
// move blocks that would run into the letterhead footer onto a continuation page.
import { createRequire } from 'node:module';
const require = createRequire('D:/video-lab/package.json');
const { chromium } = require('playwright');
const [html, outJson] = process.argv.slice(2);
const b = await chromium.launch();
const p = await b.newPage({ viewport: { width: 794, height: 1123 } });
await p.goto('file:///' + html.replace(/\\/g, '/'));
await p.waitForTimeout(300);
const res = await p.evaluate(() => {
  const mm = 96 / 25.4;
  return [...document.querySelectorAll('.page')].map((pg) => {
    const top = pg.getBoundingClientRect().top;
    const blk = [...pg.querySelectorAll(':scope > .blk')].map((el) => +((el.getBoundingClientRect().bottom - top) / mm).toFixed(1));
    if (blk.length) return blk;
    // cover and any page without blocks: deepest content bottom (footer line .meta excluded)
    let mx = 0; for (const el of pg.querySelectorAll('*')) { if (el.closest('.meta')) continue; mx = Math.max(mx, el.getBoundingClientRect().bottom - top); }
    return [+(mx / mm).toFixed(1)];
  });
});
require('fs').writeFileSync(outJson, JSON.stringify(res));
await b.close();
