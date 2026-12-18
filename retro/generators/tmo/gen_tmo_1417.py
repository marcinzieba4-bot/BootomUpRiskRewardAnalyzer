#!/usr/bin/env python3
"""Extend retro/facts/TMO.json with 2014-2017 (filings accepted 2014-01-01 to 2017-12-31), asserting that every earlier fact is
unchanged. Same discipline as gen_tmo.py and gen_tmo_1013.py: each raw figure is read from its own labelled row of a named table (the
row text is kept in the fact and written to the verbatim checklist), every rate, margin and change is computed, and every quote is
asserted present in its own filing word for word. Only filings accepted on or before 2017-12-31 are read. The downloads (keep them
outside the repo, e.g. the session scratchpad):

    python3 retro/tools/edgar.py index 97745 <dir>
    python3 retro/tools/edgar.py fetch 97745 <dir> --from 2013-12-19 --to 2017-12-31 --forms 8-K 8-K/A 10-K 10-K/A 10-Q

    python3 -I retro/generators/tmo/gen_tmo_1417.py --filings <dir> [--facts-in <2008-2013 sheet>] [--out retro/facts/TMO.json]
    python3 -I retro/tools/verbatim.py <dir>/checklist_tmo_1417.json

--facts-in is the 2008-2013 sheet gen_tmo_1013.py writes (default: retro/facts/TMO.json, which must then hold 2008-2013 only).
What the batch reads and decides is in retro/README.md, "TMO 2014-2017". Later batches append with their own generator
(gen_tmo_1821.py and on).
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
CIK = 97745
ROWS = {r[3]: r for r in json.load(open(os.path.join(SP, "allrows.json")))}
chart = retro_tool.chart("TMO")
off = chart["meta"]["gmtoffset"]
TDAYS = sorted({dt.datetime.fromtimestamp(t + off, dt.timezone.utc).date().isoformat()
                for t, c in zip(chart["timestamp"], chart["indicators"]["quote"][0]["close"]) if c is not None})
old = json.load(open(A.facts_in or os.path.join(REPO, "retro", "facts", "TMO.json"), encoding="utf-8"))
assert all(s["published"] <= "2013-12-31" for s in old["sources"].values()), "--facts-in must be the 2008-2013 sheet"
assert any(s["published"] >= "2010-01-01" for s in old["sources"].values()), "--facts-in must hold 2010-2013"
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
    return [re.sub(r"^\$ ?", "", c.strip()) for c in line.split("|")]   # (2014-2017) some releases print "$ 3,918.8"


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

# ── sources: the four 10-Ks (FY2013-FY2016) and the sixteen releases (Q4 2013-Q3 2017), numbered by publication ──
TK = {2013: ("0000097745-14-000014", "10-K__tmok2013.rows.txt"), 2014: ("0000097745-15-000007", "10-K__tmok2014.rows.txt"),
      2015: ("0000097745-16-000043", "10-K__tmo201510k.rows.txt"), 2016: ("0000097745-17-000007", "10-K__tmo201610k.rows.txt")}
REL = {"Q4 2013": "0000097745-14-000008", "Q1 2014": "0000097745-14-000025", "Q2 2014": "0000097745-14-000042",
       "Q3 2014": "0000097745-14-000049", "Q4 2014": "0000097745-15-000003", "Q1 2015": "0000097745-15-000011",
       "Q2 2015": "0000097745-15-000022", "Q3 2015": "0000097745-15-000028", "Q4 2015": "0000097745-16-000036",
       "Q1 2016": "0000097745-16-000049", "Q2 2016": "0000097745-16-000063", "Q3 2016": "0000097745-16-000070",
       "Q4 2016": "0000097745-17-000003", "Q1 2017": "0000097745-17-000020", "Q2 2017": "0000097745-17-000038",
       "Q3 2017": "0000097745-17-000044"}
D, SID, RP, RSRC = {}, {}, {}, {}
_order = sorted([(ROWS[a][1], "rel", q, a) for q, a in REL.items()] + [(ROWS[a][1], "10k", y, a) for y, (a, _) in TK.items()])
for _, kind, k, acc in _order:
    if kind == "rel":
        RP[k] = path(acc, "EX-99*.rows.txt")
        RSRC[k] = src(acc, f"Thermo Fisher Scientific {k} earnings release (8-K Item 2.02, exhibit 99.1)",
                      f"the {k} print: the statement of income, the revenue growth and its organic, currency and acquisition components, "
                      f"the outlook")
    else:
        D[k] = path(acc, TK[k][1])
        SID[k] = src(acc, f"Thermo Fisher Scientific Inc. FY{k} 10-K", f"history vintage FY{k}")

# the filings that add nothing a field takes (read by their items and exhibits): officers, directors and meetings (5.02, 5.03, 5.07),
# credit agreements and the notes' underwriting agreements and indentures (1.01, 2.03, 8.01), the note redemption of 2015-02-06, the
# Life Technologies close (2.01, 3.02, 7.01 of 2014-02-04) and the 8-K/As with its financial statements and pro forma information
# (2014-04-16, 2014-11-05: pro forma, unused), the Affymetrix agreement (8.01 of 2016-01-11) and close (2016-03-31), the Enzo settlement
# (8.01 of 2016-05-16), the FEI agreement (8.01 of 2016-05-27, its accretion an adjusted figure of a pending deal) and close (2016-09-23),
# the Patheon agreement (8.01 of 2017-05-15) and its tender offer and close (2017-08-29, 2017-09-13: the remainder-of-2017 accretion is
# adjusted EPS); the four-segment and 2017 segment and cash-flow recasts (7.01 of 2014-03-24 and 2017-04-17; 8.01 of 2014-05-02 and
# 2017-05-05: "no effect on ... net income or earnings per share", so not vintages, the 2013-05-03 reading) and the FY2014 10-K/A
# (2015-03-05: one MD&A table, "no other changes")
NOTHING = {
    "0000097745-14-000032": ("8-K__*.rows.txt", "Effective January 1, 2014, the company’s financial performance is reported in four segments "
                                                "reflecting the following changes:"),
    "0000097745-17-000025": ("8-K__*.rows.txt", "The segment reclassification and adoption of new accounting guidance had no effect on the "
                                                "company’s historical reported net income or earnings per share."),
    "0001193125-15-078768": ("10-K_A__*.rows.txt", "There are no other changes to the Form 10-K."),
    "0001193125-16-605069": ("EX-99.1*.rows.txt", "The transaction is expected to be accretive to Thermo Fisher’s adjusted EPS1 by $0.30 in "
                                                  "the first full year after close."),
    "0001104659-17-054185": ("EX-99.1*.rows.txt", "For the remainder of 2017, the transaction is expected to be approximately $0.09 accretive "
                                                  "to adjusted earnings per share(1), which includes $0.02 in the third quarter."),
}
for acc, (pat, s) in NOTHING.items():
    quote(path(acc, pat), s)

# ── the history: Item 6 of each 10-K (five years: revenues, operating income, income and diluted EPS from continuing operations), each
# year from the latest filing that reports it, the years before from the last 2010-2013 vintage ──
I6A = r"^Item 6\.( \|)? ?Selected Financial Data$"


def item6(p, last):
    rv, t1 = row(p, r"Revenues", I6A)
    oi, t2 = row(p, r"Operating Income", I6A)
    ni, t3 = row(p, r"Income from Continuing Operations", I6A)
    ep, t4 = row(p, r"Diluted", I6A)
    yrs = [last - i for i in range(5)]
    return {"rev": dict(zip(yrs, rv)), "oi": dict(zip(yrs, oi)), "ni": dict(zip(yrs, ni)), "eps": dict(zip(yrs, ep)),
            "rows": [t1, t2, t3, t4]}


I6 = {y: item6(D[y], y) for y in TK}
assert I6[2013]["eps"] == {2013: 3.50, 2012: 3.43, 2011: 2.66, 2010: 2.41, 2009: 1.91}, I6[2013]["eps"]
assert I6[2016]["eps"] == {2016: 5.10, 2015: 4.93, 2014: 4.71, 2013: 3.50, 2012: 3.43}, I6[2016]["eps"]
lv = old["history_vintages"][-1]
for y in (2009, 2010, 2011, 2012):   # the FY2013 10-K repeats the FY2012 10-K's years: no restatement in this batch
    assert I6[2013]["eps"][y] == lv["eps_normalized"][str(y)] and round(I6[2013]["rev"][y] / 1000, 4) == lv["revenue_usd_b"][str(y)], y
for y in TK:                          # each later 10-K repeats the earlier ones' years
    for yy in I6[y]["eps"]:
        for z in TK:
            if z > y and yy in I6[z]["eps"]:
                assert I6[z]["eps"][yy] == I6[y]["eps"][yy] and I6[z]["rev"][yy] == I6[y]["rev"][yy], (y, z, yy)

# the one-off test (the AAPL FY2002 test and its mirror) on the items each year's latest Item 6 lists, as listed, against the year's
# income from continuing operations (the OKE FY2001 encoding; the 2008-2009 batch's): no year of 2013-2016 comes near. FY2014 lists a
# net gain ("pre-tax income from gains on sale of businesses, net of restructuring and other costs"), tested by the mirror against the
# year's income without it; its gross gains ($895 million, the FY2015 10-K) are under the year's income without them too.
ITEMS = {}
for y in TK:
    s = find(D[y], r"\([a]\) \|? ?Reflects \$[\d.]+ million of pre-tax (?:charges for restructuring and other costs|income from gains on "
                   r"sale of businesses, net of restructuring and other costs)")
    amt = float(re.search(r"\$([\d.]+) million", s).group(1))
    gain = "income from gains" in s
    ni = I6[y]["ni"][y]
    ITEMS[y] = {"charges_m": 0.0 if gain else amt, "gains_m": amt if gain else 0.0, "income_m": ni, "eps": I6[y]["eps"][y],
                "source": SID[y], "net_charges_m": -amt if gain else amt,
                "distorted": (amt > ni - amt) if gain else (amt > ni), "quote": s}
assert not [y for y, t in ITEMS.items() if t["distorted"]], ITEMS
assert [ITEMS[y]["net_charges_m"] for y in ITEMS] == [179.8, -139.9, 171.0, 395.0], ITEMS
GROSSQ = quote(D[2015], "The decrease in operating income and operating income margin was primarily due to net gains of $895 million on the "
                        "sale of businesses in 2014, offset in part by $450 million of charges in 2014 associated with the February 2014 "
                        "acquisition of Life Technologies.")
assert 895.0 < ITEMS[2014]["income_m"] - 895.0 + 450.0, "FY2014's gross gains against its income without them"
TABLES = [(SOURCES[SID[y]]["published"], SID[y], I6[y]) for y in TK]
assert [t[0] for t in TABLES] == sorted(t[0] for t in TABLES)


def shares(p, last):
    v, t = row(p, r"Diluted", r"^CONSOLIDATED STATEMENT OF INCOME", after=r"^Weighted Average Shares")
    return {last - i: round(v[i], 1) for i in range(3)}, t


SH = {SID[y]: shares(D[y], y)[0] for y in TK}
assert SH[SID[2013]][2012] == lv["diluted_shares_m"]["2012"] and SH[SID[2013]][2011] == lv["diluted_shares_m"]["2011"], SH[SID[2013]]

# ── the prints: each release's statement of income (three months; the year-ago column as the release shows it) and its revenue growth
# with the organic growth the release states (used as stated, raw organic_stated: the 2012-2013 encoding) and its currency and
# acquisition components; words ('negligible', 'nominal', 'immaterial', 'slightly', 'essentially flat') are 0 (the "flat is 0" rule),
# and a release that states no total growth leaves it None (display only) ──
SI = r"^Consolidated Statement of Income"
COMP = {
    "Q4 2013": (["Revenue for the quarter grew 6% to $3.47 billion in 2013, versus $3.26 billion in 2012. Organic revenue growth was also "
                 "6% as the effects of acquisitions and currency translation were immaterial."], 6, 0, 0, 6,
                "as reported; 'immaterial' components are 0"),
    "Q1 2014": (["Revenue for the quarter grew 22% to $3.90 billion in 2014, versus $3.19 billion in 2013. Organic revenue grew 2%, with "
                 "currency translation having a negligible effect and acquisitions, net of divestitures, increasing revenue by 20%."],
                22, 0, 20, 2, "as reported, Life Technologies from February 4, 2014; 'negligible' is 0"),
    "Q2 2014": (["Revenue for the quarter grew 33% to $4.32 billion in 2014, versus $3.24 billion in 2013. Organic revenue grew 5%, with "
                 "currency translation increasing revenue by 1% and acquisitions, net of divestitures, increasing revenue by 27%."],
                33, 1, 27, 5, "as reported"),
    "Q3 2014": (["Revenue for the quarter grew 31% to $4.17 billion in 2014, versus $3.19 billion in 2013. Organic revenue grew 4%, with "
                 "acquisitions, net of divestitures, increasing revenue by 27% and currency translation having a negligible effect."],
                31, 0, 27, 4, "as reported; 'negligible' is 0"),
    "Q4 2014": (["Revenue for the quarter grew 30% to $4.49 billion in 2014, versus $3.47 billion in 2013. Organic revenue growth was 6%; "
                 "acquisitions, net of divestitures, increased revenues by 26% and currency translation reduced revenue by 3%."],
                30, -3, 26, 6, "as reported"),
    "Q1 2015": (["Revenue for the quarter grew slightly to $3.92 billion in 2015, versus $3.90 billion in 2014. Organic revenue growth was "
                 "2%; acquisitions, net of divestitures, increased revenue by 5% and currency translation reduced revenue by 6%."],
                0, -6, 5, 2, "as reported; 'grew slightly' is 0"),
    "Q2 2015": (["Revenue for the quarter was $4.27 billion in 2015, versus $4.32 billion in 2014. Organic revenue growth was 6%; "
                 "divestitures, net of acquisitions, decreased revenue by 1% and currency translation reduced revenue by 6%."],
                None, -6, -1, 6, "as reported; no total growth stated"),
    "Q3 2015": (["Revenue for the quarter was $4.12 billion versus $4.17 billion in the third quarter of 2014. Organic revenue growth was "
                 "4%; currency translation reduced revenue by 6% and acquisitions, net of divestitures, increased revenue slightly."],
                None, -6, 0, 4, "as reported; no total growth stated; 'slightly' is 0"),
    "Q4 2015": (["Revenue for the quarter grew 4% to $4.65 billion in 2015, versus $4.49 billion in 2014. Organic revenue growth was 7%; "
                 "acquisitions increased revenues by 1% and currency translation reduced revenue by 4%."], 4, -4, 1, 7, "as reported"),
    "Q1 2016": (["Revenue for the quarter also grew 10%, to $4.29 billion in 2016, versus $3.92 billion in 2015. Organic revenue growth was "
                 "10%; acquisitions increased revenue by 1% and currency translation decreased revenue by 2%."], 10, -2, 1, 10,
                "as reported (the quarter had four extra days, as the release states)"),
    "Q2 2016": (["For the second quarter of 2016, revenue grew 6% to $4.54 billion, versus $4.27 billion in the second quarter of 2015. "
                 "Organic revenue growth was 4%; acquisitions increased revenue by 3% and currency translation decreased revenue "
                 "slightly."], 6, 0, 3, 4, "as reported; 'slightly' is 0"),
    "Q3 2016": (["For the third quarter of 2016, revenue grew 9% to $4.49 billion, versus $4.12 billion in the third quarter of 2015. "
                 "Organic revenue growth was 4%; acquisitions increased revenue by 5% and currency translation decreased revenue "
                 "slightly."], 9, 0, 5, 4, "as reported; 'slightly' is 0"),
    "Q4 2016": (["Revenue for the quarter grew 6% to $4.95 billion in 2016, versus $4.65 billion in 2015. Organic revenue growth was "
                 "essentially flat; acquisitions increased revenue by 8% and currency translation reduced revenue by 1%."], 6, -1, 8, 0,
                "as reported (four fewer selling days, as the release states); 'essentially flat' is 0"),
    "Q1 2017": (["Revenue for the quarter grew 11% to $4.77 billion in 2017, versus $4.29 billion in the first quarter of 2016. Organic "
                 "revenue growth was 4%; acquisitions increased revenue by 8% and currency translation reduced revenue by 1%."],
                11, -1, 8, 4, "as reported"),
    "Q2 2017": (["Revenue for the quarter grew 10% to $4.99 billion in 2017, versus $4.54 billion in the second quarter of 2016. Organic "
                 "revenue growth was 4%; acquisitions increased revenue by 8% and currency translation reduced revenue by 1%. The "
                 "components of revenue growth do not sum due to rounding."], 10, -1, 8, 4, "as reported"),
    "Q3 2017": (["Revenue for the quarter grew 14% to $5.1 billion in 2017, versus $4.5 billion in the third quarter of 2016. Organic "
                 "revenue growth was 5%; acquisitions increased revenue by 8% and currency translation increased revenue by 1%."],
                14, 1, 8, 5, "as reported"),
}
QS = list(REL)
assert list(COMP) == QS
PRINTS = []
for i, q in enumerate(QS):
    p = RP[q]
    sid = RSRC[q]
    qn, fy = int(q[1]), int(q[3:])
    nxt = (QS[i + 1] if i + 1 < len(QS) else "Q4 2017") + " print"
    stop = r"^Reconciliation of Adjusted"
    rv, t_rv = row(p, r"Revenues", SI, stop=stop)
    oi, t_oi = row(p, r"Operating Income", SI, stop=stop)
    pt, t_pt = row(p, r"Income (from Continuing Operations )?Before Income Taxes", SI, stop=stop)
    k0 = next(k for k, ln in enumerate(lines(p)) if re.search(SI, ln))
    k1 = next(k for k in range(k0, len(lines(p))) if re.search(stop, lines(p)[k]))
    if any(re.match(r"^Earnings per Share from Continuing Operations", ln) for ln in lines(p)[k0:k1]):
        ep, t_ep = row(p, r"Diluted", SI, after=r"^Earnings per Share from Continuing Operations", stop=stop)
        eps_basis = "diluted EPS from continuing operations"
    else:                            # no discontinued operations in either quarter: the statement prints one EPS (the 2010 reading)
        assert not [ln for ln in lines(p)[k0:k1] if "iscontinued" in ln], q
        ep, t_ep = row(p, r"Diluted", SI, after=r"^Earnings per Share", stop=stop)
        eps_basis = "diluted EPS (no discontinued operations in either quarter)"
    sh, t_sh = row(p, r"Diluted", SI, after=r"^Weighted Average Shares", stop=stop)
    ss, tot, fx, acq, org_st, basis = COMP[q]
    qs = [quote(p, s) for s in ss]
    m, m0 = round(oi[0] / rv[0] * 100, 2), round(oi[1] / rv[1] * 100, 2)
    t, t0 = round(pt[0] / rv[0] * 100, 2), round(pt[1] / rv[1] * 100, 2)
    raw = {"rev_m": rv[0], "rev_prior_m": rv[1], "oi_m": oi[0], "oi_prior_m": oi[1], "pti_m": pt[0], "pti_prior_m": pt[1],
           "eps_q": ep[0], "eps_q_prior": ep[1], "dil_sh_m": sh[0], "growth_pct": tot, "fx_pct": fx, "acq_pct": acq,
           "organic_stated": org_st}
    if tot is not None:               # the stated total within a point of the statement's (rounding)
        assert abs(pct1(rv[1], rv[0]) - tot) <= 1.0, (q, pct1(rv[1], rv[0]), tot)
    pr_ = {"quarter": q, "fy": fy, "q": qn, "source": sid, "published": SOURCES[sid]["published"],
           "release_time": SOURCES[sid]["filed"], "release": SOURCES[sid]["published"], "raw": raw,
           "sales_b": round(rv[0] / 1000, 4), "sales_pct": pct1(rv[1], rv[0]), "organic_pct": org_st,
           "opm": m, "opm_bp": round((m - m0) * 100, 1), "ptm": t, "ptm_bp": round((t - t0) * 100, 1),
           "eps_q": ep[0], "eps_q_prior": ep[1], "eps_pct": pct1(ep[1], ep[0]), "diluted_shares_m": sh[0],
           "rows": [t_rv, t_oi, t_pt, t_ep, t_sh], "next_print": nxt,
           "organic_note": (f"organic {org_st:+g}% as the release states it ({basis}; currency {fx:+g}%, acquisitions {acq:+g}%)"
                            f" (the release: '{' '.join(qs)}')"),
           "note": f"GAAP figures as the release reports them ({eps_basis}), the year-ago quarter from its own column" + {"Q1 2014": "; Life Technologies from February 4, 2014 and the gain on the businesses sold to GE "
                                          "Healthcare in, as published"}.get(q, "")}
    PRINTS.append(pr_)
P = {p["quarter"]: p for p in PRINTS}
assert [P[q]["organic_pct"] for q in QS] == [6, 2, 5, 4, 6, 2, 6, 4, 7, 10, 4, 4, 0, 4, 4, 5], [P[q]["organic_pct"] for q in QS]
assert [P[q]["eps_q"] for q in QS] == [.92, 1.36, .69, 1.16, 1.49, .96, 1.27, 1.19, 1.51, 1.01, 1.30, 1.19, 1.59, 1.40, 1.56, 1.34], \
    [P[q]["eps_q"] for q in QS]

# a Q4 print's full-year actuals (the release's twelve-month statement): they extend the history until the 10-K (the rollover rule)
FYCOMP = {
    "Q4 2013": (["Revenue for 2013 grew 5% to $13.09 billion, versus $12.51 billion a year ago. Organic revenue grew 3%; acquisitions "
                 "increased revenue by 2% and currency translation had a nominal impact."], 5, 0, 2, 3, "as reported; 'nominal' is 0"),
    "Q4 2014": (["Revenue for 2014 grew 29% to $16.89 billion, compared with $13.09 billion a year ago. Organic revenue grew 4%; "
                 "acquisitions, net of divestitures, increased revenue by 25% and currency translation had a nominal impact."],
                29, 0, 25, 4, "as reported; 'nominal' is 0"),
    "Q4 2015": (["Revenue for 2015 grew to $16.97 billion, compared with $16.89 billion a year ago. Organic revenue grew 5%; "
                 "acquisitions, net of divestitures, increased revenue by 1% and currency translation reduced revenue by 6%."],
                None, -6, 1, 5, "as reported; no total growth stated"),
    "Q4 2016": (["Revenue for the full year grew 8% to $18.27 billion in 2016, versus $16.97 billion in 2015. Organic revenue growth was "
                 "4%; acquisitions increased revenue by 4% and currency translation reduced revenue by 1%."], 8, -1, 4, 4, "as reported"),
}
for q, fy in (("Q4 2013", 2013), ("Q4 2014", 2014), ("Q4 2015", 2015), ("Q4 2016", 2016)):
    p = RP[q]
    a = r"^Year Ended|^Consolidated Statement of Income.*Year Ended"
    stop = r"^Reconciliation of Adjusted"
    rv, t_rv = row(p, r"Revenues", a, stop=stop)
    oi, _ = row(p, r"Operating Income", a, stop=stop)
    pt, _ = row(p, r"Income (from Continuing Operations )?Before Income Taxes", a, stop=stop)
    tx, t_tx = row(p, r"(\(Provision for\) Benefit from|Benefit from \(Provision for\)|Provision for|Benefit from) Income Taxes( \([a-z]\))?",
                   a, stop=stop)
    ep, t_ep = row(p, r"Diluted", a, after=r"^Earnings per Share from Continuing Operations", stop=stop)
    sh, _ = row(p, r"Diluted", a, after=r"^Weighted Average Shares", stop=stop)
    ss, tot, fx, acq, org_st, basis = FYCOMP[q]
    qs = [quote(p, s) for s in ss]
    benefit = tx[0] > 0                # the statements print a provision in parentheses and a benefit as a positive figure
    P[q]["fy_actual"] = {
        "fy": fy, "fy_label": f"FY{fy % 100:02d}", "eps_normalized": ep[0], "revenue_usd_b": round(rv[0] / 1000, 4),
        "diluted_shares_m": sh[0], "op_margin": round(oi[0] / rv[0] * 100, 2), "pretax_margin": round(pt[0] / rv[0] * 100, 2),
        "pretax_margin_note": f"FY{fy % 100:02d} income from continuing operations before income taxes on revenues, as reported "
                              f"({P[q]['source']})",
        "tax_rate": round(-tx[0] / pt[0], 4),
        "tax_note": (f"FY{fy % 100:02d} provision for income taxes on income from continuing operations before income taxes"
                     if not benefit else f"FY{fy % 100:02d} benefit from income taxes on income from continuing operations before income "
                                         f"taxes (a negative rate)"),
        "sales_growth": pct1(rv[1], rv[0]), "organic_growth": org_st,
        "organic_note": f"organic {org_st:+g}% as the release states it ({basis}; currency {fx:+g}%, acquisitions {acq:+g}%): "
                        f"'{' '.join(qs)}'",
        "sales_note": "acquisitions in, as published",
        "normalization_note": f"FY{fy % 100:02d} ${ep[0]:.2f} from continuing operations, the {q} release's twelve-month statement (GAAP)",
        "rows": [t_rv, t_ep, t_tx]}
    assert P[q]["fy_actual"]["eps_normalized"] == I6[fy]["eps"][fy], (q, ep[0], I6[fy]["eps"][fy])   # the 10-K repeats it
    assert round(rv[0], 1) == I6[fy]["rev"][fy], (q, rv[0])
assert [P[q]["fy_actual"]["eps_normalized"] for q in ("Q4 2013", "Q4 2014", "Q4 2015", "Q4 2016")] == [3.50, 4.71, 4.93, 5.10]
assert [P[q]["fy_actual"]["tax_rate"] < 0 for q in ("Q4 2013", "Q4 2014", "Q4 2015", "Q4 2016")] == [False, False, True, True]

# ── the vintages ──
PUB = {sid: SOURCES[sid]["published"] for sid in SOURCES}
PUB.update({sid: old["sources"][sid]["published"] for sid in old["sources"]})
WHYQ, RFQ, RF2Q, BUYQ, ECOQ, PETQ = {}, {}, {}, {}, {}, {}
for y in TK:
    p = D[y]
    WHYQ[y] = quote(p, "Our mission is to enable our customers to make the world healthier, cleaner and safer.")
    RFQ[y] = quote(p, "Demand for some of our products depends on capital spending policies of our customers and on government funding "
                      "policies.")
    RF2Q[y] = quote(p, "Many factors, including public policy spending priorities, available resources and product and economic cycles, "
                       "have a significant effect on the capital spending policies of these entities.")
    j = joined(p).lower()
    assert "cyclical" not in j and not re.search(r"\bcloud", j), y
    for w in ("streaming", "online", "internet", "climate change", "greenhouse", "oil and gas", "reserves of oil", "fossil"):
        assert w not in j, (y, w)
    ECOQ[y] = quote(p, "These products are offered through an extensive network of direct sales professionals, industry-specific catalogs, "
                       "e-commerce capabilities and supply-chain management services.")
    PETQ[y] = quote(p, "Our primary commodity exposures are for fuel, petroleum-based resins and steel.")
    assert len(re.findall(r"e-commerce", joined(p))) == (2 if y == 2016 else 1), y
ECO16 = quote(D[2016], "The company’s references to strategic growth investments generally refer to targeted spending for enhancing "
                       "commercial capabilities, including expansion of geographic sales reach and e-commerce platforms, marketing "
                       "initiatives, focused research projects and other expenditures to enhance the customer experience.")
BUYQ[2013] = " ".join([quote(D[2013], "On November 8, 2012, the Board of Directors authorized the repurchase of up to $1.00 billion of the "
                                      "company’s common stock beginning January 1, 2013."),
                       quote(D[2013], "At December 31, 2013, $910 million was available for future repurchases of the company’s common "
                                      "stock under this authorization."),
                       quote(D[2013], "In connection with the acquisition of Life Technologies, the company suspended repurchases of its "
                                      "common stock at the end of the first quarter of 2013.")])
BUYQ[2014] = " ".join([quote(D[2014], "On November 8, 2012, the Board of Directors authorized the repurchase of up to $1.00 billion of the "
                                      "company’s common stock beginning January 1, 2013."),
                       quote(D[2014], "At December 31, 2014, $910 million was available for future repurchases of the company’s common "
                                      "stock under this authorization.")])
BUYQ[2015] = " ".join([quote(D[2015], "On November 12, 2015, the Board of Directors replaced the existing repurchase authorization with a "
                                      "new authorization to repurchase up to $1.00 billion of the company’s common stock."),
                       quote(D[2015], "At December 31, 2015, $1.00 billion was available for future repurchases of the company’s common "
                                      "stock under this authorization.")])
BUYQ[2016] = " ".join([quote(D[2016], "On July 7, 2016, the Board of Directors authorized the repurchase of up to $1.50 billion of the "
                                      "company’s common stock."),
                       quote(D[2016], "At December 31, 2016, $1.25 billion was available for future repurchases of the company’s common "
                                      "stock under this authorization.")])
ORGQ = {2013: (3.0, quote(D[2013], "Aside from the effects of currency translation and acquisitions, revenues increased $429 million (3%)")),
        2014: (4.0, quote(D[2014], "Aside from the effects of currency translation and acquisitions/divestitures, revenues increased $549 "
                                   "million (4%)")),
        2015: (5.0, quote(D[2015], "Aside from the effects of currency translation, acquisitions and divestitures, revenues increased $803 "
                                   "million (5%)")),
        2016: (4.0, quote(D[2016], "Aside from the effects of currency translation and acquisitions, revenues increased $721 million (4%)"))}
SEGS = {3: ("Analytical Technologies", "Specialty Diagnostics", "Laboratory Products and Services"),
        4: ("Life Sciences Solutions", "Analytical Instruments", "Specialty Diagnostics", "Laboratory Products and Services")}


def groups(p, n):
    out = []
    for name in SEGS[n]:
        v, _ = row(p, re.escape(name), r"^Overview of Results of Operations")
        out.append([name, round(v[0] / 1000, 4), pct1(v[1], v[0])])
    return out


def theme_note(y):
    return (f"no Thermo Fisher 10-K of FY2013-FY{y} names streaming, online or internet competition, climate change or oil and gas; "
            f"the FY{y} 10-K's e-commerce is its own sales channel ('{ECOQ[y]}'"
            + (f"; '{ECO16}'" if y == 2016 else "")
            + f"), not the displacement of physical retail ECOMMERCE is scoped to, and its petroleum a commodity it buys ('{PETQ[y]}'), not "
              f"the reserves or refining ENERGY_TRANSITION is scoped to (Thermo Fisher holds none)")


eps = {int(k): v for k, v in lv["eps_normalized"].items()}
eps_src = {int(k): v for k, v in lv["eps_sources"].items()}
rev = {int(k): v for k, v in lv["revenue_usd_b"].items()}
sh = {int(k): v for k, v in lv["diluted_shares_m"].items()}
sh_src = {}
for k in sh:                          # the 2008-2013 vintages' share sources, from their publication dates
    sh_src[k] = next(s for s in lv["sources"] if PUB[s] == lv["shares_published"][str(k)])
VINT = []
for pubd, sid, t in TABLES:
    y = max(t["eps"])
    p = D[y]
    for yy in t["eps"]:
        eps[yy], rev[yy], eps_src[yy] = t["eps"][yy], round(t["rev"][yy] / 1000, 4), sid
    for yy, v in SH[sid].items():
        sh[yy], sh_src[yy] = v, sid
    yrs = [yy for yy in sorted(eps) if yy > y - 10]
    pt_, _ = row(p, r"Income from Continuing Operations Before Income Taxes", r"^CONSOLIDATED STATEMENT OF INCOME")
    tx_, t_tx = row(p, r"(Provision for|Benefit from \(Provision for\)) Income Taxes|Income Tax Provision", r"^CONSOLIDATED STATEMENT OF INCOME")
    ocf, _ = row(p, r"Net cash provided by operating activities", r"^CONSOLIDATED STATEMENT OF CASH FLOWS")
    cap, _ = row(p, r"Purchases? of property, plant and equipment", r"^CONSOLIDATED STATEMENT OF CASH FLOWS")
    rv_, oi_ = [t["rev"][y], t["rev"][y - 1]], t["oi"][y]
    srcs = sorted({eps_src[k] for k in yrs} | {sh_src[k] for k in yrs} - {sid}, key=lambda s: int(s[2:]))
    n_seg = 3 if y == 2013 else 4
    benefit = tx_[0] > 0
    v = {"published": pubd, "sources": [sid] + [s for s in srcs if s != sid],
         "company": "Thermo Fisher Scientific Inc.", "exchange": "NYSE",
         "business_line": lv["business_line"],
         "fiscal_year_ends": {str(k): (lv["fiscal_year_ends"].get(str(k)) or f"{k}-12-31") for k in yrs},
         "eps_normalized": {str(k): eps[k] for k in yrs},
         "eps_published": {str(k): PUB[eps_src[k]] for k in yrs}, "eps_sources": {str(k): eps_src[k] for k in yrs},
         "eps_first_excluded": {},
         "normalization": "GAAP diluted EPS from continuing operations before the extraordinary item and the cumulative effect, each year "
                          "from the latest filing that reports it (the company's adjusted EPS also removes the recurring amortization of "
                          "acquisition-related intangible assets: the AVGO, PFE and V rule); "
                          + ("FY06 kept at GAAP (its merger-year charges under its income); " if 2006 in yrs else "")
                          + "; ".join((f"FY{k % 100:02d} kept: its listed ${ITEMS[k]['gains_m']:.1f}M of pre-tax income from gains on "
                                       f"sale of businesses, net of restructuring and other costs, is under its "
                                       f"${ITEMS[k]['income_m'] - ITEMS[k]['gains_m']:,.1f}M income from continuing operations without it"
                                       if ITEMS[k]["gains_m"] else
                                       f"FY{k % 100:02d} kept: its listed ${ITEMS[k]['charges_m']:.1f}M pre-tax charges for restructuring "
                                       f"and other costs are under its ${ITEMS[k]['income_m']:,.1f}M income from continuing operations")
                                      for k in sorted(ITEMS) if k <= y)
                          + "; each year from continuing operations as the latest filing that reports it restates it, FY05 and earlier "
                            "as first published (a seam)",
         "revenue_usd_b": {str(k): rev[k] for k in yrs},
         "diluted_shares_m": {str(k): sh[k] for k in yrs}, "shares_published": {str(k): PUB[sh_src[k]] for k in yrs},
         "fy_label": f"FY{y % 100:02d}",
         "prev_fy_op_margin": round(oi_ / rv_[0] * 100, 2),
         "prev_fy_op_margin_note": f"FY{y % 100:02d} operating income on revenues, as reported",
         "prev_fy_pretax_margin": round(pt_[0] / rv_[0] * 100, 2),
         "prev_fy_pretax_margin_note": f"FY{y % 100:02d} income from continuing operations before income taxes on revenues, as reported",
         "tax_rate": round(-tx_[0] / pt_[0], 4),
         "tax_note": (f"FY{y % 100:02d} provision for income taxes on income from continuing operations before income taxes"
                      if not benefit else f"FY{y % 100:02d} benefit from income taxes on income from continuing operations before income "
                                          f"taxes (a negative rate)"),
         "prev_fy_sales_growth": pct1(rv_[1], rv_[0]), "sales_note": "acquisitions in, as published",
         "prev_fy_organic_growth": ORGQ[y][0],
         "prev_fy_organic_note": f"the FY{y} 10-K: '{ORGQ[y][1]}'",
         "dividend_annual": 0.60,
         "dividend_note": "the rate in force is the latest dividend fact",
         "groups": groups(p, n_seg),
         "groups_basis": f"{y} revenues by business segment",
         "why": f"'{WHYQ[y]}' The capital spending risk factor: '{RFQ[y]}' '{RF2Q[y]}' (the word 'cyclical' does not occur in this "
                f"10-K)",
         "cloud_note": f"the FY{y} 10-K does not name cloud computing (the word 'cloud' does not occur in it)",
         "theme_note": theme_note(y),
         "ocf_b": round(ocf[0] / 1000, 3), "capex_b": round(-cap[0] / 1000, 3), "fcf_b": round((ocf[0] + cap[0]) / 1000, 3),
         "fcf_label": f"FY{y % 100:02d}", "cash_return_text": BUYQ[y].replace("’", "'"),
         "pe_window_start": "2000-01-02", "recast": False}
    assert v["sources"][0] == sid and len(set(v["sources"])) == len(v["sources"]), v["sources"]
    VINT.append(v)
assert [list(v["eps_normalized"]) for v in VINT][0] == [str(k) for k in range(2004, 2014)]
assert VINT[-1]["eps_normalized"] == {"2007": 1.67, "2008": 2.16, "2009": 1.91, "2010": 2.41, "2011": 2.66, "2012": 3.43, "2013": 3.50,
                                      "2014": 4.71, "2015": 4.93, "2016": 5.10}, VINT[-1]["eps_normalized"]
assert [v["tax_rate"] < 0 for v in VINT] == [False, False, True, True], [v["tax_rate"] for v in VINT]
# the dividend: $0.15 a quarter throughout (each 10-K's "Cash Dividends Declared per Share" .60; no filing of the range states a new
# rate), so no dividend fact is added and the Q4 2012 release's rate stays in force
for y in TK:
    v, _ = row(D[y], r"Cash Dividends Declared per Share", I6A)
    assert v[0] == 0.60, (y, v)
assert old["dividends"][-1]["quarterly"] == 0.15

# ── guides (current fiscal year): every EPS guide is adjusted only, no field (as 2008-2013); the fiscal-year revenue guide in dollars
# with the growth the release states, used as stated (the AXP rev_growth encoding); a guide in dollars that states no revenue growth
# (FY2015) is read as growth on the last full year's revenues (rev_growth absent: the UNH, LLY and HON rule, derived by the builder);
# the opening guides of 2015, 2016 and 2017 were given on the call ("will provide ... guidance on its earnings conference call"), not
# filed, so unused (the MU rule; the later releases name them as "previous" or "original"); no margin guide ──
G = []


def guide(fy, q, quotes, rev_growth, rev_usd_b, adj_eps, basis):
    p = RP[q]
    g = {"fy": fy, "published": SOURCES[RSRC[q]]["published"], "source": RSRC[q], "doc": f"{q} release",
         "quote": " ".join(quote(p, s) for s in quotes), "rev_guide_usd_b": rev_usd_b,
         "rev_basis": basis, "eps_adj": adj_eps,
         "adj_note": f"adjusted EPS ${adj_eps[0]:.2f}-{adj_eps[1]:.2f} (excludes the amortization of acquisition-related intangible "
                     "assets, which recurs): no field",
         "adj_only_quote": (quote(p, "Thermo Fisher’s earnings guidance, however, is only provided on an adjusted basis.")
                            if "is only provided on an adjusted basis" in joined(p) else   # (from Q3 2016 the release's own words)
                            quote(p, "Thermo Fisher does not provide GAAP financial measures on a forward-looking basis because we are "
                                     "unable to predict with reasonable certainty and without unreasonable effort items such as the timing "
                                     "and amount of future restructuring actions and acquisition-related charges as well as gains or "
                                     "losses from sales of real estate and businesses, the early retirement of debt and the outcome of "
                                     "legal proceedings."))}
    if rev_growth is not None:
        g["rev_growth"] = rev_growth
    G.append(g)


guide(2014, "Q4 2013", ["The company expects to achieve adjusted EPS in the range of $6.70 to $6.90 for 2014, which would result in 24% to "
                        "27% adjusted EPS growth over 2013. The company expects to achieve 2014 revenue in the range of $16.63 billion to "
                        "$16.83 billion, for 27% to 29% revenue growth year over year.",
                        "The company’s 2014 guidance includes the results of Life Technologies from an assumed close date, and includes "
                        "the results of the previously announced divestitures through an assumed sale date."],
      [27, 29], [16.63, 16.83], [6.70, 6.90], "FY2013 as reported; Life Technologies in from an assumed close date")
guide(2014, "Q1 2014", ["The company is raising its revenue guidance to a new range of $16.84 to $17.00 billion from its previous guidance "
                        "of $16.63 to $16.83 billion, for 29% to 30% revenue growth year over year. It is also raising adjusted EPS "
                        "guidance to a new range of $6.80 to $6.95 from the $6.70 to $6.90 previously announced, resulting in 25% to 28% "
                        "adjusted EPS growth over 2013."], [29, 30], [16.84, 17.00], [6.80, 6.95],
      "FY2013 as reported; Life Technologies in from February 4, 2014")
guide(2014, "Q2 2014", ["The company now expects revenue for 2014 to be in the range of $16.86 to $16.98 billion versus its previous guidance "
                        "of $16.84 to $17.00 billion, with year-over-year revenue growth remaining at 29% to 30%. Thermo Fisher is raising "
                        "adjusted EPS guidance to a new range of $6.85 to $6.97 from the $6.80 to $6.95 previously announced, which now "
                        "results in 26% to 29% adjusted EPS growth over 2013."], [29, 30], [16.86, 16.98], [6.85, 6.97],
      "FY2013 as reported; Life Technologies in, the Cole-Parmer divestiture reflected")
guide(2014, "Q3 2014", ["now expects revenue to be from $16.74 to $16.82 billion versus its previous guidance of $16.86 to $16.98 billion, "
                        "for year-over-year growth of 28%. The company is maintaining the midpoint of its adjusted EPS guidance and "
                        "tightening the range to $6.87 to $6.95 from the $6.85 to $6.97 previously announced, resulting in 27% to 28% "
                        "adjusted EPS growth over 2013."], [28, 28], [16.74, 16.82], [6.87, 6.95], "FY2013 as reported")
guide(2015, "Q1 2015", ["The company now expects revenue to be in the range of $16.67 to $16.83 billion versus its previous guidance of "
                        "$16.80 to $17.00 billion. Thermo Fisher is raising the low end of its adjusted EPS range by $0.03 to a new range "
                        "of $7.25 to $7.40, which would result in 4% to 6% growth over 2014."], None, [16.67, 16.83], [7.25, 7.40],
      "FY2014 as reported (no revenue growth stated: the dollar range read on FY2014's revenues)")
guide(2015, "Q2 2015", ["The company now expects revenue for 2015 to be in the range of $16.72 to $16.86 billion, versus its previous "
                        "guidance of $16.67 to $16.83 billion. Thermo Fisher is also raising adjusted EPS guidance to a new range of $7.28 "
                        "to $7.41 from the $7.25 to $7.40 previously announced, for 5% to 6% growth over 2014."], None, [16.72, 16.86],
      [7.28, 7.41], "FY2014 as reported (no revenue growth stated: the dollar range read on FY2014's revenues)")
guide(2015, "Q3 2015", ["The company now expects revenue for 2015 to be in the range of $16.81 to $16.91 billion, compared with its previous "
                        "guidance of $16.72 to $16.86 billion. Thermo Fisher is also raising adjusted EPS guidance to a new range of $7.33 "
                        "to $7.41 from the $7.28 to $7.41 previously announced, for 5% to 6% growth over 2014."], None, [16.81, 16.91],
      [7.33, 7.41], "FY2014 as reported (no revenue growth stated: the dollar range read on FY2014's revenues)")
guide(2016, "Q1 2016", ["The company is raising revenue guidance to a new range of $17.86 to $18.04 billion versus its original guidance of "
                        "$17.36 to $17.56 billion announced in January 2016. This would result in 5 to 6 percent revenue growth over the "
                        "previous year. The company is raising its adjusted EPS guidance to a new range of $8.05 to $8.19 versus the $7.80 "
                        "to $7.96 previously communicated, for 9 to 11 percent growth over 2015."], [5, 6], [17.86, 18.04], [8.05, 8.19],
      "FY2015 as reported; Affymetrix in for nine months")
guide(2016, "Q2 2016", ["The company now expects revenue to be in the range of $17.84 to $18.00 billion versus its guidance of $17.86 to "
                        "$18.04 billion announced on April 28, 2016. This would continue to result in 5 to 6% revenue growth over the "
                        "previous year. The company is raising its adjusted EPS guidance to a new range of $8.07 to $8.20 versus $8.05 to "
                        "$8.19, for 9 to 11% growth year over year as previously announced."], [5, 6], [17.84, 18.00], [8.07, 8.20],
      "FY2015 as reported")
guide(2016, "Q3 2016", ["The company now expects revenue to be in the range of $18.25 to $18.39 billion versus its previous guidance of "
                        "$17.84 to $18.00 billion, which would result in revenue growth of 8% over 2015. The company is also raising its "
                        "adjusted EPS guidance to a new range of $8.19 to $8.30 versus the $8.07 to $8.20 previously announced, which now "
                        "results in 11% to 12% growth year over year."], [8, 8], [18.25, 18.39], [8.19, 8.30],
      "FY2015 as reported; FEI in from its close")
guide(2017, "Q1 2017", ["The company is raising revenue guidance to a new range of $19.51 to $19.71 billion versus its original guidance of "
                        "$19.38 to $19.62 billion announced in January 2017. This would result in 7 to 8% revenue growth over the previous "
                        "year. The company is raising its adjusted EPS guidance to a new range of $9.12 to $9.28 versus the $9.06 to $9.24 "
                        "previously communicated, for 10 to 12% growth over 2016."], [7, 8], [19.51, 19.71], [9.12, 9.28],
      "FY2016 as reported; the acquisitions completed in 2017 in")
guide(2017, "Q2 2017", ["The company is raising its revenue guidance to a new range of $19.71 to $19.89 billion versus its previous guidance "
                        "of $19.51 to $19.71 billion. This would result in 8 to 9 percent revenue growth over the previous year. The "
                        "company is raising its adjusted EPS guidance to a new range of $9.15 to $9.28, versus the $9.12 to $9.28 "
                        "previously communicated, for 11 to 12 percent growth over 2016."], [8, 9], [19.71, 19.89], [9.15, 9.28],
      "FY2016 as reported")
guide(2017, "Q3 2017", ["The company is raising its revenue guidance to a new range of $20.50 to $20.66 billion versus its previous guidance "
                        "of $19.71 to $19.89 billion. This would result in 12 to 13% revenue growth over the previous year. The company "
                        "is raising its adjusted EPS guidance to a new range of $9.29 to $9.38, versus the $9.15 to $9.28 previously "
                        "communicated, for 12 to 13% growth over 2016."], [12, 13], [20.50, 20.66], [9.29, 9.38],
      "FY2016 as reported; Patheon in from its close")
CALLQ = {"Q4 2014": quote(RP["Q4 2014"], "The company will provide 2015 financial guidance on its earnings conference call this morning at "
                                         "8:30 a.m. EST."),
         "Q4 2015": quote(RP["Q4 2015"], "The company will provide 2016 financial guidance on its earnings conference call this morning at "
                                         "8:30 a.m. EST."),
         "Q4 2016": quote(RP["Q4 2016"], "The company will provide 2017 financial guidance on its earnings conference call this morning at "
                                         "8:30 a.m. Eastern time.")}
quote(RP["Q3 2017"], "Thermo Fisher Scientific Inc. (NYSE: TMO)")
assert not [v for v in chart.get("events", {}).get("splits", {}).values()
            if dt.datetime.fromtimestamp(v["date"] + off, dt.timezone.utc).date().isoformat() > "1997-01-01"], "a split after 1996"

# ── assemble, asserting every earlier fact is unchanged ──
for s in SOURCES.values():
    assert START <= s["published"] <= CUT
f["sources"].update(SOURCES)
f["history_vintages"] += VINT
f["prints"] += PRINTS
f["guides"] += G
f["one_off_tests"].update({str(k): v for k, v in ITEMS.items()})
f["one_off_tests"]["2014"]["gross_note"] = (f"the FY2015 10-K: '{GROSSQ}' (gross gains $895M against $1,450.5M of income from continuing "
                                            f"operations without them and the charges, pre-tax items against after-tax income: kept "
                                            f"either way)")
f["_doc"] = old["_doc"].replace("gen_tmo_1013.py (2010-2013)", "gen_tmo_1013.py (2010-2013) and gen_tmo_1417.py (2014-2017)").replace(
    "for the 2008-2013 retrospective", "for the 2008-2017 retrospective")
assert f["_doc"] != old["_doc"] and "2008-2017" in f["_doc"], f["_doc"][:300]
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
ck = A.checklist or os.path.join(SP, "checklist_tmo_1417.json")
with open(ck, "w", encoding="utf-8") as fh:
    json.dump(CHECK, fh, ensure_ascii=False, indent=1)
print(f"{out}: +{len(SOURCES)} sources, +{len(VINT)} vintages, +{len(PRINTS)} prints, +{len(G)} guides; "
      f"checklist {sum(len(v) for v in CHECK.values())} strings -> {ck}")
for v in VINT:
    print(f"  vintage {v['published']} {v['sources'][0]}: EPS {v['eps_normalized']} shares {v['diluted_shares_m']} tax {v['tax_rate']} "
          f"groups {v['groups']}")
for p in PRINTS:
    print(f"  {p['quarter']} {p['published']} {p['release_time'][-30:]}: rev {p['sales_pct']:+.1f}% org {p['organic_pct']:+g} "
          f"eps {p['eps_q']} ({p['eps_pct']:+.1f}%) opm {p['opm_bp']:+.0f}bp ptm {p['ptm_bp']:+.0f}bp sh {p['diluted_shares_m']}")
