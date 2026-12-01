#!/usr/bin/env python3
"""Extend retro/facts/TMO.json with 2018-2021 (filings accepted 2018-01-01 to 2021-12-31), asserting that every earlier fact is
unchanged. Same discipline as gen_tmo.py, gen_tmo_1013.py and gen_tmo_1417.py: each raw figure is read from its own labelled row of a named table (the
row text is kept in the fact and written to the verbatim checklist), every rate, margin and change is computed, and every quote is
asserted present in its own filing word for word. Only filings accepted on or before 2021-12-31 are read. The downloads (keep them
outside the repo, e.g. the session scratchpad):

    python3 retro/tools/edgar.py index 97745 <dir>
    python3 retro/tools/edgar.py fetch 97745 <dir> --from 2017-12-19 --to 2021-12-31 --forms 8-K 8-K/A 10-K 10-K/A 10-Q

    python3 -I retro/generators/tmo/gen_tmo_1821.py --filings <dir> [--facts-in <2008-2017 sheet>] [--out retro/facts/TMO.json]
    python3 -I retro/tools/verbatim.py <dir>/checklist_tmo_1821.json

--facts-in is the 2008-2017 sheet gen_tmo_1417.py writes (default: retro/facts/TMO.json, which must then hold 2008-2017 only).
What the batch reads and decides is in retro/README.md, "TMO 2018-2021". Later batches append with their own generator
(gen_tmo_2226.py and on).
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
CIK = 97745
ROWS = {r[3]: r for r in json.load(open(os.path.join(SP, "allrows.json")))}
chart = retro_tool.chart("TMO")
off = chart["meta"]["gmtoffset"]
TDAYS = sorted({dt.datetime.fromtimestamp(t + off, dt.timezone.utc).date().isoformat()
                for t, c in zip(chart["timestamp"], chart["indicators"]["quote"][0]["close"]) if c is not None})
old = json.load(open(A.facts_in or os.path.join(REPO, "retro", "facts", "TMO.json"), encoding="utf-8"))
assert all(s["published"] <= "2017-12-31" for s in old["sources"].values()), "--facts-in must be the 2008-2017 sheet"
assert any(s["published"] >= "2014-01-01" for s in old["sources"].values()), "--facts-in must hold 2014-2017"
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

# ── sources: the four 10-Ks (FY2017-FY2020), the sixteen releases (Q4 2017-Q3 2021), the seven 8-Ks that guide in numbers (Items 2.02
# and 7.01 of 2020-2021) and the four Q1 10-Qs that first state each new dividend rate, numbered by publication ──
TK = {2017: ("0000097745-18-000006", "10-K__a201710k.rows.txt"), 2018: ("0000097745-19-000007", "10-K__a201810k.rows.txt"),
      2019: ("0000097745-20-000009", "10-K__tmo-20191231.rows.txt"), 2020: ("0000097745-21-000011", "10-K__tmo-20201231.rows.txt")}
REL = {"Q4 2017": "0000097745-18-000003", "Q1 2018": "0000097745-18-000015", "Q2 2018": "0000097745-18-000027",
       "Q3 2018": "0000097745-18-000036", "Q4 2018": "0000097745-19-000003", "Q1 2019": "0000097745-19-000012",
       "Q2 2019": "0000097745-19-000032", "Q3 2019": "0000097745-19-000046", "Q4 2019": "0000097745-20-000005",
       "Q1 2020": "0000097745-20-000015", "Q2 2020": "0000097745-20-000035", "Q3 2020": "0000097745-20-000049",
       "Q4 2020": "0000097745-21-000006", "Q1 2021": "0000097745-21-000023", "Q2 2021": "0000097745-21-000042",
       "Q3 2021": "0000097745-21-000054"}
UPD = {"2020-04-06": ("0000097745-20-000012", "EX-99*.rows.txt", "8-K of 2020-04-06 (Item 2.02, exhibit 99.1: COVID-19 business update)"),
       "2020-05-13": ("0000097745-20-000021", "8-K__*.rows.txt", "8-K of 2020-05-13 (Item 7.01: BofA Securities conference)"),
       "2020-07-06": ("0000097745-20-000032", "EX-99*.rows.txt", "8-K of 2020-07-06 (Item 2.02, exhibit 99.1: second quarter estimate)"),
       "2020-09-10": ("0000097745-20-000042", "8-K__*.rows.txt", "8-K of 2020-09-10 (Item 7.01: Analyst Meeting)"),
       "2020-12-01": ("0000097745-20-000055", "8-K__*.rows.txt", "8-K of 2020-12-01 (Item 7.01: Evercore ISI HealthCONx Conference)"),
       "2021-01-11": ("0000097745-21-000002", "8-K__*.rows.txt", "8-K of 2021-01-11 (Item 2.02: J.P. Morgan Healthcare Conference)"),
       "2021-09-17": ("0000097745-21-000048", "8-K__*.rows.txt", "8-K of 2021-09-17 (Item 7.01: Investor Meeting)")}
TQ = {2018: ("0000097745-18-000017", "10-Q__q1201810q.rows.txt"), 2019: ("0000097745-19-000016", "10-Q__q1201910q.rows.txt"),
      2020: ("0000097745-20-000018", "10-Q__tmo-20200328.rows.txt"), 2021: ("0000097745-21-000026", "10-Q__tmo-20210403.rows.txt")}
D, SID, RP, RSRC, UP, USRC, QP, QSRC = {}, {}, {}, {}, {}, {}, {}, {}
_order = sorted([(ROWS[a][1], "rel", q, a) for q, a in REL.items()] + [(ROWS[a][1], "10k", y, a) for y, (a, _) in TK.items()]
                + [(ROWS[a][1], "upd", k, a) for k, (a, _, _) in UPD.items()] + [(ROWS[a][1], "10q", y, a) for y, (a, _) in TQ.items()])
for _, kind, k, acc in _order:
    if kind == "rel":
        RP[k] = path(acc, "EX-99*.rows.txt")
        RSRC[k] = src(acc, f"Thermo Fisher Scientific {k} earnings release (8-K Item 2.02, exhibit 99.1)",
                      f"the {k} print: the statement of income, the revenue growth and its organic, currency and acquisition components, "
                      f"the outlook")
    elif kind == "10k":
        D[k] = path(acc, TK[k][1])
        SID[k] = src(acc, f"Thermo Fisher Scientific Inc. FY{k} 10-K", f"history vintage FY{k}")
    elif kind == "upd":
        UP[k] = path(acc, UPD[k][1])
        USRC[k] = src(acc, f"Thermo Fisher Scientific {UPD[k][2]}", "the quarter and fiscal-year revenue growth it expects")
    else:
        QP[k] = path(acc, TQ[k][1])
        QSRC[k] = src(acc, f"Thermo Fisher Scientific Inc. Q1 {k} 10-Q", "the quarter's dividend declared per share")

# the filings that add nothing a field takes (read by their items and exhibits): officers, directors and meetings (5.02, 5.03, 5.07),
# the notes' underwriting agreements, indentures, credit agreements and redemptions (1.01, 2.03, 8.01, 7.01 of 2021-12-15), the data
# center outage of 2019-06-28 (words: no impact on the 2019 guidance), the QIAGEN agreement, its financing, amendment and termination
# (8.01 and 1.01 of 2020-03-03 to 2020-07-16, 8.01 of 2020-08-04, 1.02 of 2020-08-13: a pending, then terminated deal, text only), the
# repurchase update of 2021-03-11 (7.01), the PPD agreement (8.01 of 2021-04-15) and close (8.01 of 2021-12-08: its accretion is
# adjusted EPS)
NOTHING = {
    "0000097745-19-000028": ("8-K__*.rows.txt", "The company does not expect any impact on its full year 2019 financial guidance."),
    "0001104659-20-028172": ("EX-99.1*.rows.txt", "The transaction is expected to be immediately accretive to Thermo Fisher’s adjusted EPS "
                                                  "after close."),
    "0001104659-20-094391": ("8-K__*.rows.txt", "On August 13, 2020, Thermo Fisher delivered to QIAGEN a written notice terminating the "
                                                "Business Combination Agreement in accordance with clause 16.1(b) thereof."),
    "0000097745-21-000014": ("8-K__*.rows.txt", "This follows the previously disclosed $1.5 billion repurchase completed by the Company in "
                                                "January."),
    "0000950157-21-000419": ("EX-99.1*.rows.txt", "The transaction is expected to be immediately and significantly accretive to Thermo "
                                                  "Fisher’s adjusted EPS, adding $1.40 in the first 12 months after close."),
    "0000950157-21-001239": ("EX-99.1*.rows.txt", "As previously announced, the transaction is expected to contribute $1.50 to Thermo "
                                                  "Fisher’s adjusted earnings per share in 2022."),
}
for acc, (pat, s) in NOTHING.items():
    quote(path(acc, pat), s)

# ── the history. The FY2017-FY2019 10-Ks' Item 6 gives five years (revenues, income and diluted EPS from continuing operations), no
# longer operating income, which comes from each statement of income (three years); the FY2020 10-K reserves Item 6 ("Item 6.
# Reserved"), so its three years come from the statement of income (the ACN FY21, SPGI and WM encoding), the earlier years carried from
# the latest earlier vintage. From the FY2017 10-K every table prints whole millions, so each year's revenue is the latest filing's
# rounded figure (as published) ──
I6A = r"^Item 6\.( \|)? ?Selected Financial Data$"
STI = r"^CONSOLIDATED STATEMENT OF INCOME"


def statement(p, last):
    rv, t1 = row(p, r"Total revenues", STI)
    oi, t2 = row(p, r"Operating Income", STI)
    pt, _ = row(p, r"Income (from Continuing Operations )?Before Income Taxes", STI)
    tx, t3 = row(p, r"(\(Provision for\) Benefit from|Provision for) Income Taxes", STI)
    k0 = next(k for k, ln in enumerate(lines(p)) if re.search(STI, ln))
    k1 = next(k for k in range(k0, len(lines(p))) if re.match(r"^The accompanying notes", lines(p)[k]))
    if any(re.match(r"^Earnings per Share from Continuing Operations", ln) for ln in lines(p)[k0:k1]):
        ep, t4 = row(p, r"Diluted", STI, after=r"^Earnings per Share from Continuing Operations")
        ni, _ = row(p, r"Income from Continuing Operations", STI)
    else:                            # (FY2020) no discontinued operations in the three years: one EPS
        assert not [ln for ln in lines(p)[k0:k1] if "iscontinued" in ln], last
        ep, t4 = row(p, r"Diluted", STI, after=r"^Earnings per Share$")
        ni, _ = row(p, r"Net Income", STI)
    sh, t5 = row(p, r"Diluted", STI, after=r"^Weighted Average Shares")
    yrs = [last - i for i in range(3)]
    z = lambda v: dict(zip(yrs, v))
    return {"rev": z(rv), "oi": z(oi), "pt": z(pt), "tx": z(tx), "eps": z(ep), "ni": z(ni), "sh": {y: round(x, 1) for y, x in z(sh).items()},
            "rows": [t1, t2, t3, t4, t5]}


def item6(p, last):
    rv, t1 = row(p, r"Revenues", I6A)
    ni, t2 = row(p, r"Income from Continuing Operations", I6A)
    ep, t3 = row(p, r"Diluted", I6A)
    yrs = [last - i for i in range(5)]
    return {"rev": dict(zip(yrs, rv)), "ni": dict(zip(yrs, ni)), "eps": dict(zip(yrs, ep)), "rows": [t1, t2, t3]}


ST = {y: statement(D[y], y) for y in TK}
I6 = {y: item6(D[y], y) for y in TK if y < 2020}
assert quote(D[2020], "Item 6. Reserved") and not [ln for ln in lines(D[2020]) if re.match(I6A, ln)]
for y in I6:                          # Item 6 and the statement agree on the years both give
    for yy in ST[y]["eps"]:
        assert I6[y]["eps"][yy] == ST[y]["eps"][yy] and I6[y]["rev"][yy] == ST[y]["rev"][yy], (y, yy)
assert I6[2017]["eps"] == {2017: 5.60, 2016: 5.10, 2015: 4.93, 2014: 4.71, 2013: 3.50}, I6[2017]["eps"]
assert ST[2020]["eps"] == {2020: 15.96, 2019: 9.17, 2018: 7.24}, ST[2020]["eps"]
lv = old["history_vintages"][-1]
for y in (2013, 2014, 2015, 2016):   # the FY2017 10-K repeats the FY2016 10-K's years, in whole millions
    assert I6[2017]["eps"][y] == lv["eps_normalized"][str(y)] and abs(I6[2017]["rev"][y] / 1000 - lv["revenue_usd_b"][str(y)]) < 0.0006, y
TABLE = {}
for y in TK:
    TABLE[y] = {"eps": dict(I6[y]["eps"]) if y in I6 else dict(ST[y]["eps"]), "rev": dict(I6[y]["rev"]) if y in I6 else dict(ST[y]["rev"]),
                "ni": dict(I6[y]["ni"]) if y in I6 else dict(ST[y]["ni"])}
for y in TK:                          # each later 10-K repeats the earlier ones' years
    for yy in TABLE[y]["eps"]:
        for z in TK:
            if z > y and yy in TABLE[z]["eps"]:
                assert TABLE[z]["eps"][yy] == TABLE[y]["eps"][yy] and TABLE[z]["rev"][yy] == TABLE[y]["rev"][yy], (y, z, yy)

# the one-off test (the AAPL FY2002 test and its mirror) on the items each year's latest Item 6 lists, as listed, charges and gains
# summed, against the year's income from continuing operations (the 2008-2009 encoding): FY2017's $298M and FY2018's $91M of charges are
# far under the year's income; FY2019 lists "$334 million of pre-tax income from gains on sale of businesses, net of restructuring and
# other costs" (the Anatomical Pathology sale) and "$184 million of pre-tax losses on the early extinguishment of debt", a net $150M
# benefit, under its income without it (the mirror), and kept on either item alone; the FY2020 10-K reserves Item 6, so FY2020's test
# runs on its statement of income's "Restructuring and other costs (income), net" ($99M), the line the earlier Item 6 notes summarize.
ITEMS = {}
for y in (2017, 2018):
    s = find(D[y], r"\([a]\) \|? ?Reflects \$[\d.]+ million of pre-tax charges for restructuring and other costs")
    amt = float(re.search(r"\$([\d.]+) million", s).group(1))
    ITEMS[y] = {"charges_m": amt, "gains_m": 0.0, "income_m": TABLE[y]["ni"][y], "eps": TABLE[y]["eps"][y], "source": SID[y],
                "net_charges_m": amt, "distorted": amt > TABLE[y]["ni"][y], "quote": s}
s19 = quote(D[2019], "(a)Reflects $334 million of pre-tax income from gains on sale of businesses, net of restructuring and other costs and "
                     "$184 million of pre-tax losses on the early extinguishment of debt.")
ITEMS[2019] = {"charges_m": 184.0, "gains_m": 334.0, "income_m": TABLE[2019]["ni"][2019], "eps": TABLE[2019]["eps"][2019],
               "source": SID[2019], "net_charges_m": -150.0, "distorted": False, "quote": s19}
r20, t_r20 = row(D[2020], r"Restructuring and other costs \(income\), net", STI)
ITEMS[2020] = {"charges_m": r20[0], "gains_m": 0.0, "income_m": TABLE[2020]["ni"][2020], "eps": TABLE[2020]["eps"][2020],
               "source": SID[2020], "net_charges_m": r20[0], "distorted": r20[0] > TABLE[2020]["ni"][2020],
               "quote": t_r20 + " (the statement of income; Item 6 reserved)"}
for y, t in ITEMS.items():
    ni = t["income_m"]
    assert not t["distorted"] and t["charges_m"] < ni and t["gains_m"] < ni - t["gains_m"] and abs(t["net_charges_m"]) < ni / 2, (y, t)
assert [ITEMS[y]["net_charges_m"] for y in ITEMS] == [298.0, 91.0, -150.0, 99.0], ITEMS
AP_GAIN = quote(D[2019], "The sale of this business resulted in a pre-tax gain of approximately $478 million, included in restructuring and "
                         "other (income) costs, net.")
assert 478.0 < ITEMS[2019]["income_m"] - 478.0
TABLES = [(SOURCES[SID[y]]["published"], SID[y], y) for y in TK]
assert [t[0] for t in TABLES] == sorted(t[0] for t in TABLES)

# ── the prints: each release's statement of income (three months; the year-ago column as the release shows it: from Q1 2018 the 2017
# quarters as restated for the pension accounting guidance, "immaterial impacts") and its revenue growth with the organic growth the
# release states (used as stated, raw organic_stated) and its currency and acquisition components ('slightly' is 0; a component the
# release does not name is 0) ──
SI = r"^(Condensed )?Consolidated Statement of Income"
COMP = {
    "Q4 2017": (["Revenue for the quarter grew 22% to $6.05 billion in 2017, versus $4.95 billion in 2016. Organic revenue growth was 8%; "
                 "acquisitions increased revenue by 11% and currency translation increased revenue by 3%."], 22, 3, 11, 8,
                "as reported, Patheon from August 29, 2017"),
    "Q1 2018": (["Revenue for the quarter grew 23% to $5.85 billion in 2018, versus $4.77 billion in 2017. Organic revenue growth was 7%; "
                 "acquisitions increased revenue by 12% and currency translation increased revenue by 4%."], 23, 4, 12, 7, "as reported"),
    "Q2 2018": (["Revenue for the quarter grew 22% to $6.08 billion in 2018, versus $4.99 billion in 2017. Organic revenue growth was 8%; "
                 "acquisitions increased revenue by 12% and currency translation increased revenue by 2%."], 22, 2, 12, 8, "as reported"),
    "Q3 2018": (["Revenue for the quarter grew 16% to $5.92 billion in 2018, versus $5.12 billion in 2017. Organic revenue growth was 10%; "
                 "acquisitions increased revenue by 7% and currency translation decreased revenue by 1%."], 16, -1, 7, 10, "as reported"),
    "Q4 2018": (["Revenue for the quarter grew 8% to $6.51 billion in 2018, versus $6.05 billion in 2017. Organic revenue growth was 8%; "
                 "acquisitions increased revenue by 1% and currency translation decreased revenue by 2%. The components of revenue growth "
                 "do not sum due to rounding."], 8, -2, 1, 8, "as reported"),
    "Q1 2019": (["Revenue for the quarter grew 5% to $6.12 billion in 2019, versus $5.85 billion in 2018. Organic revenue growth was 7%; "
                 "acquisitions increased revenue by 1% and currency translation decreased revenue by 3%."], 5, -3, 1, 7, "as reported"),
    "Q2 2019": (["Revenue for the quarter grew 4% to $6.32 billion in 2019, versus $6.08 billion in 2018. Organic revenue growth was 5%; "
                 "acquisitions increased revenue by 1% and currency translation decreased revenue by 2%."], 4, -2, 1, 5,
                "as reported; the release estimates the data center outage's effect on organic growth at about 1%"),
    "Q3 2019": (["Revenue for the quarter grew 6% to $6.27 billion in 2019, versus $5.92 billion in 2018. Organic revenue growth was 7% and "
                 "currency translation decreased revenue by 1%."], 6, -1, 0, 7, "as reported; no acquisition component named"),
    "Q4 2019": (["Revenue for the quarter grew 5% to $6.83 billion in 2019, versus $6.51 billion in 2018. Organic revenue growth was 5%; "
                 "acquisitions, net of a divestiture, increased revenue by 1% and currency translation decreased revenue by 1%."],
                5, -1, 1, 5, "as reported"),
    "Q1 2020": (["Revenue for the quarter grew 2% to $6.23 billion in 2020, versus $6.12 billion in 2019. Organic revenue growth was 2%; "
                 "acquisitions, net of a divestiture, increased revenue by 1% and currency translation decreased revenue by 1%."],
                2, -1, 1, 2, "as reported"),
    "Q2 2020": (["Revenue for the quarter grew 10% to $6.92 billion in 2020, versus $6.32 billion in 2019. Organic revenue growth was 11% "
                 "and currency translation decreased revenue by 1%.", "Generated approximately $1.3 billion of COVID-related revenue"],
                10, -1, 0, 11, "as reported; no acquisition component named"),
    "Q3 2020": (["Revenue for the quarter grew 36% to $8.52 billion in 2020, versus $6.27 billion in 2019. Organic revenue growth was 34%, "
                 "currency translation increased revenue by 1% and acquisitions increased revenue by 1%.",
                 "Generated $2.0 billion of COVID-19 related revenue in the quarter and returned the base business to growth."],
                36, 1, 1, 34, "as reported"),
    "Q4 2020": (["Revenue for the quarter grew 54% to $10.55 billion in 2020, versus $6.83 billion in 2019. Organic revenue growth was 51% "
                 "and currency translation increased revenue by 3%.",
                 "Achieved very strong growth in the fourth quarter, generating $3.2 billion of COVID-19 response revenue and accelerating "
                 "growth momentum in the base business."], 54, 3, 0, 51, "as reported; no acquisition component named"),
    "Q1 2021": (["Revenue for the quarter grew 59% to $9.91 billion in 2021, versus $6.23 billion in 2020. Organic revenue growth was 53%; "
                 "acquisitions increased revenue by 2% and currency translation increased revenue by 4%."], 59, 4, 2, 53,
                "as reported (the quarter had more days, ending April 3, 2021 against March 28, 2020)"),
    "Q2 2021": (["Revenue for the quarter grew 34% to $9.27 billion in 2021, versus $6.92 billion in 2020. Organic revenue growth was 28%; "
                 "acquisitions increased revenue by 2% and currency translation increased revenue by 5%1. Organic revenue growth from the "
                 "base business was 27%. COVID-19 response revenue was $1.9 billion."], 34, 5, 2, 28, "as reported"),
    "Q3 2021": (["Revenue for the quarter grew 9% to $9.33 billion in 2021, versus $8.52 billion in 2020. Organic revenue growth was 7%; "
                 "acquisitions increased revenue by 1% and currency translation increased revenue by 1%. Organic revenue growth from the "
                 "base business was 10%. COVID-19 response revenue was $2.05 billion."], 9, 1, 1, 7, "as reported"),
}
QS = list(REL)
assert list(COMP) == QS
PRINTS = []
for i, q in enumerate(QS):
    p = RP[q]
    sid = RSRC[q]
    qn, fy = int(q[1]), int(q[3:])
    nxt = (QS[i + 1] if i + 1 < len(QS) else "Q4 2021") + " print"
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
    assert abs(pct1(rv[1], rv[0]) - tot) <= 1.0, (q, pct1(rv[1], rv[0]), tot)
    pr_ = {"quarter": q, "fy": fy, "q": qn, "source": sid, "published": SOURCES[sid]["published"],
           "release_time": SOURCES[sid]["filed"], "release": SOURCES[sid]["published"], "raw": raw,
           "sales_b": round(rv[0] / 1000, 4), "sales_pct": pct1(rv[1], rv[0]), "organic_pct": org_st,
           "opm": m, "opm_bp": round((m - m0) * 100, 1), "ptm": t, "ptm_bp": round((t - t0) * 100, 1),
           "eps_q": ep[0], "eps_q_prior": ep[1], "eps_pct": pct1(ep[1], ep[0]), "diluted_shares_m": sh[0],
           "rows": [t_rv, t_oi, t_pt, t_ep, t_sh], "next_print": nxt,
           "organic_note": (f"organic {org_st:+g}% as the release states it ({basis}; currency {fx:+g}%, acquisitions {acq:+g}%)"
                            f" (the release: '{' '.join(qs)}')"),
           "note": f"GAAP figures as the release reports them ({eps_basis}), the year-ago quarter from its own column" + {
               "Q1 2018": "; the 2017 quarter as the release restates it for the pension accounting guidance ('immaterial impacts')",
               "Q2 2019": "; the quarter carries the gain on the sale of the Anatomical Pathology business, as published",
               "Q2 2020": "; the COVID-19 response revenue in, as published",
               "Q3 2020": "; the COVID-19 response revenue in, as published",
               "Q4 2020": "; the COVID-19 response revenue in, as published",
               "Q1 2021": "; the COVID-19 response revenue in, as published",
               "Q2 2021": "; the COVID-19 response revenue in, as published",
               "Q3 2021": "; the COVID-19 response revenue in, as published"}.get(q, "")}
    PRINTS.append(pr_)
P = {p["quarter"]: p for p in PRINTS}
assert [P[q]["organic_pct"] for q in QS] == [8, 7, 8, 10, 8, 7, 5, 7, 5, 2, 11, 34, 51, 53, 28, 7], [P[q]["organic_pct"] for q in QS]
assert [P[q]["eps_q"] for q in QS] == [1.31, 1.43, 1.85, 1.75, 2.22, 2.02, 2.77, 1.88, 2.49, 1.97, 2.90, 4.84, 6.24, 5.88, 4.61, 4.79], \
    [P[q]["eps_q"] for q in QS]

# a Q4 print's full-year actuals (the release's twelve-month statement): they extend the history until the 10-K (the rollover rule)
FYCOMP = {
    "Q4 2017": (["Revenue for the full year grew 14% to $20.92 billion in 2017, versus $18.27 billion in 2016. Organic revenue growth was "
                 "5%; acquisitions increased revenue by 9% and currency translation increased revenue slightly."], 14, 0, 9, 5,
                "as reported; 'slightly' is 0"),
    "Q4 2018": (["Revenue for the full year grew 16% to $24.36 billion in 2018, versus $20.92 billion in 2017. Organic revenue growth was "
                 "8%; acquisitions increased revenue by 7% and currency translation increased revenue by 1%."], 16, 1, 7, 8, "as reported"),
    "Q4 2019": (["Revenue for the full year grew 5% to $25.54 billion in 2019, versus $24.36 billion in 2018. Organic revenue growth was "
                 "6%; acquisitions, net of a divestiture, increased revenue by 1% and currency translation decreased revenue by 2%."],
                5, -2, 1, 6, "as reported"),
    "Q4 2020": (["Revenue for the full year grew 26% to $32.22 billion in 2020, versus $25.54 billion in 2019. Organic revenue growth was "
                 "25% and currency translation increased revenue by 1%."], 26, 1, 0, 25, "as reported; no acquisition component named"),
}
for q, fy in (("Q4 2017", 2017), ("Q4 2018", 2018), ("Q4 2019", 2019), ("Q4 2020", 2020)):
    p = RP[q]
    a = r"^Year Ended"
    stop = r"^Reconciliation of Adjusted"
    rv, t_rv = row(p, r"Revenues", a, stop=stop)
    oi, _ = row(p, r"Operating Income", a, stop=stop)
    pt, _ = row(p, r"Income (from Continuing Operations )?Before Income Taxes", a, stop=stop)
    tx, t_tx = row(p, r"(\(Provision for\) Benefit from|Benefit from \(Provision for\)|Provision for|Benefit from) Income Taxes( \([a-z]\))?",
                   a, stop=stop)
    k0 = next(k for k, ln in enumerate(lines(p)) if re.search(a, ln))
    k1 = next(k for k in range(k0, len(lines(p))) if re.search(stop, lines(p)[k]))
    if any(re.match(r"^Earnings per Share from Continuing Operations", ln) for ln in lines(p)[k0:k1]):
        ep, t_ep = row(p, r"Diluted", a, after=r"^Earnings per Share from Continuing Operations", stop=stop)
    else:                            # (Q4 2019, Q4 2020) no discontinued operations in either year: one EPS
        assert not [ln for ln in lines(p)[k0:k1] if "iscontinued" in ln], q
        ep, t_ep = row(p, r"Diluted", a, after=r"^Earnings per Share", stop=stop)
    sh, _ = row(p, r"Diluted", a, after=r"^Weighted Average Shares", stop=stop)
    ss, tot, fx, acq, org_st, basis = FYCOMP[q]
    qs = [quote(p, s) for s in ss]
    P[q]["fy_actual"] = {
        "fy": fy, "fy_label": f"FY{fy % 100:02d}", "eps_normalized": ep[0], "revenue_usd_b": round(rv[0] / 1000, 4),
        "diluted_shares_m": sh[0], "op_margin": round(oi[0] / rv[0] * 100, 2), "pretax_margin": round(pt[0] / rv[0] * 100, 2),
        "pretax_margin_note": f"FY{fy % 100:02d} income from continuing operations before income taxes on revenues, as reported "
                              f"({P[q]['source']})",
        "tax_rate": round(-tx[0] / pt[0], 4),
        "tax_note": f"FY{fy % 100:02d} provision for income taxes on income from continuing operations before income taxes",
        "sales_growth": pct1(rv[1], rv[0]), "organic_growth": org_st,
        "organic_note": f"organic {org_st:+g}% as the release states it ({basis}; currency {fx:+g}%, acquisitions {acq:+g}%): "
                        f"'{' '.join(qs)}'",
        "sales_note": "acquisitions in, as published",
        "normalization_note": f"FY{fy % 100:02d} ${ep[0]:.2f} from continuing operations, the {q} release's twelve-month statement (GAAP)",
        "rows": [t_rv, t_ep, t_tx]}
    assert tx[0] < 0, q
    assert P[q]["fy_actual"]["eps_normalized"] == TABLE[fy]["eps"][fy], (q, ep[0], TABLE[fy]["eps"][fy])   # the 10-K repeats it
    assert round(rv[0], 1) == TABLE[fy]["rev"][fy], (q, rv[0])
assert [P[q]["fy_actual"]["eps_normalized"] for q in ("Q4 2017", "Q4 2018", "Q4 2019", "Q4 2020")] == [5.60, 7.24, 9.17, 15.96]
TAXQ = quote(RP["Q4 2017"], "GAAP results include a one-time tax provision of $204 million associated with the recent enactment of tax reform "
                            "legislation in the U.S.")
assert 204.0 + ITEMS[2017]["charges_m"] < ITEMS[2017]["income_m"] / 2   # the Tax Act provision with the listed charges: under half

# ── the vintages ──
PUB = {sid: SOURCES[sid]["published"] for sid in SOURCES}
PUB.update({sid: old["sources"][sid]["published"] for sid in old["sources"]})
WHYQ, RFQ, RF2Q, CYCQ, ECOQ, PETQ, CLOUDQ = {}, {}, {}, {}, {}, {}, {}
for y in TK:
    p = D[y]
    WHYQ[y] = quote(p, "Our mission is to enable our customers to make the world healthier, cleaner and safer." if y < 2019 else
                       "Our Mission is to enable our customers to make the world healthier, cleaner and safer.")
    RFQ[y] = quote(p, "Demand for some of our products depends on capital spending policies of our customers and on government funding "
                      "policies.")
    if y == 2017:                     # (FY2017) the sentence runs across a page break: both halves quoted, joined
        RF2Q[y] = " ".join([quote(p, "Many factors, including public policy spending"),
                            quote(p, "priorities, available resources and product and economic cycles, have a significant effect on the "
                                     "capital spending policies of these entities.")])
    else:
        RF2Q[y] = quote(p, "Many factors, including public policy spending priorities, available resources and product and economic "
                           "cycles, have a significant effect on the capital spending policies of these entities.")
    j = joined(p).lower()
    if y < 2019:
        assert "cyclical" not in j, y
    else:                             # (FY2019 on) the new market risk factor: CYCLICAL from this 10-K (the HON, UPS, CB and NEM rule)
        CYCQ[y] = (quote(p, f"Our growth {'could' if y == 2019 else 'would'} suffer if the markets into which we sell our products and "
                            f"services decline, do not grow as anticipated or experience cyclicality."),
                   quote(p, "Certain of our businesses operate in industries that may experience periodic, cyclical downturns."))
        assert len(re.findall(r"cyclical", j)) == 2, y
    for w in ("streaming", "internet", "climate change", "greenhouse", "oil and gas", "reserves of oil", "fossil", "electric vehicle",
              "battery", "batteries", "crypto", "blockchain", "digital currenc", "digital asset"):
        assert w not in j, (y, w)
    assert ("online" in j) == (y == 2020), y
    ECOQ[y] = quote(p, "The company’s references to strategic growth investments generally refer to targeted spending for enhancing "
                       "commercial capabilities, including expansion of geographic sales reach and e-commerce platforms, marketing "
                       + {2017: "initiatives, focused research projects",
                          2018: "initiatives, expanded service and operational infrastructure, focused research projects",
                          2019: "initiatives, expanded service and operational infrastructure, focused research projects",
                          2020: "initiatives, expanded service and operational infrastructure, focused research and development projects"}[y]
                       + " and other expenditures to enhance the customer experience")
    assert len(re.findall(r"e-commerce", joined(p))) == 1, y
    PETQ[y] = quote(p, "Our primary commodity exposures are for fuel, petroleum-based resins and steel.")
    if y < 2020:
        CLOUDQ[y] = quote(p, "a North America-based provider of cloud-based platforms supporting scientific data management")
        assert len(re.findall(r"\bcloud", j)) == (2 if y < 2019 else 1), y
    else:
        assert not re.search(r"\bcloud", j), y
ONLINEQ = quote(D[2020], "We provide multiple programs at all career levels, from online learning for all colleagues through Thermo Fisher "
                         "University, to focused trainings for managers at various experience levels, to our Global Leadership Program for "
                         "executives.")
BUYQ = {2017: quote(D[2017], "There was no share repurchase activity for the company’s fourth quarter of 2017. On July 7, 2016, the Board of "
                             "Directors authorized the repurchase of up to $1.50 billion of the company’s common stock. At December 31, 2017, "
                             "$500 million was available for future repurchases of the company’s common stock under this authorization."),
        2018: quote(D[2018], "On September 7, 2018, the Board of Directors authorized the repurchase of up to $2.00 billion of the company’s "
                             "common stock. In January 2019, the company repurchased $750 million of the company's common stock under the "
                             "2018 authorization."),
        2019: quote(D[2019], "On November 8, 2019, the Board of Directors replaced the existing authorization to repurchase the company’s "
                             "common stock, of which $500 million was remaining, with a new authorization to repurchase up to $2.50 billion "
                             "of the company’s common stock. At February 26, 2020, authorization remained for $1.00 billion of future "
                             "repurchases of the company’s common stock."),
        2020: quote(D[2020], "On November 5, 2020, the Board of Directors replaced the existing authorization to repurchase the company’s "
                             "common stock, of which $1.00 billion was remaining, with a new authorization to repurchase up to $2.50 billion "
                             "of the company’s common stock. Early in the first quarter of 2021, the company repurchased $1.50 billion of "
                             "the company's common stock. At February 24, 2021, $1.00 billion was available for future repurchases of the "
                             "company’s common stock under this authorization.")}
ORGQ = {2017: (5.0, quote(D[2017], "Aside from the effects of acquisitions and currency translation, revenues increased $949 million (5%)")),
        2018: (8.0, quote(D[2018], "Aside from the effects of acquisitions and currency translation, revenues increased $1.74 billion (8%)")),
        2019: (6.0, quote(D[2019], "Aside from the effects of acquisitions/divestitures and currency translation, revenues increased $1.47 "
                                   "billion (6%)")),
        2020: (25.0, quote(D[2020], "Aside from the effects of acquisitions/divestitures and currency translation, revenues increased $6.47 "
                                    "billion (25%)"))}
COVIDQ = quote(D[2020], "Sales of products that address COVID-19 testing and treatment totaled $6.63 billion in 2020, and were offset in part "
                        "by lower revenues in the remainder of the business during the first half of 2020.")
SEGS = ("Life Sciences Solutions", "Analytical Instruments", "Specialty Diagnostics", "Laboratory Products and Services")


def groups(p):
    out = []
    for name in SEGS:
        v, _ = row(p, re.escape(name), r"^Overview of Results of Operations")
        out.append([name, round(v[0] / 1000, 4), pct1(v[1], v[0])])
    return out


def theme_note(y):
    return (f"no Thermo Fisher 10-K of FY2013-FY{y} names streaming, internet competition, climate change or oil and gas"
            + (f" (the FY2020 10-K's one 'online' is its colleagues' training: '{ONLINEQ}')" if y == 2020 else "")
            + f"; the FY{y} 10-K's one e-commerce is its own sales channel ('{ECOQ[y]}'), not the displacement of physical retail "
              f"ECOMMERCE is scoped to, and its petroleum a commodity it buys ('{PETQ[y]}'), not the reserves or refining "
              f"ENERGY_TRANSITION is scoped to (Thermo Fisher holds none)")


eps = {int(k): v for k, v in lv["eps_normalized"].items()}
eps_src = {int(k): v for k, v in lv["eps_sources"].items()}
rev = {int(k): v for k, v in lv["revenue_usd_b"].items()}
sh = {int(k): v for k, v in lv["diluted_shares_m"].items()}
sh_src = {}
for k in sh:                          # the earlier vintages' share sources, from their publication dates
    sh_src[k] = next(s for s in lv["sources"] if PUB[s] == lv["shares_published"][str(k)])
OOT = {**{int(k): v for k, v in old["one_off_tests"].items()}, **ITEMS}


def kept(k):
    t = OOT[k]
    if t["gains_m"] and t["charges_m"]:
        return (f"FY{k % 100:02d} kept: its listed ${t['gains_m']:.1f}M of pre-tax income from gains on sale of businesses, net of "
                f"restructuring and other costs, and ${t['charges_m']:.1f}M of pre-tax losses on the early extinguishment of debt (a net "
                f"${-t['net_charges_m']:.1f}M benefit) are under its ${t['income_m']:,.1f}M income from continuing operations, either way")
    if t["gains_m"]:
        return (f"FY{k % 100:02d} kept: its listed ${t['gains_m']:.1f}M of pre-tax income from gains on sale of businesses, net of "
                f"restructuring and other costs, is under its ${t['income_m'] - t['gains_m']:,.1f}M income from continuing operations "
                f"without it")
    what = ("restructuring and other costs on the statement of income (Item 6 reserved)" if k == 2020 else
            "pre-tax charges for restructuring and other costs")
    return (f"FY{k % 100:02d} kept: its listed ${t['charges_m']:.1f}M {what} {'is' if k == 2020 else 'are'} under its "
            f"${t['income_m']:,.1f}M {'net income' if k == 2020 else 'income from continuing operations'}"
            + (" (with the $204 million one-time tax reform provision the Q4 2017 release names, still under half)" if k == 2017 else ""))


VINT = []
for pubd, sid, y in TABLES:
    t = TABLE[y]
    p = D[y]
    for yy in t["eps"]:
        eps[yy], rev[yy], eps_src[yy] = t["eps"][yy], round(t["rev"][yy] / 1000, 4), sid
    for yy, v in ST[y]["sh"].items():
        sh[yy], sh_src[yy] = v, sid
    yrs = [yy for yy in sorted(eps) if yy > y - 10]
    s_ = ST[y]
    ocf, _ = row(p, r"Net cash provided by operating activities", r"^CONSOLIDATED STATEMENT OF CASH FLOWS")
    cap, _ = row(p, r"Purchases? of property, plant and equipment", r"^CONSOLIDATED STATEMENT OF CASH FLOWS")
    srcs = sorted({eps_src[k] for k in yrs} | {sh_src[k] for k in yrs} - {sid}, key=lambda s: int(s[2:]))
    cyc = y >= 2019
    v = {"published": pubd, "sources": [sid] + [s for s in srcs if s != sid],
         "company": "Thermo Fisher Scientific Inc.", "exchange": "NYSE",
         "business_line": lv["business_line"],
         "fiscal_year_ends": {str(k): f"{k}-12-31" for k in yrs},
         "eps_normalized": {str(k): eps[k] for k in yrs},
         "eps_published": {str(k): PUB[eps_src[k]] for k in yrs}, "eps_sources": {str(k): eps_src[k] for k in yrs},
         "eps_first_excluded": {},
         "normalization": "GAAP diluted EPS from continuing operations before the extraordinary item and the cumulative effect, each year "
                          "from the latest filing that reports it (the company's adjusted EPS also removes the recurring amortization of "
                          "acquisition-related intangible assets: the AVGO, PFE and V rule); "
                          + "; ".join(kept(k) for k in sorted(OOT) if k in yrs)
                          + "; each year from continuing operations as the latest filing that reports it restates it"
                          + ("; FY20 with the COVID-19 response revenue in, as published (operating results, not a listed item)"
                             if y == 2020 else "")
                          + ("; from the FY2020 10-K (Item 6 reserved) FY18-FY20 from its statement of income, the earlier years from "
                             "the FY2019 10-K" if y == 2020 else ""),
         "revenue_usd_b": {str(k): rev[k] for k in yrs},
         "diluted_shares_m": {str(k): sh[k] for k in yrs}, "shares_published": {str(k): PUB[sh_src[k]] for k in yrs},
         "fy_label": f"FY{y % 100:02d}",
         "prev_fy_op_margin": round(s_["oi"][y] / s_["rev"][y] * 100, 2),
         "prev_fy_op_margin_note": f"FY{y % 100:02d} operating income on revenues, as reported",
         "prev_fy_pretax_margin": round(s_["pt"][y] / s_["rev"][y] * 100, 2),
         "prev_fy_pretax_margin_note": f"FY{y % 100:02d} income from continuing operations before income taxes on revenues, as reported",
         "tax_rate": round(-s_["tx"][y] / s_["pt"][y], 4),
         "tax_note": f"FY{y % 100:02d} provision for income taxes on income from continuing operations before income taxes",
         "prev_fy_sales_growth": pct1(s_["rev"][y - 1], s_["rev"][y]), "sales_note": "acquisitions in, as published",
         "prev_fy_organic_growth": ORGQ[y][0],
         "prev_fy_organic_note": f"the FY{y} 10-K: '{ORGQ[y][1]}'" + (f" ('{COVIDQ}')" if y == 2020 else ""),
         "dividend_annual": {2017: 0.60, 2018: 0.68, 2019: 0.76, 2020: 0.88}[y],
         "dividend_note": "the rate in force is the latest dividend fact",
         "groups": groups(p),
         "groups_basis": f"{y} revenues by business segment",
         "kind": "CYCLICAL" if cyc else "DURABLE",
         "why": (f"'{WHYQ[y]}' The capital spending risk factor: '{RFQ[y]}' '{RF2Q[y]}'"
                 + (f"; the market risk factor, new in the FY2019 10-K: '{CYCQ[y][0]}' '{CYCQ[y][1]}' (CYCLICAL from this 10-K: it calls "
                    f"certain of its businesses' industries cyclical, the HON and UPS rule; label only)" if cyc else
                    " (the word 'cyclical' does not occur in this 10-K)")),
         "cloud_note": (f"the FY{y} 10-K names cloud only for a business Thermo Fisher acquired ('{CLOUDQ[y]}', Core Informatics, 2017): a "
                        f"provider of cloud software, not the on-premise hardware, storage or data-center business CLOUD is scoped to"
                        if y < 2020 else "the FY2020 10-K does not name cloud computing (the word 'cloud' does not occur in it)"),
         "theme_note": theme_note(y),
         "ev_note": (f"the FY{y} 10-K names no electric vehicle, battery or combustion-engine business (none of the words occurs in it), so "
                     f"EV, scoped to vehicle powertrains, parts and fuel retail, names nothing Thermo Fisher sells"),
         "crypto_note": (f"the FY{y} 10-K names no cryptocurrency, blockchain or digital currency (none of the words occurs in it), and "
                         f"CRYPTO is scoped to payments networks, banks, exchanges and remittance"),
         "ocf_b": round(ocf[0] / 1000, 3), "capex_b": round(-cap[0] / 1000, 3), "fcf_b": round((ocf[0] + cap[0]) / 1000, 3),
         "fcf_label": f"FY{y % 100:02d}", "cash_return_text": BUYQ[y].replace("’", "'"),
         "pe_window_start": "2000-01-02", "recast": False}
    assert v["sources"][0] == sid and len(set(v["sources"])) == len(v["sources"]), v["sources"]
    VINT.append(v)
assert [list(v["eps_normalized"]) for v in VINT][0] == [str(k) for k in range(2008, 2018)]
assert VINT[-1]["eps_normalized"] == {"2011": 2.66, "2012": 3.43, "2013": 3.50, "2014": 4.71, "2015": 4.93, "2016": 5.10, "2017": 5.60,
                                      "2018": 7.24, "2019": 9.17, "2020": 15.96}, VINT[-1]["eps_normalized"]
assert [v["kind"] for v in VINT] == ["DURABLE", "DURABLE", "CYCLICAL", "CYCLICAL"]

# ── dividends: each new rate from the filing that first states it, the Q1 10-Q (the releases give only the percentage increase: "increased
# our dividend by 12 percent", no filing of the range states the rate earlier; the OKE rule) ──
DIVQ = {2018: (0.17, r"Cash Dividends Declared per Common Share", None),
        2019: (0.19, r"Dividends declared \(\$0\.19 per share\)", None),
        2020: (0.22, r"Dividends declared \(\$0\.22 per share\)", None),
        2021: (0.26, r"Dividends declared \(\$0\.26 per share\)", None)}
DIVS = []
for y, (rate, lab, _) in DIVQ.items():
    p = QP[y]
    hit = next(ln for ln in lines(p) if re.match(lab, ln))
    CHECK.setdefault(p, []).append(hit)
    if y == 2018:
        assert cells(hit)[1:] == ["0.17", "0.15"], hit
    DIVS.append({"published": SOURCES[QSRC[y]]["published"], "source": QSRC[y], "quarterly": rate, "annual": round(rate * 4, 2),
                 "quote": hit})
assert [d["annual"] for d in DIVS] == [0.68, 0.76, 0.88, 1.04]

# ── guides. Every EPS guide is adjusted only, no field (as 2008-2017); the fiscal-year revenue guide in dollars with the growth the release
# states (the AXP rev_growth encoding; a point is a one-value range); the opening guides of 2018-2021 and the 2021 update of the Q1 2021
# release were given on the call, not filed, so unused (the MU rule). New (2020-2021): the next quarter's organic revenue growth range in
# a filed 8-K is method r2's first BASE input (q_rev_guide; the MMM 2018-2021 q_rev_guide_lc encoding), an estimate for a quarter just
# ended read as its guide until the print (the UPS pre-announcement rule); a fiscal-year organic growth figure with no dollar range is
# rev_growth alone (display unless no quarter guide applies); the 8-K of 2020-04-06 withdraws the 2020 guidance, which was given on the
# call and never filed, so nothing is voided (withdrawn, text) ──
G = []


def guide(fy, doc, p, sid, quotes, rev_growth=None, rev_usd_b=None, adj_eps=None, basis=None, q_guides=(), withdrawn=None):
    g = {"fy": fy, "published": SOURCES[sid]["published"], "source": sid, "doc": doc, "quote": " ".join(quote(p, s) for s in quotes)}
    if rev_usd_b is not None:
        g["rev_guide_usd_b"] = rev_usd_b
    if basis is not None:
        g["rev_basis"] = basis
    if rev_growth is not None:
        g["rev_growth"] = rev_growth
    if adj_eps is not None:
        g["eps_adj"] = adj_eps
        rng = f"${adj_eps[0]:.2f}" if adj_eps[0] == adj_eps[1] else f"${adj_eps[0]:.2f}-{adj_eps[1]:.2f}"
        g["adj_note"] = (f"adjusted EPS {rng} (excludes the amortization of acquisition-related intangible assets, which recurs): no field")
        g["adj_only_quote"] = find(p, r"Thermo Fisher(?: Scientific)? does not provide GAAP financial measures on a forward-looking "
                                      r"basis because[^.]*\.")
    if q_guides:
        g["q_rev_guide"] = [dict(quarter=qq, pct=pc, basis=b) for qq, pc, b in q_guides]
    if withdrawn:
        g["withdrawn"] = quote(p, withdrawn)
    G.append(g)


R = lambda q: (RP[q], RSRC[q])
U = lambda k: (UP[k], USRC[k])
guide(2018, "Q1 2018 release", *R("Q1 2018"), ["The company is raising its revenue guidance to a new range of $23.62 to $23.86 billion versus "
      "its previous guidance of $23.42 to $23.72 billion. This would result in 13 to 14% revenue growth over 2017. The company is raising its "
      "adjusted EPS guidance to a new range of $10.80 to $10.96, versus its previous guidance of $10.68 to $10.88, for 14 to 15% growth year "
      "over year."], [13, 14], [23.62, 23.86], [10.80, 10.96], "FY2017 as reported")
guide(2018, "Q2 2018 release", *R("Q2 2018"), ["The company is raising its revenue guidance to a new range of $23.68 to $23.86 billion versus "
      "its previous guidance of $23.62 to $23.86 billion. This would result in 13 to 14% revenue growth over 2017. The company is raising its "
      "adjusted EPS guidance to a new range of $10.89 to $11.01, versus its previous guidance of $10.80 to $10.96, for 15 to 16% growth year "
      "over year."], [13, 14], [23.68, 23.86], [10.89, 11.01], "FY2017 as reported")
guide(2018, "Q3 2018 release", *R("Q3 2018"), ["The company is raising its revenue guidance to a new range of $23.99 to $24.09 billion versus "
      "its previous guidance of $23.68 to $23.86 billion, for 15% growth over 2017. The company is also raising its adjusted EPS guidance to a "
      "new range of $11.00 to $11.06, versus its previous guidance of $10.89 to $11.01, for 16 to 17% growth year over year."],
      [15, 15], [23.99, 24.09], [11.00, 11.06], "FY2017 as reported")
guide(2019, "Q1 2019 release", *R("Q1 2019"), ["The company is raising its revenue guidance to a new range of $25.17 to $25.47 billion versus "
      "its previous guidance of $24.88 to $25.28 billion. This would result in 3 to 5% revenue growth over 2018. The company is raising its "
      "adjusted EPS guidance to a new range of $12.08 to $12.22, versus its previous guidance of $12.00 to $12.20, for 9 to 10% growth year "
      "over year."], [3, 5], [25.17, 25.47], [12.08, 12.22], "FY2018 as reported; Brammer Bio in from its close")
guide(2019, "Q2 2019 release", *R("Q2 2019"), ["The company is raising its revenue guidance to a new range of $25.30 to $25.50 billion versus "
      "its previous guidance of $25.17 to $25.47 billion. This would result in 4 to 5% revenue growth over 2018. The company is raising its "
      "adjusted EPS guidance to a new range of $12.16 to $12.26, versus its previous guidance of $12.08 to $12.22, for 9 to 10% growth year "
      "over year."], [4, 5], [25.30, 25.50], [12.16, 12.26], "FY2018 as reported; the Anatomical Pathology business sold in June 2019")
guide(2019, "Q3 2019 release", *R("Q3 2019"), ["The company is raising its revenue guidance to a new range of $25.34 to $25.50 billion versus "
      "its previous guidance of 25.30 to $25.50 billion. This would result in 4 to 5% revenue growth over 2018. The company is also raising "
      "its adjusted EPS guidance to a new range of $12.28 to $12.34, versus its previous guidance of $12.16 to $12.26, for 10 to 11% growth "
      "year over year."], [4, 5], [25.34, 25.50], [12.28, 12.34], "FY2018 as reported")
guide(2020, "8-K of 2020-04-06", *U("2020-04-06"), ["For the first quarter ended March 28, 2020, Thermo Fisher estimates that both reported "
      "and organic revenue growth1 will be in the range of 1 to 2%."],
      q_guides=[("Q1 2020", [1, 2], "reported and organic, an estimate for the quarter just ended")],
      withdrawn="Thermo Fisher Scientific Inc. (NYSE: TMO), the world leader in serving science, today announced that, due to the evolving "
                "COVID-19 pandemic and related customer impact, it is withdrawing 2020 annual guidance, which was provided on January 30, "
                "2020.")
guide(2020, "Q1 2020 release", *R("Q1 2020"), ["Thermo Fisher announced on April 6, 2020, that it withdrew its 2020 annual guidance due to "
      "the evolving COVID-19 pandemic and related customer impact."],
      withdrawn="Thermo Fisher announced on April 6, 2020, that it withdrew its 2020 annual guidance due to the evolving COVID-19 pandemic "
                "and related customer impact.")
guide(2020, "8-K of 2020-05-13", *U("2020-05-13"), ["the Company has updated its expected range for second quarter organic revenue1 growth to "
      "between flat and negative 10%, compared to the original range of flat and negative 15% that the Company provided on April 22, 2020 "
      "when announcing first quarter 2020 results."], q_guides=[("Q2 2020", [-10, 0], "organic")])
guide(2020, "8-K of 2020-07-06", *U("2020-07-06"), ["Thermo Fisher Scientific Inc. (NYSE: TMO), the world leader in serving science, today "
      "announced that, based on currently available information, it estimates that both reported and organic revenue1 growth will be "
      "approximately 10% for the second quarter ended June 27, 2020."],
      q_guides=[("Q2 2020", [10, 10], "reported and organic, an estimate for the quarter just ended")])
guide(2020, "8-K of 2020-09-10", *U("2020-09-10"), ["This update will include expected third quarter organic revenue1 growth of 24%, compared "
      "to the original expected third quarter organic revenue growth of 15% that Thermo Fisher provided on July 22, 2020, when it announced "
      "its second quarter 2020 results. Additionally, Mr. Williamson will communicate that the Company’s initial estimate of fourth quarter "
      "organic revenue growth is a range of 13% to 27% and its full year 2020 organic revenue growth is expected to be in the range of 13% "
      "to 16%."], rev_growth=[13, 16], basis="FY2019 as reported (organic growth; no dollar range)",
      q_guides=[("Q3 2020", [24, 24], "organic"), ("Q4 2020", [13, 27], "organic")])
guide(2020, "8-K of 2020-12-01", *U("2020-12-01"), ["This update will include expected fourth quarter organic revenue1 growth of 40%, compared to "
      "the original expected fourth quarter organic revenue growth of 29% that the Company provided on October 21, 2020, when it announced "
      "its third quarter 2020 results, which would translate to full year 2020 organic revenue growth of approximately 22%.",
      "Additionally, Mr. Casper will communicate expected full year 2020 adjusted earnings per share (“EPS”)2 of $19.17, which would represent "
      "55% adjusted EPS growth over 2019, compared to the original expected year-over-year adjusted EPS growth of 48% that the Company "
      "provided on October 21, 2020."], rev_growth=[22, 22], adj_eps=[19.17, 19.17],
      basis="FY2019 as reported (organic growth; no dollar range)", q_guides=[("Q4 2020", [40, 40], "organic")])
guide(2020, "8-K of 2021-01-11", *U("2021-01-11"), ["Based on currently available information, the Company now expects fourth quarter reported "
      "and organic revenue1 growth of approximately 50%, compared to the expected fourth quarter organic revenue growth of 40% that the "
      "Company provided on December 1, 2020, when Mr. Casper participated in a virtual fireside chat at the Evercore ISI HealthCONx "
      "Conference. This would translate to full year 2020 reported and organic revenue growth of approximately 25%, compared to the expected "
      "full year 2020 organic revenue growth of approximately 22% that the Company also provided on December 1, 2020."],
      rev_growth=[25, 25], basis="FY2019 as reported (reported and organic growth; no dollar range)",
      q_guides=[("Q4 2020", [50, 50], "reported and organic, an estimate for the quarter just ended")])
guide(2021, "Q2 2021 release", *R("Q2 2021"), ["Thermo Fisher is raising its 2021 revenue and earnings guidance. The company is raising its "
      "revenue guidance by $300 million to $35.90 billion; this would result in 11% revenue growth over 2020. The company is raising its "
      "adjusted EPS guidance by $0.10 to $22.07, which would represent 13% growth year over year."], [11, 11], [35.90, 35.90],
      [22.07, 22.07], "FY2020 as reported (a point); the pending PPD acquisition out")
guide(2021, "Q3 2021 release", *R("Q3 2021"), ["Thermo Fisher is raising its 2021 revenue and earnings guidance. The company is raising its "
      "revenue guidance by $1.2 billion to $37.1 billion; this would result in 15% revenue growth over 2020. The company is raising its "
      "adjusted EPS guidance by $1.30 to $23.37, which would represent 20% growth year over year."], [15, 15], [37.1, 37.1],
      [23.37, 23.37], "FY2020 as reported (a point); the pending PPD acquisition out")
guide(2022, "8-K of 2021-09-17", *U("2021-09-17"), ["At the Investor Meeting, among other topics, Stephen Williamson, Senior Vice President and "
      "Chief Financial Officer, will provide the Company’s expectations for future financial performance based on currently available "
      "information, including expected 2022 revenue of $40.3 billion and adjusted EPS of $21.16."], rev_usd_b=[40.3, 40.3],
      adj_eps=[21.16, 21.16], basis="no growth stated (a point in dollars; the pending PPD acquisition out)")
CALLQ = {"Q4 2017": quote(RP["Q4 2017"], "The company will provide 2018 financial guidance on its earnings conference call this morning at "
                                         "8:30 a.m. Eastern time."),
         "Q4 2018": quote(RP["Q4 2018"], "The company will provide 2019 financial guidance on its earnings conference call this morning at "
                                         "8:30 a.m. Eastern time."),
         "Q4 2019": quote(RP["Q4 2019"], "The company will provide 2020 financial guidance during its earnings conference call this morning "
                                         "at 8:30 a.m. Eastern time."),
         "Q4 2020": quote(RP["Q4 2020"], "The company will provide 2021 financial guidance during its earnings conference call this morning "
                                         "at 8:30 a.m. Eastern time."),
         "Q1 2021": quote(RP["Q1 2021"], "The company will provide updates on its 2021 financial guidance during its earnings conference call "
                                         "this morning at 8:30 a.m. Eastern time.")}
for q in ("Q2 2020", "Q3 2020"):     # no guide paragraph: the next quarter's estimate was given on the call (the later 8-Ks name it)
    assert not [ln for ln in lines(RP[q]) if re.search(r"[Gg]uidance (Update|for)|^20\d\d Guidance", ln)], q
quote(RP["Q3 2021"], "Thermo Fisher Scientific Inc. (NYSE: TMO)")
assert not [v for v in chart.get("events", {}).get("splits", {}).values()
            if dt.datetime.fromtimestamp(v["date"] + off, dt.timezone.utc).date().isoformat() > "1997-01-01"], "a split after 1996"

# ── assemble, asserting every earlier fact is unchanged ──
for s in SOURCES.values():
    assert START <= s["published"] <= CUT
f["sources"].update(SOURCES)
f["history_vintages"] += VINT
f["prints"] += PRINTS
G.sort(key=lambda g: g["published"])     # (the FY2022 point of 2021-09-17 sits between the Q2 and Q3 2021 releases)
f["guides"] += G
f["dividends"] += DIVS
f["one_off_tests"].update({str(k): v for k, v in ITEMS.items()})
f["one_off_tests"]["2019"]["gain_note"] = (f"the FY2019 10-K: '{AP_GAIN}' (the gross gain against $3,218M of income from continuing "
                                           f"operations without it, pre-tax against after-tax: kept either way)")
f["one_off_tests"]["2017"]["tax_note"] = f"the Q4 2017 release: '{TAXQ}' (with the listed charges, $502M against $2,228M: kept)"
f["_doc"] = old["_doc"].replace("gen_tmo_1417.py (2014-2017)", "gen_tmo_1417.py (2014-2017) and gen_tmo_1821.py (2018-2021)").replace(
    "for the 2008-2017 retrospective", "for the 2008-2021 retrospective")
assert f["_doc"] != old["_doc"] and "2008-2021" in f["_doc"], f["_doc"][:300]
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
ck = A.checklist or os.path.join(SP, "checklist_tmo_1821.json")
with open(ck, "w", encoding="utf-8") as fh:
    json.dump(CHECK, fh, ensure_ascii=False, indent=1)
print(f"{out}: +{len(SOURCES)} sources, +{len(VINT)} vintages, +{len(PRINTS)} prints, +{len(G)} guides, +{len(DIVS)} dividends; "
      f"checklist {sum(len(v) for v in CHECK.values())} strings -> {ck}")
for v in VINT:
    print(f"  vintage {v['published']} {v['sources'][0]}: EPS {v['eps_normalized']} shares {v['diluted_shares_m']} tax {v['tax_rate']} "
          f"opm {v['prev_fy_op_margin']} groups {v['groups']}")
for p in PRINTS:
    print(f"  {p['quarter']} {p['published']} {p['release_time'][-30:]}: rev {p['sales_pct']:+.1f}% org {p['organic_pct']:+g} "
          f"eps {p['eps_q']} ({p['eps_pct']:+.1f}%) opm {p['opm_bp']:+.0f}bp ptm {p['ptm_bp']:+.0f}bp sh {p['diluted_shares_m']}")
for g in G:
    print(f"  guide FY{g['fy']} {g['published']} {g['doc']}: {g.get('rev_growth')} {g.get('rev_guide_usd_b')} {g.get('q_rev_guide')} "
          f"{'withdrawn' if 'withdrawn' in g else ''}")
