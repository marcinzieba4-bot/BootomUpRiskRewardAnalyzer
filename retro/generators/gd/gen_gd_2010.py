#!/usr/bin/env python3
"""
Extend retro/facts/GD.json with 2010-2013 (retro/README.md, "GD 2010-2013"), asserting that every earlier fact is unchanged.

    python3 retro/tools/edgar.py index 40533 DIR
    python3 retro/tools/edgar.py fetch 40533 DIR --from 2010-01-01 --to 2013-12-31 --forms 10-K 10-K/A 10-Q 8-K 8-K/A
    python3 -I retro/generators/gd/gen_gd_2010.py DIR          # -> retro/facts/GD.json, DIR/checklist_2010.json (--check compares only)
    python3 -I retro/tools/verbatim.py DIR/checklist_2010.json

It reads the sheet of gen_gd.py (sources GD1-GD35 and what cites them) out of retro/facts/GD.json and compares it with its hash, so it can run again
on its own output; facts of later ranges are put back unchanged. Every figure is read from its own labelled row, every quotation asserted word for word.
The generator asserts: the four groups add to revenue, operating earnings and backlog; earnings before tax less tax are the earnings, and over the
shares the EPS; each full year agrees between the Q4 release and the 10-K that follows; and the 10-Ks' quarterly high and low prices agree with Yahoo's.
"""
import datetime as dt
import glob
import hashlib
import json
import os
import re
import sys
from zoneinfo import ZoneInfo

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
sys.path.insert(0, os.path.join(ROOT, "retro"))
import retro_tool  # noqa: E402

OUT = os.path.join(ROOT, "retro", "facts", "GD.json")
DIR = sys.argv[1]
ET = ZoneInfo("America/New_York")
ACC = {r[3]: r for r in json.load(open(os.path.join(DIR, "allrows.json")))}
norm = lambda s: re.sub(r"\s+", " ", s.replace("\xad", "")).strip()

# ── the 2008-2009 sheet, taken out of the current one and compared with its hash ──
LAST, LATE = "2009-12-31", "2013-12-31"
sheet = json.load(open(OUT, encoding="utf-8"))
cut = lambda ok: {k: ([x for x in v if ok(x["published"])] if isinstance(v, list) else {s: x for s, x in v.items() if ok(x["published"])} if k == "sources" else v)
                  for k, v in sheet.items() if not k.startswith("price_check_")}
old, late = cut(lambda d: d <= LAST), cut(lambda d: d > LATE)
digest = hashlib.sha256(json.dumps(old, ensure_ascii=False, indent=1).encode()).hexdigest()
assert digest == "b87a5451a73983e67c80a1eed4562e4cc7f5ecc2643a720e43638bb52487c5dd", ("the 2008-2009 facts changed", digest)

S8, S10, SQ = "eightk", "tenk", "tenq"
SRC = {
    "GD36": ("0001193125-10-013792", S8, "Q4 and full-year 2009 results (8-K)", "the Q4 2009 print, the 2009 figures and the 2010 EPS guide"),
    "GD37": ("0001193125-10-034883", S10, "FY2009 Form 10-K", "the FY2009 history vintage: 2005-2009; sales growth by group expected for 2010 (display only); the business and demand sentences"),
    "GD38": ("0001193125-10-095907", S8, "Q1 2010 results (8-K)", "the Q1 2010 print"),
    "GD39": ("0001193125-10-106589", SQ, "Q1 2010 Form 10-Q", "the $0.42 quarterly dividend; sales growth by group (display only)"),
    "GD40": ("0001193125-10-168348", S8, "Q2 2010 results (8-K)", "the Q2 2010 print and EPS guide"),
    "GD41": ("0001193125-10-175291", SQ, "Q2 2010 Form 10-Q", "sales growth by group expected for 2010 (display only)"),
    "GD42": ("0001193125-10-237460", S8, "Q3 2010 results (8-K)", "the Q3 2010 print and EPS guide"),
    "GD43": ("0001193125-10-244217", SQ, "Q3 2010 Form 10-Q", "sales growth by group expected for 2010 (display only)"),
    "GD44": ("0001193125-11-014424", S8, "Q4 and full-year 2010 results (8-K)", "the Q4 2010 print, the 2010 figures and the 2011 EPS guide"),
    "GD45": ("0001193125-11-039769", S10, "FY2010 Form 10-K", "the FY2010 history vintage: 2006-2010; sales by group expected for 2011 (display only); the business and demand sentences"),
    "GD46": ("0001193125-11-110806", S8, "Q1 2011 results (8-K)", "the Q1 2011 print"),
    "GD47": ("0001193125-11-124091", SQ, "Q1 2011 Form 10-Q", "the $0.47 quarterly dividend; sales by group (display only)"),
    "GD48": ("0001193125-11-198071", S8, "Q2 2011 results (8-K)", "the Q2 2011 print and EPS guide"),
    "GD49": ("0001193125-11-207592", SQ, "Q2 2011 Form 10-Q", "sales by group expected for 2011 (display only)"),
    "GD50": ("0001193125-11-281227", S8, "Q3 2011 results (8-K)", "the Q3 2011 print"),
    "GD51": ("0001193125-11-290604", SQ, "Q3 2011 Form 10-Q", "sales by group expected for 2011 (display only)"),
    "GD52": ("0001193125-12-022658", S8, "Q4 and full-year 2011 results (8-K)", "the Q4 2011 print and the 2011 figures"),
    "GD53": ("0001193125-12-066385", S10, "FY2011 Form 10-K", "the FY2011 history vintage: 2007-2011; sales by group expected for 2012 (display only); the business and demand sentences"),
    "GD54": ("0001193125-12-180557", S8, "Q1 2012 results (8-K)", "the Q1 2012 print and the first 2012 EPS guide"),
    "GD55": ("0001193125-12-201343", SQ, "Q1 2012 Form 10-Q", "the $0.51 quarterly dividend; sales by group (display only)"),
    "GD56": ("0001193125-12-313540", S8, "Q2 2012 results (8-K)", "the Q2 2012 print and EPS guide"),
    "GD57": ("0001193125-12-327606", SQ, "Q2 2012 Form 10-Q", "sales by group expected for 2012 (display only)"),
    "GD58": ("0001193125-12-432430", S8, "Q3 2012 results (8-K)", "the Q3 2012 print"),
    "GD59": ("0000040533-12-000007", SQ, "Q3 2012 Form 10-Q", "sales by group expected for 2012 (display only)"),
    "GD60": ("0001193125-13-020202", S8, "Q4 and full-year 2012 results (8-K)", "the Q4 2012 print, the 2012 figures as reported and without the charges it lists, and the 2013 EPS guide"),
    "GD61": ("0000040533-13-000005", S10, "FY2012 Form 10-K", "the FY2012 history vintage: 2008-2012; sales growth by group expected for 2013 (display only); the business and demand sentences"),
    "GD62": ("0001193125-13-168928", S8, "Q1 2013 results (8-K)", "the Q1 2013 print and the $0.56 quarterly dividend"),
    "GD63": ("0000040533-13-000009", SQ, "Q1 2013 Form 10-Q", "sales growth by group expected for 2013 (display only)"),
    "GD64": ("0001193125-13-299774", S8, "Q2 2013 results (8-K)", "the Q2 2013 print"),
    "GD65": ("0000040533-13-000013", SQ, "Q2 2013 Form 10-Q", "sales growth by group expected for 2013 (display only)"),
    "GD66": ("0001193125-13-407428", S8, "Q3 2013 results (8-K)", "the Q3 2013 print"),
    "GD67": ("0000040533-13-000019", SQ, "Q3 2013 Form 10-Q", "sales growth by group expected for 2013 (display only)"),
}
FILE, TXT, ROWS, CHECK = {}, {}, {}, {}


def load(sid):
    if sid not in TXT:
        acc, folder = SRC[sid][:2]
        for p in {S10: ("10-K__*",), SQ: ("10-Q__*",), S8: ("EX-99.1__*", "8-K__*")}[folder]:      # the Q4 2009 release is printed inside the 8-K itself
            fs = glob.glob(os.path.join(DIR, folder, acc, p + ".rows.txt"))
            if fs:
                break
        assert len(fs) == 1, (sid, fs)
        t = open(fs[0], encoding="utf-8", errors="replace").read()
        FILE[sid], TXT[sid], ROWS[sid] = fs[0], norm(t), t.splitlines()
    return sid


def need(sid, s):
    """The string must be in the document, word for word; it goes on the checklist."""
    load(sid)
    assert norm(s) in TXT[sid], (sid, "not in the filing", s)
    c = CHECK.setdefault(FILE[sid], [])
    if s not in c:
        c.append(s)
    return s


def num(c):
    c = c.replace("$", "").replace(",", "").strip()
    if c in ("-", "–", "—"):
        return 0.0
    m = re.fullmatch(r"\(\s*([\d.]+)\s*\)?", c)
    return -float(m[1]) if m else float(c.rstrip("%"))


is_num = lambda c: re.fullmatch(r"\$?\s*\(?\s*[\d,]*\.?\d+\s*\)?%?", c) is not None or c in ("-", "–", "—")


def row(sid, label, n, after=None, nth=0, span=None):
    """The first n numbers of the first row whose first cell matches the label, after the nth row matching 'after' (-1: the last), within 'span' rows."""
    load(sid)
    a = 0
    if after:
        hits = [i for i, l in enumerate(ROWS[sid]) if re.search(after, norm(l), re.I)]
        assert hits, (sid, "no row matches", after)
        a = hits[nth] + 1
    for line in ROWS[sid][a:a + span if span else None]:
        r = [norm(c) for c in line.split(" | ")]
        if re.fullmatch(label, r[0], re.I):
            v = [c for c in r[1:] if is_num(c)]
            if len(v) >= n:
                need(sid, line)
                return [num(c) for c in v[:n]]
    raise SystemExit(f"{sid}: no row {label!r} with {n} numbers after {after!r}")


def prices():
    c = retro_tool.chart("GD")
    q, off = c["indicators"]["quote"][0], c["meta"]["gmtoffset"]
    day = lambda t: dt.datetime.fromtimestamp(t + off, dt.timezone.utc).date().isoformat()
    assert max(day(v["date"]) for v in c["events"]["splits"].values()) == "2006-03-27", "a split after 2006 needs its encoding"
    return {day(t): (q["high"][i], q["low"][i], q["close"][i]) for i, t in enumerate(c["timestamp"]) if q["close"][i] is not None}


PX = prices()
DAYS = sorted(PX)


def published(sid):
    r = ACC[SRC[sid][0]]
    t = dt.datetime.fromisoformat(r[1].replace("Z", "+00:00")).astimezone(ET)
    d = t.date().isoformat()
    if t.hour >= 16:
        return next(x for x in DAYS if x > d), f"accepted {d} {t:%H:%M} ET, after the close: dated the next trading day", t
    if d not in PX:                   # the exchange was closed on 2012-10-29 and 10-30 (the storm Sandy)
        assert d == "2012-10-30", (sid, d, "not a trading day")
        return next(x for x in DAYS if x > d), f"accepted {d} {t:%H:%M} ET, the exchange closed: dated the next trading day", t
    return d, f"accepted {d} {t:%H:%M} ET, " + ("before the open" if (t.hour, t.minute) < (9, 30) else "during the session"), t


PUB = {k: published(k) for k in SRC}
assert all(LAST < p[0] <= LATE for p in PUB.values()) and [p[0] for p in PUB.values()] == sorted(p[0] for p in PUB.values())
pub = lambda sid: PUB[sid][0]
pct = lambda a, b: round((b / a - 1) * 100 + 0.0, 1)

# ── prices: the 10-Ks' quarterly high and low against Yahoo's, on the company's own quarters (the 10-Qs' cover pages) ──
QEND = {2009: ("04-05", "07-05", "10-04"), 2010: ("04-04", "07-04", "10-03"), 2011: ("04-03", "07-03", "10-02"), 2012: ("04-01", "07-01", "09-30")}
nprice, worst = 0, (0, None)
for sid, last, up in (("GD37", 2009, False), ("GD45", 2010, True), ("GD53", 2011, True), ("GD61", 2012, True)):
    hi, lo = row(sid, "High", 8, r"^Market price range", -1), row(sid, "Low", 8, r"^Market price range", -1)
    for i in range(8):                # FY2009: the latest quarter first within each year, the latest year first; from FY2010: in order of time
        y, q = (last - 1 + i // 4, 1 + i % 4) if up else (last - i // 4, 4 - i % 4)
        if y < 2009:
            continue
        e = (f"{y - 1}-12-31",) + tuple(f"{y}-{x}" for x in QEND[y]) + (f"{y}-12-31",)
        ds = [d for d in DAYS if e[q - 1] < d <= e[q]]
        for printed, got in ((hi[i], max(PX[d][0] for d in ds)), (lo[i], min(PX[d][1] for d in ds))):
            nprice += 1
            worst = max(worst, (abs(got / printed - 1), f"{y} Q{q} {sid}: {printed} printed, {got:.2f} at Yahoo"))
print(f"price check: {nprice} figures, largest difference {worst[0] * 100:.2f}% ({worst[1]})")
assert worst[0] < 0.015

# ── the 10-Ks' five-year tables ──
FIVE, TEN_K = {}, {"GD37": 2009, "GD45": 2010, "GD53": 2011, "GD61": 2012}
AFT = r"^ITEM 6\. SELECTED FINANCIAL DATA$"
for sid, last in TEN_K.items():
    load(sid)
    k = next(i for i, l in enumerate(ROWS[sid]) if re.search(AFT, norm(l)))
    ys = next([int(c) for c in re.findall(r"\| (20\d\d)(?= |$)|^(20\d\d)(?= \|)", l) for c in c if c] for l in ROWS[sid][k:k + 6] if len(re.findall(r"\b20\d\d\b", l)) == 5)
    assert sorted(ys) == list(range(last - 4, last + 1)), (sid, ys)
    g = lambda lab, sub=AFT: row(sid, lab, 5, sub, span=45)
    d = {"rev": g("Revenues"), "op": g("Operating earnings"), "tx": g("Provision for income taxes, net"), "ni": g(r"Earnings(?: \(loss\))? from continuing operations"), "bl": g("Total backlog"),
         "eps": g(r"Continuing operations(?: \(b\))?"), "sh": row(sid, "Diluted", 5, r"^Weighted average shares outstanding:$", 0, 4)}
    FIVE[sid] = {y: {n: v[i] for n, v in d.items()} for i, y in enumerate(ys)}
    for y, v in FIVE[sid].items():
        assert abs(v["ni"] / v["sh"] - v["eps"]) < 0.02, (sid, y)
for y in range(2006, 2013):           # no later 10-K restates a year's revenue, operating earnings or EPS
    vs = {(FIVE[s][y]["rev"], FIVE[s][y]["op"], FIVE[s][y]["eps"], FIVE[s][y]["sh"], FIVE[s][y]["bl"]) for s in TEN_K if y in FIVE[s]}
    if len(vs) > 1:
        print(f"  {y}: the 10-Ks differ: {vs}")

# ── 2012: the release's own figures without the charges it lists (exhibits C, E and G) ──
R12 = "GD60"
need(R12, "Adjusted 2012 full-year earnings from continuing operations were $2.3 billion, or $6.48 per share fully diluted. On a GAAP basis the company reported a loss from continuing operations of $332 million for 2012, or $0.94 per share fully diluted.")
need(R12, "Adjusting for the impact of those charges, non-GAAP fourth-quarter 2012 earnings from continuing operations were $491 million or $1.39 per share, fully diluted.")
need(R12, "Company-wide operating margins on a non-GAAP basis were 10.1 percent for the fourth quarter and 11.4 percent for the year.")
XC = r"^CALCULATION OF ADJUSTED NON-GAAP EARNINGS FROM CONTINUING OPERATIONS AND$"
xc = lambda lab: row(R12, lab, 2, XC, 0, 30)
ADJ_EPS, ADJ_NI, ADJ_SH, TAXFX = (xc(l) for l in ("Adjusted non-GAAP diluted earnings per share from continuing operations", "Adjusted non-GAAP earnings from continuing operations",
                                                  "Diluted weighted average shares outstanding", r"Tax effects \(f\)"))
ITEMS = [xc(l) for l in (r"Goodwill impairment \(a\)", r"Intangible asset impairments \(a\)", r"Contract disputes accruals \(b\)", r"Restructuring-related charges \(c\)", r"Inventory-related charges \(d\)",
                         r"Debt retirement charge \(e\)")]
ADJ_REV, ADJ_OP = [], []
for n in (0, 1):                      # the exhibit's quarter, then its year: GAAP, adjustments, adjusted
    hits = [i for i, l in enumerate(ROWS[R12]) if re.match("GAAP(?:Fourth Quarter|Twelve Months)2012", l)]
    line = [l for l in ROWS[R12][hits[n]:hits[n] + 15] if l.startswith("Total | ")][:2]
    v = [[num(c) for c in need(R12, l).split(" | ")[1:]] for l in line]
    assert all(a + b == c for a, b, c in v), v
    ADJ_REV.append(v[0][2]), ADJ_OP.append(v[1][2])
assert ADJ_EPS == [1.39, 6.48] and all(abs(ADJ_NI[i] / ADJ_SH[i] - ADJ_EPS[i]) < 0.01 for i in (0, 1))
assert [round(o / r * 100, 1) for o, r in zip(ADJ_OP, ADJ_REV)] == [10.1, 11.4]
X12 = "before goodwill and intangible asset impairments, contract disputes accruals, restructuring, inventory and debt retirement charges"

# ── history vintages ──
A_CO = {2000: "$2.015", 2001: "$2.255"}
WHY = {
    "GD37": ("U.S. defense spending historically has been driven by perceived threats to national security.", "In each of the past three years, over two-thirds of our revenues were from the U.S. government.", "Our after-tax cash cost would be approximately $715."),
    "GD45": ("U.S. defense spending historically has been driven by perceived threats to national security.", "In each of the past three years, more than two-thirds of our revenues were from the U.S. government.", "Our after-tax cash cost would be approximately $725."),
    "GD53": ("U.S. defense spending has been driven by perceived threats to national security.", "In each of the past three years, more than two-thirds of our revenues were from the U.S. government.", "Our after-tax cash cost would be approximately $735."),
    "GD61": ("U.S. defense spending is driven by threats to national security.", "In each of the past three years, approximately two-thirds of our revenues were from the U.S. government.", "Our after-tax cash cost would be approximately $740."),
}
CLOUD = {
    "GD53": ("A provider of enterprise services and cloud computing to the U.S. Department of Defense (on July 15).", "the group’s information-technology services go mostly to government agencies, and the FY2011 10-K names cloud computing once, as what a company it bought provides to the Department of Defense"),
    "GD61": ("We are also at the forefront of cloud technologies and services.", "the group’s information-technology services go mostly to government agencies, and the FY2012 10-K names the cloud three times, always as a service General Dynamics itself offers"),
}
GR = {"Aerospace": "aero", "Combat Systems": "combat", "Marine Systems": "marine", "Information Systems and Technology": "ist"}
hist = {k: dict(old["history_vintages"][-1][k]) for k in ("eps_normalized", "revenue_usd_b", "diluted_shares_m", "eps_detail", "shares_detail", "revenue_sources")}
vintages = []
for sid, y in TEN_K.items():
    doc, FY, d, p = f"FY{y} 10-K", f"FY{y % 100:02d}", FIVE[sid][y], FIVE[sid][y - 1]
    for yy, v in sorted(FIVE[sid].items()):
        Y = str(yy)
        hist["revenue_usd_b"][Y], hist["revenue_sources"][Y] = round(v["rev"] / 1000, 4), sid
        if yy == 2012:
            hist["eps_normalized"][Y], hist["diluted_shares_m"][Y] = ADJ_EPS[1], ADJ_SH[1]
            hist["eps_detail"][Y] = {"figure": ADJ_EPS[1], "printed": ADJ_EPS[1], "source": R12, "divided_by": 1, "basis": f"the company's, {X12}", "reported": v["eps"], "reported_source": sid}
            hist["shares_detail"][Y] = {"printed_m": ADJ_SH[1], "source": R12, "times": 1}
        else:
            hist["eps_normalized"][Y], hist["diluted_shares_m"][Y] = v["eps"], v["sh"]
            hist["eps_detail"][Y] = {"figure": v["eps"], "printed": v["eps"], "source": sid, "divided_by": 1, "basis": "GAAP"}
            hist["shares_detail"][Y] = {"printed_m": v["sh"], "source": sid, "times": 1}
    h = {k: {yy: v[yy] for yy in sorted(v) if y - 10 < int(yy) <= y} for k, v in hist.items()}
    assert all(list(v) == [str(yy) for yy in range(y - 9, y + 1)] for v in h.values()) and min(h["eps_normalized"].values()) > 0
    cited = set(h["revenue_sources"].values()) | {x["source"] for k in ("eps_detail", "shares_detail") for x in h[k].values()}
    src = [sid] + [s for s in list(old["sources"]) + list(SRC) if s in cited and s != sid]
    pt = row(sid, "Earnings from continuing operations before income taxes", 3)
    pt = pt[ [y, y - 1, y - 2].index(y) if y == 2009 else 2 ]
    assert pt - d["tx"] == d["ni"], (sid, pt, d)
    c, ocf = (dict(zip(FIVE[sid], row(sid, l, 5, AFT, span=45)))[y] for l in ("Cash and equivalents", "Net cash provided by operating activities"))
    bb = row(sid, "Purchases of common stock", 3)[0 if y == 2009 else 2]
    k1, k2, k3 = (need(sid, s) for s in WHY[sid])
    assert not re.search(r"(?i)\bcyclical", TXT[sid]), (sid, "the 10-K uses the word: read it")
    groups = []
    for G in GR:                      # the segment note: revenues of three years beside operating earnings
        line = next(l for l in ROWS[sid] if norm(l.split(" | ")[0]) == G and l.count(" | ") in (6, 9) and all(is_num(norm(x)) and num(x) > 1500 for x in l.split(" | ")[1:4]))
        need(sid, line)
        v = [num(x) for x in line.split(" | ")[1:4]]
        v = v if y == 2009 else v[::-1]
        groups.append([G, round(v[0] / 1000, 3), pct(v[1], v[0])])
    assert round(sum(x[1] for x in groups), 3) == round(d["rev"] / 1000, 3), (sid, groups, d["rev"])
    co = [yy for yy in A_CO if str(yy) in h["eps_normalized"]]
    text = "diluted EPS from continuing operations, each year from the latest 10-K that reports it"
    if co:
        text += "; " + ", ".join(f"{yy} {A_CO[yy]}" for yy in co) + " before favorable tax benefits, as the FY2001 10-K compares them (" + ", ".join(f"${h['eps_detail'][str(yy)]['reported']:.3f}".rstrip("0") for yy in co) + " as reported)"
    if y < 2012:
        text += "; figures printed before the 2-for-1 split of 2006-03-27 are halved"
    v_ = {
        "published": pub(sid), "doc": doc, "sources": src, "company": "General Dynamics Corporation", "exchange": "NYSE", "fy_label": FY, "kind": "DURABLE",
        "why": f"'{k1.rstrip('.')}' ({doc}, Item 1A): the 10-K does not call its markets cyclical, so DURABLE (the LMT reading); '{k2.rstrip('.')}' (Item 1A)",
        **h, "normalization": text, "pe_window_start": None,
        "prev_fy_op_margin": round(d["op"] / d["rev"] * 100, 2), "prev_fy_op_margin_note": f"operating earnings ${d['op']:,.0f}M / net sales ${d['rev']:,.0f}M ({doc})",
        "prev_fy_pretax_margin": round(pt / d["rev"] * 100, 2), "prev_fy_pretax_margin_note": f"earnings from continuing operations before income taxes ${pt:,.0f}M / net sales ${d['rev']:,.0f}M ({doc})",
        "prev_fy_sales_growth": pct(p["rev"], d["rev"]), "prev_fy_backlog_pct": pct(p["bl"], d["bl"]), "prev_fy_op_growth": pct(p["op"], d["op"]),
        "tax_rate": round(d["tx"] / pt, 4), "tax_note": f"provision for income taxes ${d['tx']:,.0f}M / earnings before income taxes ${pt:,.0f}M ({doc})",
        "cash_b": round(c / 1000, 3), "cash_label": FY, "cash_words": "cash and equivalents", "ocf_b": round(ocf / 1000, 3), "cash_return_text": f"common stock purchased ${-bb:,.0f}M in {y} ({doc})",
        "key_head": "The 10-K ties defense spending\n  to threats to national security; ",
        "litigation": f"should it finally lose the A-12\n  contract litigation, the {doc} puts its after-tax cash cost at about ${re.search(r'approximately .(\d+)', k3)[1]}M.",
        "business_line": old["history_vintages"][-1]["business_line"], "groups": groups, "groups_basis": f"{FY} net sales by group ({doc})"}
    if sid in CLOUD:
        need(sid, CLOUD[sid][0])
        n_cloud = len(re.findall(r"(?i)\bcloud", TXT[sid]))
        assert n_cloud == {"GD53": 1, "GD61": 3}[sid], (sid, n_cloud)
        v_["theme_reads"] = {"CLOUD": CLOUD[sid][1]}
    else:
        assert not re.search(r"(?i)\bcloud", TXT[sid])
    vintages.append(v_)

# ── the quarterly releases ──
ORD, CUM = {1: "First", 2: "Second", 3: "Third", 4: "Fourth"}, {2: "Six Months", 3: "Nine Months", 4: "Twelve Months"}
PT = r"Earnings(?: \(loss\))?(?: from continuing operations)? before income taxes"
NI = r"(?:Earnings(?: \(loss\))? from continuing operations|Net earnings)"
OPE = r"Operating earnings(?: \(loss\))?"


def rel(sid, q, y):
    """The quarter and the year to date of one release, each [this year, a year ago], whichever column comes first."""
    qh, ch = rf"^{ORD[q]} Quarter \| Variance$", rf"^{CUM.get(q)} \| Variance$"
    o = {}
    for key, hd in (("q", qh), ("ytd", ch if q > 1 else qh)):
        load(sid)
        hits = [i for i, l in enumerate(ROWS[sid]) if re.search(hd, norm(l))]
        assert len(hits) == 2, (sid, hd, hits)
        for i in hits:
            m = re.fullmatch(r"(20\d\d) \| (20\d\d)%", norm(ROWS[sid][i + 1]))
            assert m and {int(m[1]), int(m[2])} == {y, y - 1}, (sid, ROWS[sid][i + 1])
            need(sid, ROWS[sid][i + 1])
        flip = lambda v: v if int(m[1]) == y else v[::-1]
        g = lambda lab, nth=0: flip(row(sid, lab, 2, hd, nth, 32))
        o[key] = {"rev": g("Revenues"), "op": g(OPE), "ni": g(NI), "pt": g(PT), "tx": g("Provision for income taxes")}
        j = next(k for k in range(hits[0], hits[0] + 34) if re.match(r"(?i)earnings(?: \(loss\))? per share\s*[-—–]\s*diluted", ROWS[sid][k]))
        line = ROWS[sid][j] if " | " in ROWS[sid][j] else ROWS[sid][j + 1]
        assert " | " in ROWS[sid][j] or line.lower().startswith("continuing operations |"), (sid, line)
        need(sid, line)
        o[key]["eps"] = flip([num(c) for c in line.split(" | ")[1:] if is_num(norm(c))][:2])
        o[key]["sh"] = flip(row(sid, r"Diluted weighted average shares outstanding(?: \(in millions\))?", 2, hd, 0, 40))
        a = hits[1] + next(k for k, l in enumerate(ROWS[sid][hits[1]:]) if norm(l) == "Revenues:")
        b = hits[1] + next(k for k, l in enumerate(ROWS[sid][hits[1]:]) if re.fullmatch(OPE + ":", norm(l)))
        for name, at in (("grev", a), ("gop", b)):
            o[key][name] = {}
            for G in list(GR) + (["Corporate"] if name == "gop" else []):
                line = next(l for l in ROWS[sid][at:at + 8] if norm(l.split(" | ")[0]) == G)
                need(sid, line)
                o[key][name][G] = flip([num(norm(x)) for x in line.split(" | ")[1:3]])
        for t in (0, 1):
            assert sum(v[t] for v in o[key]["grev"].values()) == o[key]["rev"][t] and sum(v[t] for v in o[key]["gop"].values()) == o[key]["op"][t], (sid, key, t)
            assert o[key]["pt"][t] - o[key]["tx"][t] == o[key]["ni"][t], (sid, key, t)
            assert abs(o[key]["ni"][t] / o[key]["sh"][t] - o[key]["eps"][t]) < 0.02, (sid, key, t)
    return o


def backlog(sid, q, y):
    """Total backlog (funded and unfunded) by group at the end of a quarter, from the release's own table."""
    load(sid)
    i = next(i for i, l in enumerate(ROWS[sid]) if re.match(rf"{ORD[q]} Quarter {y}(?: \||$)", l) and ROWS[sid][i + 1].startswith("Aerospace |"))
    r = {}
    for line in ROWS[sid][i + 1:i + 6]:
        c = [norm(x) for x in line.split(" | ")]
        need(sid, line)
        r[c[0]] = num(c[3])
        assert num(c[1]) + num(c[2]) == num(c[3]), (sid, line)
    assert sum(r[G] for G in GR) == r["Total"], (sid, r)
    return r


def deliveries(sid, y):
    """Green aircraft delivered in the quarter: [this year, a year ago]."""
    load(sid)
    i = next(i for i, l in enumerate(ROWS[sid]) if re.match(r"(?:Gulfstream )?Green Deliveries \(units\)", l))
    ys = [int(x) for x in re.findall(r"20\d\d", need(sid, ROWS[sid][i - 1]))][:2]
    line = next(l for l in ROWS[sid][i:i + 5] if l.startswith("Total |"))
    need(sid, line)
    v = [int(num(x)) for x in line.split(" | ")[1:3]]
    assert set(ys) == {y, y - 1}
    return v if ys[0] == y else v[::-1]


CASHED = {}


def cash(sid, y):
    """Common stock purchased and dividends paid, this year to date (the cash flow statement's column)."""
    i = next(i for i, l in enumerate(ROWS[sid]) if "CONSOLIDATED STATEMENT" in l and "CASH FLOWS" in l)
    ys = [int(x) for l in ROWS[sid][i:i + 6] for x in re.findall(r"\b(20\d\d)\b", l)][:2]
    assert set(ys) == {y, y - 1}, (sid, ys)
    k = ys.index(y)
    return -row(sid, "Purchases of common stock", 2)[k], -row(sid, "Dividends paid", 2)[k]


PRINTS = [("GD36", 4, 2009), ("GD38", 1, 2010), ("GD40", 2, 2010), ("GD42", 3, 2010), ("GD44", 4, 2010), ("GD46", 1, 2011), ("GD48", 2, 2011), ("GD50", 3, 2011), ("GD52", 4, 2011), ("GD54", 1, 2012),
          ("GD56", 2, 2012), ("GD58", 3, 2012), ("GD60", 4, 2012), ("GD62", 1, 2013), ("GD64", 2, 2013), ("GD66", 3, 2013)]
NOTE = {               # one-off items a release names: one sentence, quoted
    "GD52": "Fourth-quarter earnings were impacted by charges taken at the company’s Switzerland-based aircraft-completions business totaling $189 million.",
    "GD54": "Combat Systems’ operating earnings and margins were negatively impacted in the quarter by $67 million in non-cash out-of-period accounting adjustments in its European operations. These adjustments reduced the company’s fully diluted earnings per share by $0.13 in the quarter.",
    "GD58": "Margins in the most recent quarter include the impact of a $25 million charge in the Information Systems and Technology group to revalue a portion of its ruggedized-computer inventory."}
MONTH = ["", "January", "February", "March", "April", "May", "June", "July", "August", "September", "October", "November", "December"]
NEXT = {1: "Q2 {y} print (late July)", 2: "Q3 {y} print (late October)", 3: "Q4 {y} print (late January)", 4: "Q1 {n} print (late April)"}
OWN = {(p["fy"], p["q"]): {"rev": p["raw"]["rev_m"], "op": p["raw"].get("op_reported_m", p["raw"]["op_m"]), "eps": p["eps_q"], "sh": p["diluted_shares_m"], "bl": p["raw"]["backlog_m"], "dl": p["raw"]["deliveries"]} for p in old["prints"]}
prints = []
for sid, q, y in PRINTS:
    o, b, b0, dl = rel(sid, q, y), backlog(sid, q, y), backlog(sid, q, y - 1), deliveries(sid, y)
    m = o["q"]
    own = OWN[(y - 1, q)]
    for k, now in (("rev", m["rev"][1]), ("op", m["op"][1]), ("eps", m["eps"][1]), ("sh", m["sh"][1]), ("bl", b0["Total"]), ("dl", dl[1])):
        if own[k] != now:
            print(f"  {y} Q{q}: the year-ago {k} is {now}, {own[k]} in that quarter's own release")
    OWN[(y, q)] = {"rev": m["rev"][0], "op": m["op"][0], "eps": m["eps"][0], "sh": m["sh"][0], "bl": b["Total"], "dl": dl[0], "ni": m["ni"][0], "ytd": o["ytd"]}
    d, how, t = PUB[sid]
    assert t.weekday() == 2 and t.hour < 16, (sid, t)
    bb, dv = cash(sid, y)
    when = {1: "in the first quarter", 2: "in the first half", 3: "in the first nine months", 4: "in the year"}[q]
    adj = sid == R12
    r = {"rev_m": m["rev"][0], "rev_prior_m": m["rev"][1], "op_m": ADJ_OP[0] if adj else m["op"][0], "op_prior_m": m["op"][1], "backlog_m": b["Total"], "backlog_prior_m": b0["Total"],
         "diluted_shares_m": ADJ_SH[0] if adj else m["sh"][0], "deliveries": dl[0], "deliveries_prior": dl[1], "aero_backlog_m": b["Aerospace"], "aero_backlog_prior_m": b0["Aerospace"]}
    if adj:
        r.update(margin_rev_m=ADJ_REV[0], op_reported_m=m["op"][0])
    mg, mg0 = r["op_m"] / r.get("margin_rev_m", r["rev_m"]) * 100, r["op_prior_m"] / r["rev_prior_m"] * 100
    e = ADJ_EPS[0] if adj else m["eps"][0]
    p = {"quarter": f"Q{q} {y}", "fy": y, "q": q, "published": d, "source": sid, "release": f"{MONTH[t.month][:3]} {t.day}",
         "release_time": f"{'before the open' if (t.hour, t.minute) < (9, 30) else 'during the session'} on {MONTH[t.month][:3]} {t.day}: 8-K accepted {t:%H:%M} ET",
         "raw": r, "sales_b": round(r["rev_m"] / 1000, 3), "sales_pct": pct(r["rev_prior_m"], r["rev_m"]), "backlog_pct": pct(r["backlog_prior_m"], r["backlog_m"]),
         "op_pct": pct(r["op_prior_m"], r["op_m"]), "op_margin": round(mg, 2), "op_margin_bp": round((mg - mg0) * 100, 1),
         "eps_q": e, "eps_q_prior": m["eps"][1], "eps_pct": pct(m["eps"][1], e), "diluted_shares_m": r["diluted_shares_m"], "next_print": NEXT[q].format(y=y, n=y + 1),
         "cash_return_text": f"common stock purchased ${bb:,.0f}M and dividends ${dv:,.0f}M {when} (Q{q} {y} release)"}
    if sid == "GD62":                 # the statement shows no cash paid: the purchases settled later and the first dividend of 2013 was paid in December 2012
        assert (bb, dv) == (0, 0)
        p["cash_return_text"] = f"'{need(sid, 'The company repurchased 1 million outstanding shares on the open market in the first quarter, at an average price per share of $70').rstrip('.')}' (Q1 2013 release)"
    if sid in NOTE:
        p["note"] = f"the release: '{need(sid, NOTE[sid]).rstrip('.')}'"
    if adj:
        p["eps_reported"] = m["eps"][0]
        p["note"] = (f"operating earnings, margin and EPS are the release's figures {X12}; as reported an operating loss of ${-m['op'][0]:,.0f}M and a loss of ${-m['eps'][0]:.2f} a share; "
                     f"net sales as reported")
    if q == 4:
        a = o["ytd"]
        ar, ao = (ADJ_REV[1], ADJ_OP[1]) if adj else (a["rev"][0], a["op"][0])
        tx, pt = a["tx"][0], a["pt"][0]
        if adj:                       # the exhibit's own lines: the charges before tax, and their tax effect
            tx, pt = tx - TAXFX[1], pt + sum(i[1] for i in ITEMS)
            assert pt - tx == ADJ_NI[1], (pt, tx, ADJ_NI)
        mark = " before the charges this release lists" if adj else ""
        ey = ADJ_EPS[1] if adj else a["eps"][0]
        p["fy_actual"] = {
            "fy": y, "fy_label": f"FY{y % 100:02d}", "eps_normalized": ey, "eps_reported": a["eps"][0], "revenue_usd_b": round(a["rev"][0] / 1000, 3), "diluted_shares_m": ADJ_SH[1] if adj else a["sh"][0],
            "normalization_note": f"{y} ${ey:.2f} (Q4 {y} release{f'; {X12}; a loss of ${-a['eps'][0]:.2f} as reported' if adj else ''})", "op_margin": round(ao / ar * 100, 2),
            "pretax_margin": round(pt / ar * 100, 2),
            "pretax_margin_note": f"earnings from continuing operations before income taxes{mark} ${pt:,.0f}M / net sales{mark} ${ar:,.0f}M (Q4 {y} release)",
            "sales_growth": pct(a["rev"][1], a["rev"][0]), "backlog_pct": p["backlog_pct"], "op_growth": pct(a["op"][1], ao),
            "tax_rate": round(tx / pt, 4), "tax_note": f"provision for income taxes{mark} ${tx:,.0f}M / earnings before income taxes{mark} ${pt:,.0f}M",
            "groups": [[G, round(v[0] / 1000, 3), pct(v[1], v[0])] for G, v in a["grev"].items()], "groups_basis": f"FY{y % 100:02d} net sales by group (Q4 {y} release)"}
        k, v = next((s, x) for s, x in zip(TEN_K, vintages) if x["fy_label"] == p["fy_actual"]["fy_label"])
        f = FIVE[k][y]
        assert (f["rev"], f["op"], f["ni"], f["eps"], f["sh"], f["tx"], f["bl"]) == (a["rev"][0], a["op"][0], a["ni"][0], a["eps"][0], a["sh"][0], a["tx"][0], b["Total"]), (y, "the release and the 10-K differ")
        assert v["groups"] == p["fy_actual"]["groups"], (y, v["groups"], p["fy_actual"]["groups"])
        if adj:                       # the 10-K gives no figure without the charges: the release's stand
            assert "6.48" not in TXT[k] and "non-GAAP earnings" not in TXT[k]
            A = p["fy_actual"]
            v.update(prev_fy_op_margin=A["op_margin"], prev_fy_op_margin_note=f"operating earnings before the charges the Q4 2012 release lists ${ao:,.0f}M / net sales on the same basis ${ar:,.0f}M (2.64% as reported)",
                     prev_fy_pretax_margin=A["pretax_margin"], prev_fy_pretax_margin_note=A["pretax_margin_note"], prev_fy_op_growth=A["op_growth"], tax_rate=A["tax_rate"],
                     tax_note=A["tax_note"] + " (Q4 2012 release)", normalization=v["normalization"] + f"; 2012 $6.48 {X12} (a loss of $0.94 as reported; Q4 2012 release)")
            assert round(f["op"] / f["rev"] * 100, 2) == 2.64
        for n in ("rev", "op", "ni"):
            s = sum(OWN[(y, i)][n] for i in (1, 2, 3, 4)) if (y, 1) in OWN and "ni" in OWN[(y, 1)] else None
            if s is not None and s != a[n][0]:
                print(f"  {y} {n}: the quarters' own releases add to {s}, the year is {a[n][0]}")
    prints.append(p)

# ── guides: company-wide figures, each quoted ──
GUIDES = [
    ("GD36", 2010, "Q4 2009 release", "we expect 2010 earnings to be in the range of $6.40 to $6.50 per share, fully diluted"),
    ("GD40", 2010, "Q2 2010 release", "we now expect full-year 2010 earnings from continuing operations to be $6.60 to $6.65 per share, fully diluted"),
    ("GD42", 2010, "Q3 2010 release", "we are increasing our expectations for full-year 2010 earnings from continuing operations to the range of $6.70 to $6.75 per share, fully diluted"),
    ("GD44", 2011, "Q4 2010 release", "we expect 2011 earnings to be in the range of $7.00 to $7.10 per share, fully diluted"),
    ("GD48", 2011, "Q2 2011 release", "we now expect full-year 2011 earnings from continuing operations to be $7.15 to $7.20 per share, fully diluted"),
    ("GD54", 2012, "Q1 2012 release", "we expect full-year earnings per share to be in the $7.10 to $7.20 range"),
    ("GD56", 2012, "Q2 2012 release", "I believe it is prudent to revise the full-year earnings guidance range downward to $7.00 to $7.10 per share, fully diluted"),
    ("GD60", 2013, "Q4 2012 release", "we anticipate earnings per share from continuing operations to be in the range of $6.60 to $6.70")]
guides = []
for sid, fy, doc, words in GUIDES:
    v = [float(x) for x in re.findall(r"\$(\d+\.\d\d)", need(sid, words))]
    assert len(v) == 2 and v[0] < v[1]
    guides.append({"fy": fy, "published": pub(sid), "source": sid, "doc": doc, "eps_guide": v, "eps_words": words})
for sid, *_ in PRINTS:                # the other releases state no range for a year
    if sid not in {g[0] for g in GUIDES}:
        body = TXT[sid].split("EXHIBIT A")[0]
        assert not re.search(r"(?i)\b(?:expect|anticipate|guidance|outlook)\b[^.]*\$\d", body), (sid, "a guide sentence is not encoded")

# ── sales by group, as the 10-Ks and 10-Qs expect them: display only (the company gives no total, and none is derived) ──
A, C, M, I = GR
GROUPS_WORDS = [
    ("GD37", 2010, "FY2009 10-K", {A: ("a low- to mid-single-digit percentage increase in the Aerospace group’s revenues in 2010", "up low to mid single digits"), C: ("4 to 5 percent revenue growth in Combat Systems in 2010", "4-5%"),
                                  M: ("7 to 8 percent revenue growth in Marine Systems in 2010", "7-8%"), I: ("to grow by 8 to 9 percent in 2010", "8-9%")}),
    ("GD39", 2010, "Q1 2010 10-Q", {A: ("full-year Aerospace revenues to increase in the low- to mid-single-digit percent range in 2010", "up low to mid single digits"), C: ("full-year 2010 revenue growth in Combat Systems of approximately 4 to 5 percent", "about 4-5%"),
                                   M: ("resulting in full-year revenue growth of approximately 7 to 8 percent", "about 7-8%"), I: ("in the Information Systems and Technology group of approximately 8 to 9 percent", "about 8-9%")}),
    ("GD41", 2010, "Q2 2010 10-Q", {A: ("full-year 2010 Aerospace revenues to increase in the low- to mid-single-digit percent range", "up low to mid single digits"), C: ("full-year 2010 Combat Systems revenues to be flat to down slightly", "flat to down slightly"),
                                   M: ("resulting in full-year revenue growth of approximately 5 percent over 2009", "about 5%"), I: ("full-year 2010 revenue growth of approximately 8 to 9 percent", "about 8-9%")}),
    ("GD43", 2010, "Q3 2010 10-Q", {A: ("full-year 2010 Aerospace revenues to increase in the mid-single-digit percent range", "up mid single digits"), C: ("full-year 2010 Combat Systems revenues to be approximately $9 billion", "about $9B"),
                                   M: ("full-year revenue growth of close to 5 percent over 2009", "close to 5%"), I: ("full-year 2010 revenue growth of approximately 8 to 8.5 percent", "about 8-8.5%")}),
    ("GD45", 2011, "FY2010 10-K", {A: ("an increase of approximately 15 to 16 percent in the group’s revenues in 2011", "about 15-16%"), C: ("Combat Systems revenues to remain in the $9 billion range in 2011", "about $9B"),
                                  M: ("the Marine Systems group’s revenues in 2011 to remain near 2010 levels", "near 2010"), I: ("to grow approximately 3 to 5 percent in 2011", "about 3-5%")}),
    ("GD47", 2011, "Q1 2011 10-Q", {A: ("full-year 2011 Aerospace revenues to increase approximately 15 to 16 percent", "about 15-16%"), C: ("full-year 2011 Combat Systems revenues to be approximately $9 billion", "about $9B"),
                                   M: ("Marine Systems 2011 revenues to remain near 2010 revenues", "near 2010"), I: ("full-year revenues in the Information Systems and Technology group to grow approximately 3 to 5 percent", "about 3-5%")}),
    ("GD49", 2011, "Q2 2011 10-Q", {A: ("full-year 2011 Aerospace revenues to increase approximately 14 to 15 percent", "about 14-15%"), C: ("full-year 2011 Combat Systems revenues to be approximately $9 billion", "about $9B"),
                                   M: ("Marine Systems 2011 revenues to remain near 2010 revenues", "near 2010"), I: ("full-year revenues in the Information Systems and Technology group to approximate 2010 levels", "about flat")}),
    ("GD51", 2011, "Q3 2011 10-Q", {A: ("full-year 2011 Aerospace group revenues to increase approximately 13 percent", "about 13%"), C: ("full-year 2011 Combat Systems revenues to approach $9 billion", "approaching $9B"),
                                   M: ("Marine Systems 2011 revenues to remain near 2010 levels", "near 2010"), I: ("to be down 2 to 3 percent from 2010 levels", "down 2-3%")}),
    ("GD53", 2012, "FY2011 10-K", {A: ("an increase of approximately 15 percent in the group’s revenues in 2012", "about 15%"), C: ("the Combat Systems group’s revenues to decrease to approximately $8.5 billion in 2012", "down to about $8.5B"),
                                  M: ("the Marine Systems group’s revenues in 2012 to decrease slightly from 2011", "down slightly"), I: ("2012 revenues in the Information Systems and Technology group to be consistent with 2011", "about flat")}),
    ("GD55", 2012, "Q1 2012 10-Q", {A: ("an increase of approximately 15 percent in the group’s revenues in 2012", "about 15%"), C: ("the Combat Systems group’s revenues to approximate $8.5 billion in 2012", "about $8.5B"),
                                   M: ("the Marine Systems group’s 2012 revenues to decrease slightly from 2011", "down slightly"), I: ("to be down approximately 5 percent from 2011", "down about 5%")}),
    ("GD57", 2012, "Q2 2012 10-Q", {A: ("an increase of approximately 15 percent in the group’s revenues in 2012", "about 15%"), C: ("the Combat Systems group’s revenues to approximate $8.5 billion in 2012", "about $8.5B"),
                                   M: ("the Marine Systems group’s 2012 revenues to decrease slightly from 2011", "down slightly"), I: ("to be down approximately 7 percent from 2011", "down about 7%")}),
    ("GD59", 2012, "Q3 2012 10-Q", {A: ("an increase of approximately 16 to 17 percent in the group’s revenues in 2012", "about 16-17%"), C: ("the Combat Systems group’s revenues to approximate $8.5 billion in 2012", "about $8.5B"),
                                   M: ("the Marine Systems group’s 2012 revenues to decrease slightly from 2011", "down slightly"), I: ("to be down 8 to 9 percent from 2011", "down 8-9%")}),
    ("GD61", 2013, "FY2012 10-K", {A: ("an increase of approximately 16 percent in the group’s revenues in 2013", "about 16%"), C: ("to be down approximately 6 percent from 2012", "down about 6%"),
                                  M: ("the Marine Systems group’s 2013 revenues to increase approximately 2 percent", "about 2%"), I: ("to be down approximately 5 percent from 2012", "down about 5%")}),
    ("GD63", 2013, "Q1 2013 10-Q", {A: ("an increase of approximately 16 percent in the group’s full-year revenues in 2013", "about 16%"), C: ("to be down 8 percent from 2012", "down 8%"),
                                   M: ("the Marine Systems group’s 2013 full-year revenues to remain near 2012 levels", "near 2012"), I: ("to be down approximately 5 percent from 2012", "down about 5%")}),
    ("GD65", 2013, "Q2 2013 10-Q", {A: ("an increase of approximately 17 percent in the group’s full-year revenues in 2013", "about 17%"), C: ("to be down nearly 15 percent from 2012", "down nearly 15%"),
                                   M: ("the Marine Systems group’s 2013 full-year revenues to remain near 2012 levels", "near 2012"), I: ("to be down approximately 2 percent from 2012", "down about 2%")}),
    ("GD67", 2013, "Q3 2013 10-Q", {A: ("an increase of approximately 17 percent in the group’s full-year revenues in 2013", "about 17%"), C: ("to be down nearly 20 percent from 2012", "down nearly 20%"),
                                   M: ("the Marine Systems group’s 2013 full-year revenues to remain near 2012 levels", "near 2012"), I: ("to be slightly lower than 2012", "slightly lower")})]
group_guides = []
for sid, fy, doc, w in GROUPS_WORDS:
    for q, _ in w.values():
        need(sid, q)
    group_guides.append({"fy": fy, "published": pub(sid), "source": sid, "doc": doc, "words": {k: v[1] for k, v in w.items()}, "quotes": {k: v[0] for k, v in w.items()}})

# ── dividends: each rate from the first filing read that states it ──
DIV = [("GD39", 0.42, "On March 3, 2010, our board of directors declared an increased quarterly dividend of $0.42 per share", "declared on March 3, 2010", "Q1 2010 10-Q"),
       ("GD47", 0.47, "On March 2, 2011, our board of directors declared an increased quarterly dividend of $0.47 per share", "declared on March 2, 2011", "Q1 2011 10-Q"),
       ("GD55", 0.51, "On March 7, 2012, our board of directors declared an increased quarterly dividend of $0.51 per share", "declared on March 7, 2012", "Q1 2012 10-Q"),
       ("GD62", 0.56, "in March, the board of directors increased the company’s quarterly dividend by 10 percent to $0.56 per share", "raised in March 2013", "Q1 2013 release")]
dividends = []
for sid, v, qt, w, doc in DIV:
    need(sid, qt)
    for s in SRC:                     # no earlier filing read states the rate
        if SRC[s][1] in (S8, SQ, S10) and pub(s) < pub(sid):
            assert f"quarterly dividend of ${v:.2f}" not in TXT[load(s)] and f"to ${v:.2f} per share" not in TXT[s], (s, v)
    dividends.append({"published": pub(sid), "source": sid, "quarterly": v, "note": f"${v:.2f} quarterly, {w} ({doc})", "quote": qt})

SOURCES = {sid: {"published": pub(sid), "filed": PUB[sid][1], "title": f"General Dynamics Corporation, {title}",
                 "url": f"https://www.sec.gov/Archives/edgar/data/40533/{acc.replace('-', '')}/{acc}.txt", "supports": sup} for sid, (acc, _, title, sup) in SRC.items()}
new = {"history_vintages": vintages, "prints": prints, "guides": guides, "group_guides": group_guides, "dividends": dividends}
facts = {}
for k, v in old.items():
    facts[k] = {**v, **SOURCES, **late["sources"]} if k == "sources" else v + new.get(k, []) + late[k] if isinstance(v, list) else v
facts["price_check_2010"] = f"The quarterly high and low prices of the 10-Ks for 2009-2012 ({nprice} comparisons) agree with Yahoo's within {int(worst[0] * 1000 + 1) / 10:.1f}%"
facts.update({k: v for k, v in sheet.items() if k not in facts})
text = json.dumps(facts, ensure_ascii=False, indent=1) + "\n"
json.dump(CHECK, open(os.path.join(DIR, "checklist_2010.json"), "w"), ensure_ascii=False)
if "--check" in sys.argv:
    same = open(OUT, encoding="utf-8").read() == text
    print("identical" if same else "DIFFERENT")
    sys.exit(not same)
open(OUT, "w", encoding="utf-8").write(text)
print(f"{len(SOURCES)} sources, {len(prints)} prints, {len(guides)} guides, {len(vintages)} vintages, {sum(map(len, CHECK.values()))} strings")
for v in vintages:
    print(v["published"], v["eps_normalized"], v["diluted_shares_m"], v["groups"], v["prev_fy_op_margin"], v["prev_fy_pretax_margin"], v["tax_rate"], v["cash_b"], v["ocf_b"], v["cash_return_text"])
for p in prints:
    print(p["quarter"], p["published"], p["release_time"][:18], p["sales_pct"], p["backlog_pct"], p["op_pct"], p["eps_pct"], p["op_margin"], p["op_margin_bp"], p["eps_q"], p["raw"]["deliveries"], p["cash_return_text"][:90])
