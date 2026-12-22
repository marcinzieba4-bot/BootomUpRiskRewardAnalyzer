#!/usr/bin/env python3
"""Extend retro/facts/XEL.json with 2010-2013 (filings accepted 2010-01-01 to 2013-12-31), asserting that every earlier fact is
unchanged. Same discipline as gen_xel.py: Xcel Energy Inc.'s consolidated figures and per-share data only (the subsidiaries' own filings
and securities never used); each raw figure is read from its own labelled row (the row text is kept in the fact and written to the
verbatim checklist); every rate, margin and change is computed, never typed; every quoted sentence or table fragment is asserted present
in its own filing word for word. Only filings accepted on or before 2013-12-31 are read. The downloads (keep them outside the repo, e.g.
the session scratchpad; the 2008-2009 fetches of gen_xel.py's docstring cover 2006-10-01 to 2013-12-31 when run with --to 2013-12-31):

    python3 retro/tools/edgar.py index 72903 <dir>
    python3 retro/tools/edgar.py fetch 72903 <dir> --from 2000-01-01 --to 2006-09-30 --forms 10-K 10-K405 10-K/A
    python3 retro/tools/edgar.py fetch 72903 <dir> --from 2006-10-01 --to 2013-12-31 --forms 8-K 8-K/A 10-Q 10-Q/A 10-K 10-K/A
    python3 retro/tools/edgar.py fetch 72903 <dir> --acc 0001104659-07-088752 0001104659-07-088753

    python3 -I retro/generators/xel/gen_xel.py --filings <dir> --out <scratch>/XEL0809.json      # the 2008-2009 sheet
    python3 -I retro/generators/xel/gen_xel_1013.py --filings <dir> --facts-in <scratch>/XEL0809.json [--out retro/facts/XEL.json]
    python3 -I retro/tools/verbatim.py <dir>/checklist_xel_1013.json

What the batch reads and decides is in retro/README.md, "XEL 2010-2013". Later ranges append the same way (a gen_xel_1417.py reading
this sheet), keeping every source id and fact written here.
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
CIK = 72903
ROWS = {r[3]: r for r in json.load(open(os.path.join(SP, "allrows.json")))}
chart = retro_tool.chart("XEL")
off = chart["meta"]["gmtoffset"]
TDAYS = sorted({dt.datetime.fromtimestamp(t + off, dt.timezone.utc).date().isoformat()
                for t, c in zip(chart["timestamp"], chart["indicators"]["quote"][0]["close"]) if c is not None})
old = json.load(open(A.facts_in or os.path.join(REPO, "retro", "facts", "XEL.json"), encoding="utf-8"))
assert all(s["published"] <= "2009-12-31" for s in old["sources"].values()), "--facts-in must be the 2008-2009 sheet"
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

# ── the earnings releases (the prints): sources first, as the vintages cite the Q4 releases' ongoing EPS ───────────────────────────
REL = [("XE26", "0001104659-10-003411", "Q4 2009", 2009, 4, "Jan 28", "Q1 print (late April)"),
       ("XE27", "0001104659-10-022716", "Q1 2010", 2010, 1, "Apr 29", "Q2 print (late July)"),
       ("XE28", "0001104659-10-040308", "Q2 2010", 2010, 2, "Jul 29", "Q3 print (late October)"),
       ("XE29", "0001140361-10-042473", "Q3 2010", 2010, 3, "Oct 28", "Q4 print (late January)"),
       ("XE30", "0001140361-11-004327", "Q4 2010", 2010, 4, "Jan 27", "Q1 print (late April)"),
       ("XE31", "0001140361-11-023533", "Q1 2011", 2011, 1, "Apr 28", "Q2 print (late July)"),
       ("XE32", "0001140361-11-038259", "Q2 2011", 2011, 2, "Jul 28", "Q3 print (late October)"),
       ("XE33", "0001140361-11-050500", "Q3 2011", 2011, 3, "Oct 27", "Q4 print (late January or early February)"),
       ("XE34", "0001140361-12-004868", "Q4 2011", 2011, 4, "Feb 2", "Q1 print (late April)"),
       ("XE35", "0001140361-12-021466", "Q1 2012", 2012, 1, "Apr 26", "Q2 print (late July or early August)"),
       ("XE36", "0001140361-12-034705", "Q2 2012", 2012, 2, "Aug 2", "Q3 print (late October)"),
       ("XE37", "0001140361-12-044619", "Q3 2012", 2012, 3, "Oct 25", "Q4 print (late January)"),
       ("XE38", "0001140361-13-003829", "Q4 2012", 2012, 4, "Jan 31", "Q1 print (late April or early May)"),
       ("XE39", "0001140361-13-018280", "Q1 2013", 2013, 1, "May 2", "Q2 print (late July or early August)"),
       ("XE40", "0001140361-13-029784", "Q2 2013", 2013, 2, "Aug 1", "Q3 print (late October)"),
       ("XE41", "0000072903-13-000007", "Q3 2013", 2013, 3, "Oct 24", "Q4 print (late January)")]
for sid, acc, qtr, fy, qn, rel, nxt in REL:
    src(sid, acc, f"Xcel Energy {qtr} earnings release (8-K exhibit 99.01)", f"the {qtr} print")
RP = {r[2]: path(r[1], "EX-99*.rows.txt") for r in REL}
RSID = {r[2]: r[0] for r in REL}

# ── the 10-Ks (the history vintages) ─────────────────────────────────────────────────────────────────────────────────────────────
TENK = {2009: ("XE42", "0001047469-10-001536"), 2010: ("XE43", "0001140361-11-012444"), 2011: ("XE44", "0001140361-12-010717"),
        2012: ("XE45", "0001140361-13-008903")}
for fy, (sid, acc) in TENK.items():
    src(sid, acc, f"Xcel Energy Inc. FY{fy} 10-K", f"history vintage FY{fy} (selected data, statement of income, cash flows); the 'why'")
D = {fy: path(acc, "10-K__*.rows.txt") for fy, (sid, acc) in TENK.items()}

# the company's ongoing EPS for the years the Q4 releases reconcile (the 2008 decision: the ongoing figure where every reconciling item
# of the year is a one-off, the ACN rule as ETR applies it per year)
ONG_ROW = r"Ongoing ?\(a\) diluted earnings per share"


def ongoing(p):
    """The release's first 'Ongoing diluted earnings per share' row (the headline reconciliation), or None."""
    return row(p, ONG_ROW) if has_row(p, ONG_ROW) else None


# the Q4 releases' reconciling items, each a one-off of a listed event (asserted word for word)
Q09 = quote(RP["Q4 2009"], "The 2009 and 2008 earnings were not materially affected by the termination of the COLI program and the 2009 impact "
            "is primarily related to legal costs associated with company claims against the insurance provider and broker of the COLI "
            "policies.")
Q09r = quote(RP["Q4 2009"], "PSRI | — | 0.01 | (0.01) | 0.01")
Q10 = quote(RP["Q4 2010"], "Ongoing earnings exclude the impact of Internal Revenue Service (IRS) tax and interest adjustments related to COLI "
            "program, the write-off of previously recognized tax benefits relating to Medicare Part D subsidies due to the recently "
            "enacted Patient Protection and Affordable Care Act and a settlement related to the previously discontinued COLI program.")
Q10m = quote(RP["Q4 2010"], "Xcel Energy does not expect the $17 million of additional tax expense to recur in future periods.")
Q10r = quote(RP["Q4 2010"], "COLI settlement, PSRI and Medicare Part D (a) | - | - | (0.01) | (0.01)")
Q11r = quote(RP["Q4 2011"], "COLI settlement and Medicare Part D (a) | - | - | - | (0.01)")
Q12 = quote(RP["Q4 2012"], "Ongoing earnings, which exclude one adjustment, were $1.82 per share for 2012 compared with $1.72 per share in 2011.")
Q12r = quote(RP["Q4 2012"], "Prescription drug tax benefit (a) | - | - | 0.03 | -")
Q12w = quote(RP["Q3 2012"], "This strategy restored a portion of the tax benefit associated with federal subsidies for prescription drug plans "
             "that had been accrued since 2004 and was expensed in 2010.")
ONG_FY = {}
for qtr, y in (("Q4 2009", 2009), ("Q4 2010", 2010), ("Q4 2011", 2011), ("Q4 2012", 2012)):
    v_, r_, _ = ongoing(RP[qtr])
    ONG_FY[y] = (v_[2], RSID[qtr], r_)
assert {y: v[0] for y, v in ONG_FY.items()} == {2009: 1.50, 2010: 1.62, 2011: 1.72, 2012: 1.82}
ONG_NOTE = {
    2009: (f"2009 the company's ongoing $1.50 (GAAP from continuing operations $1.49), as the Q4 2009 release's only reconciling item is "
           f"'{Q09r}', of the terminated COLI program: '{Q09}' (the 2008 reading)"),
    2010: (f"2010 the company's ongoing $1.62 (GAAP from continuing operations $1.61), as the Q4 2010 release's items are one-offs: "
           f"'{Q10r}'; '{Q10}' '{Q10m}'"),
    2011: f"2011 GAAP $1.72, equal to the ongoing figure: '{Q11r}' (the Q4 2011 release; no 2011 item)",
    2012: (f"2012 the company's ongoing $1.82 (GAAP $1.85), as its one reconciling item, '{Q12r}', restores the 2010 write-off: "
           f"'{Q12w}' (the Q3 2012 release); '{Q12}'"),
}

WHY_HOLD = {2009: ("Xcel Energy is a public utility holding company. In 2009, Xcel Energy's continuing operations included the activity of "
                   "four utility subsidiaries that serve electric and natural gas customers in eight states."),
            2010: ("Xcel Energy is a public utility holding company. In 2010, Xcel Energy’s continuing operations included the activity of "
                   "four utility subsidiaries that serve electric and natural gas customers in eight states."),
            2011: ("Xcel Energy Inc. is a public utility holding company. In 2011, Xcel Energy’s continuing operations included the "
                   "activity of four utility subsidiaries that serve electric and natural gas customers in eight states."),
            2012: ("Xcel Energy Inc. is a public utility holding company. In 2012, Xcel Energy’s continuing operations included the "
                   "activity of four utility subsidiaries that serve electric and natural gas customers in eight states.")}
WHY_SEASON = "Our operating results may fluctuate on a seasonal and quarterly basis and can be adversely affected by milder weather."
LISTING = {2009: "Xcel Energy's common stock is listed on the New York Stock Exchange (NYSE). The trading symbol is XEL.",
           2010: "Xcel Energy’s common stock is listed on the New York Stock Exchange (NYSE). The trading symbol is XEL."}
BUSINESS = old["history_vintages"][-1]["business_line"]
CLOUD_WORDS = {2009: "Approximately 8,700 customers in the St. Cloud and East Grand Forks areas of Minnesota",
               2010: "the MPUC issued route permits for the Monticello, Minn. to St. Cloud, Minn. project",
               2011: "In December 2011, the Monticello, Minn. to St. Cloud, Minn. project was placed in service",
               2012: "In December 2011, the Monticello, Minn. to St. Cloud, Minn. portion of the Monticello, Minn. to Fargo, N.D. project"}


def selected(fy):
    """Item 6 (five years, latest first, millions of dollars and thousands of shares)."""
    p = D[fy]
    lines = text(p)[1]
    k0 = max(k for k, l in enumerate(lines) if re.search(r"^Item 6 — Selected Financial Data$", l))
    out, rows_ = {}, {}
    for key, lab, aft in (("rev", r"Operating revenues", None), ("opex", r"Operating expenses", None),
                          ("inc", r"Income from continuing operations", None),
                          ("sh", r"Diluted", r"^Weighted average common shares outstanding:$"),
                          ("eps", r"Diluted", r"^Earnings per share from continuing operations:$"),
                          ("dps", r"Dividends declared per common share", None)):
        v_, r_, _ = row(p, lab, start=k0, after=aft, n=5)
        out[key], rows_[key] = v_, r_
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
                     ("oi", r"Operating income"), ("pti", r"Income from continuing operations before income taxes"),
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


def vintage(fy, prev):
    """One 10-K vintage: the five-year selected data, the statement of income (three years), the cash flows and the 10-K's own words.
    Years the selected data no longer prints are carried from the previous vintage with their own sources."""
    sid = TENK[fy][0]
    p = D[fy]
    sel, srows = selected(fy)
    s, strows = statement(fy)
    assert round(s["rev"][0] / 1000) == sel["rev"][0], (fy, "the statement's revenue equals the selected data's")
    assert s["dil"][0] == sel["sh"][0], (fy, "the statement's diluted shares equal the selected data's")
    low = text(p)[0].lower()
    assert "cyclical" not in low, (fy, "a 10-K that says cyclical: decide the kind first")
    assert "offshore" not in low, (fy, "a 10-K with offshore words: read them first")
    clouds = re.findall(r".{0,12}cloud.{0,6}", text(p)[0], re.I)
    assert all(re.search(r"St\. Cloud\b", c) for c in clouds), (fy, "a 'cloud' that is not the city of St. Cloud: read it first", clouds)
    why_hold, why_season = quote(p, WHY_HOLD[fy]), quote(p, WHY_SEASON)
    if fy in LISTING:
        quote(p, LISTING[fy])
    keep = [str(y) for y in range(fy - 9, fy + 1)]
    en, es, eg, rv_, rs_, sh_, ss_ = ({k: prev[x][k] for k in prev[x] if k in keep} for x in
                                      ("eps_normalized", "eps_sources", "eps_gaap", "revenue_usd_b", "revenue_sources",
                                       "diluted_shares_m", "shares_sources"))
    for i, y in enumerate(range(fy, fy - 5, -1)):
        k = str(y)
        if k in prev["eps_gaap"]:     # a 10-K reprinting a year restates nothing the models read (asserted)
            assert prev["eps_gaap"][k] == sel["eps"][i], (fy, y, prev["eps_gaap"][k], sel["eps"][i], "a restated EPS: encode it")
        eg[k] = sel["eps"][i]
        rv_[k], rs_[k] = sel["rev"][i] / 1000, sid
        sh_[k], ss_[k] = round(sel["sh"][i] / 1000, 3), sid
        if y in ONG_FY:              # the company's ongoing figure, from the Q4 release that first prints it, in every vintage
            en[k], es[k] = ONG_FY[y][0], ONG_FY[y][1]
        elif y == 2008:              # the 2008 decision: FY2008 the ongoing $1.45 (XE12) in every vintage that holds it
            assert en[k] == 1.45 and es[k] == "XE12", (fy, "FY2008's ongoing figure")
        else:
            en[k], es[k] = sel["eps"][i], sid
    assert sorted(en) == sorted(eg) == sorted(rv_) == sorted(sh_) == keep, (fy, sorted(en), keep)
    tests = {y: t for y, t in prev.get("one_off_tests", {}).items() if y in keep}
    for y in range(2009, fy + 1):
        tests[str(y)] = ONG_NOTE[y] + (": the company's figure, which excludes only one-offs (the ACN rule); the items, a cent or "
                                       "three a share, come nowhere near the one-off tests" if y != 2011 else
                                       ": no item, kept at GAAP")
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
                         "that reports it; 2002's restated to include the securities the year's loss made antidilutive)"),
         "normalization": ("diluted EPS from continuing operations, each year from the latest filing that reports it (NRG Energy and the "
                           "other businesses discontinued in 2003-2006 are out of continuing operations from the FY2003 10-K on, so "
                           "no year from 1999 holds NRG's 2002 losses" + ("; 2000 and 2001 basic, the only continuing figure the FY2004 "
                                                                          "and FY2005 selected data print" if fy - 9 <= 2001 else "")
                           + "); 2006-2007 GAAP, as the company's ongoing figures also leave out PSR Investments' recurring COLI "
                           "earnings; " + "; ".join(t for y, t in sorted(ONG_NOTE.items()) if 2009 <= y <= fy)
                           + "; 2008 the company's ongoing $1.45 (the Q4 2008 release, as decided in 2008); no year's listed one-offs "
                           "come near the one-off tests"),
         "pe_window_start": "1990-01-01",
         "prev_fy_op_margin": mg(s["oi"][0], s["rev"][0]),
         "prev_fy_op_margin_note": (f"FY{fy % 100:02d} operating income ${s['oi'][0]:,.0f}K / operating revenues "
                                    f"${s['rev'][0]:,.0f}K (the statement of income)"),
         "check_pretax_margin": mg(s["pti"][0], s["rev"][0]),
         "check_pretax_note": (f"FY{fy % 100:02d} income from continuing operations before income taxes ${s['pti'][0]:,.0f}K / "
                               f"operating revenues ${s['rev'][0]:,.0f}K"),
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
         # (XEL 2010-2013) CLOUD, live from 2012-10-30: the vintage's 10-K words read (none is offshore; every 'cloud' is the city)
         "cloud_reading": (f"the FY{fy} 10-K contains no 'offshore', and its only 'cloud' words are the place name St. Cloud, Minnesota "
                           f"({['once', 'twice'][len(clouds) - 1]}: '{quote(p, CLOUD_WORDS[fy])}')"),
         "rows": [srows[k] for k in ("rev", "sh", "eps", "dps")] + strows}
    return v


V = []
prev = old["history_vintages"][-1]
for fy in (2009, 2010, 2011, 2012):
    v = vintage(fy, prev)
    V.append(v)
    prev = v
assert [v["eps_normalized"][str(2000 + int(v["fy_label"][2:]))] for v in V] == [1.50, 1.62, 1.72, 1.82]
assert all(v["eps_normalized"]["2008"] == 1.45 for v in V if "2008" in v["eps_normalized"])
f["history_vintages"] += V


# ── the prints: each release's income statement, its sales growth table and its ongoing reconciliation ─────────────────────────────
def income(p):
    """The quarter's columns (current, year-ago) and, in a Q4 release, the years: revenues, operating income, pre-tax and continuing
    income, diluted EPS (from continuing operations where the statement prints it, else on net income), diluted shares; with the rows."""
    lines = text(p)[1]
    ks = next(k for k, l in enumerate(lines) if l.startswith("Total operating revenues"))
    rv, rrv, _ = row(p, r"Total operating revenues", start=ks)
    oi, roi, _ = row(p, r"Operating income", start=ks)
    pt, rpt, kp = row(p, r"Income from continuing operations before income taxes", start=ks)
    ic, ric, _ = row(p, r"Income from continuing operations", start=kp + 1)
    sh, rsh, _ = row(p, r"Diluted\.?", start=ks, after=r"^Weighted average common shares outstanding:?$")
    kd = next(k for k in range(ks, len(lines)) if lines[k].startswith("Cash dividends declared per common share"))
    heads = [k for k in range(ks, kd) if lines[k].startswith("Earnings per average common share")]
    dil = [k for k in heads if re.match(r"^Earnings per average common share . (d|D)iluted:?$", lines[k])]
    if dil:            # a diluted block: income (earnings) from continuing operations, discontinued operations, net income
        eg, reg, _ = row(p, r"(Earnings|Income) from continuing operations", start=dil[0])
        basis = "continuing"
    else:              # one block, 'Basic' and 'Diluted' rows, on net income
        assert len(heads) == 1 and re.match(r"^Earnings per average common share:?$", lines[heads[0]]), (p, "the EPS block")
        eg, reg, _ = row(p, r"Diluted", start=heads[0])
        basis = "net income"
    return {"rev": rv, "oi": oi, "pti": pt, "ic": ic, "sh": sh, "eps": eg}, \
        {"revenue": rrv, "op_income": roi, "pretax": rpt, "continuing": ric, "shares": rsh, "eps": reg}, basis


def derive(x, eps):
    return {"sales_b": round(x["rev"][0] / 1e6, 4), "sales_pct": g1(x["rev"][1], x["rev"][0]),
            "opm": mg(x["oi"][0], x["rev"][0]), "opm_bp": round((mg(x["oi"][0], x["rev"][0]) - mg(x["oi"][1], x["rev"][1])) * 100, 1),
            "nm": mg(x["ic"][0], x["rev"][0]), "nm_bp": round((mg(x["ic"][0], x["rev"][0]) - mg(x["ic"][1], x["rev"][1])) * 100, 1),
            "eps_q": eps[0], "eps_q_prior": eps[1], "eps_pct": g1(eps[1], eps[0]),
            "diluted_shares_m": round(x["sh"][0] / 1000, 3)}


PRINTS, DIV = [], []
for sid, acc, qtr, fy, qn, rel, nxt in REL:
    p = RP[qtr]
    x, rows, basis = income(p)
    ks = next(k for k, l in enumerate(text(p)[1]) if l.startswith("Total operating revenues"))
    dv, rdv, _ = row(p, r"Cash dividends declared per common share", start=ks)
    rs, rrs, _ = row(p, r"Total retail electric sales")
    og = ongoing(p)
    if og:       # the ETR rule, as decided in 2008: ongoing where the release reconciles both quarters and every item is a one-off
        eps, reps = og[0][:2], og[1]
        eps_note = (f"{usd(eps[0])} vs {usd(eps[1])} ongoing, diluted (the release's reconciliation, whose items are one-offs; "
                    f"GAAP {usd(x['eps'][0])} vs {usd(x['eps'][1])}" + (" on net income" if basis == "net income" else
                                                                        " from continuing operations") + ")")
    else:        # no reconciling item in either quarter: the release prints GAAP only
        eps, reps = x["eps"][:2], rows["eps"]
        eps_note = (f"{usd(eps[0])} vs {usd(eps[1])} diluted, on net income (the release prints GAAP only, with no item in either "
                    "quarter; discontinued operations are under half a cent)" if basis == "net income" else
                    f"{usd(eps[0])} vs {usd(eps[1])} from continuing operations, diluted (as the release reports it)")
    raw = {"rev_k": x["rev"][0], "rev_prior_k": x["rev"][1], "oi_k": x["oi"][0], "oi_prior_k": x["oi"][1], "pti_k": x["pti"][0],
           "pti_prior_k": x["pti"][1], "ic_k": x["ic"][0], "ic_prior_k": x["ic"][1], "eps_q": eps[0], "eps_q_prior": eps[1],
           "dil_sh_k": x["sh"][0], "dps_q": dv[0]}
    pr = {"quarter": qtr, "fy": fy, "q": qn, "published": S[sid]["published"], "source": sid, "release": rel,
          "release_time": S[sid]["filed"], "raw": raw, "rows": {**rows, "eps": reps, "dividend": rdv, "retail_sales": rrs},
          **derive(x, eps), "rse_pct": rs[0],
          "sales_note": (f"operating revenues ${x['rev'][0] / 1000:,.1f}M vs ${x['rev'][1] / 1000:,.1f}M, operating income "
                         f"${x['oi'][0] / 1000:,.1f}M vs ${x['oi'][1] / 1000:,.1f}M, income from continuing operations "
                         f"${x['ic'][0] / 1000:,.1f}M vs ${x['ic'][1] / 1000:,.1f}M (the release's income statement)"),
          "rse_note": f"total retail electric sales {rs[0]:+.1f}% (actual, the release's sales growth table)",
          "eps_note": eps_note, "next_print": nxt, "source_title": S[sid]["title"]}
    assert "before the open" in pr["release_time"] and dt.date.fromisoformat(pr["published"]).weekday() != 4, (qtr, "release timing")
    if qn == 4:      # the release's full year, until the 10-K (accepted weeks later)
        y_on, _, r_on = ONG_FY[fy]
        assert x["eps"][2] == {2009: 1.49, 2010: 1.61, 2011: 1.72, 2012: 1.85}[fy], (qtr, "the year's GAAP EPS")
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

# ── EPS guides: the company's ongoing EPS ranges (each excludes only the one-offs its year's reconciliation lists), the filing that
# first states each range and the Q4 release that reaffirms it once the year is current; words ('upper half', 'lower half', 'lower
# end') keep the range; the investor-meeting 8-Ks that reiterate a range add nothing ──
GUIDE = [("XE26", "Q4 2009 release", 2010, [1.55, 1.65], "Xcel Energy reaffirms its 2010 earnings guidance of $1.55 to $1.65 per diluted share."),
         ("XE29", "Q3 2010 release", 2011, [1.65, 1.75], "Xcel Energy initiates 2011 ongoing earnings guidance of $1.65 to $1.75 per share."),
         ("XE30", "Q4 2010 release", 2011, [1.65, 1.75], "Xcel Energy reaffirms 2011 ongoing earnings guidance of $1.65 to $1.75 per share."),
         ("XE33", "Q3 2011 release", 2012, [1.75, 1.85], "Xcel Energy initiates 2012 ongoing earnings guidance of $1.75 to $1.85 per share."),
         ("XE34", "Q4 2011 release", 2012, [1.75, 1.85],
          "Xcel Energy expects 2012 ongoing earnings will be in the lower half of the guidance range of $1.75 to $1.85 per share."),
         ("XE37", "Q3 2012 release", 2013, [1.85, 1.95], "Xcel Energy initiates 2013 ongoing earnings guidance of $1.85 to $1.95 per share."),
         ("XE38", "Q4 2012 release", 2013, [1.85, 1.95], "Xcel Energy reaffirms 2013 earnings guidance of $1.85 to $1.95 per share."),
         ("XE41", "Q3 2013 release", 2014, [1.90, 2.05], "Xcel Energy initiates 2014 ongoing earnings guidance of $1.90 to $2.05 per share.")]
QP = {sid: RP[q] for sid, _, q, *_ in REL}
for gsid, doc, gfy, rng, q_ in GUIDE:
    f["eps_guides"].append({"fy": gfy, "published": S[gsid]["published"], "source": gsid, "doc": doc, "eps_guide": rng,
                            "quote": quote(QP[gsid], q_)})
# the words that keep a range (asserted; no field): read in the README, never a model's text
for p_, s_ in ((RP["Q3 2010"], "Xcel Energy reaffirms its 2010 ongoing earnings guidance of $1.55 to $1.65 per share and expects earnings to "
                               "be in the upper half of the range."),
               (RP["Q3 2011"], "Xcel Energy expects 2011 ongoing earnings in the upper half of the guidance range of $1.65 to $1.75 per "
                               "share."),
               (path("0001140361-12-002104", "8-K__*.rows.txt"), "As a result, we now expect that our 2012 earnings will be at the lower "
                                                                 "end of the guidance range of $1.75 to $1.85 per share."),
               (RP["Q3 2012"], "Xcel Energy expects 2012 GAAP earnings to be in the upper half of the guidance range."),
               (RP["Q3 2013"], "Xcel Energy expects 2013 ongoing earnings to be in the upper half of the guidance range of $1.85 to $1.95 "
                               "per share.")):
    quote(p_, s_)
f["eps_guides"].sort(key=lambda g: (g["published"], g["fy"]))

f["_doc"] = ("Point-in-time fact sheet for XEL retrospectives (retro/build_xel.py): Xcel Energy Inc. (NYSE: XEL). Generated by "
             "retro/generators/xel/gen_xel.py (2008-2009) and gen_xel_1013.py (2010-2013) from the company's filings; do not edit by hand. "
             "Every value carries its source and the source's publication date (EDGAR's acceptance time, ET).")
# every earlier fact unchanged (the 2008-2009 sheet's sources, vintages, prints, guides and dividends)
for k in ("history_vintages", "prints", "eps_guides", "dividends"):
    assert all(x in f[k] for x in old[k]), k
assert all(f["sources"][k] == v for k, v in old["sources"].items())
assert {k: v for k, v in f.items() if k not in ("sources", "history_vintages", "prints", "eps_guides", "dividends", "_doc")} == \
    {k: v for k, v in old.items() if k not in ("sources", "history_vintages", "prints", "eps_guides", "dividends", "_doc")}

out = A.out or os.path.join(REPO, "retro", "facts", "XEL.json")
with open(out, "w", encoding="utf-8") as fh:
    json.dump(f, fh, ensure_ascii=False, indent=1)
    fh.write("\n")
ck = A.checklist or os.path.join(SP, "checklist_xel_1013.json")
with open(ck, "w", encoding="utf-8") as fh:
    json.dump(CHECK, fh, ensure_ascii=False, indent=1)
print(f"wrote {out}: {len(S)} sources (+{len(S) - len(old['sources'])}), {len(V)} vintages, {len(PRINTS)} prints, "
      f"{len(GUIDE)} guides, {len(DIV)} dividends; checklist {ck} ({sum(len(s) for s in CHECK.values())} strings)")
for p_ in PRINTS:
    print(p_["quarter"], p_["published"], p_["sales_pct"], p_["opm_bp"], p_["nm_bp"], p_["eps_q"], p_["eps_q_prior"], p_["rse_pct"],
          p_["raw"]["dps_q"], p_.get("fy_actual", {}).get("eps_normalized", ""))
for v in V:
    print(v["fy_label"], v["published"], v["eps_normalized"], v["prev_fy_op_margin"], v["tax_rate"], v["fcf_b"])
