#!/usr/bin/env python3
"""Extend retro/facts/WM.json with 2010-2013 (filings accepted 2009-12-01 to 2013-12-31), asserting that every earlier fact is unchanged.

Same discipline as gen_wm.py: each raw figure is read from its own labelled row of a named table (the row text is kept in the fact and
written to the verbatim checklist), every rate, margin and change is computed, and every quote is asserted present in its own filing
word for word. Only filings accepted on or before 2013-12-31 are read. The downloads (keep them outside the repo, e.g. the session
scratchpad):

    python3 retro/tools/edgar.py index 823768 <dir>
    python3 retro/tools/edgar.py fetch 823768 <dir> --from 2009-12-01 --to 2013-12-31 --forms 8-K 8-K/A 10-K 10-K/A 10-Q

    python3 -I retro/generators/wm/gen_wm_1013.py --filings <dir> [--facts-in <2008-2009 sheet>] [--out retro/facts/WM.json]
    python3 -I retro/tools/verbatim.py <dir>/checklist_wm_1013.json

--facts-in is the 2008-2009 sheet gen_wm.py writes (default: retro/facts/WM.json, which must then hold 2008-2009 only).
What the batch reads and decides is in retro/README.md, "WM 2010-2013".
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
START, CUT = "2010-01-01", "2013-12-31"
CIK = 823768
ROWS = {r[3]: r for r in json.load(open(os.path.join(SP, "allrows.json")))}
chart = retro_tool.chart("WM")
off = chart["meta"]["gmtoffset"]
TDAYS = sorted({dt.datetime.fromtimestamp(t + off, dt.timezone.utc).date().isoformat()
                for t, c in zip(chart["timestamp"], chart["indicators"]["quote"][0]["close"]) if c is not None})
old = json.load(open(A.facts_in or os.path.join(REPO, "retro", "facts", "WM.json"), encoding="utf-8"))
assert all(s["published"] <= "2009-12-31" for s in old["sources"].values()), "--facts-in must be the 2008-2009 sheet"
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
    t = t.replace(",", "").replace("$", "").replace("%", "").strip()
    if t in ("—", "--", "–", "-", ""):
        return 0.0
    neg = t.startswith("(") and t.endswith(")")
    return -float(t.strip("()")) if neg else float(t)


NUMCELL = re.compile(r"^\(?-?\$?[\d,]+(\.\d+)?%?\)?%?$|^[—–-]$")


def row(p, label, anchor=None, after=None, n=None, nth=0):
    """The nth row (from 0) of a converted HTML filing whose first cell matches `label`, at or after the first line matching `anchor`
    (and then `after`), whose other cells are numbers; returns (numbers, the row's text). The row goes to the checklist."""
    ls = lines(p)
    i = 0
    for a in [x for x in (anchor, after) if x]:
        i = next(k for k in range(i, len(ls)) if re.search(a, ls[k]))
    seen = 0
    for k in range(i, len(ls)):
        cells = [c.strip() for c in ls[k].split("|")]
        if re.fullmatch(label, cells[0]) and len(cells) > 1 and all(NUMCELL.match(c) for c in cells[1:] if c):
            vals = [num(c) for c in cells[1:] if c]
            if n is None or len(vals) == n:
                if seen == nth:
                    CHECK.setdefault(p, []).append(ls[k])
                    return vals, ls[k]
                seen += 1
    raise AssertionError((os.path.basename(p), label, anchor, after))


def lead(p, label, anchor):
    """The first row whose first cell matches `label` after `anchor`; returns its first two cells after the label (the current
    period's amount and percentage, as printed) and the row's text. Later cells may carry footnote marks ('%(b)')."""
    ls = lines(p)
    i = next(k for k in range(len(ls)) if re.search(anchor, ls[k]))
    for k in range(i, len(ls)):
        cells = [c.strip() for c in ls[k].split("|")]
        if re.fullmatch(label, cells[0]) and len(cells) >= 3 and NUMCELL.match(cells[1]) and re.fullmatch(r"-?[\d.]+%", cells[2]):
            CHECK.setdefault(p, []).append(ls[k])
            return num(cells[1]), float(cells[2].rstrip("%")), ls[k]
    raise AssertionError((os.path.basename(p), label, anchor))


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
    assert START <= day <= CUT or acc in ("0000950123-10-012809", "0000950123-10-013022"), (acc, day)
    return day, when


SOURCES = {}


def src(sid, acc, title, supports):
    day, when = pub(acc)
    assert sid not in old["sources"]
    SOURCES[sid] = {"published": day, "filed": when, "title": title,
                    "url": f"https://www.sec.gov/Archives/edgar/data/{CIK}/{acc.replace('-', '')}/{acc}.txt", "supports": supports}
    return sid


pct1 = lambda a, b: round((b / a - 1) * 100, 1) + 0.0
g1 = lambda a, b: round((b / a - 1) * 100 + 0.0, 1)
half_up1 = lambda x: math.floor(round(x * 10, 9) + 0.5) / 10

# ── the filings ──────────────────────────────────────────────────────────────────────────────────────────────────────────────────
REL = {"Q4 2009": "0000950123-10-012809", "Q1 2010": "0000950123-10-040082", "Q2 2010": "0000950123-10-069426",
       "Q3 2010": "0000950123-10-097086", "Q4 2010": "0000950123-11-014952", "Q1 2011": "0000950123-11-040543",
       "Q2 2011": "0000950123-11-069229", "Q3 2011": "0000950123-11-092251", "Q4 2011": "0001193125-12-064353",
       "Q1 2012": "0001193125-12-183934", "Q2 2012": "0001193125-12-315649", "Q3 2012": "0001193125-12-442523",
       "Q4 2012": "0001193125-13-057554", "Q1 2013": "0001193125-13-168834", "Q2 2013": "0001193125-13-308677",
       "Q3 2013": "0001193125-13-414507"}
TENK = {"F2009": "0000950123-10-013022", "F2010": "0000950123-11-015242", "F2011": "0001193125-12-065370",
        "F2012": "0001193125-13-058892"}
R = {q: path(a, "EX-99.1__*.rows.txt") for q, a in REL.items()}
D = {k: path(a, "10-K__*.rows.txt") for k, a in TENK.items()}
# the source ids, in order of publication (WM21 on; WM1-WM20 are the 2008-2009 sheet's)
SID = {}
n = 21
for key, acc in sorted(list(REL.items()) + list(TENK.items()), key=lambda kv: ROWS[kv[1]][1]):
    SID[key] = f"WM{n}"
    n += 1
for k in TENK:
    fy = int(k[1:])
    src(SID[k], TENK[k], f"Waste Management FY{fy} 10-K", f"history vintage FY{fy} (Item 6: operating revenues and diluted EPS; the "
        "earnings per share note: diluted shares; the statements: margins, tax rate, cash flows; Item 1: revenues by line of "
        "business); the 'why'; the dividend the Board expects")
# the FY2010 10-K/A of 2011-02-22 restates only Item 15's exhibit index (no figure): not a vintage
_ka = path("0000950123-11-016267", "10-K_A__*.rows.txt")
quote(_ka, "The error in the Original Filing resulted in the omission of the last page of the exhibit index included as part of Item 15 "
      "of the Original Filing.")
I6 = r"^Statement of Operations Data:$"

# ── the 10-K vintages: Item 6 (five years of operating revenues and GAAP diluted EPS), the EPS note (three years of diluted shares) ──
ITEM6 = {}
for k in TENK:
    fy = int(k[1:])
    rv, _ = row(D[k], r"Operating revenues", I6, n=5)
    ep, _ = row(D[k], r"Diluted earnings per common share", I6, n=5)
    sh, _ = row(D[k], r"(Weighted average )?[Dd]iluted common shares outstanding", r"^Weighted average basic common shares outstanding \|",
                n=3)
    ITEM6[fy] = {"rev": dict(zip(range(fy, fy - 5, -1), rv)), "eps": dict(zip(range(fy, fy - 5, -1), ep)),
                 "sh": dict(zip(range(fy, fy - 3, -1), sh))}
assert ITEM6[2009]["eps"] == {2009: 2.01, 2008: 2.19, 2007: 2.23, 2006: 2.10, 2005: 2.09}, ITEM6[2009]["eps"]
assert ITEM6[2012]["eps"] == {2012: 1.76, 2011: 2.04, 2010: 1.98, 2009: 2.01, 2008: 2.19}, ITEM6[2012]["eps"]
# every year the 2008-2009 vintages hold agrees with the later 10-Ks (no restatement of EPS or revenues in 2010-2013)
v08 = old["history_vintages"][-1]
for fy in ITEM6:
    for y, e in ITEM6[fy]["eps"].items():
        if str(y) in v08["eps_normalized"] and y <= 2005:
            assert v08["eps_normalized"][str(y)] == e, (fy, y)
    for y, r in ITEM6[fy]["rev"].items():
        if str(y) in v08["revenue_usd_b"]:
            assert round(r / 1000, 6) == v08["revenue_usd_b"][str(y)], (fy, y, r)
    for y, s in ITEM6[fy]["sh"].items():
        if str(y) in v08["diluted_shares_m"]:
            assert s == v08["diluted_shares_m"][str(y)], (fy, y, s)

# ── the company's full-year EPS excluding only one-offs ('Net income and Diluted EPS, as adjusted'; the ACN rule): FY2009-FY2012 from
# each Q4 release; each adjustment a listed item (the PEP 2008 core rule: no standing line removing a recurring cost) ──
ADJ = {}
ADJ_ROWS = {}
for q, fy, want, gaap in (("Q4 2009", 2009, 2.00, 2.01), ("Q4 2010", 2010, 2.09, 1.98), ("Q4 2011", 2011, 2.14, 2.04),
                          ("Q4 2012", 2012, 2.08, 1.76)):
    a, ta = row(R[q], r"Net income and Diluted EPS, as adjusted( \(\w\))?", r"^Year Ended")
    g, tg = row(R[q], r"Net income and Diluted EPS, as reported", r"^Year Ended")
    assert (a[1], g[1]) == (want, gaap) and g[1] == ITEM6[fy]["eps"][fy], (q, a, g)
    ADJ[fy] = a[1]
    ADJ_ROWS[fy] = [ta, tg]
# the listed items, each row read (FY2011's Oakleaf line: the acquisition year's results and integration costs, which the year's guide
# excluded from its first announcement; FY2012 lists integration activities only)
ADJ_ITEMS = {2009: [r"Tax items", r"Restructuring", r"\(Income\) expense from divestitures, asset impairments and unusual items, net\(b\)",
                    r"Multi-employer pension withdrawal costs"],
             2010: [r"\(Income\) expense from divestitures, asset impairments and unusual items, net \(c\)", r"Tax items",
                    r"Landfill operating costs \(d\)", r"Litigation", r"Multiemployer pension withdrawal costs", r"Labor disruptions"],
             2011: [r"Litigation", r"Restructuring", r"\(Income\) expense from divestitures, asset impairments and unusual items, net \(c\)",
                    r"Results of the acquired Oakleaf operations and related integration costs", r"Landfill operating costs \(d\)"],
             2012: [r"Asset impairments \(c\)", r"Restructuring", r"Oakleaf related integration activities",
                    r"Legal reserve and landfill operating costs \(d\)", r"Partial withdrawal from multiemployer pension plan",
                    r"Labor dispute"]}
for fy, labs in ADJ_ITEMS.items():
    q = f"Q4 {fy}"
    for lab in labs:
        row(R[q], lab, r"^Year Ended")
OAK_Q = quote(R["Q2 2011"], "This guidance does not include any costs or benefits related to our acquisition of Oakleaf")
ADJ_TEXT = {2009: "FY2009 $2.00, GAAP $2.01, without tax items, restructuring, divestitures, asset impairments and unusual items (the "
                  "revenue management system's abandonment) and multi-employer pension withdrawal costs, the Q4 2009 release",
            2010: "FY2010 $2.09, GAAP $1.98, without a litigation settlement benefit, tax items, landfill operating costs (remediation "
                  "reserves and the ten-year Treasury rate), litigation, multiemployer pension withdrawal costs and labor disruptions, "
                  "the Q4 2010 release",
            2011: "FY2011 $2.14, GAAP $2.04, without litigation, restructuring, impairments, the results of the acquired Oakleaf "
                  "operations and related integration costs ($7 million after tax; the year's guide excluded the acquisition from its "
                  "announcement: '" + OAK_Q + "') and landfill operating costs, the Q4 2011 release",
            2012: "FY2012 $2.08, GAAP $1.76, without impairments of investments in unconsolidated entities, restructuring, Oakleaf "
                  "integration activities, legal reserve and landfill operating costs, a partial withdrawal from a multiemployer pension "
                  "plan and a labor dispute, the Q4 2012 release"}
OLD_ADJ = {2006: (1.81, "WM10"), 2007: (2.07, "WM13"), 2008: (2.22, "WM17")}
X05 = re.search(r"'(The settlement of tax audits during 2005[^']*)'", v08["normalization"]).group(1)
OLD_TEXT = re.search(r"\('Net income and Diluted EPS, as adjusted': (.*?); the ACN rule\)", v08["normalization"]).group(1)


def normalization(last, first):
    gaap_years = f"{first}-2005" if first < 2005 else "2005"
    tail = ("; FY2001's $0.80 keeps its $380M of asset impairments and unusual items, under the test" if first <= 2001 else "")
    return ("diluted EPS before accounting changes, each year from the latest filing that reports it, at the company's figure excluding "
            "only one-offs where a filing on the same basis prints the year ('Net income and Diluted EPS, as adjusted': " + OLD_TEXT + "; "
            + "; ".join(ADJ_TEXT[y] for y in sorted(ADJ_TEXT) if y <= last) + "; the ACN rule); " + gaap_years + " GAAP, as no filing "
            "prints a full year without its items (FY2005's $2.09 keeps its $398M of tax audit settlements, '" + X05 + "', under the "
            "mirror of the AAPL FY2002 test" + tail + "); the ten fiscal years to the latest one")


assert normalization(2008, 2001).startswith(v08["normalization"][:200])


def ann(k, label, anchor=r"(?i)^CONSOLIDATED STATEMENTS OF OPERATIONS$", n=3):
    return row(D[k], label, anchor, n=n)


def vintage_stats(k):
    rv, _ = ann(k, r"Operating revenues")
    oi, _ = ann(k, r"Income from operations")
    pti, _ = ann(k, r"Income before income taxes")
    tax, _ = ann(k, r"Provision for income taxes")
    cfa = r"(?i)^CONSOLIDATED STATEMENTS OF CASH FLOWS$"
    cfo, _ = row(D[k], r"Net cash provided by operating activities", cfa, n=3)
    cx, _ = row(D[k], r"Capital expenditures", cfa, n=3)
    rp, _ = row(D[k], r"Common stock repurchases", cfa, n=3)
    assert rv[0] == ITEM6[int(k[1:])]["rev"][int(k[1:])], k
    return {"rev": rv, "oi": oi, "pti": pti, "tax": tax, "cfo": cfo, "capex": [abs(x) for x in cx], "repurchase": [abs(x) for x in rp]}


def groups(k):
    """Gross revenues by line of business (Item 1's table; intercompany eliminations left out), the last year and the one before."""
    ls = lines(D[k])
    i = next(j for j, l in enumerate(ls) if l.startswith("The services we provide include collection"))
    out = []
    for l in ls[i + 3:]:
        cells = [c.strip() for c in l.split("|")]
        if cells[0] in ("Intercompany", "Total"):
            break
        v = [num(c) for c in cells[1:]]
        assert len(v) == 3, l
        CHECK.setdefault(D[k], []).append(l)
        out.append([cells[0], round(v[0] / 1000, 3), pct1(v[1], v[0])])
    assert [g[0] for g in out] == ["Collection", "Landfill", "Transfer", "Wheelabrator", "Recycling", "Other"], out
    return out


WHY = {"F2009": ("We are the leading provider of integrated waste services in North America.",
                 "our services are of an essential nature, a weak economy generally results in decreases in volumes of waste generated, "
                 "which decreases our revenues."),
       "F2010": ("We are the leading provider of comprehensive waste management services in North America.",
                 "A weak economy generally results in decreases in volumes of waste generated, which decreases our revenues."),
       "F2011": ("We are the leading provider of comprehensive waste management services in North America.",
                 "A weak economy generally results in decreased consumer spending and decreases in volumes of waste generated, which "
                 "decreases our revenues."),
       "F2012": ("We are the leading provider of comprehensive waste management services in North America",
                 "A weak economy generally results in decreased consumer spending and decreases in volumes of waste generated, which "
                 "decreases our revenues.")}


def why(k):
    lo = joined(D[k]).lower()
    assert "cyclical" not in lo, (k, "a 10-K that calls the business cyclical")   # DURABLE (the MU rule)
    assert "cloud" not in lo, (k, "a 10-K that names cloud: decide its reading first")
    q = [quote(D[k], s) for s in WHY[k]]
    return " ".join(f"'{x}'" for x in q) + (f" (the FY{k[1:]} 10-K's own words; no WM 10-K of FY2006-FY{k[1:]} calls the business "
                                            "cyclical, so DURABLE, the MU rule)")


DIV10K = {"F2009": ("In December 2009, the Board of Directors announced that it expects future quarterly dividend payments will be $0.315 "
                    "per share for dividends declared in 2010.", 0.315),
          "F2010": ("In December 2010, we announced that our Board of Directors expects that future quarterly dividend payments will be "
                    "increased to $0.34 per share in 2011, which is an 8% increase from the quarterly dividend we paid in 2010.", 0.34),
          "F2011": ("In December 2011, we announced that our Board of Directors expects that quarterly dividend payments will be "
                    "increased to $0.355 per share in 2012, which is a 4.4% increase from the quarterly dividend we paid in 2011.", 0.355),
          "F2012": ("In December 2012, we announced that our Board of Directors expects to increase the quarterly dividend from $0.355 "
                    "to $0.365 per share for dividends declared in 2013, which is a 2.8% increase from the quarterly dividends we "
                    "declared in 2012.", 0.365)}

V = []
eps, eps_src = dict((int(y), v) for y, v in v08["eps_normalized"].items()), dict((int(y), s) for y, s in v08["eps_sources"].items())
rev, rev_src = dict((int(y), v) for y, v in v08["revenue_usd_b"].items()), dict((int(y), s) for y, s in v08["revenue_sources"].items())
sh, sh_src = dict((int(y), v) for y, v in v08["diluted_shares_m"].items()), dict((int(y), s) for y, s in v08["shares_sources"].items())
for k in TENK:
    fy = int(k[1:])
    for y, e in ITEM6[fy]["eps"].items():
        eps[y], eps_src[y] = e, SID[k]
    for y, r in ITEM6[fy]["rev"].items():
        rev[y], rev_src[y] = round(r / 1000, 6), SID[k]
    for y, s in ITEM6[fy]["sh"].items():
        sh[y], sh_src[y] = s, SID[k]
    for y, (e, s) in OLD_ADJ.items():                     # the company's figures in every vintage that holds the year
        eps[y], eps_src[y] = e, s
    for y in ADJ:
        if y <= fy:
            eps[y], eps_src[y] = ADJ[y], SID[f"Q4 {y}"]
    keep = lambda d: {str(y): d[y] for y in sorted(d) if fy - 10 < y <= fy}        # the ten fiscal years to the latest one
    first = min(int(y) for y in keep(eps))
    st = vintage_stats(k)
    m = lambda a, b: round(a / b * 100 + 0.0, 2)
    dq, dqq = DIV10K[k]
    srcs = {SID[k]} | set(keep(eps_src).values()) | set(keep(rev_src).values()) | set(keep(sh_src).values())
    V.append({
        "published": SOURCES[SID[k]]["published"], "sources": sorted(srcs, key=lambda s: -int(s[2:])),
        "company": "Waste Management, Inc.", "exchange": "NYSE", "symbol": "WM",
        "business_line": v08["business_line"],
        "fy_label": f"FY{fy % 100:02d}", "fiscal_year_ends": {y: f"{y}-12-31" for y in keep(eps)},
        "eps_normalized": keep(eps), "eps_sources": keep(eps_src),
        "eps_excluded": {}, "eps_first_excluded": v08["eps_first_excluded"] if first <= 2001 else {},
        "revenue_usd_b": keep(rev), "revenue_sources": keep(rev_src),
        "diluted_shares_m": keep(sh), "shares_sources": keep(sh_src),
        "shares_note": v08["shares_note"],
        "normalization": normalization(fy, first), "pe_window_start": v08["pe_window_start"],
        "prev_fy_op_margin": m(st["oi"][0], st["rev"][0]),
        "prev_fy_op_margin_note": (f"FY{fy % 100:02d} income from operations ${st['oi'][0]:,.0f}M / operating revenues "
                                   f"${st['rev'][0]:,.0f}M (FY{fy} 10-K), the operating margin"),
        "check_pretax_margin": m(st["pti"][0], st["rev"][0]),
        "check_pretax_note": f"FY{fy % 100:02d} income before income taxes ${st['pti'][0]:,.0f}M / operating revenues ${st['rev'][0]:,.0f}M (FY{fy} 10-K)",
        "tax_rate": round(st["tax"][0] / st["pti"][0], 4),
        "tax_note": f"FY{fy % 100:02d} provision for income taxes ${st['tax'][0]:,.0f}M / income before income taxes ${st['pti'][0]:,.0f}M (FY{fy} 10-K)",
        "prev_fy_sales_growth": pct1(st["rev"][1], st["rev"][0]),
        "dividend_annual": round(dqq * 4, 2),
        "dividend_note": f"${dqq:.3f} a quarter, ${dqq * 4:.2f} a year: '" + quote(D[k], dq) + f"' (FY{fy} 10-K)",
        "fcf_label": f"FY{fy % 100:02d}", "fcf_b": round((st["cfo"][0] - st["capex"][0]) / 1000, 3),
        "fcf_note": (f"net cash provided by operating activities ${st['cfo'][0]:,.0f}M less capital expenditures ${st['capex'][0]:,.0f}M "
                     f"(FY{fy} 10-K)"),
        "cash_return_text": f"common stock repurchases ${st['repurchase'][0]:,.0f}M in {fy} (FY{fy} 10-K's statement of cash flows)",
        "groups": groups(k),
        "groups_basis": f"FY{fy % 100:02d} gross revenues by line of business (FY{fy} 10-K, Item 1; intercompany eliminations left out)",
        "margin_signal_name": v08["margin_signal_name"],
        "kind": "DURABLE", "kind_text": v08["kind_text"],
        "why": why(k),
    })
assert [v["eps_normalized"].get("2001") for v in V] == [0.8, 0.8, None, None]
assert V[-1]["eps_normalized"] == {"2003": 1.21, "2004": 1.6, "2005": 2.09, "2006": 1.81, "2007": 2.07, "2008": 2.22, "2009": 2.0,
                                   "2010": 2.09, "2011": 2.14, "2012": 2.08}, V[-1]["eps_normalized"]

# ── the quarterly prints: the earnings releases (8-K exhibit 99.1), each figure against the year-ago quarter as the release shows it ──
PR = []
NEXT = {1: "Q2 print (late July)", 2: "Q3 print (late October)", 3: "Q4 and full-year print (mid-February)",
        4: "Q1 print (late April)"}
QA = r"^Quarters Ended (March 31|June 30|September 30|December 31),$"
RT_ANCHOR = r"^Analysis of Change in Year Over Year Revenues"
# the yield signal's basis: the 2008-2009 prints read the 'Collection and disposal' yield as a percent of the year-ago quarter's total
# company revenues (the release's 'Total Company' column, the denominator of the 10-Ks' base business yield that rule T uses); from the
# Q4 2009 release the table prints that line only as a percent of its related business revenues, so the signal is the line's amount
# over the year-ago quarter's operating revenues, rounded half up to 0.1 point. The 2009 prints check the derivation: it reproduces
# their published 'Total Company' column (2.6%, 2.4%, 2.3%)
for p in old["prints"][-3:]:
    amt = num(p["rows"]["yield"].split("|")[1])
    assert half_up1(amt / p["raw"]["rev_prior_m"] * 100) == p["yield_pct"], (p["quarter"], amt)


def prt(quarter, fy, q, release):
    acc, p, sid = REL[quarter], R[quarter], SID[quarter]
    day, when = pub(acc)
    SOURCES[sid] = {"published": day, "filed": when, "title": f"Waste Management {quarter} results (8-K exhibit 99.1)",
                    "url": f"https://www.sec.gov/Archives/edgar/data/{CIK}/{acc.replace('-', '')}/{acc}.txt",
                    "supports": f"{quarter}: operating revenues, income from operations, income before income taxes, diluted EPS, diluted "
                                "shares, the collection and disposal yield and the volume change"}
    assert "before the open" in when, (quarter, when)
    rv, t_rv = row(p, r"Operating revenues", QA, n=2)
    oi, t_oi = row(p, r"Income from operations", QA, n=2)
    pti, t_pt = row(p, r"Income before income taxes", QA, n=2)
    eps, t_e = row(p, r"Diluted earnings per common share", QA, n=2)
    shr, t_s = row(p, r"Diluted common shares outstanding", QA, n=2)
    cash, t_c = row(p, r"Cash and cash equivalents", r"(?i)Balance Sheets")
    vamt, vol, t_v = lead(p, r"Volume", RT_ANCHOR)
    assert half_up1(vamt / rv[1] * 100) == vol or abs(vamt / rv[1] * 100 - vol) < 0.06, (quarter, vamt, vol)
    camt, crel, t_y = lead(p, r"Collection and disposal", r"^\(i\) Average yield$")
    yld = half_up1(camt / rv[1] * 100)
    mg = lambda x, r: round(x / r * 100 + 0.0, 2)
    fmt = lambda x: f"${x:.2f}" if x >= 0 else f"$({-x:.2f})"
    d = {"quarter": quarter, "fy": fy, "q": q, "published": day, "source": sid, "release": release, "release_time": when,
         "raw": {"rev_m": rv[0], "rev_prior_m": rv[1], "oi_m": oi[0], "oi_prior_m": oi[1], "pti_m": pti[0], "pti_prior_m": pti[1],
                 "eps_q": eps[0], "eps_q_prior": eps[1], "dil_sh_m": shr[0], "yield_pct": yld, "vol_pct": vol,
                 "cd_yield_m": camt, "cd_yield_related_pct": crel},
         "rows": {"revenues": t_rv, "operating_income": t_oi, "pretax": t_pt, "eps": t_e, "shares": t_s, "cash": t_c,
                  "yield": t_y, "volume": t_v}}
    r = d["raw"]
    d.update({"sales_b": round(r["rev_m"] / 1000, 3), "sales_pct": g1(r["rev_prior_m"], r["rev_m"]),
              "yield_pct": yld, "vol_pct": vol,
              "opm": mg(r["oi_m"], r["rev_m"]), "opm_bp": round((mg(r["oi_m"], r["rev_m"]) - mg(r["oi_prior_m"], r["rev_prior_m"])) * 100, 1),
              "ptm": mg(r["pti_m"], r["rev_m"]),
              "ptm_bp": round((mg(r["pti_m"], r["rev_m"]) - mg(r["pti_prior_m"], r["rev_prior_m"])) * 100, 1),
              "eps_q": r["eps_q"], "eps_q_prior": r["eps_q_prior"], "diluted_shares_m": r["dil_sh_m"],
              "sales_note": f"operating revenues ${r['rev_m']:,.0f}M vs ${r['rev_prior_m']:,.0f}M a year earlier",
              "yield_note": (f"internal revenue growth from yield on collection and disposal {yld:+.1f}% of total company revenues (the "
                             f"line's ${camt:,.0f}M over the year-ago quarter's ${rv[1]:,.0f}M; the release prints it as {crel:.1f}% of "
                             "the related business revenues, its headline)"),
              "vol_note": f"internal revenue growth from volume {vol:+.1f}% (the revenue table, total company)",
              "margin_note": f"income from operations ${r['oi_m']:,.0f}M, income before income taxes ${r['pti_m']:,.0f}M",
              "eps_note": f"diluted {fmt(r['eps_q'])} vs {fmt(r['eps_q_prior'])} (GAAP)",
              "cash_note": f"cash and cash equivalents ${cash[0]:,.0f}M at the quarter's end",
              "next_print": NEXT[q], "source_title": SOURCES[sid]["title"]})
    PR.append(d)
    return d


for quarter, rel in (("Q4 2009", "Feb 16"), ("Q1 2010", "Apr 29"), ("Q2 2010", "Jul 29"), ("Q3 2010", "Oct 28"), ("Q4 2010", "Feb 17"),
                     ("Q1 2011", "Apr 28"), ("Q2 2011", "Jul 28"), ("Q3 2011", "Oct 27"), ("Q4 2011", "Feb 16"), ("Q1 2012", "Apr 26"),
                     ("Q2 2012", "Jul 26"), ("Q3 2012", "Oct 31"), ("Q4 2012", "Feb 14"), ("Q1 2013", "Apr 24"), ("Q2 2013", "Jul 30"),
                     ("Q3 2013", "Oct 29")):
    qn, y = int(quarter[1]), int(quarter[3:])
    prt(quarter, y, qn, rel)

# a Q4 print's full year (the release's annual statements and its adjusted EPS) extends the history until the 10-K (the ACN rollover
# rule); in 2010-2013 each 10-K is public by the first weekly date after its Q4 release, so these are inert on the built dates
YA = r"^Years Ended December 31,$"


def fy_actual(quarter, fy):
    p = R[quarter]
    rv, t1 = row(p, r"Operating revenues", YA, n=2)
    oi, t2 = row(p, r"Income from operations", YA, n=2)
    pti, t3 = row(p, r"Income before income taxes", YA, n=2)
    tax, t4 = row(p, r"Provision for income taxes", YA, n=2)
    shr, t5 = row(p, r"Diluted common shares outstanding", YA, n=2)
    cfo, t6 = row(p, r"Net cash provided by operating activities", YA, after=r"(?i)Statements of Cash Flows", n=2)
    cx, t7 = row(p, r"Capital expenditures", YA, after=r"(?i)Statements of Cash Flows", n=2)
    rp, t8 = row(p, r"Common stock repurchases", YA, after=r"(?i)Statements of Cash Flows", n=2)
    m = lambda a, b: round(a / b * 100 + 0.0, 2)
    pp = next(x for x in PR if x["quarter"] == quarter)
    pp["fy_actual"] = {
        "fy": fy, "fy_label": f"FY{fy % 100:02d}", "eps": ADJ[fy], "eps_gaap": ITEM6[fy]["eps"][fy], "revenue_usd_b": round(rv[0] / 1000, 6),
        "diluted_shares_m": shr[0], "margin": m(oi[0], rv[0]),
        "margin_note": f"FY{fy % 100:02d} income from operations ${oi[0]:,.0f}M / operating revenues ${rv[0]:,.0f}M (the {quarter} release)",
        "pretax_margin": m(pti[0], rv[0]),
        "pretax_note": f"FY{fy % 100:02d} income before income taxes ${pti[0]:,.0f}M / operating revenues ${rv[0]:,.0f}M (the {quarter} release)",
        "tax_rate": round(tax[0] / pti[0], 4),
        "tax_note": f"FY{fy % 100:02d} provision for income taxes ${tax[0]:,.0f}M / income before income taxes ${pti[0]:,.0f}M (the {quarter} release)",
        "sales_growth": pct1(rv[1], rv[0]), "fcf_b": round((cfo[0] - abs(cx[0])) / 1000, 3),
        "fcf_note": f"net cash provided by operating activities ${cfo[0]:,.0f}M less capital expenditures ${abs(cx[0]):,.0f}M (the {quarter} release)",
        "cash_return_text": f"common stock repurchases ${abs(rp[0]):,.0f}M in {fy} (the {quarter} release's statement of cash flows)",
        "rows": [t1, t2, t3, t4, t5, t6, t7, t8] + ADJ_ROWS[fy],
        "note": (f"the {quarter} release's full year, used until the year's 10-K is public; EPS the company's 'Net income and Diluted EPS, "
                 f"as adjusted' ${ADJ[fy]:.2f} (GAAP ${ITEM6[fy]['eps'][fy]:.2f})")}
    assert rv[0] == ITEM6[fy]["rev"][fy] and shr[0] == ITEM6[fy]["sh"][fy], (quarter, rv, shr)
    tk = SOURCES[SID[f"F{fy}"]]["published"]
    assert pp["published"] <= tk and not [d for d in TDAYS if pp["published"] < d < tk], (quarter, "a trading day before the 10-K")


for fy in (2009, 2010, 2011, 2012):
    fy_actual(f"Q4 {fy}", fy)

# the Q3 2010 release gives only a fourth-quarter EPS range (no field: a quarter guide, the UPS rule); it neither restates nor withdraws
# the FY2010 range, which stands
Q3_10 = next(x for x in PR if x["quarter"] == "Q3 2010")
Q3_10["quarter_guide_note"] = ("the Q3 2010 release gives a fourth-quarter range only: '" + quote(R["Q3 2010"], "Given these factors, we "
                               "expect our fully diluted adjusted earnings per share in the fourth quarter of 2010 to be between $0.54 and "
                               "$0.56.") + "' (a quarter guide, no field; the FY2010 range is neither restated nor withdrawn, so it stands)")
assert "$2.09" not in joined(R["Q3 2010"]) and "2010 earnings guidance" not in joined(R["Q3 2010"])

# ── EPS guides: the company's full-year projection of adjusted earnings per diluted share (one-offs excluded as it states them), a
# range from the releases; current-FY EPS is the latest range's midpoint (method r2's guide rule) ──
EG = []


def eguide(fy, quarter, s, lo, hi, note=None):
    sid = SID[quarter]
    qt = quote(R[quarter], s)
    assert f"${lo:.2f} to ${hi:.2f}" in qt or f"${lo:.2f} and ${hi:.2f}" in qt, (quarter, lo, hi)
    g = {"fy": fy, "published": SOURCES[sid]["published"], "source": sid, "doc": f"{quarter} release", "eps_guide": [lo, hi], "quote": qt}
    if note:
        g["eps_guide_note"] = note
    EG.append(g)


eguide(2010, "Q4 2009", "2010 earnings per diluted share are expected to be between $2.09 and $2.13.", 2.09, 2.13)
eguide(2010, "Q1 2010", "Given these positive indications, we are confident that we will meet our previously announced full year 2010 "
       "earnings guidance range of $2.09 to $2.13 per diluted share, with earnings momentum building steadily throughout the year.",
       2.09, 2.13)
eguide(2010, "Q2 2010", "Given these positive trends, we are confident that we are on track to meet our previously announced full-year "
       "2010 earnings guidance range of $2.09 to $2.13 per diluted share.", 2.09, 2.13)
eguide(2011, "Q4 2010", "2011 adjusted earnings per diluted share are expected to be between $2.24 and $2.30.", 2.24, 2.30)
eguide(2011, "Q1 2011", "we are confident that we are on track to meet our previously announced full year 2011 adjusted earnings guidance "
       "of $2.24 to $2.30 per diluted share", 2.24, 2.30)
eguide(2011, "Q2 2011", "Consequently, we now project full year adjusted earnings per diluted share of between $2.14 and $2.18", 2.14, 2.18)
eguide(2011, "Q3 2011", "We continue to expect full year adjusted earnings of between $2.14 and $2.18 per diluted share", 2.14, 2.18)
eguide(2012, "Q4 2011", "2012 adjusted earnings per diluted share are expected to be between $2.22 and $2.30.", 2.22, 2.30)
eguide(2012, "Q1 2012", "Accordingly, we expect to achieve full-year adjusted earnings per diluted share of between $2.22 and $2.30", 2.22,
       2.30)
eguide(2012, "Q2 2012", "So we have become more cautious on our full-year guidance, which we now see as between $2.15 to $2.20 per diluted "
       "share, based upon $0.07 of headwinds from recycling and waste-to-energy in the second half of the year.", 2.15, 2.20)
eguide(2012, "Q3 2012", "The additional $0.07 impact from lower commodity prices would adjust our guidance to a range of $2.08 to $2.13 per "
       "diluted share.", 2.08, 2.13, note="the release states the range adjusted for the commodity prices it now expects; the earlier "
       "range ('" + quote(R["Q3 2012"], "Our 2012 full-year earnings guidance of $2.15 to $2.20 per share was based upon commodity prices "
                          "causing a second half reduction in earnings of $0.07 per share.") + "') is replaced by it")
eguide(2013, "Q4 2012", "2013 adjusted earnings per diluted share are expected to be between $2.15 and $2.20.", 2.15, 2.20)
eguide(2013, "Q1 2013", "At the beginning of the year, we gave guidance that our 2013 adjusted earnings per diluted share would grow between "
       "4% and 6%, and would range from $2.15 to $2.20 for the full year.", 2.15, 2.20)
eguide(2013, "Q2 2013", "Despite much higher headwinds than we expected from our recycling operations, we still expect to achieve adjusted "
       "diluted earnings per share within our full-year earnings guidance range of between $2.15 and $2.20 per share", 2.15, 2.20)
eguide(2013, "Q3 2013", "Their efforts have made us confident that we can meet our adjusted diluted earnings per share guidance range of "
       "between $2.15 and $2.20 for the full year", 2.15, 2.20)
EG.sort(key=lambda g: (g["published"], g["fy"]))
# the September 2011 investor presentation (Item 7.01, 2011-09-12) restates the FY2011 range unchanged: it adds nothing
quote(path("0000950123-11-083860", "EX-99.1__*.rows.txt"), "2011 Guidance Earnings per diluted share, as adjusted, in the range of $2.14 "
      "to $2.18*")
# no numeric margin guide, revenue guide or other guide in any 2010-2013 outlook: the yield and volume outlooks are components
for q in ("Q4 2009", "Q4 2010", "Q4 2011", "Q4 2012"):
    t = joined(R[q])
    body = t[t.find("OUTLOOK" if "OUTLOOK" in t else "Outlook"):t.find("(a) | For purposes") if "(a) | For purposes" in t else None]
    assert "percent of revenue" not in body.lower() and "margin" not in body.lower().split("forward-looking")[0][:3000], q

# ── dividends: the quarterly rate each Q4 release first states (the December announcements were not filed) ──
DV = []
for q, s, a in (("Q4 2009", "Expected annual payment of $1.26 per share in cash dividends over the course of the year", 1.26),
                ("Q4 2010", "The Company expects an annual payment of $1.36 per share in cash dividends over the course of the year", 1.36),
                ("Q4 2011", "The Board of Directors has announced its intention to increase the dividend to $1.42 per share on an annual "
                            "basis", 1.42),
                ("Q4 2012", "The Board of Directors has announced its intention to increase the dividend to $1.46 per share on an annual "
                            "basis", 1.46)):
    qd = round(a / 4, 4)
    DV.append({"published": SOURCES[SID[q]]["published"], "quarterly": qd, "source": SID[q],
               "note": f"${qd:.4g} a quarter, ${a:.2f} a year: '" + quote(R[q], s) + f"' (the {q} release)"})

# ── preliminary results and other 8-Ks: no print, no field (Item 7.01 conference notices of 2010-03-02, 2010-09-21, 2011-03-07 give no
# figures; the 8-K of 2012-08-28 recasts comprehensive income only) ──
for acc, s in (("0000950123-10-020102", "is hosting an Investor and Analyst Day on March 4, 2010."),
               ("0000950123-10-087630", "is presenting at the Morgan Stanley Business Services Conference"),
               ("0000950123-11-022508", "is presenting at the Raymond James Institutional Investors Conference")):
    quote(path(acc, "8-K__*.rows.txt"), s)

# ── assemble ──
for k in ("history_vintages", "prints", "eps_guides", "dividends"):
    assert all(x["published"] <= "2009-12-31" for x in f[k]), k
f["sources"] = {**old["sources"], **dict(sorted(SOURCES.items(), key=lambda kv: int(kv[0][2:])))}
f["history_vintages"] = old["history_vintages"] + V
f["prints"] = old["prints"] + PR
f["eps_guides"] = old["eps_guides"] + EG
f["dividends"] = old["dividends"] + DV
f["_doc"] = old["_doc"].replace("Generated by retro/generators/wm/gen_wm.py", "Generated by retro/generators/wm/gen_wm.py (2008-2009) and "
                                "gen_wm_1013.py (2010-2013)")
assert all(s["published"] <= CUT for s in f["sources"].values())
for k in ("rule_t", "listings", "company_names", "events", "guides", "preliminary_8ks", "no_guide_fy2009", "price_basis"):
    assert f[k] == old[k], k
for k in old:
    if k not in ("sources", "history_vintages", "prints", "eps_guides", "dividends", "_doc"):
        assert f[k] == old[k], k
for k in ("history_vintages", "prints", "eps_guides", "dividends"):
    assert f[k][:len(old[k])] == old[k], k
out = A.out or os.path.join(REPO, "retro", "facts", "WM.json")
with open(out, "w", encoding="utf-8") as fh:
    json.dump(f, fh, ensure_ascii=False, indent=1)
    fh.write("\n")
ck = A.checklist or os.path.join(SP, "checklist_wm_1013.json")
with open(ck, "w", encoding="utf-8") as fh:
    json.dump({k: v for k, v in CHECK.items() if v}, fh, ensure_ascii=False, indent=1)
print(f"{out}: +{len(V)} vintages, +{len(PR)} prints, +{len(EG)} EPS guides, +{len(DV)} dividends, +{len(SOURCES)} sources; "
      f"{sum(len(v) for v in CHECK.values())} quotes in {ck}")
for p in PR:
    print(p["quarter"], p["published"], p["sales_pct"], p["yield_pct"], p["raw"]["cd_yield_related_pct"], p["vol_pct"], p["opm_bp"],
          p["ptm_bp"], p["eps_q"], p["eps_q_prior"], p["diluted_shares_m"])
for v in V:
    print(v["published"], v["eps_normalized"], v["prev_fy_op_margin"], v["dividend_annual"], v["groups"])
for g in EG:
    print(g["fy"], g["published"], g["doc"], g["eps_guide"])
