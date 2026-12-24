#!/usr/bin/env python3
"""Extend retro/facts/SRE.json with 2022-2026 (filings accepted 2022-01-01 to 2026-12-11), asserting that every earlier fact is
unchanged. Same discipline as gen_sre.py, gen_sre_1013.py, gen_sre_1417.py and gen_sre_1821.py: each raw figure is read from its own
labelled row of a named table (the row text is kept in the fact and written to the verbatim checklist), every rate, margin and change is
computed, and every quote is asserted present in its own filing word for word. Only filings accepted on or before 2026-12-11 are read.
The downloads (keep them outside the repo, e.g. the session scratchpad), beside the ones the earlier generators list:

    python3 retro/tools/edgar.py index 1032208 <dir>
    python3 retro/tools/edgar.py fetch 1032208 <dir> --from 2021-10-01 --to 2026-12-11 --forms 8-K 8-K/A 10-K 10-K/A

    python3 -I retro/generators/sre/gen_sre_2226.py --filings <dir> [--facts-in <2008-2021 sheet>] [--out retro/facts/SRE.json]
    python3 -I retro/tools/verbatim.py <dir>/checklist_sre_2226.json

--facts-in is the 2008-2021 sheet gen_sre_1821.py writes (default: retro/facts/SRE.json, which must then hold 2008-2021 only). What
the batch reads and decides is in retro/README.md, "SRE 2022-2026".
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
START, CUT = "2022-01-01", "2026-12-11"
CIK = 1032208
ROWS = {r[3]: r for r in json.load(open(os.path.join(SP, "allrows.json")))}
chart = retro_tool.chart("SRE")
off = chart["meta"]["gmtoffset"]
TDAYS = sorted({dt.datetime.fromtimestamp(t + off, dt.timezone.utc).date().isoformat()
                for t, c in zip(chart["timestamp"], chart["indicators"]["quote"][0]["close"]) if c is not None})
old = json.load(open(A.facts_in or os.path.join(REPO, "retro", "facts", "SRE.json"), encoding="utf-8"))
assert all(s["published"] <= "2021-12-31" for s in old["sources"].values()), "--facts-in must be the 2008-2021 sheet"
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
    ("SE86", "0001032208-22-000004", "Q4 2021", 2021, 4, "Feb 25", "Q1 print (early May)"),
    ("SE88", "0001032208-22-000020", "Q1 2022", 2022, 1, "May 5", "Q2 print (early August)"),
    ("SE89", "0001032208-22-000035", "Q2 2022", 2022, 2, "Aug 4", "Q3 print (early November)"),
    ("SE90", "0001032208-22-000050", "Q3 2022", 2022, 3, "Nov 3", "Q4 print (late February)"),
    ("SE91", "0001032208-23-000005", "Q4 2022", 2022, 4, "Feb 28", "Q1 print (early May)"),
    ("SE93", "0001032208-23-000024", "Q1 2023", 2023, 1, "May 4", "Q2 print (early August)"),
    ("SE95", "0001032208-23-000040", "Q2 2023", 2023, 2, "Aug 3", "Q3 print (early November)"),
    ("SE96", "0001032208-23-000055", "Q3 2023", 2023, 3, "Nov 3", "Q4 print (late February)"),
    ("SE97", "0001032208-24-000004", "Q4 2023", 2023, 4, "Feb 27", "Q1 print (early May)"),
    ("SE99", "0001032208-24-000013", "Q1 2024", 2024, 1, "May 7", "Q2 print (early August)"),
    ("SE100", "0001032208-24-000024", "Q2 2024", 2024, 2, "Aug 6", "Q3 print (early November)"),
    ("SE101", "0001032208-24-000043", "Q3 2024", 2024, 3, "Nov 6", "Q4 print (late February)"),
    ("SE102", "0001032208-25-000008", "Q4 2024", 2024, 4, "Feb 25", "Q1 print (early May)"),
    ("SE104", "0001032208-25-000023", "Q1 2025", 2025, 1, "May 8", "Q2 print (early August)"),
    ("SE105", "0001032208-25-000045", "Q2 2025", 2025, 2, "Aug 7", "Q3 print (early November)"),
    ("SE106", "0001032208-25-000062", "Q3 2025", 2025, 3, "Nov 5", "Q4 print (late February)"),
    ("SE108", "0001032208-26-000008", "Q4 2025", 2025, 4, "Feb 26", "Q1 print (early May)"),
    ("SE110", "0001032208-26-000027", "Q1 2026", 2026, 1, "May 7", "Q2 print (early August)"),
    ("SE111", "0001032208-26-000043", "Q2 2026", 2026, 2, "Aug 6", "Q3 print (early November)"),
    ("SE112", "0001032208-26-000051", "Q3 2026", 2026, 3, "Nov 5", "Q4 print (late February)"),
]
for sid, acc, qtr, *_ in REL:
    src(sid, acc, f"Sempra {qtr} results (8-K exhibit 99.1)", f"the {qtr} print and its EPS guidance")
src("SE87", "0001032208-22-000007", "Sempra Energy FY2021 10-K (combined with its subsidiary registrants)", "history vintage FY2021; the 'why'")
src("SE92", "0001032208-23-000008", "Sempra Energy FY2022 10-K (combined with its subsidiary registrants)", "history vintage FY2022; the 'why'")
src("SE94", "0001032208-23-000034", "Sempra 8-K of 2023-05-16 (Items 5.03 and 5.07: the change of legal name to Sempra)", "the company name from 2023-05-17")
src("SE98", "0001032208-24-000007", "Sempra FY2023 10-K (combined with its subsidiary registrants)", "history vintage FY2023; the 'why'")
src("SE103", "0001032208-25-000012", "Sempra FY2024 10-K (combined with its subsidiary registrants)", "history vintage FY2024; the 'why'")
src("SE107", "0001032208-25-000070", "Sempra 8-K of 2025-12-19 (Item 7.01: reconciliations of the adjusted EPS guidance ranges, exhibit 99.1)",
    "the year's GAAP EPS guidance range; the next year's adjusted range's basis")
src("SE109", "0001032208-26-000010", "Sempra FY2025 10-K (combined with its subsidiary registrants)", "history vintage FY2025; the 'why'")
for s in SOURCES.values():
    assert s["published"] >= START

EX991 = r"^EX-99\.1__ex99_1"
rp = {sid: path(acc, EX991) for sid, acc, *_ in REL}
rp["SE107"] = path("0001032208-25-000070", r"^EX-99\.1__")
rp["SE107k"] = path("0001032208-25-000070", r"^8-K__")
rp["SE94"] = path("0001032208-23-000034", r"^8-K__")
TENK = {2021: path("0001032208-22-000007", r"^10-K__"), 2022: path("0001032208-23-000008", r"^10-K__"),
        2023: path("0001032208-24-000007", r"^10-K__"), 2024: path("0001032208-25-000012", r"^10-K__"),
        2025: path("0001032208-26-000010", r"^10-K__")}
VSID = {2021: "SE87", 2022: "SE92", 2023: "SE98", 2024: "SE103", 2025: "SE109"}

# ── the history vintages: Item 6 is reserved in every 10-K of the range, so each vintage takes its statement of operations' three
# years and carries the earlier ones from the latest earlier vintage (the ten fiscal years to the latest one) ──
ST = r"^CONSOLIDATED STATEMENTS OF OPERATIONS$"
CFS = r"^CONSOLIDATED STATEMENTS OF CASH FLOWS$"
PTI = r".*before income taxes and equity ?(earnings|losses|\(losses\) earnings|earnings \(losses\)).*"
REVR = r"Total revenues"
prev = old["history_vintages"][-1]
assert prev["fy_label"] == "FY20"
YR = {int(y): {"eps": (prev["eps_normalized"][y], prev["eps_sources"][y], prev["eps_rows"][y]),
               "rev": (prev["revenue_usd_b"][y] * 1000, prev["revenue_sources"][y], f"the FY2020 vintage's {y} revenues"),
               "sh": (prev["diluted_shares_m"][y] * 1000, prev["shares_sources"][y], f"the FY2020 vintage's {y} diluted shares")}
      for y in prev["eps_normalized"]}
WHY_HOLD = {
    2021: "We are a California-based holding company with energy infrastructure investments in North America.",
    2022: "We are a California-based holding company with energy infrastructure investments in North America.",
    2023: "We are a California-based holding company with energy infrastructure investments in North America.",
    2024: "We are a California-based holding company with energy infrastructure investments in North America.",
    2025: "We are a holding company whose principal businesses are regulated utilities in California and Texas.",
}
WHY_RISK = {
    2021: ("Sempra’s cash flows, ability to pay dividends and ability to meet its debt obligations largely depend on the performance of its "
           "subsidiaries and entities accounted for as equity method investments."),
    2023: ("Sempra’s ability to pay dividends and meet its obligations largely depends on the performance of its subsidiaries and entities "
           "accounted for as equity method investments."),
}
WHY_RISK[2022] = WHY_RISK[2021]
WHY_RISK[2024] = WHY_RISK[2025] = WHY_RISK[2023]
GHG = {2021: "The natural gas and electric industries are subject to increasingly stringent air quality and GHG emissions standards",
       2022: "The natural gas and electric industries are subject to increasingly stringent air quality and GHG emissions standards",
       2023: "The natural gas and electric industries are subject to increasingly stringent air quality and GHG emissions standards",
       2024: "The natural gas and electric industries are subject to increasingly stringent air quality and GHG emissions standards.",
       2025: "The natural gas and electric industries are subject to increasingly stringent air quality and GHG emissions standards."}
GAS_WORDS = {2021: "including a desire by some to reduce or eliminate reliance on natural gas as an energy source.",
             2022: "including a desire by some to reduce or eliminate reliance on natural gas as an energy source.",
             2023: "including a desire by some to eventually reduce or eliminate reliance on natural gas as an energy source.",
             2024: "including a desire by some to reduce or eliminate reliance on natural gas as an energy source.",
             2025: "including a desire by some to reduce or eliminate reliance on natural gas as an energy source."}
EV_WORDS = {2021: "electric vehicle infrastructure",
            2022: "operational and data management systems, and electric vehicle infrastructure",
            2023: "operational and data management systems, and electric vehicle and energy storage infrastructure",
            2024: "operational and data management systems, and electric vehicle and energy storage infrastructure",
            2025: "electric vehicle"}
EV_CTX = {2021: "enabling California’s clean energy goals will require sustained investments in grid modernization, renewable integration "
                "projects, energy efficiency programs, energy storage options and electric vehicle infrastructure",
          2022: "enabling California’s clean energy goals will require sustained investments in grid modernization, renewable integration "
                "projects, energy efficiency programs, energy storage options, operational and data management systems, and electric vehicle "
                "infrastructure",
          2023: "attaining California’s clean energy goals will require sustained investments in transmission and distribution grid "
                "modernization, renewable integration projects, energy efficiency programs, operational and data management systems, and "
                "electric vehicle and energy storage infrastructure",
          2024: "attaining California’s clean energy goals will require sustained investments in transmission and distribution grid "
                "modernization, renewable energy integration projects, energy efficiency programs, operational and data management systems, "
                "and electric vehicle and energy storage infrastructure"}
LISTING = {2021: "Our common stock is traded on the NYSE under the trading symbol SRE and the Mexican Stock Exchange under the trading symbol SRE.MX.",
           2022: "Our common stock is traded on the NYSE under the trading symbol SRE and the Mexican Stock Exchange under the trading symbol SRE.MX.",
           2023: "Our common stock is traded on the NYSE under the trading symbol SRE and the Mexican Stock Exchange under the trading symbol SRE.MX.",
           2024: "Our common stock is traded on the NYSE under the trading symbol SRE.",
           2025: "Our common stock is traded on the NYSE under the trading symbol SRE."}
# the FY2024 and FY2025 10-Ks' artificial intelligence words: a technology Sempra adopts and a cyber risk; the FY2025 10-K's data centers
# are load its Texas utility serves; its one 'cloud' is its own externally hosted systems' vendors
AI_WORDS = {2024: ("our increasing deployment of new technologies, such as advanced forms of automation and artificial intelligence, and "
                   "virtualization of many business activities"),
            2025: ("Adversaries increasingly use artificial intelligence to develop new hacking tools, exploit vulnerabilities, obscure "
                   "malicious activities and increase the difficulty of detecting threats.")}
DC_WORDS = {2025: "Data center development in Oncor’s service territory is expected to drive increasing electric demand"}
CLOUD_WORDS = {2025: "Certain of our key externally hosted systems depend on global cloud service providers as well as their respective vendors"}
BL = {2021: ("an energy infrastructure holding company: Sempra California (San Diego Gas & Electric and Southern California Gas, regulated "
             "California utilities), Sempra Texas Utilities (its equity method investment in Oncor) and Sempra Infrastructure (LNG, energy "
             "networks and clean power in North America, 80% after the 2021 sale of 20% to KKR)"),
      2022: ("an energy infrastructure holding company: San Diego Gas & Electric and Southern California Gas (regulated California "
             "utilities), Sempra Texas Utilities (its equity method investment in Oncor) and Sempra Infrastructure (LNG, energy networks and "
             "clean power, 70% after the 2022 sale of 10% to ADIA)"),
      2023: ("an energy infrastructure holding company: Sempra California (San Diego Gas & Electric and Southern California Gas, regulated "
             "California utilities), Sempra Texas Utilities (its equity method investment in Oncor) and Sempra Infrastructure (LNG, energy "
             "networks and clean power, 70%)"),
      2024: ("an energy infrastructure holding company: Sempra California (San Diego Gas & Electric and Southern California Gas, regulated "
             "California utilities), Sempra Texas Utilities (its equity method investment in Oncor) and Sempra Infrastructure (LNG, energy "
             "networks and clean power, 70%)"),
      2025: ("a utility holding company: Sempra California (San Diego Gas & Electric and Southern California Gas), Sempra Texas Utilities "
             "(its equity method investment in Oncor) and Sempra Infrastructure (70%, held for sale: a 45% interest sold to KKR's partners "
             "pending, Ecogas being sold)")}
NO_WORDS = ("cyclical", "e-commerce", "ecommerce", "streaming", "proved reserves", "refinery", "refineries", "crypto", "bitcoin",
            "blockchain", "digital currenc", "generative", "glp-1", "obesity", "weight-loss", "weight loss")


def vintage(fy, over, excl, note):
    """One vintage: the 10-K's statement of operations (three years: Item 6 is reserved) and cash flows; earlier years from YR. `over`
    maps a year to the EPS kept for it (value, source, row); `excl` maps a year to the reason it is excluded."""
    sid, p = VSID[fy], TENK[fy]
    if fy <= 2022:
        cont, rcont, _ = row(p, "Earnings from continuing operations", anchor=ST, after=r"^Diluted EPS:")
    else:
        cont, rcont, _ = row(p, "Earnings", anchor=ST, after=r"^Diluted EPS:")
    ng, rng, _ = row(p, "Natural gas", anchor=ST)
    el, rel, _ = row(p, "Electric", anchor=ST)
    gl, rgl, _ = row(p, "Energy-related businesses", anchor=ST)
    trev, rtrev, _ = row(p, REVR, anchor=ST)
    pti, rpti, _ = row(p, PTI, anchor=ST)
    tax, rtax, _ = row(p, r"Income tax (expense|\(expense\) benefit)", anchor=ST, lenient=True)
    sh, rsh, _ = row(p, "Weighted-average common shares outstanding", anchor=ST, after=r"^Diluted EPS:")
    ocf, rocf, _ = row(p, "Net cash provided by operating activities", anchor=CFS)
    capex, rcapex, _ = row(p, "Expenditures for property, plant and equipment", anchor=CFS)
    divp, rdivp, _ = row(p, "Common dividends paid", anchor=CFS)
    rep, rrep, _ = row(p, "Repurchases of common stock", anchor=CFS)
    ut = [a + b for a, b in zip(ng, el)]
    assert len(cont) == len(ng) == len(gl) == len(trev) == len(pti) == len(sh) == 3, fy
    assert all(abs(u + g - t) < 0.5 for u, g, t in zip(ut, gl, trev)), (fy, "natural gas plus electric plus energy-related is total revenues")
    yrs = list(range(fy, fy - 3, -1))
    hold = quote(p, WHY_HOLD[fy])
    risk = quote(p, WHY_RISK[fy])
    quote(p, LISTING[fy])
    ghg = quote(p, GHG[fy])
    gas = quote(p, GAS_WORDS[fy])
    ev = quote(p, EV_CTX[fy]) if fy in EV_CTX else quote(p, "electric vehicle")
    ai = quote(p, AI_WORDS[fy]) if fy in AI_WORDS else None
    dc = quote(p, DC_WORDS[fy]) if fy in DC_WORDS else None
    cl = quote(p, CLOUD_WORDS[fy]) if fy in CLOUD_WORDS else None
    text = joined(p).lower()
    for w in NO_WORDS:
        assert w not in text, (fy, w, "read the word first")
    assert ("artificial intelligence" in text) == (fy in AI_WORDS), (fy, "artificial intelligence")
    assert ("data center" in text) == (fy in DC_WORDS) and ("cloud" in text) == (fy in CLOUD_WORDS), (fy, "data center or cloud")
    reads = {"CLOUD": (f"the FY{fy} 10-K's only cloud words, '{cl}', are its own systems' vendors, not a business of Sempra's that the cloud "
                       "displaces" if cl else f"no Sempra 10-K or annual report of FY2009-FY{fy} contains the word cloud"),
             "ECOMMERCE": f"the FY{fy} 10-K does not contain the words e-commerce or streaming",
             "STREAMING": f"the FY{fy} 10-K does not contain the words e-commerce or streaming",
             "ENERGY_TRANSITION": (f"Sempra holds no oil, gas or coal reserves and no refinery (the FY{fy} 10-K names none: its businesses "
                                   "deliver, store, transport, liquefy and generate with natural gas and renewables), so the scope's stranded "
                                   f"reserves and refining do not reach it; the 10-K's '{ghg}' and '{gas}' are regulation risks of its "
                                   "utilities, not a reserve it holds"),
             "EV": (f"the FY{fy} 10-K's '{ev}' describes electric vehicle infrastructure its electric utility invests in (an electric utility, "
                    "not an ICE powertrain, parts or fuel retail business: the EIX, AEP and D reading), so out of scope"),
             "CRYPTO": (f"the FY{fy} 10-K does not contain the words crypto, bitcoin, blockchain or digital currency, and the scope names "
                        "payments networks, banks, exchanges and remittance, not utilities"),
             "GENAI": ((f"the FY{fy} 10-K's artificial intelligence words ('{ai}') are a technology Sempra adopts and a cyber risk"
                        + (f", and its '{dc}' makes data centers load its Texas utility serves" if dc else "")
                        + "; no generative AI substitutes a utility's or an LNG exporter's product, and the scope names software seats, IT "
                          "services, professional information, search and content, not utilities (the EIX, AEP, D and PCG reading)")
                       if ai else
                       (f"the FY{fy} 10-K does not contain the words artificial intelligence or generative, and the scope names software "
                        "seats, IT services, professional information, search and content, not utilities")),
             "GLP1": (f"the FY{fy} 10-K does not contain the words GLP-1, obesity or weight loss, and the scope names snacks, beverages and "
                      "medical devices, not utilities")}
    ys = {y: dict(d_) for y, d_ in YR.items()}
    for i, y in enumerate(yrs):
        ys.setdefault(y, {})
        ys[y]["eps"] = (cont[i], sid, rcont)
        ys[y]["rev"] = (trev[i], sid, rtrev)
        ys[y]["sh"] = (sh[i], sid, rsh)
    for y, v in over.items():
        ys[y]["eps"] = v
    keep = list(range(fy - 9, fy + 1))
    for y in keep:
        assert {"eps", "rev", "sh"} <= set(ys[y]), (fy, y, sorted(ys[y]))
    hist = [y for y in keep if y not in excl]
    K = lambda fn, yy=keep: {str(y): fn(ys[y]) for y in yy}
    v = {"published": SOURCES[sid]["published"],
         "sources": sorted({sid} | {ys[y][c][1] for y in keep for c in ("eps", "rev", "sh")}, key=lambda x: int(x[2:])),
         "company": "Sempra Energy" if fy <= 2022 else "Sempra", "exchange": "NYSE", "symbol": "SRE",
         "business_line": BL[fy],
         "fy_label": f"FY{fy % 100:02d}", "fiscal_year_ends": {str(y): f"{y}-12-31" for y in keep},
         "eps_normalized": K(lambda d_: d_["eps"][0], hist), "eps_sources": K(lambda d_: d_["eps"][1], hist),
         "eps_rows": K(lambda d_: d_["eps"][2], hist),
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
         "groups": [["Utilities (natural gas and electric)", round(ut[0] / 1000, 3), round((ut[0] / ut[1] - 1) * 100, 1)],
                    ["Energy-related businesses", round(gl[0] / 1000, 3), round((gl[0] / gl[1] - 1) * 100, 1)]],
         "groups_basis": f"FY{fy % 100:02d} revenues by line (the statement of operations)",
         "margin_signal_name": prev["margin_signal_name"],
         "kind": "DURABLE",
         "kind_text": prev["kind_text"],
         "why": (f"'{hold}' '{risk}' (the FY{fy} 10-K's own words; no Sempra Energy or Sempra 10-K or annual report of FY2006-FY{fy} uses "
                 "the word cyclical, so DURABLE, the MU, SO, NEE, EIX and PCG rule)"),
         "listing_quote": LISTING[fy],
         "theme_quotes": {"CLOUD_absent": reads["CLOUD"]},
         "theme_reads": reads,
         "rows": [rcont, rng, rel, rgl, rtrev, rpti, rtax, rsh, rocf, rcapex, rdivp, rrep]}
    if excl:
        v["eps_excluded"] = {str(y): t for y, t in excl.items()}
    YR.clear()
    YR.update({y: ys[y] for y in ys})
    return v


NOTE = ("GAAP diluted EPS from continuing operations (Sempra's own statement line) for every year from 2021: the company's adjusted EPS "
        "also leaves out the foreign currency and inflation effects and the unrealized commodity derivative marks, which it 'expect[s] to occur in future periods' (recurring marks: the 2021 reading), so it is not the year excluding only "
        "one-offs; each GAAP year faces the AAPL FY2002 test and its mirror on the after-tax items its Q4 release lists other than those "
        "marks; 2011-2020 keep the company's adjusted EPS (each from the latest filing that prints the year excluding only listed one-offs: "
        "2020 $8.03 and 2019 $6.78 from the Q4 2020 release, not the Q4 2021 release's $8.00, which also leaves out the marks), each year "
        "from the latest filing that reports it")
c11, c12, c13, c14 = YR[2011]["eps"], YR[2012]["eps"], YR[2013]["eps"], YR[2014]["eps"]
c15, c16, c17, c18 = YR[2015]["eps"], YR[2016]["eps"], YR[2017]["eps"], YR[2018]["eps"]
c19, c20 = YR[2019]["eps"], YR[2020]["eps"]
assert [x[0] for x in (c11, c12, c13, c14, c15, c16, c17, c18, c19, c20)] == [4.36, 4.35, 4.18, 4.71, 5.17, 5.05, 5.42, 5.57, 6.78, 8.03]
OVER0 = {2011: c11, 2012: c12, 2013: c13, 2014: c14, 2015: c15, 2016: c16, 2017: c17, 2018: c18, 2019: c19, 2020: c20}

# the one-off tests (after tax, earnings attributable to common shares, from each Q4 release's full-year reconciliation; the marks left
# out as recurring): FY2021 is distorted by the AAPL FY2002 test, the others are kept
p86, p91, p97, p102, p108 = rp["SE86"], rp["SE91"], rp["SE97"], rp["SE102"], rp["SE108"]
Y21 = r"^Year ended December 31, 2021 \| Year ended December 31, 2020"
g21, rg21, _ = row(p86, r"Sempra GAAP Earnings", anchor=Y21)
al21, ral21, _ = row(p86, r"Impacts associated with Aliso Canyon litigation and regulatory ?matters", anchor=Y21, ncols=8)
db21, rdb21, _ = row(p86, r"Costs associated with early redemptions of debt", anchor=Y21, ncols=8)
tx21, rtx21, _ = row(p86, r"Net income tax expense related to the utilization of a deferred income tax asset", anchor=Y21, ncols=8)
rb21, rrb21, _ = row(p86, r"\(Earnings\) losses from investment in RBS Sempra Commodities LLP", anchor=Y21, ncols=8)
ad21, rad21, _ = row(p86, r"Sempra Adjusted Earnings\(2\)", anchor=Y21)
assert g21[0] == 1254 and (al21[3], db21[3], tx21[1], rb21[3]) == (1148, 122, 72, -50) and ad21[0] == 2637, (g21, al21, db21, tx21, rb21)
oo21 = al21[3] + db21[3] + tx21[1] + rb21[3]
assert oo21 == 1292 and oo21 > g21[0]
OOT = {"2021": (f"distorted (the AAPL FY2002 test): the Q4 2021 release's listed one-offs after tax, the Aliso Canyon litigation $1,148 "
                f"million, the early debt redemptions $122 million, the deferred tax asset's utilization $72 million less the RBS Sempra "
                f"Commodities benefit $50 million (${oo21:,.0f} million net), exceed the year's ${g21[0]:,.0f} million of earnings "
                "attributable to common shares, so its $4.01 is under half the year's EPS without them; the release's adjusted $8.43 also "
                "leaves out $91 million of recurring marks, and no figure excluding only the one-offs is published"),
       "2022": "the Aliso Canyon $199 million and the indefinite reinvestment tax $120 million ($319 million) against $2,094 million",
       "2023": "the Oncor rate base write-off $44 million less the RBS Sempra Commodities settlement $40 million ($4 million net) against $3,030 million",
       "2024": ("the regulatory disallowances $104 million and the TCJA foreign tax credit valuation allowance $330 million less the RBS "
                "Sempra Commodities dissolution $16 million ($418 million net) against $2,817 million"),
       "2025": ("the regulatory disallowances $457 million, the held-for-sale tax items $512 million and the TCJA foreign tax credit "
                "valuation allowance $78 million ($1,047 million) against $1,796 million: under the year's earnings, so its EPS is above "
                "half its EPS without them, kept")}
# each kept year's listed items, read from its own Q4 release (earnings column, after tax): (label, expected)
OOT_ROWS = {2022: (p91, [(r"Impact associated with Aliso Canyon litigation and regulatory matters", 199),
                         (r"Deferred income tax expense associated with the change in our indefinite reinvestment assertion related to the sale of NCI to ADIA", 120)], 2094),
            2023: (p97, [(r"Equity losses from write-off of rate base disallowances resulting from Public Utility Commission of Texas' final order in Oncor Electric Delivery Company LLC's comprehensive base rate review", 44),
                         (r"Earnings from investment in RBS Sempra Commodities LLP", -40)], 3030),
            2024: (p102, [(r"Impact from regulatory disallowances", 104), (r"Impact from foreign tax credit valuation allowance", 330),
                          (r"Earnings from investment in RBS Sempra Commodities LLP", -16)], 2817),
            2025: (p108, [(r"Impact from regulatory disallowances", 457), (r"Tax items related to assets held for sale", 512),
                          (r"Impact from foreign tax credit valuation allowance related to TCJA", 78)], 1796)}
for yr_, (pp, items, gaap) in OOT_ROWS.items():
    anc = rf"^Year ended December 31, {yr_} \| Year ended December 31, {yr_ - 1}"
    gv = row(pp, r"Sempra GAAP Earnings( and GAAP EPS)?", anchor=anc)[0][0]
    tot = 0
    for l_, want in items:
        vals = row(pp, l_, anchor=anc, ncols=(10 if yr_ >= 2024 else 8))[0]
        e = vals[3]
        assert e == want, (yr_, l_, vals)
        tot += e
    assert gv == gaap and 2 * abs(tot) < gaap + tot, (yr_, gv, tot, "kept: reported EPS above half the year's EPS without the items")

FY21_NOTE = ("2021 is excluded as distorted (the AAPL FY2002 test on the Q4 2021 release's listed after-tax one-offs: $1,292 million "
             "against $1,254 million of earnings), as the latest year and then a gap; its days leave the P/E window")
V = []
V.append(vintage(2021, dict(OVER0), {2021: OOT["2021"]},
                 NOTE + "; " + FY21_NOTE + "; 2019 $6.78 and 2020 $8.03 as decided (the FY2021 10-K's continuing $6.13 and $6.58 shown only)"))
o22 = {k: v for k, v in OVER0.items() if k >= 2013}
V.append(vintage(2022, o22, {2021: OOT["2021"]},
                 NOTE + "; " + FY21_NOTE + "; 2022 GAAP $6.62 kept (" + OOT["2022"] + ")"))
o23 = {k: v for k, v in OVER0.items() if k >= 2014}
V.append(vintage(2023, o23, {2021: OOT["2021"]},
                 NOTE + "; " + FY21_NOTE + "; 2021-2023 on the FY2023 10-K's post-split share basis (2022 $3.31, kept: " + OOT["2022"]
                 + "; 2023 $4.79, kept: " + OOT["2023"] + "); the earlier years as their own filings print them, before the 2023 split"))
o24 = {k: v for k, v in OVER0.items() if k >= 2015}
V.append(vintage(2024, o24, {2021: OOT["2021"]},
                 NOTE + "; " + FY21_NOTE + "; 2024 GAAP $4.42 kept (" + OOT["2024"] + ")"))
o25 = {k: v for k, v in OVER0.items() if k >= 2016}
V.append(vintage(2025, o25, {2021: OOT["2021"]},
                 NOTE + "; " + FY21_NOTE + "; 2025 GAAP $2.75 kept (" + OOT["2025"] + ")"))
for v_ in V:
    assert min(int(y) for y in v_["revenue_usd_b"]) == int(v_["fy_label"][2:]) + 2000 - 9
assert [v_["eps_normalized"].get("2022") for v_ in V] == [None, 6.62, 3.31, 3.31, 3.31]
assert [v_["eps_normalized"][v_["fy_label"].replace("FY", "20")] if v_["fy_label"] != "FY21" else None for v_ in V] == [None, 6.62, 4.79, 4.42, 2.75]

# ── the prints: each 8-K exhibit 99.1's Table A (statements of operations) and Table D (segment earnings), the quarter's own
# three-month columns; the EPS signal as reported (the adjusted EPS also leaves out the recurring marks) ──
PRINTS = []
TA, TD = r"^Table A$", r"^Table D$"
EPS_HEAD = r"^Diluted (EPS|earnings( \(losses\))? per common share|\(losses\) earnings per common share):$"
EPS_SUB = r"(\(Losses\) earnings|Earnings( \(losses\))?)( attributable to common shares)?"
SDGE, SCG, CAL = r"(San Diego Gas & Electric|SDG&E)", r"(Southern California Gas|SoCalGas)", r"Sempra California"
ADJ_SENT = re.compile(r"On an adjusted basis, (the company['’]s )?(first|second|third|fourth)[- ]quarter[^.]*?\$(\d+\.\d\d) per diluted share,? "
                      r"compared to[^.]*?\$(\d+\.\d\d),? per diluted share[^.]*\.")
QW = {1: "first", 2: "second", 3: "third", 4: "fourth"}
MARKS_TEXT = {}
for sid, acc, qtr, fy, qn, rel, nxt in REL:
    p = rp[sid]
    ls = lines(p)
    ta = next(k for k, l_ in enumerate(ls) if re.match(TA, l_))
    ng, rng, _ = row(p, "Natural gas", anchor=TA)
    el, rel_, _ = row(p, "Electric", anchor=TA)
    gl, rgl, _ = row(p, "Energy-related businesses", anchor=TA)
    rev, rrev, _ = row(p, REVR, anchor=TA)
    ur = [a + b for a, b in zip(ng, el)]
    assert abs(ur[0] + gl[0] - rev[0]) < 0.5 and abs(ur[1] + gl[1] - rev[1]) < 0.5, (qtr, "revenue lines")
    pti, rpti, _ = row(p, PTI, anchor=TA)
    tac = next(k for k in range(ta, len(ls)) if re.match(r"^Table A \(Continued\)", ls[k]))
    head = next(k for k in range(ta, tac) if re.match(EPS_HEAD, ls[k]) and "|" not in ls[k])
    eg, reg, _ = row(p, EPS_SUB, start=head)
    sh, rsh, _ = row(p, r"Weighted-average (common )?shares outstanding", start=head)
    assert len(eg) == len(sh) == len(rev), (qtr, eg, sh)
    ncol = 2 if qn == 1 else 4
    cal = row(p, CAL, anchor=TD, ncols=ncol, need=False)
    if cal:
        u, rcal, _ = cal
        assert len(u) == ncol
        u_q, u_q0 = u[0], u[1]
        urows = {"sempra_california": rcal}
        unote = f"Sempra California (San Diego Gas & Electric plus Southern California Gas, one segment from the Q4 2023 release) "
    else:
        sd, rsd, _ = row(p, SDGE, anchor=TD, ncols=ncol)
        sc, rsc, _ = row(p, SCG, anchor=TD, ncols=ncol)
        assert len(sd) == len(sc) == ncol, (qtr, sd, sc)
        u_q, u_q0 = sd[0] + sc[0], sd[1] + sc[1]
        urows = {"sdge": rsd, "socalgas": rsc}
    raw = {"rev_m": rev[0], "rev_prior_m": rev[1], "urev_m": ur[0], "urev_prior_m": ur[1], "pti_m": pti[0], "pti_prior_m": pti[1],
           "util_m": u_q, "util_prior_m": u_q0, "eps_q": eg[0], "eps_q_prior": eg[1], "dil_sh_m": round(sh[0] / 1000, 3)}
    if not cal:
        raw.update(sdge_m=sd[0], socalgas_m=sc[0])
    rows_ = {"natural_gas": rng, "electric": rel_, "revenues": rrev, "pretax": rpti, "shares": rsh, "eps": reg, **urows}
    usd = lambda x: f"${x:.2f}" if x >= 0 else f"$({-x:.2f})"
    m = lambda x: f"${x:,.0f}M" if x >= 0 else f"$({-x:,.0f})M"
    js = joined(p)
    adj = [mm for mm in ADJ_SENT.finditer(js) if mm.group(2) == QW[qn]]
    assert len(adj) >= 1, (qtr, "adjusted EPS sentence")
    sent = quote(p, adj[0].group(0))
    a1, a0 = float(adj[0].group(3)), float(adj[0].group(4))
    rows_["eps_adj_unused"] = sent
    eps_note = (f"diluted {usd(eg[0])} vs {usd(eg[1])} (as reported: the release's adjusted {usd(a1)} vs {usd(a0)} also leaves out the "
                "foreign currency and inflation effects and the unrealized derivative marks, which recur)")
    if sid == "SE96":
        eps_note += "; 'All share and per share information in this release, including the guidance ranges, reflects the two-for-one split of Sempra’s common stock'"
        quote(p, "All share and per share information in this release, including the guidance ranges, reflects the two-for-one split of Sempra’s common stock")
    ptm, ptm0 = mg(pti[0], rev[0]), mg(pti[1], rev[1])
    util_note = ((unote if cal else "the California utilities' net income (SDG&E " + m(sd[0]) + ", SoCalGas " + m(sc[0]) + ") ")
                 + f"{m(u_q)} vs {m(u_q0)}")
    pr = {
        "quarter": qtr, "fy": fy, "q": qn, "published": SOURCES[sid]["published"], "source": sid, "release": rel,
        "release_time": SOURCES[sid]["filed"], "raw": raw, "rows": rows_,
        "sales_b": round(rev[0] / 1000, 3), "sales_pct": g1(rev[1], rev[0]),
        "util_pct": g1(u_q0, u_q), "urev_pct": g1(ur[1], ur[0]),
        "ptm": ptm, "ptm_bp": round((ptm - ptm0) * 100, 1),
        "eps_q": eg[0], "eps_q_prior": eg[1], "eps_pct": g1(eg[1], eg[0]), "diluted_shares_m": round(sh[0] / 1000, 3),
        "shares_note": "diluted, the quarter's weighted average",
        "sales_note": f"total revenues {m(rev[0])} vs {m(rev[1])} a year earlier",
        "util_note": util_note,
        "urev_note": (f"Utilities revenues, Table A's natural gas and electric rows: {m(ng[0])} and {m(el[0])} vs {m(ng[1])} and "
                      f"{m(el[1])}"),
        "margin_note": f"income before income taxes {m(pti[0])} ({ptm:.2f}% of revenues) vs {m(pti[1])} ({ptm0:.2f}%)",
        "eps_note": eps_note,
        "div_note": "the release's statement of operations prints no dividend row",
        "next_print": nxt, "source_title": f"Sempra {qtr} results (8-K exhibit 99.1)"}
    PRINTS.append(pr)
EXP = {"Q4 2021": (1.90, 1.43), "Q1 2022": (1.93, 2.87), "Q2 2022": (1.77, 1.37), "Q3 2022": (1.53, -2.03), "Q4 2022": (1.39, 1.90),
       "Q1 2023": (3.07, 1.93), "Q2 2023": (1.91, 1.77), "Q3 2023": (1.14, 0.77), "Q4 2023": (1.16, 0.69), "Q1 2024": (1.26, 1.53),
       "Q2 2024": (1.12, 0.95), "Q3 2024": (1.00, 1.14), "Q4 2024": (1.04, 1.16), "Q1 2025": (1.39, 1.26), "Q2 2025": (0.71, 1.12),
       "Q3 2025": (0.12, 1.00), "Q4 2025": (0.54, 1.04), "Q1 2026": (1.58, 1.39), "Q2 2026": (1.21, 0.71), "Q3 2026": (1.34, 0.12)}
for p_ in PRINTS:
    assert (p_["eps_q"], p_["eps_q_prior"]) == EXP[p_["quarter"]], (p_["quarter"], p_["eps_q"], p_["eps_q_prior"])
MARKS_WORDS = quote(rp["SE88"], "This non-GAAP financial measure also excludes the impact from foreign currency and inflation effects and "
                    "associated undesignated derivatives and unrealized gains and losses on commodity derivatives, which we expect to occur in "
                    "future periods, and which can vary significantly from one period to the next.")
MARKS_Q421 = quote(rp["SE86"], "These non-GAAP financial measures also exclude the impact from foreign currency and inflation effects and "
                   "associated undesignated derivatives and unrealized gains and losses on commodity derivatives, which we expect to occur in "
                   "future periods, and which can vary significantly from one period to the next.")
for p_ in PRINTS:      # each print quotes a filing public by its own date
    p_["eps_note"] += (f"; the Q4 2021 release: '{MARKS_Q421}'" if p_["source"] == "SE86" else f"; the Q1 2022 release: '{MARKS_WORDS}'")

# ── EPS guides: the latest earnings-per-share range for the year as each filing states it; a year's range is used as published until a
# filing states that the year's adjusted range leaves out the recurring marks ('basis_statements', each year's first: its Q1 release,
# or for 2026 the 8-K of 2025-12-19); the GAAP range the same filings publish is then the guide ('basis': 'GAAP', the 2021 rule) ──
G = []


def guide(fy, sid, doc, rng, q_, note=None, basis=None):
    g = {"fy": fy, "published": SOURCES[sid]["published"], "source": sid, "doc": doc, "eps_guide": rng, "quote": quote(rp[sid], q_)}
    if note:
        g["note"] = note
    if basis:
        g["basis"] = basis
    G.append(g)


AP = "the range as published: no filing by this date states its basis"
GP = "GAAP: the adjusted range also leaves out the recurring marks"
guide(2022, "SE86", "Q4 2021 release", [8.10, 8.70], "Sempra is reaffirming its full-year 2022 earnings per common share (EPS) guidance range of "
      "$8.10 to $8.70", AP + " (first given in the Q2 2021 release)")
guide(2022, "SE88", "Q1 2022 release", [7.11, 7.71], "Sempra is updating its full-year 2022 GAAP earnings per common share (EPS) guidance range "
      "to $7.11 to $7.71, affirming its full-year 2022 adjusted EPS guidance range of $8.10 to $8.70", GP, "GAAP")
guide(2022, "SE89", "Q2 2022 release", [6.90, 7.50], "Sempra is updating its full-year 2022 GAAP earnings per common share (EPS) guidance range "
      "to $6.90 to $7.50.", GP + " (the release guides 'to the high end' of the adjusted $8.10 to $8.70)", "GAAP")
guide(2022, "SE90", "Q3 2022 release", [7.07, 7.37], "Sempra is updating its full-year 2022 GAAP EPS guidance range to $7.07 to $7.37.",
      GP + " (raised to $8.70 to $9.00)", "GAAP")
guide(2023, "SE91", "Q4 2022 release", [8.60, 9.20], "Sempra is reaffirming its full-year 2023 earnings per common share (EPS) guidance range of "
      "$8.60 to $9.20.", AP + " (first given in the Q4 2021 release)")
guide(2023, "SE93", "Q1 2023 release", [8.76, 9.36], "Sempra is updating its full-year 2023 GAAP earnings per common share (EPS) guidance range "
      "of $8.76 to $9.36, affirming its full-year 2023 adjusted EPS guidance range of $8.60 to $9.20", GP, "GAAP")
guide(2023, "SE95", "Q2 2023 release", [8.78, 9.38], "Given the strength of the company’s financial performance in the first half of this year, "
      "Sempra is updating its full-year 2023 GAAP earnings per common share (EPS) guidance range to $8.78 to $9.38 and affirming its "
      "full-year 2023 adjusted EPS guidance range of $8.60 to $9.20.", GP + " (before the two-for-one split)", "GAAP")
guide(2023, "SE96", "Q3 2023 release", [4.44, 4.74], "Sempra is updating its full-year 2023 GAAP EPS guidance range to $4.44 to $4.74.",
      GP + " (on the post-split basis; the release expects 'at or above the high-end' of the adjusted $4.30 to $4.60)", "GAAP")
guide(2024, "SE97", "Q4 2023 release", [4.60, 4.90], "Sempra is narrowing its full-year 2024 earnings-per-common share (EPS) guidance range to "
      "$4.60 to $4.90", AP + " (first given in the Q1 2023 release)")
guide(2024, "SE99", "Q1 2024 release", [4.52, 4.82], "Sempra is updating its full-year 2024 GAAP earnings per common share (EPS) guidance range "
      "to $4.52 to $4.82 reflecting actual results through the first quarter, affirming its full-year 2024 adjusted EPS guidance range of "
      "$4.60 to $4.90", GP, "GAAP")
guide(2024, "SE100", "Q2 2024 release", [4.74, 5.04], "Sempra is updating its full-year 2024 GAAP earnings-per-common share (EPS) guidance range "
      "to $4.74 to $5.04 reflecting actual results through the second quarter", GP, "GAAP")
guide(2024, "SE101", "Q3 2024 release", [4.86, 5.16], "Sempra is updating its full-year 2024 GAAP earnings-per-common share (EPS) guidance range "
      "to $4.86 to $5.16 reflecting actual results through the third quarter", GP, "GAAP")
guide(2025, "SE102", "Q4 2024 release", [4.30, 4.70], "Due to recent and planned regulatory matters and the backdrop of a higher-cost environment, "
      "Sempra is revising its full-year 2025 earnings-per-common share (EPS) guidance range to $4.30 to $4.70.", AP + " (first given in the "
      "Q4 2023 release at $4.90 to $5.25)")
guide(2025, "SE104", "Q1 2025 release", [4.25, 4.65], "Sempra is updating its full-year 2025 GAAP earnings-per-common-share (EPS) guidance range "
      "to $4.25 – $4.65, reflecting actual results through the first quarter", GP + " (and, from 2025, interest rate derivative marks)", "GAAP")
guide(2025, "SE105", "Q2 2025 release", [4.05, 4.45], "Sempra is updating its full-year 2025 GAAP earnings-per-common-share (EPS) guidance range "
      "of $4.05 to $4.45, reflecting actual results through the second quarter", GP, "GAAP")
guide(2025, "SE106", "Q3 2025 release", [3.05, 3.45], "Sempra is updating its full-year 2025 GAAP earnings-per-common-share (EPS) guidance range "
      "of $3.05 to $3.45, reflecting actual results through the third quarter", GP + " (with the held-for-sale tax items in, as published)", "GAAP")
quote(rp["SE107k"], "Sempra is updating its full-year 2025 EPS guidance range computed in accordance with generally accepted accounting "
      "principles in the United States of America (“GAAP”) to $2.38-$2.78")
guide(2025, "SE107", "8-K of 2025-12-19", [2.38, 2.78], "Sempra GAAP EPS Guidance Range | 2.38 | to | 2.78",
      GP + " (the 8-K's Item 7.01: 'Sempra is updating its full-year 2025 EPS guidance range computed in accordance with generally accepted "
      "accounting principles in the United States of America (“GAAP”) to $2.38-$2.78', with the estimated Track 2 charge in, as published)",
      "GAAP")
guide(2026, "SE110", "Q1 2026 release", [4.87, 5.37], "Sempra is updating its full-year 2026 GAAP earnings-per-common share (EPS) guidance range "
      "to $4.87 to $5.37, reflecting actual results through the first quarter", GP, "GAAP")
guide(2026, "SE111", "Q2 2026 release", [5.02, 5.55], "Sempra is updating its full-year 2026 GAAP earnings-per-common share (EPS) guidance range "
      "to $5.02 to $5.55, reflecting actual results through the second quarter", GP, "GAAP")
guide(2026, "SE112", "Q3 2026 release", [7.41, 8.41], "Sempra is updating its full-year 2026 GAAP earnings-per-common share (EPS) guidance range "
      "to $7.41 to $8.41, reflecting strong results through the third quarter", GP + " (with the gain on the Ecogas sale and the expected "
      "gain on the SI Partners sale in, as published: no range excluding only them is published)", "GAAP")
# each year's first statement that its adjusted range leaves out the recurring marks
BW = {2022: ("SE88", "Q1 2022 release", MARKS_WORDS),
      2023: ("SE93", "Q1 2023 release", "This non-GAAP financial measure also excludes the impact from foreign currency and inflation effects "
             "on our monetary positions in Mexico and unrealized gains and losses on commodity derivatives, which we expect to occur in future "
             "periods, and which can vary significantly from one period to the next."),
      2024: ("SE99", "Q1 2024 release", "This non-GAAP financial measure also excludes the impact from foreign currency and inflation on our "
             "monetary positions in Mexico and net unrealized gains and losses on commodity derivatives for the three months ended March 31, "
             "2024, which we expect to occur in future periods, and which can vary significantly from one period to the next."),
      2025: ("SE104", "Q1 2025 release", "This non-GAAP financial measure also excludes the impact from foreign currency and inflation on our "
             "monetary positions in Mexico and net unrealized gains and losses on commodity and interest rate derivatives for the three months "
             "ended March 31, 2025, which we expect to occur in future periods, and which can vary significantly from one period to the next."),
      2026: ("SE107", "8-K of 2025-12-19", "These non-GAAP financial measures also exclude the impact from foreign currency and inflation on our "
             "monetary positions in Mexico and net unrealized gains and losses on commodity and interest rate derivatives, which we expect to "
             "occur in future periods, and which can vary significantly from one period to the next.")}
BASIS = [{"fy": fy_, "published": SOURCES[s]["published"], "source": s, "doc": d, "quote": quote(rp[s], q_),
          "what": "the foreign currency and inflation effects and the unrealized derivative marks (recurring marks)",
          "note": ("the adjusted range leaves out marks the company expects in future periods, recurring items (the 2021 reading), so it is "
                   "not the company's figure excluding only one-offs; a GAAP range of the year, where published, is the guide")}
         for fy_, (s, d, q_) in sorted(BW.items())]
# the 2026 adjusted range is reaffirmed with no GAAP range until the Q1 2026 release
quote(rp["SE108"], "Today, Sempra is affirming its full-year 2026 adjusted earnings-per-common share (EPS) guidance range of $4.80 to $5.30, "
      "which is not reconcilable to full-year 2026 GAAP EPS guidance range for the reasons described in Table A.")
quote(rp["SE107k"], "Sempra is also affirming its full-year 2026 adjusted EPS guidance range of $4.80-$5.30")
G.append({"fy": 2026, "published": SOURCES["SE108"]["published"], "source": "SE108", "doc": "Q4 2025 release", "eps_guide": [4.80, 5.30],
          "quote": "Today, Sempra is affirming its full-year 2026 adjusted earnings-per-common share (EPS) guidance range of $4.80 to $5.30, "
                   "which is not reconcilable to full-year 2026 GAAP EPS guidance range for the reasons described in Table A.",
          "note": "adjusted: display only (the 8-K of 2025-12-19 states its basis), no GAAP range given"})
G.sort(key=lambda g: (g["published"], g["fy"]))
# guidance for later years recorded in the text only (never a current year in this range)
quote(rp["SE108"], "Sempra is also announcing a full-year 2027 EPS guidance range of $5.10 to $5.70.")

# ── the split, the name change and the dividends ──
SPLIT_Q = quote(rp["SE95"], "Sempra today announced that its Board of Directors has declared a two-for-one stock split in the form of a 100% "
                "stock dividend. Each stockholder of record at the close of business on August 14, 2023, will receive one additional share of "
                "common stock for every then-held share of common stock, to be distributed after the close of trading on August 21, 2023. "
                "The company expects its common stock to begin trading at the split-adjusted price on August 22, 2023.")
SPLITS = [{"published": SOURCES["SE95"]["published"], "effective": "2023-08-22", "ratio": 2.0, "source": "SE95", "quote": SPLIT_Q,
           "note": ("Yahoo's split date; per-share facts published before it are divided by 2 and share counts multiplied by 2 from it, "
                    "prices as traded (the WEC, MNST and NFLX encoding)")}]
NAME_Q = quote(rp["SE94"], "reflect the change of the Company’s legal name to Sempra; and")
quote(rp["SE94"], "approved an amendment to the Company’s Articles of Incorporation to change the Company’s legal name;")
NAMES = [{"published": SOURCES["SE94"]["published"], "name": "Sempra", "source": "SE94",
          "note": f"the 8-K of 2023-05-16 (the 2023 annual meeting): '{NAME_Q}' (registrant 'SEMPRA', former name 'SEMPRA ENERGY')"}]
RAISE = {
    "SE86": (1.145, "Sempra’s board of directors declared a $1.145 per share quarterly dividend on the company's common stock"),
    "SE91": (1.19, "Sempra’s board of directors declared a $1.19 per share quarterly dividend on the company's common stock"),
    "SE97": (0.62, "Sempra’s board of directors declared a $0.62 per share quarterly dividend on the company's common stock"),
    "SE102": (0.645, "Sempra’s board of directors declared a $0.645 per share quarterly dividend on the company's common stock"),
    "SE108": (0.6575, "Sempra's board of directors declared a $0.6575 per share quarterly dividend on the company's common stock"),
}
DIV = []
for p_ in PRINTS:
    s = p_["source"]
    if s in RAISE:
        q_, sent = RAISE[s]
        DIV.append({"published": p_["published"], "quarterly": q_, "source": s,
                    "note": f"${q_:g} a quarter, ${q_ * 4:.2f} a year: the {p_['quarter']} release: '{quote(rp[s], sent)}'"})
assert [d["quarterly"] for d in DIV] == [1.145, 1.19, 0.62, 0.645, 0.6575]

# ── the sheet ──
f["sources"].update(SOURCES)
f["history_vintages"] += V
f["prints"] += PRINTS
f["eps_guides"] += G
f["dividends"] += DIV
f["basis_statements"] += BASIS
f["splits"] += SPLITS
f["company_names"] += NAMES
f["one_off_tests"].update({k: v for k, v in OOT.items() if k != "2021"})
f["eps_notes"]["2021"] = OOT["2021"]
f["_doc"] = old["_doc"].replace("gen_sre_1821.py (2018-2021)", "gen_sre_1821.py (2018-2021) and gen_sre_2226.py (2022-2026)")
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
ck = A.checklist or os.path.join(SP, "checklist_sre_2226.json")
with open(ck, "w", encoding="utf-8") as fh:
    json.dump(CHECK, fh, ensure_ascii=False, indent=1)
for v in V:
    print(v["fy_label"], v["published"], {y: v["eps_normalized"].get(y) for y in sorted(v["revenue_usd_b"])[-5:]}, v["tax_rate"])
for p_ in PRINTS:
    print(p_["quarter"], p_["published"], p_["sales_pct"], p_["util_pct"], p_["urev_pct"], p_["ptm_bp"], p_["eps_q"], p_["eps_q_prior"], p_["eps_pct"])
print(f"wrote {out}: {len(SOURCES)} new sources, {len(V)} vintages, {len(PRINTS)} prints, {len(G)} guides; "
      f"checklist {ck} ({sum(len(s) for s in CHECK.values())} strings)")
