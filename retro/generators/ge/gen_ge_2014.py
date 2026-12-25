#!/usr/bin/env python3
"""
Extend retro/facts/GE.json with 2014-2017 (retro/README.md, "GE 2014-2017"). It runs gen_ge_2010.py first (which runs gen_ge.py), appends
the filings accepted from 2014-01-17 to 2017-12-31, and asserts that each earlier fact is unchanged.

    the downloads of gen_ge.py and gen_ge_2010.py, then
    python3 retro/tools/edgar.py fetch 40545 DIR --from 2013-12-01 --to 2018-01-31 --forms 8-K 8-K/A 10-Q 10-Q/A 10-K 10-K/A
    python3 -I retro/generators/ge/gen_ge_2014.py DIR       # -> retro/facts/GE.json, DIR/checklist.json (--check compares only)
    python3 -I retro/tools/verbatim.py DIR/checklist.json

Do not run the two earlier generators by themselves any more: each writes its own shorter sheet.

What changes in these filings, each read from its own document:
- the exit from most of GE Capital (April 10, 2015) moves its businesses to discontinued operations in steps. Two 8-Ks (May 8 and August 7,
  2015) restate the FY2014 report and are vintages of their own; the FY2015 10-K restates 2011-2014 once more. Years before the five a
  filing prints keep the older basis: revenues step from $148.9B (2010) to $110.1B (2011) in the FY2015 vintage;
- 2015 is excluded ('eps_excluded'): $0.17 as reported is under half of what the year earned without the exit charges, and no filing prints
  a figure without them alone (method r2, a distorted year);
- from the Q4 2014 results on, the exhibit GE files is its tables alone: no sentence on revenues, orders or the year ahead;
- the financial column is GE Capital from the Q4 2015 release, after GECC was merged into GE ('fin_name');
- two EPS ranges in numbers are on bases of their own ('eps_other'): the industrial businesses alone (2015), and Industrial operating +
  Verticals (2017), which leaves out part of the pension cost and the rest of GE Capital. Neither is reported EPS, so neither sets it;
- the 8-Ks of June 3, 2016 repeat the FY2015 statements with one note more (asserted): no vintage.

Extending: write the next range's generator the same way, on top of this one.
"""
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ARGS = sys.argv[:]
DIR = ARGS[1]
_src = open(os.path.join(HERE, "gen_ge_2010.py"), encoding="utf-8").read()
_out = 'OUT = os.path.join(G["ROOT"], "retro", "facts", "GE.json")'
assert _src.count(_out) == 1
H = {"__file__": os.path.join(HERE, "gen_ge_2010.py"), "__name__": "gen_ge_2010"}
sys.argv = [ARGS[0], DIR]
exec(compile(_src.replace(_out, 'OUT = os.path.join(DIR, "GE_2008_2013.json")'), "gen_ge_2010.py", "exec"), H)
sys.argv = ARGS
print("--- 2008-2013 regenerated; 2014-2017 follows")
G = H["G"]
old = json.loads(json.dumps(H["facts"]))
OUT = os.path.join(G["ROOT"], "retro", "facts", "GE.json")
SRC, ROWS, TXT, SOURCES, DAYS, PX, LATER, ACC = (G[k] for k in ("SRC", "ROWS", "TXT", "SOURCES", "DAYS", "PX", "LATER", "ACC"))
load, need, cells, find, at, norm, pub, pct, mg, r4, f_ = (G[k] for k in ("load", "need", "cells", "find", "at", "norm", "pub", "pct", "mg", "r4", "f_"))
FIVE, SHARES, ST, SG, E_ORDER, S_ORDER, by, MON, NEXT, QEND = (G[k] for k in ("FIVE", "SHARES", "ST", "SG", "E_ORDER", "S_ORDER", "by", "MON", "NEXT", "QEND"))
dt, ET, COMPANY, NORM = G["dt"], G["ET"], G["COMPANY"], G["NORM"]
lines, QREV, PRE, G12 = H["lines"], H["QREV"], H["PRE"], H["G12"]

R = "results (8-K exhibit 99)"
MORE = {
    "GE54": ("0000040545-14-000004", "eightk", "EX-99", f"Q4 and full-year 2013 {R}", "the Q4 2013 print, the 2013 figures, the 2014 framework's words and the $0.22 quarterly dividend"),
    "GE55": ("0000040554-14-000023", "tenk", "10-K", "FY2013 Form 10-K", "the FY2013 history vintage: 2009-2013; the business and risk-factor sentences"),
    "GE56": ("0000040554-14-000039", "eightk", "EX-99", f"Q1 2014 {R}", "the Q1 2014 print"),
    "GE57": ("0000040545-14-000017", "eightk", "EX-99", f"Q2 2014 {R}", "the Q2 2014 print"),
    "GE58": ("0000040545-14-000039", "eightk", "EX-99", f"Q3 2014 {R}", "the Q3 2014 print"),
    "GE59": ("0000040545-15-000008", "eightk", "EX-99", f"Q4 and full-year 2014 {R}", "the Q4 2014 print, the 2014 figures and the $0.23 quarterly dividend"),
    "GE60": ("0000040545-15-000030", "tenk", "10-K", "FY2014 Form 10-K", "the FY2014 history vintage: 2010-2014; the business and risk-factor sentences"),
    "GE61": ("0000040545-15-000036", "eightk", "EX-99", "plan to sell most GE Capital assets (8-K exhibit 99)", "the plan of April 10, 2015 and the 2015 range for the industrial businesses alone"),
    "GE62": ("0000040545-15-000041", "eightk", "EX-99", f"Q1 2015 {R}", "the Q1 2015 print"),
    "GE63": ("0000040545-15-000062", "eightk", "EX-99.B", "FY2014 report with Real Estate as discontinued operations (8-K exhibit 99)", "the FY2014 history vintage as restated on May 8, 2015: 2010-2014"),
    "GE64": ("0000040545-15-000083", "eightk", "EX-99", f"Q2 2015 {R}", "the Q2 2015 print"),
    "GE65": ("0000040545-15-000094", "eightk", "EX-99.B", "FY2014 report with Real Estate and most of commercial lending as discontinued operations (8-K exhibit 99)", "the FY2014 history vintage as restated on August 7, 2015: 2010-2014"),
    "GE66": ("0000040545-15-000101", "eightk", "EX-99", f"Q3 2015 {R}", "the Q3 2015 print"),
    "GE67": ("0000040545-15-000114", "tenq", "10-Q", "Q3 2015 Form 10-Q", "the charges of the exit from most of GE Capital in the nine months of 2015"),
    "GE68": ("0000040545-15-000122", "eightk", "8-K", "completed split-off of Synchrony Financial (8-K, item 2.01)", "the exchange of November 17, 2015"),
    "GE69": ("0000040545-16-000132", "eightk", "EX-99", f"Q4 and full-year 2015 {R}", "the Q4 2015 print and the 2015 figures"),
    "GE70": ("0000040545-16-000145", "tenk", "10-K", "FY2015 Form 10-K", "the FY2015 history vintage: 2011-2015; the business and risk-factor sentences"),
    "GE71": ("0000040545-16-000147", "eightk", "EX-99", f"Q1 2016 {R}", "the Q1 2016 print"),
    "GE72": ("0000040545-16-000170", "eightk", "EX-99", f"Q2 2016 {R}", "the Q2 2016 print"),
    "GE73": ("0000040545-16-000188", "eightk", "EX-99", f"Q3 2016 {R}", "the Q3 2016 print"),
    "GE74": ("0000040545-17-000005", "eightk", "EX-99", f"Q4 and full-year 2016 {R}", "the Q4 2016 print, the 2016 figures and the $0.24 quarterly dividend"),
    "GE75": ("0000040545-17-000010", "tenk", "10-K", "FY2016 Form 10-K", "the FY2016 history vintage: 2012-2016; the 2017 target on its own basis; the business and risk-factor sentences"),
    "GE76": ("0000040545-17-000015", "eightk", "8-K", "2017 industrial operating profit target (8-K, item 7.01)", "the 2017 target for industrial operating profit"),
    "GE77": ("0000040545-17-000020", "eightk", "EX-99", f"Q1 2017 {R}", "the Q1 2017 print and the 2017 target on its own basis"),
    "GE78": ("0000040545-17-000035", "eightk", "EX-99", "change of chief executive (8-K exhibit 99)", "the 2017 framework's words on June 12, 2017"),
    "GE79": ("0001193125-17-220845", "eightk", "8-K", "completed combination of GE Oil & Gas with Baker Hughes (8-K, item 8.01)", "GE's 62.5% interest from July 3, 2017"),
    "GE80": ("0000040545-17-000042", "eightk", "EX-99", f"Q2 2017 {R}", "the Q2 2017 print and the 2017 target on its own basis"),
    "GE81": ("0000040545-17-000066", "eightk", "EX-99", f"Q3 2017 {R}", "the Q3 2017 print"),
    "GE82": ("0000040545-17-000073", "tenq", "10-Q", "Q3 2017 Form 10-Q", "the announced update for investors of November 13, 2017"),
}
SRC.update(MORE)
for sid, (acc, folder, typ, title, supports) in MORE.items():
    r = ACC[acc]
    t = dt.datetime.fromisoformat(r[1].replace("Z", "+00:00")).astimezone(ET)
    day, how = t.date().isoformat(), f"accepted {t:%Y-%m-%d %H:%M} ET"
    if t.hour >= 16:
        day = min(d for d in DAYS if d > day)
        how += ", after the close: counted from the next trading day"
    else:
        how += ", before the open" if (t.hour, t.minute) < (9, 30) else ", before the close"
        assert day in PX, (sid, day, "not a trading day")
    SOURCES[sid] = {"published": day, "filed": how, "title": f"{COMPANY}, {title} (accession {acc})",
                    "url": f"https://www.sec.gov/Archives/edgar/data/40545/{acc.replace('-', '')}/{r[4]}", "supports": supports}

# ── the reports that print a history: five-year data, diluted shares, statement of earnings, segments ──
REPORT = {"GE55": 2013, "GE60": 2014, "GE63": 2014, "GE65": 2014, "GE70": 2015, "GE75": 2016}
G15 = ["Power", "Renewable Energy", "Oil & Gas", "Energy Management", "Aviation", "Healthcare", "Transportation", "Appliances & Lighting", "Capital"]
G16 = ["Power", "Renewable Energy", "Oil & Gas", "Aviation", "Healthcare", "Transportation", "Energy Connections & Lighting", "Capital"]
G13 = [x.replace("Home & Business Solutions", "Appliances & Lighting") for x in G12]
LINES = {2013: G13, 2014: G13, 2015: G15, 2016: G16}


def statement(sid, y):
    """The consolidated statement of earnings: (revenues, earnings before income taxes, income taxes), three years."""
    a = at(sid, rf"\(In millions; per-share amounts in dollars\) \| {y} \| {y - 1} \| {y - 2}$")
    i, rev = find(sid, QREV, 3, a, a + 30)
    j, pti = find(sid, PRE, 3, i, i + 25)
    return rev, pti, find(sid, r"Benefit \(provision\) for income taxes(?: \(Note \d+\))?", 3, j, j + 4)[1]


TAXP = {}
for sid, y in REPORT.items():
    G["five"](sid, y, at(sid, rf"per-share amounts in dollars\) \| {y} \| {y - 1} \| {y - 2} \| {y - 3} \| {y - 4}"), "Revenues(?: and other income)?")
    v = find(sid, "Total average equivalent shares", 6)[1]
    SHARES[sid] = {y - k: v[2 * k] for k in range(3)}
    rev, pti, tax = statement(sid, y)
    TAXP[sid] = (tax[0], pti[0])
    ST[sid] = {y - k: {"rev": rev[k], "pti": pti[k]} for k in range(3)}
    a = at(sid, r"(?i)^Summary of Operating Segments$")
    sp, rv = find(sid, "Total segment profit", 5, a, a + 50)[1], find(sid, "Consolidated revenues", 5, a, a + 30)[1]
    SG[sid] = {y - k: {"sp": sp[k], "rev": rv[k]} for k in range(5)}
    assert all(SG[sid][y - k]["rev"] == ST[sid][y - k]["rev"] == FIVE[sid][y - k]["rev"] for k in range(3)), sid
E_ORDER[:0] = list(reversed(REPORT))
S_ORDER[:0] = list(reversed(REPORT))
# the 8-K of June 3, 2016: the FY2015 statements again, "modified solely to include new Note 27": every figure used here is the 10-K's
SRC["GE_J"] = ("0000040545-16-000162", "eightk", "EX-99.A", "", "")
assert statement("GE_J", 2015) == statement("GE70", 2015) and find("GE_J", "Total segment profit", 5)[1][0] == SG["GE70"][2015]["sp"]
del SRC["GE_J"]


def report_groups(sid, y):
    a = at(sid, r"(?i)^Summary of Operating Segments$")
    return lines(sid, LINES[y], 5, 0, at(sid, r"^Revenues(?:\(a\))?$", a))


# ── 2015: distorted by the charges of the exit from most of GE Capital ──
Q3T = "$6.2 billion of tax expense related to expected repatriation of foreign earnings and write-off of deferred tax assets, of which $6.1 billion is reported in GECC's Corporate component"
Q3R = "$0.4 billion of restructuring and other charges, of which $0.3 billion is recorded in continuing operations in GECC's Corporate component"
K15T = "During 2015, GE recorded $22.0 billion of after-tax charges related to the GE Capital Exit Plan, of which $7.7 billion was recorded in continuing operations"
for sid, t in (("GE67", Q3T), ("GE67", Q3R), ("GE70", K15T), ("GE69", "Continuing earnings (loss) per share | 0.26 | 0.35 | (26)% | 0.17 | 0.94 | (82)%"),
               ("GE69", "Industrial operating + Verticals earnings-per-share | 0.52 | 0.41 | 27 % | 1.31 | 1.12 | 17%"), ("GE69", "Adjustment (net of tax): non-operating pension costs | 0.05 | 0.03 | 0.18 | 0.14")):
    need(sid, t)
N15 = SHARES["GE70"][2015]
one_q3, one_k = round(6400 / N15, 2), round(7700 / N15, 2)
assert FIVE["GE70"][2015]["eps"] == 0.17 and 0.17 < 0.5 * (0.17 + one_q3) < 0.5 * (0.17 + one_k)
EXC = {"GE69": f"$0.17 as reported is under half of what the year earned without the charges of the GE Capital exit in continuing operations ($6.1 billion of tax expense and $0.3 billion of restructuring to September, "
               f"Q3 2015 10-Q: ${one_q3:.2f} a share); the release's $1.31 leaves out part of the pension cost and the rest of GE Capital too, so no figure without the charges alone is published",
       "GE70": f"$0.17 as reported is under half of what the year earned without the $7.7 billion of after-tax GE Capital exit charges in continuing operations (${one_k:.2f} a share, FY2015 10-K), "
               "and no figure without the charges alone is published"}


def history(first, last):
    """As in gen_ge.py: each of the ten years from the latest filing public that day; an excluded year keeps its revenues and shares."""
    eps, rev, sh, de, ds, src, exc = {}, {}, {}, {}, {}, [first], {}
    day = pub(first)
    for y in range(last - 9, last + 1):
        k = next(s for s in E_ORDER if pub(s) <= day and y in FIVE[s])
        n = next(s for s in S_ORDER if pub(s) <= day and y in SHARES[s])
        d, f, y_ = FIVE[k][y], f_(n), str(y)
        assert f_(k) == 1
        rev[y_], sh[y_], ds[y_] = r4(d["rev"] / 1000), round(SHARES[n][y] * f, 1), {"printed_m": SHARES[n][y], "source": n, "times": f}
        if y == 2015:
            exc[y_] = EXC["GE70"]
        else:
            eps[y_], de[y_] = d["eps"], {"printed": d["eps"], "source": k, "divided_by": 1}
        src += [k, n]
    v = [rev[y] for y in sorted(rev)]
    # one seam: 2010 on the basis of the 8-K of August 2015, 2011 on that of the FY2015 10-K
    assert all(-0.2 < b / a - 1 < 0.2 or (first == "GE70" and y == "2011" and round(b / a - 1, 3) == -0.144) for (y, b), a in zip(sorted(rev.items())[1:], v)), (first, rev)
    return eps, rev, sh, de, ds, sorted(dict.fromkeys(src), key=lambda s: (s != first, -int(s[2:]))), exc


# ── prints ──
PRINTS = [("Q4 2013", "GE54"), ("Q1 2014", "GE56"), ("Q2 2014", "GE57"), ("Q3 2014", "GE58"), ("Q4 2014", "GE59"), ("Q1 2015", "GE62"), ("Q2 2015", "GE64"), ("Q3 2015", "GE66"),
          ("Q4 2015", "GE69"), ("Q1 2016", "GE71"), ("Q2 2016", "GE72"), ("Q3 2016", "GE73"), ("Q4 2016", "GE74"), ("Q1 2017", "GE77"), ("Q2 2017", "GE80"), ("Q3 2017", "GE81")]
REVW = {      # the release's own line on revenues, while the exhibit has sentences
    "GE54": "Fourth-quarter revenues increased 3% to $40.4 billion.", "GE56": "First-quarter revenues decreased 2% to $34.2 billion.",
    "GE57": "Second-quarter revenues increased 3% to $36.2 billion.", "GE58": "Third-quarter revenues increased 1% to $36.2 billion."}
ORDERS = {
    "GE54": "4Q U.S. orders +8%, growth market orders +13%, Europe orders +3%",
    "GE56": "Infrastructure orders for the quarter were $23.7 billion, flat with the year-ago period.",
    "GE57": "Growth market orders +14%, revenues +6%",
    "GE58": "3Q orders +22%, Growth market orders +34%, U.S. orders +25%"}
STATED = {    # growth in words: (total revenues, GECC revenues and their phrase, industrial sales and theirs)
    "GE54": (3, -5, "GECC revenues of $11.1 billion decreased 5% from last year.", 6, "Industrial sales of $28.8 billion increased 6% compared to the fourth quarter of 2012."),
    "GE56": (-2, -8, "GECC revenues of $10.5 billion decreased 8% from last year.", 8, "Industrial sales of $24 billion increased 8% compared to the first quarter of 2013."),
    "GE57": (3, -6, "GECC revenues of $10.2 billion decreased 6% from last year.", 7, "Industrial sales of $26.2 billion increased 7% compared to the second quarter of 2013."),
    "GE58": (1, -1, "GECC revenues of $10.5 billion decreased 1% from last year.", 3, "Industrial sales of $26.0 billion increased 3% compared to the third quarter of 2013.")}
ADD = {       # figures without the charges of April 2015 that the release prints beside the reported ones (shown, not used)
    "GE62": ("$33,104M vs $34,178M without the GE Capital exit impacts, as the release prints it", "$0.27 vs $0.29 without the GE Capital exit impacts, as the release prints it")}
need("GE62", "Consolidated revenues excluding the GE Capital exit impacts | 33,104 | 34,178 | (3)%")
need("GE62", "Earnings (loss) per share, excluding the GE Capital exit impacts | 0.27 | 0.29 | (7)%")
QHEAD = r"^Three [Mm]onths [Ee]nded (?:March|June|September|December) \d+ \| 20"
YHEAD = r"^Twelve [Mm]onths [Ee]nded December 31 \| 20"
CAP = r"(?:GECC|GE Capital) earnings (?:\(loss\) )?from continuing operations"
prints = []


def printed_growth(row):
    """The first percentage of a row as printed ('(58 | )%' in 2017), or None for F, U and a dash."""
    m = re.match(r"[^|]*\|[^|]*\|[^|]*\| ?(?:\((\d+)(?: \| )?\) ?%|(\d+) ?%)", row)
    return None if not m else -int(m[1]) if m[1] else int(m[2])


for qn, sid in PRINTS:
    q, fy = int(qn[1]), int(qn[-4:])
    fin_name = "GE Capital" if (fy, q) >= (2015, 4) else "GECC"
    rows = {}

    def g(label, n, a, key, b=None):
        i, v = find(sid, label, n, a, b)
        rows[key] = norm(ROWS[sid][i])
        return i, v

    def block(a, tag=""):
        i, rev = g(QREV, 6, a, tag + "total revenues", a + 12)
        _, ind = g("Sales of goods and services", 6, a, tag + "sales of goods and services", i)
        _, fe = g(CAP, 4, a, tag + fin_name + " earnings from continuing operations", i)
        assert norm(ROWS[sid][at(sid, CAP, a)]).startswith(fin_name), (sid, fin_name)
        prov = None
        if any(re.match("Provision for losses on financing receivables", l) for l in ROWS[sid][i:i + 14]):
            _, prov = g("Provision for losses on financing receivables", 2, i, tag + "provision for losses on financing receivables", i + 14)
        j, pti = g("before income taxes", 6, i, tag + "earnings before income taxes", i + 16)
        assert "continuing" in ROWS[sid][j - 1].lower(), (sid, ROWS[sid][j - 1])
        _, tax = g(r"Benefit \(provision\) for income taxes", 6, j, tag + "income taxes", j + 2)
        k, eps = g(r"Diluted earnings (?:\(loss\) )?per share", 2, j, tag + "diluted eps from continuing operations", j + 40)
        head = " ".join(ROWS[sid][k - 2:k]).lower()
        assert "per-share amounts" in head and "continuing" in head.split("per-share amounts")[1], (sid, head)
        s = at(sid, r"^Total average equivalent shares", k)
        _, sh = g(r"Diluted(?: shares| earnings)?", 2, s, tag + "diluted shares", s + 3)
        growth = printed_growth(rows[tag + "total revenues"])
        assert growth is None or abs(pct(rev[1], rev[0]) - growth) <= 0.55, (sid, growth, rev)
        return dict(rev=rev, ind=ind, pti=pti, tax=tax, eps=eps, sh=sh, fe=fe, prov=prov)

    load(sid)
    a = at(sid, QHEAD)
    assert QEND[q] in ROWS[sid][a] and f"| {fy} | {fy - 1} |" in ROWS[sid][a], (sid, ROWS[sid][a])
    B = block(a)
    sm = at(sid, r"(?i)^Summary of Operating Segments")
    _, sp = g(r"Total segment profit(?: \(loss\))?", 2, sm, "total segment profit", sm + 40)
    cash = g(r"Cash (?:&|and) marketable securities", 1, 0, "cash and marketable securities")[1][0]
    rev, ind, fin, pti, eps, prov = B["rev"], B["ind"][2:4], B["rev"][4:6], B["pti"], B["eps"], B["prov"]
    raw = {"rev_m": rev[0], "rev_prior_m": rev[1], "ind_m": ind[0], "ind_prior_m": ind[1], "fin_m": fin[0], "fin_prior_m": fin[1], "sp_m": sp[0], "sp_prior_m": sp[1],
           "pti_m": pti[0], "pti_prior_m": pti[1], "eps_q": eps[0], "eps_q_prior": eps[1], "dil_sh_m": B["sh"][0]}
    segm, ptm = mg(sp[0], rev[0]), mg(pti[0], rev[0])
    m_ = lambda v: f"${v:,.0f}M" if v >= 0 else f"$({-v:,.0f})M"
    e_ = lambda v: f"${v:.2f}" if v >= 0 else f"$({-v:.2f})"
    d = dt.date.fromisoformat(pub(sid))
    P = {"quarter": qn, "fy": fy, "q": q, "published": pub(sid), "source": sid, "release": f"{MON[d.month - 1]} {d.day}", "release_time": SOURCES[sid]["filed"], "raw": raw, "rows": rows,
         "sales_b": round(rev[0] / 1000, 3), "sales_pct": pct(rev[1], rev[0]) + 0.0, "ind_pct": pct(ind[1], ind[0]), "fin_pct": pct(fin[1], fin[0]),
         "segm": segm, "segm_bp": round((segm - mg(sp[1], rev[1])) * 100 + 0.0, 1), "ptm": ptm, "ptm_bp": round((ptm - mg(pti[1], rev[1])) * 100 + 0.0, 1),
         "eps_q": eps[0], "eps_q_prior": eps[1], "diluted_shares_m": B["sh"][0],
         "sales_note": f"revenues {m_(rev[0])} vs {m_(rev[1])} a year earlier" + (f" ('{need(sid, REVW[sid]).rstrip('.;')}')" if sid in REVW else "") + (f" ({ADD[sid][0]})" if sid in ADD else ""),
         "seg_note": f"industrial sales {m_(ind[0])} vs {m_(ind[1])}, {fin_name} revenues {m_(fin[0])} vs {m_(fin[1])}; {fin_name} earnings from continuing operations "
                     f"{m_(B['fe'][2])} vs {m_(B['fe'][3])}" + (f", its provision for losses on financing receivables ${prov[0]:,.0f}M vs ${prov[1]:,.0f}M" if prov else ""),
         "margin_note": f"total segment profit {m_(sp[0])} vs {m_(sp[1])}, earnings from continuing operations before income taxes {m_(pti[0])} vs {m_(pti[1])}",
         "eps_note": f"diluted, continuing operations, {e_(eps[0])} vs {e_(eps[1])}" + (f" ({ADD[sid][1]})" if sid in ADD else ""),
         "orders_note": f"'{need(sid, ORDERS[sid]).rstrip('.,;')}'" if sid in ORDERS else "no figure on orders (the exhibit filed is the tables alone)",
         "cash_note": f"cash and marketable securities ${cash:g}B at {QEND[q]}, {fy}", "next_print": NEXT[q], "source_title": SRC[sid][3], "fin_name": fin_name}
    if sid not in ORDERS:
        assert not re.search(r"(?i)\borders\b|\bbacklog\b", re.sub(r"We define \"Industrial CFOA\".*?\.\s", "", TXT[sid]).split("Financial Measures That Supplement GAAP")[0]), (sid, "orders or backlog in the tables")
    if sid in STATED:
        st = STATED[sid]
        for key, v, phrase in (("sales_pct", st[0], None), ("fin_pct", st[1], st[2]), ("ind_pct", st[3], st[4])):
            assert abs(P[key] - v) <= 0.6, (sid, key, P[key], v)
            phrase and need(sid, phrase)
    ago = by[f"Q{q} {fy - 1}"]
    moved = {k: round(raw[k[:-2] + "_prior_m"] / ago["raw"][k] - 1, 4) for k in ("rev_m", "ind_m", "fin_m", "sp_m")}
    print(qn, "year-ago quarter against its own release:", moved, "EPS", raw["eps_q_prior"], ago["raw"]["eps_q"])
    # industrial sales keep their basis; the financial side loses its businesses to discontinued operations from the Q1 2015 release on
    assert abs(moved["ind_m"]) < 0.01, (qn, moved)
    if (fy, q) < (2015, 1) or fy == 2017:
        assert all(abs(x) < 0.045 for x in moved.values()), (qn, moved)
    else:
        assert all(-0.8 < moved[k] < 0.01 for k in ("rev_m", "fin_m")), (qn, moved)
    if q == 4:
        Y = block(at(sid, YHEAD), "year: ")
        spy = find(sid, r"Total segment profit(?: \(loss\))?", 4, sm, sm + 40)[1][2:4]
        k = f"FY{fy % 100:02d}"
        tx = -Y["tax"][0]
        out = fy == 2015
        P["fy_actual"] = {"fy": fy, "fy_label": k, "eps_normalized": None if out else Y["eps"][0], "revenue_usd_b": r4(Y["rev"][0] / 1000), "diluted_shares_m": Y["sh"][0],
                          "op_margin": mg(spy[0], Y["rev"][0]), "op_margin_note": f"{k} total segment profit {m_(spy[0])} / revenues ${Y['rev'][0]:,.0f}M ({qn} release)",
                          "pretax_margin": mg(Y["pti"][0], Y["rev"][0]),
                          "pretax_margin_note": f"{k} earnings from continuing operations before income taxes ${Y['pti'][0]:,.0f}M / revenues ${Y['rev'][0]:,.0f}M ({qn} release)",
                          "tax_rate": r4(tx / Y["pti"][0]), "tax_note": f"{k} {'provision for' if tx > 0 else 'benefit from'} income taxes ${abs(tx):,.0f}M / earnings before income taxes ${Y['pti'][0]:,.0f}M",
                          "sales_growth": pct(Y["rev"][1], Y["rev"][0]), "groups": lines(sid, LINES[fy], 4, 2, sm),
                          "groups_basis": f"{k} segment revenues ({qn} release)",
                          "normalization_note": f"{k} is excluded: {EXC[sid]}" if out else f"{k} ${Y['eps'][0]:.2f} from the {qn} release's full year, as reported, until the 10-K"}
        if out:
            P["fy_actual"]["excluded_note"] = EXC[sid]
            P["fy_actual"]["excluded_source"] = "GE67"
            assert Y["eps"][0] == 0.17
        kid = next(s for s in E_ORDER if pub(s) < pub(sid))
        was, now_ = FIVE[kid][fy - 1], {"eps_normalized": Y["eps"][1], "revenue_usd_b": r4(Y["rev"][1] / 1000), "diluted_shares_m": Y["sh"][1]}
        assert SHARES[kid][fy - 1] == Y["sh"][1], qn
        if (was["eps"], was["rev"]) != (Y["eps"][1], Y["rev"][1]):
            P["fy_actual"]["restates"] = {str(fy - 1): now_}
            P["fy_actual"]["normalization_note"] += f"; FY{(fy - 1) % 100:02d} ${Y['eps'][1]:.2f} as that release restates it for discontinued operations"
            print("  restates", fy - 1, was, "->", now_)
    by[qn] = P
    prints.append(P)

# no other year has listed one-off items near half its income: 2013's gains on NBCUniversal and its real estate ($0.15) and 2016's on
# Appliances ($1.8 billion), each beside restructuring charges, against $1.47 and $1.00
need("GE56", "NBCU gain/income | (0.10)"), need("GE56", "GECC 30 Rock gain | (0.05)")
need("GE75", "recognized an after-tax gain of $1.8 billion in 2016"), need("GE75", "For 2016, restructuring and other charges were $3.6 billion")
assert 0.15 < 0.5 * (1.47 - 0.15) and 1.8 / 9.130 < 0.5 * (1.00 - 1.8 / 9.130) and 3.6 / 9.130 < 0.5 * (1.00 + 3.6 / 9.130)

# ── guides: words, and ranges on bases of their own ──
W = "words: no figure for the company"
T17 = "2017 Industrial operating + Verticals EPS Target $1.60-1.70"
X17 = ["1) Non-operating pension cost, which we estimate to be approximately $(0.16) – (0.17) per share.", "2) Capital Other continuing earnings (excluding Verticals), which we estimate to be approximately $(0.03) – (0.12) per share.",
       "The company cannot provide an equivalent GAAP EPS guidance range without unreasonable effort"]
O17 = "$1.60-1.70 for 'Industrial operating + Verticals EPS', before non-operating pension cost and the rest of GE Capital; the company gives no equivalent GAAP range"
N17 = "a target on a basis of its own, not reported EPS"
GUIDES = [
    dict(fy=2014, sid="GE54", doc="Q4 2013 release", quote="We are well positioned to achieve our framework for 2014.", note=W),
    dict(fy=2014, sid="GE56", doc="Q1 2014 release", quote="our 2014 framework remains unchanged", note=W),
    dict(fy=2014, sid="GE57", doc="Q2 2014 release", quote="Our total-year framework is on track", note=W),
    dict(fy=2014, sid="GE58", doc="Q3 2014 release", quote="GE expects industrial organic revenue growth for the year to be at the higher end of the 4-7% range.", note="the industrial side alone, before acquisitions, disposals and currencies"),
    dict(fy=2015, sid="GE61", doc="8-K of April 10, 2015", quote="Industrial businesses remain on track for operating earnings per share of $1.10-$1.20 in 2015, in line with expectations", note="the industrial businesses alone, before part of the pension cost",
         other="$1.10-1.20 for the operating EPS of the industrial businesses alone"),
    dict(fy=2017, sid="GE75", doc="FY2016 10-K", quote=T17, more=X17, note=N17, other=O17),
    dict(fy=2017, sid="GE76", doc="8-K of March 22, 2017", quote="disclosed its investor framework to set an Industrial operating profit-(a) target of $17.2 billion for 2017, consistent with the Company's total-year outlook",
         note="the industrial side's operating profit before interest, tax, restructuring and part of the pension cost"),
    dict(fy=2017, sid="GE77", doc="Q1 2017 release", quote=T17, more=X17, note=N17, other=O17),
    dict(fy=2017, sid="GE78", doc="8-K of June 12, 2017", quote="GE's 2017 Framework Remains Unchanged", note=W),
    dict(fy=2017, sid="GE80", doc="Q2 2017 release", quote=T17, more=X17, note=N17, other=O17),
    dict(fy=2017, sid="GE82", doc="Q3 2017 10-Q", note="no figure for 2017; the release of October 20 prints no target",
         quote="On November 13, 2017, Mr. Flannery will present to investors outlining, among other items, the results of the business assessment, cost reduction actions, capital allocation and 2018 outlook."),
]
assert "Target $" not in (load("GE81") and TXT["GE81"]) and "EPS target" not in TXT["GE81"]
guides = []
for x in GUIDES:
    for t in [x["quote"]] + x.get("more", []):
        need(x["sid"], t)
    guides.append({"fy": x["fy"], "published": pub(x["sid"]), "source": x["sid"], "doc": x["doc"], "quote": x["quote"].rstrip("."), "more_quotes": x.get("more", []), "eps_guide": None,
                   "eps_guide_note": None, "eps_bound": None, "rev_guide_usd_b": None, "note": x["note"]})
    if x.get("other"):
        guides[-1]["eps_other"] = x["other"]

# ── dividends: each rate from the first GE filing that states it in numbers ──
DIV = []
for sid, r, t in (("GE54", 0.22, "During the quarter, GE announced a 16% increase in its quarterly dividend to $0.22 per share, the fifth increase in just over three years."),
                  ("GE59", 0.23, "Dividends declared per common share | 0.23 | 0.22 | 5%"), ("GE74", 0.24, "Dividends declared per common share | 0.24 | 0.23 | 4%")):
    DIV.append({"published": pub(sid), "source": sid, "quarterly": r, "note": f"${r:.2f} a quarter: '{need(sid, t).rstrip('.')}' ({next(p['quarter'] for p in prints if p['source'] == sid)} release)"})

# ── vintages ──
L13 = "aircraft engines, power generation, oil and gas production equipment, household appliances, medical imaging, business and consumer financing"
L15 = "aircraft engines, power generation, oil and gas production equipment, medical imaging, financing and industrial products"
B13 = "We are one of the largest and most diversified infrastructure and financial services corporations in the world."
B15 = "We are a global digital industrial company, transforming industry with software-defined machines and solutions that are connected, responsive and predictive."
INFO = {      # 10-K: its header line, its sentence on the business, its dividend, its words on the airline industry
    "GE55": (L13, B13, 0.22, "on February 7, 2014, our Board of Directors approved a quarterly dividend of $0.22 per share of common stock", "the airline industry is highly cyclical"),
    "GE60": (L13, B13, 0.23, "On February 6, 2015, our Board of Directors approved a quarterly dividend of $0.23 per share of common stock", "the airline industry is highly cyclical"),
    "GE70": (L15, B15, 0.23, "On February 12, 2016, our Board of Directors approved a quarterly dividend of $0.23 per share of common stock", "the airline industry is highly cyclical"),
    "GE75": (L15, B15, 0.24, "On February 10, 2017, our Board of Directors approved a quarterly dividend of $0.24 per share of common stock", "The airline industry, for example, is highly cyclical")}
INFO["GE63"] = INFO["GE65"] = INFO["GE60"]
DOC = {"GE55": "FY2013 10-K", "GE60": "FY2014 10-K", "GE63": "8-K of May 8, 2015", "GE65": "8-K of August 7, 2015", "GE70": "FY2015 10-K", "GE75": "FY2016 10-K"}
KQ = {**{s: s for s in ("GE55", "GE60", "GE70", "GE75")}, "GE63": "GE60", "GE65": "GE60"}      # the 10-K whose sentences a vintage quotes
OILGAS = "sells equipment and services to oil and gas producers"
need("GE70", "We continue to lead in technology innovation with greater focus on productivity based technology, services, and IT/cloud-based solutions as healthcare providers seek greater productivity and efficiency.")
need("GE70", "emerging low carbon technologies"), need("GE75", "renewable energy is increasingly able to compete with fossil fuels")
WORDS = {}
for sid in ("GE55", "GE60", "GE70", "GE75"):
    n = lambda w: len(re.findall(rf"(?i)\b{w}", TXT[sid]))
    assert n("e-commerce") == n("electronic commerce") == n("streaming") == 0, sid
    k = DOC[sid]
    assert (n(r"cloud\b") > 0) == (sid in ("GE70", "GE75")), sid
    assert (n("fossil") + n(r"low carbon\b") + n("decarboni") > 0) == (sid in ("GE70", "GE75")), sid
    WORDS[sid] = {"CLOUD": f"the {k} uses the word cloud for GE's own offerings only" if sid in ("GE70", "GE75") else f"the {k} does not use the word cloud",
                  "ECOMMERCE": f"the {k} does not use the word e-commerce", "STREAMING": f"the {k} does not use the word streaming, and GE sold its last interest in NBCUniversal in 2013",
                  "ENERGY_TRANSITION": f"GE's oil and gas segment {OILGAS}" + {"GE70": f", and the {k} names 'emerging low carbon technologies' among GE's own offerings",
                                       "GE75": f", and the {k} says 'renewable energy is increasingly able to compete with fossil fuels' of a market GE sells to"}.get(sid, "")}
VINT = []
for sid, y in REPORT.items():
    doc, k, kq = DOC[sid], f"FY{y % 100:02d}", KQ[sid]
    line, biz, dq, dt_, air = INFO[sid]
    eps, rev, sh, de, ds, srcs, exc = history(sid, y)
    load(kq)
    econ = need(kq, re.search(r"They are also affected by local economic environments, including [^.]*\.", TXT[kq])[0])
    need(kq, air), need(kq, dt_), need(kq, biz)
    assert len(re.findall(r"(?i)\bcyclical\b", TXT[kq])) == 1, sid
    sp, own, (tx, ptx) = SG[sid][y], ST[sid][y], TAXP[sid]
    if y == 2013:
        cf = find(sid, r"GE cash from operating activities \(GE CFOA\)(?: ?\([a-z]\))?", 3)[1][0]
    else:
        cf = round(find(sid, r"Cash from GE's operating activities,? ?(?:as reported|\(continuing operations\)(?: \(GAAP\))?)", 2)[1][0] / 1000, 1)
    tr = find(sid, r"Net dispositions \(purchases\) of GE shares for treasury", 3)[1][0]
    ret = f"net {'purchases' if tr < 0 else 'dispositions'} of GE shares ${abs(tr):,.0f}M in {y}"
    if y == 2015:
        need("GE70", "the Company accepted 671,366,809 shares of GE common stock from its shareholders in exchange for 705,270,833 shares of Synchrony Financial common stock")
        ret += ", and 671.4M shares taken in exchange for Synchrony Financial"
    cap = "GE Capital" if y >= 2015 else "GECC"
    v = {
        "published": pub(sid), "doc": doc, "sources": list(dict.fromkeys(srcs + [kq])), "company": COMPANY, "exchange": "NYSE", "symbol": "GE", "business_line": line, "fy_label": k,
        "fiscal_year_ends": {yy: f"{yy}-12-31" for yy in rev}, "eps_normalized": eps, "revenue_usd_b": rev, "diluted_shares_m": sh, "eps_detail": de, "shares_detail": ds, "eps_excluded": exc,
        "shares_note": "average diluted shares, millions", "normalization": NORM + "".join(f"; {yy} is excluded: {t}" for yy, t in exc.items()), "pe_window_start": f"{y - 9}-01-01",
        "prev_fy_op_margin": mg(sp["sp"], sp["rev"]), "prev_fy_op_margin_note": f"{k} total segment profit ${sp['sp']:,.0f}M / revenues ${sp['rev']:,.0f}M ({doc})",
        "check_pretax_margin": mg(own["pti"], own["rev"]), "check_pretax_note": f"{k} earnings from continuing operations before income taxes ${own['pti']:,.0f}M / revenues ${own['rev']:,.0f}M ({doc})",
        "tax_rate": r4(-tx / ptx), "tax_note": f"{k} {'income taxes' if tx < 0 else 'income tax benefit'} ${abs(tx):,.0f}M / earnings before income taxes ${ptx:,.0f}M ({doc})", "prev_fy_sales_growth": pct(rev[str(y - 1)], rev[str(y)]),
        "dividend_annual": round(dq * 4, 4), "dividend_note": f"${dq:.2f} a quarter: '{dt_}' ({DOC[kq]})", "cash_label": k, "cash_flow_b": cf,
        "cash_note": f"cash from GE's operating activities, dividends from {cap} included ({doc})",
        "cash_return_text": ret, "groups": report_groups(sid, y), "groups_basis": f"{k} segment revenues ({doc})",
        "margin_signal_name": "Pre-tax margin change", "kind": "DURABLE", "kind_text": "A diversified industrial and financial company",
        "why": f"'{biz}' '{econ}' ({DOC[kq]}). The {DOC[kq]} calls the airline industry, a customer, 'highly cyclical' but not the business itself, so DURABLE (the kind changes the class label only)",
        "cloud_words": WORDS[kq]["CLOUD"], "theme_words": {t: w for t, w in WORDS[kq].items() if t != "CLOUD"}}
    VINT.append(v)
for p in prints:                                # the full year of a Q4 release is the 10-K's that follows
    x = p.get("fy_actual")
    if x:
        v, y = next(v for v in VINT if v["doc"] == f"FY{x['fy']} 10-K"), str(x["fy"])
        for k in ("revenue_usd_b", "diluted_shares_m"):
            assert v[k][y] == x[k], (p["quarter"], k, v[k][y], x[k])
        assert v["eps_normalized"].get(y) == x["eps_normalized"], p["quarter"]
        assert (v["prev_fy_op_margin"], v["check_pretax_margin"], v["tax_rate"], sorted(v["groups"])) == (x["op_margin"], x["pretax_margin"], x["tax_rate"], sorted(x["groups"])), p["quarter"]

need("GE68", "On November 17, 2015, General Electric Company (the \"Company\" or \"GE\") completed the previously announced split-off of Synchrony Financial")
need("GE79", "On July 3, 2017, GE completed the previously announced combination of GE’s Oil & Gas business"), need("GE79", "in exchange for 62.5% of the ownership interest in the new combined company")
LINES_BIZ = [{"published": pub("GE68"), "source": "GE68", "business_line": "aircraft engines, power generation, oil and gas production equipment, household appliances, medical imaging, business financing",
              "note": "'completed the previously announced split-off of Synchrony Financial' on November 17, 2015"},
             {"published": pub("GE79"), "source": "GE79", "business_line": "aircraft engines, power generation, medical imaging, financing and industrial products, 62.5% of an oil and gas services company",
              "note": "'62.5% of the ownership interest in the new combined company' with Baker Hughes from July 3, 2017"}]

# ── prices: the 10-Ks of these years show their price ranges as a picture. The monthly average prices GE paid for its shares, each inside
#    that month's own range of trading prices, stand in (September 2016, 0.6% above its high, holds an accelerated repurchase); the quarterly ranges of 2013 are checked by gen_ge_2010.py ──
M = "January|February|March|April|May|June|July|August|September|October|November|December"
n_, bad = 0, []
for a, r in sorted(ACC.items(), key=lambda x: x[1][0]):
    if r[2] == "10-Q" and "2014-01-01" <= r[0] <= "2017-12-31":
        SRC["GE_Q"] = (a, "tenq", "10-Q", "", "")
        TXT.pop("GE_Q", None)
        load("GE_Q")
        end = dt.date.fromisoformat(r[0])
        for l in ROWS["GE_Q"]:
            m = re.match(rf"({M})\b[^|]*\|(.*)", l)
            v = cells(l) if m else []
            if len(v) >= 2 and v[0] > 10 and 15 < v[1] < 40:
                y_ = end.year
                mon = f"{y_}-{M.split('|').index(m[1]) + 1:02d}"
                ds_ = [d for d in DAYS if d.startswith(mon)]
                lo, hi = min(PX[d][1] for d in ds_) * LATER, max(PX[d][0] for d in ds_) * LATER
                n_ += 1
                if not lo * 0.988 <= v[1] <= hi * 1.012:      # the tolerance of the quarterly highs and lows
                    bad.append((r[0], l[:80], round(lo, 2), round(hi, 2)))
SRC.pop("GE_Q", None)
print("2014-2017 prices:", n_, "monthly average prices paid for shares, outside the month's trading range:", bad)
assert n_ >= 24 and not bad

facts = {**old, "_doc": old["_doc"].replace("gen_ge_2010.py (2008-2009: gen_ge.py)", "gen_ge_2014.py (2008-2009: gen_ge.py; 2010-2013: gen_ge_2010.py)"), "sources": SOURCES,
         "history_vintages": old["history_vintages"] + VINT, "prints": old["prints"] + prints, "guides": old["guides"] + guides, "dividends": old["dividends"] + DIV,
         "business_lines": old["business_lines"] + LINES_BIZ}
facts = json.loads(json.dumps(facts))
for k in old:                                    # every earlier fact unchanged, in place
    if k in ("history_vintages", "prints", "guides", "dividends", "business_lines"):
        assert facts[k][:len(old[k])] == old[k] and [x["published"] for x in facts[k]] == sorted(x["published"] for x in facts[k]), k
    elif k == "sources":
        assert all(facts[k][s] == x for s, x in old[k].items())
    elif k != "_doc":
        assert facts[k] == old[k], k
if "--check" in ARGS:
    same = json.load(open(OUT, encoding="utf-8")) == facts
    print("fact sheet", "unchanged" if same else "DIFFERS")
    sys.exit(not same)
with open(OUT, "w", encoding="utf-8") as fh:
    json.dump(facts, fh, ensure_ascii=False, indent=1)
    fh.write("\n")
with open(os.path.join(DIR, "checklist.json"), "w", encoding="utf-8") as fh:
    json.dump({f: c for f, c in G["CHECK"].items()}, fh, ensure_ascii=False, indent=1)
print(f"{len(SOURCES)} sources, {len(facts['history_vintages'])} vintages, {len(facts['prints'])} prints, {len(facts['guides'])} guides, {sum(map(len, G['CHECK'].values()))} strings on the checklist")
for v in VINT:
    print(v["published"], v["doc"], v["eps_normalized"], v["revenue_usd_b"], v["diluted_shares_m"], v["prev_fy_op_margin"], v["check_pretax_margin"], v["tax_rate"], v["cash_flow_b"], v["cash_return_text"], v["dividend_note"])
for p in prints:
    print(p["published"], p["quarter"], {k: p[k] for k in ("sales_b", "sales_pct", "ind_pct", "fin_pct", "segm", "segm_bp", "ptm", "ptm_bp", "eps_q", "eps_q_prior", "diluted_shares_m")})
