#!/usr/bin/env python3
"""
Extend retro/facts/CVX.json (Chevron Corporation, NYSE: CVX, CIK 93410) with 2014-2017 from the filings' converted rows.

    python3 -I retro/generators/cvx/gen_cvx_2014.py CVX_DIR [--check]

CVX_DIR is the edgar.py download directory of gen_cvx.py and gen_cvx_2010.py (their docstrings list the downloads) plus:
    python3 retro/tools/edgar.py fetch 93410 CVX_DIR --from 2014-01-01 --to 2017-12-31 --forms 8-K 8-K/A 10-Q 10-K 10-K/A
gen_cvx_2010.py is run in memory up to its output (it runs gen_cvx.py the same way), so every fact of 2008-2013 is read again from its
filing, and the result must be the committed 2008-2013 sheet byte for byte (OLD_SHA). The new facts are only appended to it, with the same
readers: each figure from its own labelled row, every rate computed, every quoted sentence asserted in its own filing,
CVX_DIR/checklist_cvx_2014.json written for retro/tools/verbatim.py. No filing accepted after 2017-12-31 is read. --check compares the
output with the committed sheet, and CVX_DIR/CVX_2013.json is written with the 2008-2013 sheet either way.
"""
import copy
import hashlib
import json
import os
import re

HERE = os.path.dirname(os.path.abspath(__file__))
OLD_SHA = "b986a0cdf5d553c4a2e6e567581fd4ef04e14c5346af6c9744caf5d94e9f92f3"
END = "2017-12-31"
_p = os.path.join(HERE, "gen_cvx_2010.py")
with open(_p, encoding="utf-8") as _fh:
    _head, _tail = _fh.read().split("out = dump(F)\n")
o = {"__file__": _p, "__name__": "gen_cvx_2010"}
exec(compile(_head, _p, "exec"), o)
OLD, g, dump = o["F"], o["g"], o["dump"]
assert hashlib.sha256(dump(OLD).encode()).hexdigest() == OLD_SHA, "the 2008-2013 facts differ from the committed 2008-2013 sheet"
F = copy.deepcopy(OLD)
D, CHECK, OUT = g["D"], g["CHECK"], g["OUT"]
g["CHECKLIST"].clear()                            # the checklist of this range only (the earlier generators write their own)
path, text, norm, quote, row, cells, dated, pct, url = (g[k] for k in ("path", "text", "norm", "quote", "row", "cells", "dated", "pct", "url"))
FIVE, EPS, SH, K, P10K, NEXT, MONTH = (g[k] for k in ("FIVE", "EPS", "SH", "K", "P10K", "NEXT", "MONTH"))
MONTH = {**MONTH, 4: "Apr", 9: "Sep"}
SUM = r"(?i)^(» \| )?Five.Year Financial Summary(Unaudited)?$"


def pick(p, rx):
    """The one whole sentence of file p that contains rx, quoted (sentences end at . ! or a closing quotation mark)."""
    hits = list(dict.fromkeys(s for s in re.split(r"(?<=[.!”])\s+(?=[A-Z“•])", norm(text(p))) if re.search(rx, s)))
    assert len(hits) == 1, (p, rx, [h[:200] for h in hits])
    return quote(p, hits[0])


def part(p, rx):
    """The words of file p that match rx exactly, quoted."""
    m = re.search(rx, norm(text(p)))
    assert m, (p, rx)
    return quote(p, m.group(0))


usd = lambda x: f"{'-' if x < 0 else ''}${abs(x):,.0f}M"

# ══════════════════════════════════════════════════════════════════
# 1. Sources
# ══════════════════════════════════════════════════════════════════
A = lambda s: f"0000093410-{s}"
PRINT_SPEC = [("Q4 2013", "CV74", A("14-000006")), ("Q1 2014", "CV77", A("14-000023")), ("Q2 2014", "CV80", A("14-000040")),
              ("Q3 2014", "CV82", A("14-000046")), ("Q4 2014", "CV83", A("15-000003")), ("Q1 2015", "CV85", A("15-000017")),
              ("Q2 2015", "CV86", A("15-000028")), ("Q3 2015", "CV88", A("15-000035")), ("Q4 2015", "CV89", A("16-000040")),
              ("Q1 2016", "CV91", A("16-000053")), ("Q2 2016", "CV92", A("16-000064")), ("Q3 2016", "CV94", A("16-000080")),
              ("Q4 2016", "CV96", A("17-000005")), ("Q1 2017", "CV98", A("17-000016")), ("Q2 2017", "CV99", A("17-000028")),
              ("Q3 2017", "CV102", A("17-000043"))]
INTERIM_SPEC = [("Q4 2013", "CV73", A("14-000002")), ("Q1 2014", "CV76", A("14-000017")), ("Q2 2014", "CV79", A("14-000038"))]
TENK = {2013: ("CV75", A("14-000011")), 2014: ("CV84", A("15-000010")), 2015: ("CV90", A("16-000049")), 2016: ("CV97", A("17-000013"))}
TENQ = {"Q1 2014": ("CV78", A("14-000024"), "the judgment of March 4, 2014 on Ecuador"),
        "Q2 2014": ("CV81", A("14-000042"), "the 2014 production outlook as revised"),
        "Q2 2015": ("CV87", A("15-000031"), "the Partitioned Zone shut-in; the employee reduction programs"),
        "Q2 2016": ("CV93", A("16-000070"), "the 2016 production outlook as revised"),
        "Q3 2016": ("CV95", A("16-000083"), "the 2016 production outlook as revised; the opinion of August 8, 2016 on Ecuador"),
        "Q2 2017": ("CV100", A("17-000033"), "the Supreme Court's denial of June 19, 2017 on Ecuador"),
        "Q3 2017": ("CV103", A("17-000046"), "the 2017 production outlook as revised; the Bangladesh operations kept")}
CEO = ("CV101", A("17-000035"))
SOURCES = {}


def add(sid, acc, title, u, supports):
    p, filed = dated(acc)
    assert p <= END, (sid, p)
    SOURCES[sid] = {"published": p, "title": title, "url": u, "filed": filed, "supports": supports}


PREL = {q: path("eightk", a, "EX-99.1__*.rows.txt") for q, _, a in PRINT_SPEC}
PINT = {q: path("eightk", a, "EX-99.1__*.rows.txt") for q, _, a in INTERIM_SPEC}
P10Q = {q: path("tenq", a, "10-Q__*.rows.txt") for q, (_, a, _) in TENQ.items()}
PCEO = path("eightk", CEO[1], "8-K__*.rows.txt")
for y, (sid, a) in TENK.items():
    P10K[y], K[y] = path("tenk", a, "10-K__*.rows.txt"), sid
    add(sid, a, f"Chevron FY{y} 10-K", url(a, P10K[y]), f"FY{y} history vintage: five-year summary, statements, segment note, selected operating data, "
                                                        f"risk factors; the {y + 1} production outlook; the company's words on the matters listed")
for q, sid, a in PRINT_SPEC:
    add(sid, a, f"Chevron {q} results (8-K, exhibit 99.1)", url(a, PREL[q]), f"{q} results, operating statistics, capital and exploratory expenditures")
for q, sid, a in INTERIM_SPEC:
    add(sid, a, f"Chevron interim update for {q} (8-K, exhibit 99.1)", url(a, PINT[q]), f"the company's words on {q} earnings before the release")
for q, (sid, a, what) in TENQ.items():
    add(sid, a, f"Chevron {q} 10-Q", url(a, P10Q[q]), what)
add(CEO[0], CEO[1], "Chevron 8-K of 2017-09-28 (item 5.02)", url(CEO[1], PCEO), "the change of Chairman and Chief Executive Officer")
pub = lambda sid: SOURCES[sid]["published"]

# ══════════════════════════════════════════════════════════════════
# 2. The annual figures of each new 10-K
# ══════════════════════════════════════════════════════════════════
PRETAX = r"Income (\(Loss\) )?Before Income Tax Expense( \(Benefit\))?"
TAX = r"Income tax expense( \(benefit\))?"
for y in TENK:
    p, yrs = P10K[y], range(y, y - 5, -1)
    rev, pre = row(p, r"Total Revenues and Other Income", 5, SUM), row(p, PRETAX, 5, SUM)
    FIVE[y] = {yy: {"rev": r, "pretax": t} for yy, r, t in zip(yrs, rev, pre)}
    for yy, e in zip(yrs, row(p, r"[–-] Diluted", 5, [SUM, r"^Net Income (\(Loss\) )?Attributable to Chevron2?$"])):
        EPS[(y, yy)] = e
    for yy, s in zip(yrs, row(p, r"Total weighted-average number of common shares outstanding", 3, r"(?i)^DILUTED EPS CALCULATION")):
        SH[(y, yy)] = s

# ══════════════════════════════════════════════════════════════════
# 3. Prints (the 2008-2013 encoding)
# ══════════════════════════════════════════════════════════════════
ITEMS = {     # the sentences on one-off items the release names
    "Q4 2013": [r"absence of a gain of approximately \$1\.4 billion on an asset exchange in Australia"],
    "Q1 2014": [r"a gain on the sale of an interest in a pipeline affiliate", r"mainly due to the impairment of a mining asset"],
    "Q2 2014": [r"primarily due to a gain on the sale of interests in Chad and Cameroon"],
    "Q3 2014": [r"^Higher gains from asset sales and lower operating expenses"],
    "Q4 2014": [r"mainly related to impairments and other asset write-offs"],
    "Q1 2015": [r"a gain on sale of \$1\.6 billion will be reflected in second quarter 2015 results"],
    "Q2 2015": [r"^Included in the quarter were impairments of \$1\.96 billion", r"^Partially offsetting were gains on asset sales totaling \$1\.80 billion"],
    "Q3 2015": [r"^The decrease was due to sharply lower crude oil realizations, higher depreciation expenses and the absence of gains on asset sales"],
    "Q4 2015": [r"primarily due to impairments and project cancellations"],
    "Q1 2016": [r"lower margins on refined products, an asset impairment"],
    "Q2 2016": [r"^Included in the quarter were impairments and other non-cash charges totaling \$2\.8 billion"],
    "Q3 2016": [], "Q4 2016": [],
    "Q1 2017": [r"^Included in the quarter was a gain of approximately \$600 million"],
    "Q2 2017": [r"^Included in the quarter were impairments and other non-cash charges totaling \$430 million"],
    "Q3 2017": [r"^Included in the quarter was a gain on an asset sale of \$675 million and an asset write-off of \$220 million"],
}
HEADLINE = {"Q4 2014": r"Fourth quarter earnings include gains on asset sales of \$570 million net of impairments and other charges",
            "Q4 2015": r"Fourth quarter earnings include impairments and other charges of \$1\.1 billion"}
PRINTS = []
for q, sid, acc in PRINT_SPEC:
    p, nq, fy = PREL[q], int(q[1]), int(q[3:])
    n = 2 if nq == 1 else 4
    inc, per = r"^CONSOLIDATED STATEMENT OF INCOME", r"(?i)^PER.SHARE OF COMMON STOCK"
    rev = row(p, r"Total Revenues and Other Income", n, inc)
    pre = row(p, PRETAX, n, inc)
    tax = row(p, TAX, n, inc)
    dil = [row(p, r"[–—-]\s?Diluted", n, per, nth=k) for k in (0, 1)]       # EPS, then the average shares (thousands)
    dps = row(p, r"Dividends", n, per)
    oe = row(p, r"Worldwide", n, r"^TOTAL NET OIL-EQUIVALENT PRODUCTION")
    pps = row(p, r"Worldwide", n, r"^SALES OF REFINED PRODUCTS")
    ref = row(p, r"Worldwide", n, r"^REFINERY INPUT")
    capex = row(p, r"Worldwide", n, r"^CAPITAL AND EXPLORATORY EXPENDITURES ?\(\d\)")
    cash = row(p, r"Cash and Cash Equivalents", 2)
    assert all(a > b for a, b in zip(capex, oe)) and 1000 < oe[0] < 4000 and pps[0] > ref[0] > 1000, (q, "a row was read from the wrong table")
    pubd, filed = dated(acc)
    assert "before the open" in filed, (q, filed)
    m, m0 = pre[0] / rev[0] * 100, pre[1] / rev[1] * 100
    items = ([part(p, HEADLINE[q])] if q in HEADLINE else []) + [pick(p, i) for i in ITEMS[q]]
    call, rel = part(p, r"8:00 a\.m\. P[SD]T"), part(p, r"FOR RELEASE AT 5:30 AM P[SD]T")
    if fy < 2015 or q == "Q4 2014":
        ret = f"'{pick(p, r'^The company purchased .[0-9.]+ billion of its common stock in ')}' ({q} release)"
    else:                                             # the program is suspended for 2015 (FY2014 10-K): the releases have no such sentence
        assert not re.search(r"repurchase|buyback|buy back", text(p), re.I), q
        ret = f"no common stock buyback in the {q} release"
    ret += f"; ${dps[0]:.2f} a share of dividends in the quarter"
    mon, day = int(pubd[5:7]), int(pubd[8:])
    P = {"quarter": q, "fy": fy, "q": nq, "published": pubd, "source": sid, "release": f"{MONTH[mon]} {day}",
         "release_time": f"before the open on {MONTH[mon]} {day}: '{rel}'; 8-K accepted {filed.split(',')[0].split(' ', 1)[1]}; call at {call}",
         "period_end": f"{fy}-" + {1: "03-31", 2: "06-30", 3: "09-30", 4: "12-31"}[nq],
         "raw": {"rev_m": rev[0], "rev_prior_m": rev[1], "pretax_m": pre[0], "pretax_prior_m": pre[1], "oe_kbd": oe[0], "oe_prior_kbd": oe[1],
                 "pps_kbd": pps[0], "pps_prior_kbd": pps[1], "ref_kbd": ref[0], "ref_prior_kbd": ref[1]},
         "sales_note": f"total revenues and other income ${rev[0]:,.0f}M vs ${rev[1]:,.0f}M",
         "pretax_margin_note": f"income (loss) before income tax expense {usd(pre[0])} vs {usd(pre[1])}",
         "production_note": part(p, r"Worldwide net oil-equivalent production was 2\.\d\d million barrels per day in (the )?\w+ quarter 20\d\d, .{0,60}?2\.\d\d million barrels per day (in the |from )[^.]*\."
                                 if q not in ("Q4 2014", "Q4 2016") else r"Worldwide net oil-equivalent production was 2\.\d\d million barrels per day in (the )?\w+ quarter 20\d\d, [^.]*unchanged from the 201\d fourth quarter\."),
         "eps_q": dil[0][0], "eps_q_prior": dil[0][1],
         "eps_note": ("the release names, among other items: " + " ".join(f"'{i}'" for i in items)) if items else "",
         "diluted_shares_m": round(dil[1][0] / 1000, 3), "cash_b": round(cash[0] / 1000, 3),
         "cash_note": f"cash and cash equivalents ${cash[0]:,.0f}M", "capex_note": f"${capex[0]:,.0f}M vs ${capex[1]:,.0f}M",
         "next_print": f"Q{nq % 4 + 1} {fy + (nq == 4)} print ({NEXT[nq]})", "cash_return_text": ret,
         "sales_b": rev[0] / 1000, "sales_pct": pct(rev[1], rev[0]), "pretax_margin": round(m, 2), "pretax_margin_bp": round((m - m0) * 100, 1),
         "production_pct": pct(oe[1], oe[0]), "product_sales_pct": pct(pps[1], pps[0]), "refinery_pct": pct(ref[1], ref[0])}
    # no release of the range publishes earnings per share without its items
    assert not re.search(r"excluding special items|operating earnings (were|of)|adjusted earnings|earnings excluding", norm(text(p)), re.I), q
    if nq == 4:
        L, eps = f"FY{fy % 100:02d}", dil[0][2]
        loss = eps <= 0
        P["fy_actual"] = {
            "fy": fy, "fy_label": L, "eps_normalized": None if loss else eps, "revenue_usd_b": rev[2] / 1000, "diluted_shares_m": round(dil[1][2] / 1000, 3),
            "normalization_note": (f"{L} (${-eps:.2f} a share of net loss, diluted, {q} release) is excluded: it publishes no figure excluding any item, and a loss has no P/E" if loss else
                                   f"{L} ${eps:.2f} net income per share, diluted, from the {q} release (it publishes no figure excluding any item)"),
            "pretax_margin": round(pre[2] / rev[2] * 100, 2),
            "pretax_margin_note": f"{L} income (loss) before income tax expense {usd(pre[2])} / total revenues and other income ${rev[2]:,.0f}M ({q} release)",
            "sales_growth": pct(rev[3], rev[2]), "production_pct": pct(oe[3], oe[2]),
            "production_note": f"{oe[2]:,.0f} thousand barrels a day vs {oe[3]:,.0f}, {q} release",
            "tax_rate": round(tax[2] / pre[2], 4),
            "tax_note": f"{L} effective rate: income tax expense (benefit) {usd(tax[2])} / income (loss) before income tax expense {usd(pre[2])}"}
        if loss:
            P["fy_actual"]["excluded_note"] = f"a net loss of ${-eps:.2f} a share, diluted, with no company figure excluding its items, {q} release"
    PRINTS.append(P)
# the AAPL FY2002 test on FY2015, the one profitable year with large charges: the after-tax charges the releases of the year name (Q2: impairments
# of $1.96 billion and other charges of about $670 million; Q4: $1.1 billion), without any of the gains beside them, stay below its net income
NI15 = row(PREL["Q4 2015"], r"NET INCOME ATTRIBUTABLE TO CHEVRON CORPORATION", 4)[2]
assert 1960 + 670 + 1100 < NI15 == 4587
allp = {p["quarter"]: p for p in OLD["prints"] + PRINTS}
SEAMS = {}
for q, p in allp.items():                              # each year-ago figure against the year-ago release: a difference is a restatement
    b0 = allp.get(f"{q[:3]}{int(q[3:]) - 1}")
    if b0 and p["published"] > "2013-12-31":
        for a, b in (("rev_prior_m", "rev_m"), ("pretax_prior_m", "pretax_m"), ("oe_prior_kbd", "oe_kbd"), ("pps_prior_kbd", "pps_kbd"), ("ref_prior_kbd", "ref_kbd")):
            if p["raw"][a] != b0["raw"][b]:
                SEAMS[(q, a)] = (p["raw"][a], b0["raw"][b])

# ══════════════════════════════════════════════════════════════════
# 4. Interim updates (text only); the last one Chevron filed is that of 2014-07-10
# ══════════════════════════════════════════════════════════════════
EW = {"Q4 2013": r"earnings for the fourth quarter 2013 are expected to be [^.]+\.",
      "Q1 2014": r"earnings for the first quarter 2014 are expected to be [^.]+\. Absent these impacts, [^.]+\.",
      "Q2 2014": r"earnings for the second quarter 2014 are expected to be [^.]+\."}
INTERIMS = [{"quarter": q, "published": pub(sid), "source": sid, "quote": part(PINT[q], EW[q])} for q, sid, _ in INTERIM_SPEC]

# ══════════════════════════════════════════════════════════════════
# 5. History vintages
# ══════════════════════════════════════════════════════════════════
GHG = {2013: "Regulation of greenhouse gas emissions could increase Chevron’s operational costs and reduce demand for Chevron’s products",
       2014: "Regulation of greenhouse gas emissions could increase Chevron’s operational costs and reduce demand for Chevron’s products",
       2015: "Regulation of greenhouse gas (GHG) emissions could increase Chevron’s operational costs and reduce demand for Chevron’s hydrocarbon and other products",
       2016: "Regulation of greenhouse gas (GHG) emissions could increase Chevron’s operational costs and reduce demand for Chevron’s hydrocarbon and other products"}
COMMODITY = ("Chevron is primarily in a commodities business that has a history of price volatility. The single largest variable that affects the "
             "company’s results of operations is the price of crude oil")
OUTLOOK = {2013: "The company estimates its average worldwide oil-equivalent production in 2014 will be approximately 2.610 million barrels per day based on an average Brent price of $109 per barrel in 2013.",
           2014: "The company estimates its average worldwide oil-equivalent production in 2015 will be flat to 3 percent growth compared to 2014.",
           2015: "The company estimates its average worldwide oil-equivalent production in 2016 will be flat to 4 percent growth compared to 2015.",
           2016: "The company estimates its average worldwide oil-equivalent production in 2017 will grow 4 to 9 percent compared to 2016, assuming a Brent crude oil price of $50 per barrel and before asset sales."}
VINTAGES, GUIDES = [], []
for v in TENK:
    p, yrs, L = P10K[v], range(v - 9, v + 1), f"FY{v % 100:02d}"
    e = {y: g["eps_of"](y, v) for y in yrs}
    gone = {y: x for y, x in e.items() if x[0] <= 0}  # a loss with no company figure excluding its one-offs leaves the EPS history
    assert set(gone) == ({2016} if v == 2016 else set())
    e = {y: x for y, x in e.items() if y not in gone}
    lk = lambda y: max(k for k in FIVE if k <= v and y in FIVE[k])
    r = {y: (FIVE[lk(y)][y]["rev"], K[lk(y)]) for y in yrs}
    s = {y: g["shares_of"](y, v) for y in yrs}
    inc, pre = FIVE[v][v]["rev"], FIVE[v][v]["pretax"]
    tax = row(p, TAX, 5, SUM)[0]
    ocf = row(p, r"Net Cash Provided by Operating Activities", 3)[0]
    cap = -row(p, r"Capital expenditures", 3)[0]
    paid = -row(p, r"Cash dividends [–-] common stock", 3)[0]
    bb = -row(p, r"Net (sales \(purchases\)|sales|purchases) of treasury shares", 3)[0]
    oe = row(p, r"Total", 3, [r"^Selected Operating Data1,2$", r"^Worldwide Upstream$"])
    seg = [[name, a / 1000, pct(b, a)] for name in ("Upstream", "Downstream")
           for a, b, _ in [row(p, rf"Total {name}\*?", 3, r"^Segment Sales and Other Operating Revenues Operating segment sales")]]
    comp = quote(p, "Strong competition exists in all sectors of the petroleum and petrochemical industries")
    biz = part(p, r"manages its investments in subsidiaries and affiliates and provides administrative, financial, management and technology support to U\.S\. and international subsidiaries that engage in "
                  r"(fully integrated petroleum operations, chemicals operations, (mining operations, )?and power and energy services|integrated energy and chemicals operations)")
    assert not re.search(r"excluding special items|adjusted earnings", norm(text(p)), re.I), v
    note = ("diluted EPS (net income attributable to Chevron where the filing reports it so, income from continuing operations otherwise), before extraordinary items and the cumulative effect of "
            "accounting changes, each year from the latest filing that reports it"
            + ("; 2004 stays GAAP: the Q4 2005 release gives its net special-item gains ($1.2 billion, $0.54 a share) but no EPS without them" if 2004 in e else "")
            + ("".join(f"; {y} (a net loss of ${-x[0]:.2f} a share, diluted) is excluded, with no company figure excluding its items" for y, x in gone.items()) or "; no year is excluded"))
    V = {"published": pub(K[v]), "source": K[v],
         "sources": list(dict.fromkeys([K[v]] + sorted({x[1] for d in (e, r, s) for x in d.values()} | ({"CV32"} if 2004 in e else set()), key=lambda t: -int(t[2:])))),
         "company": "Chevron Corporation", "exchange": "NYSE", "fy_label": L,
         "why": (f"Chevron '{biz}'; '{quote(p, 'Chevron is exposed to the effects of changing commodity prices')}' '{quote(p, COMMODITY)}'; "
                 f"'{comp}'; and among its risk factors '{quote(p, GHG[v])}' (its own FY{v} 10-K): earnings that move with the commodity cycle, by the "
                 "company's own account"),
         "why_theme_tail": True,                       # the builder adds the clause on the themes' status on AS_OF
         "fiscal_year_ends": {str(v): f"{v}-12-31"},
         "eps_normalized": {str(y): x[0] for y, x in e.items()}, "eps_sources": {str(y): x[1] for y, x in e.items()},
         "eps_published": {str(y): (SOURCES.get(x[1]) or OLD["sources"][x[1]])["published"] for y, x in e.items()},
         "revenue_usd_b": {str(y): x[0] / 1000 for y, x in r.items()}, "revenue_sources": {str(y): x[1] for y, x in r.items()},
         "diluted_shares_m": {str(y): x[0] for y, x in s.items()}, "shares_sources": {str(y): x[1] for y, x in s.items()},
         "shares_published": {str(y): (SOURCES.get(x[1]) or OLD["sources"][x[1]])["published"] for y, x in s.items()},
         "pe_window_start": None, "margin_signal_name": "Pre-tax margin change",
         "prev_fy_pretax_margin": round(pre / inc * 100, 2),
         "prev_fy_pretax_margin_note": f"{L} income (loss) before income tax expense {usd(pre)} / total revenues and other income ${inc:,.0f}M (FY{v} 10-K)",
         "prev_fy_sales_growth": pct(FIVE[v][v - 1]["rev"], inc), "prev_fy_production_pct": pct(oe[1], oe[0]),
         "prev_fy_production_note": f"{oe[0]:,.0f} thousand barrels a day vs {oe[1]:,.0f}, FY{v} 10-K",
         "tax_rate": round(tax / pre, 4),
         "tax_note": f"{L} effective rate: income tax expense (benefit) {usd(tax)} / income (loss) before income tax expense {usd(pre)} (FY{v} 10-K)",
         "fcf_b": round((ocf - cap) / 1000, 2), "fcf_label": L,
         "fcf_note": f"operating cash flow ${ocf:,.0f}M less capital expenditures ${cap:,.0f}M",
         "cash_return_text": (f"${bb:,.0f}M of net purchases" if bb > 0 else f"${-bb:,.0f}M of net sales") + f" of treasury shares and ${paid:,.0f}M of dividends paid in {L}",
         "business_line": "Upstream and Downstream", "normalization": note, "groups": seg,
         "groups_basis": f"{L} segment sales and other operating revenues, intersegment sales included (FY{v} 10-K; all other not shown)"}
    if gone:
        V["eps_excluded"] = {str(y): f"a net loss of ${-x[0]:.2f} a share, diluted, with no company figure excluding its items, FY{v} 10-K" for y, x in gone.items()}
    d4 = [l for l in text(p).split("\n") if re.match(r"(?i)^dividends\b.*\|", l) and len(cells(l)) == 8]
    rate = cells(quote(p, d4[0]))[0]
    V.update(dividend_annual=round(rate * 4, 2), dividend_note=f"${rate:.2f} in the fourth quarter of {v} (FY{v} 10-K's quarterly table)")
    # the themes whose registered scope names no oil and gas producer are read on the 10-K in force; the builder quotes the live ones only
    V["theme_words"] = {"CLOUD": "cloud", "ECOMMERCE": "e-commerce", "STREAMING": "streaming"}
    for w in ("cloud", r"e-?commerce", "streaming"):
        assert not re.search(w, text(p), re.I), (v, w)
    VINTAGES.append(V)
    GUIDES.append({"fy": v + 1, "published": pub(K[v]), "source": K[v], "doc": f"FY{v} 10-K", "production_quote": quote(p, OUTLOOK[v]),
                   "note": ("a level" if v == 2013 else "a growth range") + f", against {v}'s {oe[0]:,.0f} thousand barrels a day"})
EXPECT = {2004: 6.14, 2005: 6.54, 2006: 7.80, 2007: 8.77, 2008: 11.67, 2009: 5.24, 2010: 9.48, 2011: 13.44, 2012: 13.32, 2013: 11.09, 2014: 10.14, 2015: 2.45}
for v, V in zip(TENK, VINTAGES):
    assert {int(y): x for y, x in V["eps_normalized"].items()} == {y: x for y, x in EXPECT.items() if v - 9 <= y <= v}, v
assert [p["fy_actual"]["eps_normalized"] for p in PRINTS if "fy_actual" in p] == [11.09, 10.14, 2.45, None]

# ── the outlook as a 10-Q revises it in numbers (an unchanged repeat adds nothing); display only like the 10-Ks' ──
REVISED = [("Q2 2014", 2014, r"The company estimates that net oil-equivalent production for the full-year 2014 will average about 98 to 99 percent of the previously-announced target of 2\.610 million barrels per day",
            "a share of the FY2013 10-K's level"),
           ("Q2 2016", 2016, r"The company estimates that net oil-equivalent production for the full-year 2016 will be near the bottom of the previously-reported guidance range of flat to 4 percent growth compared to 2015\.",
            "the FY2015 10-K's range stands, in words near its bottom"),
           ("Q3 2016", 2016, r"The company estimates that net oil-equivalent production for the full-year 2016 will be approximately 2\.6 million barrels per day\.",
            "a level, against 2015's 2,622 thousand barrels a day"),
           ("Q3 2017", 2017, r"The company estimates that net oil-equivalent production for the full-year 2017 will grow 6 to 8 percent compared to 2016, assuming a Brent crude oil price of \$50 per barrel and before the effect of anticipated asset sales\.",
            "a growth range, against 2016's 2,594 thousand barrels a day")]
for q, fy, rx, nt in REVISED:
    GUIDES.append({"fy": fy, "published": pub(TENQ[q][0]), "source": TENQ[q][0], "doc": f"{q} 10-Q", "production_quote": part(P10Q[q], rx), "note": nt})
GUIDES.sort(key=lambda x: x["published"])

# ── dividends: each rate from the first filing that states it ──
DIVIDENDS = [{"published": pub(sid), "source": sid, "quarterly": rate, "note": f"'{pick(PREL[q], rx)}' ({q} release)"} for sid, q, rate, rx in (
    ("CV77", "Q1 2014", 1.07, r"approved a 7 percent increase in the quarterly dividend to \$1\.07 per share"),
    ("CV94", "Q3 2016", 1.08, r"approved a \$0\.01 per share increase in the quarterly dividend to \$1\.08 per share"))]
for q in ("Q4 2013", "Q2 2016"):                       # the releases before do not state the new rate
    assert not re.search(r"\$1\.07 per share" if q == "Q4 2013" else r"\$1\.08 per share", norm(text(PREL[q]))), q

# ══════════════════════════════════════════════════════════════════
# 6. ENERGY_TRANSITION (live from 2015-12-12): each 10-K's own words on greenhouse-gas regulation, and on its lower-carbon businesses
# ══════════════════════════════════════════════════════════════════
def transition(v, risk, short, offer, offer_short):
    p = P10K[v]
    q = part(p, risk)
    assert short in q
    return {"id": K[v], "published": pub(K[v]), "theme": "ENERGY_TRANSITION", "kind": "transition_company_acknowledged", "doc": f"FY{v} 10-K",
            "heading": quote(p, GHG[v]), "risk_quote": q, "risk_short": f"'{short}'", "offering": part(p, offer), "offering_short": offer_short}


EVENTS = [
    transition(2014, r"Regulation of greenhouse gas emissions could increase Chevron’s operational costs and reduce demand for Chevron’s products", "reduce demand for Chevron’s products",
               r"The business also manages Chevron's investments in six renewable power projects in California, Arizona and Texas\.", "'investments in six renewable power projects'"),
    transition(2015, r"These and other GHG emissions-related laws and regulations and the effects of operating in a potentially carbon-constrained environment may result in increased and substantial capital, compliance, operating and maintenance costs and could, among other things, reduce demand for hydrocarbons and the company’s hydrocarbon-based products, make the company’s products more expensive, and adversely affect the company’s sales volumes, revenues and margins\.",
               "reduce demand for hydrocarbons", r"Chevron holds a 40 percent interest in an affiliate that develops and produces geothermal steam resources in southern Luzon, which supplies steam to third-party power generation facilities with a combined operating capacity of 692 megawatts\.",
               "a 40 percent interest in 'geothermal steam resources'"),
    transition(2016, r"if a new onset of regulation contributes to a decline in the demand for the company’s products, this could have a material adverse effect on the company and its financial condition\.",
               "a decline in the demand for the company’s products", r"Chevron holds a 40 percent interest in an affiliate that develops and produces onshore geothermal steam resources, which supplies steam to third-party power generation facilities with a combined operating capacity of 692 megawatts\.",
               "a 40 percent interest in 'onshore geothermal steam resources'")]

# ══════════════════════════════════════════════════════════════════
# 7. Company matters, in the company's own words, text only (the 2010-2013 encoding)
# ══════════════════════════════════════════════════════════════════
def M(key, where, rx, unit=""):
    """where: a 10-K year, 'release Qn YYYY', '10-Q Qn YYYY' or '8-K'."""
    if isinstance(where, int):
        sid, p, doc = K[where], P10K[where], f"FY{where} 10-K"
    elif where == "8-K":
        sid, p, doc = CEO[0], PCEO, "8-K of 2017-09-28"
    elif where.startswith("release"):
        q = where[8:]
        sid, p, doc = next(s for x, s, _ in PRINT_SPEC if x == q), PREL[q], f"{q} release"
    else:
        q = where[5:]
        sid, p, doc = TENQ[q][0], P10Q[q], f"{q} 10-Q"
    return {"key": key, "published": pub(sid), "source": sid, "doc": doc + unit, "quote": part(p, rx)}


CAPEX = r"The company estimates that {} capital and exploratory expenditures will be \$[\d.]+ billion, including \$[\d.]+ billion of spending by affiliates\."
RICO = r"On March 4, 2014, the Federal District Court entered a judgment in favor of Chevron, prohibiting the defendants from seeking to enforce the Lago Agrio judgment in the United States and further prohibiting them from profiting from their illegal acts\."
AFFIRM = r"On August 8, 2016, the Second Circuit issued a unanimous opinion affirming in full the judgment of the Federal District Court in favor of Chevron\."
PZONE = r"Beginning in May 2015, production in the Partitioned Zone was shut in as a result of continued difficulties in securing work (14 )?and equipment permits\."
MATTERS = [
    M("Ecuador judgment", 2013, r"On November 13, 2013, the National Court ratified the judgment but nullified the \$8,600 punitive damage assessment, resulting in a judgment of \$9,500\.", ", in $ millions"),
    M("Frade Field", 2013, r"On October 1, 2013, the Court dismissed the two civil lawsuits and approved a settlement under which Chevron and its consortium partners agreed to spend approximately \$43 million on social and environmental programs\."),
    M("capital spending", 2013, CAPEX.format(2014)),
    M("Ecuador judgment", "10-Q Q1 2014", RICO),
    M("asset sales", "release Q2 2014", r"Completed the sale of the company’s nonoperated interest in a producing concession in Chad and the related export pipeline interests in Chad and Cameroon for approximately \$1\.3 billion\."),
    M("asset sales", "release Q3 2014", r"Announced the sale of a 30 percent interest in the Duvernay shale play for \$1\.5 billion\."),
    M("Ecuador judgment", 2014, RICO),
    M("asset sales", 2014, r"Other income of \$4\.4 billion in 2014 included net gains from asset sales of \$3\.6 billion before-tax\."),
    M("capital spending", 2014, CAPEX.format(2015)),
    M("share repurchases", 2014, r"Given the change in market conditions, the company is suspending the share repurchase program for 2015\."),
    M("asset sales", "release Q1 2015", r"Cash proceeds of \$3\.6 billion were received upon settlement on April 2, and a gain on sale of \$1\.6 billion will be reflected in second quarter 2015 results\."),
    M("asset sales", "release Q2 2015", r"Completed the sale of the company’s 50 percent interest in Caltex Australia Limited\."),
    M("Partitioned Zone", "release Q2 2015", r"Normal field declines, the Partitioned Zone shut-in, and the effect of asset sales partially offset these effects\."),
    M("workforce reductions", "release Q2 2015", r"the effects of charges related to reductions in corporate staffs"),
    M("Partitioned Zone", "10-Q Q2 2015", r"In the Partitioned Zone between Saudi Arabia and Kuwait, production was shut-in at the end of May as a result of continued difficulties in securing work and equipment permits\."),
    M("workforce reductions", "10-Q Q2 2015", r"In second quarter 2015, the company recorded charges for employee reduction programs related to the restructuring and reorganization of its corporate staffs and certain upstream operations\."),
    M("capital spending", "release Q3 2015", r"We expect capital and exploratory expenditures for 2016 to be \$25-28 billion, roughly 25 percent lower than this year’s budget"),
    M("workforce reductions", "release Q3 2015", r"With the lower investment, we anticipate reducing our employee workforce by 6-7,000\."),
    M("Ecuador judgment", 2015, RICO),
    M("asset sales", 2015, r"Other income of \$3\.9 billion in 2015 included net gains from asset sales of \$3\.2 billion before-tax\."),
    M("capital spending", 2015, CAPEX.format(2016)),
    M("share repurchases", 2015, r"No purchases were made under the company's share repurchase program in 2015\."),
    M("Partitioned Zone", 2015, PZONE),
    M("workforce reductions", 2015, r"The employee reductions are expected to be substantially completed by the end of 2016\."),
    M("Tengiz expansion", "release Q2 2016", r"We recently announced the final investment decision on the Future Growth and Wellhead Pressure Management Project at Tengiz in Kazakhstan"),
    M("Ecuador judgment", "10-Q Q3 2016", AFFIRM),
    M("Ecuador judgment", 2016, AFFIRM),
    M("asset sales", 2016, r"Realizing net proceeds from asset sales of \$2\.8 billion during 2016, with additional transactions expected to close in 2017\."),
    M("capital spending", 2016, CAPEX.format(2017)),
    M("Partitioned Zone", 2016, PZONE),
    M("workforce reductions", 2016, r"The employee reduction programs are substantially completed and the remaining payments are anticipated to be made in early 2017\."),
    M("Tengiz expansion", 2016, r"Announced final investment decision on the Future Growth and Wellhead Pressure Management Project at the company's 50 percent-owned affiliate, Tengizchevroil"),
    M("asset sales", "release Q1 2017", r"Signed agreement to sell refining and marketing assets in British Columbia and Alberta\."),
    M("Bangladesh", "release Q1 2017", r"Announced agreement to sell upstream operations\."),
    M("Ecuador judgment", "10-Q Q2 2017", r"On June 19, 2017, the United States Supreme Court denied the defendants' petition for a Writ of Certiorari\."),
    M("chief executive", "8-K", r"On September 27, 2017, John S\. Watson, Chairman of the Board of Directors \(the “Board”\) and Chief Executive Officer of Chevron Corporation \(“Chevron”\), elected to retire from Chevron and will resign as a Director, Chairman of the Board and Chief Executive Officer, effective February 1, 2018\."),
    M("asset sales", "release Q3 2017", r"primarily from the sale of the company’s Canadian refining and marketing assets"),
    M("Bangladesh", "release Q3 2017", r"our Bangladesh operations that we no longer intend to sell"),
]
assert [m["published"] for m in MATTERS] == sorted(m["published"] for m in MATTERS), "company matters must be in date order"
for q, k in P10Q.items():                              # the tax law of December 2017 is in no filing of the range
    assert not re.search(r"Tax Cuts and Jobs", text(k)), q

# ══════════════════════════════════════════════════════════════════
# 8. Append to the 2008-2013 sheet
# ══════════════════════════════════════════════════════════════════
F["_doc"] += (" 2014-2017 (gen_cvx_2014.py) only appends: a production outlook a 10-Q revises in numbers joins 'guides' (display only); 'events' holds each 10-K's "
              "own words on greenhouse-gas regulation from the FY2014 10-K, which count from ENERGY_TRANSITION's live date (2015-12-12); a loss year with no company "
              "figure excluding its items (FY2016) leaves the EPS history ('eps_excluded', 'excluded_note').")
F["sources"] = dict(sorted({**F["sources"], **SOURCES}.items(), key=lambda kv: int(kv[0][2:])))
for k, x in (("history_vintages", VINTAGES), ("prints", PRINTS), ("interim_updates", INTERIMS), ("guides", GUIDES), ("dividends", DIVIDENDS),
             ("events", EVENTS), ("company_matters", MATTERS)):
    assert not F[k] or F[k][-1]["published"] < x[0]["published"], k
    F[k] += x
for k, x in OLD.items():                               # every earlier fact unchanged
    if k == "_doc":
        assert F[k].startswith(x)
    elif isinstance(x, list):
        assert F[k][:len(x)] == x and all(y["published"] > "2013-12-31" for y in F[k][len(x):]), k
    elif k == "sources":
        assert all(F[k][i] == s for i, s in x.items()) and all(F[k][i]["published"] > "2013-12-31" for i in F[k] if i not in x)
    else:
        assert F[k] == x, k
used = json.dumps({k: v for k, v in F.items() if k != "sources"})
assert all(f'"{i}"' in used for i in SOURCES), [i for i in SOURCES if f'"{i}"' not in used]
out = dump(F)
with open(os.path.join(D, "CVX_2013.json"), "w", encoding="utf-8") as fh:
    fh.write(dump(OLD))
if CHECK:
    with open(OUT, encoding="utf-8") as fh:
        assert fh.read() == out, "the generated fact sheet differs from the committed one"
    print("CVX.json matches")
else:
    with open(OUT, "w", encoding="utf-8") as fh:
        fh.write(out)
    print(f"wrote {OUT}: {len(F['prints'])} prints, {len(F['history_vintages'])} vintages, {len(F['sources'])} sources")
ck = {p: sorted(set(v)) for p, v in g["CHECKLIST"].items() if v}
with open(os.path.join(D, "checklist_cvx_2014.json"), "w", encoding="utf-8") as fh:
    json.dump(ck, fh, indent=1, ensure_ascii=False)
print(f"checklist: {sum(len(v) for v in ck.values())} strings in {len(ck)} files; year-ago figures restated in a later release: {len(SEAMS)}")
for k, v in SEAMS.items():
    print("  ", *k, "now", v[0], "was", v[1])
