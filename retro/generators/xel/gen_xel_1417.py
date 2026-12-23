#!/usr/bin/env python3
"""Extend retro/facts/XEL.json with 2014-2017 (filings accepted 2014-01-01 to 2017-12-31), asserting that every earlier fact is
unchanged. Same discipline as gen_xel.py and gen_xel_1013.py: Xcel Energy Inc.'s consolidated figures and per-share data only (the
subsidiaries' own filings and securities never used); each raw figure is read from its own labelled row (the row text is kept in the
fact and written to the verbatim checklist); every rate, margin and change is computed, never typed; every quoted sentence or table
fragment is asserted present in its own filing word for word. Only filings accepted on or before 2017-12-31 are read. The downloads
(keep them outside the repo, e.g. the session scratchpad):

    python3 retro/tools/edgar.py index 72903 <dir>
    python3 retro/tools/edgar.py fetch 72903 <dir> --from 2014-01-01 --to 2017-12-31 --forms 8-K 8-K/A 10-K 10-K/A

    python3 -I retro/generators/xel/gen_xel_1417.py --filings <dir> --facts-in <the 2008-2013 sheet> [--out retro/facts/XEL.json]
    python3 -I retro/tools/verbatim.py <dir>/checklist_xel_1417.json

(The 2008-2013 sheet is the committed retro/facts/XEL.json before this batch, or gen_xel.py then gen_xel_1013.py rerun on their own
downloads.) What the batch reads and decides is in retro/README.md, "XEL 2014-2017". Later ranges append the same way (a gen_xel_1821.py
reading this sheet), keeping every source id and fact written here.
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
CIK = 72903
ROWS = {r[3]: r for r in json.load(open(os.path.join(SP, "allrows.json")))}
chart = retro_tool.chart("XEL")
off = chart["meta"]["gmtoffset"]
TDAYS = sorted({dt.datetime.fromtimestamp(t + off, dt.timezone.utc).date().isoformat()
                for t, c in zip(chart["timestamp"], chart["indicators"]["quote"][0]["close"]) if c is not None})
old = json.load(open(A.facts_in or os.path.join(REPO, "retro", "facts", "XEL.json"), encoding="utf-8"))
assert all(s["published"] <= "2013-12-31" for s in old["sources"].values()), "--facts-in must be the 2008-2013 sheet"
f = copy.deepcopy(old)
CHECK = {}
TEXT = {}


def path(acc, pat):
    hits = glob.glob(os.path.join(SP, "*", acc, pat))
    assert len(hits) == 1, (acc, pat, hits)
    return hits[0]


def text(p):
    if p not in TEXT:
        with open(p, encoding="utf-8", errors="replace") as fh:
            raw = fh.read()
        TEXT[p] = (re.sub(r"\s+", " ", raw), raw.splitlines())
    return TEXT[p]


def quote(p, s):
    """A sentence or fragment, word for word in its filing (whitespace collapsed); added to the checklist."""
    assert re.sub(r"\s+", " ", s) in text(p)[0], (os.path.basename(p), s[:120])
    CHECK.setdefault(p, []).append(s)
    return s


def num(t):
    t = t.replace(",", "").replace("$", "").replace(" ", "").replace("%", "").replace("¢", "").strip()
    if t in ("—", "--", "–", "-", ""):
        return 0.0
    neg = t.startswith("(") and t.endswith(")")
    return -float(t.strip("()")) if neg else float(t)


NUMCELL = re.compile(r"^\(?-?\$?\s*(\d[\d,]*(\.\d+)?|\.\d+)\)?%?$|^[—–-]$")
NOTE = re.compile(r"^(\([a-z]\))+$")


def cells_of(line):
    line = re.sub(r"\$ \| ", "", line)
    line = re.sub(r"\$ (?=[\d(])", "", line)
    return [c.strip() for c in line.split("|")]


def row(p, label, anchor=None, after=None, n=None, start=0):
    """The first row of a converted filing whose label matches `label` (a regex on the first cell), at or after the first line
    matching `anchor` (and then `after`), whose other cells are numbers (footnote markers like '(a)' dropped); returns (numbers, the
    row's text, its line index). The row goes to the checklist."""
    lines = text(p)[1]
    i = start
    for a in [x for x in (anchor, after) if x]:
        i = next(k for k in range(i, len(lines)) if re.search(a, lines[k]))
    for k in range(i, len(lines)):
        cells = cells_of(lines[k])
        rest = [c for c in cells[1:] if c and not NOTE.match(c)]
        if re.fullmatch(label, cells[0]) and rest and all(NUMCELL.match(c) for c in rest):
            vals = [num(c) for c in rest]
            if n is None or len(vals) == n:
                CHECK.setdefault(p, []).append(lines[k])
                return vals, lines[k], k
    raise AssertionError((os.path.basename(p), label, anchor, after))


def has_row(p, label, start=0):
    try:
        row(p, label, start=start)
        CHECK[p].pop()
        return True
    except (AssertionError, StopIteration):
        return False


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


S = f["sources"]


def src(sid, acc, title, supports):
    assert sid not in old["sources"], sid
    day, when = pub(acc)
    S[sid] = {"published": day, "filed": when, "title": title,
              "url": f"https://www.sec.gov/Archives/edgar/data/{CIK}/{acc.replace('-', '')}/{acc}.txt", "supports": supports}
    return sid


g1 = lambda a, b: round((b / a - 1) * 100 + 0.0, 1) if a > 0 else round((b - a) / abs(a) * 100 + 0.0, 1)   # over a loss's |value| (CAT)
mg = lambda x, rev: round(x / rev * 100 + 0.0, 2)
usd = lambda x: f"${x:.2f}" if x >= 0 else f"$({-x:.2f})"

# ── the earnings releases (the prints). From the Q4 2013 release every earnings 8-K was accepted after the close (17:38-19:42 ET), so
# each counts from the next trading day (the acceptance-time rule); none lands on a Friday ─────────────────────────────────────────
REL = [("XE46", "0000072903-14-000004", "Q4 2013", 2013, 4, "Jan 30", "Q1 print (late April or early May)"),
       ("XE47", "0000072903-14-000025", "Q1 2014", 2014, 1, "May 1", "Q2 print (late July)"),
       ("XE48", "0000072903-14-000059", "Q2 2014", 2014, 2, "Jul 31", "Q3 print (late October)"),
       ("XE49", "0000072903-14-000083", "Q3 2014", 2014, 3, "Oct 30", "Q4 print (late January)"),
       ("XE50", "0000072903-15-000006", "Q4 2014", 2014, 4, "Jan 29", "Q1 print (late April)"),
       ("XE51", "0000072903-15-000025", "Q1 2015", 2015, 1, "Apr 30", "Q2 print (late July)"),
       ("XE52", "0000072903-15-000069", "Q2 2015", 2015, 2, "Jul 30", "Q3 print (late October)"),
       ("XE53", "0000072903-15-000096", "Q3 2015", 2015, 3, "Oct 29", "Q4 print (late January)"),
       ("XE54", "0000072903-16-000115", "Q4 2015", 2015, 4, "Jan 28", "Q1 print (late April or early May)"),
       ("XE55", "0000072903-16-000133", "Q1 2016", 2016, 1, "May 9", "Q2 print (late July or early August)"),
       ("XE56", "0000072903-16-000154", "Q2 2016", 2016, 2, "Aug 3", "Q3 print (late October)"),
       ("XE57", "0000072903-16-000168", "Q3 2016", 2016, 3, "Oct 27", "Q4 print (late January or early February)"),
       ("XE58", "0000072903-17-000003", "Q4 2016", 2016, 4, "Feb 2", "Q1 print (late April)"),
       ("XE59", "0000072903-17-000013", "Q1 2017", 2017, 1, "Apr 27", "Q2 print (late July)"),
       ("XE60", "0000072903-17-000041", "Q2 2017", 2017, 2, "Jul 27", "Q3 print (late October)"),
       ("XE61", "0000072903-17-000059", "Q3 2017", 2017, 3, "Oct 26", "Q4 print (late January or early February)")]
for sid, acc, qtr, fy, qn, rel, nxt in REL:
    src(sid, acc, f"Xcel Energy {qtr} earnings release (8-K exhibit 99.01)", f"the {qtr} print")
RP = {r[2]: path(r[1], "EX-99*.rows.txt") for r in REL}
RSID = {r[2]: r[0] for r in REL}
for sid, acc, qtr, fy, qn, rel, nxt in REL:      # the release's own dateline (the date it counts from)
    assert rel.replace(" ", "") in text(RP[qtr])[0][:200].replace(" ", "").replace(".", "").replace("April", "Apr").replace(
        "July", "Jul").replace("Aug", "Aug").replace("May", "May"), (qtr, rel)

TENK = {2013: ("XE62", "0000072903-14-000009"), 2014: ("XE63", "0000072903-15-000011"), 2015: ("XE64", "0000072903-16-000123"),
        2016: ("XE65", "0000072903-17-000008")}
for fy, (sid, acc) in TENK.items():
    src(sid, acc, f"Xcel Energy Inc. FY{fy} 10-K", f"history vintage FY{fy} (selected data, statement of income, cash flows); the 'why'")
D = {fy: path(acc, "10-K__*.rows.txt") for fy, (sid, acc) in TENK.items()}

# the company's ongoing EPS for the years the Q4 releases reconcile (the 2008 decision, as in 2009-2012)
ONG_ROW = r"Ongoing ?(\(a\) )?diluted (earnings per share|EPS)( \(a\))?"


def ongoing(p):
    """The release's first ongoing diluted EPS row (the headline reconciliation), or None (a release with no reconciliation)."""
    return row(p, ONG_ROW) if has_row(p, ONG_ROW) else None


Q13 = quote(RP["Q4 2013"], "2013 GAAP earnings include a $0.04 per share charge for a potential SPS customer refund based on FERC orders "
            "issued in August 2013. 2012 GAAP earnings reflect the $0.03 per share positive impact for a tax benefit associated with "
            "federal subsidies for prescription drug plans. Both items are excluded from ongoing earnings.")
Q13r = quote(RP["Q4 2013"], "SPS 2004 FERC complaint case orders (a) | — | — | (0.04) | —")
Q15r = quote(RP["Q4 2015"], "Loss on Monticello life cycle management/extended power uprate project (a) | — | — | (0.16) | —")
Q15w = quote(path("0000072903-15-000008", "8-K__*.rows.txt"), "it is anticipated that the associated charge would be excluded from "
                                                              "ongoing earnings.")
ONG_FY = {}
for qtr, y in (("Q4 2013", 2013), ("Q4 2014", 2014), ("Q4 2015", 2015), ("Q4 2016", 2016)):
    v_, r_, _ = ongoing(RP[qtr])
    ONG_FY[y] = (v_[2], RSID[qtr], r_)
assert {y: v[0] for y, v in ONG_FY.items()} == {2013: 1.95, 2014: 2.03, 2015: 2.09, 2016: 2.21}
ONG_NOTE = {
    2013: (f"2013 the company's ongoing $1.95 (GAAP $1.91), its one item '{Q13r}', a refund of earlier periods' revenues (read as a "
           f"one-off in 2010-2013): '{Q13}'"),
    2014: "2014 GAAP $2.03, equal to the ongoing figure (the Q4 2014 release lists no 2014 item)",
    2015: (f"2015 the company's ongoing $2.09 (GAAP $1.94), its one item '{Q15r}', the regulators' disallowance of part of the Monticello "
           "project's costs, a write-off"),
    2016: "2016 GAAP $2.21, equal to the ongoing figure (the Q4 2016 release lists no 2016 item)",
}
GAAP_FY = {2013: 1.91, 2014: 2.03, 2015: 1.94, 2016: 2.21}

WHY_HOLD = {2013: ("Xcel Energy Inc. is a public utility holding company. In 2013, Xcel Energy’s operations included the activity of four "
                   "utility subsidiaries that serve electric and natural gas customers in eight states."),
            **{y: ("Xcel Energy Inc. is a public utility holding company. Xcel Energy’s operations included the activity of four utility "
                   "subsidiaries that serve electric and natural gas customers in eight states.") for y in (2014, 2015, 2016)}}
WHY_SEASON = "Our operating results may fluctuate on a seasonal and quarterly basis and can be adversely affected by milder weather."
LISTING = "Xcel Energy Inc.’s common stock is listed on the New York Stock Exchange (NYSE). The trading symbol is XEL."
CLIMATE = "We are subject to physical and financial risks associated with climate change."
BUSINESS = old["history_vintages"][-1]["business_line"]
CLOUD_WORDS = {2013: "In December 2011, the Monticello, Minn. to St. Cloud, Minn. portion of the Monticello, Minn. to Fargo, N.D. project",
               2014: "In April 2014, the St. Cloud, Minn. to Alexandria, Minn. portion of the project was placed in service.",
               2015: "Extreme weather variations and additional factors such as windchill and cloud cover may not be reflected in "
                     "weather-normalized and actual growth estimates.",
               2016: "Extreme weather variations and additional factors such as windchill and cloud cover may not be reflected in "
                     "weather-normalized and actual growth estimates."}
GAS_RES = ("Under the proposal, a wholly-owned subsidiary of PSCo, PSCo Gas Reserves Company (PGRCo), will be formed to partner with "
           "Wexpro, a subsidiary of Questar Corporation, to acquire, develop and operate natural gas producing properties on a 50/50 "
           "joint basis, with production recovered under cost of service pricing through PSCo’s GCA.")
THEME_WORDS = {"ECOMMERCE": ("e-commerce", "ecommerce", "electronic commerce", "online retail"),
               "STREAMING": ("streaming", "cord-cutting", "cord cutting"), "OFFSHORE": ("offshore",)}


def theme_reads(fy, p, low):
    """Each live theme read on the vintage's own 10-K (the WEC, D, AEP and ETR 2014-2017 encoding); the energy transition's scope is
    reserves and refining, and the 10-K's climate risk factor is quoted (text only)."""
    for k, ws in THEME_WORDS.items():
        assert not any(w in low for w in ws), (fy, k, "a theme's words are in the 10-K: read them first")
    assert not re.search(r"refiner(y|ies)|\bcoal reserves\b|\boil reserves\b|proved reserves|\bcoal mines? (owned|operated)", low), fy
    gas = "natural gas reserves" in low
    assert gas == (fy == 2015), (fy, "natural gas reserves words: read them first")
    et = ("out of scope: its scope names oil, gas and coal reserves and refining, and the FY{fy} 10-K names no reserves, mine or refinery "
          "of the company's own (it buys the coal and natural gas its plants and customers use)").format(fy=fy)
    if gas:
        et += (f"; its gas reserves words are a proposal awaiting the CPUC's approval: '{quote(p, GAS_RES)}' (a pending investment is "
               "text until it is made)")
    et += f"; its risk factor '{quote(p, CLIMATE)}' is a cost and weather risk of its own utilities (text only)"
    cloud = ("out of scope: its scope names on-premise IT, and the FY{fy} 10-K's only 'cloud' words are ".format(fy=fy)
             + ("the place name St. Cloud, Minnesota and 'cloud cover' in a weather note" if fy <= 2014 else
                "'cloud cover' in a weather note") + f" ('{quote(p, CLOUD_WORDS[fy])}')")
    return {"CLOUD": cloud,
            "ECOMMERCE": (f"out of scope: its scope names physical retail, malls, grocery and distribution, and the FY{fy} 10-K contains no "
                          "e-commerce words"),
            "STREAMING": f"out of scope: its scope names linear TV and pay-TV, and the FY{fy} 10-K contains no streaming words",
            "ENERGY_TRANSITION": et}


def selected(fy):
    """Item 6 (five years, latest first, millions of dollars and thousands of shares; from FY2013 on net income, no line for
    continuing operations, as no business is discontinued)."""
    p = D[fy]
    lines = text(p)[1]
    k0 = max(k for k, l in enumerate(lines) if re.search(r"^Item 6 — Selected Financial Data$", l))
    out, rows_ = {}, {}
    for key, lab, aft in (("rev", r"Operating revenues", None), ("ni", r"Net income", None),
                          ("sh", r"Diluted", r"^Weighted average common shares outstanding:$"),
                          ("eps", r"Diluted", r"^(Earnings per share|EPS):$"),
                          ("dps", r"Dividends declared per common share", None)):
        v_, r_, _ = row(p, lab, start=k0, after=aft, n=5)
        out[key], rows_[key] = v_, r_
    k7 = next(k for k in range(k0, len(lines)) if lines[k].startswith("Item 7"))
    assert not any("continuing operations" in l.lower() for l in lines[k0:k7]), (fy, "a continuing-operations line: encode it")
    return out, rows_


def statement(fy):
    """The consolidated statement of income's three years (latest first, thousands) and the statement of cash flows."""
    p = D[fy]
    lines = text(p)[1]
    ks = next(k for k, l in enumerate(lines) if l.startswith("Total operating revenues") and len(cells_of(l)) == 4)
    ks = max(k for k in range(ks) if re.match(r"^Operating revenues$", lines[k]))
    assert any("(amounts in thousands, except per share data)" in lines[k] for k in range(ks - 6, ks)), (fy, "the statement's unit")
    out, rows_ = {}, []
    for key, lab in (("el", r"Electric"), ("gas", r"Natural gas"), ("oth", r"Other"), ("rev", r"Total operating revenues"),
                     ("oi", r"Operating income"), ("pti", r"Income before income taxes"),
                     ("tax", r"Income taxes"), ("dil", r"Diluted")):
        v_, r_, _ = row(p, lab, start=ks, n=3)
        out[key] = v_
        rows_.append(r_)
    kc = next(k for k in range(ks, len(lines)) if re.match(r"^Operating activities$", lines[k]))
    for key, lab in (("ocf", r"Net cash provided by operating activities"), ("capex", r"Utility capital/construction expenditures"),
                     ("divp", r"Dividends paid")):
        v_, r_, _ = row(p, lab, start=kc, n=3)
        out[key] = v_
        rows_.append(r_)
    assert abs(out["el"][0] + out["gas"][0] + out["oth"][0] - out["rev"][0]) < 1, (fy, "the revenue lines sum")
    return out, rows_


OLD_ONG = {2008, 2009, 2010, 2011, 2012}    # the company's figures decided in 2008-2013, kept in every vintage


def vintage(fy, prev):
    sid = TENK[fy][0]
    p = D[fy]
    sel, srows = selected(fy)
    s, strows = statement(fy)
    assert abs(s["rev"][0] / 1000 - sel["rev"][0]) <= 1, (fy, "the statement's revenue equals the selected data's (to the million: the "
                                                         "FY2015 10-K prints 11,025 for 11,024,486)")
    assert s["dil"][0] == sel["sh"][0], (fy, "the statement's diluted shares equal the selected data's")
    low = text(p)[0].lower()
    assert "cyclical" not in low, (fy, "a 10-K that says cyclical: decide the kind first")
    clouds = re.findall(r".{0,12}cloud.{0,6}", text(p)[0], re.I)
    assert all(re.search(r"St\. Cloud\b|cloud cover", c) for c in clouds), (fy, "a 'cloud' that is not a place or the weather", clouds)
    why_hold, why_season = quote(p, WHY_HOLD[fy]), quote(p, WHY_SEASON)
    quote(p, LISTING)
    keep = [str(y) for y in range(fy - 9, fy + 1)]
    en, es, eg, rv_, rs_, sh_, ss_ = ({k: prev[x][k] for k in prev[x] if k in keep} for x in
                                      ("eps_normalized", "eps_sources", "eps_gaap", "revenue_usd_b", "revenue_sources",
                                       "diluted_shares_m", "shares_sources"))
    seams = []
    for i, y in enumerate(range(fy, fy - 5, -1)):
        k = str(y)
        if k in prev["eps_gaap"] and prev["eps_gaap"][k] != sel["eps"][i]:
            # the 10-K prints EPS on net income; 2009-2010 keep their EPS from continuing operations (the FY2012 10-K, the latest filing
            # that reports it), the difference their discontinued operations (under a cent and a half)
            assert y <= 2010 and abs(prev["eps_gaap"][k] - sel["eps"][i]) <= 0.011, (fy, y, prev["eps_gaap"][k], sel["eps"][i])
            seams.append(f"{y} {usd(sel['eps'][i])} on net income, {usd(prev['eps_gaap'][k])} from continuing operations kept")
        else:
            eg[k] = sel["eps"][i]
        if k in prev["revenue_usd_b"]:
            assert abs(prev["revenue_usd_b"][k] - sel["rev"][i] / 1000) < 0.0015, (fy, y, "a restated revenue: encode it")
        if k in prev["diluted_shares_m"]:
            assert abs(prev["diluted_shares_m"][k] - sel["sh"][i] / 1000) < 0.002, (fy, y, "restated shares: encode them")
        rv_[k], rs_[k] = sel["rev"][i] / 1000, sid
        sh_[k], ss_[k] = round(sel["sh"][i] / 1000, 3), sid
        if y in ONG_FY:
            en[k], es[k] = ONG_FY[y][0], ONG_FY[y][1]
        elif y in OLD_ONG:
            assert k in prev["eps_normalized"] and es[k] != prev["sources"][0], (fy, y, "the earlier company figure")
        else:
            en[k], es[k] = sel["eps"][i], sid
        if y in GAAP_FY:
            assert sel["eps"][i] == GAAP_FY[y], (fy, y)
    assert sorted(en) == sorted(eg) == sorted(rv_) == sorted(sh_) == keep, (fy, sorted(en), keep)
    tests = {y: t for y, t in prev.get("one_off_tests", {}).items() if y in keep}
    for y in range(2013, fy + 1):
        tests[str(y)] = ONG_NOTE[y] + (": the company's figure, which excludes only a one-off (the ACN rule); the item, "
                                       + {2013: "four", 2015: "sixteen"}[y] + " cents a share, comes nowhere near the one-off tests"
                                       if y in (2013, 2015) else ": no item, kept at GAAP")
    reads = theme_reads(fy, p, low)
    v = {"published": S[sid]["published"],
         "sources": [sid] + sorted({s_ for y in keep for s_ in (es[y], rs_[y], ss_[y]) if s_ != sid}, key=lambda x: int(x[2:])),
         "company": "Xcel Energy Inc.", "exchange": "NYSE", "symbol": "XEL", "business_line": BUSINESS,
         "fy_label": f"FY{fy % 100:02d}", "fiscal_year_ends": {y: f"{y}-12-31" for y in keep},
         "eps_normalized": dict(sorted(en.items())), "eps_gaap": dict(sorted(eg.items())), "eps_sources": dict(sorted(es.items())),
         "eps_first_excluded": {},
         "one_off_tests": dict(sorted(tests.items())),
         "revenue_usd_b": dict(sorted(rv_.items())), "revenue_sources": dict(sorted(rs_.items())),
         "diluted_shares_m": dict(sorted(sh_.items())), "shares_sources": dict(sorted(ss_.items())),
         "shares_note": ("average common and potentially dilutive shares, millions (the selected data; each year from the latest filing "
                         "that reports it)"),
         "normalization": ("diluted EPS from continuing operations, each year from the latest filing that reports it (NRG Energy and the "
                           "other businesses discontinued in 2003-2006 are out of continuing operations from the FY2003 10-K on; from the "
                           "FY2013 10-K the selected data print EPS on net income, no business being discontinued"
                           + ("; " + "; ".join(seams) if seams else "") + "); "
                           + ("2006-2007 GAAP, as the company's ongoing figures also leave out PSR Investments' recurring COLI "
                              "earnings; " if fy - 9 <= 2007 else "")
                           + "2008-2012 the company's figures as decided in 2008-2013; "
                           + "; ".join(t for y, t in sorted(ONG_NOTE.items()) if 2013 <= y <= fy)
                           + "; no year's listed one-offs come near the one-off tests"),
         "pe_window_start": "1990-01-01",
         "prev_fy_op_margin": mg(s["oi"][0], s["rev"][0]),
         "prev_fy_op_margin_note": (f"FY{fy % 100:02d} operating income ${s['oi'][0]:,.0f}K / operating revenues "
                                    f"${s['rev'][0]:,.0f}K (the statement of income)"),
         "check_pretax_margin": mg(s["pti"][0], s["rev"][0]),
         "check_pretax_note": (f"FY{fy % 100:02d} income before income taxes ${s['pti'][0]:,.0f}K / operating revenues ${s['rev'][0]:,.0f}K"),
         "tax_rate": round(s["tax"][0] / s["pti"][0], 4),
         "tax_note": f"FY{fy % 100:02d} income taxes ${s['tax'][0]:,.0f}K / pre-tax income ${s['pti'][0]:,.0f}K",
         "prev_fy_sales_growth": round((sel["rev"][0] / sel["rev"][1] - 1) * 100, 1),
         "fcf_label": f"FY{fy % 100:02d}", "fcf_b": round((s["ocf"][0] + s["capex"][0]) / 1e6, 2),
         "fcf_note": (f"net cash provided by operating activities ${s['ocf'][0]:,.0f}K less utility capital/construction "
                      f"expenditures ${-s['capex'][0]:,.0f}K"),
         "cash_return_text": f"dividends paid ${-s['divp'][0]:,.0f}K in {fy} (${sel['dps'][0]:.2f} a share declared)",
         "dividend_annual": sel["dps"][0],
         "dividend_note": f"${sel['dps'][0]:.2f} a share declared in {fy} (the selected data)",
         "groups": [["Electric utility", round(s["el"][0] / 1e6, 4), round((s["el"][0] / s["el"][1] - 1) * 100, 1)],
                    ["Natural gas utility", round(s["gas"][0] / 1e6, 4), round((s["gas"][0] / s["gas"][1] - 1) * 100, 1)],
                    ["Nonregulated and other", round(s["oth"][0] / 1e6, 4), round((s["oth"][0] / s["oth"][1] - 1) * 100, 1)]],
         "groups_basis": f"FY{fy % 100:02d} operating revenues by line (the statement of income)",
         "margin_signal_name": "EPS growth (continuing)",
         "kind": "DURABLE",
         "kind_text": "An electric and natural gas utility holding company (rate-regulated utilities in eight states)",
         "why": (f"'{why_hold}' '{why_season}' (the FY{fy} 10-K's own words; no FY2006-FY{fy} 10-K uses the word cyclical, so DURABLE)"),
         "cloud_reading": (f"the FY{fy} 10-K contains no 'offshore', and its only 'cloud' words are "
                           + ("the place name St. Cloud, Minnesota and 'cloud cover' in a weather note" if fy <= 2014 else
                              "'cloud cover' in a weather note") + f" ('{CLOUD_WORDS[fy]}')"),
         "theme_reads": reads,
         "rows": [srows[k] for k in ("rev", "sh", "eps", "dps")] + strows}
    return v


V = []
prev = old["history_vintages"][-1]
for fy in (2013, 2014, 2015, 2016):
    v = vintage(fy, prev)
    V.append(v)
    prev = v
assert [v["eps_normalized"][str(2000 + int(v["fy_label"][2:]))] for v in V] == [1.95, 2.03, 2.09, 2.21]
f["history_vintages"] += V


# ── the prints ──────────────────────────────────────────────────────────────────────────────────────────────────────────────────
def income(p):
    """The quarter's columns (current, year-ago) and, in a Q4 release, the years. From the Q4 2013 release the statement prints income
    before income taxes and net income, with no discontinued operations (asserted), so continuing income is net income."""
    lines = text(p)[1]
    ks = next(k for k, l in enumerate(lines) if l.startswith("Total operating revenues"))
    kd = next(k for k in range(ks, len(lines)) if lines[k].startswith("Cash dividends declared per common share"))
    assert not any("discontinued" in lines[k].lower() or "continuing" in lines[k].lower() for k in range(ks, kd)), (p, "discontinued")
    rv, rrv, _ = row(p, r"Total operating revenues", start=ks)
    oi, roi, _ = row(p, r"Operating income", start=ks)
    pt, rpt, kp = row(p, r"Income before income taxes", start=ks)
    ic, ric, _ = row(p, r"Net income", start=kp + 1)
    sh, rsh, _ = row(p, r"Diluted\.?", start=ks, after=r"^Weighted average common shares outstanding:?$")
    heads = [k for k in range(ks, kd) if lines[k].startswith("Earnings per average common share")]
    assert len(heads) == 1, (p, "the EPS block")
    eg, reg, _ = row(p, r"Diluted", start=heads[0])
    return {"rev": rv, "oi": oi, "pti": pt, "ic": ic, "sh": sh, "eps": eg}, \
        {"revenue": rrv, "op_income": roi, "pretax": rpt, "continuing": ric, "shares": rsh, "eps": reg}


def retail_sales(p):
    """Total retail electric sales growth, actual, for the quarter: the first sales growth table ('Three Months Ended', 'Actual'),
    the Xcel Energy column located by the table's own header (from Q1 2014 one column a subsidiary, in varying order)."""
    lines = text(p)[1]
    k0 = next(k for k, l in enumerate(lines) if l.startswith("Sales Growth"))
    k = next(i for i in range(k0, len(lines)) if lines[i].startswith("Total retail electric sales"))
    block = lines[k0:k]
    assert block[1].startswith("Three Months Ended") and "Actual" in "".join(block[2:4]), (p, block[:4])
    head = cells_of(block[2])
    vals, r_, _ = row(p, r"Total retail electric sales", start=k0)
    if head[0] == "Actual":            # the Q4 2013 layout: 'Actual | Weather Normalized'
        return vals[0], r_, "the first column"
    assert block[3] == "Actual" and len(head) == len(vals) and "Xcel Energy" in head, (p, head)
    return vals[head.index("Xcel Energy")], r_, "the Xcel Energy column"


def derive(x, eps):
    return {"sales_b": round(x["rev"][0] / 1e6, 4), "sales_pct": g1(x["rev"][1], x["rev"][0]),
            "opm": mg(x["oi"][0], x["rev"][0]), "opm_bp": round((mg(x["oi"][0], x["rev"][0]) - mg(x["oi"][1], x["rev"][1])) * 100, 1),
            "nm": mg(x["ic"][0], x["rev"][0]), "nm_bp": round((mg(x["ic"][0], x["rev"][0]) - mg(x["ic"][1], x["rev"][1])) * 100, 1),
            "eps_q": eps[0], "eps_q_prior": eps[1], "eps_pct": g1(eps[1], eps[0]),
            "diluted_shares_m": round(x["sh"][0] / 1000, 3)}


PRINTS, DIV = [], []
for sid, acc, qtr, fy, qn, rel, nxt in REL:
    p = RP[qtr]
    x, rows = income(p)
    ks = next(k for k, l in enumerate(text(p)[1]) if l.startswith("Total operating revenues"))
    dv, rdv, _ = row(p, r"Cash dividends declared per common share", start=ks)
    rse, rrs, col = retail_sales(p)
    og = ongoing(p)
    if og:       # the ETR rule, as decided in 2008: ongoing where the release reconciles both quarters and every item is a one-off
        eps, reps = og[0][:2], og[1]
        eps_note = (f"{usd(eps[0])} vs {usd(eps[1])} ongoing, diluted (the release's reconciliation, whose items are one-offs; "
                    f"GAAP {usd(x['eps'][0])} vs {usd(x['eps'][1])} on net income)")
    else:
        eps, reps = x["eps"][:2], rows["eps"]
        eps_note = (f"{usd(eps[0])} vs {usd(eps[1])} diluted, on net income (the release prints GAAP only, with no item in either "
                    "quarter; no business is discontinued)")
    raw = {"rev_k": x["rev"][0], "rev_prior_k": x["rev"][1], "oi_k": x["oi"][0], "oi_prior_k": x["oi"][1], "pti_k": x["pti"][0],
           "pti_prior_k": x["pti"][1], "ic_k": x["ic"][0], "ic_prior_k": x["ic"][1], "eps_q": eps[0], "eps_q_prior": eps[1],
           "dil_sh_k": x["sh"][0], "dps_q": dv[0]}
    pr = {"quarter": qtr, "fy": fy, "q": qn, "published": S[sid]["published"], "source": sid, "release": rel,
          "release_time": S[sid]["filed"], "raw": raw, "rows": {**rows, "eps": reps, "dividend": rdv, "retail_sales": rrs},
          **derive(x, eps), "rse_pct": rse,
          "sales_note": (f"operating revenues ${x['rev'][0] / 1000:,.1f}M vs ${x['rev'][1] / 1000:,.1f}M, operating income "
                         f"${x['oi'][0] / 1000:,.1f}M vs ${x['oi'][1] / 1000:,.1f}M, net income (no discontinued operations) "
                         f"${x['ic'][0] / 1000:,.1f}M vs ${x['ic'][1] / 1000:,.1f}M (the release's income statement)"),
          "rse_note": f"total retail electric sales {rse:+.1f}% (actual, the release's sales growth table, {col})",
          "eps_note": eps_note, "next_print": nxt, "source_title": S[sid]["title"]}
    assert "after the close" in pr["release_time"] and dt.date.fromisoformat(pr["published"]).weekday() != 4, (qtr, "release timing")
    if qn == 4:
        y_on, _, r_on = ONG_FY[fy]
        assert x["eps"][2] == GAAP_FY[fy], (qtr, "the year's GAAP EPS")
        pr["fy_actual"] = {"fy": fy, "fy_label": f"FY{fy % 100:02d}", "eps_normalized": y_on, "eps_gaap": x["eps"][2],
                           "revenue_usd_b": x["rev"][2] / 1e6, "diluted_shares_m": round(x["sh"][2] / 1000, 3),
                           "sales_growth": round((x["rev"][2] / x["rev"][3] - 1) * 100, 1),
                           "normalization_note": (f"{ONG_NOTE[fy]}, operating revenues ${x['rev'][2] / 1000:,.1f}M and "
                                                  f"{x['sh'][2] / 1000:.3f} million diluted shares from the {qtr} release until the 10-K")}
    PRINTS.append(pr)
    DIV.append({"published": S[sid]["published"], "quarterly": dv[0], "source": sid,
                "note": f"${dv[0]:.4g} a quarter, ${dv[0] * 4:.2f} a year: the {qtr} release's cash dividends declared per common share"})
f["prints"] += PRINTS
f["dividends"] += DIV

# ── EPS guides: the ongoing (from 2017 'GAAP and ongoing') ranges, each excluding only the one-offs its year's reconciliation lists;
# the filing that first states each range, its narrowing and the Q4 release that reaffirms it once the year is current ──
GUIDE = [("XE46", "Q4 2013 release", 2014, [1.90, 2.05], "Xcel Energy reaffirms 2014 ongoing earnings guidance of $1.90 to $2.05 per share."),
         ("XE49", "Q3 2014 release", 2014, [1.95, 2.05], "2014 ongoing earnings expected to be within a revised guidance range of $1.95 to "
                                                         "$2.05 per share, compared with the previously stated guidance range of $1.90 "
                                                         "to $2.05 per share;"),
         ("XE49", "Q3 2014 release", 2015, [2.00, 2.15], "2015 ongoing earnings guidance of $2.00 to $2.15 per share initiated; and"),
         ("XE50", "Q4 2014 release", 2015, [2.00, 2.15], "Xcel Energy reaffirms 2015 ongoing earnings guidance of $2.00 to $2.15 per share."),
         ("XE53", "Q3 2015 release", 2015, [2.05, 2.15], "Xcel Energy revises its 2015 ongoing earnings guidance range to $2.05 to $2.15 per "
                                                         "share, compared to the previous range of $2.00 to $2.15 per share."),
         ("XE53", "Q3 2015 release", 2016, [2.12, 2.27], "Xcel Energy initiates 2016 ongoing earnings guidance of $2.12 to $2.27 per share."),
         ("XE54", "Q4 2015 release", 2016, [2.12, 2.27], "Xcel Energy reaffirms 2016 ongoing earnings guidance of $2.12 to $2.27 per share."),
         ("XE57", "Q3 2016 release", 2016, [2.17, 2.22], "Xcel Energy is narrowing its 2016 ongoing earnings guidance range to $2.17 to "
                                                         "$2.22, compared to the previous range of $2.12 to $2.27 per share."),
         ("XE57", "Q3 2016 release", 2017, [2.25, 2.35], "Xcel Energy initiates 2017 ongoing earnings guidance of $2.25 to $2.35 per share."),
         ("XE58", "Q4 2016 release", 2017, [2.25, 2.35], "Xcel Energy reaffirms 2017 earnings guidance of $2.25 to $2.35 per share."),
         ("XE61", "Q3 2017 release", 2017, [2.27, 2.32], "Xcel Energy narrows its 2017 GAAP and ongoing earnings guidance to $2.27 to $2.32 "
                                                         "per share compared with the previous guidance issued of $2.25 to $2.35 per share."),
         ("XE61", "Q3 2017 release", 2018, [2.37, 2.47], "Xcel Energy initiates 2018 GAAP and ongoing earnings guidance of $2.37 to $2.47 per "
                                                         "share.")]
QP = {sid: RP[q] for sid, _, q, *_ in REL}
for gsid, doc, gfy, rng, q_ in GUIDE:
    f["eps_guides"].append({"fy": gfy, "published": S[gsid]["published"], "source": gsid, "doc": doc, "eps_guide": rng,
                            "quote": quote(QP[gsid], q_)})
f["eps_guides"].sort(key=lambda g: (g["published"], g["fy"]))
# the Q3 2013 release's FY2014 range (2013-10-24) stays in the sheet as written in 2010-2013; the Q4 2013 reaffirmation is the later one

# ── the listing: the transfer to Nasdaq, effective after the range (recorded for the next range; no date here reads it) ──
LSID = src("XE66", "0000072903-17-000072", "Xcel Energy Inc. 8-K (Item 3.01): transfer of the listing to Nasdaq", "the listing")
LP = path("0000072903-17-000072", "8-K__*.rows.txt")
f["listings"].append({"symbol": "XEL", "exchange": "Nasdaq", "published": S[LSID]["published"], "effective": "2018-01-02",
                      "source": LSID,
                      "note": quote(LP, "Xcel Energy’s Common Stock has been authorized for listing on NASDAQ and will continue to trade "
                                        "under the stock symbol “XEL”.") + " (the 8-K of 2017-12-19: NYSE through the range, Nasdaq from the effective date)"})

f["_doc"] = ("Point-in-time fact sheet for XEL retrospectives (retro/build_xel.py): Xcel Energy Inc. (NYSE: XEL). Generated by "
             "retro/generators/xel/gen_xel.py (2008-2009), gen_xel_1013.py (2010-2013) and gen_xel_1417.py (2014-2017) from the "
             "company's filings; do not edit by hand. Every value carries its source and the source's publication date (EDGAR's "
             "acceptance time, ET).")
for k in ("history_vintages", "prints", "eps_guides", "dividends", "listings"):
    assert all(x in f[k] for x in old[k]), k
assert all(f["sources"][k] == v for k, v in old["sources"].items())
SAME = ("sources", "history_vintages", "prints", "eps_guides", "dividends", "listings", "_doc")
assert {k: v for k, v in f.items() if k not in SAME} == {k: v for k, v in old.items() if k not in SAME}

out = A.out or os.path.join(REPO, "retro", "facts", "XEL.json")
with open(out, "w", encoding="utf-8") as fh:
    json.dump(f, fh, ensure_ascii=False, indent=1)
    fh.write("\n")
ck = A.checklist or os.path.join(SP, "checklist_xel_1417.json")
with open(ck, "w", encoding="utf-8") as fh:
    json.dump(CHECK, fh, ensure_ascii=False, indent=1)
print(f"wrote {out}: {len(S)} sources (+{len(S) - len(old['sources'])}), {len(V)} vintages, {len(PRINTS)} prints, "
      f"{len(GUIDE)} guides, {len(DIV)} dividends; checklist {ck} ({sum(len(s) for s in CHECK.values())} strings)")
for p_ in PRINTS:
    print(p_["quarter"], p_["published"], p_["sales_pct"], p_["opm_bp"], p_["nm_bp"], p_["eps_q"], p_["eps_q_prior"], p_["rse_pct"],
          p_["raw"]["dps_q"], p_.get("fy_actual", {}).get("eps_normalized", ""))
for v in V:
    print(v["fy_label"], v["published"], v["eps_normalized"], v["prev_fy_op_margin"], v["tax_rate"], v["fcf_b"])
