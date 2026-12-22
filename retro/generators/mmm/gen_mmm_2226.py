#!/usr/bin/env python3
"""Extend retro/facts/MMM.json with 2022-2026 (filings accepted 2021-12-01 to 2026-11-27), asserting that every earlier fact is
unchanged. Same discipline as gen_mmm.py, gen_mmm_1013.py, gen_mmm_1417.py and gen_mmm_1821.py: each raw figure is read from its own
labelled row of a named table (the row text is kept in the fact and written to the verbatim checklist), every rate, margin and change is
computed, and every quote is asserted present in its own filing word for word. Only filings accepted on or before 2026-11-27 are read.
The downloads (keep them outside the repo, e.g. the session scratchpad):

    python3 retro/tools/edgar.py index 66740 <dir>
    python3 retro/tools/edgar.py fetch 66740 <dir> --from 2021-12-01 --to 2026-11-30 --forms 8-K 8-K/A 10-K 10-K/A
    python3 retro/tools/edgar.py fetch 66740 <dir> --from 2024-07-01 --to 2024-08-31 --forms 10-Q      # the dividend reset

    python3 -I retro/generators/mmm/gen_mmm_2226.py --filings <dir> [--facts-in <2008-2021 sheet>] [--out retro/facts/MMM.json]
    python3 -I retro/tools/verbatim.py <dir>/checklist_mmm_2226.json

--facts-in is the 2008-2021 sheet the earlier generators write (default: retro/facts/MMM.json, which must then hold 2008-2021 only).
What the batch reads and decides is in retro/README.md, "MMM 2022-2026".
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
START, CUT = "2022-01-01", "2026-11-27"
CIK = 66740
ROWS = {r[3]: r for r in json.load(open(os.path.join(SP, "allrows.json")))}
chart = retro_tool.chart("MMM")
off = chart["meta"]["gmtoffset"]
TDAYS = sorted({dt.datetime.fromtimestamp(t + off, dt.timezone.utc).date().isoformat()
                for t, c in zip(chart["timestamp"], chart["indicators"]["quote"][0]["close"]) if c is not None})
old = json.load(open(A.facts_in or os.path.join(REPO, "retro", "facts", "MMM.json"), encoding="utf-8"))
assert all(s["published"] <= "2021-12-31" for s in old["sources"].values()), "--facts-in must be the 2008-2021 sheet"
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
    t = t.replace(",", "").replace("$", "").replace("%", "").rstrip("*").strip()
    if t in ("—", "--", "–", "-", ""):
        return 0.0
    neg = t.startswith("(") and t.endswith(")")
    return -float(t.strip("()")) if neg else float(t)


def cells(line):
    """A converted row's cells, with the converter's split negative cells ('(6.0 | )%') joined back."""
    line = re.sub(r"\(([\d.,]+) \| \)%?", r"(\1)", line.replace("​", ""))
    return [c.strip() for c in line.split("|") if c.strip()] or [""]


NUMCELL = re.compile(r"^\(?-?[\d,]+(\.\d+)?\)?%?$|^[—–-]%?$")


def row(p, label, anchor=None, after=None, n=None, nth=1):
    """The nth row of a converted HTML filing whose first cell matches `label` (a regex), at or after the first line matching
    `anchor` (and then `after`), whose other cells are numbers; returns (numbers, the row's text). The row goes to the checklist."""
    ls = lines(p)
    i = 0
    for a in [x for x in (anchor, after) if x]:
        i = next(k for k in range(i, len(ls)) if re.search(a, ls[k]))
    seen = 0
    for k in range(i, len(ls)):
        cs = cells(ls[k])
        if re.fullmatch(label, cs[0]) and len(cs) > 1 and all(NUMCELL.match(c) for c in cs[1:] if c):
            vals = [num(c) for c in cs[1:] if c]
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
    if (t.hour, t.minute) < (9, 30):
        when = f"accepted {t:%Y-%m-%d %H:%M} ET, before the open"
    elif (t.hour, t.minute) < (16, 0):
        when = f"accepted {t:%Y-%m-%d %H:%M} ET, during the session"
    else:
        when = f"accepted {t:%Y-%m-%d %H:%M} ET, after the close: counts from {day}"
    assert START <= day <= CUT, (acc, day)
    return day, when


SOURCES = {}
NEXT_ID = [max(int(k[2:]) for k in old["sources"]) + 1]


def src(acc, title, supports):
    sid = f"MM{NEXT_ID[0]}"
    NEXT_ID[0] += 1
    day, when = pub(acc)
    SOURCES[sid] = {"published": day, "filed": when, "title": title,
                    "url": f"https://www.sec.gov/Archives/edgar/data/{CIK}/{acc.replace('-', '')}/{acc}.txt", "supports": supports}
    return sid


pct1 = lambda a, b: round((b / a - 1) * 100 + 0.0, 1)


def eps_growth(e, e0):
    """EPS growth on the year-ago quarter; a year-ago loss measures it on its absolute value (the CAT rule, as 3M's own releases
    state it: Q2 2024's $2.17 against $(12.94) is 'up 117%'); a year-ago $0.00 has none."""
    if e0 > 0:
        return pct1(e0, e)
    return None if e0 == 0 else round((e - e0) / abs(e0) * 100 + 0.0, 1)


# ── sources: the 10-Ks (FY2021-FY2025), the 8-K of 2022-04-26 updating the FY2021 10-K, the twenty releases (Q4 2021-Q3 2026), the
# outlook 8-K of 2022-02-14 (the FY2022 guide), the 8-K of 2024-03-08 (the Solventum distribution) and the Q2 2024 10-Q (the dividend
# declared after the spin-off) ──
TK = {2021: "0000066740-22-000010", 2022: "0000066740-23-000014", 2023: "0000066740-24-000016", 2024: "0000066740-25-000006",
      2025: "0000066740-26-000014"}
RCK = {2021: "0000066740-22-000038"}
REL = {"Q4 2021": "0000066740-22-000003", "Q1 2022": "0000066740-22-000032", "Q2 2022": "0000066740-22-000061",
       "Q3 2022": "0000066740-22-000073", "Q4 2022": "0000066740-23-000003", "Q1 2023": "0000066740-23-000023",
       "Q2 2023": "0000066740-23-000056", "Q3 2023": "0000066740-23-000088", "Q4 2023": "0000066740-24-000005",
       "Q1 2024": "0000066740-24-000051", "Q2 2024": "0000066740-24-000077", "Q3 2024": "0000066740-24-000098",
       "Q4 2024": "0000066740-25-000002", "Q1 2025": "0000066740-25-000036", "Q2 2025": "0000066740-25-000061",
       "Q3 2025": "0000066740-25-000086", "Q4 2025": "0000066740-26-000003", "Q1 2026": "0000066740-26-000171",
       "Q2 2026": "0000066740-26-000242", "Q3 2026": "0000066740-26-000308"}
OUT8K = {"2022-02-14": "0000066740-22-000020"}
DIST8K = "0000066740-24-000023"
TENQ = {"Q2 2024": "0000066740-24-000080"}
D, SID, RC, RCID, RP, RID, OP, OID = {}, {}, {}, {}, {}, {}, {}, {}
EVENTS = sorted([(ROWS[a][1], "k", y, a) for y, a in TK.items()] + [(ROWS[a][1], "r", y, a) for y, a in RCK.items()] +
                [(ROWS[a][1], "p", q, a) for q, a in REL.items()] + [(ROWS[a][1], "o", d, a) for d, a in OUT8K.items()] +
                [(ROWS[DIST8K][1], "d", "2024-03-08", DIST8K)] + [(ROWS[a][1], "q", q, a) for q, a in TENQ.items()])
for _, kind, key, acc in EVENTS:
    if kind == "k":
        D[key] = path(acc, "10-K__*.rows.txt")
        SID[key] = src(acc, f"3M Company FY{key} 10-K", f"history vintage FY{key}: the statements of income and cash flows (Item 6 "
                       "'[Reserved]': three years), Item 7's reconciliation of the company's adjusted (non-GAAP) figures, the business "
                       "segments table, the dividend and repurchase paragraphs, Item 1 and Item 1A")
    elif kind == "r":
        RC[key] = path(acc, "EX-99*_d2.rows.txt")
        RCID[key] = src(acc, f"3M 8-K updating the FY{key} 10-K (Item 8.01, exhibit 99: the annual report updated)",
                        "history vintage FY2021 updated: business segments without dual credit and litigation costs in Safety and "
                        "Industrial, and the non-GAAP measures on an updated basis for special items (net sales, income before taxes "
                        "and GAAP EPS unchanged)")
    elif kind == "p":
        RP[key] = path(acc, "EX-99.1*.rows.txt")
        RID[key] = src(acc, f"3M {key} earnings release (8-K Item 2.02, exhibit 99.1)",
                       f"the {key} print: the statement of income, the sales change analysis, the special items, the outlook")
    elif kind == "o":
        OP[key] = path(acc, "EX-99.1*.rows.txt")
        OID[key] = src(acc, f"3M 8-K of {key} (Item 7.01, exhibit 99.1: the strategic update and 2022 outlook meeting)",
                       "the FY2022 EPS and organic sales growth guide")
    elif kind == "d":
        DISTP = path(acc, "EX-99.1*.rows.txt")
        DISTID = src(acc, "3M 8-K of 2024-03-08 (Item 8.01, exhibit 99.1: the Board approves the spin-off of Solventum)",
                     "the distribution of one Solventum share for every four 3M shares, record date and distribution date")
    else:
        QP = path(acc, "10-Q__*.rows.txt")
        QID = src(acc, f"3M {key} 10-Q", "the second-quarter 2024 dividend declared after the Solventum spin-off (the dividend paragraph only)")
for q, a in REL.items():                            # every release before the open; Q2 2024 and Q2 2025 on a Friday (each dated its own week)
    when = SOURCES[RID[q]]["filed"]
    assert "before the open" in when, (q, when)
    assert (dt.date.fromisoformat(SOURCES[RID[q]]["published"]).weekday() == 4) == (q in ("Q2 2024", "Q2 2025")), q
assert "before the open" in SOURCES[OID["2022-02-14"]]["filed"]

# the 8-Ks that add nothing (read by their items and exhibits; none states a guided figure for the year in numbers on a basis the
# models use): the Neogen agreements (2021-12-14, 2021-12-16), the officers', directors' and governance 8-Ks, the segment supplement
# of 2022-02-11 (Item 2.02: prior periods recast on an 'updated basis (non-GAAP measure)'), the Zwijndrecht and PFAS updates
# (2022-03-30, 2022-07-06, 2022-12-20), the Aearo chapter 11 8-Ks of 2022-08, the Neogen split-off 8-Ks of 2022-08 and 2022-09, the PWS
# and Combat Arms settlements (2023-06-22, 2023-08-29 and its 8-K/A), the credit agreements and debt offerings, the CEO and CFO
# appointments (2024-03-12, 2024-08-01), the pro forma 8-K of 2024-04-04 (Item 2.01: pro forma, unused), the investor day 8-K of
# 2025-02-26 ('3M reiterates its 2025 guidance'; the 2026-2027 objectives display only), the New Jersey settlement of 2025-05-12, the
# votes and the 2026 material agreements
for acc, pat, s in (
        ("0000066740-22-000017", "EX-99*.rows.txt", "Until 3M’s interim financial statements as of and for the quarter ending March 31, "
                                                    "2022 are issued, amounts on the updated basis are not in accordance with U.S. GAAP "
                                                    "and, as a result, are considered non-GAAP measures."),
        ("0000066740-25-000019", "EX-99.1*.rows.txt", "3M reiterates its 2025 guidance and provides the following 2026 and 2027 adjusted "
                                                      "outlook:"),
        ("0000066740-24-000044", "EX-99.1*.rows.txt", "UNAUDITED PRO FORMA CONDENSED CONSOLIDATED FINANCIAL STATEMENTS")):
    quote(path(acc, pat), s)

# ── the company's adjusted EPS: from Q1 2022 on an updated basis that also removes the recurring net costs for significant litigation
# (legal fees, accrual changes and insurance recoveries every quarter), from 2023 also the results of the manufactured PFAS products,
# from 2025 the changes in the value of the retained Solventum shares: a recurring line removed every year, so not a figure excluding
# only one-offs (the NKE FY2007, AVGO and PFE test of 2008); the years from 2022 are GAAP, 2019-2021 keep the company's figures on the
# previous basis (the FY2021 10-K's), and the guides on the adjusted basis give no EPS field ──
Q1_22 = RP["Q1 2022"]
UPD_WHY = quote(Q1_22, "In response to feedback from our shareholders and to provide additional clarity on the strength of our "
                "underlying business performance, starting in the first quarter we are reporting adjusted earnings to exclude costs "
                "for significant litigation.")
UPD_DEF = quote(Q1_22, "Net costs include the impacts of changes in accrued liabilities, external legal fees, and insurance recoveries, "
                "along with the associated tax impacts.")
v_, t_ = row(Q1_22, r"Additional net costs per share treated as special item under updated basis")
assert v_ == [0.61, 0.44, 0.11], v_
PFAS_BASIS = quote(RP["Q4 2022"], "Beginning in 2023, 3M expects to adjust for the results of these manufactured PFAS products in "
                   "arriving at non-GAAP results.")
NEWBASIS_26 = quote(RP["Q3 2026"], "New basis: Updated non-GAAP reporting treats intangible asset amortization as a special item for "
                    "all periods presented.")
NOGAAP = "3M cannot, without unreasonable effort, forecast certain items required to develop meaningful comparable GAAP financial measures"

def sales_change(p, period):
    """Worldwide local-currency sales growth including acquisitions (the 2008 definition: organic plus acquisitions, the two rows the
    table states) and the price contribution where the table prints one (Q4 2021 only), from the period's sales change analysis: the
    'Total Company' row of the business segment table where the period prints one, else the geographic table's worldwide column."""
    ls = lines(p)
    k0 = next(k for k, ln in enumerate(ls) if re.match(r"SALES CHANGE( ANALYSIS)?( ?\(?[a-z0-9]\)?)?$", ln.strip()))
    k0 = next(k for k in range(k0, len(ls)) if re.fullmatch(period, ls[k].strip()))
    end = next((k for k in range(k0 + 1, len(ls)) if re.match(r"(Three|Six|Nine|Twelve) months ended|Year ended", ls[k])
                and not re.fullmatch(period, ls[k].strip())), len(ls))
    blk = list(range(k0, end))
    got, rows_ = {}, []
    hdr = None
    for k in blk:
        cs = cells(ls[k])
        if re.match(r"(?i)(worldwide sales change by business segment|by reportable business segment)", cs[0]):
            hdr = [c.lower() for c in cs[1:]]
        if cs[0] == "Total Company" and hdr and len(cs) == len(hdr) + 1:
            vals = dict(zip(hdr, (num(c) for c in cs[1:])))
            got["org"] = vals[next(h for h in hdr if h.startswith("organic"))]
            got["acq"] = vals.get("acquisitions", 0.0)
            rows_.append(ls[k])
            break
    if not rows_:                                     # the geographic table's worldwide column (Q2 2024 to Q1 2025)
        for k in blk:
            cs = cells(ls[k])
            if cs[0] == "Organic sales" and "org" not in got:
                got["org"] = num(cs[-1]); rows_.append(ls[k])
            if cs[0] == "Acquisitions" and "acq" not in got:
                got["acq"] = num(cs[-1]); rows_.append(ls[k])
        got.setdefault("acq", 0.0)
    price = None
    for k in blk:
        cs = cells(ls[k])
        if cs[0] == "Price" and len(cs) == 2:
            price = num(cs[1]); rows_.append(ls[k])
    for r_ in rows_:
        CHECK.setdefault(p, []).append(r_)
    assert "org" in got, (p, period)
    lc = round(got["org"] + got["acq"] + 0.0, 1)
    how = (f"organic {got['org']:+.1f}% plus acquisitions {got['acq']:+.1f}%" if got["acq"] else
           f"organic {got['org']:+.1f}% (no acquisitions in the period)")
    return lc, price, how, rows_


# ── the history vintages: Item 6 is '[Reserved]' in every 10-K of the range (asserted), so each takes three years from its statement
# of income, the earlier years carried from the latest earlier vintage ──
for y in TK:
    assert re.search(r"Item 6\. ?\[Reserved\]", joined(D[y])), y
assert "Item 6" not in joined(RC[2021]) or "ITEM 7" in joined(RC[2021])
SI = r"^Consolidated Statement of Income( \(Loss\))?$"
EPSV = r"Earnings (\(loss\) )?per share (attributable to 3M common shareholders|from continuing operations) — diluted"
SHV = r"Weighted average 3M common shares outstanding — diluted"


def stmt(p, last):
    ns_, _ = row(p, r"Net sales", SI)
    sh_, _ = row(p, SHV, SI)
    ep_, _ = row(p, EPSV, SI)
    pt_, _ = row(p, r"Income (\(loss\) )?(from continuing operations )?before income taxes", SI)
    tx_, _ = row(p, r"Provision (\(benefit\) )?for income taxes", SI)
    oi_, _ = row(p, r"Operating income( \(loss\))?", SI)
    return {"ns": {last - i: ns_[i] for i in range(3)}, "sh": {last - i: sh_[i] for i in range(3)},
            "eps": {last - i: ep_[i] for i in range(3)}, "pt": pt_, "tx": tx_, "oi": oi_}


ST = {y: stmt(D[y], y) for y in TK}
STR = stmt(RC[2021], 2021)
assert STR == ST[2021], "the 8-K of 2022-04-26 changes no consolidated figure the models read"
assert [ST[y]["eps"][y] for y in TK] == [10.12, 10.18, -12.63, 7.26, 6.00]
assert ST[2024]["eps"] == {2024: 7.26, 2023: -15.17, 2022: 7.07}, ST[2024]["eps"]      # from continuing operations (Solventum out)
assert ST[2025]["eps"] == {2025: 6.00, 2024: 7.26, 2023: -15.17}
quote(D[2024], "Earnings (loss) per share from continuing operations — diluted | 7.26 | (15.17) | 7.07")
# the company's figures on the previous basis, from the FY2021 10-K's reconciliation (the latest filing that prints them)
PREV = {}
for y in (2019, 2020, 2021):
    vals, t = row(D[2021], rf"Year ended December 31, {y} adjusted amounts \(non-GAAP measures\)")
    PREV[y] = (vals[6], vals[0], t)
assert {y: v[0] for y, v in PREV.items()} == {2019: 8.79, 2020: 8.85, 2021: 10.12}, PREV
for y in (2019, 2020, 2021):                         # the updated basis (the 8-K of 2022-04-26), shown and unused
    vals, _ = row(RC[2021], rf"Year ended December 31, {y} adjusted amounts \(non-GAAP measures\)")
    assert vals[-2 if y > 2019 else -1] == {2019: 8.90, 2020: 9.29, 2021: 10.73}[y], (y, vals)
quote(D[2021], "Year ended December 31, 2020 adjusted amounts (non-GAAP measures) | 6,844 | 21.3% | 6,478 | 1,316 | 20.3% | 5,153 | 8.85")

# the one-off tests (the AAPL FY2002 test and its mirror) on every special item each Q4 release lists, summed (the CB, NEM and OKE
# reading): the year's GAAP EPS against the company's EPS without them
TESTS = {}
hl = {"Q4 2022": ("Full Year 2022 | Full Year 2021", 10.18, 10.10), "Q4 2024": (None, 7.26, 7.30), "Q4 2025": (None, 6.00, 8.06)}
quote(RP["Q4 2022"], "GAAP earnings per share of $10.18, up 1 percent, while adjusted earnings per share was $10.10, down 6 percent.")
quote(RP["Q4 2024"], "Full-year GAAP EPS from continuing operations of $7.26; adjusted EPS from continuing operations of $7.30, up 21% YoY")
quote(RP["Q4 2025"], "Full-year GAAP sales of $24.9 billion, up 1.5%; operating margin of 18.6%, down 100 bps; EPS of $6.00, down 17%, "
                     "all YoY")
quote(RP["Q4 2025"], "Adjusted EPS of $8.06, up 10% YoY")
for y, (_, g, a) in zip((2022, 2024, 2025), hl.values()):
    items = round(a - g, 2)                          # + net charges, - net benefits, per share
    TESTS[y] = items
    assert (items < g) and (-items < a), (y, "a year meeting the AAPL FY2002 test or its mirror")
assert TESTS == {2022: -0.08, 2024: 0.04, 2025: 2.06}

SEGNAMES = {"Safety and Industrial", "Transportation and Electronics", "Health Care", "Consumer"}


def groups(p, total, cur_i, prior_i, anchor=None):
    """Each segment's net sales of the vintage's last year and their growth, from the first business segment table whose Total Company
    net sales are the year's."""
    ls = lines(p)
    k0 = 0 if anchor is None else next(k for k, ln in enumerate(ls) if re.search(anchor, ln))
    for k in range(k0, len(ls)):
        if cells(ls[k])[0] != "Safety and Industrial" or len(cells(ls[k])) < 4:
            continue
        out, used, j = [], [], k
        while not ls[j].startswith("Total Company"):
            cs = cells(ls[j])
            if cs[0] in SEGNAMES:
                out.append([cs[0], round(num(cs[1 + cur_i]) / 1000, 3), pct1(num(cs[1 + prior_i]), num(cs[1 + cur_i]))])
            used.append(ls[j])
            j += 1
        if num(cells(ls[j])[1]) == total:
            for u in used + [ls[j]]:
                CHECK.setdefault(p, []).append(u)
            return out
    raise AssertionError((p, "no segment table for the year"))


def why_parts(p, y):
    s = quote(p, re.search(r"3M is a diversified technology company with a global presence in the following businesses: [^.]*\.",
                           joined(p)).group(0))
    r = quote(p, re.search(r"The Company’s results are impacted by the effects of, and changes in, worldwide [^.]*\.", joined(p)).group(0))
    return s, r


def buy(p):
    m = re.search(r"In 20\d\d, the Company purchased \$[\d,.]+ (billion|million) of its own stock(, compared to \$[\d,.]+ (billion|million) of stock purchases in 20\d\d)?\.",
                  joined(p))
    return quote(p, m.group(0))


DIVQ = {2021: "In February 2022, 3M’s Board of Directors declared a first-quarter 2022 dividend of $1.49 per share, an increase of 1 "
              "percent.",
        2022: "In February 2023, 3M’s Board of Directors declared a first-quarter 2023 dividend of $1.50 per share, an increase of 1 "
              "percent.",
        2023: "In February 2024, 3M’s Board of Directors declared a first-quarter 2024 dividend of $1.51 per share, an increase of 1 "
              "percent.",
        2024: "In February 2025, 3M's Board of Directors declared a first-quarter 2025 dividend of $0.73 per share, an increase of 4 "
              "percent.",
        2025: "In February 2026, 3M's Board of Directors declared a first-quarter 2026 dividend of $0.78 per share, an increase of 7 "
              "percent."}
DIV_RATE = {2021: 1.49, 2022: 1.50, 2023: 1.51, 2024: 0.73, 2025: 0.78}


# the readings of the later themes, per vintage (text only; the watch list stays empty)
def low(p):
    return joined(p).lower()


def theme_texts(p, y):
    t = low(p)
    assert "cyclic" not in t, (y, "a 10-K calling the business cyclical")       # DURABLE (the MU and CAT rule)
    for w in ("streaming", "crypto", "blockchain", "digital currenc", "bitcoin", "electric vehicle", "glp-1", "glp1", "semaglutide",
              "obesity", "generative"):
        assert w not in t, (y, w)
    ecom = quote(p, re.search(r"3M products are sold through numerous distribution channels, including directly to users and (th)?rough "
                                 r"(numerous|a wide range of) e-commerce and traditional wholesalers", joined(p)).group(0))
    clim = quote(p, re.search(r"Climate change(, as well as| and severe weather events, including) related environmental and social "
                                 r"regulations,( as well as natural disasters,)? may negatively impact the Company or its customers and "
                                 r"suppliers", joined(p)).group(0))
    ev = quote(p, "Automotive electrification") if "Automotive electrification" in joined(p) else \
        quote(p, "investments in auto electrification")
    cloud = quote(p, "service or cloud provider disruptions or security breaches")
    chain = quote(p, re.search(r"changes in the business environment related to disruptive technologies, such as artificial intelligence"
                                  r"( and machine learning technologies)?, block-chain, expanded analytics,? and other enhanced learnings "
                                  r"from increasing volume of available data", joined(p)).group(0))
    own = None
    if y == 2024:
        own = quote(p, "The Company or its third-party vendors may develop or incorporate artificial intelligence technology in certain "
                       "business processes, services or products.")
    elif y == 2025:
        own = quote(p, "Artificial intelligence (AI) technologies support a range of the Company’s activities, including research and "
                       "development, operational processes, customer facing tools, and other business functions.")
    return ecom, clim, ev, cloud, chain, own


prev = old["history_vintages"][-1]
assert prev["published"] == "2021-02-04" and not prev["recast"]
DOC = {2021: "FY2021 10-K", "r": "8-K of 2022-04-26", 2022: "FY2022 10-K", 2023: "FY2023 10-K", 2024: "FY2024 10-K",
       2025: "FY2025 10-K"}
PUB = {**{k: v["published"] for k, v in old["sources"].items()}, **{k: v["published"] for k, v in SOURCES.items()}}
# per vintage: (statement, segment-table column of the last year and of the year before, an anchor for the table)
SEGCOL = {2021: (0, 3, None), "r": (0, 3, None), 2022: (0, 3, None), 2023: (0, 3, None), 2024: (0, 3, None),
          2025: (0, 1, r"^Net sales \| 2025 \| 2024 \| 2023$|Business Segment Products")}
VINT = []
co = {y: (PREV[y][0], SID[2021], f"the FY2021 10-K's ${PREV[y][0]:.2f} adjusted on the previous basis, excluding special items (GAAP "
                                 f"${ST[2021]['eps'][y]:.2f})") for y in PREV}
old_norm = prev["normalization"].split(": ", 1)[1].rsplit("; the other years as reported", 1)[0]
OLD_NORM = re.findall(r"FY(\d\d) (.*?)(?=; FY\d\d |$)", old_norm)
assert [x[0] for x in OLD_NORM] == ["17", "18", "19", "20"], OLD_NORM
EXCL = {}                                            # year -> the reason it is out of the history (the AAPL FY2002 rule: a loss)
for vk in (2021, "r", 2022, 2023, 2024, 2025):
    y = 2021 if vk == "r" else vk
    rec = vk == "r"
    sid = RCID[2021] if rec else SID[y]
    p = RC[2021] if rec else D[y]
    st = ST[y]
    base = VINT[-1] if VINT else prev
    eps, eps_pub, eps_src, rev, sh, sh_pub, excl = {}, {}, {}, {}, {}, {}, {}
    for yy in range(y - 9, y + 1):
        k = str(yy)
        if yy in co:                                 # 2019-2021: the company's figures on the previous basis
            eps[k], eps_src[k] = co[yy][0], co[yy][1]
        elif yy in st["eps"] and yy >= 2022:         # 2022 on: GAAP from the latest statement (from continuing operations in FY2024 on)
            e = st["eps"][yy]
            if e <= 0:
                excl[k] = (f"FY{yy % 100:02d} ${e:.2f} a loss" if e >= 0 else f"FY{yy % 100:02d} $({-e:.2f}), a loss") + \
                          (" from continuing operations" if y >= 2024 else "") + f" ({DOC[vk]}): no P/E, excluded (its days leave " \
                          "the window)"
                eps_src[k] = sid
            else:
                eps[k], eps_src[k] = e, sid
        else:                                        # earlier years: carried from the latest earlier vintage
            if k in base.get("eps_excluded", {}):
                excl[k] = base["eps_excluded"][k]
            else:
                eps[k] = base["eps_normalized"][k]
            eps_src[k] = base["eps_sources"][k]
        eps_pub[k] = PUB[eps_src[k]]
        if yy in st["ns"]:
            assert k not in base["revenue_usd_b"] or base["revenue_usd_b"][k] == round(st["ns"][yy] / 1000, 3) or yy in (2022, 2023) \
                and y >= 2024, (vk, yy, "a revenue restatement outside the Solventum recast")
            rev[k] = round(st["ns"][yy] / 1000, 3)
            sh[k], sh_pub[k] = st["sh"][yy], SOURCES[sid]["published"]
        else:
            rev[k] = base["revenue_usd_b"][k]
            sh[k], sh_pub[k] = base["diluted_shares_m"][k], base["shares_published"][k]
    ocf, _ = row(p, r"Net cash provided by \(used in\) operating activities", r"^Consolidated Statement of Cash Flows(1|\(a\))?$")
    cap, _ = row(p, r"Purchases of property, plant and equipment \(PP&E\)", r"^Consolidated Statement of Cash Flows(1|\(a\))?$")
    co_txt = [f"FY{yy} {t}" for yy, t in OLD_NORM if 2000 + int(yy) >= y - 9 and 2000 + int(yy) not in co] + \
             [f"FY{yy % 100:02d} {co[yy][2]}" for yy in sorted(co) if yy >= y - 9]
    gaap_years = [yy for yy in range(max(2022, y - 9), y + 1) if str(yy) in eps]
    norm_txt = ("diluted EPS before the extraordinary item and cumulative effects, the company's figure excluding special "
                "(non-recurring) items where a filing prints it: " + "; ".join(co_txt) + "; the other years as reported" +
                (f"; from FY2022 GAAP ({', '.join(f'FY{yy % 100:02d} ${eps[str(yy)]:.2f}' for yy in gaap_years)}), as the company's "
                 "adjusted figures from 2022 also remove the recurring net costs for significant litigation (and from 2023 the results "
                 "of the manufactured PFAS products), not only one-offs" if gaap_years else "") +
                ("; FY2022 and later from continuing operations (Solventum discontinued), earlier years with Health Care as first "
                 "published (a seam)" if y >= 2024 else ""))
    oi_y, ns_y = st["oi"][0], st["ns"][y]
    co_m = y == 2021                                 # FY2021: no special item on the previous basis, so the margin is the company's
    ecom, clim, ev, cloud, chain, own = theme_texts(p, y)
    why_s, rf = why_parts(p, y)
    sc = SEGCOL[vk]
    v = {"published": SOURCES[sid]["published"], "sources": [sid] + sorted({s for s in eps_src.values() if s != sid},
                                                                              key=lambda s: int(s[2:])),
         "company": "3M Company", "exchange": "NYSE",
         "business_line": prev["business_line"] if y <= 2023 else
         "Diversified technology and manufacturing: safety and industrial, transportation and electronics, consumer",
         "fiscal_year_ends": {k: f"{k}-12-31" for k in list(eps) + list(excl)},
         "eps_normalized": eps, "eps_excluded": excl, "eps_published": eps_pub, "eps_sources": eps_src, "normalization": norm_txt,
         "revenue_usd_b": rev, "diluted_shares_m": sh, "shares_published": sh_pub,
         "fy_label": f"FY{y % 100:02d}", "prev_fy_op_margin": round(oi_y / ns_y * 100, 2),
         "prev_fy_op_margin_note": (f"FY{y % 100:02d} operating income on net sales (no special item on the previous basis, the "
                                    f"{DOC[vk]})" if co_m else f"FY{y % 100:02d} operating income on net sales, as reported "
                                    f"({'from continuing operations, ' if y >= 2024 else ''}the {DOC[vk]})"),
         "prev_fy_pretax_margin": round(st["pt"][0] / ns_y * 100, 2),
         "prev_fy_pretax_margin_note": f"FY{y % 100:02d} income before income taxes on net sales, as reported",
         "tax_rate": round(st["tx"][0] / st["pt"][0], 4), "tax_note": f"FY{y % 100:02d} provision for income taxes on income before income taxes",
         "prev_fy_sales_growth": pct1(st["ns"][y - 1], ns_y),
         "prev_fy_lc_growth": sales_change(RP[f"Q4 {y}"], rf"Year ended December 31, {y}")[0],
         "dividend_annual": round(DIV_RATE[y] * 4, 2),
         "dividend_note": f"${DIV_RATE[y]:.2f} a quarter: '{quote(p, DIVQ[y])}' ({SID[y]})",
         "groups": groups(p, ns_y, sc[0], sc[1], sc[2]), "groups_basis": f"{y} net sales by business segment" + (" as updated" if rec else ""),
         "why": f"'{why_s}' The first risk factor: '{rf}' No 3M 10-K of FY2006-FY{y} calls the business cyclical",
         "ocf_b": round(ocf[0] / 1000, 3), "capex_b": round(-cap[0] / 1000, 3), "fcf_b": round((ocf[0] + cap[0]) / 1000, 3),
         "fcf_label": f"FY{y % 100:02d}", "cash_return_text": buy(p).replace("’", "'"),
         "pe_window_start": None, "recast": rec,
         "cloud_note": (f"the FY{y} 10-K uses the word cloud only for cloud providers among the risks to its own information systems "
                        f"('{cloud}'): none a substitute for 3M's products (the SCHW cloud_words reading)"),
         "theme_note": (f"the FY{y} 10-K names e-commerce only as one of its own distribution channels ('{ecom}'), not a business it "
                        f"displaces, and no streaming competition; its risk factor on climate change ('{clim}') names costs, supply and "
                        "demand effects, not the stranding of reserves ENERGY_TRANSITION is scoped to (3M holds none)"),
         "ev_note": (f"the FY{y} 10-K names automotive electrification only as a market trend or opportunity for its own businesses "
                     f"('Representative market trends or opportunities ... {ev}')" if ev.startswith("Automotive") else
                     f"the FY{y} 10-K names auto electrification only among its own investments ('{ev}')"),
         "crypto_note": (f"the FY{y} 10-K names block-chain only among the disruptive technologies of the business environment ('{chain}'), "
                         "not a payments, banking or exchange business of its own"),
         "ai_note": (f"the FY{y} 10-K names artificial intelligence among the disruptive technologies of the business environment "
                     f"('{chain}')" + (f" and as its own use ('{own}')" if own else "") + ", not a substitute for its products"),
         "glp1_note": f"no 3M 10-K of FY2021-FY{y} names GLP-1 drugs, obesity or weight-loss treatments"}
    if rec:
        v["recast_note"] = ("business segments updated (dual credit eliminated, respirator mask/asbestos litigation costs in Safety and "
                            "Industrial) and the non-GAAP measures on the updated basis (unused: the recurring litigation costs); net "
                            "sales, income before taxes and GAAP EPS unchanged")
    VINT.append(v)
assert VINT[0]["eps_normalized"] == {"2012": 6.32, "2013": 6.72, "2014": 7.49, "2015": 7.58, "2016": 8.16, "2017": 9.17, "2018": 9.91,
                                     "2019": 8.79, "2020": 8.85, "2021": 10.12}, VINT[0]["eps_normalized"]
assert VINT[3]["eps_excluded"].keys() == {"2023"} and VINT[3]["eps_normalized"]["2022"] == 10.18
assert VINT[-1]["eps_normalized"] == {"2016": 8.16, "2017": 9.17, "2018": 9.91, "2019": 8.79, "2020": 8.85, "2021": 10.12, "2022": 7.07,
                                      "2024": 7.26, "2025": 6.00}, VINT[-1]["eps_normalized"]
assert [len(v["groups"]) for v in VINT] == [4, 4, 4, 4, 3, 3]

# ── the prints: as reported (GAAP) from Q1 2022, each against the year-ago quarter as its release shows it (the company's adjusted
# figures from Q1 2022 also remove recurring items, above); from Q2 2024 from continuing operations (Solventum discontinued, the year-ago
# quarter recast by the release); Q1 2024 with Health Care, as published ──
QS = list(REL)
SIQ = r"(?i)^CONSOLIDATED STATEMENT OF (INCOME|OPERATIONS)"
EPSQ = r"Earnings (\(loss\) )?per share (attributable to 3M common shareholders |from continuing operations )?(–|—) diluted"
SHQ = r"Weighted average 3M common shares outstanding (–|—) diluted"


MON = {1: "March 31", 2: "June 30", 3: "September 30", 4: "December 31"}
PRINTS = []
for q in QS:
    p, sid = RP[q], RID[q]
    qn, fy = int(q[1]), int(q[3:])
    nxt = f"Q{qn % 4 + 1} {fy + (1 if qn == 4 else 0)} print"
    st_ns, t_ns = row(p, r"Net sales", SIQ)
    st_oi, t_oi = row(p, r"Operating income( \(loss\))?", SIQ)
    st_ep, t_ep = row(p, EPSQ, SIQ)
    st_sh, t_sh = row(p, SHQ, SIQ)
    rows_ = [t_ns, t_oi, t_ep, t_sh]
    rev, rev0, oi, oi0, eps, eps0 = st_ns[0], st_ns[1], st_oi[0], st_oi[1], st_ep[0], st_ep[1]
    lc, price, how, srows = sales_change(p, rf"Three months ended {MON[qn]}, {fy}")
    rows_ += srows
    assert (price is not None) == (q == "Q4 2021"), (q, "the price contribution is printed in Q4 2021 only")
    cont = fy > 2024 or (fy == 2024 and qn > 1)
    if q == "Q4 2021":
        notes = [f"no special item in the quarter on the company's previous basis: operating income ${oi:,.0f}M and diluted EPS ${eps:.2f} "
                 f"as reported", f"the year-ago quarter ${oi0:,.0f}M and ${eps0:.2f} as the release shows it (the 2021 pension accounting "
                 "change applied)"]
    else:
        notes = [f"as reported{' from continuing operations' if cont else ''} (GAAP): operating income ${oi:,.0f}M and diluted EPS "
                 + (f"${eps:.2f}" if eps >= 0 else f"$({-eps:.2f})") + " (the company's adjusted figures also remove recurring items: "
                 "no field)", f"the year-ago quarter ${oi0:,.0f}M and " + (f"${eps0:.2f}" if eps0 >= 0 else f"$({-eps0:.2f})") +
                 f" as the release shows it{', recast from continuing operations' if q in ('Q2 2024', 'Q3 2024', 'Q4 2024', 'Q1 2025') else ''}"]
        if q == "Q1 2024":
            notes.append(quote(p, "Q1 2024 results are reported inclusive of the Health Care business segment, on the same basis on which "
                                  "3M provided its first-quarter guidance."))
    m, m0 = round(oi / rev * 100, 2), round(oi0 / rev0 * 100, 2)
    pr_ = {"quarter": q, "fy": fy, "q": qn, "source": sid, "published": SOURCES[sid]["published"],
           "release_time": SOURCES[sid]["filed"], "release": SOURCES[sid]["published"],
           "raw": {"rev_m": rev, "rev_prior_m": rev0, "oi_m": oi, "oi_prior_m": oi0, "eps_q": eps, "eps_q_prior": eps0,
                   "oi_gaap_m": oi, "eps_gaap": eps, "dil_sh_m": st_sh[0], "lc_pct": lc, "price_pct": price},
           "sales_b": round(rev / 1000, 3), "sales_pct": pct1(rev0, rev), "lc_pct": lc, "price_pct": price,
           "op_margin": m, "op_margin_bp": round((m - m0) * 100, 1), "eps_q": eps, "eps_q_prior": eps0,
           "eps_pct": eps_growth(eps, eps0), "diluted_shares_m": st_sh[0], "rows": rows_, "next_print": nxt,
           "basis": "company" if q == "Q4 2021" else "as reported"}
    notes.append(f"local-currency sales including acquisitions: {how}" + ("" if price is not None else
                 "; no selling price contribution printed (n/r)"))
    pr_["note"] = "; ".join(notes)
    PRINTS.append(pr_)
P = {p_["quarter"]: p_ for p_ in PRINTS}
WANT = {"Q4 2021": (2.31, 2.41), "Q1 2022": (2.26, 2.77), "Q2 2022": (0.14, 2.59), "Q3 2022": (6.77, 2.45), "Q4 2022": (0.98, 2.31),
        "Q1 2023": (1.76, 2.26), "Q2 2023": (-12.35, 0.14), "Q3 2023": (-3.74, 6.77), "Q4 2023": (1.70, 0.98), "Q1 2024": (1.67, 1.76),
        "Q2 2024": (2.17, -12.94), "Q3 2024": (2.48, -4.56), "Q4 2024": (1.33, 1.14), "Q1 2025": (2.04, 1.27), "Q2 2025": (1.34, 2.17),
        "Q3 2025": (1.55, 2.48), "Q4 2025": (1.07, 1.33), "Q1 2026": (1.23, 2.04), "Q2 2026": (1.78, 1.34), "Q3 2026": (2.63, 1.55)}
assert {q: (P[q]["eps_q"], P[q]["eps_q_prior"]) for q in QS} == WANT, {q: (P[q]["eps_q"], P[q]["eps_q_prior"]) for q in QS}
assert (P["Q2 2024"]["eps_pct"], P["Q3 2024"]["eps_pct"]) == (116.8, 154.4)
quote(RP["Q2 2024"], "GAAP EPS from continuing operations of $2.17, up 117% YoY")
quote(RP["Q3 2024"], "GAAP EPS from continuing operations of $2.48, up 154% YoY")
quote(RP["Q4 2021"], "3M (NYSE: MMM) today reported fourth-quarter and full-year 2021 results.")
quote(RP["Q3 2026"], "3M (NYSE: MMM) today reported third-quarter results.")
assert P["Q4 2021"]["price_pct"] == 2.6 and P["Q4 2021"]["lc_pct"] == 1.3

# a Q4 print's full-year actuals (the release's twelve-month columns): they extend the history until the 10-K (the rollover rule); the
# Q4 2021 release also restates FY2020 with the 2021 pension accounting change ('prior_eps', from the release's date: the 2018-2021
# encoding), and a loss year enters as an excluded year (FY2023)
for q in ("Q4 2021", "Q4 2022", "Q4 2023", "Q4 2024", "Q4 2025"):
    p, fy = RP[q], int(q[3:])
    ns_, _ = row(p, r"Net sales", SIQ)
    oi_, _ = row(p, r"Operating income( \(loss\))?", SIQ)
    ep_, _ = row(p, EPSQ, SIQ)
    pt_, _ = row(p, r"Income (\(loss\) )?(from continuing operations )?before income taxes", SIQ)
    tx_, _ = row(p, r"Provision (\(benefit\) )?for income taxes", SIQ)
    sh_, _ = row(p, SHQ, SIQ)
    lcy, _, howy, srows = sales_change(p, rf"Year ended December 31, {fy}")
    cont = fy >= 2024
    e = ep_[2]
    fa = {"fy": fy, "fy_label": f"FY{fy % 100:02d}", "eps_normalized": e, "revenue_usd_b": round(ns_[2] / 1000, 3),
          "diluted_shares_m": sh_[2], "op_margin": round(oi_[2] / ns_[2] * 100, 2), "pretax_margin": round(pt_[2] / ns_[2] * 100, 2),
          "pretax_margin_note": f"FY{fy % 100:02d} income before income taxes on net sales, as reported ({P[q]['source']})",
          "tax_rate": round(tx_[2] / pt_[2], 4), "tax_note": f"FY{fy % 100:02d} provision for income taxes on income before income taxes",
          "sales_growth": pct1(ns_[3], ns_[2]), "lc_growth": lcy, "rows": srows,
          "normalization_note": (f"FY21 ${e:.2f} as reported, no special item on the company's previous basis" if fy == 2021 else
                                 f"FY{fy % 100:02d} ${e:.2f} GAAP{' from continuing operations' if cont else ''}, the {q} release"),
          "op_margin_note": (f"FY{fy % 100:02d} operating income on net sales" + (", no special item on the previous basis" if fy == 2021
                             else ", as reported") + f" ({P[q]['source']})")}
    if e <= 0:
        fa["eps_excluded"] = f"FY{fy % 100:02d} $({-e:.2f}), a loss (the {q} release): no P/E, excluded (its days leave the window)"
    if q == "Q4 2021":
        b_, tb = row(p, r"Full Year 2020 adjusted amounts \(non-GAAP measure\) \(a\)")
        fa["prior_eps"] = {"fy": 2020, "eps": b_[6], "was": 8.74,
                           "note": "the release restates FY2020's adjusted figure with the 2021 change in pension and postretirement "
                                   "accounting (the FY2020 10-K's $8.74)"}
        fa["rows"].append(tb)
    P[q]["fy_actual"] = fa
assert [P[q]["fy_actual"]["eps_normalized"] for q in ("Q4 2021", "Q4 2022", "Q4 2023", "Q4 2024", "Q4 2025")] == \
    [10.12, 10.18, -12.63, 7.26, 6.00]
assert P["Q4 2021"]["fy_actual"]["prior_eps"]["eps"] == 8.85

# ── guides (current fiscal year). EPS: the GAAP ranges of 2022 (from Q3 2022 every EPS guide is the company's adjusted figure only,
# with no GAAP range: 'adj_note', no field, so the last GAAP range stands, the UNH 2016 reading). Sales: the fiscal-year organic
# sales growth range; from FY2023 the 'adjusted organic sales growth' excludes the manufactured PFAS products being exited, read as
# the 2007 local-currency range adjusted for the divestiture of the pharmaceuticals business (a point 'approximately' or '~' is a range
# of one value; '>' a bound, no field). The adjusted operating margin guide of FY2026 is display only (adjusted basis). ──
G = []


def guide(fy, doc, sid, p, quotes, **kw):
    g = {"fy": fy, "published": PUB[sid], "source": sid, "doc": doc, "quote": " ".join(quote(p, s) for s in quotes)}
    g.update(kw)
    G.append(g)


ORG = "organic sales growth (GAAP basis)"
AORG = "adjusted organic sales growth, excluding the manufactured PFAS products being exited (the 2007 divestiture-adjusted reading)"
R = RP
guide(2022, "8-K of 2022-02-14", OID["2022-02-14"], OP["2022-02-14"],
      ["3M is expecting total sales growth of 1% to 4%, which includes organic sales growth of 2% to 5%, earnings per share (EPS) of "
       "$10.15 to $10.65, and robust cash flow."],
      eps_guide=[10.15, 10.65], eps_guide_note="GAAP (no adjustment stated)", rev_guide_lc=[2, 5],
      rev_note=ORG + " (total sales growth 1 to 4 percent)")
guide(2022, "Q1 2022 release", RID["Q1 2022"], R["Q1 2022"],
      ["3M now expects its full-year 2022 GAAP earnings per share to be in the range of $9.89 to $10.39 versus a prior expectation of "
       "$10.15 to $10.65.", "The company’s full-year organic sales growth and free cash flow conversion ranges remain unchanged."],
      eps_guide=[9.89, 10.39], eps_guide_note="GAAP, with the first-quarter Zwijndrecht charge", rev_guide_lc=[2, 5],
      rev_note=ORG + ", unchanged",
      adj_note=quote(R["Q1 2022"], "Full-year 2022 adjusted earnings is expected to be in the range of $10.75 to $11.25 per share, "
                     "excluding estimated impacts from special items.") + " (the updated adjusted basis: no field)")
guide(2022, "Q2 2022 release", RID["Q2 2022"], R["Q2 2022"],
      ["•Organic sales growth: 1.5 to 3.5 percent vs. 2 to 5 percent prior", "•GAAP earnings per share: $7.32 to $7.82 vs. $9.89 to "
       "10.39 prior"],
      eps_guide=[7.32, 7.82], eps_guide_note="GAAP, with the Aearo Technologies charge", rev_guide_lc=[1.5, 3.5], rev_note=ORG,
      adj_note=quote(R["Q2 2022"], "•Adjusted earnings per share: $10.30 to $10.80 vs. $10.75 to $11.25 prior") + " (no field)")
guide(2022, "Q3 2022 release", RID["Q3 2022"], R["Q3 2022"],
      ["•Organic sales growth: 1.5 to 2.0 percent vs. 1.5 to 3.5 percent prior"], rev_guide_lc=[1.5, 2.0], rev_note=ORG,
      adj_note=quote(R["Q3 2022"], "•Adjusted earnings per share^: $10.10 to $10.35 vs. $10.30 to $10.80 prior") + " ('" +
      quote(R["Q3 2022"], NOGAAP) + "': no GAAP range, so the Q2 2022 GAAP range stands)")
guide(2023, "Q4 2022 release", RID["Q4 2022"], R["Q4 2022"],
      ["◦-3 percent to flat adjusted organic sales growth^, includes -2 percentage point impact from disposable respirator decline and "
       "exit of Russia"], rev_guide_lc=[-3, 0], rev_note=AORG + " ('flat' is 0)",
      adj_note=quote(R["Q4 2022"], "•Adjusted earnings per share^ of $8.50 to $9.00, versus 2022 of $9.88 on a comparable basis") +
      " (no GAAP range: no field)")
guide(2023, "Q1 2023 release", RID["Q1 2023"], R["Q1 2023"],
      ["•-6 to -2 percent adjusted total sales growth^, reflecting adjusted organic sales growth^ of -3 percent to flat"],
      rev_guide_lc=[-3, 0], rev_note=AORG + ", affirmed",
      adj_note=quote(R["Q1 2023"], "•Adjusted earnings per share^ of $8.50 to $9.00") + " (no field)")
guide(2023, "Q2 2023 release", RID["Q2 2023"], R["Q2 2023"],
      ["Adjusted total sales growth2 in the range of -5 to -1 percent, reflecting adjusted organic sales growth of -3 percent to flat, "
       "which remains unchanged."], rev_guide_lc=[-3, 0], rev_note=AORG + ", unchanged",
      adj_note=quote(R["Q2 2023"], "3M raises its full-year adjusted EPS2 expectations for 2023 to $8.60 to $9.10 vs. $8.50 to $9.00 "
                     "prior.") + " (no field)")
guide(2023, "Q3 2023 release", RID["Q3 2023"], R["Q3 2023"],
      ["reflecting a decline in adjusted organic sales2 of approximately -3 percent versus the lower end of -3 percent to flat prior."],
      rev_guide_lc=[-3, -3], rev_note=AORG + " ('approximately -3 percent', a point)",
      adj_note=quote(R["Q3 2023"], "3M anticipates adjusted EPS2 to be in the range of $8.95 to $9.15 versus $8.60 to $9.10 prior.") +
      " (no field)")
guide(2024, "Q4 2023 release", RID["Q4 2023"], R["Q4 2023"],
      ["•Adjusted total sales growth3 in the range of 0.25 to 2.25 percent, reflecting adjusted organic sales3 growth of flat to up 2 "
       "percent.", "This 2024 outlook continues to reflect the Health Care business as part of the company for the full year"],
      rev_guide_lc=[0, 2], rev_note=AORG + ", with Health Care for the full year ('flat' is 0)",
      adj_note=quote(R["Q4 2023"], "•Adjusted EPS3 in the range of $9.35 to $9.75.") + " (no field)")
guide(2024, "Q1 2024 release", RID["Q1 2024"], R["Q1 2024"],
      ["Adjusted organic sales growth | (3.2)% | (4.4)% | flat to +2%",
       "The 2024 earnings outlook below reflects Solventum’s net income as discontinued operations for the full year, including the "
       "first quarter of 2024."],
      rev_guide_lc=[0, 2], rev_note=AORG + ", continuing operations ('flat' is 0)",
      adj_note=quote(R["Q1 2024"], "Adjusted earnings per share | 9.24 | ~$5.97 to $6.12 | $6.80 to $7.30") + " (no field; the "
      "illustrative 2023 figures are no print)")
guide(2024, "Q2 2024 release", RID["Q2 2024"], R["Q2 2024"],
      ["Adjusted organic sales growth | flat to +2% | flat to +2%"], rev_guide_lc=[0, 2], rev_note=AORG + ", continuing operations",
      adj_note=quote(R["Q2 2024"], "Adjusted EPS | $6.80 to $7.30 | $7.00 to $7.30") + " (no field)")
guide(2024, "Q3 2024 release", RID["Q3 2024"], R["Q3 2024"],
      ["Adjusted organic sales growth | flat to +2% | ~1%"], rev_guide_lc=[1, 1], rev_note=AORG + " ('~1%', a point)",
      adj_note=quote(R["Q3 2024"], "Adjusted EPS | $7.00 to $7.30 | $7.20 to $7.30") + " (no field)")
guide(2025, "Q4 2024 release", RID["Q4 2024"], R["Q4 2024"],
      ["•Adjusted total sales growth3 in the range of 0.5 to 1.5 percent, reflecting adjusted organic sales3 growth of 2 to 3 percent."],
      rev_guide_lc=[2, 3], rev_note=AORG,
      adj_note=quote(R["Q4 2024"], "•Adjusted EPS3 in the range of $7.60 to $7.90.") + " (no field)")
guide(2025, "Q1 2025 release", RID["Q1 2025"], R["Q1 2025"],
      ["•Adjusted EPS1 in the range of $7.60 to $7.90, and additional tariff sensitivity of $(0.20) to $(0.40) per share."],
      adj_note="adjusted EPS $7.60-7.90 with a tariff sensitivity of $(0.20)-(0.40) (no field; no sales guide restated)")
guide(2025, "Q2 2025 release", RID["Q2 2025"], R["Q2 2025"],
      ["•Adjusted total sales growth1 in the range of ~2.5 percent, reflecting adjusted organic sales growth1 of ~2.0 percent."],
      rev_guide_lc=[2.0, 2.0], rev_note=AORG + " ('~2.0 percent', a point)",
      adj_note=quote(R["Q2 2025"], "•Adjusted EPS1 in the range of $7.75 to $8.00.") + " (no field)")
guide(2025, "Q3 2025 release", RID["Q3 2025"], R["Q3 2025"],
      ["•Adjusted total sales growth1 of >2.5 percent, reflecting adjusted organic sales growth1 of >2 percent."],
      rev_bound="adjusted organic sales growth '>2 percent', a one-sided bound: no field (the Q2 2025 point stands)",
      adj_note=quote(R["Q3 2025"], "•Adjusted EPS1 in the range of $7.95 to $8.05.") + " (no field)")
guide(2026, "Q4 2025 release", RID["Q4 2025"], R["Q4 2025"],
      ["•Adjusted total sales growth1 of ~4 percent, reflecting adjusted organic sales growth1 of ~3 percent."],
      rev_guide_lc=[3, 3], rev_note=AORG + " ('~3 percent', a point)",
      adj_note=quote(R["Q4 2025"], "•Adjusted EPS1 in the range of $8.50 to $8.70.") + " and '" +
      quote(R["Q4 2025"], "•Adjusted operating income margin expansion1 of 70 bps to 80 bps.") + "' (the adjusted basis: no field, no "
      "margin step)")
guide(2026, "Q1 2026 release", RID["Q1 2026"], R["Q1 2026"],
      ["•Adjusted total sales growth1 of ~4 percent, reflecting adjusted organic sales growth1 of ~3 percent."],
      rev_guide_lc=[3, 3], rev_note=AORG + " ('~3 percent', a point)",
      adj_note=quote(R["Q1 2026"], "•Adjusted EPS1 in the range of $8.50 to $8.70.") + " (no field)")
guide(2026, "Q2 2026 release", RID["Q2 2026"], R["Q2 2026"],
      ["•Adjusted total sales growth2 of >4.5 percent, reflecting adjusted organic sales growth2 of >3.5 percent."],
      rev_bound="adjusted organic sales growth '>3.5 percent', a one-sided bound: no field (the ~3 percent point stands)",
      adj_note=quote(R["Q2 2026"], "•Adjusted EPS2 in the range of $8.80 to $8.95.") + " (no field)")
guide(2026, "Q3 2026 release", RID["Q3 2026"], R["Q3 2026"],
      ["•Adjusted total sales growth2 of >4.5 percent, reflecting adjusted organic sales growth2 of >3.5 percent."],
      rev_bound="adjusted organic sales growth '>3.5 percent', a one-sided bound: no field (the ~3 percent point stands)",
      adj_note=quote(R["Q3 2026"], "•Adjusted EPS2 of $9.10 to $9.15.") + " (the new basis also removes amortization: no field)")
G.sort(key=lambda g: g["published"])
for g in G:
    same = [x for x in G if x["fy"] == g["fy"]]
    assert all(a["published"] <= b["published"] for a, b in zip(same, same[1:])), g["fy"]
    assert g["published"] <= CUT

# ── the dividend declared outside a 10-K (the OKE rule: each rate from the filing that first states it): the post-spin reset ──
DIVS = [{"published": PUB[QID], "source": QID, "quarterly": 0.70,
         "quote": quote(QP, "In May 2024, 3M's Board of Directors declared a second-quarter 2024 dividend of $0.70 per share resetting 3M's "
                            "dividend post-Solventum spin."),
         "note": "$0.70 a quarter, the dividend reset after the Solventum spin-off (the Q2 2024 10-Q, the first filing read that states it)"}]

# ── the Solventum distribution (the 'distributions' rule: prices as traded, Yahoo's 1196:1000 factor of 2024-04-01 undone for the days
# before it; per-share facts not restated; the history keeps Health Care until a GAAP filing restates the years) ──
DIST = [{"effective": "2024-04-01", "yahoo_factor": 1.196, "yahoo_ratio": [1196, 1000], "published": PUB[DISTID], "source": DISTID,
         "kind": "spin-off",
         "note": ("the spin-off of Solventum Corporation (NYSE: SOLV), the former Health Care business: '" +
                  quote(DISTP, "Holders of 3M common stock will be entitled to receive one share of Solventum common stock for every four "
                               "shares of 3M common stock held at the close of business on March 18, 2024, the record date for the "
                               "distribution.") + "' '" +
                  quote(DISTP, "3M will retain 19.9% of the outstanding shares of Solventum common stock, which will be monetized within "
                               "five years following the spin-off.") +
                  f"' (8-K of 2024-03-08, {DISTID}); Yahoo books it as a 1196:1000 split on the distribution date the 8-K states, the "
                  "first day the stock trades without Solventum; it is not a split, so from that date its factor is undone for the days before it and prices stay "
                  "as traded (the SO, CMCSA, SPGI, OKE and HON 'distributions' rule; the window's earlier days with Health Care, the SO "
                  "Mirant reading); per-share facts are not restated, and the history keeps Health Care until a GAAP filing restates "
                  "the years from continuing operations (the FY2024 10-K)")}]
quote(DISTP, "Record date set for March 18, 2024 and distribution date set for April 1, 2024")

# ── assemble, asserting every earlier fact is unchanged ──
for k in ("sources", "splits", "listings", "company_names", "history_vintages", "prints", "guides", "dividends", "events", "rule_t"):
    assert f[k] == old[k]
assert "distributions" not in old
f["sources"].update(SOURCES)
f["history_vintages"] += VINT
f["prints"] += PRINTS
f["guides"] += G
f["dividends"] += DIVS
f["distributions"] = DIST
f["_doc"] = old["_doc"].replace("gen_mmm_1417.py (2014-2017) and gen_mmm_1821.py (2018-2021)",
                                "gen_mmm_1417.py (2014-2017), gen_mmm_1821.py (2018-2021) and gen_mmm_2226.py (2022-2026)").replace(
    "for the 2008-2021 retrospective", "for the 2008-2026 retrospective")
assert f["_doc"] != old["_doc"]
for s in SOURCES.values():
    assert START <= s["published"] <= CUT
out = A.out or os.path.join(REPO, "retro", "facts", "MMM.json")
with open(out, "w", encoding="utf-8") as fh:
    json.dump(f, fh, ensure_ascii=False, indent=1)
    fh.write("\n")
ck = A.checklist or os.path.join(SP, "checklist_mmm_2226.json")
with open(ck, "w", encoding="utf-8") as fh:
    json.dump(CHECK, fh, ensure_ascii=False, indent=1)
print(f"{out}: +{len(SOURCES)} sources, +{len(VINT)} vintages, +{len(PRINTS)} prints, +{len(G)} guides, +{len(DIVS)} dividend, "
      f"+{len(DIST)} distribution; checklist {sum(map(len, CHECK.values()))} strings -> {ck}")
for v in VINT:
    print(f"  vintage {v['fy_label']} {v['published']} recast={v['recast']} om {v['prev_fy_op_margin']} eps {v['eps_normalized']} "
          f"excl {list(v['eps_excluded'])}")
for p_ in PRINTS:
    print(f"  {p_['quarter']} {p_['published']} sales {p_['sales_pct']:+.1f} lc {p_['lc_pct']:+.1f} om {p_['op_margin']:.2f} "
          f"({p_['op_margin_bp']:+.0f}bp) eps {p_['eps_q']} vs {p_['eps_q_prior']} ({p_['eps_pct']})")
