#!/usr/bin/env python3
"""Extend retro/facts/SYK.json with 2018-2021 (filings accepted 2018-01-01 to 2021-12-31), asserting that every earlier fact is
unchanged. Same discipline as gen_syk.py, gen_syk_1013.py and gen_syk_1417.py: each raw figure is read from its own labelled row of a
named table of its own filing (the row text is kept in the fact and written to the verbatim checklist), every rate, margin and change
is computed, and every quote is asserted present in its own filing word for word. Only filings accepted on or before 2021-12-31 are
read. The downloads (keep them outside the repo, e.g. the session scratchpad):

    python3 retro/tools/edgar.py index 310764 <dir>
    python3 retro/tools/edgar.py fetch 310764 <dir> --from 2017-12-01 --to 2022-02-28 --forms 8-K 8-K/A 10-K 10-K/A

    python3 -I retro/generators/syk/gen_syk_1821.py --filings <dir> [--facts-in <2008-2017 sheet>] [--out retro/facts/SYK.json]
    python3 -I retro/tools/verbatim.py <dir>/checklist_syk_1821.json

--facts-in is the 2008-2017 sheet gen_syk_1417.py writes (default: retro/facts/SYK.json, which must then hold 2008-2017 only).
(The fetch reaches 2022-02-28 only so the listing is complete; nothing accepted after 2021-12-31 is read.)
What the batch reads and decides is in retro/README.md, "SYK 2018-2021".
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
START, CUT = "2018-01-01", "2021-12-31"
CIK = 310764
ROWS = {r[3]: r for r in json.load(open(os.path.join(SP, "allrows.json")))}
chart = retro_tool.chart("SYK")
off = chart["meta"]["gmtoffset"]
TDAYS = sorted({dt.datetime.fromtimestamp(t + off, dt.timezone.utc).date().isoformat()
                for t, c in zip(chart["timestamp"], chart["indicators"]["quote"][0]["close"]) if c is not None})
old = json.load(open(A.facts_in or os.path.join(REPO, "retro", "facts", "SYK.json"), encoding="utf-8"))
assert all(s["published"] <= "2017-12-31" for s in old["sources"].values()), "--facts-in must be the 2008-2017 sheet"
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
    if t == "nm":                            # 'nm' (not meaningful): a growth rate the release does not compute
        return None
    neg = t.startswith("(") and t.endswith(")")
    return -float(t.strip("()")) if neg else float(t)


FOOT = re.compile(r"^\([a-g]\)$")
NUMCELL = re.compile(r"^\$?\s*\(?-?\$?\s*[\d,]*\.?\d+\)?%?$|^[—–-]+%?$|^nm$")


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
eps_growth = lambda e0, e1: (pct1(e0, e1) if e0 > 0 else round((e1 - e0) / abs(e0) * 100 + 0.0, 1))   # the CAT rule on a year-ago loss

# ── sources: the 10-Ks (no 10-K of the range gives an outlook), the releases and the other 8-Ks with a figure ───────────────────
TK = {2017: ("SK78", "0000310764-18-000031", "10-K__syk10k123117.rows.txt"),
      2018: ("SK79", "0000310764-19-000014", "10-K__syk10k123118.rows.txt"),
      2019: ("SK80", "0000310764-20-000014", "10-K__syk10k12312019.rows.txt"),
      2020: ("SK81", "0000310764-21-000027", "10-K__syk-20201231.rows.txt")}
D, SID = {}, {}
for y, (sid, acc, pat) in TK.items():
    D[y] = path(acc, pat)
    SID[y] = src(sid, acc, f"Stryker Corporation FY{y} 10-K",
                 f"history vintage FY{y} (Item 6, five years: net sales, diluted EPS, the repurchases; Item 8's diluted shares, "
                 f"three years); Item 7's reconciliation (the one-off test); the quarterly dividend declared; the business and "
                 f"risk-factor sentences")
REL = {"Q4 2017": ("SK82", "0000310764-18-000014"), "Q1 2018": ("SK83", "0000310764-18-000104"),
       "Q2 2018": ("SK84", "0000310764-18-000181"), "Q3 2018": ("SK85", "0000310764-18-000202"),
       "Q4 2018": ("SK86", "0000310764-19-000006"), "Q1 2019": ("SK87", "0000310764-19-000067"),
       "Q2 2019": ("SK88", "0000310764-19-000108"), "Q3 2019": ("SK89", "0000310764-19-000137"),
       "Q4 2019": ("SK90", "0000310764-20-000004"), "Q1 2020": ("SK91", "0000310764-20-000064"),
       "Q2 2020": ("SK92", "0000310764-20-000120"), "Q3 2020": ("SK93", "0000310764-20-000147"),
       "Q4 2020": ("SK94", "0000310764-21-000005"), "Q1 2021": ("SK95", "0000310764-21-000062"),
       "Q2 2021": ("SK96", "0000310764-21-000108"), "Q3 2021": ("SK97", "0000310764-21-000144")}
RP = {}
for q, (sid, acc) in REL.items():
    RP[q] = path(acc, "EX-99*.rows.txt")
    src(sid, acc, f"Stryker Corporation 8-K (Item 2.02): {q} operating results, exhibit 99.1",
        f"{q} print: net sales, gross profit, constant-currency growth, diluted EPS as reported, diluted shares, the outlook")
OTHER = {
    "SK98": ("0000310764-18-000006", "8-K (Item 2.02) of January 9, 2018: 'Stryker Provides 2017 Preliminary Net Sales Results', "
             "exhibit 99.1", "FY2017 adjusted EPS range (amortization excluded: no field); preliminary results, no print"),
    "SK99": ("0000310764-18-000195", "8-K (Items 1.01, 7.01) of August 30, 2018: the K2M agreement, exhibit 99.1",
             "FY2018 expected reported diluted EPS range $5.07-5.22 (unchanged) and the adjusted range (no field)"),
    "SK100": ("0000310764-20-000057", "8-K (Item 7.01) of March 31, 2020: the withdrawal of the 2020 guidance",
              "FY2020 organic sales growth and EPS guidance withdrawn"),
}
OP = {}
for sid, (acc, title, sup) in OTHER.items():
    OP[sid] = path(acc, "EX-99*.rows.txt" if sid != "SK100" else "8-K__*.rows.txt")
    src(sid, acc, f"Stryker Corporation {title}", sup)

AMORT_WHY = ("the company's adjusted EPS also excludes the amortization of intangible assets from 2014 (SK57), a cost that recurs "
             "every year, so it is not a figure excluding only one-offs: GAAP (retro/README.md, 'SYK 2014-2017')")


# ── the history vintages: FY2017-FY2020, each year from the latest filing that reports it ─────────────────────────────────────────
def item6(y):
    """Item 6 of the FY y 10-K: {year: {sales, gp, pretax, tax, ni, eps, rep}} for its five years (the diluted shares from Item 8's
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
    put("capex", row(p, r"Purchases of property, plant and equipment", anc)[0])
    put("ocf", row(p, r"Net cash provided by operating activities", anc)[0])
    put("rep", row(p, r"Repurchase of common stock", anc)[0])
    put("eps", row(p, r"Diluted( net earnings per share of common stock)?", anc)[0])
    put("sh", row(p, r"Diluted", r"^Weighted-average shares outstanding")[0], yrs[:3])
    return out


I6 = {y: item6(y) for y in TK}
GAAP = {y: I6[y][y]["eps"] for y in TK}
assert GAAP == {2017: 2.68, 2018: 9.34, 2019: 5.48, 2020: 4.20}, GAAP
for y in TK:                                  # every earlier year's diluted EPS as the earlier filings printed it (no restatement)
    for yy, r in I6[y].items():
        if yy < y:
            assert r["eps"] == I6.get(yy, {}).get(yy, {}).get("eps", r["eps"]), (y, yy)
assert I6[2017][2016]["eps"] == 4.35 and I6[2017][2015]["eps"] == 3.78 and I6[2018][2014]["eps"] == 1.34
REC_NE = {}


def recon_items(p, n):
    """The nth reconciliation block's rows from Reported to Adjusted: {label: net earnings effect}, and the reported net earnings.
    The net earnings column is the third number from the end (net earnings, effective tax rate, diluted EPS)."""
    ls = lines(p)
    starts = [k for k, l in enumerate(ls) if re.match(r"^(AS REPORTED|Reported) \|", l) and ls[k - 1].endswith("| Diluted EPS")]
    k0 = starts[n - 1]
    rep = [num(c) for c in cells(ls[k0])[1:] if c]
    items, k = {}, k0 + 1
    while not re.match(r"^(ADJUSTED|Adjusted) \|", ls[k]):
        cs = cells(ls[k])
        vals = [c for c in cs[1:] if c]
        if vals and all(NUMCELL.match(c) for c in vals) and not cs[0].endswith("percent net sales"):   # (margins, not items)
            items[cs[0]] = num(vals[-3])
            CHECK.setdefault(p, []).append(ls[k])
        k += 1
    CHECK.setdefault(p, []).extend([ls[k0], ls[k]])
    return items, rep[-3]


# the one-off tests on each year at GAAP, from its 10-K's Item 7 reconciliation (net earnings column): every item but the
# amortization of intangible assets, which recurs, summed (charges and benefits alike, as listed). The AAPL FY2002 test: the sum
# exceeds net earnings (charges); its mirror: a net benefit exceeds net earnings without it.
TEST = {}
for y in TK:
    items, ne = recon_items(D[y], 1)
    one_offs = {k: v for k, v in items.items() if not k.startswith("Amortization")}
    TEST[y] = (round(sum(one_offs.values()), 1), ne, one_offs)
assert {y: TEST[y][:2] for y in TEST} == {2017: (1195.0, 1020), 2018: (-1112.0, 3553), 2019: (681.0, 2083), 2020: (847.0, 1599)}, TEST
assert TEST[2017][0] > TEST[2017][1]                       # FY2017: the listed one-offs exceed net earnings: distorted
for y in (2018, 2019, 2020):
    s, ne, _ = TEST[y]
    assert s < ne and -s < ne + s, y                       # neither the test nor its mirror: kept
    tax = next(v for k, v in TEST[y][2].items() if k.lower().startswith("tax"))
    assert -tax < ne + tax, y                              # the tax item alone is under half either (FY2018: $1,559M vs $1,994M)
FY17_EXCL = (f"FY2017 GAAP $2.68 is distorted (the AAPL FY2002 test): the one-offs the FY2017 10-K's reconciliation lists (the "
             f"Tax Cuts and Jobs Act and other tax matters $833 million, restructuring, the Rejuvenate and other recall matters, the "
             f"regulatory and legal matters, the acquisition and integration charges and the inventory step-up), "
             f"${TEST[2017][0]:,.0f} million after tax, exceed its ${TEST[2017][1]:,.0f} million of net earnings, and no filing prints "
             f"the year excluding only them (the company's adjusted $6.49 also excludes the amortization of intangible assets, which "
             f"recurs): excluded as the latest year, then a gap")
FY17_EXCL_Q4 = FY17_EXCL.replace("the FY2017 10-K's reconciliation", "the Q4 2017 release's reconciliation")
KEEP = {y: (f"its listed one-offs, ${TEST[y][0]:,.0f} million after tax, are under its ${TEST[y][1]:,.0f} million of net earnings"
            if TEST[y][0] > 0 else
            f"its listed one-offs net to a ${-TEST[y][0]:,.0f} million benefit after tax (the tax matters "
            f"${-next(v for k, v in TEST[y][2].items() if k.lower().startswith('tax')):,.0f} million), under the "
            f"${TEST[y][1] + TEST[y][0]:,.0f} million of net earnings without them (the mirror of the AAPL FY2002 test not met)")
        + ", so it is kept" for y in (2018, 2019, 2020)}

# the quarterly dividend each 10-K states as declared in the year's fourth quarter (the rate for the next year)
DIVQ = {}
for y in TK:
    v, r = row(D[y], r"Dividends declared per share of common stock", r"Quarterly [Ss]tock [Pp]rice|SUMMARY OF QUARTERLY DATA")
    assert len(v) == 4, (y, v)
    DIVQ[y] = (v[3], r)
assert {y: d[0] for y, d in DIVQ.items()} == {2017: 0.47, 2018: 0.52, 2019: 0.575, 2020: 0.63}, DIVQ
REP = {y: I6[y][y]["rep"] for y in TK}
assert REP == {2017: 230.0, 2018: 300.0, 2019: 307.0, 2020: 0.0}, REP
WHY_DESC = {y: "Stryker Corporation (Stryker or the Company) is one of the world's leading medical technology companies and, together "
               "with its customers, is driven to make healthcare better." for y in TK}
RISK = "We are subject to cost containment measures in the United States and other countries resulting in pricing pressures"
# the live themes' words, read in each 10-K: absent words listed (asserted), present ones quoted in their sentence
THEME_WORDS = {"CLOUD": ["cloud"], "ECOMMERCE": ["e-commerce", "ecommerce", "online retail"], "STREAMING": ["streaming"],
               "ENERGY_TRANSITION": ["climate", "greenhouse", "oil and gas", "fossil"],
               "EV": ["electric vehicle", "battery"], "CRYPTO": ["crypto", "bitcoin", "blockchain", "digital currenc"]}
CLOUD_Q = ("In addition, we rely on networks and services, including internet sites, cloud and SaaS solutions, data hosting and "
           "processing facilities and tools and other hardware, software and technical applications and platforms")
ASU_Q = "Customer's Accounting for Implementation Costs Incurred in a Cloud Computing Arrangement That Is a Service Contract"
CLIMATE_Q = "We supplement our annual engagement survey with targeted pulse surveys to gather feedback on topics relevant to the current climate"
# each occurrence of a live theme's word, quoted in its sentence with its reading (every occurrence accounted for: asserted)
THEME_Q = {"CLOUD": [(CLOUD_Q, "the IT risk factor: cloud services Stryker relies on, not a market it sells into"),
                     (ASU_Q, "an accounting standard's title")],
           "ENERGY_TRANSITION": [(CLIMATE_Q, "the human capital section's workplace 'climate', not climate change")]}
TW_ABSENT, TW_Q = {}, {}
for y in TK:
    quote(D[y], WHY_DESC[y])
    quote(D[y], RISK)
    low = joined(D[y]).lower()
    assert "cyclical" not in low, y                  # no 10-K of FY2017-FY2020 calls the business cyclical
    TW_ABSENT[y], TW_Q[y] = {}, {}
    for t, ws in THEME_WORDS.items():
        present = [w for w in ws if w in low]
        absent = [w for w in ws if w not in low]
        if absent:
            TW_ABSENT[y][t] = absent
        for w in present:
            qs = [(q, why) for q, why in THEME_Q[t] if norm(q).lower() in low and w in q.lower()]
            assert low.count(w) == sum(low.count(norm(q).lower()) for q, _ in qs), (y, t, w)
            for q, _ in qs:
                quote(D[y], q)
            TW_Q[y][t] = f"its '{w}' " + "; ".join(f"\"{q}\" ({why})" for q, why in qs)
assert {y: sorted(TW_Q[y]) for y in TK} == {2017: [], 2018: ["CLOUD"], 2019: ["CLOUD"], 2020: ["CLOUD", "ENERGY_TRANSITION"]}, TW_Q
SEG = {}
for y in TK:
    SEG[y] = []
    for n in ("Orthopaedics", "MedSurg", "Neurotechnology and Spine"):
        v, _ = row(D[y], n, r"Geographic and [Ss]egment [Nn]et [Ss]ales", flags=0)
        SEG[y].append((n, v[0], v[1]))
SEG_SENT = {y: quote(D[y], "We segregate our operations into three reportable business segments: Orthopaedics, MedSurg and "
                           "Neurotechnology and Spine.") for y in TK}
COVID_Q = quote(D[2020], "The COVID-19 pandemic has materially adversely affected, and could continue to materially adversely affect, "
                         "our operations")

prev = f["history_vintages"][-1]
assert prev["fy_label"] == "FY16"
CCQ = {y: f"Q4 {y}" for y in TK}


def overview(p, anchor):
    """The release's 'Net Sales Growth Overview' Total row (the first one after `anchor`): {column: value}, read by the header."""
    ls = lines(p)
    i = next(k for k, l in enumerate(ls) if re.search(anchor, l))
    hdr = next(l for l in ls[i:i + 4] if l.startswith("Reported |"))
    cols = [c.strip() for c in hdr.split("|")]
    v, r = row(p, r"Total", anchor)
    CHECK.setdefault(p, []).append(hdr)
    out = {}
    for c, x in zip(cols, v):                # from Q1 2021 a second group compares with 2019: the first (year-ago) group is kept
        out.setdefault(c, x)
    return out, r


def cc_of(o):
    return next(v for k, v in o.items() if k == "Constant Currency")


FYCC = {}
for y in TK:
    if y == 2017:
        n, _ = row(RP["Q4 2017"], r"Total", r"CONDENSED SALES ANALYSIS")
        FYCC[y] = n[7]
    else:
        o, _ = overview(RP[f"Q4 {y}"], r"^Full Year Net Sales Growth Overview")
        FYCC[y] = cc_of(o)
assert FYCC == {2017: 9.8, 2018: 9.8, 2019: 10.7, 2020: -3.6}, FYCC
NEW_V = []
for fy in TK:
    years = list(range(fy - 9, fy + 1))
    i6 = I6[fy]
    eps = {int(y): (e, prev["eps_sources"][y], prev["eps_published"][y]) for y, e in prev["eps_normalized"].items() if int(y) in years}
    excl = {y: t for y, t in prev.get("eps_excluded", {}).items() if int(y) in years}
    if fy == 2017:
        excl["2017"] = FY17_EXCL
    else:
        eps[fy] = (GAAP[fy], SID[fy], S[SID[fy]]["published"])
    rev = {int(y): b for y, b in prev["revenue_usd_b"].items() if int(y) in years}
    sh = {int(y): (s, prev["shares_published"][y]) for y, s in prev["diluted_shares_m"].items() if int(y) in years}
    for yy, r in i6.items():
        rev[yy] = round(r["sales"] / 1000, 4)
        if "sh" in r:
            sh[yy] = (r["sh"], S[SID[fy]]["published"])
    assert sorted(list(eps) + [int(y) for y in excl]) == sorted(rev) == sorted(sh) == years, (fy, sorted(eps), excl)
    cur, pre = i6[fy], i6[fy - 1]
    q = DIVQ[fy][0]
    segs = SEG[fy]
    ey = sorted(eps)
    srcs = sorted({SID[fy]} | {e[1] for e in eps.values()} | set(prev["sources"]), key=lambda s: int(s[2:]))
    gaap_txt = (f"; FY{fy % 100:02d} at GAAP ${GAAP[fy]:.2f}: {AMORT_WHY}; {KEEP[fy]}" if fy >= 2018 else
                f"; FY2017 excluded: {FY17_EXCL}")
    v = {"eps_normalized": {str(y): eps[y][0] for y in ey},
         "eps_published": {str(y): eps[y][2] for y in ey},
         "eps_sources": {str(y): eps[y][1] for y in ey},
         "revenue_usd_b": {str(y): rev[y] for y in years},
         "diluted_shares_m": {str(y): sh[y][0] for y in years},
         "shares_published": {str(y): sh[y][1] for y in years},
         "fiscal_year_ends": {str(y): f"{y}-12-31" for y in years},
         "published": S[SID[fy]]["published"], "source": SID[fy], "sources": srcs,
         "company": "Stryker Corporation", "exchange": "NYSE",
         "business_line": ("Medical technology: Orthopaedics (hip, knee and trauma and extremities implants), MedSurg (instruments, "
                           "endoscopy, patient handling and emergency equipment, intensive care disposable products, reprocessed "
                           "devices) and Neurotechnology and Spine (neurovascular, neurosurgical and spinal products)"),
         "normalization": ("diluted EPS before the extraordinary item, from continuing operations where the filing reports them, at the "
                           "company's adjusted figure excluding listed one-offs where a filing on the same basis prints it, each year from "
                           "the latest filing that reports it (retro/README.md, 'SYK'): " +
                           "; ".join(f"FY{y % 100:02d} ${eps[y][0]:.2f} ({eps[y][1]})" for y in ey) +
                           "; FY13 the FY2013 10-K's adjusted figure, the last on the one-offs basis (GAAP $2.63); from FY15 GAAP" +
                           gaap_txt),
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
         "why": (f"'{WHY_DESC[fy]}' ({SID[fy]}); the risk factors name pricing, not the economy's cycle: '{RISK}.' The business is "
                 f"called cyclical in no 10-K of FY2006-FY{fy}." +
                 (f" The FY2020 10-K adds a pandemic risk factor: '{COVID_Q}' (a shock it names, not a cycle)." if fy == 2020 else "")),
         "cloud_note": f"no Stryker 10-K of FY2009-FY{fy} names cloud computing (the FY{fy} 10-K read whole)",
         "theme_words_absent": TW_ABSENT[fy],
         "theme_note": f"the FY{fy} 10-K read whole",
         "pe_window_start": None,
         "prev_fy_cc_growth": FYCC[fy],
         "prev_fy_cc_note": f"FY{fy % 100:02d} constant-currency net sales growth as the Q4 {fy} release states it ({REL[CCQ[fy]][0]})",
         "segment_note": SEG_SENT[fy]}
    if TW_Q[fy]:
        v["theme_quotes"] = TW_Q[fy]
        v["cloud_note"] = f"the FY{fy} 10-K's 'cloud' is in its IT risk factor (cloud services Stryker relies on), not a market"
    if excl:
        v["eps_excluded"] = excl
    NEW_V.append(v)
    prev = v
f["history_vintages"] += NEW_V

# ── the prints ───────────────────────────────────────────────────────────────────────────────────────────────────────────────
NEXT = {q: f"Q{int(q[1]) % 4 + 1} {int(q[3:]) + (1 if q[1] == '4' else 0)} print" for q in REL}
FY_NOTE = {2017: "FY17 GAAP $2.68, excluded: " + FY17_EXCL_Q4,
           2018: f"FY18 GAAP $9.34 (the Q4 2018 release; {AMORT_WHY}; {KEEP[2018]})",
           2019: f"FY19 GAAP $5.48 (the Q4 2019 release; {AMORT_WHY}; {KEEP[2019]})",
           2020: f"FY20 GAAP $4.20 (the Q4 2020 release; {AMORT_WHY}; {KEEP[2020]})"}
PRINTS = []
for q, (sid, acc) in REL.items():
    p = RP[q]
    yr, qn = int(q[3:]), int(q[1])
    s, rs = row(p, r"Net [Ss]ales", r"STATEMENTS OF EARNINGS")
    g, rg = row(p, r"(GROSS PROFIT|Gross [Pp]rofit)", r"STATEMENTS OF EARNINGS")
    rows_ = [rs, rg]
    if q == "Q4 2017":
        n, rn = row(p, r"Total", r"CONDENSED SALES ANALYSIS")
        assert n[0] == s[0] and n[1] == s[1], (q, n, s)
        cc = n[3]
        rows_.append(rn)
    else:
        o, rn = overview(p, r"Net Sales Growth Overview")
        cc = cc_of(o)
        rep_pct = o["Reported"]
        assert rep_pct == pct1(s[1], s[0]), (q, rep_pct, s)
        rows_.append(rn)
        ct, rct = row(p, r"Total", r"CONDENSED SALES ANALYSIS|^(STRYKER CORPORATION.*)?SALES GROWTH ANALYSIS$")
        assert ct[0] == s[0] and cc in ct, (q, ct, cc)          # the condensed table's constant-currency column agrees
    assert not re.search(r"^Orthopaedic Implants \|", "\n".join(lines(p)), re.M), q
    e, re_ = row(p, r"Diluted( net earnings per share of common stock)?", r"STATEMENTS OF EARNINGS", r"[Pp]er share of common stock:")
    eq, eqp = e[0], e[1]
    assert abs(eq) < 20 and abs(eqp) < 20, (q, e)
    rows_.append(re_)
    note = ("diluted EPS as reported (the year-ago quarter as this release shows it); the release's adjusted figure also excludes the "
            "amortization of intangible assets, which recurs, so it is not used (from 2014)" +
            ("; the year-ago quarter is a loss, so EPS growth is measured on its absolute value (the CAT rule)" if eqp < 0 else "") +
            ("; the quarter is a loss" if eq < 0 else ""))
    sh, rsh = row(p, r"Diluted", r"(Average|Weighted-average) shares outstanding")
    rows_.append(rsh)
    day, when = pub(acc)
    assert "after the close" in when, (q, when)
    call = re.search(r"conference call (?:on \w+, \w+ \d+, \d{4} )?at (\d:\d\d p\.m\.), Eastern Time", joined(p)).group(0)
    quote(p, call)
    rel_line = next(l for l in lines(p)[:14] if re.search(r"Kalamazoo, Michigan", l))
    rel_date = re.search(r"Michigan\s*[-–]+\s*([A-Z][a-z]+ \d{1,2}, \d{4})", rel_line).group(1)
    basis = ("; constant currency as the release states it, excluding the ASC 606 adoption's reclassification (2018)" if yr == 2018 else
             "; constant currency against the year-ago quarter (the release also compares with 2019)" if yr == 2021 else "")
    pr = {"quarter": q, "fy": yr, "q": qn, "source": sid, "published": day, "release_time": when,
          "release": f"released {rel_date} after the close (conference call 4:30 p.m. ET)",
          "raw": {"rev_m": s[0], "rev_prior_m": s[1], "gp_m": g[0], "gp_prior_m": g[1], "cc_pct": cc, "ortho_cc_pct": None,
                  "eps_q": eq, "eps_q_prior": eqp, "dil_sh_m": sh[0]},
          "rows": rows_, "next_print": NEXT[q],
          "note": note + "; Orthopaedic Implants is not reported from Q1 2011 (three segments; Reconstructive renamed Orthopaedics in "
                         "December 2014), so that signal is n/r" + basis}
    if qn == 4:
        pt, rpt = row(p, r"(EARNINGS BEFORE INCOME TAXES|Earnings before income taxes)", r"STATEMENTS OF EARNINGS")
        tx, rtx = row(p, r"Income [Tt]axes", r"STATEMENTS OF EARNINGS")
        assert len(sh) == 4, (q, sh)
        fy_eps = e[3]
        assert fy_eps == GAAP[yr], (q, e)
        items, ne = recon_items(p, 3)              # the release's own full-year reconciliation: the same test as the 10-K's
        oo = round(sum(v for k, v in items.items() if not k.startswith("Amortization")), 1)
        assert (oo, ne) == TEST[yr][:2], (q, oo, ne)
        a = {"fy": yr, "fy_label": f"FY{yr % 100:02d}", "eps_normalized": fy_eps, "revenue_usd_b": round(s[3] / 1000, 4),
             "diluted_shares_m": sh[2], "gross_margin": margin(g[3], s[3]), "pretax_margin": margin(pt[3], s[3]),
             "pretax_margin_note": f"FY{yr % 100:02d} earnings before income taxes on net sales, as reported",
             "tax_rate": round(tx[3] / pt[3], 4), "tax_note": f"FY{yr % 100:02d} income taxes on earnings before income taxes",
             "sales_growth": pct1(s[4], s[3]), "cc_growth": FYCC[yr], "normalization_note": FY_NOTE[yr], "rows": [rpt, rtx]}
        if yr == 2017:
            a["eps_excluded"] = FY17_EXCL_Q4
        pr["fy_actual"] = a
    PRINTS.append(pr)
for p in PRINTS:     # every derived field
    r = p["raw"]
    m, m0 = margin(r["gp_m"], r["rev_m"]), margin(r["gp_prior_m"], r["rev_prior_m"])
    p.update(sales_b=round(r["rev_m"] / 1000, 4), sales_pct=pct1(r["rev_prior_m"], r["rev_m"]), cc_pct=r["cc_pct"],
             ortho_cc_pct=None, gross_margin=m, gross_margin_bp=round((m - m0) * 100, 1), eps_q=r["eps_q"],
             eps_q_prior=r["eps_q_prior"], eps_pct=eps_growth(r["eps_q_prior"], r["eps_q"]), diluted_shares_m=r["dil_sh_m"])
assert [p["quarter"] for p in PRINTS if p["eps_q_prior"] < 0] == ["Q4 2018", "Q2 2021"]
assert [p["eps_pct"] for p in PRINTS if p["eps_q_prior"] < 0] == [924.2, 804.5]     # the releases' own 924.2% (Q4 2018), 'nm' (Q2 2021)
f["prints"] += PRINTS

# ── the guides: each release's outlook and the other 8-Ks with a figure (the 10-Ks of the range give none) ──────────────────────
G = []
NO_RECON = ("We are unable to present a quantitative reconciliation of our expected net earnings per diluted share to expected "
            "adjusted net earnings per diluted share")
AMN = ("adjusted diluted EPS that also excludes the amortization of intangible assets, which recurs: no field (the SPGI and HON "
       "reading, `eps_guide_amort`); guide line only")
AMN_NR = AMN + "; the release gives no reported range ('" + NO_RECON + "')"
GAAPN = "GAAP: the release's reconciliation of expected net earnings per diluted share ('Expected - Reported'), one-offs in as published"
ORG = "organic (constant currency without acquisitions): the release's only sales range, read as the year's sales guide (the MMM organic rule)"
ORG18 = ORG + "; 2018's organic growth excludes the ASC 606 reclassification, as the release states"
PRELIM = "the 8-K reports preliminary results (no print, the WM rule): no sales guide field"


def doc_path(sid, doc):
    return RP[doc.split(" release")[0]] if doc.endswith("release") else OP[sid]


def guide(fy, sid, doc, q_cc=None, cc=None, q_fx=None, fx=None, amort=None, q_amort=None, gaap=None, nr=False, **extra):
    p = doc_path(sid, doc)
    g = {"fy": fy, "published": S[sid]["published"], "source": sid, "doc": doc}
    if gaap:                                 # (full-year columns of the expected reconciliation table)
        lo_hi, rr = gaap
        g.update(eps_guide=lo_hi, eps_guide_note=GAAPN, eps_quote=rr)
    if q_amort:
        quote(p, q_amort)
        if nr:
            quote(p, NO_RECON)
        g.update(eps_guide_amort=amort, eps_guide_amort_note=AMN_NR if nr else AMN, eps_guide_amort_quote=q_amort)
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


def expected(p):
    """The expected reconciliation's full-year reported range ('Expected - Reported', the last two columns) and its listed items;
    asserts the one-off test on the range's low end (items other than amortization under the low end: the year is not distorted)."""
    v, r = row(p, r"Expected - Reported", r"(?i)RECONCILIATION OF EXPECTED")
    lo, hi = v[-2], v[-1]
    ls = lines(p)
    k = ls.index(r) + 1
    items = 0.0
    while not ls[k].startswith("Expected - Adjusted"):
        cs = cells(ls[k])
        vals = [c for c in cs[1:] if c]
        if not cs[0].startswith("Amortization") and len(vals) in (2, 4):
            items += num(vals[-2])
            CHECK.setdefault(p, []).append(ls[k])
        k += 1
    assert items < lo, (os.path.basename(p), items, lo)
    return [lo, hi], r


# FY2017 (current until the Q4 2017 print): the preliminary-results 8-K
guide(2017, "SK98", "8-K of 2018-01-09", amort=[6.45, 6.50],
      q_amort="we expect 2017 adjusted net earnings per diluted share(a) to be toward the high end of our previously announced range "
              "of $6.45 to $6.50", rev_note=PRELIM)
# FY2018 (current from the Q4 2017 print)
guide(2018, "SK82", "Q4 2017 release", "We expect 2018 organic sales growth to be in the range of 6.0% to 6.5%", [6.0, 6.5],
      "we expect net sales to be favorably impacted by approximately 1.0% for the full year", [1.0, 1.0], [7.07, 7.17],
      "$7.07 to $7.17 in the full year", gaap=expected(RP["Q4 2017"]), rev_basis=ORG)
guide(2018, "SK83", "Q1 2018 release", "to be in the range of 6.5% to 7.0% and expect adjusted net earnings per diluted share(5) to be in "
      "the range of $7.18 to $7.25", [6.5, 7.0],
      "we expect net sales in the second quarter and full year will be positively impacted by approximately 2.3%", [2.3, 2.3],
      [7.18, 7.25], "expect adjusted net earnings per diluted share(5) to be in the range of $7.18 to $7.25",
      gaap=expected(RP["Q1 2018"]), rev_basis=ORG18)
guide(2018, "SK84", "Q2 2018 release", "to be in the range of 7.0% to 7.5% and expect adjusted net earnings per diluted share(5) to be in "
      "the range of $7.22 to $7.27", [7.0, 7.5], "full year will be positively impacted by approximately 0.5%", [0.5, 0.5],
      [7.22, 7.27], "expect adjusted net earnings per diluted share(5) to be in the range of $7.22 to $7.27",
      gaap=expected(RP["Q2 2018"]), rev_basis=ORG18)
guide(2018, "SK99", "8-K of 2018-08-30", amort=[7.22, 7.27],
      q_amort="There is no change to Stryker’s previously announced expected adjusted net earnings per diluted share1 for the full "
              "year, which is a range of $7.22 - $7.27", gaap=expected(OP["SK99"]), rev_note="the 8-K gives no sales guide")
guide(2018, "SK85", "Q3 2018 release", "to be at the high end of the range of 7.0% to 7.5%", [7.0, 7.5],
      "full year will be positively impacted by approximately 0.5%", [0.5, 0.5], [7.25, 7.30],
      "expect adjusted net earnings per diluted share(5) to be in the range of $7.25 to $7.30", nr=True, rev_basis=ORG18)
# FY2019 (current from the Q4 2018 print)
guide(2019, "SK86", "Q4 2018 release", "We expect 2019 organic net sales growth to be in the range of 6.5% to 7.5%", [6.5, 7.5],
      amort=[8.00, 8.20], q_amort="expect adjusted net earnings per diluted share(5) to be in the range of $8.00 to $8.20", nr=True,
      rev_basis=ORG)
guide(2019, "SK87", "Q1 2019 release", "we now expect 2019 organic net sales growth to be in the range of 6.8% to 7.5%", [6.8, 7.5],
      "full year will be negatively impacted by approximately 1.0%", [-1.0, -1.0], [8.05, 8.20],
      "expect adjusted net earnings per diluted share(2) to be in the range of $8.05 to $8.20", nr=True, rev_basis=ORG)
guide(2019, "SK88", "Q2 2019 release", "we now expect 2019 organic net sales growth to be in the range of 7.5% to 8.0%", [7.5, 8.0],
      "full year will be negatively impacted by approximately 1.0%", [-1.0, -1.0], [8.15, 8.25],
      "expect adjusted net earnings per diluted share(2) to be in the range of $8.15 to $8.25", nr=True, rev_basis=ORG)
guide(2019, "SK89", "Q3 2019 release", "to be toward the higher end of our previously guided range of 7.5% to 8.0%", [7.5, 8.0],
      "we expect net sales in the fourth quarter and full year will be negatively impacted by approximately 1.0%", [-1.0, -1.0],
      [8.20, 8.25], "expect adjusted net earnings per diluted share(2) to be in the range of $8.20 to $8.25", nr=True, rev_basis=ORG)
# FY2020 (current from the Q4 2019 print): the guide, then its withdrawal (every earlier field of the year void, the MMM encoding)
guide(2020, "SK90", "Q4 2019 release", "We expect 2020 organic net sales growth to be in the range of 6.5% to 7.5%", [6.5, 7.5],
      amort=[9.00, 9.20], q_amort="expect adjusted net earnings per diluted share(2) to be in the range of $9.00 to $9.20", nr=True,
      rev_basis=ORG, fx_words_quote="If foreign currency exchange rates hold near current levels, we expect sales and EPS will be "
                                    "nominally impacted in 2020")
WD = "the year's guidance is withdrawn: every earlier field of the year is void (the MMM and UPS encoding); no guide replaces it"
guide(2020, "SK100", "8-K of 2020-03-31", withdrawn=True, withdrawn_note=WD,
      withdrawn_quote="Stryker Corporation is withdrawing its first quarter and full year 2020 organic sales growth and earnings per "
                      "share guidance, originally disclosed on January 28, 2020.")
for q, nxt in (("Q1 2020", "second"), ("Q2 2020", "third"), ("Q3 2020", "fourth")):
    guide(2020, REL[q][0], f"{q} release", withdrawn=True, withdrawn_note=WD.replace("is withdrawn", "is not given"),
          withdrawn_quote=f"Accordingly, we will not be providing {nxt} quarter or full-year organic sales growth or earnings guidance "
                          f"for 2020.")
# FY2021 (current from the Q4 2020 print): organic growth stated 'from 2019', read on FY2020's organic growth as the Q4 2020 release
# states it (decided here): (1 + the stated range) / (1 + FY2020's organic growth) - 1
o20, ro20 = overview(RP["Q4 2020"], r"^Full Year Net Sales Growth Overview")
ORG20 = o20["Organic"]
assert ORG20 == -4.8, o20
FROM19 = (f"organic growth stated from 2019 ('as this is a more normal baseline'), read as growth on 2020 through FY2020's organic "
          f"{ORG20:+.1f}% as the Q4 2020 release states it (SK94): (1 + the range) / (1 {ORG20:+.1f}%) - 1 (decided here; the MMM organic "
          f"rule otherwise)")


def from19(lo, hi):
    return [round(((1 + x / 100) / (1 + ORG20 / 100) - 1) * 100, 1) for x in (lo, hi)]


for sid, doc, qcc, rng, am, qam in (
        ("SK94", "Q4 2020 release", "we expect 2021 organic net sales growth to be in the range of 8% to 10% from 2019", [8, 10],
         [8.80, 9.20], "expect adjusted net earnings per diluted share(2) to be in the range of $8.80 to $9.20"),
        ("SK95", "Q1 2021 release", "we continue to expect 2021 organic net sales growth to be in the range of 8% to 10% from 2019",
         [8, 10], [9.05, 9.30], "now expect adjusted net earnings per diluted share(2) to be in the range of $9.05 to $9.30"),
        ("SK96", "Q2 2021 release", "we now expect 2021 organic net sales growth to be in the range of 9% to 10% from 2019", [9, 10],
         [9.25, 9.40], "now expect adjusted net earnings per diluted share(2) to be in the range of $9.25 to $9.40"),
        ("SK97", "Q3 2021 release", "we now expect 2021 organic net sales growth to be in the range of 7% to 8% from 2019", [7, 8],
         [9.08, 9.15], "now expect adjusted net earnings per diluted share(2) to be in the range of $9.08 to $9.15")):
    guide(2021, sid, doc, qcc, from19(*rng), amort=am, q_amort=qam, nr=True, rev_basis=ORG, rev_stated=rng, rev_base_pct=ORG20,
          rev_base_note=FROM19)
CHECK.setdefault(RP["Q4 2020"], []).append(ro20)
assert [(g["doc"], g["rev_guide_cc"]) for g in G if "rev_stated" in g] == [
    ("Q4 2020 release", [13.4, 15.5]), ("Q1 2021 release", [13.4, 15.5]), ("Q2 2021 release", [14.5, 15.5]),
    ("Q3 2021 release", [12.4, 13.4])], [(g["doc"], g.get("rev_guide_cc")) for g in G if "rev_stated" in g]
for g in G:
    if "eps_guide" in g:
        CHECK.setdefault(doc_path(g["source"], g["doc"]), []).append(g["eps_quote"])
assert [(g["doc"], g["eps_guide"]) for g in G if "eps_guide" in g] == [
    ("Q4 2017 release", [5.85, 6.10]), ("Q1 2018 release", [5.35, 5.60]), ("Q2 2018 release", [5.07, 5.22]),
    ("8-K of 2018-08-30", [5.07, 5.22])], [(g["doc"], g.get("eps_guide")) for g in G]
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
f["_doc"] = ("Stryker Corporation (NYSE: SYK, CIK 310764): dated facts for the 2008-2021 retrospective, generated by "
             "retro/generators/syk/gen_syk.py (2008-2009), gen_syk_1013.py (2010-2013), gen_syk_1417.py (2014-2017) and "
             "gen_syk_1821.py (2018-2021) from the company's own filings; every value carries its source and the source's publication "
             "date (EDGAR acceptance time, retro/README.md 'SYK', 'SYK 2010-2013', 'SYK 2014-2017', 'SYK 2018-2021'). Read by "
             "retro/build_syk.py.")
out = A.out or os.path.join(REPO, "retro", "facts", "SYK.json")
with open(out, "w", encoding="utf-8") as fh:
    json.dump(f, fh, indent=1, ensure_ascii=False)
    fh.write("\n")
ck = A.checklist or os.path.join(SP, "checklist_syk_1821.json")
with open(ck, "w", encoding="utf-8") as fh:
    json.dump({p: s for p, s in CHECK.items()}, fh, indent=1, ensure_ascii=False)
print(f"{out}: +{len(NEW_V)} vintages, +{len(PRINTS)} prints, +{len(G)} guides; checklist {sum(len(v) for v in CHECK.values())} strings")
for p in PRINTS:
    print(p["quarter"], p["published"], p["sales_pct"], p["cc_pct"], p["gross_margin_bp"], p["eps_q"], p["eps_q_prior"], p["eps_pct"],
          p["diluted_shares_m"])
for v in NEW_V:
    print(v["fy_label"], v["published"], v["eps_normalized"], v.get("eps_excluded", {}).keys(), v["dividend_annual"], v["groups"])
print({y: TEST[y][:2] for y in TEST})
