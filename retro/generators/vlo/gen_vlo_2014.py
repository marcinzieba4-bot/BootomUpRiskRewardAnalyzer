#!/usr/bin/env python3
"""
Extend retro/facts/VLO.json (Valero Energy Corporation, NYSE: VLO, CIK 1035002) with 2014-2017 from the filings' converted rows.

    python3 -I retro/generators/vlo/gen_vlo_2014.py VLO_DIR [--check]

VLO_DIR is the edgar.py download directory of gen_vlo.py and gen_vlo_2010.py (their docstrings list the downloads) plus:
    python3 retro/tools/edgar.py fetch 1035002 VLO_DIR --from 2014-01-01 --to 2017-12-31 --forms 8-K 8-K/A 10-Q 10-K 10-K/A 10-Q/A
gen_vlo_2010.py is run in memory up to its output (it runs gen_vlo.py the same way), so every fact of 2008-2013 is read again from its
filing, and the result must be the committed 2008-2013 sheet byte for byte (OLD_SHA). The new facts are only appended to it, with the
same readers: each figure from its own labelled row, every rate computed, every quoted sentence asserted in its own filing,
VLO_DIR/checklist_vlo_2014.json written for retro/tools/verbatim.py. No filing accepted after 2017-12-31 is read. --check compares the
output with the committed sheet.
"""
import copy
import datetime as dt
import hashlib
import json
import os
import re

HERE = os.path.dirname(os.path.abspath(__file__))
OLD_SHA = "d2663492596bc10ab4ffc92ea83ef4d5338116ba643a6065913d0c79197a1df3"
START, END = "2013-12-31", "2017-12-31"
with open(os.path.join(HERE, "gen_vlo_2010.py"), encoding="utf-8") as _fh:
    _head = _fh.read().split("out = dump(F)\n")[0]
G = {"__file__": os.path.join(HERE, "gen_vlo_2010.py"), "__name__": "gen_vlo_2010"}
exec(compile(_head, G["__file__"], "exec"), G)
OLD, g, dump = G["F"], G["g"], G["dump"]
assert hashlib.sha256(dump(OLD).encode()).hexdigest() == OLD_SHA, "the 2008-2013 facts differ from the committed 2008-2013 sheet"
F = copy.deepcopy(OLD)
D, CHECK, OUT = g["D"], g["CHECK"], g["OUT"]
g["CHECKLIST"].clear()                            # the checklist of this range only (the earlier generators write their own)
path, text, norm, quote, cells, sentence, dated, pct, url = (g[k] for k in (
    "path", "text", "norm", "quote", "cells", "sentence", "dated", "pct", "url"))
REV, EPS, SH, ADJ, K, P10K, SEL, ADJ_DOC = (g[k] for k in ("REV", "EPS", "SH", "ADJ", "K", "P10K", "SEL", "ADJ_DOC"))
row, clean, MONTH, NEXT = G["row"], G["clean"], G["MONTH"], g["NEXT"]
usd = lambda x: f"{'-' if x < 0 else ''}${abs(x):,.0f}M"

# ══════════════════════════════════════════════════════════════════
# 1. Sources
# ══════════════════════════════════════════════════════════════════
PRINT_SPEC = [("Q4 2013", "VL65", "0001035002-14-000003"), ("Q1 2014", "VL68", "0001035002-14-000022"), ("Q2 2014", "VL70", "0001035002-14-000049"),
              ("Q3 2014", "VL71", "0001035002-14-000057"), ("Q4 2014", "VL72", "0001035002-15-000002"), ("Q1 2015", "VL74", "0001035002-15-000020"),
              ("Q2 2015", "VL75", "0001035002-15-000049"), ("Q3 2015", "VL76", "0001035002-15-000060"), ("Q4 2015", "VL77", "0001035002-16-000066"),
              ("Q1 2016", "VL79", "0001035002-16-000084"), ("Q2 2016", "VL80", "0001035002-16-000107"), ("Q3 2016", "VL81", "0001035002-16-000115"),
              ("Q4 2016", "VL82", "0001035002-17-000004"), ("Q1 2017", "VL84", "0001035002-17-000019"), ("Q2 2017", "VL85", "0001035002-17-000041"),
              ("Q3 2017", "VL87", "0001035002-17-000055")]
TENK = {2013: ("VL67", "0001035002-14-000008"), 2014: ("VL73", "0001035002-15-000009"),
        2015: ("VL78", "0001035002-16-000069"), 2016: ("VL83", "0001035002-17-000009")}
OTHER = {"VL66": ("0001193125-14-045897", "Valero investor presentation, 8-K of 2014-02-11 (exhibit 99.01)", "the quarterly dividend rate"),
         "VL69": ("0001193125-14-267909", "Valero interim update for Q2 2014 (8-K of 2014-07-14, exhibit 99.01)",
                  "the company's EPS range for Q2 2014 before the release; the Aruba refinery in discontinued operations"),
         "VL86": ("0001193125-17-277201", "Valero investor presentation, 8-K of 2017-09-06 (exhibit 99.01)", "the supply agreements for Mexico")}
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
for sid, (acc, title, sup) in OTHER.items():
    PO[sid] = path("eightk", acc, "EX-99*.rows.txt")
    add(sid, acc, title, url(acc, PO[sid]), sup)
g["SOURCES"].update(SOURCES)                      # g's pub() and eps_of() read them
pub = g["pub"]
SID = {q: sid for q, sid, _ in PRINT_SPEC}
ST = r"^CONSOLIDATED STATEMENTS OF INCOME"

# ══════════════════════════════════════════════════════════════════
# 2. The annual figures of each new 10-K, and the company's own full-year figures without its special items
# ══════════════════════════════════════════════════════════════════
for y in TENK:
    p, yrs = P10K[y], range(y, y - 5, -1)
    REV.update({(y, yy): x for yy, x in zip(yrs, row(p, r"Operating revenues", 5, SEL))})
    EPS.update({(y, yy): x for yy, x in zip(yrs, row(p, r"Earnings per common ?share from continuing ?operations [-–] assuming dilution", 5, SEL))})
    SH.update({(y, yy): x for yy, x in zip(yrs, row(p, r"Weighted-average common shares outstanding [-–] ?assuming dilution ?\(in millions\)", 3, ST))})
# each Q4 release of the range gives the year, and from January 2015 the year before it, without the items it lists
s13 = sentence(PREL["Q4 2013"], r"Excluding these items, net income attributable to Valero stockholders was \$2\.4 billion, or \$4\.42 per share\.")
s13b = sentence(PREL["Q4 2013"], r"The 2013 results include the previously noted nontaxable gain on the disposition of Valero’s retained interest in CST Brands, as well as after-tax charges to general and administrative expenses of \$20 million and income tax expense of \$9 million related to the May 1 spinoff")
s14 = sentence(PREL["Q4 2014"], r"Adjusting for special items, net income from continuing operations attributable to Valero stockholders was \$3\.5 billion, or \$6\.68 per share, in 2014 compared to \$2\.4 billion, or \$4\.41 per share, in 2013\.")
s15 = sentence(PREL["Q4 2015"], r"For the year ended December 31, 2015, adjusted net income from continuing operations attributable to Valero stockholders was \$4\.6 billion, or \$9\.24 per share, compared to \$3\.5 billion, or \$6\.68 per share, for 2014\.")
s16 = sentence(PREL["Q4 2016"], r"adjusted net income attributable to Valero stockholders was \$1\.7 billion, or \$3\.72 per share, for 2016 compared to \$4\.6 billion, or \$9\.24 per share, for 2015\.")
assert row(PREL["Q4 2014"], r"Adjusted", 4) == [1.83, 1.78, 6.68, 4.41]
assert row(PREL["Q4 2015"], r"Adjusted", 4) == [1.79, 1.83, 9.24, 6.68]
assert row(PREL["Q4 2016"], r"Adjusted earnings per common share – assuming dilution", 4) == [0.81, 1.79, 3.72, 9.24]
# the items behind each figure: the listed one-offs only
row(PREL["Q4 2014"], r"LIFO gain", 4)
row(PREL["Q4 2015"], r"Lower of cost or market inventory valuation adjustment", 4, r"^Reconciliation of net income from continuing operations")
row(PREL["Q4 2016"], r"Lower of cost or market inventory valuation adjustment, ?net of taxes", 4)
row(PREL["Q4 2016"], r"Asset impairment loss", 4, r"^Reconciliation of net income")
row(PREL["Q4 2016"], r"Income tax benefit on Aruba Disposition", 4)
ADJ[2013] = [(4.42, SID["Q4 2013"]), (4.41, SID["Q4 2014"])]
ADJ[2014] = [(6.68, SID["Q4 2014"]), (6.68, SID["Q4 2015"])]
ADJ[2015] = [(9.24, SID["Q4 2015"]), (9.24, SID["Q4 2016"])]
ADJ[2016] = [(3.72, SID["Q4 2016"])]
ADJ_DOC.update({SID["Q4 2013"]: "Q4 2013 release", SID["Q4 2014"]: "Q4 2014 release", SID["Q4 2015"]: "Q4 2015 release", SID["Q4 2016"]: "Q4 2016 release"})
for v in TENK:                                    # no 10-K of the range gives a year's per-share figure without its items
    assert not re.search(r"(?i)adjusted (diluted )?earnings per (common )?share|excluding (all )?(the )?special items", text(P10K[v])), v

# ── the prices against the 10-Ks' price tables: every quarter's high and low of 2012 to 2016, as traded; the FY2013 10-K's table gives the
# highest and lowest closes, those of the later 10-Ks the intraday extremes
_q, CLOSE, DAYS, FX = g["_q"], G["CLOSE"], g["DAYS"], g["retro_tool"].split_factor
WORST = {}
for y in TENK:
    yy, dev, seen = None, [0.0, 0.0], 0
    lines = [clean(l) for l in text(P10K[y]).split("\n")]
    lo = next(i for i, l in enumerate(lines) if re.search(r"table shows the high and low sales prices of and dividends declared", l))
    for l in lines[lo:lo + 20]:
        if re.fullmatch(r"20\d\d:", l.strip()):
            yy = int(l.strip()[:4])
        m = re.match(r"(March 31|June 30|September 30|December 31) \| ", l)
        if m and yy:
            hi, lw, _ = cells(l)
            q0, q1 = {"M": ("01-01", "03-31"), "J": ("04-01", "06-30"), "S": ("07-01", "09-30"), "D": ("10-01", "12-31")}[l[0]]
            ds = [d for d in DAYS if f"{yy}-{q0}" <= d <= f"{yy}-{q1}"]
            f_ = {d: FX(g["_c"], d) for d in ds}
            for i, (h_, l_) in enumerate(((lambda d: CLOSE[d], lambda d: CLOSE[d]), (lambda d: g["PX"][d][0], lambda d: g["PX"][d][1]))):
                dev[i] = max(dev[i], abs(max(h_(d) * f_[d] for d in ds) / hi - 1), abs(min(l_(d) * f_[d] for d in ds) / lw - 1))
            seen += 1
    assert seen == 8, (y, seen)
    WORST[y] = [round(x * 100, 2) for x in dev]
print("price tables (FY10-K: widest difference in %, on closes and on intraday extremes):", WORST)
assert WORST[2013][0] < 0.05 and all(WORST[y][1] < 0.05 for y in (2014, 2015, 2016)), WORST

# ══════════════════════════════════════════════════════════════════
# 3. Prints (the 2008-2013 encoding): each figure and its year-ago figure from the release's own tables
# ══════════════════════════════════════════════════════════════════
CAP = (r"([Cc]apital (spending|expenditures|investment) (was|were)|Capital investments totaled) \$\d+ million( (in|for) the \w+ quarter of 20\d\d)?"
       r"(, of which \$\d+ million was for turnarounds and catalyst( and \$136 million was for joint venture investments)?)?\.")
CALL = r"1[01](:00)? a\.m\. ET"
SHS = r"shares of (its|Valero) common stock"
LEADS = {   # the release's own words: the items it names, its share purchases
    "Q4 2013": (r"The fourth quarter 2013 results include a nontaxable gain of \$325 million, or \$0\.60 per share, related to the disposition of Valero’s retained interest in CST Brands, Inc\.",
                r"\$339 million to purchase approximately 8\.3 million " + SHS),
    "Q1 2014": (None, r"\$226 million to purchase approximately 4\.3 million " + SHS),
    "Q2 2014": (r"Valero recognized \$63 million in charges in the second quarter of 2014 associated with recording asset retirement and other obligations related to our Aruba refinery\.",
                r"\$228 million to purchase 4\.0 million " + SHS),
    "Q3 2014": (None, r"purchased 7 million " + SHS + r" for \$344 million\."),
    "Q4 2014": (r"Adjusting for special items, net income from continuing operations attributable to Valero stockholders was \$952 million, or \$1\.83 per share, in the fourth quarter of 2014",
                r"purchased 10\.3 million " + SHS + r" with \$497 million"),
    "Q1 2015": (None, r"\$325 million was used to purchase 5\.4 million " + SHS),
    "Q2 2015": (None, r"\$667 million was used to purchase 11\.3 million " + SHS),
    "Q3 2015": (None, r"\$1\.1 billion was used to purchase 17\.2 million " + SHS),
    "Q4 2015": (r"adjusted net income from continuing operations attributable to Valero stockholders of \$862 million, or \$1\.79 per share, for the fourth quarter of 2015",
                r"purchased 11\.1 million " + SHS + r" for \$767 million"),
    "Q1 2016": (r"Adjusted first quarter 2016 net income excludes a net after tax benefit of \$212 million, or \$0\.45 per share, related to the change in the company’s lower of cost or market inventory valuation reserve",
                r"purchased 3\.8 million " + SHS + r" for \$265 million"),
    "Q2 2016": (r"Adjusted net income attributable to Valero stockholders for the second quarter of 2016 excludes an after-tax benefit of \$311 million, or \$0\.66 per share",
                r"purchased over 7\.5 million " + SHS + r" for \$401 million"),
    "Q3 2016": (r"Adjusted net income attributable to Valero stockholders for the third quarter of 2016 excludes an income tax benefit related to the disposition of the Aruba business of \$42 million, or \$0\.09 per share\.",
                r"purchased over 9\.2 million " + SHS + r" for \$502 million"),
    "Q4 2016": (r"fourth quarter 2015 adjusted net income attributable to Valero stockholders was \$862 million, or \$1\.79 per share\.",
                r"purchased 2\.7 million " + SHS + r" for \$169 million"),
    "Q1 2017": (r"first quarter 2016 adjusted net income attributable to Valero stockholders was \$283 million, or \$0\.60 per share\.",
                r"purchased 4\.7 million " + SHS + r" for \$314 million"),
    "Q2 2017": (r"Second quarter 2016 adjusted net income attributable to Valero stockholders was \$503 million, or \$1\.07 per share\.",
                r"purchased 5\.4 million " + SHS + r" for \$346 million"),
    "Q3 2017": (r"Third quarter 2016 adjusted net income attributable to Valero stockholders of \$571 million, or \$1\.24 per share, excludes a \$42 million income tax benefit from the disposition of Aruba assets\.",
                r"\$309 million was paid as dividends and the balance was used to purchase 4\.2 million " + SHS),
}
INC = r"(?i)^STATEMENT OF INCOME DATA"
PRINTS = []
for q, sid, acc in PRINT_SPEC:
    p, nq, fy = PREL[q], int(q[1]), int(q[3:])
    n = 2 if nq == 1 else 4
    disc = (2014, 2) <= (fy, nq) <= (2015, 4)     # the Aruba refinery is presented as discontinued: continuing operations have their own lines
    rev = row(p, r"Operating Revenues", n, INC)
    pre = row(p, r"Income (from Continuing Operations )?Before Income Tax Expense", n, INC)
    tax = row(p, r"Income Tax Expense", n, INC)
    if disc:
        eps = row(p, r"Continuing Operations", n, [INC, r"(?i)^Earnings per Common Share [—–-] Assuming Dilution"])
    else:
        eps = row(p, r"Earnings per common share – assuming dilution", n, INC)
    shs = row(p, r"Weighted[ -]Average Common Shares Outstanding ?[-—–] ?Assuming Dilution \(in millions\)", n, INC)
    hi = r"(?i)^(Refining segment )?Operating Highlights"
    thr = row(p, r"Total Throughput Volumes", n, hi)
    tm = row(p, r"Throughput Margin per Barrel", n, hi)
    OX = r"Operating Expenses( \(excluding depreciation and ?amortization expense reflected below\) per barrel)?"
    ox = row(p, OX, n, [hi, r"(?i)^Throughput Margin per Barrel"])
    cash = row(p, r"Cash and Temporary Cash Investments.* current assets", 2)
    debt = row(p, r"Total Debt( and capital lease obligations)?", 2)
    reg = {}
    for r_ in ("U.S. Gulf Coast", "U.S. Mid-Continent", "North Atlantic", "U.S. West Coast"):
        a = [r"(?i)^(Refining )?(segment )?Operating (Highlights|statistics) by region", rf"^{re.escape(r_)}( region)?( \(\w+\))*:?\s*$"]
        reg[r_] = (row(p, r"Throughput Volumes \(thousand barrels per Day\)", n, a)[:2], row(p, r"Throughput Margin per Barrel", n, a)[:2])
    assert abs(sum(v[0][0] for v in reg.values()) - thr[0]) <= 2, (q, reg, thr)      # the four regions add up to the total
    assert abs(sum(v[0][1] for v in reg.values()) - thr[1]) <= 2, (q, reg, thr)
    pubd, filed = dated(acc)
    d = dt.date.fromisoformat(filed[:10])
    assert filed[:10] == pubd, (q, filed, pubd)
    m, m0 = pre[0] / rev[0] * 100, pre[1] / rev[1] * 100
    item_q, buy_q = LEADS[q]
    call = f"call at {sentence(p, CALL)}"
    y_end = {1: "03-31", 2: "06-30", 3: "09-30", 4: "12-31"}[nq]
    assert not re.search(r"(?i)includes excise taxes on sales by (Valero’s|our) U\.S\. retail system", norm(text(p))), q
    # the release of Q4 2014 prints the margin per barrel with a LIFO gain and nine months of a tax credit in it, and gives it without them in a note
    tm_x = row(p, r"Adjusted throughput margin per barrel", 4, nth=4) if q == "Q4 2014" else None
    excise = row(p, r"\(1\) Includes excise taxes on sales by certain of our international operations", 2) if q == "Q1 2016" else None
    P = {"quarter": q, "fy": fy, "q": nq, "published": pubd, "source": sid, "release": f"{MONTH[d.month]} {d.day}",
         "release_time": f"{MONTH[d.month]} {d.day}; 8-K accepted {filed.split(' ', 1)[1]}; {call}",
         "period_end": f"{fy}-{y_end}",
         "raw": {"rev_m": rev[0], "rev_prior_m": rev[1], "pretax_m": pre[0], "pretax_prior_m": pre[1], "thr_kbd": thr[0], "thr_prior_kbd": thr[1],
                 "tm": tm[0], "tm_prior": tm[1], "opex": ox[0], "opex_prior": ox[1]},
         "sales_note": f"operating revenues ${rev[0]:,.0f}M vs ${rev[1]:,.0f}M" + (f", excise taxes of international operations included (${excise[0]:,.0f}M vs ${excise[1]:,.0f}M)" if excise else ""),
         "pretax_margin_note": f"income {'from continuing operations ' if disc else ''}before income tax expense {usd(pre[0])} vs {usd(pre[1])}",
         "throughput_note": f"{thr[0]:,.0f} thousand barrels a day vs {thr[1]:,.0f}",
         "tmargin_note": f"${tm[0]:.2f} vs ${tm[1]:.2f}" + (f"; adjusted in the release's note, ${tm_x[0]:.2f} vs ${tm_x[1]:.2f}" if tm_x else ""),
         "opex_note": f"${ox[0]:.2f} vs ${ox[1]:.2f}",
         "region_note": "; ".join(f"{k} {v[0][0]:,.0f} at ${v[1][0]:.2f} (${v[1][1]:.2f} a year earlier)" for k, v in reg.items()),
         "eps_q": eps[0], "eps_q_prior": eps[1],
         "eps_note": (f"the release says of its own items: '{sentence(p, item_q)}'" if item_q else ""),
         "diluted_shares_m": shs[0], "cash_b": round(cash[0] / 1000, 3), "debt_b": round(debt[0] / 1000, 3),
         "cash_note": f"cash and temporary cash investments ${cash[0]:,.0f}M, total debt and capital lease obligations ${debt[0]:,.0f}M",
         "capex_note": f"'{sentence(p, CAP)}'",
         "next_print": f"Q{nq % 4 + 1} {fy + (nq == 4)} print ({NEXT[nq]})",
         "cash_return_text": f"'{sentence(p, buy_q)}' ({q} release)",
         "sales_b": rev[0] / 1000, "sales_pct": pct(rev[1], rev[0]), "pretax_margin": round(m, 2), "pretax_margin_bp": round((m - m0) * 100, 1),
         "throughput_pct": pct(thr[1], thr[0]), "tmargin_pct": pct(tm[1], tm[0]), "opex_pct": pct(ox[1], ox[0])}
    if nq == 4:
        fyl = f"FY{fy % 100:02d}"
        assert EPS[(fy, fy)] == eps[2], (fy, eps)
        e = ADJ[fy][0][0]
        says = {2013: f"{s13}' after '{s13b}", 2014: s14, 2015: s15, 2016: s16}[fy]
        tail = {2013: "; the year still holds four months of the retail business", 2014: "; 2013 is $4.41 from the same release, without the Aruba refinery, in place of $4.42",
                2015: "", 2016: ""}[fy]
        note = f"{fyl} ${e:.2f}, the company's own figure without its special items ('{says}'), against ${eps[2]:.2f} at GAAP{tail}"
        P["fy_actual"] = {
            "fy": fy, "fy_label": fyl, "eps_normalized": e, "revenue_usd_b": rev[2] / 1000, "diluted_shares_m": shs[2], "normalization_note": note,
            "pretax_margin": round(pre[2] / rev[2] * 100, 2),
            "pretax_margin_note": f"{fyl} income {'from continuing operations ' if disc else ''}before income tax expense {usd(pre[2])} / operating revenues ${rev[2]:,.0f}M ({q} release)"
                                  + {2013: ", with the $325M gain on CST Brands shares", 2014: ", with the LIFO gain", 2015: ", after a $790M inventory write-down", 2016: ", after a $747M benefit from the reversal of 2015's inventory write-down"}[fy],
            "sales_growth": pct(rev[3], rev[2]), "throughput_pct": pct(thr[3], thr[2]),
            "throughput_note": f"{thr[2]:,.0f} thousand barrels a day vs {thr[3]:,.0f}, {q} release",
            "tax_rate": round(tax[2] / pre[2], 4),
            "tax_note": f"{fyl} effective rate: income tax expense {usd(tax[2])} / income {'from continuing operations ' if disc else ''}before income tax expense {usd(pre[2])}"}
        if fy == 2014:
            P["fy_actual"]["restates"] = {"2013": 4.41}
    PRINTS.append(P)
assert row(PREL["Q4 2013"], r"Gain on disposition of retained interest in CST Brands, Inc\.", 4, INC)[2] == 325
assert row(PREL["Q4 2015"], r"Lower of cost or market inventory valuation adjustment", 4, INC)[2] == 790
assert row(PREL["Q4 2016"], r"Lower of cost or market inventory valuation adjustment", 4, INC)[2] == -747

# every release against its 10-Q: revenue, pre-tax income and EPS agree
TENQ = {"Q1 2014": "0001035002-14-000036", "Q2 2014": "0001035002-14-000052", "Q3 2014": "0001035002-14-000059", "Q1 2015": "0001035002-15-000036",
        "Q2 2015": "0001035002-15-000055", "Q3 2015": "0001035002-15-000063", "Q1 2016": "0001035002-16-000087", "Q2 2016": "0001035002-16-000113",
        "Q3 2016": "0001035002-16-000123", "Q1 2017": "0001035002-17-000032", "Q2 2017": "0001035002-17-000044", "Q3 2017": "0001035002-17-000062"}
for q, acc in TENQ.items():
    P, pq = next(x for x in PRINTS if x["quarter"] == q), path("tenq", acc, "10-Q__*.rows.txt")
    n = 2 if q[1] == "1" else 4
    a = row(pq, r"Operating revenues", n)
    b = row(pq, r"Income (from continuing operations )?before income tax expense", n)
    e = row(pq, r"Earnings per common ?share (from ?continuing operations )?– assuming dilution", 2, only_n=True)
    r_ = P["raw"]
    if (e[0], e[1]) != (P["eps_q"], P["eps_q_prior"]):       # a 10-Q's statement of income gives four columns in one row
        e = row(pq, r"Earnings per common ?share (from ?continuing operations )?– assuming dilution", n, only_n=True)
    assert (a[0], a[1], b[0], b[1], e[0], e[1]) == (r_["rev_m"], r_["rev_prior_m"], r_["pretax_m"], r_["pretax_prior_m"], P["eps_q"], P["eps_q_prior"]), (q, a, b, e)
    low = text(pq).lower()
    assert "cloud" not in low and "streaming" not in low and not re.search(r"e-?commerce|electronic commerce", low), q
print("12 releases agree with their 10-Qs on revenue, pre-tax income and EPS")

# ══════════════════════════════════════════════════════════════════
# 4. The company's EPS range for a quarter before its release (text only, the UNP 2008 rule)
# ══════════════════════════════════════════════════════════════════
INTERIMS = [{"quarter": "Q2 2014", "published": pub("VL69"), "source": "VL69",
             "quote": sentence(PO["VL69"], r"the company expects to report income from continuing operations in the range of \$1\.10 to \$1\.25 per share for the second quarter of 2014\.")}]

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


LOG, ETH_, ARU, CDU, DIA, RET, BIO, MEX = ("logistics partnership", "ethanol", "Aruba refinery", "crude units at Corpus Christi and Houston", "Diamond Pipeline", "cash returned to stockholders",
                                           "cost of biofuel credits", "supply into Mexico")
matter(LOG, "Q4 2013", r"we successfully completed the initial public offering of common units in Valero Energy Partners LP\.")
matter("retained interest in CST Brands", "Q4 2013", r"\$448 million of net proceeds, including \$19 million in associated fees, from the disposition of the remaining interest in CST Brands\.")
matter("capital spending of 2014", "Q4 2013", r"Valero expects 2014 capital expenditures, including turnarounds and catalyst, to be approximately \$3 billion")
matter(ETH_, "Q1 2014", r"In March, we acquired an idled 110 million gallon per year ethanol 1 plant in Mount Vernon, Indiana, for \$34 million\.")
matter(ARU, "VL69", r"Valero also expects to report a loss from discontinued operations of \$63 million, or \$0\.12 per share, related primarily to a noncash charge associated with recognizing an asset retirement obligation for the Aruba refinery\.")
matter(ARU, "Q2 2014", r"For all periods shown in the accompanying tables, the results of operations reflect the Aruba refinery as discontinued operations\.")
matter(LOG, "Q2 2014", r"Valero announced the sale of certain logistics assets to Valero Energy Partners LP for \$154 million\.")
matter(ETH_, "Q3 2014", r"the start-up of Valero’s eleventh ethanol plant in Mount Vernon, Indiana in August 2014\.")
matter(CDU, "Q3 2014", r"The two crude topping units at our Corpus Christi and Houston refineries are progressing as planned")
matter(DIA, "Q3 2014", r"We secured the option to purchase a 50 percent interest in the announced Diamond Pipeline, which when completed, will connect our Memphis refinery to the crude oil hub at Cushing, Oklahoma\.")
matter(LOG, "Q4 2014", r"Valero is targeting an estimated \$1 billion of drop-down transactions to VLP in 2015\.")
matter(RET, "Q4 2014", r"Our goal in 2015 is to exceed 2014’s total payout ratio")
matter(LOG, "Q1 2015", r"Valero executed its second drop-down transaction to VLP on March 1 for \$671 million consisting of the Houston and St\. Charles Terminal Services Business\.")
matter("capital spending of 2015", "Q1 2015", r"Valero expects 2015 capital spending, including turnarounds and catalyst, to be \$2\.65 billion, as previously guided\.")
matter(RET, "Q2 2015", r"On July 13, Valero announced an incremental \$2\.5 billion share repurchase authorization\.")
matter(CDU, "Q2 2015", r"The construction of the two crude topping units at the Corpus Christi and Houston refineries is progressing as planned, with startup expected in the first quarter of 2016\.")
matter(LOG, "Q3 2015", r"Valero has completed a total of \$1\.14 billion of drop-down transactions to VLP in 2015, exceeding its \$1 billion goal for the year\.")
matter(CDU, "Q3 2015", r"The company expects the Corpus Christi and Houston crude units to be completed in the fourth quarter of 2015, and the first half of 2016, respectively\.")
matter(CDU, "Q4 2015", r"the company commissioned its new crude unit at the Corpus Christi refinery")
matter(DIA, "Q4 2015", r"Valero also acquired a 50 percent interest in the Diamond Pipeline that will connect Cushing, OK to Memphis, TN")
matter("alkylation unit at Houston", "Q4 2015", r"In January 2016, Valero’s Board of Directors approved the construction of a 13,000 barrel per day alkylation unit at the Houston refinery\.")
matter(RET, "Q4 2015", r"The company is targeting a payout ratio of 75 percent of net income in 2016\.")
matter(LOG, "Q1 2016", r"On April 1, a subsidiary of Valero completed a drop-down transaction to VLP consisting of the McKee Terminal Services Business for total consideration of \$240 million")
matter(CDU, "Q2 2016", r"Construction and startup of the \$400 million, 90,000 BPD crude unit at Houston was completed in June\.")
matter(BIO, "Q2 2016", r"Valero continues to expect such costs to be between \$750 million and \$850 million for 2016\.")
matter(ARU, "Q2 2016", r"an asset impairment loss of \$56 million associated with our long-lived assets in Aruba\.")
matter("Parkway Pipeline", "Q2 2016", r"Valero acquired the remaining 50 percent membership interest in Parkway Pipeline from a subsidiary of KMI, bringing Valero’s interest in the pipeline to 100 percent\.")
matter(ARU, "Q3 2016", r"an income tax benefit related to the disposition of the Aruba business of \$42 million")
matter(RET, "Q3 2016", r"in September, the Board of Directors approved an incremental \$2\.5 billion share repurchase authorization")
matter(LOG, "Q3 2016", r"the sale of the previously announced Meraux and Three Rivers Terminal Services Business to VLP\.")
matter(LOG, "Q4 2016", r"On January 18, VLP announced the acquisition of a 40 percent undivided interest in the Hewitt segment of Plains All American Pipeline, L\.P\.’s Red River pipeline\.")
matter(RET, "Q4 2016", r"The company is targeting a total payout ratio of at least 75 percent in 2017\.")
matter("a third segment", 2016, r"Effective January 1, 2017, we revised our reportable segments to align with certain changes in how our chief operating decision maker manages and allocates resources to our business and created a new reportable segment — VLP\.")
matter(BIO, "Q1 2017", r"Biofuel blending costs were \$146 million in the first quarter of 2017, which was \$15 million lower than the first quarter of 2016, mainly due to lower RINs prices\.")
matter(DIA, "Q2 2017", r"Before year-end, we expect to see the Wilmington cogeneration plant running and to have oil flowing through the Diamond Pipeline\.")
matter(BIO, "Q2 2017", r"Biofuel blending costs were \$255 million in the second quarter of 2017, which was \$82 million higher than the second quarter of 2016")
matter(MEX, "VL86", r"Long term agreements for terminals and rail to deliver gasoline, diesel, and jet fuel into central Mexico")
matter("Hurricane Harvey", "Q3 2017", r"Hurricane Harvey disrupted operations at five of our refineries during the quarter")
matter(MEX, "Q3 2017", r"the company announced the signing of long-term agreements with IEnova to use terminals to be constructed at the Port of Veracruz and near the cities of Puebla and Mexico City to import refined products into central Mexico beginning in late 2018\.")
matter(LOG, "Q3 2017", r"VLP announced the acquisition of the Port Arthur terminal assets and Parkway Pipeline LLC from Valero for \$508 million\.")
matter(RET, "Q3 2017", r"The company continues to target a total payout ratio between 40 and 50 percent of adjusted net cash provided by operating activities for 2017\.")
matter(BIO, "Q3 2017", r"Biofuel blending costs of \$230 million for the third quarter of 2017 were \$32 million higher than the third quarter of 2016")
MATTERS.sort(key=lambda m_: m_["published"])

# ══════════════════════════════════════════════════════════════════
# 6. History vintages
# ══════════════════════════════════════════════════════════════════
eps_of, rev_of, shares_of = g["eps_of"], g["rev_of"], g["shares_of"]
BIZ = {2013: r"Our 16 petroleum refineries are located in the United States \(U\.S\.\), Canada, the United Kingdom \(U\.K\.\), and Aruba\.",
       2014: r"Our 15 petroleum refineries are located in the United States \(U\.S\.\), Canada, and the United Kingdom \(U\.K\.\)\.",
       2016: r"We own 15 petroleum refineries located in the United States \(U\.S\.\), Canada, and the United Kingdom \(U\.K\.\) with a combined throughput capacity of approximately 3\.1 million barrels per day\."}
BIZ[2015] = BIZ[2014]
MK = r"We market branded and unbranded refined products on a wholesale basis in the U\.S\., Canada, the Caribbean, the U\.K\., and Ireland through an extensive bulk and rack marketing network and through approximately 7,\d00 outlets that carry our brand names\."
MK16 = r"We sell our refined petroleum products in both the wholesale rack and bulk markets, and approximately 7,400 outlets carry our brand names in the U\.S\., Canada, the U\.K\., and Ireland\."
ETH = r"We own 1[01] ethanol plants with a combined ethanol production capacity of about 1\.\d billion gallons per year\."
RATE = {2013: (0.25, "January 22, 2014"), 2014: (0.40, "January 23, 2015"), 2015: (0.60, "January 21, 2016"), 2016: (0.70, "January 26, 2017")}
CLIMATE = {2014: r"Governmental restrictions on greenhouse gas emissions – including so-called “cap-and-trade” programs targeted at reducing carbon dioxide emissions – could result in material increased compliance costs, additional operating restrictions or permitting delays for our business, and an increase in the cost of, and reduction in demand for, the products we produce",
           2015: r"Governmental regulations regarding GHG emissions–including so-called “cap-and-trade” programs targeted at reducing carbon dioxide emissions–and low carbon fuel standards could result in increased compliance costs, additional operating restrictions or permitting delays for our business, and an increase in the cost of, and reduction in demand for, the products we produce",
           2016: r"Governmental regulations regarding GHG emissions and low carbon fuel standards could result in increased compliance costs, additional operating restrictions or permitting delays for our business, and an increase in the cost of, and reduction in demand for, the products we produce"}
LOSS09 = G["LOSS09"][2012]
VINTAGES = []
for v in TENK:
    p, yrs = P10K[v], range(v - 9, v + 1)
    e, r, s = ({y: f_(y, v) for y in yrs} for f_ in (eps_of, rev_of, shares_of))
    gaap09 = e.pop(2009)
    assert gaap09 == (-0.50, K[2013]), gaap09     # still a loss in the latest filing that reports it, the FY2013 10-K; the later ones start in 2010
    pre3 = row(p, r"Income from continuing operations before income tax expense", 3, ST)
    tax = row(p, r"Income tax expense", 3, ST)[0]
    CF = r"^CONSOLIDATED STATEMENTS OF CASH FLOWS"
    ocf, cap, ta, bb, paid = (abs(row(p, lab, 3, CF)[0]) for lab in (r"Net cash provided by operating activities", r"Capital expenditures",
                              r"Deferred turnaround and catalyst costs", r"Purchase of common stock for treasury", r"Common stock dividends"))
    inc, pre = rev_of(v, v)[0], pre3[0]
    thr = row(p, r"Total throughput volumes", 3, nth=0)
    # the segment note: the columns in the order of its own header
    lines = [clean(l) for l in text(p).split("\n")]
    head = next(l for l in lines if re.match(r"Refining \| (Retail|Ethanol) \| .*Total", l))
    names = [c.strip() for c in head.split("|")]
    a, b = (dict(zip(names, row(p, r"Operating revenues from external ?customers", len(names), nth=i))) for i in (0, 1))
    assert a["Total"] == inc == sum(x for k, x in a.items() if k != "Total") and b["Total"] == REV[(v, v - 1)], (v, a, b, inc)
    q4 = next(x for x in PRINTS if x["quarter"] == f"Q4 {v}")["fy_actual"]        # the 10-K agrees with the Q4 release
    assert (q4["revenue_usd_b"], q4["diluted_shares_m"], q4["pretax_margin"], q4["tax_rate"]) == (inc / 1000, s[v][0], round(pre / inc * 100, 2), round(tax / pre, 4)), v
    low = text(p).lower()
    assert not re.search(r"cyclical|cloud|streaming|e-?commerce|electronic commerce|electric vehicle", low), v
    biz, mk, eth = sentence(p, BIZ[v]), sentence(p, MK16 if v == 2016 else MK), sentence(p, ETH)
    risk = sentence(p, r"Our financial results are affected by volatile refining margins, which are dependent upon factors beyond our control(, including the price of crude oil and the market price at which we can sell refined (petroleum )?products)?\.")
    hist = sentence(p, r"Historically, refining margins have been volatile, and we believe they will continue to be volatile")
    env = sentence(p, r"new environmental laws and regulations are continuously being enacted or proposed, such as those relating to (greenhouse gas|GHG) emissions and climate change")
    adj = "; ".join(f"{y} ${e[y][0]:.2f} ({ADJ_DOC[e[y][1]]})" for y in yrs if y in ADJ and y in e)
    gaap = [y for y in yrs if y not in ADJ and y in e]
    assert gaap == [2010, 2011, 2012], gaap
    held = {2013: "; as published, the 2005 figure still holds the Lima refinery, those of 2005 to 2007 the Delaware City refinery and every figure to 2008 the Paulsboro refinery",
            2014: "; as published, the 2005 figure still holds the Lima refinery, those of 2005 to 2007 the Delaware City refinery and every figure to 2008 the Paulsboro and Aruba refineries",
            2015: "; as published, the figures of 2006 and 2007 still hold the Delaware City refinery and every figure to 2008 the Paulsboro and Aruba refineries",
            2016: "; as published, the 2007 figure still holds the Delaware City refinery and those of 2007 and 2008 the Paulsboro and Aruba refineries"}[v]
    note = ("diluted EPS from continuing operations, each year from the latest filing that reports it; the company's own figure without its special items replaces it "
            f"where a filing publishes one for the whole year, on the share basis of that filing: {adj}{held}"
            f"; 2010 to 2012 are GAAP (no filing read gives another figure)" + ("" if v == 2013 else ", without the Aruba refinery, from the FY2014 10-K" if v == 2014 else ", without the Aruba refinery, from the latest 10-K that reports each")
            + "; 2013 holds four months of the retail business and each year before it the whole"
            + f"; 2009 is excluded: {LOSS09}")
    seg = [nm for nm in ("Refining", "Retail", "Ethanol") if a.get(nm) or b.get(nm)] if v == 2013 else ["Refining", "Ethanol"]
    gp = [[nm, a[nm] / 1000, pct(b[nm], a[nm])] for nm in seg]
    fl = f"FY{v % 100:02d}"
    rate, on = RATE[v]
    rx = rf"On {on}, our board of directors declared a quarterly cash dividend of \${rate:.2f} per common share".replace(f"{rate:.2f}", f"{rate:.2f}".replace(".", r"\."))
    VINTAGES.append({
        "published": pub(K[v]), "source": K[v],
        "sources": list(dict.fromkeys([K[v]] + sorted({x[1] for d_ in (e, r, s) for x in d_.values()} | {gaap09[1], "VL36"}, key=lambda t: -int(t[2:])))),
        "company": "Valero Energy Corporation", "exchange": "NYSE", "fy_label": fl,
        "why": (f"Valero: '{biz}'; '{mk}'; '{eth}' Its first risk factor: '{risk}' '{hist}'; and '{env}' (its own FY{v} 10-K): earnings that move with refining "
                "margins, by the company's own account"),
        "why_theme_tail": True,
        "theme_words": {"CLOUD": "cloud", "ECOMMERCE": "e-commerce", "STREAMING": "streaming"},
        **({"transition_quote": sentence(p, CLIMATE[v])} if v in CLIMATE else {}),
        **({"paris_quote": sentence(p, r"the U\.S\., Canada, and the U\.K\. participated in the United Nations Conference on Climate Change, which led to the creation of the Paris Agreement\.")} if v >= 2015 else {}),
        "fiscal_year_ends": {str(v): f"{v}-12-31"},
        "eps_normalized": {str(y): x[0] for y, x in e.items()}, "eps_sources": {str(y): x[1] for y, x in e.items()},
        "eps_published": {str(y): pub(x[1]) for y, x in e.items()}, "eps_excluded": {"2009": LOSS09},
        "revenue_usd_b": {str(y): round(x[0] / 1000, 4) for y, x in r.items()}, "revenue_sources": {str(y): x[1] for y, x in r.items()},
        "diluted_shares_m": {str(y): x[0] for y, x in s.items()}, "shares_sources": {str(y): x[1] for y, x in s.items()},
        "shares_published": {str(y): pub(x[1]) for y, x in s.items()},
        "pe_window_start": None, "margin_signal_name": "Pre-tax margin change",
        "prev_fy_pretax_margin": round(pre / inc * 100, 2),
        "prev_fy_pretax_margin_note": q4["pretax_margin_note"].replace(f"Q4 {v} release", f"FY{v} 10-K").replace("income before", "income from continuing operations before"),
        "prev_fy_sales_growth": pct(REV[(v, v - 1)], inc), "prev_fy_throughput_pct": pct(thr[1], thr[0]),
        "prev_fy_throughput_note": f"{thr[0]:,.0f} thousand barrels a day vs {thr[1]:,.0f}, FY{v} 10-K",
        "tax_rate": round(tax / pre, 4),
        "tax_note": f"{fl} effective rate: income tax expense {usd(tax)} / income from continuing operations before income tax expense {usd(pre)} (FY{v} 10-K)",
        "fcf_b": round((ocf - cap - ta) / 1000, 2), "fcf_label": fl,
        "fcf_note": f"operating cash flow ${ocf:,.0f}M less capital expenditures ${cap:,.0f}M and deferred turnaround and catalyst costs ${ta:,.0f}M",
        "cash_return_text": f"${bb:,.0f}M of common stock purchases and ${paid:,.0f}M of dividends paid in {fl}",
        "business_line": "Refining, Ethanol and VLP, the logistics partnership" if v == 2016 else "Refining and Ethanol", "normalization": note, "groups": gp,
        "groups_basis": f"{fl} operating revenues from external customers (FY{v} 10-K)" + (", four months of the retail business included" if v == 2013 else ", before the VLP segment of 2017" if v == 2016 else ""),
        "dividend_annual": round(rate * 4, 2), "dividend_note": f"'{sentence(p, rx)}' (FY{v} 10-K)"})

# ── dividends: each rate from the first filing read that states it ──
DIVIDENDS = []
for src, rate, rx in (("VL66", 0.25, r"Increased quarterly dividend from \$0\.05 per share in 2Q11 to \$0\.25 per share in 1Q14"),
                      ("Q2 2014", 0.275, r"increasing the regular quarterly cash dividend from \$0\.25 per share to \$0\.275 per share for the third quarter of 2014\."),
                      ("Q4 2014", 0.40, r"In January 2015, Valero announced a 45 percent increase in its quarterly common stock dividend from \$0\.275 per share to \$0\.40 per share\."),
                      ("Q3 2015", 0.50, r"a 25 percent increase in the regular quarterly cash dividend on common stock from \$0\.40 per share to \$0\.50 per share"),
                      ("Q4 2015", 0.60, r"On January 21, Valero announced a 20 percent increase in its quarterly common stock dividend from \$0\.50 per share to \$0\.60 per share"),
                      ("Q4 2016", 0.70, r"On January 26, the company announced a 17 percent increase in its quarterly common stock dividend from \$0\.60 per share to \$0\.70 per share")):
    sid, p, doc = (SID[src], PREL[src], f"{src} release") if src in PREL else (src, PO[src], "8-K of 2014-02-11")
    DIVIDENDS.append({"published": pub(sid), "source": sid, "quarterly": rate, "note": f"'{sentence(p, rx)}' ({doc})"})

# ══════════════════════════════════════════════════════════════════
# 7. The sheet: 2008-2013 unchanged, the new facts appended
# ══════════════════════════════════════════════════════════════════
F["_doc"] += (" 2014-2017 is appended by gen_vlo_2014.py: 'theme_words' names the words a 10-K does not contain, 'transition_quote' its words on climate rules, "
              "which the builder uses from ENERGY_TRANSITION's live date.")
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
with open(os.path.join(D, "checklist_vlo_2014.json"), "w", encoding="utf-8") as fh:
    json.dump(ck, fh, indent=1, ensure_ascii=False)
print(f"checklist: {sum(len(v) for v in ck.values())} strings in {len(ck)} files")
