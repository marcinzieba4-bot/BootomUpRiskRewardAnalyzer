#!/usr/bin/env python3
"""
Generate retro/facts/ASML.json (ASML Holding N.V., Euronext Amsterdam: ASML; SEC CIK 937966) for 2008-2009 from the company's SEC filings.

    python3 retro/tools/edgar.py index 937966 DIR
    python3 retro/tools/edgar.py fetch 937966 DIR --from 2003-01-01 --to 2006-12-31 --forms 20-F 20-F/A
    python3 retro/tools/edgar.py fetch 937966 DIR --from 2006-10-01 --to 2010-02-28 --forms 6-K 6-K/A 20-F 20-F/A
    python3 -I retro/generators/asml/gen_asml.py DIR        # -> retro/facts/ASML.json, DIR/checklist_asml.json (--check compares; --urls lists documents)
    python3 -I retro/tools/verbatim.py DIR/checklist_asml.json

Every figure is read by its row label from its own document, in EUR thousands or millions as printed, and every quotation is asserted word for word.
The generator asserts: sales less cost of sales give the gross profit; margins agree with the printed percentages; the year-ago column of a release
equals that quarter's own release, or the restated figure where the releases of 2008 restate 2007; the quarters add to the year; each full year
agrees between the release and the 20-F after it; regions add to sales; and the closes agree with the price tables the 20-Fs print.

Dates. A release counts from its own dateline (its 6-K can come later: 'sixk_accepted', never copied into a model). A 20-F counts from EDGAR's
acceptance in Amsterdam time: at or after the 17:30 close, the next trading day.

Prices. The vendor's series, with the factor of every exchange of shares after a day undone, is the price as traded, except that it scales the days
before 2007-10-01 by 9/8 for the exchange of nine shares for eight. The company restated no earlier EPS or price for it, so 'price_series_fix' undoes that too.

Extending: append the later filings to SRC, the prints, GUIDES, DIVIDENDS and the vintages; keep every earlier entry. A sentence may speak only of
reports public on its own date.
"""
import datetime as dt
import glob
import json
import math
import os
import re
import sys
from zoneinfo import ZoneInfo

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
sys.path.insert(0, os.path.join(ROOT, "retro"))
import retro_tool  # noqa: E402

OUT = os.path.join(ROOT, "retro", "facts", "ASML.json")
DIR = sys.argv[1]
AMS = ZoneInfo("Europe/Amsterdam")
ACC = {r[3]: r for r in json.load(open(os.path.join(DIR, "allrows.json")))}
norm = lambda s: re.sub(r"\s+", " ", s).strip()

# ── sources: accession, dateline (None: a 20-F, dated by its acceptance), title, what it supports ──
SRC = {
    "AM1": ("0000950172-03-000835", None, "FY2002 Form 20-F", "rule T: FY1999, and FY2002 year-end inventories"),
    "AM2": ("0001156973-04-000133", None, "FY2003 Form 20-F", "rule T: FY2000, and FY2003 year-end inventories"),
    "AM3": ("0001156973-05-000129", None, "FY2004 Form 20-F", "rule T: FY2001, and FY2004 year-end inventories"),
    "AM4": ("0001156973-06-000117", None, "FY2005 Form 20-F", "rule T: FY2002, and FY2005 year-end inventories"),
    "AM5": ("0000950123-07-000854", None, "FY2006 Form 20-F", "the FY2006 history vintage; rule T: FY2003-FY2006; the business, industry and dividend sentences"),
    "AM6": ("0001156973-07-001137", "July 18, 2007", "Q2 2007 results", "Q2 2007 sales growth"),
    "AM7": ("0001156973-07-001476", "September 25, 2007", "Confirms Record Date for Capital Repayment and Reverse Stock Split", "the repayment of EUR 2.04 a share and the exchange of shares"),
    "AM8": ("0001156973-07-001524", "October 17, 2007", "Q3 2007 results", "the Q3 2007 print and the outlook for Q4 2007"),
    "AM9": ("0001156973-08-000056", "January 16, 2008", "Q4 and full-year 2007 results", "the Q4 2007 print, the FY2007 figures and the outlook for Q1 2008"),
    "AM10": ("0001156973-08-000096", None, "FY2007 Form 20-F", "the FY2007 history vintage; the business, industry and dividend sentences"),
    "AM11": ("0001156973-08-000271", "February 19, 2008", "Initiates Dividend Payments", "the dividend of EUR 0.25 proposed for 2007"),
    "AM12": ("0001156973-08-000440", "April 16, 2008", "Q1 2008 results", "the Q1 2008 print, the estimate of FY2008 net sales and the outlook for Q2 2008"),
    "AM13": ("0001156973-08-000702", "July 16, 2008", "Q2 2008 results", "the Q2 2008 print, the range for FY2008 net sales and the outlook for Q3 2008"),
    "AM14": ("0001156973-08-000868", "October 15, 2008", "Q3 2008 results", "the Q3 2008 print, FY2008 net sales and the outlook for Q4 2008"),
    "AM15": ("0001156973-08-001021", "December 18, 2008", "Takes action to adjust its organization due to severe order slowdown", "net sales expected for Q4 2008"),
    "AM16": ("0001156973-09-000018", "January 15, 2009", "Q4 and full-year 2008 results", "the Q4 2008 print, the FY2008 figures, the dividend proposed for 2008 and the outlook for Q1 2009"),
    "AM17": ("0001156973-09-000036", None, "FY2008 Form 20-F", "the FY2008 history vintage, with FY2006 and FY2007 as restated; the business, industry and dividend sentences"),
    "AM18": ("0001156973-09-000208", "April 15, 2009", "Q1 2009 results", "the Q1 2009 print and the outlook for Q2 2009"),
    "AM19": ("0000950123-09-022338", "July 15, 2009", "Q2 2009 results", "the Q2 2009 print and the outlook for Q3 2009"),
    "AM20": ("0000950123-09-042263", "September 10, 2009", "Reports improving business trend", "net sales of above EUR 500 million in Q3 and in Q4 2009"),
    "AM21": ("0000950123-09-050191", "October 14, 2009", "Q3 2009 results", "the Q3 2009 print and the outlook for Q4 2009"),
}
# the document read, by source: the release's text, the figures (U.S. GAAP exhibit) and other exhibits
DOC = {"AM7": {"t": "EX-99.5"}, "AM11": {"t": "6-K"}, "AM15": {"t": "EX-99.1"}, "AM20": {"t": "EX-99.2"}}
for _s in ("AM6", "AM8", "AM9", "AM12", "AM13", "AM14"):
    DOC[_s] = {"t": "EX-99.1", "f": "EX-99.2"}
for _s in ("AM16", "AM18", "AM19", "AM21"):
    DOC[_s] = {"t": "EX-99.1", "p": "EX-99.2", "f": "EX-99.3"}
for _s in ("AM1", "AM2", "AM3", "AM4", "AM5", "AM10", "AM17"):
    DOC[_s] = {"t": "20-F"}
FILE, TXT, LINES, CHECK = {}, {}, {}, {}


def load(sid, d="t"):
    if (sid, d) not in TXT:
        fs = glob.glob(os.path.join(DIR, "other", SRC[sid][0], DOC[sid][d] + "__*.rows.txt"))
        assert len(fs) == 1, (sid, d, fs)
        raw = open(fs[0], encoding="utf-8", errors="replace").read()
        FILE[(sid, d)], LINES[(sid, d)], TXT[(sid, d)] = fs[0], [norm(x) for x in raw.splitlines()], norm(raw)
    return TXT[(sid, d)]


def check(sid, s, d="t"):
    c = CHECK.setdefault(FILE[(sid, d)], [])
    if s not in c:
        c.append(s)
    return s


def need(sid, s, d="t"):
    """The words must be in the document, word for word; they go on the checklist."""
    assert norm(s) in load(sid, d), (sid, d, "not in the document", s)
    return check(sid, norm(s), d)


KIND = {"m": r"\(?\d[\d,]*\.\d", "eps": r"\(?\d+\.\d\d", "int": r"\d[\d,]*"}


def num(c):
    if c in ("—", "0"):
        return 0.0
    v = float(re.sub(r"[(),]", "", c))
    return -v if c.startswith("(") else v


def row(sid, label, n, kind="k", d="f", nth=0, after=None):
    """The first n figures of a kind in the nth row with this label (after a row holding 'after'); footnote numbers in cells of their own drop out."""
    load(sid, d)
    L, a = LINES[(sid, d)], 0
    if after:
        a = next(i for i, x in enumerate(L) if after in x)
    hits = [x for x in L[a:] if re.match(rf"(?:\d{{1,2}} \| )?(?:{label})(?: ?\d(?:, ?\d)*)? \|", x)]
    assert len(hits) > nth, (sid, d, "no row", label)
    cells = [c.strip() for c in re.sub(r"^\d{1,2} \| ", "", hits[nth]).split(" | ")[1:]]
    if kind == "k":       # thousands: a decimal point for a comma is a misprint of the document (FY2005 20-F: 2.528,967)
        v = [float(re.sub(r"[(),.]", "", c)) * (-1 if c.startswith("(") else 1) if c not in ("—", "0") else 0.0 for c in cells if re.fullmatch(r"\(?\d{1,3}(?:[,.]\d{3})+\)?|—|0", c)]
    else:
        v = [num(c) for c in cells if re.fullmatch(KIND[kind] + r"\)?", c)]
    assert len(v) >= n, (sid, d, label, n, hits[nth])
    check(sid, hits[nth], d)
    return [int(x) for x in v[:n]] if kind in ("k", "int") else v[:n]


pct = lambda a, b: (b / a - 1) * 100
r1 = lambda x: round(x + 0.0, 1)
eur = lambda v: f"€{v:.2f}" if v >= 0 else f"€({-v:.2f})"

# ── prices as traded ──
FIX = {"before": "2007-10-01", "factor": [8, 9], "source": "AM7",
       "why": "nine shares became eight with a repayment of EUR 2.04 a share; the company restated no earlier EPS or price, so earlier closes stay as traded"}


def prices():
    c = retro_tool.chart("ASML.AS")
    f = retro_tool.split_factor(c, "2009-12-31")
    q, off = c["indicators"]["quote"][0], c["meta"]["gmtoffset"]
    out = {}
    for i, t in enumerate(c["timestamp"]):
        d = dt.datetime.fromtimestamp(t + off, dt.timezone.utc).date().isoformat()
        if q["close"][i] is not None and d <= "2010-01-31":
            out[d] = q["close"][i] * f * (FIX["factor"][0] / FIX["factor"][1] if d < FIX["before"] else 1)
    return out


PX = prices()
DAYS = sorted(PX)
SOURCES, SIXK = {}, {}
for sid, (acc, line, title, supports) in SRC.items():
    r = ACC[acc]
    t = dt.datetime.fromisoformat(r[1].replace("Z", "+00:00")).astimezone(AMS)
    if line:
        day = dt.datetime.strptime(line, "%B %d, %Y").date().isoformat()
        assert day in PX, (sid, day)
        need(sid, line)
        assert day <= t.date().isoformat() and re.search(rf"VELDHOVEN, the Netherlands, {line}", load(sid)), sid
        how, form = "dated by the release's own dateline; hour unknown", "Form 6-K"
        SIXK[sid] = f"{t:%Y-%m-%d %H:%M} Amsterdam"
    else:
        day = t.date().isoformat()
        how = f"accepted {t:%Y-%m-%d %H:%M} Amsterdam time"
        if (t.hour, t.minute) >= (17, 30):
            day = min(d for d in DAYS if d > day)
            how += ", after the close: counted from the next trading day"
        elif day not in PX:
            day = min(d for d in DAYS if d > day)
            how += ", not a trading day: counted from the next one"
        form = None
    name = os.path.basename(glob.glob(os.path.join(DIR, "other", acc, DOC[sid]["t"] + "__*.rows.txt"))[0]).split("__", 1)[1].replace(".rows.txt", "")
    if sid == "AM1":
        name += ".txt"
        url = f"https://www.sec.gov/Archives/edgar/data/937966/{acc}.txt"
    else:
        url = f"https://www.sec.gov/Archives/edgar/data/937966/{acc.replace('-', '')}/{name}.htm"
    SOURCES[sid] = {"published": day, "filed": how, "title": f"ASML Holding N.V., {title} ({form + ', ' if form else ''}accession {acc})", "url": url, "supports": supports}
PUB = {s: v["published"] for s, v in SOURCES.items()}
if "--urls" in sys.argv:
    for sid, v in SOURCES.items():
        print(sid, v["published"], v["url"], *[os.path.basename(glob.glob(os.path.join(DIR, "other", SRC[sid][0], p + "__*.rows.txt"))[0]).split("__", 1)[1].replace(".rows.txt", ".htm")
                                                for k, p in DOC[sid].items() if k != "t"])
    sys.exit()

# ── price proof: the closes against the tables of high and low closes the 20-Fs print for Euronext Amsterdam ──
TABLE = {"AM4": ("2004", "2005"), "AM5": ("2006",), "AM10": ("2007",), "AM17": ("2008",)}
QTAB = {"AM4": "2004 2005", "AM10": "2006 2007", "AM17": "2008"}
PROOF, SINGLE = {}, {}
for sid, ys in TABLE.items():
    for y in ys:
        v = row(sid, y, 4, "eps", "t", after="Annual Information")
        z = [round(PX[d], 2) for d in DAYS if d[:4] == y]
        assert (max(z), min(z)) == (v[2], v[3]), (y, v, max(z), min(z))
        PROOF[y] = {"source": sid, "high": v[2], "low": v[3]}
for sid, ys in QTAB.items():
    for y in ys.split():
        for q, o in enumerate(("1st", "2nd", "3rd", "4th"), 1):
            v = row(sid, f"{o} quarter {y}", 4, "eps", "t")
            z = [round(PX[d], 2) for d in DAYS if d[:4] == y and (int(d[5:7]) + 2) // 3 == q]
            assert abs(max(z) - v[2]) < 0.011 and abs(min(z) - v[3]) < 0.011, (y, q, v, max(z), min(z))
            PROOF[f"Q{q} {y}"] = {"source": sid, "high": v[2], "low": v[3]}
v = row("AM17", "Share price ASML at year end", 5, "eps", "t")
for y, x in zip(range(2004, 2009), v):
    d = max(d for d in DAYS if d[:4] == str(y))
    SINGLE[d] = {"source": "AM17", "printed": x, "close": round(PX[d], 2)}
    assert abs(PX[d] - x) < 0.011, (d, PX[d], x)

# ── rule T: FY1999-FY2006, each change from the latest 20-F public on 2008-01-04 that prints both years ──
LAB = {"revenue": "Net sales", "gp": "Gross profit on sales", "oi": r"Operating income \(loss\)|Income(?: \(loss\))? from operations", "rd": "Research and development costs",
       "cr": "Research and development credits", "sga": "Selling, general and administrative (?:expenses|costs)"}
FIVE = {2000: ("AM2", 0), 2001: ("AM3", 0), 2002: ("AM4", 0), 2003: ("AM5", 0), 2004: ("AM5", 1), 2005: ("AM5", 2), 2006: ("AM5", 3)}
RAW = {x: {} for x in ("revenue", "gross_margin", "opex_gap", "inventory_gap", "op_margin")}
# FY1998 and FY1999 are only in the plain-text FY2002 20-F: its rows by label, five years across
T1 = {"revenue": "Net sales ........................................ 1,110,606 1,518,027 2,672,630 1,589,247 1,958,672",
      "gp": "Gross profit on sales 404,000 489,806 1,100,814 31,013 467,604",
      "rd": "Research and development costs ................... 181,560 234,378 327,015 347,333 324,419",
      "cr": "Research and development credits ................. (29,964) (38,815) (24,983) (16,223) (26,015)",
      "sga": "Selling, general and administrative expenses..... 142,032 186,638 256,513 245,962 263,243",
      "oi": "Operating income (loss) 108,809 107,888 542,269 (590,618) (94,043)"}


def five(sid):
    if sid == "AM1":
        return {k: [int(re.sub(r"[(),]", "", x)) * (-1 if x[0] == "(" else 1) for x in re.findall(r"\(?\d[\d,]{2,}\)?", need(sid, s))] for k, s in T1.items()}
    return {k: row(sid, lab, 5, "k", "t") for k, lab in LAB.items()}


F5 = {s: five(s) for s in ("AM1", "AM2", "AM3", "AM4", "AM5", "AM10", "AM17")}
for y in range(1999, 2007):
    s, j = FIVE.get(y, ("AM1", 0))
    p = {k: [v[j], v[j + 1]] for k, v in F5[s].items()}
    RAW["revenue"][str(y)] = {"source": s, "revenue_k": p["revenue"]}
    RAW["gross_margin"][str(y)] = {"source": s, "gross_profit_k": p["gp"], "revenue_k": p["revenue"]}
    RAW["op_margin"][str(y)] = {"source": s, "op_income_k": p["oi"], "revenue_k": p["revenue"]}
    RAW["opex_gap"][str(y)] = {"source": s, "rd_net_k": [a + b for a, b in zip(p["rd"], p["cr"])], "sga_k": p["sga"], "revenue_k": p["revenue"]}
INV = {2002: ("AM1", [778269, 730025])}
need("AM1", "Inventories, net.............................. 778,269 730,025")
for y, s in {2003: "AM2", 2004: "AM3", 2005: "AM4", 2006: "AM5"}.items():
    INV[y] = (s, row(s, "Inventories, net", 2, "k", "t"))
    assert INV[y][1][0] == INV[y - 1][1][1], (y, INV)
for y, (s, v) in INV.items():
    RAW["inventory_gap"][str(y)] = {"source": s, "inventory_k": v, "revenue_k": [F5[s]["revenue"][3], F5[s]["revenue"][4]]}


def rt_value(kind, r):
    if kind == "revenue":
        return round(pct(*r["revenue_k"]) + 0.0, 2)
    a0, a1 = r["revenue_k"]
    if kind in ("gross_margin", "op_margin"):
        x0, x1 = r["gross_profit_k" if kind == "gross_margin" else "op_income_k"]
        return round((x1 / a1 - x0 / a0) * 10000 + 0.0, 1)
    if kind == "opex_gap":
        return round(pct(r["rd_net_k"][0] + r["sga_k"][0], r["rd_net_k"][1] + r["sga_k"][1]) - pct(a0, a1) + 0.0, 2)
    return round(pct(*r["inventory_k"]) - pct(a0, a1) + 0.0, 2)


RT = {}
for kind, (unit, lower) in {"revenue": (1, False), "gross_margin": (10, False), "opex_gap": (1, True), "inventory_gap": (1, True), "op_margin": (10, False)}.items():
    vals = {y: rt_value(kind, r) for y, r in RAW[kind].items()}
    v = sorted(vals.values())
    n = len(v)
    med = v[n // 2] if n % 2 else (v[n // 2 - 1] + v[n // 2]) / 2
    worst, best = (v[-1], v[0]) if lower else (v[0], v[-1])
    f = lambda x: math.floor(x / unit + 0.5) * unit
    RT[kind] = {"unit": unit, "lower_is_better": lower, "values": vals, "raw": RAW[kind], "thresholds": {"BEAR": f(2 * worst - med), "BASE": f(worst), "BULL": f(med), "XBULL": f(best)}}

# ── the prints ──
RESTATED = need("AM12", "As of January 1, 2008 ASML accounts for award credits offered to its customers as part of a volume purchase agreement using the deferred revenue model.", "f")
NEXT = {1: "Q2 {} print (the quarter ends around the end of June)", 2: "Q3 {} print (the quarter ends around the end of September)",
        3: "Q4 {} print (the quarter ends in December)", 4: "Q1 {} print (the quarter ends around the end of March)"}
OWN, PR = {}, []


def add_print(q, sid, debt, quote, cash_return=None, note=None, adj=None):
    """One release: q its quarter; debt the label of its debt row and the words for it; quote a sentence of the release."""
    n, y = int(q[1]), 2000 + int(q[-2:])
    k = lambda lab, i=0: row(sid, lab, 2 + i)[:2]
    sales, cogs, gp = k("Total net sales"), k("Cost of sales"), k("Gross profit on sales")
    assert [a - b for a, b in zip(sales, cogs)] == gp, (q, sales, cogs, gp)
    rd, sga, oi = k("Research and development costs, net of credits"), k("Selling, general and administrative costs"), k(r"Income(?: \(loss\))? from operations")
    ni = k(r"Net income(?: \(loss\))?")
    eps = row(sid, r"Diluted net income(?: \(loss\))? per ordinary share", 2, "eps")
    basic = row(sid, r"Basic net income(?: \(loss\))? per ordinary share", 2, "eps")
    sh = row(sid, "Diluted", 2)
    for lab, a in (("Gross profit as a % of net sales", gp), (r"Income(?: \(loss\))? from operations as a % of net sales", oi)):
        p = row(sid, lab, 2, "m")
        assert all(abs(x - v / s * 100) < 0.051 for x, v, s in zip(p, a, sales)), (q, lab, p)
    Q5 = "ASML — Quarterly Summary U.S. GAAP Consolidated Statements of Operations"
    sales5 = row(sid, "Total net sales", 5, "m", after=Q5)
    assert abs(sales5[0] - sales[0] / 1000) < 0.11 and abs(sales5[4] - sales[1] / 1000) < 0.11, (q, sales5)
    inv5 = row(sid, "Inventories, net", 5, "m", after=Q5)
    cash = row(sid, "Cash and cash equivalents", 2)[1]
    dv = row(sid, debt[0], 5, "m", after=Q5)[4]
    units = row(sid, r"Net bookings(?: total)?(?: \(in units\))", 2, "int")
    bl = row(sid, r"Backlog systems(?: total)?(?: \(in units\))", 5, "int", after=Q5)
    blv = row(sid, r"Value of backlog systems(?: total)?(?: \(EUR million\))", 5, "int", after=Q5)
    m = re.search(r"net bookings (?:were )?valued at EUR ([\d,]+) million with (\d+) systems", load(sid))
    bv = need(sid, m[0])
    assert int(m[2]) == units[1], (q, units, bv)
    sold = row(sid, r"Sales of systems(?: total)?(?: \(in units\))", 2, "int")
    asp = need(sid, re.search(r"average selling price(?: \(ASP\))? for all ASML systems sold (?:was|decreased to|increased to) EUR [\d.]+ million|ASP for all ASML systems sold was EUR [\d.]+ million", load(sid))[0])
    old = OWN.get(f"Q{n} FY{(y - 1) % 100:02d}")
    restated = False
    if old:
        a = dict(sales=sales[0], gp=gp[0], oi=oi[0], rd=rd[0], sga=sga[0])
        restated = any(a[x] != old[x] for x in a)
        assert not restated or y == 2008, (q, a, old)
        assert abs(inv5[0] - old["inv"]) < 0.051, (q, inv5, old["inv"])
    OWN[q] = dict(sales=sales[1], gp=gp[1], oi=oi[1], rd=rd[1], sga=sga[1], inv=inv5[4], ni=ni[1], eps=eps[1])
    restated = restated or y == 2008      # the releases of 2008 print 2007 as restated (RESTATED); Q1 2007's own release is not read
    s5 = [sales5[3], sales5[4]]
    raw = dict(sales_k=sales[1], sales_prior_k=sales[0], sales_m=s5[1], sales_prev_q_m=s5[0], gross_profit_k=gp[1], gross_profit_prior_k=gp[0], op_income_k=oi[1], op_income_prior_k=oi[0],
               rd_k=rd[1], rd_prior_k=rd[0], sga_k=sga[1], sga_prior_k=sga[0], inventory_m=inv5[4], inventory_prior_m=inv5[0])
    gm, gm0, om, om0 = gp[1] / sales[1] * 100, gp[0] / sales[0] * 100, oi[1] / sales[1] * 100, oi[0] / sales[0] * 100
    margin = f"reported gross margin {gm:.1f}% against {gm0:.1f}% a year before, operating margin {om:.1f}% against {om0:.1f}%"
    if adj:
        gm, om = raw["gross_margin_ex"], raw["op_margin_ex"] = adj["gm"], adj["om"]
        for s, d in adj["quotes"]:
            need(sid, s, d)
        margin += f"; the margins above are the company's own without {adj['what']}"
    ox = pct(rd[0] + sga[0], rd[1] + sga[1])
    g = pct(*sales)
    PR.append({"quarter": q, "fy": y, "q": n, "published": PUB[sid], "source": sid, "release": f"released {PUB[sid]}", "raw": raw,
               "sales_b": round(sales[1] / 1e6, 6), "sales_pct": r1(g), "seq_pct": r1(pct(*s5)), "gross_margin": round(gm, 2), "gross_margin_bp": r1((gm - gm0) * 100),
               "op_margin": round(om, 2), "op_margin_bp": r1((om - om0) * 100), "opex_pct": r1(ox), "opex_gap_pp": r1(ox - g),
               "inventory_b": round(inv5[4] / 1000, 4), "inventory_pct": r1(pct(inv5[0], inv5[4])), "inventory_gap_pp": r1(pct(inv5[0], inv5[4]) - g), "eps_q": eps[1], "eps_q_prior": eps[0],
               "sales_note": f"net sales €{sales[1] / 1000:,.1f}M against €{sales[0] / 1000:,.1f}M" + (", the year-ago quarter as restated for award credits" if restated else ""),
               "margin_note": margin, "inventory_note": f"inventories €{inv5[4]:,.1f}M against €{inv5[0]:,.1f}M a year before",
               "eps_note": f"net {'income' if ni[1] >= 0 else 'loss'} €{abs(ni[1]) / 1000:,.1f}M, basic EPS {eur(basic[1])}",
               "activity_note": f"net bookings €{m[1]}M for {units[1]} systems ({units[0]} a year before); backlog €{blv[4]:,}M for {bl[4]} systems (€{blv[0]:,}M for {bl[0]} a year before); {sold[1]} systems sold ({sold[0]} a year before), {asp}",
               "diluted_shares_m": round(sh[1] / 1000, 3), "cash_text": f"cash and cash equivalents of €{cash / 1000:,.1f}M", "debt_note": f"{debt[1]} €{dv:,.1f}M",
               "next_print": NEXT[n].format(f"FY{(y + (n == 4)) % 100:02d}"), "cash_return_text": need(sid, cash_return) if cash_return else None, "note": note, "outlook": need(sid, quote)})
    return PR[-1]


OLD = ("Other long term debt and deferred liabilities", "other long-term debt and deferred liabilities")
LTD = ("Other long-term debt", "other long-term debt")
P = add_print
P("Q2 FY07", "AM6", OLD, "Q2 2007 net sales of EUR 935 million")
P("Q3 FY07", "AM8", OLD, "We therefore expect that fourth quarter order unit intake will exceed third quarter bookings, and we see potential for our revenues over the first three quarters of 2008 to exceed the first three quarters of 2007",
  cash_return="ASML returned EUR 1,012 million in cash to its shareholders on October 4, as part of the capital restructuring announced on May 31.")
P("Q4 FY07", "AM9", OLD, "Within the current sentiment of global economic weakness, underlined by an overall 2008 semiconductor capital investment slowdown forecast by some analysts and customers, ASML is still well positioned for robust revenues in the first half of this year.",
  cash_return="We will complete the announced share buyback program for 14 million shares.",
  note=need("AM9", "including income of EUR 35 million from a net tax benefit from the settlement of several tax contingencies"))
P("Q1 FY08", "AM12", LTD, "We booked 26 systems during the quarter, reflecting on the one hand a sustained demand from Logic customers and on the other the delayed ramps of two new Flash memory fabs and of one DRAM fab extension.",
  cash_return="We also concluded our latest share buyback program")
P("Q2 FY08", "AM13", LTD, "As anticipated, our second quarter bookings increased to 33 systems, versus 26 in the first quarter, with a high average selling price of EUR 19.2 million.",
  cash_return="ASML reiterates that it is committed to continue returning cash in excess of our strategic target level of cash and cash equivalents of between EUR 1.0 billion and EUR 1.5 billion.",
  note=need("AM13", "ASML posted non-recurring tax income of approximately EUR 70 million, leading to a net tax benefit of EUR 34.7 million in the second quarter."))
P("Q3 FY08", "AM14", LTD, "The current economic turmoil and the reassessment by some of our customers of their investments and strategic alliances make it difficult for us to guide on short term bookings or give a mid term sales forecast.")
P("Q4 FY08", "AM16", ("Long-term debt", "long-term debt"), "Low fourth quarter bookings of 13 units were the result of a virtual freeze in capital expenditure by most customers, due to declining utilization rates and the inability of some customers to finance their technology transition plans.",
  note=need("AM16", "including restructuring and impairment charges of EUR 138 million. Excluding the effect of these fourth quarter charges net of taxes, ASML would have booked net income of EUR 11 million or 2.3 percent of net sales"),
  adj={"gm": 35.5, "om": 0.5, "what": "restructuring and impairment charges of €138 million",
       "quotes": [("Excluding restructuring and impairment charges gross margin would have been 35.5 percent.", "t"), ("Operating margin of 0.5% before restructuring, - 27.4 % after charges", "p")]})
P("Q1 FY09", "AM18", ("Long-term debt", "long-term debt"), "As expected, semiconductor equipment demand collapsed in the first quarter of 2009 as customers went through inventory corrections and production capacity adjustments")
P("Q2 FY09", "AM19", ("Long-term debt", "long-term debt"), "We booked a net of 15 systems worth EUR 394 million in the second quarter, signaling a return to a more typical rate of technology transition investments")
P("Q3 FY09", "AM21", ("Long-term debt", "long-term debt"), "We booked 35 systems worth EUR 777 million in the third quarter, nearly twice the level booked in the second quarter; this level reflects accelerated technology investments in the DRAM memory and Foundry segments after a nine month period of very low capital spending")
PQ = {p["quarter"]: p for p in PR}

# ── the full years a Q4 release gives, and the vintages ──
FY = {}
for y, sid in ((2007, "AM9"), (2008, "AM16")):
    k4 = lambda lab, kind="k": row(sid, lab, 4, kind)[2:4]
    s_, gp_, oi_, pt_, tx_ = (k4(x) for x in ("Total net sales", "Gross profit on sales", r"Income(?: \(loss\))? from operations", r"Income(?: \(loss\))? from operations before income taxes", r"Provision for income taxes|\(Provision for\) benefit from income taxes"))
    e_, sh_ = k4(r"Diluted net income(?: \(loss\))? per ordinary share", "eps"), k4("Diluted")
    v = F5["AM10" if y == 2007 else "AM17"]
    assert v["revenue"][4] == s_[1] and v["gp"][4] == gp_[1] and v["oi"][4] == oi_[1], (y, "release against 20-F")
    note = {2007: "FY2007 as released on 2008-01-16", 2008: "FY2008 as released on 2009-01-15, its restructuring and impairment charges of €138 million left in: no figure for the year without them is given"}[y]
    FY[y] = {"fy": y, "fy_label": f"FY{y % 100:02d}", "eps_normalized": e_[1], "revenue_eur_b": round(s_[1] / 1e6, 6), "diluted_shares_m": round(sh_[1] / 1000, 3), "normalization_note": note,
             "op_margin": round(oi_[1] / s_[1] * 100, 2), "op_margin_note": f"FY{y % 100:02d}, {sid}", "pretax_margin": round(pt_[1] / s_[1] * 100, 2), "pretax_margin_note": f"FY{y % 100:02d}, {sid}",
             "gross_margin": round(gp_[1] / s_[1] * 100, 2), "sales_growth": r1(pct(*s_)), "tax_rate": round(-tx_[1] / pt_[1], 4), "tax_note": f"FY{y % 100:02d} income taxes over pre-tax income" + (" (a net benefit)" if tx_[1] > 0 else "")}
    PQ[f"Q4 FY{y % 100:02d}"]["fy_actual"] = FY[y]
# the quarters add to the years
assert abs(sum(OWN[f"Q{q} FY08"]["sales"] for q in range(1, 5)) - F5["AM17"]["revenue"][4]) <= 2
assert sum(p["raw"]["sales_prior_k"] for p in PR if p["fy"] == 2008) in range(F5["AM17"]["revenue"][3] - 3, F5["AM17"]["revenue"][3] + 4)

LOSS03 = "a loss: €(0.33) a diluted share, €(0.26) from continuing operations"
WHY = {"AM5": "Any Future Downturns", "AM10": "Any Future Downturns", "AM17": "Any Downturn"}
VINT = []
REG = {"AM5": (("Korea", "Taiwan", "Rest of Asia", "Europe", "United States"), "2005", "2006"), "AM10": (("Korea", "Taiwan", "Rest of Asia", "Europe", "United States"), "2006", "2007"),
       "AM17": (("Japan", "Korea", "Singapore", "Taiwan", "Rest of Asia", "Europe", "United States"), "20071", "2008")}
for y, sid, div, dnote, cash in (
        (2006, "AM5", 0.0, "no dividend", "In case our net cash exceeds EUR 1 billion and there are no alternative investment opportunities, we intend to return excess cash to our shareholders."),
        (2007, "AM10", 0.0, "no dividend", "Should cash and cash equivalents exceed this target and there are no investment opportunities that we wish to pursue, we intend to return excess cash to our shareholders, which may be in the form of share buybacks, capital distributions or dividends."),
        (2008, "AM17", 0.20, "proposed for 2008", "A proposal will be submitted to the Annual General Meeting of Shareholders on March 26, 2009 to declare a dividend for 2008 of EUR 0.20 per ordinary share of EUR 0.09.")):
    f, L = F5[sid], LINES[(sid, "t")]
    yrs = list(range(y - 4, y + 1))
    eps = row(sid, r"Diluted net income(?: \(loss\))? per ordinary share", 5, "eps", "t")
    sh = row(sid, "Diluted", 5, "k", "t")
    pt = row(sid, r"Income(?: \(loss\))? from (?:continuing )?operations before income taxes", 5, "k", "t")
    tx = row(sid, r"\(Provision for\) benefit from income taxes", 5, "k", "t")
    cfo = row(sid, "Net cash provided by operating activities from continuing operations|Net cash provided by continuing operating activities", 3, "k", "t")
    cfo = row(sid, "Net cash provided by operating activities from total operations|Net cash provided by operating activities", 3, "k", "t")[2]
    cx = row(sid, "Purchases of property, plant and equipment", 5, "k", "t")[4]
    keep = [i for i, z in enumerate(yrs) if z >= 2004]
    names, y0l, y1l = REG[sid]
    st = next(i for i, x in enumerate(L) if "attributed to the geographic location in which the customers" in x)

    def region(yl):
        i = next(j for j in range(st, len(L)) if L[j] == yl)
        out = {}
        for x in L[i + 1:i + 9]:
            c = x.split(" | ")
            if len(c) >= 2:
                out[c[0]] = int(c[1].replace(",", ""))
                check(sid, x)
            if c[0] == "Total":
                break
        return out
    r0, r1_ = region(y0l), region(y1l)
    assert sum(r1_[z] for z in names) == r1_["Total"] == f["revenue"][4] and sum(r0[z] for z in names) == r0["Total"] == f["revenue"][3], (sid, r0, r1_)
    groups = [[z, round(r1_[z] / 1e6, 6), r1(pct(r0[z], r1_[z]))] for z in sorted(names, key=lambda z: -r1_[z])]
    lead = need(sid, "one of the world’s leading providers of advanced technology systems for the semiconductor industry")
    cyc = need(sid, "The Semiconductor Industry is Highly Cyclical and We May Be Adversely Affected by " + WHY[sid])
    cyc2 = need(sid, "As a supplier to the global semiconductor industry, we are subject to the industry’s business cycles, the timing, duration and volatility of which are difficult to predict.")
    few = need(sid, "A High Percentage of Net Sales Is Derived from a Few Customers")
    if y == 2008:
        norm_ = "U.S. GAAP diluted EPS; FY06 and FY07 as restated for award credits (FY07 also for a tax correction); FY08 with its restructuring and impairment charges of €138 million: no figure for the year without them is given"
        need(sid, "The comparative figures for the years 2007 and 2006 have been adjusted to reflect this change in accounting policy.")
    else:
        norm_ = "U.S. GAAP diluted EPS as reported"
    pay = {0.0: need(sid, "We have no current intention to pay dividends on our ordinary shares.") if y == 2006 else need(sid, "We have historically not paid dividends on our ordinary shares.") if y == 2007 else None}.get(div)
    VINT.append({
        "published": PUB[sid], "sources": [sid], "fy_label": f"FY{y % 100:02d}", "company": "ASML Holding N.V.", "exchange": "Euronext Amsterdam", "symbol": "ASML",
        "business_line": "lithography systems for makers of integrated circuits", "kind": "CYCLICAL",
        "why": f"The FY{y} 20-F calls ASML '{lead}' and names as a risk: '{cyc}'; '{cyc2}' It adds: '{few}'",
        "eps_normalized": {str(yrs[i]): eps[i] for i in keep}, "eps_excluded": {}, "eps_first_excluded": {"2003": LOSS03},
        "revenue_eur_b": {str(yrs[i]): round(f["revenue"][i] / 1e6, 6) for i in keep}, "diluted_shares_m": {str(yrs[i]): round(sh[i] / 1000, 3) for i in keep},
        "pe_window_start": "2004-01-01", "normalization": norm_,
        "prev_fy_op_margin": round(f["oi"][4] / f["revenue"][4] * 100, 2), "prev_fy_op_margin_note": f"FY{y % 100:02d}, {sid}",
        "prev_fy_pretax_margin": round(pt[4] / f["revenue"][4] * 100, 2), "prev_fy_pretax_margin_note": f"FY{y % 100:02d}, {sid}",
        "prev_fy_gross_margin": round(f["gp"][4] / f["revenue"][4] * 100, 2), "prev_fy_sales_growth": r1(pct(f["revenue"][3], f["revenue"][4])),
        "tax_rate": round(-tx[4] / pt[4], 4), "tax_note": f"FY{y % 100:02d} income taxes over pre-tax income" + (" (a net benefit)" if tx[4] > 0 else "") + f", {sid}",
        "margin_signal_name": "Operating margin change", "groups": groups, "groups_basis": f"FY{y % 100:02d} net sales by customer location",
        "fcf_label": f"FY{y % 100:02d}", "fcf_b": round((cfo + cx) / 1e6, 4), "fcf_note": f"operating cash flow €{cfo / 1000:,.1f}M less property, plant and equipment €{-cx / 1000:,.1f}M",
        "dividend_annual": div, "dividend_note": f"{dnote} ({sid})" if div else f"the FY{y} 20-F: '{pay}'", "cash_return_text": need(sid, cash)})
assert VINT[0]["eps_normalized"] == {"2004": 0.49, "2005": 0.64, "2006": 1.27} and VINT[1]["eps_normalized"]["2007"] == 1.44
assert VINT[2]["eps_normalized"] == {"2004": 0.49, "2005": 0.64, "2006": 1.26, "2007": 1.41, "2008": 0.74} and FY[2008]["eps_normalized"] == 0.74
assert row("AM5", r"Diluted net income(?: \(loss\))? per ordinary share", 2, "eps", "t") == [-0.44, -0.33]

# ── outlooks: next-quarter net sales as a level against the year-ago quarter (the NVDA rule), the year's net sales as a growth rate, or words ──
GUIDES = []
S5 = {s: row(s, "Total net sales", 5, "m", after="ASML — Quarterly Summary U.S. GAAP Consolidated Statements of Operations") for s in ("AM14", "AM16", "AM18", "AM19", "AM21")}


def guide(sid, quarter, quote, display=None, level=None, prior=None, fy_growth=None, bound=False, doc=None):
    g = {"published": PUB[sid], "source": sid, "doc": doc or f"release of {PUB[sid]}", "quarter": quarter, "fy": 2000 + int(quarter[-2:]), "quote": need(sid, quote), "display": need(sid, display) if display else None}
    if level:
        p, lab = S5[prior][1], f"Q{quarter[1]} FY{int(quarter[-2:]) - 1:02d}"
        g.update(level_m=level, prior_sales_m=p, prior_source=prior, prior_label=lab, yoy_pct=[r1(pct(p, x)) for x in level])
    if fy_growth:
        g["fy_growth_pct"] = fy_growth
    if bound:
        g["bound"] = True
    GUIDES.append(g)


guide("AM8", "Q4 FY07", "The company plans to ship 55 systems in Q4 2007 with an average selling price of EUR 16.9 million for new systems and an average selling price for all systems of EUR 15.0 million.",
      "The company expects a gross margin in Q4 2007 from 40 to 41 percent")
guide("AM9", "Q1 FY08", "ASML expects to ship 50 systems in Q1 2008 with an average selling price of EUR 18.9 million for new systems and an average selling price for all systems of EUR 16.3 million.",
      "We expect a gross profit margin in Q1 2008 of between 40 to 41 percent")
guide("AM12", "Q2 FY08", "This brings our estimate for full year 2008 net sales down by about 10% as compared with the record sales achieved in 2007.",
      "The company expects to ship 42 systems in Q2 2008 with an average selling price of EUR 21.2 million for new systems and an average selling price for all systems of EUR 17.0 million. The company expects a gross margin in Q2 2008 of approximately 40 percent",
      fy_growth=[-10, -10])
need("AM13", "Although this level of orders is in line with our earlier expectation of a full year 2008 net sales decrease of about 10 percent versus 2007")
guide("AM13", "Q3 FY08", "In that case, our 2008 net sales may potentially drop by as much as 20 percent versus 2007.",
      "The company expects to ship 37 systems in Q3 2008 with an average selling price of EUR 22.7 million for new systems and an average selling price for all systems of EUR 15.6 million. The company expects a gross margin in Q3 2008 of approximately 38 percent",
      fy_growth=[-20, -10])
guide("AM14", "Q4 FY08", "As previously guided, ASML’s 2008 full year net sales will decline around 20 percent",
      "the company expects to ship 26 systems in Q4 2008 with an average selling price of EUR 20.6 million for new systems and an average selling price for all systems of EUR 16.5 million",
      fy_growth=[-20, -20])
guide("AM15", "Q4 FY08", "ASML expects sales in the fourth quarter of 2008 to be between EUR 450 million and EUR 500 million, compared with guidance issued on October 15 for sales of around EUR 530 million.",
      "We currently anticipate that sales in the first quarter of 2009 will be between EUR 180 million and EUR 250 million.", level=[450, 500], prior="AM14")
guide("AM16", "Q1 FY09", "ASML expects Q1 2009 net sales between EUR 180 million to EUR 200 million, and gross margin in Q1 2009 of about 8 percent.", level=[180, 200], prior="AM16")
guide("AM18", "Q2 FY09", "ASML expects Q2 2009 net sales between EUR 210 million and EUR 230 million, and gross margin in Q2 2009 of about 9 percent.",
      "We estimate a normalized pattern of technology transitions to yield between EUR 400 million and EUR 500 million quarterly sales for ASML and, in view of the current technology transition activities by our customers, we expect to reach this level some time during the 2009 second half.",
      level=[210, 230], prior="AM18")
guide("AM19", "Q3 FY09", "ASML expects Q3 2009 net sales of around EUR 450 million and gross margin in Q3 2009 of about 30 percent.",
      "We expect this pattern of technology transitions to result in minimum quarterly net sales of between EUR 400 million and EUR 500 million on average for the next quarters", level=[450, 450], prior="AM19")
guide("AM20", "Q3 FY09", "This will translate into Q3 and Q4 2009 net sales of above EUR 500 million each and Q3 2009 bookings significantly above that level.",
      "Previous guidance issued on July 15 was for Q3 2009 net sales of around EUR 450 million.", bound=True)
guide("AM21", "Q4 FY09", "ASML expects Q4 2009 net sales of around EUR 550 million and gross margin in Q4 2009 of about 37 percent.",
      "ASML’s Q3 order intake, and that of Q4 which we expect to be at least of similar value, is for deliveries in the first half of 2010 and will translate into significant sales growth versus Q3 levels.", level=[550, 550], prior="AM21")
need("AM15", "ASML will take impairment charges on certain inventories and assets.")

DIV = [{"published": PUB["AM11"], "source": "AM11", "annual": 0.25, "note": f"the release of {PUB['AM11']}: '{need('AM11', 'its intent to initiate dividend payments, starting with a pay-out proposal of EUR 0.25 per ordinary share over 2007')}'"},
       {"published": PUB["AM16"], "source": "AM16", "annual": 0.20, "note": f"the release of {PUB['AM16']}: '{need('AM16', 'ASML will submit a proposal to the 2009 General Meeting of Shareholders to declare a dividend of EUR 0.20 per share')}'"}]
NOTES = [{"published": PUB["AM15"], "source": "AM15", "topic": "action", "text": "'" + need("AM15", "During the period Q4 2008 to Q2 2009, we will reduce our total workforce by more than 10 percent") + "'; '"
          + need("AM15", "The costs associated with the above measures are expected to be between EUR 120 million and EUR 150 million, and the majority will be incurred in the fourth quarter of 2008.") + "'"}]
EXCHANGE = {"published": PUB["AM7"], "source": "AM7", "effective": "2007-10-01", "ratio": [8, 9], "quote": need("AM7", "the record date of the repayment of EUR 2.04 per ordinary share and the consolidation of all outstanding ordinary shares (the reverse stock split) is now unconditionally set for September 28, 2007."),
            "eps_restated": False}
need("AM10", "The third amendment involved a reduction in stock, whereby 9 ordinary shares with a nominal value of EUR 0.08 each were consolidated into 8 ordinary shares with a nominal value of EUR 0.09 each.")
need("AM10", "which in substance constitute a synthetic share buyback, EUR 1,012 million was repaid to our shareholders and the outstanding number of ordinary shares was reduced by 55,093,409 shares or 11 percent")
# the one-off test, year by year, EUR millions (before tax unless said): reported net income against the listed items
ONE_OFF = {"2004": {"net_income": 235.5, "items": {"restructuring credit": 5.9, "reversal of restructuring charges in cost of sales": 3}, "source": "AM3"},
           "2005": {"net_income": 311.5, "items": {}, "source": "AM4"},
           "2006": {"net_income": 624.7, "items": {}, "source": "AM9", "quote": need("AM9", "No unusual income or expenses were recorded in 2006.")},
           "2007": {"net_income": 687.8, "items": {"net tax benefit from settled contingencies": 35, "in-process research and development of Brion": -23.1}, "source": "AM9",
                    "quote": need("AM9", "as well as a one-off charge of EUR 23 million in relation to the acquisition of Brion Technologies, Inc. in the first quarter.")},
           "2008": {"net_income": 322.4, "items": {"restructuring and impairment charges, after tax (11 less a loss of 88)": -99, "non-recurring tax income": 70}, "source": "AM16"}}
need("AM3", "2 Includes reversal of restructuring charges of EUR 3 million.")
for y, o in ONE_OFF.items():
    clean = o["net_income"] - sum(o["items"].values())
    o["net_income_without"] = r1(clean)
    assert o["net_income"] > 0.5 * clean and o["net_income"] < 2 * clean, (y, "fails the one-off test")
    o["verdict"] = "kept"
FACTS = {
    "_doc": "Dated facts for the ASML retrospectives (ASML Holding N.V., Euronext Amsterdam). Generated by retro/generators/asml/gen_asml.py from the filings: do not edit by hand (retro/README.md, 'ASML'). Later ranges append.",
    "ticker": "ASML", "company": "ASML Holding N.V.", "currency": "EUR", "listed_on": "1998-07-20 (first day of the price series)", "sources": SOURCES, "sixk_accepted": SIXK, "rule_t": RT,
    "history_vintages": VINT, "prints": PR, "guides": GUIDES, "notes": NOTES, "dividends": DIV, "events": [], "company_names": [], "share_exchanges": [EXCHANGE], "price_series_fix": FIX,
    "one_off_tests": ONE_OFF, "fiscal_calendar": "the calendar year; the quarters end on a Sunday near the calendar quarter's end",
    "price_basis": {"text": "closes as traded: the vendor's series with the factors of every exchange of shares after the day undone, that of 2007-10-01 included; high and low closes as the 20-Fs print them", "high_low": PROOF, "single_closes": SINGLE}}
out = json.dumps(FACTS, ensure_ascii=False, indent=1) + "\n"
with open(os.path.join(DIR, "checklist_asml.json"), "w", encoding="utf-8") as fh:
    json.dump(CHECK, fh, ensure_ascii=False, indent=1)
if "--check" in sys.argv:
    same = open(OUT, encoding="utf-8").read() == out
    print("fact sheet", "unchanged" if same else "DIFFERS")
    sys.exit(not same)
with open(OUT, "w", encoding="utf-8") as fh:
    fh.write(out)
print(f"{len(SOURCES)} sources, {len(VINT)} vintages, {len(PR)} prints, {len(GUIDES)} outlooks, {sum(map(len, CHECK.values()))} strings on the checklist")
