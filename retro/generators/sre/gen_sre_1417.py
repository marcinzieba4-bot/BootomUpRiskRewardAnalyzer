#!/usr/bin/env python3
"""Extend retro/facts/SRE.json with 2014-2017 (filings accepted 2014-01-01 to 2017-12-31), asserting that every earlier fact is
unchanged. Same discipline as gen_sre.py and gen_sre_1013.py: each raw figure is read from its own labelled row of a named table (the
row text is kept in the fact and written to the verbatim checklist), every rate, margin and change is computed, and every quote is
asserted present in its own filing word for word. Only filings accepted on or before 2017-12-31 are read. The downloads (keep them
outside the repo, e.g. the session scratchpad), beside the ones gen_sre.py and gen_sre_1013.py list:

    python3 retro/tools/edgar.py index 1032208 <dir>
    python3 retro/tools/edgar.py fetch 1032208 <dir> --from 2013-10-01 --to 2017-12-31 --forms 8-K 8-K/A 10-K 10-K/A

    python3 -I retro/generators/sre/gen_sre_1417.py --filings <dir> [--facts-in <2008-2013 sheet>] [--out retro/facts/SRE.json]
    python3 -I retro/tools/verbatim.py <dir>/checklist_sre_1417.json

--facts-in is the 2008-2013 sheet gen_sre_1013.py writes (default: retro/facts/SRE.json, which must then hold 2008-2013 only). What
the batch reads and decides is in retro/README.md, "SRE 2014-2017". Later ranges append the same way (a gen_sre_1821.py reading this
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
START, CUT = "2014-01-01", "2017-12-31"
CIK = 1032208
ROWS = {r[3]: r for r in json.load(open(os.path.join(SP, "allrows.json")))}
chart = retro_tool.chart("SRE")
off = chart["meta"]["gmtoffset"]
TDAYS = sorted({dt.datetime.fromtimestamp(t + off, dt.timezone.utc).date().isoformat()
                for t, c in zip(chart["timestamp"], chart["indicators"]["quote"][0]["close"]) if c is not None})
old = json.load(open(A.facts_in or os.path.join(REPO, "retro", "facts", "SRE.json"), encoding="utf-8"))
assert all(s["published"] <= "2013-12-31" for s in old["sources"].values()), "--facts-in must be the 2008-2013 sheet"
f = copy.deepcopy(old)
CHECK = {}
TEXT = {}
norm = lambda s: re.sub(r"\s+", " ", s).strip()


def path(acc, pat):
    hits = [h for h in glob.glob(os.path.join(SP, "*", acc, "*.rows.txt")) if re.search(pat, os.path.basename(h))]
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


def row(p, label, anchor=None, after=None, n=None, start=0, nth=1, lenient=False, need=True, ncols=None):
    """The nth row of a converted HTML filing whose label matches `label` (a regex on the first cell), at or after the first line
    matching `anchor` (and then `after`), whose other cells are numbers (footnote cells such as '(2)' dropped; with `lenient`, the
    cells up to the first that is not a number); returns (numbers, the row's text, its line index). The row goes to the checklist.
    With need=False, a missing row returns None. With `ncols`, a row with exactly that many value cells keeps a '(1)' cell as a value
    (a loss of $1 million in Table D) rather than a footnote."""
    ls = lines(p)
    i = start
    for a in [x for x in (anchor, after) if x]:
        i = next(k for k in range(i, len(ls)) if re.search(a, ls[k]))
    seen = 0
    for k in range(i, len(ls)):
        cells = cells_of(ls[k])
        rest = [c for c in cells[1:] if c]
        if ncols:          # a footnote marker follows a value: drop the markers after the first cell until the columns are left
            while len(rest) > ncols and any(FOOT.match(c) for c in rest[1:]):
                j = next(j for j in range(1, len(rest)) if FOOT.match(rest[j]))
                rest = rest[:j] + rest[j + 1:]
        else:
            rest = [c for c in rest if not FOOT.match(c)]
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
    if not need:
        return None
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
    ("SE45", "0000086521-14-000007", "Q4 2013", 2013, 4, "Feb 27", "Q1 print (early May)"),
    ("SE47", "0000086521-14-000021", "Q1 2014", 2014, 1, "May 2", "Q2 print (early August)"),
    ("SE48", "0000086521-14-000034", "Q2 2014", 2014, 2, "Aug 7", "Q3 print (early November)"),
    ("SE49", "0000086521-14-000050", "Q3 2014", 2014, 3, "Nov 4", "Q4 print (late February)"),
    ("SE50", "0000086521-15-000006", "Q4 2014", 2014, 4, "Feb 26", "Q1 print (early May)"),
    ("SE52", "0000086521-15-000019", "Q1 2015", 2015, 1, "May 5", "Q2 print (early August)"),
    ("SE53", "0000086521-15-000041", "Q2 2015", 2015, 2, "Aug 4", "Q3 print (early November)"),
    ("SE54", "0000086521-15-000063", "Q3 2015", 2015, 3, "Nov 3", "Q4 print (late February)"),
    ("SE55", "0000086521-16-000086", "Q4 2015", 2015, 4, "Feb 26", "Q1 print (early May)"),
    ("SE57", "0000086521-16-000096", "Q1 2016", 2016, 1, "May 4", "Q2 print (early August)"),
    ("SE58", "0000086521-16-000118", "Q2 2016", 2016, 2, "Aug 4", "Q3 print (early November)"),
    ("SE59", "0000086521-16-000141", "Q3 2016", 2016, 3, "Nov 2", "Q4 print (late February)"),
    ("SE60", "0000086521-17-000014", "Q4 2016", 2016, 4, "Feb 28", "Q1 print (early May)"),
    ("SE62", "0000086521-17-000029", "Q1 2017", 2017, 1, "May 9", "Q2 print (early August)"),
    ("SE63", "0000086521-17-000051", "Q2 2017", 2017, 2, "Aug 4", "Q3 print (early November)"),
    ("SE64", "0000086521-17-000077", "Q3 2017", 2017, 3, "Oct 30", "Q4 print (late February)"),
]
GUIDE_SIDS = {"SE45", "SE47", "SE50", "SE52", "SE53", "SE54", "SE55", "SE57", "SE58", "SE59", "SE60", "SE62", "SE63"}
for sid, acc, qtr, *_ in REL:
    src(sid, acc, f"Sempra Energy {qtr} results (8-K exhibit 99.1)", f"the {qtr} print" + (" and its EPS guidance" if sid in GUIDE_SIDS else ""))
src("SE46", "0000086521-14-000011", "Sempra Energy FY2013 10-K (combined with its subsidiary registrants; annual report, exhibit 13)",
    "history vintage FY2013; the 'why'")
src("SE51", "0000086521-15-000011", "Sempra Energy FY2014 10-K (combined with its subsidiary registrants; annual report, exhibit 13)",
    "history vintage FY2014; the 'why'")
src("SE56", "0000086521-16-000091", "Sempra Energy FY2015 10-K (combined with its subsidiary registrants; annual report, exhibit 13.1)",
    "history vintage FY2015; the 'why'")
src("SE61", "0000086521-17-000017", "Sempra Energy FY2016 10-K (combined with its subsidiary registrants; annual report, exhibit 13.1)",
    "history vintage FY2016; the 'why'")
for s in SOURCES.values():
    assert s["published"] >= START

EX991 = r"^EX-99(\.1)?__(ex|exhibit)99_?1"
rp = {sid: path(acc, EX991) for sid, acc, *_ in REL}
D = {
    2013: (path("0000086521-14-000011", r"^EX-13__"), path("0000086521-14-000011", r"^10-K__")),
    2014: (path("0000086521-15-000011", r"^EX-13__"), path("0000086521-15-000011", r"^10-K__")),
    2015: (path("0000086521-16-000091", r"^EX-13__"), path("0000086521-16-000091", r"^10-K__")),
    2016: (path("0000086521-17-000017", r"^EX-13\.1__"), path("0000086521-17-000017", r"^10-K__")),
}

# ── the history vintages: the ten fiscal years to the latest one; each year from the latest filing that reports it ──────────────────
FY_SUM = r"^F ?IVE-YEAR SUMMARY OF SELECTED FINANCIAL DATA (FOR|–) SEMPRA ENERGY"
ST = r"^CONSOLIDATED STATEMENTS OF OPERATIONS"
CFS = r"^(STATEMENTS OF CONSOLIDATED|CONSOLIDATED STATEMENTS OF) CASH FLOWS"
PTI = (r"(Income|\(Loss\) income|Income \(loss\)) before income taxes and equity (\(losses\) )?earnings( \(losses\))? of certain "
       r"unconsolidated subsidiaries|of certain unconsolidated subsidiaries")     # the label wraps onto a second line in some years
REVR = r"Total revenues"
UTIL_LINE = r"(Sempra )?Uti ?lities"
GLOBAL_LINE = r"Energy-related businesses"
prev = old["history_vintages"][-1]
assert prev["fy_label"] == "FY12"
# the carried years: (value, source, row) from the latest earlier vintage
YR = {int(y): {"eps": (prev["eps_normalized"][y], prev["eps_sources"][y], prev["eps_rows"][y]),
               "rev": (prev["revenue_usd_b"][y] * 1000, prev["revenue_sources"][y], f"the FY2012 vintage's {y} revenues"),
               "sh": (prev["diluted_shares_m"][y] * 1000, prev["shares_sources"][y], f"the FY2012 vintage's {y} diluted shares")}
      for y in prev["eps_normalized"]}
WHY_HOLD = {
    2013: "Sempra Energy is a Fortune 500 energy-services holding company whose operating units develop energy infrastructure, operate utilities and provide related services to their customers.",
    2014: "Sempra Energy is a Fortune 500 energy-services holding company whose operating units invest in, develop and operate energy infrastructure, and provide gas and electricity services to their customers in North and South America.",
    2015: "Sempra Energy is a Fortune 500 energy-services holding company whose operating units invest in, develop and operate energy infrastructure, and provide gas and electricity services to their customers in North and South America.",
    2016: "Sempra Energy is a Fortune 500 energy-services holding company whose operating units invest in, develop and operate energy infrastructure, and provide gas and electricity services to their customers in North and South America.",
}
WHY_RISK = ("Sempra Energy’s cash flows, ability to pay dividends and ability to meet its debt obligations largely depend on the performance "
            "of its subsidiaries and the ability to utilize the cash flows from those subsidiaries.")
GHG = "The electric and natural gas industries are subject to increasingly stringent air-quality and greenhouse gas standards"
LISTING = "Our common stock is traded on the New York Stock Exchange."
BL = {fy: ("an energy services holding company: San Diego Gas & Electric and Southern California Gas (regulated California utilities), "
           "Sempra International (South American utilities, Mexico) and Sempra U.S. Gas & Power (renewables, natural gas, LNG)")
      for fy in (2013, 2014, 2015)}
BL[2016] = ("an energy services holding company: the Sempra Utilities (San Diego Gas & Electric, Southern California Gas, the South American "
            "utilities) and its infrastructure businesses (Sempra Mexico, Sempra LNG & Midstream, Sempra Renewables)")
# the theme words a vintage's 10-K and annual report must not contain before a reading is encoded for them
NO_WORDS = ("cyclical", "cloud", "e-commerce", "ecommerce", "streaming", "proved reserves", "refinery", "refineries")


def vintage(fy, sid, p, rk, over, label, note):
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
    sh, rsh, _ = row(st_p, r"Weighted-average number of shares outstanding, diluted \(thousands\)", anchor=ST)
    ocf, rocf, _ = row(st_p, "Net cash provided by operating activities", anchor=CFS)
    capex, rcapex, _ = row(st_p, "Expenditures for property, plant and equipment", anchor=CFS)
    divp, rdivp, _ = row(st_p, "Common dividends paid", anchor=CFS)
    rep = row(st_p, "Repurchases of common stock", anchor=CFS, need=False)
    rep, rrep = (rep[0], rep[1]) if rep else ([0.0], "no 'Repurchases of common stock' row in the statement of cash flows")
    assert trev[0] == rev5[0] and abs(ut[0] + gl[0] - trev[0]) < 0.5, (fy, "the statement's revenue equals the summary's and its lines")
    hold = quote(p[0], WHY_HOLD[fy])
    risk = quote(rk, WHY_RISK)
    quote(sum_p, LISTING)
    ghg = quote(rk, GHG)
    text = (joined(sum_p) + " " + joined(rk)).lower()
    for w in NO_WORDS:
        assert w not in text, (fy, w, "read the word first")
    reads = {"CLOUD": f"no Sempra Energy 10-K or annual report of FY2009-FY{fy} contains the word cloud",
             "ECOMMERCE": f"the FY{fy} 10-K and annual report do not contain the words e-commerce or streaming",
             "STREAMING": f"the FY{fy} 10-K and annual report do not contain the words e-commerce or streaming",
             "ENERGY_TRANSITION": (f"Sempra Energy holds no oil, gas or coal reserves and no refinery (the FY{fy} 10-K and annual report "
                                   "name none: its businesses deliver, store, transport, liquefy and generate with natural gas and "
                                   f"renewables), so the scope's stranded reserves and refining do not reach it; the 10-K's '{ghg}' is "
                                   "a regulation risk of its utilities, not a reserve it holds")}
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
         "why": (f"'{hold}' '{risk}' (the FY{fy} 10-K's own words; no Sempra Energy 10-K or annual report of FY2006-FY{fy} uses the word "
                 "cyclical, so DURABLE, the MU, SO, NEE, EIX and PCG rule)"),
         "listing_quote": LISTING,
         "theme_quotes": {"CLOUD_absent": reads["CLOUD"]},
         "theme_reads": reads,
         "rows": [rcont, rrev5, rut, rgl, rtrev, rpti, rtax, rsh, rocf, rcapex, rdivp, rrep]}
    YR.clear()
    YR.update({y: ys[y] for y in ys})
    return v


NOTE = ("diluted EPS from continuing operations before extraordinary items and the cumulative effect of accounting changes (Sempra "
        "Energy's own five-year summary line), GAAP, each year from the latest filing that reports it, where no filing on the vintage's "
        "basis prints the year excluding only its listed one-offs; the company's adjusted EPS where one does (the ACN rule)")
ADJ_ROW = (r"Sempra Energy Adjusted Earnings", r"^Table A \(Continued\)", r"^Diluted earnings per common share:")
V = []
# FY2013 (2014-02-28): 2004-2013; 2013 at the Q4 2013 release's adjusted EPS (without the SONGS plant closure loss and the 2012
# retroactive rate case benefit, both listed one-offs), 2012 from the same table, 2011 from the Q4 2012 release; 2010 GAAP ($2.86)
p45 = rp["SE45"]
a45, ra45, _ = row(p45, *ADJ_ROW[:1], anchor=ADJ_ROW[1], after=ADJ_ROW[2])
assert a45 == [1.13, 1.08, 4.18, 4.35], a45
Q_13ADJ = quote(p45, "Sempra Energy Adjusted Earnings and Adjusted Earnings Per Share excluding 1) in the year ended December 31, 2013, a $119 "
                "million loss from plant closure resulting from the early retirement of the San Onofre Nuclear Generating Station (SONGS) and $77 "
                "million retroactive impacts of the 2012 GRC for the full-year 2012")
c11 = YR[2011]["eps"]
assert c11[:2] == (4.36, "SE40"), c11
V.append(vintage(2013, "SE46", (D[2013][0], D[2013][0]), D[2013][1], {2013: (4.18, "SE45", ra45), 2012: (4.35, "SE45", ra45), 2011: c11},
                 ("Utilities", "Energy-related businesses"),
                 NOTE + f"; 2013 $4.18 and 2012 $4.35 are the Q4 2013 release's adjusted EPS (GAAP $4.01 and $3.48): '{Q_13ADJ}'; 2011 "
                 "$4.36 from the Q4 2012 release; 2010 stays GAAP ($2.86)"))
# FY2014 (2015-02-27): 2005-2014; 2014 and 2013 at the Q4 2014 release's adjusted EPS (without the SONGS plant closure adjustments
# and, in 2013, the retroactive rate case benefit)
p50 = rp["SE50"]
a50, ra50, _ = row(p50, *ADJ_ROW[:1], anchor=ADJ_ROW[1], after=ADJ_ROW[2])
assert a50 == [1.23, 1.13, 4.71, 4.18], a50
Q_14ADJ = quote(p50, "Excluding the SONGS charges in 2014 and 2013 and the retroactive earnings from the rate case in 2013, Sempra Energy’s "
                "adjusted earnings in 2014 were $1.18 billion, or $4.71 per diluted share, up from adjusted earnings of $1.04 billion, or "
                "$4.18 per diluted share, in 2013.")
V.append(vintage(2014, "SE51", (D[2014][0], D[2014][0]), D[2014][1], {2014: (4.71, "SE50", ra50), 2013: (4.18, "SE50", ra50),
                                                     2012: (4.35, "SE45", ra45), 2011: c11},
                 ("Utilities", "Energy-related businesses"),
                 NOTE + f"; 2014 $4.71 and 2013 $4.18 are the Q4 2014 release's adjusted EPS (GAAP $4.63 and $4.01): '{Q_14ADJ}'; 2012 "
                 "$4.35 from the Q4 2013 release, 2011 $4.36 from the Q4 2012 release; 2010 stays GAAP ($2.86)"))
# FY2015 (2016-02-26): 2006-2015; 2015 GAAP: the Q4 2015 release's adjusted $5.21 also removes the LNG liquefaction development
# expenses, business development costs that recur (the VMC reading), so it is not the year excluding only one-offs
p55 = rp["SE55"]
a55, ra55, _ = row(p55, *ADJ_ROW[:1], anchor=ADJ_ROW[1], after=ADJ_ROW[2])
assert a55 == [1.47, 1.23, 5.21, 4.71], a55
Q_15ADJ = quote(p55, "Sempra Energy’s 2015 results included: a $36 million after-tax gain on the sale of the second block of Sempra U.S. Gas & "
                "Power’s Mesquite power facility; a benefit of $15 million after tax for San Diego Gas & Electric (SDG&E), due to a reduction "
                "in the loss related to the San Onofre Nuclear Generating Station (SONGS); and $10 million after tax in liquefied natural gas "
                "(LNG) liquefaction development expenses.")
V.append(vintage(2015, "SE56", (D[2015][0], D[2015][0]), D[2015][1], {2014: (4.71, "SE55", ra55), 2013: (4.18, "SE50", ra50),
                                                     2012: (4.35, "SE45", ra45), 2011: c11},
                 ("Utilities", "Energy-related businesses"),
                 NOTE + f"; 2015 at GAAP $5.37, as the Q4 2015 release's adjusted $5.21 also leaves out the LNG liquefaction development "
                 f"expenses ('{Q_15ADJ}'), business development costs that recur (the VMC reading), so it is not the year excluding only "
                 "one-offs; 2014 $4.71 from the same release, 2013 $4.18 from the Q4 2014 release, 2012 $4.35 from the Q4 2013 release, "
                 "2011 $4.36 from the Q4 2012 release; 2010 stays GAAP ($2.86)"))
# FY2016 (2017-02-28): 2007-2016; 2016 and 2015 at the Q4 2016 release's adjusted EPS, which from 2016 keeps the LNG development
# expenses (2015 revised to include them), every excluded item a listed one-off
p60 = rp["SE60"]
a60, ra60, _ = row(p60, r"Adjusted EPS\(1\)")
assert a60 == [1.52, 1.46, 5.05, 5.17], a60
Q_16ADJ = quote(p60, "Adjusted earnings and adjusted EPS for the three months and year ended Dec. 31, 2015, have been revised to include "
                "after-tax LNG development expenses of $3 million and $10 million, respectively, for consistency with the comparable "
                "periods in 2016.")
V.append(vintage(2016, "SE61", (D[2016][0], D[2016][0]), D[2016][1], {2016: (5.05, "SE60", ra60), 2015: (5.17, "SE60", ra60), 2014: (4.71, "SE55", ra55),
                                                     2013: (4.18, "SE50", ra50), 2012: (4.35, "SE45", ra45), 2011: c11},
                 ("Utilities", "Energy-related businesses"),
                 NOTE + f"; 2016 $5.05 and 2015 $5.17 are the Q4 2016 release's adjusted EPS (GAAP $5.46 and $5.37), every excluded "
                 f"item a listed one-off ('{Q_16ADJ}'); 2014 $4.71 from the Q4 2015 release, 2013 $4.18 from the Q4 2014 release, 2012 "
                 "$4.35 from the Q4 2013 release, 2011 $4.36 from the Q4 2012 release; 2010 stays GAAP ($2.86)"))
assert [v["eps_normalized"]["2013"] for v in V] == [4.18] * 4
assert [v["eps_normalized"]["2015"] for v in V[2:]] == [5.37, 5.17]
assert [v["eps_normalized"]["2010"] for v in V] == [2.86] * 4
for v_ in V:
    assert min(int(y) for y in v_["eps_normalized"]) == int(v_["fy_label"][2:]) + 2000 - 9
# the one-off tests on the year kept at GAAP (the AAPL FY2002 test and its mirror): not met
ONE_OFF = {"2015": ("the $36 million Mesquite gain and the $15 million SONGS reduction ($51 million of listed benefits; the LNG development "
                    "expenses' $10 million read as recurring) against $1,298 million of earnings without them")}

# ── the prints: each 8-K exhibit 99.1's Table A (statements of operations) and Table D (segment earnings), the quarter's own
# three-month columns; the adjusted EPS where the release states both quarters' figures excluding only listed one-offs, and
# SDG&E's and SoCalGas's adjusted earnings where the release prints them ──
PRINTS = []
TA, TD = r"^Table A$", r"^Table D$"
PTI_Q = (r"(Income|\(?Losses\) income|\(Loss\) income|Income \(losses\)|Income \(loss\)) before income taxes and equity (\(losses\) )?earnings( \(losses\))?( of certain "
         r"unconsolidated subsidiaries)?|unconsolidated subsidiaries|of certain unconsolidated subsidiaries|subsidiaries")
# the quarters whose adjusted EPS leaves out the LNG liquefaction development expenses (a recurring cost, so EPS as reported): the
# 2015 quarters and Q1 2016, whose year-ago column is 2015's
LNG_Q = {"SE52", "SE53", "SE54", "SE55", "SE57"}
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
    ncol = 2 if qn == 1 else 4                         # the quarter (and, from Q2, the year to date) and the year-ago columns
    sd, rsd, _ = row(p, "San Diego Gas & Electric", anchor=TD, ncols=ncol)
    sc, rsc, _ = row(p, "Southern California Gas", anchor=TD, ncols=ncol)
    assert len(sd) == len(sc) == ncol, (qtr, sd, sc)
    u_q, u_q0 = sd[0] + sc[0], sd[1] + sc[1]
    raw = {"rev_m": rev[0], "rev_prior_m": rev[1], "urev_m": ur[0], "urev_prior_m": ur[1], "pti_m": pti[0], "pti_prior_m": pti[1],
           "util_m": u_q, "util_prior_m": u_q0, "sdge_m": sd[0], "socalgas_m": sc[0], "eps_q": eg[0], "eps_q_prior": eg[1],
           "dil_sh_m": round(sh[0] / 1000, 3), "dividend_q": round(dv[0], 3)}
    rows_ = {"utility_revenue": rur, "revenues": rrev, "pretax": rpti, "shares": rsh, "dividend": rdv, "eps": reg, "sdge": rsd,
             "socalgas": rsc}
    ad = row(p, *ADJ_ROW[:1], anchor=ADJ_ROW[1], after=ADJ_ROW[2])
    assert (ad[0][0], ad[0][1]) != (eg[0], eg[1]) or sid in ("SE49",), (qtr, "an adjusted row equal to GAAP in both quarters")
    if sid not in LNG_Q:
        raw["eps_adj"], raw["eps_adj_prior"] = ad[0][0], ad[0][1]
        rows_["eps_adj"] = ad[1]
    else:
        rows_["eps_adj_unused"] = ad[1]
    # SDG&E's and SoCalGas's adjusted earnings (Table A continued), where printed; each company's reported earnings otherwise
    sda = row(p, "SDG&E Adjusted Earnings", anchor=ADJ_ROW[1], need=False)
    sca = row(p, "SoCalGas Adjusted Earnings", anchor=ADJ_ROW[1], need=False)
    if sda or sca:
        a1 = (sda[0][0] if sda else sd[0]) + (sca[0][0] if sca else sc[0])
        a0 = (sda[0][1] if sda else sd[1]) + (sca[0][1] if sca else sc[1])
        raw["util_adj_m"], raw["util_adj_prior_m"] = a1, a0
        if sda:
            rows_["sdge_adj"] = sda[1]
        if sca:
            rows_["socalgas_adj"] = sca[1]
    ptm, ptm0 = mg(pti[0], rev[0]), mg(pti[1], rev[1])
    usd = lambda x: f"${x:.2f}" if x >= 0 else f"$({-x:.2f})"
    m = lambda x: f"${x:,.0f}M" if x >= 0 else f"$({-x:,.0f})M"
    e1, e0 = raw.get("eps_adj", eg[0]), raw.get("eps_adj_prior", eg[1])
    u1, u0 = raw.get("util_adj_m", u_q), raw.get("util_adj_prior_m", u_q0)
    which = " and ".join(x for x, r_ in (("SDG&E's", sda), ("SoCalGas's", sca)) if r_)
    pr = {
        "quarter": qtr, "fy": fy, "q": qn, "published": SOURCES[sid]["published"], "source": sid, "release": rel,
        "release_time": SOURCES[sid]["filed"], "raw": raw, "rows": rows_,
        "sales_b": round(rev[0] / 1000, 3), "sales_pct": g1(rev[1], rev[0]),
        "util_pct": g1(u0, u1), "urev_pct": g1(ur[1], ur[0]),
        "ptm": ptm, "ptm_bp": round((ptm - ptm0) * 100, 1),
        "eps_q": e1, "eps_q_prior": e0, "eps_pct": g1(e0, e1), "diluted_shares_m": round(sh[0] / 1000, 3),
        "shares_note": "diluted, the quarter's weighted average",
        "sales_note": f"total revenues {m(rev[0])} vs {m(rev[1])} a year earlier",
        "util_note": (f"the California utilities' earnings at {which} adjusted earnings (the release's reconciliation, without the SONGS "
                      f"and rate case items it lists) {m(u1)} vs {m(u0)}; as reported {m(u_q)} vs {m(u_q0)} (SDG&E {m(sd[0])}, SoCalGas "
                      f"{m(sc[0])})" if "util_adj_m" in raw else
                      f"the California utilities' net income (SDG&E {m(sd[0])}, SoCalGas {m(sc[0])}) {m(u_q)} vs {m(u_q0)}"),
        "urev_note": f"Utilities revenues (Table A's first revenue row) {m(ur[0])} vs {m(ur[1])}",
        "margin_note": f"income before income taxes {m(pti[0])} ({ptm:.2f}% of revenues) vs {m(pti[1])} ({ptm0:.2f}%)",
        "eps_note": (f"the company's adjusted diluted EPS {usd(e1)} vs {usd(e0)} (GAAP {usd(eg[0])} vs {usd(eg[1])})" if "eps_adj" in raw else
                     f"diluted {usd(eg[0])} vs {usd(eg[1])} (as reported: the release's adjusted {usd(ad[0][0])} vs {usd(ad[0][1])} also "
                     f"leaves out LNG liquefaction development expenses, a recurring cost)"),
        "div_note": f"dividends declared {usd(raw['dividend_q'])} a share in the quarter",
        "next_print": nxt, "source_title": f"Sempra Energy {qtr} results (8-K exhibit 99.1)"}
    PRINTS.append(pr)
EXP = {"Q4 2013": (1.13, 1.08), "Q1 2014": (1.03, 0.72), "Q2 2014": (1.08, 1.04), "Q3 2014": (1.39, 1.19), "Q4 2014": (1.23, 1.13),
       "Q1 2015": (1.74, 0.99), "Q2 2015": (1.17, 1.08), "Q3 2015": (0.99, 1.39), "Q4 2015": (1.47, 1.18), "Q1 2016": (1.27, 1.74),
       "Q2 2016": (0.79, 1.03), "Q3 2016": (1.02, 0.99), "Q4 2016": (1.52, 1.46), "Q1 2017": (1.74, 1.60), "Q2 2017": (1.10, 0.79),
       "Q3 2017": (1.04, 1.02)}
for p_ in PRINTS:
    assert (p_["eps_q"], p_["eps_q_prior"]) == EXP[p_["quarter"]], (p_["quarter"], p_["eps_q"], p_["eps_q_prior"])
# the LNG development expenses' own words, in each release that leaves them out of a quarter's adjusted figure
LNG_WORDS = {
    "SE52": "First-quarter 2015 GAAP results included a benefit of $13 million after-tax, due to the reduction in the loss related to the San Onofre Nuclear Generating Station (SONGS) closure, offset by a $4 million after-tax liquefied natural gas (LNG) development expense.",
    "SE53": "Excluding the gain on sale of Mesquite Power and the LNG liquefaction development expenses, Sempra Energy’s adjusted earnings in the second quarter 2015 were $260 million, or $1.03 per diluted share.",
    "SE54": "Excluding items in both years, Sempra Energy’s adjusted earnings in the first nine months of 2015 were $938 million, or $3.75 per diluted share, up from $873 million, or $3.49 per diluted share, in the first nine months of last year.",
    "SE55": "Excluding SONGS-related items and LNG liquefaction development expenses, Sempra Energy’s adjusted earnings in the fourth quarter 2015 were $370 million, or $1.47 per diluted share, compared with $309 million, or $1.23 per diluted share, in the fourth quarter 2014.",
    "SE57": "LNG liquefaction development expenses for 2016 are included in 2016 Adjusted Earnings-Per-Share Guidance and therefore are not an adjusted earnings item in 2016.",
}
for p_ in PRINTS:
    if p_["source"] in LNG_WORDS:
        p_["eps_note"] += f"; the release: '{quote(rp[p_['source']], LNG_WORDS[p_['source']])}'"

# ── EPS guides: the latest earnings-per-share range for the year as each filing states it; a range excluding a listed one-off is the
# company's figure (the ACN rule), its GAAP range shown in the quote ──
G = []


def guide(fy, sid, doc, rng, q_, note=None):
    g = {"fy": fy, "published": SOURCES[sid]["published"], "source": sid, "doc": doc, "eps_guide": rng, "quote": quote(rp[sid], q_)}
    if note:
        g["note"] = note
    G.append(g)


guide(2014, "SE45", "Q4 2013 release", [4.25, 4.55], "Sempra Energy today reaffirmed its consolidated earnings-per-share guidance range for 2014 of $4.25 to $4.55.")
guide(2014, "SE47", "Q1 2014 release", [4.25, 4.55], "Company Reaffirms 2014 Earnings-per-Share Guidance of $4.25 to $4.55")
guide(2015, "SE50", "Q4 2014 release", [4.60, 5.00], "Sempra Energy announced today that it set its adjusted earnings-per-share guidance range for "
      "2015 at $4.60 to $5, which excludes the estimated earnings impact of the expected sale of the remainder of the Mesquite Power natural "
      "gas-fired generating facility ($0.12 per share to $0.15 per share) and the earnings impact of potential LNG-related development activities.",
      "adjusted, without the Mesquite gain and the LNG development expenses")
guide(2015, "SE52", "Q1 2015 release", [4.60, 5.00], "As announced previously, Sempra Energy’s adjusted earnings-per-share guidance range for 2015 "
      "is $4.60 to $5, which excludes the increase in earnings from the reduction in the current year to the loss related to the SONGS closure and "
      "the earnings decrease from potential LNG-related development activities.", "adjusted, without the SONGS reduction, the Mesquite gain "
      "and the LNG development expenses")
guide(2015, "SE53", "Q2 2015 release", [4.60, 5.00], "Sempra Energy today reaffirmed the company’s previous 2015 adjusted earnings-per-share "
      "guidance range of $4.60 to $5.", "adjusted, without the SONGS reduction, the Mesquite gain, any IEnova acquisition gain and the LNG "
      "development expenses")
guide(2015, "SE54", "Q3 2015 release", [4.95, 5.15], "Sempra Energy today raised its 2015 adjusted earnings-per-share guidance range to $4.95 to "
      "$5.15 from $4.60 to $5.", "adjusted, as before")
guide(2016, "SE55", "Q4 2015 release", [4.80, 5.20], "Sempra Energy today set its 2016 adjusted earnings-per-share guidance range at $4.80 to "
      "$5.20. The adjusted earnings guidance for 2016 excludes any gains or losses on potential acquisitions or asset sales.",
      "adjusted, without gains or losses on acquisitions and asset sales (listed one-offs: the ACN rule); the LNG development expenses in")
guide(2016, "SE57", "Q1 2016 release", [4.60, 5.00], "Sempra Energy today revised its 2016 adjusted earnings-per-share guidance range to $4.60 to "
      "$5.", "adjusted, without the listed one-offs (the Rockies Express charge, the TdM items, the pipeline capacity release, the EnergySouth "
      "gain, any GdC remeasurement gain) and any impact of accounting standards adopted in 2016, an assumption no actual figure applies")
guide(2016, "SE58", "Q2 2016 release", [4.60, 5.00], "Sempra Energy today reaffirmed its 2016 adjusted earnings-per-share guidance range of $4.60 to $5.",
      "adjusted, without the listed one-offs (the ACN rule)")
guide(2016, "SE59", "Q3 2016 release", [4.60, 5.00], "Sempra Energy today announced its 2016 GAAP earnings-per-share guidance range of $5 to $5.40 "
      "and also reaffirmed its 2016 adjusted earnings-per-share guidance range of $4.60 to $5.", "adjusted, without the listed one-offs "
      "(the ACN rule); GAAP $5.00 to $5.40")
guide(2017, "SE60", "Q4 2016 release", [4.85, 5.25], "Sempra Energy today increased its 2017 earnings-per-share guidance range to $4.85 to $5.25 "
      "from the prior range of $4.80 to $5.20.", "the prior range was not filed")
guide(2017, "SE62", "Q1 2017 release", [4.85, 5.25], "Sempra Energy today reaffirmed its 2017 earnings-per-share guidance range of $4.85 to $5.25.")
guide(2017, "SE63", "Q2 2017 release", [5.00, 5.30], "Today, Sempra Energy raised its GAAP 2017 earnings-per-share guidance range to $4.95 to $5.25 "
      "and its adjusted 2017 earnings-per-share guidance range to $5 to $5.30, both from the previous earnings-per-share range of $4.85 to $5.25.",
      "adjusted, without the TdM impairment and tax benefit and the pipeline capacity recoveries, listed one-offs (the ACN rule); GAAP "
      "$4.95 to $5.25")

# a range stated to leave out a recurring cost (the D 2008 and SRE 2010 encoding): from this filing the year's range gives no field
BASIS = [{"fy": 2015, "published": SOURCES["SE50"]["published"], "source": "SE50", "doc": "Q4 2014 release",
          "quote": quote(rp["SE50"], "Sempra Energy 2015 Adjusted Earnings-Per-Share Guidance excludes 1) an estimated $0.12 to $0.15 per "
                         "diluted share after-tax gain ($0.21 to $0.25 per diluted share, before tax) from the sale of the remaining block "
                         "of the Mesquite Power plant, which sale is expected to close in the first half of 2015 and 2) after-tax "
                         "development costs associated with the potential expansion of our liquefied natural gas (LNG) business."),
          "what": "the LNG development expenses (business development costs, which recur)",
          "note": ("the 2015 range leaves out the after-tax development costs of a potential LNG expansion, business development costs "
                   "that recur (the VMC reading), so it is not the company's figure excluding only one-offs, and no GAAP range is "
                   "published; the last full year's EPS stands (the rollover rule)")}]
# words after a range (no field: the last numeric range stands)
GUIDE_WORDS = [
    (2014, "SE48", "Sempra Energy today said that, based on results to date and the outlook for the second half of the year, the company expects to achieve earnings at or above the midpoint of its 2014 earnings-per-share guidance range of $4.25 to $4.55."),
    (2014, "SE49", "Sempra Energy today said that, based on results to date and the outlook for the fourth quarter, the company expects to achieve earnings near the high end of its 2014 earnings-per-share guidance range of $4.25 to $4.55."),
    (2017, "SE64", "Today, Sempra Energy updated its GAAP 2017 earnings-per-share guidance range to $4.13 to $4.43 from the prior range of $4.95 to $5.25, resulting from the impairment in the third quarter 2017 related to SDG&E’s cost recovery for the 2007 San Diego wildfires. The company said it expects its adjusted 2017 earnings per share to be at the upper end of its guidance range of $5 to $5.30."),
]
GW = [{"fy": fy_, "published": SOURCES[s]["published"], "source": s, "quote": quote(rp[s], q_)} for fy_, s, q_ in GUIDE_WORDS]
# guidance for later years recorded in the text only (never a current year in this range): the Q1 2016 release's 2020 range (a
# five-year target) and the Q2 2017 release's affirmed 2018 range (first given at an unfiled conference)
quote(rp["SE57"], "Sempra Energy also today set its 2020 earnings-per-share guidance range at $7.20 to $7.80, reflecting an expected compound "
      "annual growth rate in adjusted earnings of 12 percent from 2016 through 2020.")
quote(rp["SE63"], "The company also affirmed its previous 2018 earnings-per-share guidance range of $5.30 to $5.80.")

# ── dividends: the Q4 releases state the board's raised annualized rate; the other prints' 'Dividends declared per share of common
# stock' for the quarter, except where the row is within a cent of the stated rate (a $0.755 or $0.8225 rate, the statement's cents) ──
RAISE = {
    "SE45": (2.64, "Last week, Sempra Energy’s board of directors approved a 5-percent increase in the company’s dividend to $2.64 per share "
                   "from $2.52 per share, on an annualized basis."),
    "SE50": (2.80, "Last week, Sempra Energy’s board of directors approved a 6-percent increase in the company’s annualized dividend to "
                   "$2.80 per share from $2.64 per share."),
    "SE55": (3.02, "Last week, Sempra Energy’s board of directors approved an 8-percent increase in the company’s annualized dividend to "
                   "$3.02 per share from $2.80 per share."),
    "SE60": (3.29, "Last week, Sempra Energy’s board of directors approved a 9-percent increase in the company’s annualized dividend to "
                   "$3.29 per share from $3.02 per share."),
}
DIV = []
rate = old["dividends"][-1]["quarterly"]
cents = lambda x: f"{x:.2f}" if round(x, 2) == x else f"{x:.4f}".rstrip("0")     # $0.70, $0.755, $0.8225
for p_ in PRINTS:
    s = p_["source"]
    if s in RAISE:
        yr_, sent = RAISE[s]
        rate = round(yr_ / 4, 4)
        note = f"${cents(rate)} a quarter, ${yr_:.2f} a year: the {p_['quarter']} release: '{quote(rp[s], sent)}'"
    else:
        q_ = p_["raw"]["dividend_q"]
        if abs(q_ - rate) < 0.0101:      # the cents the statement allocates to each quarter of the stated annual rate
            note = (f"${cents(rate)} a quarter, ${rate * 4:.2f} a year: the {p_['quarter']} release's 'Dividends declared per share of common "
                    f"stock' for the quarter (${q_:.2f}" + (", the stated rate in cents)" if q_ != rate else ")"))
        else:
            rate = q_
            note = f"${q_:.2f} a quarter, ${q_ * 4:.2f} a year: the {p_['quarter']} release's 'Dividends declared per share of common stock' for the quarter"
    DIV.append({"published": p_["published"], "quarterly": rate, "source": s, "note": note})
assert [d["quarterly"] for d in DIV] == [0.66] * 4 + [0.70] * 4 + [0.755] * 4 + [0.8225] * 4, [d["quarterly"] for d in DIV]

# ── the sheet ──
f["sources"].update(SOURCES)
f["history_vintages"] += V
f["prints"] += PRINTS
f["eps_guides"] += G
f["guide_words"] += GW
f["dividends"] += DIV
f["basis_statements"] += BASIS
f["one_off_tests"].update(ONE_OFF)
f["_doc"] = old["_doc"].replace("gen_sre_1013.py (2010-2013)", "gen_sre_1013.py (2010-2013) and gen_sre_1417.py (2014-2017)")
assert f["_doc"] != old["_doc"]
for k in old:                                         # every earlier fact unchanged
    if isinstance(old[k], list):
        assert f[k][:len(old[k])] == old[k], k
    elif isinstance(old[k], dict):
        assert all(f[k][x] == old[k][x] for x in old[k]), k
out = A.out or os.path.join(REPO, "retro", "facts", "SRE.json")
with open(out, "w", encoding="utf-8") as fh:
    json.dump(f, fh, ensure_ascii=False, indent=1)
    fh.write("\n")
ck = A.checklist or os.path.join(SP, "checklist_sre_1417.json")
with open(ck, "w", encoding="utf-8") as fh:
    json.dump(CHECK, fh, ensure_ascii=False, indent=1)
for v in V:
    print(v["fy_label"], v["published"], {y: v["eps_normalized"][y] for y in sorted(v["eps_normalized"])[-4:]})
for p_ in PRINTS:
    print(p_["quarter"], p_["published"], p_["sales_pct"], p_["util_pct"], p_["urev_pct"], p_["ptm_bp"], p_["eps_q"], p_["eps_q_prior"], p_["eps_pct"])
print(f"wrote {out}: {len(SOURCES)} new sources, {len(V)} vintages, {len(PRINTS)} prints, {len(G)} guides; "
      f"checklist {ck} ({sum(len(s) for s in CHECK.values())} strings)")
