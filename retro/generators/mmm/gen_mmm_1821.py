#!/usr/bin/env python3
"""Extend retro/facts/MMM.json with 2018-2021 (filings accepted 2018-01-01 to 2021-12-31), asserting that every earlier fact is
unchanged. Same discipline as gen_mmm.py, gen_mmm_1013.py and gen_mmm_1417.py: each raw figure is read from its own labelled row of a named table (the
row text is kept in the fact and written to the verbatim checklist), every rate, margin and change is computed, and every quote is
asserted present in its own filing word for word. Only filings accepted on or before 2021-12-31 are read. The downloads (keep them
outside the repo, e.g. the session scratchpad):

    python3 retro/tools/edgar.py index 66740 <dir>
    python3 retro/tools/edgar.py fetch 66740 <dir> --from 2018-01-01 --to 2021-12-31 --forms 8-K 8-K/A 10-K 10-K/A

    python3 -I retro/generators/mmm/gen_mmm_1821.py --filings <dir> [--facts-in <2008-2017 sheet>] [--out retro/facts/MMM.json]
    python3 -I retro/tools/verbatim.py <dir>/checklist_mmm_1821.json

--facts-in is the 2008-2017 sheet gen_mmm.py, gen_mmm_1013.py and gen_mmm_1417.py write (default: retro/facts/MMM.json, which must
then hold 2008-2017 only). What the batch reads and decides is in retro/README.md, "MMM 2018-2021".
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
CIK = 66740
ROWS = {r[3]: r for r in json.load(open(os.path.join(SP, "allrows.json")))}
chart = retro_tool.chart("MMM")
off = chart["meta"]["gmtoffset"]
TDAYS = sorted({dt.datetime.fromtimestamp(t + off, dt.timezone.utc).date().isoformat()
                for t, c in zip(chart["timestamp"], chart["indicators"]["quote"][0]["close"]) if c is not None})
old = json.load(open(A.facts_in or os.path.join(REPO, "retro", "facts", "MMM.json"), encoding="utf-8"))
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
    t = t.replace(",", "").replace("$", "").replace("%", "").rstrip("*").strip()
    if t in ("—", "--", "–", "-", ""):
        return 0.0
    neg = t.startswith("(") and t.endswith(")")
    return -float(t.strip("()")) if neg else float(t)


def cells(line):
    """A converted row's cells, with the converter's split negative cells ('(6.0 | )%') joined back."""
    line = re.sub(r"\(([\d.,]+) \| \)%?", r"(\1)", line.replace("\u200b", ""))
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

# ── sources: the 10-Ks (FY2017-FY2020), the 8-K updating the FY2017 10-K (ASU No. 2017-07 and the 2018 segment changes), the sixteen
# releases (Q4 2017-Q3 2021), the investor day 8-K of 2018-11-15 (the FY2019 outlook), two monthly sales 8-Ks that estimate a quarter's
# sales in dollars (2020-09-15, 2020-12-14) and the dividend declared with the Q4 2017 release ──
TK = {2017: "0001558370-18-000535", 2018: "0001558370-19-000470", 2019: "0001558370-20-000581", 2020: "0001558370-21-000737"}
RCK = {2017: "0001558370-18-004256"}
REL = {"Q4 2017": "0001104659-18-003876", "Q1 2018": "0001104659-18-025950", "Q2 2018": "0001104659-18-046631",
       "Q3 2018": "0001104659-18-063417", "Q4 2018": "0001104659-19-003838", "Q1 2019": "0001104659-19-023560",
       "Q2 2019": "0001104659-19-041709", "Q3 2019": "0001104659-19-055973", "Q4 2019": "0001104659-20-007328",
       "Q1 2020": "0001104659-20-051945", "Q2 2020": "0001104659-20-087014", "Q3 2020": "0001104659-20-118371",
       "Q4 2020": "0001104659-21-007403", "Q1 2021": "0001104659-21-055169", "Q2 2021": "0001104659-21-096084",
       "Q3 2021": "0000066740-21-000009"}
OUT8K = {"2018-11-15": "0001104659-18-068651"}
QS8K = {"2020-09-15": "0001104659-20-105049", "2020-12-14": "0001104659-20-135059"}
D, SID, RC, RCID, RP, RID, OP, OID, QP, QID = {}, {}, {}, {}, {}, {}, {}, {}, {}, {}
EVENTS = sorted([(ROWS[a][1], "k", y, a) for y, a in TK.items()] + [(ROWS[a][1], "r", y, a) for y, a in RCK.items()] +
                [(ROWS[a][1], "p", q, a) for q, a in REL.items()] + [(ROWS[a][1], "o", d, a) for d, a in OUT8K.items()] +
                [(ROWS[a][1], "q", d, a) for d, a in QS8K.items()])
for _, kind, key, acc in EVENTS:
    if kind == "k":
        D[key] = path(acc, "10-K__*.rows.txt")
        SID[key] = src(acc, f"3M Company FY{key} 10-K", f"history vintage FY{key}: Item 6, the statements of income and cash flows, "
                       "Item 7's reconciliation of the company's adjusted (non-GAAP) figures, the business segments table, the dividend "
                       "and repurchase paragraphs, Item 1 and Item 1A")
    elif kind == "r":
        RC[key] = path(acc, "EX-99*.rows.txt")
        RCID[key] = src(acc, f"3M 8-K updating the FY{key} 10-K (Item 8.01, exhibit 99: the annual report recast)",
                        "history vintage FY2017 recast: ASU No. 2017-07 (non-service pension and postretirement costs moved outside "
                        "operating income) and the 2018 business segment changes (operating income and segment figures change; net "
                        "sales, income before taxes and EPS unchanged)")
    elif kind == "p":
        RP[key] = path(acc, "EX-99.1*.rows.txt" if key in ("Q4 2017", "Q4 2018", "Q1 2019", "Q4 2019") else "EX-99*.rows.txt")
        RID[key] = src(acc, f"3M {key} earnings release (8-K Item 2.02, exhibit 99" + (".1" if key in ("Q4 2017", "Q4 2018",
                                                                                                     "Q1 2019", "Q4 2019") else "") + ")",
                       f"the {key} print: the statement of income, the reconciliation of the company's adjusted figures where the "
                       "release gives one, the sales change analysis, the outlook")
    elif kind == "o":
        OP[key] = path(acc, "EX-99*.rows.txt")
        OID[key] = src(acc, f"3M 8-K of {key} (Item 7.01, exhibit 99: the investor day release)",
                       "the FY2019 EPS and organic local-currency sales guide (the 2019-2023 objectives: display only)")
    else:
        QP[key] = path(acc, "EX-99*.rows.txt")
        QID[key] = src(acc, f"3M 8-K of {key} (Item 7.01, exhibit 99: monthly sales information)",
                       "the quarter's estimated sales in dollars (text only; the month's sales are no print)")
DIV18 = path(REL["Q4 2017"], "EX-99.2*.rows.txt")
for q, a in REL.items():                            # every release before the open, none on a Friday (asserted)
    when = SOURCES[RID[q]]["filed"]
    assert "before the open" in when, (q, when)
    assert dt.date.fromisoformat(SOURCES[RID[q]]["published"]).weekday() != 4, q

# the 8-Ks that add nothing (read by their items and exhibits; none states a guided number for the year in numbers): the 8-K/A of
# 2018-01-25 (re-furnishes the Q4 2017 release's free cash flow forecast page), the State of Minnesota settlement (2018-02-20), the
# segment reclassification supplements (Item 2.02 of 2018-03-15, 2019-03-08, 2019-05-30 and 2021-03-22: prior periods recast; the last
# also the 2021 pension accounting change on an 'updated basis (non-GAAP measure)'), the business group realignment (2019-03-18), the
# Acelity agreement and completion (2019-05-02, 2019-10-11), the Venezuela deconsolidation (2019-06-11), the transformation and
# restructuring releases (2020-01-28 exhibit 99.2, 2020-12-03), the COVID-19 risk factor update (2020-03-25), the monthly sales 8-Ks
# of 2020-05-14, 2020-06-15, 2020-08-13 and 2020-11-13 (no quarter estimate), the Belgian regulatory matter (2021-11-01), the Neogen
# agreements (2021-12-14, 2021-12-16), officers, directors, plans, by-laws and votes, the insider trading plans, the credit agreements and
# the debt offerings' exhibits
for acc, pat, s in (
        ("0001104659-18-004014", "8-K_A__*.rows.txt", "One page of that press release is being furnished hereunder to correct certain "
                                                      "information under the column titled “Full-Year 2018 Forecast (Billions)”"),
        ("0001104659-20-051945", "EX-99*.rows.txt", "The company will begin reporting monthly sales information starting in May to "
                                                    "provide transparency on 3M’s ongoing business performance."),
        ("0001558370-21-003283", "EX-99*.rows.txt", "Until 3M’s interim financial statements as of and for the quarter ending March 31, "
                                                    "2021 are issued, amounts on the updated basis are not in accordance with U.S. GAAP "
                                                    "and, as a result, are considered non-GAAP measures.")):
    quote(path(acc, pat), s)

# ── the history vintages ──
SI = r"(?i)^CONSOLIDATED STATEMENT OF INCOME\s*$"
EPS6 = r"Net income attributable to 3M (—|–) diluted"


def item6(p, last):
    ns_, _ = row(p, r"Net sales", r"Selected Financial Data\.")
    ep, _ = row(p, EPS6, r"Selected Financial Data\.")
    return {last - i: ns_[i] for i in range(5)}, {last - i: ep[i] for i in range(5)}


def stmt(p, last):
    ns_, _ = row(p, r"Net sales", SI)
    sh_, _ = row(p, r"Weighted average 3M common shares outstanding (—|–) diluted", SI)
    ep_, _ = row(p, r"Earnings per share attributable to 3M common shareholders (—|–) diluted", SI)
    pt_, _ = row(p, r"Income before income taxes", SI)
    tx_, _ = row(p, r"Provision for income taxes", SI)
    oi_, _ = row(p, r"Operating income", SI)
    return {"ns": ns_, "sh": {last - i: sh_[i] for i in range(3)}, "eps": ep_, "pt": pt_, "tx": tx_, "oi": oi_}


I6, ST = {}, {}
for y in TK:
    I6[y] = item6(D[y], y)
    ST[y] = stmt(D[y], y)
    assert [I6[y][0][y - i] for i in range(3)] == ST[y]["ns"][:3] and I6[y][1][y] == ST[y]["eps"][0], y
I6R, STR = item6(RC[2017], 2017), stmt(RC[2017], 2017)
for k in ("ns", "sh", "eps", "pt", "tx"):          # the recast moves operating income only (ASU No. 2017-07), asserted
    assert STR[k] == ST[2017][k], k
assert I6R == I6[2017] and STR["oi"] != ST[2017]["oi"]
assert [I6[y][1][y] for y in TK] == [7.93, 8.89, 7.81, 9.25]

# the company's adjusted (non-GAAP) figures each 10-K's Item 7 prints: (EPS, operating income), each year's row by label
ADJ = {}                                            # (vintage, year) -> (eps, operating income, the row's text)


def adj_tr(p, anchor):
    """Q4 2017 and FY2017 tables (transposed): 'Operating income | 2016 | 2017 GAAP | adjustment | 2017 adjusted'."""
    oi, _ = row(p, r"Operating income", anchor)
    ep, t = row(p, r"Earnings per diluted share", anchor)
    return ep, oi, t


v, o, t = adj_tr(D[2017], r"^Year ended December 31, 2017$")
ADJ[(2017, 2017)] = (v[-1], o[-1], t)
v, o, t = adj_tr(RC[2017], r"^Year ended December 31, 2017$")
ADJ[("r", 2017)] = (v[-1], o[-1], t)
for vin, p, lab, ns_col in ((2018, D[2018], "Full Year {y} Adjusted Non-GAAP Measure", True),
                            (2019, D[2019], r"Full Year {y} adjusted amounts ?\(non-GAAP measures\)", False),
                            (2020, D[2020], r"Year ended December 31, {y} adjusted amounts \(non-GAAP measures\)", False)):
    for y in range(2017 if vin < 2020 else 2018, vin + 1):
        vals, t = row(p, lab.format(y=y) + r"( \([a-z]\))?")
        ADJ[(vin, y)] = (vals[7], vals[1], t) if ns_col else (vals[6], vals[0], t)
assert {k: v_[0] for k, v_ in ADJ.items()} == {(2017, 2017): 9.17, ("r", 2017): 9.17, (2018, 2017): 9.17, (2018, 2018): 10.46,
                                               (2019, 2017): 9.17, (2019, 2018): 10.46, (2019, 2019): 9.10, (2020, 2018): 9.91,
                                               (2020, 2019): 8.88, (2020, 2020): 8.74}, ADJ
assert ADJ[(2017, 2017)][1] == 7820 and ADJ[("r", 2017)][1] == 7692 and ADJ[(2018, 2018)][1] == 8104

# ── the prints ──
QS = list(REL)
EPSROW = r"Earnings per share attributable to 3M common shareholders (—|–) diluted( \(a\))?"
SHROW = r"Weighted average 3M common shares outstanding (—|–) diluted"
SIQ = r"(?i)^CONSOLIDATED STATEMENT OF INCOME"
# where a release reconciles the quarter: the row labels of the quarter's and the year-ago quarter's adjusted amounts and whether the
# table has a net sales column (Q4 2018, Q1 2019); the transposed tables of Q4 2017 and Q1 2018; no table in Q2 2018, Q3 2018, Q3 2019
RECON = {"Q4 2017": ("tr", r"Adjusted income, earnings per share, & effective tax rate"),
         "Q1 2018": ("tr", r"Adjusted income, operating income margin, earnings per share"),
         "Q4 2018": ("ns", r"Q4 2018 Adjusted Non-GAAP Measure \(d\)", r"Q4 2017 Adjusted Non-GAAP Measure \(d\)"),
         "Q1 2019": ("ns", r"Q1 2019 Adjusted Non-GAAP Measure \(d\)", r"Q1 2018 Adjusted Non-GAAP Measure \(d\)"),
         "Q2 2019": ("no", r"Three months ended June 30, 2019 adjusted amounts \(non-GAAP measures\) \(d\)",
                     r"Three months ended June 30, 2018 adjusted amounts \(non-GAAP measures\) \(d\)")}
for q in QS[8:]:
    pq = f"Q{q[1]} {int(q[3:]) - 1}"
    RECON[q] = ("no", rf"{q} adjusted amounts \(non-GAAP measures\) \([a-z]\)", rf"{pq} adjusted amounts \(non-GAAP measures\) \([a-z]\)")
# a release with no reconciliation of the quarter: the one-off it states, quoted (no figure without it is printed)
NOTE_GAAP = {
    "Q2 2018": quote(RP["Q2 2018"], "During the quarter, the company recorded a benefit of $0.48 per share related to the divestiture of "
                     "the communication markets business, net of related restructuring actions."),
    "Q3 2018": None,
    "Q3 2019": quote(RP["Q3 2019"], "Third-quarter GAAP earnings were $2.72 per share, an increase of 5.4 percent year-over-year, which "
                     "included a benefit of $0.14 per share from the divestiture of the gas and flame detection business.")}
quote(RP["Q2 2018"], "Second-quarter 2017 GAAP earnings were $2.58 per share which included a net benefit of $0.33 per share from the "
      "identity management business divestiture gain, partially offset by portfolio and footprint investments.")


def sales_change(p, period=r"(?i)Three[- ]months ended"):
    """Worldwide local-currency sales growth including acquisitions and the price contribution, from the first sales change analysis
    table by geographic area of the period (its last column): 'Organic local-currency sales' plus 'Acquisitions' (the two rows the table
    states, as from Q1 2012); a table with no 'Acquisitions' row (Q1 2021 on) has none, so the measure is the organic row."""
    ls = lines(p)
    k0 = next(k for k, ln in enumerate(ls) if "SALES CHANGE ANALYSIS" in ln)
    k0 = next(k for k in range(k0, len(ls)) if re.search(period, ls[k]))
    got, rows_ = {}, []
    for k in range(k0, k0 + 16):
        cs = cells(ls[k])
        for key, lab in (("price", r"Price"), ("lc", r"Local-currency sales"), ("org", r"Organic local-currency sales"),
                         ("acq", r"Acquisitions"), ("tot", r"Total sales change")):
            if key not in got and re.fullmatch(lab, cs[0]) and len(cs) > 2:
                got[key] = num(cs[-1])
                rows_.append(ls[k])
        if "tot" in got:
            break
    for r_ in rows_:
        CHECK.setdefault(p, []).append(r_)
    assert "lc" not in got and "org" in got and "price" in got, (p, got)
    if "acq" in got:
        lc, how = round(got["org"] + got["acq"] + 0.0, 1), f"organic {got['org']:+.1f}% plus acquisitions {got['acq']:+.1f}%"
    else:
        lc, how = got["org"], f"organic {got['org']:+.1f}% (the table has no acquisitions row)"
    return lc, got["price"], got["org"], how, rows_


PRINTS = []
for q in QS:
    p, sid = RP[q], RID[q]
    qn, fy = int(q[1]), int(q[3:])
    nxt = f"Q{qn % 4 + 1} {fy + (1 if qn == 4 else 0)} print"
    st_ns, t_ns = row(p, r"Net sales", SIQ)
    st_oi, t_oi = row(p, r"Operating income", SIQ)
    st_ep, t_ep = row(p, EPSROW, SIQ)
    st_sh, t_sh = row(p, SHROW, SIQ)
    rows_ = [t_ns, t_oi, t_ep, t_sh]
    rev, rev0 = st_ns[0], st_ns[1]
    notes = []
    spec = RECON.get(q)
    if spec is None:                                 # no reconciliation of the quarter: as reported, both quarters
        oi, eps, oi0, eps0 = st_oi[0], st_ep[0], st_oi[1], st_ep[1]
        notes.append(f"the release reconciles no adjusted figure for the quarter: operating income ${oi:,.0f}M and diluted EPS "
                     f"${eps:.2f} as reported" + (f" ('{NOTE_GAAP[q]}'; no figure without it is printed)" if NOTE_GAAP[q] else
                                                    " (no special item stated)"))
        notes.append(f"the year-ago quarter ${oi0:,.0f}M and ${eps0:.2f} as reported, as the release shows it")
    elif spec[0] == "tr":
        o_, t1 = row(p, r"Operating income", spec[1])
        e_, t2 = row(p, r"Earnings per diluted share", spec[1])
        rows_ += [t1, t2]
        oi, eps, oi0, eps0 = o_[-1], e_[-1], o_[0], e_[0]
        assert (oi0, eps0) == (st_oi[1], st_ep[1]) and (o_[1], e_[1]) == (st_oi[0], st_ep[0]), q
    else:
        a_, t1 = row(p, spec[1])
        b_, t2 = row(p, spec[2])
        rows_ += [t1, t2]
        if spec[0] == "ns":
            assert a_[0] == rev and b_[0] == rev0, q
            a_, b_ = a_[1:], b_[1:]
        oi, eps, oi0, eps0 = a_[0], a_[6], b_[0], b_[6]
        assert round(oi / rev * 100, 1) == a_[1] and round(oi0 / rev0 * 100, 1) == b_[1], (q, "margin cells")
    if spec is not None:
        same = (oi, eps) == (st_oi[0], st_ep[0])
        notes.append("the release's reconciliation: " + (f"no special item in the quarter, operating income ${oi:,.0f}M and diluted EPS "
                     f"${eps:.2f}" if same else f"the company's adjusted figures, operating income ${oi:,.0f}M (GAAP ${st_oi[0]:,.0f}M) "
                     f"and diluted EPS ${eps:.2f} (GAAP ${st_ep[0]:.2f})"))
        notes.append(f"the year-ago quarter ${oi0:,.0f}M and ${eps0:.2f}, as the release's reconciliation shows it")
    lc, price, org, how, srows = sales_change(p)
    rows_ += srows
    m, m0 = round(oi / rev * 100, 2), round(oi0 / rev0 * 100, 2)
    pr_ = {"quarter": q, "fy": fy, "q": qn, "source": sid, "published": SOURCES[sid]["published"],
           "release_time": SOURCES[sid]["filed"], "release": SOURCES[sid]["published"],
           "raw": {"rev_m": rev, "rev_prior_m": rev0, "oi_m": oi, "oi_prior_m": oi0, "eps_q": eps, "eps_q_prior": eps0,
                   "oi_gaap_m": st_oi[0], "eps_gaap": st_ep[0], "dil_sh_m": st_sh[0], "lc_pct": lc, "price_pct": price},
           "sales_b": round(rev / 1000, 3), "sales_pct": pct1(rev0, rev), "lc_pct": lc, "price_pct": price,
           "op_margin": m, "op_margin_bp": round((m - m0) * 100, 1), "eps_q": eps, "eps_q_prior": eps0,
           "eps_pct": pct1(eps0, eps), "diluted_shares_m": st_sh[0], "rows": rows_, "next_print": nxt}
    notes.append(f"local-currency sales including acquisitions: {how}")
    pr_["note"] = "; ".join(notes)
    PRINTS.append(pr_)
P = {p_["quarter"]: p_ for p_ in PRINTS}
# spot checks against the releases' own statements
WANT = {"Q4 2017": (2.10, 1.88), "Q1 2018": (2.50, 2.16), "Q2 2018": (3.07, 2.58), "Q3 2018": (2.58, 2.33), "Q4 2018": (2.31, 2.10),
        "Q1 2019": (2.23, 2.50), "Q2 2019": (2.20, 3.07), "Q3 2019": (2.72, 2.58), "Q4 2019": (1.95, 2.31), "Q1 2020": (2.16, 2.22),
        "Q2 2020": (1.78, 2.13), "Q3 2020": (2.43, 2.58), "Q4 2020": (2.38, 1.95), "Q1 2021": (2.77, 2.19), "Q2 2021": (2.59, 1.81),
        "Q3 2021": (2.45, 2.45)}
assert {q: (P[q]["eps_q"], P[q]["eps_q_prior"]) for q in QS} == WANT, {q: (P[q]["eps_q"], P[q]["eps_q_prior"]) for q in QS}
quote(RP["Q4 2017"], "3M (NYSE: MMM) today reported fourth-quarter and full-year 2017 results.")
quote(RP["Q4 2017"], "Excluding this expense, earnings were $2.10 per share, an increase of 11.7 percent year-on-year")
quote(RP["Q1 2018"], "Excluding these two items, earnings were $2.50 per share, an increase of 15.7 percent year-on-year")
quote(RP["Q3 2021"], "–Earnings per share of $2.45")

# a Q4 print's full-year actuals (the release's twelve-month columns and its reconciliation of the year): they extend the history until
# the 10-K (the rollover rule); the Q4 2020 release also restates FY2019 on the 2020 basis, with gains on sale of businesses a special
# item ('prior_eps', from the release's date: the UPS 2018-2021 encoding)
FYADJ = {"Q4 2017": ("tr", r"Adjusted income, earnings per share, & effective tax rate", r"^Year ended December 31, 2017$"),
         "Q4 2018": ("ns", r"Full Year 2018 Adjusted Non-GAAP Measure \(d\)"),
         "Q4 2019": ("no", r"Full year 2019 adjusted amounts \(non-GAAP measures\) \(d\)"),
         "Q4 2020": ("no", r"Full Year 2020 adjusted amounts \(non-GAAP measures\) \(a\)")}
for q in ("Q4 2017", "Q4 2018", "Q4 2019", "Q4 2020"):
    p, fy = RP[q], int(q[3:])
    ns_, _ = row(p, r"Net sales", SIQ)
    oi_, _ = row(p, r"Operating income", SIQ)
    ep_, _ = row(p, EPSROW, SIQ)
    pt_, _ = row(p, r"Income before income taxes", SIQ)
    tx_, _ = row(p, r"Provision for income taxes", SIQ)
    sh_, _ = row(p, SHROW, SIQ)
    spec = FYADJ[q]
    if spec[0] == "tr":
        o_, _ = row(p, r"Operating income", spec[1], spec[2])
        e_, t = row(p, r"Earnings per diluted share", spec[1], spec[2])
        oi_y, eps_y = o_[-1], e_[-1]
    else:
        a_, t = row(p, spec[1])
        if spec[0] == "ns":
            a_ = a_[1:]
        oi_y, eps_y = a_[0], a_[6]
    lcy, _, orgy, howy, srows = sales_change(p, rf"(?i)(Twelve[- ]months|Year) ended December 31, {fy}$")
    fa = {"fy": fy, "fy_label": f"FY{fy % 100:02d}", "eps_normalized": eps_y, "revenue_usd_b": round(ns_[2] / 1000, 3),
          "diluted_shares_m": sh_[2], "op_margin": round(oi_y / ns_[2] * 100, 2), "pretax_margin": round(pt_[2] / ns_[2] * 100, 2),
          "pretax_margin_note": f"FY{fy % 100:02d} income before income taxes on net sales, as reported ({P[q]['source']})",
          "tax_rate": round(tx_[2] / pt_[2], 4), "tax_note": f"FY{fy % 100:02d} provision for income taxes on income before income taxes",
          "sales_growth": pct1(ns_[3], ns_[2]), "lc_growth": lcy, "rows": srows + [t],
          "normalization_note": (f"FY{fy % 100:02d} ${eps_y:.2f}, the {q} release's adjusted (non-GAAP) figure excluding special items "
                                 f"(GAAP ${ep_[2]:.2f})" if eps_y != ep_[2] else
                                 f"FY{fy % 100:02d} ${eps_y:.2f} as reported (no special item for the year)"),
          "op_margin_note": f"FY{fy % 100:02d} operating income excluding special items on net sales, as the {q} release reconciles it "
                            f"({P[q]['source']})"}
    if q == "Q4 2020":
        b_, tb = row(p, r"Full Year 2019 adjusted amounts \(non-GAAP measures\) \(a\)")
        fa["prior_eps"] = {"fy": 2019, "eps": b_[6], "was": 9.10,
                           "note": "the release restates FY2019's adjusted figure with gains on sale of businesses as a special item "
                                   "(from 2020; the Q4 2019 release's $9.10 included the $0.21 divestiture gain)"}
        fa["rows"].append(tb)
        quote(p, "Beginning in 2020, the Company includes gain")
    P[q]["fy_actual"] = fa
assert [P[q]["fy_actual"]["eps_normalized"] for q in ("Q4 2017", "Q4 2018", "Q4 2019", "Q4 2020")] == [9.17, 10.46, 9.10, 8.74]
assert P["Q4 2020"]["fy_actual"]["prior_eps"]["eps"] == 8.88

# ── the vintages ──
PUB = {**{k: v["published"] for k, v in old["sources"].items()}, **{k: v["published"] for k, v in SOURCES.items()}}
VP = {(2017, False): D[2017], (2017, True): RC[2017], (2018, False): D[2018], (2019, False): D[2019], (2020, False): D[2020]}
SEGS = {2017: "Industrial; Safety and Graphics; Health Care; Electronics and Energy; and Consumer.",
        2018: "Industrial; Safety and Graphics; Health Care; Electronics and Energy; and Consumer.",
        2019: "Safety and Industrial; Transportation and Electronics; Health Care; and Consumer.",
        2020: "Safety and Industrial; Transportation and Electronics; Health Care; and Consumer."}
RF = {2017: "Results are impacted by the effects of, and changes in, worldwide economic, political, and capital markets conditions.",
      2018: "Results are impacted by the effects of, and changes in, worldwide economic, political, and capital markets conditions.",
      2019: "Results are impacted by the effects of, and changes in, worldwide economic, political, regulatory, capital markets and other "
            "external conditions.",
      2020: "The Company’s results are impacted by the effects of, and changes in, worldwide economic, political, regulatory, "
            "international trade and other external conditions."}
WHY_S, CLIMATE_Q, MMODAL_Q, CLOUD_STD = {}, {}, {}, {}
ECOM_Q, EV_Q = {}, {}
for (y, rec), p_ in VP.items():
    WHY_S[y] = quote(p_, "3M is a diversified technology company with a global presence in the following businesses: " + SEGS[y])
    quote(p_, RF[y])
    low = joined(p_).lower()
    assert "cyclic" not in low, p_                  # no 10-K of the period calls the business cyclical (DURABLE, the MU and CAT rule)
    for w in ("streaming", "crypto", "blockchain", "digital currenc", "electric vehicle", "bitcoin"):
        assert w not in low, (p_, w)                # STREAMING, CRYPTO: no words; EV: no electric vehicle words (electrification below)
    assert ("e-commerce" in low) == (y >= 2019) and ("greenhouse" in low) == (y == 2019), (p_, "e-commerce, greenhouse")
    assert ("electrification" in low) == (y != 2019), (p_, "electrification")
    if y <= 2018:
        CLIMATE_Q[y] = quote(p_, "natural and other disasters or climate change affecting the operations of the Company or its customers "
                                 "and suppliers")
        EV_Q[y] = quote(p_, "electronics and automotive electrification")
    else:
        CLIMATE_Q[y] = quote(p_, "Climate change, as well as related environmental and social regulations, may negatively impact the "
                                 "Company or its customers and suppliers")
        ECOM_Q[y] = quote(p_, "3M products are sold through numerous distribution channels, including directly to users and through "
                              "numerous e-commerce and traditional wholesalers, retailers, jobbers, distributors and dealers")
    if y == 2018:
        ECOM_Q[y] = quote(p_, "The Consumer segment serves markets that include consumer retail, online retail, office retail")
    if y == 2020:
        EV_Q[y] = quote(p_, "Representative market trends or opportunities") + " ... " + quote(p_, "Automotive electrification")
    if y >= 2018:
        MMODAL_Q[y] = quote(p_, "M*Modal is a leading healthcare technology provider of cloud-based, conversational artificial "
                                "intelligence-powered systems that help physicians efficiently capture and improve the patient narrative")
    CLOUD_STD[y] = quote(p_, {2017: "Customer’s Accounting for Fees Paid in a Cloud Arrangement"}.get(
        y, "Customer’s Accounting for Implementation Costs Incurred in a Cloud Computing Arrangement That Is a Service Contract"))
    if y == 2017:
        quote(p_, "an emerging cloud-based digital lending platform")


def cloud_note(y):
    own = ("its library systems business's own 'an emerging cloud-based digital lending platform'" if y == 2017 else
           f"the acquired technology business of M*Modal ('{MMODAL_Q[y]}'), 3M's own offering")
    return (f"the FY{y} 10-K uses the word cloud for an accounting standard ('{CLOUD_STD[y]}'), for cloud service providers among the "
            f"risks to its own information systems and for {own}: none a substitute for 3M's products (the SCHW cloud_words reading)")


def theme_note(y):
    if y == 2017:
        ecom = "no 3M 10-K of FY2006-FY2017 names e-commerce or streaming competition"
    elif y == 2018:
        ecom = (f"the FY2018 10-K names online retail only among the markets its Consumer segment sells into ('{ECOM_Q[y]}'), and no "
                "e-commerce or streaming competition")
    else:
        ecom = (f"the FY{y} 10-K names e-commerce only as one of its own distribution channels ('{ECOM_Q[y]}'), not a business it "
                "displaces, and no streaming competition")
    clim = (f"the FY{y} 10-K names climate change only as a disaster that could strike operations ('{CLIMATE_Q[y]}')" if y <= 2018 else
            f"the FY{y} 10-K's risk factor on climate change ('{CLIMATE_Q[y]}') names costs, supply and demand effects")
    return ecom + "; " + clim + ", not the stranding of reserves ENERGY_TRANSITION is scoped to (3M holds none)"


def ev_note(y):
    if y == 2019:
        return "the FY2019 10-K names no electric vehicles or electrification"
    return (f"the FY{y} 10-K names automotive electrification only as a market 3M serves ('{EV_Q[y]}')" if y <= 2018 else
            f"the FY{y} 10-K names automotive electrification only as a market trend or opportunity for its own businesses ('{EV_Q[y]}')")


DIVQ = {2017: quote(D[2017], "In January 2018, 3M’s Board of Directors declared a first-quarter 2018 dividend of $1.36 per share, an "
                    "increase of 16 percent."),
        2018: quote(D[2018], "In February 2019, 3M’s Board of Directors declared a first-quarter 2019 dividend of $1.44 per share, an "
                    "increase of 6 percent."),
        2019: quote(D[2019], "In February 2020, 3M’s Board of Directors declared a first-quarter 2020 dividend of $1.47 per share, an "
                    "increase of 2 percent."),
        2020: quote(D[2020], "In February 2021, 3M’s Board of Directors declared a first-quarter 2021 dividend of $1.48 per share, an "
                    "increase of 1 percent.")}
quote(RC[2017], DIVQ[2017])
DIV_RATE = {2017: 1.36, 2018: 1.44, 2019: 1.47, 2020: 1.48}
BUY = {2017: " ".join([quote(D[2017], "In February 2016, 3M’s Board of Directors authorized the repurchase of up to $10 billion of 3M’s "
                              "outstanding common stock, with no pre-established end date."),
                        quote(D[2017], "In 2017, the Company purchased $2.1 billion of its own stock, compared to purchases of $3.8 "
                              "billion in 2016 and $5.2 billion in 2015.")]),
       2018: " ".join([quote(D[2018], "In November 2018, 3M’s Board of Directors authorized the repurchase of up to $10 billion of 3M’s "
                              "outstanding common stock, which replaced the Company’s February 2016 repurchase program."),
                        quote(D[2018], "In 2018, the Company purchased $4.9 billion of its own stock, compared to purchases of $2.1 "
                              "billion in 2017 and $3.8 billion in 2016.")]),
       2019: quote(D[2019], "In 2019, the Company purchased $1.4 billion of its own stock, compared to purchases of $4.9 billion in 2018 "
                   "and $2.1 billion in 2017."),
       2020: quote(D[2020], "In 2020, the Company purchased $0.4 billion of its own stock, compared to purchases of $1.4 billion in 2019.")}
SEGNAMES = {"Industrial", "Safety and Graphics", "Health Care", "Electronics and Energy", "Consumer", "Safety and Industrial",
            "Transportation and Electronics"}


def groups(p, total):
    """Each segment's net sales of the vintage's last year and their growth, from the MD&A's business segment table whose Total Company
    net sales are the year's (the quarter's table comes first in some filings)."""
    ls = lines(p)
    for k0, ln in enumerate(ls):
        if cells(ln)[0] not in ("Industrial", "Safety and Industrial") or len(cells(ln)) < 8:
            continue
        out, used, k = [], [], k0
        while not ls[k].startswith("Total Company"):
            cs = cells(ls[k])
            if cs[0] in SEGNAMES:
                out.append([cs[0], round(num(cs[1]) / 1000, 3), round(num(cs[-2]), 1)])
            used.append(ls[k])
            k += 1
        if num(cells(ls[k])[1]) == total:
            for u in used + [ls[k]]:
                CHECK.setdefault(p, []).append(u)
            return out
    raise AssertionError((p, "no segment table for the year"))


prev = old["history_vintages"][-1]
assert prev["published"] == "2017-05-04" and prev["recast"]
PREV_NORM = re.findall(r"FY(\d\d) (.*?)(?=; FY\d\d |; the other years as reported$)", prev["normalization"].split(": ", 1)[1])
assert [x[0] for x in PREV_NORM] == ["07", "08", "09", "10"], PREV_NORM
OLD_CO = {2000 + int(yy) for yy, _ in PREV_NORM}
DOC = {2017: "FY2017 10-K", "r": "8-K of 2018-05-08", 2018: "FY2018 10-K", 2019: "FY2019 10-K", 2020: "FY2020 10-K"}
VINT = []
new_co = {}                                          # year -> (eps, source id, text): the latest filing that prints it
for y, rec in ((2017, False), (2017, True), (2018, False), (2019, False), (2020, False)):
    sid = RCID[y] if rec else SID[y]
    p = VP[(y, rec)]
    pub_k = SOURCES[SID[y]]["published"]
    base = VINT[-1] if VINT else prev
    ns6, ep6 = (I6R if rec else I6[y])
    st = STR if rec else ST[y]
    vk = "r" if rec else y
    for (vin, yy), (e_, o_, t_) in ADJ.items():
        if vin == vk:
            new_co[yy] = (e_, sid, f"the {DOC[vk]}'s ${e_:.2f} adjusted, excluding special items (GAAP ${ep6[yy]:.2f})")
    eps, eps_pub, eps_src, rev, sh, sh_pub = {}, {}, {}, {}, {}, {}
    for yy in range(y - 9, y + 1):
        k = str(yy)
        if yy in new_co:
            eps[k], eps_src[k] = new_co[yy][0], new_co[yy][1]
        elif yy in OLD_CO or yy not in ep6:
            eps[k], eps_src[k] = base["eps_normalized"][k], base["eps_sources"][k]
        else:
            assert k not in base["eps_normalized"] or base["eps_normalized"][k] == ep6[yy], (y, yy)
            eps[k], eps_src[k] = ep6[yy], sid
        eps_pub[k] = PUB[eps_src[k]]
        if yy in ns6:
            assert k not in base["revenue_usd_b"] or base["revenue_usd_b"][k] == round(ns6[yy] / 1000, 3), (y, yy)
        rev[k] = round(ns6[yy] / 1000, 3) if yy in ns6 else base["revenue_usd_b"][k]
        if yy in st["sh"]:
            sh[k], sh_pub[k] = st["sh"][yy], SOURCES[sid]["published"]
        else:
            sh[k], sh_pub[k] = base["diluted_shares_m"][k], base["shares_published"][k]
    ocf, _ = row(p, r"Net cash provided by (\(used in\) )?operating activities", r"(?i)CONSOLIDATED STATEMENT OF CASH FLOWS")
    cap, _ = row(p, r"Purchases of property, plant and equipment \(PP&E\)", r"(?i)CONSOLIDATED STATEMENT OF CASH FLOWS")
    eo, oo, _ = ADJ[(vk, y)]
    fa = P[f"Q4 {y}"]["fy_actual"]
    srcs = [sid] + sorted({s for s in list(eps_src.values()) + ([SID[y]] if rec else []) if s != sid}, key=lambda s: int(s[2:]))
    norm_txt = ("diluted EPS before the extraordinary item and cumulative effects, the company's figure excluding special "
                "(non-recurring) items where a filing prints it: " + "; ".join(
                    [f"FY{yy} {t}" for yy, t in PREV_NORM if 2000 + int(yy) >= y - 9] +
                    [f"FY{yy % 100:02d} {new_co[yy][2]}" for yy in sorted(new_co) if yy <= y]) + "; the other years as reported")
    v = {"published": SOURCES[sid]["published"], "sources": srcs, "company": "3M Company", "exchange": "NYSE",
         "business_line": prev["business_line"] if y <= 2018 else
         "Diversified technology and manufacturing: safety and industrial, transportation and electronics, health care, consumer",
         "fiscal_year_ends": {k: f"{k}-12-31" for k in eps},
         "eps_normalized": eps, "eps_published": eps_pub, "eps_sources": eps_src, "normalization": norm_txt,
         "revenue_usd_b": rev, "diluted_shares_m": sh, "shares_published": sh_pub,
         "fy_label": f"FY{y % 100:02d}", "prev_fy_op_margin": round(oo / ns6[y] * 100, 2),
         "prev_fy_op_margin_note": f"FY{y % 100:02d} operating income excluding special items on net sales, as the {DOC[vk]} reconciles it"
                                   + (" (ASU No. 2017-07: non-service pension costs outside operating income)" if rec else ""),
         "prev_fy_pretax_margin": round(st["pt"][0] / st["ns"][0] * 100, 2),
         "prev_fy_pretax_margin_note": f"FY{y % 100:02d} income before income taxes on net sales, as reported",
         "tax_rate": round(st["tx"][0] / st["pt"][0], 4), "tax_note": f"FY{y % 100:02d} provision for income taxes on income before income taxes",
         "prev_fy_sales_growth": pct1(st["ns"][1], st["ns"][0]), "prev_fy_lc_growth": fa["lc_growth"],
         "dividend_annual": round(DIV_RATE[y] * 4, 2),
         "dividend_note": f"${DIV_RATE[y]:g} a quarter: '{DIVQ[y]}' ({SID[y]})",
         "groups": groups(p, ns6[y]), "groups_basis": f"{y} net sales by business segment" + (" as recast" if rec else ""),
         "why": (f"'{WHY_S[y]}' The first risk factor: '{RF[y]}' No 3M 10-K of FY2006-FY{y} calls the business cyclical"),
         "ocf_b": round(ocf[0] / 1000, 3), "capex_b": round(-cap[0] / 1000, 3), "fcf_b": round((ocf[0] + cap[0]) / 1000, 3),
         "fcf_label": f"FY{y % 100:02d}", "cash_return_text": BUY[y].replace("’", "'"),
         "pe_window_start": None, "recast": rec, "cloud_note": cloud_note(y), "theme_note": theme_note(y), "ev_note": ev_note(y),
         "crypto_note": f"no 3M 10-K of FY2017-FY{y} uses the words crypto, blockchain or digital currency"}
    if rec:
        v["recast_note"] = ("ASU No. 2017-07 (non-service pension and postretirement costs moved outside operating income) and the 2018 "
                            "business segment changes: operating income and segment figures recast, net sales, income before taxes and "
                            "EPS unchanged")
    assert fa["revenue_usd_b"] == rev[str(y)] and fa["diluted_shares_m"] == sh[str(y)] and fa["eps_normalized"] == eps[str(y)], y
    VINT.append(v)
assert VINT[0]["eps_normalized"] == {"2008": 5.17, "2009": 4.69, "2010": 5.75, "2011": 5.96, "2012": 6.32, "2013": 6.72, "2014": 7.49,
                                     "2015": 7.58, "2016": 8.16, "2017": 9.17}, VINT[0]["eps_normalized"]
assert VINT[-1]["eps_normalized"] == {"2011": 5.96, "2012": 6.32, "2013": 6.72, "2014": 7.49, "2015": 7.58, "2016": 8.16, "2017": 9.17,
                                      "2018": 9.91, "2019": 8.88, "2020": 8.74}, VINT[-1]["eps_normalized"]
assert [len(v["groups"]) for v in VINT] == [5, 5, 5, 4, 4]

# ── guides (current fiscal year) ──
G = []


def guide(fy, doc, sid, p, quotes, **kw):
    g = {"fy": fy, "published": PUB[sid], "source": sid, "doc": doc, "quote": " ".join(quote(p, s) for s in quotes)}
    g.update(kw)
    G.append(g)


ORG = "organic local-currency sales growth, excluding acquisitions"
ADJN = "the company's adjusted figure, excluding special items"
R = RP
guide(2018, "Q4 2017 release", RID["Q4 2017"], R["Q4 2017"],
      ["The company now expects 2018 earnings to be in the range of $10.20 to $10.70 per share versus the prior expectation of $9.60 to "
       "$10.00.", "3M affirmed its organic local-currency sales growth expectations of 3 to 5 percent",
       "Raised 2018 full-year earnings outlook: GAAP EPS of $10.20 to $10.70 versus $9.60 to $10.00 previously"],
      eps_guide=[10.20, 10.70], eps_guide_note="GAAP, as published", rev_guide_lc=[3, 5], rev_note=ORG)
guide(2018, "Q1 2018 release", RID["Q1 2018"], R["Q1 2018"],
      ["The company updated its 2018 GAAP earnings expectations to be in the range of $8.68 to $9.03 per share. Excluding the first "
       "quarter impact of the TCJA-related expense and the legal settlement, 3M expects its adjusted full-year 2018 earnings to be in "
       "the range of $10.20 to $10.55 per share versus a prior expectation of $10.20 to $10.70 per share. The company also updated its "
       "organic local-currency sales growth guidance to be in the range of 3 to 4 percent, versus a prior range of 3 to 5 percent."],
      eps_guide=[10.20, 10.55], eps_guide_note=ADJN + "; GAAP $8.68-9.03", rev_guide_lc=[3, 4], rev_note=ORG)
guide(2018, "Q2 2018 release", RID["Q2 2018"], R["Q2 2018"],
      ["The company now expects its GAAP earnings to be in the range of $9.08 to $9.38 per share versus $8.68 to $9.03 previously. "
       "Excluding the full-year impacts from the communication markets business divestiture gain and related actions, a first-quarter "
       "legal settlement, and the Tax Cuts and Jobs Act-related expense, 3M now expects its adjusted 2018 earnings to be in the range of "
       "$10.20 to $10.45 per share versus prior expectation of $10.20 to $10.55.",
       "The company maintained its full-year organic local-currency sales growth guidance of 3 to 4 percent"],
      eps_guide=[10.20, 10.45], eps_guide_note=ADJN + "; GAAP $9.08-9.38", rev_guide_lc=[3, 4], rev_note=ORG)
guide(2018, "Q3 2018 release", RID["Q3 2018"], R["Q3 2018"],
      ["The company updated its 2018 GAAP earnings expectations to be in the range of $8.78 to $8.93 per share versus $9.08 to $9.38 "
       "previously. Excluding the full-year impacts from the communication markets business divestiture gain and related actions, a "
       "first-quarter legal settlement, and the Tax Cuts and Jobs Act-related expense, 3M now expects its adjusted 2018 earnings to be "
       "in the range of $9.90 to $10.00 per share versus prior expectation of $10.20 to $10.45.",
       "3M also updated its full-year organic local-currency sales growth guidance to approximately 3 percent from 3 to 4 percent"],
      eps_guide=[9.90, 10.00], eps_guide_note=ADJN + "; GAAP $8.78-8.93", rev_guide_lc=[3, 3],
      rev_note="organic local-currency sales growth of approximately 3 percent (a point)")
guide(2019, "8-K of 2018-11-15", OID["2018-11-15"], OP["2018-11-15"],
      ["In addition to its five-year goals, 3M will also outline its expectations for 2019:", "1 to 3 percent total sales growth",
       "2 to 4 percent organic local currency sales growth", "Earnings per share of $10.60 to $11.05",
       "20 to 25 percent EPS growth, on a GAAP basis"],
      eps_guide=[10.60, 11.05], eps_guide_note="GAAP", rev_guide_lc=[2, 4], rev_note=ORG + " (total sales growth 1 to 3 percent)")
guide(2019, "Q4 2018 release", RID["Q4 2018"], R["Q4 2018"],
      ["Full-year 2019 earnings are now expected to be in the range of $10.45 to $10.90 per share, including a $0.10 per share earnings "
       "headwind from the M*Modal acquisition, versus a prior expectation of $10.60 to $11.05 per share. 3M also expanded its full-year "
       "organic local-currency growth expectation to a range of 1 to 4 percent versus 2 to 4 percent, previously."],
      eps_guide=[10.45, 10.90], eps_guide_note="as published, with the M*Modal acquisition", rev_guide_lc=[1, 4], rev_note=ORG)
guide(2019, "Q1 2019 release", RID["Q1 2019"], R["Q1 2019"],
      ["The company updated its 2019 GAAP earnings expectations to be in the range of $8.53 to $9.03 per share. Excluding the impact of "
       "significant litigation-related charges, 3M expects its adjusted full-year 2019 earnings to be in the range of $9.25 to $9.75 per "
       "share versus a prior expectation of $10.45 to $10.90 per share. 3M also updated its organic local-currency sales growth guidance "
       "to be in the range of minus 1 to plus 2 percent versus a prior range of 1 to 4 percent"],
      eps_guide=[9.25, 9.75], eps_guide_note=ADJN + "; GAAP $8.53-9.03", rev_guide_lc=[-1, 2], rev_note=ORG)
guide(2019, "Q2 2019 release", RID["Q2 2019"], R["Q2 2019"],
      ["the company now expects 2019 GAAP earnings to be in the range of $8.25 to $8.75 per share versus a prior expectation of $8.53 to "
       "$9.03 per share.", "3M maintained its full-year 2019 adjusted earnings expectation to be in the range of $9.25 to $9.75 per "
       "share. 3M also affirmed its full-year organic local-currency sales growth guidance to be in the range of minus 1 to plus 2 percent"],
      eps_guide=[9.25, 9.75], eps_guide_note=ADJN + ", maintained; GAAP $8.25-8.75", rev_guide_lc=[-1, 2], rev_note=ORG)
guide(2019, "Q3 2019 release", RID["Q3 2019"], R["Q3 2019"],
      ["3M updated its full-year 2019 GAAP earnings to be in the range of $8.20 to $8.30 per share versus a prior expectation of $8.25 to "
       "$8.75 per share. Excluding the full-year 2019 impacts from the first-quarter significant litigation-related charges of $0.72 per "
       "share, the second-quarter deconsolidation of its Venezuelan subsidiary charge of $0.28 per share, and the gas and flame "
       "detection divestiture gain of $0.21 per share, 3M now expects its 2019 earnings to be in the range of $8.99 to $9.09 per share "
       "versus prior expectation of $9.25 to $9.75.",
       "3M also updated its full-year organic local-currency sales guidance to decline between 1 to 1.5 percent versus a prior "
       "expectation of minus 1 to plus 2 percent.",
       "Fourth-quarter organic local-currency sales is expected to decline between 1 to 3 percent."],
      eps_guide=[8.99, 9.09], eps_guide_note=ADJN + ", with the Acelity acquisition; GAAP $8.20-8.30", rev_guide_lc=[-1.5, -1],
      rev_note=ORG, q_rev_guide_lc={"quarter": "Q4 2019", "pct": [-3, -1]},
      q_eps_note=quote(R["Q3 2019"], "3M provided its fourth-quarter 2019 GAAP earnings guidance to be in the range of $2.05 to $2.15 per "
                       "share.") + " (a quarter's EPS: no field)")
guide(2020, "Q4 2019 release", RID["Q4 2019"], R["Q4 2019"],
      ["3M initiated its full-year 2020 guidance with earnings expected to be in the range of $9.30 to $9.75 per share. The company "
       "expects its full-year organic local-currency growth in the range of flat to 2 percent."],
      eps_guide=[9.30, 9.75], eps_guide_note="as published (no adjustment stated)", rev_guide_lc=[0, 2],
      rev_note=ORG + " ('flat to 2 percent': flat is 0)")
guide(2020, "Q1 2020 release", RID["Q1 2020"], R["Q1 2020"],
      ["Therefore, 3M believes it is prudent to withdraw its previously communicated full-year 2020 outlook, which was provided on "
       "January 28, 2020."], withdrawn="the full-year 2020 outlook (EPS and organic local-currency sales growth) withdrawn")
guide(2020, "Q2 2020 release", RID["Q2 2020"], R["Q2 2020"],
      ["Therefore, 3M continues to believe it is prudent to not provide guidance."], withdrawn="guidance remains withdrawn")
guide(2020, "Q3 2020 release", RID["Q3 2020"], R["Q3 2020"],
      ["Therefore, 3M continues to believe it is prudent to not provide guidance."], withdrawn="guidance remains withdrawn")
guide(2020, "8-K of 2020-09-15", QID["2020-09-15"], QP["2020-09-15"],
      ["the company estimates, with one month left in the quarter, its sales to be in the range of $8.2 to $8.3 billion for the "
       "third-quarter."],
      q_sales_note="third-quarter 2020 sales estimated at $8.2-8.3 billion with one month left (dollars only: no field, the ACN FY08 rule)")
guide(2020, "8-K of 2020-12-14", QID["2020-12-14"], QP["2020-12-14"],
      ["with one month left in the quarter the company estimates its sales to be in the range of $8.2 to $8.4 billion for the fourth "
       "quarter."],
      q_sales_note="fourth-quarter 2020 sales estimated at $8.2-8.4 billion with one month left (dollars only: no field, the ACN FY08 rule)")
guide(2021, "Q4 2020 release", RID["Q4 2020"], R["Q4 2020"],
      ["3M initiated its full-year 2021 guidance with earnings expected to be in the range of $9.20 to $9.70 per share. The company "
       "expects its full-year total sales growth in the range of 5 to 8 percent with organic local-currency growth between 3 to 6 "
       "percent."],
      eps_guide=[9.20, 9.70], eps_guide_note="as published (no adjustment stated)", rev_guide_lc=[3, 6],
      rev_note=ORG + " (total sales growth 5 to 8 percent)")
guide(2021, "Q1 2021 release", RID["Q1 2021"], R["Q1 2021"],
      ["3M’s full-year 2021 guidance remains unchanged with earnings expected to be in the range of $9.20 to $9.70 per share. The company "
       "expects its full-year total sales growth in the range of 5 to 8 percent with organic local-currency growth between 3 to 6 "
       "percent."],
      eps_guide=[9.20, 9.70], eps_guide_note="as published, unchanged", rev_guide_lc=[3, 6],
      rev_note=ORG + " (total sales growth 5 to 8 percent)")
guide(2021, "Q2 2021 release", RID["Q2 2021"], R["Q2 2021"],
      ["The company expects reported total sales growth of 7 to 10 percent with organic local-currency sales growth in the range of 6 "
       "to 9 percent.", "3M now forecasts earnings in the range of $9.70 to $10.10 per share versus a prior expectation of $9.20 to "
       "$9.70."],
      eps_guide=[9.70, 10.10], eps_guide_note="as published", rev_guide_lc=[6, 9], rev_note=ORG + " (total sales growth 7 to 10 percent)")
guide(2021, "Q3 2021 release", RID["Q3 2021"], R["Q3 2021"],
      ["Organic local-currency sales growth | 8% to 9% | 6% to 9%", "Earnings per share | $9.70 to $9.90 | $9.70 to $10.10"],
      eps_guide=[9.70, 9.90], eps_guide_note="as published, updated", rev_guide_lc=[8, 9], rev_note=ORG + " (total sales growth 9 to 10 percent)")
quote(R["Q3 2021"], "Total sales growth | 9% to 10% | 7% to 10%")
G.sort(key=lambda g: g["published"])               # in order of publication (stable: a filing's guides keep their order)
for g in G:
    same = [x for x in G if x["fy"] == g["fy"]]
    assert all(a["published"] <= b["published"] for a, b in zip(same, same[1:])), g["fy"]

# ── the dividend declared outside a 10-K (the OKE rule: each rate from the filing that first states it) ──
DIVS = [{"published": PUB[RID["Q4 2017"]], "source": RID["Q4 2017"], "quarterly": 1.36,
         # the quote stops before the quarter it names, a later year (the text-only rule of retro_tool's year check; MMM 2010-2013)
         "quote": quote(DIV18, "The 3M Board of Directors (NYSE:MMM) today declared a dividend on the company’s common stock of $1.36 "
                               "per share"),
         "note": "$1.36 a quarter, declared for the next quarter (a 16 percent increase over the quarterly dividend paid in the year)"}]
quote(DIV18, "a 16 percent increase over the quarterly dividend paid in 2017")
SOURCES[RID["Q4 2017"]]["title"] = "3M Q4 2017 earnings release and dividend (8-K Items 2.02 and 7.01, exhibits 99.1 and 99.2)"
SOURCES[RID["Q4 2017"]]["supports"] += "; exhibit 99.2: the first-quarter 2018 dividend declared"

# ── assemble, asserting every earlier fact is unchanged ──
for k in ("sources", "splits", "listings", "company_names", "history_vintages", "prints", "guides", "dividends", "events", "rule_t"):
    assert f[k] == old[k]
f["sources"].update(SOURCES)
f["history_vintages"] += VINT
f["prints"] += PRINTS
f["guides"] += G
f["dividends"] += DIVS
f["_doc"] = old["_doc"].replace("gen_mmm.py (2008-2009), gen_mmm_1013.py (2010-2013) and gen_mmm_1417.py (2014-2017)",
                                "gen_mmm.py (2008-2009), gen_mmm_1013.py (2010-2013), gen_mmm_1417.py (2014-2017) and gen_mmm_1821.py "
                                "(2018-2021)").replace("for the 2008-2017 retrospective", "for the 2008-2021 retrospective")
assert f["_doc"] != old["_doc"]
for s in SOURCES.values():
    assert START <= s["published"] <= CUT
out = A.out or os.path.join(REPO, "retro", "facts", "MMM.json")
with open(out, "w", encoding="utf-8") as fh:
    json.dump(f, fh, ensure_ascii=False, indent=1)
    fh.write("\n")
ck = A.checklist or os.path.join(SP, "checklist_mmm_1821.json")
with open(ck, "w", encoding="utf-8") as fh:
    json.dump(CHECK, fh, ensure_ascii=False, indent=1)
print(f"{out}: +{len(SOURCES)} sources, +{len(VINT)} vintages, +{len(PRINTS)} prints, +{len(G)} guides, +{len(DIVS)} dividend; checklist "
      f"{sum(map(len, CHECK.values()))} strings -> {ck}")
for v in VINT:
    print(f"  vintage {v['fy_label']} {v['published']} recast={v['recast']} om {v['prev_fy_op_margin']} eps {v['eps_normalized']}")
