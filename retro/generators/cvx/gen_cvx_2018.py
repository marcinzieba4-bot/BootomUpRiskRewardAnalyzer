#!/usr/bin/env python3
"""
Extend retro/facts/CVX.json (Chevron Corporation, NYSE: CVX, CIK 93410) with 2018-2021 from the filings' converted rows.

    python3 -I retro/generators/cvx/gen_cvx_2018.py CVX_DIR [--check]

CVX_DIR is the edgar.py download directory of the older generators (their docstrings list the downloads) plus:
    python3 retro/tools/edgar.py fetch 93410 CVX_DIR --from 2018-01-01 --to 2021-12-31 --forms 8-K 8-K/A 10-Q 10-K 10-K/A
gen_cvx_2014.py is run in memory up to its output (it runs the two older ones the same way), so every fact of 2008-2017 is read again from
its filing, and the result must be the committed 2008-2017 sheet byte for byte (OLD_SHA). The new facts are only appended to it, with the
same readers: each figure from its own labelled row, every rate computed, every quoted sentence asserted in its own filing,
CVX_DIR/checklist_cvx_2018.json written for retro/tools/verbatim.py. No filing accepted after 2021-12-31 is read. --check compares the
output with the committed sheet, and CVX_DIR/CVX_2017.json is written with the 2008-2017 sheet either way.
"""
import copy
import hashlib
import json
import os
import re

HERE = os.path.dirname(os.path.abspath(__file__))
OLD_SHA = "0ea385ddcc49828d6478cdae5777008be2616fd455281363ce183ae1634ee185"
END = "2021-12-31"
_p = os.path.join(HERE, "gen_cvx_2014.py")
with open(_p, encoding="utf-8") as _fh:
    _head, _tail = _fh.read().split("out = dump(F)\n")
o = {"__file__": _p, "__name__": "gen_cvx_2014"}
exec(compile(_head, _p, "exec"), o)
OLD, g, dump = o["F"], o["g"], o["dump"]
assert hashlib.sha256(dump(OLD).encode()).hexdigest() == OLD_SHA, "the 2008-2017 facts differ from the committed 2008-2017 sheet"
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
PRINT_SPEC = [("Q4 2017", "CV104", A("18-000005")), ("Q1 2018", "CV107", A("18-000012")), ("Q2 2018", "CV108", A("18-000026")),
              ("Q3 2018", "CV109", A("18-000031")), ("Q4 2018", "CV111", A("19-000002")), ("Q1 2019", "CV114", A("19-000011")),
              ("Q2 2019", "CV117", A("19-000026")), ("Q3 2019", "CV118", A("19-000035")), ("Q4 2019", "CV120", A("20-000005")),
              ("Q1 2020", "CV123", A("20-000015")), ("Q2 2020", "CV126", A("20-000036")), ("Q3 2020", "CV128", A("20-000047")),
              ("Q4 2020", "CV129", A("21-000003")), ("Q1 2021", "CV131", A("21-000012")), ("Q2 2021", "CV133", A("21-000028")),
              ("Q3 2021", "CV134", A("21-000043"))]
TENK = {2017: ("CV106", A("18-000010")), 2018: ("CV112", A("19-000008")), 2019: ("CV121", A("20-000010")), 2020: ("CV130", A("21-000009"))}
TENQ = {"Q3 2018": ("CV110", A("18-000035"), "the 2018 production outlook as revised; the arbitral award of August 30, 2018 on Ecuador"),
        "Q1 2020": ("CV124", A("20-000020"), "the 2020 production outlook as revised; production curtailments"),
        "Q1 2021": ("CV132", A("21-000015"), "the dividend of $1.34 a quarter"),
        "Q3 2021": ("CV135", A("21-000046"), "planned spending on the lower carbon strategy")}
# the 8-Ks other than earnings releases: (document pattern, title, what it supports)
OTHER = {"ceo": ("CV105", A("18-000007"), "8-K__*.rows.txt", "Chevron 8-K of 2018-02-02 (item 5.02)", "the election of the Chairman and Chief Executive Officer"),
         "apc": ("CV113", "0000950142-19-000800", "EX-99.1__*.rows.txt", "Chevron news release of 2019-04-12 on Anadarko (8-K, exhibit 99.1)", "the agreement to acquire Anadarko"),
         "apc_no": ("CV115", "0000950142-19-001037", "EX-99.1__*.rows.txt", "Chevron news release of 2019-05-09 on Anadarko (8-K, exhibit 99.1)", "no counterproposal for Anadarko"),
         "apc_end": ("CV116", "0000950142-19-001066", "8-K__*.rows.txt", "Chevron 8-K of 2019-05-10 (item 1.02)", "the Merger Agreement with Anadarko terminated, the $1 billion fee"),
         "budget": ("CV119", A("19-000040"), "EX-99.1__*.rows.txt", "Chevron news release of 2019-12-10 (8-K, exhibit 99.1)", "the 2020 capital program; the impairments expected in Q4 2019"),
         "covid": ("CV122", A("20-000012"), "EX-99.1__*.rows.txt", "Chevron news release of 2020-03-24 (8-K, exhibit 99.1)", "the 2020 capital program and production outlook as cut; share repurchases suspended"),
         "nbl": ("CV125", "0000950142-20-001757", "EX-99.1__*.rows.txt", "Chevron news release of 2020-07-20 on Noble Energy (8-K, exhibit 99.1)", "the agreement to acquire Noble Energy"),
         "nbl_done": ("CV127", "0001193125-20-263371", "EX-99.1__*.rows.txt", "Chevron news release of 2020-10-05 on Noble Energy (8-K, exhibit 99.1)", "the acquisition of Noble Energy completed")}
SOURCES = {}


def add(sid, acc, title, u, supports):
    p, filed = dated(acc)
    assert p <= END, (sid, p)
    SOURCES[sid] = {"published": p, "title": title, "url": u, "filed": filed, "supports": supports}


PREL = {q: path("eightk", a, "EX-99.1__*.rows.txt") for q, _, a in PRINT_SPEC}
POTH = {k: path("eightk", a, pat) for k, (_, a, pat, _, _) in OTHER.items()}
P10Q = {q: path("tenq", a, "10-Q__*.rows.txt") for q, (_, a, _) in TENQ.items()}
for y, (sid, a) in TENK.items():
    P10K[y], K[y] = path("tenk", a, "10-K__*.rows.txt"), sid
    add(sid, a, f"Chevron FY{y} 10-K", url(a, P10K[y]), f"FY{y} history vintage: five-year summary, statements, segment note, selected operating data, "
                                                        f"risk factors; the {y + 1} production outlook; the company's words on the matters listed")
for q, sid, a in PRINT_SPEC:
    add(sid, a, f"Chevron {q} results (8-K, exhibit 99.1)", url(a, PREL[q]), f"{q} results, operating statistics, capital and exploratory expenditures")
for k, (sid, a, _, title, what) in OTHER.items():
    add(sid, a, title, url(a, POTH[k]), what)
for q, (sid, a, what) in TENQ.items():
    add(sid, a, f"Chevron {q} 10-Q", url(a, P10Q[q]), what)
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
# 3. Prints (the 2008-2017 encoding)
# ══════════════════════════════════════════════════════════════════
ITEMS = {     # the sentences on one-off items the release names
    "Q4 2017": [r"^Included in the quarter were non-cash provisional tax benefits of \$2\.02 billion"],
    "Q1 2018": [],
    "Q2 2018": [r"^Included in the current quarter was a receivable write-down of \$270 million"],
    "Q3 2018": [r"^Included in the current quarter were a write-off, an asset impairment, and a non-recurring contractual settlement"],
    "Q4 2018": [r"^Included in the current quarter was an asset write-off totaling \$270 million"],
    "Q1 2019": [],
    "Q2 2019": [r"^Included in the current quarter were earnings of \$740 million associated with the Anadarko merger termination fee"],
    "Q3 2019": [r"^Included in the current quarter was a tax charge of \$430 million"],
    "Q4 2019": [r"^Included in the current quarter were previously announced upstream impairments", r"The company also recognized a \$1\.2 billion gain on the sale of the U\.K\. Central North Sea assets in the fourth quarter\."],
    "Q1 2020": [r"^Included in the current quarter was a gain of \$240 million"],
    "Q2 2020": [r"^Included in the current quarter were impairments and other net charges of \$1\.8 billion", r"^The company also fully impaired its \$2\.6 billion"],
    "Q3 2020": [r"^Included in the current quarter was a charge of \$130 million"],
    "Q4 2020": [r"^Included in the current quarter was a charge of \$120 million"],
    "Q1 2021": [r"^Included in the current quarter were pension settlement costs and legal reserves"],
    "Q2 2021": [r"^Included in the current quarter were remediation charges"],
    "Q3 2021": [r"^Included in the current quarter were asset sale gains of \$200 million"],
}
# the release's own words on share repurchases (a release without any says so)
BUYBACK = {"Q2 2018": r"This enables us to initiate share repurchases, which are expected to be \$3 billion per year based on our current outlook\.",
           "Q3 2018": r"repurchase \$750 million of the company’s common stock", "Q4 2018": r"Share repurchases of \$1\.0 billion in fourth quarter",
           "Q2 2019": r"Share repurchases of \$1\.0 billion in second quarter", "Q3 2019": r"we increased share repurchases to \$1\.25 billion",
           "Q4 2019": r"repurchased \$4 billion of shares", "Q1 2020": r"previously announced suspension of share repurchases",
           "Q2 2021": r"We will resume share repurchases in the third quarter at an expected rate of \$2-3 billion per year\.",
           "Q3 2021": r"repurchased \$625 million of shares during the quarter"}
ADJ = {}      # the company's earnings per share excluding special items and foreign currency effects, as each release's Attachment 5 gives them
ADJ_ROW = r"Total (Earnings Excluding Special Items and FX|Adjusted Earnings/\(Loss\)) per share"
PRINTS = []
for q, sid, acc in PRINT_SPEC:
    p, nq, fy = PREL[q], int(q[1]), int(q[3:])
    n = 2 if nq == 1 else 4
    inc, per = r"^CONSOLIDATED STATEMENT OF INCOME", r"(?i)^PER.SHARE OF COMMON STOCK"
    rev = row(p, r"Total Revenues and Other Income", n, inc)
    pre = row(p, PRETAX, n, inc)
    tax = row(p, TAX, n, inc)
    dil = [row(p, r"[–—-]\s?Diluted", n, per, nth=k) for k in (0, 1)]       # EPS, then the average shares (thousands)
    # the income statement's dividend line leaves the releases with Q3 2018; no other line of them gives the quarter's dividend per share
    dps = row(p, r"Dividends", n, per) if any(l.startswith("Dividends |") for l in text(p).split("\n")) else None
    oe = row(p, r"Worldwide", n, r"^TOTAL NET OIL-EQUIVALENT PRODUCTION")
    pps = row(p, r"Worldwide", n, r"^SALES OF REFINED PRODUCTS")
    ref = row(p, r"Worldwide", n, r"^REFINERY INPUT")
    capex = row(p, r"Worldwide", n, r"^CAPITAL AND EXPLORATORY EXPENDITURES ?\(\d\)")
    cash = row(p, r"Cash and Cash Equivalents", 2)
    assert all(1000 < b < 4000 for b in oe) and 1500 < capex[0] < 8000 and pps[0] > ref[0] > 1000, (q, "a row was read from the wrong table")
    pubd, filed = dated(acc)
    assert "before the open" in filed, (q, filed)
    m, m0 = pre[0] / rev[0] * 100, pre[1] / rev[1] * 100
    items = [pick(p, i) if i.startswith("^") else part(p, i) for i in ITEMS[q]]
    call, rel = part(p, r"8:00 a\.m\. P[SD]?T"), part(p, r"FOR RELEASE AT \d:\d\d AM P[SD]?T")
    if q in BUYBACK:
        ret = f"'{part(p, BUYBACK[q])}' ({q} release)"
    else:
        assert not re.search(r"share repurchase|repurchased|buyback", re.sub(r"Among the important factors.*?(?=ATTACHMENT|Attachment 1)", "", norm(text(p)))), q
        ret = f"no common stock buyback figure in the {q} release"
    if dps:
        ret += f"; ${dps[0]:.2f} a share of dividends in the quarter"
    mon, day = int(pubd[5:7]), int(pubd[8:])
    P = {"quarter": q, "fy": fy, "q": nq, "published": pubd, "source": sid, "release": f"{MONTH[mon]} {day}",
         "release_time": f"before the open on {MONTH[mon]} {day}: '{rel}'; 8-K accepted {filed.split(',')[0].split(' ', 1)[1]}; call at {call}",
         "period_end": f"{fy}-" + {1: "03-31", 2: "06-30", 3: "09-30", 4: "12-31"}[nq],
         "raw": {"rev_m": rev[0], "rev_prior_m": rev[1], "pretax_m": pre[0], "pretax_prior_m": pre[1], "oe_kbd": oe[0], "oe_prior_kbd": oe[1],
                 "pps_kbd": pps[0], "pps_prior_kbd": pps[1], "ref_kbd": ref[0], "ref_prior_kbd": ref[1]},
         "sales_note": f"total revenues and other income ${rev[0]:,.0f}M vs ${rev[1]:,.0f}M",
         "pretax_margin_note": f"income (loss) before income tax expense {usd(pre[0])} vs {usd(pre[1])}",
         "production_note": part(p, r"Worldwide net oil-equivalent production was [23]\.\d\d million barrels per day in (the )?\w+ quarter 20\d\d, .{0,90}?(from a year ago|from first quarter 2020)(, and a new quarterly record)?\."),
         "eps_q": dil[0][0], "eps_q_prior": dil[0][1],
         "eps_note": ("the release names, among other items: " + " ".join(f"'{i}'" for i in items)) if items else "",
         "diluted_shares_m": round(dil[1][0] / 1000, 3), "cash_b": round(cash[0] / 1000, 3),
         "cash_note": f"cash and cash equivalents ${cash[0]:,.0f}M", "capex_note": f"${capex[0]:,.0f}M vs ${capex[1]:,.0f}M",
         "next_print": f"Q{nq % 4 + 1} {fy + (nq == 4)} print ({NEXT[nq]})", "cash_return_text": ret,
         "sales_b": rev[0] / 1000, "sales_pct": pct(rev[1], rev[0]), "pretax_margin": round(m, 2), "pretax_margin_bp": round((m - m0) * 100, 1),
         "production_pct": pct(oe[1], oe[0]), "product_sales_pct": pct(pps[1], pps[0]), "refinery_pct": pct(ref[1], ref[0])}
    # earnings per share without special items (and foreign currency effects): published from the Q4 2019 release (2020-01-31), never before
    has = [l for l in text(p).split("\n") if "|" in l and re.fullmatch(ADJ_ROW, l.split("|")[0].strip(), re.I)]
    if q in ("Q4 2019", "Q2 2020", "Q3 2020", "Q4 2020", "Q1 2021", "Q2 2021", "Q3 2021"):
        a = row(p, ADJ_ROW, n)
        ADJ[q] = a
        P["eps_note"] += (f" The release's earnings per share excluding special items and foreign currency effects: "
                          f"{'-' if a[0] < 0 else ''}${abs(a[0]):.2f} vs {'-' if a[1] < 0 else ''}${abs(a[1]):.2f} for the quarter (shown only).")
    else:
        assert not has and not re.search(r"excluding special items|adjusted earnings|adjusted loss|operating earnings (were|of)", norm(text(p)), re.I), q
    if nq == 4:
        L, eps = f"FY{fy % 100:02d}", dil[0][2]
        loss, adj = eps <= 0, ADJ[q][2] if q in ADJ else None
        assert (fy, loss, adj) in ((2017, False, None), (2018, False, None), (2019, False, 6.27), (2020, True, -0.20)), (q, loss, adj)
        P["fy_actual"] = {
            "fy": fy, "fy_label": L, "eps_normalized": None if loss else adj or eps, "revenue_usd_b": rev[2] / 1000, "diluted_shares_m": round(dil[1][2] / 1000, 3),
            "normalization_note": (f"{L} (${-eps:.2f} a share of net loss, diluted, {q} release) is excluded: the company's figure excluding special items and foreign currency effects is a loss too, ${-adj:.2f} a share, and a loss has no P/E" if loss else
                                   f"{L} ${adj:.2f}, the company's diluted earnings per share excluding special items and foreign currency effects, first published in the {q} release (GAAP ${eps:.2f})" if adj else
                                   f"{L} ${eps:.2f} net income per share, diluted, from the {q} release (it publishes no figure excluding any item)"),
            "pretax_margin": round(pre[2] / rev[2] * 100, 2),
            "pretax_margin_note": f"{L} income (loss) before income tax expense {usd(pre[2])} / total revenues and other income ${rev[2]:,.0f}M ({q} release)",
            "sales_growth": pct(rev[3], rev[2]), "production_pct": pct(oe[3], oe[2]),
            "production_note": f"{oe[2]:,.0f} thousand barrels a day vs {oe[3]:,.0f}, {q} release",
            "tax_rate": round(tax[2] / pre[2], 4),
            "tax_note": f"{L} effective rate: income tax expense (benefit) {usd(tax[2])} / income (loss) before income tax expense {usd(pre[2])}"}
        if loss:
            P["fy_actual"]["excluded_note"] = (f"a net loss of ${-eps:.2f} a share, diluted, and a loss of ${-adj:.2f} on the company's figure excluding special items "
                                               f"and foreign currency effects, {q} release")
        if q == "Q4 2019":                              # the same table gives 2018 on the same basis for the first time: it replaces GAAP from this date
            P["fy_actual"]["restates"] = {"2018": ADJ[q][3]}
            assert (ADJ[q][3], dil[0][3]) == (8.07, 7.74)
            P["fy_actual"]["normalization_note"] += f"; the release gives FY18 on the same basis, ${ADJ[q][3]:.2f} (GAAP ${dil[0][3]:.2f}), which replaces the GAAP figure from here"
    PRINTS.append(P)
# one-off tests on the years kept at GAAP (each on its own Q4 release). 2017: the benefits it names ($2.02 billion of tax benefits and $1.44 billion of
# gains) are under half its net income, and under its income without them (the AVGO FY2018 mirror). 2018: $1.59 billion of charges against $14,824M
NI = {y: row(PREL[f"Q4 {y}"], r"NET INCOME( \(LOSS\))? ATTRIBUTABLE TO CHEVRON CORPORATION", 4)[2] for y in (2017, 2018, 2019, 2020)}
assert NI == {2017: 9195, 2018: 14824, 2019: 2924, 2020: -5543}
assert 2020 + 1440 < NI[2017] / 2 and 1590 < NI[2018]
# 2019 at GAAP would be distorted (net special-item charges of $8,660M against $2,924M of net income): the published figure keeps the year in
SPECIAL19 = row(PREL["Q4 2019"], r"Total Special Items", 12)[8]
assert SPECIAL19 == -8660 and -SPECIAL19 > NI[2019]
allp = {p["quarter"]: p for p in OLD["prints"] + PRINTS}
SEAMS = {}
for q, p in allp.items():                              # each year-ago figure against the year-ago release: a difference is a restatement
    b0 = allp.get(f"{q[:3]}{int(q[3:]) - 1}")
    if b0 and p["published"] > "2017-12-31":
        for a, b in (("rev_prior_m", "rev_m"), ("pretax_prior_m", "pretax_m"), ("oe_prior_kbd", "oe_kbd"), ("pps_prior_kbd", "pps_kbd"), ("ref_prior_kbd", "ref_kbd")):
            if p["raw"][a] != b0["raw"][b]:
                SEAMS[(q, a)] = (p["raw"][a], b0["raw"][b])

# ══════════════════════════════════════════════════════════════════
# 5. History vintages
# ══════════════════════════════════════════════════════════════════
_G = "Regulation of greenhouse gas (GHG) emissions could increase Chevron’s operational costs and reduce demand for Chevron’s hydrocarbon and other products"
GHG = {2017: _G, 2018: _G,
       2019: "Regulation of greenhouse gas (GHG) emissions has increased and could continue to increase Chevron’s operational costs and reduce demand for Chevron’s hydrocarbon and other products",
       2020: "Legislation, regulation, and other government actions related to greenhouse gas (GHG) emissions and climate change could continue to increase Chevron’s operational costs and reduce "
             "demand for Chevron’s hydrocarbon and other products"}
COMMODITY = ("Chevron is primarily in a commodities business that has a history of price volatility. The single largest variable that affects the "
             "company’s results of operations is the price of crude")   # the FY2020 10-K breaks the page before "oil"
OUTLOOK = {2017: "The company estimates its average worldwide oil-equivalent production in 2018 will grow 4 to 7 percent compared to 2017, assuming a Brent crude oil price of $60 per barrel and excluding the impact of anticipated 2018 asset sales.",
           2018: "The company estimates its average worldwide oil-equivalent production in 2019 will grow 4 to 7 percent compared to 2018, assuming a Brent crude oil price of $60 per barrel and excluding the impact of anticipated 2019 asset sales.",
           2019: "The company estimates its average worldwide oil-equivalent production in 2020 will grow up to 3 percent compared to 2019, assuming a Brent crude oil price of $60 per barrel and excluding the impact of anticipated 2020 asset sales.",
           2020: "The company estimates its average worldwide oil-equivalent production in 2021 will grow up to 3 percent compared to 2020, assuming a Brent crude oil price of $50 per barrel and excluding the impact of anticipated 2021 asset sales."}
RETAIL = r"the company supplied directly or through retailers and marketers (to )?approximately [\d,]+ Chevron- and Texaco-\s?branded (motor vehicle )?service stations"
# the company's figures excluding special items and foreign currency effects: (value, source, GAAP), from the FY2019 vintage on
SID = {q: sid for q, sid, _ in PRINT_SPEC}
ADJUSTED = {2018: (ADJ["Q4 2019"][3], SID["Q4 2019"]), 2019: (ADJ["Q4 2019"][2], SID["Q4 2019"])}
assert ADJ["Q4 2020"][3] == ADJUSTED[2019][0]           # repeated a year later, unchanged
VINTAGES, GUIDES = [], []
for v in TENK:
    p, yrs, L = P10K[v], range(v - 9, v + 1), f"FY{v % 100:02d}"
    e = {y: g["eps_of"](y, v) for y in yrs}
    gaap = dict(e)
    if v >= 2019:                                     # no 10-K of the range gives the company's figure: the release that publishes it does
        e.update({y: x for y, x in ADJUSTED.items() if y in e})
    gone = {y: x for y, x in e.items() if x[0] <= 0}  # a loss with no company figure excluding its one-offs leaves the EPS history
    assert set(gone) == ({2016, 2020} if v == 2020 else {2016})
    e = {y: x for y, x in e.items() if y not in gone}
    lk = lambda y: max(k for k in FIVE if k <= v and y in FIVE[k])
    r = {y: (FIVE[lk(y)][y]["rev"], K[lk(y)]) for y in yrs}
    s = {y: g["shares_of"](y, v) for y in yrs}
    inc, pre = FIVE[v][v]["rev"], FIVE[v][v]["pretax"]
    tax = row(p, TAX, 5, SUM)[0]
    ocf = row(p, r"Net Cash Provided by Operating Activities(1,2)?", 3)[0]
    cap = -row(p, r"Capital expenditures(1,2)?", 3)[0]
    paid = -row(p, r"Cash dividends [–-] common stock", 3)[0]
    bb = -row(p, r"Net (sales \(purchases\)|sales|purchases) of treasury shares", 3)[0]
    oe = row(p, r"Total", 3, [r"^Selected Operating Data1,2$", r"^Worldwide Upstream$"])
    seg = [[name, a / 1000, pct(b, a)] for name in ("Upstream", "Downstream")
           for a, b, _ in [row(p, rf"Total {name}\*?", 3, r"^Segment Sales and Other Operating Revenues Operating segment sales")]]
    comp = quote(p, "Strong competition exists in all sectors of the petroleum and petrochemical industries")
    biz = part(p, r"manages its investments in subsidiaries and affiliates and provides administrative, financial, management and technology support to U\.S\. and international subsidiaries that engage in "
                  r"(fully integrated petroleum operations, chemicals operations, (mining operations, )?and power and energy services|integrated energy and chemicals operations)")
    assert not re.search(r"excluding special items|adjusted (earnings|loss)", norm(text(p)), re.I), v
    note = ("diluted EPS (net income attributable to Chevron where the filing reports it so, income from continuing operations otherwise), before extraordinary items and the cumulative effect of "
            "accounting changes, each year from the latest filing that reports it"
            + ("".join(f"; {y} is the company's earnings per share excluding special items and foreign currency effects, ${e[y][0]:.2f} (GAAP ${gaap[y][0]:.2f}), from the Q4 2019 release"
                       for y in ADJUSTED if v >= 2019 and y in e))
            + "".join(f"; {y} (a net loss of ${-x[0]:.2f} a share, diluted) is excluded, " + ("a loss of $0.20 on the company's figure excluding special items and foreign currency effects too" if y == 2020
                                                                                             else "with no company figure excluding its items") for y, x in gone.items()))
    V = {"published": pub(K[v]), "source": K[v],
         "sources": list(dict.fromkeys([K[v]] + sorted({x[1] for d in (e, r, s) for x in d.values()}, key=lambda t: -int(t[2:])))),
         "company": "Chevron Corporation", "exchange": "NYSE", "fy_label": L,
         "why": (f"Chevron '{biz}'; '{quote(p, 'Chevron is exposed to the effects of changing commodity prices')}' '{quote(p, COMMODITY + ('' if v == 2020 else ' oil'))}'; "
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
         "groups_basis": f"{L} segment sales and other operating revenues, {'after intersegment eliminations' if v >= 2019 else 'intersegment sales included'} (FY{v} 10-K; all other not shown)"}
    if gone:
        V["eps_excluded"] = {str(y): f"a net loss of ${-x[0]:.2f} a share, diluted, " + ("and a loss of $0.20 on the company's figure excluding special items and foreign currency effects (Q4 2020 release)"
                                                                                            if y == 2020 else "with no company figure excluding its items") + f", FY{v} 10-K" for y, x in gone.items()}
    d4 = [l for l in text(p).split("\n") if re.match(r"(?i)^dividends\b.*\|", l) and len(cells(l)) == 8]
    rate = cells(quote(p, d4[0]))[0]
    V.update(dividend_annual=round(rate * 4, 2), dividend_note=f"${rate:.2f} in the fourth quarter of {v} (FY{v} 10-K's quarterly table)")
    # the themes whose registered scope names no oil and gas producer are read on the 10-K in force; the builder quotes the live ones only
    V["theme_words"] = {"ECOMMERCE": "e-commerce", "STREAMING": "streaming", "CRYPTO": "cryptocurrency"}
    for w in (r"e-?commerce", "streaming", "crypto", r"electric (vehicle|car)", "electrif"):
        assert not re.search(w, text(p), re.I), (v, w)
    # from FY2017 the risk factor on cyberattacks uses the word cloud, of the company's own systems and nowhere else
    assert all(re.search(r"IT systems|third-party IT .{0,90}systems, including the cloud", l) for l in re.findall(r"[^.]*\bcloud\b[^.]*\.", norm(text(p)), re.I)), v
    V["theme_own_words"] = {"CLOUD": ["cloud", part(p, r"the IT systems of cloud providers")]}
    V["fuel_retail_words"] = part(p, RETAIL)
    VINTAGES.append(V)
    GUIDES.append({"fy": v + 1, "published": pub(K[v]), "source": K[v], "doc": f"FY{v} 10-K", "production_quote": quote(p, OUTLOOK[v]),
                   "note": "a growth range" + f", against {v}'s {oe[0]:,.0f} thousand barrels a day"})
EXPECT = {2008: 11.67, 2009: 5.24, 2010: 9.48, 2011: 13.44, 2012: 13.32, 2013: 11.09, 2014: 10.14, 2015: 2.45, 2017: 4.85, 2018: 7.74, 2019: 6.27}
for v, V in zip(TENK, VINTAGES):
    want = {y: x for y, x in EXPECT.items() if v - 9 <= y <= v} | ({2018: 8.07} if v >= 2019 else {})
    assert {int(y): x for y, x in V["eps_normalized"].items()} == want, v
    assert len(want) == {2017: 9, 2018: 9, 2019: 9, 2020: 8}[v]
assert [p["fy_actual"]["eps_normalized"] for p in PRINTS if "fy_actual" in p] == [4.85, 7.74, 6.27, None]

# ── the outlook as a release, an 8-K or a 10-Q gives it first or revises it (an unchanged repeat adds nothing); display only like the 10-Ks' ──
REVISED = [("CV104", PREL["Q4 2017"], "Q4 2017 release", 2018, r"we expect that our 2018 production will continue to grow by 4 to 7 percent", "a growth range, against 2017's 2,728 thousand barrels a day"),
           ("CV110", P10Q["Q3 2018"], "Q3 2018 10-Q", 2018, r"The company expects net oil-equivalent production for the full-year 2018 to be at the top of the original guidance range of a 4 to 7 percent increase compared to 2017, excluding asset sales\.",
            "the FY2017 10-K's range stands, in words at its top"),
           ("CV111", PREL["Q4 2018"], "Q4 2018 release", 2019, r"We expect that 2019 production will continue to grow by 4 to 7 percent, excluding the impact of asset sales", "a growth range, against 2018's 2,930 thousand barrels a day"),
           ("CV122", POTH["covid"], "8-K of 2020-03-24", 2020, r"Excluding 2020 asset sales and price related contractual effects, the company expects 2020 production to be roughly flat relative to 2019\.",
            "in words, in the place of the FY2019 10-K's growth of up to 3 percent"),
           ("CV124", P10Q["Q1 2020"], "Q1 2020 10-Q", 2020, r"Excluding 2020 asset sales, production curtailments and price-related contractual effects, the company expects 2020 production to be relatively flat compared to 2019\.",
            "in words, now also before production curtailments")]
for sid, p, doc, fy, rx, nt in REVISED:
    GUIDES.append({"fy": fy, "published": pub(sid), "source": sid, "doc": doc, "production_quote": part(p, rx), "note": nt})
assert [p["raw"]["oe_kbd"] for p in PRINTS] and [p["fy_actual"]["production_note"][:5] for p in PRINTS if "fy_actual" in p][:2] == ["2,728", "2,930"]
for q in ("Q4 2019", "Q4 2020"):                       # these two releases give no outlook for the next year: the 10-K is the first
    assert not re.search(r"production (will|to) (continue to )?grow|\d percent growth", norm(text(PREL[q]))), q
GUIDES.sort(key=lambda x: x["published"])

# ── dividends: each rate from the first filing that states it ──
DIVIDENDS = [{"published": pub(sid), "source": sid, "quarterly": rate, "note": f"'{part(p, rx)}' ({doc})"} for sid, p, doc, rate, rx in (
    ("CV104", PREL["Q4 2017"], "Q4 2017 release", 1.12, r"approved a \$0\.04 per share increase in the quarterly dividend to \$1\.12 per share, payable in March 2018"),
    # each 10-K's quarterly table still ends with the old rate: its own sentence on the declaration carries the new one
    ("CV106", P10K[2017], "FY2017 10-K", 1.12, r"approved a \$0\.04 per share increase in the quarterly dividend to \$1\.12 per share, payable in March 2018"),
    ("CV112", P10K[2018], "FY2018 10-K", 1.19, r"approved a \$0\.07 per share increase in the quarterly dividend to \$1\.19 per share, payable in March 2019"),
    ("CV121", P10K[2019], "FY2019 10-K", 1.29, r"approved a \$0\.10 per share increase in the quarterly dividend to \$1\.29 per share, payable in March 2020"),
    ("CV132", P10Q["Q1 2021"], "Q1 2021 10-Q", 1.34, r"the company increased its quarterly dividend by \$0\.05 per share to \$1\.34 per common share, payable in June 2021"))]
for q, rate in (("Q4 2018", r"\$1\.19 per"), ("Q4 2019", r"\$1\.29 per"), ("Q1 2021", r"\$1\.34 per")):    # the releases before state the increase, not the rate
    assert not re.search(rate, norm(text(PREL[q]))), q
assert next(V for V in VINTAGES if V["source"] == "CV130")["dividend_annual"] == 5.16

# ══════════════════════════════════════════════════════════════════
# 6. ENERGY_TRANSITION (live from 2015-12-12): each 10-K's own words on greenhouse-gas regulation, and on its lower-carbon businesses
# ══════════════════════════════════════════════════════════════════
def transition(v, risk, short, offer, offer_short):
    p = P10K[v]
    q = part(p, risk)
    assert short in q
    return {"id": K[v], "published": pub(K[v]), "theme": "ENERGY_TRANSITION", "kind": "transition_company_acknowledged", "doc": f"FY{v} 10-K",
            "heading": quote(p, GHG[v]), "risk_quote": q, "risk_short": f"'{short}'", "offering": part(p, offer), "offering_short": offer_short}


ONSET = r"if a new onset of regulation contributes to a decline in the demand for the company’s products, this could have a material adverse effect on the company and its financial condition\."
QUEST = r"Carbon dioxide emissions from the upgrade process are reduced by the Quest carbon capture and storage facilities\."
EVENTS = [
    transition(2017, ONSET, "a decline in the demand for the company’s products", QUEST, "'the Quest carbon capture and storage facilities'"),
    transition(2018, ONSET, "a decline in the demand for the company’s products", QUEST, "'the Quest carbon capture and storage facilities'"),
    transition(2019, ONSET, "a decline in the demand for the company’s products",
               r"In 2018, Chevron established the Chevron Future Energy Fund with an initial commitment of \$100 million to invest in breakthrough technologies that enable the ongoing energy transition\.",
               "'the Chevron Future Energy Fund with an initial commitment of $100 million'"),
    transition(2020, r"GHG emissions-related legislation, regulations, and government actions and the effects of operating in a potentially carbon-constrained environment may result in increased and substantial capital, compliance, operating, and maintenance costs and could, among other things, reduce demand for hydrocarbons and the company’s hydrocarbon-based products; [^.]*revenues, and margins\.",
               "reduce demand for hydrocarbons and the company’s hydrocarbon-based products",
               r"At the El Segundo Refinery in California, enhancements are underway to enable production of renewable fuels including diesel, jet and gasoline from bio-feedstocks\.",
               "'production of renewable fuels' at the El Segundo Refinery")]

# ══════════════════════════════════════════════════════════════════
# 7. Company matters, in the company's own words, text only (the 2010-2013 encoding)
# ══════════════════════════════════════════════════════════════════
def M(key, where, rx, unit=""):
    """where: a 10-K year, 'release Qn YYYY', '10-Q Qn YYYY' or an OTHER key (8-K)."""
    if isinstance(where, int):
        sid, p, doc = K[where], P10K[where], f"FY{where} 10-K"
    elif where in OTHER:
        sid, p, doc = OTHER[where][0], POTH[where], "8-K of " + re.search(r"of (20\d\d-\d\d-\d\d)", OTHER[where][3]).group(1)
    elif where.startswith("release"):
        q = where[8:]
        sid, p, doc = next(s for x, s, _ in PRINT_SPEC if x == q), PREL[q], f"{q} release"
    else:
        q = where[5:]
        sid, p, doc = TENQ[q][0], P10Q[q], f"{q} 10-Q"
    return {"key": key, "published": pub(sid), "source": sid, "doc": doc + unit, "quote": part(p, rx)}


CAPEX = r"The company estimates that {} (organic )?capital and exploratory expenditures will be \$[\d.]+ billion, including \$[\d.]+ billion of spending by affiliates\."
SCOTUS = r"On June 19, 2017, the United States Supreme Court denied the defendants' petition for a Writ of Certiorari\."
AWARD = r"On August 30, 2018, the Tribunal issued its Phase Two award in favor of Chevron and Texpet\."
NOBLE = r"with approximately 58 million shares of Chevron common stock issued as consideration in the transaction, representing approximately 3 percent of shares of Chevron common stock outstanding"
MATTERS = [
    M("U.S. tax reform", "release Q4 2017", r"Included in 2017 were non-cash provisional tax benefits of \$2\.02 billion related to U\.S\. tax reform, gains on asset sales of \$1\.44 billion, and impairments and other non-cash charges of \$840 million\."),
    M("chief executive", "ceo", r"Michael K\. Wirth’s election as Chairman of the Board and Chief Executive Officer \(“CEO”\) of Chevron effective February 1, 2018"),
    M("U.S. tax reform", 2017, r"a \$2\.02 billion benefit from U\.S\. tax reform, which primarily reflected the remeasurement of U\.S\. deferred tax assets and liabilities"),
    M("Ecuador judgment", 2017, SCOTUS),
    M("asset sales", 2017, r"Other income of \$2\.6 billion in 2017 included net gains from asset sales of \$2\.2 billion before-tax\."),
    M("capital spending", 2017, CAPEX.format(2018)),
    M("share repurchases", 2017, r"No purchases were made under the company's share repurchase program in 2017, 2016, or 2015\."),
    M("Partitioned Zone", 2017, r"Beginning in May 2015, production in the Partitioned Zone was shut in as a result of continued difficulties in securing work and equipment permits\."),
    M("asset sales", "release Q1 2018", r"The company sold its interest in the Elk Hills Field in California in early April and expects to complete the sale of its southern Africa refining, marketing and lubricant assets later in the year\."),
    M("share repurchases", "release Q2 2018", r"This enables us to initiate share repurchases, which are expected to be \$3 billion per year based on our current outlook\."),
    M("asset sales", "release Q3 2018", r"a gain of \$350 million on the sale of southern Africa refining, marketing and lubricant assets"),
    M("Ecuador judgment", "10-Q Q3 2018", AWARD),
    M("share repurchases", "release Q4 2018", r"During the second half of the year we repurchased \$1\.75 billion of the company’s stock"),
    M("Ecuador judgment", 2018, AWARD),
    M("asset sales", 2018, r"The company's asset sale program for 2018 through 2020 is targeting before-tax proceeds of \$5-10 billion\."),
    M("capital spending", 2018, CAPEX.format(2019)),
    M("share repurchases", 2018, r"On February 1, 2019, the company announced that the Board of Directors authorized a new stock repurchase program with a maximum dollar limit of \$25 billion and no set term limits\."),
    M("Partitioned Zone", 2018, r"Beginning in May 2015, production in the Partitioned Zone was shut in as a result of continued difficulties in securing work and equipment permits\."),
    M("Anadarko", "apc", r"it has entered into a definitive agreement with Anadarko Petroleum Corporation \(NYSE: APC\) to acquire all of the outstanding shares of Anadarko in a stock and cash transaction valued at \$33 billion, or \$65 per share\."),
    M("Anadarko", "apc_no", r"it will not make a counterproposal and will allow the four-day match period to expire\."),
    M("Anadarko", "apc_end", r"following payment by Anadarko to Chevron of the termination fee of \$1 billion in cash, the Merger Agreement was terminated on May 9, 2019\."),
    M("asset sales", "release Q2 2019", r"we executed a sales agreement for our U\.K\. Central North Sea upstream assets, which we expect to close later this year\."),
    M("share repurchases", "release Q2 2019", r"we resumed buybacks in May and expect to be at our planned repurchase rate of \$5 billion per year in the third quarter"),
    M("impairments", "budget", r"these actions are estimated to result in non-cash, after tax impairment charges of \$10 billion to \$11 billion in its fourth quarter 2019 results, more than half related to the Appalachia shale\."),
    M("capital spending", "budget", r"Chevron Corporation today announced a 2020 organic capital and exploratory spending program of \$20 billion\."),
    M("impairments", "release Q4 2019", r"Included in the current quarter were previously announced upstream impairments and write-offs totaling \$10\.4 billion associated with Appalachia shale, Kitimat LNG, Big Foot and other projects\."),
    M("asset sales", "release Q4 2019", r"The company also recognized a \$1\.2 billion gain on the sale of the U\.K\. Central North Sea assets in the fourth quarter\."),
    M("impairments", 2019, r"\$8\.17 billion in 2019 impairment charges primarily associated with Appalachia shale and Big Foot"),
    M("Ecuador judgment", 2019, r"The Supreme Court of Canada denied the plaintiffs’ application for leave to appeal in April 2019, rendering the dismissal of Chevron Canada Limited final\."),
    M("asset sales", 2019, r"In November 2019, Chevron signed an agreement to sell its 9\.6 percent nonoperated interest in Azerbaijan International Operating Company and its 8\.9 percent interest in the Baku-Tbilisi-Ceyhan \(BTC\) pipeline affiliate\."),
    M("capital spending", 2019, CAPEX.format(2020)),
    M("share repurchases", 2019, r"The company purchased \$4 billion of its common stock in 2019 under its stock repurchase programs\."),
    M("Partitioned Zone", 2019, r"In December 2019, the governments of Saudi Arabia and Kuwait signed a memorandum of understanding to resolve the dispute and allow production to restart in the Partitioned Zone\."),
    M("COVID-19", "covid", r"Recent decreases in commodity prices, as a result of COVID-19 impacts on reduced demand and geopolitical pressures increasing supply, are expected to negatively impact the company’s future financial and operating results\."),
    M("capital spending", "covid", r"The company is reducing its guidance for 2020 organic capital and exploratory spending by 20% to \$16 billion\."),
    M("share repurchases", "covid", r"The \$5 billion annual share repurchase program has been suspended after repurchasing \$1\.75 billion of shares during the first quarter\."),
    M("asset sales", "covid", r"The company completed the sale of its interest in the Malampaya field in the Philippines with proceeds over \$500 million received in the first quarter\."),
    M("COVID-19", "release Q1 2020", r"Financial results in future periods are expected to be depressed as long as current market conditions persist\."),
    M("capital spending", "release Q1 2020", r"Chevron is further reducing its 2020 capital expenditure guidance by up to \$2 billion to \$14 billion\."),
    M("asset sales", "release Q1 2020", r"the close of asset sales in the Philippines in March and Azerbaijan in April, which together generated over \$1\.6 billion in proceeds this year\."),
    M("COVID-19", "10-Q Q1 2020", r"Production curtailment of 200-300 thousand barrels of oil equivalent per day is expected in May and could be 200-400 thousand barrels of oil equivalent per day in June\."),
    M("Noble Energy", "nbl", r"it has entered into a definitive agreement with Noble Energy, Inc\. \(NASDAQ: NBL\) to acquire all of the outstanding shares of Noble Energy in an all-stock transaction valued at \$5 billion, or \$10\.38 per share\."),
    M("impairments", "release Q2 2020", r"The company also fully impaired its \$2\.6 billion investment in Venezuela due to uncertainty associated with the current operating environment and overall outlook\."),
    M("COVID-19", "release Q2 2020", r"The economic impact of the response to COVID-19 significantly reduced demand for our products and lowered commodity prices\."),
    M("Noble Energy", "nbl_done", r"its acquisition of Noble Energy, Inc\. \(NASDAQ: NBL\) has been completed following approval by Noble Energy shareholders\."),
    M("asset sales", "release Q3 2020", r"the company signed an agreement in October to sell its Appalachia natural gas business\."),
    M("COVID-19", "release Q3 2020", r"The world’s economy continues to operate below pre-pandemic levels, impacting demand for our products which are closely linked to economic activity\."),
    M("asset sales", "release Q4 2020", r"The company also generated asset sales proceeds of \$2\.9 billion in 2020, including the sale of its Appalachia natural gas business in December\."),
    M("Noble Energy", 2020, NOBLE),
    M("Ecuador judgment", 2020, r"In August 2018, the Tribunal issued an award holding that the Ecuadorian judgment was based on environmental claims that Ecuador had settled and released, and that it was procured through fraud, bribery, and corruption\."),
    M("capital spending", 2020, CAPEX.format(2021)),
    M("share repurchases", 2020, r"The stock repurchase program was suspended in March 2020\."),
    M("Partitioned Zone", 2020, r"During the fourth quarter 2020, oil equivalent production in the Partitioned Zone averaged 40 thousand barrels per day\."),
    M("COVID-19", 2020, r"we are currently unable to predict whether COVID-19 will have a material adverse impact on our ability to complete FGP/WPMP on schedule or within the current cost estimate for the project\."),
    M("Noble Midstream", "release Q1 2021", r"the company announced an agreement to acquire all the publicly held common units representing limited partner interests in Noble Midstream Partners LP not already owned by Chevron and its affiliates in exchange for shares of common stock in Chevron\."),
    M("share repurchases", "release Q2 2021", r"We will resume share repurchases in the third quarter at an expected rate of \$2-3 billion per year\."),
    M("lower-carbon spending", "10-Q Q3 2021", r"In September 2021, the company increased its planned capital spend to approximately \$10 billion through 2028 to advance its lower carbon strategy"),
]
MATTERS.sort(key=lambda m: m["published"])              # stable: statements of one filing keep their order

# ══════════════════════════════════════════════════════════════════
# 8. Append to the 2008-2017 sheet
# ══════════════════════════════════════════════════════════════════
F["_doc"] += (" 2018-2021 (gen_cvx_2018.py) only appends: from the release of 2020-01-31 the company publishes earnings per share excluding special items and foreign currency "
              "effects; they enter for 2019 and, by that print's 'restates', for 2018, from that date only; FY2020, a loss on that figure too, is excluded; 'guides' also holds an "
              "outlook a release or an 8-K gives first; from FY2017 'theme_own_words' and 'fuel_retail_words' carry the 10-K's words the builder's theme readings quote.")
F["sources"] = dict(sorted({**F["sources"], **SOURCES}.items(), key=lambda kv: int(kv[0][2:])))
for k, x in (("history_vintages", VINTAGES), ("prints", PRINTS), ("guides", GUIDES), ("dividends", DIVIDENDS),
             ("events", EVENTS), ("company_matters", MATTERS)):
    assert not F[k] or F[k][-1]["published"] < x[0]["published"], k
    F[k] += x
for k, x in OLD.items():                               # every earlier fact unchanged
    if k == "_doc":
        assert F[k].startswith(x)
    elif isinstance(x, list):
        assert F[k][:len(x)] == x and all(y["published"] > "2017-12-31" for y in F[k][len(x):]), k
    elif k == "sources":
        assert all(F[k][i] == s for i, s in x.items()) and all(F[k][i]["published"] > "2017-12-31" for i in F[k] if i not in x)
    else:
        assert F[k] == x, k
used = json.dumps({k: v for k, v in F.items() if k != "sources"})
assert all(f'"{i}"' in used for i in SOURCES), [i for i in SOURCES if f'"{i}"' not in used]
out = dump(F)
with open(os.path.join(D, "CVX_2017.json"), "w", encoding="utf-8") as fh:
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
with open(os.path.join(D, "checklist_cvx_2018.json"), "w", encoding="utf-8") as fh:
    json.dump(ck, fh, indent=1, ensure_ascii=False)
print(f"checklist: {sum(len(v) for v in ck.values())} strings in {len(ck)} files; year-ago figures restated in a later release: {len(SEAMS)}")
for k, v in SEAMS.items():
    print("  ", *k, "now", v[0], "was", v[1])
