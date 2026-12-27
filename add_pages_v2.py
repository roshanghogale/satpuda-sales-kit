# -*- coding: utf-8 -*-
"""Edition 2 (27 Dec 2026): add the pages the first booklet left out — regular medicines,
sales tabs & tools, print settings, Print All, wholesale, purchase form fields, merge,
opening stock, shelf, general products, reorder, shortcuts, batch picker + UPI, stores + LAN.
Idempotent: a page whose id already exists is replaced in place.

python -X utf8 add_pages_v2.py
"""
import json, os

ROOT = os.path.dirname(os.path.abspath(__file__))
PATH = os.path.join(ROOT, "pages.json")
d = json.load(open(PATH, encoding="utf-8"))


def T(en, mr):
    return {"en": en, "mr": mr}


NEW = []  # (after_id, page)


def page(after, pid, kind, shots, title, what, steps, sell, pitch, **extra):
    p = {"id": pid, "kind": kind}
    if kind == "two":
        p["shots"] = shots
    else:
        p["shot"] = shots
    p.update({"title": title, "what": what, "steps": steps, "sell": sell, "pitch": pitch})
    p.update(extra)
    NEW.append((after, p))


# ── Sales ────────────────────────────────────────────────────────────────────
page("sales_batch", "regular", "two", ["regular_offer.png", "regular_manager.png"],
     T("Regular medicines — the customer's standing list",
       "रेग्युलर औषधं — ग्राहकाची ठरलेली यादी"),
     T("For the BP, sugar and thyroid customers who buy the same medicines every month. The shop keeps a list per customer. "
       "The moment that customer is picked on a bill, the list pops up (first picture): give all, give some, change a quantity, "
       "and the lines are on the bill. The second picture is where the list is made and edited.",
       "दर महिन्याला तीच औषधं घेणाऱ्या BP, शुगर, थायरॉइडच्या ग्राहकांसाठी. दुकान प्रत्येक ग्राहकाची यादी ठेवतं. "
       "बिलावर तो ग्राहक निवडताच यादी समोर येते (पहिलं चित्र): सगळी द्या, काही द्या, नग बदला — ओळी बिलात. "
       "दुसऱ्या चित्रात यादी बनवतात आणि बदलतात."),
     [T("Sales → Tabs & Tools → Regular medicines opens the list for the customer on the bill; 'Yaadi badla' on the popup does the same.",
        "Sales → Tabs & Tools → Regular medicines ने बिलावरच्या ग्राहकाची यादी उघडते; पॉपअपवरचं 'यादी बदला' तेच करतं."),
      T("Quantity is kept in strips, tablets or units per medicine, so the popup already has the right numbers.",
        "प्रत्येक औषधाचे नग स्ट्रिप, गोळ्या किंवा युनिटमध्ये ठेवलेले असतात, त्यामुळे पॉपअपमध्ये आकडे आधीच बरोबर."),
      T("'Take from this bill' turns the lines of an open bill into the customer's list in one click.",
        "'या बिलातली औषधं यादीत घ्या' ने उघड्या बिलाच्या ओळी एका क्लिकमध्ये ग्राहकाची यादी होतात."),
      T("The phone app shows the same list for the same customer.",
        "फोन अ‍ॅपवर त्याच ग्राहकाची तीच यादी दिसते.")],
     T("A monthly customer's bill is three keys: pick the name, Enter on the popup, F5.",
       "महिन्याच्या ग्राहकाचं बिल तीन कीमध्ये: नाव निवडा, पॉपअपवर Enter, F5."),
     T("Ask: 'How many customers come every month for the same medicines?' Then show the popup appearing on their name.",
       "विचारा: 'दर महिन्याला तीच औषधं घ्यायला किती ग्राहक येतात?' मग त्यांच्या नावावर पॉपअप येताना दाखवा."))

page("regular", "sales_tools", "screen", "sales_tools.png",
     T("Sales — several bills open, Tabs & Tools",
       "सेल्स — एकावेळी अनेक बिलं, Tabs & Tools"),
     T("Each open bill is a tab at the top of the Sales screen. A customer who steps away to fetch money keeps their bill; "
       "the next customer is billed in a new tab. Tabs & Tools holds the extras: new sale, close this sale, recent bills, "
       "last bill, add a medicine that is not in stock, the signature picture on bills, and regular medicines.",
       "Sales स्क्रीनवर प्रत्येक उघडं बिल म्हणजे वरचा एक टॅब. पैसे आणायला गेलेल्या ग्राहकाचं बिल तसंच राहतं; "
       "पुढच्या ग्राहकाचं बिल नवीन टॅबमध्ये. Tabs & Tools मध्ये बाकीचं: नवीन सेल, हे बिल बंद, अलीकडची बिलं, "
       "शेवटचं बिल, स्टॉकमध्ये नसलेलं औषध जोडणं, बिलावरची सहीची प्रतिमा, आणि रेग्युलर औषधं."),
     [T("Ctrl+T new tab, Ctrl+Tab next tab, Ctrl+W close — the same keys as a browser.",
        "Ctrl+T नवीन टॅब, Ctrl+Tab पुढचा टॅब, Ctrl+W बंद — ब्राउझरसारख्याच की."),
      T("A half-made bill is autosaved; if the PC restarts it is offered back.",
        "अर्धवट बिल आपोआप सेव्ह होतं; PC रीस्टार्ट झाला तरी परत मिळतं."),
      T("Add no stock: sells a medicine the shop has not entered yet; stock is corrected when the purchase comes in.",
        "Add no stock: अजून न भरलेलं औषध विकता येतं; खरेदी आल्यावर स्टॉक जुळतो."),
      T("Recent bills / Last bill reopen a bill for a reprint or a correction without leaving the screen.",
        "Recent bills / Last bill ने स्क्रीन न सोडता बिल पुन्हा उघडून छापता किंवा दुरुस्त करता येतं.")],
     T("Rush hour at the counter does not mean lost bills or lost customers.",
       "काउंटरवरची गर्दी म्हणजे बिलं किंवा ग्राहक हरवणं नाही."),
     T("Open two tabs in front of the owner and switch between them with Ctrl+Tab. Say 'this is a Sunday morning'.",
       "मालकासमोर दोन टॅब उघडा आणि Ctrl+Tab ने बदला. म्हणा — 'हा रविवार सकाळचा काउंटर.'"))

# ── Printed bill settings ────────────────────────────────────────────────────
page("bill_print", "bill_paper", "two", ["settings_bill_paper.png", "settings_print_buttons.png"],
     T("Bill paper, copies and the two print buttons",
       "बिलाचा कागद, प्रती आणि दोन प्रिंट बटणं"),
     T("Paper & Copies decides the bill size (A4, A5, A6, dot-matrix slip in inches), how many copies, and which printer. "
       "Sales Print Buttons sets what F7 and F8 do — for example F7 = A5 on the laser printer, F8 = slip on the dot-matrix. "
       "The shop decides once; the staff only presses the key.",
       "Paper & Copies मध्ये बिलाचा आकार (A4, A5, A6, इंचातली डॉट-मॅट्रिक्स स्लिप), किती प्रती आणि कोणता प्रिंटर. "
       "Sales Print Buttons मध्ये F7 आणि F8 काय करणार — उदा. F7 = लेझरवर A5, F8 = डॉट-मॅट्रिक्सवर स्लिप. "
       "दुकान एकदा ठरवतं; स्टाफ फक्त की दाबतो."),
     [T("Dot-matrix: paper height is set in half inches so the bill matches the pre-cut stationery.",
        "डॉट-मॅट्रिक्स: कागदाची उंची अर्ध्या इंचात सेट होते, म्हणजे बिल आधीच कापलेल्या कागदाला बसतं."),
      T("Four bill templates: tax invoice, compact, slip, and an A6 dot-matrix layout copied from the shop's old bill.",
        "चार बिल साचे: टॅक्स इनव्हॉइस, कॉम्पॅक्ट, स्लिप आणि दुकानाच्या जुन्या बिलावरून केलेला A6 डॉट-मॅट्रिक्स लेआउट."),
      T("Duplicate copies print with a DUPLICATE label; the first copy stays ORIGINAL.",
        "दुसरी प्रत DUPLICATE खुणेसह छापते; पहिली ORIGINAL राहते."),
      T("Printer Setup remembers the printer per paper, so the laser and the dot-matrix never get mixed up.",
        "Printer Setup प्रत्येक कागदासाठी प्रिंटर लक्षात ठेवतं, म्हणजे लेझर आणि डॉट-मॅट्रिक्सची कधी अदलाबदल होत नाही.")],
     T("Whatever printer and paper the shop already owns keeps working.",
       "दुकानाकडे आधीपासून असलेला प्रिंटर आणि कागद तसाच चालू राहतो."),
     T("Ask which printer they have before the demo and open this page set to that printer. Never promise a layout for a printer you have not seen.",
       "डेमोआधी कोणता प्रिंटर आहे ते विचारा आणि हे पान त्याच प्रिंटरवर सेट करून उघडा. न पाहिलेल्या प्रिंटरसाठी लेआउटचं वचन देऊ नका."))

page("bill_paper", "bill_fields", "two", ["settings_bill_fields.png", "settings_bill_text.png"],
     T("Bill fields and bill text lines",
       "बिलावरचे रकाने आणि मजकुराच्या ओळी"),
     T("Bill Fields ticks what prints on the bill: previous due, doctor, HSN, batch, expiry, pack, FSSAI, the shop's logo and the owner's signature picture. "
       "Bill Text Lines are the shop's own sentences at the foot of the bill — thanks, return policy, the wholesale declaration — in Marathi or English.",
       "Bill Fields मध्ये बिलावर काय छापायचं ते टिक करा: मागची बाकी, डॉक्टर, HSN, बॅच, एक्स्पायरी, पॅक, FSSAI, दुकानाचा लोगो आणि मालकाच्या सहीची प्रतिमा. "
       "Bill Text Lines म्हणजे बिलाच्या तळाशी दुकानाची स्वतःची वाक्यं — आभार, परत घेण्याचा नियम, होलसेल डिक्लरेशन — मराठीत किंवा इंग्रजीत."),
     [T("Previous Due, Bill Due and Total Due lines hide themselves when the customer has cleared everything.",
        "ग्राहकाने सगळं चुकतं केलं असेल तर Previous Due, Bill Due, Total Due ओळी आपोआप लपतात."),
      T("The signature picture can be switched off for one bill from Tabs & Tools.",
        "सहीची प्रतिमा एका बिलापुरती Tabs & Tools मधून बंद करता येते."),
      T("The wholesale declaration is a separate box, so a retail bill never carries it.",
        "होलसेल डिक्लरेशनचा वेगळा बॉक्स आहे, त्यामुळे रिटेल बिलावर ते कधी येत नाही.")],
     T("The bill looks like the shop's bill, not like software.",
       "बिल दुकानाचं बिल वाटतं, सॉफ्टवेअरचं नाही."),
     T("Take the shop's current printed bill, tick the same fields here and print one. Owners buy what looks familiar.",
       "दुकानाचं सध्याचं छापील बिल घ्या, इथे तेच रकाने टिक करा आणि एक छापा. ओळखीचं दिसतं तेच मालक घेतात."))

# ── Sales history extras ─────────────────────────────────────────────────────
page("bill_details", "print_all", "screen", "print_all.png",
     T("Print All — many bills in one go",
       "Print All — एकदम अनेक बिलं"),
     T("Filter Sales History by date, customer or due status and press Print All Bills: every bill in the list prints, "
       "or is saved as one PDF. Used for the month's udhari bills of one customer, or for a doctor's bills at month end.",
       "Sales History तारीख, ग्राहक किंवा बाकीप्रमाणे गाळा आणि Print All Bills दाबा: यादीतलं प्रत्येक बिल छापतं, "
       "किंवा एकाच PDF मध्ये सेव्ह होतं. एका ग्राहकाची महिन्याची उधारीची बिलं, किंवा महिनाअखेरीस डॉक्टरची बिलं यासाठी."),
     [T("Due Only prints just the unpaid bills — the udhari reminder for a customer.",
        "Due Only ने फक्त न भरलेली बिलं छापतात — ग्राहकासाठी उधारीची आठवण."),
      T("Paper is chosen in the dialog (A5 or A6), and a copy label (DUPLICATE) can be added.",
        "कागद डायलॉगमध्येच निवडा (A5 किंवा A6); प्रतीवर खूण (DUPLICATE) लावता येते."),
      T("Save PDF makes a single file for WhatsApp instead of a stack of paper.",
        "Save PDF ने कागदाच्या गठ्ठ्याऐवजी WhatsApp साठी एकच फाइल.")],
     T("Month-end bill copies for a doctor or a customer take a minute, not an evening.",
       "डॉक्टर किंवा ग्राहकासाठी महिनाअखेरीच्या बिलांच्या प्रती एका मिनिटात, संध्याकाळभर नाही."),
     T("Ask whether any doctor or hospital asks for copies of its patients' bills. Show the filter plus Print All.",
       "कोणी डॉक्टर किंवा हॉस्पिटल आपल्या पेशंटच्या बिलांच्या प्रती मागतं का विचारा. फिल्टर आणि Print All दाखवा."))

# ── Wholesale ────────────────────────────────────────────────────────────────
page("print_all", "wholesale", "screen", "wholesale_sale.png",
     T("Wholesale — party bills with Rate A / B / C",
       "होलसेल — पार्टीची बिलं, रेट A / B / C"),
     T("A wholesale shop (or the wholesale side of a retail shop) is a separate store with its own stock, parties and bill series. "
       "The party is a medical, with GSTIN, DL numbers and credit days. Each medicine carries three selling rates — A, B, C — "
       "set as a margin over the purchase rate; the arrow keys pick one on the line. Scheme free, discount % and HSN-wise GST are on every line.",
       "होलसेल दुकान (किंवा रिटेल दुकानाची होलसेल बाजू) म्हणजे स्वतःचा स्टॉक, पार्ट्या आणि बिल सिरीज असलेलं वेगळं स्टोअर. "
       "पार्टी म्हणजे मेडिकल — GSTIN, DL नंबर, क्रेडिट दिवस. प्रत्येक औषधाचे तीन विक्री रेट — A, B, C — "
       "खरेदी रेटवर मार्जिन म्हणून ठरतात; ओळीवर बाण कीने एक निवडा. स्कीम फ्री, डिस्काउंट % आणि HSN प्रमाणे GST प्रत्येक ओळीवर."),
     [T("Type the medical's name; GSTIN, address and place of supply fill from the party record. A new party is saved with its first bill.",
        "मेडिकलचं नाव टाइप करा; GSTIN, पत्ता, पुरवठ्याचं ठिकाण पार्टीच्या नोंदीतून भरतं. नवीन पार्टी पहिल्या बिलासोबत सेव्ह होते."),
      T("The last rate given to that party for that medicine is shown, so the same party gets the same rate.",
        "त्या पार्टीला त्या औषधाचा मागे दिलेला रेट दिसतो, म्हणजे त्याच पार्टीला तोच रेट."),
      T("Cost / Rate A-B-C are set per purchase line; margins A/B/C (for example 8 / 10 / 12 %) are store settings.",
        "Cost / Rate A-B-C प्रत्येक खरेदी ओळीवर ठरतात; मार्जिन A/B/C (उदा. ८ / १० / १२ %) स्टोअरची सेटिंग."),
      T("Wholesale history and reports (party-wise, medicine-wise) are on the same screen under Wholesale bills & tools.",
        "होलसेल हिस्ट्री आणि रिपोर्ट (पार्टीप्रमाणे, औषधाप्रमाणे) त्याच स्क्रीनवर Wholesale bills & tools खाली.")],
     T("One licence runs the retail counter and the wholesale desk, with nothing mixed up between them.",
       "एकाच लायसन्समध्ये रिटेल काउंटर आणि होलसेल टेबल, दोन्हीत काहीही मिसळत नाही."),
     T("Only for shops that supply other medicals. Ask 'how many medicals do you supply?' first; if none, skip this page.",
       "फक्त दुसऱ्या मेडिकलना माल देणाऱ्या दुकानांसाठी. आधी 'किती मेडिकलना माल देता?' विचारा; एकही नसेल तर हे पान सोडा."))

page("wholesale", "wholesale_bill", "small", "wholesale_bill.png",
     T("The wholesale tax invoice",
       "होलसेल टॅक्स इनव्हॉइस"),
     T("A4 GST tax invoice with the party's GSTIN and DL numbers, HSN-wise tax summary, scheme free, a DISC % column, "
       "the discount shown in rupees and in percent, and the shop's declaration. Prints on laser, or as plain text on a dot-matrix "
       "in the classic, memo or distributor style.",
       "A4 GST टॅक्स इनव्हॉइस — पार्टीचा GSTIN आणि DL नंबर, HSN प्रमाणे करसारांश, स्कीम फ्री, DISC % कॉलम, "
       "डिस्काउंट रुपयांत आणि टक्क्यांत, आणि दुकानाचं डिक्लरेशन. लेझरवर छापतं, किंवा डॉट-मॅट्रिक्सवर साध्या मजकुरात — "
       "क्लासिक, मेमो किंवा डिस्ट्रिब्युटर स्टाइलमध्ये."),
     [T("Three layout ticks in settings: DISC % column, percent beside the discount total, and no 'Sign of Customer' box.",
        "सेटिंगमध्ये तीन टिक: DISC % कॉलम, डिस्काउंट एकूणाशेजारी टक्के, आणि 'Sign of Customer' बॉक्स नको."),
      T("The same invoice is the GSTR-1 line: B2B with the party's GSTIN, nothing typed twice.",
        "हेच इनव्हॉइस GSTR-1 ची ओळ: पार्टीच्या GSTIN सह B2B, काहीही दोनदा टाइप नाही."),
      T("Save PDF and WhatsApp it to the party; the paper copy goes with the goods.",
        "PDF सेव्ह करून पार्टीला WhatsApp करा; कागदी प्रत मालासोबत.")],
     T("The invoice a distributor's party expects, from the same software as the counter.",
       "डिस्ट्रिब्युटरच्या पार्टीला अपेक्षित असलेलं इनव्हॉइस, काउंटरच्याच सॉफ्टवेअरमधून."),
     T("Carry a printed sample. Wholesale owners look at the invoice first and the screen second.",
       "छापलेला नमुना सोबत ठेवा. होलसेल मालक आधी इनव्हॉइस बघतो, स्क्रीन नंतर."))

# ── Purchase ─────────────────────────────────────────────────────────────────
page("purchase", "purchase_fields", "two", ["settings_purchase_fields.png", "settings_med_types.png"],
     T("Purchase form the shop's way — fields, types, units",
       "दुकानाला हवा तसा खरेदी फॉर्म — रकाने, प्रकार, युनिट"),
     T("Purchase Form Fields: untick any box the shop never fills (scheme, content, HSN, discount) and it leaves the Purchase screen for every PC of the shop. "
       "A hidden box counts as empty; fields marked (master) still fill from the master list. Medicine Types, Units and Schedules are the shop's own lists.",
       "Purchase Form Fields: दुकान कधीच न भरणारा बॉक्स (स्कीम, कंटेंट, HSN, डिस्काउंट) अनटिक करा — तो दुकानाच्या प्रत्येक PC वरच्या Purchase स्क्रीनवरून जातो. "
       "लपवलेला बॉक्स रिकामा धरला जातो; (master) खूण असलेले रकाने मास्टर यादीतून तरीही भरतात. Medicine Types, Units आणि Schedules दुकानाच्या स्वतःच्या याद्या."),
     [T("A free-only line (quantity 0, free 10) is allowed; the rate comes from the batch.",
        "फक्त फ्रीची ओळ (नग ०, फ्री १०) चालते; रेट बॅचमधून येतो."),
      T("Purchase date is checked against the financial year — a bill typed with last year's date is caught.",
        "खरेदीची तारीख आर्थिक वर्षाशी तपासली जाते — गेल्या वर्षाची तारीख टाइप झाली तर पकडली जाते."),
      T("'Bought cheaper before' pops up when a rate is higher than an earlier purchase of the same medicine.",
        "त्याच औषधाच्या आधीच्या खरेदीपेक्षा रेट जास्त असेल तर 'Bought cheaper before' पॉपअप येतो."),
      T("Column Visibility (Layout & Lists) does the same for every table in the app.",
        "Column Visibility (Layout & Lists) हेच काम अ‍ॅपमधल्या प्रत्येक टेबलासाठी करतं.")],
     T("Fewer boxes, fewer mistakes, faster purchase entry by any staff member.",
       "कमी बॉक्स, कमी चुका, कोणत्याही स्टाफकडून खरेदी लवकर भरते."),
     T("Ask which columns of their distributor bill they actually copy. Hide the rest in front of them.",
       "डिस्ट्रिब्युटरच्या बिलातले कोणते कॉलम खरंच भरता ते विचारा. बाकीचे त्यांच्यासमोरच लपवा."))

# ── Inventory extras ─────────────────────────────────────────────────────────
page("inventory_expiry", "merge", "screen", "merge.png",
     T("Merge medicines — one name, one stock",
       "औषधं एकत्र करा — एक नाव, एक स्टॉक"),
     T("Old data and typing produce the same medicine under two spellings — DOLO 650 and DOLO-650 — each with its own stock. "
       "Merge medicines (Inventory) lists such pairs, lets the shop pick the name to keep, and moves batches, stock and history under it. "
       "Nothing is deleted; bills still open.",
       "जुना डेटा आणि टायपिंगमुळे एकच औषध दोन स्पेलिंगमध्ये येतं — DOLO 650 आणि DOLO-650 — प्रत्येकाचा वेगळा स्टॉक. "
       "Merge medicines (Inventory) अशा जोड्या दाखवतं, ठेवायचं नाव निवडू देतं आणि बॅच, स्टॉक, हिस्ट्री त्याखाली आणतं. "
       "काहीही डिलीट होत नाही; बिलं उघडतात."),
     [T("Search by medicine name or batch; the same batch number under two names is the usual sign.",
        "औषधाचं नाव किंवा बॅचने शोधा; एकच बॅच नंबर दोन नावांखाली ही नेहमीची खूण."),
      T("Type a medicine's shelf count in the box to correct stock while merging.",
        "मर्ज करताना शेल्फवरची मोजणी बॉक्समध्ये टाइप करून स्टॉक दुरुस्त करा."),
      T("Hidden duplicate rows holding old stock never jump back into the count after a purchase.",
        "जुना स्टॉक धरून बसलेल्या लपलेल्या दुप्पट ओळी खरेदीनंतर मोजणीत पुन्हा उडी मारत नाहीत.")],
     T("Stock on screen equals stock on the shelf — the first thing an owner stops trusting in other software.",
       "स्क्रीनवरचा स्टॉक = शेल्फवरचा स्टॉक — दुसऱ्या सॉफ्टवेअरमध्ये मालकाचा सगळ्यात आधी विश्वास इथेच उडतो."),
     T("Ask: 'Does your software show one medicine twice?' Everyone says yes. Show the merge.",
       "विचारा: 'तुमच्या सॉफ्टवेअरमध्ये एकच औषध दोनदा दिसतं का?' सगळे हो म्हणतात. मर्ज दाखवा."))

page("merge", "opening_stock", "screen", "opening_stock.png",
     T("Opening stock — the shelf as it is on day one",
       "ओपनिंग स्टॉक — पहिल्या दिवशीचं शेल्फ"),
     T("For the stock a shop already has when it starts: type the name, and the row fills from the shop's list or the 3.9-lakh master "
       "(pack, MRP, GST, schedule); add batch, expiry and quantity; Add to list; repeat; Add to Inventory. No supplier, no purchase bill, "
       "no payment is invented. The same rows can be pasted as CSV, or typed on the phone with the Satpuda Loader app and sent by QR.",
       "दुकान सुरू होताना आधीच असलेल्या स्टॉकसाठी: नाव टाइप करा, ओळ दुकानाच्या यादीतून किंवा ३.९ लाखांच्या मास्टरमधून भरते "
       "(पॅक, MRP, GST, शेड्यूल); बॅच, एक्स्पायरी, नग टाका; Add to list; पुन्हा; Add to Inventory. सप्लायर, खरेदी बिल, "
       "पेमेंट काहीही खोटं बनत नाही. त्याच ओळी CSV म्हणून पेस्ट करता येतात, किंवा फोनवर Satpuda Loader अ‍ॅपमध्ये टाइप करून QR ने पाठवता येतात."),
     [T("Settings → Import → Opening Stock. Same name + same batch again = updated, not doubled.",
        "Settings → Import → Opening Stock. तेच नाव + तोच बॅच पुन्हा = अपडेट, दुप्पट नाही."),
      T("Tablets are entered as strips plus loose pieces, the way the shelf is counted.",
        "गोळ्या स्ट्रिप अधिक सुट्या अशा भरतात, शेल्फ मोजतात तसंच."),
      T("Batches entered as opening stock can be billed on any date — no 'bought after sold' error.",
        "ओपनिंग स्टॉक म्हणून भरलेले बॅच कोणत्याही तारखेला बिल करता येतात — 'विकल्यानंतर घेतलं' अशी चूक नाही.")],
     T("A shop with no old software is live in an afternoon: two people, one phone, one PC.",
       "जुनं सॉफ्टवेअर नसलेलं दुकान एका दुपारीत सुरू: दोन माणसं, एक फोन, एक PC."),
     T("For a shop coming from a register, say: 'Your boy types the shelf on the phone while you keep billing on the PC.'",
       "वहीवरून येणाऱ्या दुकानाला सांगा: 'तुमचा मुलगा फोनवर शेल्फ टाइप करतो, तुम्ही PC वर बिलिंग चालू ठेवता.'"))

page("opening_stock", "shelf", "screen", "shelf.png",
     T("Shelf Management — rack, section, box",
       "शेल्फ व्यवस्थापन — रॅक, सेक्शन, बॉक्स"),
     T("Name the racks, the sections under them and the boxes, then assign medicines to a place. With 'Show location on medicine lists' on, "
       "the sales search and inventory show the location next to the name, so a new helper finds the strip without asking.",
       "रॅक, त्याखालचे सेक्शन आणि बॉक्स यांना नावं द्या, मग औषधांना जागा द्या. 'Show location on medicine lists' सुरू केलं की "
       "सेल्सचा शोध आणि इन्व्हेंटरी नावाशेजारी जागा दाखवतात — नवीन मदतनीस न विचारता स्ट्रिप शोधतो."),
     [T("+ Rack, + Section, + Box build the structure once; it is the shop's own naming (A1, Fridge, Counter drawer).",
        "+ Rack, + Section, + Box ने रचना एकदाच; नावं दुकानाचीच (A1, फ्रिज, काउंटर ड्रॉवर)."),
      T("Select a place, tick medicines, Assign. One medicine can sit in one place.",
        "जागा निवडा, औषधं टिक करा, Assign. एक औषध एका जागी."),
      T("The phone app shows the same location.",
        "फोन अ‍ॅपवर तीच जागा दिसते.")],
     T("The owner can leave the counter to a new person for an hour.",
       "मालक काउंटर एका तासासाठी नवीन माणसाकडे सोडू शकतो."),
     T("Use with owners who complain about staff turnover. Keep it short — it is a convenience, not the reason to buy.",
       "स्टाफ टिकत नाही अशी तक्रार करणाऱ्या मालकांकडे वापरा. थोडक्यात — ही सोय आहे, विकत घेण्याचं कारण नाही."))

page("shelf", "general_products", "screen", "general_products.png",
     T("General Products — non-medicine items",
       "General Products — औषध नसलेल्या वस्तू"),
     T("Soap, baby food, masks, cosmetics and surgical items sold from the same counter. General Products keeps them with a name, rate and MRP, "
       "without batch or expiry rules, and they go on the same bill as medicines with their own GST.",
       "साबण, बेबी फूड, मास्क, कॉस्मेटिक, सर्जिकल — त्याच काउंटरवरून विकल्या जाणाऱ्या वस्तू. General Products मध्ये त्या नाव, रेट, MRP सह राहतात, "
       "बॅच-एक्स्पायरीच्या नियमांशिवाय, आणि औषधांसोबत एकाच बिलावर स्वतःच्या GST सह येतात."),
     [T("Add or edit on the same page; Search filters the list.",
        "त्याच पानावर जोडा किंवा बदला; Search ने यादी गाळा."),
      T("On a sale, a general product is picked like a medicine; no batch popup, no schedule check.",
        "बिलावर जनरल वस्तू औषधासारखीच निवडा; बॅच पॉपअप नाही, शेड्यूल तपासणी नाही."),
      T("GST reports carry these lines under their own HSN.",
        "GST रिपोर्टमध्ये या ओळी स्वतःच्या HSN खाली.")],
     T("The whole shop is billed from one screen, not medicines here and a diary for the rest.",
       "संपूर्ण दुकानाचं बिल एका स्क्रीनवरून — औषधं इथे आणि बाकीसाठी वही असं नाही."),
     T("Point at the cosmetics shelf and ask how those are billed today.",
       "कॉस्मेटिकच्या शेल्फकडे बोट दाखवून विचारा — आज त्याचं बिल कसं होतं?"))

page("general_products", "reorder", "screen", "reorder.png",
     T("Reorder — the order to the distributor",
       "रीऑर्डर — डिस्ट्रिब्युटरला ऑर्डर"),
     T("Low-stock medicines, grouped by the supplier they were last bought from, become order drafts. Load by Supplier shows everything that "
       "supplier usually brings; quantities default from the reorder setting and can be changed. Mark ordered, and the pending list waits for the bill.",
       "कमी झालेली औषधं, शेवटी ज्या सप्लायरकडून घेतली त्याप्रमाणे गटात, ऑर्डरचे मसुदे होतात. Load by Supplier ने तो सप्लायर नेहमी काय आणतो ते सगळं दिसतं; "
       "नग रीऑर्डर सेटिंगमधून येतात आणि बदलता येतात. Mark ordered करा — पेंडिंग यादी बिलाची वाट पाहते."),
     [T("New Order → Create supplier-grouped drafts: one tab per supplier from today's low stock.",
        "New Order → Create supplier-grouped drafts: आजच्या कमी स्टॉकमधून प्रत्येक सप्लायरचा एक टॅब."),
      T("From Inventory, a row's Reorder button pre-fills the order with that medicine.",
        "Inventory मधून ओळीवरचं Reorder बटण त्या औषधाने ऑर्डर आधीच भरतं."),
      T("The order prints or goes as PDF on WhatsApp to the distributor's salesman.",
        "ऑर्डर छापते किंवा PDF म्हणून डिस्ट्रिब्युटरच्या सेल्समनला WhatsApp वर जाते.")],
     T("No more walking the shelves with a notebook before the salesman arrives.",
       "सेल्समन येण्याआधी वही घेऊन शेल्फ फिरणं बंद."),
     T("Ask what time the distributor's man comes and how the order is made today. Then show New Order.",
       "डिस्ट्रिब्युटरचा माणूस कधी येतो आणि ऑर्डर आज कशी बनते ते विचारा. मग New Order दाखवा."))

# ── Settings extras ──────────────────────────────────────────────────────────
page("settings_look", "shortcuts", "screen", "shortcuts.png",
     T("Keyboard shortcuts — the whole app without a mouse",
       "कीबोर्ड शॉर्टकट — माऊसशिवाय संपूर्ण अ‍ॅप"),
     T("The Shortcuts tab lists every key, screen by screen: F-keys for the pages, F5 save, F7 / F8 save and print, Alt+R sales return, "
       "Alt+X return expired, Ctrl+T new tab. Print this page for the counter wall.",
       "Shortcuts टॅबमध्ये प्रत्येक स्क्रीनची प्रत्येक की: पानांसाठी F-की, F5 सेव्ह, F7 / F8 सेव्ह आणि प्रिंट, Alt+R सेल्स रिटर्न, "
       "Alt+X एक्स्पायर्ड परत, Ctrl+T नवीन टॅब. हे पान काउंटरच्या भिंतीसाठी छापा."),
     [T("Five keys make a bill: customer, medicine, quantity, Enter, F5.",
        "पाच कीमध्ये बिल: ग्राहक, औषध, नग, Enter, F5."),
      T("The navigation bar shows each page's key next to its name until the staff knows them.",
        "स्टाफला की लक्षात येईपर्यंत नेव्हिगेशन बारमध्ये प्रत्येक पानाची की नावाशेजारी दिसते."),
      T("Escape closes any popup; nothing is ever stuck.",
        "Escape ने कोणताही पॉपअप बंद; काहीही अडकत नाही.")],
     T("Billing speed is what keeps the queue short on a Sunday.",
       "रविवारी रांग छोटी ठेवते ती बिलिंगची गती."),
     T("Make one bill in front of the owner without touching the mouse. Count the keys aloud.",
       "मालकासमोर माऊसला हात न लावता एक बिल बनवा. की मोठ्याने मोजा."))

page("shortcuts", "batch_upi", "two", ["settings_batch_picker.png", "settings_upi.png"],
     T("Sales & Billing settings — batch picker and UPI QR",
       "सेल्स व बिलिंग सेटिंग — बॅच पिकर आणि UPI QR"),
     T("Batch Picker decides how batches are offered on a sale: oldest expiry first, hide batches expiring this month, show stock and MRP in the list. "
       "UPI Payment QR puts the shop's own UPI code on every bill, so a customer pays the bill or old udhari by scanning.",
       "Batch Picker ठरवतं की बिलावर बॅच कसे दिसावेत: आधी जुनी एक्स्पायरी, या महिन्यात संपणारे बॅच लपवा, यादीत स्टॉक आणि MRP दाखवा. "
       "UPI Payment QR ने दुकानाचा स्वतःचा UPI कोड प्रत्येक बिलावर येतो — ग्राहक स्कॅन करून बिल किंवा जुनी उधारी भरतो."),
     [T("Hide-this-month is off by default; the shop turns it on when it wants no near-expiry strip over the counter.",
        "'या महिन्याचे लपवा' मूळ बंद; जवळची एक्स्पायरी काउंटरवरून जाऊ नये असं वाटलं की दुकान सुरू करतं."),
      T("Billing Layout & FY sets the bill number series and the financial year start.",
        "Billing Layout & FY मध्ये बिल नंबर सिरीज आणि आर्थिक वर्षाची सुरुवात."),
      T("Sales Return and Autosave sections set the return window and how often a half bill is saved.",
        "Sales Return आणि Autosave मध्ये रिटर्नची मुदत आणि अर्धवट बिल किती वेळाने सेव्ह व्हावं.")],
     T("The shop's own habits become rules the software keeps for every staff member.",
       "दुकानाच्या सवयी सॉफ्टवेअर प्रत्येक स्टाफसाठी पाळतं असे नियम होतात."),
     T("Tick 'hide expiring this month' in front of the owner and show the medicine vanish from the sales search.",
       "मालकासमोर 'या महिन्याचे लपवा' टिक करा आणि औषध सेल्स शोधातून गायब होताना दाखवा."))

page("settings_data", "stores_lan", "two", ["settings_stores.png", "settings_lan.png"],
     T("More than one shop, more than one counter",
       "एकापेक्षा जास्त दुकानं, एकापेक्षा जास्त काउंटर"),
     T("Stores: one PC can hold several shops (two branches, or retail and wholesale), each with its own data, settings and bill series; switching restarts into the other store. "
       "This PC on the LAN: PCs of the same shop joined by a cable or switch work on one data set at the same moment, without internet — one Main PC, the others Counter PCs.",
       "Stores: एका PC वर अनेक दुकानं (दोन शाखा, किंवा रिटेल आणि होलसेल), प्रत्येकाचा डेटा, सेटिंग आणि बिल सिरीज वेगळी; स्विच केलं की दुसऱ्या स्टोअरमध्ये रीस्टार्ट. "
       "This PC on the LAN: केबल किंवा स्विचने जोडलेले एकाच दुकानाचे PC एकाच क्षणी एकाच डेटावर काम करतात, इंटरनेटशिवाय — एक Main PC, बाकी Counter PC."),
     [T("A sale on the counter PC shows on the main PC at once; bills share one series, no clashes.",
        "काउंटर PC वरचं बिल मुख्य PC वर लगेच; बिलांची एकच सिरीज, गोंधळ नाही."),
      T("Connect this PC to a store on the server: a new or replaced PC pulls the shop back with its SC- key.",
        "Connect this PC to a store on the server: नवीन किंवा बदललेला PC SC- कीने दुकान परत आणतो."),
      T("Startup alerts (low stock, expiry, dues) can be turned on or off per store from the same page.",
        "स्टार्टअप अलर्ट (कमी स्टॉक, एक्स्पायरी, बाकी) त्याच पानावरून प्रत्येक स्टोअरसाठी सुरू-बंद.")],
     T("The software grows with the shop: a second counter or a second branch is a setting, not a new purchase.",
       "दुकानासोबत सॉफ्टवेअर वाढतं: दुसरा काउंटर किंवा दुसरी शाखा म्हणजे सेटिंग, नवीन खरेदी नाही."),
     T("Ask about a second counter or a second shop only after the first sale is agreed. Quote the second-PC price from the office sheet.",
       "दुसरा काउंटर किंवा दुसरं दुकान याबद्दल पहिली विक्री ठरल्यावरच विचारा. दुसऱ्या PC ची किंमत ऑफिसच्या दरपत्रकातून."))

# ── Apply ────────────────────────────────────────────────────────────────────
pages = d["pages"]
ids = {p["id"]: i for i, p in enumerate(pages)}
for after, p in NEW:
    if p["id"] in ids:
        pages[ids[p["id"]]] = p
    else:
        pos = ids[after] + 1
        pages.insert(pos, p)
    ids = {q["id"]: i for i, q in enumerate(pages)}

# intro table rows for the features that now have pages
intro = pages[ids["intro"]]
rows = {r[0]["en"]: r for r in intro["table"]}
add_rows = [
    [T("Regular customers", "रेग्युलर ग्राहक"),
     T("Each customer's standing list of monthly medicines pops up on the bill; the phone shows the same list.",
       "प्रत्येक ग्राहकाची दर महिन्याच्या औषधांची यादी बिलावर समोर येते; फोनवर तीच यादी.")],
    [T("Wholesale", "होलसेल"),
     T("A separate wholesale store: parties with GSTIN and DL, Rate A / B / C, A4 tax invoice, dot-matrix text invoice.",
       "वेगळं होलसेल स्टोअर: GSTIN आणि DL असलेल्या पार्ट्या, रेट A / B / C, A4 टॅक्स इनव्हॉइस, डॉट-मॅट्रिक्स मजकूर इनव्हॉइस.")],
    [T("Shelf, reorder, merge", "शेल्फ, रीऑर्डर, मर्ज"),
     T("Rack / section / box per medicine, supplier-wise order drafts, duplicate names merged into one stock.",
       "प्रत्येक औषधाचा रॅक / सेक्शन / बॉक्स, सप्लायरप्रमाणे ऑर्डरचे मसुदे, दुप्पट नावं एका स्टॉकमध्ये.")],
    [T("Two counters, two shops", "दोन काउंटर, दोन दुकानं"),
     T("Counter PCs on the shop LAN without internet; several stores on one PC; general products on the same bill.",
       "इंटरनेटशिवाय दुकानाच्या LAN वर काउंटर PC; एका PC वर अनेक स्टोअर; जनरल वस्तू त्याच बिलावर.")],
]
for r in add_rows:
    if r[0]["en"] not in rows:
        intro["table"].append(r)

d["meta"]["cover_tag"] = T("Satpuda Core Private Limited · Sales edition 2 · 27 December 2026",
                           "सतपुडा कोअर प्रायव्हेट लिमिटेड · विक्री प्रत २ · २७ डिसेंबर २०२६")

with open(PATH, "w", encoding="utf-8", newline="\n") as fh:
    json.dump(d, fh, ensure_ascii=False, indent=1)
    fh.write("\n")
print("pages now:", len(pages))
print([p["id"] for p in pages])
