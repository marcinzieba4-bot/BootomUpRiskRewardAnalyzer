#!/usr/bin/env python3
"""Extend retro/facts/SRE.json with 2018-2021 (filings accepted 2018-01-01 to 2021-12-31), asserting that every earlier fact is
unchanged. Same discipline as gen_sre.py, gen_sre_1013.py and gen_sre_1417.py: each raw figure is read from its own labelled row of a
named table (the row text is kept in the fact and written to the verbatim checklist), every rate, margin and change is computed, and
every quote is asserted present in its own filing word for word. Only filings accepted on or before 2021-12-31 are read. The downloads
(keep them outside the repo, e.g. the session scratchpad), beside the ones the earlier generators list:

    python3 retro/tools/edgar.py index 1032208 <dir>
    python3 retro/tools/edgar.py fetch 1032208 <dir> --from 2017-10-01 --to 2021-12-31 --forms 8-K 8-K/A 10-K 10-K/A

    python3 -I retro/generators/sre/gen_sre_1821.py --filings <dir> [--facts-in <2008-2017 sheet>] [--out retro/facts/SRE.json]
    python3 -I retro/tools/verbatim.py <dir>/checklist_sre_1821.json

--facts-in is the 2008-2017 sheet gen_sre_1417.py writes (default: retro/facts/SRE.json, which must then hold 2008-2017 only). What
the batch reads and decides is in retro/README.md, "SRE 2018-2021". Later ranges append the same way (a gen_sre_2226.py reading this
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
START, CUT = "2018-01-01", "2021-12-31"
CIK = 1032208
ROWS = {r[3]: r for r in json.load(open(os.path.join(SP, "allrows.json")))}
chart = retro_tool.chart("SRE")
off = chart["meta"]["gmtoffset"]
TDAYS = sorted({dt.datetime.fromtimestamp(t + off, dt.timezone.utc).date().isoformat()
                for t, c in zip(chart["timestamp"], chart["indicators"]["quote"][0]["close"]) if c is not None})
old = json.load(open(A.facts_in or os.path.join(REPO, "retro", "facts", "SRE.json"), encoding="utf-8"))
assert all(s["published"] <= "2017-12-31" for s in old["sources"].values()), "--facts-in must be the 2008-2017 sheet"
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
    ("SE65", "0000086521-18-000015", "Q4 2017", 2017, 4, "Feb 27", "Q1 print (early May)"),
    ("SE67", "0000086521-18-000037", "Q1 2018", 2018, 1, "May 7", "Q2 print (early August)"),
    ("SE68", "0000086521-18-000051", "Q2 2018", 2018, 2, "Aug 6", "Q3 print (early November)"),
    ("SE70", "0000086521-18-000084", "Q3 2018", 2018, 3, "Nov 7", "Q4 print (late February)"),
    ("SE71", "0000086521-19-000007", "Q4 2018", 2018, 4, "Feb 26", "Q1 print (early May)"),
    ("SE73", "0000086521-19-000029", "Q1 2019", 2019, 1, "May 7", "Q2 print (early August)"),
    ("SE74", "0001032208-19-000013", "Q2 2019", 2019, 2, "Aug 2", "Q3 print (early November)"),
    ("SE75", "0001032208-19-000033", "Q3 2019", 2019, 3, "Nov 1", "Q4 print (late February)"),
    ("SE76", "0001032208-20-000004", "Q4 2019", 2019, 4, "Feb 27", "Q1 print (early May)"),
    ("SE78", "0001032208-20-000019", "Q1 2020", 2020, 1, "May 4", "Q2 print (early August)"),
    ("SE79", "0001032208-20-000037", "Q2 2020", 2020, 2, "Aug 5", "Q3 print (early November)"),
    ("SE80", "0001032208-20-000044", "Q3 2020", 2020, 3, "Nov 5", "Q4 print (late February)"),
    ("SE81", "0001032208-21-000004", "Q4 2020", 2020, 4, "Feb 25", "Q1 print (early May)"),
    ("SE83", "0001032208-21-000013", "Q1 2021", 2021, 1, "May 5", "Q2 print (early August)"),
    ("SE84", "0001032208-21-000027", "Q2 2021", 2021, 2, "Aug 5", "Q3 print (early November)"),
    ("SE85", "0001032208-21-000044", "Q3 2021", 2021, 3, "Nov 5", "Q4 print (late February)"),
]
GUIDE_SIDS = {"SE65", "SE70", "SE71", "SE73", "SE74", "SE75", "SE76", "SE78", "SE79", "SE81", "SE83", "SE84", "SE85"}
for sid, acc, qtr, *_ in REL:
    src(sid, acc, f"Sempra Energy {qtr} results (8-K exhibit 99.1)", f"the {qtr} print" + (" and its EPS guidance" if sid in GUIDE_SIDS else ""))
src("SE66", "0000086521-18-000019", "Sempra Energy FY2017 10-K (combined with its subsidiary registrants)", "history vintage FY2017; the 'why'")
src("SE69", "0001193125-18-302117", "Sempra Energy 8-K of 2018-10-18 (Item 7.01: the Oncor-InfraREIT release, exhibit 99.1)",
    "the 2018 adjusted and GAAP EPS guidance")
src("SE72", "0000086521-19-000014", "Sempra Energy FY2018 10-K (combined with its subsidiary registrants)", "history vintage FY2018; the 'why'")
src("SE77", "0001032208-20-000006", "Sempra Energy FY2019 10-K (combined with its subsidiary registrants)", "history vintage FY2019; the 'why'")
src("SE82", "0001032208-21-000007", "Sempra Energy FY2020 10-K (combined with its subsidiary registrants)", "history vintage FY2020; the 'why'")
for s in SOURCES.values():
    assert s["published"] >= START

EX991 = r"^EX-99(\.1)?__(ex|exhibit|d640528dex)99_?1"
rp = {sid: path(acc, EX991) for sid, acc, *_ in REL}
rp["SE69"] = path("0001193125-18-302117", r"^EX-99\.1__")
TENK = {2017: path("0000086521-18-000019", r"^10-K__"), 2018: path("0000086521-19-000014", r"^10-K__"),
        2019: path("0001032208-20-000006", r"^10-K__"), 2020: path("0001032208-21-000007", r"^10-K__")}
VSID = {2017: "SE66", 2018: "SE72", 2019: "SE77", 2020: "SE82"}

# ── the history vintages: the ten fiscal years to the latest one; each year from the latest filing that reports it ──────────────────
FY_SUM = r"^FIVE-YEAR SUMMARY OF SELECTED FINANCIAL DATA – SEMPRA ENERGY CONSOLIDATED"
ST = r"^CONSOLIDATED STATEMENTS OF OPERATIONS$"
CFS = r"^CONSOLIDATED STATEMENTS OF CASH FLOWS$"
PTI = r".*before income taxes and equity ?(earnings|losses|\(losses\) earnings|earnings \(losses\)).*"
REVR = r"Total revenues"
prev = old["history_vintages"][-1]
assert prev["fy_label"] == "FY16"
YR = {int(y): {"eps": (prev["eps_normalized"][y], prev["eps_sources"][y], prev["eps_rows"][y]),
               "rev": (prev["revenue_usd_b"][y] * 1000, prev["revenue_sources"][y], f"the FY2016 vintage's {y} revenues"),
               "sh": (prev["diluted_shares_m"][y] * 1000, prev["shares_sources"][y], f"the FY2016 vintage's {y} diluted shares")}
      for y in prev["eps_normalized"]}
WHY_HOLD = {
    2017: "We are a Fortune 500 energy-services holding company.",
    2018: "We are a Fortune 500 energy-services holding company.",
    2019: "We are a California-based energy-services holding company.",
    2020: "We are a California-based holding company with energy infrastructure investments in North America.",
}
WHY_RISK = {
    2017: ("Sempra Energy’s cash flows, ability to pay dividends and ability to meet its debt obligations largely depend on the performance "
           "of its subsidiaries and joint ventures and the ability to utilize the cash flows from those subsidiaries and joint ventures."),
    2018: ("Sempra Energy’s cash flows, ability to pay dividends and ability to meet its debt obligations largely depend on the performance "
           "of its subsidiaries and entities that are accounted for as equity method investments, such as Oncor Holdings, and the ability "
           "to utilize the cash flows from those subsidiaries and equity method investments."),
    2020: ("Sempra Energy’s cash flows, ability to pay dividends and ability to meet its debt obligations largely depend on the performance "
           "of its subsidiaries and entities that are accounted for as equity method investments, such as Oncor Holdings and Cameron LNG JV."),
}
WHY_RISK[2019] = WHY_RISK[2018]
GHG = {2017: "The electric and natural gas industries are subject to increasingly stringent air quality and GHG standards",
       2018: "The electric and natural gas industries are subject to increasingly stringent air quality and GHG standards",
       2019: "The natural gas and electric industries are subject to increasingly stringent air quality and GHG standards",
       2020: "The natural gas and electric industries are subject to increasingly stringent air quality and GHG emissions standards"}
# the natural gas words of the FY2019 and FY2020 10-Ks (electrification in lieu of natural gas): its gas utility's regulation risk
GAS_WORDS = {2019: ("California legislators and stakeholder, advocacy and activist groups have expressed a desire to further limit or eliminate "
                    "reliance on natural gas as an energy source by advocating increased use of renewable energy and electrification in lieu "
                    "of the use of natural gas."),
             2020: ("Certain California legislators and stakeholder, advocacy and activist groups have expressed a desire to further limit or "
                    "eliminate reliance on natural gas as an energy source by advocating increased use of renewable electricity and "
                    "electrification in lieu of the use of natural gas.")}
EV_WORDS = {2017: "January 2016 CPUC final decision authorizes a 3-year, $45 million program providing up to 3,500 EV charging units.",
            2018: ("In May 2018, received conditional approval of a scaled down residential EV charging program utilizing capital of $30 "
                   "million and O&M of $151 million."),
            2019: ("California’s energy policy supports increased electrification, particularly electrification of vehicles, which could "
                   "result in significant increases in sales volumes"),
            2020: ("increased electrification, particularly electrification of vehicles, which could result in significant increases in sales "
                   "volumes in the coming years.")}
LISTING = {2017: "Our common stock is traded on the New York Stock Exchange.",
           2018: "Our common stock is traded on the New York Stock Exchange under the ticker symbol SRE.",
           2019: "Our common stock is traded on the New York Stock Exchange under the ticker symbol SRE.",
           2020: "Our common stock is traded on the NYSE under the ticker symbol SRE."}
BL = {2017: ("an energy services holding company: the Sempra Utilities (San Diego Gas & Electric, Southern California Gas, the South American "
             "utilities) and its infrastructure businesses (Sempra Mexico, Sempra LNG & Midstream, Sempra Renewables)"),
      2018: ("an energy services holding company: the Sempra Utilities (San Diego Gas & Electric, Southern California Gas, Sempra Texas "
             "Utility (its equity method investment in Oncor), the South American utilities) and its infrastructure businesses (Sempra "
             "Mexico, Sempra Renewables, Sempra LNG)"),
      2019: ("an energy services holding company: San Diego Gas & Electric and Southern California Gas (regulated California utilities), "
             "Sempra Texas Utilities (its equity method investments in Oncor and Sharyland), Sempra Mexico and Sempra LNG; the South "
             "American businesses held for sale (discontinued operations)"),
      2020: ("an energy services holding company: San Diego Gas & Electric and Southern California Gas (regulated California utilities), "
             "Sempra Texas Utilities (its equity method investments in Oncor and Sharyland), Sempra Mexico and Sempra LNG")}
# the theme words a vintage's 10-K must not contain before a reading is encoded for them
NO_WORDS = ("cyclical", "cloud", "e-commerce", "ecommerce", "streaming", "proved reserves", "refinery", "refineries", "crypto", "bitcoin",
            "blockchain", "digital currenc")


def vintage(fy, over, label, note):
    """One vintage: the 10-K's five-year summary, statement of operations and cash flows (an integrated 10-K: no exhibit 13); earlier
    years from YR. `over` maps a year to the company's adjusted EPS (value, source, the row that prints it)."""
    sid, p = VSID[fy], TENK[fy]
    if fy <= 2018:
        cont, rcont, _ = row(p, "Diluted", anchor=FY_SUM)
    else:                                          # from the FY2019 10-K: 'Diluted EPS:' then 'Earnings from continuing operations'
        cont, rcont, _ = row(p, "Earnings from continuing operations", anchor=FY_SUM, after=r"^Diluted EPS:")
    rev5, rrev5, _ = row(p, REVR, anchor=FY_SUM)
    assert len(cont) == len(rev5) == 5, (fy, cont, rev5)
    yrs = list(range(fy, fy - 5, -1))
    ut, rut, _ = row(p, "Utilities", anchor=ST)
    gl, rgl, _ = row(p, "Energy-related businesses", anchor=ST)
    trev, rtrev, _ = row(p, REVR, anchor=ST)
    pti, rpti, _ = row(p, PTI, anchor=ST)
    tax, rtax, _ = row(p, r"Income tax (expense|\(expense\) benefit)", anchor=ST, lenient=True)
    if fy <= 2018:
        sh, rsh, _ = row(p, r"Weighted-average (number of )?shares outstanding, diluted \(thousands\)", anchor=ST)
    else:
        sh, rsh, _ = row(p, "Weighted-average common shares outstanding", anchor=ST, after=r"^Diluted EPS:")
    ocf, rocf, _ = row(p, "Net cash provided by operating activities", anchor=CFS)
    capex, rcapex, _ = row(p, "Expenditures for property, plant and equipment", anchor=CFS)
    divp, rdivp, _ = row(p, "Common dividends paid", anchor=CFS)
    rep, rrep, _ = row(p, "Repurchases of common stock", anchor=CFS)
    assert len(ut) == len(gl) == len(trev) == len(pti) == len(sh) == 3, fy
    assert trev[0] == rev5[0] and abs(ut[0] + gl[0] - trev[0]) < 0.5, (fy, "the statement's revenue equals the summary's and its lines")
    hold = quote(p, WHY_HOLD[fy])
    risk = quote(p, WHY_RISK[fy])
    quote(p, LISTING[fy])
    ghg = quote(p, GHG[fy])
    ev = quote(p, EV_WORDS[fy])
    gas = quote(p, GAS_WORDS[fy]) if fy in GAS_WORDS else None
    text = joined(p).lower()
    for w in NO_WORDS:
        assert w not in text, (fy, w, "read the word first")
    reads = {"CLOUD": f"no Sempra Energy 10-K or annual report of FY2009-FY{fy} contains the word cloud",
             "ECOMMERCE": f"the FY{fy} 10-K does not contain the words e-commerce or streaming",
             "STREAMING": f"the FY{fy} 10-K does not contain the words e-commerce or streaming",
             "ENERGY_TRANSITION": (f"Sempra Energy holds no oil, gas or coal reserves and no refinery (the FY{fy} 10-K names none: its "
                                   "businesses deliver, store, transport, liquefy and generate with natural gas and renewables), so the "
                                   f"scope's stranded reserves and refining do not reach it; the 10-K's '{ghg}'"
                                   + (f" and '{gas}'" if gas else "") + " are regulation risks of its utilities, not a reserve it holds"),
             "EV": (f"the FY{fy} 10-K's '{ev}' describes electric vehicles as load its electric utility serves (an electric utility, "
                    "not an ICE powertrain, parts or fuel retail business: the EIX, AEP and D reading), so out of scope"),
             "CRYPTO": (f"the FY{fy} 10-K does not contain the words crypto, bitcoin, blockchain or digital currency, and the scope names "
                        "payments networks, banks, exchanges and remittance, not utilities")}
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
         "tax_rate": round(-tax[0] / pti[0], 4),
         "tax_note": (f"FY{fy % 100:02d} income tax expense ${-tax[0]:,.0f}M / pre-tax income ${pti[0]:,.0f}M" if tax[0] <= 0 else
                      f"FY{fy % 100:02d} income tax benefit ${tax[0]:,.0f}M / pre-tax income ${pti[0]:,.0f}M (a negative rate)"),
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
         "listing_quote": LISTING[fy],
         "theme_quotes": {"CLOUD_absent": reads["CLOUD"]},
         "theme_reads": reads,
         "rows": [rcont, rrev5, rut, rgl, rtrev, rpti, rtax, rsh, rocf, rcapex, rdivp, rrep]}
    YR.clear()
    YR.update({y: ys[y] for y in ys})
    return v


NOTE = ("the company's adjusted diluted EPS where a filing on the vintage's basis prints the year excluding only its listed one-offs (the "
        "ACN rule; Sempra Energy's adjusted earnings start from earnings attributable to common shares, so they keep the results of a "
        "business presented as discontinued until it is sold), GAAP diluted EPS from continuing operations before extraordinary items and "
        "the cumulative effect of accounting changes (Sempra Energy's own five-year summary line) otherwise, each year from the latest "
        "filing that reports it")
ADJ_OLD = (r"Sempra Energy Adjusted Earnings", r"^Table A \(Continued\)")
V = []
c11 = YR[2011]["eps"]
c12, c13, c14 = YR[2012]["eps"], YR[2013]["eps"], YR[2014]["eps"]
c15 = YR[2015]["eps"]
assert (c11[0], c12[0], c13[0], c14[0], c15[0], YR[2010]["eps"][0]) == (4.36, 4.35, 4.18, 4.71, 5.17, 2.86)
# FY2017 (2018-02-27): 2008-2017; 2017 and 2016 at the Q4 2017 release's adjusted EPS (without the TCJA, the wildfire regulatory asset
# write-off, the TdM items, the Aliso Canyon litigation reserves and the pipeline capacity recoveries, all listed one-offs)
p65 = rp["SE65"]
a65e, ra65e, _ = row(p65, ADJ_OLD[0], anchor=ADJ_OLD[1], after=r"^Year ended December 31, 2017 \|", nth=2)
assert a65e == [5.42, 5.05], a65e
Q_17ADJ = quote(p65, "On an adjusted basis, Sempra Energy’s 2017 earnings increased to $1.37 billion, or $5.42 per diluted share, from $1.27 "
                "billion, or $5.05 per diluted share, in 2016.")
V.append(vintage(2017, {2017: (5.42, "SE65", ra65e), 2016: (5.05, "SE65", ra65e), 2015: c15, 2014: c14, 2013: c13, 2012: c12, 2011: c11},
                 ("Utilities", "Energy-related businesses"),
                 NOTE + f"; 2017 $5.42 and 2016 $5.05 are the Q4 2017 release's adjusted EPS (GAAP $1.01 and $5.46), every excluded item a "
                 f"listed one-off (the TCJA's $870 million, the wildfire regulatory asset write-off, the TdM items, the Aliso Canyon "
                 f"litigation reserves, the pipeline capacity recoveries): '{Q_17ADJ}'; 2015 $5.17 from the Q4 2016 release, 2014 $4.71 from "
                 "the Q4 2015 release, 2013 $4.18 from the Q4 2014 release, 2012 $4.35 from the Q4 2013 release, 2011 $4.36 from the Q4 "
                 "2012 release; 2010 stays GAAP ($2.86)"))
# FY2018 (2019-02-27): 2009-2018; 2018 and 2017 at the Q4 2018 release's adjusted EPS
p71 = rp["SE71"]
a71, ra71, _ = row(p71, r"Sempra Energy Adjusted EPS", anchor=ADJ_OLD[1], after=r"^Year ended December 31, 2018 \|")
assert a71 == [5.57, 5.42], a71
Q_18ADJ = quote(p71, "On an adjusted basis, the company’s 2018 earnings were $1.5 billion, or $5.57 per diluted share, up from $1.37 "
                "billion, or $5.42 per diluted share, in 2017.")
V.append(vintage(2018, {2018: (5.57, "SE71", ra71), 2017: (5.42, "SE71", ra71), 2016: (5.05, "SE65", ra65e), 2015: c15, 2014: c14,
                        2013: c13, 2012: c12, 2011: c11},
                 ("Utilities", "Energy-related businesses"),
                 NOTE + f"; 2018 $5.57 and 2017 $5.42 are the Q4 2018 release's adjusted EPS (GAAP $3.42 and $1.01), every excluded item a "
                 f"listed one-off (the gain on the Sempra Renewables sale, the storage, wind and RBS Sempra Commodities impairments, the "
                 f"Aliso Canyon litigation, the TCJA adjustments): '{Q_18ADJ}'; 2016 $5.05 from the Q4 2017 release, 2015 $5.17 from the Q4 "
                 "2016 release, 2014 $4.71, 2013 $4.18, 2012 $4.35, 2011 $4.36 as before; 2010 stays GAAP ($2.86)"))
# FY2019 (2020-02-27): 2010-2019; 2019 and 2018 at the Q4 2019 release's adjusted EPS, which keeps the South American businesses'
# results (discontinued operations from 2019, sold in 2020): the 10-K's continuing-operations figures are the GAAP line shown beside it
p76 = rp["SE76"]
a76, ra76, _ = row(p76, r"Sempra Energy Adjusted EPS", anchor=ADJ_OLD[1], after=r"^Year ended December 31, 2019 \|")
assert a76 == [6.78, 5.57], a76
Q_19ADJ = quote(p76, "On an adjusted basis, the company’s full-year 2019 earnings were $1.9 billion, or $6.78 per diluted share, compared "
                "to $1.5 billion, or $5.57 per diluted share, in 2018.")
V.append(vintage(2019, {2019: (6.78, "SE76", ra76), 2018: (5.57, "SE76", ra76), 2017: (5.42, "SE71", ra71), 2016: (5.05, "SE65", ra65e),
                        2015: c15, 2014: c14, 2013: c13, 2012: c12, 2011: c11},
                 ("Utilities", "Energy-related businesses"),
                 NOTE + f"; 2019 $6.78 and 2018 $5.57 are the Q4 2019 release's adjusted EPS (GAAP $7.29 and $3.42; from continuing "
                 f"operations $6.13 and $2.84, the South American businesses discontinued), every excluded item a listed one-off (the "
                 f"renewables gain, the tax items of holding the South American businesses for sale): '{Q_19ADJ}'; 2017 $5.42 from the Q4 "
                 "2018 release, 2016 $5.05 from the Q4 2017 release, 2015-2011 as before; 2010 stays GAAP ($2.86); revenues 2015-2019 from "
                 "continuing operations as the FY2019 10-K restates them, 2014 and earlier with the South American utilities (a seam, as "
                 "published)"))
# FY2020 (2021-02-26): 2011-2020; 2020 and 2019 at the Q4 2020 release's adjusted EPS (2020 without the gain on the sale of the South
# American businesses, the Aliso Canyon charges and the RBS Sempra Commodities losses, all listed one-offs)
p81 = rp["SE81"]
a81, ra81, _ = row(p81, r"Sempra Energy Adjusted EPS", anchor=ADJ_OLD[1], after=r"^Year ended December 31, 2020 \|")
assert a81 == [8.03, 6.78], a81
Q_20ADJ = quote(p81, "On an adjusted basis, the company’s full-year 2020 earnings were $2.35 billion, or $8.03 per diluted share, compared "
                "to $1.91 billion, or $6.78 per diluted share, in 2019.")
V.append(vintage(2020, {2020: (8.03, "SE81", ra81), 2019: (6.78, "SE81", ra81), 2018: (5.57, "SE76", ra76), 2017: (5.42, "SE71", ra71),
                        2016: (5.05, "SE65", ra65e), 2015: c15, 2014: c14, 2013: c13, 2012: c12, 2011: c11},
                 ("Utilities", "Energy-related businesses"),
                 NOTE + f"; 2020 $8.03 and 2019 $6.78 are the Q4 2020 release's adjusted EPS (GAAP $12.88 and $7.29; from continuing "
                 f"operations $6.58 and $6.13), every excluded item a listed one-off (the gain on the sale of the South American businesses, "
                 f"the Aliso Canyon litigation and regulatory charges, the RBS Sempra Commodities losses): '{Q_20ADJ}'; 2018 $5.57 from the "
                 "Q4 2019 release, 2017 $5.42 from the Q4 2018 release, 2016 $5.05 from the Q4 2017 release, 2015-2011 as before"))
assert [v["eps_normalized"]["2017"] for v in V] == [5.42] * 4
assert [v["eps_normalized"].get("2010") for v in V] == [2.86, 2.86, 2.86, None]
for v_ in V:
    assert min(int(y) for y in v_["eps_normalized"]) == int(v_["fy_label"][2:]) + 2000 - 9

# ── the prints: each 8-K exhibit 99.1's Table A (statements of operations) and Table D (segment earnings), the quarter's own
# three-month columns; the adjusted EPS where the release states both quarters' figures excluding only listed one-offs ──
PRINTS = []
TA, TD = r"^Table A$", r"^Table D$"
EPS_HEAD = r"^Diluted (EPS|earnings( \(losses\))? per common share|\(losses\) earnings per common share):$"
EPS_ROW = r"Diluted (\(losses\) )?earnings( \(losses\))? per common share(\(\d\))?"
EPS_SUB = r"(\(Losses\) earnings|Earnings( \(losses\))?)( attributable to common shares)?"
SH_ROW = r"Weighted-average (number of )?shares outstanding, diluted( \(thousands\))?(\(\d\))?"
SDGE, SCG = r"(San Diego Gas & Electric|SDG&E)", r"(Southern California Gas|SoCalGas)"
A_LBL = r"Sempra (Energy )?Adjusted (EPS|Earnings)(\(\d\))*"
# the company's adjusted EPS by print: (label, the line after which it is the first such row, expected (quarter, year-ago));
# 'gaap_q' / 'gaap_prior': a quarter whose reconciliation lists no excluded item, so its adjusted earnings equal its GAAP earnings
# (the release's own 'Adjusted Earnings' row) and its adjusted EPS is its GAAP EPS
ADJ = {
    "SE65": (r"^Diluted \(losses\) earnings per common share:", (1.54, 1.52)),
    "SE67": (r"^Diluted earnings per common share:", (1.43, 1.74)),
    "SE68": (r"^Diluted \(losses\) earnings per common share:", (1.35, 1.10)),
    "SE70": (r"^Diluted earnings per common share:", (1.23, 1.04)),
    "SE71": (r"^Sempra Energy GAAP EPS", (1.56, 1.54)),
    "SE73": (r"^Sempra Energy GAAP EPS", (1.92, 1.43)),
    "SE74": (r"^Sempra Energy GAAP EPS", (1.10, 1.35)),
    "SE75": (r"^Sempra Energy GAAP EPS", (1.50, 1.23)),
    "SE76": (r"^Sempra Energy GAAP EPS", ("gaap_q", 1.56)),
    "SE78": (r"^Sempra Energy GAAP EPS", (3.08, 1.92)),
    "SE79": (r"^Sempra Energy GAAP EPS", (1.65, 1.10)),
    "SE80": (r"^Sempra Energy GAAP EPS", (1.31, 1.50)),
    "SE81": (r"^Sempra Energy GAAP EPS", (1.90, "gaap_prior")),
}
# from the Q1 2021 release the adjusted earnings also leave out the foreign currency and inflation effects and the unrealized commodity
# derivative marks, which the company 'expect[s] to occur in future periods': recurring marks (the D, NEE, AEP and WMB reading), so the
# 2021 prints' EPS is as reported
MARKS_Q = {"SE83", "SE84", "SE85"}
for sid, acc, qtr, fy, qn, rel, nxt in REL:
    p = rp[sid]
    ls = lines(p)
    ta = next(k for k, l_ in enumerate(ls) if re.match(TA, l_))
    ur, rur, _ = row(p, "Utilities", anchor=TA)
    gl, rgl, _ = row(p, "Energy-related businesses", anchor=TA)
    rev, rrev, _ = row(p, REVR, anchor=TA)
    assert abs(ur[0] + gl[0] - rev[0]) < 0.5 and abs(ur[1] + gl[1] - rev[1]) < 0.5, (qtr, "revenue lines")
    pti, rpti, _ = row(p, PTI, anchor=TA)
    tac = next(k for k in range(ta, len(ls)) if re.match(r"^Table A \(Continued\)", ls[k]))
    single = next((k for k in range(ta, tac) if "|" in ls[k] and re.fullmatch(EPS_ROW, cells_of(ls[k])[0])), None)
    if single is not None:                         # one 'Diluted ... per common share' row (to the Q4 2018 release)
        eg, reg, _ = row(p, EPS_ROW, start=ta)
        sh, rsh, _ = row(p, SH_ROW, start=ta)
    else:                                          # a 'Diluted EPS:' block (from the Q1 2019 release)
        head = next(k for k in range(ta, tac) if re.match(EPS_HEAD, ls[k]) and "|" not in ls[k])
        eg, reg, _ = row(p, EPS_SUB, start=head)
        sh, rsh, _ = row(p, r"Weighted-average (common )?shares outstanding", start=head)
    assert len(eg) == len(sh) == len(rev), (qtr, eg, sh)
    dv = row(p, "Dividends declared per share of common stock", anchor=TA, need=False)
    ncol = 2 if qn == 1 else 4
    sd, rsd, _ = row(p, SDGE, anchor=TD, ncols=ncol)
    sc, rsc, _ = row(p, SCG, anchor=TD, ncols=ncol)
    assert len(sd) == len(sc) == ncol, (qtr, sd, sc)
    u_q, u_q0 = sd[0] + sc[0], sd[1] + sc[1]
    raw = {"rev_m": rev[0], "rev_prior_m": rev[1], "urev_m": ur[0], "urev_prior_m": ur[1], "pti_m": pti[0], "pti_prior_m": pti[1],
           "util_m": u_q, "util_prior_m": u_q0, "sdge_m": sd[0], "socalgas_m": sc[0], "eps_q": eg[0], "eps_q_prior": eg[1],
           "dil_sh_m": round(sh[0] / 1000, 3)}
    if dv:
        raw["dividend_q"] = round(dv[0][0], 3)
    rows_ = {"utility_revenue": rur, "revenues": rrev, "pretax": rpti, "shares": rsh, "eps": reg, "sdge": rsd, "socalgas": rsc}
    if dv:
        rows_["dividend"] = dv[1]
    usd = lambda x: f"${x:.2f}" if x >= 0 else f"$({-x:.2f})"
    m = lambda x: f"${x:,.0f}M" if x >= 0 else f"$({-x:,.0f})M"
    if sid in ADJ:
        after, (e1x, e0x) = ADJ[sid]
        ad, rad, _ = row(p, A_LBL + r"( for Adjusted EPS)?", anchor=r"^Table A \(Continued\)", after=after, lenient=True) \
            if sid in ("SE65", "SE67", "SE68", "SE70") else row(p, r"Sempra Energy Adjusted EPS(\(\d\))?", anchor=r"^Table A \(Continued\)",
                                                              after=after)
        if e1x == "gaap_q":
            assert ad == [e0x], (qtr, ad)
            ae, rae, _ = row(p, r"Sempra Energy Adjusted Earnings", anchor=r"^Table A \(Continued\)")
            ge, rge, _ = row(p, r"Sempra Energy GAAP Earnings", anchor=r"^Table A \(Continued\)")
            assert ae[0] == ge[0], (qtr, "no excluded item in the quarter")
            e1, e0, why = eg[0], ad[0], f"the quarter's reconciliation lists no excluded item ('{rae}')"
            rows_["eps_adj_earnings"] = rae
        elif e0x == "gaap_prior":
            assert ad == [e1x], (qtr, ad)
            ae, rae, _ = row(p, r"Sempra Energy Adjusted Earnings", anchor=r"^Table A \(Continued\)")
            ge, rge, _ = row(p, r"Sempra Energy GAAP Earnings", anchor=r"^Table A \(Continued\)")
            assert ae[1] == ge[1], (qtr, "no excluded item in the year-ago quarter")
            e1, e0, why = ad[0], eg[1], f"the year-ago quarter's reconciliation lists no excluded item ('{rae}')"
            rows_["eps_adj_earnings"] = rae
        else:
            assert (ad[0], ad[1]) == (e1x, e0x), (qtr, ad)
            e1, e0, why = ad[0], ad[1], None
        raw["eps_adj"], raw["eps_adj_prior"] = e1, e0
        rows_["eps_adj"] = rad
        eps_note = (f"the company's adjusted diluted EPS {usd(e1)} vs {usd(e0)} (GAAP {usd(eg[0])} vs {usd(eg[1])}), every excluded item a "
                    "listed one-off" + (f"; {why}, so its adjusted EPS is its GAAP EPS" if why else ""))
    else:
        assert sid in MARKS_Q
        ad, rad, _ = row(p, r"Sempra (Energy )?Adjusted EPS\(2\)", anchor=r"^Table A \(Continued\)")
        rows_["eps_adj_unused"] = rad
        eps_note = (f"diluted {usd(eg[0])} vs {usd(eg[1])} (as reported: the release's adjusted {usd(ad[0])} vs {usd(ad[1])} also leaves "
                    "out the foreign currency and inflation effects and the unrealized commodity derivative marks, which recur)"
                    + ("; the year-ago quarter's EPS includes the gain on the sale of the South American businesses (discontinued "
                       "operations), as reported" if sid == "SE84" else ""))
    ptm, ptm0 = mg(pti[0], rev[0]), mg(pti[1], rev[1])
    e1, e0 = raw.get("eps_adj", eg[0]), raw.get("eps_adj_prior", eg[1])
    pr = {
        "quarter": qtr, "fy": fy, "q": qn, "published": SOURCES[sid]["published"], "source": sid, "release": rel,
        "release_time": SOURCES[sid]["filed"], "raw": raw, "rows": rows_,
        "sales_b": round(rev[0] / 1000, 3), "sales_pct": g1(rev[1], rev[0]),
        "util_pct": g1(u_q0, u_q), "urev_pct": g1(ur[1], ur[0]),
        "ptm": ptm, "ptm_bp": round((ptm - ptm0) * 100, 1),
        "eps_q": e1, "eps_q_prior": e0, "eps_pct": g1(e0, e1), "diluted_shares_m": round(sh[0] / 1000, 3),
        "shares_note": "diluted, the quarter's weighted average",
        "sales_note": f"total revenues {m(rev[0])} vs {m(rev[1])} a year earlier",
        "util_note": f"the California utilities' net income (SDG&E {m(sd[0])}, SoCalGas {m(sc[0])}) {m(u_q)} vs {m(u_q0)}",
        "urev_note": f"Utilities revenues (Table A's first revenue row) {m(ur[0])} vs {m(ur[1])}",
        "margin_note": f"income before income taxes {m(pti[0])} ({ptm:.2f}% of revenues) vs {m(pti[1])} ({ptm0:.2f}%)",
        "eps_note": eps_note,
        "div_note": (f"dividends declared {usd(raw['dividend_q'])} a share in the quarter" if dv else
                     "the release's statement of operations prints no dividend row"),
        "next_print": nxt, "source_title": f"Sempra Energy {qtr} results (8-K exhibit 99.1)"}
    PRINTS.append(pr)
EXP = {"Q4 2017": (1.54, 1.52), "Q1 2018": (1.43, 1.74), "Q2 2018": (1.35, 1.10), "Q3 2018": (1.23, 1.04), "Q4 2018": (1.56, 1.54),
       "Q1 2019": (1.92, 1.43), "Q2 2019": (1.10, 1.35), "Q3 2019": (1.50, 1.23), "Q4 2019": (1.55, 1.56), "Q1 2020": (3.08, 1.92),
       "Q2 2020": (1.65, 1.10), "Q3 2020": (1.31, 1.50), "Q4 2020": (1.90, 1.55), "Q1 2021": (2.87, 2.53), "Q2 2021": (1.37, 7.61),
       "Q3 2021": (-2.03, 1.21)}
for p_ in PRINTS:
    assert (p_["eps_q"], p_["eps_q_prior"]) == EXP[p_["quarter"]], (p_["quarter"], p_["eps_q"], p_["eps_q_prior"])
# the quarter's own retroactive rate case revenue (the first half of 2019, recognized in Q3 2019) is a prior period's earnings, a listed
# one-off (the 2013 reading of the 2012 rate case's retroactive benefit)
Q3_19 = quote(rp["SE75"], "$196 million incremental revenue increases for the first six months of 2019 from the retroactive application of the "
              "final decision in the 2019 General Rate Case (GRC FD) at the California Utilities")
PRINTS[7]["eps_note"] += f"; the quarter's adjusted figure leaves out '{Q3_19}', earnings of the year's first half (a listed one-off)"
assert PRINTS[7]["quarter"] == "Q3 2019"
MARKS_WORDS = quote(rp["SE83"], "This non-GAAP financial measure excludes the impact from foreign currency and inflation and associated undesignated "
                    "derivatives and unrealized gains and losses on commodity derivatives, which we expect to occur in future periods, and "
                    "which can vary significantly from one period to the next.")
for p_ in PRINTS[13:]:
    p_["eps_note"] += f"; the Q1 2021 release: '{MARKS_WORDS}'"

# ── EPS guides: the latest earnings-per-share range for the year as each filing states it; a range excluding only listed one-offs is
# the company's figure (the ACN rule), its GAAP range shown in the quote; once a filing states that the year's adjusted range leaves out
# a recurring item ('basis_statements'), the GAAP range the same filings publish is the guide ('basis': 'GAAP', the PCG 2020, SYK and
# UNH rule) ──
G = []


def guide(fy, sid, doc, rng, q_, note=None, basis=None):
    g = {"fy": fy, "published": SOURCES[sid]["published"], "source": sid, "doc": doc, "eps_guide": rng, "quote": quote(rp[sid], q_)}
    if note:
        g["note"] = note
    if basis:
        g["basis"] = basis
    G.append(g)


guide(2018, "SE65", "Q4 2017 release", [5.30, 5.80], "Sempra Energy today affirmed its 2018 earnings-per-share guidance range of $5.30 to "
      "$5.80, reflecting both accretion from the expected closing of the Oncor transaction and the impact of federal tax reform.",
      "the range as published (first filed here)")
guide(2018, "SE69", "8-K of 2018-10-18", [5.30, 5.80], "Sempra Energy also updated its 2018 GAAP earnings-per-share guidance range to $2.83 "
      "to $3.44, primarily to reflect the estimated impact of the asset sales announced last month. The company’s adjusted earnings-per-share "
      "guidance range for 2018 remains at $5.30 to $5.80.", "adjusted, without the impairments, the Aliso Canyon litigation, the TCJA "
      "adjustment and the estimated gain on the U.S. solar assets' sale, listed one-offs (the ACN rule); GAAP $2.83 to $3.44")
guide(2018, "SE70", "Q3 2018 release", [5.30, 5.80], "Today, Sempra Energy reaffirmed its 2018 GAAP earnings-per-share guidance range of $2.83 "
      "to $3.44 and 2018 adjusted earnings-per-share guidance range of $5.30 to $5.80.", "adjusted, without the listed one-offs (the ACN "
      "rule); GAAP $2.83 to $3.44")
guide(2019, "SE71", "Q4 2018 release", [5.70, 6.30], "Sempra Energy today affirmed its 2019 adjusted earnings-per-share guidance range of $5.70 "
      "to $6.30.", "adjusted, without the gain on the remaining U.S. renewables' sale and any gain and tax expense of the planned South American "
      "sale, listed one-offs (the ACN rule); first filed here")
guide(2019, "SE73", "Q1 2019 release", [5.70, 6.30], "Sempra Energy today affirmed its 2019 adjusted earnings-per-share guidance range of $5.70 "
      "to $6.30", "adjusted, without the listed one-offs (the ACN rule)")
WF = quote(rp["SE74"], "any potential charge from San Diego Gas & Electric Company’s (SDG&E) $322.5 million initial contribution in September "
           "2019 and annual contributions of $12.9 million in each of the next 10 years to the California wildfire fund pursuant to the "
           "wildfire legislation that was recently signed into law. We are evaluating the accounting and tax treatment of the initial and "
           "annual contributions.")
guide(2019, "SE74", "Q2 2019 release", [5.70, 6.30], "Sempra Energy today affirmed its 2019 adjusted earnings-per-share guidance range of $5.70 "
      "to $6.30.", "adjusted, without the listed one-offs (the ACN rule); the range also excludes '" + WF + "', read as an assumption about a "
      "charge whose accounting was being evaluated, which no actual figure of the year applies, not a recurring item (the 2016 'adoption of "
      "new accounting standards' reading); the range itself is unchanged")
guide(2019, "SE75", "Q3 2019 release", [6.00, 6.50], "Sempra Energy today raised its 2019 adjusted EPS guidance from a range of $5.70 to $6.30 "
      "to a range of $6.00 to $6.50.", "adjusted, without the renewables gain and the tax items of holding the South American businesses for "
      "sale, listed one-offs (the ACN rule); GAAP $6.50 to $7.00")
guide(2020, "SE76", "Q4 2019 release", [6.70, 7.50], "Today, the company affirmed its full-year 2020 adjusted EPS guidance range of $6.70 to "
      "$7.50.", "adjusted, without the estimated gain on the sale of the South American businesses, a listed one-off (the ACN rule); GAAP "
      "$12.78 to $14.26 with the gain; first filed here")
guide(2020, "SE78", "Q1 2020 release", [6.70, 7.50], "Today, the company is reaffirming its full-year 2020 adjusted EPS guidance range of $6.70 "
      "to $7.50", "adjusted, without the South American gain, the Aliso Canyon litigation charges and the RBS Sempra Commodities losses, "
      "listed one-offs (the ACN rule); GAAP $11.88 to $13.02")
guide(2020, "SE79", "Q2 2020 release", [7.20, 7.80], "The company is also reaffirming its full-year 2020 adjusted EPS guidance range that was "
      "increased to $7.20 to $7.80 on June 30, 2020.", "adjusted, without the listed one-offs (the ACN rule); GAAP $12.59 to $13.19; the "
      "increase was not filed before this release")
guide(2021, "SE81", "Q4 2020 release", [7.50, 8.10], "As a result of Sempra Energy’s continued financial execution, the company is reaffirming "
      "its full-year 2021 EPS guidance range of $7.50 to $8.10.", "the range as published (first given in the Q4 2019 release)")
guide(2021, "SE83", "Q1 2021 release", [7.42, 8.02], "Sempra Energy is updating its full-year 2021 GAAP EPS guidance range to $7.42 to $8.02 and "
      "affirming its full-year 2021 adjusted EPS guidance range of $7.50 to $8.10.", "GAAP: the adjusted $7.50 to $8.10 also leaves out the "
      "foreign currency and inflation effects and the unrealized commodity derivative marks, which recur", "GAAP")
guide(2021, "SE84", "Q2 2021 release", [7.41, 8.01], "Sempra is updating its full-year 2021 GAAP EPS guidance range to $7.41 to $8.01 and "
      "affirming its full-year 2021 adjusted EPS guidance range of $7.75 to $8.35.", "GAAP: the adjusted $7.75 to $8.35 also leaves out the "
      "recurring marks", "GAAP")
guide(2021, "SE85", "Q3 2021 release", [3.01, 3.61], "Sempra is updating its full-year 2021 GAAP EPS guidance range, including items expected "
      "to be reflected in our fourth quarter results, to $3.01 to $3.61, and the company is continuing to guide to the upper end of the range "
      "for its full-year 2021 adjusted EPS guidance of $7.75 to $8.35.", "GAAP, with the $1,132 million Aliso Canyon litigation charge, the "
      "fourth quarter's tax and debt redemption charges and the RBS Sempra Commodities benefit in, as no range excluding only them is "
      "published (the adjusted range also leaves out the recurring marks)", "GAAP")
# a range stated to leave out a recurring item (the D 2008, SRE 2010 and SRE 2015 encoding); a GAAP range of the year then stands
BASIS = [{"fy": 2021, "published": SOURCES["SE83"]["published"], "source": "SE83", "doc": "Q1 2021 release", "quote": MARKS_WORDS,
          "what": "the foreign currency and inflation effects and the unrealized commodity derivative marks (recurring marks)",
          "note": ("the adjusted range leaves out marks the company expects in future periods, recurring items (the D, NEE, AEP and WMB "
                   "reading), so it is not the company's figure excluding only one-offs; the GAAP range the same release publishes is the "
                   "guide (the PCG 2020, SYK and UNH rule)")}]
# words after a range (no field: the last numeric range stands)
GUIDE_WORDS = [
    (2020, "SE80", "As a result of the company’s strong execution and financial results, Sempra Energy is reaffirming and guiding to the high end of both its full-year 2020 GAAP earnings-per-common-share (EPS) guidance range of $12.50 to $13.10 and adjusted EPS guidance range of $7.20 to $7.80."),
]
GW = [{"fy": fy_, "published": SOURCES[s]["published"], "source": s, "quote": quote(rp[s], q_)} for fy_, s, q_ in GUIDE_WORDS]
# guidance for later years recorded in the text only (never a current year in this range)
quote(rp["SE69"], "Sempra Energy today affirmed its earnings-per-share guidance range of $5.70 to $6.30 for 2019 and $6.70 to $7.50 for 2020.")
quote(rp["SE76"], "Sempra Energy also issued its full-year 2021 EPS guidance range of $7.50 to $8.10.")
quote(rp["SE84"], "Sempra is also affirming its full-year 2022 EPS guidance range of $8.10 to $8.70.")

# ── dividends: the Q4 releases state the board's raised rate; the 2018 prints' 'Dividends declared per share of common stock' for the
# quarter, except where the row is within a cent of the stated rate (the statement's cents); from Q4 2018 no other release prints one ──
RAISE = {
    "SE65": (3.58, "Sempra Energy’s board of directors last week approved an approximate 9-percent increase in the company’s annualized "
                   "dividend to $3.58 per common share from $3.29 per common share."),
    "SE71": (3.87, "Last week, Sempra Energy's board of directors approved an approximate 8-percent increase in the company's dividend to $3.87 "
                   "per common share from $3.58 per common share, on an annualized basis."),
    "SE76": (4.18, "Earlier this week, Sempra Energy’s board of directors approved an 8% increase to the company’s dividend, to $4.18 per "
                   "common share from $3.87 per common share, on an annualized basis."),
    "SE81": (4.40, "This week, Sempra Energy’s board of directors declared a $1.10 per share quarterly dividend on the company's common stock"),
}
DIV = []
rate = old["dividends"][-1]["quarterly"]
cents = lambda x: f"{x:.2f}" if round(x, 2) == x else f"{x:.4f}".rstrip("0")
for p_ in PRINTS:
    s = p_["source"]
    if s in RAISE:
        yr_, sent = RAISE[s]
        rate = round(yr_ / 4, 4)
        note = f"${cents(rate)} a quarter, ${yr_:.2f} a year: the {p_['quarter']} release: '{quote(rp[s], sent)}'"
    elif "dividend_q" in p_["raw"]:
        q_ = p_["raw"]["dividend_q"]
        if abs(q_ - rate) < 0.0101:
            note = (f"${cents(rate)} a quarter, ${rate * 4:.2f} a year: the {p_['quarter']} release's 'Dividends declared per share of common "
                    f"stock' for the quarter (${q_:.2f}" + (", the stated rate in cents)" if q_ != rate else ")"))
        else:
            rate = q_
            note = f"${q_:.2f} a quarter, ${q_ * 4:.2f} a year: the {p_['quarter']} release's 'Dividends declared per share of common stock' for the quarter"
    else:
        continue
    DIV.append({"published": p_["published"], "quarterly": rate, "source": s, "note": note})
assert [d["quarterly"] for d in DIV] == [0.895, 0.895, 0.895, 0.9675, 1.045, 1.10], [d["quarterly"] for d in DIV]

# ── the sheet ──
f["sources"].update(SOURCES)
f["history_vintages"] += V
f["prints"] += PRINTS
f["eps_guides"] += G
f["guide_words"] += GW
f["dividends"] += DIV
f["basis_statements"] += BASIS
f["_doc"] = old["_doc"].replace("gen_sre_1417.py (2014-2017)", "gen_sre_1417.py (2014-2017) and gen_sre_1821.py (2018-2021)")
assert f["_doc"] != old["_doc"], old["_doc"]
for k in old:                                         # every earlier fact unchanged
    if isinstance(old[k], list):
        assert f[k][:len(old[k])] == old[k], k
    elif isinstance(old[k], dict):
        assert all(f[k][x] == old[k][x] for x in old[k]), k
out = A.out or os.path.join(REPO, "retro", "facts", "SRE.json")
with open(out, "w", encoding="utf-8") as fh:
    json.dump(f, fh, ensure_ascii=False, indent=1)
    fh.write("\n")
ck = A.checklist or os.path.join(SP, "checklist_sre_1821.json")
with open(ck, "w", encoding="utf-8") as fh:
    json.dump(CHECK, fh, ensure_ascii=False, indent=1)
for v in V:
    print(v["fy_label"], v["published"], {y: v["eps_normalized"][y] for y in sorted(v["eps_normalized"])[-4:]}, v["tax_rate"])
for p_ in PRINTS:
    print(p_["quarter"], p_["published"], p_["sales_pct"], p_["util_pct"], p_["urev_pct"], p_["ptm_bp"], p_["eps_q"], p_["eps_q_prior"], p_["eps_pct"])
print(f"wrote {out}: {len(SOURCES)} new sources, {len(V)} vintages, {len(PRINTS)} prints, {len(G)} guides; "
      f"checklist {ck} ({sum(len(s) for s in CHECK.values())} strings)")
