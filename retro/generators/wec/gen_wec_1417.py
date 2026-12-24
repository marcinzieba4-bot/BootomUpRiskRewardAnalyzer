#!/usr/bin/env python3
"""Extend retro/facts/WEC.json with 2014-2017 (filings accepted 2014-01-01 to 2017-12-31), asserting that every earlier fact is
unchanged. Same discipline as gen_wec.py and gen_wec_1013.py: the parent's consolidated figures and per-share data only (Wisconsin Energy
Corporation, WEC Energy Group, Inc. from the 2015-06-29 close of the Integrys acquisition; each income statement located by its heading,
the subsidiaries' statements never read); each raw figure is read from its own labelled row (the row text is kept in the fact and written
to the verbatim checklist); every rate, margin and change is computed, never typed; every quoted sentence or table fragment is asserted
present in its own filing word for word. Only filings accepted on or before 2017-12-31 are read. The downloads (keep them outside the
repo, e.g. the session scratchpad):

    python3 retro/tools/edgar.py index 783325 <dir>
    python3 retro/tools/edgar.py fetch 783325 <dir> --from 2014-01-01 --to 2017-12-31 --forms 8-K 8-K/A 10-Q 10-K 10-K/A
    python3 retro/tools/edgar.py fetch 783325 <dir> --acc 0000107815-13-000133          # the Q3 2013 10-Q (Q4 2013's nine months)

    python3 -I retro/generators/wec/gen_wec_1417.py --filings <dir> [--facts-in <2008-2013 sheet>] [--out retro/facts/WEC.json]
    python3 -I retro/tools/verbatim.py <dir>/checklist_wec_1417.json

--facts-in is the 2008-2013 sheet gen_wec_1013.py writes (default: retro/facts/WEC.json, which must then hold 2008-2013 only). What the
batch reads and decides is in retro/README.md, "WEC 2014-2017". Later ranges append the same way (a gen_wec_1821.py reading this sheet),
keeping every source id and fact written here.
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
CIK = 783325
ROWS = {r[3]: r for r in json.load(open(os.path.join(SP, "allrows.json")))}
chart = retro_tool.chart("WEC")
off = chart["meta"]["gmtoffset"]
TDAYS = sorted({dt.datetime.fromtimestamp(t + off, dt.timezone.utc).date().isoformat()
                for t, c in zip(chart["timestamp"], chart["indicators"]["quote"][0]["close"]) if c is not None})
old = json.load(open(A.facts_in or os.path.join(REPO, "retro", "facts", "WEC.json"), encoding="utf-8"))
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
    t = t.replace(",", "").replace("$", "").replace(" ", "").replace("%", "").strip()
    if t in ("—", "--", "–", "-", ""):
        return 0.0
    neg = t.startswith("(") and t.endswith(")")
    return -float(t.strip("()")) if neg else float(t)


NUMCELL = re.compile(r"^\(?-?\$?\s*(\d[\d,]*(\.\d+)?|\.\d+)\)?%?$|^[—–-]$")
NOTE = re.compile(r"^(\([a-z]\))+$")


def cells_of(line):
    line = re.sub(r"\(\$ \| ([\d.,]+)\)", r"(\1)", line)
    line = re.sub(r"\$ \| ", "", line)
    line = re.sub(r"\$ (?=[\d(])", "", line)
    return [c.strip() for c in line.split("|")]


def row(p, label, anchor=None, after=None, n=None, start=0):
    """The first row of a converted filing whose label matches `label` (a regex on the first cell), at or after the first line
    matching `anchor` (and then `after`), whose other cells are numbers; returns (numbers, the row's text, its line index)."""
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


g1 = lambda a, b: round((b / a - 1) * 100 + 0.0, 1) if a > 0 else round((b - a) / abs(a) * 100 + 0.0, 1)
mg = lambda x, rev: round(x / rev * 100 + 0.0, 2)
dm = lambda x: "$" + (f"{x:.4f}".rstrip("0") if len(f"{x:.4f}".rstrip("0").split(".")[1]) > 2 else f"{x:.2f}")
usd = lambda x: f"${x:.2f}" if x >= 0 else f"$({-x:.2f})"
NOCASE = lambda p: "(?i)" + p

# ── sources: the 10-Ks, the earnings releases, the 10-Qs (MWh), the 8-Ks with a guide, a dividend, the merger or the name ────────
TENK = {2013: ("WE78", "0000107815-14-000041"), 2014: ("WE79", "0000107815-15-000040"), 2015: ("WE80", "0000107815-16-000248"),
        2016: ("WE81", "0000107815-17-000104")}
for fy, (sid, acc) in TENK.items():
    src(sid, acc, f"{'Wisconsin Energy Corporation' if fy < 2015 else 'WEC Energy Group, Inc.'} FY{fy} 10-K",
        f"history vintage FY{fy} (selected data, income statement, cash flows); the Q4 {fy} quarter's electric MWh (the year's electric "
        "sales table less the nine months); the 'why' and the live themes' reading; the dividend rate the 10-K first states")
D = {fy: path(acc, "10-K__*.rows.txt") for fy, (sid, acc) in TENK.items()}
REL = [("WE82", "0000107815-14-000028", "Q4 2013", 2013, 4, "Feb 6", "Q1 print (late April)"),
       ("WE83", "0000107815-14-000054", "Q1 2014", 2014, 1, "Apr 30", "Q2 print (late July)"),
       ("WE84", "0000107815-14-000074", "Q2 2014", 2014, 2, "Jul 30", "Q3 print (late October)"),
       ("WE85", "0000107815-14-000099", "Q3 2014", 2014, 3, "Oct 29", "Q4 print (early February)"),
       ("WE86", "0000107815-15-000025", "Q4 2014", 2014, 4, "Feb 11", "Q1 print (early May)"),
       ("WE87", "0000107815-15-000053", "Q1 2015", 2015, 1, "May 5", "Q2 print (late July)"),
       ("WE88", "0000107815-15-000086", "Q2 2015", 2015, 2, "Jul 29", "Q3 print (early November)"),
       ("WE89", "0000107815-15-000125", "Q3 2015", 2015, 3, "Nov 4", "Q4 print (early February)"),
       ("WE90", "0000107815-16-000217", "Q4 2015", 2015, 4, "Feb 4", "Q1 print (early May)"),
       ("WE91", "0000107815-16-000292", "Q1 2016", 2016, 1, "May 3", "Q2 print (late July)"),
       ("WE92", "0000107815-16-000369", "Q2 2016", 2016, 2, "Jul 27", "Q3 print (late October)"),
       ("WE93", "0000107815-16-000449", "Q3 2016", 2016, 3, "Oct 26", "Q4 print (early February)"),
       ("WE94", "0000107815-17-000075", "Q4 2016", 2016, 4, "Feb 1", "Q1 print (early May)"),
       ("WE95", "0000107815-17-000146", "Q1 2017", 2017, 1, "May 2", "Q2 print (late July)"),
       ("WE96", "0000107815-17-000201", "Q2 2017", 2017, 2, "Jul 26", "Q3 print (late October)"),
       ("WE97", "0000107815-17-000256", "Q3 2017", 2017, 3, "Oct 26", "Q4 print (early February)")]
TENQ = {("Q1", 2014): ("WE98", "0000107815-14-000057"), ("Q2", 2014): ("WE99", "0000107815-14-000080"),
        ("Q3", 2014): ("WE100", "0000107815-14-000103"), ("Q1", 2015): ("WE101", "0000107815-15-000058"),
        ("Q2", 2015): ("WE102", "0000107815-15-000104"), ("Q3", 2015): ("WE103", "0000107815-15-000130"),
        ("Q1", 2016): ("WE104", "0000107815-16-000306"), ("Q2", 2016): ("WE105", "0000107815-16-000386"),
        ("Q3", 2016): ("WE106", "0000107815-16-000459"), ("Q1", 2017): ("WE107", "0000107815-17-000154"),
        ("Q2", 2017): ("WE108", "0000107815-17-000210"), ("Q3", 2017): ("WE109", "0000107815-17-000262")}
Q3_2013 = ("WE64", "0000107815-13-000133")          # the 2010-2013 sheet's Q3 2013 10-Q (Q4 2013's nine months)
for sid, acc, qtr, fy, qn, rel, nxt in REL:
    src(sid, acc, f"{'Wisconsin Energy' if fy < 2015 or qtr == 'Q1 2015' else 'WEC Energy Group'} {qtr} earnings (8-K exhibit 99)",
        f"the {qtr} print")
for (q, y), (sid, acc) in TENQ.items():
    src(sid, acc, f"{'Wisconsin Energy Corporation' if (y, q) < (2015, 'Q2') else 'WEC Energy Group, Inc.'} {q} {y} 10-Q (electric sales: MWh)",
        f"the {q} {y} quarter's electric MWh sales" + (f"; the first nine months of {y} (the Q4 {y} quarter's MWh)" if q == "Q3" else ""))

# ── the 10-Ks (the history vintages) ─────────────────────────────────────────────────────────────────────────────────────────────
WHY_HOLD = {2013: ("Wisconsin Energy Corporation is a diversified holding company with subsidiaries primarily in a utility energy segment "
                   "and a non-utility energy segment."),
            2014: ("Wisconsin Energy Corporation is a diversified holding company with subsidiaries primarily in a utility energy segment "
                   "and a non-utility energy segment."),
            2015: ("We are a diversified holding company with natural gas and electric utility operations (serving customers in Wisconsin, "
                   "Illinois, Michigan, and Minnesota), an approximately 60% equity ownership interest in ATC (a federally regulated "
                   "electric transmission company), and non-utility electric operations through our We Power business."),
            2016: ("We are a diversified holding company with natural gas and electric utility operations (serving customers in Wisconsin, "
                   "Illinois, Michigan, and Minnesota), an approximately 60% equity ownership interest in ATC (a federally regulated "
                   "electric transmission company), and non-utility electric operations through our We Power business.")}
WHY_SEASON = {2013: "Energy sales are impacted by seasonal factors and varying weather conditions from year-to-year.",
              2014: "Energy sales are impacted by seasonal factors and varying weather conditions from year-to-year.",
              2015: "Our electric utility sales are impacted by seasonal factors and varying weather conditions.",
              2016: "Our electric utility sales are impacted by seasonal factors and varying weather conditions."}
WHY_FLUCT = {2013: "As a result, our overall results in the future may fluctuate substantially on a seasonal basis.",
             2014: "As a result, our overall results in the future may fluctuate substantially on a seasonal basis.",
             2015: "As a result, our overall results may fluctuate substantially on a seasonal basis.",
             2016: "As a result, our overall results may fluctuate substantially on a seasonal basis."}
WHY_CYC = "The cyclical nature of property values that could affect our real estate investments."
GHG = "We may face significant costs to comply with the regulation of greenhouse gas emissions."
LISTING = 'Our common stock is listed on the New York Stock Exchange under the ticker symbol "WEC."'
BUSINESS = {**{y: old["history_vintages"][-1]["business_line"] for y in (2013, 2014)},
            **{y: ("an electric and natural gas utility holding company: Wisconsin Electric, Wisconsin Gas and Wisconsin Public Service in "
                   "Wisconsin and Michigan's Upper Peninsula, Peoples Gas and North Shore Gas in Illinois, Michigan Gas Utilities and "
                   "Minnesota Energy Resources (the Integrys utilities from June 29, 2015), an approximately 60% interest in American "
                   "Transmission Company, and We Power, which leases its generating units to Wisconsin Electric") for y in (2015, 2016)}}
KEY_TAIL_NEW = ("the regulated utilities carry nearly all of the revenues and earnings;\n"
                "  ATC's equity earnings and We Power's leases the rest; the bear needs the regulated utilities to give way.")
THEME_WORDS = {"ECOMMERCE": ("e-commerce", "ecommerce", "electronic commerce", "online retail"),
               "STREAMING": ("streaming", "cord-cutting", "cord cutting"),
               "CLOUD": ("cloud",), "OFFSHORE": ("offshore",)}


def theme_reads(fy, low):
    """Each live theme read on the vintage's own 10-K (the D, AEP and ETR 2014-2017 encoding): the words searched, and for the energy
    transition the 10-K's own greenhouse gas risk factor quoted (text only) and the absence of reserves or a refinery of its own."""
    for k, ws in THEME_WORDS.items():
        assert not any(w in low for w in ws), (fy, k, "a theme's words are in the 10-K: read them first")
    assert not re.search(r"coal reserves|natural gas reserves|oil reserves|proved reserves|refiner(y|ies)|\bcoal mines?\b|"
                         r"mining operation", low), (fy, "reserves, a mine or a refinery of its own: read them first ('coal mined' is "
                                                     "the plants' fuel)")
    return {"CLOUD": f"out of scope: its scope names on-premise IT, and the FY{fy} 10-K contains no 'cloud' word",
            "ECOMMERCE": (f"out of scope: its scope names physical retail, malls, grocery and distribution, and the FY{fy} 10-K contains no "
                          "e-commerce words"),
            "STREAMING": f"out of scope: its scope names linear TV and pay-TV, and the FY{fy} 10-K contains no streaming words",
            "ENERGY_TRANSITION": (f"out of scope: its scope names oil, gas and coal reserves and refining, and the FY{fy} 10-K names no reserves, "
                                  "mine or refinery of the company's own (it buys the coal and natural gas its plants and customers use); "
                                  f"its risk factor '{GHG}' is a cost of its own generating fleet (text only; the PCG, EIX and AWK reading)")}


def statement_old(p):
    lines = text(p)[1]
    ks = next(k for k, l in enumerate(lines) if re.search(r"^CONSOLIDATED INCOME STATEMENTS?$", l) and
              any(re.match(r"^Year Ended December 31", x) for x in lines[k + 1:k + 4]))
    rv, rr, _ = row(p, r"(Total )?Operating Revenues", start=ks)
    oi, ro, _ = row(p, "Operating Income", start=ks)
    pt, rp, _ = row(p, r"(Income from Continuing Operations Before Income Taxes|Income Before Income Taxes)", start=ks)
    tax, rtax, _ = row(p, r"Income Tax(es| Expense)", start=ks)
    sh, rs, _ = row(p, "Diluted", start=ks, after=r"^Weighted Average Common Shares Outstanding \(Millions\)", n=3)
    assert len(rv) == len(oi) == len(pt) == 3, p
    kc = next(k for k, l in enumerate(lines) if re.search(r"^CONSOLIDATED STATEMENTS OF CASH FLOWS$", l) and k > ks)
    ocf, rocf, _ = row(p, "Cash Provided by Operating Activities", start=kc)
    capex, rcapex, _ = row(p, "Capital expenditures", start=kc)
    buy, rbuy, _ = row(p, "Purchase of common stock", start=kc)
    divp, rdivp, _ = row(p, "Dividends paid on common stock", start=kc)
    return dict(rv=rv, oi=oi, pt=pt, tax=tax, sh=sh, ocf=ocf, capex=capex, buy=buy, divp=divp,
                rows=[rr, ro, rp, rtax, rs, rocf, rcapex, rbuy, rdivp])


def statement_new(p):
    lines = text(p)[1]
    ks = next(k for k, l in enumerate(lines) if l == "B. CONSOLIDATED INCOME STATEMENTS")
    rv, rr, _ = row(p, "Operating revenues", start=ks)
    oi, ro, _ = row(p, "Operating income", start=ks)
    pt, rp, _ = row(p, "Income before income taxes", start=ks)
    tax, rtax, _ = row(p, "Income tax expense", start=ks)
    sh, rs, _ = row(p, "Diluted", start=ks, after=r"^Weighted average common shares outstanding$", n=3)
    assert len(rv) == len(oi) == len(pt) == 3, p
    kc = next(k for k, l in enumerate(lines) if l == "E. CONSOLIDATED STATEMENTS OF CASH FLOWS")
    ocf, rocf, _ = row(p, "Net cash provided by operating activities", start=kc)
    capex, rcapex, _ = row(p, "Capital expenditures", start=kc)
    buy, rbuy, _ = row(p, "Purchase of common stock", start=kc)
    divp, rdivp, _ = row(p, "Dividends paid on common stock", start=kc)
    return dict(rv=rv, oi=oi, pt=pt, tax=tax, sh=sh, ocf=ocf, capex=capex, buy=buy, divp=divp,
                rows=[rr, ro, rp, rtax, rs, rocf, rcapex, rbuy, rdivp])


# the company's EPS excluding only listed one-offs (the ACN rule, as decided in 2008), from the release that first prints each year:
# 2014 $2.65 (the Q4 2014 release, without the Integrys acquisition costs), 2015 $2.64 and 2016 $2.97 (the Q4 2016 release, without the
# acquisition costs); filled in below once the releases are read: {year: (eps, source id, why)}
ADJ = {}


def vintage(fy, prev):
    """One 10-K vintage: the five-year selected data, the income statement (three years), the cash flows, Item 1's and 1A's words.
    Years the selected data no longer prints are carried from the previous vintage with their own sources."""
    sid = TENK[fy][0]
    p = D[fy]
    lines = text(p)[1]
    if fy <= 2014:
        k0 = next(k for k, l in enumerate(lines) if l == "CONSOLIDATED SELECTED FINANCIAL AND STATISTICAL DATA")
        eps, reps, _ = row(p, "Diluted", start=k0, after=r"^Earnings per share - Continuing Operations")
        dps, rdps, _ = row(p, "Dividends per share of common stock", start=k0)
        ut, rut, _ = row(p, "Utility energy", start=k0)
        rev, rrev, _ = row(p, "Total operating revenues", start=k0)
        st = statement_old(p)
        sel_sh, rsel_sh = None, None
        g_ut, g_ut_prev, rg = ut[0], ut[1], rut
    else:
        k0 = next(k for k, l in enumerate(lines) if l == "COMPARATIVE FINANCIAL DATA AND OTHER STATISTICS")
        rev, rrev, _ = row(p, "Operating revenues", start=k0)
        sel_sh, rsel_sh, _ = row(p, "Diluted", start=k0, after=r"^Weighted average common shares outstanding$")
        eps, reps, _ = row(p, "Diluted", start=k0, after=r"^Earnings per share$")
        dps, rdps, _ = row(p, "Dividends per share of common stock", start=k0)
        st = statement_new(p)
        ug, rg, _ = row(p, "Total utility operating revenues")
        assert len(ug) == 3
        g_ut, g_ut_prev = ug[0], ug[1]
        assert len(sel_sh) == 5
    assert len(rev) == len(eps) == len(dps) == 5
    assert st["rv"][0] == rev[0] and abs(eps[0] - eps[0]) < 1e-9, (fy, "the statement's revenue equals the selected data's")
    for s_ in (WHY_HOLD[fy], WHY_SEASON[fy], WHY_FLUCT[fy], LISTING, GHG):
        quote(p, s_)
    low = text(p)[0].lower()
    if fy <= 2014:
        quote(p, WHY_CYC)
        assert low.count("cyclical") == 1, (fy, "a 10-K that says cyclical beyond the real estate sentence")
    else:
        assert "cyclical" not in low, (fy, "a 10-K that says cyclical: read it first")
    reads = theme_reads(fy, low)
    keep = [str(y) for y in range(fy - 9, fy + 1)]
    sel = {str(fy - i): i for i in range(5)}
    stm = {str(fy - i): i for i in range(3)}
    en, es, eg, rv_, rs_, sh_, ss_ = ({k: prev[x][k] for k in prev[x] if k in keep} for x in
                                      ("eps_normalized", "eps_sources", "eps_gaap", "revenue_usd_b", "revenue_sources",
                                       "diluted_shares_m", "shares_sources"))
    epub = {k: v for k, v in prev["eps_published"].items() if k in keep}
    spub = {k: v for k, v in prev["shares_published"].items() if k in keep}
    pubd = lambda s_: S[s_]["published"]
    for y, i in sel.items():
        eg[y] = eps[i]
        rv_[y] = round(rev[i] / 1000, 6)
        rs_[y] = sid
        if int(y) in ADJ and pubd(ADJ[int(y)][1]) <= pubd(sid):
            en[y], es[y] = ADJ[int(y)][0], ADJ[int(y)][1]
        elif int(y) not in (2004, 2005, 2006):
            en[y], es[y] = eps[i], sid
        epub[y] = pubd(es[y])
        if sel_sh is not None:
            sh_[y], ss_[y], spub[y] = sel_sh[i], sid, pubd(sid)
    for y, i in stm.items():
        assert sel_sh is None or sel_sh[i] == st["sh"][i], (fy, y, "the selected data's diluted shares equal the statement's")
        sh_[y], ss_[y], spub[y] = st["sh"][i], sid, pubd(sid)
    assert sorted(en) == sorted(eg) == sorted(rv_) == sorted(sh_) == keep, (fy, sorted(en), keep)
    assert fy < 2015 or (eg["2011"] == en["2011"] == 2.24 and all(eg[y] == en[y] for y in ("2012", "2013"))), (fy, "the selected data's "
                                                                                                             "net income EPS")
    rv, oi, pt, tax = st["rv"], st["oi"], st["pt"], st["tax"]
    other, other_prev = rev[0] - g_ut, rev[1] - g_ut_prev
    tests = {y: t for y, t in prev.get("one_off_tests", {}).items() if y in keep}
    tests.update({k: (TESTS_EARLY.get(k, v) if fy < 2016 else v) for k, v in TESTS.items() if k in keep and k in sel})
    first_kept = int(keep[0])
    v = {"published": pubd(sid),
         "sources": [sid] + sorted({s_ for y in keep for s_ in (es[y], rs_[y], ss_[y]) if s_ != sid}, key=lambda x: int(x[2:])),
         "company": "Wisconsin Energy Corporation" if fy <= 2014 else "WEC Energy Group, Inc.", "exchange": "NYSE", "symbol": "WEC",
         "business_line": BUSINESS[fy],
         "fy_label": f"FY{fy % 100:02d}", "fiscal_year_ends": {y: f"{y}-12-31" for y in keep},
         "eps_normalized": dict(sorted(en.items())), "eps_gaap": dict(sorted(eg.items())), "eps_sources": dict(sorted(es.items())),
         "eps_published": dict(sorted(epub.items())),
         "eps_first_excluded": {},
         "one_off_tests": dict(sorted(tests.items())),
         "revenue_usd_b": dict(sorted(rv_.items())), "revenue_sources": dict(sorted(rs_.items())),
         "diluted_shares_m": dict(sorted(sh_.items())), "shares_sources": dict(sorted(ss_.items())),
         "shares_published": dict(sorted(spub.items())),
         "shares_note": ("weighted average diluted shares, millions (each year from the latest income statement or selected data that prints "
                         "it; the years before 2011 as the pre-split statements print them, doubled by the builder for the 2011 split"
                         + ("; the Integrys acquisition's shares from June 29, 2015, as published)" if fy >= 2015 else ")")),
         "normalization": ("diluted EPS from continuing operations, each year from the latest filing that reports it; the company's adjusted "
                           "EPS for 2004-2006 (the 2008 decision)" + ("" if fy < 2014 else " and, from its release, for 2014 (without the "
                                                                     "Integrys acquisition costs, $2.65 against GAAP $2.59)")
                           + ("" if fy < 2016 else ", 2015 ($2.64 against GAAP $2.34) and 2016 ($2.97 against "
                                                         "GAAP $2.96) (without the acquisition costs, the Q4 2016 release)")
                           + ": the ACN rule; no year's listed one-offs come near the one-off tests"
                           + ("" if fy < 2015 else f"; 2011 at ${eg['2011']:.2f} on net income attributed to common shareholders, as the "
                              f"FY{fy} 10-K's selected data prints it (its continuing $2.18 in the earlier vintages: a seam, as published)")
                           + "; per-share figures published before the 2-for-1 split effective 2011-03-02 are restated by the builder"),
         "pe_window_start": "1990-01-01",
         "prev_fy_op_margin": mg(oi[0], rv[0]),
         "prev_fy_op_margin_note": f"FY{fy % 100:02d} operating income ${oi[0]:,.1f}M / operating revenues ${rv[0]:,.1f}M (the income statement)",
         "check_pretax_margin": mg(pt[0], rv[0]),
         "check_pretax_note": (f"FY{fy % 100:02d} income before income taxes ${pt[0]:,.1f}M / operating revenues ${rv[0]:,.1f}M"),
         "tax_rate": round(tax[0] / pt[0], 4),
         "tax_note": f"FY{fy % 100:02d} income taxes ${tax[0]:,.1f}M / pre-tax income ${pt[0]:,.1f}M",
         "prev_fy_sales_growth": round((rev[0] / rev[1] - 1) * 100, 1),
         "fcf_label": f"FY{fy % 100:02d}", "fcf_b": round((st["ocf"][0] + st["capex"][0]) / 1000, 2),
         "fcf_note": (f"cash provided by operating activities ${st['ocf'][0]:,.1f}M less capital expenditures ${-st['capex'][0]:,.1f}M"),
         "cash_return_text": (f"dividends paid on common stock ${-st['divp'][0]:,.1f}M in {fy} (${dps[0]:.4g} a share), purchase of "
                              f"common stock ${-st['buy'][0]:,.1f}M"),
         "dividend_annual": dps[0],
         "dividend_note": f"${dps[0]:.4g} a share in {fy} (the FY{fy % 100:02d} 10-K's selected data)",
         "groups": [["Utility energy" if fy <= 2014 else "Utility operations", round(g_ut / 1000, 4), round((g_ut / g_ut_prev - 1) * 100, 1)],
                    [("Non-utility energy and other, with eliminations" if fy <= 2014 else "We Power, corporate and other, with eliminations"),
                     round(other / 1000, 4), round((other / other_prev - 1) * 100, 1) if other_prev > 0 else None]],
         "groups_basis": (f"FY{fy % 100:02d} operating revenues by segment (the selected data)" if fy <= 2014 else
                          f"FY{fy % 100:02d} total utility operating revenues (Item 1's regulated rates table) and the rest of operating revenues"),
         "margin_signal_name": "EPS growth (continuing)",
         "kind": "DURABLE",
         "kind_text": ("An electric and gas utility holding company (rate-regulated utilities in Wisconsin and Michigan)" if fy <= 2014 else
                       "An electric and natural gas utility holding company (rate-regulated utilities in Wisconsin, Illinois, Michigan and "
                       "Minnesota, and an equity interest in ATC)"),
         "why": (f"'{WHY_HOLD[fy]}' '{WHY_SEASON[fy]}' '{WHY_FLUCT[fy]}' (the FY{fy} 10-K's own words; "
                 + (f"its one use of the word cyclical is a risk to real estate investments, '{WHY_CYC}', not the utility business, so DURABLE)"
                    if fy <= 2014 else "it does not use the word cyclical, so DURABLE)")),
         "cloud_words": 0,
         "theme_reads": reads,
         "rows": [rrev, reps, rdps] + ([rut] if fy <= 2014 else [rsel_sh, rg]) + st["rows"]}
    if fy >= 2015:
        v["key_tail"] = KEY_TAIL_NEW
    return v


# ── the earnings releases (the prints) and the 10-Qs' and 10-Ks' electric MWh tables ─────────────────────────────────────────────
def mwh_q(p, nine=False):
    """The quarter's (or the first nine months') total electric MWh sales (current, year-ago; thousands) and the row text: the electric
    utility operations table to Q2 2015, the Wisconsin segment's 'Electric Sales Volumes' table from Q3 2015 (its columns by header)."""
    lines = text(p)[1]
    per = r"during the first nine months" if nine else r"during the (first|second|third) quarter|during the three months ended"
    old_k = [i for i, l in enumerate(lines) if re.match(r"^Electric Revenues \| MWh( Sales)?$", l) and
             any(re.search(per, x) for x in lines[max(0, i - 4):i])]
    if old_k:
        v, r, _ = row(p, "Total", start=old_k[0])
        assert len(v) == 6, (p, v)
        return v[3], v[5], [r], None
    head = r"Nine Months Ended" if nine else r"Three Months Ended"
    k = next(i for i, l in enumerate(lines) if l.startswith("Electric Sales Volumes |") and
             any(re.match(head, x) for x in lines[max(0, i - 3):i]))
    hdr = cells_of(lines[k])
    v, r, kk = row(p, r"Total sales in MWh( \*)?", start=k)
    assert len(v) == 3 and kk < k + 14, (p, v)
    return v, hdr, [r], kk


def mwh_cols(v, hdr, y):
    c = hdr[1:]
    return v[c.index(str(y))], v[c.index(str(y - 1))]


def mwh_quarter(p, y):
    a, b, rows, kk = mwh_q(p)
    if kk is None:
        return a, b, rows
    m1, m0 = mwh_cols(a, b, y)
    return m1, m0, rows


def mwh_nine(p, y, with_choice=False):
    """The first nine months; with_choice adds the 'Electric Customer Choice*' row (for a 10-K whose total includes those sales)."""
    a, b, rows, kk = mwh_q(p, nine=True)
    if kk is None:
        assert not with_choice
        return a, b, rows
    n1, n0 = mwh_cols(a, b, y)
    if with_choice:
        lines = text(p)[1]
        assert lines[kk + 1].startswith("Electric Customer Choice* |"), (p, "the customer choice row follows the total")
        cv, cr, _ = row(p, r"Electric Customer Choice\*", start=kk + 1)
        c1, c0 = mwh_cols(cv, b, y)
        return round(n1 + c1, 1), round(n0 + c0, 1), rows + [cr]
    return n1, n0, rows


def mwh_year(p, y):
    lines = text(p)[1]
    ks = [i for i, l in enumerate(lines) if l.startswith("Electric Revenues and Gross Margin | MWh Sales")]
    if ks:
        v, r, _ = row(p, "Total", start=ks[0])
        assert len(v) == 6
        return v[3], v[4], [r], False
    k = next(i for i, l in enumerate(lines) if l.startswith(f"Electric Sales Volumes | {y} | {y - 1} |"))
    v, r, kk = row(p, r"Total sales in MWh( \*)?", start=k)
    incl = r.startswith("Total sales in MWh *")
    if incl:
        quote(p, "* | Includes distribution sales for customers who have purchased power from an alternative electric supplier in Michigan.")
    return v[0], v[1], [r], incl


STMT = r"^(CONSOLIDATED CONDENSED|CONDENSED CONSOLIDATED|CONSOLIDATED) INCOME STATEMENTS"
END = r"^(WISCONSIN ENERGY CORPORATION|WEC ENERGY GROUP, INC\.)$"
# the company's EPS excluding a listed one-off, where the release prints it: (the print's quarter, the year-ago quarter as the release
# shows it), each read from its own sentence or table row (the 2008 rule: "at the company's figure where the release prints one
# excluding a listed item ... each against the year-ago quarter as the release shows it")
ADJ_Q = {
    "Q3 2014": ("Excluding the effect of this item, adjusted earnings in the third quarter of 2014 were 57 cents per share.", 0.57, None),
    "Q4 2014": ("Excluding the effect of this item, adjusted earnings for the fourth quarter of 2014 were 56 cents a share.", 0.56, None),
    "Q1 2015": ("Excluding the effect of this item, adjusted earnings for the first quarter of 2015 were 90 cents a share.", 0.90, None),
    "Q2 2015": ("Excluding the effect of this item, adjusted earnings for the second quarter of 2015 were 59 cents a share.", 0.59, None),
    "Q1 2016": (r"WEC Energy adjusted EPS", None, r"^2016 Q1 \| 2015 Q1$"),
    "Q2 2016": (r"WEC Energy Group adjusted EPS\*", None, r"^2016 Q2 \| 2015 Q2$"),
    "Q3 2016": (r"WEC Energy Group adjusted EPS", None, r"^2016 Q3 \| 2015 Q3$"),
    "Q4 2016": (r"WEC Energy Group adjusted EPS", None, r"^2016 Q4 \| 2015 Q4$"),
    "Q3 2017": (r"WEC Energy Group adjusted EPS", "prior", r"^2016 Q3 \| 2016 YTD$")}
PRINTS = []
for sid, acc, qtr, fy, qn, rel, nxt in REL:
    p = path(acc, "EX-99__*.rows.txt")
    lines = text(p)[1]
    ks = next(k for k, l in enumerate(lines) if re.search(STMT, l))
    ke = next(k for k in range(ks + 1, len(lines)) if re.search(END, lines[k]))   # the next statement's heading
    rv, rrv, _ = row(p, NOCASE("Operating Revenues"), start=ks)
    oi, roi, _ = row(p, NOCASE("Operating Income"), start=ks)
    pt, rpt, kpt = row(p, NOCASE("Income Before Income Taxes"), start=ks)
    eg, reg, keg = row(p, "Diluted", start=ks, after=NOCASE(r"^Earnings Per Share$"))
    sh, rsh, ksh = row(p, "Diluted", start=ks, after=NOCASE(r"^Weighted Average Common"))
    dvl = [k for k in range(ks, ke) if re.match(NOCASE(r"^Dividends Per Share of Common Stock \|"), lines[k])]
    if dvl:
        dv, rdv, kdv = row(p, NOCASE("Dividends Per Share of Common Stock"), start=ks)
        dps = dv[0] if cells_of(rdv)[1] not in ("—", "-") else None      # no dividend in the quarter (the merger's timing): no rate
    else:
        dps, rdv, kdv = None, None, ks                                    # the Q2 2015 release prints no dividend row
    assert max(kpt, keg, ksh, kdv) < ke and keg < ksh, (qtr, "the parent's own income statement")
    assert not any("Discontinued" in l or "discontinued" in l for l in lines[ks:ke]), qtr
    nc = 2 if qn == 1 else 4
    assert len(rv) == len(oi) == len(pt) == len(eg) == len(sh) == nc, (qtr, rv, eg)
    eq, eq0, adj_note = eg[0], eg[1], ""
    if qtr in ADJ_Q:
        what, val, anchor = ADJ_Q[qtr]
        if anchor is None:
            quote(p, what)
            eq = val
            adj_note = f"; the release's figure excluding the Integrys acquisition costs: '{what}' (GAAP {usd(eg[0])})"
        else:
            av, ar, _ = row(p, what, after=anchor)
            assert len(av) == 2
            if val == "prior":
                eq0 = av[0]
                adj_note = (f"; the year-ago quarter at the release's adjusted EPS excluding the acquisition costs ({usd(av[0])}, GAAP "
                            f"{usd(eg[1])}: '{ar}'); the quarter has no listed item")
            else:
                eq, eq0 = av
                adj_note = (f"; the release's adjusted EPS excluding the acquisition costs, both quarters as it shows them: '{ar}' (GAAP "
                            f"{usd(eg[0])} vs {usd(eg[1])})")
    if qn != 4:
        qsid, qacc = TENQ[(f"Q{qn}", fy)]
        m1, m0, mrows = mwh_quarter(path(qacc, "10-Q__*.rows.txt"), fy)
        seg = " (the Wisconsin segment's electric sales volumes)" if (fy, qn) >= (2015, 3) else ""
        mnote = f"electric MWh sales {m1:,.1f} vs {m0:,.1f} thousand (the Q{qn} {fy} 10-Q{seg})"
        msrc = qsid
    else:
        y1, y0, yrows, incl = mwh_year(D[fy], fy)
        qsid3, qacc3 = TENQ[("Q3", fy)] if fy >= 2014 else Q3_2013
        n1, n0, nrows = mwh_nine(path(qacc3, "10-Q__*.rows.txt"), fy, with_choice=incl)
        m1, m0 = round(y1 - n1, 1), round(y0 - n0, 1)
        mnote = (f"electric MWh sales {m1:,.1f} vs {m0:,.1f} thousand (the FY{fy} 10-K's year, {y1:,.1f} vs {y0:,.1f}, less the Q3 {fy} "
                 f"10-Q's nine months, {n1:,.1f} vs {n0:,.1f}" + (", its customer choice sales added as the 10-K's total includes them"
                                                                  if incl else "") + ")")
        mrows, msrc = yrows + nrows, TENK[fy][0]
    raw = {"rev_m": rv[0], "rev_prior_m": rv[1], "oi_m": oi[0], "oi_prior_m": oi[1], "pti_m": pt[0], "pti_prior_m": pt[1],
           "eps_q": eq, "eps_q_prior": eq0, "eps_gaap_q": eg[0], "eps_gaap_q_prior": eg[1], "dil_sh_m": sh[0], "dps_q": dps}
    pr = {
        "quarter": qtr, "fy": fy, "q": qn, "published": S[sid]["published"], "source": sid, "release": rel,
        "release_time": S[sid]["filed"], "raw": raw,
        "rows": {"revenue": rrv, "op_income": roi, "pretax": rpt, "eps": reg, "shares": rsh, "dividend": rdv},
        "sales_b": round(rv[0] / 1000, 4), "sales_pct": g1(rv[1], rv[0]),
        "opm": mg(oi[0], rv[0]), "opm_bp": round((mg(oi[0], rv[0]) - mg(oi[1], rv[1])) * 100, 1),
        "ptm": mg(pt[0], rv[0]), "ptm_bp": round((mg(pt[0], rv[0]) - mg(pt[1], rv[1])) * 100, 1),
        "eps_q": eq, "eps_q_prior": eq0, "eps_pct": g1(eq0, eq), "diluted_shares_m": sh[0],
        "sales_note": (f"operating revenues ${rv[0]:,.1f}M vs ${rv[1]:,.1f}M, operating income ${oi[0]:,.1f}M vs ${oi[1]:,.1f}M, pre-tax "
                       f"income ${pt[0]:,.1f}M vs ${pt[1]:,.1f}M (the release's income statement, each quarter as the release shows it)"),
        "eps_note": f"{usd(eq)} vs {usd(eq0)}, diluted (net income attributed to common shareholders; no discontinued operations){adj_note}",
        "next_print": nxt, "source_title": S[sid]["title"],
        "mwh": {"published": S[msrc]["published"], "source": msrc, "mwh_k": m1, "mwh_prior_k": m0, "mwh_pct": g1(m0, m1),
                "note": mnote, "rows": mrows}}
    assert pr["mwh"]["published"] >= pr["published"], (qtr, "the MWh table follows the release")
    PRINTS.append(pr)

# the full years of the Q4 prints (until the 10-K, accepted weeks later) and the company's figures excluding only one-offs
R = {x[2]: (x[0], x[1]) for x in REL}
qa14 = quote(path(R["Q4 2014"][1], "EX-99__*.rows.txt"), "Costs related to the acquisition of Integrys Energy reduced 2014 earnings by "
             "6 cents a share. Excluding the effect of this item, adjusted earnings for the year 2014 were $2.65 a share.")
p16 = path(R["Q4 2016"][1], "EX-99__*.rows.txt")
fv16, fr16, _ = row(p16, "WEC Energy Group adjusted EPS", after=r"^2016 Full Year \| 2015 Full Year\*$")
assert fv16 == [2.97, 2.64]
qa16 = quote(p16, "WEC Energy Group's adjusted earnings per share, which exclude acquisition costs, increased 33 cents per share, from $2.64 "
             "for the full-year 2015 to $2.97 for the full-year 2016.")
q15leg = quote(path(R["Q4 2015"][1], "EX-99__*.rows.txt"), "Wisconsin Energy’s stand-alone earnings for the full year 2015, excluding "
               "Integrys earnings and acquisition costs, increased to $2.73 a share.")
ADJ.update({2014: (2.65, R["Q4 2014"][0], qa14), 2015: (2.64, R["Q4 2016"][0], qa16), 2016: (2.97, R["Q4 2016"][0], qa16)})
TESTS = {"2013": ("no item listed as a one-off: the Q4 2013 release prints only GAAP figures (its $48.0 million Treasury Grant is a line "
                  "of the income statement, not called a one-off, and no figure without it is printed): kept at GAAP"),
         "2014": (f"the Integrys acquisition costs, a listed one-off ($0.06 a share) far under half the year: the company's $2.65 ('{qa14}', "
                  "the Q4 2014 release; the ACN rule)"),
         "2015": ("the Integrys acquisition costs, a listed one-off ($0.39 a share after tax by the Q4 2015 release's legacy table, $0.30 by "
                  "the Q4 2016 release's consolidated one), under half the year: GAAP $2.34 until the Q4 2016 release prints the year "
                  f"excluding only them, $2.64 ('{qa16}'; the ACN rule); the Q4 2015 release's '{q15leg}' also leaves out Integrys's own "
                  "results, so it is not used"),
         "2016": f"the acquisition costs, a listed one-off ($0.01 a share): the company's $2.97 ('{qa16}'; the ACN rule)"}
# the 2015 test as the FY2015 vintage states it (the later release's figure is not yet published)
TESTS_EARLY = {"2015": ("the Integrys acquisition costs, a listed one-off ($0.39 a share after tax by the Q4 2015 release's legacy table), "
                        f"under half the year: kept at GAAP $2.34, as no filing yet prints the year excluding only them; the release's "
                        f"'{q15leg}' also leaves out Integrys's own results, so it is not used")}
for pr in PRINTS:
    if pr["q"] != 4:
        continue
    fy = pr["fy"]
    assert S[TENK[fy][0]]["published"] > pr["published"], (pr["quarter"], "the 10-K follows the release")
    r_ = pr["raw"]
    p = path(R[pr["quarter"]][1], "EX-99__*.rows.txt")
    lines = text(p)[1]
    ks = next(k for k, l in enumerate(lines) if re.search(STMT, l))
    rv, _, _ = row(p, NOCASE("Operating Revenues"), start=ks)
    eg, _, _ = row(p, "Diluted", start=ks, after=NOCASE(r"^Earnings Per Share$"))
    sh, _, _ = row(p, "Diluted", start=ks, after=NOCASE(r"^Weighted Average Common"))
    adj = ADJ.get(fy)
    en_ = adj[0] if adj and adj[1] == pr["source"] else eg[2]
    note = (f"FY{fy % 100:02d} {usd(en_)}" + (f" (the company's figure excluding the acquisition costs, '{adj[2]}'; GAAP {usd(eg[2])})"
                                             if en_ != eg[2] else " diluted (the release lists no one-off for the year)" if fy == 2013 else
                                             " diluted (GAAP: the release's only figure without the acquisition costs, "
                                             f"'{q15leg}', also leaves out Integrys's own results)")
            + f", operating revenues ${rv[2]:,.1f}M and {sh[2]} million diluted shares from the {pr['quarter']} release until the 10-K")
    pr["fy_actual"] = {"fy": fy, "fy_label": f"FY{fy % 100:02d}", "eps_normalized": en_, "eps_gaap": eg[2],
                       "revenue_usd_b": round(rv[2] / 1000, 6), "diluted_shares_m": sh[2],
                       "sales_growth": round((rv[2] / rv[3] - 1) * 100, 1), "normalization_note": note}
    if fy == 2016:      # the release first prints 2015 excluding only the acquisition costs: it replaces 2015's GAAP $2.34 from its date
        pr["fy_actual"]["restates"] = {"2015": {"eps_normalized": 2.64, "note": (f"FY15 $2.64, the Q4 2016 release's adjusted EPS excluding "
                                                                                f"the acquisition costs ('{fr16}'; GAAP $2.34), from its date")}}
assert [p_["fy_actual"]["eps_normalized"] for p_ in PRINTS if p_["q"] == 4] == [2.51, 2.65, 2.34, 2.97]
f["prints"] += PRINTS

V = []
prev = old["history_vintages"][-1]
for fy in (2013, 2014, 2015, 2016):
    v = vintage(fy, prev)
    V.append(v)
    prev = v
assert [v["eps_normalized"][str(2000 + int(v["fy_label"][2:]))] for v in V] == [2.51, 2.65, 2.34, 2.97]
assert V[-1]["eps_normalized"]["2015"] == 2.64 and V[-2]["eps_normalized"]["2014"] == 2.65
f["history_vintages"] += V

# ── EPS guides: the investor presentations' (exhibit 99.1, filed) consolidated totals where one first states a new range, and the
# releases' sentences ──────────────────────────────────────────────────────────────────────────────────────────────────────────────
GUIDE = []
DK = {}
for sid_, acc_ in (("WE110", "0000107815-14-000030"), ("WE111", "0000107815-14-000063"), ("WE112", "0000107815-15-000065"),
                   ("WE113", "0000107815-15-000132"), ("WE114", "0000107815-16-000469")):
    day_ = pub(acc_)[0]
    doc = f"investor presentation 8-K of {ROWS[acc_][0]} (Item 7.01, exhibit 99.1)"
    src(sid_, acc_, f"{'Wisconsin Energy Corporation' if day_ < '2015-06-30' else 'WEC Energy Group, Inc.'} {doc}", "EPS guidance")
    DK[sid_] = (acc_, doc)


def g_text(gsid, acc, pat, doc, fy, rng, q_):
    GUIDE.append({"fy": fy, "published": S[gsid]["published"], "source": gsid, "doc": doc, "eps_guide": rng,
                  "quote": quote(path(acc, pat), q_)})


def g_deck(gsid, fy, rng, head, total, span=700):
    acc, doc = DK[gsid]
    p = path(acc, "EX-99*.rows.txt")
    t = text(p)[0]
    i = t.find(head)
    j = t.find(total, i)
    assert 0 <= i < j < i + span, (acc, head, total)
    GUIDE.append({"fy": fy, "published": S[gsid]["published"], "source": gsid, "doc": doc, "eps_guide": rng,
                  "quote": quote(p, t[i:j + len(total)])})


g_deck("WE110", 2014, [2.53, 2.63], "Major Segment Earnings for 2012 – 2014 2012A 2013A 2014E Electric and Gas Utilities",
       "($0.06) ($0.06) ($0.06) $2.35 $2.51 $2.53 to $2.63")
g_deck("WE111", 2014, [2.58, 2.64], "Major Segment Earnings for 2012 – 2014 2012A 2013A 2014E Electric and Gas Utilities",
       "($0.06) ($0.06) ($0.06) $2.35 $2.51 $2.58 to $2.64")
# FY2015: the stand-alone range excluding the external acquisition costs (the ACN rule: a guide given with and without an announced item),
# GAAP $2.59 beside it; while the Integrys acquisition is pending its stand-alone basis is the whole company (the pending-deal rule)
g_deck("WE112", 2015, [2.67, 2.77], "Major Segment Earnings for 2013 – 2015 2013A 2014A(2) 2015E(3)",
       "(3) Stand alone, adjusted earnings (does not include external acquisition costs)", span=900)
g_deck("WE113", 2016, [2.88, 2.94], "Guidance for 2016: $2.88 to $2.94 per share**",
       "** 2016 earnings per share exclude any potential remaining acquisition related costs")
g_deck("WE114", 2017, [3.06, 3.12], "Earnings in 2017 are expected to be in a range of", "$3.06 to $3.12 per share")
g_text(*R["Q2 2017"], "EX-99__*.rows.txt", "Q2 2017 release", 2017, [3.06, 3.12],
       "The company is reaffirming 2017 earnings guidance of $3.06 to $3.12, with an expectation of being in the upper end of the range.")
g_text(*R["Q3 2017"], "EX-99__*.rows.txt", "Q3 2017 release", 2017, [3.06, 3.12],
       "The company is reaffirming its earnings guidance of $3.06 to $3.12 per share, with an expectation of reaching the upper end of the "
       "range for the year.")
GUIDE.sort(key=lambda g: (g["published"], g["fy"]))
f["eps_guides"] += GUIDE

# ── the Integrys acquisition: pending text from the merger agreement's 8-K, the figures as published from its close; the name change ──
MA = src("WE115", "0001104659-14-047564", "Wisconsin Energy Corporation 8-K of 2014-06-23 (Item 1.01: the Integrys merger agreement)",
         "the pending acquisition of Integrys Energy Group (text only until it closes)")
CL = src("WE116", "0001104659-15-048374", "WEC Energy Group, Inc. 8-K of 2015-06-29 (Items 2.01 and 5.03: the Integrys acquisition "
         "completed; the name WEC Energy Group, Inc.)", "the close of the Integrys acquisition; the change of name")
pma = path("0001104659-14-047564", "8-K__*.rows.txt")
qma = quote(pma, "On June 22, 2014, Wisconsin Energy Corporation, a Wisconsin corporation (“Parent”), entered into an Agreement and Plan of "
            "Merger (the “Merger Agreement”) with Integrys Energy Group, Inc., a Wisconsin corporation (the “Company”)")
qcons = quote(pma, "will be cancelled and converted into the right to receive (i) $18.58 in cash, without interest and (ii) 1.128 validly "
              "issued, fully paid and nonassessable shares of common stock of Parent")
pcl = path("0001104659-15-048374", "8-K__*.rows.txt")
qcl = quote(pcl, "On June 29, 2015, Wisconsin Energy Corporation (n/k/a WEC Energy Group, Inc.), a Wisconsin corporation (“Parent”), "
            "completed the previously announced mergers")
qnm = quote(pcl, "to change the name of Parent from “Wisconsin Energy Corporation” to “WEC Energy Group, Inc.”")
f["pending_deals"] = [{"published": S[MA]["published"], "source": MA,
                       "note": (f"'{qma} ...' ({MA}): each Integrys share to receive '$18.58 in cash' and '1.128' shares of common stock "
                                "(the 8-K's words); pending on AS_OF, so text only (no figure is pro forma)")}]
f["deal_closings"] = [{"published": S[CL]["published"], "source": CL, "deal": MA,
                       "note": (f"'{qcl}' ({CL}): Integrys is in the figures from June 29, 2015, as published (its revenues, "
                                "earnings and the shares issued for it)")}]
f["company_names"] = [{"published": S[CL]["published"], "name": "WEC Energy Group, Inc.", "source": CL,
                       "note": f"'{qnm}' (the 8-K of 2015-06-29, {CL}); NYSE: WEC unchanged"}]
# the FY2015 guide's own 'stand alone' basis leaves out Integrys's results once Integrys is the company's (the D 2008 basis rule): from
# the closing 8-K no FY2015 range gives a field, and FY14's EPS stands for FY2015E (the rollover rule)
f["guide_basis_ends"] = [{"fy": 2015, "published": S[CL]["published"], "source": CL,
                          "note": ("the FY2015 range is 'Stand alone' (the investor presentation of 2015-06-03), Wisconsin Energy without "
                                   "Integrys; from the close of the acquisition on June 29, 2015 its basis leaves out the results of a "
                                   "business the company owns, so it gives no field (the D 2008 basis rule) and FY14's EPS stands")}]

# ── dividends: each new quarterly rate from the filing that first states it (a release's quarter, an 8-K's declaration, an investor
# presentation's or a 10-K's statement of the rate the board set) ───────────────────────────────────────────────────────────────────
DVS = []
for sid_, acc_, pat, q_, rate in (
        ("WE117", "0000107815-14-000021", "EX-99*.rows.txt", "The board of directors raised the quarterly dividend in January to 39 cents "
         "a share – equivalent to an annual rate of $1.56 a share", 0.39),
        (TENK[2014][0], TENK[2014][1], "10-K__*.rows.txt", "On January 15, 2015, the Board of Directors increased the quarterly dividend "
         "to $0.4225 per share effective with the first quarter of 2015 dividend payment", 0.4225),
        ("WE118", "0000107815-15-000089", "EX-99*.rows.txt", "**Annualized based on new quarterly dividend of $0.4575", 0.4575),
        ("WE119", "0000107815-16-000227", "EX-99*.rows.txt", "*Annualized based on new quarterly dividend of $0.4950", 0.495),
        ("WE120", "0000107815-17-000092", "EX-99*.rows.txt", "**Annualized based on 1st quarter 2017 dividend of $0.520", 0.52)):
    if sid_ not in S:
        day_ = pub(acc_)[0]
        src(sid_, acc_, f"{'Wisconsin Energy Corporation' if day_ < '2015-06-30' else 'WEC Energy Group, Inc.'} investor presentation 8-K of "
            f"{ROWS[acc_][0]} (Item 7.01, exhibit 99.1)", "the quarterly dividend rate")
    DVS.append((S[sid_]["published"], rate, sid_, quote(path(acc_, pat), q_)))
OUT_DIV = []
prev_rate = old["dividends"][-1]["quarterly"]
cand = sorted([(d_, r_, s_, f"'{q_}' ({s_})", True) for d_, r_, s_, q_ in DVS]
              + [(pr["published"], pr["raw"]["dps_q"], pr["source"], f"the {pr['quarter']} release's dividends per share for the quarter", False)
                 for pr in PRINTS if pr["raw"]["dps_q"] is not None])
prev_decl = True
for d_, r_, s_, why, decl in cand:
    if abs(r_ - prev_rate) < 0.005:
        continue                  # the same rate restated (the Q4 2015 release's 0.46 is the $0.4575 rounded): the first filing stands
    if r_ < prev_rate and prev_decl:
        continue                  # a release reporting the quarter's old rate after the next one was stated (Q4 2013's $0.3825; the 2010-2013 rule)
    OUT_DIV.append({"published": d_, "quarterly": r_, "source": s_, "note": f"{dm(r_)} a quarter, {dm(r_ * 4)} a year: {why}",
                    **({"declared": True} if decl else {})})
    prev_rate, prev_decl = r_, decl
assert [(d["published"], d["quarterly"]) for d in OUT_DIV] == [("2014-01-24", 0.39), ("2015-02-27", 0.4225), ("2015-07-31", 0.4575),
                                                                ("2016-02-16", 0.495), ("2017-02-15", 0.52)], OUT_DIV
assert all(d.get("declared") for d in OUT_DIV)
f["dividends"] += OUT_DIV

# ── the rest of the sheet ────────────────────────────────────────────────────────────────────────────────────────────────────────
f["_doc"] = old["_doc"].replace("and gen_wec_1013.py (2010-2013)", "gen_wec_1013.py (2010-2013) and gen_wec_1417.py (2014-2017)")
assert "gen_wec_1417.py" in f["_doc"]

# every earlier fact unchanged
for k in ("history_vintages", "prints", "eps_guides", "dividends"):
    assert f[k][:len(old[k])] == old[k], k
for k, v in old["sources"].items():
    assert f["sources"][k] == v, k
for k in ("guides", "events", "listings", "rule_t", "splits", "distributions", "price_basis"):
    assert f[k] == old[k], k
assert not old["company_names"] and "pending_deals" not in old and "guide_basis_ends" not in old and "deal_closings" not in old
out = A.out or os.path.join(REPO, "retro", "facts", "WEC.json")
with open(out, "w", encoding="utf-8") as fh:
    json.dump(f, fh, ensure_ascii=False, indent=1)
    fh.write("\n")
ck = A.checklist or os.path.join(SP, "checklist_wec_1417.json")
with open(ck, "w", encoding="utf-8") as fh:
    json.dump(CHECK, fh, ensure_ascii=False, indent=1)
print(f"wrote {out}: {len(f['sources'])} sources ({len(f['sources']) - len(old['sources'])} new), {len(V)} vintages, {len(PRINTS)} "
      f"prints, {len(GUIDE)} guides, {len(OUT_DIV)} dividends; checklist {ck} ({sum(len(s) for s in CHECK.values())} strings)")
