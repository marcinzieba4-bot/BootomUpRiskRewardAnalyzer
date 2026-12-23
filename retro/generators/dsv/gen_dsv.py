#!/usr/bin/env python3
"""
Generate retro/facts/DSV.json (DSV A/S, Copenhagen, Danish kroner) for 2008-2009 from the company's reports.

    python3 -I retro/generators/dsv/fetch_dsv.py DIR              # the 17 scanned reports, OCR'd page by page
    python3 -I retro/generators/dsv/gen_dsv.py DIR [--check]      # -> retro/facts/DSV.json, DIR/checklist_dsv.json, DIR/by_eye_dsv.json

The reports are scans. Every table figure below was read on the page image, column by column; each column must add up line by line (revenue less
direct costs is gross profit, down to profit before special items), and where the OCR reads the same figure on the same page it goes to the
checklist for retro/tools/verbatim.py. A figure the OCR cannot read (the shaded columns) goes to by_eye_dsv.json with its page. Every rate is computed
here. Quotations are asserted on their page. The next range appends documents, columns, prints, guides and vintages.
"""
import json
import math
import os
import re
import runpy
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(HERE)))
OUT = os.path.join(ROOT, "retro", "facts", "DSV.json")
URLS = runpy.run_path(os.path.join(HERE, "fetch_dsv.py"))["URLS"]
D = sys.argv[1]
CHECK = "--check" in sys.argv
CHECKLIST, BY_EYE, _TXT = {}, [], {}


def page(doc, p):
    k = f"{doc}_p{p:03d}"
    if k not in _TXT:
        with open(os.path.join(D, k + ".txt"), encoding="utf-8", errors="replace") as fh:
            _TXT[k] = re.sub(r"\s+", " ", fh.read())
    return _TXT[k]


def listed(doc, p, s):
    lst = CHECKLIST.setdefault(os.path.join(D, f"{doc}_p{p:03d}.txt"), [])
    if s not in lst:
        lst.append(s)


def quote(doc, p, s):
    """Assert s (whitespace collapsed, the OCR's spelling) on page p of doc."""
    s = re.sub(r"\s+", " ", s)
    assert s in page(doc, p), (doc, p, s)
    listed(doc, p, s)
    return s


def fig(doc, p, v, form=None):
    """A figure read on the page image: its printed form to the checklist where the OCR has it, else to the by-eye list."""
    n = f"{abs(v):,}" if isinstance(v, int) else f"{abs(v)}"
    forms = [form] if form else ([n.replace(",", "."), n] if isinstance(v, int) else [n.replace(".", ","), n])
    for f in forms:
        if re.search(r"(?<![\d.,])" + re.escape(f) + r"(?![\d])", page(doc, p)):
            listed(doc, p, f)
            return v
    BY_EYE.append([doc, p, forms[0]])
    return v


def col(doc, p, sales, direct, gross, ext, staff, ebitda, *da_ebita):
    """One column of an income table in DKK millions; its lines must add up."""
    *da, ebita = da_ebita
    assert sales - direct == gross and gross - ext - staff == ebitda and ebitda - sum(da) == ebita, (doc, p, sales)
    for v in (sales, direct, gross, ext, staff, ebitda, *da, ebita):
        fig(doc, p, v)
    return {"sales": sales, "gross": gross, "ebita": ebita}


# ── the documents: id -> (file, title, day it was public, evidence for the day, what it supports) ──
DOCS = {
    "DV1": ("AR_2001-12-31", "DSV annual report 2000/01 (17 months to 31 December 2001)", "2002-06-13", "the register's date (at the latest)", "1996/97-1999/00 group figures (rule T)"),
    "DV2": ("AR_2002-12-31", "DSV annual report 2002", "2003-05-26", "the register's date (at the latest)", "2001 (twelve months) and 2002 group figures (rule T)"),
    "DV3": ("AR_2003-12-31", "DSV annual report 2003", "2004-04-28", "the register's date (at the latest)", "2002 and 2003 group and division figures (rule T)"),
    "DV4": ("AR_2004-12-31", "DSV annual report 2004", "2005-05-11", "the register's date (at the latest)", "2003 and 2004 group and division figures (rule T)"),
    "DV5": ("AR_2005-12-31", "DSV annual report 2005", "2006-05-08", "the register's date (at the latest)", "2004 and 2005 figures under IFRS; 2004's special items"),
    "DV6": ("AR_2006-12-31", "DSV annual report 2006", "2007-03-23", "signed 23 March 2007; announcement no. 232 of that day (Q1 2007 report)", "FY2005 and FY2006 earnings per share, revenue, shares, divisions, dividend"),
    "DV7": ("IR_2007-03-31", "DSV first-quarter report 2007 (announcement of 30 April 2007)", "2007-04-30", "its call is held on 30 April 2007", "Q1 2007 revenue"),
    "DV8": ("IR_2007-06-30", "DSV half-year report 2007 (announcement no. 252)", "2007-08-03", "printed on the report", "half-year 2007 results"),
    "DV9": ("IR_2007-09-30", "DSV third-quarter report 2007 (announcement no. 266)", "2007-10-31", "printed on the report", "nine-month 2007 results, raised 2007 outlook"),
    "DV10": ("AR_2007-12-31", "DSV annual report 2007 (announcement no. 286)", "2008-03-04", "announcement no. 286 of 4 March 2008 (Q1 2008 report)", "FY2007 results, budget 2008 by quarter, the 2007 share split, dividend"),
    "DV11": ("IR_2008-03-31", "DSV first-quarter report 2008 (announcement no. 295)", "2008-04-29", "printed on the report", "first-quarter 2008 results, outlook maintained"),
    "DV12": ("IR_2008-06-30", "DSV half-year report 2008 (announcement no. 308)", "2008-08-01", "printed on the report", "half-year 2008 results, outlook maintained, agreement to buy ABX"),
    "DV13": ("IR_2008-09-30", "DSV nine-month report 2008 (announcement no. 314)", "2008-10-31", "printed on the report", "nine-month 2008 results, 2008 revenue outlook with ABX"),
    "DV14": ("AR_2008-12-31", "DSV annual report 2008 (announcement no. 319)", "2009-03-24", "announcement no. 319 of 24 March 2009 (Q1 2009 report)", "FY2008 results, budget 2009, no dividend"),
    "DV15": ("IR_2009-03-31", "DSV first-quarter report 2009 (announcement no. 324)", "2009-04-29", "printed on the report", "first-quarter 2009 results, 2009 outlook"),
    "DV16": ("IR_2009-06-30", "DSV half-year report 2009 (announcement no. 335)", "2009-07-31", "printed on the report", "half-year 2009 results, lowered 2009 outlook, share issue"),
    "DV17": ("IR_2009-09-30", "DSV nine-month report 2009 (announcement no. 339)", "2009-10-30", "printed on the report", "nine-month 2009 results, 2009 outlook"),
}
ID = {f: i for i, (f, *_) in DOCS.items()}
SOURCES = {i: {"published": pub, "title": t, "url": URLS[f], "supports": s, "dated_by": ev, "file": f + ".txt"} for i, (f, t, pub, ev, s) in DOCS.items()}
quote("AR_2006-12-31", 26, "Brøndby, den 23. marts 2007")
quote("IR_2007-03-31", 17, "23. marts 2007 (meddelelse nr. 232)")
quote("IR_2007-03-31", 17, "investor telekonference den 30. april")
quote("IR_2008-03-31", 16, "4. marts 2008 (meddelelse nr. 286)")
quote("IR_2009-03-31", 15, "24. marts 2009 (meddelelse nr. 319)")

# ── group and divisions, year to date against the year-ago column of the same table (DKK millions) ──
AR06, AR07, AR08 = "AR_2006-12-31", "AR_2007-12-31", "AR_2008-12-31"
I = {k: "IR_" + v for k, v in {"H107": "2007-06-30", "9M07": "2007-09-30", "Q108": "2008-03-31", "H108": "2008-06-30", "9M08": "2008-09-30", "Q109": "2009-03-31",
                               "H109": "2009-06-30", "9M09": "2009-09-30"}.items()}
T = {
    "H107": {"group": (col(I["H107"], 5, 17074, 13229, 3845, 948, 1855, 1042, 168, 27, 847), col(I["H107"], 5, 15037, 11794, 3243, 815, 1550, 878, 138, 17, 723)),
             "road": (col(I["H107"], 8, 11427, 9002, 2425, 603, 1267, 555, 120, 4, 431), col(I["H107"], 8, 11291, 8876, 2415, 630, 1196, 589, 124, 12, 453)),
             "airsea": (col(I["H107"], 11, 4117, 3233, 884, 192, 366, 326, 11, 4, 311), col(I["H107"], 11, 3615, 2879, 736, 162, 308, 266, 9, 3, 254))},
    "9M07": {"group": (col(I["9M07"], 6, 25824, 20065, 5759, 1405, 2761, 1593, 257, 44, 1292), col(I["9M07"], 6, 23262, 18258, 5004, 1267, 2432, 1305, 206, 28, 1071)),
             "road": (col(I["9M07"], 9, 17042, 13431, 3611, 882, 1879, 850, 184, 8, 658), col(I["9M07"], 9, 17449, 13723, 3726, 975, 1894, 857, 192, 23, 642)),
             "airsea": (col(I["9M07"], 12, 6543, 5181, 1362, 293, 553, 516, 17, 7, 492), col(I["9M07"], 12, 5650, 4505, 1145, 260, 473, 412, 13, 5, 394))},
    "FY07": {"group": (col(AR07, 32, 34899, 27195, 7704, 1862, 3716, 2126, 244, 1882), col(AR07, 32, 31972, 25068, 6904, 1737, 3333, 1834, 330, 1504)),
             "road": (col(AR07, 15, 22793, 17985, 4808, 1155, 2531, 1122, 110, 14, 998), col(AR07, 15, 24294, 19127, 5167, 1390, 2593, 1184, 264, 35, 885)),
             "airsea": (col(AR07, 19, 9060, 7203, 1857, 389, 744, 724, 24, 9, 691), col(AR07, 19, 7798, 6194, 1604, 355, 649, 600, 19, 7, 574))},
    "Q108": {"group": (col(I["Q108"], 17, 8519, 6727, 1792, 413, 907, 472, 87, 385), col(I["Q108"], 17, 8493, 6608, 1885, 490, 928, 467, 97, 370)),
             "road": (col(I["Q108"], 8, 4967, 3980, 987, 223, 528, 236, 36, 3, 197), col(I["Q108"], 8, 5741, 4526, 1215, 314, 640, 261, 61, 2, 198)),
             "airsea": (col(I["Q108"], 11, 2546, 2031, 515, 121, 225, 169, 6, 2, 161), col(I["Q108"], 11, 1976, 1564, 412, 98, 181, 133, 5, 2, 126))},
    "H108": {"group": (col(I["H108"], 18, 17472, 13798, 3674, 734, 1845, 1095, 187, 908), col(I["H108"], 18, 17074, 13229, 3845, 948, 1855, 1042, 195, 847)),
             "road": (col(I["H108"], 9, 10296, 8277, 2019, 382, 1075, 562, 80, 6, 476), col(I["H108"], 9, 11427, 9002, 2425, 603, 1267, 555, 120, 4, 431)),
             "airsea": (col(I["H108"], 12, 5140, 4077, 1063, 231, 457, 375, 11, 5, 359), col(I["H108"], 12, 4117, 3233, 884, 192, 366, 326, 11, 4, 311))},
    "9M08": {"group": (col(I["9M08"], 16, 26117, 20480, 5637, 1236, 2718, 1683, 249, 1434), col(I["9M08"], 16, 25824, 20065, 5759, 1405, 2761, 1593, 301, 1292)),
             "road": (col(I["9M08"], 7, 15258, 12127, 3131, 735, 1571, 825, 86, 9, 730), col(I["9M08"], 7, 17042, 13431, 3611, 882, 1879, 850, 184, 8, 658)),
             "airsea": (col(I["9M08"], 10, 7743, 6123, 1620, 341, 672, 607, 17, 7, 583), col(I["9M08"], 10, 6543, 5181, 1362, 293, 553, 516, 17, 7, 492))},
    "FY08": {"group": (col(AR08, 36, 37435, 29260, 8175, 1843, 3994, 2338, 402, 1936), col(AR08, 36, 34899, 27195, 7704, 1862, 3716, 2126, 244, 1882)),
             "road": (col(AR08, 15, 19806, 15813, 3993, 933, 2049, 1011, 123, 14, 874), col(AR08, 15, 22793, 17985, 4808, 1155, 2531, 1122, 110, 14, 998)),
             "airsea": (col(AR08, 19, 13584, 10586, 2998, 692, 1326, 980, 65, 9, 906), col(AR08, 19, 9060, 7203, 1857, 389, 744, 724, 24, 9, 691))},
    "Q109": {"group": (col(I["Q109"], 16, 9451, 7139, 2312, 559, 1269, 484, 126, 358), col(I["Q109"], 16, 8519, 6727, 1792, 413, 907, 472, 87, 385)),
             "road": (col(I["Q109"], 6, 4714, 3697, 1017, 278, 564, 175, 29, 7, 139), col(I["Q109"], 6, 4967, 3980, 987, 223, 528, 236, 36, 3, 197)),
             "airsea": (col(I["Q109"], 9, 3675, 2754, 921, 212, 483, 226, 25, 9, 192), col(I["Q109"], 9, 2546, 2031, 515, 121, 225, 169, 6, 2, 161))},
    "H109": {"group": (col(I["H109"], 17, 18267, 13693, 4574, 1057, 2450, 1067, 263, 804), col(I["H109"], 17, 17472, 13798, 3674, 734, 1845, 1095, 187, 908)),
             "road": (col(I["H109"], 7, 9319, 7303, 2016, 547, 1096, 373, 49, 20, 304), col(I["H109"], 7, 10296, 8277, 2019, 382, 1075, 562, 80, 6, 476)),
             "airsea": (col(I["H109"], 10, 6896, 5090, 1806, 382, 924, 500, 59, 19, 422), col(I["H109"], 10, 5140, 4077, 1063, 231, 457, 375, 11, 5, 359))},
    "9M09": {"group": (col(I["9M09"], 16, 26941, 20206, 6735, 1520, 3554, 1661, 392, 1269), col(I["9M09"], 16, 26117, 20480, 5637, 1236, 2718, 1683, 249, 1434)),
             "road": (col(I["9M09"], 7, 13718, 10767, 2951, 796, 1562, 593, 100, 20, 473), col(I["9M09"], 7, 15258, 12127, 3131, 735, 1571, 825, 86, 9, 730)),
             "airsea": (col(I["9M09"], 10, 10475, 7809, 2666, 544, 1354, 768, 64, 24, 680), col(I["9M09"], 10, 7743, 6123, 1620, 341, 672, 607, 17, 7, 583))},
}
# the first page of each announcement repeats its group figures in words
for k, p, s, g, e in (("H107", 1, "17.074", "3.845", "847"), ("9M07", 1, "25.824", "5.759", "1.292"), ("Q108", 1, "8.519", "1.792", "385"), ("H108", 2, "17.472", "3.674", "908"),
                      ("9M08", 1, "26.117", "5.637", "1.434"), ("Q109", 1, "9.451", "2.312", "358"), ("H109", 1, "18.267", "4.574", "804"), ("9M09", 1, "26.941", "6.735", "1.269")):
    quote(I[k], p, f"Nettoomsætningen udgør {s} millioner kroner")
    quote(I[k], p, f"Bruttofortjenesten udgør {g} millioner kroner")
    quote(I[k], p, f"udgør {e} millioner kroner")
    c = T[k]["group"][0]
    assert [f"{c[x]:,}".replace(",", ".") for x in ("sales", "gross", "ebita")] == [s, g, e], k

pct = lambda a, b: round((a / b - 1) * 100, 1)
SHARES = {"H107": (I["H107"], 6, 201.078), "9M07": (I["9M07"], 7, 199.860), "FY07": (AR07, 5, 197.876), "Q108": (I["Q108"], 2, 190.653), "H108": (I["H108"], 3, 190.141),
          "9M08": (I["9M08"], 2, 189.507), "FY08": (AR08, 4, 184.955), "Q109": (I["Q109"], 2, 183.823), "H109": (I["H109"], 2, 201.936), "9M09": (I["9M09"], 2, 200.078)}
PM = "13.00"
META = [  # key, label, span, period, release, release time, next print
    ("H107", "Q2 2007", 2007, 2, "first half of 2007", "H1 2007", "Aug 3, half-year report", "an investor call that day, so public by that day's Copenhagen close", "Q3 2007 print (nine-month report, 31 October)"),
    ("9M07", "Q3 2007", 2007, 3, "first nine months of 2007", "9M 2007", "Oct 31, nine-month report", "an investor call that day at 11.00, so public by that day's Copenhagen close", "Q4 2007 print (annual report, March)"),
    ("FY07", "Q4 2007", 2007, 4, "full year 2007", "FY 2007", "Mar 4, annual report", "announced 2008-03-04, no hour on hand", "Q1 2008 print (first-quarter report, 29 April)"),
    ("Q108", "Q1 2008", 2008, 1, "first quarter of 2008", "Q1 2008", "Apr 29, first-quarter report", "an investor call that day at 13.00, so public by that day's Copenhagen close", "Q2 2008 print (half-year report, 1 August)"),
    ("H108", "Q2 2008", 2008, 2, "first half of 2008", "H1 2008", "Aug 1, half-year report", "an investor call that day at 13.00, so public by that day's Copenhagen close", "Q3 2008 print (nine-month report, 31 October)"),
    ("9M08", "Q3 2008", 2008, 3, "first nine months of 2008", "9M 2008", "Oct 31, nine-month report", "an investor call that day at 13.30, so public by that day's Copenhagen close", "Q4 2008 print (annual report, March)"),
    ("FY08", "Q4 2008", 2008, 4, "full year 2008", "FY 2008", "Mar 24, annual report", "announced 2009-03-24, no hour on hand", "Q1 2009 print (first-quarter report, 29 April)"),
    ("Q109", "Q1 2009", 2009, 1, "first quarter of 2009", "Q1 2009", "Apr 29, first-quarter report", "an investor call that day at 13.30, so public by that day's Copenhagen close", "Q2 2009 print (half-year report, 31 July)"),
    ("H109", "Q2 2009", 2009, 2, "first half of 2009", "H1 2009", "Jul 31, half-year report", "an investor call that day at 13.30, so public by that day's Copenhagen close", "Q3 2009 print (nine-month report, 30 October)"),
    ("9M09", "Q3 2009", 2009, 3, "first nine months of 2009", "9M 2009", "Oct 30, nine-month report", "an investor call that day at 13.00, so public by that day's Copenhagen close", "Q4 2009 print (annual report, March)"),
]
quote(I["9M07"], 17, "2007 klokken 11.00")
quote(I["Q108"], 16, "2008 klokken 13.00")
quote(I["H108"], 17, "2008 klokken 13.00")
quote(I["9M08"], 15, "2008 klokken 13.30")
quote(I["Q109"], 15, "2009 klokken 13.30")
quote(I["H109"], 16, "klokken 13.30")
quote(I["9M09"], 15, "2009 klokken 13.00")
PRINTS = []
for k, label, fy, q, span, period, release, when, nxt in META:
    g, r, a = T[k]["group"], T[k]["road"], T[k]["airsea"]
    doc = {"FY07": AR07, "FY08": AR08}.get(k) or I[k]
    d_, p_, sh = SHARES[k]
    f3 = f"{sh:.3f}"
    fig(d_, p_, sh, f3 if f3 in page(d_, p_) else f3.replace(".", ","))
    m = lambda x, y: round((x["ebita"] / x["sales"] - y["ebita"] / y["sales"]) * 1e4, 1)
    gm = lambda x: x["gross"] / x["sales"] * 100
    PRINTS.append({"quarter": label, "fy": fy, "q": q, "published": SOURCES[ID[doc]]["published"], "source": ID[doc], "release": release, "release_time": when, "span": span, "period": period,
                   "raw": {n: {x: [v[0][x], v[1][x]] for x in ("sales", "gross", "ebita")} for n, v in T[k].items()},
                   "sales_b": round(g[0]["sales"] / 1000, 3), "sales_pct": pct(g[0]["sales"], g[1]["sales"]), "op_margin": round(g[0]["ebita"] / g[0]["sales"] * 100, 2), "op_margin_bp": m(*g),
                   "gross_margin": round(gm(g[0]), 2), "gross_margin_bp": round((gm(g[0]) - gm(g[1])) * 100, 1), "road_pct": pct(r[0]["ebita"], r[1]["ebita"]),
                   "airsea_pct": pct(a[0]["ebita"], a[1]["ebita"]), "shares_m": sh, "next_print": nxt})

# ── the outlooks: DSV publishes a budget. A quarter's budget is used where one is published for the next quarter, else the year's ──
q107, q207, q307 = fig("IR_2007-03-31", 5, 8493), 17074 - 8493, 25824 - 17074
quote(AR06, 7, "31.972")
for v in (8020, 8951, 8693, 8916, 34899):
    fig(AR07, 8, v)
assert 8020 + 8951 + 8693 + 8916 == 34580 and 34580 - 27097 == 7483 and 7483 - 1681 - 3618 == 2184 and 2184 - 388 == 1796
fig(AR07, 8, 34580), fig(AR07, 8, 1796)
assert 44014 - 33994 == 10020 and 10020 - 2179 - 5122 == 2719 and 2719 - 577 - 142 == 2000
fig(AR08, 8, 44014), fig(AR08, 8, 2000)
quote(I["9M07"], 1, "Nettoomsætningen forventes at udgøre 35.300 millioner kroner")
quote(I["9M07"], 1, "forventes forøget til 1.875 millioner kroner")
quote(AR07, 9, "poster for koncernen budgetteres til 5,2% i 2008")
quote(I["Q108"], 5, "forventninger til de sidste 3 kvartaler af 2008 vedrørende")
quote(I["H108"], 7, "årsrapporten 2007 udmeldte forventninger til 2. halvår")
quote(I["9M08"], 1, "DSV fastholder de i Fondsbørsmeddelelse nr. 312 offentliggjorte justerede forventninger til 2008.")
quote(I["9M08"], 1, "på 38,5 milliarder kroner i 2008")
quote(AR08, 9, "poster for koncernen budgetteres til 4,5% i 2009 (5,2% i")
quote(I["Q109"], 5, "DSV fastholder forventningerne for koncernen for hele")
quote(I["Q109"], 5, "2008 om 2009 er ikke forventninger til eller udsagn om")
quote(I["Q109"], 5, "anses som forventninger til fremtiden.")
quote(I["Q109"], 1, "på 44 milliarder kroner i 2009")
quote(I["H109"], 1, "Nettoomsætningen forventes at udgøre 38.000 millioner kroner")
quote(I["H109"], 1, "(EBITA) forventes at udgøre 1.750 millioner kroner")
quote(I["9M09"], 1, "Nettoomsætningen forventes at ligge i niveauet 36.000 — 36.500 millioner kroner")
quote(I["9M09"], 1, "(EBITA) forventes fortsat at udgøre 1.750 millioner kroner")


def guide(k, fy, year, base, words, quarter=None, margin=None, margin_words=None):
    doc = {"FY07": AR07, "FY08": AR08}.get(k) or I[k]
    lo, hi = year
    g = {"fy": fy, "published": SOURCES[ID[doc]]["published"], "source": ID[doc], "doc": SOURCES[ID[doc]]["title"].split(" (")[0], "year_m": [lo, hi], "base_m": base,
         "year_pct": [pct(lo, base), pct(hi, base)], "quarter": None, "margin": margin, "words": words, "margin_words": margin_words}
    if quarter:
        n, v, b, src = quarter
        g["quarter"] = {"name": n, "budget_m": v, "year_ago_m": b, "pct": pct(v, b), "year_ago_from": src}
    return g


M08 = ("5,2%", "FY2008 margin before special items budgeted at 5.2%, against 5.4% in 2007")
GUIDES = [
    guide("9M07", 2007, (35300, 35300), 31972, "revenue DKK 35,300M, profit before special items DKK 1,875M (with DKK 100M from an expected property sale), both raised"),
    guide("FY07", 2008, (34580, 34580), 34899, "budget 2008: revenue DKK 34,580M, by quarter 8,020, 8,951, 8,693 and 8,916M; profit before special items DKK 1,796M", ("Q1 2008", 8020, q107, ["DV7"]), 5.2, M08[1]),
    guide("Q108", 2008, (34580, 34580), 34899, "the annual report's expectations for the last three quarters of 2008 maintained", ("Q2 2008", 8951, q207, ["DV7", "DV8"]), 5.2, M08[1]),
    guide("H108", 2008, (34580, 34580), 34899, "the annual report's expectations for the second half of 2008 maintained for the present business, without ABX", ("Q3 2008", 8693, q307, ["DV8", "DV9"]), 5.2, M08[1]),
    guide("9M08", 2008, (38500, 38500), 34899, "revenue of DKK 38.5 billion expected in 2008, with ABX from 1 October; the adjusted expectations maintained"),
    guide("FY08", 2009, (44014, 44014), 37435, "budget 2009: revenue DKK 44,014M (ABX for a full year; 9.4% lower without acquisitions and currencies), profit before special items DKK 2,000M", None, 4.5,
          "FY2009 margin before special items budgeted at 4.5%, against 5.2% in 2008"),
    guide("Q109", 2009, (44014, 44014), 37435, "revenue and profit before special items for 2009 maintained; the annual report's other budget details no longer stand as expectations"),
    guide("H109", 2009, (38000, 38000), 37435, "revenue DKK 38,000M and profit before special items DKK 1,750M, both lowered; net profit DKK 400M (minority interests in, their share not printed)"),
    guide("9M09", 2009, (36000, 36500), 37435, "revenue DKK 36,000-36,500M, lowered; profit before special items DKK 1,750M maintained; net profit DKK 300M (minority interests in, their share not printed)"),
]
assert (q207, q307) == (8581, 8750) and fig(I["H108"], 18, 8581) and fig(I["9M08"], 16, 8750)       # the next year's reports print the same quarters

# ── the year's net profit outlooks: reported, after special items; the shareholders' part over the report's own diluted average shares is the current-year
#    EPS (the KMI and OKE rule), from the report's day until a later report withdraws or replaces it. Minority interests are deducted where the report
#    prints their share and left in where it does not (the VST rule); shares: an annual report's year, an interim report's quarter where printed (Q3 2009), else its period ──
assert 1508 - 210 == 1298 and 1298 - 376 == 922 and 922 - 33 == 889
assert 1796 + 422 == 2218 and 2218 - 230 == 1988 and 1988 - 450 == 1538 and 1538 - 3 == 1535
assert 2000 - 463 == 1537 and 1537 - 633 == 904 and 904 - 404 == 500 and 500 - 7 == 493
quote(AR06, 8, "Årets resultat er budgetteret til 922 millioner kroner.")
quote(AR07, 9, "Årets resultat er budgetteret til 1.538 millioner kroner.")
quote(AR08, 9, "Årets resultat er budgetteret til 500 millioner kroner.")
quote(I["H109"], 5, "Årets resultat forventes at udgøre 400 millioner kroner.")
quote(I["9M09"], 6, "Årets resultat forventes at udgøre 300 millioner kroner,")
fig(I["9M09"], 2, 212.237, "212.237")
for d_, p_, v in ((AR06, 7, 889), (AR07, 8, 1535), (AR08, 8, 493)):
    fig(d_, p_, v)


def net_profit(doc, fy, total, m, shares):
    s = SOURCES[ID[doc]]
    return {"fy": fy, "published": s["published"], "source": ID[doc], "doc": s["title"].split(" (")[0], "total_m": total, "shareholders_m": m, "shares_m": shares, "eps": round((m or total) / shares, 3)}


NP_GUIDES = [net_profit(AR06, 2007, 922, 889, 201.96), net_profit(AR07, 2008, 1538, 1535, 197.876), net_profit(AR08, 2009, 500, 493, 184.955),
             net_profit(I["H109"], 2009, 400, None, 201.936), net_profit(I["9M09"], 2009, 300, None, 212.237)]
NP_ENDS = [{"fy": 2008, "published": "2008-10-31", "source": "DV13", "why": "the adjusted expectations of October 2008 replaced the budget and the nine-month report prints no net profit"},
           {"fy": 2009, "published": "2009-04-29", "source": "DV15", "why": "the first-quarter report withdrew the budget's other details"}]

# ── 2004: one-off benefits larger than the income without them (the AVGO FY2018 rule), so it leaves with the years before it ──
gain, net04 = fig("AR_2005-12-31", 38, 574), fig(AR06, 5, 1083)
quote("AR_2005-12-31", 38, "Avance ved salg af aktiviteter og selskaber inklusive reguleringer vedrørende tidligere år")
quote("AR_2005-12-31", 50, "Salg af virksomheder i 2004 vedrører salget af DSV Miljø A/S.")
quote("AR_2005-12-31", 38, "Særlige poster, netto 567 -59")
assert gain > net04 - gain and 567 > net04 - 567
EXCLUDED = {"2004": {"eps_basic_reported": round(fig(AR06, 5, 53.9) / 10, 2), "gain_m": gain, "special_items_net_m": 567, "net_profit_m": net04,
                     "note": "2004 leaves the history with the years before it: a DKK 574M gain, mostly from the sale of DSV Miljø, in a net profit of DKK 1,083M (the special items DKK 567M net), more than the income without it; "
                             "the company's adjusted figure also removes amortization, which recurs"}}

# ── history: diluted EPS as reported, per share of DKK 1 (figures per share of DKK 2 divided by ten: 2:1 and four bonus shares in 2007) ──
quote(AR07, 28, "fra 2 kroner pr. aktie til 1 krone pr. aktie.")
quote(AR07, 28, "nominelt 1 krone blev tildelt 4 nye fondsaktier.")
quote(AR07, 12, "blev til 10 aktier.")
quote(I["H107"], 3, "at nedsætte stykstørrelse")
SPLIT = 10
E05, E06 = fig(AR06, 28, 31.2), fig(AR06, 28, 33.5)
EPS = {"2005": round(E05 / SPLIT, 2), "2006": round(E06 / SPLIT, 2)}
SH2 = {"2005": fig(AR06, 5, 21.115) * SPLIT, "2006": fig(AR06, 5, 20.196) * SPLIT}
R = {"2005": 23.015, "2006": 31.972, "2007": 34.899, "2008": 37.435}
NET = {2006: (AR06, 28, 677), 2007: (AR07, 32, 1067), 2008: (AR08, 36, 1227)}
[fig(*v) for v in NET.values()]
quote(AR06, 5, "Hoved og nøgletal for 2004-2006 er udarbejdet i overensstemmelse med IFRS.")
EXPOSED = "DSV koncernen er eksponeret over for aktivitetsudviklingen"
for d_, p_ in ((AR06, 22), (AR07, 26), (AR08, 26)):
    quote(d_, p_, EXPOSED)
CYC = "'eksponeret over for aktivitetsudviklingen i samfundet' (exposed to the level of activity in society, {})"
NORM = ("diluted EPS as reported, IFRS, per share of DKK 1; " + EXCLUDED["2004"]["note"])


def vintage(doc, y, eps, shares, groups, tax, cf, inv, debt, div, exchange):
    c, b = {2006: (dict(sales=31972, ebita=1504), dict(sales=23015, ebita=1123)), 2007: T["FY07"]["group"], 2008: T["FY08"]["group"]}[y]
    ys = sorted(eps)
    for v in (cf, inv, debt):
        fig(doc, 4 if y == 2008 else 5, v)
    return {"published": SOURCES[ID[doc]]["published"], "sources": [ID[doc]] + (["DV6"] if y > 2006 else []) + ["DV5"],
            "company": "DSV A/S", "exchange": exchange, "listed_symbol": "DSV", "fy_label": f"FY{y % 100:02d}", "business_line": "freight forwarding by road, air and sea, and logistics; vehicles and vessels hired, not owned",
            "eps_normalized": {k: eps[k] for k in ys}, "revenue_dkk_b": {k: R[k] for k in ys}, "revenue_label": "revenue as reported (nettoomsætning)", "shares_m": {k: round(shares[k], 3) for k in ys},
            "margin_signal_name": "Margin before special items", "prev_fy_op_margin": round(c["ebita"] / c["sales"] * 100, 1),
            "prev_fy_op_margin_note": f"FY{y % 100:02d} profit before special items DKK {c['ebita']:,}M / revenue DKK {c['sales']:,}M, as printed",
            "prev_fy_net_margin": round(NET[y][2] / c["sales"] * 100, 2), "prev_fy_sales_growth": pct(c["sales"], b["sales"]), "prev_fy_op_growth": pct(c["ebita"], b["ebita"]),
            "prev_fy_eps_growth": pct(eps[str(y)], eps[str(y - 1)]), "tax_rate": round(tax[0] / tax[1], 4), "tax_note": f"FY{y % 100:02d} income tax DKK {tax[0]:,}M / profit before tax DKK {tax[1]:,}M",
            "cf_b": cf / 1000, "inv_b": inv / 1000, "net_debt_b": debt / 1000, "groups": groups, "groups_basis": f"FY{y % 100:02d} revenue by division, before internal sales",
            "dividend_annual": div[0], "dividend_note": div[1], "kind": "CYCLICAL", "why": CYC.format(f"Annual Report {y}'s first risk factor"), "pe_window_start": "2005-01-01", "normalization": NORM}


for d_, p_, v in ((AR06, 28, 295), (AR06, 28, 1014), (AR07, 32, 472), (AR07, 32, 1586), (AR08, 36, 377), (AR08, 36, 1610), (AR06, 19, 1004), (AR06, 19, 913), (AR07, 23, 4240), (AR08, 23, 5275)):
    fig(d_, p_, v)
g06 = (col(AR06, 14, 24294, 19127, 5167, 1390, 2593, 1184, 264, 35, 885), col(AR06, 14, 16141, 12868, 3273, 761, 1649, 863, 193, 0, 670))
a06 = (col(AR06, 17, 7798, 6194, 1604, 355, 649, 600, 19, 7, 574), col(AR06, 17, 6568, 5337, 1231, 284, 520, 427, 19, 0, 408))
fig(AR07, 32, 5.4), fig(AR07, 32, 3.4), fig(AR08, 36, 6.6)
quote(AR06, 24, "2,50 kroner pr. aktie svarende til i alt 50,4 millioner kroner.")
quote(AR07, 28, "0,25 kroner pr. aktie svarende til i alt 50,4 millioner kroner.")
quote(AR08, 28, "situation, foreslår bestyrelsen at der ikke betales udbytte")
gr = lambda k, y0: [["Road", T[k]["road"][0]["sales"] / 1000, pct(T[k]["road"][0]["sales"], T[k]["road"][1]["sales"])], ["Air & Sea", T[k]["airsea"][0]["sales"] / 1000, pct(T[k]["airsea"][0]["sales"], T[k]["airsea"][1]["sales"])],
                    ["Solutions", y0[0] / 1000, pct(*y0)]]
VINTAGES = [
    vintage(AR06, 2006, EPS, SH2, [["Road", 24.294, pct(24294, 16141)], ["Air & Sea", 7.798, pct(7798, 6568)], ["Solutions", 1.004, pct(1004, 913)]], (295, 1014), 1092, -1576, 4835,
            (0.25, "the dividend for 2006, as proposed (DKK 2.50 per share of DKK 2)"), "OMX Nordic Exchange Copenhagen"),
    vintage(AR07, 2007, {"2005": EPS["2005"], "2006": 3.4, "2007": 5.4}, {"2005": 211.15, "2006": 201.96, "2007": 197.876}, gr("FY07", (4240, 1004)), (472, 1586), 1407, -379, 5121,
            (0.25, "the dividend for 2007, as proposed"), "OMX Nordic Exchange Copenhagen"),
    vintage(AR08, 2008, {"2005": EPS["2005"], "2006": 3.4, "2007": 5.4, "2008": 6.6}, {"2005": 211.15, "2006": 201.96, "2007": 197.876, "2008": 184.955}, gr("FY08", (5275, 4240)), (377, 1610), 895, -3119, 9541,
            (0.0, "no dividend for 2008, as proposed"), "NASDAQ OMX Copenhagen"),
]
VINTAGES[1]["sources"].append("DV10") if "DV10" not in VINTAGES[1]["sources"] else None
VINTAGES[2]["sources"].append("DV10")

# ── dated notes (text only) ──
quote(I["Q108"], 5, "Norge blev foretaget den 11. marts 2008.")
quote(I["Q108"], 5, "udløser en avance efter salgsomkostninger på 437")
quote(I["H108"], 2, "DSV har den 21. juni 2008 indgået aftale med 3i Group plc")
quote(I["9M08"], 1, "DSV har den 1. oktober 2008 foretaget closing")
fig(AR08, 36, 437), fig(AR08, 36, 359)
quote(I["H109"], 5, "19.000.000 stk. nye aktier og 6.300.000 stk. eksisterende")
quote(I["H109"], 5, "ca. 1.400 millioner kroner inklusive")
note = lambda kind, doc, text: {"kind": kind, "published": SOURCES[ID[doc]]["published"], "source": ID[doc], "text": text}
NOTES = [
    note("specials", I["Q108"], "Special items: the sale of half of Tollpost Globe in Norway closed on 11 March 2008 with a gain of DKK 437M, outside profit before special items"),
    note("abx", I["H108"], "ABX: on 21 June 2008 DSV agreed to buy the logistics group ABX, subject to the competition authorities; not in the outlook yet"),
    note("abx", I["9M08"], "ABX: bought on 1 October 2008 and consolidated from that day; not in the nine-month figures"),
    note("specials", AR08, "Special items: FY2008 EPS includes a gain of DKK 437M on Tollpost Globe less costs of DKK 359M, DKK 78M net before tax"),
    note("abx", AR08, "ABX: in the figures from 1 October 2008, so 2009 compares a full year with one quarter; net debt rose to DKK 9.5B"),
    note("capital", I["H109"], "Share issue: 19.0M new and 6.3M own shares sold for about DKK 1.4B net to repay debt; the net buyback in BASE is measured to 2008, before it"),
]

# ── rule T: annual changes 1998-2006, each from the latest report public on 2008-01-04 that prints both years on one basis ──
A01, A02, A03, A04, A05 = ("AR_2001-12-31", "AR_2002-12-31", "AR_2003-12-31", "AR_2004-12-31", "AR_2005-12-31")
G = {}      # year: (doc, page, sales before/after, gross before/after, EBITA before/after)
for y, d_, p_, s, g, e in (("1998", A01, 6, (1416, 2694), (243, 511), (104, 102)), ("1999", A02, 6, (2694, 3643), (511, 722), (102, 157)), ("2000", A03, 5, (3643, 4371), (722, 837), (157, 203)),
                           ("2002", A02, 6, (19478, 17933), (4177, 4075), (854, 783)), ("2003", AR06, 5, (17933, 17676), (4075, 3888), (783, 861)), ("2004", A04, 2, (17676, 18092), (3888, 3863), (861, 859)),
                           ("2005", AR06, 5, (18092, 23015), (3863, 4667), (854, 1123)), ("2006", AR06, 5, (23015, 31972), (4667, 6904), (1123, 1504))):
    for v in (*s, *g, *e):
        fig(d_, p_, v)
    G[y] = (ID[d_], s, g, e)
fig(AR06, 5, 17676)
quote(A03, 10, "seret et EBITA-resultat på 218 millioner kroner mod 175")
col(A03, 13, 12871, 10022, 2849, 707, 1481, 661, 177, 484), col(A03, 13, 12686, 9952, 2734, 653, 1416, 665, 146, 519)
col(A04, 13, 12686, 9952, 2734, 653, 1416, 665, 146, 519), col(A04, 13, 13375, 10527, 2848, 658, 1444, 746, 181, 565)
col(A04, 16, 4121, 3298, 823, 214, 379, 230, 12, 218), col(A04, 16, 4595, 3700, 895, 209, 380, 306, 13, 293)
col(A05, 12, 13375, 10527, 2848, 658, 1446, 744, 182, 562), col(A05, 12, 16141, 12868, 3273, 761, 1649, 863, 193, 670)
col(A05, 15, 4595, 3700, 895, 209, 381, 305, 13, 292), col(A05, 15, 6568, 5337, 1231, 284, 520, 427, 19, 408)
ROAD = {"2003": (ID[A03], (484, 519)), "2004": (ID[A04], (519, 565)), "2005": (ID[A05], (562, 670)), "2006": ("DV6", (670, 885))}
AIR = {"2003": (ID[A03], (175, 218)), "2004": (ID[A04], (218, 293)), "2005": (ID[A05], (292, 408)), "2006": ("DV6", (408, 574))}


def rule(raw, value, unit):
    vals = {y: value(r) for y, r in raw.items()}
    v = sorted(vals.values())
    n = len(v)
    med = v[n // 2] if n % 2 else (v[n // 2 - 1] + v[n // 2]) / 2
    r = lambda x: math.floor(x / unit + 0.5) * unit
    return {"unit": unit, "lower_is_better": False, "raw": raw, "values": vals, "thresholds": {"BEAR": r(2 * v[0] - med), "BASE": r(v[0]), "BULL": r(med), "XBULL": r(v[-1])}}


gro = lambda r: round((r["m"][1] / r["m"][0] - 1) * 100, 2)
mar = lambda r: round((r["part_m"][1] / r["sales_m"][1] - r["part_m"][0] / r["sales_m"][0]) * 1e4, 1)
RULE_T = {
    "sales": rule({y: {"source": s, "m": list(a)} for y, (s, a, _, _) in G.items()}, gro, 1),
    "op_margin": rule({y: {"source": s, "sales_m": list(a), "part_m": list(e)} for y, (s, a, _, e) in G.items()}, mar, 10),
    "road": rule({y: {"source": s, "m": list(v)} for y, (s, v) in ROAD.items()}, gro, 1),
    "airsea": rule({y: {"source": s, "m": list(v)} for y, (s, v) in AIR.items()}, gro, 1),
    "gross_margin": rule({y: {"source": s, "sales_m": list(a), "part_m": list(g)} for y, (s, a, g, _) in G.items()}, mar, 10),
}

UNREACHED = [{"quarter": "2008 outlook with ABX", "published": "2008-10-01", "what": "adjusted expectations for 2008 (announcement no. 312)",
              "evidence": "named with its date in the nine-month report 2008, page 15: 'Closing af DSV akkvisition af ABX LOGISTIC koncernen samt justering af DSV's forventninger til 2008'"}]
quote(I["9M08"], 15, "1. oktober 2008 (meddelelse nr. 312)")
quote(I["9M08"], 15, "samt justering af DSV's forventninger til 2008")
for d_, p_, vals in ((AR07, 5, (26.4, 37.1, 77.8, 103.2, 111.75)), (AR08, 4, (56.5,))):
    for v in vals:
        fig(d_, p_, v, f"{v:.2f}".replace(".", ","))
PRICE = {"note": ("Yahoo's DSV.CO is on today's shares throughout: its closes of 2003-2006 are a tenth of the prices the reports of those years print per share of DKK 2 (1.032 at the end of 2006 against 103.20), "
                  "although it lists only a factor of 2 (2007-05-08) for the change of 30 April 2007, which made ten shares of one. Every date built is after it, so the close is the price as traded; "
                  "rows without volume are dropped"),
         "year_end_close": {"2003": [26.4, "DV10"], "2004": [37.1, "DV10"], "2005": [77.8, "DV10"], "2006": [103.2, "DV10"], "2007": [111.75, "DV10"], "2008": [56.5, "DV14"]}, "tolerance": {"2003": 0.31}}

FACTS = {"_doc": ("DSV A/S (Copenhagen: DSV) 2008-2009, generated by retro/generators/dsv/gen_dsv.py from the company's own reports in the Danish business register (retro/README.md, 'DSV'). "
                  "Method r2. Do not edit by hand."),
         "ticker": "DSV", "sources": SOURCES, "history_vintages": VINTAGES, "prints": PRINTS, "unreached_prints": UNREACHED, "guides": GUIDES, "np_guides": NP_GUIDES, "np_ends": NP_ENDS, "dividends": [], "notes": NOTES,
         "events": [], "company_names": [], "distributions": [], "excluded_years": EXCLUDED,
         "splits": [{"published": "2007-04-30", "effective": "2007-05-08", "source": "DV10", "ratio": 10, "note": "each share of DKK 2 became two of DKK 1 and each of those got four bonus shares, adopted by the general meeting of 30 April 2007"}],
         "rule_t": RULE_T, "price_basis": PRICE}
out = json.dumps(FACTS, ensure_ascii=False, indent=1) + "\n"
with open(os.path.join(D, "checklist_dsv.json"), "w", encoding="utf-8") as fh:
    json.dump(CHECKLIST, fh, ensure_ascii=False, indent=1)
eye = [list(x) for x in dict.fromkeys(map(tuple, BY_EYE))]
with open(os.path.join(D, "by_eye_dsv.json"), "w", encoding="utf-8") as fh:
    json.dump(eye, fh, ensure_ascii=False, indent=1)
n = sum(len(v) for v in CHECKLIST.values())
if CHECK:
    same = open(OUT, encoding="utf-8").read() == out
    print(f"{n} strings in the checklist, {len(eye)} read by eye only; fact sheet {'unchanged' if same else 'DIFFERS'}")
    sys.exit(0 if same else 1)
with open(OUT, "w", encoding="utf-8") as fh:
    fh.write(out)
print(f"wrote {OUT}: {len(SOURCES)} sources, {len(PRINTS)} prints, {len(GUIDES)} outlooks; {n} strings in the checklist, {len(eye)} read by eye only")
