#!/usr/bin/env python3
"""
Generate retro/facts/MRVL.json (Marvell Technology Group Ltd., Nasdaq: MRVL, CIK 1058057) from the company's SEC filings (retro/README.md, "MRVL").

    python3 retro/tools/edgar.py index 1058057 DIR
    python3 retro/tools/edgar.py fetch 1058057 DIR --from 2000-06-01 --to 2010-04-30 --forms 10-K 10-K/A
    python3 retro/tools/edgar.py fetch 1058057 DIR --from 2006-02-01 --to 2010-04-30 --forms 8-K 8-K/A 10-Q 10-Q/A
    python3 retro/tools/edgar.py fetch 1058057 DIR --from 2000-06-01 --to 2000-12-31 --forms 424B4
    python3 -I retro/generators/mrvl/gen_mrvl.py DIR        # -> retro/facts/MRVL.json, DIR/checklist.json (--check compares only)
    python3 -I retro/tools/verbatim.py DIR/checklist.json

Every figure is read by its row label from its own filing (nums()), in $ thousands as printed, and every quotation is asserted word for word. The
generator asserts: revenue less costs gives gross profit and operating income; each year-ago and prior-quarter column equals that quarter's own
release or report; the quarters add to the year; each full year agrees between the release and the 10-K after it; product groups add to revenue;
and the quarterly price ranges of the 10-Ks agree with Yahoo's.

Dates. A filing counts from its EDGAR acceptance (UTC, converted to ET): before the 16:00 close, that day; after it, the next trading day. EDGAR
gives no time before May 2002.

Prices. Yahoo's series is adjusted for every split it books: 2-for-1 on 2004-06-29 and on 2006-07-25. Every per-share figure in the sheet comes from
a filing made after the second, so prices and earnings are on one basis.

Extending: append the later filings to SRC, the prints, REVISIONS, GUIDES, NOTES and the vintages, and keep every earlier entry as it is. A sentence
in a vintage or a print may speak only of filings public on its own date.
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

OUT = os.path.join(ROOT, "retro", "facts", "MRVL.json")
DIR = sys.argv[1]
ET = ZoneInfo("America/New_York")
ACC = {r[3]: r for r in json.load(open(os.path.join(DIR, "allrows.json")))}
norm = lambda s: re.sub(r"\s+", " ", s.replace("\xad", "")).strip()

# ── sources: accession, folder, document pattern, title, what it supports ──
TK, TQ, REL, K8 = ("tenk", "10-K__*"), ("tenq", "10-Q__*"), ("eightk", "EX-99.1__*"), ("eightk", "8-K__*")
SRC = {
    "MV1": ("0000891618-00-003582", ("other", "424B4__*"), "prospectus of June 2000 (424B4)", "rule T: FY1998; FY2000 inventories"),
    "MV2": ("0001095811-01-501564", TK, "FY2001 Form 10-K", "rule T: FY2001 inventories"),
    "MV3": ("0000891618-02-002079", TK, "FY2002 Form 10-K", "rule T: FY1999; FY2002 inventories"),
    "MV4": ("0000891618-03-002249", TK, "FY2003 Form 10-K", "rule T: FY2000; FY2003 inventories"),
    "MV5": ("0000950134-04-005140", TK, "FY2004 Form 10-K", "rule T: FY2001; FY2004 inventories"),
    "MV6": ("0001047469-05-010205", TK, "FY2005 Form 10-K", "rule T: FY2002; FY2005 inventories; the 2-for-1 split of June 2004"),
    "MV7": ("0001104659-06-025019", TK, "FY2006 Form 10-K", "rule T: FY2003; FY2006 inventories"),
    "MV8": ("0001104659-07-051778", TK, "FY2007 Form 10-K", "the FY2007 history vintage, with FY2003-FY2006 as restated; rule T: FY2004-FY2007; the business, industry and dividend sentences; the 2-for-1 split of July 2006"),
    "MV9": ("0001104659-07-051771", TQ, "Q2 FY07 Form 10-Q", "Q2 FY07 revenue, costs and inventories"),
    "MV10": ("0001104659-07-051772", TQ, "Q3 FY07 Form 10-Q", "Q3 FY07 revenue, costs and inventories"),
    "MV11": ("0001104659-07-053002", TQ, "Q1 FY08 Form 10-Q", "Q1 FY08 revenue, costs and inventories"),
    "MV12": ("0001104659-07-064583", REL, "Q2 FY08 results (8-K)", "the Q2 FY08 print"),
    "MV13": ("0001104659-07-085329", REL, "Q3 FY08 results (8-K)", "the Q3 FY08 print"),
    "MV14": ("0001104659-08-015883", REL, "Q4 and full-year FY08 results (8-K)", "the Q4 FY08 print and the FY2008 figures"),
    "MV15": ("0001047469-08-003684", TK, "FY2008 Form 10-K", "the FY2008 history vintage; the business, industry and dividend sentences"),
    "MV16": ("0001104659-08-036562", REL, "Q1 FY09 results (8-K)", "the Q1 FY09 print"),
    "MV17": ("0001104659-08-055777", REL, "Q2 FY09 results (8-K)", "the Q2 FY09 print"),
    "MV18": ("0001104659-08-067607", REL, "Form 8-K of November 3, 2008", "the revenue expected for the quarter ended November 1, 2008"),
    "MV19": ("0001104659-08-074166", REL, "Q3 FY09 results (8-K)", "the Q3 FY09 print"),
    "MV20": ("0001104659-08-075960", TQ, "Q3 FY09 Form 10-Q", "words on the fourth quarter's revenue"),
    "MV21": ("0001193125-09-009737", REL, "Form 8-K of January 22, 2009", "the revenue expected for the quarter ending January 31, 2009"),
    "MV22": ("0001193125-09-046186", REL, "Q4 and full-year FY09 results (8-K)", "the Q4 FY09 print and the FY2009 figures"),
    "MV23": ("0001193125-09-070629", TK, "FY2009 Form 10-K", "the FY2009 history vintage; the business, industry and dividend sentences"),
    "MV24": ("0001193125-09-120387", REL, "Q1 FY10 results (8-K)", "the Q1 FY10 print"),
    "MV25": ("0001193125-09-127976", REL, "Form 8-K of June 9, 2009", "the Q1 FY10 results updated for a legal settlement"),
    "MV26": ("0001193125-09-129320", TQ, "Q1 FY10 Form 10-Q", "words on the second quarter's revenue"),
    "MV27": ("0001193125-09-134926", REL, "Form 8-K of June 22, 2009", "the revenue expected for the quarter ending August 1, 2009"),
    "MV28": ("0001193125-09-182951", REL, "Q2 FY10 results (8-K)", "the Q2 FY10 print"),
    "MV29": ("0001193125-09-190034", TQ, "Q2 FY10 Form 10-Q", "words on the third quarter's revenue"),
    "MV30": ("0001193125-09-213439", REL, "Form 8-K of October 26, 2009", "the revenue expected for the quarter ending October 31, 2009"),
    "MV31": ("0001193125-09-246739", REL, "Q3 FY10 results (8-K)", "the Q3 FY10 print"),
    "MV32": ("0001193125-09-249894", TQ, "Q3 FY10 Form 10-Q", "words on the fourth quarter's revenue"),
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
    c = retro_tool.chart("MRVL")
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
    base = f"https://www.sec.gov/Archives/edgar/data/1058057/{acc.replace('-', '')}/"
    SOURCES[sid] = {"published": day, "filed": how, "title": f"Marvell Technology Group Ltd., {title} (accession {acc})",
                    "url": base + (r[4] or f"{acc}.txt"), "supports": supports}
PUB = {s: v["published"] for s, v in SOURCES.items()}
pct = lambda a, b: (b / a - 1) * 100
r1 = lambda x: round(x + 0.0, 1)
usd = lambda v: f"${v:.2f}" if v >= 0 else f"$({-v:.2f})"
mil = lambda v: f"${v / 1000:,.1f}M" if v >= 0 else f"$({-v / 1000:,.1f})M"

# ── rule T: the ten fiscal years FY1998-FY2007, each change from the latest filing public on 2008-01-04 that reports both years, start-up years in ──
N_ = r"(?: ?\(\d+\))?"          # a footnote mark after a label
REV_L, COGS_L = "Net revenue", rf"Cost of (?:goods sold|product revenue){N_}"
RD_L, SM_L, GA_L = rf"Research and development(?: and other)?{N_}", rf"(?:Selling and marketing|Marketing and selling){N_}", rf"General and administrative{N_}"
OI_L = r"Operating (?:income \(loss\)|\(loss\) income|income)"
FIVE = {1998: ("MV1", 7, None), 1999: ("MV3", 5, 3), 2000: ("MV4", 5, 3), 2001: ("MV5", 5, 3), 2002: ("MV6", 5, 3), 2003: ("MV7", 5, 3),
        2004: ("MV8", 5, 3), 2005: ("MV8", 5, 2), 2006: ("MV8", 5, 1), 2007: ("MV8", 5, 0)}      # the year's column; the one before is next to it
OWN = {2000: "MV1", 2001: "MV2", 2002: "MV3", 2003: "MV4", 2004: "MV5", 2005: "MV6", 2006: "MV7", 2007: "MV8"}
BS = "CONSOLIDATED BALANCE SHEETS January 27, 2007"
RAW = {x: {} for x in ("revenue", "gross_margin", "opex_gap", "inventory_gap", "op_margin")}
FLOW = {}
for y in range(1998, 2008):
    s, n, j = FIVE[y]
    pair = (lambda v: [v[1], v[2]]) if j is None else (lambda v, j=j: [v[j + 1], v[j]])      # the prospectus prints the oldest year first
    L = {x: pair(k(s, lab, n)) for x, lab in (("rev", REV_L), ("cogs", COGS_L), ("rd", RD_L), ("sm", SM_L), ("ga", GA_L), ("oi", OI_L))}
    row = lambda *x: [ROWS[(s, z)] for z in x]
    gp = [a - b for a, b in zip(L["rev"], L["cogs"])]
    FLOW[y] = L["rev"]
    RAW["revenue"][str(y)] = {"source": s, "revenue_k": L["rev"], "rows": row(REV_L)}
    RAW["gross_margin"][str(y)] = {"source": s, "gross_profit_k": gp, "revenue_k": L["rev"], "rows": row(REV_L, COGS_L)}
    RAW["op_margin"][str(y)] = {"source": s, "op_income_k": L["oi"], "revenue_k": L["rev"], "rows": row(REV_L, OI_L)}
    RAW["opex_gap"][str(y)] = {"source": s, "rd_k": L["rd"], "sga_k": [a + b for a, b in zip(L["sm"], L["ga"])], "revenue_k": L["rev"], "rows": row(REV_L, RD_L, SM_L, GA_L)}
    if y > 1998:
        assert FLOW[y][0] == FLOW[y - 1][1], (y, "revenue is the same in every filing")
    if y in OWN:                  # no filing gives year-end inventories before FY1999
        o = OWN[y]
        inv = k(o, r"Inventor(?:y|ies)(?:, net)?", 2, after={2000: r"Accounts receivable, net of allowance for doubtful", 2007: BS}.get(y))
        inv = inv if y == 2000 else inv[::-1]
        RAW["inventory_gap"][str(y)] = {"source": o, "inventory_k": inv, "revenue_k": L["rev"], "rows": [ROWS[(o, r"Inventor(?:y|ies)(?:, net)?")], ROWS[(s, REV_L)]]}
        if o != s:
            RAW["inventory_gap"][str(y)]["revenue_source"] = s
        if y > 2000:
            assert inv[0] == RAW["inventory_gap"][str(y - 1)]["inventory_k"][1], (y, inv)
assert k("MV1", "Gross profit", 7)[1:3] == [190, 313] and RAW["gross_margin"]["1998"]["gross_profit_k"] == [190, 313]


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
    n = len(v)
    med = v[n // 2] if n % 2 else (v[n // 2 - 1] + v[n // 2]) / 2
    worst, best = (v[-1], v[0]) if lower else (v[0], v[-1])
    f = lambda x: math.floor(x / unit + 0.5) * unit
    RT[kind] = {"unit": unit, "lower_is_better": lower, "values": vals, "raw": RAW[kind],
                "thresholds": {"BEAR": f(2 * worst - med), "BASE": f(worst), "BULL": f(med), "XBULL": f(best)}}

# ── the prints ──
NEXT = {1: "Q2 FY{} print (the quarter ends in late July or early August)", 2: "Q3 FY{} print (the quarter ends in late October or early November)",
        3: "Q4 FY{} print (the fiscal year ends on the Saturday closest to January 31)", 4: "Q1 FY{} print (the quarter ends in late April or early May)"}
GP_L, INV_L = "Gross profit", "Inventor(?:y|ies)"
AM_L = r"Amortization(?: and write-off)? of (?:acquired of )?acquired intangible assets(?: \(a\))?"
EPS_L = r"Diluted net (?:income \(loss\)|\(loss\) income|income) per share"
SH_L = r"Shares used in (?:diluted per share computation|computing diluted earnings per share)"
TB_L = r"(?:Income \(loss\)|\(Loss\) income|Income) before income taxes"
TX_L = r"(?:Provision|\(Benefit\) provision benefit|Provision \(benefit\)) for income taxes"
NI_L = r"Net (?:income \(loss\)|\(loss\) income|income)"
Q = {}      # each quarter's own figures, from its own release or report


def column(s, n, j, inv=None):
    """The j-th of n columns of a statement of operations, checked against its own subtotals."""
    c = lambda lab, f=k: f(s, lab, n)[j]
    x = dict(sales=c(REV_L), cogs=c(COGS_L), rd=c(RD_L), sm=c(SM_L), ga=c(GA_L), oi=c(OI_L), eps=nums(s, EPS_L, n)[j])
    x.update(gp=x["sales"] - x["cogs"], sga=x["sm"] + x["ga"], source=s)
    if SRC[s][1] == REL:
        assert c(GP_L) == x["gp"], (s, "gross profit")
        t = load(s)
        IP_L, V_ = "Acquired in-process research and development", r"[ |\d,—()]*"
        after_am = re.search(rf"(?:{AM_L}){V_}(?P<ip>{IP_L}{V_})?(?P<rs>Restructuring \|)?", t)
        lines = [c(AM_L), c("Restructuring") if after_am["rs"] else 0, c(IP_L) if after_am["ip"] else 0]
        assert x["gp"] - x["rd"] - x["sga"] - sum(lines) == x["oi"], (s, j, "operating income", x, lines)
        x.update(amort=lines[0], restr=lines[1])
    if inv is not None:
        x["inv"] = k(s, INV_L, 2)[inv]
    return x


for q, s in (("Q2 FY07", "MV9"), ("Q3 FY07", "MV10"), ("Q1 FY08", "MV11")):
    Q[q] = column(s, 2, 0, inv=0)
KEYS = ("sales", "gp", "rd", "sga", "oi", "eps")
Q["Q4 FY07"] = column("MV14", 3, 2, inv=1)
assert k("MV8", "Inventories", 2, after=BS)[0] == Q["Q4 FY07"]["inv"]
# the first three quarters and the fourth add to FY2007 as the 10-K reports it
assert k("MV11", REV_L, 2)[1] + Q["Q2 FY07"]["sales"] + Q["Q3 FY07"]["sales"] + Q["Q4 FY07"]["sales"] == RAW["revenue"]["2007"]["revenue_k"][1]
PR = []
END = {"Q2 FY08": "2007-07-28", "Q3 FY08": "2007-10-27", "Q4 FY08": "2008-02-02", "Q1 FY09": "2008-05-03", "Q2 FY09": "2008-08-02", "Q3 FY09": "2008-11-01",
       "Q4 FY09": "2009-01-31", "Q1 FY10": "2009-05-02", "Q2 FY10": "2009-08-01", "Q3 FY10": "2009-10-31"}


def fill(p, me, old):
    """The derived fields of a print (the builder re-derives them)."""
    r = p["raw"]
    m = lambda x, y_: x / y_ * 100
    ox, ox0 = r["rd_k"] + r["sga_k"], r["rd_prior_k"] + r["sga_prior_k"]
    gm, gm0, om, om0 = m(r["gross_profit_k"], r["sales_k"]), m(r["gross_profit_prior_k"], r["sales_prior_k"]), m(r["op_income_k"], r["sales_k"]), m(r["op_income_prior_k"], r["sales_prior_k"])
    p.update(sales_b=round(r["sales_k"] / 1e6, 4), sales_pct=r1(pct(r["sales_prior_k"], r["sales_k"])), seq_pct=r1(pct(r["sales_prev_q_k"], r["sales_k"])),
             gross_margin=round(gm + 0.0, 2), gross_margin_bp=r1((gm - gm0) * 100), op_margin=round(om + 0.0, 2), op_margin_bp=r1((om - om0) * 100),
             opex_pct=r1(pct(ox0, ox)), opex_gap_pp=r1(pct(ox0, ox) - pct(r["sales_prior_k"], r["sales_k"])),
             inventory_b=round(r["inventory_k"] / 1e6, 4), inventory_pct=r1(pct(r["inventory_prior_k"], r["inventory_k"])),
             inventory_gap_pp=r1(pct(r["inventory_prior_k"], r["inventory_k"]) - pct(r["sales_prior_k"], r["sales_k"])),
             inventory_note=f"inventories {mil(r['inventory_k'])} against {mil(r['inventory_prior_k'])} a year earlier",
             eps_q=me["eps"], eps_q_prior=old["eps"], eps_note=f"diluted EPS {usd(me['eps'])} under U.S. GAAP, against {usd(old['eps'])} a year earlier",
             margin_note="margins as reported under U.S. GAAP, stock-based compensation, amortization and charges included",
             sales_note=f"{mil(r['sales_k'])} against {mil(r['sales_prior_k'])} a year earlier and {mil(r['sales_prev_q_k'])} the quarter before")


def add_print(q, s, n, ago, quote, note=None):
    """One release: n columns in its statement of operations, the year-ago quarter in column 'ago' (the quarter before in column 1 when ago is 2)."""
    qn, y = int(q[1]), 2000 + int(q[-2:])
    me = column(s, n, 0, inv=0)
    me["shares"] = k(s, SH_L, n)[0]
    prev, old = Q[f"Q{(qn - 2) % 4 + 1} FY{(y - (qn == 1)) % 100:02d}"], Q[f"Q{qn} FY{(y - 1) % 100:02d}"]
    was = column(s, n, ago)
    assert [was[z] for z in KEYS] == [old[z] for z in KEYS], (q, was, old, "the year-ago column differs from that quarter's own report")
    if ago == 2:
        assert k(s, REV_L, n)[1] == prev["sales"], (q, "the quarter before")
    raw = dict(sales_k=me["sales"], sales_prior_k=old["sales"], sales_prev_q_k=prev["sales"], gross_profit_k=me["gp"], gross_profit_prior_k=old["gp"], op_income_k=me["oi"],
               op_income_prior_k=old["oi"], rd_k=me["rd"], rd_prior_k=old["rd"], sga_k=me["sga"], sga_prior_k=old["sga"], inventory_k=me["inv"], inventory_prior_k=old["inv"])
    Q[q] = me
    t = dt.datetime.fromisoformat(ACC[SRC[s][0]][1].replace("Z", "+00:00")).astimezone(ET)
    assert t.hour >= 16, (s, "not after the close")
    CASH_R = r"Cash, cash equivalents, restricted cash and short-term investments \|"
    cash = k(s, r"Cash, cash equivalents(?:, restricted cash)?,? and short-term investments", 2)[0]
    loan = k(s, r"Term loan obligations(?:, long-term portion)?", 2)[0] if re.search(r"Term loan obligations(?:, long-term portion)? \| [\d—]", load(s)) else 0
    lease = k(s, r"Capital lease obligations(?:, net of current portion)?", 2)[0]
    items = f"amortization and write-off of acquired intangible assets {mil(me['amort'])}" + (f" and restructuring {mil(me['restr'])}" if me["restr"] else "") + " in operating expenses"
    p = {"quarter": q, "fy": y, "q": qn, "published": PUB[s], "source": s, "release": f"{t:%b} {t.day}",
         "release_time": f"after the close on {t:%b} {t.day}: 8-K accepted {t:%Y-%m-%d %H:%M} ET; public before the open of the next trading day", "period_end": END[q],
         "raw": raw, "extra_sources": list(dict.fromkeys(x for x in (old["source"], prev["source"]) if x != s))}
    fill(p, me, old)
    p.update(diluted_shares_m=round(me["shares"] / 1000, 3), cash_text=f"cash, cash equivalents{', restricted cash' if re.search(CASH_R, load(s)) else ''} and short-term investments {mil(cash)}",
             debt_note=(f"long-term portion of the term loan {mil(loan)}" if loan else "no long-term portion of a term loan") + f", capital lease obligations beyond a year {mil(lease)}",
             activity_note=items, next_print=NEXT[qn].format(f"{(y + (qn == 4)) % 100:02d}"), note=note, outlook=need(s, quote))
    PR.append(p)
    return p


qt = lambda s, x: f"'{need(s, x)}'"
add_print("Q2 FY08", "MV12", 2, 1, "Our Q2 revenue was greater than expected as a result of strong sales for our communications and applications processors, and our wireless LAN products")
add_print("Q3 FY08", "MV13", 2, 1, "We are extremely pleased with our performance this quarter and see even greater opportunities in the fourth quarter")
add_print("Q4 FY08", "MV14", 3, 2, "We are pleased with our financial performance this quarter and believe we have turned the corner on improving our profitability",
          qt("MV14", "The Company has accrued $16 million in its fourth quarter 2008 financial statements related to anticipated payments pursuant to the tentative settlement"))
add_print("Q1 FY09", "MV16", 3, 2, "We surpassed our revenue targets, despite an uncertain economic environment and continuing pricing pressures in our core markets",
          qt("MV16", "Marvell agreed to pay a $10 million civil penalty in connection with the settlement, which was charged to operating expenses during the first fiscal quarter"))
add_print("Q2 FY09", "MV17", 3, 2, "The results for our second quarter were better than we had anticipated")
add_print("Q3 FY09", "MV19", 3, 2, "we continue to experience limited visibility into the near-term demand for our products")
add_print("Q4 FY09", "MV22", 3, 2, "we believe the current economic climate will not substantially improve over the short term")
p10 = add_print("Q1 FY10", "MV24", 3, 2, "recent trends indicate an improvement in near term order patterns")
# the 8-K of June 9, 2009 updates the quarter for the settlement: its figures stand from its own day
SETT = "The settlement provides for a payment by Marvell to the class of $72 million"
IMP = "results for the first quarter have been updated from what was previously reported on May 28, 2009 to adjust for this settlement"
first = Q["Q1 FY10"]
me = column("MV25", 3, 0)
assert me["ga"] - first["ga"] == 72000 == first["oi"] - me["oi"] and [me[z] for z in ("sales", "gp", "rd", "sm")] == [first[z] for z in ("sales", "gp", "rd", "sm")]
me.update(inv=first["inv"], shares=first["shares"])
rv = {"raw": {**p10["raw"], "op_income_k": me["oi"], "sga_k": me["sga"]}}
fill(rv, me, Q["Q1 FY09"])
REVISIONS = [{"published": PUB["MV25"], "quarter": "Q1 FY10", "source": "MV25", **{z: v for z, v in rv.items() if v != p10.get(z)}, "note": f"'{need('MV25', SETT)}', and '{need('MV25', IMP)}'"}]
first.update({z: me[z] for z in ("ga", "sga", "oi", "eps")})
assert k("MV26", GA_L, 2)[0] == me["ga"] and nums("MV26", "Diluted", 2)[0] == me["eps"] == -0.18
add_print("Q2 FY10", "MV28", 3, 2, "Our sequential revenue growth reflects both an improving economy and the acceptance by customers of our new and existing products")
add_print("Q3 FY10", "MV31", 3, 2, "Our sequential revenue growth was better than our revised guidance provided on October 26, 2009, as order momentum improved across all our addressable end-markets",
          qt("MV31", "Fiscal quarter ended October 31, 2009 includes a $27.3 million benefit as a result of the expiration of the statute of limitations related to a tax contingency reserve"))
assert [len([p for p in PR if p["fy"] == y]) for y in (2008, 2009, 2010)] == [3, 4, 3]

# ── full years: the vintages and the Q4 releases ──
FYS = {"MV8": 2007, "MV15": 2008, "MV23": 2009}
ORDER = list(FYS)
SEL5 = {}
EPS5 = r"Diluted net (?:income \(loss\)|\(loss\) income) per share"
for s, y in FYS.items():
    e, rv5, sh = nums(s, EPS5, 5), k(s, REV_L, 5), k(s, "Weighted average shares — diluted", 5)
    SEL5[s] = {y - i: (e[i], rv5[i], sh[i] / 1000) for i in range(5)}
IS = {}
for s, y in FYS.items():
    a = "CONSOLIDATED STATEMENTS OF OPERATIONS"
    c = lambda lab, i=0: k(s, lab, 3, after=a)[i]
    IS[y] = dict(rev=c(REV_L), revp=c(REV_L, 1), gp=c(REV_L) - c(COGS_L), oi=c(OI_L), pt=c(TB_L), tax=c(TX_L), ni=c(NI_L),
                 ocf=k(s, "Net cash provided by operating activities", 3)[0], capex=-k(s, "Purchases of property and equipment", 3)[0])
    assert IS[y]["rev"] == SEL5[s][y][1] and round(IS[y]["ni"] / 1000 / SEL5[s][y][2], 2) == SEL5[s][y][0], (y, IS[y], SEL5[s][y])
for y in (2008, 2009):
    for z in ("sales", "oi", "gp"):
        assert sum(Q[f"Q{i} FY{y % 100:02d}"][z] for i in (1, 2, 3, 4)) == IS[y][{"sales": "rev"}.get(z, z)], (y, z)
FYA = {}
for s, y, nx in (("MV14", 2008, "MV15"), ("MV22", 2009, "MV23")):
    c = lambda lab, f=k, i=3: f(s, lab, 5)[i]
    x = dict(rev=c(REV_L), revp=c(REV_L, i=4), gp=c(GP_L), oi=c(OI_L), pt=c(TB_L), tax=c(TX_L), ni=c(NI_L), eps=c(EPS_L, nums), sh=c(SH_L) / 1000)
    assert all(x[z] == IS[y][z] for z in ("rev", "revp", "gp", "oi", "pt", "tax", "ni")) and (x["eps"], x["sh"]) == (SEL5[nx][y][0], SEL5[nx][y][2]), (y, x, IS[y])
    FYA[y] = x
margin = lambda a, b: round(a / b * 100 + 0.0, 2)
NOFIG = "no company figure leaves out only one-off items (its non-GAAP figures also leave out stock-based compensation and the amortization of acquired intangible assets)"
need("MV12", "Non-GAAP net income")
IPRD = need("MV8", "we recorded an acquired in-process research and development charge of $77.8 million in connection with our acquisition of the communications and applications business of Intel Corporation")
W = {2007: lambda doc: f"a loss: $(0.02) a diluted share as reported ({doc}), $(0.04) before a change in accounting, after a $77.8M charge for acquired in-process research; {NOFIG}, so no P/E; excluded as the latest year, it stays a gap after",
     2008: lambda doc: f"a loss: $(0.19) a diluted share as reported ({doc}); {NOFIG}, so no P/E (the XOM FY2020 rule); excluded as the latest year, it stays a gap after"}


def fya(y):
    x, tag = FYA[y], f"FY{y % 100:02d}"
    rel, loss = f"Q4 {tag} release", x["eps"] < 0
    return {"fy": y, "fy_label": tag, "eps_normalized": None if loss else x["eps"], "revenue_usd_b": round(x["rev"] / 1e6, 6), "diluted_shares_m": x["sh"],
            "normalization_note": f"{tag} " + ("excluded: a loss" if loss else f"GAAP {usd(x['eps'])}") + f" ({rel})",
            "op_margin": margin(x["oi"], x["rev"]), "op_margin_note": f"{tag} operating income {mil(x['oi'])} / revenue {mil(x['rev'])} ({rel})",
            "pretax_margin": margin(x["pt"], x["rev"]), "pretax_margin_note": f"{tag} income before income taxes {mil(x['pt'])} / revenue {mil(x['rev'])} ({rel})",
            "gross_margin": margin(x["gp"], x["rev"]), "sales_growth": r1(pct(x["revp"], x["rev"])), "tax_rate": round(x["tax"] / x["pt"], 4),
            "tax_note": f"{tag} provision for income taxes {mil(x['tax'])} / pre-tax {mil(x['pt'])}" + (" (a charge on a loss)" if loss else ""),
            **({"excluded_note": W[y](rel)} if loss else {})}


for p in PR:
    if p["q"] == 4:
        p["fy_actual"] = fya(p["fy"])

HDD = "A significant portion of our business is dependent on the hard disk drive industry, which is highly cyclical, experiences rapid technological change, and is facing increased competition from"
CYC = "The semiconductor industry is characterized by rapid technological change, competitive pricing pressures, and cyclical market patterns"
COMP = {"MV8": "The markets for our products are intensely competitive and characterized by rapid technological change", "MV15": "The markets for our products are intensely competitive and characterized by rapid technological change",
        "MV23": "The markets for our products are intensely competitive, characterized by rapid technological change"}
BIZ = {s: "a leading global semiconductor provider of high-performance analog, mixed-signal, digital signal processing and embedded microprocessor integrated circuits" for s in ORDER}
BIZ["MV23"] = "a leading global semiconductor provider of high-performance application-specific standard products"
DIV = {s: f"We have never declared or paid a cash dividend on our common {x} and do not anticipate paying any cash dividends in the foreseeable future" for s, x in (("MV8", "stock"), ("MV15", "stock"), ("MV23", "shares"))}
CAL = "Our fiscal year is the 52- or 53-week period ending on the Saturday closest to January 31"
ITEMS = {2005: "licence payments charged to expense $23.5M and facilities consolidation $2.4M", 2006: "acquired in-process research $4.3M",
         2009: "impaired intangible assets $15.6M, the SEC settlement $10.0M and restructuring $9.7M"}
for s, x in (("MV8", "one-time payment of $13.5 million which was charged to expenses in that quarter"), ("MV8", "of which $10.0 million related to past use of certain technologies and was charged to expenses"),
             ("MV8", "we recorded a facilities consolidation charge of $2.4 million"), ("MV8", "we recorded an acquired in-process research and development charge of $4.3 million"),
             ("MV23", "we wrote-off $15.6 million of intangible assets"), ("MV23", "$10 million civil penalty in the first quarter of fiscal 2009"), ("MV23", "we recorded a restructuring charge of $9.7 million")):
    need(s, x)
NAME = {"MV8": "FY2007 10-K", "MV15": "FY2008 10-K", "MV23": "FY2009 10-K"}
YE = {2004: "2004-01-31", 2007: "2007-01-27", 2008: "2008-02-02", 2009: "2009-01-31"}
VINT = []
# the FY2009 10-K prints FY2008's two product groups the other way round from the FY2008 10-K; each year's own column is used (display only)
SWAP = {"MV23": "; its FY08 column, the base of the growth rates shown, prints the two groups the other way round from the FY2008 10-K"}
assert k("MV15", "Storage products", 3)[0] == k("MV23", "Communications products", 3)[1] == 1554584 and k("MV15", "Communications products", 3)[0] == k("MV23", "Storage products", 3)[1] == 1340109
for i, s in enumerate(ORDER):
    y, doc, known = FYS[s], NAME[s], ORDER[:i + 1]
    src5 = {yy: next(x for x in reversed(known) if yy in SEL5[x]) for yy in range(2005, y + 1)}
    allv = {yy: SEL5[o][yy] for yy, o in src5.items()}
    excluded = {str(yy): W[yy](NAME[src5[yy]]) for yy, v in allv.items() if v[0] < 0}
    eps = {str(yy): v[0] for yy, v in allv.items() if v[0] > 0}
    x, tag = IS[y], f"FY{y % 100:02d}"
    g = {n: k(s, n, 3) for n in ("Storage products", "Communications products")}
    assert sum(v[0] for v in g.values()) == x["rev"] and sum(v[1] for v in g.values()) == x["revp"], (s, g)
    for z in (BIZ[s], HDD, CYC, COMP[s], DIV[s], CAL):
        need(s, z)
    srcs = {str(yy): o for yy, o in src5.items()}
    pe_text = "; ".join(f"FY{yy % 100:02d} {t}" for yy, t in ITEMS.items() if yy <= y)
    VINT.append({
        "published": PUB[s], "sources": [s] + [o for o in dict.fromkeys(srcs.values()) if o != s], "fy_label": tag, "kind": "DURABLE",
        "why": f"Marvell is '{BIZ[s]}'. '{COMP[s]}'; '{CYC}'; '{HDD}' other technologies ({doc}): the cycle named is the industry's",
        "eps_normalized": eps, "eps_sources": srcs, "eps_excluded": excluded,
        "eps_first_excluded": {"2004": f"a loss: $(0.04) a diluted share as restated for past stock option grants (FY2007 10-K), and {NOFIG}. An excluded year that is not the latest takes the years before it "
                                       "(the PFE 2003 and MU FY2003 rule), so the history starts with FY2005 and the P/E window on 2004-02-01, the day after FY2004 ended"},
        "revenue_usd_b": {str(yy): round(v[1] / 1e6, 6) for yy, v in allv.items()}, "revenue_sources": srcs,
        "diluted_shares_m": {str(yy): v[2] for yy, v in allv.items()}, "shares_sources": srcs,
        "fiscal_year_ends": {"2004": YE[2004], str(y): YE[y]},
        "normalization": "GAAP diluted EPS, each year from the latest 10-K that reports it: " + ", ".join(f"FY{int(yy) % 100:02d} {usd(e)} ({NAME[srcs[yy]]})" for yy, e in eps.items())
                         + f"; {NOFIG}, and the listed items are small beside each year's income ({pe_text})",
        "margin_signal_name": "Operating margin change",
        "prev_fy_op_margin": margin(x["oi"], x["rev"]), "prev_fy_op_margin_note": f"{tag} operating income {mil(x['oi'])} / revenue {mil(x['rev'])} ({doc})",
        "prev_fy_pretax_margin": margin(x["pt"], x["rev"]), "prev_fy_pretax_margin_note": f"{tag} income before income taxes {mil(x['pt'])} / revenue {mil(x['rev'])} ({doc})",
        "prev_fy_gross_margin": margin(x["gp"], x["rev"]), "prev_fy_sales_growth": r1(pct(x["revp"], x["rev"])),
        "tax_rate": round(x["tax"] / x["pt"], 4), "tax_note": f"{tag} provision for income taxes {mil(x['tax'])} / pre-tax {mil(x['pt'])} ({doc}{'; a charge on a loss' if x['pt'] < 0 else ''})",
        "fcf_b": round((x["ocf"] - x["capex"]) / 1e6, 4), "fcf_label": tag,
        "fcf_note": f"net cash provided by operating activities {mil(x['ocf'])} less purchases of property and equipment {mil(x['capex'])}",
        "dividend_annual": 0.0, "dividend_note": f"none: '{DIV[s]}' ({doc})",
        "cash_return_text": f"no dividend ('{DIV[s]}', {doc}); the {doc} names no share repurchase program",
        "business_line": "integrated circuits for storage and communications",
        "groups": [[n, round(v[0] / 1e6, 6), r1(pct(v[1], v[0]))] for n, v in sorted(g.items(), key=lambda t: -t[1][0])],
        "groups_basis": f"{tag} revenue by group of similar products ({doc}; one reportable segment{SWAP.get(s, '')})", "company": "Marvell Technology Group Ltd.", "exchange": "Nasdaq", "symbol": "MRVL",
        "pe_window_start": "2004-02-01"})
    assert not re.search(r"(?:share|stock) (?:repurchase|buyback) (?:program|plan)|repurchase program", load(s)), (s, "a repurchase program is named")
need("MV8", "Diluted net (loss) income per share before change in accounting principle | (0.04)")

# ── the guides in filings: next-quarter revenue in four 8-Ks, words in the 10-Qs and 10-Ks ──
def level(s, q, prior, src, quote, lv, display, doc):
    need(s, quote)
    return {"fy": 2000 + int(q[-2:]), "published": PUB[s], "source": s, "doc": doc, "quarter": q, "level_stated": True, "level_k": lv, "prior_label": prior, "prior_sales_k": Q[prior]["sales"],
            "prior_source": src, "yoy_pct": [r1(pct(Q[prior]["sales"], x)) for x in lv], "quote": quote, "display": display}


NEVER = lambda s, q, doc, quote: {"fy": 2000 + int(q[-2:]), "published": PUB[s], "source": s, "doc": doc, "quarter": q, "words": need(s, quote)}
UP = "We currently expect that revenue in the {} quarter of fiscal 2010 will increase moderately from the level of revenue that we reported in the {} quarter of fiscal 2010"
need("MV18", "Net revenue for the third quarter of fiscal 2009 is now expected to decline approximately 6-to-7 percent from net revenue of $843 million reported for the second quarter of fiscal 2009")
GUIDES = [
    NEVER("MV8", "FY2008", "FY2007 10-K", "We expect that revenue for fiscal 2008 will increase from the level of revenue we reported in fiscal 2007") | {"fy": 2008},
    {"fy": 2009, "published": PUB["MV18"], "source": "MV18", "doc": "8-K of November 3, 2008", "quarter": "Q3 FY09", "yoy_stated": True, "prior_label": "Q3 FY08", "prior_sales_k": Q["Q3 FY08"]["sales"],
     "prior_source": "MV13", "yoy_pct": [3.0, 4.0], "quote": need("MV18", "The revised revenue outlook is 3-to-4 percent above the $758 million reported for the third quarter of fiscal 2008"),
     "display": "an estimate made after the quarter had ended on November 1, 2008, a decline of approximately 6-to-7 percent on the quarter before"},
    NEVER("MV20", "Q4 FY09", "Q3 FY09 10-Q", "We expect that revenue in the fourth quarter of fiscal 2009 will decline significantly from the level of revenue that we reported in the third quarter of fiscal 2009"),
    level("MV21", "Q4 FY09", "Q4 FY08", "MV14", "Marvell now expects net revenue for the fourth quarter of fiscal 2009 to decline to a range of $500 million to $520 million", [500000, 520000],
          "a decline of 34-to-37 percent on the quarter before", "8-K of January 22, 2009"),
    NEVER("MV23", "FY2010", "FY2009 10-K", "We currently expect that revenue in fiscal 2010 will decline from the level in fiscal 2009 due to the effects of the global economic slowdown") | {"fy": 2010},
    NEVER("MV26", "Q2 FY10", "Q1 FY10 10-Q", UP.format("second", "first")),
    level("MV27", "Q2 FY10", "Q2 FY09", "MV17", "Marvell currently projects net revenues for the second quarter of fiscal 2010 to increase to a range of $600 million to $630 million", [600000, 630000],
          "an increase of 15 to 21 percent on the quarter before, and GAAP net income anticipated", "8-K of June 22, 2009"),
    NEVER("MV29", "Q3 FY10", "Q2 FY10 10-Q", UP.format("third", "second")),
    level("MV30", "Q3 FY10", "Q3 FY09", "MV19", "Marvell currently projects net revenue for the third quarter of fiscal 2010 to increase to a range of $760 million to $775 million", [760000, 775000],
          "an increase of 19 to 21 percent on the quarter before", "8-K of October 26, 2009"),
    NEVER("MV32", "Q4 FY10", "Q3 FY10 10-Q", UP.format("fourth", "third"))]
need("MV21", "a decline of 34-to-37 percent"), need("MV27", "an increase of 15 to 21 percent"), need("MV27", "Anticipates GAAP Net Income"), need("MV30", "an increase of 19 to 21 percent")
NOTES = []
SPLITS = [
    {"published": PUB["MV6"], "source": "MV6", "effective": "2004-06-29", "ratio": 2, "label": "2-for-1", "quote": need("MV6", "Stock certificates representing one additional share for each share held were delivered on June 28, 2004 (payment date)")},
    {"published": PUB["MV8"], "source": "MV8", "effective": "2006-07-25", "ratio": 2, "label": "2-for-1", "quote": need("MV8", "Stock certificates representing one additional share for each share held were delivered on July 24, 2006 (payment date)")}]
assert all(v["published"] > SPLITS[-1]["effective"] for v in VINT)

# ── prices: the 10-Ks' quarterly ranges (intra-day sale prices) against Yahoo's highs and lows, on the share basis of each 10-K's own day ──
ENDS = ["2001-01-27", "2001-04-28", "2001-07-28", "2001-10-27", "2002-02-02", "2002-05-04", "2002-08-03", "2002-11-02", "2003-02-01", "2003-05-03", "2003-08-02", "2003-11-01", "2004-01-31",
        "2004-05-01", "2004-07-31", "2004-10-30", "2005-01-29", "2005-04-30", "2005-07-30", "2005-10-29", "2006-01-28", "2006-04-29", "2006-07-29", "2006-10-28", "2007-01-27",
        "2007-04-28", "2007-07-28", "2007-10-27", "2008-02-02", "2008-05-03", "2008-08-02", "2008-11-01", "2009-01-31"]
CH = retro_tool.chart("MRVL")
PC = []
for i, s in enumerate(["MV3", "MV4", "MV5", "MV6", "MV7", "MV8", "MV15", "MV23"]):
    basis = retro_tool.split_factor(CH, PUB[s])
    d = []
    for j, qn in enumerate(("First", "Second", "Third", "Fourth")):
        hi, lo = nums(s, f"{qn} Quarter", 2, after=r"High \| Low")
        a, b = ENDS[4 * i + j], ENDS[4 * i + j + 1]
        ds = [x for x in DAYS if a < x <= b]
        on = lambda x, c: PX[x][c] / retro_tool.split_factor(CH, x) * basis
        ch, cl = (2, 2) if s == "MV4" else (0, 1)          # the FY2003 10-K's ranges are of closes, the others of the day's prices
        d += [max(on(x, ch) for x in ds) / hi - 1, min(on(x, cl) for x in ds) / lo - 1]
    PC.append((s, d))
allp = [x for _, d in PC for x in d]
print(f"price checks: {len(allp)} quarterly highs and lows against the 10-Ks' ranges; largest difference {max(map(abs, allp)) * 100:.1f}%, over 2%: {sum(abs(x) > 0.02 for x in allp)}")
for s, d in PC:
    print("  ", s, " ".join(f"{x * 100:+.1f}" for x in d))

facts = {
    "_doc": "Dated facts for the MRVL retrospectives (Marvell Technology Group Ltd.). Generated by retro/generators/mrvl/gen_mrvl.py from the filings: do not edit by hand (retro/README.md, 'MRVL').",
    "ticker": "MRVL", "company": "Marvell Technology Group Ltd.", "sources": SOURCES, "rule_t": RT, "history_vintages": VINT, "prints": PR, "print_revisions": REVISIONS,
    "guides": GUIDES, "notes": NOTES, "dividends": [], "events": [], "company_names": [], "splits": SPLITS,
    "fiscal_calendar": "a 52/53-week year that ends on the Saturday closest to January 31 (each 10-K); FY2008 had 53 weeks",
    "price_basis": "closes as traded: the vendor's series with the factors of every split after the day undone; both splits in the P/E window precede every per-share figure used"}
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
for kind, r in RT.items():
    print(kind, r["thresholds"], r["values"])
