#!/usr/bin/env python3
"""Extend retro/facts/WEC.json with 2010-2013 (filings accepted 2010-01-01 to 2013-12-31), asserting that every earlier fact is
unchanged. Same discipline as gen_wec.py: Wisconsin Energy Corporation's consolidated figures and per-share data only (each income
statement located by its heading, Wisconsin Electric's own statements, printed after the parent's in the releases, never read); each raw
figure is read from its own labelled row (the row text is kept in the fact and written to the verbatim checklist); every rate, margin
and change is computed, never typed; every quoted sentence or table fragment is asserted present in its own filing word for word. Only
filings accepted on or before 2013-12-31 are read. The downloads (keep them outside the repo, e.g. the session scratchpad):

    python3 retro/tools/edgar.py index 783325 <dir>
    python3 retro/tools/edgar.py fetch 783325 <dir> --from 2010-01-01 --to 2013-12-31 --forms 8-K 8-K/A 10-Q 10-K 10-K/A
    python3 retro/tools/edgar.py fetch 783325 <dir> --acc 0000107815-09-000062          # the Q3 2009 10-Q (Q4 2009's nine months)

    python3 -I retro/generators/wec/gen_wec_1013.py --filings <dir> [--facts-in <2008-2009 sheet>] [--out retro/facts/WEC.json]
    python3 -I retro/tools/verbatim.py <dir>/checklist_wec_1013.json

--facts-in is the 2008-2009 sheet gen_wec.py writes (default: retro/facts/WEC.json, which must then hold 2008-2009 only). What the batch
reads and decides is in retro/README.md, "WEC 2010-2013". Later ranges append the same way (a gen_wec_1417.py reading this sheet), keeping
every source id and fact written here.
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
CIK = 783325
ROWS = {r[3]: r for r in json.load(open(os.path.join(SP, "allrows.json")))}
chart = retro_tool.chart("WEC")
off = chart["meta"]["gmtoffset"]
TDAYS = sorted({dt.datetime.fromtimestamp(t + off, dt.timezone.utc).date().isoformat()
                for t, c in zip(chart["timestamp"], chart["indicators"]["quote"][0]["close"]) if c is not None})
old = json.load(open(A.facts_in or os.path.join(REPO, "retro", "facts", "WEC.json"), encoding="utf-8"))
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
    assert START <= day <= CUT or acc == "0000107815-09-000062", (acc, day)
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
SPLIT_EFF = "2011-03-02"          # Yahoo's date of the 2-for-1 split (distributed 2011-03-01, the shares trading split from 2011-03-02)

# ── the 10-Ks (the history vintages) ─────────────────────────────────────────────────────────────────────────────────────────────
TENK = {2009: ("WE33", "0000107815-10-000046"), 2010: ("WE34", "0000107815-11-000028"), 2011: ("WE35", "0000107815-12-000039"),
        2012: ("WE36", "0000107815-13-000055")}
for fy, (sid, acc) in TENK.items():
    src(sid, acc, f"Wisconsin Energy Corporation FY{fy} 10-K",
        f"history vintage FY{fy} (selected data, income statement, cash flows); the Q4 {fy} quarter's electric MWh (the year's electric "
        "utility table less the nine months); the 'why'")
D = {fy: path(acc, "10-K__*.rows.txt") for fy, (sid, acc) in TENK.items()}
SELHEAD = r"^CONSOLIDATED SELECTED FINANCIAL AND STATISTICAL DATA$"
STMHEAD = r"^CONSOLIDATED INCOME STATEMENTS?$"

WHY_HOLD = ("Wisconsin Energy Corporation is a diversified holding company with subsidiaries primarily in a utility energy segment and a "
            "non-utility energy segment.")
WHY_SEASON = "Energy sales are impacted by seasonal factors and varying weather conditions from year-to-year."
WHY_GAS = {2009: "Our gas utility business is highly seasonal due to the heating requirements of residential and commercial customers.",
           2010: "Our gas utility business is highly seasonal due to the heating requirements of residential and commercial customers.",
           2011: ("Our gas utility business is highly seasonal due to the heating requirements of residential and commercial customers, and "
                  "annual gas sales are impacted by the variability of winter temperatures."),
           2012: ("Our gas utility business is highly seasonal due to the heating requirements of residential and commercial customers, and "
                  "annual gas sales are impacted by the variability of winter temperatures.")}
WHY_CYC = "The cyclical nature of property values that could affect our real estate investments."
LISTING = 'Our common stock is listed on the New York Stock Exchange under the ticker symbol "WEC."'
BUSINESS = {2009: old["history_vintages"][-1]["business_line"],
            **{y: ("an electric and gas utility holding company: Wisconsin Electric and Wisconsin Gas (both doing business as We Energies) in "
                   "Wisconsin and Michigan's Upper Peninsula, and We Power, which built the Power the Future generating units and leases "
                   "them to Wisconsin Electric (Edison Sault Electric sold in May 2010)") for y in (2010, 2011, 2012)}}


def statement(p):
    lines = text(p)[1]
    ks = next(k for k, l in enumerate(lines) if re.search(STMHEAD, l) and any(re.match(r"^Year Ended December 31", x)
                                                                              for x in lines[k + 1:k + 4]))
    rv, rr, _ = row(p, r"(Total )?Operating Revenues", start=ks)
    oi, ro, _ = row(p, "Operating Income", start=ks)
    pt, rp, kp = row(p, r"(Income from Continuing Operations Before Income Taxes|Operations Before Income Taxes)", start=ks)
    assert not rp.startswith("Operations") or lines[kp - 1] == "Income from Continuing", (p, "the pre-tax row")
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


ADJ_YEARS = (2004, 2005, 2006)      # the company's adjusted EPS (the 2008 decision), kept as first published


def vintage(fy, prev):
    """One 10-K vintage: the five-year selected data, the income statement (three years), the cash flows, Item 1's and 1A's words.
    Years the selected data no longer prints are carried from the previous vintage with their own sources."""
    sid = TENK[fy][0]
    p = D[fy]
    k0 = next(k for k, l in enumerate(text(p)[1]) if re.search(SELHEAD, l))
    eps, reps, _ = row(p, "Diluted", start=k0, after=r"^Earnings per share - Continuing Operations")
    dps, rdps, _ = row(p, "Dividends per share of common stock", start=k0)
    ut, rut, _ = row(p, "Utility energy", start=k0)
    rev, rrev, _ = row(p, "Total operating revenues", start=k0)
    assert len(rev) == len(ut) == len(eps) == len(dps) == 5
    st = statement(p)
    assert st["rv"][0] == rev[0], (fy, "the statement's revenue equals the selected data's")
    for s_ in (WHY_HOLD, WHY_SEASON, WHY_GAS[fy], WHY_CYC, LISTING):
        quote(p, s_)
    low = text(p)[0].lower()
    assert low.count("cyclical") == 1, (fy, "a 10-K that says cyclical beyond the real estate sentence")
    assert "cloud" not in low and "offshore" not in low, (fy, "a 10-K with cloud or offshore words: read them first")
    keep = [str(y) for y in range(fy - 9, fy + 1)]
    sel = {str(fy - i): i for i in range(5)}
    stm = {str(fy - i): i for i in range(3)}
    en, es, eg, rv_, rs_, sh_, ss_ = ({k: prev[x][k] for k in prev[x] if k in keep} for x in
                                      ("eps_normalized", "eps_sources", "eps_gaap", "revenue_usd_b", "revenue_sources",
                                       "diluted_shares_m", "shares_sources"))
    for y, i in sel.items():
        eg[y] = eps[i]
        rv_[y] = round(rev[i] / 1000, 6)
        rs_[y] = sid
        if int(y) not in ADJ_YEARS:
            en[y], es[y] = eps[i], sid
    for y, i in stm.items():
        sh_[y], ss_[y] = st["sh"][i], sid
    assert sorted(en) == sorted(eg) == sorted(rv_) == sorted(sh_) == keep, (fy, sorted(en), keep)
    pubd = lambda s_: S[s_]["published"]
    rv, oi, pt, tax = st["rv"], st["oi"], st["pt"], st["tax"]
    other, other_prev = rev[0] - ut[0], rev[1] - ut[1]
    post = S[sid]["published"] >= SPLIT_EFF
    tests = {y: t for y, t in prev.get("one_off_tests", {}).items() if y in keep}
    for y in [y for y in sel if int(y) >= 2009 and y not in tests]:
        tests[y] = ("no item listed as a one-off: the Q4 release prints only GAAP figures and the selected data carries no note for "
                    "the year: kept at GAAP")
    first_kept = int(keep[0])
    v = {"published": S[sid]["published"],
         "sources": [sid] + sorted({s_ for y in keep for s_ in (es[y], rs_[y], ss_[y]) if s_ != sid}, key=lambda x: int(x[2:])),
         "company": "Wisconsin Energy Corporation", "exchange": "NYSE", "symbol": "WEC", "business_line": BUSINESS[fy],
         "fy_label": f"FY{fy % 100:02d}", "fiscal_year_ends": {y: f"{y}-12-31" for y in keep},
         "eps_normalized": dict(sorted(en.items())), "eps_gaap": dict(sorted(eg.items())), "eps_sources": dict(sorted(es.items())),
         "eps_published": {y: pubd(es[y]) for y in sorted(es)},
         "eps_first_excluded": {},
         "one_off_tests": dict(sorted(tests.items())),
         "revenue_usd_b": dict(sorted(rv_.items())), "revenue_sources": dict(sorted(rs_.items())),
         "diluted_shares_m": dict(sorted(sh_.items())), "shares_sources": dict(sorted(ss_.items())),
         "shares_published": {y: pubd(ss_[y]) for y in sorted(ss_)},
         "shares_note": ("weighted average diluted shares, millions (each year from the latest income statement that prints a clean "
                         "diluted row" + ("; the years before 2009 as the pre-split statements print them, doubled by the builder for "
                                          "the 2011 split" if post else "") + ")"),
         "normalization": ("diluted EPS from continuing operations" + (f" ({first_kept} on net income as the latest filing reports it)"
                                                                       if first_kept <= 2000 else "")
                           + ", each year from the latest filing that reports it (the years before 2009 restated without Edison Sault "
                           "by the 10-Ks that follow its May 2010 sale, as published); the company's adjusted EPS from continuing "
                           "operations for 2004-2006 (excluding the debt redemption and severance costs, the reversals of state tax "
                           "operating losses and the Guardian Pipeline gain its Q4 releases list: the ACN rule); no year's listed "
                           "one-offs come near the one-off tests" + ("; per-share figures published before the 2-for-1 split effective "
                                                                      "2011-03-02 are restated by the builder" if post else "")),
         "pe_window_start": "1990-01-01",
         "prev_fy_op_margin": mg(oi[0], rv[0]),
         "prev_fy_op_margin_note": f"FY{fy % 100:02d} operating income ${oi[0]:,.1f}M / operating revenues ${rv[0]:,.1f}M (the income statement)",
         "check_pretax_margin": mg(pt[0], rv[0]),
         "check_pretax_note": (f"FY{fy % 100:02d} income from continuing operations before income taxes ${pt[0]:,.1f}M / operating revenues "
                               f"${rv[0]:,.1f}M"),
         "tax_rate": round(tax[0] / pt[0], 4),
         "tax_note": f"FY{fy % 100:02d} income taxes ${tax[0]:,.1f}M / pre-tax income ${pt[0]:,.1f}M",
         "prev_fy_sales_growth": round((rev[0] / rev[1] - 1) * 100, 1),
         "fcf_label": f"FY{fy % 100:02d}", "fcf_b": round((st["ocf"][0] + st["capex"][0]) / 1000, 2),
         "fcf_note": (f"cash provided by operating activities ${st['ocf'][0]:,.1f}M less capital expenditures ${-st['capex'][0]:,.1f}M"),
         "cash_return_text": (f"dividends paid on common stock ${-st['divp'][0]:,.1f}M in {fy} (${dps[0]:.4g} a share), purchase of "
                              f"common stock ${-st['buy'][0]:,.1f}M"),
         "dividend_annual": dps[0],
         "dividend_note": f"${dps[0]:.4g} a share in {fy} (the FY{fy % 100:02d} 10-K's selected data)",
         "groups": [["Utility energy", round(ut[0] / 1000, 4), round((ut[0] / ut[1] - 1) * 100, 1)],
                    ["Non-utility energy and other, with eliminations", round(other / 1000, 4),
                     round((other / other_prev - 1) * 100, 1) if other_prev > 0 else None]],
         "groups_basis": f"FY{fy % 100:02d} operating revenues by segment (the selected data)",
         "margin_signal_name": "EPS growth (continuing)",
         "kind": "DURABLE",
         "kind_text": "An electric and gas utility holding company (rate-regulated utilities in Wisconsin and Michigan)",
         "why": (f"'{WHY_HOLD}' '{WHY_SEASON}' '{WHY_GAS[fy]}' (the FY{fy} 10-K's own words; its one use of the word cyclical is a risk to "
                 f"real estate investments, '{WHY_CYC}', not the utility business, so DURABLE)"),
         "cloud_words": 0,
         "rows": [rrev, rut, reps, rdps] + st["rows"]}
    return v


V = []
prev = old["history_vintages"][-1]
for fy in (2009, 2010, 2011, 2012):
    v = vintage(fy, prev)
    V.append(v)
    prev = v
assert [v["eps_normalized"][str(2000 + int(v["fy_label"][2:]))] for v in V] == [3.20, 3.84, 2.18, 2.35]
f["history_vintages"] += V

# ── the earnings releases (the prints) and the 10-Qs' electric MWh tables ─────────────────────────────────────────────────────
REL = [("WE37", "0000107815-10-000040", "Q4 2009", 2009, 4, "Feb 2", "Q1 print (early May)"),
       ("WE38", "0000107815-10-000056", "Q1 2010", 2010, 1, "May 4", "Q2 print (late July)"),
       ("WE39", "0000107815-10-000074", "Q2 2010", 2010, 2, "Jul 29", "Q3 print (late October)"),
       ("WE40", "0000107815-10-000095", "Q3 2010", 2010, 3, "Oct 26", "Q4 print (early February)"),
       ("WE41", "0000107815-11-000020", "Q4 2010", 2010, 4, "Feb 1 (after the close)", "Q1 print (early May)"),
       ("WE42", "0000107815-11-000045", "Q1 2011", 2011, 1, "May 3", "Q2 print (late July)"),
       ("WE43", "0000107815-11-000076", "Q2 2011", 2011, 2, "Jul 28", "Q3 print (late October)"),
       ("WE44", "0000107815-11-000104", "Q3 2011", 2011, 3, "Oct 27", "Q4 print (early February)"),
       ("WE45", "0000107815-12-000026", "Q4 2011", 2011, 4, "Feb 2", "Q1 print (early May)"),
       ("WE46", "0000107815-12-000064", "Q1 2012", 2012, 1, "May 1", "Q2 print (late July)"),
       ("WE47", "0000107815-12-000105", "Q2 2012", 2012, 2, "Aug 1", "Q3 print (late October)"),
       ("WE48", "0000107815-12-000129", "Q3 2012", 2012, 3, "Oct 31", "Q4 print (late January)"),
       ("WE49", "0000107815-13-000039", "Q4 2012", 2012, 4, "Jan 30", "Q1 print (late April)"),
       ("WE50", "0000107815-13-000077", "Q1 2013", 2013, 1, "Apr 30", "Q2 print (late July)"),
       ("WE51", "0000107815-13-000108", "Q2 2013", 2013, 2, "Jul 31", "Q3 print (late October)"),
       ("WE52", "0000107815-13-000127", "Q3 2013", 2013, 3, "Oct 30", "Q4 print (early February)")]
TENQ = {("Q1", 2010): ("WE53", "0000107815-10-000062"), ("Q2", 2010): ("WE54", "0000107815-10-000077"),
        ("Q3", 2010): ("WE55", "0000107815-10-000098"), ("Q1", 2011): ("WE56", "0000107815-11-000052"),
        ("Q2", 2011): ("WE57", "0000107815-11-000081"), ("Q3", 2011): ("WE58", "0000107815-11-000107"),
        ("Q1", 2012): ("WE59", "0000107815-12-000071"), ("Q2", 2012): ("WE60", "0000107815-12-000108"),
        ("Q3", 2012): ("WE61", "0000107815-12-000132"), ("Q1", 2013): ("WE62", "0000107815-13-000080"),
        ("Q2", 2013): ("WE63", "0000107815-13-000112"), ("Q3", 2013): ("WE64", "0000107815-13-000133")}
Q3_2009 = ("WE30", "0000107815-09-000062")          # the 2008-2009 sheet's Q3 2009 10-Q (Q4 2009's nine months)
for sid, acc, qtr, fy, qn, rel, nxt in REL:
    src(sid, acc, f"Wisconsin Energy {qtr} earnings (8-K exhibit 99)", f"the {qtr} print")
for (q, y), (sid, acc) in TENQ.items():
    src(sid, acc, f"Wisconsin Energy Corporation {q} {y} 10-Q (electric utility operations: MWh sales)",
        f"the {q} {y} quarter's electric MWh sales" + (f"; the first nine months of {y} (the Q4 {y} quarter's MWh)" if q == "Q3" else ""))


def mwh_table(p, period):
    """The electric utility operations table's 'Total' row for the period (current, year-ago MWh in thousands)."""
    lines = text(p)[1]
    k = next(i for i, l in enumerate(lines) if l.startswith("Electric Revenues | MWh Sales") and
             any(re.search(period, x) for x in lines[max(0, i - 4):i]))
    v, r, _ = row(p, "Total", start=k)
    assert len(v) == 6, (p, v)
    return v[3], v[5], r


def mwh_year(p):
    lines = text(p)[1]
    k = next(i for i, l in enumerate(lines) if l.startswith("Electric Revenues and Gross Margin | MWh Sales"))
    v, r, _ = row(p, "Total", start=k)
    assert len(v) == 6
    return v[3], v[4], r


dm = lambda x: "$" + (f"{x:.4f}".rstrip("0") if len(f"{x:.4f}".rstrip("0").split(".")[1]) > 2 else f"{x:.2f}")
usd = lambda x: f"${x:.2f}" if x >= 0 else f"$({-x:.2f})"
PRINTS = []
for sid, acc, qtr, fy, qn, rel, nxt in REL:
    p = path(acc, "EX-99__*.rows.txt")
    lines = text(p)[1]
    ks = next(k for k, l in enumerate(lines) if l.startswith("CONSOLIDATED CONDENSED INCOME STATEMENTS"))
    ke = next(k for k in range(ks + 1, len(lines)) if lines[k].startswith("WISCONSIN ENERGY CORPORATION"))   # the balance sheet's heading
    rv, rrv, _ = row(p, "Operating Revenues", start=ks)
    oi, roi, _ = row(p, "Operating Income", start=ks)
    pt, rpt, kpt = row(p, r"(Operations Before Income Taxes|Income from Continuing Operations Before Income Taxes|Income Before Income "
                          r"Taxes)", start=ks)
    eg, reg, keg = row(p, r"(Continuing operations|Diluted)", start=ks, after=r"^Earnings Per Share( \(Diluted\))?$")
    sh, rsh, ksh = row(p, "Diluted", start=ks, after=r"^Weighted Average Common")
    dv, rdv, kdv = row(p, "Dividends Per Share of Common Stock", start=ks)
    assert max(kpt, keg, ksh, kdv) < ke and keg < ksh, (qtr, "the parent's own income statement")
    cont = "Continuing operations" in reg or any("Continuing Operations" in l for l in lines[ks:ke])
    if not cont:          # a statement without discontinued operations: net income is income from continuing operations
        assert not any("Discontinued" in l for l in lines[ks:ke]), qtr
    nc = 2 if qn == 1 else 4
    assert len(rv) == len(oi) == len(pt) == len(eg) == len(sh) == len(dv) == nc, (qtr, rv, eg)
    if qn != 4:
        qsid, qacc = TENQ[(f"Q{qn}", fy)]
        m1, m0, rm = mwh_table(path(qacc, "10-Q__*.rows.txt"),
                               r"during the (first|second|third) quarter|during the three months ended")
        mnote = f"electric MWh sales {m1:,.1f} vs {m0:,.1f} thousand (the Q{qn} {fy} 10-Q)"
        mrows, msrc = [rm], qsid
    else:
        y1, y0, ry = mwh_year(D[fy])
        qsid3, qacc3 = TENQ[("Q3", fy)] if fy >= 2010 else Q3_2009
        n1, n0, rn = mwh_table(path(qacc3, "10-Q__*.rows.txt"), r"during the first nine months")
        m1, m0 = round(y1 - n1, 1), round(y0 - n0, 1)
        mnote = (f"electric MWh sales {m1:,.1f} vs {m0:,.1f} thousand (the FY{fy} 10-K's year, {y1:,.1f} vs {y0:,.1f}, less the Q3 "
                 f"{fy} 10-Q's nine months, {n1:,.1f} vs {n0:,.1f})")
        mrows, msrc = [ry, rn], TENK[fy][0]
    raw = {"rev_m": rv[0], "rev_prior_m": rv[1], "oi_m": oi[0], "oi_prior_m": oi[1], "pti_m": pt[0], "pti_prior_m": pt[1],
           "eps_q": eg[0], "eps_q_prior": eg[1], "eps_gaap_q": eg[0], "eps_gaap_q_prior": eg[1], "dil_sh_m": sh[0], "dps_q": dv[0]}
    pr = {
        "quarter": qtr, "fy": fy, "q": qn, "published": S[sid]["published"], "source": sid, "release": rel,
        "release_time": S[sid]["filed"], "raw": raw,
        "rows": {"revenue": rrv, "op_income": roi, "pretax": rpt, "eps": reg, "shares": rsh, "dividend": rdv},
        "sales_b": round(rv[0] / 1000, 4), "sales_pct": g1(rv[1], rv[0]),
        "opm": mg(oi[0], rv[0]), "opm_bp": round((mg(oi[0], rv[0]) - mg(oi[1], rv[1])) * 100, 1),
        "ptm": mg(pt[0], rv[0]), "ptm_bp": round((mg(pt[0], rv[0]) - mg(pt[1], rv[1])) * 100, 1),
        "eps_q": eg[0], "eps_q_prior": eg[1], "eps_pct": g1(eg[1], eg[0]), "diluted_shares_m": sh[0],
        "sales_note": (f"operating revenues ${rv[0]:,.1f}M vs ${rv[1]:,.1f}M, operating income ${oi[0]:,.1f}M vs ${oi[1]:,.1f}M, pre-tax "
                       f"income{' from continuing operations' if cont else ''} ${pt[0]:,.1f}M vs ${pt[1]:,.1f}M (the release's income "
                       "statement, each quarter as the release shows it)"),
        "eps_note": (f"{usd(eg[0])} vs {usd(eg[1])} " + ("from continuing operations" if cont else "(no discontinued operations in "
                                                           "either quarter: net income)") + ", diluted"),
        "next_print": nxt, "source_title": S[sid]["title"],
        "mwh": {"published": S[msrc]["published"], "source": msrc, "mwh_k": m1, "mwh_prior_k": m0, "mwh_pct": g1(m0, m1),
                "note": mnote, "rows": mrows}}
    assert pr["mwh"]["published"] >= pr["published"], (qtr, "the MWh table follows the release")
    if qn == 4:          # the release's full year, until the 10-K (accepted weeks later)
        assert S[TENK[fy][0]]["published"] > pr["published"], (qtr, "the 10-K follows the release")
        pr["fy_actual"] = {"fy": fy, "fy_label": f"FY{fy % 100:02d}", "eps_normalized": eg[2], "eps_gaap": eg[2],
                           "revenue_usd_b": round(rv[2] / 1000, 6), "diluted_shares_m": sh[2],
                           "sales_growth": round((rv[2] / rv[3] - 1) * 100, 1),
                           "normalization_note": (f"FY{fy % 100:02d} {usd(eg[2])} from continuing operations, diluted, operating "
                                                  f"revenues ${rv[2]:,.1f}M and {sh[2]} million diluted shares from the {qtr} release "
                                                  "until the 10-K (the release lists no one-off)")}
    PRINTS.append(pr)
assert [p_["fy_actual"]["eps_normalized"] for p_ in PRINTS if p_["q"] == 4] == [3.20, 3.84, 2.18, 2.35]
q10 = quote(path("0000107815-10-000074", "EX-99__*.rows.txt"), "Continuing results exclude the operations of Edison Sault Electric "
            "Company, which was sold in May 2010 and is reported in discontinued operations.")
q11 = quote(path("0000107815-11-000020", "EX-99__*.rows.txt"), "Earnings per share listed in this news release are on a fully diluted "
            "basis and do not reflect the impact of the previously announced two-for-one stock split which will be effective March 1, "
            "2011.")
q12 = quote(path("0000107815-11-000045", "EX-99__*.rows.txt"), "Prior year earnings per share were restated to reflect the two-for-one "
            "stock split that occurred on March 1, 2011.")
for pr in PRINTS:
    if pr["quarter"] == "Q2 2010":
        pr["sales_note"] += f" ('{q10}')"
    if pr["quarter"] == "Q4 2010":
        pr["eps_note"] += f" ('{q11}')"
    if pr["quarter"] == "Q1 2011":
        pr["eps_note"] += f" ('{q12}')"
f["prints"] += PRINTS

# ── the 2-for-1 split (Yahoo's factor of 2011-03-02) ────────────────────────────────────────────────────────────────────────
SPL = src("WE65", "0000107815-11-000018", "Wisconsin Energy Corporation 8-K of 2011-01-21 (Item 8.01: stock split and dividend)",
          "the 2-for-1 stock split (record 2011-02-14, distributed 2011-03-01) and the quarterly dividend of $0.52 a share pre-split")
p65 = path("0000107815-11-000018", "8-K__*.rows.txt")
qs = quote(p65, "On January 20, 2011, Wisconsin Energy Corporation's Board of Directors approved a two-for-one stock split of its common "
           "stock, which will be effected through a stock dividend. Stockholders of record at the close of business on February 14, "
           "2011, will be entitled to one additional share of Wisconsin Energy common stock for each share then owned. The additional "
           "shares will be distributed beginning on March 1, 2011.")
f["splits"] = [{"effective": SPLIT_EFF, "ratio": 2, "published": S[SPL]["published"], "source": SPL,
                "note": f"'{qs}' (the 8-K of 2011-01-21); effective on Yahoo's split date, 2011-03-02, the first day the shares traded "
                        "split"}]

# ── dividends: each new quarterly rate from the filing that first states it (a release's 'Dividends Per Share of Common Stock' for
# the quarter, or an 8-K's declaration) ──
qd1 = quote(p65, "The Board also declared a quarterly cash dividend of $0.52 a share on a pre-split basis, payable on March 1, 2011, to "
            "stockholders of record on February 14, 2011.")
DV13 = src("WE66", "0000107815-13-000102", "Wisconsin Energy Corporation 8-K of 2013-07-19 (Item 8.01: dividend)",
           "the quarterly dividend of $0.3825 a share")
qd2 = quote(path("0000107815-13-000102", "8-K__*.rows.txt"), "As a result, the board declared a quarterly cash dividend of $0.3825 per "
            "share on Wisconsin Energy's common stock.")
cand = [(pr["published"], pr["raw"]["dps_q"], pr["source"], f"the {pr['quarter']} release's dividends per share for the quarter")
        for pr in PRINTS]
cand += [(S[SPL]["published"], 0.52, SPL, f"the 8-K of 2011-01-21: '{qd1}'"),
         (S[DV13]["published"], 0.3825, DV13, f"the 8-K of 2013-07-19: '{qd2}'")]
DECLARED = {SPL, DV13}
OUT_DIV = []
basis_rate = lambda d_, q_: q_ * 2 if d_ >= SPLIT_EFF else q_      # pre-split basis
prev_rate = basis_rate(old["dividends"][-1]["published"], old["dividends"][-1]["quarterly"])
prev_src = old["dividends"][-1]["source"]
for d_, q_, s_, why in sorted(cand):
    r_ = basis_rate(d_, q_)
    if abs(r_ - prev_rate) < 1e-9:
        continue                  # the same rate restated (or reported for a later quarter): the filing that first stated it stands
    if r_ < prev_rate and prev_src in DECLARED:
        continue                  # a release reporting the quarter's old rate after an 8-K declared the next one (Q4 2010's $0.40)
    OUT_DIV.append({"published": d_, "quarterly": q_, "source": s_,
                    "note": f"{dm(q_)} a quarter, {dm(q_ * 4)} a year: {why}", **({"declared": True} if s_ in DECLARED else {})})
    prev_rate, prev_src = r_, s_
assert [(d["published"], d["quarterly"]) for d in OUT_DIV] == [("2010-05-04", 0.40), ("2011-01-21", 0.52), ("2012-05-01", 0.30),
                                                                ("2013-04-30", 0.34), ("2013-07-19", 0.3825)], OUT_DIV
f["dividends"] += OUT_DIV

# ── EPS guides: each range for the year from the release or 8-K that states it in words, and from the Item 7.01 investor presentations
# (exhibit 99.1, filed) where one first states a new consolidated range ('Projected Earnings Base' / 'Major Segment' tables) ──
GUIDE = []


def g_text(gsid, acc, pat, doc, fy, rng, q_):
    GUIDE.append({"fy": fy, "published": S[gsid]["published"], "source": gsid, "doc": doc, "eps_guide": rng,
                  "quote": quote(path(acc, pat), q_)})


def g_deck(gsid, acc, doc, fy, rng, head, total):
    p = path(acc, "EX-99*.rows.txt")
    t = text(p)[0]
    i = t.find(head)
    j = t.find(total, i)
    assert 0 <= i < j < i + 700, (acc, head, total)
    GUIDE.append({"fy": fy, "published": S[gsid]["published"], "source": gsid, "doc": doc, "eps_guide": rng,
                  "quote": quote(p, t[i:j + len(total)])})


R = {x[2]: (x[0], x[1]) for x in REL}
g_text(*R["Q1 2010"], "EX-99__*.rows.txt", "Q1 2010 release", 2010, [3.65, 3.75],
       "\"Our earnings guidance for 2010 remains in the range of $3.65 to $3.75 per share.")
g_text(*R["Q2 2010"], "EX-99__*.rows.txt", "Q2 2010 release", 2010, [3.70, 3.75],
       "\"Our revised earnings guidance for 2010 is in the range of $3.70 to $3.75 a share from continuing operations,\" Klappa said.")
DK = {}
for sid_, acc_, day_ in (("WE67", "0000950123-10-074703", "2010-08-09"), ("WE68", "0000107815-10-000111", "2010-12-28"),
                         ("WE69", "0000950123-11-082261", "2011-09-02"), ("WE70", "0001193125-11-294622", "2011-11-03"),
                         ("WE71", "0001193125-12-047710", "2012-02-09"), ("WE72", "0000107815-12-000050", "2012-03-29"),
                         ("WE73", "0000107815-12-000114", "2012-08-13"), ("WE74", "0000107815-12-000137", "2012-11-07"),
                         ("WE75", "0000107815-13-000041", "2013-02-01"), ("WE76", "0000107815-13-000119", "2013-08-06"),
                         ("WE77", "0000107815-13-000137", "2013-11-06")):
    deck = sid_ not in ("WE68", "WE72")
    doc = (f"investor presentation 8-K of {day_} (Item 7.01, exhibit 99.1)" if deck else f"8-K of {day_} (Item 7.01)")
    src(sid_, acc_, f"Wisconsin Energy Corporation {doc}", "EPS guidance")
    DK[sid_] = (acc_, doc)
g_deck("WE67", DK["WE67"][0], DK["WE67"][1], 2011, [4.10, 4.20], "Projected Earnings Base for 2011 - 2012 2011 2012",
       "($0.27) ($0.17) $4.10 to $4.20")
g_text(*R["Q3 2010"], "EX-99__*.rows.txt", "Q3 2010 release", 2010, [3.75, 3.80],
       "\"Our revised earnings guidance for 2010 is in the range of $3.75 to $3.80 a share from continuing operations,\" Klappa added.")
g_text("WE68", DK["WE68"][0], "8-K__*.rows.txt", DK["WE68"][1], 2011, [4.10, 4.20],
       "Taking into account the events described in Item 8.01 below, our earnings guidance for 2011 remains at $4.10 to $4.20 per share.")
g_text(*R["Q1 2011"], "EX-99__*.rows.txt", "Q1 2011 release", 2011, [2.05, 2.10],
       "\"Our earnings guidance for 2011 remains in the range of $2.05 to $2.10 per share.")
g_deck("WE69", DK["WE69"][0], DK["WE69"][1], 2011, [2.10, 2.14], "Projected Earnings Base for 2010 - 2012 2010A 2011E 2012E",
       "($0.05) ($0.13) ($0.09) $1.92 $2.10 to $2.14")
g_deck("WE70", DK["WE70"][0], DK["WE70"][1], 2011, [2.13, 2.16], "Projected Earnings Base for 2010 - 2012 2010A 2011E 2012E",
       "($0.05) ($0.13) ($0.09) $1.92 $2.13 to $2.16")
g_deck("WE71", DK["WE71"][0], DK["WE71"][1], 2012, [2.24, 2.29],
       "Projected Earnings Base for 2011 – 2013 Major Segment Contributions 2011A 2012E 2013E", "($0.08) ($0.06) ($0.05) $2.18 $2.24 to $2.29")
g_text("WE72", DK["WE72"][0], "8-K__*.rows.txt", DK["WE72"][1], 2012, [2.24, 2.29],
       "Effective March 29, 2012, Wisconsin Energy Corporation is reaffirming its 2012 annual earnings guidance of $2.24 to $2.29 per "
       "share from continuing operations.")
g_text(*R["Q1 2012"], "EX-99__*.rows.txt", "Q1 2012 release", 2012, [2.24, 2.29],
       "“We're reaffirming our earnings guidance for calendar year 2012 in the range of $2.24 to $2.29 a share.”")
g_deck("WE73", DK["WE73"][0], DK["WE73"][1], 2012, [2.28, 2.32],
       "Earnings Base for 2011 – 2013 Major Segment Contributions 2011A 2012E 2013E", "($0.08) ($0.06) ($0.05) $2.18 $2.28 to $2.32")
g_deck("WE74", DK["WE74"][0], DK["WE74"][1], 2012, [2.31, 2.33],
       "Earnings Base for 2011 – 2013 Major Segment Contributions 2011A 2012E 2013E", "($0.08) ($0.06) ($0.05) $2.18 $2.31 to $2.33")
g_deck("WE75", DK["WE75"][0], DK["WE75"][1], 2013, [2.38, 2.48], "Major Segment Earnings for 2011 – 2013 2011A 2012A 2013E",
       "($0.08) ($0.06) ($0.06) $2.18 $2.35 $2.38 to $2.48")
g_text(*R["Q1 2013"], "EX-99__*.rows.txt", "Q1 2013 release", 2013, [2.38, 2.48],
       "“We're reaffirming our earnings guidance for calendar year 2013 in the range of $2.38 to $2.48 a share,” he said.")
g_deck("WE76", DK["WE76"][0], DK["WE76"][1], 2013, [2.41, 2.48], "Major Segment Earnings for 2011 – 2013 2011A 2012A 2013E",
       "($0.08) ($0.06) ($0.06) $2.18 $2.35 $2.41 to $2.48")
g_deck("WE77", DK["WE77"][0], DK["WE77"][1], 2013, [2.43, 2.48], "Major Segment Earnings for 2011 – 2013 2011A 2012A 2013E",
       "($0.08) ($0.06) ($0.06) $2.18 $2.35 $2.43 to $2.48")
GUIDE.sort(key=lambda g: (g["published"], g["fy"]))
assert all(g["published"] > "2009-12-31" for g in GUIDE)
f["eps_guides"] += GUIDE
S["WE32"] = old["sources"]["WE32"]           # unchanged (asserted below)

# ── the rest of the sheet ────────────────────────────────────────────────────────────────────────────────────────────────────
f["_doc"] = old["_doc"].replace("(2008-2009)", "(2008-2009) and gen_wec_1013.py (2010-2013)")
f["price_basis"] = ("Yahoo WEC, adjusted for the 2-for-1 split of 2011-03-02: the builder multiplies each close by the splits after AS_OF, "
                    "so the close is the price as traded and the window's prices share the AS_OF share basis ('splits'); the 1992 "
                    "3-for-2 split precedes every window")

# every earlier fact unchanged
for k in ("history_vintages", "prints", "eps_guides", "dividends"):
    assert f[k][:len(old[k])] == old[k], k
for k, v in old["sources"].items():
    assert f["sources"][k] == v, k
for k in ("guides", "events", "company_names", "listings", "rule_t"):
    assert f[k] == old[k], k
out = A.out or os.path.join(REPO, "retro", "facts", "WEC.json")
with open(out, "w", encoding="utf-8") as fh:
    json.dump(f, fh, ensure_ascii=False, indent=1)
    fh.write("\n")
ck = A.checklist or os.path.join(SP, "checklist_wec_1013.json")
with open(ck, "w", encoding="utf-8") as fh:
    json.dump(CHECK, fh, ensure_ascii=False, indent=1)
print(f"wrote {out}: {len(f['sources'])} sources ({len(f['sources']) - len(old['sources'])} new), {len(V)} vintages, {len(PRINTS)} "
      f"prints, {len(GUIDE)} guides, {len(OUT_DIV)} dividends, 1 split; checklist {ck} ({sum(len(s) for s in CHECK.values())} strings)")
