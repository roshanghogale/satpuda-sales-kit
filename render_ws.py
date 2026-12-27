"""Wholesale A4 tax invoice sample for the booklet: GET /api/wholesale/sale/preview?sale_id= -> Edge screenshot -> crop."""
import json, os, subprocess, sys, urllib.request
OUT = r"D:\projects\satpuda-sales-kit\shots"
EDGE = r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe"
sid = int(sys.argv[1])
r = json.load(urllib.request.urlopen(f"http://127.0.0.1:8795/api/wholesale/sale/preview?sale_id={sid}", timeout=60))
assert r.get("ok"), r
hp = os.path.join(OUT, "_ws_bill.html"); open(hp, "w", encoding="utf-8").write(r["html"])
full = os.path.join(OUT, "_ws_bill_full.png")
subprocess.run([EDGE, "--headless=new", "--disable-gpu", "--window-size=794,1123", "--force-device-scale-factor=2",
                f"--screenshot={full}", "file:///" + hp.replace(os.sep, "/")], check=True, capture_output=True, timeout=120)
from PIL import Image
im = Image.open(full).convert("L"); w, h = im.size; px = im.load()
ys = [y for y in range(h) if any(px[x, y] < 120 for x in range(0, w, 3))]
xs = [x for x in range(w) if any(px[x, y] < 120 for y in range(0, h, 3))]
box = (max(0, min(xs) - 30), max(0, min(ys) - 30), min(w, max(xs) + 30), min(h, max(ys) + 30))
Image.open(full).crop(box).save(os.path.join(OUT, "wholesale_bill.png")); print("crop", box, "bill", r.get("bill_no"))
