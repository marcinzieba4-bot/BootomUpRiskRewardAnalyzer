#!/usr/bin/env python3
"""Extend retro/facts/SYK.json with 2010-2013 (filings accepted 2009-12-04 to 2013-12-31), asserting that every earlier fact is
unchanged. Same discipline as gen_syk.py: each raw figure is read from its own labelled row of a named table of its own filing (the
row text is kept in the fact and written to the verbatim checklist), every rate, margin and change is computed, and every quote is
asserted present in its own filing word for word. Only filings accepted on or before 2013-12-31 are read. The downloads (keep them
outside the repo, e.g. the session scratchpad):

    python3 retro/tools/edgar.py index 310764 <dir>
    python3 retro/tools/edgar.py fetch 310764 <dir> --from 2009-12-04 --to 2014-02-28 --forms 8-K 8-K/A 10-K 10-K/A

    python3 -I retro/generators/syk/gen_syk_1013.py --filings <dir> [--facts-in <2008-2009 sheet>] [--out retro/facts/SYK.json]
    python3 -I retro/tools/verbatim.py <dir>/checklist_syk_1013.json

--facts-in is the 2008-2009 sheet gen_syk.py writes (default: retro/facts/SYK.json, which must then hold 2008-2009 only).
(The fetch reaches 2014-02-28 only so the listing is complete; nothing accepted after 2013-12-31 is read.)
What the batch reads and decides is in retro/README.md, "SYK 2010-2013".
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
START, CUT = "2010-01-01", "2013-12-31"
CIK = 310764
ROWS = {r[3]: r for r in json.load(open(os.path.join(SP, "allrows.json")))}
chart = retro_tool.chart("SYK")
off = chart["meta"]["gmtoffset"]
TDAYS = sorted({dt.datetime.fromtimestamp(t + off, dt.timezone.utc).date().isoformat()
                for t, c in zip(chart["timestamp"], chart["indicators"]["quote"][0]["close"]) if c is not None})
old = json.load(open(A.facts_in or os.path.join(REPO, "retro", "facts", "SYK.json"), encoding="utf-8"))
assert all(s["published"] <= "2009-12-31" for s in old["sources"].values()), "--facts-in must be the 2008-2009 sheet"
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
    """A converted row's cells: footnote cells ('(g)') and markers dropped, '$ 1.05' joined."""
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

# ── sources: the 10-Ks (no 10-K of the range gives an outlook; the 10-K/A of 2012-04-24 amends Item 9A's wording and Item 15 only, with
# no financial statements, so it is no vintage) ────────────────────────────────────────────────────────────────────────────────
TK = {2009: ("SK28", "0001193125-10-042997", "10-K__d10k.rows.txt"), 2010: ("SK29", "0001193125-11-039845", "10-K__d10k.rows.txt"),
      2011: ("SK30", "0000310764-12-000031", "10-K__d10-k.rows.txt"), 2012: ("SK31", "0000310764-13-000054", "10-K__syk10k12312012.rows.txt")}
D, SID = {}, {}
for y, (sid, acc, pat) in TK.items():
    D[y] = path(acc, pat)
    SID[y] = src(sid, acc, f"Stryker Corporation FY{y} 10-K",
                 f"history vintage FY{y} (Item 6, five years; adjusted diluted EPS in Item 7's reconciliation); the quarterly dividend "
                 f"declared; the business and risk-factor sentences")
QA = "0000310764-12-000128"
assert "no financial statements have been included in this Form 10-K/A" in joined(path(QA, "10-K_A*.rows.txt"))
REL = {"Q4 2009": ("SK32", "0000310764-10-000012"), "Q1 2010": ("SK33", "0000310764-10-000054"),
       "Q2 2010": ("SK34", "0000310764-10-000070"), "Q3 2010": ("SK35", "0000310764-10-000072"),
       "Q4 2010": ("SK36", "0000310764-11-000006"), "Q1 2011": ("SK37", "0000310764-11-000063"),
       "Q2 2011": ("SK38", "0000310764-11-000105"), "Q3 2011": ("SK39", "0000310764-11-000144"),
       "Q4 2011": ("SK40", "0000310764-12-000017"), "Q1 2012": ("SK41", "0000310764-12-000120"),
       "Q2 2012": ("SK42", "0000310764-12-000171"), "Q3 2012": ("SK43", "0000310764-12-000233"),
       "Q4 2012": ("SK44", "0000310764-13-000012"), "Q1 2013": ("SK45", "0000310764-13-000105"),
       "Q2 2013": ("SK46", "0000310764-13-000151"), "Q3 2013": ("SK47", "0000310764-13-000202")}
RP = {}
for q, (sid, acc) in REL.items():
    RP[q] = path(acc, "EX-99*.rows.txt")
    src(sid, acc, f"Stryker Corporation 8-K (Item 2.02): {q} operating results, exhibit 99",
        f"{q} print: net sales, gross profit, constant-currency growth (total{' and Orthopaedic Implants' if q[3:] < '2011' else ''}), "
        f"diluted EPS (adjusted where reconciled), diluted shares, the outlook")
OTHER = {
    "SK48": ("0000310764-10-000005", "8-K (Item 2.02) of January 12, 2010: 'Stryker Updates Expected 2009 Results and Provides 2010 "
             "Outlook', exhibit 99.1", "FY2009 adjusted EPS range $2.94-2.96 (preliminary results: no print); FY2010 guide"),
    "SK49": ("0000310764-10-000083", "8-K of December 10, 2010: the OP-1 sale agreement (release of December 6, 2010), exhibit 99.1",
             "FY2010 adjusted EPS range $3.27-3.30 unchanged, excluding the OP-1 charge"),
    "SK50": ("0000310764-11-000004", "8-K (Item 2.02) of January 10, 2011: 'Stryker Increases Expected 2010 Results and Provides 2011 "
             "Outlook', exhibit 99", "FY2010 adjusted EPS range $3.31-3.33 (preliminary results: no print); FY2011 guide"),
    "SK51": ("0000310764-12-000003", "8-K (Item 2.02) of January 10, 2012: 'Stryker Increases Expected 2011 Results and Provides 2012 "
             "Outlook', exhibit 99", "FY2011 adjusted EPS range $3.72-3.74 (preliminary results: no print); FY2012 guide"),
    "SK52": ("0000310764-13-000005", "8-K (Item 2.02) of January 9, 2013: 'Stryker Provides Preliminary 2012 Results and Updates 2013 "
             "Outlook', exhibit 99.1", "FY2012 adjusted EPS range $4.05-4.07 (preliminary results: no print); FY2013 guide"),
}
OP = {}
for sid, (acc, title, sup) in OTHER.items():
    OP[sid] = path(acc, "EX-99*.rows.txt")
    src(sid, acc, f"Stryker Corporation {title}", sup)


# ── the history vintages: FY2009-FY2012, each year from the latest filing that reports it ─────────────────────────────────────────
def item6(y):
    """Item 6 of the FY y 10-K: {year: {sales, gp, pretax, tax, eps_cont, sh}} for its five years, plus capex and operating cash."""
    p = D[y]
    ls = lines(p)
    a = max(k for k, l in enumerate(ls) if re.match(r"ITEM 6\. \| SELECTED FINANCIAL DATA", l))
    hdr = next(l for l in ls[a:a + 6] if re.search(r"(\d{4} \| ){4}\d{4}$", l.strip()))
    yrs = [int(c) for c in re.findall(r"\d{4}", hdr)]
    assert yrs == list(range(y, y - 5, -1)), (y, yrs)
    anc = r"^ITEM 6\. \| SELECTED FINANCIAL DATA"
    out = {yy: {} for yy in yrs}
    put = lambda k, vals: [out[yy].__setitem__(k, v) for yy, v in zip(yrs, vals)]
    put("sales", row(p, r"Net sales", anc)[0])
    put("gp", row(p, r"Gross profit", anc)[0])
    put("pretax", row(p, r"Earnings from continuing operations before income taxes", anc)[0])
    put("tax", row(p, r"Income taxes", anc)[0])
    put("eps_cont", row(p, r"Diluted", anc, r"per share of common stock:")[0])
    put("sh", row(p, r"Diluted", anc, r"Average number of shares")[0])
    put("capex", row(p, r"Capital expenditures", anc)[0])
    put("ocf", row(p, r"Net cash provided by operating activities", anc)[0])
    return out


I6 = {y: item6(y) for y in TK}
# the company's adjusted diluted EPS, Item 7's reconciliation (three years from FY2011, two before)
ADJ = {}
for y in TK:
    v, _ = row(D[y], r"Adjusted diluted net earnings per share", r"Diluted net earnings per share of common stock:")
    n = 3 if y >= 2011 else 2
    ADJ[y] = dict(zip(range(y, y - n, -1), v[:n]))
v, _ = row(D[2009], r"Adjusted diluted net earnings per share from continuing operations", r"from continuing operations:")
ADJ[2009][2007] = v[1]
assert ADJ == {2009: {2009: 2.95, 2008: 2.83, 2007: 2.40}, 2010: {2010: 3.33, 2009: 2.95},
               2011: {2011: 3.72, 2010: 3.33, 2009: 2.95}, 2012: {2012: 4.07, 2011: 3.72, 2010: 3.33}}, ADJ
v, _ = row(D[2010], r"Adjusted diluted net earnings per share", r"Diluted net earnings per share of common stock:", nth=2)
ADJ[2010][2008] = v[1]
assert ADJ[2010][2008] == 2.83
ADJ_WHY = {
    2009: quote(D[2009], "Excluding the impact of the patent litigation gain, the income tax charge associated with the repatriation of "
                         "foreign earnings and the restructuring charges recorded in 2009 and 2008, adjusted net earnings increased 1% in "
                         "2009 to $1,180.0 million"),
    2010: quote(D[2010], "Excluding the impact of the property, plant and equipment impairment charge and gain on sale of certain assets "
                         "recorded in 2010, the patent litigation gain recorded in 2009"),
    2011: quote(D[2011], "Reported net earnings includes benefits from settlements and other adjustments related to uncertain tax "
                         "positions, restructuring and related charges and acquisition and integration related charges"),
    2012: quote(D[2012], "Reported net earnings includes the benefits from settlements and other adjustments related to uncertain tax "
                         "positions, restructuring and related charges and acquisition and integration related charges"),
}
# GAAP for each year (the one-off tests on the company's figures: every year's listed items are under half its income, either way)
GAAP = {y: I6[y][y]["eps_cont"] for y in TK}
assert GAAP == {2009: 2.77, 2010: 3.19, 2011: 3.45, 2012: 3.39}, GAAP
for y in TK:
    assert abs(ADJ[y][y] - GAAP[y]) < GAAP[y] / 2, y          # neither the AAPL FY2002 test nor its mirror is met

# the quarterly dividend each 10-K states as declared in the year's last quarter (the rate for the next year)
DIVQ = {}
DIVQ[2009] = (0.15, quote(D[2009], "in December 2009 the Company’s Board of Directors declared its first quarterly dividend of $0.15 per "
                                   "share"))
for y in (2010, 2011, 2012):
    v, r = row(D[y], r"Dividends declared per share of common stock", r"Quarterly stock pr")
    assert len(v) == 8, (y, v)
    DIVQ[y] = (v[3], r)
assert {y: d[0] for y, d in DIVQ.items()} == {2009: 0.15, 2010: 0.18, 2011: 0.2125, 2012: 0.265}, DIVQ
# repurchases and the business, risk and segment sentences
REP = {}
for y in TK:
    v, _ = row(D[y], r"Repurchase and retirement of common stock", r"FINANCING ACTIVITIES", flags=re.I)
    REP[y] = -v[0]
assert REP == {2009: 0.0, 2010: 425.5, 2011: 622.0, 2012: 108.0}, REP
WHY_DESC = {
    2009: "Stryker Corporation (the Company or Stryker) is one of the world’s leading medical technology companies with the most broadly "
          "based range of products in orthopaedics and a significant presence in other medical specialties.",
    2010: "Stryker Corporation (the Company or Stryker) is one of the world’s leading medical technology companies and is dedicated to "
          "helping healthcare professionals perform their jobs more efficiently while enhancing patient care.",
    2011: "Stryker Corporation is one of the world's leading medical technology companies with 2011 revenues of $8,307 and net earnings "
          "of $1,345.",
    2012: "Stryker Corporation is one of the world's leading medical technology companies with 2012 revenues of $8,657 and net earnings "
          "of $1,298.",
}
RISK = {2009: "Stricter pricing guidelines for the medical technology industry could have a negative impact on the Company’s future "
              "operating results.",
        2010: "Stricter pricing guidelines for the medical technology industry could have a negative impact on the Company’s future "
              "operating results.",
        2011: "Healthcare changes in the United States and other countries resulting in pricing pressures could have a negative impact "
              "on our future operating results.",
        2012: "Cost containment measures in the United States and other countries resulting in pricing pressures could have a negative "
              "impact on our future operating results."}
for y in TK:
    quote(D[y], WHY_DESC[y])
    quote(D[y], RISK[y])
    low = joined(D[y]).lower()
    assert "cyclical" not in low and "cloud" not in low, y   # no 10-K of FY2009-FY2012 calls the business cyclical or names cloud
SEG = {}
for y in (2009, 2010):
    o, _ = row(D[y], r"Orthopaedic Implants", r"Business segment sales:")
    m, _ = row(D[y], r"MedSurg Equipment", r"Business segment sales:")
    SEG[y] = [("Orthopaedic Implants", o[0], o[2]), ("MedSurg Equipment", m[0], m[2])]
for y in (2011, 2012):
    SEG[y] = []
    for n in ("Reconstructive", "MedSurg", "Neurotechnology and Spine"):
        v, _ = row(D[y], n, r"Segment sales:")
        SEG[y].append((n, v[0], v[1]))
SEG_SENT = {2011: quote(D[2011], "In 2011 we began segregating our reporting into three reportable business segments: Reconstructive, "
                                 "MedSurg, and Neurotechnology and Spine.")}

prev = f["history_vintages"][-1]
assert prev["fy_label"] == "FY08"
CC = {2009: ("Q4 2009", 7), 2010: ("Q4 2010", 7), 2011: ("Q4 2011", 7), 2012: ("Q4 2012", 7)}
NEW_V = []
for fy in TK:
    years = list(range(fy - 9, fy + 1))
    i6 = I6[fy]
    eps = {int(y): (e, prev["eps_sources"][y], prev["eps_published"][y]) for y, e in prev["eps_normalized"].items() if int(y) in years}
    for yy, e in ADJ[fy].items():
        eps[yy] = (e, SID[fy], S[SID[fy]]["published"])
    rev = {int(y): b for y, b in prev["revenue_usd_b"].items() if int(y) in years}
    sh = {int(y): (s, prev["shares_published"][y]) for y, s in prev["diluted_shares_m"].items() if int(y) in years}
    for yy, r in i6.items():
        rev[yy] = round(r["sales"] / 1000, 4)
        sh[yy] = (r["sh"], S[SID[fy]]["published"])
    assert sorted(eps) == sorted(rev) == sorted(sh) == years, (fy, sorted(eps))
    cur, pre = i6[fy], i6[fy - 1]
    q = DIVQ[fy][0]
    rel_cc = RP[CC[fy][0]]
    ccv, ccr = row(rel_cc, r"NET SALES", r"CONDENSED SALES ANALYSIS")
    two = fy <= 2010
    segs = SEG[fy]
    srcs = sorted({SID[fy]} | {e[1] for e in eps.values()} | set(prev["sources"]), key=lambda s: int(s[2:]))
    v = {"eps_normalized": {str(y): eps[y][0] for y in years},
         "eps_published": {str(y): eps[y][2] for y in years},
         "eps_sources": {str(y): eps[y][1] for y in years},
         "revenue_usd_b": {str(y): rev[y] for y in years},
         "diluted_shares_m": {str(y): sh[y][0] for y in years},
         "shares_published": {str(y): sh[y][1] for y in years},
         "fiscal_year_ends": {str(y): f"{y}-12-31" for y in years},
         "published": S[SID[fy]]["published"], "source": SID[fy], "sources": srcs,
         "company": "Stryker Corporation", "exchange": "NYSE",
         "business_line": ("Medical technology: Orthopaedic Implants (reconstructive, trauma, spinal and craniomaxillofacial implants, "
                           "bone cement, OP-1) and MedSurg Equipment (surgical, endoscopic and navigation systems, patient handling and "
                           "emergency medical equipment, reprocessed devices)") if two else
                          ("Medical technology: Reconstructive (hip, knee and trauma and extremities implants), MedSurg (instruments, "
                           "endoscopy, patient handling and emergency equipment, reprocessed devices) and Neurotechnology and Spine "
                           "(neurovascular, neurosurgical and spinal products)"),
         "normalization": ("diluted EPS before the extraordinary item, from continuing operations where the filing reports them, at the "
                           "company's adjusted figure excluding listed one-offs where a filing on the same basis prints it, each year from "
                           "the latest filing that reports it (retro/README.md, 'SYK'): " +
                           "; ".join(f"FY{y % 100:02d} ${eps[y][0]:.2f} ({eps[y][1]})" for y in years) +
                           f"; the FY{fy} 10-K's adjusted years: '{ADJ_WHY[fy]}' (GAAP FY{fy % 100:02d} ${GAAP[fy]:.2f})"),
         "fy_label": f"FY{fy % 100:02d}",
         "prev_fy_gross_margin": margin(cur["gp"], cur["sales"]),
         "prev_fy_gross_margin_note": f"FY{fy % 100:02d} gross profit on net sales, as reported ({SID[fy]})",
         "prev_fy_pretax_margin": margin(cur["pretax"], cur["sales"]),
         "prev_fy_pretax_margin_note": f"FY{fy % 100:02d} earnings from continuing operations before income taxes on net sales, as reported",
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
         "groups_basis": f"{fy} net sales by segment" + ("" if two else " (Reconstructive, MedSurg, Neurotechnology and Spine from 2011)"),
         "why": (f"'{WHY_DESC[fy]}' ({SID[fy]}); the risk factors name pricing, not the economy's cycle: '{RISK[fy]}' The business is "
                 f"called cyclical in no 10-K of FY2006-FY{fy}."),
         "cloud_note": f"no Stryker 10-K of FY2009-FY{fy} names cloud computing (the FY{fy} 10-K read whole)",
         "pe_window_start": None,
         "prev_fy_cc_growth": ccv[7],
         "prev_fy_cc_note": f"FY{fy % 100:02d} constant-currency net sales growth as the Q4 {fy} release states it ({REL[CC[fy][0]][0]})"}
    if not two:
        v["segment_note"] = SEG_SENT[2011]
    NEW_V.append(v)
    prev = v
f["history_vintages"] += NEW_V

# ── the prints ───────────────────────────────────────────────────────────────────────────────────────────────────────────────
# the quarter's diluted EPS: (label, anchor, after, index of the quarter, index of the year-ago quarter, basis note)
ADJ_L = r"(Adjusted diluted net earnings per share|ADJUSTED DILUTED NET EARNINGS PER SHARE)"
EPS_SPEC = {
    "Q4 2009": (ADJ_L, r"^DILUTED NET EARNINGS PER SHARE", None, 0, 1,
                "adjusted diluted EPS, without the patent litigation gain and the repatriation tax (GAAP $0.76) and, in the year-ago "
                "quarter, the restructuring charges (GAAP $0.69)"),
    "Q1 2010": (r"Diluted", r"^Net Earnings Per Share:", None, 0, 1, "diluted EPS (no item in either quarter)"),
    "Q2 2010": (r"Diluted net earnings per share", r"^Net earnings per share", None, 0, 1, "diluted EPS (no item in either quarter)"),
    "Q3 2010": (ADJ_L, r"^DILUTED NET EARNINGS PER SHARE", None, 0, 1,
                "adjusted diluted EPS, without the gain on the sale of the Caen facility and a repatriation tax adjustment (GAAP $0.85) "
                "and, in the year-ago quarter, the restructuring charges (GAAP $0.57)"),
    "Q4 2010": (ADJ_L, r"^DILUTED NET EARNINGS PER SHARE", None, 0, 1,
                "adjusted diluted EPS, without the OP-1 property, plant and equipment impairment (GAAP $0.74) and, in the year-ago "
                "quarter, the patent litigation gain and the repatriation tax (GAAP $0.76)"),
    "Q1 2011": (ADJ_L, r"^DILUTED NET EARNINGS PER SHARE", None, 0, 1,
                "adjusted diluted EPS, without the Neurovascular acquisition and integration charges, the inventory step-up among them "
                "(GAAP $0.78)"),
    "Q2 2011": (ADJ_L, r"^DILUTED NET EARNINGS PER SHARE", None, 0, 1,
                "adjusted diluted EPS, without the acquisition and integration charges (GAAP $0.79)"),
    "Q3 2011": (ADJ_L, r"PER SHARE TO ADJUSTED DILUTED", None, 0, 1,
                "adjusted diluted EPS, without the acquisition and integration charges (GAAP $0.84) and, in the year-ago quarter, the "
                "Caen gain and the repatriation tax adjustment (GAAP $0.85)"),
    "Q4 2011": (ADJ_L, r"RECONCILIATION OF DILUTED NET EARNINGS PER SHARE", None, 0, 1,
                "adjusted diluted EPS, without the acquisition and integration charges, the restructuring charges and the uncertain "
                "income tax position adjustments (GAAP $1.05) and, in the year-ago quarter, the OP-1 impairment (GAAP $0.74)"),
    "Q1 2012": (ADJ_L, r"RECONCILIATION OF DILUTED NET EARNINGS PER SHARE", None, 0, 1,
                "adjusted diluted EPS, without the acquisition and integration charges and the restructuring charges (GAAP $0.91; the "
                "year-ago quarter $0.78)"),
    "Q2 2012": (ADJ_L, r"RECONCILIATION OF DILUTED NET EARNINGS PER SHARE", None, 0, 1,
                "adjusted diluted EPS, without the acquisition and integration charges, the restructuring charges and the OtisKnee "
                "matter (GAAP $0.85; the year-ago quarter $0.79)"),
    "Q3 2012": (ADJ_L, r"RECONCILIATION OF DILUTED NET EARNINGS PER SHARE", None, 0, 1,
                "adjusted diluted EPS, without the acquisition and integration charges and the restructuring charges (GAAP $0.92; the "
                "year-ago quarter $0.84)"),
    "Q4 2012": (ADJ_L, r"RECONCILIATION OF DILUTED NET EARNINGS PER SHARE", None, 0, 1,
                "adjusted diluted EPS, without the Rejuvenate and ABG II recall charge, the restructuring charges and the acquisition "
                "and integration charges (GAAP $0.71; the year-ago quarter $1.05)"),
    "Q1 2013": (ADJ_L, r"RECONCILIATION OF DILUTED NET EARNINGS PER SHARE", None, 0, 1,
                "adjusted diluted EPS, without the recall and regulatory matter charges, the restructuring charges and the acquisition "
                "and integration charges (GAAP $0.79; the year-ago quarter $0.91)"),
    "Q2 2013": (r"ADJUSTED", r"^Three Months Ended June 30", None, -2, -1,
                "adjusted diluted EPS, without the recall and regulatory matter charges, the restructuring charges and the acquisition "
                "and integration charges (GAAP $0.56; the year-ago quarter $0.85)"),
    "Q3 2013": (r"ADJUSTED", r"^Three Months Ended September 30", None, -2, -1,
                "adjusted diluted EPS, without the Rejuvenate, ABG II and Neptune recall charges, the restructuring charges and the "
                "acquisition and integration charges (GAAP $0.27; the year-ago quarter $0.92)"),
}
NEXT = {q: f"Q{int(q[1]) % 4 + 1} {int(q[3:]) + (1 if q[1] == '4' else 0)} print" for q in REL}
FY_EPS = {2009: 2.95, 2010: 3.33, 2011: 3.72, 2012: 4.07}
FY_NOTE = {2009: "FY09 the Q4 2009 release's adjusted diluted EPS $2.95, excluding the patent litigation gain, the repatriation tax and "
                 "the restructuring charges (GAAP $2.77)",
           2010: "FY10 the Q4 2010 release's adjusted diluted EPS $3.33, excluding the OP-1 impairment, the Caen gain and the "
                 "repatriation tax adjustment (GAAP $3.19)",
           2011: "FY11 the Q4 2011 release's adjusted diluted EPS $3.72, excluding the acquisition and integration charges, the "
                 "restructuring charges and the uncertain income tax position adjustments (GAAP $3.45)",
           2012: "FY12 the Q4 2012 release's adjusted diluted EPS $4.07, excluding the Rejuvenate and ABG II recall charge, the "
                 "restructuring charges, the acquisition and integration charges and the OtisKnee matter (GAAP $3.39)"}
SEG_Q = quote(RP["Q1 2011"], "Reclassified sales by business segment for each quarter of 2010 and the years ended December 31, 2010 and "
                             "2009 are")
PRINTS = []
for q, (sid, acc) in REL.items():
    p = RP[q]
    yr, qn = int(q[3:]), int(q[1])
    s, rs = row(p, r"Net [Ss]ales", r"STATEMENTS OF EARNINGS")
    g, rg = row(p, r"GROSS PROFIT", r"STATEMENTS OF EARNINGS")
    n, rn = row(p, r"NET SALES", r"CONDENSED SALES ANALYSIS")
    assert n[0] == s[0] and n[1] == s[1], (q, n, s)
    rows_ = [rs, rg, rn]
    if yr <= 2010:
        o, ro = row(p, r"Orthopaedic Implants", r"CONDENSED SALES ANALYSIS")
        ortho = o[3]
        rows_.append(ro)
    else:                                   # from Q1 2011 the releases report Reconstructive, MedSurg, Neurotechnology and Spine
        assert not re.search(r"^Orthopaedic Implants \|", "\n".join(lines(p)), re.M), q
        ortho = None
    lab, anc, aft, i0, i1, note = EPS_SPEC[q]
    e, re_ = row(p, lab, anc, aft)
    sh, rsh = row(p, r"Diluted", r"Average [Ss]hares [Oo]utstanding")
    rows_ += [re_, rsh]
    day, when = pub(acc)
    assert "after the close" in when, (q, when)
    call = re.search(r"conference call (?:for financial analysts |on \w+, \w+ \d+, \d{4} )at (\d:\d\d p\.m\.), Eastern Time",
                     joined(p)).group(0)
    quote(p, call)
    rel_line = next(l for l in lines(p)[:14] if re.search(r"Kalamazoo, Michigan", l))
    rel_date = re.search(r"Michigan\s*[-–]+\s*([A-Z][a-z]+ \d{1,2}, \d{4})", rel_line).group(1)
    pr = {"quarter": q, "fy": yr, "q": qn, "source": sid, "published": day, "release_time": when,
          "release": f"released {rel_date} after the close (conference call 4:30 p.m. ET)",
          "raw": {"rev_m": s[0], "rev_prior_m": s[1], "gp_m": g[0], "gp_prior_m": g[1], "cc_pct": n[3], "ortho_cc_pct": ortho,
                  "eps_q": e[i0], "eps_q_prior": e[i1], "dil_sh_m": sh[0]},
          "rows": rows_, "next_print": NEXT[q],
          "note": note + ("" if ortho is not None else
                          "; Orthopaedic Implants is not reported from Q1 2011 (three segments: Reconstructive, MedSurg, "
                          "Neurotechnology and Spine), so that signal is n/r")}
    if qn == 4:
        pt, rpt = row(p, r"EARNINGS BEFORE INCOME TAXES", r"STATEMENTS OF EARNINGS")
        tx, rtx = row(p, r"Income [Tt]axes", r"STATEMENTS OF EARNINGS")
        assert len(sh) == 4, (q, sh)
        assert e[3] == FY_EPS[yr], (q, e)
        pr["fy_actual"] = {
            "fy": yr, "fy_label": f"FY{yr % 100:02d}", "eps_normalized": FY_EPS[yr], "revenue_usd_b": round(s[3] / 1000, 4),
            "diluted_shares_m": sh[2], "gross_margin": margin(g[3], s[3]), "pretax_margin": margin(pt[3], s[3]),
            "pretax_margin_note": f"FY{yr % 100:02d} earnings before income taxes on net sales, as reported",
            "tax_rate": round(tx[3] / pt[3], 4), "tax_note": f"FY{yr % 100:02d} income taxes on earnings before income taxes",
            "sales_growth": pct1(s[4], s[3]), "cc_growth": n[7], "normalization_note": FY_NOTE[yr], "rows": [rpt, rtx]}
    PRINTS.append(pr)
for p in PRINTS:     # every derived field
    r = p["raw"]
    m, m0 = margin(r["gp_m"], r["rev_m"]), margin(r["gp_prior_m"], r["rev_prior_m"])
    p.update(sales_b=round(r["rev_m"] / 1000, 4), sales_pct=pct1(r["rev_prior_m"], r["rev_m"]), cc_pct=r["cc_pct"],
             ortho_cc_pct=r["ortho_cc_pct"], gross_margin=m, gross_margin_bp=round((m - m0) * 100, 1), eps_q=r["eps_q"],
             eps_q_prior=r["eps_q_prior"], eps_pct=pct1(r["eps_q_prior"], r["eps_q"]), diluted_shares_m=r["dil_sh_m"])
assert [p["eps_q"] for p in PRINTS] == [0.82, 0.80, 0.80, 0.80, 0.93, 0.90, 0.90, 0.91, 1.02, 0.99, 0.98, 0.97, 1.14, 1.03, 1.00, 0.98]
f["prints"] += PRINTS

# ── the guides: each release's outlook and the January preliminary-results 8-Ks (the 10-Ks of the range give none) ──────────────
G = []


def guide(fy, sid, doc, q_eps=None, eps=None, eps_note=None, q_cc=None, cc=None, q_fx=None, fx=None, **extra):
    p = RP.get(doc.split(" release")[0]) if doc.endswith("release") else OP[sid]
    g = {"fy": fy, "published": S[sid]["published"], "source": sid, "doc": doc}
    if q_eps:
        quote(p, q_eps)
        g.update(eps_guide=eps, eps_guide_note=eps_note, eps_quote=q_eps)
    if q_cc:
        quote(p, q_cc)
        g.update(rev_guide_cc=cc, rev_quote=q_cc)
    if q_fx:
        quote(p, q_fx)
        g.update(fx_guide=fx, fx_quote=q_fx)
    for k, v in extra.items():
        if k.endswith("quote") or k in ("eps_words", "prelim_quote"):
            quote(p, v)
        g[k] = v
    G.append(g)


PRELIM = "the 8-K reports preliminary results (no print, the WM rule): no sales guide field"
# FY2009 (current until the Q4 2009 print)
guide(2009, "SK48", "8-K of 2010-01-12", "adjusted diluted net earnings per share for 2009 are expected to be in the range of $2.94 to $2.96",
      [2.94, 2.96], "adjusted diluted EPS (the ACN rule: 'Stryker expects 2009 diluted net earnings per share to be in the range of $2.75 "
      "to $2.78')", prelim_quote="On a constant currency basis, net sales increased 2.5% for the fourth quarter and 1.7% for the year.",
      rev_note=PRELIM)
quote(OP["SK48"], "Stryker expects 2009 diluted net earnings per share to be in the range of $2.75 to $2.78")
# FY2010
E10 = "The Company projects that diluted net earnings per share for 2010 will be in the range of $3.20 to $3.30"
C10 = "The financial forecast for 2010 includes a constant currency net sales increase of 5% to 8%"
N10 = "diluted EPS (stated as an increase of 8% to 12% over 2009's adjusted $2.95)"
guide(2010, "SK48", "8-K of 2010-01-12", E10, [3.20, 3.30], N10, C10, [5, 8],
      "by approximately 1.5% to 2.5% for the full year of 2010", [1.5, 2.5])
guide(2010, "SK32", "Q4 2009 release", E10, [3.20, 3.30], N10, C10, [5, 8], "by approximately 1.5% to 2.5% for the full year of 2010", [1.5, 2.5])
guide(2010, "SK33", "Q1 2010 release", E10, [3.20, 3.30], N10, C10, [5, 8], "by approximately 0.5% to 1.5% for the full year of 2010", [0.5, 1.5])
guide(2010, "SK34", "Q2 2010 release", E10, [3.20, 3.30], N10,
      "The financial forecast for 2010 remains unchanged and includes a constant currency net sales increase of 5% to 8%", [5, 8],
      "an unfavorable impact on net sales of approximately 1% to 2% in the third quarter of 2010 and approximately 0% to 1% for the full "
      "year of 2010", [-1, 0])
guide(2010, "SK35", "Q3 2010 release",
      "the Company now projects that adjusted diluted net earnings per share for 2010 will be in the range of $3.27 - $3.30", [3.27, 3.30],
      "adjusted diluted EPS", "to increase the constant currency net sales range from 5 - 8% to an increase of 7 - 8%", [7, 8],
      "a favorable impact on net sales of approximately 0.5 - 1% for the full year of 2010", [0.5, 1])
guide(2010, "SK49", "8-K of 2010-12-10",
      "there is no change to Stryker's guidance for adjusted diluted net earnings per share for 2010, which is expected to be in the range "
      "of $3.27 to $3.30", [3.27, 3.30], "adjusted diluted EPS excluding the OP-1 charge (the ACN rule), restated unchanged",
      rev_note="the 8-K gives no sales guide")
guide(2010, "SK50", "8-K of 2011-01-10",
      "adjusted diluted net earnings per share for 2010 are expected to be in the range of $3.31 to $3.33", [3.31, 3.33],
      "adjusted diluted EPS (the ACN rule: 'Stryker expects 2010 diluted net earnings per share to be in the range of $3.17 to $3.19')",
      prelim_quote="On a constant currency basis, net sales increased 8.6% for the fourth quarter.", rev_note=PRELIM)
quote(OP["SK50"], "Stryker expects 2010 diluted net earnings per share to be in the range of $3.17 to $3.19")
# FY2011
E11 = "The Company projects that adjusted diluted net earnings per share for 2011 will be in the range of $3.65 to $3.73"
guide(2011, "SK50", "8-K of 2011-01-10", E11, [3.65, 3.73], "adjusted diluted EPS",
      "The financial forecast for 2011 includes a constant currency sales increase of 11-13%", [11, 13],
      "by approximately 0.5% to 1.5% for the full year of 2011", [0.5, 1.5])
guide(2011, "SK36", "Q4 2010 release", E11, [3.65, 3.73], "adjusted diluted EPS",
      "The financial forecast for 2011 includes a constant currency sales increase of 11-13%", [11, 13],
      "by approximately 0.5% to 1.5% for the full year of 2011", [0.5, 1.5])
guide(2011, "SK37", "Q1 2011 release", E11, [3.65, 3.73], "adjusted diluted EPS",
      "The financial forecast for 2011 includes a constant currency net sales increase of 11-13%", [11, 13],
      "by approximately 1.5% to 2.5% for the full year of 2011", [1.5, 2.5])
guide(2011, "SK38", "Q2 2011 release",
      "The Company continues to project that adjusted diluted net earnings per share for 2011 will be in the range of $3.65 to $3.73",
      [3.65, 3.73], "adjusted diluted EPS",
      "The financial forecast for 2011 includes a constant currency net sales increase of 11-13%", [11, 13],
      "by approximately 2.0 to 3.0% for the full year of 2011", [2.0, 3.0])
guide(2011, "SK39", "Q3 2011 release",
      "The Company now projects 2011 adjusted diluted net earnings per share will be in the range of $3.70 to $3.74", [3.70, 3.74],
      "adjusted diluted EPS", "The Company expects 2011 constant currency net sales to increase 11-12%", [11, 12],
      "by approximately 2-3% for the full year 2011", [2, 3])
guide(2011, "SK51", "8-K of 2012-01-10",
      "Stryker now projects 2011 adjusted diluted net earnings per share(1) to be in the range of $3.72 to $3.74", [3.72, 3.74],
      "adjusted diluted EPS", prelim_quote="On a constant currency basis net sales increased 10.7% in the fourth quarter", rev_note=PRELIM)
# FY2012: 'double-digit' growth is words, a bound: no EPS field until the Q3 2012 range (the MMM FY2008 and UNH bound rule)
C12 = "The financial forecast for 2012 includes a constant currency sales increase of 3.5% to 6.5%"
BOUND = ("words and a bound ('double-digit' growth; the reconciliation's $4.09 'represents the minimum adjusted diluted net earnings per "
         "share necessary for a double-digit increase'): no EPS field, the last full year's EPS stands")
guide(2012, "SK51", "8-K of 2012-01-10", q_cc=C12, cc=[3.5, 6.5],
      q_fx="negatively impacted by approximately 0.5% to 1.5% for the full year of 2012", fx=[-1.5, -0.5],
      eps_words="The Company projects 2012 adjusted diluted net earnings per share(1) to grow at double-digit levels", eps_words_note=BOUND)
guide(2012, "SK40", "Q4 2011 release", q_cc=C12, cc=[3.5, 6.5],
      q_fx="negatively impacted by approximately 0.5% to 1.5% for the full year of 2012", fx=[-1.5, -0.5],
      eps_words="The Company projects 2012 adjusted diluted net earnings per share(1) to grow at double-digit levels over 2011.",
      eps_words_note=BOUND,
      bound_quote="represents the minimum adjusted diluted net earnings per share necessary for a double-digit increase")
guide(2012, "SK41", "Q1 2012 release", q_cc=C12, cc=[3.5, 6.5],
      q_fx="negatively impacted by approximately 0.5% to 1.5% for the full year of 2012", fx=[-1.5, -0.5],
      eps_words="We project 2012 adjusted diluted net earnings per share(1) to grow at double-digit levels over 2011.", eps_words_note=BOUND)
guide(2012, "SK42", "Q2 2012 release", q_cc=C12, cc=[3.5, 6.5],
      q_fx="negatively impacted by approximately 1% to 2% for the full year of 2012", fx=[-2, -1],
      eps_words="We project 2012 adjusted diluted net earnings per share(1) to grow at double-digit levels over 2011.", eps_words_note=BOUND)
guide(2012, "SK43", "Q3 2012 release",
      "The company now projects 2012 adjusted diluted net earnings per share to be in the range of $4.04 to $4.07", [4.04, 4.07],
      "adjusted diluted EPS", "The financial forecast for 2012 includes a constant currency sales increase of 4% to 5.5%", [4, 5.5],
      "negatively impacted by approximately 0.5% to 1.5% for the full year of 2012", [-1.5, -0.5])
guide(2012, "SK52", "8-K of 2013-01-09",
      "Stryker now projects 2012 adjusted diluted net earnings per share(1) to be in the range of $4.05 to $4.07", [4.05, 4.07],
      "adjusted diluted EPS", prelim_quote="Excluding the impact of foreign currency and acquisitions, preliminary net sales increased 6.1% in "
      "the fourth quarter and 4.2% for the year", rev_note=PRELIM)
# FY2013
guide(2013, "SK43", "Q3 2012 release",
      "The company also projects 2013 adjusted diluted net earnings per share to be in the range of $4.25 to $4.40", [4.25, 4.40],
      "adjusted diluted EPS", rev_note="the release gives no sales guide for that year")
C13 = "For the full year 2013, Stryker is projecting constant currency sales growth in a range of 3.0% to 5.5%"
N13 = "adjusted diluted EPS, including the medical device excise tax"
guide(2013, "SK52", "8-K of 2013-01-09",
      "the Company projects 2013 adjusted diluted net earnings per share(1), including the estimated $100 million (pre-tax) annual impact "
      "from the medical device excise tax, to be in a range of $4.25 to $4.40", [4.25, 4.40], N13, C13, [3.0, 5.5],
      "negatively impacted by approximately 0% to 1% in both the first quarter and full year of 2013", [-1, 0])
guide(2013, "SK44", "Q4 2012 release",
      "the Company projects 2013 adjusted diluted net earnings per share(2), including the estimated $100 million (pre-tax) annual impact "
      "from the medical device excise tax, to be in a range of $4.25 to $4.40", [4.25, 4.40], N13, C13, [3.0, 5.5],
      "negatively impacted by approximately 0% to 1% in both the first quarter and full year of 2013", [-1, 0])
guide(2013, "SK45", "Q1 2013 release",
      "The Company continues to project 2013 adjusted diluted net earnings per share(2) to be in a range of $4.25 to $4.40", [4.25, 4.40],
      "adjusted diluted EPS", "For the full year 2013, Stryker is projecting constant currency sales growth in a range of 4.0% to 6.5%",
      [4.0, 6.5], "negatively impacted by approximately 1% to 2% in both the second quarter and full year of 2013", [-2, -1])
guide(2013, "SK46", "Q2 2013 release",
      "The Company now projects 2013 adjusted diluted net earnings per share(1) to be in a range of $4.20 to $4.26", [4.20, 4.26],
      "adjusted diluted EPS", "For the full year 2013, Stryker is projecting constant currency sales growth in a range of 5.0% to 6.5%",
      [5.0, 6.5], "negatively impacted by approximately 1.5% to 2.5% in both the third quarter and full year of 2013", [-2.5, -1.5])
guide(2013, "SK47", "Q3 2013 release",
      "Adjusted diluted net earnings per share(1) for the full year 2013 is projected to be in a range of $4.20 to $4.26", [4.20, 4.26],
      "adjusted diluted EPS", "Organic sales growth for the full year 2013 is projected to be in the range of 4.5% to 5.5%", [4.5, 5.5],
      "expected to be negatively impacted by approximately 1.5% to 2.0%", [-2.0, -1.5],
      rev_basis="organic (constant currency without acquisitions): the release's only sales range, read as the year's sales guide (the "
                "MMM organic rule)")
G.sort(key=lambda g: (g["published"], g["source"], g["fy"]))
f["guides"] += G

# ── nothing else: no split, listing or name change (NYSE: SYK on every release), no theme event ────────────────────────────────────
for q in REL:
    assert "(NYSE:SYK)" in joined(RP[q]), q
assert old["sources"] == {k: v for k, v in f["sources"].items() if k in old["sources"]}
for k in ("splits", "listings", "company_names", "events", "rule_t", "dividends"):
    assert f[k] == old[k], k
assert f["history_vintages"][:len(old["history_vintages"])] == old["history_vintages"]
assert f["prints"][:len(old["prints"])] == old["prints"] and f["guides"][:len(old["guides"])] == old["guides"]
f["_doc"] = ("Stryker Corporation (NYSE: SYK, CIK 310764): dated facts for the 2008-2013 retrospective, generated by "
             "retro/generators/syk/gen_syk.py (2008-2009) and gen_syk_1013.py (2010-2013) from the company's own filings; every value "
             "carries its source and the source's publication date (EDGAR acceptance time, retro/README.md 'SYK', 'SYK 2010-2013'). "
             "Read by retro/build_syk.py.")
out = A.out or os.path.join(REPO, "retro", "facts", "SYK.json")
with open(out, "w", encoding="utf-8") as fh:
    json.dump(f, fh, indent=1, ensure_ascii=False)
    fh.write("\n")
ck = A.checklist or os.path.join(SP, "checklist_syk_1013.json")
with open(ck, "w", encoding="utf-8") as fh:
    json.dump({p: s for p, s in CHECK.items()}, fh, indent=1, ensure_ascii=False)
print(f"{out}: +{len(NEW_V)} vintages, +{len(PRINTS)} prints, +{len(G)} guides; checklist {sum(len(v) for v in CHECK.values())} strings")
for p in PRINTS:
    print(p["quarter"], p["published"], p["sales_pct"], p["cc_pct"], p["ortho_cc_pct"], p["gross_margin_bp"], p["eps_q"], p["eps_q_prior"],
          p["eps_pct"])
for v in NEW_V:
    print(v["fy_label"], v["published"], v["eps_normalized"], v["dividend_annual"])
