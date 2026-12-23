#!/usr/bin/env python3
"""
Extend retro/facts/CVX.json (Chevron Corporation, NYSE: CVX, CIK 93410) with 2010-2013 from the filings' converted rows.

    python3 -I retro/generators/cvx/gen_cvx_2010.py CVX_DIR [--check]

CVX_DIR is the edgar.py download directory of gen_cvx.py (its docstring lists the downloads) plus:
    python3 retro/tools/edgar.py fetch 93410 CVX_DIR --from 2010-03-05 --to 2013-12-31 --forms 8-K 8-K/A 10-Q 10-K 10-K/A
    python3 retro/tools/edgar.py fetch 93410 CVX_DIR --acc 0000950123-10-102884
gen_cvx.py is run in memory up to its output, so every fact of 2008-2009 is read again from its filing, and the result must be the
committed 2008-2009 sheet byte for byte (OLD_SHA). The new facts are only appended to it, with the same readers: each figure from its
own labelled row, every rate computed, every quoted sentence asserted in its own filing, CVX_DIR/checklist_cvx_2010.json written for
retro/tools/verbatim.py. No filing accepted after 2013-12-31 is read. --check compares the output with the committed sheet, and
CVX_DIR/CVX_2009.json is written with the 2008-2009 sheet either way.
"""
import copy
import hashlib
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
OLD_SHA = "2f8a6cdec9227e4ef989cce08c2df9dfdb23e92eb4899fdac9f578bb2197710a"
END = "2013-12-31"
with open(os.path.join(HERE, "gen_cvx.py"), encoding="utf-8") as _fh:
    _src = _fh.read()
_head, _tail = _src.split('out = json.dumps(FACTS, indent=1, ensure_ascii=False) + "\\n"')
g = {"__file__": os.path.join(HERE, "gen_cvx.py"), "__name__": "gen_cvx"}
exec(compile(_head, g["__file__"], "exec"), g)
OLD = g["FACTS"]
dump = lambda o: json.dumps(o, indent=1, ensure_ascii=False) + "\n"
assert hashlib.sha256(dump(OLD).encode()).hexdigest() == OLD_SHA, "the 2008-2009 facts differ from the committed 2008-2009 sheet"
F = copy.deepcopy(OLD)
D, CHECK, OUT = g["D"], g["CHECK"], g["OUT"]
g["CHECKLIST"].clear()                            # the checklist of this range only (gen_cvx.py writes its own)
path, text, norm, quote, row, sentence, cells, dated, pct, url = (g[k] for k in (
    "path", "text", "norm", "quote", "row", "sentence", "cells", "dated", "pct", "url"))
FIVE, EPS, SH, EX_EPS, K, P10K, SUM, NEXT, GHG = (g[k] for k in ("FIVE", "EPS", "SH", "EX_EPS", "K", "P10K", "SUM", "NEXT", "GHG"))
MONTH = {**g["MONTH"], 4: "Apr"}

# ══════════════════════════════════════════════════════════════════
# 1. Sources
# ══════════════════════════════════════════════════════════════════
PRINT_SPEC = [("Q4 2009", "CV34", "0000950123-10-006471"), ("Q1 2010", "CV37", "0000950123-10-041222"), ("Q2 2010", "CV40", "0000950123-10-070194"),
              ("Q3 2010", "CV42", "0000950123-10-097863"), ("Q4 2010", "CV45", "0000950123-11-006393"), ("Q1 2011", "CV48", "0000950123-11-041449"),
              ("Q2 2011", "CV51", "0000950123-11-069999"), ("Q3 2011", "CV54", "0001193125-11-285262"), ("Q4 2011", "CV56", "0001193125-12-026250"),
              ("Q1 2012", "CV59", "0001193125-12-188424"), ("Q2 2012", "CV62", "0001193125-12-318280"), ("Q3 2012", "CV64", "0001193125-12-448052"),
              ("Q4 2012", "CV66", "0001193125-13-033682"), ("Q1 2013", "CV68", "0000093410-13-000007"), ("Q2 2013", "CV69", "0000093410-13-000019"),
              ("Q3 2013", "CV71", "0000093410-13-000042")]
INTERIM_SPEC = [("Q4 2009", "CV33", "0000950123-10-001725"), ("Q1 2010", "CV36", "0000950123-10-033235"), ("Q2 2010", "CV39", "0000950123-10-064896"),
                ("Q3 2010", "CV41", "0000950123-10-092796"), ("Q4 2010", "CV44", "0000950123-11-002057"), ("Q1 2011", "CV47", "0000950123-11-034649"),
                ("Q2 2011", "CV50", "0001193125-11-185988"), ("Q3 2011", "CV53", "0001193125-11-268472"), ("Q4 2011", "CV55", "0001193125-12-009352"),
                ("Q1 2012", "CV58", "0001193125-12-157329"), ("Q2 2012", "CV61", "0001193125-12-299835"), ("Q3 2012", "CV63", "0001193125-12-418692"),
                ("Q4 2012", "CV65", "0001193125-13-009479"), ("Q3 2013", "CV70", "0000093410-13-000034")]
WORDLESS = [("Q1 2013", "0001193125-13-149408"), ("Q2 2013", "0000093410-13-000015")]     # updates with no word on the quarter's earnings
TENK = {2009: ("CV35", "0000950123-10-016846"), 2010: ("CV46", "0000950123-11-017688"),
        2011: ("CV57", "0000950123-12-002976"), 2012: ("CV67", "0000093410-13-000003")}
TENQ = {"Q1 2010": ("CV38", "0000950123-10-044204"), "Q1 2011": ("CV49", "0000950123-11-045356"), "Q2 2011": ("CV52", "0000950123-11-072688"),
        "Q1 2012": ("CV60", "0001193125-12-207154")}
DEAL = ("CV43", "0000950123-10-102884")
SOURCES = {}


def add(sid, acc, title, u, supports):
    p, filed = dated(acc)
    assert p <= END, (sid, p)
    SOURCES[sid] = {"published": p, "title": title, "url": u, "filed": filed, "supports": supports}


PREL = {q: path("eightk", a, "EX-99.1__*.rows.txt") for q, _, a in PRINT_SPEC}
PINT = {q: path("eightk", a, "EX-99.1__*.rows.txt") for q, _, a in INTERIM_SPEC}
P10Q = {q: path("tenq", a, "10-Q__*.rows.txt") for q, (_, a) in TENQ.items()}
PDEAL = path("other", DEAL[1], "DFAN14A__*.rows.txt")
for y, (sid, a) in TENK.items():
    P10K[y], K[y] = path("tenk", a, "10-K__*.rows.txt"), sid
    add(sid, a, f"Chevron FY{y} 10-K", url(a, P10K[y]), f"FY{y} history vintage: five-year summary, statements, segment note, selected operating data, "
                                                        f"risk factors; the {y + 1} production outlook; the company's words on the matters listed")
for q, sid, a in PRINT_SPEC:
    add(sid, a, f"Chevron {q} results (8-K, exhibit 99.1)", url(a, PREL[q]), f"{q} results, operating statistics, capital and exploratory expenditures")
for q, sid, a in INTERIM_SPEC:
    add(sid, a, f"Chevron interim update for {q} (8-K, exhibit 99.1)", url(a, PINT[q]), f"the company's words on {q} earnings before the release")
for q, (sid, a) in TENQ.items():
    add(sid, a, f"Chevron {q} 10-Q", url(a, P10Q[q]), {"Q1 2010": "the quarterly dividend rate; the employee reduction programs",
                                                       "Q1 2011": "the quarterly dividend rate; the assets held for sale",
                                                       "Q2 2011": "the Pembroke Refinery divested", "Q1 2012": "the Frade Field incident and lawsuits"}[q])
add(DEAL[0], DEAL[1], "Chevron soliciting material on Atlas Energy, Inc. (DFAN14A)", url(DEAL[1], PDEAL), "the agreement to acquire Atlas Energy, Inc.")
R09 = path("eightk", "0000950123-10-022625", "EX-99.1__*.rows.txt")
add("CV72", "0000950123-10-022625", "Chevron security analyst meeting, press release (8-K, exhibit 99.1)", url("0000950123-10-022625", R09),
    "the downstream operations for which bids are solicited")
pub = lambda sid: SOURCES[sid]["published"]

# ══════════════════════════════════════════════════════════════════
# 2. The annual figures of each new 10-K
# ══════════════════════════════════════════════════════════════════
for y in TENK:
    p, yrs = P10K[y], range(y, y - 5, -1)
    rev, pre = row(p, r"Total Revenues and Other Income", 5, SUM), row(p, r"Income Before Income Tax Expense", 5, SUM)
    FIVE[y] = {yy: {"rev": r, "pretax": t} for yy, r, t in zip(yrs, rev, pre)}
    for yy, e in zip(yrs, row(p, r"[–-] Diluted", 5, [SUM, r"^Net Income Attributable to Chevron2?$"])):
        EPS[(y, yy)] = e
    for yy, s in zip(yrs, row(p, r"Total weighted-average number of common shares outstanding", 3, r"(?i)^DILUTED EPS CALCULATION")):
        SH[(y, yy)] = s

# ══════════════════════════════════════════════════════════════════
# 3. Prints (the 2008-2009 encoding)
# ══════════════════════════════════════════════════════════════════
W = r"Worldwide net oil-equivalent production was 2\.\d\d million barrels per day in the "
BUY = r"The company purchased \$[\d.]+ [mb]illion of its common stock in (the )?{} quarter {} under (its|the) (share|stock) repurchase program"
LEADS = {     # production sentence, the sentences on items the release names, the buyback sentence
    "Q4 2009": (W + r"fourth quarter 2009, up 238,000 from 2\.54 million barrels per day in the 2008 fourth quarter\.",
                [r"Earnings in the 2008 quarter included a gain of approximately \$600 million on an upstream asset-exchange transaction\."], None),
    "Q1 2010": (W + r"first quarter 2010, up 120,000 barrels per day from 2\.66 million barrels per day in the 2009 first quarter\.",
                [r"Results in the 2009 period included gains of approximately \$400 million \(\$0\.20 per share\) from downstream asset sales\.",
                 r"Earnings in the first quarter 2010 include charges of \$175 million \(\$0\.09 per share\) associated with employee reductions in the downstream businesses and corporate staffs\."], None),
    "Q2 2010": (W + r"second quarter 2010, up 76,000 barrels per day or 3 percent from 2\.67 million barrels per day in the 2009 second quarter\.",
                [], r"In its place, the Board of Directors approved a new, ongoing share repurchase program with no set term or monetary limits\. The company does not plan to purchase any shares in the third quarter 2010\."),
    "Q3 2010": (W + r"third quarter 2010, up 36,000 barrels per day or 1 percent from 2\.70 million barrels per day in the 2009 third quarter\.",
                [r"Results in the 2009 period included gains of approximately \$400 million \(\$0\.20 per share\) from upstream asset sales and discrete tax items\."],
                r"The company also announced that it would begin purchases of its common stock in the fourth quarter 2010 under the ongoing share repurchase program approved by the Board of Directors in July 2010\."),
    "Q4 2010": (W + r"fourth quarter 2010, up from 2\.78 million barrels per day in the 2009 fourth quarter\.",
                [r"Results in the 2010 period included gains of nearly \$400 million from downstream asset sales\."],
                r"The company purchased \$750 million of its common stock in the fourth quarter 2010 under the stock repurchase program announced earlier in the year\."),
    "Q1 2011": (W + r"first quarter 2011, down from 2\.78 million barrels per day in the 2010 first quarter\.",
                [r"The company completed the acquisition of Atlas Energy, Inc\., which provides a premier position in the Marcellus Shale in southwestern Pennsylvania"],
                r"The company purchased \$750 million of its common stock in the first quarter 2011\."),
    "Q2 2011": (W + r"second quarter 2011, down from 2\.75 million barrels per day in the 2010 second quarter\.", [], BUY.format("second", 2011)),
    "Q3 2011": (W + r"third quarter 2011, down from 2\.74 million barrels per day in the 2010 third quarter\.",
                [r"Earnings benefited from gains on asset sales, including approximately \$500 million from the sale of the Pembroke Refinery and related marketing assets in the United Kingdom and Ireland\."],
                BUY.format("third", 2011)),
    "Q4 2011": (W + r"fourth quarter 2011, down from 2\.79 million barrels per day in the 2010 fourth quarter\.",
                [r"The decline primarily reflected the absence of a \$400 million gain on the sale of the company’s ownership interest in the Colonial Pipeline Company recognized in the fourth quarter 2010, and weaker margins on refined product sales\."],
                BUY.format("fourth", 2011)),
    "Q1 2012": (W + r"first quarter 2012, down from 2\.76 million barrels per day in the 2011 first quarter\.",
                [r"Current quarter earnings benefited from gains on asset sales of approximately \$200 million, primarily reflecting the sale of the company’s fuels and finished lubricants businesses in Spain\."],
                BUY.format("first", 2012)),
    "Q2 2012": (W + r"second quarter 2012, down from 2\.69 million barrels per day in the 2011 second quarter\.",
                [r"Current quarter earnings benefited from gains on asset sales of approximately \$200 million, primarily reflecting the sale of GS Caltex’s power operations in South Korea\."],
                BUY.format("second", 2012)),
    "Q3 2012": (W + r"third quarter 2012, down from 2\.60 million barrels per day in the 2011 third quarter\.",
                [r"Mostly offsetting these effects was a nearly \$600 million gain on sale of an equity interest in the Wheatstone Project, and lower tax items\.",
                 r"Refinery crude oil input of 779,000 barrels per day in third quarter 2012 decreased 118,000 barrels per day from the year-ago period, primarily due to an early-August fire at the refinery in Richmond, California\."],
                BUY.format("third", 2012)),
    "Q4 2012": (W + r"fourth quarter 2012, up from 2\.64 million barrels per day in the 2011 fourth quarter\.",
                [r"Results in the 2012 period included a gain of \$1\.4 billion from an upstream asset exchange\."], BUY.format("fourth", 2012)),
    "Q1 2013": (W + r"first quarter 2013, up from 2\.63 million barrels per day in the 2012 first quarter\.",
                [r"The decline was primarily due to repairs of the crude unit at the refinery in Richmond, California, which has been offline since August 2012, and a planned crude unit turnaround at the refinery in Pascagoula"],
                BUY.format("first", 2013)),
    "Q2 2013": (W + r"second quarter 2013, down from 2\.62 million barrels per day in the 2012 second quarter\.",
                [r"Refinery crude oil input of 814,000 barrels per day in the second quarter 2013 decreased 114,000 barrels per day from the year-ago period, primarily due to an August 2012 incident at the refinery in Richmond, California that shut down the crude unit, and a planned turnaround in Hawaii\."],
                BUY.format("second", 2013)),
    "Q3 2013": (W + r"third quarter 2013, up from 2\.52 million barrels per day in the 2012 third quarter\.",
                [r"The increase between quarters was primarily due to higher volumes and realizations for crude oil, largely offset by the absence of a 2012 gain of approximately \$600 million from the sale of an equity interest in the Wheatstone Project, and higher operating expenses in the current period\."],
                BUY.format("third", 2013)),
}
PRINTS = []
for q, sid, acc in PRINT_SPEC:
    p, nq, fy = PREL[q], int(q[1]), int(q[3:])
    n = 2 if nq == 1 else 4
    inc, per = r"^CONSOLIDATED STATEMENT OF INCOME", r"(?i)^PER.SHARE OF COMMON STOCK"
    rev = row(p, r"Total Revenues and Other Income", n, inc)
    pre = row(p, r"Income Before Income Tax Expense", n, inc)
    tax = row(p, r"Income tax expense", n, inc)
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
    prod_q, item_q, buy_q = LEADS[q]
    items = [sentence(p, i) for i in item_q]
    call, rel = sentence(p, r"8:00 a\.m\. P[SD]T"), sentence(p, r"FOR RELEASE AT 5:30 AM P[SD]T")
    if not buy_q:                                     # no common stock bought: the releases of 2009 and early 2010 have no such sentence
        assert not re.search(r"repurchase|buyback|buy back", text(p), re.I), q
    ret = (f"'{sentence(p, buy_q)}' ({q} release)" if buy_q else f"no common stock buyback in the {q} release") + f"; ${dps[0]:.2f} a share of dividends in the quarter"
    mon, day = int(pubd[5:7]), int(pubd[8:])
    P = {"quarter": q, "fy": fy, "q": nq, "published": pubd, "source": sid, "release": f"{MONTH[mon]} {day}",
         "release_time": f"before the open on {MONTH[mon]} {day}: '{rel}'; 8-K accepted {filed.split(',')[0].split(' ', 1)[1]}; call at {call}",
         "period_end": f"{fy}-{ {1: '03-31', 2: '06-30', 3: '09-30', 4: '12-31'}[nq] }".replace(" ", ""),
         "raw": {"rev_m": rev[0], "rev_prior_m": rev[1], "pretax_m": pre[0], "pretax_prior_m": pre[1], "oe_kbd": oe[0], "oe_prior_kbd": oe[1],
                 "pps_kbd": pps[0], "pps_prior_kbd": pps[1], "ref_kbd": ref[0], "ref_prior_kbd": ref[1]},
         "sales_note": f"total revenues and other income ${rev[0]:,.0f}M vs ${rev[1]:,.0f}M",
         "pretax_margin_note": f"income before income tax expense ${pre[0]:,.0f}M vs ${pre[1]:,.0f}M",
         "production_note": sentence(p, prod_q),
         "eps_q": dil[0][0], "eps_q_prior": dil[0][1],
         "eps_note": ("the release names, among other items: " + " ".join(f"'{i}'" for i in items)) if items else "",
         "diluted_shares_m": round(dil[1][0] / 1000, 3), "cash_b": round(cash[0] / 1000, 3),
         "cash_note": f"cash and cash equivalents ${cash[0]:,.0f}M", "capex_note": f"${capex[0]:,.0f}M vs ${capex[1]:,.0f}M",
         "next_print": f"Q{nq % 4 + 1} {fy + (nq == 4)} print ({NEXT[nq]})", "cash_return_text": ret,
         "sales_b": rev[0] / 1000, "sales_pct": pct(rev[1], rev[0]), "pretax_margin": round(m, 2), "pretax_margin_bp": round((m - m0) * 100, 1),
         "production_pct": pct(oe[1], oe[0]), "product_sales_pct": pct(pps[1], pps[0]), "refinery_pct": pct(ref[1], ref[0])}
    if nq == 4:
        L = f"FY{fy % 100:02d}"
        P["fy_actual"] = {
            "fy": fy, "fy_label": L, "eps_normalized": dil[0][2], "revenue_usd_b": rev[2] / 1000, "diluted_shares_m": round(dil[1][2] / 1000, 3),
            "normalization_note": f"{L} ${dil[0][2]:.2f} net income per share, diluted, from the {q} release (it publishes no figure excluding any item)",
            "pretax_margin": round(pre[2] / rev[2] * 100, 2),
            "pretax_margin_note": f"{L} income before income tax expense ${pre[2]:,.0f}M / total revenues and other income ${rev[2]:,.0f}M ({q} release)",
            "sales_growth": pct(rev[3], rev[2]), "production_pct": pct(oe[3], oe[2]),
            "production_note": f"{oe[2]:,.0f} thousand barrels a day vs {oe[3]:,.0f}, {q} release",
            "tax_rate": round(tax[2] / pre[2], 4),
            "tax_note": f"{L} effective rate: income tax expense ${tax[2]:,.0f}M / income before income tax expense ${pre[2]:,.0f}M"}
        # no year of the range has a company-published EPS without its items, and none is distorted by them (the AAPL FY2002 test and its mirror)
        assert not re.search(r"excluding special items|operating earnings (were|of)|adjusted earnings", norm(text(p)), re.I), q
    PRINTS.append(P)
allp = {p["quarter"]: p for p in OLD["prints"] + PRINTS}
SEAMS = {}
for q, p in allp.items():                              # each year-ago figure against the year-ago release: a difference is a restatement
    o = allp.get(f"{q[:3]}{int(q[3:]) - 1}")
    if o and int(q[3:]) >= 2009:
        for a, b in (("rev_prior_m", "rev_m"), ("pretax_prior_m", "pretax_m"), ("oe_prior_kbd", "oe_kbd"), ("pps_prior_kbd", "pps_kbd"), ("ref_prior_kbd", "ref_kbd")):
            if p["raw"][a] != o["raw"][b]:
                SEAMS[(q, a)] = (p["raw"][a], o["raw"][b])

# ══════════════════════════════════════════════════════════════════
# 4. Interim updates: the company's words on a quarter's earnings before its release (text only)
# ══════════════════════════════════════════════════════════════════
EW = r"earnings for the (first|second|third|fourth) quarter 20\d\d are expected to be [^.]+\."
for q, acc in WORDLESS:                                # these two compare operating data only: nothing to quote, so no entry
    t = norm(text(path("eightk", acc, "EX-99.1__*.rows.txt")))
    assert "today reported its interim update, which contains industry and company operating data" in t and not re.search(EW, t), q
INTERIMS = [{"quarter": q, "published": pub(sid), "source": sid, "quote": sentence(PINT[q], EW)} for q, sid, _ in INTERIM_SPEC]

# ══════════════════════════════════════════════════════════════════
# 5. History vintages
# ══════════════════════════════════════════════════════════════════
COMMODITY = {2009: "Chevron is primarily in a commodities business with a history of price volatility. The single largest variable that affects the company’s results of operations is the price of crude oil, which can be influenced by general economic conditions and geopolitical risk.",
             2010: "Chevron is primarily in a commodities business with a history of price volatility. The single largest variable that affects the company’s results of operations is the price of crude oil, which can be influenced by general economic conditions and geopolitical risk.",
             2011: "Chevron is primarily in a commodities business with a history of price volatility. The single largest variable that affects the company’s results of operations is the price of crude oil",
             2012: "Chevron is primarily in a commodities business that has a history of price volatility. The single largest variable that affects the company’s results of operations is the price of crude oil"}
OUTLOOK = {2009: "The company estimates that its average worldwide oil-equivalent production in 2010 will be approximately 2.73 million barrels per day.",
           2010: "The company estimates its average worldwide oil-equivalent production in 2011 will be approximately 2.790 million barrels per day based on the average West Texas Intermediate crude oil price of $79 per barrel in 2010.",
           2011: "The company estimates its average worldwide oil-equivalent production in 2012 will be approximately 2.680 million barrels per day based on the average Brent price of $111 per barrel in 2011.",
           2012: "The company estimates its average worldwide oil-equivalent production in 2013 will be approximately 2.650 million barrels per day based on an average Brent price of $112 per barrel in 2012."}
VINTAGES, GUIDES = [], []
for v in TENK:
    p, yrs, L = P10K[v], range(v - 9, v + 1), f"FY{v % 100:02d}"
    e = {y: g["eps_of"](y, v) for y in yrs}
    lk = lambda y: max(k for k in FIVE if k <= v and y in FIVE[k])
    r = {y: (FIVE[lk(y)][y]["rev"], K[lk(y)]) for y in yrs}
    s = {y: g["shares_of"](y, v) for y in yrs}
    inc, pre = FIVE[v][v]["rev"], FIVE[v][v]["pretax"]
    tax = row(p, r"Income Tax Expense", 5, SUM)[0]
    ocf = row(p, r"Net Cash Provided by Operating Activities", 3)[0]
    cap = -row(p, r"Capital expenditures", 3)[0]
    paid = -row(p, r"Cash dividends [–-] common stock", 3)[0]
    bb = -row(p, r"Net (sales \(purchases\)|\(purchases\) sales|purchases) of treasury shares", 3)[0]
    oe = row(p, r"Total", 3, [r"^Selected Operating Data1,2$", r"^Worldwide Upstream$"])
    seg = [[name, a / 1000, pct(b, a)] for name in (("Upstream", "Downstream", "Chemicals") if v == 2009 else ("Upstream", "Downstream"))
           for a, b, _ in [row(p, f"Total {name}", 3, r"^Segment Sales and Other Operating Revenues Operating segment sales")]]
    if v == 2010:
        quote(p, "Upstream operations consist primarily of exploring for, developing and producing crude oil and natural gas")
    comp = quote(p, "Strong competition exists in all sectors of the petroleum and petrochemical industries")
    biz = sentence(p, r"manages its investments in subsidiaries and affiliates and provides administrative, financial, management and technology support to U\.S\. and international subsidiaries that engage in fully integrated petroleum operations, chemicals operations, mining (operations|activities), power generation and energy services")
    ops = {y: EX_EPS[y] for y in sorted(EX_EPS) if y in e}
    note = ("diluted EPS (net income attributable to Chevron in the 10-Ks from FY2009, income from continuing operations in the earlier ones), before extraordinary items and the cumulative effect of "
            "accounting changes, each year from the latest filing that reports it"
            + (", Chevron and Texaco combined before the 2001 merger (a pooling of interests)" if v - 9 <= 2001 else "")
            + ("; the company's earnings per share excluding special items and merger effects (its 'operating earnings') replace it where a filing publishes them, before the 2004 split: "
               + "; ".join(f"{y} ${x[0]:.2f} ({'FY2001 10-K' if x[1] == 'CV2' else 'Q4 2002 release'})" for y, x in ops.items()) if ops else "")
            + "; 2004 stays GAAP: the Q4 2005 release gives its net special-item gains ($1.2 billion, $0.54 a share) but no EPS without them; no year is excluded"
            + (" (2002's special items and merger effects, $3,334M, exceed its $1,132M net income, but the company's own figure without them is published)" if 2002 in e else ""))
    V = {"published": pub(K[v]), "source": K[v],
         "sources": list(dict.fromkeys([K[v]] + sorted({x[1] for d in (e, r, s) for x in d.values()} | {"CV32"}, key=lambda t: -int(t[2:])))),
         "company": "Chevron Corporation", "exchange": "NYSE", "fy_label": L,
         "why": (f"Chevron '{biz}'; '{quote(p, 'Chevron is exposed to the effects of changing commodity prices')}' '{quote(p, COMMODITY[v])}'; "
                 f"'{comp}'; and among its risk factors '{quote(p, GHG.rstrip('.'))}' (its own FY{v} 10-K): earnings that move with the commodity cycle, by the "
                 "company's own account; no disruption theme is live for an oil and gas producer, so the greenhouse-gas wording stays here"),
         "fiscal_year_ends": {str(v): f"{v}-12-31"},
         "eps_normalized": {str(y): x[0] for y, x in e.items()}, "eps_sources": {str(y): x[1] for y, x in e.items()},
         "eps_published": {str(y): (SOURCES.get(x[1]) or OLD["sources"][x[1]])["published"] for y, x in e.items()},
         "revenue_usd_b": {str(y): x[0] / 1000 for y, x in r.items()}, "revenue_sources": {str(y): x[1] for y, x in r.items()},
         "diluted_shares_m": {str(y): x[0] for y, x in s.items()}, "shares_sources": {str(y): x[1] for y, x in s.items()},
         "shares_published": {str(y): (SOURCES.get(x[1]) or OLD["sources"][x[1]])["published"] for y, x in s.items()},
         "pe_window_start": None, "margin_signal_name": "Pre-tax margin change",
         "prev_fy_pretax_margin": round(pre / inc * 100, 2),
         "prev_fy_pretax_margin_note": f"{L} income before income tax expense ${pre:,.0f}M / total revenues and other income ${inc:,.0f}M (FY{v} 10-K)",
         "prev_fy_sales_growth": pct(FIVE[v][v - 1]["rev"], inc), "prev_fy_production_pct": pct(oe[1], oe[0]),
         "prev_fy_production_note": f"{oe[0]:,.0f} thousand barrels a day vs {oe[1]:,.0f}, FY{v} 10-K",
         "tax_rate": round(tax / pre, 4),
         "tax_note": f"{L} effective rate: income tax expense ${tax:,.0f}M / income before income tax expense ${pre:,.0f}M (FY{v} 10-K)",
         "fcf_b": round((ocf - cap) / 1000, 2), "fcf_label": L,
         "fcf_note": f"operating cash flow ${ocf:,.0f}M less capital expenditures ${cap:,.0f}M",
         "cash_return_text": (f"${bb:,.0f}M of net purchases" if bb > 0 else f"${-bb:,.0f}M of net sales") + f" of treasury shares and ${paid:,.0f}M of dividends paid in {L}",
         "business_line": "Upstream, Downstream and Chemicals" if v == 2009 else "Upstream and Downstream", "normalization": note, "groups": seg,
         "groups_basis": f"{L} segment sales and other operating revenues, intersegment sales included (FY{v} 10-K; all other not shown)"}
    d4 = [l for l in text(p).split("\n") if re.match(r"(?i)^dividends\b.*\|", l) and len(cells(l)) == 8]
    rate = cells(quote(p, d4[0]))[0]
    V.update(dividend_annual=round(rate * 4, 2), dividend_note=f"${rate:.2f} in the fourth quarter of {v} (FY{v} 10-K's quarterly table)")
    if v >= 2011:                                       # CLOUD (live 2012-10-30) is read on the 10-K in force
        assert not re.search(r"cloud", text(p), re.I), v
        V["cloud_words"] = f"the FY{v} 10-K does not contain the word cloud"
    VINTAGES.append(V)
    GUIDES.append({"fy": v + 1, "published": pub(K[v]), "source": K[v], "doc": f"FY{v} 10-K", "production_quote": quote(p, OUTLOOK[v]),
                   "note": f"a level, against {v}'s {oe[0]:,.0f} thousand barrels a day"})
EXPECT = {2008: 11.67, 2009: 5.24, 2010: 9.48, 2011: 13.44, 2012: 13.32}
assert {int(y): x for y, x in VINTAGES[-1]["eps_normalized"].items() if int(y) >= 2008} == EXPECT
assert [p["fy_actual"]["eps_normalized"] for p in PRINTS if "fy_actual" in p] == [EXPECT[y] for y in range(2009, 2013)]

# ── dividends: each rate from the first filing that states it ──
DIVIDENDS = [{"published": pub(sid), "source": sid, "quarterly": rate, "note": f"'{sentence(p, rx)}' ({doc})"} for sid, p, rate, doc, rx in (
    ("CV38", P10Q["Q1 2010"], 0.72, "Q1 2010 10-Q", r"In April 2010, the company increased its quarterly dividend by 5\.9 percent to 72 cents per common share"),
    ("CV49", P10Q["Q1 2011"], 0.78, "Q1 2011 10-Q", r"In April 2011, the company increased its quarterly dividend by 8\.3 percent to 78 cents per common share"),
    ("CV54", PREL["Q3 2011"], 0.81, "Q3 2011 release", r"the company announced an increase in the quarterly dividend of 3\.8 percent to \$0\.81 per share\."),
    ("CV59", PREL["Q1 2012"], 0.90, "Q1 2012 release", r"The company’s Board of Directors approved an 11\.1 percent increase in the quarterly dividend, to \$0\.90 per share, payable in June 2012\."),
    ("CV68", PREL["Q1 2013"], 1.00, "Q1 2013 release", r"The company's Board of Directors approved an 11\.1 percent increase in the quarterly dividend, to \$1\.00 per share, payable in June 2013\."))]
for q, r_ in (("Q1 2010", r"\b72 cents|\$0\.72 per share"), ("Q1 2011", r"\b78 cents|\$0\.78 per share"), ("Q2 2011", r"\$0\.81")):   # the releases before do not state the new rate
    assert not re.search(r_, norm(text(PREL[q]))), q

# ══════════════════════════════════════════════════════════════════
# 6. Company matters: a deal, a disposal, an accident or a judgment, in the company's own words, text only
# ══════════════════════════════════════════════════════════════════
M = lambda key, sid, p, doc, rx: {"key": key, "published": pub(sid), "source": sid, "doc": doc, "quote": sentence(p, rx)}
MATTERS = [
    M("downstream restructuring", K[2009], P10K[2009], "FY2009 10-K", r"These evaluations concluded that the company’s downstream organization should be restructured to improve operating efficiency and achieve sustained improvement in financial performance\."),
    M("downstream disposals", "CV72", R09, "press release of 2010-03-09", r"The activities include soliciting bids for certain operations in Europe \(including the Pembroke refinery\), the Caribbean and select Central America markets"),
    M("downstream restructuring", "CV38", P10Q["Q1 2010"], "Q1 2010 10-Q", r"Approximately 3,200 employees in the refining, marketing, and supply and trading operations, and 600 employees from corporate staffs, are expected to be terminated under the programs\."),
    M("Atlas Energy", "CV43", PDEAL, "soliciting material of 2010-11-09", r"announced today that Chevron would acquire Atlas Energy for cash of \$3\.2 billion and assumed pro forma net debt of approximately \$1\.1 billion\."),
    M("downstream restructuring", K[2010], P10K[2010], "FY2010 10-K", r"Due to redeployment efforts within the company, total employee terminations under the programs are expected to be reduced from approximately 3,800 employees to approximately 3,200 employees\."),
    M("downstream disposals", K[2010], P10K[2010], "FY2010 10-K", r"In 2010, the company solicited bids for 13 U\.S\. terminals and certain operations in Europe \(including the company’s Pembroke Refinery\), the Caribbean, and select Central America and Africa markets\."),
    M("Atlas Energy", K[2010], P10K[2010], "FY2010 10-K", r"In February 2011, the company completed the acquisition of Atlas Energy, Inc\., for \$4\.47 billion including assumed debt\."),
    M("Ecuador judgment", K[2010], P10K[2010], "FY2010 10-K", r"On February 14, 2011, the Provincial Court in Lago Agrio rendered an adverse judgment in the case\. The Provincial Court rejected Chevron’s defenses to the extent the Court addressed them in its opinion\. The judgment assesses approximately \$8\.6 billion in damages and about \$0\.9 billion for the plaintiffs’ representatives\."),
    M("downstream disposals", "CV49", P10Q["Q1 2011"], "Q1 2011 10-Q", r"These assets are associated with the company’s planned disposition of its Pembroke Refinery and other downstream assets in the United Kingdom and Ireland, and are expected to be sold within one year\."),
    M("downstream disposals", "CV52", P10Q["Q2 2011"], "Q2 2011 10-Q", r"These assets are primarily associated with the company’s Pembroke Refinery and other downstream assets in the United Kingdom and Ireland, which were divested on August 1, 2011\."),
    M("downstream restructuring", K[2011], P10K[2011], "FY2011 10-K", r"Total terminations under the programs are expected to be approximately 2,700 employees\."),
    M("downstream disposals", K[2011], P10K[2011], "FY2011 10-K", r"On August 1, 2011, the company completed the sale of its 220,000-barrel-per-day Pembroke Refinery and its fuels marketing and aviation assets in the United Kingdom and Ireland\."),
    M("Ecuador judgment", K[2011], P10K[2011], "FY2011 10-K", r"On January 3, 2012, an appellate panel in the provincial court affirmed the February 14, 2011 decision"),
    M("Frade Field", K[2011], P10K[2011], "FY2011 10-K", r"In early November 2011, while drilling a development well in the deepwater Frade Field in Brazil, an unanticipated pressure spike caused oil to migrate from the well bore through a series of fissures to the sea floor, emitting approximately 2,400 barrels of oil\."),
    M("Frade Field", "CV58", PINT["Q1 2012"], "interim update for Q1 2012", r"As previously announced, production at the Frade field in Brazil was shut-in mid March, with the reservoir now under technical review\."),
    M("Frade Field", "CV60", P10Q["Q1 2012"], "Q1 2012 10-Q", r"A Brazilian federal district prosecutor has filed two civil lawsuits seeking \$10\.7 billion in damages for each of the two seeps\."),
    M("Richmond refinery", "CV63", PINT["Q3 2012"], "interim update for Q3 2012", r"U\.S\. refinery crude-input volumes decreased by 92,000 barrels per day compared to the second quarter, largely reflecting the shutdown of the Richmond, California refinery crude unit in early August following a fire\."),
    M("Browse exchange", "CV64", PREL["Q3 2012"], "Q3 2012 release", r"Completed the acquisition of additional interest in the Clio and Acme fields in the Carnarvon Basin in exchange for Chevron’s interest in the Browse development\."),
    M("Ecuador judgment", K[2012], P10K[2012], "FY2012 10-K", r"On January 3, 2012, an appellate panel in the provincial court affirmed the February 14, 2011 decision"),
    M("Frade Field", K[2012], P10K[2012], "FY2012 10-K", r"A Brazilian federal district prosecutor filed two civil lawsuits seeking \$10\.7 billion in damages for each of the two seeps\."),
    M("Browse exchange", K[2012], P10K[2012], "FY2012 10-K", r"In October 2012, the company acquired additional interests in the Clio and Acme fields in the Carnarvon Basin in exchange for Chevron's interests in the Browse development\."),
]
assert [m["published"] for m in MATTERS] == sorted(m["published"] for m in MATTERS), "company matters must be in date order"

# ══════════════════════════════════════════════════════════════════
# 7. Append to the 2008-2009 sheet
# ══════════════════════════════════════════════════════════════════
F["_doc"] += (" 2010-2013 (gen_cvx_2010.py) only appends. 'company_matters' holds the company's own words on a deal, a disposal, an accident or a "
              "judgment from the first Chevron filing that states them, text only: in scope from the filing until the next 10-K, the latest statement of each key.")
F["sources"] = dict(sorted({**F["sources"], **SOURCES}.items(), key=lambda kv: int(kv[0][2:])))
for k, x in (("history_vintages", VINTAGES), ("prints", PRINTS), ("interim_updates", INTERIMS), ("guides", GUIDES), ("dividends", DIVIDENDS)):
    assert not F[k] or F[k][-1]["published"] < x[0]["published"], k
    F[k] += x
F["company_matters"] = MATTERS
for k, x in OLD.items():                               # every earlier fact unchanged
    if k == "_doc":
        assert F[k].startswith(x)
    elif isinstance(x, list):
        assert F[k][:len(x)] == x and all(y["published"] > "2009-12-31" for y in F[k][len(x):]), k
    elif k == "sources":
        assert all(F[k][i] == s for i, s in x.items()) and all(F[k][i]["published"] > "2009-12-31" for i in F[k] if i not in x)
    else:
        assert F[k] == x, k
used = json.dumps({k: v for k, v in F.items() if k != "sources"})
assert all(f'"{i}"' in used for i in SOURCES), [i for i in SOURCES if f'"{i}"' not in used]
out = dump(F)
with open(os.path.join(D, "CVX_2009.json"), "w", encoding="utf-8") as fh:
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
with open(os.path.join(D, "checklist_cvx_2010.json"), "w", encoding="utf-8") as fh:
    json.dump(ck, fh, indent=1, ensure_ascii=False)
print(f"checklist: {sum(len(v) for v in ck.values())} strings in {len(ck)} files; year-ago figures restated in a later release: {len(SEAMS)}")
for k, v in SEAMS.items():
    print("  ", *k, "now", v[0], "was", v[1])
