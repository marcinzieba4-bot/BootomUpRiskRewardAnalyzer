#!/usr/bin/env python3
"""Extend retro/facts/WM.json with 2018-2021 (filings accepted 2017-12-01 to 2021-12-31), asserting that every earlier fact is unchanged.

Same discipline as gen_wm.py, gen_wm_1013.py and gen_wm_1417.py: each raw figure is read from its own labelled row of a named table
(the row text is kept in the fact and written to the verbatim checklist), every rate, margin and change is computed, and every quote is
asserted present in its own filing word for word. Only filings accepted on or before 2021-12-31 are read. The downloads (keep them
outside the repo, e.g. the session scratchpad):

    python3 retro/tools/edgar.py index 823768 <dir>
    python3 retro/tools/edgar.py fetch 823768 <dir> --from 2017-12-01 --to 2021-12-31 --forms 8-K 8-K/A 10-K 10-K/A 10-Q

    python3 -I retro/generators/wm/gen_wm_1821.py --filings <dir> [--facts-in <2008-2017 sheet>] [--out retro/facts/WM.json]
    python3 -I retro/tools/verbatim.py <dir>/checklist_wm_1821.json

--facts-in is the 2008-2017 sheet gen_wm.py, gen_wm_1013.py and gen_wm_1417.py write (default: retro/facts/WM.json, which must then
hold 2008-2017 only). What the batch reads and decides is in retro/README.md, "WM 2018-2021".
"""
import argparse
import copy
import datetime as dt
import glob
import json
import math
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
CIK = 823768
ROWS = {r[3]: r for r in json.load(open(os.path.join(SP, "allrows.json")))}
chart = retro_tool.chart("WM")
off = chart["meta"]["gmtoffset"]
TDAYS = sorted({dt.datetime.fromtimestamp(t + off, dt.timezone.utc).date().isoformat()
                for t, c in zip(chart["timestamp"], chart["indicators"]["quote"][0]["close"]) if c is not None})
old = json.load(open(A.facts_in or os.path.join(REPO, "retro", "facts", "WM.json"), encoding="utf-8"))
assert all(s["published"] <= "2017-12-31" for s in old["sources"].values()), "--facts-in must be the 2008-2017 sheet"
f = copy.deepcopy(old)
CHECK = {}
TEXT = {}
norm = lambda s: re.sub(r"\s+", " ", s).strip()
ZW = "​"          # the FY2019 and FY2020 10-Ks' tables carry zero-width spaces in empty cells: dropped when a row is parsed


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


NUMCELL = re.compile(r"^\(?-?\$?[\d,]+(\.\d+)?%?\)?%?$|^[—–-]$")
MARK = re.compile(r"^\([a-z]\)$")


def cells_of(line):
    """A row's cells: zero-width spaces and empty cells dropped, footnote marks ('(b)') skipped, and a negative percentage split over
    two cells ('(9.8 | )%') joined."""
    cs = [c.replace(ZW, "").strip() for c in line.split("|")]
    out = cs[:1]
    for c in cs[1:]:
        if not c or MARK.match(c):
            continue
        if c in (")%", ")") and out and out[-1].startswith("(") and not out[-1].endswith(")"):
            out[-1] += ")"
            continue
        out.append(c)
    return out


def row(p, label, anchor=None, after=None, n=None, nth=0):
    """The nth row (from 0) of a converted HTML filing whose first cell matches `label`, at or after the first line matching `anchor`
    (and then `after`), whose other cells are numbers; returns (numbers, the row's text). The row goes to the checklist."""
    ls = lines(p)
    i = 0
    for a in [x for x in (anchor, after) if x]:
        i = next(k for k in range(i, len(ls)) if re.search(a, ls[k]))
    seen = 0
    for k in range(i, len(ls)):
        cells = cells_of(ls[k])
        if re.fullmatch(label, cells[0]) and len(cells) > 1 and all(NUMCELL.match(c) for c in cells[1:]):
            vals = [num(c) for c in cells[1:]]
            if n is None or len(vals) == n:
                if seen == nth:
                    CHECK.setdefault(p, []).append(ls[k])
                    return vals, ls[k]
                seen += 1
    raise AssertionError((os.path.basename(p), label, anchor, after))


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
url = lambda acc: f"https://www.sec.gov/Archives/edgar/data/{CIK}/{acc.replace('-', '')}/{acc}.txt"


def src(sid, acc, title, supports):
    day, when = pub(acc)
    assert sid not in old["sources"]
    SOURCES[sid] = {"published": day, "filed": when, "title": title, "url": url(acc), "supports": supports}
    return sid


pct1 = lambda a, b: round((b / a - 1) * 100, 1) + 0.0
g1 = lambda a, b: round((b / a - 1) * 100 + 0.0, 1)
half_up1 = lambda x: math.floor(round(x * 10, 9) + 0.5) / 10

# ── the filings ──────────────────────────────────────────────────────────────────────────────────────────────────────────────────
REL = {"Q4 2017": "0001104659-18-009929", "Q1 2018": "0001104659-18-025414", "Q2 2018": "0001104659-18-046829",
       "Q3 2018": "0001104659-18-063810", "Q4 2018": "0001104659-19-008371", "Q1 2019": "0001104659-19-023570",
       "Q2 2019": "0001104659-19-041717", "Q3 2019": "0001104659-19-055694", "Q4 2019": "0001104659-20-019707",
       "Q1 2020": "0001104659-20-057187", "Q2 2020": "0001104659-20-088121", "Q3 2020": "0001104659-20-120261",
       "Q4 2020": "0001104659-21-025021", "Q1 2021": "0001104659-21-055173", "Q2 2021": "0001104659-21-096087",
       "Q3 2021": "0001104659-21-129759"}
TENK = {"F2017": "0001558370-18-000716", "F2018": "0001558370-19-000662", "F2019": "0001558370-20-000762",
        "F2020": "0001558370-21-001348"}
TENQ_Q1_2018 = "0001558370-18-003147"      # the Q1 2018 10-Q: the collection and disposal yield's amount the release does not print
R = {q: path(a, "EX-99.1__*.rows.txt") for q, a in REL.items()}
D = {k: path(a, "10-K__*.rows.txt") for k, a in TENK.items()}
Q18 = path(TENQ_Q1_2018, "10-Q__*.rows.txt")
# the source ids, in order of publication (WM61 on; WM1-WM60 are the 2008-2017 sheet's)
SID = {}
n = 61
for key, acc in sorted(list(REL.items()) + list(TENK.items()) + [("10-Q Q1 2018", TENQ_Q1_2018)], key=lambda kv: ROWS[kv[1]][1]):
    SID[key] = f"WM{n}"
    n += 1
for k in TENK:
    fy = int(k[1:])
    src(SID[k], TENK[k], f"Waste Management FY{fy} 10-K", f"history vintage FY{fy} (" + (
        "Item 6: operating revenues and diluted EPS" if fy < 2020 else "no Item 6 table: operating revenues and diluted EPS for "
        "2018-2020 from the statements of operations") + "; the earnings per share note: diluted shares; the statements: margins, tax "
        "rate, cash flows; MD&A: revenues by line of business); the 'why'; the dividend the Board expects")
src(SID["10-Q Q1 2018"], TENQ_Q1_2018, "Waste Management Q1 2018 10-Q", "Q1 2018: the collection and disposal yield's amount ($68M) "
    "and its total company base (the year-ago revenues less divestitures), which the Q1 2018 release prints only as percentages")
I6 = r"^Statement of Operations Data:"
SOO = r"(?i)^CONSOLIDATED STATEMENTS OF OPERATIONS$"

# ── the 10-K vintages: Item 6 (five years of operating revenues and GAAP diluted EPS; the FY2020 10-K has no Item 6 table, so its
# three statement years), the EPS note (three years of diluted shares) ──
ITEM6 = {}
for k in TENK:
    fy = int(k[1:])
    if fy < 2020:
        rv, _ = row(D[k], r"Operating revenues", I6, n=5)
        ep, _ = row(D[k], r"Diluted earnings per common share", I6, n=5)
        yrs = range(fy, fy - 5, -1)
    else:
        quote(D[k], "The statement of operations data for the years ended December 31, 2020, 2019 and 2018, and the balance sheet data as "
              "of December 31, 2020 and 2019, are presented in the Consolidated Financial Statements included in Part II, Item 8.")
        rv, _ = row(D[k], r"Operating revenues", SOO, n=3)
        ep, _ = row(D[k], r"Diluted earnings per common share", SOO, n=3)
        yrs = range(fy, fy - 3, -1)
    sh, _ = row(D[k], r"(Weighted average )?[Dd]iluted common shares outstanding", r"^Weighted average basic common shares outstanding \|",
                n=3)
    ITEM6[fy] = {"rev": dict(zip(yrs, rv)), "eps": dict(zip(yrs, ep)), "sh": dict(zip(range(fy, fy - 3, -1), sh))}
assert ITEM6[2017]["eps"] == {2017: 4.41, 2016: 2.65, 2015: 1.65, 2014: 2.79, 2013: 0.21}, ITEM6[2017]["eps"]
assert ITEM6[2020]["eps"] == {2020: 3.52, 2019: 3.91, 2018: 4.45}, ITEM6[2020]["eps"]
# every year the 2008-2017 vintages hold agrees with the later 10-Ks (no restatement of revenues or shares in 2018-2021: ASC 606 was
# adopted in 2018 without restating 2017, a seam as published)
v16 = old["history_vintages"][-1]
for fy in ITEM6:
    for y, r in ITEM6[fy]["rev"].items():
        if str(y) in v16["revenue_usd_b"]:
            assert round(r / 1000, 6) == v16["revenue_usd_b"][str(y)], (fy, y, r)
    for y, s_ in ITEM6[fy]["sh"].items():
        if str(y) in v16["diluted_shares_m"]:
            assert s_ == v16["diluted_shares_m"][str(y)], (fy, y, s_)
    for y, e in ITEM6[fy]["eps"].items():
        if y <= 2016:          # the GAAP figures the 2014-2017 batch read from the same Item 6 rows
            assert e == {2012: 1.76, 2013: 0.21, 2014: 2.79, 2015: 1.65, 2016: 2.65}[y], (fy, y, e)
for fy in (2018, 2019, 2020):   # each later 10-K repeats the earlier years as first reported
    for y in ITEM6[fy]["eps"]:
        if y in ITEM6[fy - 1]["eps"]:
            assert ITEM6[fy]["eps"][y] == ITEM6[fy - 1]["eps"][y] and ITEM6[fy]["rev"][y] == ITEM6[fy - 1]["rev"][y], (fy, y)

# ── the company's full-year EPS excluding only one-offs ('Adjusted Net Income and Diluted EPS', from the Q4 2018 release 'As adjusted
# amounts'; the ACN rule): FY2017-FY2020 from each Q4 release; each adjustment a listed item (the PEP 2008 core rule: no standing line
# removing a recurring cost). Two readings, decided here (retro/README.md, "WM 2018-2021"): FY2017's 'Tax benefits related to equity-based
# compensation' is the first year of ASU 2016-09's excess tax benefits, adjusted in 2017 only (the 2018-2020 reconciliations carry no such
# line), so it is a listed item, not a standing line; the 'Enterprise resource planning system related costs' of 2019-2020 are the
# implementation costs of one system, read as a project's one-off, like the Advanced Disposal acquisition-related costs (the Oakleaf
# reading of 2011) ──
ADJ = {}
ADJ_ROWS = {}
YQ4_17 = r"^Year Ended December 31, 2017 \| Year Ended December 31, 2016$"
a, ta = row(R["Q4 2017"], r"Adjusted Net Income and Diluted EPS( \(e\))?", YQ4_17)
g, tg = row(R["Q4 2017"], r"Net Income and Diluted EPS, as reported", YQ4_17)
assert (a[1], g[1]) == (3.22, 4.41) and g[1] == ITEM6[2017]["eps"][2017], (a, g)
ADJ[2017], ADJ_ROWS[2017] = a[1], [ta, tg]
for q, fy, want, gaap in (("Q4 2018", 2018, 4.20, 4.45), ("Q4 2019", 2019, 4.40, 3.91), ("Q4 2020", 2020, 4.03, 3.52)):
    anc = rf"^Year Ended December 31, {fy}$"
    a, ta = row(R[q], r"As adjusted amounts", anc)
    g, tg = row(R[q], r"As reported amounts", anc)
    assert (a[-1], g[-1]) == (want, gaap) and g[-1] == ITEM6[fy]["eps"][fy], (q, a, g)
    ADJ[fy], ADJ_ROWS[fy] = a[-1], [ta, tg]
ADJ_ITEMS = {2017: (YQ4_17, [r"Impact of Tax Cuts and Jobs Act", r"Expense from divestitures, asset impairments and unusual items and "
                             r"restructuring, net \(c\)", r"Tax benefits related to equity-based compensation \(d\)",
                             r"Withdrawal from a multiemployer pension plan", r"Loss on early extinguishment of debt"]),
             2018: (r"^Year Ended December 31, 2018$", [
                 r"Gain from divestitures, asset impairments and unusual items, net", r"Tax benefits related to income tax audit settlements",
                 r"Benefit primarily related to favorable adjustments from changes in state tax law and impact of Tax Cuts and Jobs Act",
                 r"Tax benefits related to adjustment to deferred taxes", r"Charges related to multiemployer pension plans", r"Restructuring"]),
             2019: (r"^Year Ended December 31, 2019$", [
                 r"Loss on early extinguishment of debt", r"Impairment of an investment and other", r"Advanced Disposal acquisition-related costs",
                 r"Loss from divestitures, asset impairments and unusual items, net", r"Enterprise resource planning system related costs",
                 r"Restructuring"]),
             2020: (r"^Year Ended December 31, 2020$", [
                 r"Advanced Disposal acquisition-related costs", r"Loss on extinguishment of debt",
                 r"\(Gain\) loss from divestitures, asset impairments and unusual items, net", r"Enterprise resource planning system related costs",
                 r"Restructuring"])}
for fy, (anc, labs) in ADJ_ITEMS.items():
    for lab in labs:
        row(R[f"Q4 {fy}"], lab, anc)
l_end = lambda l: l.startswith("As adjusted amounts")
# the equity-based compensation line is FY2017's only: no 2018-2020 reconciliation adjusts excess tax benefits (asserted)
for fy in (2018, 2019, 2020):
    ls = lines(R[f"Q4 {fy}"])
    i = next(k for k, l in enumerate(ls) if re.match(rf"^Year Ended December 31, {fy}$", l))
    j = next(k for k in range(i, len(ls)) if l_end(ls[k]))
    assert not [l for l in ls[i:j] if "equity-based compensation" in l], fy
ADJ_TEXT = {2017: "FY2017 $3.22, GAAP $4.41, without the impact of the Tax Cuts and Jobs Act ($529M of tax benefit), tax benefits related "
                  "to equity-based compensation (ASU 2016-09's first year, adjusted in 2017 only), expense from divestitures, asset "
                  "impairments and unusual items and restructuring, a withdrawal from a multiemployer pension plan and the loss on early "
                  "extinguishment of debt, the Q4 2017 release",
            2018: "FY2018 $4.20, GAAP $4.45, without gains from divestitures, asset impairments and unusual items, tax benefits from audit "
                  "settlements, state tax law changes, the Tax Cuts and Jobs Act and deferred tax adjustments, multiemployer pension "
                  "charges and restructuring, the Q4 2018 release",
            2019: "FY2019 $4.40, GAAP $3.91, without the loss on early extinguishment of debt, the impairment of an investment, Advanced "
                  "Disposal acquisition-related costs, the loss from divestitures, asset impairments and unusual items, enterprise "
                  "resource planning system related costs (one system's implementation, read as a project's one-off) and restructuring, the "
                  "Q4 2019 release",
            2020: "FY2020 $4.03, GAAP $3.52, without Advanced Disposal acquisition-related costs, the loss on extinguishment of debt, "
                  "divestitures, asset impairments and unusual items, enterprise resource planning system related costs and "
                  "restructuring, the Q4 2020 release"}
# the earlier years' texts, as the FY2016 vintage states them, one per year
_inner = re.search(r"'Adjusted net income and diluted EPS': (.*?); the ACN rule\)", v16["normalization"]).group(1)
OLD_TEXT = dict((int(t[2:6]), t) for t in re.split(r"; (?=FY20\d\d \$)", _inner))
assert sorted(OLD_TEXT) == list(range(2007, 2017)), sorted(OLD_TEXT)


def normalization(last, first):
    texts = {**OLD_TEXT, **ADJ_TEXT}
    adj = "; ".join(texts[y] for y in sorted(texts) if first <= y <= last)
    return ("diluted EPS before accounting changes, each year from the latest filing that reports it, at the company's figure excluding "
            "only one-offs where a filing on the same basis prints the year ('Net income and Diluted EPS, as adjusted', from the Q4 2013 "
            "release 'Adjusted net income and diluted EPS'" + (", from the Q4 2018 release 'As adjusted amounts'" if last >= 2018 else "")
            + ": " + adj + "; the ACN rule)"
            "; the ten fiscal years to the latest one")


def vintage_stats(k):
    rv, _ = row(D[k], r"(Total )?[Oo]perating revenues", SOO, n=3)
    oi, _ = row(D[k], r"Income from operations", SOO, n=3)
    pti, _ = row(D[k], r"Income before income taxes", SOO, n=3)
    tax, _ = row(D[k], r"(Provision for income taxes|Income tax expense( \(benefit\))?)", SOO, n=3)
    cfa = r"(?i)^CONSOLIDATED STATEMENTS OF CASH FLOWS$"
    cfo, _ = row(D[k], r"Net cash provided by operating activities", cfa, n=3)
    cx, _ = row(D[k], r"Capital expenditures", cfa, n=3)
    rp, _ = row(D[k], r"Common stock repurchases?( program)?", cfa, n=3)
    assert rv[0] == ITEM6[int(k[1:])]["rev"][int(k[1:])], k
    return {"rev": rv, "oi": oi, "pti": pti, "tax": tax, "cfo": cfo, "capex": [abs(x) for x in cx], "repurchase": [abs(x) for x in rp]}


def groups(k):
    """Gross revenues by line of business (MD&A's table of 'The mix of operating revenues from our major lines of business';
    intercompany eliminations left out), the last year and the one before."""
    ls = lines(D[k])
    i = next(j for j, l in enumerate(ls) if "The mix of operating revenues from our major lines of business" in l)
    i = next(j for j in range(i, len(ls)) if re.match(r"^Total [Cc]ollection \|", ls[j]))
    out = []
    for l in ls[i:]:
        cells = cells_of(l)
        cells[0] = re.sub(r" \([a-z]\)$", "", cells[0])          # footnote marks ('Other (a)')
        if cells[0] in ("Intercompany", "Total"):
            break
        v = [num(c) for c in cells[1:]]
        assert len(v) == 3, l
        CHECK.setdefault(D[k], []).append(l)
        out.append(["Collection" if cells[0].lower() == "total collection" else cells[0], round(v[0] / 1000, 3), pct1(v[1], v[0])])
    assert [g[0] for g in out] == ["Collection", "Landfill", "Transfer", "Recycling", "Other"], (k, out)
    return out


LEAD = "We are North America’s leading provider of comprehensive waste management environmental services"
WEAK = {"F2017": ["A weak economy generally results in decreased consumer spending and decreases in volumes of waste generated, which "
                  "decreases our revenues."],
        "F2018": ["A weak economy generally results in decreased consumer spending and decreases in volumes of waste generated, which "
                  "negatively impacts the ability to grow through new business or service upgrades, and may result in customer turnover "
                  "and reduction in customers’ waste service needs."],
        # the FY2020 10-K's sentence runs over a page break ('24 Table of Contents'): its two parts, quoted apart
        "F2020": ["A weak economy generally results in", "decreased consumer spending and decreases in volumes of waste generated, which "
                  "negatively impacts the ability to grow through new business or service upgrades, and may result in customer turnover "
                  "and reduction in customers’ waste service needs."]}
WEAK["F2019"] = WEAK["F2018"]
# ENERGY_TRANSITION (live 2015-12-12, scoped to oil, gas and coal reserves and refining): the FY2017 10-K still says Waste Management
# holds interests in oil and gas producing properties (the NEE rule, as in 2014-2017: on the watch list, text only). In 2017 it sold
# certain of them, and no 10-K from FY2018 says it holds any (asserted), so from the FY2018 10-K the theme is out of scope, the holder of no
# reserves (the TRGP and OKE reading), its greenhouse gas risk factor and the sale quoted (text only)
RESERVES = "In addition, we hold interests in oil and gas producing properties."
SOLD_OG = ("gains of $31 million from the sale of certain oil and gas producing properties and (ii) a $30 million reduction in "
           "post-closing, performance-based contingent consideration obligations")
GHG0 = ("The adoption of climate change legislation or regulations restricting emissions of “greenhouse gases” could increase our costs "
        "to operate.")
GHG = {"F2017": GHG0, "F2018": GHG0,
       "F2019": ("The impact of climate change, and the adoption of climate change legislation or regulations restricting emissions of "
                 "“greenhouse gases,” could increase our costs to operate."),
       "F2020": ("The impact of climate change, and the adoption of climate change legislation or regulations restricting emissions of "
                 "greenhouse gases, could increase our costs to operate.")}
# the later 10-Ks' own words on a live theme's subject (text only): cloud computing (the ERP system; CLOUD is scoped to on-premise
# hardware and data centers), e-commerce (packaging demand for recycled cardboard; ECOMMERCE is scoped to physical retail) and electric
# vehicles (its own natural gas fleet; EV, live 2020-01-01, is scoped to ICE powertrains, auto parts suppliers and fuel retail)
CLOUD_W = "Additionally, our implementation of the ERP system involves greater utilization of third-party “cloud” computing services in " \
          "connection with our business operations."
ECOM_W = ("The cardboard packaging industry has been impacted by slower global demand, retail store closures and e-commerce packaging "
          "efficiency.")
EV_W = {"F2019": "Although current options for heavy-duty electric vehicles lack sufficient range and proven experience for our operations, "
                 "requirements to transition to electric powered vehicles could increase our cost of vehicles and impair our investment in "
                 "our natural gas fleet and infrastructure",
        "F2020": "Although current options for heavy-duty electric vehicles lack sufficient range and proven experience for our operations, "
                 "we proactively engage in pilots of electric powered heavy duty vehicles and anticipate that we could redirect future "
                 "planned capital investments in our fleet toward these assets when the vehicles prove economically and operationally "
                 "viable."}


def why(k):
    lo = joined(D[k]).lower()
    assert "cyclical" not in lo, (k, "a 10-K that calls the business cyclical")   # DURABLE (the MU rule)
    for w in ("amazon", "streaming", "cord-cutting", "crypto", "bitcoin", "blockchain", "digital asset"):
        assert w not in lo, (k, w, "a 10-K that names a live theme's subject: decide its reading first")
    if k in ("F2017", "F2018"):
        for w in ("cloud", "e-commerce", "ecommerce", "electric vehicle"):
            assert w not in lo, (k, w)
    q = [quote(D[k], LEAD)] + [quote(D[k], s) for s in WEAK[k]]
    return " ".join(f"'{x}'" for x in q) + (f" (the FY{k[1:]} 10-K's own words; no WM 10-K of FY2006-FY{k[1:]} calls the business "
                                            "cyclical, so DURABLE, the MU rule)")


DIV10K = {"F2017": ("In December 2017, we announced that our Board of Directors expects to increase the quarterly dividend from $0.425 "
                    "to $0.465 per share for dividends declared in 2018, which is a 9.4% increase from the quarterly dividends we "
                    "declared in 2017.", 0.465),
          "F2018": ("In December 2018, we announced that our Board of Directors expects to increase the quarterly dividend from $0.465 "
                    "to $0.5125 per share for dividends declared in 2019, which is a 10.2% increase from the quarterly dividends we "
                    "declared in 2018.", 0.5125),
          "F2019": ("In December 2019, we announced that our Board of Directors expects to increase the quarterly dividend from $0.5125 "
                    "to $0.545 per share for dividends declared in 2020, which is a 6.3% increase from the quarterly dividends we "
                    "declared in 2019.", 0.545),
          "F2020": ("In December 2020, we announced that our Board of Directors expects to increase the quarterly dividend from $0.545 "
                    "to $0.575 per share for dividends declared in 2021, which is a 5.5% increase from the quarterly dividends we "
                    "declared in 2020.", 0.575)}
ADS = {"F2019": ("Advanced Disposal (pending)", "On April 14, 2019, we entered into an Agreement and Plan of Merger"),
       "F2020": ("Advanced Disposal (acquired 2020-10-30)", "On October 30, 2020, we completed our acquisition of all outstanding shares "
                 "of Advanced Disposal for $30.30 per share in cash")}

V = []
eps, eps_src = dict((int(y), v) for y, v in v16["eps_normalized"].items()), dict((int(y), s) for y, s in v16["eps_sources"].items())
rev, rev_src = dict((int(y), v) for y, v in v16["revenue_usd_b"].items()), dict((int(y), s) for y, s in v16["revenue_sources"].items())
sh, sh_src = dict((int(y), v) for y, v in v16["diluted_shares_m"].items()), dict((int(y), s) for y, s in v16["shares_sources"].items())
for k in TENK:
    fy = int(k[1:])
    for y, r in ITEM6[fy]["rev"].items():
        rev[y], rev_src[y] = round(r / 1000, 6), SID[k]
    for y, s_ in ITEM6[fy]["sh"].items():
        sh[y], sh_src[y] = s_, SID[k]
    for y in ADJ:                                         # the company's figures in every vintage that holds the year
        if y <= fy:
            eps[y], eps_src[y] = ADJ[y], SID[f"Q4 {y}"]
    keep = lambda d: {str(y): d[y] for y in sorted(d) if fy - 10 < y <= fy}        # the ten fiscal years to the latest one
    first = min(int(y) for y in keep(eps))
    st = vintage_stats(k)
    m = lambda a, b: round(a / b * 100 + 0.0, 2)
    dq, dqq = DIV10K[k]
    srcs = {SID[k]} | set(keep(eps_src).values()) | set(keep(rev_src).values()) | set(keep(sh_src).values())
    rec = {
        "published": SOURCES[SID[k]]["published"], "sources": sorted(srcs, key=lambda s: -int(s[2:])),
        "company": "Waste Management, Inc.", "exchange": "NYSE", "symbol": "WM",
        "business_line": v16["business_line"],
        "fy_label": f"FY{fy % 100:02d}", "fiscal_year_ends": {y: f"{y}-12-31" for y in keep(eps)},
        "eps_normalized": keep(eps), "eps_sources": keep(eps_src),
        "eps_excluded": {}, "eps_first_excluded": {},
        "revenue_usd_b": keep(rev), "revenue_sources": keep(rev_src),
        "diluted_shares_m": keep(sh), "shares_sources": keep(sh_src),
        "shares_note": v16["shares_note"],
        "normalization": normalization(fy, first) + ("" if fy < 2020 else "; the FY2020 10-K has no Item 6 table, so 2018-2020 from its "
                                                     "statements of operations, earlier years from the FY2019 10-K"),
        "pe_window_start": v16["pe_window_start"],
        "prev_fy_op_margin": m(st["oi"][0], st["rev"][0]),
        "prev_fy_op_margin_note": (f"FY{fy % 100:02d} income from operations ${st['oi'][0]:,.0f}M / operating revenues "
                                   f"${st['rev'][0]:,.0f}M (FY{fy} 10-K), the operating margin"),
        "check_pretax_margin": m(st["pti"][0], st["rev"][0]),
        "check_pretax_note": f"FY{fy % 100:02d} income before income taxes ${st['pti'][0]:,.0f}M / operating revenues ${st['rev'][0]:,.0f}M (FY{fy} 10-K)",
        "tax_rate": round(st["tax"][0] / st["pti"][0], 4),
        "tax_note": f"FY{fy % 100:02d} income tax expense ${st['tax'][0]:,.0f}M / income before income taxes ${st['pti'][0]:,.0f}M (FY{fy} 10-K)",
        "prev_fy_sales_growth": pct1(st["rev"][1], st["rev"][0]),
        "dividend_annual": round(dqq * 4, 2),
        "dividend_note": f"${dqq:.4g} a quarter, ${dqq * 4:.2f} a year: '" + quote(D[k], dq) + f"' (FY{fy} 10-K)",
        "fcf_label": f"FY{fy % 100:02d}", "fcf_b": round((st["cfo"][0] - st["capex"][0]) / 1000, 3),
        "fcf_note": (f"net cash provided by operating activities ${st['cfo'][0]:,.0f}M less capital expenditures ${st['capex'][0]:,.0f}M "
                     f"(FY{fy} 10-K)"),
        "cash_return_text": f"common stock repurchases ${st['repurchase'][0]:,.0f}M in {fy} (FY{fy} 10-K's statement of cash flows)",
        "groups": groups(k),
        "groups_basis": f"FY{fy % 100:02d} gross revenues by line of business (FY{fy} 10-K, MD&A; intercompany eliminations left out)",
        "margin_signal_name": v16["margin_signal_name"],
        "kind": "DURABLE", "kind_text": v16["kind_text"],
        "why": why(k),
        "ghg_quote": quote(D[k], GHG[k]),
    }
    if k == "F2017":
        rec["reserves_quote"] = quote(D[k], RESERVES)
        rec["business_line_note"] = v16["business_line_note"].replace("(FY2016 10-K)", "(FY2016 10-K; the FY2017 10-K drops the sentence)")
        assert norm(v16["business_line_note"].split(" (FY2016")[0]) not in joined(D[k])
    else:
        assert RESERVES not in joined(D[k]) and "interests in oil and gas" not in joined(D[k]), (k, "oil and gas interests still held")
        rec["reserves_sold_quote"] = quote(D[k], SOLD_OG) if k != "F2020" else None
        if k == "F2020":
            del rec["reserves_sold_quote"]
            assert "oil and gas producing propert" not in joined(D[k]), k
    if k in ("F2019", "F2020"):
        rec["cloud_words"] = quote(D[k], CLOUD_W)
        rec["ev_quote"] = quote(D[k], EV_W[k])
    if k == "F2019":
        rec["ecommerce_words"] = quote(D[k], ECOM_W)
    if k in ADS:
        rec["acquisition_note"] = f"{ADS[k][0]}: '" + quote(D[k], ADS[k][1]) + f"' (FY{fy} 10-K)"
    V.append(rec)
assert V[-1]["eps_normalized"] == {"2011": 2.14, "2012": 2.08, "2013": 2.15, "2014": 2.48, "2015": 2.61, "2016": 2.91, "2017": 3.22,
                                   "2018": 4.2, "2019": 4.4, "2020": 4.03}, V[-1]["eps_normalized"]
assert V[0]["eps_normalized"]["2008"] == 2.22 and "2007" not in V[0]["eps_normalized"]

# ── the quarterly prints: the earnings releases (8-K exhibit 99.1), each figure against the year-ago quarter as the release shows it ──
PR = []
NEXT = {1: "Q2 print (late July)", 2: "Q3 print (late October)", 3: "Q4 and full-year print (mid-February)",
        4: "Q1 print (late April)"}
SOO_R = r"(?i)^(Condensed )?Consolidated Statements of Operations$"
BASE_NOTE = "adjusted to exclude the impacts of divestitures"     # the revenue table's footnote from the Q2 2018 release (and the 10-Qs)


def rt(p, label, anchor):
    """A revenue-table row after `anchor`: its cells after the label (a split negative percentage joined), and the row's text."""
    ls = lines(p)
    i = next(k for k in range(len(ls)) if re.search(anchor, ls[k]))
    for k in range(i, len(ls)):
        cells = cells_of(ls[k])
        if re.fullmatch(label, cells[0]) and len(cells) >= 2:
            CHECK.setdefault(p, []).append(ls[k])
            return cells[1:], ls[k]
    raise AssertionError((os.path.basename(p), label, anchor))


def prt(quarter, fy, q, release):
    acc, p, sid = REL[quarter], R[quarter], SID[quarter]
    day, when = pub(acc)
    SOURCES[sid] = {"published": day, "filed": when, "title": f"Waste Management {quarter} results (8-K exhibit 99.1)", "url": url(acc),
                    "supports": f"{quarter}: operating revenues, income from operations, income before income taxes, diluted EPS, diluted "
                                "shares, the collection and disposal yield and the volume change"}
    assert "before the open" in when, (quarter, when)
    rv, t_rv = row(p, r"Operating revenues", SOO_R)
    oi, t_oi = row(p, r"Income( \(loss\))? from operations", SOO_R)
    pti, t_pt = row(p, r"Income( \(loss\))? before income taxes", SOO_R)
    eps, t_e = row(p, r"Diluted earnings( \(loss\))? per common share", SOO_R)
    shr, t_s = row(p, r"(Weighted average )?[Dd]iluted common shares outstanding", SOO_R)
    cash, t_c = row(p, r"Cash and cash equivalents", r"(?i)Balance Sheets")
    assert len(rv) == (2 if q == 1 or quarter == "Q4 2017" else 4) and len(eps) == len(rv) and len(shr) == len(rv), (quarter, rv, eps, shr)
    # the revenue table: Q4 2017 in the old layout (amounts and percentages of total company on the full year-ago base, as 2008-2017);
    # from Q1 2018 the 'Internal Revenue Growth' table, whose total company base is the year-ago revenues 'adjusted to exclude the
    # impacts of divestitures' (the footnote from the Q2 2018 release; the 2015 encoding 'yield_base_m', now every quarter). The Q1 2018
    # release prints percentages only, so its yield's amount is the 10-Q's ('yield_later', below)
    anchor = r"^Analysis of Change in Year Over Year Revenues" if quarter == "Q4 2017" else r"^Internal Revenue Growth$"
    c_cd, t_y = rt(p, r"Collection and disposal", r"^\(i\) Average yield$" if quarter == "Q4 2017" else anchor)
    c_v, t_v = rt(p, r"Volume", anchor)
    c_d, t_d = rt(p, r"Divestitures", anchor)
    d = {"quarter": quarter, "fy": fy, "q": q, "published": day, "source": sid, "release": release, "release_time": when}
    mg = lambda x, r: round(x / r * 100 + 0.0, 2)
    fmt = lambda x: f"${x:.2f}" if x >= 0 else f"$({-x:.2f})"
    if quarter == "Q1 2018":
        assert [len(c_cd), len(c_v), len(c_d)] == [1, 1, 1] and BASE_NOTE not in joined(p), (c_cd, c_v, c_d)
        crel, vol = num(c_cd[0]), num(c_v[0])
        raw = {"yield_pct": crel, "vol_pct": vol, "cd_yield_related_pct": crel, "yield_related_only": True}
        yld, base, camt, dv = crel, None, None, None
    else:
        camt, crel = num(c_cd[0]), num(c_cd[1])
        vamt, vol = num(c_v[0]), num(c_v[1])
        dv = num(c_d[0])
        if quarter == "Q4 2017":
            assert c_d[1] != "*", quarter                       # the full year-ago base, as in 2016-2017
            base = rv[1]
        else:
            assert BASE_NOTE in joined(p), (quarter, "the release states its total company base")
            base = rv[1] + dv
        assert half_up1(vamt / base * 100) == vol or abs(vamt / base * 100 - vol) < 0.06, (quarter, vamt, vol, base)
        yld = half_up1(camt / base * 100)
        raw = {"yield_pct": yld, "vol_pct": vol, "cd_yield_m": camt, "cd_yield_related_pct": crel}
        if base != rv[1]:
            raw.update(yield_base_m=base, divested_m=-dv)
    d["raw"] = {"rev_m": rv[0], "rev_prior_m": rv[1], "oi_m": oi[0], "oi_prior_m": oi[1], "pti_m": pti[0], "pti_prior_m": pti[1],
                "eps_q": eps[0], "eps_q_prior": eps[1], "dil_sh_m": shr[0], **raw}
    d["rows"] = {"revenues": t_rv, "operating_income": t_oi, "pretax": t_pt, "eps": t_e, "shares": t_s, "cash": t_c, "yield": t_y,
                 "volume": t_v}
    if "yield_base_m" in raw:
        d["rows"]["divestitures"] = t_d
    r = d["raw"]
    if quarter == "Q1 2018":
        ynote = (f"internal revenue growth from yield on collection and disposal {crel:+.1f}% of its related business revenues (the "
                 "release prints the line only as that percentage, with no amount; from the Q1 2018 10-Q's date the 10-Q's amount on "
                 "total company revenues)")
    else:
        ynote = (f"internal revenue growth from yield on collection and disposal {yld:+.1f}% of total company revenues (the line's "
                 f"${camt:,.0f}M over the year-ago quarter's ${rv[1]:,.0f}M"
                 + (f" less the ${-dv:,.0f}M of divested businesses' revenues, the base of the release's total company column"
                    if base != rv[1] else "")
                 + f"; the release prints it as {crel:.1f}% of the related business revenues, its headline)")
    d.update({"sales_b": round(r["rev_m"] / 1000, 3), "sales_pct": g1(r["rev_prior_m"], r["rev_m"]),
              "yield_pct": yld, "vol_pct": vol,
              "opm": mg(r["oi_m"], r["rev_m"]), "opm_bp": round((mg(r["oi_m"], r["rev_m"]) - mg(r["oi_prior_m"], r["rev_prior_m"])) * 100, 1),
              "ptm": mg(r["pti_m"], r["rev_m"]),
              "ptm_bp": round((mg(r["pti_m"], r["rev_m"]) - mg(r["pti_prior_m"], r["rev_prior_m"])) * 100, 1),
              "eps_q": r["eps_q"], "eps_q_prior": r["eps_q_prior"], "diluted_shares_m": r["dil_sh_m"],
              "sales_note": f"operating revenues ${r['rev_m']:,.0f}M vs ${r['rev_prior_m']:,.0f}M a year earlier",
              "yield_note": ynote,
              "vol_note": (f"internal revenue growth from volume {vol:+.1f}% (the revenue table, total company"
                           + (", on the year-ago revenues less divestitures" if base not in (None, rv[1]) else "") + ")"),
              "margin_note": f"income from operations ${r['oi_m']:,.0f}M, income before income taxes ${r['pti_m']:,.0f}M",
              "eps_note": f"diluted {fmt(r['eps_q'])} vs {fmt(r['eps_q_prior'])} (GAAP)",
              "cash_note": f"cash and cash equivalents ${cash[0]:,.0f}M at the quarter's end",
              "next_print": NEXT[q], "source_title": SOURCES[sid]["title"]})
    PR.append(d)
    return d


for quarter, rel in (("Q4 2017", "Feb 15"), ("Q1 2018", "Apr 20"), ("Q2 2018", "Jul 25"), ("Q3 2018", "Oct 25"), ("Q4 2018", "Feb 14"),
                     ("Q1 2019", "Apr 25"), ("Q2 2019", "Jul 25"), ("Q3 2019", "Oct 23"), ("Q4 2019", "Feb 13"), ("Q1 2020", "May 6"),
                     ("Q2 2020", "Jul 30"), ("Q3 2020", "Nov 2"), ("Q4 2020", "Feb 18"), ("Q1 2021", "Apr 27"), ("Q2 2021", "Jul 27"),
                     ("Q3 2021", "Oct 26")):
    qn, y = int(quarter[1]), int(quarter[3:])
    prt(quarter, y, qn, rel)

# the Q1 2018 yield from the 10-Q (accepted 2018-04-23, during the session): its amount on the 10-Q's own base, the year-ago revenues
# less divestitures; the print's headline percentage stands on the dates before it (the PEP servings and LLY 'geo_later' rule)
p18 = next(x for x in PR if x["quarter"] == "Q1 2018")
c_cd, t_y = rt(Q18, r"Collection and disposal", r"^Collection and disposal \| 68 \|")
c_v, t_v = rt(Q18, r"Volume", r"^Collection and disposal \| 68 \|")
c_d, t_d = rt(Q18, r"Divestitures", r"^Collection and disposal \| 68 \|")
quote(Q18, "Calculated by dividing the increase or decrease for the current year period by the prior year period’s total Company revenue, "
      "adjusted to exclude the impacts of divestitures for the current year period.")
camt, dv, vamt, vol = num(c_cd[0]), num(c_d[0]), num(c_v[0]), num(c_v[1])
base = p18["raw"]["rev_prior_m"] + dv
assert (num(c_cd[1]), vol) == (p18["raw"]["cd_yield_related_pct"], p18["vol_pct"]) and half_up1(vamt / base * 100) == vol, (c_cd, c_v)
p18["yield_later"] = {"published": SOURCES[SID["10-Q Q1 2018"]]["published"], "source": SID["10-Q Q1 2018"], "cd_yield_m": camt,
                      "yield_base_m": base, "divested_m": -dv, "yield_pct": half_up1(camt / base * 100),
                      "rows": {"yield": t_y, "volume": t_v, "divestitures": t_d},
                      "yield_note": (f"internal revenue growth from yield on collection and disposal {half_up1(camt / base * 100):+.1f}% "
                                     f"of total company revenues (the Q1 2018 10-Q's ${camt:,.0f}M over the year-ago quarter's "
                                     f"${p18['raw']['rev_prior_m']:,.0f}M less the ${-dv:,.0f}M of divested businesses' revenues, the "
                                     f"10-Q's total company base; the release prints only {p18['raw']['cd_yield_related_pct']:.1f}% of the "
                                     "related business revenues, its headline)")}
assert SOURCES[SID["10-Q Q1 2018"]]["published"] > p18["published"]
# each print's year-ago quarter agrees with the print the sheet already holds for that quarter (no recast of a print in 2018-2021)
allp = {p["quarter"]: p for p in old["prints"] + PR}
for p in PR:
    ya = allp.get(f"Q{p['q']} {p['fy'] - 1}")
    assert ya, p["quarter"]
    assert (ya["raw"]["rev_m"], ya["raw"]["eps_q"], ya["raw"]["oi_m"]) == (p["raw"]["rev_prior_m"], p["raw"]["eps_q_prior"],
                                                                          p["raw"]["oi_prior_m"]), (p["quarter"], "recast")

# a Q4 print's full year (the release's annual statements and its adjusted EPS) extends the history until the 10-K (the ACN rollover
# rule): the FY2020 10-K (2021-02-22) follows the first weekly date after the Q4 2020 release (2021-02-19), so that one date reads it
YA = r"^Years Ended December 31,$"


def fy_actual(quarter, fy):
    p = R[quarter]
    if quarter == "Q4 2017":       # the old layout: a separate annual statement of operations
        sel = lambda lab, n=2: row(p, lab, YA, n=n)
        rv, t1 = sel(r"Operating revenues")
        oi, t2 = sel(r"Income( \(loss\))? from operations")
        pti, t3 = sel(r"Income( \(loss\))? before income taxes")
        tax, t4 = sel(r"Income tax expense( \(benefit\))?")
        shr, t5 = sel(r"Diluted common shares outstanding")
    else:                          # three months and years in one statement: the years are the last two columns
        sel = lambda lab: (lambda v: (v[0][2:], v[1]))(row(p, lab, SOO_R, n=4))
        rv, t1 = sel(r"Operating revenues")
        oi, t2 = sel(r"Income( \(loss\))? from operations")
        pti, t3 = sel(r"Income( \(loss\))? before income taxes")
        tax, t4 = sel(r"Income tax expense( \(benefit\))?")
        shr, t5 = sel(r"Weighted average diluted common shares outstanding")
    cfa = r"(?i)Statements of Cash Flows"
    cfo, t6 = row(p, r"Net cash provided by operating activities", cfa, n=2)
    cx, t7 = row(p, r"Capital expenditures", cfa, n=2)
    rp, t8 = row(p, r"Common stock repurchases?( program)?", cfa, n=2)
    m = lambda a, b: round(a / b * 100 + 0.0, 2)
    pp = next(x for x in PR if x["quarter"] == quarter)
    pp["fy_actual"] = {
        "fy": fy, "fy_label": f"FY{fy % 100:02d}", "eps": ADJ[fy], "eps_gaap": ITEM6[fy]["eps"][fy], "revenue_usd_b": round(rv[0] / 1000, 6),
        "diluted_shares_m": shr[0], "margin": m(oi[0], rv[0]),
        "margin_note": f"FY{fy % 100:02d} income from operations ${oi[0]:,.0f}M / operating revenues ${rv[0]:,.0f}M (the {quarter} release)",
        "pretax_margin": m(pti[0], rv[0]),
        "pretax_note": f"FY{fy % 100:02d} income before income taxes ${pti[0]:,.0f}M / operating revenues ${rv[0]:,.0f}M (the {quarter} release)",
        "tax_rate": round(tax[0] / pti[0], 4),
        "tax_note": f"FY{fy % 100:02d} income tax expense ${tax[0]:,.0f}M / income before income taxes ${pti[0]:,.0f}M (the {quarter} release)",
        "sales_growth": pct1(rv[1], rv[0]), "fcf_b": round((cfo[0] - abs(cx[0])) / 1000, 3),
        "fcf_note": f"net cash provided by operating activities ${cfo[0]:,.0f}M less capital expenditures ${abs(cx[0]):,.0f}M (the {quarter} release)",
        "cash_return_text": f"common stock repurchases ${abs(rp[0]):,.0f}M in {fy} (the {quarter} release's statement of cash flows)",
        "rows": [t1, t2, t3, t4, t5, t6, t7, t8] + ADJ_ROWS[fy],
        "note": (f"the {quarter} release's full year, used until the year's 10-K is public; EPS the company's adjusted ${ADJ[fy]:.2f} "
                 f"(GAAP ${ITEM6[fy]['eps'][fy]:.2f})")}
    assert rv[0] == ITEM6[fy]["rev"][fy] and shr[0] == ITEM6[fy]["sh"][fy], (quarter, rv, shr)
    tk = SOURCES[SID[f"F{fy}"]]["published"]
    assert pp["published"] <= tk, (quarter, tk)
    return [d for d in TDAYS if pp["published"] < d < tk]


GAP = {fy: fy_actual(f"Q4 {fy}", fy) for fy in (2017, 2018, 2019, 2020)}
assert GAP == {2017: [], 2018: [], 2019: [], 2020: ["2021-02-19"]}, GAP

# ── EPS guides: the company's full-year projection of adjusted earnings per diluted share (one-offs excluded as it states them), a
# range from the releases; current-FY EPS is the latest range's midpoint (method r2's guide rule). FY2020 and FY2021 have none: the Q4 2019
# release's 2020 outlook gives adjusted operating EBITDA, free cash flow and components, the Q1 2020 release suspends the guidance, and
# the 2021 outlooks give revenue growth, adjusted operating EBITDA and free cash flow (asserted below), so the last full year's EPS
# stands (the rollover rule) ──
EG = []


def eguide(fy, quarter, s, lo, hi, note=None, p=None):
    p = p or R[quarter]
    sid = SID[quarter]
    qt = quote(p, s)
    assert f"${lo:.2f} to ${hi:.2f}" in qt or f"${lo:.2f} and ${hi:.2f}" in qt, (quarter, lo, hi)
    g = {"fy": fy, "published": SOURCES[sid]["published"], "source": sid, "doc": f"{quarter} release", "eps_guide": [lo, hi], "quote": qt}
    if note:
        g["eps_guide_note"] = note
    EG.append(g)


eguide(2018, "Q4 2017", "Adjusted earnings per diluted share for 2018 is expected to be between $3.97 and $4.05, including an anticipated "
       "$0.62 earnings per diluted share benefit from tax reform partially offset by an $0.11 earnings per diluted share impact from the "
       "previously announced retention bonus for approximately 34,000 of the Company’s employees.", 3.97, 4.05,
       note="the range includes the lower tax rate of the Tax Cuts and Jobs Act (a recurring benefit) and the 2018 retention bonus, as "
            "published")
eguide(2018, "Q1 2018", "the results give us confidence that we are on track to achieve our full-year 2018 guidance of adjusted earnings "
       "per diluted share of between $3.97 and $4.05", 3.97, 4.05)
eguide(2018, "Q2 2018", "we are increasing our 2018 adjusted earnings per diluted share guidance to a range of $4.05 to $4.10", 4.05, 4.10)
eguide(2018, "Q3 2018", "The Company’s adjusted earnings per share guidance range increased from $4.05 to $4.10 to $4.13 to $4.15.", 4.13,
       4.15)
eguide(2019, "Q4 2018", "Adjusted earnings per diluted share for 2019 is expected to be between $4.28 and $4.38.", 4.28, 4.38)
eguide(2019, "Q1 2019", "exclusive of acquisition-related considerations, we are on track to achieve our full-year 2019 guidance of "
       "adjusted earnings per diluted share of between $4.28 and $4.38", 4.28, 4.38,
       note="reaffirmed 'exclusive of acquisition-related considerations' (the pending Advanced Disposal acquisition), the range as published")
eguide(2019, "Q2 2019", "we are reaffirming our full-year 2019 guidance of adjusted earnings per diluted share of $4.28 to $4.38", 4.28, 4.38)
eguide(2019, "Q3 2019", "adjusted earnings per diluted share of $4.28 to $4.38", 4.28, 4.38)
EG.sort(key=lambda g: (g["published"], g["fy"]))
for q in ("Q4 2019", "Q2 2020", "Q3 2020", "Q4 2020", "Q1 2021", "Q2 2021", "Q3 2021"):
    t = joined(R[q])
    i = t.find("OUTLOOK") if q != "Q3 2020" else t.find("Given the strength of the Company’s third quarter")
    assert i > 0, q
    body = t[i:i + 2600]
    body = body[:min(j for j in (body.find("Fish concluded"), body.find("“Strong performance"), body.find("“Our people"), body.find("----"),
                                 len(body)) if j > 0)]       # the outlook's bullets, before the quote and the footnotes
    assert len(body) > 150, (q, body)
    assert "earnings per diluted share" not in body and "EPS" not in body, (q, "an EPS guide in the outlook")
# the 2019 Investor Day (8-K of 2019-05-30, exhibits 99.1 and 99.2) reaffirms the FY2019 range excluding the acquisition and sets
# 2019-2021 'long-term average annual growth targets' for collection and disposal revenue, adjusted operating EBITDA and free cash flow:
# mid-term targets and a component (the LLY mid-term floor and MSFT segment rules), no field
ID1 = path("0001104659-19-032566", "EX-99.1__*.rows.txt")
quote(ID1, "Revenue growth in the collection and disposal business of between 4% and 6%.")
quote(ID1, "Reaffirms 2019 Full-Year Guidance, Excluding Acquisition-Related Considerations; and Establishes 2021 Financial Growth Rates")
quote(path("0001104659-19-021340", "EX-99.1__*.rows.txt"), "Waste Management to Acquire Advanced Disposal for $4.9 Billion")

# ── revenue guides (new for WM): from the Q2 2020 release the outlooks give total revenue growth for the year in numbers, read as the
# forward revenue growth for BASE (method r2's revenue guide; the V, SPGI and UNH rule), the latest range for the year standing until the
# next; the Q2 2020 range excludes Advanced Disposal's post-closing contributions as published (closed 2020-10-30, inside the year), the
# 2021 ranges include the acquisition. The collection and disposal yield-and-volume ranges and the 2020 operating EBITDA margin range
# stay components or a measure the models do not use (display only) ──
RG = []


def rguide(fy, quarter, s, lo, hi, note):
    qt = quote(R[quarter], s)
    RG.append({"fy": fy, "published": SOURCES[SID[quarter]]["published"], "source": SID[quarter], "doc": f"{quarter} release",
               "rev_growth_guide": [lo, hi], "quote": qt, "note": note})


rguide(2020, "Q2 2020", "Total revenue for 2020 is expected to decline between 4% and 5% when compared to full year 2019.", -5.0, -4.0,
       "total revenue growth of -5% to -4% on FY2019, the first numeric revenue guide in WM's filings; '" + quote(
           R["Q2 2020"], "The Company’s 2020 Outlook excludes (i) transaction and advisory costs incurred in connection with the planned "
           "acquisition of Advanced Disposal Services, Inc. and (ii) post-closing financial contributions from the acquisition of Advanced "
           "Disposal Services, Inc.") + "' (as published)")
rguide(2021, "Q4 2020", "Total Company revenue growth is expected to be between 10.75% and 11.25%.", 10.75, 11.25,
       "total company revenue growth on FY2020, Advanced Disposal in as published")
rguide(2021, "Q1 2021", "Total Company revenue growth is expected to be 12.5% to 13%.", 12.5, 13.0, "raised")
rguide(2021, "Q2 2021", "Total Company revenue growth in 2021 is expected to be 15.5% to 16.0%.", 15.5, 16.0, "raised")
rguide(2021, "Q3 2021", "Total Company revenue growth in 2021 is expected to be between 17% and 17.5%.", 17.0, 17.5, "raised")
for g in RG:
    assert "Combined internal revenue growth from yield and volume in the collection and disposal business" in joined(R[g["doc"][:7]]) or \
        g["fy"] == 2020

# guide words, a suspension and display-only outlooks, quoted in their print's guide text (text only; a guide restated in words keeps
# the last numeric range)
WORDS = {"Q4 2019": ("The Company’s 2020 Outlook does not include the impact of our planned acquisition of Advanced Disposal Services, "
                     "Inc.", "the 2020 outlook gives adjusted operating EBITDA, free cash flow, yield and volume, no EPS or revenue range: "
                     "FY19's EPS stands (the rollover rule)"),
         "Q1 2020": ("The Company is suspending its 2020 financial guidance due to the unprecedented impact of, and uncertainty created by, "
                     "the COVID-19 pandemic.", "a suspension; no FY2020 EPS or revenue guide was in force, so no field changes (the SPGI "
                     "and UNH 'withdrawn' reading, text only)"),
         "Q2 2020": ("the Company now expects adjusted operating EBITDA margin to be in the range of 28.0% to 28.5%, or flat to down 50 basis "
                     "points on a year-over-year basis", "an operating EBITDA margin, a measure the models do not use (display only, the "
                     "TRGP rule): no guided margin step"),
         "Q3 2020": ("the Company expects to exceed its 2020 adjusted operating EBITDA margin guidance of 28.0% to 28.5% and generate free "
                     "cash flow in excess of $2 billion", "words and a measure the models do not use: the Q2 2020 revenue range stands"),
         "Q4 2020": ("Combined internal revenue growth from yield and volume in the collection and disposal business is expected to be "
                     "between 4% and 4.5%", "a component (the MSFT segment rule); no EPS guide for 2021: FY20's EPS stands")}
for q, (s_, why_) in WORDS.items():
    pp = next(x for x in PR if x["quarter"] == q)
    pp["guide_words_note"] = f"the {q} release: '" + quote(R[q], s_) + f"' ({why_})"

# ── dividends: the quarterly rate each Q4 release first states (the December announcements the 10-Ks mention were not filed) ──
DV = []
for q, s_, a in (("Q4 2017", "The Board of Directors has indicated its intention to increase the dividend by $0.16, or 9.4%, to $1.86 per "
                              "share on an annual basis", 1.86),
                 ("Q4 2018", "The Board of Directors has indicated its intention to increase the dividend by $0.19, or 10.2%, to $2.05 per "
                              "share on an annual basis", 2.05),
                 ("Q4 2019", "The Board of Directors has indicated its intention to increase the dividend by $0.13 per share to $2.18 on an "
                              "annual basis", 2.18),
                 ("Q4 2020", "The Board of Directors has indicated its intention to increase the dividend by $0.12 per share to $2.30 on an "
                              "annual basis", 2.30)):
    qd = round(a / 4, 4)
    DV.append({"published": SOURCES[SID[q]]["published"], "quarterly": qd, "source": SID[q],
               "note": f"${qd:.4g} a quarter, ${a:.2f} a year: '" + quote(R[q], s_) + f"' (the {q} release)"})

# ── other 8-Ks: no print, no field. The Advanced Disposal merger agreement (2019-04-15) and its amendment and the GFL divestiture
# agreement (2020-06-24), the closing (2020-10-30), the timing update (2020-09-25), the notes offerings, tender offer and redemptions, the
# credit facility, officers, by-laws and votes add no figure the models read ──
quote(path("0001104659-20-119782", "EX-99.1__*.rows.txt"), "Waste Management Completes $4.6 Billion Acquisition of Advanced Disposal")

# ── assemble ──
for k in ("history_vintages", "prints", "eps_guides", "dividends", "guides"):
    assert all(x["published"] <= "2017-12-31" for x in f[k]), k
f["sources"] = {**old["sources"], **dict(sorted(SOURCES.items(), key=lambda kv: int(kv[0][2:])))}
f["history_vintages"] = old["history_vintages"] + V
f["prints"] = old["prints"] + PR
f["eps_guides"] = old["eps_guides"] + EG
f["guides"] = old["guides"] + RG
f["dividends"] = old["dividends"] + DV
f["_doc"] = old["_doc"].replace("gen_wm_1013.py (2010-2013) and gen_wm_1417.py (2014-2017)",
                                "gen_wm_1013.py (2010-2013), gen_wm_1417.py (2014-2017) and gen_wm_1821.py (2018-2021)")
assert "gen_wm_1821.py" in f["_doc"]
assert all(s["published"] <= CUT for s in f["sources"].values())
for k in old:
    if k not in ("sources", "history_vintages", "prints", "eps_guides", "dividends", "guides", "_doc"):
        assert f[k] == old[k], k
for k in ("history_vintages", "prints", "eps_guides", "dividends", "guides"):
    assert f[k][:len(old[k])] == old[k], k
out = A.out or os.path.join(REPO, "retro", "facts", "WM.json")
with open(out, "w", encoding="utf-8") as fh:
    json.dump(f, fh, ensure_ascii=False, indent=1)
    fh.write("\n")
ck = A.checklist or os.path.join(SP, "checklist_wm_1821.json")
with open(ck, "w", encoding="utf-8") as fh:
    json.dump({k: v for k, v in CHECK.items() if v}, fh, ensure_ascii=False, indent=1)
print(f"{out}: +{len(V)} vintages, +{len(PR)} prints, +{len(EG)} EPS guides, +{len(RG)} revenue guides, +{len(DV)} dividends, "
      f"+{len(SOURCES)} sources; {sum(len(v) for v in CHECK.values())} quotes in {ck}")
for p in PR:
    print(p["quarter"], p["published"], p["sales_pct"], p["yield_pct"], p["raw"]["cd_yield_related_pct"], p["vol_pct"], p["opm_bp"],
          p["ptm_bp"], p["eps_q"], p["eps_q_prior"], p["diluted_shares_m"])
for v in V:
    print(v["published"], v["eps_normalized"], v["prev_fy_op_margin"], v["dividend_annual"], v["groups"])
for g in EG + RG:
    print(g["fy"], g["published"], g["doc"], g.get("eps_guide") or g.get("rev_growth_guide"))
