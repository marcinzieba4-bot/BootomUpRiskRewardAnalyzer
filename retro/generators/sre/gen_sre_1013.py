#!/usr/bin/env python3
"""Extend retro/facts/SRE.json with 2010-2013 (filings accepted 2010-01-01 to 2013-12-31), asserting that every earlier fact is
unchanged. Same discipline as gen_sre.py: each raw figure is read from its own labelled row of a named table (the row text is kept in
the fact and written to the verbatim checklist), every rate, margin and change is computed, and every quote is asserted present in its
own filing word for word. Only filings accepted on or before 2013-12-31 are read. The downloads (keep them outside the repo, e.g. the
session scratchpad), beside the ones gen_sre.py lists:

    python3 retro/tools/edgar.py index 1032208 <dir>
    python3 retro/tools/edgar.py fetch 1032208 <dir> --from 2009-10-01 --to 2013-12-31 --forms 8-K 8-K/A 10-K 10-K/A

    python3 -I retro/generators/sre/gen_sre_1013.py --filings <dir> [--facts-in <2008-2009 sheet>] [--out retro/facts/SRE.json]
    python3 -I retro/tools/verbatim.py <dir>/checklist_sre_1013.json

--facts-in is the 2008-2009 sheet gen_sre.py writes (default: retro/facts/SRE.json, which must then hold 2008-2009 only). What the
batch reads and decides is in retro/README.md, "SRE 2010-2013". Later ranges append the same way (a gen_sre_1417.py reading this
sheet), keeping every source id and fact written here.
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
CIK = 1032208
ROWS = {r[3]: r for r in json.load(open(os.path.join(SP, "allrows.json")))}
chart = retro_tool.chart("SRE")
off = chart["meta"]["gmtoffset"]
TDAYS = sorted({dt.datetime.fromtimestamp(t + off, dt.timezone.utc).date().isoformat()
                for t, c in zip(chart["timestamp"], chart["indicators"]["quote"][0]["close"]) if c is not None})
old = json.load(open(A.facts_in or os.path.join(REPO, "retro", "facts", "SRE.json"), encoding="utf-8"))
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
    t = t.replace(",", "").replace("$", "").replace(" ", "").strip()
    if t in ("—", "--", "–", "-", "―", ""):
        return 0.0
    neg = t.startswith("(") and t.endswith(")")
    return -float(t.strip("()")) if neg else float(t)


NUMCELL = re.compile(r"^\(?-?\$?\s*(\d[\d,]*(\.\d+)?|\.\d+)\)?\*?$|^[—–―-]$|^--$")
FOOT = re.compile(r"^\(\d\)$")


def cells_of(line):
    line = re.sub(r"\(\$ \| ([\d.,]+)\)", r"(\1)", line)
    line = re.sub(r"\$ \| ", "", line)
    line = re.sub(r"\$ ", "", line)
    return [c.strip() for c in line.split("|")]


def row(p, label, anchor=None, after=None, n=None, start=0, nth=1, lenient=False):
    """The nth row of a converted HTML filing whose label matches `label` (a regex on the first cell), at or after the first line
    matching `anchor` (and then `after`), whose other cells are numbers (footnote cells such as '(2)' dropped; with `lenient`, the
    cells up to the first that is not a number); returns (numbers, the row's text, its line index). The row goes to the checklist."""
    ls = lines(p)
    i = start
    for a in [x for x in (anchor, after) if x]:
        i = next(k for k in range(i, len(ls)) if re.search(a, ls[k]))
    seen = 0
    for k in range(i, len(ls)):
        cells = cells_of(ls[k])
        rest = [c for c in cells[1:] if c and not FOOT.match(c)]
        if lenient:
            cut = next((j for j, c in enumerate(rest) if not NUMCELL.match(c)), len(rest))
            rest = rest[:cut]
        if re.fullmatch(label, cells[0]) and rest and all(NUMCELL.match(c) for c in rest):
            vals = [num(c.rstrip("*")) for c in rest]
            if n is None or len(vals) == n:
                seen += 1
                if seen == nth:
                    CHECK.setdefault(p, []).append(ls[k] if not lenient else cells[0] + " | " + " | ".join(cells[1:1 + len(rest)]))
                    return vals, ls[k], k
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


def src(sid, acc, title, supports):
    assert sid not in old["sources"]
    day, when = pub(acc)
    SOURCES[sid] = {"published": day, "filed": when, "title": title,
                    "url": f"https://www.sec.gov/Archives/edgar/data/{CIK}/{acc.replace('-', '')}/{acc}.txt", "supports": supports}
    return sid


g1 = lambda a, b: round((b / a - 1) * 100 + 0.0, 1) if a > 0 else round((b - a) / abs(a) * 100 + 0.0, 1)   # over a loss's |value| (CAT)
mg = lambda x, rev: round(x / rev * 100 + 0.0, 2)

# ── sources ───────────────────────────────────────────────────────────────────────────────────────────────────────────────────────
REL = [  # (sid, accession, quarter, fy, q, release, next print)
    ("SE23", "0000086521-10-000010", "Q4 2009", 2009, 4, "Feb 25", "Q1 print (early May)"),
    ("SE26", "0000086521-10-000032", "Q1 2010", 2010, 1, "May 4", "Q2 print (early August)"),
    ("SE27", "0000086521-10-000049", "Q2 2010", 2010, 2, "Aug 3", "Q3 print (early November)"),
    ("SE28", "0000086521-10-000077", "Q3 2010", 2010, 3, "Nov 9", "Q4 print (late February)"),
    ("SE29", "0000086521-11-000010", "Q4 2010", 2010, 4, "Feb 24", "Q1 print (early May)"),
    ("SE31", "0000086521-11-000029", "Q1 2011", 2011, 1, "May 9", "Q2 print (early August)"),
    ("SE32", "0000086521-11-000065", "Q2 2011", 2011, 2, "Aug 9", "Q3 print (early November)"),
    ("SE33", "0000086521-11-000087", "Q3 2011", 2011, 3, "Nov 3", "Q4 print (late February)"),
    ("SE34", "0000086521-12-000005", "Q4 2011", 2011, 4, "Feb 28", "Q1 print (early May)"),
    ("SE36", "0000086521-12-000032", "Q1 2012", 2012, 1, "May 3", "Q2 print (early August)"),
    ("SE38", "0000086521-12-000079", "Q2 2012", 2012, 2, "Aug 2", "Q3 print (early November)"),
    ("SE39", "0000086521-12-000093", "Q3 2012", 2012, 3, "Nov 6", "Q4 print (late February)"),
    ("SE40", "0000086521-13-000009", "Q4 2012", 2012, 4, "Feb 26", "Q1 print (early May)"),
    ("SE42", "0000086521-13-000026", "Q1 2013", 2013, 1, "May 2", "Q2 print (early August)"),
    ("SE43", "0000086521-13-000055", "Q2 2013", 2013, 2, "Aug 6", "Q3 print (early November)"),
    ("SE44", "0000086521-13-000073", "Q3 2013", 2013, 3, "Nov 5", "Q4 print (late February)"),
]
GUIDE_SIDS = {"SE23", "SE26", "SE28", "SE29", "SE32", "SE33", "SE34", "SE36", "SE38", "SE39", "SE40", "SE43"}
for sid, acc, qtr, *_ in REL:
    src(sid, acc, f"Sempra Energy {qtr} results (8-K exhibit 99.1)", f"the {qtr} print" + (" and its EPS guidance" if sid in GUIDE_SIDS else ""))
src("SE24", "0000086521-10-000019", "Sempra Energy FY2009 10-K (combined with its subsidiary registrants; annual report, exhibit 13.1)",
    "history vintage FY2009; the 'why'")
src("SE25", "0000086521-10-000027", "Sempra Energy 8-K of 2010-04-28 (exhibit 99.1: the energy crisis litigation settlement; Item 2.02)",
    "the lowered FY2010 EPS guidance")
src("SE30", "0000086521-11-000017", "Sempra Energy FY2010 10-K (combined with its subsidiary registrants; annual report, exhibit 13.1)",
    "history vintage FY2010; the 'why'")
src("SE35", "0000086521-12-000010", "Sempra Energy FY2011 10-K (combined with its subsidiary registrants; annual report, exhibit 13)",
    "history vintage FY2011; the 'why'")
src("SE37", "0000086521-12-000042", "Sempra Energy 8-K of 2012-05-11 (exhibits 99.1-99.6: the FY2011 10-K's Items 1, 2, 6, 7, 8 and 15 "
    "updated for the 2012 segments, the deferral method for investment tax credits and ASU 2011-05)", "history vintage FY2011 (recast)")
src("SE41", "0000086521-13-000014", "Sempra Energy FY2012 10-K (combined with its subsidiary registrants; annual report, exhibit 13.1)",
    "history vintage FY2012; the 'why'")
for s in SOURCES.values():
    assert s["published"] >= START

rp = {sid: path(acc, "EX-99__*1.rows.txt") for sid, acc, *_ in REL}
rp["SE25"] = path("0000086521-10-000027", "EX-99__exhibit991.rows.txt")
D = {
    2009: (path("0000086521-10-000019", "EX-13__ex13sreannualreport2009.rows.txt"), path("0000086521-10-000019", "10-K__sre_200910k.rows.txt")),
    2010: (path("0000086521-11-000017", "EX-13__ex13.rows.txt"), path("0000086521-11-000017", "10-K__sre2010_10k2.rows.txt")),
    2011: (path("0000086521-12-000010", "EX-13__sre2011ex13_h.rows.txt"), path("0000086521-12-000010", "10-K__sre10k2011.rows.txt")),
    2012: (path("0000086521-13-000014", "EX-13__exhibit131.rows.txt"), path("0000086521-13-000014", "10-K__sre10k2012.rows.txt")),
}
RECAST = {k: path("0000086521-12-000042", f"EX-99__ex99_{k}.rows.txt") for k in (3, 4, 5)}
RECAST8K = path("0000086521-12-000042", "8-K__sre8k05112012.rows.txt")

# ── the history vintages: the ten fiscal years to the latest one; each year from the latest filing that reports it ──────────────────
FY_SUM = r"^F ?IVE-YEAR SUMMARY OF SELECTED FINANCIAL DATA FOR SEMPRA ENERGY"
ST = r"^CONSOLIDATED STATEMENTS OF OPERATIONS"
CFS = r"^(STATEMENTS OF CONSOLIDATED|CONSOLIDATED STATEMENTS OF) CASH FLOWS"
PTI = r"(equity earnings )?of certain unconsolidated subsidiaries|equity earnings of certain unconsolidated subsidiaries"
DIL = r"Weighted-average number of shares outstanding(, diluted)? \(thousands\)"
REVR = r"Total revenues"
UTIL_LINE = r"(Sempra )?Uti ?lities"
GLOBAL_LINE = r"Sempra Global and parent|Energy-related businesses"
prev = old["history_vintages"][-1]
assert prev["fy_label"] == "FY08"
# the carried years: (value, source, row) from the latest earlier vintage
YR = {int(y): {"eps": (prev["eps_normalized"][y], prev["eps_sources"][y], prev["eps_rows"][y]),
               "rev": (prev["revenue_usd_b"][y] * 1000, prev["revenue_sources"][y], f"the FY2008 vintage's {y} revenues"),
               "sh": (prev["diluted_shares_m"][y] * 1000, prev["shares_sources"][y], f"the FY2008 vintage's {y} diluted shares")}
      for y in prev["eps_normalized"]}
WHY_HOLD = {
    2009: "Sempra Energy is a Fortune 500 energy services holding company whose business units provide electric, natural gas and other energy products and services to their customers.",
    2010: "Sempra Energy is a Fortune 500 energy services holding company whose business units develop energy infrastructure, operate utilities and provide related products and services to their customers.",
    2011: "Sempra Energy is a Fortune 500 energy-services holding company whose business units develop energy infrastructure, operate utilities and provide related services to their customers.",
    "2011r": "Sempra Energy is a Fortune 500 energy-services holding company whose operating units develop energy infrastructure, operate utilities and provide related services to their customers.",
    2012: "Sempra Energy is a Fortune 500 energy-services holding company whose operating units develop energy infrastructure, operate utilities and provide related services to their customers.",
}
WHY_RISK = {
    2009: "Sempra Energy's cash flows, ability to pay dividends and ability to meet its debt obligations largely depend on the performance of its subsidiaries.",
    2010: "Sempra Energy's cash flows, ability to pay dividends and ability to meet its debt obligations largely depend on the performance of its subsidiaries.",
    2011: "Sempra Energy’s cash flows, ability to pay dividends and ability to meet its debt obligations largely depend on the performance of its subsidiaries.",
    2012: "Sempra Energy’s cash flows, ability to pay dividends and ability to meet its debt obligations largely depend on the performance of its subsidiaries.",
}
LISTING = "Our common stock is traded on the New York Stock Exchange."
BL = {2009: ("an energy services holding company: San Diego Gas & Electric and Southern California Gas (regulated California utilities) and "
             "Sempra Global (commodities, generation, pipelines and storage, LNG)"),
      2010: ("an energy services holding company: San Diego Gas & Electric and Southern California Gas (regulated California utilities) and "
             "Sempra Global (generation, pipelines and storage, LNG; the commodities joint venture sold in 2010)"),
      2011: ("an energy services holding company: San Diego Gas & Electric and Southern California Gas (regulated California utilities) and "
             "Sempra Global (generation, pipelines and storage with the Chilean and Peruvian utilities, LNG)"),
      2012: ("an energy services holding company: San Diego Gas & Electric and Southern California Gas (regulated California utilities), "
             "Sempra International (South American utilities, Mexico) and Sempra U.S. Gas & Power (renewables, natural gas)")}


def vintage(fy, sid, p, k, rk, over, label, note, recast=False):
    """One vintage: its five-year summary, statement of operations and cash flows; earlier years from YR. `over` maps a year to the
    company's adjusted EPS (value, source, the row that prints it)."""
    sum_p, st_p = p
    cont, rcont, _ = row(sum_p, "Diluted", anchor=FY_SUM)
    rev5, rrev5, _ = row(sum_p, REVR, anchor=FY_SUM)
    assert len(cont) == len(rev5) == 5, (fy, cont, rev5)
    yrs = list(range(fy, fy - 5, -1))
    ut, rut, _ = row(st_p, UTIL_LINE, anchor=ST)
    gl, rgl, _ = row(st_p, GLOBAL_LINE, anchor=ST)
    trev, rtrev, _ = row(st_p, REVR, anchor=ST)
    pti, rpti, _ = row(st_p, PTI, anchor=ST)
    tax, rtax, _ = row(st_p, "Income tax expense", anchor=ST, lenient=True)
    sh, rsh, _ = _shares(st_p)
    ocf, rocf, _ = row(st_p, "Net cash provided by operating activities", anchor=CFS)
    capex, rcapex, _ = row(st_p, "Expenditures for property, plant and equipment", anchor=CFS)
    divp, rdivp, _ = row(st_p, "Common dividends paid", anchor=CFS)
    rep, rrep, _ = row(st_p, "Repurchases of common stock", anchor=CFS)
    assert trev[0] == rev5[0] and abs(ut[0] + gl[0] - trev[0]) < 0.5, (fy, "the statement's revenue equals the summary's and its lines")
    hold = quote(p[0] if not recast else RECAST[4], WHY_HOLD["2011r" if recast else fy])
    risk = quote(rk, WHY_RISK[fy])
    quote(D[fy][0], LISTING)
    for d_ in set(p) | {rk}:
        txt = " ".join(lines(d_)).lower()
        assert "cyclical" not in txt, (fy, "a filing that says cyclical")
        assert "cloud" not in txt, (fy, "a filing that names the cloud")
    ys = {y: dict(d_) for y, d_ in YR.items()}
    for i, y in enumerate(yrs):
        ys.setdefault(y, {})
        ys[y]["eps"] = (cont[i], sid, rcont)
        ys[y]["rev"] = (rev5[i], sid, rrev5)
    for i, y in enumerate(yrs[:3]):
        ys[y]["sh"] = (sh[i], sid, rsh)
    for y, v in over.items():
        ys[y]["eps"] = v
    keep = list(range(fy - 9, fy + 1))
    for y in keep:
        assert {"eps", "rev", "sh"} <= set(ys[y]), (fy, y, sorted(ys[y]))
    K = lambda fn: {str(y): fn(ys[y]) for y in keep}
    v = {"published": SOURCES[sid]["published"],
         "sources": sorted({sid} | {ys[y][c][1] for y in keep for c in ("eps", "rev", "sh")}, key=lambda x: int(x[2:])),
         "company": "Sempra Energy", "exchange": "NYSE", "symbol": "SRE",
         "business_line": BL[fy],
         "fy_label": f"FY{fy % 100:02d}", "fiscal_year_ends": {str(y): f"{y}-12-31" for y in keep},
         "eps_normalized": K(lambda d_: d_["eps"][0]), "eps_sources": K(lambda d_: d_["eps"][1]), "eps_rows": K(lambda d_: d_["eps"][2]),
         "revenue_usd_b": K(lambda d_: round(d_["rev"][0] / 1000, 4)), "revenue_sources": K(lambda d_: d_["rev"][1]),
         "diluted_shares_m": K(lambda d_: round(d_["sh"][0] / 1000, 3)), "shares_sources": K(lambda d_: d_["sh"][1]),
         "shares_note": ("weighted average shares outstanding, diluted, millions (each year from the latest statement of operations or EPS "
                         "note that reports it)"),
         "normalization": note,
         "pe_window_start": "1998-06-29",
         "pe_window_note": prev["pe_window_note"],
         "check_pretax_margin": mg(pti[0], trev[0]),
         "check_pretax_note": f"FY{fy % 100:02d} income before income taxes ${pti[0]:,.0f}M / revenues ${trev[0]:,.0f}M (the statement of operations)",
         "prev_fy_pt_margin": mg(pti[0], trev[0]),
         "tax_rate": round(abs(tax[0]) / pti[0], 4),
         "tax_note": f"FY{fy % 100:02d} income tax expense ${abs(tax[0]):,.0f}M / pre-tax income ${pti[0]:,.0f}M",
         "prev_fy_sales_growth": round((trev[0] / trev[1] - 1) * 100, 1),
         "fcf_label": f"FY{fy % 100:02d}", "fcf_b": round((ocf[0] + capex[0]) / 1000, 2),
         "fcf_note": (f"net cash provided by operating activities ${ocf[0]:,.0f}M less expenditures for property, plant and equipment "
                      f"${-capex[0]:,.0f}M (consolidated)"),
         "cash_return_text": (f"common dividends paid ${-divp[0]:,.0f}M in {fy}; repurchases of common stock "
                              + (f"${-rep[0]:,.0f}M" if rep[0] else "none") + " (the statement of cash flows)"),
         "groups": [[label[0], round(ut[0] / 1000, 3), round((ut[0] / ut[1] - 1) * 100, 1)],
                    [label[1], round(gl[0] / 1000, 3), round((gl[0] / gl[1] - 1) * 100, 1)]],
         "groups_basis": f"FY{fy % 100:02d} revenues by line (the statement of operations)",
         "margin_signal_name": prev["margin_signal_name"],
         "kind": "DURABLE",
         "kind_text": prev["kind_text"],
         "why": (f"'{hold}' '{risk}' (the FY{fy} 10-K's own words" + ("; the holding company sentence from the 8-K of 2012-05-11's "
                 "recast Item 7" if recast else "") + f"; no Sempra Energy 10-K or annual report of FY2006-FY{fy} uses the word cyclical, "
                 "so DURABLE, the MU, SO, NEE, EIX and PCG rule)"),
         "listing_quote": LISTING,
         "theme_quotes": {"CLOUD_absent": f"no Sempra Energy 10-K or annual report of FY2009{'' if fy == 2009 else f'-FY{fy}'} contains the word cloud"},
         "rows": [rcont, rrev5, rut, rgl, rtrev, rpti, rtax, rsh, rocf, rcapex, rdivp, rrep]}
    YR.clear()
    YR.update({y: ys[y] for y in ys})
    return v


def _shares(st_p):
    """The statement's diluted weighted-average shares (the second 'Weighted-average number of shares outstanding (thousands)' row to
    FY2010, the row labelled ', diluted' from FY2011)."""
    try:
        return row(st_p, r"Weighted-average number of shares outstanding, diluted \(thousands\)", anchor=ST)
    except (AssertionError, StopIteration):
        return row(st_p, r"Weighted-average number of shares outstanding \(thousands\)", anchor=ST, nth=2)


NOTE_GAAP = ("diluted EPS from continuing operations before extraordinary items and the cumulative effect of accounting changes (Sempra "
             "Energy's own five-year summary line), GAAP, each year from the latest filing that reports it, where no filing on the "
             "vintage's basis prints the year excluding only its listed one-offs; the company's adjusted EPS where one does (the ACN "
             "rule)")
V = []
# FY2009 (2010-02-26): 2000-2009, GAAP (the Q4 2009 release gives the Liberty Gas Storage write-off's per-share effect only)
Q_09 = quote(rp["SE23"], "Sempra Energy’s 2009 earnings per diluted share increased 8 percent over the prior year, excluding the impact of an "
             "asset write-off of $64 million, or $0.26 per diluted share, at Sempra Pipelines & Storage in the second quarter.")
V.append(vintage(2009, "SE24", (D[2009][0], D[2009][0]), None, D[2009][1], {}, ("Sempra Utilities", "Sempra Global and parent"),
                 NOTE_GAAP + f"; 2009 at GAAP $4.52, as the Q4 2009 release gives the write-off's per-share effect only, never an EPS "
                 f"without it: '{Q_09}'"))
# FY2010 (2011-02-25): 2001-2010, GAAP (the Q4 2010 release's $3.61 excludes Sempra Commodities' own results, a business's recurring results)
Q_10X = quote(rp["SE29"], "Excluding the results of Sempra Commodities, whose assets have been sold, Sempra Energy’s earnings per share for "
              "the full year rose 14 percent to $3.61 per diluted share in 2010 from $3.16 per diluted share in 2009.")
V.append(vintage(2010, "SE30", (D[2010][0], D[2010][0]), None, D[2010][1], {}, ("Sempra Utilities", "Sempra Global and parent"),
                 NOTE_GAAP + f"; 2010 at GAAP $2.98: the Q4 2010 release's '{Q_10X}' leaves out Sempra Commodities' own results (a "
                 "business's recurring results: the ETR 2004/2006 and D 2008 reading), so it is not the year excluding only one-offs"))
# FY2011 (2012-02-29): 2002-2011; 2010 and 2011 at the company's adjusted EPS from the Q4 2011 release (the ACN rule)
p34 = rp["SE34"]
a34, ra34, _ = row(p34, "Sempra Energy Adjusted Earnings", anchor=r"^Table A \(Continued\)", after=r"^Diluted earnings per common share:")
assert a34 == [1.21, 1.15, 4.47, 3.93], a34
Q_11ADJ = quote(p34, "Sempra Energy’s adjusted earnings in 2011 were $1.1 billion, or $4.47 per diluted share, up approximately 14 percent from "
                "2010 adjusted earnings of $974 million, or $3.93 per diluted share. The company’s 2011 adjusted earnings excluded a "
                "second-quarter 2011 gain of $277 million related to the South American utility acquisitions. In 2010, Sempra Energy’s "
                "adjusted earnings excluded a $139 million charge for a write-down on the RBS Sempra Commodities investment and an "
                "after-tax litigation charge of $96 million.")
V.append(vintage(2011, "SE35", (D[2011][0], D[2011][0]), None, D[2011][1], {2011: (4.47, "SE34", ra34), 2010: (3.93, "SE34", ra34)},
                 ("Utilities", "Energy-related businesses"),
                 NOTE_GAAP + f"; 2010 $3.93 and 2011 $4.47 are the Q4 2011 release's adjusted EPS (GAAP $2.98 and $5.62): '{Q_11ADJ}'"))
# FY2011 recast (the 8-K of 2012-05-11, counting from 2012-05-14): the deferral method for investment tax credits restates 2008-2011
# (2008 $4.40, 2010 $2.86, 2011 $5.51); the Q4 2011 release's adjusted 2010 and 2011 are on the earlier basis, so GAAP stands for every
# year until a filing prints the year excluding only its one-offs on the new basis (the PG and UNP rule)
Q_RECAST = quote(RECAST8K, "The change to the deferral method of accounting for ITCs resulted in a decrease in previously reported net income")
V.append(vintage(2011, "SE37", (RECAST[3], RECAST[5]), None, D[2011][1], {}, ("Utilities", "Energy-related businesses"),
                 NOTE_GAAP + f"; the 8-K of 2012-05-11 restates 2008-2011 for the deferral method of accounting for investment tax "
                 f"credits ('{Q_RECAST}'), so the Q4 2011 release's adjusted 2010 and 2011 (on the flow-through basis) leave the history "
                 "and both years are GAAP on the new basis ($2.86, $5.51) until a filing prints them excluding only their one-offs (the PG "
                 "and UNP rule)", recast=True))
V[-1]["vintage_note"] = "the FY2011 10-K's Items 1, 2, 6, 7, 8 and 15 as the 8-K of 2012-05-11 updates them (a vintage of its own: the MSFT recast rule)"
# FY2012 (2013-02-27): 2003-2012; 2011 and 2012 at the Q4 2012 release's adjusted EPS (2010 stays GAAP: no adjusted 2010 on the new basis)
p40 = rp["SE40"]
a40, ra40, _ = row(p40, "Sempra Energy Adjusted Earnings", anchor=r"^Table A \(Continued\)", after=r"^Diluted earnings per common share:")
assert a40 == [1.08, 1.18, 4.35, 4.36], a40
Q_12ADJ = quote(p40, "Excluding the net write-down in 2012 and gain in 2011, Sempra Energy’s adjusted earnings were $1.07 billion, or $4.35 "
                "per diluted share, in 2012, compared with $1.05 billion, or $4.36 per diluted share, in 2011.")
V.append(vintage(2012, "SE41", (D[2012][0], D[2012][0]), None, D[2012][1], {2012: (4.35, "SE40", ra40), 2011: (4.36, "SE40", ra40)},
                 ("Utilities", "Energy-related businesses"),
                 NOTE_GAAP + f"; 2011 $4.36 and 2012 $4.35 are the Q4 2012 release's adjusted EPS (GAAP $5.51 and $3.48): '{Q_12ADJ}'; "
                 "2010 stays GAAP ($2.86), as no filing prints it excluding only its one-offs on the deferral basis"))
assert [v["eps_normalized"]["2010"] for v in V[1:]] == [2.98, 3.93, 2.86, 2.86]
assert [v["eps_normalized"]["2011"] for v in V[2:]] == [4.47, 5.51, 4.36]
assert V[0]["eps_normalized"]["2008"] == 4.43 and V[3]["eps_normalized"]["2008"] == 4.40
for v_ in V:
    assert min(int(y) for y in v_["eps_normalized"]) == int(v_["fy_label"][2:]) + 2000 - 9
# the one-off tests on the years kept at GAAP (the AAPL FY2002 test and its mirror): none is met
ONE_OFF = {"2009": "the $64 million Liberty Gas Storage write-off against $1,119 million of earnings",
           "2010": "the $96 million litigation charge and the $139 million RBS Sempra Commodities write-down ($235 million) against $739 "
                   "million ($709 million on the deferral basis)",
           "2011": "the $277 million remeasurement gain against $1,054 million of earnings without it (on the deferral basis; $1,080 million "
                   "on the flow-through basis)",
           "2012": "the $214 million net Rockies Express write-down against $859 million"}

# ── the prints: each 8-K exhibit 99.1's Table A (statements of operations) and Table D (segment earnings), the quarter's own
# three-month columns; the adjusted EPS (and the California utilities' adjusted earnings) where the release states both quarters ──
PRINTS = []
TA, TD = r"^Table A$", r"^Table D$"
PTI_Q = (r"(Income|\(?Losses\) income|Income \(losses\)) before income taxes and equity earnings( \(losses\))? of certain unconsolidated "
         r"subsidiaries|unconsolidated subsidiaries|of certain unconsolidated subsidiaries")
ADJ = {  # sid -> (eps_adj, eps_adj_prior, how)
    "SE26": (0.81, 1.29, "text"), "SE32": (0.97, 0.89, "row2011"), "SE33": None, "SE34": None, "SE38": None, "SE39": None,
    "SE40": None, "SE43": None, "SE44": None,
}
ADJ_QUOTE = {
    "SE26": "Excluding the $96 million energy-crisis litigation charge, Sempra Energy had earnings of $202 million, or $0.81 per diluted share, in the first quarter 2010.",
    "SE32": "Excluding this gain, Sempra Energy’s diluted earnings per share in the second quarter 2011 increased approximately 9 percent to $0.97 over second-quarter 2010 earnings per share of $0.89.",
}
for sid, acc, qtr, fy, qn, rel, nxt in REL:
    p = rp[sid]
    ur, rur, _ = row(p, UTIL_LINE, anchor=TA)
    gl, rgl, _ = row(p, GLOBAL_LINE, anchor=TA)
    rev, rrev, _ = row(p, REVR, anchor=TA)
    assert abs(ur[0] + gl[0] - rev[0]) < 0.5 and abs(ur[1] + gl[1] - rev[1]) < 0.5, (qtr, "revenue lines")
    pti, rpti, _ = row(p, PTI_Q, anchor=TA)
    dv, rdv, _ = row(p, "Dividends declared per share of common stock", anchor=TA)
    eg, reg, _ = row(p, "Diluted earnings per common share", anchor=TA)
    sh, rsh, _ = row(p, r"Weighted-average number of shares outstanding, diluted \(thousands\)", anchor=TA)
    sd, rsd, _ = row(p, "San Diego Gas & Electric", anchor=TD)
    sc, rsc, _ = row(p, "Southern California Gas", anchor=TD)
    u_q, u_q0 = sd[0] + sc[0], sd[1] + sc[1]
    raw = {"rev_m": rev[0], "rev_prior_m": rev[1], "urev_m": ur[0], "urev_prior_m": ur[1], "pti_m": pti[0], "pti_prior_m": pti[1],
           "util_m": u_q, "util_prior_m": u_q0, "sdge_m": sd[0], "socalgas_m": sc[0], "eps_q": eg[0], "eps_q_prior": eg[1],
           "dil_sh_m": round(sh[0] / 1000, 3), "dividend_q": round(dv[0], 3)}
    rows_ = {"utility_revenue": rur, "revenues": rrev, "pretax": rpti, "shares": rsh, "dividend": rdv, "eps": reg, "sdge": rsd,
             "socalgas": rsc}
    adj_txt = ""
    if sid in ADJ:
        if sid in ADJ_QUOTE:
            ea, ea0, _ = ADJ[sid]
            q_ = quote(p, ADJ_QUOTE[sid])
            if sid == "SE32":
                r2, rr2, _ = row(p, "Sempra Energy Earnings Excluding Gain and Litigation Settlement Charge", anchor=r"^RECONCILIATION OF SEMPRA ENERGY",
                                 after=r"^Diluted earnings per common share:")
                assert r2[:2] == [ea, ea0], r2
                rows_["eps_adj"] = rr2
            adj_txt = f"; the release: '{q_}'"
        else:
            r2, rr2, _ = row(p, "Sempra Energy Adjusted Earnings", anchor=r"^Table A \(Continued\)", after=r"^Diluted earnings per common share:")
            ea, ea0 = r2[0], r2[1]
            rows_["eps_adj"] = rr2
        raw["eps_adj"], raw["eps_adj_prior"] = ea, ea0
    if sid == "SE43":
        a_, ra_, _ = row(p, "SDG&E Adjusted Earnings", anchor=r"^Table A \(Continued\)")
        b_, rb_, _ = row(p, "SoCalGas Adjusted Earnings", anchor=r"^Table A \(Continued\)")
        raw["util_adj_m"], raw["util_adj_prior_m"] = a_[0] + b_[0], a_[1] + b_[1]
        rows_["sdge_adj"], rows_["socalgas_adj"] = ra_, rb_
    ptm, ptm0 = mg(pti[0], rev[0]), mg(pti[1], rev[1])
    usd = lambda x: f"${x:.2f}" if x >= 0 else f"$({-x:.2f})"
    m = lambda x: f"${x:,.0f}M" if x >= 0 else f"$({-x:,.0f})M"
    e1, e0 = raw.get("eps_adj", eg[0]), raw.get("eps_adj_prior", eg[1])
    u1, u0 = raw.get("util_adj_m", u_q), raw.get("util_adj_prior_m", u_q0)
    ulabel = "Sempra Utilities" if ur is not None and rur.startswith("Sempra") else "Utilities"
    pr = {
        "quarter": qtr, "fy": fy, "q": qn, "published": SOURCES[sid]["published"], "source": sid, "release": rel,
        "release_time": SOURCES[sid]["filed"], "raw": raw, "rows": rows_,
        "sales_b": round(rev[0] / 1000, 3), "sales_pct": g1(rev[1], rev[0]),
        "util_pct": g1(u0, u1), "urev_pct": g1(ur[1], ur[0]),
        "ptm": ptm, "ptm_bp": round((ptm - ptm0) * 100, 1),
        "eps_q": e1, "eps_q_prior": e0, "eps_pct": g1(e0, e1), "diluted_shares_m": round(sh[0] / 1000, 3),
        "shares_note": "diluted, the quarter's weighted average",
        "sales_note": f"total revenues {m(rev[0])} vs {m(rev[1])} a year earlier",
        "util_note": (f"SDG&E's and SoCalGas's adjusted earnings (the release's reconciliation, without the SONGS charge and the rate case's "
                      f"retroactive benefits) {m(u1)} vs {m(u0)}; as reported {m(u_q)} vs {m(u_q0)}" if "util_adj_m" in raw else
                      f"the California utilities' net income (SDG&E {m(sd[0])}, SoCalGas {m(sc[0])}) {m(u_q)} vs {m(u_q0)}"),
        "urev_note": f"{ulabel} revenues (Table A's first revenue row) {m(ur[0])} vs {m(ur[1])}",
        "margin_note": f"income before income taxes {m(pti[0])} ({ptm:.2f}% of revenues) vs {m(pti[1])} ({ptm0:.2f}%)",
        "eps_note": (f"the company's adjusted diluted EPS {usd(e1)} vs {usd(e0)} (GAAP {usd(eg[0])} vs {usd(eg[1])}){adj_txt}"
                     if "eps_adj" in raw else f"diluted {usd(eg[0])} vs {usd(eg[1])} (as reported)"),
        "div_note": f"dividends declared {usd(raw['dividend_q'])} a share in the quarter",
        "next_print": nxt, "source_title": f"Sempra Energy {qtr} results (8-K exhibit 99.1)"}
    PRINTS.append(pr)
EXP_ADJ = {"Q1 2010": (0.81, 1.29), "Q2 2011": (0.97, 0.89), "Q3 2011": (1.22, 1.09), "Q4 2011": (1.21, 1.15), "Q2 2012": (0.98, 0.94),
           "Q3 2012": (1.33, 1.20), "Q4 2012": (1.08, 1.18), "Q2 2013": (1.04, 0.98), "Q3 2013": (1.19, 1.33)}
for p_ in PRINTS:
    if p_["quarter"] in EXP_ADJ:
        assert (p_["eps_q"], p_["eps_q_prior"]) == EXP_ADJ[p_["quarter"]], (p_["quarter"], p_["eps_q"], p_["eps_q_prior"])

# ── EPS guides: the latest earnings-per-share range for the year as each filing states it; a range excluding a listed one-off is the
# company's figure (the ACN rule), its GAAP range shown in the quote ──
G = []


def guide(fy, sid, doc, rng, q_, note=None):
    g = {"fy": fy, "published": SOURCES[sid]["published"], "source": sid, "doc": doc, "eps_guide": rng, "quote": quote(rp[sid], q_)}
    if note:
        g["note"] = note
    G.append(g)


guide(2010, "SE23", "Q4 2009 release", [4.25, 4.50], "Sempra Energy today confirmed a 2010 earnings-per-share outlook of $4.25 to $4.50.")
guide(2010, "SE25", "8-K of 2010-04-28", [3.15, 3.40], "Assuming continued break-even performance at RBS Sempra Commodities and the $96 "
      "million after-tax litigation reserve, Sempra Energy now expects overall earnings per share of $3.15 to $3.40 in 2010.",
      "overall earnings per share, the litigation reserve in and the commodities joint venture assumed at break-even (GAAP); the 'core "
      "businesses' $3.50 to $3.75 a component, display only")
guide(2010, "SE26", "Q1 2010 release", [3.15, 3.40], "Assuming break-even performance at RBS Sempra Commodities and the $96 million "
      "after-tax litigation charge, Sempra Energy now expects earnings per share of $3.15 to $3.40 in 2010, compared with previous "
      "per-share guidance of $4.25 to $4.50.")
guide(2011, "SE29", "Q4 2010 release", [4.00, 4.30], "Sempra Energy today reaffirmed its 2011 earnings-per-share outlook range of $4.00 to $4.30.")
guide(2011, "SE32", "Q2 2011 release", [4.00, 4.30], "Sempra Energy today reaffirmed its 2011 earnings-per-share guidance of $4 to $4.30, "
      "excluding the $1.15 related to the company’s acquisition of controlling interests in the Chile and Peru utilities (earnings-per-share "
      "guidance of $5.15 to $5.45, on a GAAP basis).", "excluding the remeasurement gain, a listed one-off (the ACN rule)")
guide(2011, "SE33", "Q3 2011 release", [4.00, 4.30], "Sempra Energy today reaffirmed its earnings-per-share guidance for 2011 of $4 to $4.30, "
      "excluding the gain related to the South American utility acquisitions in the second quarter 2011. On a GAAP basis, the company’s "
      "earnings-per-share guidance for 2011 is $5.14 to $5.44.", "excluding the remeasurement gain, a listed one-off (the ACN rule)")
guide(2012, "SE34", "Q4 2011 release", [4.00, 4.30], "Reflecting the impact of this accounting change, Sempra Energy today announced a new "
      "2012 earnings-per-share guidance range of $4.00 to $4.30.", "on the deferral method for investment tax credits")
guide(2012, "SE36", "Q1 2012 release", [4.00, 4.30], "“Our solid first-quarter results put us on track to meet our 2012 earnings-per-share "
      "guidance range of $4 to $4.30,” said Debra L. Reed, chief executive officer of Sempra Energy.")
guide(2012, "SE38", "Q2 2012 release", [4.00, 4.30], "Sempra Energy today reaffirmed its earnings-per-share guidance for 2012 of $4 to $4.30, "
      "excluding the Rockies Express Pipeline charge (a $0.73-per-share negative impact) and the tax benefit at the parent company (a "
      "$0.19-per-share positive impact). On a GAAP basis, Sempra Energy’s 2012 earnings-per-share guidance is $3.46 to $3.76.",
      "excluding the Rockies Express write-down and the life-insurance tax benefit, listed one-offs (the ACN rule)")
guide(2012, "SE39", "Q3 2012 release", [4.00, 4.30], "Sempra Energy today said it expects to meet its 2012 earnings-per-share guidance of $4 to "
      "$4.30, excluding the charges related to the Rockies Express Pipeline (a $0.98-per-share year-to-date negative impact) and a "
      "second-quarter deferred tax benefit at the parent company related to life-insurance contracts (a $0.19-per-share year-to-date "
      "positive impact).", "excluding the Rockies Express write-downs and the life-insurance tax benefit, listed one-offs (the ACN rule); "
      "GAAP $3.21 to $3.51")
guide(2013, "SE40", "Q4 2012 release", [4.30, 4.80], "Sempra Energy today announced an earnings-per-share guidance range for 2013 of $4.30 to "
      "$4.80, which includes recording the anticipated 2012 impact of the final decision in SDG&E’s and SoCalGas’ General Rate Cases "
      "(expected in the first half of 2013) and approximately $0.30 per share in higher tax expense from repatriation of dividends from "
      "international operations.")
guide(2013, "SE43", "Q2 2013 release", [4.30, 4.60], "Today, the company said its updated 2013 guidance of $4.30 to $4.60 continues to "
      "include the $0.31-per-share benefit for the retroactive impacts from the General Rate Case, but excludes the $0.48-per-share charge "
      "related to the announced closure of SONGS.", "excluding the SONGS charge, a listed one-off (the ACN rule); the rate case's retroactive "
      "benefit stays in, as no range without it is published")
# the Q3 2012 release's GAAP range, kept in its quote's own sentence (asserted present)
quote(rp["SE39"], "On a GAAP basis, the company’s earnings-per-share guidance for 2012 is $3.21 to $3.51.")

# a range stated to leave out a business's own results (the D 2008 encoding): from this filing the year's range gives no field
BASIS = [{"fy": 2010, "published": SOURCES["SE28"]["published"], "source": "SE28", "doc": "Q3 2010 release",
          "quote": quote(rp["SE28"], "Sempra Energy today reaffirmed its prior earnings-per-share guidance for 2010 of $3.15 to $3.40, excluding "
                         "Sempra Commodities."),
          "what": "Sempra Commodities' own results",
          "note": ("the Q3 2010 release states the 2010 range 'excluding Sempra Commodities' (the commodities joint venture, accounted for by "
                   "the equity method and kept in continuing operations while it is sold): the range leaves out a business's own results, "
                   "so it is not the company's figure excluding only one-offs (the D and ETR reading) and no GAAP range is published; the "
                   "last full year's EPS stands (the rollover rule)")}]
# words after a range (no field: the last numeric range stands)
GUIDE_WORDS = [
    (2013, "SE42", "If, however, the terms of the General Rate Case draft decision are adopted in the final decision, the company would expect earnings to be at the low end of the current per-share guidance range for 2013 of $4.30 to $4.80."),
    (2013, "SE44", "Today, Sempra Energy affirmed that it still expects annual earnings to be within the company’s existing earnings-per-share guidance range for 2013 of $4.30 to $4.60."),
]
GW = [{"fy": fy_, "published": SOURCES[s]["published"], "source": s, "quote": quote(rp[s], q_)} for fy_, s, q_ in GUIDE_WORDS]

# ── dividends: each print's 'Dividends declared per share of common stock' for the quarter, but for the Q4 releases that state the
# board's raised rate ──
RAISE = {
    "SE29": (0.48, "Earlier this week, Sempra Energy announced a 23-percent increase in the dividend on shares of the company’s common stock "
                   "to $1.92 per share, on an annualized basis, from $1.56 per share."),
    "SE34": (0.60, "Also this morning, Sempra Energy announced that the company’s board of directors has approved a 25-percent increase in the "
                   "quarterly dividend on shares of the company’s common stock to $0.60 per share, or $2.40 per share on an annualized basis, "
                   "from $0.48 per share, or $1.92 per share on an annualized basis."),
    "SE40": (0.63, "Last week, Sempra Energy’s board of directors approved a 5-percent increase in the dividend to $2.52 per share from $2.40 "
                   "per share, on an annualized basis."),
}
DIV = []
for p_ in PRINTS:
    s = p_["source"]
    if s in RAISE:
        q_, sent = RAISE[s]
        note = f"${q_:.2f} a quarter, ${q_ * 4:.2f} a year: the {p_['quarter']} release: '{quote(rp[s], sent)}'"
    else:
        q_ = p_["raw"]["dividend_q"]
        note = f"${q_:.2f} a quarter, ${q_ * 4:.2f} a year: the {p_['quarter']} release's 'Dividends declared per share of common stock' for the quarter"
    DIV.append({"published": p_["published"], "quarterly": q_, "source": s, "note": note})
assert [d["quarterly"] for d in DIV] == [0.39] * 4 + [0.48] * 4 + [0.60] * 4 + [0.63] * 4, [d["quarterly"] for d in DIV]

# ── the sheet ──
f["sources"].update(SOURCES)
f["history_vintages"] += V
f["prints"] += PRINTS
f["eps_guides"] += G
f["guide_words"] += GW
f["dividends"] += DIV
f["basis_statements"] = BASIS
f["one_off_tests"] = ONE_OFF
f["_doc"] = old["_doc"].replace("(2008-2009)", "(2008-2009) and gen_sre_1013.py (2010-2013)")
for k in old:                                         # every earlier fact unchanged
    if isinstance(old[k], list):
        assert f[k][:len(old[k])] == old[k], k
    elif isinstance(old[k], dict):
        assert all(f[k][x] == old[k][x] for x in old[k]), k
out = A.out or os.path.join(REPO, "retro", "facts", "SRE.json")
with open(out, "w", encoding="utf-8") as fh:
    json.dump(f, fh, ensure_ascii=False, indent=1)
    fh.write("\n")
ck = A.checklist or os.path.join(SP, "checklist_sre_1013.json")
with open(ck, "w", encoding="utf-8") as fh:
    json.dump(CHECK, fh, ensure_ascii=False, indent=1)
for v in V:
    print(v["fy_label"], v["published"], {y: v["eps_normalized"][y] for y in sorted(v["eps_normalized"])[-4:]})
for p_ in PRINTS:
    print(p_["quarter"], p_["published"], p_["sales_pct"], p_["util_pct"], p_["urev_pct"], p_["ptm_bp"], p_["eps_q"], p_["eps_q_prior"], p_["eps_pct"])
print(f"wrote {out}: {len(SOURCES)} new sources, {len(V)} vintages, {len(PRINTS)} prints, {len(G)} guides; "
      f"checklist {ck} ({sum(len(s) for s in CHECK.values())} strings)")
