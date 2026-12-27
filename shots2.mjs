// Edition-2 screenshots (regular medicines, tools, print settings, Print All, purchase fields,
// merge, opening stock, shelf, general products, reorder, shortcuts, batch picker/UPI, stores/LAN).
// Same lab as shots.mjs: UI http://127.0.0.1:5197 -> engine 8795. node shots2.mjs [scene ...]
// Wholesale scenes need the lab engine started as "sales-engine-ws" (SATPUDA_WHOLESALE_OVERRIDE=1).
import { chromium } from 'file:///D:/video-lab/node_modules/playwright/index.mjs';

const URL = 'http://127.0.0.1:5197/';
const OUT = 'D:/projects/satpuda-sales-kit/shots/';
const only = process.argv.slice(2);

const b = await chromium.launch();
const ctx = await b.newContext({ viewport: { width: 1366, height: 768 }, deviceScaleFactor: 2 });
const p = await ctx.newPage();
p.setDefaultTimeout(15000);
p.on('dialog', (d) => d.accept().catch(() => {}));

const wait = (ms) => p.waitForTimeout(ms);
const rx = (s) => new RegExp('^\\s*' + s.replace(/[.*+?^${}()|[\]\\&]/g, '\\$&') + '\\s*$');
async function nav(name) {
  await p.locator(`nav button[title^="${name} ("]`).click();
  await wait(1200);
}
async function settingsTab(name) {
  await nav('Settings');
  await p.locator('button:visible').filter({ hasText: rx(name) }).first().click();
  await wait(1200);
}
async function section(name) {
  const el = p.locator('button:visible').filter({ hasText: rx(name) }).last();
  if (await el.count()) { await el.click(); await wait(900); return; }
  await p.getByText(name, { exact: true }).first().click();
  await wait(900);
}
function btn(name) { return p.locator('button:visible').filter({ hasText: rx(name) }).first(); }
async function blur() { await p.mouse.click(1000, 40); await wait(250); }
async function shot(name) { await wait(700); await p.screenshot({ path: OUT + name + '.png' }); console.log('shot', name); }
async function closeDialogs() {
  for (let i = 0; i < 4; i++) {
    if (!(await p.locator('.modal-backdrop:visible, [role=dialog]:visible').count())) break;
    const close = p.locator('button:visible').filter({ hasText: /^(Close|Cancel|OK|✕)$/ }).last();
    if (await close.count()) { await close.click({ timeout: 3000 }).catch(() => {}); await wait(300); }
    else { await p.keyboard.press('Escape').catch(() => {}); }
  }
  await wait(300);
}
async function pickCustomer(name) {
  const cust = p.getByPlaceholder(/Counter Sale/i).first();
  await cust.click(); await cust.fill(name); await wait(900);
  await p.keyboard.press('ArrowDown'); await p.keyboard.press('Enter'); await wait(900);
}
async function openTools() { await p.locator('button:visible').filter({ hasText: /Tabs & Tools/ }).first().click(); await wait(800); }

const scenes = {
  // Regular medicines: make SURESH's list once through the manager, then show the popup on his name.
  regular: async () => {
    await nav('Sales'); await closeDialogs();
    await pickCustomer('Suresh');
    await closeDialogs();                       // an offer popup, if the list already exists
    await openTools();
    await p.locator('button:visible').filter({ hasText: /Regular medicines/ }).first().click(); await wait(1200);
    const dlg = p.locator('[aria-label="Regular medicines list"]');
    if (!(await dlg.locator('tbody tr').count())) {
      const search = p.getByPlaceholder(/Aushadh shodha/).first();
      for (const [med, qty] of [['dolo 650', '10'], ['pantop', '15'], ['becosules', '30'], ['revital', '10']]) {
        await search.click(); await search.fill(med); await wait(1000);
        await dlg.locator('button:visible').filter({ hasText: /^\s*Jodha\s*$/ }).first().click(); await wait(700);
        const qtyBox = dlg.locator('tbody tr').last().locator('input[type=number], input.settings-input').first();
        if (await qtyBox.count()) { await qtyBox.fill(qty); await wait(200); }
      }
    }
    await shot('regular_manager');
    const save = p.locator('button:visible').filter({ hasText: /Yaadi save kara/ }).first();
    if (await save.count()) { await save.click(); await wait(1200); }
    await closeDialogs();
    // a fresh tab, pick Suresh again -> the offer popup
    await p.keyboard.press('Control+t').catch(() => {}); await wait(600);
    await pickCustomer('Suresh');
    await p.locator('[aria-label="Regular medicines"]').waitFor({ timeout: 6000 }).catch(() => console.log(' no offer popup'));
    await shot('regular_offer');
    await closeDialogs();
    await p.keyboard.press('Control+w').catch(() => {}); await wait(400); await closeDialogs();
  },

  sales_tools: async () => {
    await nav('Sales'); await closeDialogs();
    await p.keyboard.press('Control+t').catch(() => {}); await wait(500);
    await pickCustomer('Suresh'); await closeDialogs();
    await openTools();
    await shot('sales_tools');
    await closeDialogs();
    await p.keyboard.press('Control+w').catch(() => {}); await wait(400); await closeDialogs();
  },

  print_all: async () => {
    await nav('Sales History');
    await btn('This month').click().catch(() => {}); await wait(1000);
    await btn('Print All Bills').click(); await wait(1500);
    await shot('print_all');
    await closeDialogs();
  },

  bill_paper: async () => {
    await settingsTab('Pharmacy Profile');
    await section('Paper & Copies'); await blur(); await shot('settings_bill_paper');
    await section('Sales Print Buttons'); await blur(); await shot('settings_print_buttons');
  },
  bill_fields: async () => {
    await settingsTab('Pharmacy Profile');
    await section('Bill Fields'); await blur(); await shot('settings_bill_fields');
    await section('Bill Text Lines'); await blur(); await shot('settings_bill_text');
  },
  purchase_fields: async () => {
    await settingsTab('Layout & Lists');
    await section('Purchase Form Fields'); await blur(); await shot('settings_purchase_fields');
    await section('Medicine Types'); await blur(); await shot('settings_med_types');
  },
  merge: async () => {
    // a second spelling of DOLO 650 with the same batch, so the merge list has a pair
    await settingsTab('Import'); await section('Opening Stock'); await wait(800);
    const name = p.getByPlaceholder(/master list/).first();
    await name.click(); await name.fill('DOLO-650'); await wait(1200); await p.keyboard.press('Escape').catch(() => {});
    const all = await p.locator('.settings-input:visible').all();
    for (let i = 0; i < all.length; i++) {
      if ((await all[i].getAttribute('placeholder')) === '08/27') { if (i > 0) await all[i - 1].fill('HB2233'); await all[i].fill('06/27'); break; }
    }
    const qty = p.getByPlaceholder(/^(10|500ml)$/).first(); if (await qty.count()) await qty.fill('4');
    await btn('Add to list').click().catch(() => {}); await wait(800);
    await btn('Add to Inventory').click().catch(() => {}); await wait(2000); await closeDialogs();
    await nav('Inventory');
    await btn('Merge medicines').click(); await wait(1500);
    const q = p.getByPlaceholder(/Medicine name or batch/).first();
    if (await q.count()) { await q.fill('dolo'); await wait(1200); }
    const only = p.locator('[aria-label="Merge medicines"] input[type=checkbox]').first();
    if (await only.count() && await only.isChecked()) { await only.uncheck(); await wait(1500); }
    await shot('merge');
    await closeDialogs();
  },
  opening_stock: async () => {
    await settingsTab('Import');
    await section('Opening Stock'); await wait(800);
    const name = p.getByPlaceholder(/master list/).first();
    await name.click(); await name.fill('azithro'); await wait(1500);
    const hit = p.locator('.two-step-row:visible, [role=option]:visible, li:visible').filter({ hasText: /AZITHRO/i }).first();
    if (await hit.count()) { await hit.click(); await wait(900); }
    const batch = p.getByPlaceholder(/^08\/27$/).first();
    const inputs = p.locator('.settings-input:visible');
    const bno = p.locator('input:visible').filter({ hasNot: p.locator('[type=file]') });
    // batch number box sits just before the expiry box
    if (await batch.count()) {
      const all = await inputs.all();
      for (let i = 0; i < all.length; i++) {
        if ((await all[i].getAttribute('placeholder')) === '08/27') {
          if (i > 0) { await all[i - 1].fill('AZ2411'); }
          await all[i].fill('11/27');
          break;
        }
      }
    }
    const qty = p.getByPlaceholder(/^(10|500ml)$/).first();
    if (await qty.count()) { await qty.fill('12'); }
    await blur(); await shot('opening_stock');
  },
  shelf: async () => {
    await settingsTab('Shelf Management'); await wait(1000);
    const nameBox = () => p.locator('input.settings-input:visible').first();
    for (let i = 0; i < 6; i++) {                       // earlier run's "Rack Rack A" names
      const node = p.locator('.iset-tree-node').filter({ has: p.locator('.iset-tree-name', { hasText: /^Rack (Rack A|Rack B|Fridge)$/ }) }).first();
      if (!(await node.count())) break;
      await node.locator('button.iset-btn.danger').first().click(); await wait(500);
      const ok = p.locator('button:visible').filter({ hasText: /^(Delete|OK|Yes)$/ }).last();
      if (await ok.count()) { await ok.click().catch(() => {}); } await wait(1000);
    }
    for (const r of ['A', 'B', 'Fridge']) {
      if (await p.locator('.iset-tree-name').filter({ hasText: new RegExp('^Rack ' + r + '$') }).count()) continue;
      await nameBox().fill(r); await btn('+ Rack').click(); await wait(900);
    }
    if (!(await p.locator('.iset-tree-name').filter({ hasText: /^Section Shelf 1$/ }).count())) {
      await p.locator('select:visible').nth(0).selectOption({ label: 'A' }).catch(() => {});
      for (const sct of ['Shelf 1', 'Shelf 2']) { await nameBox().fill(sct); await btn('+ Section').click(); await wait(900); }
    }
    await p.locator('.iset-tree-name').filter({ hasText: /^Rack A$/ }).first().click(); await wait(1000);
    for (let i = 0; i < 4; i++) {
      const a = p.locator('button:visible').filter({ hasText: /^\s*Assign\s*$/ }).first();
      if (!(await a.count())) break;
      await a.click(); await wait(900);
    }
    const show = p.locator('label:visible').filter({ hasText: /Show location on medicine lists/ }).locator('input[type=checkbox]');
    if (await show.count() && !(await show.isChecked())) { await show.check().catch(() => {}); await wait(500); }
    await p.evaluate(() => document.querySelectorAll('*').forEach((e) => { if (e.scrollTop) e.scrollTop = 0; })); await wait(400);
    await blur(); await shot('shelf');
  },
  general_products: async () => {
    await nav('Home'); await wait(1200);
    await p.locator('button').filter({ hasText: /General Products/ }).first().evaluate((el) => el.click()); await wait(1500);
    if (await p.getByText(/No general products yet/).count()) {
      for (const [n, r, m] of [['DETTOL SOAP 75G', '38', '40'], ['N95 MASK', '20', '25'], ['PAMPERS M 20', '299', '320'], ['GLUCON-D 200G', '52', '55'], ['VOLINI SPRAY 60G', '185', '195']]) {
        const inputs = p.locator('.lp-f-wide input:visible, .lp-f-qty input:visible');
        await inputs.nth(0).fill(n); await inputs.nth(1).fill(r); await inputs.nth(2).fill(m);
        await btn('Add').click(); await wait(900);
      }
    }
    await blur(); await shot('general_products');
  },
  reorder: async () => {
    await settingsTab('Reorder'); await wait(1000);
    await btn('New Order').click().catch(() => {}); await wait(800);
    const create = btn('Create supplier-grouped drafts');
    if (await create.count()) { await create.click().catch(() => {}); await wait(3000); await closeDialogs(); }
    await btn('Pending Orders').click().catch(() => {}); await wait(1200);
    await blur(); await shot('reorder');
  },
  shortcuts: async () => { await settingsTab('⌨ Shortcuts'); await section('Keyboard Shortcuts'); await blur(); await shot('shortcuts'); },
  batch_upi: async () => {
    await settingsTab('Sales & Billing');
    await section('Batch Picker'); await blur(); await shot('settings_batch_picker');
    await section('UPI Payment QR'); await wait(500);
    const en = p.locator('input[type=checkbox]:visible').first();
    if (!(await en.isChecked())) { await en.check(); await wait(300); }
    const upi = p.locator('input.settings-input:visible').first(); await upi.fill('shreesamarth@upi');
    await btn('Save UPI Settings').click().catch(() => {}); await wait(1000); await closeDialogs();
    await blur(); await shot('settings_upi');
  },
  stores_lan: async () => {
    await settingsTab('Data & System');
    await section('Stores & Startup Alerts'); await blur(); await shot('settings_stores');
    await section('This PC on the LAN'); await blur(); await shot('settings_lan');
  },

  // ── wholesale store (engine with SATPUDA_WHOLESALE_OVERRIDE=1) ──
  wholesale: async () => {
    await nav('Sales'); await closeDialogs(); await wait(1500);
    const fld = (lbl) => p.locator('.field').filter({ has: p.locator('label', { hasText: lbl }) }).locator('input, select').first();
    const party = p.getByPlaceholder(/Type the medical's name/).first();
    await party.click(); await party.fill('SHREE GANESH MEDICAL NANDURA'); await wait(900); await p.keyboard.press('Escape').catch(() => {});
    await fld(/^Phone$/).fill('9876501234').catch(() => {});
    await p.getByPlaceholder(/Town \/ address/).first().fill('Nandura, Dist. Buldhana').catch(() => {});
    await fld(/^GSTIN/).fill('27AAACS1234A1Z2').catch(() => {});
    await fld(/^DL Numbers$/).fill('MH-BUL-20B-12345, 21B-12346').catch(() => {});
    const med = p.getByPlaceholder(/Search medicine/).first();
    for (const [name, qty, free] of [['eltroxin', '10', '1'], ['amlong', '12', '1'], ['amaryl', '5', '0'], ['montair', '6', '0'], ['dolo', '10', '1'], ['pantop', '10', '1']]) {
      await med.click(); await med.fill(name); await wait(1000);
      const row = p.locator('.two-step-row:visible').first();
      if (!(await row.waitFor({ timeout: 5000 }).then(() => true, () => false))) { console.log(' no match', name); continue; }
      await row.click(); await wait(900);
      const brow = p.locator('.two-step-row:visible').first();
      if (await brow.count()) { await brow.click(); await wait(600); }
      await fld(/^Qty/).fill(qty); await fld(/^Free$/).fill(free).catch(() => {});
      const rate = p.locator('input[title*="Rate A / B / C"]').first();
      if (await rate.count()) { await rate.click(); await p.keyboard.press('ArrowDown'); }   // Rate A
      await btn('Add Medicine').click(); await wait(1200); await closeDialogs();
    }
    await blur(); await shot('wholesale_sale');
    p.on('response', async (r) => { if (r.url().includes('/api/wholesale/sale/save') || r.url().includes('/api/sales/save')) console.log(' save ->', r.status(), (await r.text().catch(() => '')).slice(0, 400)); });
    await p.locator('button:visible').filter({ hasText: /Save Bill/ }).first().click().catch((e) => console.log(' save click', String(e).split('\n')[0])); await wait(3000);
    console.log(' msgs:', await p.locator('.ws-msg, .hint-text, [role=alert]').allInnerTexts().then((a) => a.filter(Boolean).slice(0, 5)));
    console.log(' dialogs:', await p.locator('[role=dialog]:visible h2').allInnerTexts().catch(() => []));
    await shot('_dbg_ws_save'); await closeDialogs();
    await nav('Sales History'); await wait(1200);
    await p.locator('.data-row:visible').first().dblclick().catch(() => {}); await wait(1500);
    await shot('wholesale_history_details');
    await closeDialogs();
  },
};

await p.goto(URL, { waitUntil: 'networkidle' });
await wait(5000);
await closeDialogs();
const list = only.length ? only : Object.keys(scenes).filter((s) => s !== 'wholesale');
for (const s of list) {
  if (!scenes[s]) { console.log('unknown scene', s); continue; }
  try { await closeDialogs(); await scenes[s](); }
  catch (e) { console.log('FAIL', s, String(e).split('\n')[0]); await p.screenshot({ path: OUT + '_fail2_' + s + '.png' }).catch(() => {}); }
}
await b.close();
