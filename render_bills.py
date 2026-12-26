"""Printed-bill samples for the booklet, from the sandbox engine's own renderers (read-only).
A5 GST bill = GET /api/sales/bill/preview (what Print Sales 1 prints); dot-matrix slip = format_bill_text.
"""
import json, os, subprocess, sys, urllib.request, html as H
PC = r"D:\projects\sales-lab\pc"; OUT = r"D:\projects\satpuda-sales-kit\shots"
EDGE = r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe"
SALE = int(sys.argv[1]) if len(sys.argv) > 1 else 650

def shot(html_path, png, w, h, scale=2):
    subprocess.run([EDGE, "--headless=new", "--disable-gpu", f"--window-size={w},{h}", f"--force-device-scale-factor={scale}",
                    f"--screenshot={png}", "file:///" + html_path.replace(os.sep, "/")], check=True, capture_output=True, timeout=120)

# 1. A5 bill via the engine
r = json.load(urllib.request.urlopen(f"http://127.0.0.1:8795/api/sales/bill/preview?sale_id={SALE}", timeout=60))
assert r.get("ok"), r
hp = os.path.join(OUT, "_bill_a5.html"); open(hp, "w", encoding="utf-8").write(r["html"])
shot(hp, os.path.join(OUT, "_bill_a5_full.png"), 794, 1123)   # A4 window; the A5 sheet sits inside
from PIL import Image
im = Image.open(os.path.join(OUT, "_bill_a5_full.png")).convert("L")
w, h = im.size; px = im.load()
ys = [y for y in range(h // 4, h) if any(px[x, y] < 90 for x in range(0, w, 3))]
xs = [x for x in range(w) if any(px[x, y] < 90 for y in range(h // 4, h, 3))]
box = (max(0, min(xs) - 24), max(0, min(ys) - 24), min(w, max(xs) + 24), min(h, max(ys) + 24))
Image.open(os.path.join(OUT, "_bill_a5_full.png")).crop(box).save(os.path.join(OUT, "bill_a5.png"))
print("a5 crop", box)
print("bill", r.get("bill_no"), "template", r.get("template"), "html", len(r["html"]))

# 2. dot-matrix slip text, in-process from the sandbox copy (read-only)
os.chdir(PC); sys.path.insert(0, PC)
import sqlite3
from core.bill_output import _load_sale_data
from core.dot_matrix_print import format_bill_text, printed_text
from core.bill_config import load_bill_print_settings
conn = sqlite3.connect(os.path.join(PC, "config", "stores", "Store_Shree_Samarth_Medical", "veterinary.db"))
conn.row_factory = sqlite3.Row
res = _load_sale_data(conn, SALE)
parts = res if isinstance(res, tuple) else (res,)
ctx = next(x for x in parts if hasattr(x, 'store_name'))
print('load_sale_data returned', [type(x).__name__ for x in parts])
settings = dict(load_bill_print_settings()); settings.update({"paper": "A5", "print_method": "dot_matrix", "dot_matrix_style": "new"})
text = printed_text(format_bill_text(ctx, settings))
tp = os.path.join(OUT, "_bill_slip.txt"); open(tp, "w", encoding="utf-8").write(text)
page = ("<html><body style='margin:0;background:#f3efe4'><pre style='font:13px/1.25 Consolas,monospace;color:#222;"
        "background:#fbf8f0;margin:18px;padding:22px 26px;border:1px solid #d8d2c4;display:inline-block;white-space:pre'>"
        + H.escape(text) + "</pre></body></html>")
hp2 = os.path.join(OUT, "_bill_slip.html"); open(hp2, "w", encoding="utf-8").write(page)
lines = text.count("\n") + 1; width = max(len(l) for l in text.splitlines())
shot(hp2, os.path.join(OUT, "bill_slip.png"), min(1000, width * 8 + 110), lines * 17 + 90)
print("slip lines", lines, "width", width)
