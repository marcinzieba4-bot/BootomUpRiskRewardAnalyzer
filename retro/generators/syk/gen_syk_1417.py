#!/usr/bin/env python3
"""Extend retro/facts/SYK.json with 2014-2017 (filings accepted 2014-01-01 to 2017-12-31), asserting that every earlier fact is
unchanged. Same discipline as gen_syk.py and gen_syk_1013.py: each raw figure is read from its own labelled row of a named table of
its own filing (the row text is kept in the fact and written to the verbatim checklist), every rate, margin and change is computed,
and every quote is asserted present in its own filing word for word. Only filings accepted on or before 2017-12-31 are read. The
downloads (keep them outside the repo, e.g. the session scratchpad):

    python3 retro/tools/edgar.py index 310764 <dir>
    python3 retro/tools/edgar.py fetch 310764 <dir> --from 2013-12-01 --to 2018-02-28 --forms 8-K 8-K/A 10-K 10-K/A

    python3 -I retro/generators/syk/gen_syk_1417.py --filings <dir> [--facts-in <2008-2013 sheet>] [--out retro/facts/SYK.json]
    python3 -I retro/tools/verbatim.py <dir>/checklist_syk_1417.json

--facts-in is the 2008-2013 sheet gen_syk_1013.py writes (default: retro/facts/SYK.json, which must then hold 2008-2013 only).
(The fetch reaches 2018-02-28 only so the listing is complete; nothing accepted after 2017-12-31 is read.)
What the batch reads and decides is in retro/README.md, "SYK 2014-2017".
"""
import argparse
import copy
import datetime as dt
import glob
import json
import os
import re
import sys
from zoneinfo import ZoneInfo

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(os.path.dirname(HERE)))
_ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
_ap.add_argument("--filings", required=True)
_ap.add_argument("--facts-in")
_ap.add_argument("--out")
_ap.add_argument("--checklist")
A = _ap.parse_args()
SP = os.path.abspath(A.filings)
sys.path.insert(0, os.path.join(REPO, "retro"))
import retro_tool  # noqa: E402

ET = ZoneInfo("America/New_York")
START, CUT = "2014-01-01", "2017-12-31"
CIK = 310764
ROWS = {r[3]: r for r in json.load(open(os.path.join(SP, "allrows.json")))}
chart = retro_tool.chart("SYK")
off = chart["meta"]["gmtoffset"]
TDAYS = sorted({dt.datetime.fromtimestamp(t + off, dt.timezone.utc).date().isoformat()
                for t, c in zip(chart["timestamp"], chart["indicators"]["quote"][0]["close"]) if c is not None})
old = json.load(open(A.facts_in or os.path.join(REPO, "retro", "facts", "SYK.json"), encoding="utf-8"))
assert all(s["published"] <= "2013-12-31" for s in old["sources"].values()), "--facts-in must be the 2008-2013 sheet"
f = copy.deepcopy(old)
CHECK = {}
TEXT = {}
norm = lambda s: re.sub(r"\s+", " ", s).strip()


def path(acc, pat):
    hits = glob.glob(os.path.join(SP, "*", acc, pat))
    assert len(hits) == 1, (acc, pat, hits)
    return hits[0]


def lines(p):
    if p not in TEXT:
        TEXT[p] = open(p, encoding="utf-8", errors="replace").read().splitlines()
    return TEXT[p]


def joined(p):
    return norm(" ".join(lines(p)))


def quote(p, s):
    """A sentence or fragment, word for word in its filing (whitespace collapsed); added to the checklist."""
    assert norm(s) in joined(p), (os.path.basename(p), s[:120])
    CHECK.setdefault(p, []).append(s)
    return s


def num(t):
    t = t.replace(",", "").replace("$", "").replace("%", "").strip()
    if t in ("—", "--", "–", "-", ""):
        return 0.0
    neg = t.startswith("(") and t.endswith(")")
    return -float(t.strip("()")) if neg else float(t)


FOOT = re.compile(r"^\([a-g]\)$")
NUMCELL = re.compile(r"^\$?\s*\(?-?\$?\s*[\d,]*\.?\d+\)?%?$|^[—–-]+%?$")


def cells(line):
    """A converted row's cells: footnote cells ('(g)') and markers dropped, '$ 1.05' joined, and a negative percentage the
    conversion split in two ('(2.9 | )%') joined again."""
    line = re.sub(r"\((\d[\d,]*\.?\d*) \| \)%", r"(\1)%", line)
    out = []
    for c in line.split("|"):
        c = c.strip()
        c = re.sub(r"^\$\s+(?=[.\d(])", "$", c)
        if FOOT.match(c):
            continue
        if c or not out:
            out.append(c)
    return out


def row(p, label, anchor=None, after=None, nth=1, flags=0):
    """The nth row whose first cell matches `label` (a regex), at or after the first line matching `anchor` (then `after`), whose
    other cells are numbers; returns (numbers, the row's text). The row goes to the checklist."""
    ls = lines(p)
    i = 0
    for a in [x for x in (anchor, after) if x]:
        i = next(k for k in range(i, len(ls)) if re.search(a, ls[k], flags))
    seen = 0
    for k in range(i, len(ls)):
        cs = cells(ls[k])
        if re.fullmatch(label, cs[0], flags) and len(cs) > 1 and all(NUMCELL.match(c) for c in cs[1:] if c):
            seen += 1
            if seen == nth:
                CHECK.setdefault(p, []).append(ls[k])
                return [num(c) for c in cs[1:] if c], ls[k]
    raise AssertionError((os.path.basename(p), label, anchor, after, nth))


def pub(acc):
    """The date a filing counts from (the acceptance-time rule): EDGAR's UTC time in ET; at or after 16:00, the next trading day."""
    r = ROWS[acc]
    t = dt.datetime.fromisoformat(r[1].replace("Z", "+00:00")).astimezone(ET)
    day = t.date().isoformat()
    if (t.hour, t.minute) >= (16, 0):
        day = min(d for d in TDAYS if d > day)
        when = f"accepted {t:%Y-%m-%d %H:%M} ET (after the close), so dated the next trading day"
    elif (t.hour, t.minute) < (9, 30):
        when = f"accepted {t:%Y-%m-%d %H:%M} ET, before the open"
    else:
        when = f"accepted {t:%Y-%m-%d %H:%M} ET, during market hours"
    assert START <= day <= CUT, (acc, day)
    return day, when


def src(sid, acc, title, supports):
    assert sid not in f["sources"], sid
    day, when = pub(acc)
    f["sources"][sid] = {"published": day, "filed": when, "title": title,
                         "url": f"https://www.sec.gov/Archives/edgar/data/{CIK}/{acc.replace('-', '')}/{acc}.txt", "supports": supports}
    return sid


S = f["sources"]
pct1 = lambda a, b: round((b / a - 1) * 100 + 0.0, 1)
margin = lambda gp, s: round(gp / s * 100, 2)

# ── sources: the 10-Ks (no 10-K of the range gives an outlook), the releases and the other 8-Ks with a figure ───────────────────
TK = {2013: ("SK53", "0000310764-14-000021", "10-K__syk10k12312013.rows.txt"),
      2014: ("SK54", "0000310764-15-000022", "10-K__syk10k12312014.rows.txt"),
      2015: ("SK55", "0000310764-16-000226", "10-K__syk10k12312015.rows.txt"),
      2016: ("SK56", "0000310764-17-000034", "10-K__syk10k123116.rows.txt")}
D, SID = {}, {}
for y, (sid, acc, pat) in TK.items():
    D[y] = path(acc, pat)
    SID[y] = src(sid, acc, f"Stryker Corporation FY{y} 10-K",
                 f"history vintage FY{y} (Item 6, five years; diluted EPS, and for 2013 the adjusted diluted EPS of Item 7's "
                 f"reconciliation); the quarterly dividend declared; the business and risk-factor sentences")
REL = {"Q4 2013": ("SK57", "0000310764-14-000008"), "Q1 2014": ("SK58", "0000310764-14-000087"),
       "Q2 2014": ("SK59", "0000310764-14-000127"), "Q3 2014": ("SK60", "0000310764-14-000180"),
       "Q4 2014": ("SK61", "0000310764-15-000007"), "Q1 2015": ("SK62", "0000310764-15-000070"),
       "Q2 2015": ("SK63", "0000310764-15-000101"), "Q3 2015": ("SK64", "0000310764-15-000150"),
       "Q4 2015": ("SK65", "0000310764-16-000203"), "Q1 2016": ("SK66", "0000310764-16-000316"),
       "Q2 2016": ("SK67", "0000310764-16-000387"), "Q3 2016": ("SK68", "0000310764-16-000453"),
       "Q4 2016": ("SK69", "0000310764-17-000014"), "Q1 2017": ("SK70", "0000310764-17-000098"),
       "Q2 2017": ("SK71", "0000310764-17-000132"), "Q3 2017": ("SK72", "0000310764-17-000161")}
RP = {}
for q, (sid, acc) in REL.items():
    RP[q] = path(acc, "EX-99*.rows.txt")
    src(sid, acc, f"Stryker Corporation 8-K (Item 2.02): {q} operating results, exhibit 99.1",
        f"{q} print: net sales, gross profit, constant-currency growth, diluted EPS (" +
        ("adjusted, the company's figure excluding listed one-offs" if q == "Q4 2013" else "as reported") +
        "), diluted shares, the outlook")
OTHER = {
    "SK73": ("0000310764-15-000003", "8-K (Item 2.02) of January 13, 2015: 'Stryker Provides 2014 Preliminary Results and Updates 2015 "
             "Foreign Exchange Outlook', exhibit 99.1", "FY2014 reported diluted EPS range $1.28-1.37 (preliminary results: no print)"),
    "SK74": ("0000310764-16-000195", "8-K (Item 2.02) of January 12, 2016: 'Stryker Provides 2015 Preliminary Sales Results and Increases "
             "Adjusted Earnings Guidance', exhibit 99.1", "FY2015 adjusted EPS range (amortization excluded: no field)"),
    "SK75": ("0000310764-16-000210", "8-K (Item 7.01) of February 1, 2016: the Sage Products agreement, exhibit 99.1",
             "FY2016 adjusted EPS range (amortization excluded: no field)"),
    "SK76": ("0000310764-16-000252", "8-K (Items 1.01, 7.01) of February 16, 2016: the Physio-Control agreement, exhibit 99.1",
             "FY2016 adjusted EPS range (amortization excluded: no field)"),
    "SK77": ("0000310764-17-000008", "8-K (Item 2.02) of January 10, 2017: 'Stryker Provides 2016 Preliminary Net Sales Results', "
             "exhibit 99.1", "FY2016 expected reported diluted EPS range $4.28-4.39 (preliminary results: no print)"),
}
OP = {}
for sid, (acc, title, sup) in OTHER.items():
    OP[sid] = path(acc, "EX-99*.rows.txt")
    src(sid, acc, f"Stryker Corporation {title}", sup)

# ── the change of the company's adjusted measure: from 2014 it also excludes the amortization of intangible assets ─────────────
AMORT_Q = quote(RP["Q4 2013"], "Beginning in 2014 we will also exclude amortization of intangible assets from our adjusted net earnings "
                               "per share")
AMORT_WHY = ("from 2014 the company's adjusted EPS also excludes the amortization of intangible assets ('" + AMORT_Q + "', SK57), "
             "a cost that recurs every year, so it is not a figure excluding only one-offs (the AVGO, PFE, V, SPGI and HON reading): "
             "GAAP from FY2014")


# ── the history vintages: FY2013-FY2016, each year from the latest filing that reports it ─────────────────────────────────────────
def item6(y):
    """Item 6 of the FY y 10-K: {year: {sales, gp, pretax, tax, ni, eps, sh}} for its five years (FY2016's shares from Item 8's
    statement of earnings, three years), plus capex and operating cash."""
    p = D[y]
    ls = lines(p)
    a = max(k for k, l in enumerate(ls) if re.match(r"ITEM 6\. \| SELECTED FINANCIAL DATA", l))
    hdr = next(l for l in ls[a:a + 6] if re.search(r"(\d{4} \| ){4}\d{4}$", l.strip()))
    yrs = [int(c) for c in re.findall(r"\d{4}", hdr)]
    assert yrs == list(range(y, y - 5, -1)), (y, yrs)
    anc = r"^ITEM 6\. \| SELECTED FINANCIAL DATA"
    out = {yy: {} for yy in yrs}
    put = lambda k, vals, ys=yrs: [out[yy].__setitem__(k, v) for yy, v in zip(ys, vals)]
    put("sales", row(p, r"Net sales", anc)[0])
    put("gp", row(p, r"Gross profit", anc)[0])
    put("pretax", row(p, r"Earnings before income taxes", anc)[0])
    put("tax", row(p, r"Income taxes", anc)[0])
    put("ni", row(p, r"Net earnings", anc)[0])
    put("capex", row(p, r"Capital expenditures", anc)[0])
    put("ocf", row(p, r"Net cash provided by operating activities", anc)[0])
    if y <= 2015:
        put("eps", row(p, r"Diluted", anc, r"per share of common stock:")[0])
        put("sh", row(p, r"Diluted", anc, r"Average number of shares outstanding")[0])
    else:
        put("eps", row(p, r"Diluted net earnings per share of common stock", anc)[0])
        put("sh", row(p, r"Diluted", r"^Weighted-average shares outstanding:")[0], yrs[:3])
    return out


I6 = {y: item6(y) for y in TK}
GAAP = {y: I6[y][y]["eps"] for y in TK}
assert GAAP == {2013: 2.63, 2014: 1.34, 2015: 3.78, 2016: 4.35}, GAAP
# 2013 at the company's adjusted figure excluding listed one-offs (the FY2013 10-K's Item 7 reconciliation, the old measure: the
# amortization change starts in 2014); 2011 and 2012 as the same reconciliation prints them (unchanged)
ADJ13 = {}
for n, yy in ((1, 2013), (2, 2012), (3, 2011)):
    v, _ = row(D[2013], r"ADJUSTED", r"RECONCILIATION|reconciles the non-GAAP", nth=n)
    ADJ13[yy] = v[-1]
assert ADJ13 == {2013: 4.23, 2012: 4.07, 2011: 3.72}, ADJ13
ADJ13_WHY = quote(D[2013], "Reported net earnings in 2013 includes charges for the Rejuvenate, ABG II and Neptune recalls")
# the one-off tests on each year at GAAP, from its 10-K's Item 7 reconciliation (net earnings column): every item but the
# amortization of intangible assets, which recurs, summed (charges and benefits alike, as listed)
REC_NE = {}


def recon_items(p, n):
    """The nth reconciliation block's rows from AS REPORTED to ADJUSTED: {label: net earnings effect}, and the reported net
    earnings. The net earnings column is the fourth number from the end (net earnings, effective tax rate, diluted EPS)."""
    ls = lines(p)
    starts = [k for k, l in enumerate(ls) if re.match(r"^(AS REPORTED|Reported) \|", l) and ls[k - 1].endswith("| Diluted EPS")]
    k0 = starts[n - 1]
    rep = [num(c) for c in cells(ls[k0])[1:] if c]
    items, k = {}, k0 + 1
    while not re.match(r"^(ADJUSTED|Adjusted) \|", ls[k]):
        cs = cells(ls[k])
        vals = [c for c in cs[1:] if c]
        if vals and all(NUMCELL.match(c) for c in vals):
            items[cs[0]] = num(vals[-3])
            CHECK.setdefault(p, []).append(ls[k])
        k += 1
    CHECK.setdefault(p, []).extend([ls[k0], ls[k]])
    return items, rep[-3]


TEST = {}
for y, n in ((2014, 1), (2015, 1), (2016, 1)):
    items, ne = recon_items(D[y], n)
    one_offs = {k: v for k, v in items.items() if not k.startswith("Amortization")}
    TEST[y] = (round(sum(one_offs.values()), 1), ne, one_offs)
assert TEST[2014][1] == 515 and TEST[2015][1] == 1439 and TEST[2016][1] == 1647, TEST
assert TEST[2014][0] > TEST[2014][1]          # FY2014: the listed one-offs exceed net earnings (the AAPL FY2002 test): distorted
assert TEST[2015][0] < TEST[2015][1] and TEST[2016][0] < TEST[2016][1]   # kept (no benefit near the mirror test either)
assert all(v > -TEST[y][1] / 2 for y in (2015, 2016) for v in [sum(x for x in TEST[y][2].values() if x < 0)])
FY14_EXCL = (f"FY2014 GAAP $1.34 is distorted (the AAPL FY2002 test): the one-offs the FY2014 10-K's reconciliation lists "
             f"(the Rejuvenate and recall matters, the tax matters, restructuring, acquisition and integration charges and the "
             f"inventory step-up), ${TEST[2014][0]:,.0f} million after tax, exceed its ${TEST[2014][1]:,.0f} million of net earnings, "
             f"and no filing prints the year excluding only them (the company's adjusted $4.73 also excludes the amortization of "
             f"intangible assets, which recurs): excluded as the latest year, then a gap")
FY14_EXCL_Q4 = FY14_EXCL.replace("the FY2014 10-K's reconciliation", "the Q4 2014 release's reconciliation")

# the quarterly dividend each 10-K states as declared in the year's fourth quarter (the rate for the next year)
DIVQ = {}
for y in TK:
    v, r = row(D[y], r"Dividends declared per share of common stock", r"Quarterly [Ss]tock [Pp]rice")
    assert len(v) == 4, (y, v)
    DIVQ[y] = (v[3], r)
assert {y: d[0] for y, d in DIVQ.items()} == {2013: 0.305, 2014: 0.345, 2015: 0.38, 2016: 0.425}, DIVQ
REP = {}
for y in TK:
    v, _ = row(D[y], r"Repurchase (and retirement )?of common stock", r"FINANCING ACTIVITIES", flags=re.I)
    REP[y] = -v[0]
assert REP == {2013: 317.0, 2014: 100.0, 2015: 700.0, 2016: 13.0}, REP
WHY_DESC = {
    2013: "Stryker Corporation is one of the world's leading medical technology companies with 2013 revenues of $9,021 and net earnings "
          "of $1,006.",
    2014: "Stryker Corporation is one of the world's leading medical technology companies, with 2014 revenues of $9,675 and net earnings "
          "of $515.",
    2015: "Stryker Corporation is a global leader in medical technology with 2015 revenues of $9,946 and net earnings of $1,439.",
    2016: "We are a global leader in medical technology with 2016 net sales of $11,325 and net earnings of $1,647.",
}
RISK0 = "Cost containment measures in the United States and other countries resulting in pricing pressures could have a negative " \
        "impact on our future operating results"
RISKS = {2013: RISK0, 2014: RISK0, 2015: RISK0,
         2016: "We are subject to cost containment measures in the United States and other countries resulting in pricing pressures"}
# the live themes' words, read in each 10-K (none occurs: asserted); the builder quotes only the live themes' words on each date
THEME_WORDS = {"CLOUD": ["cloud"], "ECOMMERCE": ["e-commerce", "ecommerce", "online retail"], "STREAMING": ["streaming"],
               "ENERGY_TRANSITION": ["climate", "greenhouse", "oil and gas", "fossil"]}
for y in TK:
    quote(D[y], WHY_DESC[y])
    quote(D[y], RISKS[y])
    low = joined(D[y]).lower()
    assert "cyclical" not in low, y                  # no 10-K of FY2013-FY2016 calls the business cyclical
    for t, ws in THEME_WORDS.items():
        assert not any(w in low for w in ws), (y, t)
SEG = {}
for y in TK:
    SEG[y] = []
    names = ("Reconstructive" if y == 2013 else "Orthopaedics", "MedSurg", "Neurotechnology and Spine")
    for n in names:
        v, _ = row(D[y], n, r"Geographic and [Ss]egment [Nn]et [Ss]ales", flags=0)
        SEG[y].append((n, v[0], v[1]))
SEG_SENT = {2013: quote(D[2013], "We segregate our reporting into three reportable business segments: Reconstructive, MedSurg, and "
                                 "Neurotechnology and Spine."),
            2014: quote(D[2014], "We segregate our reporting into three reportable business segments: Orthopaedics, MedSurg, and "
                                 "Neurotechnology and Spine."),
            2015: quote(D[2015], "We segregate our operations into three reportable business segments: Orthopaedics, MedSurg, and "
                                 "Neurotechnology and Spine."),
            2016: quote(D[2016], "We segregate our operations into three reportable business segments: Orthopaedics, MedSurg and "
                                 "Neurotechnology and Spine.")}
RENAME = quote(RP["Q4 2014"], "In December 2014 we changed the name of our Reconstructive business segment to Orthopaedics. The change in "
                              "name had no financial impact.")

prev = f["history_vintages"][-1]
assert prev["fy_label"] == "FY12"
CCQ = {2013: "Q4 2013", 2014: "Q4 2014", 2015: "Q4 2015", 2016: "Q4 2016"}
TOTAL_L = r"(NET SALES|Total [Nn]et [Ss]ales|Total)"
SALES_A = r"SALES ANALYSIS|SALES GROWTH ANALYSES"
NEW_V = []
for fy in TK:
    years = list(range(fy - 9, fy + 1))
    i6 = I6[fy]
    eps = {int(y): (e, prev["eps_sources"][y], prev["eps_published"][y]) for y, e in prev["eps_normalized"].items() if int(y) in years}
    excl = {y: t for y, t in prev.get("eps_excluded", {}).items() if int(y) in years}
    if fy == 2013:
        for yy, e in ADJ13.items():
            eps[yy] = (e, SID[fy], S[SID[fy]]["published"])
    elif fy == 2014:
        excl["2014"] = FY14_EXCL
    else:
        eps[fy] = (GAAP[fy], SID[fy], S[SID[fy]]["published"])
    rev = {int(y): b for y, b in prev["revenue_usd_b"].items() if int(y) in years}
    sh = {int(y): (s, prev["shares_published"][y]) for y, s in prev["diluted_shares_m"].items() if int(y) in years}
    for yy, r in i6.items():
        rev[yy] = round(r["sales"] / 1000, 4)
        if "sh" in r:
            sh[yy] = (r["sh"], S[SID[fy]]["published"])
    assert sorted(eps) + [int(y) for y in excl] == sorted(rev) == sorted(sh) == years or \
        sorted(list(eps) + [int(y) for y in excl]) == sorted(rev) == sorted(sh) == years, (fy, sorted(eps), excl)
    cur, pre = i6[fy], i6[fy - 1]
    q = DIVQ[fy][0]
    ccv, ccr = row(RP[CCQ[fy]], TOTAL_L, SALES_A)
    segs = SEG[fy]
    ey = sorted(eps)
    srcs = sorted({SID[fy]} | {e[1] for e in eps.values()} | set(prev["sources"]), key=lambda s: int(s[2:]))
    gaap_txt = (f"; FY{fy % 100:02d} at GAAP ${GAAP[fy]:.2f}: {AMORT_WHY}; its listed one-offs, ${TEST[fy][0]:,.0f} million after tax, "
                f"are under its ${TEST[fy][1]:,.0f} million of net earnings, so it is kept" if fy >= 2015 else "")
    v = {"eps_normalized": {str(y): eps[y][0] for y in ey},
         "eps_published": {str(y): eps[y][2] for y in ey},
         "eps_sources": {str(y): eps[y][1] for y in ey},
         "revenue_usd_b": {str(y): rev[y] for y in years},
         "diluted_shares_m": {str(y): sh[y][0] for y in years},
         "shares_published": {str(y): sh[y][1] for y in years},
         "fiscal_year_ends": {str(y): f"{y}-12-31" for y in years},
         "published": S[SID[fy]]["published"], "source": SID[fy], "sources": srcs,
         "company": "Stryker Corporation", "exchange": "NYSE",
         "business_line": ("Medical technology: Reconstructive (hip, knee and trauma and extremities implants), MedSurg (instruments, "
                           "endoscopy, patient handling and emergency equipment, reprocessed devices) and Neurotechnology and Spine "
                           "(neurovascular, neurosurgical and spinal products)") if fy == 2013 else
                          ("Medical technology: Orthopaedics (hip, knee and trauma and extremities implants), MedSurg (instruments, "
                           "endoscopy, patient handling and emergency equipment" + (", intensive care disposable products" if fy >= 2016
                                                                                    else "") +
                           ", reprocessed devices) and Neurotechnology and Spine (neurovascular, neurosurgical and spinal products)"),
         "normalization": ("diluted EPS before the extraordinary item, from continuing operations where the filing reports them, at the "
                           "company's adjusted figure excluding listed one-offs where a filing on the same basis prints it, each year from "
                           "the latest filing that reports it (retro/README.md, 'SYK'): " +
                           "; ".join(f"FY{y % 100:02d} ${eps[y][0]:.2f} ({eps[y][1]})" for y in ey) +
                           (f"; FY13 the FY2013 10-K's adjusted figure, the last on the one-offs basis: '{ADJ13_WHY}' (GAAP $2.63)"
                            if fy >= 2013 else "") + gaap_txt),
         "fy_label": f"FY{fy % 100:02d}",
         "prev_fy_gross_margin": margin(cur["gp"], cur["sales"]),
         "prev_fy_gross_margin_note": f"FY{fy % 100:02d} gross profit on net sales, as reported ({SID[fy]})",
         "prev_fy_pretax_margin": margin(cur["pretax"], cur["sales"]),
         "prev_fy_pretax_margin_note": f"FY{fy % 100:02d} earnings before income taxes on net sales, as reported",
         "tax_rate": round(cur["tax"] / cur["pretax"], 4),
         "tax_note": f"FY{fy % 100:02d} income taxes on earnings before income taxes ({SID[fy]})",
         "prev_fy_sales_growth": pct1(pre["sales"], cur["sales"]),
         "dividend_annual": round(q * 4, 4),
         "dividend_note": (f"the quarterly dividend the FY{fy} 10-K states as declared in the fourth quarter of {fy}, ${q:g} a share "
                           f"(${q * 4:g} a year; '{DIVQ[fy][1]}')"),
         "ocf_b": round(cur["ocf"] / 1000, 4), "capex_b": round(cur["capex"] / 1000, 4),
         "fcf_b": round((cur["ocf"] - cur["capex"]) / 1000, 4), "fcf_label": f"FY{fy % 100:02d}",
         "cash_return_text": (f"a quarterly dividend of ${q:g} declared for the next quarter; " +
                              (f"${REP[fy]:,.1f} million of common stock repurchased in {fy}" if REP[fy] else f"no share repurchase in {fy}")),
         "groups": [[n, round(a / 1000, 4), pct1(b, a)] for n, a, b in segs],
         "groups_basis": f"{fy} net sales by segment ({', '.join(n for n, _, _ in segs[:2])}, {segs[2][0]})",
         "why": (f"'{WHY_DESC[fy]}' ({SID[fy]}); the risk factors name pricing, not the economy's cycle: '{RISKS[fy]}.' The business is "
                 f"called cyclical in no 10-K of FY2006-FY{fy}."),
         "cloud_note": f"no Stryker 10-K of FY2009-FY{fy} names cloud computing (the FY{fy} 10-K read whole)",
         "theme_words_absent": {t: ws for t, ws in THEME_WORDS.items()},
         "theme_note": f"the FY{fy} 10-K read whole",
         "pe_window_start": None,
         "prev_fy_cc_growth": ccv[7],
         "prev_fy_cc_note": f"FY{fy % 100:02d} constant-currency net sales growth as the Q4 {fy} release states it ({REL[CCQ[fy]][0]})",
         "segment_note": SEG_SENT[fy] + ("" if fy == 2013 else f" ('{RENAME}', SK61)")}
    if excl:
        v["eps_excluded"] = excl
    NEW_V.append(v)
    prev = v
f["history_vintages"] += NEW_V

# ── the prints ───────────────────────────────────────────────────────────────────────────────────────────────────────────────
NEXT = {q: f"Q{int(q[1]) % 4 + 1} {int(q[3:]) + (1 if q[1] == '4' else 0)} print" for q in REL}
FY_NOTE = {2013: "FY13 the Q4 2013 release's adjusted diluted EPS $4.23, excluding the Rejuvenate, ABG II and Neptune recall charges, "
                 "the acquisition and integration charges, restructuring, the regulatory and legal matters, the donation and the tax "
                 "matters (GAAP $2.63)",
           2014: "FY14 GAAP $1.34, excluded: " + FY14_EXCL_Q4,
           2015: f"FY15 GAAP $3.78 (the Q4 2015 release; {AMORT_WHY})",
           2016: f"FY16 GAAP $4.35 (the Q4 2016 release; {AMORT_WHY})"}
PRINTS = []
for q, (sid, acc) in REL.items():
    p = RP[q]
    yr, qn = int(q[3:]), int(q[1])
    s, rs = row(p, r"Net [Ss]ales", r"STATEMENTS OF EARNINGS")
    g, rg = row(p, r"(GROSS PROFIT|Gross [Pp]rofit)", r"STATEMENTS OF EARNINGS")
    n, rn = row(p, TOTAL_L, SALES_A)
    assert n[0] == s[0] and n[1] == s[1], (q, n, s)
    rows_ = [rs, rg, rn]
    assert not re.search(r"^Orthopaedic Implants \|", "\n".join(lines(p)), re.M), q
    if q == "Q4 2013":                       # the last quarter on the old measure: adjusted, excluding listed one-offs only
        e1, re1 = row(p, r"ADJUSTED", r"RECONCILIATION OF ACTUAL RESULTS", nth=1)
        e0, re0 = row(p, r"ADJUSTED", r"RECONCILIATION OF ACTUAL RESULTS", nth=2)
        eq, eqp = e1[-1], e0[-1]
        rows_ += [re1, re0]
        note = ("adjusted diluted EPS, without the recall charges, the acquisition and integration charges with the inventory step-up, "
                "restructuring, the regulatory and legal matters, the donation and the tax matters (GAAP $1.01; the year-ago quarter "
                "$0.71)")
    else:                                    # from 2014 the adjusted figure also excludes amortization: the quarter as reported
        e, re_ = row(p, r"Diluted", r"STATEMENTS OF EARNINGS")
        eq, eqp = e[0], e[1]
        rows_.append(re_)
        note = (f"diluted EPS as reported (the year-ago quarter as this release shows it); the release's adjusted figure also excludes "
                f"the amortization of intangible assets, which recurs, so it is not used (from 2014)")
    sh, rsh = row(p, r"Diluted", r"(Average|Weighted-average) shares outstanding")
    rows_.append(rsh)
    day, when = pub(acc)
    assert "after the close" in when, (q, when)
    call = re.search(r"conference call (?:on \w+, \w+ \d+, \d{4} )?at (\d:\d\d p\.m\.), Eastern Time", joined(p)).group(0)
    quote(p, call)
    rel_line = next(l for l in lines(p)[:14] if re.search(r"Kalamazoo, Michigan", l))
    rel_date = re.search(r"Michigan\s*[-–]+\s*([A-Z][a-z]+ \d{1,2}, \d{4})", rel_line).group(1)
    pr = {"quarter": q, "fy": yr, "q": qn, "source": sid, "published": day, "release_time": when,
          "release": f"released {rel_date} after the close (conference call 4:30 p.m. ET)",
          "raw": {"rev_m": s[0], "rev_prior_m": s[1], "gp_m": g[0], "gp_prior_m": g[1], "cc_pct": n[3], "ortho_cc_pct": None,
                  "eps_q": eq, "eps_q_prior": eqp, "dil_sh_m": sh[0]},
          "rows": rows_, "next_print": NEXT[q],
          "note": note + "; Orthopaedic Implants is not reported from Q1 2011 (three segments" +
                  ("; Reconstructive renamed Orthopaedics in December 2014" if (yr, qn) >= (2014, 4) else "") + "), so that signal is n/r"}
    if qn == 4:
        pt, rpt = row(p, r"(EARNINGS BEFORE INCOME TAXES|Earnings before income taxes)", r"STATEMENTS OF EARNINGS")
        tx, rtx = row(p, r"Income [Tt]axes", r"STATEMENTS OF EARNINGS")
        assert len(sh) == 4, (q, sh)
        if yr == 2013:
            fe, rfe = row(p, r"ADJUSTED", r"RECONCILIATION OF ACTUAL RESULTS", nth=3)
            fy_eps = fe[-1]
            rows_.append(rfe)
            assert fy_eps == 4.23
        else:
            fy_eps = e[3]
            assert fy_eps == GAAP[yr], (q, e)
        a = {"fy": yr, "fy_label": f"FY{yr % 100:02d}", "eps_normalized": fy_eps, "revenue_usd_b": round(s[3] / 1000, 4),
             "diluted_shares_m": sh[2], "gross_margin": margin(g[3], s[3]), "pretax_margin": margin(pt[3], s[3]),
             "pretax_margin_note": f"FY{yr % 100:02d} earnings before income taxes on net sales, as reported",
             "tax_rate": round(tx[3] / pt[3], 4), "tax_note": f"FY{yr % 100:02d} income taxes on earnings before income taxes",
             "sales_growth": pct1(s[4], s[3]), "cc_growth": n[7], "normalization_note": FY_NOTE[yr], "rows": [rpt, rtx]}
        if yr == 2014:                       # the release's own reconciliation: the same test as the 10-K's
            items, ne = recon_items(p, 3)
            oo = round(sum(v for k, v in items.items() if not k.startswith("Amortization")), 1)
            assert (oo, ne) == (TEST[2014][0], TEST[2014][1]), (oo, ne)
            a["eps_excluded"] = FY14_EXCL_Q4
        pr["fy_actual"] = a
    PRINTS.append(pr)
for p in PRINTS:     # every derived field
    r = p["raw"]
    m, m0 = margin(r["gp_m"], r["rev_m"]), margin(r["gp_prior_m"], r["rev_prior_m"])
    p.update(sales_b=round(r["rev_m"] / 1000, 4), sales_pct=pct1(r["rev_prior_m"], r["rev_m"]), cc_pct=r["cc_pct"],
             ortho_cc_pct=None, gross_margin=m, gross_margin_bp=round((m - m0) * 100, 1), eps_q=r["eps_q"],
             eps_q_prior=r["eps_q_prior"], eps_pct=pct1(r["eps_q_prior"], r["eps_q"]), diluted_shares_m=r["dil_sh_m"])
assert all(p["eps_q_prior"] > 0 for p in PRINTS)          # no year-ago loss (the CAT rule is not needed)
f["prints"] += PRINTS

# ── the guides: each release's outlook and the other 8-Ks with a figure (the 10-Ks of the range give none) ──────────────────────
G = []
AMN = ("adjusted diluted EPS that also excludes the amortization of intangible assets, which recurs: no field (the SPGI and HON "
       "reading, `eps_guide_amort`); guide line only")
GAAPN = "GAAP: the release's reconciliation of expected net earnings per diluted share ('Expected - Reported'), one-offs in as published"


def guide(fy, sid, doc, q_cc=None, cc=None, q_fx=None, fx=None, amort=None, q_amort=None, gaap=None, **extra):
    p = RP.get(doc.split(" release")[0]) if doc.endswith("release") else OP[sid]
    g = {"fy": fy, "published": S[sid]["published"], "source": sid, "doc": doc}
    if gaap:                                 # (full-year column of the expected reconciliation table)
        lo_hi, rr = gaap
        g.update(eps_guide=lo_hi, eps_guide_note=GAAPN, eps_quote=rr)
    if q_amort:
        quote(p, q_amort)
        g.update(eps_guide_amort=amort, eps_guide_amort_note=AMN, eps_guide_amort_quote=q_amort)
    if q_cc:
        quote(p, q_cc)
        g.update(rev_guide_cc=cc, rev_quote=q_cc)
    if q_fx:
        quote(p, q_fx)
        g.update(fx_guide=fx, fx_quote=q_fx)
    for k, v in extra.items():
        if k.endswith("quote"):
            quote(p, v)
        g[k] = v
    G.append(g)


def expected(p, fy_mid_check=None):
    """The expected reconciliation's full-year reported range ('Expected - Reported') and its listed items; asserts the one-off
    test on the range's low end (items other than amortization under the low end: the year is not distorted)."""
    v, r = row(p, r"Expected - Reported", r"(?i)RECONCILIATION OF EXPECTED")
    lo, hi = v[2], v[3]
    ls = lines(p)
    k = ls.index(r) + 1
    items = 0.0
    while not ls[k].startswith("Expected - Adjusted"):
        cs = cells(ls[k])
        vals = [c for c in cs[1:] if c]
        if not cs[0].startswith("Amortization") and len(vals) == 4:
            items += num(vals[2])
        k += 1
    assert items < lo, (os.path.basename(p), items, lo)
    return [lo, hi], r


ORG = "organic (constant currency without acquisitions): the release's only sales range, read as the year's sales guide (the MMM organic rule)"
PRELIM = "the 8-K reports preliminary results (no print, the WM rule): no sales guide field"
# FY2014 (current from the Q4 2013 print)
guide(2014, "SK57", "Q4 2013 release", "Organic sales growth in 2014 is expected to be in the range of 4.5% to 6.0%", [4.5, 6.0],
      amort=[4.75, 4.90], q_amort="which we expect to be in the range of $4.75 to $4.90 using this new measure", rev_basis=ORG,
      fx_words_quote="we expect net sales in the first quarter and full year of 2014 to be negatively impacted by less than 1.0%")
guide(2014, "SK58", "Q1 2014 release", "calls for organic sales growth in 2014 to be in the range of 4.5% to 6.0%", [4.5, 6.0],
      amort=[4.75, 4.90], q_amort="adjusted diluted net earnings per share expected to be in the range of $4.75 to $4.90, excluding "
                                  "amortization of intangible assets", rev_basis=ORG,
      fx_words_quote="we expect net sales in the second quarter and full year of 2014 to be negatively impacted by less than 1.0%")
guide(2014, "SK59", "Q2 2014 release", "We are now projecting full year organic sales growth to be in the range of 5.0% to 6.0%", [5.0, 6.0],
      amort=[4.75, 4.80], q_amort="$4.75 to $4.80 for the third quarter and full year, respectively, excluding amortization of intangible",
      rev_basis=ORG, fx_words_quote="we do not expect the impact on third quarter or full year net sales to be significant")
guide(2014, "SK60", "Q3 2014 release", "We continue to project full year organic sales growth to be in the range of 5.0% to 6.0%",
      [5.0, 6.0], amort=[4.75, 4.80], q_amort="to be at the low end of the previously disclosed range of $4.75 to $4.80", rev_basis=ORG)
guide(2014, "SK73", "8-K of 2015-01-13", amort=[4.72, 4.74],
      q_amort="Stryker now projects preliminary 2014 adjusted diluted net earnings per share(2) to be in the range of $4.72 to $4.74",
      eps_distorted_quote="Reported diluted net earnings per share of $1.28 - $1.37",
      eps_distorted_note=("the year's reported range, distorted by the AAPL FY2002 test on the 8-K's own reconciliation (its items other "
                          "than amortization, at least $3.09 a share, exceed the range): no field, the last full year's EPS stands "
                          "(the LLY 2008 reading of a guide with no P/E; decided here)"),
      rev_note=PRELIM)
_rr = [r for r in lines(OP["SK73"]) if r.startswith("DILUTED NET EARNINGS PER SHARE |")]
assert len(_rr) == 1
_its = [cells(l) for l in lines(OP["SK73"]) if re.match(r"^(Inventory stepped|Other acquisition|Restructuring|Rejuvenate|Tax matters)", l)]
assert round(sum(num(c[4]) for c in _its), 2) == 3.09 and num(cells(_rr[0])[5]) == 1.37, _its
CHECK.setdefault(OP["SK73"], []).append(_rr[0])
# FY2015 (current from the Q4 2014 print)
guide(2015, "SK61", "Q4 2014 release", "We expect 2015 constant currency sales growth in the range of 5.5% to 7.0%", [5.5, 7.0],
      "negatively impacted by approximately 3% to 4%", [-4, -3], [4.90, 5.10], "$4.90-$5.10 in the first quarter and the full year")
guide(2015, "SK62", "Q1 2015 release", "We expect 2015 constant currency sales growth in the range of 6.0% to 7.0%", [6.0, 7.0],
      "negatively impacted by approximately 3.5% to 4.5%", [-4.5, -3.5], [4.95, 5.10], "$4.95-$5.10 in the second quarter and the full year")
guide(2015, "SK63", "Q2 2015 release", "We expect 2015 constant currency sales growth in the range of 6.5% to 7.5%", [6.5, 7.5],
      "negatively impacted by approximately 3.5% to 4.0%", [-4.0, -3.5], [5.06, 5.12], "$5.06-$5.12 in the third quarter and the full year")
guide(2015, "SK64", "Q3 2015 release", "We expect 2015 constant currency sales growth in the range of 6.5% to 7.5%", [6.5, 7.5],
      "we expect sales in the full year of 2015 to be negatively impacted by approximately 4.0%", [-4.0, -4.0], [5.07, 5.12],
      "we expect adjusted diluted net earnings per share to be in the range of $5.07-$5.12 for the full year")
guide(2015, "SK74", "8-K of 2016-01-12", amort=[5.09, 5.12],
      q_amort="We have increased our full year adjusted net earnings per diluted share guidance to be in the range of $5.09 to $5.12",
      rev_note=PRELIM)
# FY2016 (current from the Q4 2015 print)
guide(2016, "SK65", "Q4 2015 release", "We expect 2016 constant currency sales growth in the range of 5.0% to 6.0%", [5.0, 6.0],
      "we expect net sales in the first quarter and full year of 2016 to be negatively impacted by approximately 1.1% and 1.0%",
      [-1.0, -1.0], [5.50, 5.70], "$5.50-$5.70 for the first quarter and full year")
guide(2016, "SK75", "8-K of 2016-02-01", amort=[5.55, 5.75],
      q_amort="raising our full year 2016 adjusted EPS guidance by $0.05 to $5.55-5.75", rev_note="the 8-K gives no sales guide")
guide(2016, "SK76", "8-K of 2016-02-16", amort=[5.57, 5.77],
      q_amort="Our revised adjusted 2016 EPS guidance reflecting the Physio-Control acquisition and the previously announced transactions "
              "is now $5.57-5.77", rev_note="the 8-K gives no sales guide")
guide(2016, "SK66", "Q1 2016 release", "We now expect 2016 organic sales growth to be in the range of 5.5% - 6.5%", [5.5, 6.5],
      "we expect net sales in both the second quarter and full year to be negatively impacted by approximately 1.0%", [-1.0, -1.0],
      [5.65, 5.80], "We now expect 2016 adjusted net earnings per diluted share to be in the range of $5.65-$5.80", rev_basis=ORG)
guide(2016, "SK67", "Q2 2016 release", "We now expect 2016 organic sales growth to be in the range of 6.0% - 6.5%", [6.0, 6.5],
      "a negative impact of approximately 1.0% in the full year", [-1.0, -1.0], [5.70, 5.80],
      "to be in the range of $5.70 - $5.80 compared to our prior target of $5.65 - $5.80", gaap=expected(RP["Q2 2016"]), rev_basis=ORG)
guide(2016, "SK68", "Q3 2016 release", "We expect 2016 organic sales growth to be in the range of 6.0% - 6.5%", [6.0, 6.5],
      amort=[5.75, 5.80], q_amort="to be in the range of $5.75 - $5.80 compared to our prior target of $5.70 - $5.80",
      gaap=expected(RP["Q3 2016"]), rev_basis=ORG,
      fx_words_quote="a negative foreign currency impact of less than 0.5% in the full year")
guide(2016, "SK77", "8-K of 2017-01-10", amort=[5.75, 5.80],
      q_amort="to be at the high end of our previously stated range of $5.75 to $5.80", gaap=expected(OP["SK77"]), rev_note=PRELIM)
# FY2017 (current from the Q4 2016 print)
guide(2017, "SK69", "Q4 2016 release", "We expect 2017 organic sales growth to be in the range of 5.5% to 6.5%", [5.5, 6.5],
      "we expect net sales in the first quarter and full year to be negatively impacted by approximately 1.0%", [-1.0, -1.0],
      [6.35, 6.45], "$6.35 to $6.45 in the full year", gaap=expected(RP["Q4 2016"]), rev_basis=ORG)
guide(2017, "SK70", "Q1 2017 release", "We continue to expect 2017 organic sales growth to be in the range of 5.5% - 6.5%", [5.5, 6.5],
      "we expect net sales in the second quarter and full year to be negatively impacted by approximately 1.0%", [-1.0, -1.0],
      [6.35, 6.45], "to be in the range of $6.35 - $6.45", gaap=expected(RP["Q1 2017"]), rev_basis=ORG)
guide(2017, "SK71", "Q2 2017 release", "We now expect 2017 organic net sales growth to be in the range of 6.5% to 7.0%", [6.5, 7.0],
      "we expect net sales in the third quarter and full year to be negatively impacted by approximately 0.5%", [-0.5, -0.5],
      [6.45, 6.55], "to be in the range of $6.45 to $6.55", gaap=expected(RP["Q2 2017"]), rev_basis=ORG)
guide(2017, "SK72", "Q3 2017 release", "we now expect 2017 organic net sales growth to be in the range of 6.5% to 7.0%", [6.5, 7.0],
      amort=[6.45, 6.50], q_amort="expect adjusted net earnings per diluted share(3) to be in the range of $6.45 to $6.50",
      gaap=expected(RP["Q3 2017"]), rev_basis=ORG, fx_words_quote="the full year to be nominally impacted")
for g in G:      # no GAAP guide before the Q2 2016 release; the GAAP ranges as read
    if "eps_guide" in g:
        CHECK.setdefault(RP.get(g["doc"].split(" release")[0]) or OP[g["source"]], []).append(g["eps_quote"])
assert [(g["doc"], g["eps_guide"]) for g in G if "eps_guide" in g] == [
    ("Q2 2016 release", [4.65, 4.89]), ("Q3 2016 release", [4.42, 4.63]), ("8-K of 2017-01-10", [4.28, 4.39]),
    ("Q4 2016 release", [5.44, 5.69]), ("Q1 2017 release", [5.44, 5.69]), ("Q2 2017 release", [5.05, 5.25]),
    ("Q3 2017 release", [5.00, 5.15])], [(g["doc"], g.get("eps_guide")) for g in G]
G.sort(key=lambda g: (g["published"], g["source"], g["fy"]))
f["guides"] += G

# ── nothing else: no split, listing or name change (NYSE: SYK on every release), no theme event ────────────────────────────────────
for q in REL:
    assert re.search(r"\(NYSE: ?SYK\)", joined(RP[q])), q
assert old["sources"] == {k: v for k, v in f["sources"].items() if k in old["sources"]}
for k in ("splits", "listings", "company_names", "events", "rule_t", "dividends"):
    assert f[k] == old[k], k
assert f["history_vintages"][:len(old["history_vintages"])] == old["history_vintages"]
assert f["prints"][:len(old["prints"])] == old["prints"] and f["guides"][:len(old["guides"])] == old["guides"]
f["_doc"] = ("Stryker Corporation (NYSE: SYK, CIK 310764): dated facts for the 2008-2017 retrospective, generated by "
             "retro/generators/syk/gen_syk.py (2008-2009), gen_syk_1013.py (2010-2013) and gen_syk_1417.py (2014-2017) from the "
             "company's own filings; every value carries its source and the source's publication date (EDGAR acceptance time, "
             "retro/README.md 'SYK', 'SYK 2010-2013', 'SYK 2014-2017'). Read by retro/build_syk.py.")
out = A.out or os.path.join(REPO, "retro", "facts", "SYK.json")
with open(out, "w", encoding="utf-8") as fh:
    json.dump(f, fh, indent=1, ensure_ascii=False)
    fh.write("\n")
ck = A.checklist or os.path.join(SP, "checklist_syk_1417.json")
with open(ck, "w", encoding="utf-8") as fh:
    json.dump({p: s for p, s in CHECK.items()}, fh, indent=1, ensure_ascii=False)
print(f"{out}: +{len(NEW_V)} vintages, +{len(PRINTS)} prints, +{len(G)} guides; checklist {sum(len(v) for v in CHECK.values())} strings")
for p in PRINTS:
    print(p["quarter"], p["published"], p["sales_pct"], p["cc_pct"], p["gross_margin_bp"], p["eps_q"], p["eps_q_prior"], p["eps_pct"],
          p["diluted_shares_m"])
for v in NEW_V:
    print(v["fy_label"], v["published"], v["eps_normalized"], v.get("eps_excluded", {}).keys(), v["dividend_annual"], v["groups"])
print({y: TEST[y][:2] for y in TEST})
