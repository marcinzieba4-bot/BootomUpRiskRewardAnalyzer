#!/usr/bin/env python3
"""
Extend retro/facts/VLO.json (Valero Energy Corporation, NYSE: VLO, CIK 1035002) with 2018-2021 from the filings' converted rows.

    python3 -I retro/generators/vlo/gen_vlo_2018.py VLO_DIR [--check]

VLO_DIR is the edgar.py download directory of gen_vlo.py, gen_vlo_2010.py and gen_vlo_2014.py (their docstrings list the downloads) plus:
    python3 retro/tools/edgar.py fetch 1035002 VLO_DIR --from 2018-01-01 --to 2021-12-31 --forms 8-K 8-K/A 10-Q 10-K 10-K/A 10-Q/A
gen_vlo_2014.py is run in memory up to its output (it runs the two before it the same way), so every fact of 2008-2017 is read again from
its filing, and the result must be the committed 2008-2017 sheet byte for byte (OLD_SHA). The new facts are only appended to it, with the
same readers: each figure from its own labelled row, every rate computed, every quoted sentence asserted in its own filing,
VLO_DIR/checklist_vlo_2018.json written for retro/tools/verbatim.py. No filing accepted after 2021-12-31 is read. --check compares the
output with the committed sheet.
"""
import copy
import datetime as dt
import hashlib
import json
import os
import re

HERE = os.path.dirname(os.path.abspath(__file__))
OLD_SHA = "de64d97d684e2ac0a7c8cb198d9cc217a65e03063e25ea8d772c4bb16adb0236"
START, END = "2017-12-31", "2021-12-31"
with open(os.path.join(HERE, "gen_vlo_2014.py"), encoding="utf-8") as _fh:
    _head = _fh.read().split("out = dump(F)\n")[0]
G = {"__file__": os.path.join(HERE, "gen_vlo_2014.py"), "__name__": "gen_vlo_2014"}
exec(compile(_head, G["__file__"], "exec"), G)
OLD, g, dump = G["F"], G["g"], G["dump"]
assert hashlib.sha256(dump(OLD).encode()).hexdigest() == OLD_SHA, "the 2008-2017 facts differ from the committed 2008-2017 sheet"
F = copy.deepcopy(OLD)
D, CHECK, OUT = g["D"], g["CHECK"], g["OUT"]
g["CHECKLIST"].clear()                            # the checklist of this range only (the earlier generators write their own)
path, text, norm, quote, cells, sentence, dated, pct, url = (g[k] for k in (
    "path", "text", "norm", "quote", "cells", "sentence", "dated", "pct", "url"))
REV, EPS, SH, ADJ, K, P10K, SEL, ADJ_DOC = (g[k] for k in ("REV", "EPS", "SH", "ADJ", "K", "P10K", "SEL", "ADJ_DOC"))
row, clean, MONTH, NEXT, usd = G["row"], G["clean"], {**G["MONTH"], 2: "Feb"}, g["NEXT"], G["usd"]

# ══════════════════════════════════════════════════════════════════
# 1. Sources
# ══════════════════════════════════════════════════════════════════
PRINT_SPEC = [("Q4 2017", "VL88", "0001035002-18-000003"), ("Q1 2018", "VL90", "0001035002-18-000012"), ("Q2 2018", "VL91", "0001035002-18-000035"),
              ("Q3 2018", "VL93", "0001035002-18-000043"), ("Q4 2018", "VL95", "0001035002-19-000002"), ("Q1 2019", "VL97", "0001035002-19-000010"),
              ("Q2 2019", "VL98", "0001035002-19-000035"), ("Q3 2019", "VL99", "0001035002-19-000043"), ("Q4 2019", "VL100", "0001035002-20-000004"),
              ("Q1 2020", "VL103", "0001035002-20-000014"), ("Q2 2020", "VL104", "0001035002-20-000038"), ("Q3 2020", "VL105", "0001035002-20-000048"),
              ("Q4 2020", "VL106", "0001035002-21-000012"), ("Q1 2021", "VL109", "0001035002-21-000064"), ("Q2 2021", "VL110", "0001035002-21-000100"),
              ("Q3 2021", "VL111", "0001035002-21-000115")]
TENK = {2017: ("VL89", "0001035002-18-000010"), 2018: ("VL96", "0001035002-19-000008"),
        2019: ("VL101", "0001035002-20-000007"), 2020: ("VL107", "0001035002-21-000051")}
OTHER = {"VL92": ("0001193125-18-302059", "EX-99.1__*.rows.txt", "Valero and Valero Energy Partners merger agreement (8-K of 2018-10-18, exhibit 99.1)", "the agreement to buy the partnership's public units"),
         "VL94": ("0001140361-19-000669", "EX-99.1__*.rows.txt", "Valero completes the merger with Valero Energy Partners (8-K of 2019-01-10, exhibit 99.1)", "the partnership wholly owned"),
         "VL102": ("0001035002-20-000011", "8-K__*.rows.txt", "Valero business operations update (8-K of 2020-04-13)", "the pandemic's effect on operations; share purchases stopped"),
         "VL108": ("0001193125-21-109599", "EX-99*.rows.txt", "Valero preliminary Q1 2021 estimates (8-K of 2021-04-08, exhibit 99.01)", "the company's range for the loss per share of Q1 2021 before the release")}
SOURCES = {}


def add(sid, acc, title, u, supports):
    p, filed = dated(acc)
    assert START < p <= END, (sid, p)
    SOURCES[sid] = {"published": p, "title": title, "url": u, "filed": filed, "supports": supports}


PREL = {q: path("eightk", a, "EX-99*.rows.txt") for q, _, a in PRINT_SPEC}
for q, sid, a in PRINT_SPEC:
    add(sid, a, f"Valero {q} results (8-K, exhibit 99.01)", url(a, PREL[q]), f"{q} results, refining operating highlights, capital spending")
for y, (sid, a) in TENK.items():
    P10K[y], K[y] = path("tenk", a, "10-K__*.rows.txt"), sid
    add(sid, a, f"Valero FY{y} 10-K", url(a, P10K[y]), f"FY{y} history vintage: selected data, statements, operating highlights, segment note, risk factors")
PO = {}
for sid, (acc, pat, title, sup) in OTHER.items():
    PO[sid] = path("eightk", acc, pat)
    add(sid, acc, title, url(acc, PO[sid]), sup)
assert [SOURCES[f"VL{i}"]["published"] for i in range(88, 112)] == sorted(s["published"] for s in SOURCES.values())
g["SOURCES"].update(SOURCES)                      # g's pub() and eps_of() read them
pub = g["pub"]
SID = {q: sid for q, sid, _ in PRINT_SPEC}
ST = r"^CONSOLIDATED STATEMENTS OF INCOME\s*$"
REVL = r"(Operating )?revenues"
PREL_ = r"(Loss|Income( \(loss\))?) before income tax (expense|benefit)( \(benefit\))?"
TAXL = r"Income tax (expense|benefit)( \(benefit\))?"
EPSL = r"(Earnings|Loss|Earnings \(loss\)) per common ?share ?[–-] ?assuming dilution"

# ══════════════════════════════════════════════════════════════════
# 2. The annual figures of each new 10-K, and the company's own full-year figures without its special items
# ══════════════════════════════════════════════════════════════════
SEL6 = r"^ITEM 6\. SELECTED FINANCIAL DATA\s*$"
for y in TENK:
    p, yrs = P10K[y], range(y, y - 5, -1)
    REV.update({(y, yy): x for yy, x in zip(yrs, row(p, REVL, 5, SEL6))})
    EPS.update({(y, yy): x for yy, x in zip(yrs, row(p, r"(Earnings|Earnings \(loss\)) per common ?share (from continuing ?operations )?[-–] ?assuming dilution", 5, SEL6))})
    SH.update({(y, yy): x for yy, x in zip(yrs, row(p, r"Weighted-average common shares outstanding [-–] ?assuming dilution ?\(in millions\)", 3, ST))})
# each Q4 release gives the year and the year before it without the items it lists
s17 = sentence(PREL["Q4 2017"], r"Excluding the income tax benefit for 2017 and other adjustments reflected in the accompanying earnings release tables for 2016, adjusted net income attributable to Valero stockholders for 2017 was \$2\.2 billion, or \$4\.96 per share, compared to \$1\.7 billion, or \$3\.72 per share, for 2016\.")
s18 = sentence(PREL["Q4 2018"], r"adjusted net income attributable to Valero stockholders was \$3\.2 billion, or \$7\.37 per share, for 2018 compared to \$2\.2 billion, or \$4\.96 per share, for 2017\.")
s19 = sentence(PREL["Q4 2019"], r"adjusted net income attributable to Valero stockholders was \$2\.4 billion, or \$5\.70 per share, for 2019 compared to \$3\.2 billion, or \$7\.55 per share, for 2018\.")
s20 = sentence(PREL["Q4 2020"], r"the adjusted net loss attributable to Valero stockholders was \$1\.3 billion, or \$3\.12 per share, for 2020, compared to adjusted net income attributable to Valero stockholders of \$2\.4 billion, or \$5\.70 per share, in 2019\.")
ADJL = r"Adjusted (earnings|earnings \(loss\)) per common ?share ?[–-] ?assuming dilution"
assert row(PREL["Q4 2017"], ADJL, 4) == [1.16, 0.81, 4.96, 3.72]
assert row(PREL["Q4 2018"], ADJL, 4) == [2.12, 1.16, 7.37, 4.96]
assert row(PREL["Q4 2019"], ADJL, 4) == [2.13, 2.19, 5.70, 7.55]
assert row(PREL["Q4 2020"], ADJL, 4) == [-1.06, 2.13, -3.12, 5.70]
# the items behind each figure, in dollars a share for the year: the listed one-offs only
RC = r"^Reconciliation of earnings (\(loss\) )?per common share"
BTC = r"Blender’s tax credit attributable to Valero Energy ?Corporation stockholders"
assert row(PREL["Q4 2017"], r"Income tax benefit from Tax Reform", 4, RC)[2] == 4.20
assert [row(PREL["Q4 2018"], l, 4, RC)[2] for l in (BTC, r"Texas City Refinery fire expenses", r"Environmental reserve adjustments", r"Loss on early redemption of debt", r"Income tax benefit from Tax Reform")] == [0.18, -0.02, -0.20, -0.07, 0.03]
assert [row(PREL["Q4 2019"], l, 4, RC)[2:] for l in (BTC, r"Loss on early redemption of debt")] == [[0.18, 0.0], [-0.04, -0.07]]
assert [row(PREL["Q4 2020"], l, 4, RC)[2] for l in (r"LIFO liquidation adjustment", r"Change in estimated useful life", r"LCM inventory valuation adjustment")] == [0.36, 0.06, -0.04]
# the mirror test for 2017 (one-off benefits against the income without them): it would pass, and the company publishes the year without them
ben, inc17 = row(PREL["Q4 2017"], r"Income tax benefit from Tax Reform", 4)[2], row(PREL["Q4 2017"], r"Adjusted net income attributable to ?Valero Energy Corporation stockholders", 4)[2]
assert (ben, inc17) == (1862, 2203) and ben < inc17
ADJ[2016].append((3.72, SID["Q4 2017"]))
ADJ[2017] = [(4.96, SID["Q4 2017"]), (4.96, SID["Q4 2018"])]
ADJ[2018] = [(7.37, SID["Q4 2018"]), (7.55, SID["Q4 2019"])]
ADJ[2019] = [(5.70, SID["Q4 2019"]), (5.70, SID["Q4 2020"])]
ADJ_DOC.update({SID[f"Q4 {y}"]: f"Q4 {y} release" for y in range(2017, 2021)})
LOSS20 = "a loss, $3.12 a share, even on the company's own figure without special items; $3.50 at GAAP, Q4 2020 release"
for v in TENK:                                    # no 10-K of the range gives a year's per-share figure without its items
    assert not re.search(r"(?i)adjusted (diluted )?earnings (\(loss\) )?per (common )?share|excluding (all )?(the )?special items", text(P10K[v])), v

# ── the prices against the FY2017 10-K's price table: every quarter's intraday high and low of 2016 and 2017; the 10-Ks after it have none
DAYS, FX = g["DAYS"], g["retro_tool"].split_factor
yy, dev, seen = None, 0.0, 0
lines = [clean(l) for l in text(P10K[2017]).split("\n")]
lo = next(i for i, l in enumerate(lines) if re.search(r"table shows the high and low sales prices of and dividends declared", l))
for l in lines[lo:lo + 20]:
    if re.fullmatch(r"20\d\d:", l.strip()):
        yy = int(l.strip()[:4])
    if re.match(r"(March 31|June 30|September 30|December 31) \| ", l) and yy:
        hi_, lw_, _ = cells(l)
        q0, q1 = {"M": ("01-01", "03-31"), "J": ("04-01", "06-30"), "S": ("07-01", "09-30"), "D": ("10-01", "12-31")}[l[0]]
        ds = [d for d in DAYS if f"{yy}-{q0}" <= d <= f"{yy}-{q1}"]
        dev = max(dev, abs(max(g["PX"][d][0] * FX(g["_c"], d) for d in ds) / hi_ - 1), abs(min(g["PX"][d][1] * FX(g["_c"], d) for d in ds) / lw_ - 1))
        seen += 1
assert seen == 8 and dev < 0.0005, (seen, dev)
print(f"price table (FY2017 10-K): widest difference {dev * 100:.3f}% on 8 quarters' intraday extremes")
for v in (2018, 2019, 2020):
    assert not re.search(r"(?i)high and low sales prices", text(P10K[v])), v

# ══════════════════════════════════════════════════════════════════
# 3. Prints (the 2008-2017 encoding): each figure and its year-ago figure from the release's own tables
# ══════════════════════════════════════════════════════════════════
CAP = (r"Capital investments (in the \w+ quarter of 20\d\d totaled \$\d+ million|totaled \$\d+ million in the \w+ quarter of 20\d\d)"
       r"(, of which \$\d+ million was for (turnarounds and catalyst|sustaining the business, including costs for turnarounds, catalysts and regulatory compliance))?\.")
CALL = r"10 a\.m\. ET"
SHS = r"shares of (its )?common stock"
EXQ = r"adjusted net (income|loss) attributable to Valero stockholders was "
LEADS = {   # the release's own words: the items it names, its share purchases
    "Q4 2017": (r"Excluding an income tax benefit of \$1\.9 billion, or \$4\.26 per share, that resulted from the Tax Cuts and Jobs Act of 2017 \(Tax Reform\), fourth quarter 2017 " + EXQ + r"\$509 million, or \$1\.16 per share\.",
                r"\$421 million was for the purchase of 5 million " + SHS),
    "Q1 2018": (r"Excluding the special items reflected in the accompanying earnings release tables, first quarter 2018 " + EXQ + r"\$431 million, or \$1\.00 per share",
                r"\$345 million was paid as dividends and the balance was used to purchase 3\.5 million " + SHS),
    "Q2 2018": (r"Excluding the special items reflected in the accompanying earnings release tables, second quarter 2018 " + EXQ + r"\$928 million, or \$2\.15 per share",
                r"\$345 million was paid as dividends and the balance was used to purchase 2\.8 million " + SHS),
    "Q3 2018": (None, r"\$341 million was paid as dividends and the balance was used to purchase 3\.8 million " + SHS),
    "Q4 2018": (EXQ + r"\$900 million, or \$2\.12 per share, for the fourth quarter of 2018", r"\$627 million was for the purchase of 7\.7 million " + SHS),
    "Q1 2019": (r"first quarter 2018 " + EXQ + r"\$431 million, or \$1\.00 per share\.", r"\$36 million was for the purchase of approximately 414,000 " + SHS),
    "Q2 2019": (r"second quarter 2019 " + EXQ + r"\$629 million, or \$1\.51 per share", r"\$212 million was for the purchase of approximately 2\.6 million shares"),
    "Q3 2019": (None, r"\$307 million was for the purchase of approximately 3\.9 million " + SHS),
    "Q4 2019": (EXQ + r"\$873 million, or \$2\.13 per share, for the fourth quarter of 2019 and \$932 million, or \$2\.19 per share, for the fourth quarter of 2018\.",
                r"\$222 million was for the purchase of approximately 2\.3 million " + SHS),
    "Q1 2020": (r"First quarter 2020 adjusted results exclude an after-tax lower of cost or market, or LCM, inventory valuation adjustment of approximately \$2\.0 billion\.",
                r"\$147 million was for the purchase of approximately 2\.1 million " + SHS),
    "Q2 2020": (EXQ + r"\$504 million, or \$1\.25 per share, for the second quarter of 2020", r"Valero returned \$400 million to stockholders through dividends in the second quarter of 2020"),
    "Q3 2020": (EXQ + r"\$472 million, or \$1\.16 per share, for the third quarter of 2020", r"Valero returned \$399 million to stockholders through dividends in the third quarter of 2020"),
    "Q4 2020": (EXQ + r"\$429 million, or \$1\.06 per share, for the fourth quarter of 2020", r"Valero returned \$400 million to stockholders through dividends in the fourth quarter of 2020\."),
    "Q1 2021": (r"The operating loss in the first quarter of 2021 includes estimated excess energy costs of \$579 million, or \$1\.15 per share, related to impacts from Winter Storm Uri\.",
                r"Valero returned \$400 million to stockholders through dividends in the first quarter of 2021\."),
    "Q2 2021": (r"second quarter 2021 " + EXQ + r"\$197 million, or \$0\.48 per share", r"Valero returned \$401 million to stockholders through dividends"),
    "Q3 2021": (r"third quarter 2021 " + EXQ + r"\$500 million, or \$1\.22 per share", r"Valero returned \$400 million to stockholders through dividends"),
}
INC = r"(?i)^STATEMENT OF INCOME DATA"
HI = r"^REFINING SEGMENT OPERATING HIGHLIGHTS\s*$"
TMB, OXB = r"Refining margin per barrel of ?throughput", r"Operating expenses \(excluding depreciation and ?amortization expense reflected below\) per barrel of ?throughput"
PRINTS = []
for q, sid, acc in PRINT_SPEC:
    p, nq, fy = PREL[q], int(q[1]), int(q[3:])
    n = 2 if nq == 1 else 4
    rev, pre, tax = row(p, REVL, n, INC), row(p, PREL_, n, INC), row(p, TAXL, n, INC)
    eps = row(p, EPSL, n, INC)
    shs = row(p, r"Weighted-average common shares outstanding ?[–-] ?assuming dilution \(in millions\)", n, INC)
    thr, tm, ox = row(p, r"Total throughput volumes", n, HI), row(p, TMB, n, HI), row(p, OXB, n, [HI, r"^Refining margin per barrel of ?throughput"])
    cash = row(p, r"Cash and (temporary cash investments|cash equivalents) included in current assets", 2)
    debt = row(p, r"Total debt and (capital|finance) lease obligations", 2)
    reg = {}
    for r_ in ("U.S. Gulf Coast", "U.S. Mid-Continent", "North Atlantic", "U.S. West Coast"):
        a = [r"^REFINING SEGMENT OPERATING HIGHLIGHTS BY REGION", rf"^{re.escape(r_)} region( \(\w+\))*\s*$"]
        reg[r_] = (row(p, r"Throughput volumes \(thousand barrels per day\)", n, a)[:2], row(p, TMB, n, a)[:2])
    assert abs(sum(v[0][0] for v in reg.values()) - thr[0]) <= 2, (q, reg, thr)      # the four regions add up to the total
    assert abs(sum(v[0][1] for v in reg.values()) - thr[1]) <= 2, (q, reg, thr)
    pubd, filed = dated(acc)
    d = dt.date.fromisoformat(filed[:10])
    assert filed[:10] == pubd and "before the open" in filed, (q, filed, pubd)
    m, m0 = pre[0] / rev[0] * 100, pre[1] / rev[1] * 100
    item_q, buy_q = LEADS[q]
    call = f"call at {sentence(p, CALL)}"
    y_end = {1: "03-31", 2: "06-30", 3: "09-30", 4: "12-31"}[nq]
    P = {"quarter": q, "fy": fy, "q": nq, "published": pubd, "source": sid, "release": f"{MONTH[d.month]} {d.day}",
         "release_time": f"{MONTH[d.month]} {d.day}; 8-K accepted {filed.split(' ', 1)[1]}; {call}",
         "period_end": f"{fy}-{y_end}",
         "raw": {"rev_m": rev[0], "rev_prior_m": rev[1], "pretax_m": pre[0], "pretax_prior_m": pre[1], "thr_kbd": thr[0], "thr_prior_kbd": thr[1],
                 "tm": tm[0], "tm_prior": tm[1], "opex": ox[0], "opex_prior": ox[1]},
         "sales_note": f"operating revenues ${rev[0]:,.0f}M vs ${rev[1]:,.0f}M",
         "pretax_margin_note": f"income before income tax expense {usd(pre[0])} vs {usd(pre[1])}",
         "throughput_note": f"{thr[0]:,.0f} thousand barrels a day vs {thr[1]:,.0f}",
         "tmargin_note": f"${tm[0]:.2f} vs ${tm[1]:.2f}, the release's refining margin per barrel",
         "opex_note": f"${ox[0]:.2f} vs ${ox[1]:.2f}",
         "region_note": "; ".join(f"{k} {v[0][0]:,.0f} at ${v[1][0]:.2f} (${v[1][1]:.2f} a year earlier)" for k, v in reg.items()),
         "eps_q": eps[0], "eps_q_prior": eps[1],
         "eps_note": (f"the release says of its own items: '{sentence(p, item_q)}'" if item_q else ""),
         "diluted_shares_m": shs[0], "cash_b": round(cash[0] / 1000, 3), "debt_b": round(debt[0] / 1000, 3),
         "cash_note": f"cash and {'temporary cash investments' if (fy, nq) < (2018, 2) else 'cash equivalents'} ${cash[0]:,.0f}M, total debt and lease obligations ${debt[0]:,.0f}M",
         "capex_note": f"'{sentence(p, CAP)}'",
         "next_print": f"Q{nq % 4 + 1} {fy + (nq == 4)} print ({NEXT[nq]})",
         "cash_return_text": f"'{sentence(p, buy_q)}' ({q} release)",
         "sales_b": rev[0] / 1000, "sales_pct": pct(rev[1], rev[0]), "pretax_margin": round(m, 2), "pretax_margin_bp": round((m - m0) * 100, 1),
         "throughput_pct": pct(thr[1], thr[0]), "tmargin_pct": pct(tm[1], tm[0]), "opex_pct": pct(ox[1], ox[0])}
    if nq == 4:
        fyl = f"FY{fy % 100:02d}"
        assert EPS[(fy, fy)] == eps[2], (fy, eps)
        e = ADJ[fy][0][0] if fy in ADJ else None
        note = {2017: f"FY17 $4.96, the company's own figure without its special items ('{s17}'), against $9.16 at GAAP with the $1,862M income tax benefit of the tax law of December 2017",
                2018: f"FY18 $7.37, the company's own figure without its special items ('{s18}'), against $7.29 at GAAP",
                2019: f"FY19 $5.70, the company's own figure without its special items ('{s19}'), against $5.84 at GAAP; 2018 is $7.55 from the same release, with the blender's tax credit of that year in it, in place of $7.37",
                2020: f"FY20 is excluded: {LOSS20} ('{s20}')"}[fy]
        P["fy_actual"] = {
            "fy": fy, "fy_label": fyl, "eps_normalized": e, "revenue_usd_b": rev[2] / 1000, "diluted_shares_m": shs[2], "normalization_note": note,
            "pretax_margin": round(pre[2] / rev[2] * 100, 2),
            "pretax_margin_note": f"{fyl} income before income tax expense {usd(pre[2])} / operating revenues ${rev[2]:,.0f}M ({q} release)",
            "sales_growth": pct(rev[3], rev[2]), "throughput_pct": pct(thr[3], thr[2]),
            "throughput_note": f"{thr[2]:,.0f} thousand barrels a day vs {thr[3]:,.0f}, {q} release",
            "tax_rate": round(tax[2] / pre[2], 4),
            "tax_note": f"{fyl} effective rate: income tax expense {usd(tax[2])} / income before income tax expense {usd(pre[2])}"}
        if fy == 2019:
            P["fy_actual"]["restates"] = {"2018": 7.55}
        if fy == 2020:
            P["fy_actual"]["excluded_note"] = LOSS20
            assert e is None and eps[2] == -3.50
    PRINTS.append(P)

# every release against its 10-Q: revenue, pre-tax income and EPS agree
TENQ = {"Q1 2018": "0001035002-18-000015", "Q2 2018": "0001035002-18-000041", "Q3 2018": "0001035002-18-000047", "Q1 2019": "0001035002-19-000025",
        "Q2 2019": "0001035002-19-000040", "Q3 2019": "0001035002-19-000047", "Q1 2020": "0001035002-20-000016", "Q2 2020": "0001035002-20-000041",
        "Q3 2020": "0001035002-20-000053", "Q1 2021": "0001035002-21-000068", "Q2 2021": "0001035002-21-000102", "Q3 2021": "0001035002-21-000118"}
for q, acc in TENQ.items():
    P, pq = next(x for x in PRINTS if x["quarter"] == q), path("tenq", acc, "10-Q__*.rows.txt")
    n = 2 if q[1] == "1" else 4
    a, b, e = row(pq, REVL, n), row(pq, PREL_, n), row(pq, EPSL, n, only_n=True)
    r_ = P["raw"]
    assert (a[0], a[1], b[0], b[1], e[0], e[1]) == (r_["rev_m"], r_["rev_prior_m"], r_["pretax_m"], r_["pretax_prior_m"], P["eps_q"], P["eps_q_prior"]), (q, a, b, e)
    low = text(pq).lower()
    assert not re.search(r"streaming|e-?commerce|electronic commerce|electric vehicle|crypto|bitcoin", low), q
    assert low.count("cloud") == low.count("hosting arrangement") == 0 or re.search(r"cloud ?computing ?arrangement", low), q
print("12 releases agree with their 10-Qs on revenue, pre-tax income and EPS")

# ══════════════════════════════════════════════════════════════════
# 4. The company's range for a quarter's EPS before its release (text only, the UNP 2008 rule). The 8-K of 2020-04-13 gives Q1 2020 in dollars
#    only, not per share: it adds no range (the PSX 2021 reading)
# ══════════════════════════════════════════════════════════════════
INTERIMS = [{"quarter": "Q1 2021", "published": pub("VL108"), "source": "VL108",
             "quote": sentence(PO["VL108"], r"Valero expects to report a net loss attributable to Valero stockholders in the range of \$2\.05 to \$1\.81 per share for the first quarter of 2021\.")}]

# ══════════════════════════════════════════════════════════════════
# 5. Company matters, text only: public from the first filing read that states them until the next 10-K
# ══════════════════════════════════════════════════════════════════
MATTERS = []


def matter(key, src, regex):
    """src: a quarter (its release), a 10-K year or the id of another filing."""
    if src in PREL:
        sid, p, doc = SID[src], PREL[src], f"{src} release"
    elif src in P10K:
        sid, p, doc = K[src], P10K[src], f"FY{src} 10-K"
    else:
        sid, p = src, PO[src]
        doc = re.search(r"8-K of \d{4}-\d\d-\d\d", SOURCES[src]["title"]).group(0)
    MATTERS.append({"key": key, "published": pub(sid), "source": sid, "doc": doc, "quote": sentence(p, regex)})


LOG, ETH_, TAX_, ALK, DIA, RET, BIO, CPX, REN, COK, COV, URI, CCS, PAS = (
    "logistics partnership", "ethanol", "tax law of December 2017", "alkylation units", "Diamond Pipeline", "cash returned to stockholders", "cost of biofuel credits", "capital spending",
    "renewable diesel", "coker at Port Arthur", "the pandemic", "Winter Storm Uri", "carbon capture", "Pasadena terminal")
matter(TAX_, "Q4 2017", r"With a lower tax burden in 2018 resulting from Tax Reform, we expect to see a significant benefit to Valero’s net cash provided by operating activities")
matter(RET, "Q4 2017", r"The company is targeting a total payout ratio between 40 and 50 percent of adjusted net cash provided by operating activities for 2018\.")
matter(DIA, "Q4 2017", r"The Diamond Pipeline and the Wilmington cogeneration plant both started up in November and are performing as expected\.")
matter(CPX, "Q4 2017", r"Valero expects to invest \$2\.7 billion of capital in 2018, of which \$1\.0 billion is for growth projects and \$1\.7 billion is for sustaining the business\.")
matter(BIO, "Q4 2017", r"Biofuel blending costs were \$311 million in the fourth quarter of 2017, which is \$94 million higher than in the fourth quarter of 2016, and \$942 million in 2017")
matter(BIO, "Q1 2018", r"Biofuel blending costs were \$206 million in the first quarter of 2018, which is \$60 million greater than in the first quarter of 2017")
matter(RET, "Q1 2018", r"The company continues to target a total payout ratio between 40 and 50 percent of adjusted net cash provided by operating activities for 2018\.")
matter("Texas City refinery fire", "Q2 2018", r"costs incurred to respond to and assess the damage caused by a fire at the Texas City Refinery in April\.")
matter(REN, "Q2 2018", r"The expansion of the Diamond Green Diesel plant to 18,000 barrels per day of capacity is expected to be completed in August\.")
matter(BIO, "Q2 2018", r"Biofuel blending costs were \$131 million in the second quarter of 2018, which is \$124 million less than in the second quarter of 2017")
matter(LOG, "VL92", r"Valero will acquire, for cash, all of the outstanding publicly held common units of the Partnership at a price of \$42\.25 per common unit, for an aggregate transaction value of approximately \$950 million\.")
matter(LOG, "Q3 2018", r"Valero and the Partnership announced the execution of a merger agreement under which Valero plans to acquire all of the Partnership’s outstanding publicly held common units at a price of \$42\.25 per common unit in cash\.")
matter(ETH_, "Q3 2018", r"the company entered into an agreement to acquire three ethanol plants from Green Plains Renewable Energy with a total nameplate capacity of 280 million gallons per year at a cost of \$300 million")
matter(COK, "Q3 2018", r"Valero’s Board of Directors approved a project to construct a 55,000 barrel per day coker and a sulfur recovery unit at the Port Arthur refinery for a total cost of \$975 million\.")
matter(REN, "Q3 2018", r"The expansion of the Diamond Green Diesel plant to 16,500 barrels per day of renewable diesel production capacity was completed in August 2018 and is running well\.")
matter(BIO, "Q3 2018", r"Biofuel blending costs were \$94 million in the third quarter of 2018, which is \$136 million less than in the third quarter of 2017")
matter(LOG, "VL94", r"Valero acquired all of the outstanding common units of the Partnership not already owned by Valero and its subsidiaries\.")
matter(LOG, "Q4 2018", r"VLP became a wholly owned subsidiary of Valero and was delisted from the NYSE\.")
matter(REN, "Q4 2018", r"approved an expansion of the Diamond Green Diesel plant to 675 million gallons per year of renewable diesel production capacity and the construction of a renewable naphtha finishing facility\.")
matter(CPX, "Q4 2018", r"Valero expects to invest approximately \$2\.5 billion of capital in both 2019 and 2020")
matter(RET, "Q4 2018", r"The company is targeting a total payout ratio between 40 and 50 percent of adjusted net cash provided by operating activities for 2019\.")
matter(BIO, "Q4 2018", r"\$536 million for the full year of 2018, which were \$406 million lower than in 2017\.")
matter("new segments", 2018, r"Accordingly, we created a new reportable segment — renewable diesel — because of the growing importance of renewable fuels in the market and the growth of our investments in renewable fuels production\.")
matter("fuel rules for ships", 2018, r"While there are many uncertainties, IMO 2020 could affect our business by creating the continued need for new and updated process units necessary to produce the low sulphur marine fuel, and could increase the costs of our products\.")
matter(BIO, "Q1 2019", r"Biofuel blending costs were \$91 million in the first quarter of 2019, which were \$115 million lower than in the first quarter of 2018\.")
matter(ALK, "Q2 2019", r"The Houston alkylation unit was successfully commissioned in the second quarter of 2019\.")
matter(REN, "Q2 2019", r"The Diamond Green Diesel expansion and Port Arthur Coker are expected to be complete in late 2021 and 2022, respectively\.")
matter("fuel rules for ships", "Q3 2019", r"We expect to see continued product strength with inventories at lower levels and sour crude weakness resulting from the IMO low sulfur fuel oil mandate, which goes into effect on January 1, 2020\.")
matter(REN, "Q3 2019", r"they have initiated an advanced engineering and development cost review for a new renewable diesel plant at Valero’s Port Arthur, Texas facility\.")
matter(REN, "Q4 2019", r"Valero, with its ethanol and renewable diesel businesses, is already the largest renewable fuels producer in North America and it continues to explore growth opportunities in renewable fuels\.")
matter("blender's tax credit", "Q4 2019", r"The adjustment for the fourth quarter of 2019 is associated with the retroactive blender’s tax credit\.")
matter(CPX, "Q4 2019", r"Valero continues to expect to invest approximately \$2\.5 billion of capital in 2020")
matter(COV, "VL102", r"there has also been a decline in the demand for, and thus also the market prices of, crude oil and certain of our products, particularly our refined petroleum products and most notably gasoline and jet fuel\.")
matter(RET, "VL102", r"We have not purchased any shares of our common stock since mid-March 2020, and will evaluate the timing of repurchases when appropriate\.")
matter(CPX, "Q1 2020", r"Valero expects to invest approximately \$2\.1 billion of capital in 2020, a reduction of \$400 million from our prior guidance\.")
matter(COK, "Q1 2020", r"The Port Arthur Coker and the Pembroke Cogen Unit projects have been slowed, pushing out mechanical completion by 6 to 9 months\.")
matter(COV, "Q2 2020", r"While the impact of the pandemic and the ensuing global economic downturn so far this year has been significant, we saw a rapid recovery in demand for refined products as we moved through the quarter")
matter(COK, "Q2 2020", r"the Port Arthur Coker project is expected to be completed in 2023\.")
matter(COV, "Q3 2020", r"The year-to-date total payout ratio is higher than our long-term target due to the adverse economic impact of COVID-19\.")
matter(CPX, "Q3 2020", r"Capital investments attributable to Valero are forecasted at \$2\.0 billion per year in 2020 and 2021")
matter(REN, "Q4 2020", r"Valero and its joint venture partner have also approved a new 470 million gallons per year renewable diesel plant \(DGD 3\) at Valero’s Port Arthur, Texas refinery\.")
matter(ALK, "Q4 2020", r"The St\. Charles Alkylation unit, which started up in the fourth quarter, is designed to convert low-value feedstocks into a premium alkylate product\.")
matter(CPX, "Q4 2020", r"Capital investments attributable to Valero are forecasted at \$2\.0 billion in 2021")
matter(URI, "VL108", r"The company expects electricity and natural gas costs incurred primarily by its refining and ethanol business segments to be higher than expected for the first quarter of 2021 due to the impacts of Winter Storm Uri\.")
matter(URI, "Q1 2021", r"The operating loss for the first quarter of 2021 includes estimated excess energy costs of \$525 million related to impacts from Winter Storm Uri\.")
matter(CCS, "Q1 2021", r"Valero announced that it is partnering with BlackRock and Navigator for a large-scale carbon capture and storage system in the U\.S\. Midwest")
matter(PAS, "Q1 2021", r"On April 19, Valero sold a 24\.99 percent membership interest in its Pasadena marine terminal joint venture for \$270 million\.")
matter(REN, "Q1 2021", r"The new DGD plant at Port Arthur \(DGD 3\), which is expected to produce 470 million gallons per year of renewable diesel, is expected to commence operations in the second half of 2023")
matter(REN, "Q2 2021", r"The new DGD plant at Port Arthur \(DGD 3\), which is expected to increase renewable diesel production capacity by 470 million gallons per year, is also progressing well and is now expected to commence operations in the first half of 2023")
matter("change in the U.K. tax rate", "Q2 2021", r"primarily as a result of an increase in the U\.K\. statutory tax rate that will be effective in 2023\.")
matter(REN, "Q3 2021", r"The Diamond Green Diesel expansion project at Valero’s St\. Charles refinery \(DGD 2\), which increases renewable diesel production capacity by 400 million gallons per year, was completed in the third quarter and is in the process of starting up\.")
matter(CCS, "Q3 2021", r"Navigator has received the necessary board approvals to proceed with the carbon capture pipeline system as a result of a successful binding open season\.")
MATTERS.sort(key=lambda m_: m_["published"])

# ══════════════════════════════════════════════════════════════════
# 6. History vintages
# ══════════════════════════════════════════════════════════════════
eps_of, rev_of, shares_of = g["eps_of"], g["rev_of"], g["shares_of"]
_B = r"We own 15 petroleum refineries located in the United States \(U\.S\.\), Canada, and the United Kingdom \(U\.K\.\) with a combined throughput capacity of approximately 3\.15? million barrels per day"
BIZ = {2017: _B + r"\.", 2018: _B + r" \(BPD\)\.", 2019: _B + r" \(BPD\)\.",
       2020: r"We own 15 petroleum refineries with a combined throughput capacity of approximately 3\.2 million barrels per day as of December 31, 2020 that are located in the United States \(U\.S\.\), Canada, and the United Kingdom \(U\.K\.\)\."}
_M = r"We sell our refined petroleum products in both the wholesale rack and bulk markets, and approximately 7,\d00 outlets carry our brand names in the U\.S\., Canada, the U\.K\., and Ireland\."
MK = {2017: _M, 2018: _M, 2019: r"Approximately 7,000 outlets carry our brand names\.", 2020: r"Approximately 7,000 outlets carry our brand names\."}
_E = r"We own 1[14] ethanol plants with a combined ethanol production capacity of 1\.\d+ billion gallons per year\."
ETH = {2017: _E, 2018: _E, 2019: _E, 2020: r"We also own 13 ethanol plants with a combined production capacity of 1\.69 billion gallons per year"}
RISK = {**{y: r"Our financial results are affected by volatile refining margins, which are dependent upon factors beyond our control, including the price of crude oil and the market price at which we can sell refined petroleum products\." for y in (2017, 2018, 2019)},
        2020: r"Our financial results are affected by volatile margins, which are dependent upon factors beyond our control, including the price of crude oil, corn, and other feedstocks and the market price at which we can sell our products\."}
HIST = {**{y: r"Historically, refining margins have been volatile, and we believe they will continue to be volatile" for y in (2017, 2018, 2019)},
        2020: r"Historically, refining and ethanol margins have been volatile, and we believe they will continue to be volatile"}
RATE = {2017: (0.80, "January 23, 2018"), 2018: (0.90, "January 24, 2019"), 2019: (0.98, "January 23, 2020"), 2020: (0.98, "January 26, 2021")}
_C = r"Current and future legislative action and regulatory initiatives could result in changes to operating permits, material changes in operations, increased capital expenditures and operating costs, increased costs of the goods we sell, and decreased demand for our products"
CLIMATE = {2017: r"Governmental regulations regarding GHG emissions and low carbon fuel standards could result in increased compliance costs, additional operating restrictions or permitting delays for our business, and an increase in the cost of, and reduction in demand for, the products we produce",
           2018: _C, 2019: _C,
           2020: r"Many state, provincial, and national governments across the world have imposed, and may impose in the future, increases in fuel economy standards, low-carbon fuel standards, restrictions on vehicles using petroleum-based fuel, and other policies or regulations \(such as tax incentives or subsidies\) aimed at steering the public towards less petroleum-dependent modes of transportation, which could reduce demand for our products\."}
SENT = {2019: r"Investor sentiment towards climate change, fossil fuels, and sustainability could adversely affect our business and our stock price\.",
        2020: r"Investor sentiment towards climate change, fossil fuels, and other ESG matters could adversely affect our business, cost of capital, and the price of our stock and other securities\."}
EVQ = (r"A reduction in the demand for our products could also result from a shift by consumers to alternative fuel vehicles, whether as a result of technological or scientific advances, "
       r"consumer or investor sentiment towards our products and their relationship to the environment, or legislation or regulation mandating or encouraging the use of alternative energy sources\.")
OUTLET = r"These sites are independently owned and are supplied by us under multi-year contracts\."
LOSS09 = G["LOSS09"]
CF = r"^CONSOLIDATED STATEMENTS OF CASH FLOWS\s*$"
VINTAGES = []
for v in TENK:
    p, yrs = P10K[v], range(v - 9, v + 1)
    e, r, s = ({y: f_(y, v) for y in yrs if not (f_ is eps_of and y == 2020)} for f_ in (eps_of, rev_of, shares_of))
    excluded, ex_src = {}, []
    if 2009 in e:                                 # still a loss in the latest filing that reports it, the FY2013 10-K
        gaap09 = e.pop(2009)
        assert gaap09 == (-0.50, K[2013]), gaap09
        excluded["2009"] = LOSS09
        ex_src += [gaap09[1], "VL36"]
    if v == 2020:
        assert EPS[(2020, 2020)] == -3.50
        excluded["2020"] = LOSS20
        ex_src.append(SID["Q4 2020"])
    assert all(x[0] > 0 for x in e.values()), e
    pre3 = row(p, PREL_, 3, ST)
    tax = row(p, TAXL, 3, ST)[0]
    ocf = row(p, r"Net cash provided by operating activities", 3, CF)[0]
    if v <= 2018:
        spent = {"capital expenditures": [r"Capital expenditures", r"Capital expenditures of certain variable interest entities( \(VIEs\))?"], "deferred turnaround and catalyst costs": [r"Deferred turnaround and catalyst costs"]}
    else:
        spent = {"capital expenditures": [r"Capital expenditures \(excluding variable interest entities \(VIEs\)\)", r"Diamond Green Diesel Holdings LLC \(DGD\)", r"Other VIEs"],
                 "deferred turnaround and catalyst costs": [r"Deferred turnaround and catalyst cost expenditures \(excluding VIEs\)", r"Deferred turnaround and catalyst cost expenditures of DGD"]}
    parts = {k: [-row(p, lab, 3, CF)[0] for lab in labs] for k, labs in spent.items()}
    cap, ta = (sum(x) for x in parts.values())
    said = {k: " + ".join(f"${x:,.0f}M" for x in xs) for k, xs in parts.items()}
    bb, paid = (abs(row(p, lab, 3, CF)[0]) for lab in (r"Purchases? of common stock for treasury", r"Common stock dividends?( payments)?"))
    inc, pre = rev_of(v, v)[0], pre3[0]
    thr = row(p, r"Total throughput volumes" if v <= 2018 else r"Throughput volumes \(thousand BPD\) \(see note \(g\) on page \d+\)", 3, nth=0)[:2]
    # the segment note: the columns in the order of its own header
    lines = [clean(l) for l in text(p).split("\n")]
    head = next(l for l in lines if re.match(r"Refining \| (Ethanol|Renewable ?Diesel) \| .*Total", l))
    names = [re.sub(r"RenewableDiesel", "Renewable Diesel", c.strip()) for c in head.split("|")]
    a, b = (dict(zip(names, row(p, r"(Operating )?revenues from external ?customers", len(names), nth=i))) for i in (0, 1))
    assert a["Total"] == inc == sum(x for k, x in a.items() if k != "Total") and b["Total"] == REV[(v, v - 1)], (v, a, b, inc)
    q4 = next(x for x in PRINTS if x["quarter"] == f"Q4 {v}")["fy_actual"]        # the 10-K agrees with the Q4 release
    assert (q4["revenue_usd_b"], q4["diluted_shares_m"], q4["pretax_margin"], q4["tax_rate"]) == (inc / 1000, s[v][0], round(pre / inc * 100, 2), round(tax / pre, 4)), v
    low = text(p).lower()
    assert not re.search(r"cyclical|streaming|e-?commerce|electronic commerce|crypto|bitcoin", low), v
    assert bool(re.search(r"electric vehicle", low)) == (v == 2020), v
    n_cloud = len(re.findall(r"cloud", low))
    assert n_cloud == (0 if v <= 2018 else 1) and (v <= 2018 or re.search(r"cloud ?computing arrangement that is a service contract", low)), (v, n_cloud)
    biz, mk, eth, risk, hist = (sentence(p, x[v]) for x in (BIZ, MK, ETH, RISK, HIST))
    dgd = (sentence(p, {2019: r"We are also a joint venture partner in Diamond Green Diesel Holdings LLC \(DGD\), which owns and operates a renewable diesel plant in Norco, Louisiana\.",
                        2020: r"We are also a joint venture partner in DGD, which owns a renewable diesel plant in Norco, Louisiana with a production capacity of 290 million gallons per year as of December 31, 2020\."}[v]) if v >= 2019 else None)
    env = sentence(p, r"new environmental laws and regulations are continuously being enacted or proposed, such as those relating to GHG emissions and climate change")
    adj = "; ".join(f"{y} ${e[y][0]:.2f} ({ADJ_DOC[e[y][1]]})" for y in yrs if y in ADJ and y in e)
    gaap = [y for y in yrs if y not in ADJ and y in e]
    assert gaap == {2017: [2010, 2011, 2012], 2018: [2010, 2011, 2012], 2019: [2010, 2011, 2012], 2020: [2011, 2012]}[v], gaap
    note = ("diluted EPS from continuing operations, each year from the latest filing that reports it; the company's own figure without its special items replaces it "
            f"where a filing publishes one for the whole year, on the share basis of that filing: {adj}"
            + ("; as published, the 2008 figure still holds the Paulsboro and Aruba refineries" if v == 2017 else "")
            + f"; {'2010 to 2012' if len(gaap) == 3 else '2011 and 2012'} are GAAP (no filing read gives another figure), without the Aruba refinery, from the latest 10-K that reports each"
            + "; 2013 holds four months of the retail business and each year before it the whole"
            + "".join(f"; {y} is excluded: {w}" for y, w in excluded.items()))
    seg = ["Refining", "Ethanol"] if v <= 2018 else ["Refining", "Ethanol", "Renewable Diesel"]
    assert all(abs(a[k]) <= 5 for k in names if k not in seg + ["Total"]), (v, a)      # what the bridge leaves out: up to $5M of corporate revenue; VLP has none from customers
    gp = [[nm, a[nm] / 1000, pct(b[nm], a[nm])] for nm in seg]
    fl = f"FY{v % 100:02d}"
    rate, on = RATE[v]
    rx = rf"On {on}, our board of directors declared a quarterly cash dividend of \${rate:.2f} per common share".replace(f"{rate:.2f}", f"{rate:.2f}".replace(".", r"\."))
    VINTAGES.append({
        "published": pub(K[v]), "source": K[v],
        "sources": list(dict.fromkeys([K[v]] + sorted({x[1] for d_ in (e, r, s) for x in d_.values()} | set(ex_src), key=lambda t: -int(t[2:])))),
        "company": "Valero Energy Corporation", "exchange": "NYSE", "fy_label": fl,
        "why": (f"Valero: '{biz}'; '{mk}'; '{eth}{chr(39)}{'' if eth.endswith('.') else ';'} " + (f"'{dgd}' " if dgd else "")
                + f"Its first risk factor: '{risk}' '{hist}'; and '{env}' (its own FY{v} 10-K): earnings that move with refining margins, by the company's own account"),
        "why_theme_tail": True,
        "theme_words": {"ECOMMERCE": "e-commerce", "STREAMING": "streaming", "CRYPTO": "crypto", **({"CLOUD": "cloud"} if v <= 2018 else {})},
        **({"theme_mentions": {"CLOUD": "names cloud once, in the title of an accounting standard on cloud computing arrangements"}} if v >= 2019 else {}),
        "transition_quote": sentence(p, CLIMATE[v]),
        "paris_quote": sentence(p, r"the U\.S\., Canada, and the U\.K\. participated in the United Nations Conference on Climate Change, which led to the creation of the Paris Agreement\."),
        **({"sentiment_quote": sentence(p, SENT[v])} if v in SENT else {}),
        "outlet_quote": sentence(p, OUTLET),
        **({"ev_quote": sentence(p, EVQ), "ev_order_quote": sentence(p, r"The executive order also requires state agencies to build out sufficient electric vehicle charging infrastructure\.")} if v == 2020 else {}),
        "fiscal_year_ends": {str(v): f"{v}-12-31"},
        "eps_normalized": {str(y): x[0] for y, x in e.items()}, "eps_sources": {str(y): x[1] for y, x in e.items()},
        "eps_published": {str(y): pub(x[1]) for y, x in e.items()}, "eps_excluded": excluded,
        "revenue_usd_b": {str(y): round(x[0] / 1000, 4) for y, x in r.items()}, "revenue_sources": {str(y): x[1] for y, x in r.items()},
        "diluted_shares_m": {str(y): x[0] for y, x in s.items()}, "shares_sources": {str(y): x[1] for y, x in s.items()},
        "shares_published": {str(y): pub(x[1]) for y, x in s.items()},
        "pe_window_start": None, "margin_signal_name": "Pre-tax margin change",
        "prev_fy_pretax_margin": round(pre / inc * 100, 2),
        "prev_fy_pretax_margin_note": q4["pretax_margin_note"].replace(f"Q4 {v} release", f"FY{v} 10-K"),
        "prev_fy_sales_growth": pct(REV[(v, v - 1)], inc), "prev_fy_throughput_pct": pct(thr[1], thr[0]),
        "prev_fy_throughput_note": f"{thr[0]:,.0f} thousand barrels a day vs {thr[1]:,.0f}, FY{v} 10-K",
        "tax_rate": round(tax / pre, 4),
        "tax_note": f"{fl} effective rate: income tax expense {usd(tax)} / income before income tax expense {usd(pre)} (FY{v} 10-K)",
        "fcf_b": round((ocf - cap - ta) / 1000, 2), "fcf_label": fl,
        "fcf_note": f"operating cash flow ${ocf:,.0f}M less capital expenditures {said['capital expenditures']} and deferred turnaround and catalyst costs {said['deferred turnaround and catalyst costs']}, those of consolidated joint ventures included",
        "cash_return_text": f"${bb:,.0f}M of common stock purchases and ${paid:,.0f}M of dividends paid in {fl}",
        "business_line": {2017: "Refining, Ethanol and VLP, the logistics partnership", 2018: "Refining, Ethanol and Renewable Diesel, a new segment in 2019"}.get(v, "Refining, Renewable Diesel and Ethanol"),
        "normalization": note, "groups": gp,
        "groups_basis": f"{fl} operating revenues from external customers (FY{v} 10-K)" + {2017: "; the VLP segment sells to the other segments only", 2018: "; the VLP segment sells to the other segments only, and renewable diesel is still in refining"}.get(v, ""),
        "dividend_annual": round(rate * 4, 2), "dividend_note": f"'{sentence(p, rx)}' (FY{v} 10-K)"})

# ── dividends: each rate from the first filing read that states it ──
DIVIDENDS = []
for src, rate, rx in (("Q4 2017", 0.80, r"On January 23, the company announced a 14 percent increase in its quarterly common stock dividend from \$0\.70 per share to \$0\.80 per share"),
                      ("Q4 2018", 0.90, r"On January 24, the company announced a 12\.5 percent increase in its quarterly common stock dividend from \$0\.80 per share to \$0\.90 per share"),
                      ("Q4 2019", 0.98, r"On January 23, the company announced a nine percent increase in its quarterly common stock dividend from \$0\.90 per share to \$0\.98 per share")):
    DIVIDENDS.append({"published": pub(SID[src]), "source": SID[src], "quarterly": rate, "note": f"'{sentence(PREL[src], rx)}' ({src} release)"})

# ══════════════════════════════════════════════════════════════════
# 7. The sheet: 2008-2017 unchanged, the new facts appended
# ══════════════════════════════════════════════════════════════════
F["_doc"] += (" 2018-2021 is appended by gen_vlo_2018.py: 'theme_mentions' says where a 10-K does name a live theme's word, 'sentiment_quote' its words on investors and fossil fuels, "
              "'ev_quote' its words on electric and alternative fuel vehicles, 'outlet_quote' who owns the outlets.")
F["sources"].update(dict(sorted(SOURCES.items(), key=lambda kv: int(kv[0][2:]))))
F["history_vintages"] += VINTAGES
F["prints"] += PRINTS
F["interim_updates"] += INTERIMS
F["company_matters"] += MATTERS
F["dividends"] += DIVIDENDS
for k, x in OLD.items():
    if k == "_doc":
        assert F[k].startswith(x)
    elif isinstance(x, list):
        assert F[k][:len(x)] == x and all(y["published"] > START for y in F[k][len(x):]), k
    elif k == "sources":
        assert all(F[k][i] == s for i, s in x.items()) and all(F[k][i]["published"] > START for i in F[k] if i not in x)
    else:
        assert F[k] == x, k
used = json.dumps({k: v for k, v in F.items() if k != "sources"})
assert all(f'"{i}"' in used for i in SOURCES), [i for i in SOURCES if f'"{i}"' not in used]
out = dump(F)
if CHECK:
    with open(OUT, encoding="utf-8") as fh:
        assert fh.read() == out, "the generated fact sheet differs from the committed one"
    print("VLO.json matches")
else:
    with open(OUT, "w", encoding="utf-8") as fh:
        fh.write(out)
    print(f"wrote {OUT}: {len(F['prints'])} prints, {len(F['history_vintages'])} vintages, {len(F['sources'])} sources")
ck = {p: sorted(set(v)) for p, v in g["CHECKLIST"].items() if v}
with open(os.path.join(D, "checklist_vlo_2018.json"), "w", encoding="utf-8") as fh:
    json.dump(ck, fh, indent=1, ensure_ascii=False)
print(f"checklist: {sum(len(v) for v in ck.values())} strings in {len(ck)} files")
