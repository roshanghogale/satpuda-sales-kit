// Screenshots of the sandbox app (UI http://127.0.0.1:5197 -> engine 8795) for the sales booklet.
// node shots.mjs [scene ...]      no args = every scene. Output: shots/<scene>.png (1366x768 @2x).
import { chromium } from 'file:///D:/video-lab/node_modules/playwright/index.mjs';

const URL = 'http://127.0.0.1:5197/';
const OUT = 'D:/projects/satpuda-sales-kit/shots/';
const only = process.argv.slice(2);

const b = await chromium.launch();
const ctx = await b.newContext({ viewport: { width: 1366, height: 768 }, deviceScaleFactor: 2 });
const p = await ctx.newPage();
p.setDefaultTimeout(15000);

const wait = (ms) => p.waitForTimeout(ms);
async function nav(name) {           // top bar buttons carry title="Sales (1)" etc.
  await p.locator(`nav button[title^="${name} ("]`).click();
  await wait(1200);
}
async function settingsTab(name) {
  await nav('Settings');
  await p.locator('button:visible').filter({ hasText: new RegExp('^\\s*' + name.replace(/[.*+?^${}()|[\]\\&]/g, '\\$&') + '\\s*$') }).first().click();
  await wait(1200);
}
async function section(name) {       // left "Sections" list inside a settings tab
  const el = p.locator('button:visible').filter({ hasText: new RegExp('^\\s*' + name + '\\s*$') }).last();
  if (await el.count()) { await el.click(); await wait(900); return; }
  await p.getByText(name, { exact: true }).first().click();
  await wait(900);
}
function btn(name) { return p.locator('button:visible').filter({ hasText: new RegExp('^\\s*' + name + '\\s*$') }).first(); }
const ROW = '.data-row:visible';
async function blur() { await p.mouse.click(1000, 40); await wait(250); }
async function shot(name) {
  await wait(700);
  await p.screenshot({ path: OUT + name + '.png' });
  console.log('shot', name);
}
async function closeDialogs() {
  for (let i = 0; i < 3; i++) {
    if (!(await p.locator('.modal-backdrop:visible, [role=dialog]:visible').count())) break;
    const close = p.locator('button:visible').filter({ hasText: /^(Close|Cancel|OK|✕)$/ }).last();
    if (await close.count()) { await close.click({ timeout: 3000 }).catch(() => {}); await wait(300); }
    else { await p.keyboard.press('Escape').catch(() => {}); }
  }
  await wait(300);
}
async function typeMedicine(text) {
  const box = p.getByPlaceholder(/Search medicine/).first();
  await box.click(); await box.fill(text); await wait(900);
}

const scenes = {
  home: async () => { await nav('Home'); await blur(); await shot('home'); },

  sales_bill: async () => {
    await nav('Sales');
    // customer with a due
    const cust = p.getByPlaceholder(/Counter Sale/i).first();
    await cust.click(); await cust.fill('Suresh'); await wait(900);
    await p.keyboard.press('ArrowDown'); await p.keyboard.press('Enter'); await wait(700);
    let doctorSet = false;
    const qtyBox = p.locator('.field').filter({ has: p.locator('label', { hasText: /^Quantity$/ }) }).locator('input').first();
    for (const [med, qty] of [['dolo', '10'], ['revital', '10'], ['pantop', '15'], ['becosules', '20']]) {
      await typeMedicine(med); console.log(' typed', med);
      const mrow = p.locator('.two-step-row:visible').first();
      if (!(await mrow.waitFor({ timeout: 5000 }).then(() => true, () => false))) { console.log(' no match for', med); continue; }
      await mrow.click(); await wait(900); console.log(' picked medicine');
      if (med === 'revital') { await shot('batch_picker'); }
      const brow = p.locator('.two-step-row:visible').first();
      if (await brow.count()) { await brow.click(); await wait(600); console.log(' picked batch'); }
      await qtyBox.click(); await qtyBox.fill(qty); await wait(300);
      await btn('Add Medicine').click(); await wait(1200); console.log(' added');
      if (await p.locator('.modal-backdrop:visible, [role=dialog]:visible').count()) {
        if (!doctorSet) { await shot('sales_schedule'); }
        await p.locator('button:visible').filter({ hasText: /^OK$/ }).last().click(); await wait(500);
        if (!doctorSet) {   // the schedule rule: pick a doctor, then add the line again
          const doc = p.getByPlaceholder('Doctor name').first();
          await doc.click(); await doc.fill('Kulk'); await wait(1000); await p.locator('text=/KULKARNI/i').first().click(); await wait(500);
          doctorSet = true; await btn('Add Medicine').click(); await wait(1200); console.log(' added after doctor');
        }
      }
    }
    await blur();
    await shot('sales_bill');
    // leave the draft: clear so the next scene starts clean
    await p.keyboard.press('Shift+F5').catch(() => {}); await wait(400); await closeDialogs();
  },

  purchase_bill: async () => {
    await nav('Purchase History'); await wait(800);
    const row = p.locator(ROW).first();
    await row.dblclick(); await wait(1500);
    await blur(); await shot('purchase_bill');
    await closeDialogs(); await nav('Purchase'); await blur(); await shot('purchase_empty');
  },

  inventory: async () => {
    await nav('Inventory'); await blur(); await shot('inventory');
    const exp = p.getByRole('combobox').filter({ hasText: /Expir|All/ }).first();
    // expired filter: try the select whose option list contains "Expired"
    const selects = p.locator('select:visible');
    const n = await selects.count();
    for (let i = 0; i < n; i++) {
      const opts = await selects.nth(i).locator('option').allInnerTexts();
      if (opts.some(o => /^Expired$/i.test(o.trim()))) { await selects.nth(i).selectOption({ label: 'Expired' }); break; }
    }
    await wait(1200); await shot('inventory_expired');
    // medicine edit dialog from the first row
    for (let i = 0; i < n; i++) {
      const opts = await selects.nth(i).locator('option').allInnerTexts();
      if (opts.some(o => /^Expired$/i.test(o.trim()))) { await selects.nth(i).selectOption({ index: 0 }); break; }
    }
    await wait(900);
    await p.locator(ROW).first().dblclick(); await wait(1500); await shot('medicine_edit');
    await closeDialogs();
  },

  drug_inspector: async () => {
    await nav('Inventory');
    await btn('Export').click(); await wait(700);
    const item = p.getByText(/stock register/i).first();
    if (await item.count()) { await item.click(); await wait(600); await btn('Next').click().catch(() => {}); await wait(1800); await shot('drug_inspector'); }
    else { await shot('inventory_export_menu'); }
    await closeDialogs();
  },

  sales_history: async () => {
    await nav('Sales History');
    await btn('This month').click().catch(() => {});
    await wait(1200); await blur(); await shot('sales_history');
    await wait(800); await p.locator(ROW).first().dblclick(); await wait(1500);
    await shot('bill_details');
    await closeDialogs();
  },

  doctor_margin: async () => {
    await nav('Sales History');
    await btn('Doctor Margin').click(); await wait(1500);
    await btn('Bill-wise profit').click().catch(() => {}); await wait(2500);
    await shot('doctor_margin');
    await closeDialogs();
  },

  purchase_history: async () => { await nav('Purchase History'); await wait(800); await blur(); await shot('purchase_history'); },

  returns: async () => {
    await nav('Returns');
    const bill = p.getByPlaceholder(/Search bill/).first();
    await bill.click(); await bill.fill('SCB593'); await wait(1200); await p.keyboard.press('ArrowDown'); await p.keyboard.press('Enter'); await wait(800);
    if (await btn('Load Bill').count()) { await btn('Load Bill').click().catch(() => {}); await wait(1500); }
    await blur(); await shot('returns');
  },

  payments: async () => {
    await settingsTab('Payment');
    await btn('Customer Payment').click(); await wait(900);
    const c = p.getByPlaceholder(/Search customer/).first();
    if (await c.count()) { await c.click(); await c.fill('Suresh'); await wait(900); await p.keyboard.press('ArrowDown'); await p.keyboard.press('Enter'); await wait(900); }
    await blur(); await shot('payments');
  },

  ledger: async () => {
    await settingsTab('Ledger');
    const c = p.getByPlaceholder(/Search supplier/).first();
    await c.click(); await c.fill('OM'); await wait(1200); await p.locator('text=/OM PHARMA/i').first().click(); await wait(600);
    await btn('View Statement').click(); await wait(1800);
    await blur(); await shot('ledger');
  },

  contacts: async () => { await settingsTab('Contacts'); await section('Customers'); await blur(); await shot('contacts'); },
  alerts: async () => { await settingsTab('Alert & Monitoring'); await wait(1500); await blur(); await shot('alerts'); },
  gst_reports: async () => {
    await settingsTab('GST Reports'); await wait(1500);
    const run = p.getByRole('button', { name: /Show|Run|Load|View|Apply/i }).first();
    if (await run.count()) { await run.click(); await wait(2000); }
    await blur(); await shot('gst_reports');
  },
  cash_expenses: async () => { await settingsTab('Cash & Expenses'); await wait(1500); await blur(); await shot('cash_expenses'); },
  accounts: async () => {
    await settingsTab('Accounts'); await wait(1200);
    const run = p.getByRole('button', { name: /Show|Run|Load|View|Apply|This month/i }).first();
    if (await run.count()) { await run.click(); await wait(2000); }
    await blur(); await shot('accounts');
  },
  settings_profile: async () => { await settingsTab('Pharmacy Profile'); await blur(); await shot('settings_profile'); await section('Bill Template'); await shot('settings_bill_template'); },
  settings_appearance: async () => { await settingsTab('Appearance'); await blur(); await shot('settings_appearance'); },
  settings_columns: async () => { await settingsTab('Layout & Lists'); await section('Column Visibility'); await blur(); await shot('settings_columns'); },
  settings_import: async () => { await settingsTab('Import'); await blur(); await shot('settings_import'); },
  settings_data: async () => { await settingsTab('Data & System'); await blur(); await shot('settings_data'); },
};

await p.goto(URL, { waitUntil: 'networkidle' });
await wait(5000);
// The startup alert board (low stock / expiry / dues) shows when the app opens: keep it for the booklet.
if (await p.getByText('Startup Alerts').count()) { await shot('startup_alerts'); }
await closeDialogs();
const list = only.length ? only : Object.keys(scenes);
for (const s of list) {
  if (!scenes[s]) { console.log('unknown scene', s); continue; }
  try { await closeDialogs(); await scenes[s](); }
  catch (e) { console.log('FAIL', s, String(e).split('\n')[0]); await p.screenshot({ path: OUT + '_fail_' + s + '.png' }).catch(() => {}); }
}
await b.close();
