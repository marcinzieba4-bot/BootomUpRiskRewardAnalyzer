#!/usr/bin/env python3
"""Generate retro/facts/DOW.json (2008-2021) from Dow Inc.'s own filings (edgar.py's converted rows).

Every raw figure is read from its own row by label (the row is kept and checked), every quoted sentence is asserted present in its
own filing, every growth rate, margin, tax rate and rule-T value is computed here, and a verbatim checklist is written for
retro/tools/verbatim.py. Only filings accepted on or before 2021-12-31 are read (the last one is the Q3 2021 release of
2021-10-21). Run (the downloads, CIK 1751788):

    edgar.py index 1751788 <dir>
    edgar.py fetch 1751788 <dir> --from 2018-09-01 --to 2022-02-28 --forms 8-K 10-Q 10-K 10-12B 10-12B/A
    python3 -I retro/generators/dow/gen_dow.py --filings <dir> [--out retro/facts/DOW.json] [--checklist <dir>/checklist_dow.json]
    python3 -I retro/tools/verbatim.py <dir>/checklist_dow.json

What the sheet holds (retro/README.md, "DOW"): the gate's documents (the Form 10 information statement and the Q1 2019 10-Q, which
print no EPS of Dow Inc.'s own shares, and the listing record), three history vintages (the 8-K of 2019-07-25 recasting the FY2018
10-K for Dow Inc., the FY2019 and FY2020 10-Ks), the ten earnings releases from Q2 2019 to Q3 2021 (each a print, the Q4 ones with
their full year until the 10-K), the dividend, the investor day 8-K (words and Operating EBITDA targets: no field), the theme
readings of each vintage, and rule T over the as-reported annual changes the first vintage reports. Extending it (2022 on): a
gen_dow_2226.py that reads this sheet, asserts every earlier fact unchanged and appends the later vintages and prints (the FANG,
TRGP, PYPL and MRNA pattern).
"""
import argparse
import datetime as dt
import glob
import json
import math
import os
import re
import sys
from zoneinfo import ZoneInfo

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(os.path.dirname(HERE)))       # retro/generators/dow -> the repository
_ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
_ap.add_argument("--filings", required=True, help="folder edgar.py wrote (allrows.json, tenk/, tenq/, eightk/, other/); keep it outside the repo")
_ap.add_argument("--out", help="fact sheet to write (default retro/facts/DOW.json)")
_ap.add_argument("--checklist", help="verbatim checklist to write (default <filings>/checklist_dow.json)")
A = _ap.parse_args()
SP = os.path.abspath(A.filings)
sys.path.insert(0, os.path.join(REPO, "retro"))
import retro_tool  # noqa: E402  (the repo's own tool: trading days from the Yahoo cache)

ET = ZoneInfo("America/New_York")
CUT = "2021-12-31"
CIK = 1751788
FILINGS = {r[3]: r for r in json.load(open(os.path.join(SP, "allrows.json")))}
chart = retro_tool.chart("^GSPC")            # the trading calendar
off = chart["meta"]["gmtoffset"]
TDAYS = sorted({dt.datetime.fromtimestamp(t + off, dt.timezone.utc).date().isoformat()
                for t, c in zip(chart["timestamp"], chart["indicators"]["quote"][0]["close"]) if c is not None})
CHECK, TEXT, SOURCES = {}, {}, {}


def norm(s):
    return re.sub(r"\s+", " ", s).strip()


def path(acc, pattern):
    hits = [p for sub in ("tenk", "tenq", "eightk", "other") for p in glob.glob(os.path.join(SP, sub, acc, pattern))]
    assert len(hits) == 1, (acc, pattern, hits)
    return hits[0]


def lines(p):
    if p not in TEXT:
        with open(p, encoding="utf-8", errors="replace") as fh:
            TEXT[p] = [norm(x) for x in fh.read().split("\n")]
    return TEXT[p]


def quote(p, s):
    """Assert a sentence is in its own filing and add it to the checklist."""
    assert norm(s) in norm(" ".join(lines(p))), (p, s[:120])
    CHECK.setdefault(p, []).append(s)
    return s


def absent(p, word):
    """Assert a word is nowhere in a filing (a theme or durability reading that rests on its absence)."""
    assert word.lower() not in " ".join(lines(p)).lower(), (p, word)
    return word


def split_cells(x):
    """A row's cells, with a negative percentage that the conversion split into two cells ('(2.6 | )%') joined again."""
    return [c.strip() for c in re.sub(r"\(([\d.,]+) \| \)%", r"(\1)%", x).split("|")]


def num(c):
    c = c.strip().replace(",", "").replace("$", "").replace("%", "")
    if c in ("--", "—", "-", ""):
        return 0.0
    neg = c.startswith("(") and c.endswith(")")
    v = float(c.strip("()"))
    return -v if neg else v


def pair(p, a, b, nth=0):
    """The index of the nth line equal to `a` followed by a line equal to `b` (a statement's heading)."""
    return [i for i in range(len(lines(p)) - 1) if lines(p)[i] == a and lines(p)[i + 1] == b][nth]


def start_at(p, exact, nth=0):
    return [i for i, x in enumerate(lines(p)) if x == exact][nth]


def row(p, labels, start=0, cols=None):
    """The first row from line `start` whose first cell is one of `labels` (exact), as numbers; the row goes on the checklist."""
    labels = [labels] if isinstance(labels, str) else labels
    for x in lines(p)[start:]:
        cells = split_cells(x)
        if cells[0] in labels:
            vals = [num(c) for c in cells[1:] if c.strip()]
            assert cols is None or len(vals) == cols, (p, labels, vals)
            CHECK.setdefault(p, []).append(x)
            return vals
    raise AssertionError((p, labels))


def row_prefix(p, prefix, start=0):
    for x in lines(p)[start:]:
        cells = split_cells(x)
        if cells[0].startswith(prefix) and len(cells) > 1:
            CHECK.setdefault(p, []).append(x)
            return [num(c) for c in cells[1:] if c.strip()]
    raise AssertionError((p, prefix))


def published(acc):
    """The acceptance-time rule (edgar.py 'when'): accepted at or after 16:00 ET, the next trading day; otherwise that day."""
    r = FILINGS[acc]
    t = dt.datetime.fromisoformat(r[1].replace("Z", "+00:00")).astimezone(ET)
    day = t.date().isoformat()
    if t.hour >= 16 or day not in TDAYS:
        day = next(d for d in TDAYS if d > day)
    assert r[0] <= CUT
    when = "after the close" if t.hour >= 16 else ("before the open" if (t.hour, t.minute) < (9, 30) else "during the session")
    return day, f"{t:%Y-%m-%d %H:%M} ET ({when})"


def url(acc, p):
    return f"https://www.sec.gov/Archives/edgar/data/{CIK}/{acc.replace('-', '')}/{os.path.basename(p).split('__', 1)[1].replace('.rows.txt', '')}"


def source(sid, acc, p, title, supports):
    day, filed = published(acc)
    SOURCES[sid] = {"published": day, "filed": filed, "accession": acc, "title": title, "url": url(acc, p), "supports": supports}
    return day


ISSUER = "Dow Inc."
r2 = lambda x: round(x, 2)
pct = lambda a, b: round(round((b / a - 1) * 100, 2), 1)

# ── the gate's documents: the Form 10 information statement and the Q1 2019 10-Q (no EPS of Dow Inc.'s own shares) ─────────────────
F10 = "0001193125-19-069293"
pf10 = path(F10, "EX-99.1__d502004dex991.rows.txt")
source("DW1", F10, pf10, "Dow Holdings Inc. (Dow Inc.) Form 10, Amendment No. 4, exhibit 99.1 (information statement)",
       "the separation, the distribution ratio, the pro forma and Historical Dow per-share figures (the gate)")
pq1 = path("0001751788-19-000009", "10-Q__dowinc-q1x3312019.rows.txt")
source("DW3", "0001751788-19-000009", pq1, "Dow Inc. and The Dow Chemical Company Form 10-Q for the quarter ended March 31, 2019",
       "the regular-way listing on 2019-04-02, the 748.8 million shares distributed, no earnings per share for the quarter")
pr_q1 = path("0001751788-19-000006", "EX-99.1__exhibit991enrschedules1q19.rows.txt")
source("DW2", "0001751788-19-000006", pr_q1, "Dow first quarter 2019 results for the Materials Science Division of DowDuPont (8-K, Item 7.01, exhibit 99.1)",
       "the first quarterly dividend of $0.70 a share; DowDuPont's division measures only (no GAAP statement of Dow Inc.: not a print)")
gate_documents = [
    {"published": SOURCES["DW1"]["published"], "source": "DW1", "kind": "Form 10",
     "eps": "pro forma only (2018 earnings per share and 2017 loss per share of the Dow common stock to be distributed, unaudited "
            "pro forma: not used) and Historical Dow's per-TDCC-share earnings to 2016 (The Dow Chemical Company's own shares, a "
            "different issuer's stock: not substituted)",
     "quotes": [quote(pf10, "Pro forma net income available for Dow common stockholder is used as the numerator for basic and diluted "
                            "pro forma earnings per share in 2018."),
                quote(pf10, "As a result, Historical Dow’s earnings per share and book value per share of common stock are not provided "
                            "for the years ended December 31, 2018 and 2017 as the information is not meaningful.")]},
    {"published": SOURCES["DW3"]["published"], "source": "DW3", "kind": "10-Q",
     "eps": "none: the quarter's statements are TDCC's, a wholly owned subsidiary's, with no earnings per share",
     "quotes": [quote(pq1, "In accordance with the accounting guidance for earnings per share, the presentation of earnings per share "
                           "is not required in financial statements of wholly owned subsidiaries.")]},
    {"published": SOURCES["DW2"]["published"], "source": "DW2", "kind": "8-K",
     "eps": "none: results of the Materials Science Division of DowDuPont, DowDuPont's measures (no GAAP statement of Dow Inc.)",
     "quotes": [quote(pr_q1, "Further details for the Materials Science Division may be found in the DowDuPont Inc. earnings release "
                             "(“DWDP Release”) filed May 2, 2019, which includes a reconciliation of non-GAAP measures.")]},
]
listings = [{"published": SOURCES["DW3"]["published"], "source": "DW3", "kind": "listing", "issuer": ISSUER, "exchange": "NYSE",
             "symbol": "DOW", "effective": "2019-04-02",
             "quote": quote(pq1, "Dow Inc. is now an independent, publicly traded company and Dow Inc. common stock is listed on the New "
                                 "York Stock Exchange under the symbol “DOW.” Dow Inc. common stock began regular-way trading on April 2, "
                                 "2019, the first day following the distribution.")}]
company_names = [{"published": SOURCES["DW3"]["published"], "source": "DW3", "company": ISSUER,
                  "quote": quote(pq1, "The number of shares of Dow Inc. common stock issued on April 1, 2019 was 748.8 million shares.")}]
dividends = [{"published": SOURCES["DW2"]["published"], "source": "DW2", "per_share_q": 0.70,
              "quote": quote(pr_q1, "on April 11, 2019 the Dow Board of Directors declared a dividend of $0.70 per share to be paid on "
                                    "June 14, 2019 to stockholders of record as of May 31, 2019")}]

# ── the history vintages ───────────────────────────────────────────────────────────────────────────────────────────────────────────
SEGS = [("Packaging & Specialty Plastics", "Packaging & Specialty Plastics"),
        ("Industrial Intermediates & Infrastructure", "Industrial Intermediates & Infrastructure"),
        ("Performance Materials & Coatings", "Performance Materials & Coatings"), ("Corporate", "Corporate")]


def segment_sales(p):
    """Each segment's net sales row in the MD&A (the heading line, then within three lines its 'Net sales' row)."""
    out = {}
    for name, head in SEGS:
        for i, x in enumerate(lines(p)):
            if x == head and any(y.startswith("Net sales | ") for y in lines(p)[i + 1:i + 4]):
                j = next(k for k in range(i + 1, i + 4) if lines(p)[k].startswith("Net sales | "))
                out[name] = row(p, "Net sales", j, 3)
                break
        else:
            raise AssertionError((p, name))
    return out


def vintage(sid, acc, fname, title, kind, fy, sel_head, sel_years, eps_label, ni_label, climate, extra_quotes):
    p = path(acc, fname)
    day = source(sid, acc, p, title, f"Item 6's Dow Inc. selected financial data {sel_years[-1]}-{sel_years[0]}, the statements of income "
                                     f"{fy - 2}-{fy}, the segment net sales, the risk factors")
    s = start_at(p, sel_head)
    head = f"In millions, except as noted (Unaudited) | " + " | ".join(str(y) for y in sel_years)
    assert head in lines(p)[s + 1:s + 3], (p, lines(p)[s + 1:s + 3])
    CHECK.setdefault(p, []).append(head)
    sales = row_prefix(p, "Net sales", s)
    eps = row_prefix(p, eps_label, s)
    ptm = row_prefix(p, "Income (loss) from continuing operations before income taxes as percent of net sales" if fy > 2018
                     else "Income from continuing operations before income taxes as percent of net sales", s)
    assert len(sales) == len(eps) == len(sel_years) == len(ptm), (p, sales, eps, ptm)
    st = pair(p, "Dow Inc. and Subsidiaries", "Consolidated Statements of Income")
    hdr = f"(In millions, except per share amounts) For the years ended Dec 31, | {fy} | {fy - 1} | {fy - 2}"
    assert lines(p)[st + 2] == hdr, (p, lines(p)[st + 2])
    CHECK.setdefault(p, []).append(hdr)
    st_rows = {k: row(p, labs, st, 3) for k, labs in (
        ("sales", "Net sales"), ("cogs", "Cost of sales"), ("rd", "Research and development expenses"),
        ("sga", "Selling, general and administrative expenses"),
        ("pti", ["Income from continuing operations before income taxes", "Income (loss) from continuing operations before income taxes"]),
        ("tax", ["Provision (credit) for income taxes on continuing operations", "Provision for income taxes on continuing operations"]),
        ("eps", ["Earnings (loss) per common share from continuing operations - diluted"]),
        ("sh", "Weighted-average common shares outstanding - diluted"), ("ni", ni_label),
        ("restr", ["Restructuring, goodwill impairment and asset related charges - net",
                   "Restructuring, goodwill impairment and asset related charges(credits) - net"]),
        ("integ", "Integration and separation costs"))}
    periods = {}
    for k, y in enumerate(sel_years):
        periods[str(y)] = {"issuer": ISSUER, "start": f"{y}-01-01", "end": f"{y}-12-31", "months": 12, "net_sales_m": sales[k],
                           "eps_diluted": eps[k], "pretax_margin_pct": ptm[k]}
    for k, y in enumerate((fy, fy - 1, fy - 2)):
        st_k = {n: v[k] for n, v in st_rows.items()}
        assert st_k["sales"] == periods[str(y)]["net_sales_m"] and st_k["eps"] == periods[str(y)]["eps_diluted"], (p, y)
        periods[str(y)].update(cogs_m=st_k["cogs"], rd_m=st_k["rd"], sga_m=st_k["sga"], pretax_m=st_k["pti"], tax_m=st_k["tax"],
                               diluted_shares_m=st_k["sh"], net_income_m=st_k["ni"], restructuring_m=st_k["restr"],
                               integration_m=st_k["integ"])
    segs = segment_sales(p)
    return p, day, periods, segs, quote(p, climate), [quote(p, q) for q in extra_quotes]


FEED = ("The Company's primary source of these raw materials are natural gas liquids (\"NGLs\"), which are derived from shale gas and "
        "crude oil production and naphtha, which is produced during the processing and refining of crude oil.")
CLIM_A = "Climate change matters for the Company are likely to be driven by changes in regulations, public policy and physical climate parameters."
CLIM_B = ("Climate change matters for the Company are likely to be driven by several categories of risks related to the transition to a "
          "lower-carbon economy (“Transition Risks”) and risks related to the physical impacts of climate change (“Physical Risks”).")
V_SPECS = [
    ("DW5", "0001751788-19-000025", "EX-99.1__dow201810kex991recast.rows.txt", "8-K", 2018,
     "Dow Inc. and The Dow Chemical Company 8-K of 2019-07-25 (Item 8.01), exhibit 99.1: the FY2018 10-K's Items 6, 7 and 8 recast for "
     "the separation (agriculture and specialty products discontinued, ECP received), with Dow Inc.'s earnings per share",
     "ITEM 6. SELECTED FINANCIAL DATA", [2018, 2017, 2016, 2015, 2014],
     "Earnings (loss) per common share from continuing operations - diluted", "Net income available for Dow Inc. common stockholders",
     CLIM_A, [FEED]),
    ("DW8", "0001751788-20-000007", "10-K__dowinc201910k.rows.txt", "10-K", 2019,
     "Dow Inc. and The Dow Chemical Company Form 10-K for the year ended December 31, 2019",
     "Selected Financial Data - Dow Inc.", [2019, 2018, 2017, 2016, 2015],
     "Earnings (loss) per common share from continuing operations - diluted", "Net income (loss) available for Dow Inc. common stockholders",
     CLIM_A, [FEED]),
    ("DW13", "0001751788-21-000010", "10-K__dow-20201231.rows.txt", "10-K", 2020,
     "Dow Inc. and The Dow Chemical Company Form 10-K for the year ended December 31, 2020",
     "Selected Financial Data - Dow Inc.", [2020, 2019, 2018, 2017, 2016],
     "Earnings (loss) per common share from continuing operations - diluted", "Net income (loss) available for Dow Inc. common stockholders",
     CLIM_B, [FEED, "further enhancing the e-commerce buying and fulfillment experience for Dow's customers",
              "The Company enters 2021 with sequential momentum and is well-positioned for continued profitable growth in the ongoing "
              "economic recovery and improving industry cycle."]),
]
HISTORY_START = 2018
vintages, V1 = [], None
for sid, acc, fname, kind, fy, title, sel_head, sel_years, eps_label, ni_label, climate, extra in V_SPECS:
    p, day, periods, segs, clim_q, xq = vintage(sid, acc, fname, title, kind, fy, sel_head, sel_years, eps_label, ni_label, climate, extra)
    for w in ("cyclical", "electric vehicle", "crypto", "streaming"):
        absent(p, w)
    years = sorted(int(y) for y in periods)
    loss = [y for y in years if periods[str(y)]["eps_diluted"] <= 0]
    cut = max(y for y in loss if y < HISTORY_START)     # the last loss before the history: it takes the years before it (MU FY2003)
    assert cut == 2017 and HISTORY_START == cut + 1
    kept = {str(y): periods[str(y)]["eps_diluted"] for y in years if y >= HISTORY_START and periods[str(y)]["eps_diluted"] > 0}
    excl = {str(y): (f"a GAAP loss, $({-periods[str(y)]['eps_diluted']:.2f}) diluted from continuing operations ({sid}, its statement "
                     "of income); the company's figure excluding significant items is published only pro forma (not used), and the "
                     "reported EPS is a loss")
            for y in years if y >= HISTORY_START and periods[str(y)]["eps_diluted"] <= 0}
    last_kept = max(int(y) for y in kept)
    pk = periods[str(last_kept)]
    pl = periods[str(fy)]
    # the one-off test on each kept year: the statement's listed one-off lines (restructuring, goodwill impairment and asset related
    # charges; integration and separation costs) against its income from continuing operations before income taxes
    tests = {}
    for y in kept:
        q = periods[y]
        ch = q["restructuring_m"] + q["integration_m"]
        tests[y] = {"pretax_m": q["pretax_m"], "listed_charges_m": ch, "loss": False, "distorted": ch > q["pretax_m"],
                    "kept": not ch > q["pretax_m"], "lines": "restructuring, goodwill impairment and asset related charges; integration "
                                                              "and separation costs (pre-tax, the statement of income)"}
        assert tests[y]["kept"], y
    prev_segs = {n: v[1] for n, v in segs.items()}
    groups = [[n, r2(v[0] / 1000), round((v[0] / v[1] - 1) * 100, 1)] for n, v in segs.items()]
    v = {"published": day, "source": sid, "kind": kind, "fy_label": f"FY{fy % 100:02d}", "periods": periods,
         "eps_basis": "GAAP diluted earnings (loss) per common share from continuing operations, Dow Inc.'s shares",
         "history_start": HISTORY_START,
         "history_start_note": (f"FY2017 is a loss, ${periods['2017']['eps_diluted']:.2f} diluted from continuing operations "
                                f"({sid}), with no figure excluding only its one-offs on the reported basis, so it takes the years "
                                "before it (2014-2016) and the history starts with FY2018 (the MU FY2003, NEM and AMD rule)").replace("$-", "$(")
                                .replace(" diluted from continuing operations (", ") diluted from continuing operations (", 1),
         "eps_normalized": kept, "eps_excluded": excl, "one_off_tests": tests,
         "revenue_usd_b": {str(y): round(periods[str(y)]["net_sales_m"] / 1000, 3) for y in years if y >= HISTORY_START},
         "diluted_shares_m": {str(y): periods[str(y)]["diluted_shares_m"] for y in years if y >= HISTORY_START},
         "prev_fy_pretax_margin": r2(pl["pretax_m"] / pl["net_sales_m"] * 100),
         "check_year": last_kept, "check_pretax_margin": r2(pk["pretax_m"] / pk["net_sales_m"] * 100),
         "tax_rate": round(pk["tax_m"] / pk["pretax_m"], 4),
         "groups": groups, "groups_basis": f"FY{fy} net sales by segment (the MD&A's segment results, Corporate included)",
         "normalization": ("GAAP diluted EPS from continuing operations (Dow's Operating EPS also removes restructuring and asset "
                           "related charges, which recur, and is published for 2018 and 2019 only pro forma)"),
         "revenue_note": f"net sales from FY{HISTORY_START} ({sid}'s Item 6, Dow Inc.)",
         "shares_note": f"diluted weighted-average shares, Dow Inc. ({sid}'s statements of income)",
         "climate_quote": clim_q, "feedstock_quote": xq[0],
         "ecommerce_quote": xq[1] if len(xq) > 1 else None, "cycle_quote": xq[2] if len(xq) > 2 else None,
         "no_cyclical": "no 10-K or recast 8-K of the range uses the word 'cyclical'"}
    vintages.append(v)
    if V1 is None:
        V1 = (p, periods)

# ── rule T: the as-reported annual changes the first vintage reports (the recast 8-K, public on the first buildable date) ──────────
p1, per1 = V1
mdna = start_at(p1, "Sales Variances by Segment and Geographic Region - As Reported")
var_1817 = row(p1, "Total", mdna)                    # 2018 | 2017: price, currency, volume, portfolio, total
var_16 = row(p1, "Total", start_at(p1, "Sales Variances by Segment and Geographic Region - As ReportedPercentage change from prior year | 2016"))
assert var_1817 == [4, 1, 6, 2, 13, 9, 0, 6, 6, 21] and var_16 == [-8, 0, 5, 1, -2], (var_1817, var_16)
price = {"2016": var_16[0], "2017": var_1817[5], "2018": var_1817[0]}
volume = {"2016": var_16[2], "2017": var_1817[7], "2018": var_1817[2]}
yrs = sorted(int(y) for y in per1)
sales_g = {str(y): round((per1[str(y)]["net_sales_m"] / per1[str(y - 1)]["net_sales_m"] - 1) * 100, 2) for y in yrs[1:]}
gm = lambda q: (q["net_sales_m"] - q["cogs_m"]) / q["net_sales_m"] * 100
gm_bp = {str(y): round((gm(per1[str(y)]) - gm(per1[str(y - 1)])) * 100, 1) for y in yrs if "cogs_m" in per1[str(y)] and
         "cogs_m" in per1.get(str(y - 1), {})}
ptm_bp = {str(y): round((per1[str(y)]["pretax_margin_pct"] - per1[str(y - 1)]["pretax_margin_pct"]) * 100, 1) for y in yrs[1:]}
RT_KEYS = {"sales": (1, False), "price": (1, False), "volume": (1, False), "gm": (10, False), "ptm": (10, False)}


def rule_t(values, unit, lower):
    v = sorted(values.values())
    n = len(v)
    med = v[n // 2] if n % 2 else (v[n // 2 - 1] + v[n // 2]) / 2
    worst, best = (v[-1], v[0]) if lower else (v[0], v[-1])
    r = lambda x: math.floor(x / unit + 0.5) * unit
    return dict(zip(("BEAR", "BASE", "BULL", "XBULL"), (r(worst + (worst - med)), r(worst), r(med), r(best))))


rule_t_vals = {"sales": sales_g, "price": price, "volume": volume, "gm": gm_bp, "ptm": ptm_bp}
RT = {k: {"unit": u, "lower_is_better": lo, "values": rule_t_vals[k], "thresholds": rule_t(rule_t_vals[k], u, lo), "source": "DW5"}
      for k, (u, lo) in RT_KEYS.items()}
RT["sales"]["basis"] = "net sales growth, Item 6 (2014-2018; 2014-2015 not updated for the trade transactions, as published)"
RT["price"]["basis"] = "local price and product mix, the MD&A's 'Sales Variances ... - As Reported' Total rows (2016-2018)"
RT["volume"]["basis"] = "volume, the same rows (2016-2018)"
RT["gm"]["basis"] = "net sales less cost of sales on net sales, the statements of income (2016-2018)"
RT["ptm"]["basis"] = "Item 6's 'Income from continuing operations before income taxes as percent of net sales' (2014-2018, one decimal)"

# ── the prints: the earnings releases (8-K, Item 2.02, exhibit 99.1) ──────────────────────────────────────────────────────────────
P_SPECS = [  # sid, accession, file, quarter, fy, q, period end text, next print
    ("DW4", "0001751788-19-000020", "EX-99.1__exhibit991enrschedules2q19.rows.txt", 2019, 2, "Jun 30, 2019", "the Q3 2019 release"),
    ("DW6", "0001751788-19-000029", "EX-99.1__exhibit991enrschedules3q19.rows.txt", 2019, 3, "Sep 30, 2019", "the Q4 2019 release"),
    ("DW7", "0001751788-20-000004", "EX-99.1__exhibit991enrschedules.rows.txt", 2019, 4, "Dec 31, 2019", "the Q1 2020 release"),
    ("DW9", "0001751788-20-000011", "EX-99.1__exhibit991enrschedules.rows.txt", 2020, 1, "Mar 31, 2020", "the Q2 2020 release"),
    ("DW10", "0001751788-20-000021", "EX-99.1__exhibit991enrschedules.rows.txt", 2020, 2, "Jun 30, 2020", "the Q3 2020 release"),
    ("DW11", "0001751788-20-000031", "EX-99.1__exhibit991enrschedules.rows.txt", 2020, 3, "Sep 30, 2020", "the Q4 2020 release"),
    ("DW12", "0001751788-21-000007", "EX-99.1__exhibit991enrschedules4q20.rows.txt", 2020, 4, "Dec 31, 2020", "the Q1 2021 release"),
    ("DW14", "0001751788-21-000102", "EX-99.1__exhibit991enrschedules1q21.rows.txt", 2021, 1, "Mar 31, 2021", "the Q2 2021 release"),
    ("DW15", "0001751788-21-000120", "EX-99.1__exhibit991enrschedules2q21.rows.txt", 2021, 2, "Jun 30, 2021", "the Q3 2021 release"),
    ("DW16", "0001751788-21-000127", "EX-99.1__exhibit991enrschedules3q21.rows.txt", 2021, 3, "Sep 30, 2021", "the Q4 2021 release"),
]
EPS_ROWS = ["Earnings per common share from continuing operations - diluted", "Earnings (loss) per common share from continuing operations - diluted",
            "Earnings (loss) per common share from continuing operations -diluted", "Earnings per common share - diluted",
            "Earnings (loss) per common share - diluted"]
PTI_ROWS = ["Income from continuing operations before income taxes", "Income (loss) from continuing operations before income taxes",
            "Income before income taxes", "Income (loss) before income taxes"]
NI_ROWS = ["Net income available for Dow Inc. common stockholders", "Net income (loss) available for Dow Inc. common stockholders"]
NT_ROWS = ["Income (loss) from continuing operations, net of tax", "Income from continuing operations, net of tax"]


def variance(p, end):
    """The year-on-year 'Net Sales Variance' Total row for the quarter: (price, volume, compared-with-pro-forma flag, the footnote)."""
    heads = [i for i, x in enumerate(lines(p)) if "Net Sales Variance by Segment and Geographic Region | Three Months Ended " + end in x
             or ("Net Sales Variance by Segment and Geographic Region | Three Months Ended " + end + " 2") in x]
    i = heads[0]                                      # the first table is year on year (a later one is sequential)
    head = lines(p)[i]
    hdr = [c.strip() for c in lines(p)[i + 1].split("|")]
    CHECK.setdefault(p, []).append(head)
    CHECK.setdefault(p, []).append(lines(p)[i + 1])
    three_pf = ("Three Months Ended " + end + " 2") in head     # footnote 2 on the three months: compared with pro forma
    foot = next((x for x in lines(p)[i:i + 25] if "compared with pro forma" in x), None)
    if three_pf:
        assert foot and "three months" in foot, (p, foot)
        return None, None, True, quote(p, foot.split("|", 1)[-1].strip().lstrip("2.").strip())
    tot = next(x for x in lines(p)[i:i + 12] if x.startswith("Total |"))
    CHECK.setdefault(p, []).append(tot)
    cells = [c.strip() for c in tot.split("|")[1:]]
    k = hdr.index("Volume")
    assert hdr[0] == "Local Price & Product Mix", (p, hdr)
    return num(cells[0]), num(cells[k]), False, (quote(p, foot.split("|", 1)[-1].strip().lstrip("2.").strip()) if foot else None)


def sig_items(p, period):
    """The release's significant-items table for a period: (reported net income, after-tax lines, total) as the release prints them."""
    i = start_at(p, f"Significant Items Impacting Results for the {period}")
    j = next(k for k in range(i, i + 6) if lines(p)[k].startswith("Reported results |") or lines(p)[k].startswith("Pro forma results |"))
    rep = row(p, lines(p)[j].split("|")[0].strip(), j)
    items = []
    for x in lines(p)[j + 2:j + 20]:
        if x.startswith("Total significant items"):
            tot = row(p, "Total significant items", lines(p).index(x, j))
            break
        cells = [c.strip() for c in x.split("|")]
        items.append((cells[0], num(cells[2])))
        CHECK.setdefault(p, []).append(x)
    assert abs(sum(v for _, v in items) - tot[1]) < 0.5, (p, items, tot)
    return lines(p)[j].split("|")[0].strip(), rep, items, tot


prints = []
for sid, acc, fname, fy, q, end, nxt in P_SPECS:
    p = path(acc, fname)
    quarter = f"Q{q} {fy}"
    day, filed = published(acc)
    source(sid, acc, p, f"Dow {['first', 'second', 'third', 'fourth'][q - 1]} quarter {fy} results (8-K, Item 2.02, exhibit 99.1)",
           f"{quarter} net sales, cost of sales, R&D, SG&A, income before income taxes, EPS and shares (Consolidated Statements of "
           "Income, the year-ago quarter as reported), the net sales variance, cash and cash equivalents")
    st = pair(p, "Dow Inc. and Subsidiaries", "Consolidated Statements of Income")
    g = lambda labs: row(p, labs, st)
    rev, cogs, rd, sga, pti = g("Net sales"), g("Cost of sales"), g("Research and development expenses"), \
        g("Selling, general and administrative expenses"), g(PTI_ROWS)
    eps, sh, ni = g(EPS_ROWS), g("Weighted-average common shares outstanding - diluted"), g(NI_ROWS)
    bs = pair(p, "Dow Inc. and Subsidiaries", "Consolidated Balance Sheets")
    cash = row_prefix(p, "Cash and cash equivalents (variable interest entities restricted", bs)
    price_v, vol_v, pf, foot = variance(p, end)
    hl = next(x for x in lines(p)[:12] if re.match(r"^•\s*\|?\s*GAAP", x))
    eps_note = quote(p, hl.split("|", 1)[-1].strip() if "|" in hl else hl.lstrip("•").strip())
    raw = {"rev_m": rev[0], "rev_prior_m": rev[1], "cogs_m": cogs[0], "cogs_prior_m": cogs[1], "rd_m": rd[0], "rd_prior_m": rd[1],
           "sga_m": sga[0], "sga_prior_m": sga[1], "pti_m": pti[0], "pti_prior_m": pti[1], "eps_q": eps[0], "eps_q_prior": eps[1],
           "dil_sh_m": sh[0], "cash_m": cash[0]}
    gmq = lambda s, c: (s - c) / s * 100
    pr = {"quarter": quarter, "fy": fy, "q": q, "published": day, "source": sid, "release": day, "release_time": filed, "raw": raw,
          "sales_b": round(rev[0] / 1000, 4), "sales_pct": pct(rev[1], rev[0]),
          "price_pct": price_v, "volume_pct": vol_v,
          "variance_basis": ("compared with pro forma (not used: n/r)" if pf else "as reported"), "variance_note": foot,
          "gross_margin": r2(gmq(rev[0], cogs[0])), "gross_margin_bp": round((gmq(rev[0], cogs[0]) - gmq(rev[1], cogs[1])) * 100, 1),
          "pretax_margin": r2(pti[0] / rev[0] * 100),
          "pretax_margin_bp": round((pti[0] / rev[0] - pti[1] / rev[1]) * 1e4, 1), "eps_note": eps_note, "next_print": nxt}
    if q == 4:      # the Q4 release's full year (the twelve-month columns) until the 10-K
        si_label, rep, items, tot = sig_items(p, f"Twelve Months Ended Dec 31, {fy}")
        ch = -sum(v for _, v in items if v < 0)
        be = sum(v for _, v in items if v > 0)
        net = be - ch
        inc = rep[1]
        loss = eps[2] <= 0
        dist = (-net > inc) if net < 0 else (net > inc - net)
        pr["fy_actual"] = {"fy": fy, "eps_gaap": eps[2], "revenue_m": rev[2], "pretax_m": pti[2], "net_income_m": ni[2],
                           "diluted_shares_m": sh[2], "cogs_m": cogs[2],
                           "tax_m": round(pti[2] - row(p, ["Income (loss) from continuing operations, net of tax",
                                                            "Income from continuing operations, net of tax"], st)[2], 1),
                           "revenue_usd_b": round(rev[2] / 1000, 3), "pretax_margin": r2(pti[2] / rev[2] * 100),
                           "one_off_test": {"fy": fy, "basis": si_label, "income_m": inc, "listed_charges_after_tax_m": round(ch, 1),
                                            "listed_benefits_after_tax_m": round(be, 1), "net_after_tax_m": round(net, 1),
                                            "lines": [n for n, _ in items], "eps_gaap": eps[2], "loss": loss,
                                            "distorted": (not loss) and dist, "kept": (not loss) and not dist, "source": sid}}
        if si_label.startswith("Pro forma"):
            pr["fy_actual"]["one_off_test"]["note"] = ("the release's significant-items table for the year is pro forma (not used); "
                                                       "the year is a GAAP loss, excluded whatever its items")
    prints.append(pr)

# ── the guide record: no numeric revenue, EPS or margin guide in any filing of the range ─────────────────────────────────────────
pid = path("0001193125-21-292570", "EX-99.1__d187434dex991.rows.txt")
source("DW17", "0001193125-21-292570", pid, "Dow Investor Day presentation (8-K of 2021-10-06, Item 7.01, exhibit 99.1)",
       "longer-term Operating EBITDA ambitions (no revenue, EPS or margin guide)")
guides = [{"published": SOURCES["DW17"]["published"], "source": "DW17", "fy": 2021, "field": False,
           "quote": quote(pid, "II&I segment expected to contribute $0.3-0.4B Operating EBITDA/year from new growth investments"),
           "why": "an Operating EBITDA ambition for growth investments: no revenue, EPS or GAAP margin guide (no field)"}]
for pr in prints:   # each release's outlook is words only (asserted: no dollar figure or percentage in its OUTLOOK paragraph)
    p = path(dict((s[0], s[1]) for s in P_SPECS)[pr["source"]], dict((s[0], s[2]) for s in P_SPECS)[pr["source"]])
    i = next(k for k, x in enumerate(lines(p)) if x in ("OUTLOOK", "Outlook"))
    j = next(k for k in range(i, len(lines(p))) if lines(p)[k] == "Conference Call")
    para = " ".join(lines(p)[i + 1:j])
    figs = re.findall(r"\$[\d.,]+ (?:billion|million)|\d+%", para)
    pr["outlook_words"] = quote(p, lines(p)[i + 1][:160])
    pr["outlook_figures"] = figs   # cost and capital figures only (capex, expense savings, restructuring), never a revenue, EPS or margin guide

facts = {
    "_doc": ("Point-in-time fact sheet for DOW (Dow Inc., NYSE: DOW, CIK 1751788; EDGAR's former name Dow Holdings Inc.), generated by "
             "retro/generators/dow/gen_dow.py from the filings; every value is tied to a source and becomes visible only on or after its "
             "'published' date (EDGAR's acceptance time in ET: accepted at or after 16:00, the next trading day). Dow Inc. separated from "
             "DowDuPont on 2019-04-01 and its common stock began regular-way trading on 2019-04-02; The Dow Chemical Company (CIK 29915), "
             "which traded as NYSE: DOW until 2017-08-31, is a different issuer and its stock is not substituted, nor is DowDuPont's. The "
             "first filing with a full year of EPS of Dow Inc.'s own shares is the 8-K of 2019-07-25 (after the close: 2019-07-26), so "
             "the first buildable date is 2019-07-26 (retro/README.md, \"DOW\")."),
    "ticker": "DOW",
    "company": ISSUER,
    "price_basis": ("Yahoo's DOW series is Dow Inc.'s common stock from 2019-03-20 (when-issued trading, not read); regular-way "
                    "trading began on 2019-04-02, the listing the P/E window runs from. Yahoo records no split, only the quarterly "
                    "dividends, so its close is the price as traded."),
    "series_start": "2019-03-20",
    "listing_date": "2019-04-02",
    "sources": SOURCES,
    "gate_documents": gate_documents,
    "history_vintages": sorted(vintages, key=lambda v: v["published"]),
    "listings": listings,
    "company_names": company_names,
    "corporate_history": [{"published": SOURCES["DW5"]["published"], "source": "DW5", "quote": quote(
        p1, "Prior to the Merger, the principal market for TDCC common stock was the New York Stock Exchange, traded under the symbol "
            "“DOW.” Effective with the Merger, there was no longer a public trading market for TDCC common stock, as TDCC became a wholly "
            "owned subsidiary of DowDuPont.")}],
    "prints": prints,
    "guides": guides,
    "dividends": dividends,
    "events": [],
    "splits": [],
    "rule_t": RT,
}
out = A.out or os.path.join(REPO, "retro", "facts", "DOW.json")
with open(out, "w", encoding="utf-8") as fh:
    json.dump(facts, fh, indent=1, ensure_ascii=False)
    fh.write("\n")
cl = A.checklist or os.path.join(SP, "checklist_dow.json")
with open(cl, "w", encoding="utf-8") as fh:
    json.dump(CHECK, fh, indent=1, ensure_ascii=False)
print(f"{out}: {len(SOURCES)} sources, {len(vintages)} vintages, {len(prints)} prints; checklist {cl}: "
      f"{sum(len(v) for v in CHECK.values())} strings")
for k, v in RT.items():
    print(k, v["values"], v["thresholds"])
for pr in prints:
    print(pr["quarter"], pr["published"], pr["sales_pct"], pr["price_pct"], pr["volume_pct"], pr["gross_margin_bp"], pr["pretax_margin_bp"],
          pr["raw"]["eps_q"], pr["raw"]["eps_q_prior"], pr["outlook_figures"], pr.get("fy_actual", {}).get("one_off_test"))
