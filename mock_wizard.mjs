// Draws the installer wizard pages a PC that already has Satpuda Core cannot show
// (fresh install only), in the look of the real Inno Setup window (598x464).
import { createRequire } from 'node:module';
import fs from 'node:fs';
const require = createRequire('D:/video-lab/package.json');
const { chromium } = require('playwright');
const logo = fs.readFileSync('shots/_logo64.png').toString('base64');
const frame = (title, sub, body, next = 'Next', bodyExtra = '') => `<!doctype html><html><head><meta charset=utf-8><style>
html,body{margin:0;width:598px;height:464px;font:12px "Segoe UI",Tahoma,sans-serif;color:#000;background:#f0f0f0;overflow:hidden}
.win{width:598px;height:464px;border:1px solid #777;box-sizing:border-box;background:#fff;position:relative}
.tb{height:30px;display:flex;align-items:center;padding-left:8px;gap:6px;background:#fff;border-bottom:1px solid #fff}
.tb .ico{width:16px;height:16px;background:url(data:image/png;base64,${logo}) center/contain no-repeat}
.tb .t{font-size:12px;color:#000;flex:1}.tb .c{width:46px;text-align:center;color:#000;font-size:14px}
.hdr{height:58px;padding:8px 20px 0 20px;box-sizing:border-box;position:relative}
.hdr h1{margin:0;font-size:12px;font-weight:700}.hdr p{margin:2px 0 0 22px;font-size:12px}
.hdr .logo{position:absolute;right:0;top:0;width:60px;height:58px;background:#000 url(data:image/png;base64,${logo}) center/48px no-repeat;border-radius:4px}
.body{padding:12px 40px 0 40px;font-size:12px;line-height:1.35;height:318px;box-sizing:border-box;border-bottom:1px solid #ddd}
.body label{display:block;margin-top:4px}.body .in{border:1px solid #7a7a7a;height:22px;margin:4px 0 2px;padding:2px 4px;box-sizing:border-box;font-size:12px;background:#fff}
.body .r{margin:8px 0 0 0;display:flex;gap:6px;align-items:flex-start}.body .r .d{width:13px;height:13px;border:1px solid #333;border-radius:50%;box-sizing:border-box;margin-top:2px;flex:none}
.body .r .d.on{border:4px solid #0067c0}.body .r small{display:block;color:#000;margin-left:0}
.body .note{color:#000;margin-top:8px}.sep{border:0;border-top:1px solid #a0a0a0;margin:14px 0}
.ftr{position:absolute;left:0;right:0;bottom:0;height:46px;background:#f0f0f0;display:flex;justify-content:flex-end;align-items:center;gap:10px;padding-right:12px}
.btn{width:75px;height:23px;border:1px solid #adadad;background:#e1e1e1;font-size:12px;display:flex;align-items:center;justify-content:center}
.btn.def{border-color:#0067c0;outline:1px solid #0067c0}
.bar{height:16px;border:1px solid #bcbcbc;background:#e6e6e6;margin:8px 0 2px}.bar i{display:block;height:100%;width:62%;background:#06b025}
</style></head><body><div class=win>
<div class=tb><div class=ico></div><div class=t>Satpuda Core 1.0.14 Setup</div><div class=c>&#8212;</div><div class=c style="color:#aaa">&#9633;</div><div class=c>&#10005;</div></div>
<div class=hdr><h1>${title}</h1><p>${sub}</p><div class=logo></div></div>
<div class=body>${body}</div>
<div class=ftr><div class=btn>Back</div><div class="btn def">${next}</div><div class=btn>Cancel</div></div>
</div>${bodyExtra}</body></html>`;

const pages = {
  inst_shop: frame('Your shop', 'One question. Satpuda Core will not ask again when it starts.', `
    <label><b>What is your shop called?</b></label>
    <div class=in>Shree Samarth Medical</div>
    <div>The name on your bills and on your backup folder.</div>
    <div style="margin-top:10px">Already a Satpuda shop (reinstalling)? Type its SC- key instead (admin panel, next to the shop):</div>
    <div class=in style="width:260px"></div>
    <hr class=sep>
    <div class=r><div class="d on"></div><div><b>Online&nbsp; -&nbsp; on the Satpuda server</b><small>The expiry date is the server's, not this computer's.</small></div></div>
    <div class=r><div class=d></div><div><b>Offline&nbsp; -&nbsp; on this computer</b><small>Works with no internet, backed up to Google Drive. The expiry date then lives on this computer, where it can be edited.</small></div></div>`),
  inst_lan: frame('This PC on the LAN', 'Only for a shop with two or more PCs joined by a LAN cable or switch.', `
    <div><b>This PC is:</b></div>
    <div class=r><div class="d on"></div><div>Single PC&nbsp; -&nbsp; the only PC of this shop (most shops)</div></div>
    <div class=r><div class=d></div><div>Main PC&nbsp; -&nbsp; the other PCs of the shop connect to this one<small>Keep it on while the shop works. Its pairing code is in Settings &gt; Data &amp; System &gt; This PC on the LAN. Windows may ask once to allow it on the LAN.</small></div></div>
    <div class=r><div class=d></div><div>Counter PC&nbsp; -&nbsp; works on the Main PC's data, prints on its own printer<small>Pairing code shown on the Main PC (6 digits):</small><div class=in style="width:120px;margin-top:4px;color:#888"></div></div></div>`),
  inst_progress: frame('Installing Satpuda Core', 'Please wait while Satpuda Core is being installed on your computer.', `
    <div>Downloading SatpudaCore_Desktop_Win10.zip from the release (about 140 MB)...</div>
    <div class=bar><i></i></div>
    <div>88 MB of 143 MB&nbsp; &middot;&nbsp; checking the file, then unpacking into Programs</div>
    <div class=note>The download is checked against its published fingerprint before anything is unpacked. If the internet drops, run the installer again: it continues from the piece it has.</div>`, 'Stop'),
  inst_done: frame('Completing the Satpuda Core Setup Wizard', '', `
    <div style="margin-top:4px">Setup has finished installing Satpuda Core on your computer. The application may be launched by selecting the installed shortcuts.</div>
    <div style="margin-top:10px">Click Finish to exit Setup.</div>
    <div style="margin-top:10px">Installed version: v1.0.14</div>
    <div class=r style="margin-top:22px"><div class=d style="border-radius:2px;border:4px solid #0067c0"></div><div>Start Satpuda Core</div></div>`, 'Finish'),
};
const b = await chromium.launch();
const p = await b.newPage({ viewport: { width: 598, height: 464 }, deviceScaleFactor: 2 });
for (const [n, html] of Object.entries(pages)) {
  await p.setContent(html); await p.screenshot({ path: `shots/${n}.png` });
}
await b.close(); console.log('wizard mocks ok');
