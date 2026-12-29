"""Build the sales booklet PDFs from pages.json + shots/ on the company letterhead.

python build.py            -> out/Satpuda_Core_PC_Guide_EN.pdf and _MR.pdf (with pitch boxes)
python build.py --shop     -> also *_SHOP.pdf editions without the pitch boxes (for shop owners)
Rendering: Microsoft Edge headless print-to-pdf (Devanagari via Nirmala UI).
Letterhead: brand/letterhead.pdf -> brand/letterhead.png (rasterized once, used as page background).
"""
import html, json, os, re, subprocess, sys

ROOT = os.path.dirname(os.path.abspath(__file__))
EDGE = r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe"
# Own profile: with the default one, Edge hands the job to any Edge already running and never exits.
EDGE_PROFILE = f"--user-data-dir={os.path.join(os.path.dirname(os.path.abspath(__file__)), '.edge-profile')}"
def _arg(name, default):
    """--name value on the command line, else default."""
    if name in sys.argv:
        i = sys.argv.index(name)
        if i + 1 < len(sys.argv):
            return sys.argv[i + 1]
    return default


PAGES_FILE = _arg("--pages", "pages.json")
OUT_NAME = _arg("--name", "Satpuda_Core_PC_Guide")
PAGES = json.load(open(os.path.join(ROOT, PAGES_FILE), encoding="utf-8"))
LH_PDF = os.path.join(ROOT, "brand", "letterhead.pdf")
LH_PNG = os.path.join(ROOT, "brand", "letterhead.png")


def ensure_letterhead():
    if os.path.isfile(LH_PNG) and os.path.getmtime(LH_PNG) >= os.path.getmtime(LH_PDF):
        return
    import pymupdf
    doc = pymupdf.open(LH_PDF)
    doc[0].get_pixmap(matrix=pymupdf.Matrix(3, 3), alpha=False).save(LH_PNG)


def furl(path):
    return "file:///" + path.replace(os.sep, "/")


# Letterhead geometry (A4): header art ends ~48 mm from the top, footer strip starts ~262 mm.
CSS = """
@page { size: A4; margin: 0; }
* { box-sizing: border-box; }
body { margin: 0; font-family: 'Nirmala UI', 'Segoe UI', Arial, sans-serif; color: #1b2636; }
.page { width: 210mm; height: 297mm; padding: 14mm 16mm 16mm; page-break-after: always; position: relative; overflow: hidden; background: #fff; }
.hdr { position: absolute; top: 0; left: 0; right: 0; height: 19.5mm; border-bottom: 0.5mm solid #1f4fa3; }
.hdr img { position: absolute; left: 14mm; top: 3.5mm; height: 13mm; }
.hdr .co { position: absolute; right: 16mm; top: 5mm; text-align: right; line-height: 1.3; }
.hdr .co b { display: block; font-size: 10.5pt; color: #1b1f8a; letter-spacing: .02em; }
.hdr .co span { font-size: 8pt; color: #1299c4; font-weight: 700; }
.ftr { position: absolute; left: 16mm; right: 16mm; bottom: 7mm; border-top: 0.4mm solid #1f4fa3; padding-top: 1.4mm; font-size: 7.4pt; color: #1b2636; display: flex; justify-content: space-between; white-space: nowrap; }
.ftr .mail { color: #1f4fa3; }
.page:last-child { page-break-after: auto; }
.top { display: flex; justify-content: space-between; align-items: center; margin: 0 0 4mm;
       background: linear-gradient(90deg, #2b1c7a 0%%, #1f4fa3 55%%, #1299c4 100%%); color: #fff;
       border-radius: 3mm; padding: 2.6mm 5mm; box-shadow: 0 2mm 5mm rgba(31,79,163,.18); }
.top h1 { font-size: 14.5pt; margin: 0; font-weight: 700; letter-spacing: .01em; }
.top .num { font-size: 8.5pt; background: rgba(255,255,255,.18); border-radius: 10mm; padding: 1mm 3mm; white-space: nowrap; }
.shot { width: 100%%; border: 1px solid #d7deea; border-radius: 3mm; display: block; box-shadow: 0 1.5mm 4mm rgba(20,40,80,.10); background: #fff; }
.shot.small { width: 60%%; margin: 0 auto; }
.what { font-size: 11pt; line-height: 1.5; margin: 3.5mm 0 2mm; }
h2 { font-size: 9.6pt; color: #1f4fa3; margin: 3mm 0 1.5mm; text-transform: uppercase; letter-spacing: .08em; display: flex; align-items: center; gap: 2mm; }
h2::before { content: ''; width: 2.4mm; height: 2.4mm; border-radius: 50%%; background: linear-gradient(135deg, #7a2bd6, #1299c4); }
ol.steps { list-style: none; margin: 0; padding: 0; font-size: 10.3pt; line-height: 1.45; counter-reset: st; }
ol.steps li { counter-increment: st; position: relative; padding-left: 7.5mm; margin-bottom: 1.3mm; }
ol.steps li::before { content: counter(st); position: absolute; left: 0; top: .2mm; width: 5.4mm; height: 5.4mm; border-radius: 50%%;
        background: linear-gradient(135deg, #1f4fa3, #1299c4); color: #fff; font-size: 7.6pt; font-weight: 700; display: flex; align-items: center; justify-content: center; }
.card { border-radius: 3mm; padding: 2.8mm 4mm 2.8mm 11mm; font-size: 10.3pt; line-height: 1.45; margin-top: 2.6mm; position: relative; }
.card::before { position: absolute; left: 3.2mm; top: 2.4mm; width: 5.6mm; height: 5.6mm; border-radius: 50%%; color: #fff; font-size: 8.5pt; font-weight: 700;
        display: flex; align-items: center; justify-content: center; }
.sell { background: #eaf7ee; border: 1px solid #bfe5cb; }
.sell::before { content: '\\2713'; background: #1aa34a; }
.pitch { background: #fff4e3; border: 1px solid #f4d6a6; }
.pitch::before { content: '\\27A4'; background: #e4891a; }
.card b { color: #14203a; }
.meta { position: absolute; bottom: 8mm; left: 16mm; right: 16mm; display: flex; justify-content: space-between; align-items: center; font-size: 7.8pt; color: #7d8aa0; }
.meta .pg { background: #eef2f9; color: #1f4fa3; border-radius: 10mm; padding: .8mm 3mm; font-weight: 700; }
.cover { padding: 62mm 18mm 40mm; background: #fff url('%(lh)s') no-repeat 0 0 / 210mm 297mm; }
.hero { background: linear-gradient(135deg, #2b1c7a 0%%, #1f4fa3 55%%, #1299c4 100%%); color: #fff; border-radius: 6mm; padding: 16mm 14mm 14mm;
        box-shadow: 0 6mm 14mm rgba(31,79,163,.28); }
.hero h1 { font-size: 34pt; margin: 0 0 3mm; line-height: 1.1; }
.hero h2 { font-size: 15pt; color: #d9e6ff; margin: 0 0 9mm; font-weight: 400; text-transform: none; letter-spacing: 0; display: block; }
.hero h2::before { display: none; }
.hero p { font-size: 11pt; color: #eef4ff; line-height: 1.6; margin: 0; }
.chips { display: flex; gap: 2.5mm; flex-wrap: wrap; margin-top: 9mm; }
.chip { border: 1px solid rgba(255,255,255,.55); border-radius: 10mm; padding: 1.3mm 4mm; font-size: 9pt; color: #fff; }
.cover .tag { margin-top: 10mm; font-size: 9.5pt; color: #5e6c82; text-align: center; }
.cover .feat { display: grid; grid-template-columns: repeat(3, 1fr); gap: 3mm; margin-top: 10mm; }
.cover .feat div { background: #fff; border: 1px solid #dde4ef; border-radius: 3mm; padding: 3mm 3.5mm; font-size: 9.2pt; line-height: 1.35; color: #1b2636; box-shadow: 0 1mm 3mm rgba(20,40,80,.06); }
.cover .feat b { display: block; color: #1f4fa3; font-size: 10pt; margin-bottom: .8mm; }
.toc { display: grid; grid-template-columns: 1fr 1fr; gap: 1mm 6mm; list-style: none; margin: 0; padding: 0; counter-reset: tc; }
.toc .pn { float: right; color: #1f4fa3; font-weight: 700; margin-left: 2mm; }
.toc li { counter-increment: tc; font-size: 9.8pt; line-height: 1.3; padding: 1.5mm 2mm 1.5mm 9mm; position: relative; border-bottom: 1px solid #e6ebf3; }
.toc li::before { content: counter(tc); position: absolute; left: 0; top: 1.5mm; width: 6mm; text-align: right; color: #1299c4; font-weight: 700; font-size: 9pt; }
.two { display: grid; grid-template-columns: 1fr 1fr; gap: 4mm; align-items: start; }
.two img { width: 100%%; border: 1px solid #d7deea; border-radius: 3mm; box-shadow: 0 1.5mm 4mm rgba(20,40,80,.10); background: #fff; }
.two.stack { display: flex; flex-direction: column; gap: 3mm; }
.blk { display: block; }
.contd { font-size: 9pt; color: #7d8aa0; margin: 0 0 3mm; }
.kv { width: 100%%; border-collapse: separate; border-spacing: 0 1.2mm; font-size: 10.3pt; margin-top: 1mm; }
.kv td { padding: 2mm 3mm; vertical-align: top; background: #f4f7fc; line-height: 1.4; }
.kv td:first-child { font-weight: 700; width: 30%%; color: #1f4fa3; border-radius: 2.5mm 0 0 2.5mm; background: #e9effa; }
.kv td:last-child { border-radius: 0 2.5mm 2.5mm 0; }
""" % {"lh": furl(LH_PNG)}


def t(d, lang):
    if isinstance(d, dict):
        return d.get(lang) or d.get("en") or ""
    return d or ""


def esc(s):
    return html.escape(str(s))


def img_tag(name, cls="shot"):
    path = os.path.join(ROOT, "shots", name)
    if not os.path.isfile(path):
        return f'<div class="shot" style="height:70mm;display:flex;align-items:center;justify-content:center;color:#999">[{esc(name)} missing]</div>'
    return f'<img class="{cls}" src="{furl(path)}">'


def page_blocks(pg, lang, with_pitch, L):
    """The content blocks of one page in order (picture, what, steps, table, sell, pitch)."""
    out = []
    kind = pg.get("kind", "screen")
    if kind == "screen":
        out.append(img_tag(pg["shot"]))
    elif kind == "two":
        out.append("<div class='two" + (" stack" if pg.get("stack") else "") + "'>" + "".join(img_tag(s, "") for s in pg["shots"]) + "</div>")
    elif kind == "small":
        out.append(img_tag(pg["shot"], "shot small"))
    if pg.get("what"):
        out.append(f"<div class='what'>{esc(t(pg['what'], lang))}</div>")
    if pg.get("steps"):
        out.append(f"<h2>{L['steps']}</h2><ol class='steps'>" + "".join(f"<li>{esc(t(s, lang))}</li>" for s in pg["steps"]) + "</ol>")
    if pg.get("table"):
        out.append("<table class='kv'>" + "".join(f"<tr><td>{esc(t(k, lang))}</td><td>{esc(t(v, lang))}</td></tr>" for k, v in pg["table"]) + "</table>")
    if pg.get("sell"):
        out.append(f"<div class='card sell'><b>{L['sell']}:</b> {esc(t(pg['sell'], lang))}</div>")
    if with_pitch and pg.get("pitch"):
        out.append(f"<div class='card pitch'><b>{L['pitch']}:</b> {esc(t(pg['pitch'], lang))}</div>")
    return out


CONTENT_BOTTOM_MM = 281  # inner pages are plain (letterhead on the cover only); .meta sits at 8 mm from the bottom
HDR = FTR = ""  # owner (27 Dec): no brand strip on inner pages, it was too small to be worth the space


def measure(html_path):
    """[[bottom_mm of each .blk] per .page] via Playwright (D:/video-lab/node_modules)."""
    js = os.path.join(ROOT, "out", "_measure.json")
    subprocess.run(["node", os.path.join(ROOT, "measure.mjs"), html_path, js], check=True, capture_output=True, timeout=120)
    return json.load(open(js, encoding="utf-8"))


def check_fit(doc_html_path):
    """Return [(page index, bottom mm)] for pages whose content reaches past CONTENT_BOTTOM_MM (all pages)."""
    bottoms = measure(doc_html_path)
    return [(i, max(b)) for i, b in enumerate(bottoms) if b and max(b) > CONTENT_BOTTOM_MM]


def find_splits(lang, with_pitch):
    """{page id: [block indexes where a new page starts]} so that no block crosses CONTENT_BOTTOM_MM.
    The picture always stays on the first page; later blocks move whole to a continuation page."""
    splits = {}
    for _round in range(5):
        doc = render(lang, with_pitch, splits)
        hp = os.path.join(ROOT, "out", f"_measure_{lang}.html")
        open(hp, "w", encoding="utf-8").write(doc)
        bottoms = measure(hp)
        ids = re.findall(r"<div class='page' data-id='([^']+)' data-part='(\d+)'", doc)
        changed = False
        for (pid, part), bl in zip(ids, bottoms[1:]):
            over = [i for i, b in enumerate(bl) if b > CONTENT_BOTTOM_MM]
            if not over:
                continue
            if pid == "__toc__":
                # one block holding the whole list: move the entries that do not fit to the next page
                n_items = len(PAGES["pages"]) - (splits.get("__toc__", [0])[-1] if splits.get("__toc__") else 0)
                rows_fit = max(2, int(n_items * (CONTENT_BOTTOM_MM - 60) / max(bl[0] - 60, 1)) // 2 * 2)
                base = splits.get("__toc__", [0])[-1] if splits.get("__toc__") else 0
                cut = base + rows_fit
                if cut < len(PAGES["pages"]) and cut not in splits.setdefault("__toc__", []):
                    splits["__toc__"].append(cut); splits["__toc__"].sort(); changed = True
                continue
            first = max(over[0], 1)  # never split before the picture
            if first >= len(bl):
                continue
            pg = next(p for p in PAGES["pages"] if p["id"] == pid)
            if first == len(bl) - 1 and len(bl) >= 4 and with_pitch and pg.get("sell") and pg.get("pitch"):
                first -= 1  # take the green card along, so the continued page is not one lone card
            # block index within the whole page = offset of this part + first
            offset = (splits.get(pid, [0, 0])[int(part) - 1] if int(part) else 0)
            cut = offset + first
            lst = splits.setdefault(pid, [])
            if cut not in lst:
                lst.append(cut); lst.sort(); changed = True
        if not changed:
            break
    return splits


def render(lang, with_pitch, splits=None):
    L = {"en": {"steps": "How the shop uses it", "sell": "Why shops like it",
                "pitch": "How to show it at the counter", "toc": "Contents", "page": "Page", "contd": "(continued)",
                "chips": ["PC app", "Works offline", "Retail + wholesale", "GST + Drug Inspector reports"],
                "feat": [("No AMC", "One-time price for the PC software."),
                         ("Offline first", "Billing never waits for the net."),
                         ("Bill import", "Supplier PDF, Excel or photo fills the purchase."),
                         ("Phone + web", "Owner's phone and a second counter."),
                         ("Old data in", "Micropro / PharmaZip / Medivision loaded."),
                         ("Local team", "Setup, training and updates included.")]},
         "mr": {"steps": "दुकानात कसं वापरतात", "sell": "दुकानदारांना हे का आवडतं",
                "pitch": "काउंटरवर कसं दाखवायचं", "toc": "अनुक्रमणिका", "page": "पान", "contd": "(पुढे)",
                "chips": ["PC अ‍ॅप", "ऑफलाइन चालतं", "रिटेल + होलसेल", "GST + ड्रग इन्स्पेक्टर रिपोर्ट"],
                "feat": [("AMC नाही", "PC सॉफ्टवेअरची किंमत एकदाच."),
                         ("ऑफलाइन फर्स्ट", "बिलिंग नेटसाठी कधीच थांबत नाही."),
                         ("बिल इम्पोर्ट", "सप्लायरचं PDF, Excel किंवा फोटो खरेदी भरतं."),
                         ("फोन + वेब", "मालकाचा फोन आणि दुसरा काउंटर."),
                         ("जुना डेटा आत", "Micropro / PharmaZip / Medivision भरून मिळतं."),
                         ("स्थानिक टीम", "सेटअप, प्रशिक्षण, अपडेट समाविष्ट.")]},
         "hi": {"steps": "दुकान में कैसे इस्तेमाल होता है", "sell": "दुकानदारों को यह क्यों पसंद है",
                "pitch": "काउंटर पर कैसे दिखाएँ", "toc": "विषय-सूची", "page": "पेज", "contd": "(आगे)",
                "chips": ["PC ऐप", "ऑफलाइन चलता है", "रिटेल + होलसेल", "GST + ड्रग इंस्पेक्टर रिपोर्ट"],
                "feat": [("AMC नहीं", "PC सॉफ्टवेयर की कीमत एक ही बार."),
                         ("ऑफलाइन फर्स्ट", "बिलिंग नेट के लिए कभी नहीं रुकती."),
                         ("बिल इम्पोर्ट", "सप्लायर का PDF, Excel या फोटो खरीदी भर देता है."),
                         ("फोन + वेब", "मालिक का फोन और दूसरा काउंटर."),
                         ("पुराना डेटा अंदर", "Micropro / PharmaZip / Medivision भरकर मिलता है."),
                         ("लोकल टीम", "सेटअप, ट्रेनिंग, अपडेट शामिल.")]}}[lang]
    # A pages file may carry its own wording for the labels, chips and cover features.
    for k, v in (PAGES["meta"].get("labels") or {}).get(lang, {}).items():
        L[k] = v
    meta = PAGES["meta"]
    out = [f"<!doctype html><html lang='{lang}'><head><meta charset='utf-8'><style>{CSS}</style></head><body>"]
    # cover
    chips = "".join(f"<span class='chip'>{esc(c)}</span>" for c in L["chips"])
    feat = "".join(f"<div><b>{esc(a)}</b>{esc(b)}</div>" for a, b in L["feat"])
    # the shop edition (no pitch boxes) may carry its own cover wording: meta.subtitle_shop / cover_text_shop
    sub = meta.get("subtitle_shop") if not with_pitch and meta.get("subtitle_shop") else meta["subtitle"]
    cov = meta.get("cover_text_shop") if not with_pitch and meta.get("cover_text_shop") else meta["cover_text"]
    out.append(f"<div class='page cover'><div class='hero'><h1>{esc(t(meta['title'], lang))}</h1><h2>{esc(t(sub, lang))}</h2>"
               f"<p>{esc(t(cov, lang))}</p><div class='chips'>{chips}</div></div>"
               f"<div class='feat'>{feat}</div><div class='tag'>{esc(t(meta['cover_tag'], lang))}</div></div>")
    # toc (split over pages when the list would reach the footer; see find_splits)
    cuts = (splits or {}).get("__toc__", [])
    toc_pages = len(cuts) + 1
    pn, titles = 1 + toc_pages, []
    for pg in PAGES["pages"]:
        pn += 1
        titles.append(f"{esc(t(pg['title'], lang))}<span class='pn'>{pn}</span>")
        pn += len((splits or {}).get(pg["id"], []))
    chunks, start = [], 0
    for c in cuts:
        chunks.append(titles[start:c]); start = c
    chunks.append(titles[start:])
    for i, chunk in enumerate(chunks):
        first = sum(len(ch) for ch in chunks[:i])
        out.append(f"<div class='page' data-id='__toc__' data-part='{i}'>{HDR}<div class='top'><h1>{L['toc']}{' ' + L['contd'] if i else ''}</h1></div>")
        out.append(f"<div class='blk'><ol class='toc' style='counter-reset: tc {first}'>" + "".join(f"<li>{x}</li>" for x in chunk) + f"</ol></div>{FTR}</div>")
    n = 2
    for pg in PAGES["pages"]:
        blocks = page_blocks(pg, lang, with_pitch, L)
        parts = [blocks]
        if splits is not None:
            parts = []
            cut = splits.get(pg["id"], [])
            start = 0
            for c in cut:
                parts.append(blocks[start:c]); start = c
            parts.append(blocks[start:])
        for i, part in enumerate(parts):
            n += 1
            title = esc(t(pg['title'], lang)) + (" " + L["contd"] if i else "")
            out.append(f"<div class='page' data-id='{pg['id']}' data-part='{i}'>{HDR}<div class='top'><h1>{title}</h1><span class='num'>{L['page']} {n}</span></div>")
            out.extend(f"<div class='blk'>{b}</div>" for b in part)
            out.append(f"<div class='meta'><span>{esc(t(meta['footer'], lang))}</span><span class='pg'>{n}</span></div>{FTR}</div>")
    out.append("</body></html>")
    return "\n".join(out)


def to_pdf(html_path, pdf_path):
    subprocess.run([EDGE, EDGE_PROFILE, "--headless=new", "--disable-gpu", "--no-pdf-header-footer",
                    f"--print-to-pdf={pdf_path}", furl(html_path)],
                   check=True, capture_output=True, timeout=180)


def preview(lang, idx, out_png):
    """Rasterize one page (0 = cover, 1 = contents, 2.. = pages) for a visual check. out_png must be absolute."""
    ensure_letterhead()
    doc = render(lang, True, find_splits(lang, True))
    head, body = doc.split("<body>", 1)
    pages = body.split("<div class='page")
    page_html = "<div class='page" + pages[idx + 1]
    if idx + 1 == len(pages) - 1:
        page_html = page_html.replace("</body></html>", "")
    tmp = os.path.join(ROOT, "out", f"_preview_{lang}_{idx}.html")
    open(tmp, "w", encoding="utf-8").write(head + "<body>" + page_html + "</body></html>")
    subprocess.run([EDGE, EDGE_PROFILE, "--headless=new", "--disable-gpu", "--window-size=794,1123", "--force-device-scale-factor=1.5",
                    f"--screenshot={out_png}", furl(tmp)], check=True, capture_output=True, timeout=120)


if __name__ == "__main__":
    shop = "--shop" in sys.argv
    os.makedirs(os.path.join(ROOT, "out"), exist_ok=True)
    ensure_letterhead()
    for lang in ("en", "mr", "hi"):
        for pitch in ([True, False] if shop else [True]):
            name = f"{OUT_NAME}_{lang.upper()}{'' if pitch else '_SHOP'}"
            hp = os.path.join(ROOT, "out", name + ".html")
            splits = find_splits(lang, pitch)
            if splits: print("  continued pages:", splits)
            open(hp, "w", encoding="utf-8").write(render(lang, pitch, splits))
            to_pdf(hp, os.path.join(ROOT, "out", name + ".pdf"))
            print("built", name + ".pdf")
