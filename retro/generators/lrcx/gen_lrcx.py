#!/usr/bin/env python3
"""
Generate retro/facts/LRCX.json (Lam Research Corporation, Nasdaq: LRCX, CIK 707549) from the company's SEC filings (retro/README.md, "LRCX").

    python3 retro/tools/edgar.py index 707549 DIR
    python3 retro/tools/edgar.py fetch 707549 DIR --from 1996-01-01 --to 2009-12-31 --forms 10-K 10-K405 10-K/A 10-K405/A
    python3 retro/tools/edgar.py fetch 707549 DIR --from 2006-07-01 --to 2010-02-28 --forms 8-K 8-K/A 10-Q "NT 10-K" "NT 10-Q"
    python3 -I retro/generators/lrcx/gen_lrcx.py DIR        # -> retro/facts/LRCX.json, DIR/checklist.json (--check compares only)
    python3 -I retro/tools/verbatim.py DIR/checklist.json

Every figure is read by its row label from its own filing (nums()), in $ thousands as printed, and every quotation is asserted word for word. The
generator asserts: revenue less cost lines and margins agree with the printed percentages; each year-ago and prior-quarter column equals that
quarter's own release or report; the quarters add to the year; regions add to revenue; each full year agrees between the release and the 10-K after
it; the company's 'ongoing' operating income bridges to the reported one item by item; and the quarterly price ranges of the 10-Ks agree with Yahoo's.

Dates. A filing counts from its EDGAR acceptance (UTC, converted to ET): before the 16:00 close, that day; after it, the next trading day. EDGAR
gives no time before May 2002.

Prices. Yahoo's series is adjusted for every split it books. prices() undoes the ones after a day, so the comparison is with the price as traded.
The split of 2000-03-17 (3-for-1) precedes every per-share figure in the sheet: the history starts with FY2004.

Extending: append the later filings to SRC, PRINTS, REVISIONS, GUIDES, NOTES and the vintages, and keep every earlier entry as it is. A sentence in a
vintage or a print may speak only of filings public on its own date.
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

OUT = os.path.join(ROOT, "retro", "facts", "LRCX.json")
DIR = sys.argv[1]
ET = ZoneInfo("America/New_York")
ACC = {r[3]: r for r in json.load(open(os.path.join(DIR, "allrows.json")))}
norm = lambda s: re.sub(r"\s+", " ", s.replace("\xad", "")).strip()

# ── sources: accession, folder, document pattern, title, what it supports ──
TK, TQ, REL, K8 = ("tenk", "10-K*__*"), ("tenq", "10-Q__*"), ("eightk", "EX-99.1__*"), ("eightk", "8-K__*")
SRC = {
    "LR1": ("0001012870-97-001869", ("tenk", "EX-13.1__*"), "FY1997 Form 10-K405, annual report exhibit", "rule T: FY1997 year-end inventories"),
    "LR2": ("0000891618-98-004288", TK, "FY1998 Form 10-K405", "rule T: FY1997 operating expenses, FY1998 inventories"),
    "LR3": ("0000891618-99-004328", TK, "FY1999 Form 10-K405", "rule T: FY1998 operating expenses, FY1999 inventories"),
    "LR4": ("0000707549-00-500008", TK, "FY2000 Form 10-K405", "rule T: FY1997 revenue and margins, FY1999 operating expenses, FY2000 inventories"),
    "LR5": ("0000707549-01-500016", TK, "FY2001 Form 10-K405", "rule T: FY1998 revenue and margins, FY2000 operating expenses, FY2001 inventories"),
    "LR6": ("0000707549-02-000010", TK, "FY2002 Form 10-K", "rule T: FY1999 revenue and margins, FY2001 operating expenses, FY2002 inventories"),
    "LR7": ("0000891618-03-004913", TK, "FY2003 Form 10-K", "rule T: FY2000 revenue and margins, FY2002 operating expenses, FY2003 inventories"),
    "LR8": ("0000950134-04-013455", TK, "FY2004 Form 10-K", "rule T: FY2001 revenue and margins, FY2003 operating expenses, FY2004 inventories"),
    "LR9": ("0000891618-05-000627", TK, "FY2005 Form 10-K", "rule T: FY2002 revenue and margins, FY2004 operating expenses, FY2005 inventories"),
    "LR10": ("0000950134-06-016366", TK, "FY2006 Form 10-K", "the FY2006 history vintage; rule T: FY2003-FY2006; the business, industry and dividend sentences"),
    "LR11": ("0000950134-06-018936", REL, "Q1 FY07 results (8-K)", "Q1 FY07 revenue, margins and costs"),
    "LR12": ("0000950134-07-000701", REL, "Q2 FY07 results (8-K)", "Q2 FY07 revenue, margins, costs and inventories"),
    "LR13": ("0000950134-07-008099", REL, "Q3 FY07 results (8-K)", "Q3 FY07 revenue, margins and inventories; long-term debt at March 25, 2007"),
    "LR14": ("0000950134-07-015737", REL, "Q4 FY07 selected results (8-K)", "Q4 FY07 revenue; no net income or margin given; the repurchase authorizations completed"),
    "LR15": ("0000950134-07-021127", REL, "Q1 FY08 selected results (8-K)", "the Q1 FY08 print, without net income, EPS or a balance sheet"),
    "LR16": ("0000950134-07-026092", K8, "Form 8-K of December 21, 2007 (Item 4.02)", "FY1997-FY2005 statements no longer to be relied upon"),
    "LR17": ("0000891618-08-000051", REL, "Q2 FY08 selected results (8-K)", "the Q2 FY08 print, without net income, EPS or a balance sheet"),
    "LR18": ("0000891618-08-000189", TK, "FY2007 Form 10-K", "the FY2007 history vintage, with FY2003-FY2006 as restated; the business, industry and dividend sentences"),
    "LR19": ("0000891618-08-000190", TQ, "Q1 FY08 Form 10-Q", "inventories at September 23, 2007"),
    "LR20": ("0000891618-08-000191", TQ, "Q2 FY08 Form 10-Q", "Q2 FY08 net income, EPS, shares and balance sheet"),
    "LR21": ("0000950134-08-007184", REL, "Q3 FY08 results (8-K)", "the Q3 FY08 print"),
    "LR22": ("0000950134-08-009110", TQ, "Q3 FY08 Form 10-Q", "shipments and gross margin expected for the June 2008 quarter"),
    "LR23": ("0000950134-08-013542", REL, "Q4 and full-year FY08 results (8-K)", "the Q4 FY08 print and the FY2008 figures"),
    "LR24": ("0000950134-08-015947", TK, "FY2008 Form 10-K", "the FY2008 history vintage; the business, industry and dividend sentences"),
    "LR25": ("0000891618-08-000434", REL, "Form 8-K of September 8, 2008", "the $250 million share repurchase program"),
    "LR26": ("0000950134-08-018282", REL, "Q1 FY09 results (8-K)", "the Q1 FY09 print"),
    "LR27": ("0000950134-08-022418", REL, "Form 8-K of December 19, 2008", "the revised outlook for the quarter ending December 28, 2008"),
    "LR28": ("0000950134-09-001280", REL, "Q2 FY09 results (8-K)", "the Q2 FY09 print"),
    "LR29": ("0001193125-09-084566", REL, "Q3 FY09 results (8-K)", "the Q3 FY09 print"),
    "LR30": ("0001193125-09-158188", REL, "Q4 and full-year FY09 results (8-K)", "the Q4 FY09 print and the FY2009 figures"),
    "LR31": ("0001193125-09-182356", TK, "FY2009 Form 10-K", "the FY2009 history vintage; the business, industry and dividend sentences"),
    "LR32": ("0001193125-09-211119", REL, "Q1 FY10 results (8-K)", "the Q1 FY10 print"),
}
FILE, TXT, CHECK = {}, {}, {}


def load(sid):
    if sid not in TXT:
        acc, (folder, pat) = SRC[sid][:2]
        fs = glob.glob(os.path.join(DIR, folder, acc, pat))
        rows = [f for f in fs if f.endswith(".rows.txt")]
        plain = [f for f in fs if not f.endswith((".rows.txt", ".htm", ".xfd"))]
        fs = plain or rows              # a plain-text document, or an HTML one converted by html2rows.py
        assert len(fs) == 1, (sid, fs)
        FILE[sid], TXT[sid] = fs[0], norm(open(fs[0], encoding="latin-1" if plain else "utf-8", errors="replace").read())
    return TXT[sid]


def check(sid, s):
    c = CHECK.setdefault(FILE[sid], [])
    if s not in c:
        c.append(s)
    return s


def need(sid, s):
    """The string must be in the document, word for word; it goes on the checklist."""
    assert norm(s) in load(sid), (sid, "not in the filing", s)
    return check(sid, s)


NUM = r"(?:\(\s?\$?[\d,]*\.?\d+\s?\)|-?\$?\s?-?[\d,]*\.?\d+%?|—|--)"


def num(c):
    c = c.replace("$", "").replace("%", "").replace(",", "").replace(" ", "")
    if c in ("—", "--"):
        return 0.0
    m = re.fullmatch(r"\(([\d.]+)\)", c)
    return -float(m[1]) if m else float(c)


ROWS = {}


def nums(sid, label, n, after=None, nth=0):
    """The first n numbers that follow the label directly (dots, bars and dollar signs between), at its nth place after the text 'after'."""
    t = load(sid)
    a = 0
    if after:
        m = re.search(after, t)
        assert m, (sid, "no anchor", after)
        a = m.end()
    pat = re.compile(rf"(?<![\w-])(?:{label})(?P<v>(?:[\s.|$]*{NUM}(?=[.,]?(?:[\s|]|$))){{{n}}})")
    ms = list(pat.finditer(t, a))
    assert len(ms) > nth, (sid, "no row", label, n, after)
    ROWS[(sid, label)] = check(sid, ms[nth][0].strip(" .|$"))
    return [num(x) for x in re.findall(NUM, ms[nth]["v"])]


def k(sid, label, n, after=None, nth=0):
    return [int(x) for x in nums(sid, label, n, after, nth)]


# ── prices as traded ──
def prices():
    c = retro_tool.chart("LRCX")
    q, off = c["indicators"]["quote"][0], c["meta"]["gmtoffset"]
    out = {}
    for i, t in enumerate(c["timestamp"]):
        if q["close"][i] is not None:
            d = dt.datetime.fromtimestamp(t + off, dt.timezone.utc).date().isoformat()
            f = retro_tool.split_factor(c, d)
            out[d] = tuple(q[x][i] * f for x in ("high", "low", "close"))
    return out


PX = prices()
DAYS = sorted(PX)
SOURCES = {}
for sid, (acc, doc, title, supports) in SRC.items():
    r = ACC[acc]
    if re.search(r"T0[45]:00:00", r[1]):
        day, how = r[0], "EDGAR filing date (no acceptance time before May 2002)"
    else:
        t = dt.datetime.fromisoformat(r[1].replace("Z", "+00:00")).astimezone(ET)
        day, how = t.date().isoformat(), f"accepted {t:%Y-%m-%d %H:%M} ET"
        if t.hour >= 16:
            day = min(d for d in DAYS if d > day)
            how += ", after the close: counted from the next trading day"
        else:
            how += ", before the open" if (t.hour, t.minute) < (9, 30) else ", before the close"
            assert day in PX, (sid, day, "not a trading day")
    base = f"https://www.sec.gov/Archives/edgar/data/707549/{acc.replace('-', '')}/"
    SOURCES[sid] = {"published": day, "filed": how, "title": f"Lam Research Corporation, {title} (accession {acc})",
                    "url": base + (r[4] or f"{acc}.txt"), "supports": supports}
PUB = {s: v["published"] for s, v in SOURCES.items()}
pct = lambda a, b: (b / a - 1) * 100
r1 = lambda x: round(x + 0.0, 1)
usd = lambda v: f"${v:.2f}" if v >= 0 else f"$({-v:.2f})"
mil = lambda v: f"${v / 1000:,.1f}M" if v >= 0 else f"$({-v / 1000:,.1f})M"

# ── rule T: the ten fiscal years FY1997-FY2006, each change from the latest 10-K public on 2008-01-04 that reports both years ──
FIVE = {1997: ("LR4", 5, 3), 1998: ("LR5", 5, 3), 1999: ("LR6", 5, 3), 2000: ("LR7", 5, 3), 2001: ("LR8", 5, 3), 2002: ("LR9", 5, 3),
        2003: ("LR10", 5, 3), 2004: ("LR10", 5, 2), 2005: ("LR10", 5, 1), 2006: ("LR10", 5, 0)}          # the year's column; the one before is next to it
THREE = {1997: ("LR2", 1), 1998: ("LR3", 1), 1999: ("LR4", 1), 2000: ("LR5", 1), 2001: ("LR6", 1), 2002: ("LR7", 1), 2003: ("LR8", 1),
         2004: ("LR9", 1), 2005: ("LR10", 1), 2006: ("LR10", 0)}
OWN = {y: f"LR{i}" for i, y in enumerate(range(1997, 2007), 1)}
SEL = r"(?i:item 6\. selected (?:consolidated )?financial data (?:year ended|- ?-|\(|_|=))"
RAW = {x: {} for x in ("revenue", "gross_margin", "opex_gap", "inventory_gap", "op_margin")}
REV_L, GM_L, OI_L = r"Total revenue(?: ?\(1\))?", "Gross margin", r"Operating income \(loss\)(?: ?\(2\))?"
for y in range(1997, 2007):
    s, n, j = FIVE[y]
    pair = lambda v, j=j: [v[j + 1], v[j]]
    rv, gm, oi = (pair(k(s, lab, n)) for lab in (REV_L, GM_L, OI_L))
    rows = [ROWS[(s, lab)] for lab in (REV_L, GM_L, OI_L)]
    RAW["revenue"][str(y)] = {"source": s, "revenue_k": rv, "rows": rows[:1]}
    RAW["gross_margin"][str(y)] = {"source": s, "gross_profit_k": gm, "revenue_k": rv, "rows": rows[:2]}
    RAW["op_margin"][str(y)] = {"source": s, "op_income_k": oi, "revenue_k": rv, "rows": [rows[0], rows[2]]}
    s, j = THREE[y]
    rv3 = [v for v in k(s, REV_L, 3)[j:j + 2]][::-1]
    rd, sg = (k(s, lab, 3)[j:j + 2][::-1] for lab in ("Research and development", "Selling, general and administrative"))
    assert rv3 == rv or y == 1997 or s in ("LR5",), (y, rv3, rv)
    RAW["opex_gap"][str(y)] = {"source": s, "rd_k": rd, "sga_k": sg, "revenue_k": rv3,
                               "rows": [ROWS[(s, lab)] for lab in (REV_L, "Research and development", "Selling, general and administrative")]}
    s = OWN[y]
    inv = k(s, "Inventories", 2)[::-1]
    rvo = k(s, REV_L, 2)[::-1]
    RAW["inventory_gap"][str(y)] = {"source": s, "inventory_k": inv, "revenue_k": rvo, "rows": [ROWS[(s, REV_L)], ROWS[(s, "Inventories")]]}
    # each year-end's inventories in two 10-Ks agree (the FY1997 report is before the pooled merger of August 1997)
    if y > 1998:
        assert RAW["inventory_gap"][str(y)]["inventory_k"][0] == RAW["inventory_gap"][str(y - 1)]["inventory_k"][1], y


def rt_value(kind, r):
    if kind == "revenue":
        return round(pct(*r["revenue_k"]) + 0.0, 2)
    a0, a1 = r["revenue_k"]
    if kind in ("gross_margin", "op_margin"):
        x0, x1 = r["gross_profit_k" if kind == "gross_margin" else "op_income_k"]
        return round((x1 / a1 - x0 / a0) * 10000 + 0.0, 1)
    if kind == "opex_gap":
        return round(pct(r["rd_k"][0] + r["sga_k"][0], r["rd_k"][1] + r["sga_k"][1]) - pct(a0, a1) + 0.0, 2)
    return round(pct(*r["inventory_k"]) - pct(a0, a1) + 0.0, 2)


RT = {}
for kind, (unit, lower) in {"revenue": (1, False), "gross_margin": (10, False), "opex_gap": (1, True), "inventory_gap": (1, True), "op_margin": (10, False)}.items():
    vals = {y: rt_value(kind, r) for y, r in RAW[kind].items()}
    v = sorted(vals.values())
    med = (v[4] + v[5]) / 2
    worst, best = (v[-1], v[0]) if lower else (v[0], v[-1])
    f = lambda x: math.floor(x / unit + 0.5) * unit
    RT[kind] = {"unit": unit, "lower_is_better": lower, "values": vals, "raw": RAW[kind],
                "thresholds": {"BEAR": f(2 * worst - med), "BASE": f(worst), "BULL": f(med), "XBULL": f(best)}}

# ── the prints ──
MONTHS = {"January": 1, "February": 2, "March": 3, "April": 4, "May": 5, "June": 6, "July": 7, "August": 8, "September": 9, "October": 10, "November": 11, "December": 12}
NEXT = {1: "Q2 FY{} print (the quarter ends in late December)", 2: "Q3 FY{} print (the quarter ends in late March)",
        3: "Q4 FY{} print (the quarter ends in late June)", 4: "Q1 FY{} print (the quarter ends in late September)"}
OG_OI = r"Ongoing (?:o|O)perating (?:i|I)ncome(?: \(loss\))?|Ongoing operating loss"
OG_GM = "Ongoing gross margin"
Q = {}      # each quarter's own figures, from its own release or report
# year-ago and earlier quarters: revenue, gross margin, operating income, R&D, SG&A, inventories, EPS
for q, s in {"Q1 FY07": "LR11", "Q2 FY07": "LR12", "Q3 FY07": "LR13"}.items():
    Q[q] = dict(source=s, sales=k(s, "Total revenue", 1)[0], gp=k(s, "Gross margin", 1)[0], oi=k(s, "Operating income", 1)[0],
                rd=k(s, "Research and development", 1)[0], sga=k(s, "Selling, general and administrative", 1)[0], inv=k(s, "Inventories", 1)[0],
                eps=nums(s, "Diluted", 1)[0], label=q)
    Q[q].update(gp_adj=Q[q]["gp"], oi_adj=Q[q]["oi"], eps_adj=Q[q]["eps"])
Q["Q1 FY07"]["eps_adj"] = nums("LR11", "Ongoing net income per diluted share", 1)[0]
Q["Q2 FY07"]["eps_adj"] = nums("LR12", "Ongoing net income per diluted share", 1)[0]
# the one item in operating lines of FY07's first two quarters: none (the ongoing figures there move tax and other income only)
for q, s in {"Q1 FY07": "LR11", "Q2 FY07": "LR12"}.items():
    assert not re.search(OG_OI, load(s)) and not re.search(OG_GM, load(s)), (q, "an ongoing operating figure exists")

REGION = r"(?:North America|Europe|Japan|Korea|Taiwan|Asia Pacific)"
PR = []


def regions(sid):
    """The release's table of shipments and revenue by region: the revenue shares, largest first."""
    names = [n for n in ("North America", "Europe", "Japan", "Korea", "Taiwan", "Asia Pacific") if re.search(rf"{n} \| \d+% \| \d+%", load(sid))]
    v = {n: nums(sid, n, 2, after=r"Region \| Shipments \| Revenue") for n in names}
    assert 98 <= sum(x[1] for x in v.values()) <= 102, (sid, v)
    return ", ".join(f"{n} {x[1]:.0f}%" for n, x in sorted(v.items(), key=lambda t: -t[1][1]))


def add_print(q, sid, ship, deferred, cash_quote, balance=True, ago=None, ago_src=None, note=None, quote=None):
    """One release. ship: (this quarter's shipments in $ millions, the quarter before, the sentence). ago: the year-ago quarter's label."""
    n, y = int(q[1]), 2000 + int(q[-2:])
    s = sid
    cols = 3 if ago is None else 1
    rev = k(s, "Total revenue", max(cols, 1))
    sales = rev[0]
    gp, oi = k(s, "Gross margin", 1, after="STATEMENTS OF OPERATIONS")[0], k(s, r"Operating income(?: \(loss\))?", 1, after="STATEMENTS OF OPERATIONS")[0]
    rd, sga = k(s, "Research and development", 1)[0], k(s, "Selling, general and administrative", 1)[0]
    og = re.search(OG_OI, load(s))
    items = None
    gp_adj, oi_adj = gp, oi
    A = "Reconciliation of U.S. GAAP (?:Gross Margin|Operating Income to)"
    if og:
        oi_adj = k(s, OG_OI, 1, after=A)[0]
        if re.search(A + ".*" + OG_GM, load(s)):
            gp_adj = k(s, OG_GM, 1, after=A)[0]
    me = dict(source=s, sales=sales, gp=gp, oi=oi, rd=rd, sga=sga, gp_adj=gp_adj, oi_adj=oi_adj, label=q)
    if balance:
        me.update(inv=k(s, "Inventories", 1, after="BALANCE SHEETS")[0], eps=nums(s, r"Diluted(?: net income(?: \(loss\))? per share)?", 1, after="STATEMENTS OF OPERATIONS")[0],
                  shares=k(s, "Diluted", 1, after="Number of shares used")[0], eps_adj=nums(s, r"Ongoing net (?:income|loss)(?: \(loss\))? per diluted share", 1)[0],
                  ni=k(s, r"Net income(?: \(loss\))?", 1, after="STATEMENTS OF OPERATIONS")[0])
    # the printed percentages agree
    assert abs(nums(s, "Gross margin as a percent of revenue", 1)[0] - gp / sales * 100) < 0.051, (q, "gross margin")
    assert abs(nums(s, "Operating margin as a percent of revenue", 1)[0] - oi / sales * 100) < 0.051, (q, "operating margin")
    if og:
        p = nums(s, r"Ongoing operating (?:income(?: \(loss\))?|loss|margin) as a percent of revenue", 1)[0]
        assert abs(p - oi_adj / sales * 100) < 0.051, (q, "ongoing margin", p)
    prev = Q[f"Q{(n - 2) % 4 + 1} FY{(y - (n == 1)) % 100:02d}"]
    old = Q[f"Q{n} FY{(y - 1) % 100:02d}"]
    # the release's own year-ago and prior-quarter columns equal those quarters' own releases
    if ago is None:
        assert rev[1] == prev["sales"] and rev[2] == old["sales"], (q, rev, prev["sales"], old["sales"])
        gpc, oic = k(s, "Gross margin", 3, after="STATEMENTS OF OPERATIONS"), k(s, r"Operating income(?: \(loss\))?", 3, after="STATEMENTS OF OPERATIONS")
        rdc, sgc = k(s, "Research and development", 3), k(s, "Selling, general and administrative", 3)
        if "gp" not in old:             # Q4 FY07: its own release gave revenue alone
            old.update(gp=gpc[2], oi=oic[2], gp_adj=gpc[2], oi_adj=oic[2], rd=rdc[2], sga=sgc[2],
                       eps=nums(s, "Diluted net income per share", 3)[2], inv=k(s, "Inventories", 3, after="BALANCE SHEETS")[2], fig_source=s)
        assert gpc[1:] == [prev["gp"], old["gp"]] and oic[1:] == [prev["oi"], old["oi"]], (q, gpc, oic)
        rd0, sga0 = rdc[2], sgc[2]      # the year-ago column of this release (SG&A of June 2008 moved $710K to the 409A line in July 2009)
    else:
        rd0, sga0 = old["rd"], old["sga"]
    raw = dict(sales_k=sales, sales_prior_k=old["sales"], sales_prev_q_k=prev["sales"], gross_profit_k=gp, gross_profit_prior_k=old["gp"],
               gross_adj_k=gp_adj, gross_adj_prior_k=old["gp_adj"], op_income_k=oi, op_income_prior_k=old["oi"], op_adj_k=oi_adj, op_adj_prior_k=old["oi_adj"],
               rd_k=rd, rd_prior_k=rd0, sga_k=sga, sga_prior_k=sga0, inventory_k=me.get("inv"), inventory_prior_k=old["inv"] if me.get("inv") else None)
    Q[q] = me
    extra = []
    for x in (old["source"], old.get("fig_source"), old.get("inv_source") if me.get("inv") else None, old.get("eps_source") if me.get("inv") else None):
        if x and x != s and x not in extra:
            extra.append(x)
    sh = f"shipments {ship[0]} against {ship[1]} the quarter before" if ship else "shipments given by region only"
    for x in (ship or ())[2:]:
        need(s, x)
    need(s, cash_quote)
    cash = "cash, short-term investments and restricted cash and investments of " + re.search(r"\$[\d.,]+ [bm]illion", cash_quote)[0]
    d = need(s, deferred)
    p = {"quarter": q, "fy": y, "q": n, "published": PUB[s], "source": s, "release": None, "release_time": None, "period_end": None, "raw": raw,
         "extra_sources": extra}
    fill(p, me, old)
    p.update(diluted_shares_m=round(me["shares"] / 1000, 3) if "shares" in me else None, shares_note=None, cash_text=cash, activity_note=f"{sh}; revenue by region: {regions(s)}; '{d}'",
             next_print=NEXT[n].format(f"{(y + (n == 4)) % 100:02d}"), cash_return_text=None, note=note, outlook=need(s, quote) if quote else None)
    PR.append(p)
    return p


def fill(p, me, old):
    """The derived fields of a print (the builder re-derives them)."""
    r = p["raw"]
    m = lambda x, y_: x / y_ * 100
    ox, ox0 = r["rd_k"] + r["sga_k"], r["rd_prior_k"] + r["sga_prior_k"]
    gm, gm0, om, om0 = m(r["gross_adj_k"], r["sales_k"]), m(r["gross_adj_prior_k"], r["sales_prior_k"]), m(r["op_adj_k"], r["sales_k"]), m(r["op_adj_prior_k"], r["sales_prior_k"])
    p.update(sales_b=round(r["sales_k"] / 1e6, 4), sales_pct=r1(pct(r["sales_prior_k"], r["sales_k"])), seq_pct=r1(pct(r["sales_prev_q_k"], r["sales_k"])),
             gross_margin=round(gm + 0.0, 2), gross_margin_bp=r1((gm - gm0) * 100), op_margin=round(om + 0.0, 2), op_margin_bp=r1((om - om0) * 100),
             opex_pct=r1(pct(ox0, ox)), opex_gap_pp=r1(pct(ox0, ox) - pct(r["sales_prior_k"], r["sales_k"])))
    if r["inventory_k"] is not None:
        p.update(inventory_b=round(r["inventory_k"] / 1e6, 4), inventory_pct=r1(pct(r["inventory_prior_k"], r["inventory_k"])),
                 inventory_gap_pp=r1(pct(r["inventory_prior_k"], r["inventory_k"]) - pct(r["sales_prior_k"], r["sales_k"])),
                 inventory_note=f"inventories {mil(r['inventory_k'])} against {mil(r['inventory_prior_k'])} a year earlier")
    else:
        p.update(inventory_b=None, inventory_pct=None, inventory_gap_pp=None, inventory_note="no balance sheet in the release, so no inventories")
    if "eps" in me:
        p.update(eps_q=me["eps_adj"], eps_gaap=me["eps"], eps_q_prior=old.get("eps_adj", old["eps"]), eps_gaap_prior=old["eps"])
        o = "" if p["eps_q_prior"] == old["eps"] else f" ({usd(old['eps'])} under U.S. GAAP)"
        p["eps_note"] = (f"diluted EPS {usd(me['eps'])} under U.S. GAAP" + (f", {usd(me['eps_adj'])} ongoing" if me["eps_adj"] != me["eps"] else "")
                         + f", against {usd(p['eps_q_prior'])}{o} a year earlier")
    else:
        p.update(eps_q=None, eps_gaap=None, eps_q_prior=old["eps"], eps_gaap_prior=old["eps"], eps_note=f"no net income or EPS in the release ({usd(old['eps'])} a year earlier)")
    same = r["gross_adj_k"] == r["gross_profit_k"] and r["op_adj_k"] == r["op_income_k"]
    p["margin_note"] = ("margins as reported under U.S. GAAP" if same else
                        f"margins are the company's 'ongoing' ones, before the items it lists; under U.S. GAAP gross margin {m(r['gross_profit_k'], r['sales_k']):.1f}% and operating margin {m(r['op_income_k'], r['sales_k']):.1f}%")
    if not (r["op_adj_prior_k"] == r["op_income_prior_k"] and r["gross_adj_prior_k"] == r["gross_profit_prior_k"]):
        p["margin_note"] += ", the year-ago quarter on the company's 'ongoing' basis too"
    p["sales_note"] = f"{mil(r['sales_k'])} against {mil(r['sales_prior_k'])} a year earlier and {mil(r['sales_prev_q_k'])} the quarter before"


# Q4 FY07: "selected financial results": revenue and shipments, no margin, net income or EPS (the option review)
r0 = [x * 1000 for x in nums("LR14", r"Revenue for the period was", 1)]
need("LR14", "Revenue for the period was $678.5 million compared to revenue of $650.3 million for the March 2007 quarter")
Q["Q4 FY07"] = dict(source="LR14", sales=int(r0[0]), label="Q4 FY07")      # to $0.1M; the exact figure first appears in the FY2007 10-K
Q["Q4 FY06"] = dict(source="LR10", sales=k("LR10", "Total revenue", 4, after="QUARTERLY FISCAL (?:YEAR )?2006")[0])
assert Q["Q4 FY07"]["sales"] == 678500
PR.append({"quarter": "Q4 FY07", "fy": 2007, "q": 4, "published": PUB["LR14"], "source": "LR14", "release": None, "release_time": None, "period_end": None,
           "selected_only": True, "sales_b": 0.6785, "sales_pct": r1(pct(Q["Q4 FY06"]["sales"], 678500)),
           "raw": {"sales_k": 678500, "sales_prior_k": Q["Q4 FY06"]["sales"]}, "extra_sources": ["LR10"],
           "sales_note": need("LR14", "Shipments for the June 2007 quarter were approximately $694 million")})

done_ = need("LR14", "The Company repurchased approximately $768 million of its common stock during the quarter resulting in the completion of the Company’s currently available repurchase authorizations")
debt0 = k("LR13", "Long-term debt", 1)[0]
MORE = "Because the review has not been completed and because the Company’s auditors have not yet completed their review, the Company is only able to provide preliminary results"
for q, s, ship, dfr, cash in (
        ("Q1 FY08", "LR15", ("$621M", "$694M", "Shipments for the September 2007 quarter were approximately $621 million compared to June 2007 quarter shipments of approximately $694 million"),
         "deferred revenue was $225.6 million", "Cash and cash equivalents, short-term investments and restricted cash and investments balances were $1.3 billion at the end of September"),
        ("Q2 FY08", "LR17", ("$593M", "$621M", "Shipments for the December 2007 quarter were approximately $593 million compared to September 2007 quarter shipments of approximately $621 million"),
         "deferred revenue was $229.6 million", "Cash and cash equivalents, short-term investments and restricted cash and investments balances were $1.3 billion at the end of December")):
    p = add_print(q, s, ship, dfr, cash, balance=False, ago=True)
    out_ = nums(s, "Total shares outstanding as of (?:September|December) 23, 2007 were", 1)[0]
    p.update(diluted_shares_m=round(out_ / 1e6, 3), shares_note="shares outstanding (the release gives no diluted count)",
             debt_note=f"long-term debt {mil(debt0)} at March 25, 2007, the last balance sheet filed", note=f"'{need(s, MORE)}'",
             cash_return_text=f"no dividend ('We currently have no plans to declare or pay cash dividends', FY2006 10-K); share repurchases ended with 'the completion of the Company’s currently available repurchase authorizations' (Q4 FY07 release)")
    p["extra_sources"] += ["LR13", "LR14"]
Q["Q1 FY08"].update(inv=k("LR19", "Inventories", 1)[0], eps=nums("LR19", "Diluted", 1)[0], inv_source="LR19", eps_source="LR19")
Q["Q2 FY08"].update(inv=k("LR20", "Inventories", 1)[0], eps=nums("LR20", "Diluted net income per share", 1)[0], inv_source="LR20", eps_source="LR20", shares=k("LR20", "Diluted", 1, after="Number of shares used")[0])
Q["Q2 FY08"]["eps_adj"] = nums("LR21", "Ongoing net income per diluted share", 2)[1]      # first printed in the Q3 FY08 release
for q, s in (("Q1 FY08", "LR19"), ("Q2 FY08", "LR20")):      # the reports confirm the preliminary figures
    assert [k(s, x, 1)[0] for x in ("Total revenue", "Gross margin", "Research and development", "Selling, general and administrative", "Operating income")] == \
        [Q[q][x] for x in ("sales", "gp", "rd", "sga", "oi")], (q, "the 10-Q differs from the release")
# the Q2 FY08 10-Q: net income, EPS, diluted shares and the balance sheet, from its own day
p2 = PR[-1]
rev_ = {"published": PUB["LR20"], "quarter": "Q2 FY08", "source": "LR20"}
tmp = {**p2, "raw": {**p2["raw"], "inventory_k": Q["Q2 FY08"]["inv"], "inventory_prior_k": Q["Q2 FY07"]["inv"]}}
fill(tmp, {**Q["Q2 FY08"], "eps_adj": Q["Q2 FY08"]["eps"]}, {**Q["Q2 FY07"]})
cash2 = [k("LR20", x, 1)[0] for x in ("Cash and cash equivalents", "Short-term investments", "Restricted cash and investments")]
ltd2 = k("LR20", "Long-term debt", 1)[0]
rev_.update({x: tmp[x] for x in ("raw", "inventory_b", "inventory_pct", "inventory_gap_pp", "inventory_note", "eps_q", "eps_gaap", "eps_q_prior", "eps_gaap_prior", "eps_note")},
            diluted_shares_m=round(Q["Q2 FY08"]["shares"] / 1000, 3), shares_note=None, debt_note=f"long-term debt {mil(ltd2)} at December 23, 2007",
            cash_text=f"cash, short-term investments and restricted cash and investments of {mil(sum(cash2))}",
            note="the quarter's net income, EPS and balance sheet are from its 10-Q; its revenue and margins are those of the release", cash_return_text=None)
REVISIONS = [rev_]
Q["Q4 FY07"]["sales"] = k("LR18", "Total revenue", 4, after="QUARTERLY FISCAL (?:YEAR )?2007")[0]
assert abs(Q["Q4 FY07"]["sales"] - 678500) <= 50

J = lambda a, b: f"Shipments for the {a[0]} quarter were ${a[1]} million compared to ${b[1]} million during the {b[0]} quarter"
CB = "Cash and cash equivalents, short-term investments and restricted cash and investments balances "
p3 = add_print("Q3 FY08", "LR21", None, "Deferred revenue and deferred profit balances were $270.1 million and $162.1 million, respectively",
          CB + "were $1.0 billion at the end of the March 2008 quarter",
          quote="The headwind of the current economic environment creates challenges for us and many other semiconductor equipment manufacturers in the upcoming quarters",
          note=f"'{need('LR21', 'Spin Clean Division revenues were limited to $1.7 million')}' (the SEZ Group, acquired on March 11, 2008)")
assert k("LR22", r"Shipments \(in millions\)", 3) == [658, 593, 620]       # the release gives the split by region, the 10-Q the amount
REVISIONS.append({"published": PUB["LR22"], "quarter": "Q3 FY08", "source": "LR22",
                  "activity_note": p3["activity_note"].replace("shipments given by region only", "shipments $658M against $593M the quarter before (Q3 FY08 10-Q)")})
add_print("Q4 FY08", "LR23", ("$495M", "$658M", J(("June 2008", 495), ("March 2008", 658))),
          "Deferred revenue and deferred profit balances at the end of the June 2008 quarter were $193.6 million and $128.3 million, respectively",
          CB + "increased to $1.2 billion at the end of the June 2008 quarter",
          quote="During this period of continued reductions in wafer fab equipment investment, Lam Research is leveraging its flexible business model to reduce expenses")
add_print("Q1 FY09", "LR26", ("$345M", "$495M", J(("September 2008", 345), ("June 2008", 495))),
          "Deferred revenue and deferred profit balances at the end of the September 2008 quarter were $103.5 million and $76.4 million, respectively",
          CB + "remained at approximately $1.2 billion at the end of the September 2008 quarter",
          quote="While the length and volatility of this downturn are unpredictable at this time, we remain focused on our ability to deliver long term sustainable growth")
add_print("Q2 FY09", "LR28", ("$226M", "$345M", J(("December 2008", 226), ("September 2008", 345))),
          "Deferred revenue and deferred profit balances at the end of the December 2008 quarter were $68.4 million and $54.2 million, respectively",
          CB + "were $1.1 billion at the end of the December 2008 quarter",
          quote="The global semiconductor industry has entered one of the most difficult periods in its history")
add_print("Q3 FY09", "LR29", ("$159M", "$226M", J(("March 2009", 159), ("December 2008", 226))),
          "Deferred revenue and deferred profit balances at the end of the March 2009 quarter were $43.7 million and $36.1 million, respectively",
          CB + "were $806.4 million at the end of the March 2009 quarter",
          quote="Our focus remains on investing in strategic opportunities while aggressively managing the cost structure and cash expenditures of the Company",
          note=f"'{need('LR29', 'the Company has recorded a non-cash goodwill impairment charge of approximately $89.1 million during the March 2009 quarter')}'")
add_print("Q4 FY09", "LR30", ("$246M", "$159M", J(("June 2009", 246), ("March 2009", 159))),
          "Deferred revenue and deferred profit balances at the end of the June 2009 quarter were $64.7 million and $45.8 million, respectively",
          CB + "were $757.8 million at the end of the June 2009 quarter",
          quote="Relative to the March quarter, business conditions improved in the June quarter, contributing to Lam’s ability to show improved financial results for the quarter")
add_print("Q1 FY10", "LR32", ("$355M", "$246M", J(("September 2009", 355), ("June 2009", 246))),
          "Deferred revenue and deferred profit balances at the end of the September 2009 quarter were $89.7 million and $55.6 million, respectively",
          CB + "were $761.2 million at the end of the September 2009 quarter",
          quote="As business conditions improve, we continue our focus on developing leading-edge solutions for our customers while responding rapidly to meet their current production needs")
END = {"Q4 FY07": "2007-06-24", "Q1 FY08": "2007-09-23", "Q2 FY08": "2007-12-23", "Q3 FY08": "2008-03-30", "Q4 FY08": "2008-06-29", "Q1 FY09": "2008-09-28",
       "Q2 FY09": "2008-12-28", "Q3 FY09": "2009-03-29", "Q4 FY09": "2009-06-28", "Q1 FY10": "2009-09-27"}
for p in PR:
    s = p["source"]
    t = dt.datetime.fromisoformat(ACC[SRC[s][0]][1].replace("Z", "+00:00")).astimezone(ET)
    assert t.hour >= 16, (s, "not after the close")
    p.update(period_end=END[p["quarter"]], release=f"{t:%b} {t.day}", release_time=f"after the close on {t:%b} {t.day}: 8-K accepted {t:%Y-%m-%d %H:%M} ET; public before the open of the next trading day")
    if p.get("selected_only") or p["source"] in ("LR15", "LR17"):
        continue
    ltd = k(s, "Long-term debt(?: and capital leases)?", 1, after="BALANCE SHEETS")[0]
    p["debt_note"] = f"long-term debt{' and capital leases' if s != 'LR21' else ''} {mil(ltd)}"
# the reconciliation of each quarter's operating income, item by item
for s, q in (("LR15", "Q1 FY08"), ("LR17", "Q2 FY08"), ("LR21", "Q3 FY08"), ("LR23", "Q4 FY08"), ("LR26", "Q1 FY09"), ("LR28", "Q2 FY09"), ("LR29", "Q3 FY09"), ("LR30", "Q4 FY09"), ("LR32", "Q1 FY10")):
    t = load(s)
    a = re.search("Reconciliation of U.S. GAAP (?:Gross Margin|Operating Income to)", t).start()
    if s in ("LR15", "LR17"):
        items = nums(s, "(?:Legal costs|Legal and accounting expenses) incurred as a result of the voluntary internal stock option review", 1, after="Reconciliation of U.S. GAAP Operating Income")
        assert Q[q]["oi"] + items[0] == Q[q]["oi_adj"], (q, "bridge")
        continue
    og_ox = k(s, "Ongoing operating expenses", 1, after="Reconciliation of U.S. GAAP Gross Margin")[0]
    ga_ox = k(s, "U.S. GAAP operating expenses", 1, after="Reconciliation of U.S. GAAP Gross Margin")[0]
    block = t[t.index("U.S. GAAP operating expenses", a):t.index("Ongoing operating expenses", a)]
    it = [num(m) for m in re.findall(rf"\| ({NUM}) \| {NUM}", block)][1:]
    assert ga_ox + sum(it) == og_ox and Q[q]["gp_adj"] - og_ox == Q[q]["oi_adj"] and Q[q]["gp"] - ga_ox == Q[q]["oi"], (q, "bridge", ga_ox, it, og_ox)

# ── full years: the vintages and the Q4 releases ──
HE = r"(?i:item 6\.[ |]*selected (?:consolidated )?financial data)"
D = {}
eps_ = lambda s, n, after=None, lab=r"Diluted ?\(3\)|Diluted ?\(5\)|Diluted": nums(s, lab, n, after=after)
sel = r"Net income \(loss\) per share: Basic"
FYS = {"LR10": (2006, "Net income \\(loss\\) per share: Basic"), "LR18": (2007, "As restated \\| As restated.*?Net income \\(loss\\) per share: Basic"),
       "LR24": (2008, "Net income \\(loss\\) per share: Basic"), "LR31": (2009, "Net income \\(loss\\) per share: Basic")}
SEL5 = {}
for s, (y, a) in FYS.items():
    e = nums(s, r"Diluted(?: ?\(\d\))?", 5, after=a)
    rv = k(s, r"Total revenue", 5, after="As restated \\| As restated" if s == "LR18" else None)
    SEL5[s] = {y - i: (e[i], rv[i]) for i in range(5)}
SH3 = {}
for s, (y, _) in FYS.items():
    v = k(s, "Diluted", 3, after=r"Number of shares used in per share calculations:.*?Number of shares used in per share calculations:.*?CONSOLIDATED STATEMENTS OF OPERATIONS" if s != "LR10" else "CONSOLIDATED STATEMENTS OF OPERATIONS \\(in")
    SH3[s] = {y - i: v[i] / 1000 for i in range(3)}
assert SH3["LR10"][2006] == 143.732 and SH3["LR18"][2007] == 141.524 and SH3["LR24"][2008] == 126.504 and SH3["LR31"][2009] == 125.595, SH3
IS = {}
for s, (y, _) in FYS.items():
    a = r"CONSOLIDATED STATEMENTS OF OPERATIONS \(in"
    pt = k(s, r"Income(?: \(loss\))? before income taxes", 3, after=a)[0]
    tx = k(s, "Income tax expense(?: \\(benefit\\))?", 3, after=a)[0]
    ocf = k(s, r"Net cash provided by (?:\(used for\) )?operating activities", 3)[0]
    cx = k(s, "Capital expenditures and intangible assets", 3)[0]
    IS[y] = dict(pt=pt, tax=tx, ocf=ocf, capex=-cx, gp=k(s, "Gross margin", 3, after=a)[0], oi=k(s, r"Operating income(?: \(loss\))?", 3, after=a)[0], rev=k(s, "Total revenue", 3, after=a)[0],
                 revp=k(s, "Total revenue", 3, after=a)[1], ni=k(s, r"Net income(?: \(loss\))?", 3, after=a)[0])
    assert IS[y]["rev"] == SEL5[s][y][1] and round(IS[y]["ni"] / 1000 / SH3[s][y], 2) == SEL5[s][y][0], (y, IS[y])
# the quarters add to the year, and the Q4 releases agree with the 10-Ks after them
for y in (2008, 2009):
    assert sum(Q[f"Q{i} FY{y % 100:02d}"]["sales"] for i in (1, 2, 3, 4)) == IS[y]["rev"], y
    assert sum(Q[f"Q{i} FY{y % 100:02d}"]["oi"] for i in (1, 2, 3, 4)) == IS[y]["oi"], y
assert sum(Q[f"Q{i} FY07"]["sales"] for i in (1, 2, 3, 4)) == IS[2007]["rev"]
assert [Q["Q4 FY07"]["oi"], Q["Q4 FY07"]["gp"]] == [k("LR18", x, 4, after="QUARTERLY FISCAL (?:YEAR )?2007")[0] for x in ("Operating income", "Gross margin")]
FYA = {}
for s, y in (("LR23", 2008), ("LR30", 2009)):
    a = "STATEMENTS OF OPERATIONS"
    c4 = lambda lab, f=k: f(s, lab, 5, after=a)[3]
    x = dict(rev=c4("Total revenue"), revp=k(s, "Total revenue", 5, after=a)[4], gp=c4("Gross margin"), oi=c4(r"Operating income(?: \(loss\))?"), pt=c4(r"Income(?: \(loss\))? before income taxes"),
             tax=c4("Income tax expense"), ni=c4(r"Net income(?: \(loss\))?"), eps=c4(r"Diluted net income(?: \(loss\))? per share", nums), sh=k(s, "Diluted", 5, after="Number of shares used")[3] / 1000)
    assert all(x[z] == IS[y][z] for z in ("rev", "revp", "gp", "oi", "pt", "tax", "ni")), (y, x, IS[y])
    assert x["eps"] == SEL5["LR24" if y == 2008 else "LR31"][y][0] and x["sh"] == SH3["LR24" if y == 2008 else "LR31"][y]
    FYA[y] = x
margin = lambda a, b: round(a / b * 100 + 0.0, 2)
NOCO = "Lam published no full-year figure without one-off items"
W09 = f"a loss: $(2.41) a diluted share as reported; {NOCO} (its 'ongoing' figures are for single quarters), so no P/E (the XOM FY2020 rule); excluded as the latest year, it stays a gap after"


def fya(y, s):
    x = FYA[y]
    loss = x["eps"] < 0
    return {"fy": y, "fy_label": f"FY{y % 100:02d}", "eps_normalized": None if loss else x["eps"], "revenue_usd_b": round(x["rev"] / 1e6, 6), "diluted_shares_m": x["sh"],
            "normalization_note": f"FY{y % 100:02d} " + ("excluded: a loss" if loss else f"GAAP {usd(x['eps'])}") + f" (Q4 FY{y % 100:02d} release)",
            "op_margin": margin(x["oi"], x["rev"]), "op_margin_note": f"FY{y % 100:02d} operating income {mil(x['oi'])} / revenue {mil(x['rev'])} (Q4 FY{y % 100:02d} release)",
            "pretax_margin": margin(x["pt"], x["rev"]), "pretax_margin_note": f"FY{y % 100:02d} income before income taxes {mil(x['pt'])} / revenue {mil(x['rev'])} (Q4 FY{y % 100:02d} release)",
            "gross_margin": margin(x["gp"], x["rev"]), "sales_growth": r1(pct(x["revp"], x["rev"])), "tax_rate": round(x["tax"] / x["pt"], 4),
            "tax_note": f"FY{y % 100:02d} income tax expense {mil(x['tax'])} / pre-tax {mil(x['pt'])}" + (" (a charge on a loss)" if loss else ""), **({"excluded_note": W09} if loss else {})}


for p in PR:
    if p["quarter"] in ("Q4 FY08", "Q4 FY09"):
        p["fy_actual"] = fya(p["fy"], p["source"])

CYC = "enabling us to respond to the cyclical nature of our business"
IND = "The semiconductor industry is cyclical in nature and historically experiences periodic downturns"
DEP = "Our business depends on the capital equipment expenditures of semiconductor manufacturers"
COMP = "The semiconductor capital equipment industry is characterized by rapid change and is highly competitive throughout the world"
DIV = "We currently have no plans to declare or pay cash dividends"
BIZ = {"LR10": "is a major provider of wafer fabrication equipment", "LR18": "designs, manufactures, markets, and services semiconductor processing equipment used in the fabrication of integrated circuits",
       "LR24": "is a leading supplier of wafer fabrication equipment and services to the worldwide semiconductor industry", "LR31": "is a leading supplier of wafer fabrication equipment and services to the worldwide semiconductor industry"}
VINT = []
ORDER = ["LR10", "LR18", "LR24", "LR31"]
EPS_BEFORE = {"LR10": "a loss: $(0.06) a diluted share (FY2006 10-K)", "LR18": "a loss: $(0.14) a diluted share as restated, $(0.06) before (FY2007 10-K)",
              "LR24": "a loss: $(0.14) a diluted share as restated (FY2007 10-K)", "LR31": "a loss: $(0.14) a diluted share as restated (FY2007 10-K)"}
assert SEL5["LR10"][2003][0] == -0.06 and SEL5["LR18"][2003][0] == -0.14
ITEMS = {2004: "restructuring $8.3M", 2005: "restructuring $14.2M", 2006: "tax on earnings brought home $24.2M", 2007: "net benefits of $19.7M in its first quarter", 2008: "tax payments for past option grants $50.2M, restructuring $19.0M and acquired research $2.1M against currency gains of $49.9M"}
assert k("LR11", "Ongoing net income", 2) == [163853, 138959] and k("LR11", "Net income", 1) == [183518]
assert sum(nums("LR23", "Restructuring and asset impairments — (?:cost of goods sold|operating expenses)", 1, nth=i)[0] for i in (0, 1)) == 18976
AUTH = {"LR10": "As of June 25, 2006 the total amount remaining available for repurchase under Board authorizations was $331.7 million",
        "LR18": "thereby completing all available share repurchase authorizations",
        "LR24": "As of the beginning of fiscal year 2008, there were no shares remaining available for repurchase under prior Board authorized repurchase programs",
        "LR31": "The Company suspended repurchases under the Board-authorized program prior to the end of the December 2008 quarter"}
for i, s in enumerate(ORDER):
    y = FYS[s][0]
    doc = f"FY{y} 10-K"
    known = ORDER[:i + 1]
    eps, rev, sh, es, rs, ss = {}, {}, {}, {}, {}, {}
    for yy in range(2004, y + 1):
        o = next(x for x in reversed(known) if yy in SEL5[x])
        eps[str(yy)], rev[str(yy)], es[str(yy)], rs[str(yy)] = SEL5[o][yy][0], round(SEL5[o][yy][1] / 1e6, 6), o, o
        o3 = next(x for x in reversed(known) if yy in SH3[x])
        sh[str(yy)], ss[str(yy)] = SH3[o3][yy], o3
    excluded = {str(yy): W09.replace("as reported", f"({doc})") for yy, e in list(eps.items()) if e < 0}
    eps = {yy: e for yy, e in eps.items() if yy not in excluded}
    x = IS[y]
    # revenue by region (the 10-K's Item 1 table, which adds to revenue)
    names = ["United States", "Europe", "Asia Pacific"] + (["Taiwan"] if s != "LR10" else []) + ["Korea", "Japan"]
    g = {n: k(s, n, 3) for n in names}
    assert sum(v[0] for v in g.values()) == x["rev"] and sum(v[1] for v in g.values()) == x["revp"], (s, g)
    for q_ in (BIZ[s], CYC, IND, DEP, COMP, DIV, AUTH[s]):
        need(s, q_)
    used = [z for z in dict.fromkeys([s] + sorted(set(es.values()) | set(ss.values()), key=lambda t: int(t[2:])))]
    listed = "; ".join(f"FY{yy % 100:02d} {t}" for yy, t in ITEMS.items() if yy <= y)
    VINT.append({
        "published": PUB[s], "sources": used, "fy_label": f"FY{y % 100:02d}", "kind": "CYCLICAL",
        "why": (f"Lam '{BIZ[s]}'. CYCLICAL on its own words: its outsourcing gives flexibility, '{CYC}'; '{IND}' and '{DEP}'. '{COMP}' ({doc})"),
        "eps_normalized": eps, "eps_sources": es, "eps_excluded": excluded,
        "eps_first_excluded": {"2003": EPS_BEFORE[s] + "; no full-year figure without one-off items was published. An excluded year that is not the latest takes the years before it (the PFE 2003 and "
                                       "MU FY2003 rule), so the history starts with FY2004 and the P/E window on 2003-06-30, the day after FY2003 ended"},
        "revenue_usd_b": rev, "revenue_sources": rs, "diluted_shares_m": sh, "shares_sources": ss,
        "fiscal_year_ends": {str(y): {2006: "2006-06-25", 2007: "2007-06-24", 2008: "2008-06-29", 2009: "2009-06-28"}[y], "2003": "2003-06-29"},
        "normalization": (f"GAAP diluted EPS, each year from the latest 10-K that reports it: " + ", ".join(f"FY{int(yy) % 100:02d} {usd(e)} ({es[yy].replace('LR10', 'FY2006 10-K').replace('LR18', 'FY2007 10-K').replace('LR24', 'FY2008 10-K').replace('LR31', 'FY2009 10-K')})" for yy, e in eps.items())
                          + f"; no full-year figure without one-off items is published, and the listed items are small beside each year's income ({listed})"),
        "margin_signal_name": "Operating margin change",
        "prev_fy_op_margin": margin(x["oi"], x["rev"]), "prev_fy_op_margin_note": f"FY{y % 100:02d} operating income {mil(x['oi'])} / revenue {mil(x['rev'])} ({doc})",
        "prev_fy_pretax_margin": margin(x["pt"], x["rev"]), "prev_fy_pretax_margin_note": f"FY{y % 100:02d} income before income taxes {mil(x['pt'])} / revenue {mil(x['rev'])} ({doc})",
        "prev_fy_gross_margin": margin(x["gp"], x["rev"]), "prev_fy_sales_growth": r1(pct(x["revp"], x["rev"])),
        "tax_rate": round(x["tax"] / x["pt"], 4), "tax_note": f"FY{y % 100:02d} income tax expense {mil(x['tax'])} / pre-tax {mil(x['pt'])} ({doc}{'; a charge on a loss' if x['pt'] < 0 else ''})",
        "fcf_b": round((x["ocf"] - x["capex"]) / 1e6, 4), "fcf_label": f"FY{y % 100:02d}",
        "fcf_note": f"net cash {'provided by' if x['ocf'] >= 0 else 'used for'} operating activities {mil(x['ocf'])} less capital expenditures and intangible assets {mil(x['capex'])}",
        "dividend_annual": 0.0, "dividend_note": f"none: '{DIV}' ({doc})",
        "cash_return_text": f"no dividend ('{DIV}', {doc}); on share repurchases: '{AUTH[s]}' ({doc})",
        "business_line": "wafer fabrication equipment (etch" + (" and single-wafer clean)" if y >= 2008 else ")"),
        "groups": [[n, round(v[0] / 1e6, 6), r1(pct(v[1], v[0]))] for n, v in sorted(g.items(), key=lambda t: -t[1][0])],
        "groups_basis": f"FY{y % 100:02d} revenue by region ({doc}; one operating segment)", "company": "Lam Research Corporation", "exchange": "Nasdaq", "symbol": "LRCX",
        "pe_window_start": "2003-06-30"})
need("LR10", "its fiscal year ends on the last Sunday of June each year")
need("LR24", "The Company operates in one reportable business segment")

# ── the guides in filings: one in numbers for revenue, one for shipments and gross margin (words, display only) ──
G22 = ["We expect shipments for the June 2008 quarter to range between $490 million to $530 million", "We expect gross margin as a percent of revenue will range between 42% to 44% in the June 2008 quarter"]
for x in G22:
    need("LR22", x)
lv = [x for x in nums("LR27", r"Revenue: \|", 1)] + [285000.0]
need("LR27", "Revenue: | $270,000 to $285,000")
assert lv == [270000.0, 285000.0]
for x in ("Shipments: | $212,000 to $225,000", "Operating Margin | -10% to -12%", "Ongoing EPS | -$0.04 to -$0.05", "for the quarter ending December 28, 2008"):
    need("LR27", x)
GUIDES = [
    {"fy": 2008, "published": PUB["LR22"], "source": "LR22", "doc": "Q3 FY08 10-Q", "quarter": "Q4 FY08", "words": "; ".join(G22)},
    {"fy": 2009, "published": PUB["LR27"], "source": "LR27", "doc": "8-K of December 19, 2008", "quarter": "Q2 FY09", "level_stated": True, "level_k": [int(x) for x in lv],
     "prior_label": "Q2 FY08", "prior_sales_k": Q["Q2 FY08"]["sales"], "prior_source": "LR17", "yoy_pct": [r1(pct(Q["Q2 FY08"]["sales"], x)) for x in lv],
     "quote": "Revenue: | $270,000 to $285,000".replace(" |", ""), "display": "shipments $212.0M-$225.0M, operating margin -10% to -12%, ongoing EPS $(0.04) to $(0.05)"}]
NR = "the Company’s financial statements for fiscal years 1997 through 2005, and the interim periods contained therein should no longer be relied upon"
need("LR16", NR)
need("LR16", "The Company has not determined the final amount of such charges, the resulting tax and accounting impact, or which specific periods require restatement")
BB = "its Board of Directors has authorized the repurchase of up to $250 million of the Company’s common stock"
need("LR25", BB)
NOTES = [
    {"published": PUB["LR16"], "source": "LR16", "topic": "history", "text": f"the 8-K of December 21, 2007 says that '{NR}', on account of past stock option grants; it gives no restated figure, so the figures as filed stand"},
    {"published": PUB["LR25"], "source": "LR25", "topic": "buyback", "text": f"on September 8, 2008 '{BB}'"}]

# ── prices: the 10-Ks' quarterly ranges (bid prices) against Yahoo's highs and lows, as traded ──
ENDS = [f"{y}-{md}" for y, md in ((1999, "06-30"), (1999, "09-26"), (1999, "12-26"), (2000, "03-26"), (2000, "06-25"), (2000, "09-24"), (2000, "12-24"), (2001, "03-25"), (2001, "06-24"),
        (2001, "09-23"), (2001, "12-23"), (2002, "03-24"), (2002, "06-30"), (2002, "09-29"), (2002, "12-29"), (2003, "03-30"), (2003, "06-29"), (2003, "09-28"), (2003, "12-28"), (2004, "03-28"),
        (2004, "06-27"), (2004, "09-26"), (2004, "12-26"), (2005, "03-27"), (2005, "06-26"), (2005, "09-25"), (2005, "12-25"), (2006, "03-26"), (2006, "06-25"), (2006, "09-24"), (2006, "12-24"),
        (2007, "03-25"), (2007, "06-24"), (2007, "09-23"), (2007, "12-23"), (2008, "03-30"), (2008, "06-29"), (2008, "09-28"), (2008, "12-28"), (2009, "03-29"), (2009, "06-28"))]
RANGES = {}
P = r"\$?([\d.]+) ?- ?\$?([\d.]+)"
for s, first, rev_order in (("LR4", 0, False), ("LR5", 4, False), ("LR6", 8, False), ("LR7", 12, False), ("LR8", 16, False), ("LR9", 20, None), ("LR10", 24, True), ("LR18", 28, True), ("LR24", 32, True), ("LR31", 36, True)):
    m = re.search(r"Price range per share[ .|]*" + r"[ |]*".join([P] * 4), load(s))
    check(s, m[0])
    v = [(float(m[2 * i + 1]), float(m[2 * i + 2])) for i in range(4)]
    RANGES[s] = (first, v)
PC = []
for s, (first, v) in RANGES.items():
    best = None
    for order in (v, v[::-1]):           # some 10-Ks print the latest quarter first
        d = []
        for i, (lo, hi) in enumerate(order):
            a, b = ENDS[first + i], ENDS[first + i + 1]
            ds = [x for x in DAYS if a < x <= b]
            f = 3.0 if s == "LR4" else 1.0    # FY2000's ranges are on the basis after the split of 2000-03-17
            adj = lambda x, j: PX[x][j] / (f if x < "2000-03-17" else 1.0)
            jl, jh = (2, 2) if s == "LR4" else (1, 0)       # the FY2000 10-K's ranges are of closes, the later ones of the day's prices
            d += [min(adj(x, jl) for x in ds) / lo - 1, max(adj(x, jh) for x in ds) / hi - 1]
        if best is None or max(map(abs, d)) < max(map(abs, best)):
            best = d
    PC.append((s, best))
allp = [x for _, d in PC for x in d]
print(f"price checks: {len(allp)} quarterly highs and lows against the 10-Ks' ranges; largest difference {max(map(abs, allp)) * 100:.1f}%, over 2%: {sum(abs(x) > 0.02 for x in allp)}")
for s, d in PC:
    print("  ", s, " ".join(f"{x * 100:+.1f}" for x in d))

facts = {
    "_doc": "Dated facts for the LRCX retrospectives (Lam Research Corporation). Generated by retro/generators/lrcx/gen_lrcx.py from the filings: do not edit by hand (retro/README.md, 'LRCX').",
    "ticker": "LRCX", "company": "Lam Research Corporation", "sources": SOURCES, "rule_t": RT, "history_vintages": VINT, "prints": PR, "print_revisions": REVISIONS,
    "guides": GUIDES, "notes": NOTES, "dividends": [], "events": [], "company_names": [], "splits": [],
    "fiscal_calendar": "a 52/53-week year that ends on the last Sunday of June (FY2006 10-K); FY2008 had 53 weeks",
    "price_basis": "closes as traded: the vendor's series with the factors of every split after the day undone; no split falls between the window's first day (2003-06-30) and the last date built"}
if "--check" in sys.argv:
    same = json.load(open(OUT, encoding="utf-8")) == json.loads(json.dumps(facts))
    print("fact sheet", "unchanged" if same else "DIFFERS")
    sys.exit(not same)
with open(OUT, "w", encoding="utf-8") as fh:
    json.dump(facts, fh, ensure_ascii=False, indent=1)
    fh.write("\n")
with open(os.path.join(DIR, "checklist.json"), "w", encoding="utf-8") as fh:
    json.dump(CHECK, fh, ensure_ascii=False, indent=1)
print(f"{len(SOURCES)} sources, {len(VINT)} vintages, {len(PR)} prints, {sum(map(len, CHECK.values()))} strings on the checklist")
