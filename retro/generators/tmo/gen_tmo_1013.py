#!/usr/bin/env python3
"""Extend retro/facts/TMO.json with 2010-2013 (filings accepted 2009-12-19 to 2013-12-31), asserting that every earlier fact is
unchanged. Same discipline as gen_tmo.py: each raw figure is read from its own labelled row of a named table (the row text is kept in
the fact and written to the verbatim checklist), every rate, margin and change is computed, and every quote is asserted present in its
own filing word for word. Only filings accepted on or before 2013-12-31 are read. The downloads (keep them outside the repo, e.g. the
session scratchpad):

    python3 retro/tools/edgar.py index 97745 <dir>
    python3 retro/tools/edgar.py fetch 97745 <dir> --from 2009-12-19 --to 2014-03-15 --forms 8-K 8-K/A 10-K 10-K/A 10-Q

    python3 -I retro/generators/tmo/gen_tmo_1013.py --filings <dir> [--facts-in <2008-2009 sheet>] [--out retro/facts/TMO.json]
    python3 -I retro/tools/verbatim.py <dir>/checklist_tmo_1013.json

--facts-in is the 2008-2009 sheet gen_tmo.py writes (default: retro/facts/TMO.json, which must then hold 2008-2009 only).
(The fetch reaches 2014-03-15 only so the listing is complete; nothing accepted after 2013-12-31 is read.) What the batch reads and
decides is in retro/README.md, "TMO 2010-2013". Later batches append with their own generator (gen_tmo_1417.py and on).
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
CIK = 97745
ROWS = {r[3]: r for r in json.load(open(os.path.join(SP, "allrows.json")))}
chart = retro_tool.chart("TMO")
off = chart["meta"]["gmtoffset"]
TDAYS = sorted({dt.datetime.fromtimestamp(t + off, dt.timezone.utc).date().isoformat()
                for t, c in zip(chart["timestamp"], chart["indicators"]["quote"][0]["close"]) if c is not None})
old = json.load(open(A.facts_in or os.path.join(REPO, "retro", "facts", "TMO.json"), encoding="utf-8"))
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


def find(p, pattern):
    """The one sentence of the filing matching a regex (whitespace collapsed), quoted."""
    hits = sorted(set(re.findall(pattern, joined(p))))
    assert len(hits) == 1, (os.path.basename(p), pattern, hits[:3])
    return quote(p, hits[0])


def num(t):
    t = t.replace(",", "").replace("$", "").replace("%", "").rstrip("*").strip()
    if t in ("—", "--", "–", "-", ""):
        return 0.0
    neg = t.startswith("(") and t.endswith(")")
    return -float(t.strip("()")) if neg else float(t)


def cells(line):
    line = re.sub(r"\(([\d.,]+) \| \)%?", r"(\1)", line)
    return [c.strip() for c in line.split("|")]


NUMCELL = re.compile(r"^\(?-?[\d,]*\.?\d+\)?%?$|^[—–-]%?$")


def row(p, label, anchor=None, after=None, n=None, nth=1, stop=None):
    """The nth row of a converted HTML filing whose first cell matches `label` (a regex), at or after the first line matching
    `anchor` (and then `after`), before any line matching `stop`, whose other cells are numbers; returns (numbers, the row's text)."""
    ls = lines(p)
    i = 0
    for a in [x for x in (anchor, after) if x]:
        i = next(k for k in range(i, len(ls)) if re.search(a, ls[k]))
    seen = 0
    for k in range(i, len(ls)):
        if stop and k > i and re.search(stop, ls[k]):
            break
        cs = cells(ls[k])
        if re.fullmatch(label, cs[0]) and len(cs) > 1 and all(NUMCELL.match(c) for c in cs[1:] if c):
            vals = [num(c) for c in cs[1:] if c and not c.endswith("%")]
            if n is None or len(vals) == n:
                seen += 1
                if seen == nth:
                    CHECK.setdefault(p, []).append(ls[k])
                    return vals, ls[k]
    raise AssertionError((os.path.basename(p), label, anchor, after, nth))


def pub(acc):
    """The date a filing counts from (the acceptance-time rule): EDGAR's UTC time in ET; at or after 16:00, the next trading day."""
    r = ROWS[acc]
    t = dt.datetime.fromisoformat(r[1].replace("Z", "+00:00")).astimezone(ET)
    day = t.date().isoformat()
    if (t.hour, t.minute) >= (16, 0):
        day = min(d for d in TDAYS if d > day)
        when = f"accepted {t:%Y-%m-%d %H:%M} ET, after the close: counts from {day}"
    elif (t.hour, t.minute) < (9, 30):
        when = f"accepted {t:%Y-%m-%d %H:%M} ET, before the open"
    else:
        when = f"accepted {t:%Y-%m-%d %H:%M} ET, during the session"
    assert START <= day <= CUT, (acc, day)
    return day, when


SOURCES = {}
_n = [max(int(k[2:]) for k in old["sources"])]


def src(acc, title, supports):
    _n[0] += 1
    sid = f"TF{_n[0]}"
    day, when = pub(acc)
    SOURCES[sid] = {"published": day, "filed": when, "title": title,
                    "url": f"https://www.sec.gov/Archives/edgar/data/{CIK}/{acc.replace('-', '')}/{acc}.txt", "supports": supports}
    return sid


pct1 = lambda a, b: round((b / a - 1) * 100 + 0.0, 1)

# ── sources: the four 10-Ks (FY2009-FY2012), the two 8-Ks updating a 10-K for discontinued operations, the sixteen releases ──
TK = {2009: ("0000097745-10-000008", "10-K__tmok2009.rows.txt"), 2010: ("0000097745-11-000013", "10-K__tmok2010.rows.txt"),
      2011: ("0000097745-12-000010", "10-K__tmok11.rows.txt"), 2012: ("0000097745-13-000007", "10-K__tmok12.rows.txt")}
RCST = {2010: ("0000097745-11-000033", "EX-99.1*.rows.txt"), 2011: ("0000097745-12-000032", "EX-99.1*.rows.txt")}
REL = {"Q4 2009": "0000097745-10-000003", "Q1 2010": "0000097745-10-000011", "Q2 2010": "0000097745-10-000025",
       "Q3 2010": "0000097745-10-000034", "Q4 2010": "0000097745-11-000008", "Q1 2011": "0000097745-11-000019",
       "Q2 2011": "0000097745-11-000039", "Q3 2011": "0000097745-11-000051", "Q4 2011": "0000097745-12-000006",
       "Q1 2012": "0000097745-12-000013", "Q2 2012": "0000097745-12-000024", "Q3 2012": "0000097745-12-000036",
       "Q4 2012": "0000097745-13-000003", "Q1 2013": "0000097745-13-000015", "Q2 2013": "0000097745-13-000039",
       "Q3 2013": "0000097745-13-000045"}
D, SID, RD, RSID, RP, RSRC = {}, {}, {}, {}, {}, {}
for q, acc in REL.items():           # by date: the releases and the 10-Ks interleave, so the ids follow publication
    pass
_order = sorted([(ROWS[a][1], "rel", q, a) for q, a in REL.items()] + [(ROWS[a][1], "10k", y, a) for y, (a, _) in TK.items()]
                + [(ROWS[a][1], "recast", y, a) for y, (a, _) in RCST.items()])
for _, kind, k, acc in _order:
    if kind == "rel":
        RP[k] = path(acc, "EX-99*.rows.txt")
        RSRC[k] = src(acc, f"Thermo Fisher Scientific {k} earnings release (8-K Item 2.02, exhibit 99.1)",
                      f"the {k} print: the statement of income, the revenue growth and its currency and acquisition components, the outlook")
    elif kind == "10k":
        D[k] = path(acc, TK[k][1])
        SID[k] = src(acc, f"Thermo Fisher Scientific Inc. FY{k} 10-K", f"history vintage FY{k}")
    else:
        RD[k] = path(acc, RCST[k][1])
        RSID[k] = src(acc, f"Thermo Fisher Scientific 8-K updating the FY{k} 10-K (Item 8.01, exhibit 99.1: Items 6, 7 and 8 recast for "
                           f"discontinued operations)", f"history vintage FY{k} recast")

# the 8-Ks that add nothing (read by their items and exhibits; none states a guided number in a field's terms): officers, directors
# and meetings (5.02, 5.03, 5.07), credit facilities and notes (1.01, 2.03, 8.01 underwriting agreements of 2010-04-22, 2011-02-15,
# 2011-08-10, 2012-08-17, 2013-06-12 and 2013-12-06), the Dionex agreement and close (8.01 of 2010-12-13 with its investor presentation,
# whose accretion is adjusted EPS of a pending deal, and of 2011-05-18), the Phadia close (2.01, 2011-08-24), the three-segment recast of
# historical quarters (2.02 of 2011-10-06, segment figures only), the laboratory workstations exit (2.05, 2012-06-28), the Life
# Technologies agreement (8.01 of 2013-04-15, its accretion an adjusted figure of a pending deal), its financing (7.01 of 2013-06-05),
# the unregistered shares (3.02, 2013-11-15), the segment reclassification updating the FY2012 10-K's Items 7 and 8 (8.01 of 2013-05-03:
# segment figures only, no consolidated figure changes, so not a vintage) and the FY2012 10-K/A (2013-02-28: Exhibit 23.1 only)
NOTHING = {
    "0000950123-10-113183": ("8-K__*.rows.txt", "issued a joint press release announcing that they had entered into an Agreement and Plan of Merger"),
    "0000097745-11-000048": ("8-K__*.rows.txt", "announced that it has established a new financial reporting segment, called Specialty Diagnostics"),
    "0001193125-12-287692": ("8-K__*.rows.txt", "made a decision to pursue a sale of its laboratory workstations business"),
    "0001193125-13-155214": ("8-K__*.rows.txt", "agreed to acquire Life Technologies in an all cash transaction"),
    "0000097745-13-000025": ("8-K__*.rows.txt", "The segment reclassification had no effect on the Company’s historical reported net income or earnings per share."),
    "0000097745-13-000009": ("10-K_A__*.rows.txt", "solely to amend Exhibit 23.1, the Consent of Independent Registered Public Accounting Firm"),
}
for acc, (pat, s) in NOTHING.items():
    quote(path(acc, pat), s)

# ── the history: Item 6 of each 10-K and recast (five years: revenues, operating income, income and diluted EPS from continuing
# operations), each year from the latest filing that reports it, the years before from the last 2008-2009 vintage ──
I6A = r"^Item 6\.( \|)? Selected Financial Data$"


def item6(p, last):
    rv, t1 = row(p, r"Revenues", I6A)
    oi, t2 = row(p, r"Operating Income", I6A)
    ni, t3 = row(p, r"Income from Continuing Operations", I6A)
    ep, t4 = row(p, r"Diluted", I6A)
    yrs = [last - i for i in range(5)]
    return {"rev": dict(zip(yrs, rv)), "oi": dict(zip(yrs, oi)), "ni": dict(zip(yrs, ni)), "eps": dict(zip(yrs, ep)),
            "rows": [t1, t2, t3, t4]}


I6 = {y: item6(D[y], y) for y in TK}
I6R = {y: item6(RD[y], y) for y in RCST}
assert I6[2009]["eps"] == {2009: 2.01, 2008: 2.24, 2007: 1.73, 2006: .81, 2005: 1.21}, I6[2009]["eps"]
assert I6[2010]["eps"][2010] == 2.52 and I6R[2010]["eps"][2010] == 2.44 and I6[2011]["eps"][2011] == 2.65, (I6[2010], I6R[2010])
assert I6R[2011]["eps"][2011] == 2.66 and I6[2012]["eps"] == {2012: 3.43, 2011: 2.66, 2010: 2.41, 2009: 1.91, 2008: 2.16}
for y in (2010, 2011):               # the recasts: net income unchanged ("no effect on ... net income or earnings per share")
    quote(path(RCST[y][0], "8-K__*.rows.txt"), "The reclassification had no effect on the Company’s historical reported net income or "
                                              "earnings per share.")
    assert I6R[y]["rev"][y] < I6[y]["rev"][y], y
lv = old["history_vintages"][-1]
for y in (2005, 2006, 2007, 2008):   # the FY2009 10-K repeats the 2009-07-09 recast's years
    assert I6[2009]["eps"][y] == lv["eps_normalized"][str(y)] and round(I6[2009]["rev"][y] / 1000, 4) == lv["revenue_usd_b"][str(y)], y

# the one-off test (the AAPL FY2002 test and its mirror) on the items each year's latest Item 6 lists, as listed, against the year's
# income from continuing operations (the OKE FY2001 encoding; the 2008-2009 batch's): no year of 2009-2012 comes near
ITEMS = {}
for y, p, i6, note in ((2009, D[2009], I6[2009], "(a)"), (2010, D[2010], I6[2010], "(a)"), (2011, D[2011], I6[2011], "(a)"),
                       (2012, D[2012], I6[2012], "(a)")):
    s = find(p, r"\(a\) \|? ?Reflects a \$[\d.]+ million pre-tax charge for restructuring and other costs")
    ch = float(re.search(r"\$([\d.]+) million", s).group(1))
    ITEMS[y] = {"charges_m": ch, "gains_m": 0.0, "income_m": i6["ni"][y], "eps": i6["eps"][y], "source": SID[y],
                "net_charges_m": ch, "distorted": ch > i6["ni"][y], "quote": s}
assert not [y for y, t in ITEMS.items() if t["distorted"]], ITEMS
assert [ITEMS[y]["charges_m"] for y in ITEMS] == [69.0, 79.4, 234.7, 150.2], ITEMS
# the dates the history moves: each vintage's tables, by publication (a recast after its 10-K)
TABLES = [(SOURCES[SID[2009]]["published"], SID[2009], I6[2009]), (SOURCES[SID[2010]]["published"], SID[2010], I6[2010]),
          (SOURCES[RSID[2010]]["published"], RSID[2010], I6R[2010]), (SOURCES[SID[2011]]["published"], SID[2011], I6[2011]),
          (SOURCES[RSID[2011]]["published"], RSID[2011], I6R[2011]), (SOURCES[SID[2012]]["published"], SID[2012], I6[2012])]
assert [t[0] for t in TABLES] == sorted(t[0] for t in TABLES)


def shares(p, last):
    v, t = row(p, r"Diluted", r"^CONSOLIDATED STATEMENT OF INCOME", after=r"^Weighted Average Shares")
    return {last - i: round(v[i], 1) for i in range(3)}, t


SH = {SID[y]: shares(D[y], y)[0] for y in TK}
SH.update({RSID[y]: shares(RD[y], y)[0] for y in RCST})
assert SH[SID[2009]][2008] == lv["diluted_shares_m"]["2008"] and SH[SID[2009]][2007] == lv["diluted_shares_m"]["2007"], SH[SID[2009]]

# ── the prints: each release's statement of income (three months; the year-ago column as the release shows it), the revenue growth
# and its currency and acquisition components from the release's first paragraphs; from Q2 2012 the release states organic growth
# itself, which is used as stated (raw organic_stated) ──
SI = r"^Consolidated Statement of Income"
# (quarter: the release's sentence(s), stated growth, currency, acquisitions, organic as stated or None, basis)
COMP = {
    "Q4 2009": (["reported that revenues increased 7% to a record $2.84 billion in the fourth quarter of 2009, compared with $2.65 billion "
                 "in the 2008 quarter.", "The revenue growth reflects the impact of currency translation, which increased revenues by 3%, "
                 "and the effect of acquisitions, which also increased revenues by 3%."], 7, 3, 3, None, "as reported"),
    "Q1 2010": (["reported that first quarter revenues increased 19% to a record $2.68 billion in 2010, compared with $2.26 billion in the "
                 "2009 quarter.", "Revenues increased 3% due to the favorable effect of currency translation, and increased an additional "
                 "3% due to acquisitions."], 19, 3, 3, None, "as reported"),
    "Q2 2010": (["reported 7% growth in second quarter revenues to $2.65 billion in 2010, compared with $2.48 billion in the 2009 quarter.",
                 "Revenues increased 3% due to acquisitions and decreased 1% due to the unfavorable effect of currency translation."],
                7, -1, 3, None, "as reported"),
    "Q3 2010": (["Revenues grew 6% to $2.68 billion, compared with $2.53 billion in the 2009 quarter. Acquisitions contributed 3% to the "
                 "growth, and the unfavorable effect of currency translation lowered revenues by 1%."], 6, -1, 3, None, "as reported"),
    "Q4 2010": (["Revenues for the fourth quarter of 2010 decreased 2% to $2.78 billion, compared with $2.84 billion in the fourth quarter "
                 "of 2009. Acquisitions increased revenues by 2%, and the unfavorable effect of currency translation lowered revenues by "
                 "1%."], -2, -1, 2, None, "as reported"),
    "Q1 2011": (["Revenues for the first quarter of 2011 increased 4% to $2.72 billion, compared with $2.63 billion in the first quarter a "
                 "year ago. Acquisitions increased revenues by 2%, and the favorable effect of currency translation increased revenues by "
                 "1%."], 4, 1, 2, None, "as reported, the year-ago quarter without the businesses sold"),
    "Q2 2011": (["On a pro forma basis, as if Dionex were owned for the entire second quarter in both years, revenues increased 9%, "
                 "including a 4% increase from the favorable effect of currency translation and a 1% increase from acquisitions other "
                 "than Dionex."], 9, 4, 1, None, "pro forma, as if Dionex were owned in both quarters"),
    "Q3 2011": (["On a pro forma basis, as if the recent Dionex and Phadia acquisitions were owned for the entire third quarter in both "
                 "years, revenues increased 7%, including a 3% increase from the favorable effect of currency translation and a 1% "
                 "increase from acquisitions other than Dionex and Phadia."], 7, 3, 1, None,
                "pro forma, as if Dionex and Phadia were owned in both quarters"),
    "Q4 2011": (["On a pro forma basis, as if Dionex and Phadia were owned for the fourth quarter in both years, revenues increased 6%, "
                 "including a 1% increase from acquisitions other than Dionex and Phadia and a negligible impact from currency "
                 "translation."], 6, 0, 1, None, "pro forma, as if Dionex and Phadia were owned in both quarters; 'negligible' is 0"),
    "Q1 2012": (["On a pro forma basis, as if Dionex and Phadia were owned in the first quarter of 2011, revenues increased 4%.",
                 "Acquisitions (other than Dionex and Phadia) added 1% to revenues, which was fully offset by a 1% decrease due to "
                 "currency translation."], 4, -1, 1, None, "pro forma, as if Dionex and Phadia were owned in the year-ago quarter"),
    "Q2 2012": (["On a pro forma basis, as if Dionex and Phadia were owned for the entire second quarter of 2011, revenue increased 1%. "
                 "The effect of currency translation decreased pro forma revenues by 3%, and the impact of acquisitions other than Dionex "
                 "and Phadia was 1%, resulting in organic revenue growth of 4%."], 1, -3, 1, 4,
                "pro forma, as if Dionex and Phadia were owned in the year-ago quarter"),
    "Q3 2012": (["Revenue for the quarter grew 5% to $3.09 billion in 2012, versus $2.93 billion in 2011. On a pro forma basis, as if "
                 "Phadia were owned for the entire third quarter of 2011, organic revenue grew 4%, with currency translation lowering "
                 "revenue by 3% and acquisitions, other than Phadia, increasing revenue by 1%."], 5, -3, 1, 4,
                "organic as stated, pro forma as if Phadia were owned in the year-ago quarter"),
    "Q4 2012": (["Revenue for the quarter grew 6% to $3.26 billion in 2012, versus $3.09 billion in 2011. Organic revenue grew 4%, with "
                 "currency translation lowering revenue by 1% and acquisitions increasing revenue by 2%."], 6, -1, 2, 4, "as reported"),
    "Q1 2013": (["Revenue for the quarter grew 4% to $3.19 billion in 2013, versus $3.06 billion in 2012. Organic revenue grew 3%, with "
                 "currency translation lowering revenue by 1% and acquisitions increasing revenue by 3%."], 4, -1, 3, 3, "as reported"),
    "Q2 2013": (["Revenue for the quarter grew 4% to $3.24 billion in 2013, versus $3.11 billion in 2012. Organic revenue growth was 2%, "
                 "with acquisitions increasing revenue by 2% and currency translation having a nominal negative impact."], 4, 0, 2, 2,
                "as reported; a 'nominal' currency effect is 0"),
    "Q3 2013": (["Revenue for the quarter grew 3% to $3.19 billion in 2013, versus $3.09 billion in 2012. Organic revenue growth was 2%, "
                 "with acquisitions increasing revenue by 1% and currency translation having a nominal negative impact."], 3, 0, 1, 2,
                "as reported; a 'nominal' currency effect is 0"),
}
QS = list(REL)
PRINTS = []
for i, q in enumerate(QS):
    p = RP[q]
    sid = RSRC[q]
    qn, fy = int(q[1]), int(q[3:])
    nxt = (QS[i + 1] if i + 1 < len(QS) else "Q4 2013") + " print"
    stop = r"^Reconciliation of Adjusted"
    rv, t_rv = row(p, r"Revenues", SI, stop=stop)
    oi, t_oi = row(p, r"Operating Income", SI, stop=stop)
    pt, t_pt = row(p, r"Income (from Continuing Operations )?Before Income Taxes", SI, stop=stop)
    k0 = next(k for k, ln in enumerate(lines(p)) if re.search(SI, ln))
    k1 = next(k for k in range(k0, len(lines(p))) if re.search(stop, lines(p)[k]))
    cont = any(re.match(r"^Earnings per Share from Continuing Operations", ln) for ln in lines(p)[k0:k1])
    if cont:
        ep, t_ep = row(p, r"Diluted", SI, after=r"^Earnings per Share from Continuing Operations", stop=stop)
        eps_basis = "diluted EPS from continuing operations"
    else:                            # no discontinued operations in either quarter: the statement prints one EPS
        assert not [ln for ln in lines(p)[k0:k1] if "iscontinued" in ln], q
        ep, t_ep = row(p, r"Diluted", SI, after=r"^Earnings per Share", stop=stop)
        eps_basis = "diluted EPS (no discontinued operations in either quarter)"
    sh, t_sh = row(p, r"Diluted", SI, after=r"^Weighted Average Shares", stop=stop)
    ss, tot, fx, acq, org_st, basis = COMP[q]
    qs = [quote(p, s) for s in ss]
    org = org_st if org_st is not None else round(tot - fx - acq + 0.0, 1)
    m, m0 = round(oi[0] / rv[0] * 100, 2), round(oi[1] / rv[1] * 100, 2)
    t, t0 = round(pt[0] / rv[0] * 100, 2), round(pt[1] / rv[1] * 100, 2)
    raw = {"rev_m": rv[0], "rev_prior_m": rv[1], "oi_m": oi[0], "oi_prior_m": oi[1], "pti_m": pt[0], "pti_prior_m": pt[1],
           "eps_q": ep[0], "eps_q_prior": ep[1], "dil_sh_m": sh[0], "growth_pct": tot, "fx_pct": fx, "acq_pct": acq}
    if org_st is not None:
        raw["organic_stated"] = org_st
    pr_ = {"quarter": q, "fy": fy, "q": qn, "source": sid, "published": SOURCES[sid]["published"],
           "release_time": SOURCES[sid]["filed"], "release": SOURCES[sid]["published"], "raw": raw,
           "sales_b": round(rv[0] / 1000, 4), "sales_pct": pct1(rv[1], rv[0]), "organic_pct": org,
           "opm": m, "opm_bp": round((m - m0) * 100, 1), "ptm": t, "ptm_bp": round((t - t0) * 100, 1),
           "eps_q": ep[0], "eps_q_prior": ep[1], "eps_pct": pct1(ep[1], ep[0]), "diluted_shares_m": sh[0],
           "rows": [t_rv, t_oi, t_pt, t_ep, t_sh], "next_print": nxt,
           "organic_note": (f"organic {org:+g}% as the release states it ({basis}; currency {fx:+g}%, acquisitions {acq:+g}%)"
                            if org_st is not None else
                            f"revenues {tot:+g}% ({basis}), currency {fx:+g}%, acquisitions {acq:+g}%: {org:+g}%")
                           + f" (the release: '{' '.join(qs)}')",
           "note": f"GAAP figures as the release reports them ({eps_basis}), the year-ago quarter from its own column"
                   + {"Q1 2011": "; the year-ago quarter without Athena Diagnostics and Lancaster Laboratories (discontinued operations, "
                                 "sold in April 2011), as the release restates it",
                      "Q2 2012": "; the year-ago quarter without the laboratory workstations business (discontinued operations from "
                                 "this quarter), as the release restates it"}.get(q, "")}
    PRINTS.append(pr_)
P = {p["quarter"]: p for p in PRINTS}
assert [P[q]["organic_pct"] for q in QS] == [1, 13, 5, 4, -3, 1, 4, 3, 5, 4, 4, 4, 4, 3, 2, 2], [P[q]["organic_pct"] for q in QS]
assert [P[q]["eps_q"] for q in QS] == [.65, .55, .57, .66, .75, .63, .56, .69, .77, .75, .79, .82, 1.07, .94, .76, .86]

# a Q4 print's full-year actuals (the release's twelve-month statement): they extend the history until the 10-K (the rollover rule)
FYCOMP = {
    "Q4 2009": (["For the full year, revenues declined 4% to $10.11 billion in 2009, compared with 2008 revenues of $10.50 billion.",
                 "The revenue decline reflects the impact of currency translation, which decreased revenues by 2%, and the effect of "
                 "acquisitions, which increased revenues by 1%."], -4, -2, 1, None, "as reported"),
    "Q4 2010": (["Revenues for 2010 grew 7% to $10.79 billion, compared with $10.11 billion in 2009. Acquisitions contributed 3% to the "
                 "growth, and currency translation had a negligible effect on revenues."], 7, 0, 3, None,
                "as reported; 'negligible' is 0"),
    "Q4 2011": (["Revenues for 2011 grew 11% to $11.73 billion, versus $10.57 billion a year ago."], 11, None, None, None,
                "as reported; the release states no currency or acquisition component for the year"),
    "Q4 2012": (["On a pro forma basis, as if Dionex and Phadia were owned for the full year in 2011, organic revenue grew 4%.",
                 "Acquisitions, other than Phadia and Dionex, increased revenue by 1% and currency translation lowered revenue by 2%."],
                None, -2, 1, 4, "pro forma, as if Dionex and Phadia were owned in 2011"),
}
for q, fy in (("Q4 2009", 2009), ("Q4 2010", 2010), ("Q4 2011", 2011), ("Q4 2012", 2012)):
    p = RP[q]
    a = r"^Twelve Months Ended|^Consolidated Statement of Income.*Year Ended"
    stop = r"^Reconciliation of Adjusted"
    rv, t_rv = row(p, r"Revenues", a, stop=stop)
    oi, _ = row(p, r"Operating Income", a, stop=stop)
    pt, _ = row(p, r"Income (from Continuing Operations )?Before Income Taxes", a, stop=stop)
    tx, _ = row(p, r"Provision for Income Taxes( \([a-z]\))?", a, stop=stop)
    ep, t_ep = row(p, r"Diluted", a, after=r"^Earnings per Share from Continuing Operations", stop=stop)
    sh, _ = row(p, r"Diluted", a, after=r"^Weighted Average Shares", stop=stop)
    ss, tot, fx, acq, org_st, basis = FYCOMP[q]
    qs = [quote(p, s) for s in ss]
    org = org_st if org_st is not None else (round(tot - fx - acq + 0.0, 1) if fx is not None else None)
    onote = (f"organic {org:+g}% as the release states it ({basis}; currency {fx:+g}%, acquisitions {acq:+g}%): '{' '.join(qs)}'"
             if org_st is not None else
             f"revenues {tot:+g}% ({basis}), currency {fx:+g}%, acquisitions {acq:+g}%: '{' '.join(qs)}'" if org is not None else
             f"organic n/r ({basis}): '{' '.join(qs)}'")
    P[q]["fy_actual"] = {
        "fy": fy, "fy_label": f"FY{fy % 100:02d}", "eps_normalized": ep[0], "revenue_usd_b": round(rv[0] / 1000, 4),
        "diluted_shares_m": sh[0], "op_margin": round(oi[0] / rv[0] * 100, 2), "pretax_margin": round(pt[0] / rv[0] * 100, 2),
        "pretax_margin_note": f"FY{fy % 100:02d} income from continuing operations before income taxes on revenues, as reported "
                              f"({P[q]['source']})",
        "tax_rate": round(abs(tx[0]) / pt[0], 4),
        "tax_note": f"FY{fy % 100:02d} provision for income taxes on income from continuing operations before income taxes",
        "sales_growth": pct1(rv[1], rv[0]), "organic_growth": org, "organic_note": onote,
        "sales_note": "acquisitions in, as published",
        "normalization_note": f"FY{fy % 100:02d} ${ep[0]:.2f} from continuing operations, the {q} release's twelve-month statement (GAAP)",
        "rows": [t_rv, t_ep]}
assert [P[q]["fy_actual"]["eps_normalized"] for q in ("Q4 2009", "Q4 2010", "Q4 2011", "Q4 2012")] == [2.01, 2.52, 2.65, 3.43], \
    [P[q]["fy_actual"]["eps_normalized"] for q in ("Q4 2009", "Q4 2010", "Q4 2011", "Q4 2012")]
assert [P[q]["fy_actual"]["organic_growth"] for q in ("Q4 2009", "Q4 2010", "Q4 2011", "Q4 2012")] == [-3, 4, None, 4]

# ── the vintages ──
PUB = {sid: SOURCES[sid]["published"] for sid in SOURCES}
PUB.update({sid: old["sources"][sid]["published"] for sid in old["sources"]})
WHYQ, RFQ, RF2Q, DIVQ, BUYQ, ORGQ = {}, {}, {}, {}, {}, {}
for y in TK:
    p = D[y]
    WHYQ[y] = find(p, r"(?:We enable|Our mission is to enable) our customers to make the world healthier, cleaner and safer by providing "
                      r"analytical instruments, equipment, reagents and consumables, software and services for research, manufacturing, "
                      r"analysis, discovery and diagnostics\.")
    RFQ[y] = find(p, r"Demand for (?:most|some) of our products depends on capital spending policies of our customers and on government "
                     r"funding policies\.")
    RF2Q[y] = quote(p, "Many factors, including public policy spending priorities, available resources and product and economic cycles, "
                       "have a significant effect on the capital spending policies of these entities.")
    assert "cyclical" not in joined(p).lower() and not re.search(r"\bcloud", joined(p).lower()), y
for y in (2009, 2010):
    DIVQ[y] = quote(D[y], "The company has never paid cash dividends and currently does not expect to pay cash dividends in the foreseeable "
                          "future.")
DIVQ[2011] = quote(D[2011], "The first cash dividend of $0.13 per outstanding share of our common stock will be paid on April 16, 2012 to "
                            "all stockholders of record on March 15, 2012.")
DIVQ[2012] = quote(D[2012], "The following table sets forth the per share dividends declared on the company’s common stock for 2012 and "
                            "2011.")
BUYQ[2009] = "; ".join([quote(D[2009], "On September 11, 2008, the Board of Directors authorized the repurchase of up to $500 million of the "
                                       "company’s common stock"),
                        quote(D[2009], "At December 31, 2009, no remaining authorization existed for repurchases of the company’s common "
                                       "stock.")])
BUYQ[2010] = "; ".join([quote(D[2010], "On September 8, 2010, the Board of Directors authorized the repurchase of up to an additional $750 "
                                       "million of the company’s common stock"),
                        quote(D[2010], "On February 23, 2011, the Board of Directors authorized the repurchase of up to an additional $750 "
                                       "million of the company's common stock"),
                        quote(D[2010], "At December 31, 2010, $487.5 million was available for future repurchases of the company’s common "
                                       "stock under these authorizations.")])
BUYQ[2011] = "; ".join([quote(D[2011], "On November 10, 2011, the Board of Directors authorized the repurchase of up to an additional $750 "
                                       "million of the company’s common stock"),
                        quote(D[2011], "At December 31, 2011, $650 million was available for future repurchases of the company’s common "
                                       "stock under these authorizations.")])
BUYQ[2012] = quote(D[2012], "On November 8, 2012, the Board of Directors authorized the repurchase of up to $1 billion of the company’s common "
                            "stock beginning January 1, 2013.")
ORGQ = {SID[2009]: (-3.0, quote(D[2009], "Aside from the effects of currency translation and acquisitions, net of divestitures, revenues "
                                         "decreased $342 million (3%)")),
        SID[2010]: (4.0, quote(D[2010], "Aside from the effects of currency translation and acquisitions, net of divestitures, revenues "
                                        "increased $433 million (4%)")),
        RSID[2010]: (4.0, quote(RD[2010], "Aside from the effects of currency translation and acquisitions, net of divestitures, revenues "
                                          "increased $411 million (4%)")),
        SID[2011]: (3.0, quote(D[2011], "Aside from the effects of currency translation and other acquisitions, net of divestitures, pro "
                                        "forma revenues increased $389 million (3%) over pro forma 2010 revenues")),
        RSID[2011]: (4.0, quote(RD[2011], "Aside from the effects of currency translation and other acquisitions, net of divestitures, pro "
                                          "forma revenues increased $406 million (4%) over pro forma 2010 revenues")),
        SID[2012]: (4.0, quote(D[2012], "Aside from the effects of currency translation and other acquisitions, net of divestitures, "
                                        "revenues in 2012 increased $474 million (4%) over pro forma 2011 revenues"))}
SEGS = {2: ("Analytical Technologies", "Laboratory Products and Services"),
        3: ("Analytical Technologies", "Specialty Diagnostics", "Laboratory Products and Services")}


def groups(p, n):
    out = []
    for name in SEGS[n]:
        v, _ = row(p, re.escape(name), r"^Overview of Results of Operations")
        out.append([name, round(v[0] / 1000, 4), pct1(v[1], v[0])])
    return out


eps = {int(k): v for k, v in lv["eps_normalized"].items()}
eps_src = {int(k): v for k, v in lv["eps_sources"].items()}
rev = {int(k): v for k, v in lv["revenue_usd_b"].items()}
sh = {int(k): v for k, v in lv["diluted_shares_m"].items()}
sh_src = {}
for k in sh:                          # the 2008-2009 vintages' share sources, from their publication dates
    sh_src[k] = next(s for s in lv["sources"] if PUB[s] == lv["shares_published"][str(k)])
VINT = []
for pubd, sid, t in TABLES:
    y = max(t["eps"])
    rec = sid in RSID.values()
    p = RD[y] if rec else D[y]
    for yy in t["eps"]:
        eps[yy], rev[yy], eps_src[yy] = t["eps"][yy], round(t["rev"][yy] / 1000, 4), sid
    for yy, v in SH[sid].items():
        sh[yy], sh_src[yy] = v, sid
    yrs = [yy for yy in sorted(eps) if yy > y - 10]
    pt_, _ = row(p, r"Income from Continuing Operations Before (Provision for )?Income Taxes", r"^CONSOLIDATED STATEMENT OF INCOME")
    tx_, _ = row(p, r"Provision for Income Taxes( \(Note \d+\))?", r"^CONSOLIDATED STATEMENT OF INCOME")
    ocf, _ = row(p, r"Net cash provided by operating activities", r"^CONSOLIDATED STATEMENT OF CASH FLOWS")
    cap, _ = row(p, r"Purchases? of property, plant and equipment", r"^CONSOLIDATED STATEMENT OF CASH FLOWS")
    rv_, oi_ = [t["rev"][y], t["rev"][y - 1]], t["oi"][y]
    tenk = SID[y]
    srcs = sorted({eps_src[k] for k in yrs} | {sh_src[k] for k in yrs} - {sid}, key=lambda s: int(s[2:]))
    n_seg = 3 if y >= 2011 else 2
    v = {"published": pubd, "sources": [sid] + [s for s in srcs if s != sid] + ([tenk] if rec and tenk not in srcs else []),
         "company": "Thermo Fisher Scientific Inc.", "exchange": "NYSE",
         "business_line": lv["business_line"],
         "fiscal_year_ends": {str(k): (lv["fiscal_year_ends"].get(str(k)) or f"{k}-12-31") for k in yrs},
         "eps_normalized": {str(k): eps[k] for k in yrs},
         "eps_published": {str(k): PUB[eps_src[k]] for k in yrs}, "eps_sources": {str(k): eps_src[k] for k in yrs},
         "eps_first_excluded": ({"1999": lv["eps_first_excluded"]["1999"]} if 2000 in yrs else {}),
         "normalization": "GAAP diluted EPS from continuing operations before the extraordinary item and the cumulative effect, each year "
                          "from the latest filing that reports it (the company's adjusted EPS also removes the recurring amortization of "
                          "acquisition-related intangible assets: the AVGO, PFE and V rule); "
                          + ("FY01 kept (the FY2001 test of the 2008-2009 batch); FY06 kept at GAAP (its merger-year charges under its "
                             "income); " if 2001 in yrs else "FY06 kept at GAAP (its merger-year charges under its income); " if 2006 in yrs
                             else "")
                          + "; ".join(f"FY{k % 100:02d} kept: its listed ${ITEMS[k]['charges_m']:.1f}M pre-tax charge for restructuring "
                                      f"and other costs is under its ${ITEMS[k]['income_m']:,.1f}M income from continuing operations"
                                      for k in sorted(ITEMS) if k <= y)
                          + ("; FY06-FY10 restated for the discontinued Athena Diagnostics and Lancaster Laboratories (the 8-K of "
                             "2011-07-12, a vintage of its own; FY05 and earlier as first published, a seam)" if sid == RSID[2010] else "")
                          + ("; FY07-FY11 restated for the discontinued laboratory workstations business (the 8-K of 2012-08-10, a "
                             "vintage of its own)" if sid == RSID[2011] else "")
                          + ("; each year from continuing operations as the latest filing that reports it restates it, FY05 and "
                             "earlier as first published (a seam)" if y >= 2011 and not rec else ""),
         "revenue_usd_b": {str(k): rev[k] for k in yrs},
         "diluted_shares_m": {str(k): sh[k] for k in yrs}, "shares_published": {str(k): PUB[sh_src[k]] for k in yrs},
         "fy_label": f"FY{y % 100:02d}",
         "prev_fy_op_margin": round(oi_ / rv_[0] * 100, 2),
         "prev_fy_op_margin_note": f"FY{y % 100:02d} operating income on revenues, as reported" + (" (as recast)" if rec else ""),
         "prev_fy_pretax_margin": round(pt_[0] / rv_[0] * 100, 2),
         "prev_fy_pretax_margin_note": f"FY{y % 100:02d} income from continuing operations before income taxes on revenues, as reported"
                                       + (" (as recast)" if rec else ""),
         "tax_rate": round(abs(tx_[0]) / pt_[0], 4),
         "tax_note": f"FY{y % 100:02d} provision for income taxes on income from continuing operations before income taxes"
                     + (" (as recast)" if rec else ""),
         "prev_fy_sales_growth": pct1(rv_[1], rv_[0]), "sales_note": "acquisitions in, as published",
         "prev_fy_organic_growth": ORGQ[sid][0],
         "prev_fy_organic_note": f"the {'8-K of ' + pubd + ' (recast)' if rec else f'FY{y} 10-K'}: '{ORGQ[sid][1]}'",
         "dividend_annual": 0.0 if y <= 2010 else None,
         "dividend_note": (f"no dividend: '{DIVQ[y]}' ({SID[y]})" if y <= 2010 else
                           f"'{DIVQ[y]}' ({SID[y]}); the rate in force is the latest dividend fact"),
         "groups": groups(p, n_seg),
         "groups_basis": f"{y} revenues by business segment" + (" as recast" if rec else ""),
         "why": f"'{WHYQ[y]}' The capital spending risk factor: '{RFQ[y]}' '{RF2Q[y]}' (the word 'cyclical' does not occur in this "
                f"10-K)",
         "cloud_note": f"the FY{y} 10-K does not name cloud computing (the word 'cloud' does not occur in it)",
         "ocf_b": round(ocf[0] / 1000, 3), "capex_b": round(-cap[0] / 1000, 3), "fcf_b": round((ocf[0] + cap[0]) / 1000, 3),
         "fcf_label": f"FY{y % 100:02d}", "cash_return_text": BUYQ[y].replace("’", "'"),
         "pe_window_start": "2000-01-02", "recast": rec}
    if rec:
        v["recast_note"] = quote(path(RCST[y][0], "8-K__*.rows.txt"), "The reclassification had no effect on the Company’s historical "
                                                                      "reported net income or earnings per share.")
    assert v["sources"][0] == sid and len(set(v["sources"])) == len(v["sources"]), v["sources"]
    VINT.append(v)
assert [list(v["eps_normalized"]) for v in VINT][0] == [str(k) for k in range(2000, 2010)]
assert [list(v["eps_normalized"]) for v in VINT][-1] == [str(k) for k in range(2003, 2013)]
assert VINT[-1]["eps_normalized"] == {"2003": 1.05, "2004": 1.31, "2005": 1.21, "2006": .78, "2007": 1.67, "2008": 2.16, "2009": 1.91,
                                      "2010": 2.41, "2011": 2.66, "2012": 3.43}, VINT[-1]["eps_normalized"]

# ── the dividend (each rate from the filing that first states it: the FY2011 10-K's first $0.13, the Q4 2012 release's $0.15) ──
DIVS = [{"published": PUB[SID[2011]], "source": SID[2011], "quarterly": 0.13, "annual": 0.52, "quote": DIVQ[2011]},
        {"published": PUB[RSRC["Q4 2012"]], "source": RSRC["Q4 2012"], "quarterly": 0.15, "annual": 0.60,
         "quote": quote(RP["Q4 2012"], "Initiated first quarterly dividend in company history and increased dividend by 15% in the fourth "
                                       "quarter to $0.15, based on strong performance and outlook.")}]

for v in VINT:                        # the dividend: none on the 2009-2010 vintages; afterwards the latest rate public on the vintage's date
    if v["dividend_annual"] is None:  # (the builder reads the dividend facts themselves; this keeps the vintage complete)
        v["dividend_annual"] = [d["annual"] for d in DIVS if d["published"] <= v["published"]][-1]

# ── guides (current fiscal year): every EPS guide is adjusted only, no field (as 2008-2009); the fiscal-year revenue guide in dollars
# with the growth the release states, used as stated (the AXP rev_growth encoding); no margin guide. The 2011 guide the Phadia close
# raised in August 2011 ($11.79-11.89 billion, $4.15-4.25) was never filed (the Q3 2011 release names it as "previous"): unused ──
G = []


def guide(fy, q, quotes, rev_growth, rev_usd_b, adj_eps, basis):
    p = RP[q]
    g = {"fy": fy, "published": SOURCES[RSRC[q]]["published"], "source": RSRC[q], "doc": f"{q} release",
         "quote": " ".join(quote(p, s) for s in quotes), "rev_growth": rev_growth, "rev_guide_usd_b": rev_usd_b,
         "rev_basis": basis, "eps_adj": adj_eps,
         "adj_note": f"adjusted EPS ${adj_eps[0]:.2f}-{adj_eps[1]:.2f} (excludes the amortization of acquisition-related intangible "
                     "assets, which recurs): no field",
         "adj_only_quote": quote(p, "Thermo Fisher’s earnings guidance, however, is only provided on an adjusted basis.")}
    G.append(g)


guide(2010, "Q4 2009", ["we expect to grow revenues by 5 to 7 percent in 2010 to a range of $10.60 to $10.80 billion. We expect to achieve "
                        "adjusted EPS growth of 8 to 13 percent, to a range of $3.30 to $3.45."], [5, 7], [10.60, 10.80], [3.30, 3.45],
      "FY2009 as reported")
guide(2010, "Q1 2010", ["we are raising our 2010 adjusted EPS guidance to a new range of $3.40 to $3.50, for 11 to 15% growth over 2009.",
                        "we are also raising the low end of our revenue guidance to a new range of $10.65 to $10.80 billion based on our "
                        "solid operating performance and the acquisitions we’ve made to date. This would result in 5 to 7% growth in "
                        "revenues over 2009."], [5, 7], [10.65, 10.80], [3.40, 3.50], "FY2009 as reported")
guide(2010, "Q2 2010", ["are maintaining our adjusted EPS guidance of $3.40 to $3.50 per share, for 11 to 15% growth over 2009.",
                        "we are adjusting our revenue guidance from a range of $10.65 to $10.80 billion to a new range of $10.60 to "
                        "$10.75, for 5 to 6% growth in revenues year to year."], [5, 6], [10.60, 10.75], [3.40, 3.50],
      "FY2009 as reported")
guide(2010, "Q3 2010", ["Thermo Fisher announced that it is raising its 2010 adjusted EPS guidance to a new range of $3.47 to $3.53, which "
                        "would result in 14% to 16% EPS growth over 2009. The company is also raising its 2010 revenue guidance to a new "
                        "range of $10.72 billion to $10.80 billion, for 6% to 7% revenue growth year to year."], [6, 7], [10.72, 10.80],
      [3.47, 3.53], "FY2009 as reported")
guide(2011, "Q4 2010", ["The company expects to achieve adjusted EPS in the range of $4.00 to $4.10 for 2011, which would result in 12% to "
                        "15% EPS growth over 2010. The company expects to achieve 2011 revenues in the range of $11.33 billion to $11.45 "
                        "billion, for 5% to 6% revenue growth year over year.",
                        "The 2011 guidance does not include the acquisition of Dionex, as the transaction has not yet closed"],
      [5, 6], [11.33, 11.45], [4.00, 4.10], "FY2010 as reported; the pending Dionex acquisition out")
guide(2011, "Q1 2011", ["The company is raising its adjusted EPS guidance by $.05 to a new range of $4.05 to $4.15 for 2011, which would "
                        "result in 17% to 20% EPS growth over 2010. The company is raising the midpoint of its 2011 revenue guidance by "
                        "$180 million to a new range of $11.52 billion to $11.62 billion, for 9% to 10% revenue growth over 2010.",
                        "This guidance includes the benefit of the Dionex acquisition, which is expected to close in mid-May"],
      [9, 10], [11.52, 11.62], [4.05, 4.15], "FY2010 without the businesses sold; Dionex in from its expected close")
guide(2011, "Q2 2011", ["The company is raising its adjusted EPS guidance by $0.03 to a new range of $4.08 to $4.18 for 2011, which would "
                        "result in 18% to 21% EPS growth over 2010. The company is also raising its 2011 revenue guidance by $80 million "
                        "to a new range of $11.60 billion to $11.70 billion as a result of more favorable foreign exchange and recent "
                        "acquisitions. This would lead to 10% to 11% revenue growth over 2010. This guidance does not include any impact "
                        "from the pending acquisition of Phadia"], [10, 11], [11.60, 11.70], [4.08, 4.18],
      "FY2010 without the businesses sold; the pending Phadia acquisition out")
guide(2011, "Q3 2011", ["Its previous adjusted EPS guidance of $4.15 to $4.25 is now expected to be in the range of $4.11 to $4.17, which "
                        "would result in 19% to 21% EPS growth over 2010. The company is also revising its previous revenue guidance of "
                        "$11.79 billion to $11.89 billion to a new range of $11.62 billion to $11.70 billion, for 10% to 11% revenue "
                        "growth over 2010."], [10, 11], [11.62, 11.70], [4.11, 4.17], "FY2010 without the businesses sold")
guide(2012, "Q4 2011", ["The company expects to achieve adjusted EPS in the range of $4.67 to $4.82 for 2012, which would result in 12% to "
                        "16% EPS growth over 2011. The company expects to achieve 2012 revenues in the range of $12.15 billion to $12.35 "
                        "billion, for 4% to 5% revenue growth year over year."], [4, 5], [12.15, 12.35], [4.67, 4.82],
      "FY2011 as reported")
guide(2012, "Q1 2012", ["The company is raising its previous 2012 revenue guidance of $12.15 to $12.35 billion to a new range of $12.27 to "
                        "$12.43 billion, for 5% to 6% revenue growth year over year. Thermo Fisher is also raising its adjusted EPS "
                        "guidance of $4.67 to $4.82 to a new range of $4.71 to $4.83, which would result in 13% to 16% adjusted EPS "
                        "growth over 2011."], [5, 6], [12.27, 12.43], [4.71, 4.83], "FY2011 as reported")
guide(2012, "Q2 2012", ["it now expects to generate revenue of $12.14 to $12.26 billion in 2012, resulting in 5% to 6% revenue growth "
                        "year-over-year. The company is raising its adjusted EPS guidance to a new range of $4.74 to $4.84",
                        "The 2012 guidance does not include the impact of the pending acquisition of One Lambda nor any future "
                        "acquisitions."], [5, 6], [12.14, 12.26], [4.74, 4.84],
      "FY2011 without the laboratory workstations business; the pending One Lambda acquisition out")
guide(2012, "Q3 2012", ["the company now expects to generate revenue of $12.32 to $12.40 billion in 2012, resulting in 7% revenue growth "
                        "year-over-year. The company is also raising its adjusted EPS guidance to a new range of $4.81 to $4.88, leading "
                        "to 16% to 17% adjusted EPS growth over 2011."], [7, 7], [12.32, 12.40], [4.81, 4.88],
      "FY2011 without the laboratory workstations business")
guide(2013, "Q4 2012", ["The company expects to achieve adjusted EPS in the range of $5.32 to $5.46 for 2013, which would result in 8% to "
                        "11% adjusted EPS growth over 2012. The company expects to achieve 2013 revenue in the range of $12.80 billion to "
                        "$13.00 billion, for 2% to 4% revenue growth year over year."], [2, 4], [12.80, 13.00], [5.32, 5.46],
      "FY2012 as reported")
guide(2013, "Q1 2013", ["The company is updating its revenue guidance range from $12.80 to $13.00 billion to a new range of $12.84 to $13.00 "
                        "billion, resulting in 3% to 4% growth year over year. It is also updating full year 2013 adjusted EPS guidance "
                        "from $5.32 to $5.46 to a new range of $5.27 to $5.39",
                        "The 2013 guidance does not include the acquisition of Life Technologies or the impact of related financing "
                        "activities."], [3, 4], [12.84, 13.00], [5.27, 5.39], "FY2012 as reported; the pending Life Technologies "
                                                                               "acquisition out")
guide(2013, "Q2 2013", ["Thermo Fisher is updating its full year revenue guidance to a new range of $12.83 to $12.95 billion from its "
                        "previous range of $12.84 to $13.00 billion, reflecting increased headwinds from currency exchange rates. This "
                        "results in 3% to 4% revenue growth over 2012, consistent with previous guidance.",
                        "raising the low end by $0.02 to a new range of $5.29 to $5.39"], [3, 4], [12.83, 12.95], [5.29, 5.39],
      "FY2012 as reported; the pending Life Technologies acquisition out")
guide(2013, "Q3 2013", ["Thermo Fisher is raising the low end of its revenue guidance by $40 million to a new range of $12.87 to $12.95 "
                        "billion, resulting in 3% to 4% revenue growth over 2012. The company is also raising the low end of its adjusted "
                        "EPS guidance by $0.02 to a new range of $5.31 to $5.39, for 7% to 9% growth year over year."], [3, 4],
      [12.87, 12.95], [5.31, 5.39], "FY2012 as reported; the pending Life Technologies acquisition out")
quote(RP["Q3 2013"], "The 2013 guidance does not include the pending acquisition of Life Technologies or the impact of related financing "
                     "activities.")
quote(RP["Q3 2011"], "Thermo Fisher Scientific Inc. (NYSE: TMO)")
assert not [v for v in chart.get("events", {}).get("splits", {}).values()
            if dt.datetime.fromtimestamp(v["date"] + off, dt.timezone.utc).date().isoformat() > "1997-01-01"], "a split after 1996"

# ── assemble, asserting every earlier fact is unchanged ──
for s in SOURCES.values():
    assert START <= s["published"] <= CUT
f["sources"].update(SOURCES)
f["history_vintages"] += VINT
f["prints"] += PRINTS
f["guides"] += G
f["dividends"] += DIVS
f["one_off_tests"].update({str(k): v for k, v in ITEMS.items()})
f["_doc"] = old["_doc"].replace("for the 2008-2009 retrospective, generated by retro/generators/tmo/gen_tmo.py",
                                "for the 2008-2013 retrospective, generated by retro/generators/tmo/gen_tmo.py (2008-2009) and "
                                "gen_tmo_1013.py (2010-2013)")
assert f["_doc"] != old["_doc"]
for k in old:
    if k in ("_doc",):
        continue
    if isinstance(old[k], list):
        assert f[k][:len(old[k])] == old[k], k
    elif isinstance(old[k], dict):
        assert all(f[k][kk] == vv for kk, vv in old[k].items()), k
    else:
        assert f[k] == old[k], k
out = A.out or os.path.join(REPO, "retro", "facts", "TMO.json")
with open(out, "w", encoding="utf-8") as fh:
    json.dump(f, fh, ensure_ascii=False, indent=1)
    fh.write("\n")
ck = A.checklist or os.path.join(SP, "checklist_tmo_1013.json")
with open(ck, "w", encoding="utf-8") as fh:
    json.dump(CHECK, fh, ensure_ascii=False, indent=1)
print(f"{out}: +{len(SOURCES)} sources, +{len(VINT)} vintages, +{len(PRINTS)} prints, +{len(G)} guides, +{len(DIVS)} dividends; "
      f"checklist {sum(len(v) for v in CHECK.values())} strings -> {ck}")
for v in VINT:
    print(f"  vintage {v['published']} {v['sources'][0]}: EPS {v['eps_normalized']} shares {v['diluted_shares_m']} groups {v['groups']}")
for p in PRINTS:
    print(f"  {p['quarter']} {p['published']}: rev {p['sales_pct']:+.1f}% org {p['organic_pct']:+g} eps {p['eps_q']} ({p['eps_pct']:+.1f}%) "
          f"opm {p['opm_bp']:+.0f}bp ptm {p['ptm_bp']:+.0f}bp sh {p['diluted_shares_m']}")
