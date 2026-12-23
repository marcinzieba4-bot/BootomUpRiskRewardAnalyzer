#!/usr/bin/env python3
"""
Extend retro/facts/VLO.json (Valero Energy Corporation, NYSE: VLO, CIK 1035002) with 2022-2026 from the filings' converted rows.

    python3 -I retro/generators/vlo/gen_vlo_2022.py VLO_DIR [--check]

VLO_DIR is the edgar.py download directory of gen_vlo.py, gen_vlo_2010.py, gen_vlo_2014.py and gen_vlo_2018.py (their docstrings list the
downloads) plus:
    python3 retro/tools/edgar.py fetch 1035002 VLO_DIR --from 2022-01-01 --to 2026-12-18 --forms 8-K 8-K/A 10-Q 10-K 10-K/A 10-Q/A
gen_vlo_2018.py is run in memory up to its output (it runs the three before it the same way), so every fact of 2008-2021 is read again from
its filing, and the result must be the committed 2008-2021 sheet byte for byte (OLD_SHA). The new facts are only appended to it, with the
same readers: each figure from its own labelled row, every rate computed, every quoted sentence asserted in its own filing,
VLO_DIR/checklist_vlo_2022.json written for retro/tools/verbatim.py. No filing accepted after 2026-12-18 is read. --check compares the
output with the committed sheet.
"""
import copy
import datetime as dt
import hashlib
import json
import os
import re

HERE = os.path.dirname(os.path.abspath(__file__))
OLD_SHA = "ba5fb99b779c5a7bec7b7378c206dc57c257e6f129c64358f485b7cd974a8b18"
START, END = "2021-12-31", "2026-12-18"
with open(os.path.join(HERE, "gen_vlo_2018.py"), encoding="utf-8") as _fh:
    _head = _fh.read().split("out = dump(F)\n")[0]
G = {"__file__": os.path.join(HERE, "gen_vlo_2018.py"), "__name__": "gen_vlo_2018"}
exec(compile(_head, G["__file__"], "exec"), G)
OLD, g, dump = G["F"], G["g"], G["dump"]
assert hashlib.sha256(dump(OLD).encode()).hexdigest() == OLD_SHA, "the 2008-2021 facts differ from the committed 2008-2021 sheet"
F = copy.deepcopy(OLD)
D, CHECK, OUT = g["D"], g["CHECK"], g["OUT"]
g["CHECKLIST"].clear()                            # the checklist of this range only (the earlier generators write their own)
path, text, norm, quote, cells, sentence, dated, pct, url = (g[k] for k in (
    "path", "text", "norm", "quote", "cells", "sentence", "dated", "pct", "url"))
REV, EPS, SH, ADJ, K, P10K, SEL, ADJ_DOC = (g[k] for k in ("REV", "EPS", "SH", "ADJ", "K", "P10K", "SEL", "ADJ_DOC"))
row, clean, MONTH, NEXT, usd = G["row"], G["clean"], G["MONTH"], g["NEXT"], G["usd"]

# ══════════════════════════════════════════════════════════════════
# 1. Sources
# ══════════════════════════════════════════════════════════════════
PRINT_SPEC = [("Q4 2021", "VL112", "0001035002-22-000003"), ("Q1 2022", "VL114", "0001035002-22-000021"), ("Q2 2022", "VL117", "0001035002-22-000043"),
              ("Q3 2022", "VL118", "0001035002-22-000047"), ("Q4 2022", "VL119", "0001035002-23-000010"), ("Q1 2023", "VL121", "0001035002-23-000052"),
              ("Q2 2023", "VL123", "0001035002-23-000101"), ("Q3 2023", "VL125", "0001035002-23-000108"), ("Q4 2023", "VL127", "0001035002-24-000004"),
              ("Q1 2024", "VL129", "0001035002-24-000020"), ("Q2 2024", "VL131", "0001035002-24-000050"), ("Q3 2024", "VL132", "0001035002-24-000054"),
              ("Q4 2024", "VL133", "0001035002-25-000002"), ("Q1 2025", "VL136", "0001035002-25-000016"), ("Q2 2025", "VL137", "0001035002-25-000060"),
              ("Q3 2025", "VL138", "0001628280-25-045978"), ("Q4 2025", "VL139", "0001628280-26-003974"), ("Q1 2026", "VL141", "0001628280-26-028602"),
              ("Q2 2026", "VL144", "0001628280-26-050822"), ("Q3 2026", "VL145", "0001628280-26-066795")]
TENK = {2021: ("VL113", "0001035002-22-000007"), 2022: ("VL120", "0001035002-23-000027"), 2023: ("VL128", "0001035002-24-000007"),
        2024: ("VL134", "0001035002-25-000005"), 2025: ("VL140", "0001628280-26-011499")}
# id: accession, folder, document, title, how a model names it, what it supports
OTHER = {"VL115": ("0001035002-22-000024", "tenq", "10-Q__*.rows.txt", "Valero 10-Q for Q1 2022", "10-Q for Q1 2022", "the war in Ukraine"),
         "VL116": ("0001193125-22-189546", "eightk", "8-K__*.rows.txt", "Valero share purchase authorization (8-K of 2022-07-07)", "8-K of 2022-07-07", "a new authorization to purchase shares"),
         "VL122": ("0001035002-23-000054", "tenq", "10-Q__*.rows.txt", "Valero 10-Q for Q1 2023", "10-Q for Q1 2023", "California's law on refiners' margins"),
         "VL124": ("0001193125-23-236169", "eightk", "8-K__*.rows.txt", "Valero share purchase authorization (8-K of 2023-09-15)", "8-K of 2023-09-15", "a further authorization to purchase shares"),
         "VL126": ("0001035002-23-000110", "tenq", "10-Q__*.rows.txt", "Valero 10-Q for Q3 2023", "10-Q for Q3 2023", "the carbon capture pipeline cancelled by its developer"),
         "VL130": ("0001193125-24-126374", "eightk", "EX-99.1__*.rows.txt", "Valero investor presentation (8-K of 2024-05-01, exhibit 99.01)", "8-K of 2024-05-01", "another carbon capture project"),
         "VL135": ("0001193125-25-082159", "eightk", "8-K__*.rows.txt", "Valero notice on the Benicia refinery (8-K of 2025-04-16)", "8-K of 2025-04-16", "the intent to cease refining at Benicia; the impairment of the California refineries"),
         "VL142": ("0001628280-26-028690", "tenq", "10-Q__*.rows.txt", "Valero 10-Q for Q1 2026", "10-Q for Q1 2026", "the fire at the Port Arthur refinery"),
         "VL143": ("0001628280-26-048495", "eightk", "8-K__*.rows.txt", "Valero share purchase authorization (8-K of 2026-07-16)", "8-K of 2026-07-16", "a further authorization to purchase shares"),
         "VL146": ("0001628280-26-068387", "eightk", "8-K__*.rows.txt", "Valero agreement for the former LyondellBasell Houston refinery (8-K of 2026-10-30)", "8-K of 2026-10-30", "the agreement to acquire the former refinery next to Houston")}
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
PO, PDOC = {}, {}
for sid, (acc, folder, pat, title, doc, sup) in OTHER.items():
    PO[sid], PDOC[sid] = path(folder, acc, pat), doc
    add(sid, acc, title, url(acc, PO[sid]), sup)
assert [SOURCES[f"VL{i}"]["published"] for i in range(112, 147)] == sorted(s["published"] for s in SOURCES.values())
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
for y in TENK:                                    # no 10-K from FY2021 on has five-year selected data: its income statement gives three years
    p, yrs = P10K[y], range(y, y - 3, -1)
    REV.update({(y, yy): x for yy, x in zip(yrs, row(p, REVL, 3, ST))})
    EPS.update({(y, yy): x for yy, x in zip(yrs, row(p, EPSL, 3, ST))})
    SH.update({(y, yy): x for yy, x in zip(yrs, row(p, r"Weighted-average common shares outstanding [–-] ?assuming dilution ?\(in millions\)", 3, ST))})
    assert not re.search(r"(?i)selected financial data\s*\n.*\|", text(p)), y
# each Q4 release gives the year and the year before it without the items it lists
_A = r"adjusted net income attributable to Valero stockholders was "
s21 = sentence(PREL["Q4 2021"], _A + r"\$1,152 million, or \$2\.81 per share, in 2021, compared to an adjusted net loss of \$1,265 million, or \$3\.12 per share, in 2020\.")
s22 = sentence(PREL["Q4 2022"], _A + r"\$11\.6 billion, or \$29\.16 per share, in 2022, compared to \$1\.2 billion, or \$2\.81 per share, in 2021\.")
s23 = sentence(PREL["Q4 2023"], _A + r"\$8\.8 billion, or \$24\.90 per share, in 2023, compared to \$11\.6 billion, or \$29\.16 per share, in 2022\.")
s24 = sentence(PREL["Q4 2024"], _A + r"\$2\.7 billion, or \$8\.48 per share, in 2024, compared to \$8\.9 billion, or \$24\.96 per share, in 2023\.")
s25 = sentence(PREL["Q4 2025"], _A + r"\$3\.3 billion, or \$10\.61 per share, in 2025, compared to \$2\.7 billion, or \$8\.48 per share, in 2024\.")
ADJL = r"Adjusted (earnings|earnings \(loss\)) per common ?share ?[–-] ?assuming dilution"
assert row(PREL["Q4 2021"], ADJL, 4) == [2.47, -1.06, 2.81, -3.12]
assert row(PREL["Q4 2022"], ADJL, 4) == [8.45, 2.41, 29.16, 2.81]
assert row(PREL["Q4 2023"], ADJL, 4) == [3.55, 8.45, 24.90, 29.16]
assert row(PREL["Q4 2024"], ADJL, 4) == [0.64, 3.57, 8.48, 24.96]
assert row(PREL["Q4 2025"], ADJL, 4) == [3.82, 0.64, 10.61, 8.48]
# the items behind each figure, in dollars a share for the year: the listed one-offs only, and they add up to the difference from GAAP
RC = r"^Reconciliation of earnings (\(loss\) )?per common share"
ITEMS = {2021: {r"Changes in estimated useful lives of two ethanol plants": 0.09, r"Gain on sale of MVP interest": -0.12, r"Diamond Pipeline asset impairment": 0.04,
                r"Loss on early redemption and retirement of debt": 0.37, r"Income tax expense related to changes in statutory tax rates": 0.16},
         2022: {r"Modification of RVO": -0.20, r"Gain on sale of ethanol plant": -0.05, r"Asset impairment loss": 0.12, r"Environmental reserve adjustment": 0.04,
                r"Pension settlement charge": 0.11, r"Loss \(gain\) on early redemption and retirement of debt": -0.03, r"Foreign withholding tax": 0.13},
         2023: {r"Gain on early retirement of debt": -0.02},
         2024: {r"Project liability adjustment": 0.07, r"Second-generation biofuel tax credit": -0.17},
         2025: {r"LIFO liquidation adjustment": 0.09, r"Employee retention and separation costs": 0.12, r"Asset impairment loss": 2.83}}
for y, items in ITEMS.items():
    got = {lab: row(PREL[f"Q4 {y}"], lab, 4, RC)[2] for lab in items}
    assert got == items, (y, got)
    gaap_, adj_ = EPS[(y, y)], row(PREL[f"Q4 {y}"], ADJL, 4)[2]
    assert abs(gaap_ + sum(items.values()) - adj_) < 0.011, (y, gaap_, adj_)
assert row(PREL["Q4 2024"], r"Second-generation biofuel tax credit", 4, RC)[3] == 0.06        # what moves 2023 from $24.90 to $24.96
ADJ[2021] = [(2.81, SID["Q4 2021"]), (2.81, SID["Q4 2022"])]
ADJ[2022] = [(29.16, SID["Q4 2022"]), (29.16, SID["Q4 2023"])]
ADJ[2023] = [(24.90, SID["Q4 2023"]), (24.96, SID["Q4 2024"])]
ADJ[2024] = [(8.48, SID["Q4 2024"]), (8.48, SID["Q4 2025"])]
ADJ[2025] = [(10.61, SID["Q4 2025"])]
ADJ_DOC.update({SID[f"Q4 {y}"]: f"Q4 {y} release" for y in range(2021, 2026)})
# 2020 stays a loss in every later filing that reports it
assert [EPS[(v, 2020)] for v in (2021, 2022)] == [-3.50, -3.50]
LOSS20 = G["LOSS20"]
for v in TENK:                                    # no 10-K of the range gives a year's per-share figure without its items
    assert not re.search(r"(?i)adjusted (diluted )?earnings (\(loss\) )?per (common )?share|excluding (all )?(the )?special items", text(P10K[v])), v

for v in TENK:                                    # and none has a price table
    assert not re.search(r"(?i)high and low sales prices", text(P10K[v])), v

# ══════════════════════════════════════════════════════════════════
# 3. Prints (the 2008-2021 encoding): each figure and its year-ago figure from the release's own tables
# ══════════════════════════════════════════════════════════════════
CAP = (r"Capital investments (in the \w+ quarter of 20\d\d totaled \$\d+ million|totaled \$\d+ million in the \w+ quarter of 20\d\d)"
       r"(, of which \$\d+ million was for (turnarounds and catalyst|sustaining the business, including costs for turnarounds, catalysts and regulatory compliance))?\.")
CALL = r"10 a\.m\. ET"
SHS = r" million was paid as dividends and \$[\d.,]+ (million|billion) was for the purchase of approximately"
LEADS = {   # the release's own words: the items it leaves out, its share purchases and dividends
    "Q4 2021": (r"fourth quarter 2021 " + _A + r"\$1,012 million, or \$2\.47 per share",
                r"Valero returned \$401 million to stockholders through dividends in the fourth quarter of 2021\."),
    "Q1 2022": (r"first quarter 2022 " + _A + r"\$944 million, or \$2\.31 per share",
                r"Valero returned \$545 million to stockholders, with \$401 million paid as dividends and \$144 million of stock buybacks\."),
    "Q2 2022": (_A + r"\$4\.6 billion, or \$11\.36 per share, for the second quarter of 2022",
                r"This transaction, combined with debt reduction and refinancing transactions completed in the second half of 2021 and the first quarter of 2022, have collectively reduced Valero’s debt by \$2\.3 billion\."),
    "Q3 2022": (_A + r"\$2\.8 billion, or \$7\.14 per share, for the third quarter of 2022",
                r"Valero further reduced its debt by \$1\.25 billion in September\."),
    "Q4 2022": (_A + r"\$3\.2 billion, or \$8\.45 per share, for the fourth quarter of 2022",
                r"Valero returned 45 percent of adjusted net cash provided by operating activities to stockholders in 2022\."),
    "Q1 2023": (_A + r"\$3\.1 billion, or \$8\.27 per share, for the first quarter of 2023",
                r"\$379" + SHS + r" 11\.0 million shares of common stock"),
    "Q2 2023": (None,
                r"\$367" + SHS + r""),
    "Q3 2023": (None,
                r"\$360" + SHS + r" 13 million shares of common stock"),
    "Q4 2023": (None,
                r"\$346" + SHS + r" 7\.5 million shares of common stock"),
    "Q1 2024": (_A + r"\$1\.3 billion, or \$3\.82 per share",
                r"\$356" + SHS + r" 6\.6 million shares of common stock"),
    "Q2 2024": (None,
                r"\$347" + SHS + r" 6\.6 million shares of common stock"),
    "Q3 2024": (None,
                r"\$342" + SHS + r" 3\.8 million shares of common stock"),
    "Q4 2024": (_A + r"\$207 million, or \$0\.64 per share, for the fourth quarter of 2024",
                r"\$339" + SHS + r" 2\.0 million shares of common stock"),
    "Q1 2025": (_A + r"\$282 million, or \$0\.89 per share, for the first quarter of 2025",
                r"\$356" + SHS + r" 2\.1 million shares of common stock"),
    "Q2 2025": (None,
                r"\$354" + SHS + r" 2\.6 million shares of common stock"),
    "Q3 2025": (_A + r"\$1\.1 billion, or \$3\.66 per share, for the third quarter of 2025",
                r"\$351" + SHS + r" 5\.7 million shares of common stock"),
    "Q4 2025": (_A + r"\$1\.2 billion, or \$3\.82 per share, for the fourth quarter of 2025",
                r"Valero stockholder cash returns totaled \$1\.4 billion in the fourth quarter of 2025, resulting in a payout ratio of 66 percent of adjusted net cash provided by operating activities\."),
    "Q1 2026": (None,
                r"Valero stockholder cash returns totaled \$938 million in the first quarter of 2026, resulting in a payout ratio of 59 percent of adjusted net cash provided by operating activities\."),
    "Q2 2026": (r"adjusted net income attributable to Valero stockholders for the second quarter of 2026 was \$3\.7 billion, or \$12\.54 per share",
                r"Valero stockholder cash returns totaled \$2\.6 billion in the second quarter of 2026, resulting in a payout ratio of 59 percent of adjusted net cash provided by operating activities\."),
    "Q3 2026": (r"adjusted net income attributable to Valero stockholders for the third quarter of 2026 was \$6\.8 billion, or \$23\.90 per share",
                r"Valero stockholder cash returns resulted in a payout ratio of 52 percent of adjusted net cash provided by operating activities\."),
}
INC = r"(?i)^STATEMENT OF INCOME DATA"
HI = r"^REFINING SEGMENT OPERATING HIGHLIGHTS\s*$"
TMB, OXB = r"Refining margin per barrel of ?throughput", r"(Adjusted )?operating expenses \(excluding depreciation and ?amortization expense reflected below\) per barrel of ?throughput"
PRINTS = []
for q, sid, acc in PRINT_SPEC:
    p, nq, fy = PREL[q], int(q[1]), int(q[3:])
    n = 2 if nq == 1 else 4
    rev, pre, tax = row(p, REVL, n, INC), row(p, PREL_, n, INC), row(p, TAXL, n, INC)
    eps = row(p, EPSL, n, INC)
    shs = row(p, r"Weighted-average common shares outstanding ?[–-] ?assuming dilution \(in millions\)", n, INC)
    thr, tm, ox = row(p, r"Total throughput volumes", n, HI), row(p, TMB, n, HI), row(p, OXB, n, [HI, r"^Refining margin per barrel of ?throughput"])
    cash = row(p, r"Cash and (temporary cash investments|cash equivalents) included in current assets", 2)
    debt = row(p, r"Total debt and finance lease obligations", 2)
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
         "cash_note": f"cash and {'cash equivalents'} ${cash[0]:,.0f}M, total debt and lease obligations ${debt[0]:,.0f}M",
         "capex_note": f"'{sentence(p, CAP)}'",
         "next_print": f"Q{nq % 4 + 1} {fy + (nq == 4)} print ({NEXT[nq]})",
         "cash_return_text": ("no total of dividends or share purchases in the release, which says of its debt that " if q in ("Q2 2022", "Q3 2022") else "") + f"'{sentence(p, buy_q)}' ({q} release)",
         "sales_b": rev[0] / 1000, "sales_pct": pct(rev[1], rev[0]), "pretax_margin": round(m, 2), "pretax_margin_bp": round((m - m0) * 100, 1),
         "throughput_pct": pct(thr[1], thr[0]), "tmargin_pct": pct(tm[1], tm[0]), "opex_pct": pct(ox[1], ox[0])}
    if nq == 4:
        fyl = f"FY{fy % 100:02d}"
        assert EPS[(fy, fy)] == eps[2], (fy, eps)
        e = ADJ[fy][0][0] if fy in ADJ else None
        g_ = f"against ${eps[2]:.2f} at GAAP"
        note = {2021: f"FY21 $2.81, the company's own figure without its special items ('{s21}'), {g_}",
                2022: f"FY22 $29.16, the company's own figure without its special items ('{s22}'), {g_}",
                2023: f"FY23 $24.90, the company's own figure without its special items ('{s23}'), {g_}",
                2024: f"FY24 $8.48, the company's own figure without its special items ('{s24}'), {g_}; 2023 is $24.96 from the same release, without a biofuel tax credit, in place of $24.90",
                2025: f"FY25 $10.61, the company's own figure without its special items ('{s25}'), {g_} with the impairment of the California refineries"}[fy]
        P["fy_actual"] = {
            "fy": fy, "fy_label": fyl, "eps_normalized": e, "revenue_usd_b": rev[2] / 1000, "diluted_shares_m": shs[2], "normalization_note": note,
            "pretax_margin": round(pre[2] / rev[2] * 100, 2),
            "pretax_margin_note": f"{fyl} income before income tax expense {usd(pre[2])} / operating revenues ${rev[2]:,.0f}M ({q} release)",
            "sales_growth": pct(rev[3], rev[2]), "throughput_pct": pct(thr[3], thr[2]),
            "throughput_note": f"{thr[2]:,.0f} thousand barrels a day vs {thr[3]:,.0f}, {q} release",
            "tax_rate": round(tax[2] / pre[2], 4),
            "tax_note": f"{fyl} effective rate: income tax expense {usd(tax[2])} / income before income tax expense {usd(pre[2])}"}
        if fy == 2024:
            P["fy_actual"]["restates"] = {"2023": 24.96}
    PRINTS.append(P)

# every release against its 10-Q: revenue, pre-tax income and EPS agree
TENQ = {"Q1 2022": "0001035002-22-000024", "Q2 2022": "0001035002-22-000044", "Q3 2022": "0001035002-22-000049", "Q1 2023": "0001035002-23-000054",
        "Q2 2023": "0001035002-23-000103", "Q3 2023": "0001035002-23-000110", "Q1 2024": "0001035002-24-000022", "Q2 2024": "0001035002-24-000051",
        "Q3 2024": "0001035002-24-000056", "Q1 2025": "0001035002-25-000017", "Q2 2025": "0001035002-25-000061", "Q3 2025": "0001628280-25-046072",
        "Q1 2026": "0001628280-26-028690", "Q2 2026": "0001628280-26-050937", "Q3 2026": "0001628280-26-067679"}
for q, acc in TENQ.items():
    P, pq = next(x for x in PRINTS if x["quarter"] == q), path("tenq", acc, "10-Q__*.rows.txt")
    n = 2 if q[1] == "1" else 4
    a, b, e = row(pq, REVL, n), row(pq, PREL_, n), row(pq, EPSL, n, only_n=True)
    r_ = P["raw"]
    assert (a[0], a[1], b[0], b[1], e[0], e[1]) == (r_["rev_m"], r_["rev_prior_m"], r_["pretax_m"], r_["pretax_prior_m"], P["eps_q"], P["eps_q_prior"]), (q, a, b, e)
    low = text(pq).lower()
    assert not re.search(r"streaming|e-?commerce|electronic commerce|electric vehicle|crypto|bitcoin|cloud|artificial intelligence|generative|obesity|glp-1", low), q
print("15 releases agree with their 10-Qs on revenue, pre-tax income and EPS")

# ══════════════════════════════════════════════════════════════════
# 4. No filing of the range gives a quarter's EPS before its release. The 8-K of 2025-04-16 sizes an impairment, not a quarter's earnings
# ══════════════════════════════════════════════════════════════════
INTERIMS = []
assert not re.search(r"per share", text(PO["VL135"]).replace("par value $0.01 per share", ""))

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
        doc = PDOC[src]
    MATTERS.append({"key": key, "published": pub(sid), "source": sid, "doc": doc, "quote": sentence(p, regex)})


RET, CPX, REN, SAF, COK, CCS, BEN, FCC, FIRE, UKR, CAL, HOU, SHR, IMP = (
    "cash returned to stockholders", "capital spending", "renewable diesel", "sustainable aviation fuel", "coker at Port Arthur", "carbon capture", "Benicia refinery",
    "St. Charles cracking unit", "fire at the Port Arthur refinery", "war in Ukraine", "California law on refiners' margins", "former refinery next to Houston",
    "share purchase authorization", "impairment of the California refineries")
matter(REN, "Q4 2021", r"The DGD project at Valero’s Port Arthur refinery \(DGD 3\), which is expected to have a renewable diesel production capacity of 470 million gallons per year, is progressing ahead of schedule and is now expected to commence operations in the first quarter of 2023")
matter(COK, "Q4 2021", r"The Port Arthur Coker project, which is expected to increase the refinery’s utilization rate and improve turnaround efficiency, is expected to be completed in the first half of 2023\.")
matter(CCS, "Q4 2021", r"BlackRock and Navigator’s large-scale carbon sequestration project is also progressing on schedule and is still expected to begin startup activities in late 2024\.")
matter(RET, "Q4 2021", r"Valero continues to target a long-term total payout ratio between 40 and 50 percent of adjusted net cash provided by operating activities\.")
matter(REN, "Q1 2022", r"is now expected to commence operations in the fourth quarter of 2022, versus the prior estimate of the first quarter of 2023\.")
matter(COK, "Q1 2022", r"The Port Arthur Coker project, which is expected to increase the refinery’s utilization rate and improve turnaround efficiency, is still expected to be completed in the first half of 2023\.")
matter(UKR, "VL115", r"In late February 2022, Russia began an invasion and military attack on Ukraine\.")
matter(SHR, "VL116", r"has approved a new share purchase authorization of up to \$2\.5 billion of its common stock, which replaces its previous purchase authorization announced on January 23, 2018\.")
matter(REN, "Q3 2022", r"The DGD project adjacent to the Port Arthur refinery \(DGD 3\), which is expected to have renewable diesel production capacity of 470 million gallons per year, is currently in the start-up process and is expected to be operational in November\.")
matter(REN, "Q4 2022", r"was commissioned and started up in the fourth quarter\. The project was completed under budget and ahead of the original schedule\.")
matter(COK, "Q4 2022", r"The Port Arthur Coker project is expected to be completed in the second quarter of 2023")
matter(CCS, "Q4 2022", r"BlackRock and Navigator’s carbon sequestration project is still expected to begin startup activities in late 2024\.")
matter(SHR, 2022, r"On February 23, 2023, our Board authorized our purchase of up to an additional \$2\.5 billion of our outstanding common stock with no expiration date")
matter(COK, "Q1 2023", r"The Port Arthur Coker project was completed in March and successfully commenced operations in April\.")
matter(SAF, "Q1 2023", r"In January, Valero’s DGD joint venture approved a SAF project at the DGD Port Arthur plant, which will give the plant the ability to upgrade approximately 50 percent of its current 470 million gallon annual renewable diesel production capacity to SAF\.")
matter(CAL, "VL122", r"The CEC has not yet undertaken rulemaking with respect to SBx 1-2, including the establishment of any max margin, the imposition of a financial penalty")
matter(COK, "Q2 2023", r"The Port Arthur Coker project, which successfully commenced operations in April, is operating well and at full capacity\.")
matter(SAF, "Q2 2023", r"The Sustainable Aviation Fuel \(SAF\) project at the DGD Port Arthur plant is expected to be completed in 2025 and is estimated to cost \$315 million, with half of that attributable to Valero\.")
matter(SHR, "VL124", r"authorized us to purchase shares of our outstanding common stock for a total cost of up to \$2\.5 billion with no expiration date, which is in addition to the amount remaining available for purchase under the \$2\.5 billion authorization that was approved by the Board on February 23, 2023\.")
matter(CCS, "VL126", r"In October 2023, Navigator announced that due to the unpredictable nature of the regulatory and government processes involved, particularly in South Dakota and Iowa, it has decided to cancel this project\.")
matter(SAF, "Q4 2023", r"The Sustainable Aviation Fuel \(SAF\) project at the DGD Port Arthur plant remains on schedule with completion expected in the first quarter of 2025")
matter(SAF, "Q1 2024", r"The SAF project at the DGD Port Arthur plant is progressing ahead of schedule and is now expected to be operational in the fourth quarter of 2024")
matter(CCS, "VL130", r"Connecting to Summit Carbon Solutions’ large-scale carbon capture and storage project")
matter(RET, "Q2 2024", r"Valero remains committed to a through-cycle minimum annual payout ratio of 40 to 50 percent\.")
matter(SAF, "Q3 2024", r"The SAF project at the DGD Port Arthur plant was successfully completed in October\.")
matter(FCC, "Q4 2024", r"Valero is progressing with an FCC Unit Optimization project at the St\. Charles Refinery that will enable the refinery to increase the yield of high value products\.")
matter(BEN, "VL135", r"has submitted notice to the California Energy Commission of its current intent to idle, restructure, or cease refining operations at Valero’s Benicia Refinery by the end of April 2026\.")
matter(IMP, "VL135", r"Valero recorded a combined pre-tax impairment charge of \$1\.1 billion for the Benicia and Wilmington refineries")
matter(BEN, "Q1 2025", r"In late March 2025, we approved a plan with respect to the operations at our Benicia Refinery and currently intend to cease refining operations by the end of April 2026\.")
matter(FCC, "Q1 2025", r"The project is estimated to cost \$230 million and is expected to be completed in 2026\.")
matter(FCC, "Q3 2025", r"The \$230 million project is expected to begin operations in the second half of 2026\.")
matter(FCC, "Q4 2025", r"This \$230 million project is still expected to begin operations in the second half of 2026\.")
matter(BEN, 2025, r"In March 2025, we approved a plan with respect to the operations at our Benicia Refinery and currently intend to idle the processing units and cease refining operations by the end of April 2026\.")
matter("remaining California operations", 2025, r"We continue to evaluate strategic alternatives for our remaining operations in California\.")
matter(FCC, "Q1 2026", r"This \$230 million project is expected to be completed and begin operations in the third quarter of 2026\.")
matter(FIRE, "VL142", r"On March 23, 2026, our Port Arthur Refinery experienced a fire in one of the refinery’s distillate hydrotreater units that prompted a full shut-down of the refinery\.")
matter(SHR, "VL143", r"the Board authorized Valero to purchase shares of its outstanding common stock for a total cost of up to \$5\.0 billion with no expiration date, which is in addition to the amount remaining under the February 2026 Program\.")
matter(BEN, "Q2 2026", r"In accordance with our plan, full idling of all processing units was completed in April 2026\.")
matter(FCC, "Q3 2026", r"During the third quarter, Valero completed the FCC Unit optimization project at the St\. Charles Refinery on schedule and within budget\.")
matter(HOU, "VL146", r"entered into a definitive agreement to acquire all the outstanding equity interests of LYB Houston Hub Holdings LLC \(“LYB Houston”\) from a subsidiary of LyondellBasell for a purchase price of \$320\.5 million, subject to closing adjustments\.")
MATTERS.sort(key=lambda m_: m_["published"])

# ══════════════════════════════════════════════════════════════════
# 6. History vintages
# ══════════════════════════════════════════════════════════════════
eps_of, rev_of, shares_of = g["eps_of"], g["rev_of"], g["shares_of"]
BIZ = r"Our 15 petroleum refineries are located in the U\.S\., Canada, and the U\.K\., and they have a combined feedstock throughput capacity of approximately 3\.2 million BPD\."
MK = r"Approximately 7,000 outlets carry our brand names\."
ETH = r"Our 12 ethanol plants are located in the Mid-Continent region of the U\.S\., and they have a combined ethanol production capacity of approximately 1\.[67] billion gallons per year\."
DGD = {2021: r"DGD, which owns a renewable diesel plant located in the Gulf Coast region of the U\.S\.", **{y: r"DGD owns two renewable diesel plants\." for y in range(2022, 2026)}}
_R = r"Our financial results are affected by volatile margins, which are dependent upon factors beyond our control, including "
RISK = {2021: _R + r"the price of crude oil, corn, and other feedstocks and the market price at which we can sell our products\.",
        **{y: _R + r"the price of feedstocks and the market price at which we can sell our products\." for y in (2022, 2023, 2024)},
        2025: _R + r"the prices we pay to acquire feedstocks and the market prices at which we can sell our products\."}
HIST = {2021: r"Historically, refining and ethanol margins have been volatile, and we believe they will continue to be volatile",
        **{y: r"Historically, product margins have been volatile, and we believe they will continue to be volatile" for y in range(2022, 2026)}}
RATE = {2021: (0.98, "January 20, 2022"), 2022: (1.02, "January 31, 2023"), 2023: (1.07, "January 18, 2024"), 2024: (1.13, "January 16, 2025"), 2025: (1.20, "January 22, 2026")}
_G = r"Many government authorities across the world have imposed, and may impose in the future, (laws, regulations, and policies|policies or regulations) designed to facilitate less petroleum-dependent modes of transportation \([^)]*\), which could reduce demand for our petroleum-based products and/or all liquid transportation fuels\."
CLIMATE = {2021: r"Many state, provincial, and national governments across the world have imposed, and may impose in the future, increases in fuel economy standards, low-carbon fuel standards, restrictions on vehicles using liquid fuel, and other policies or regulations \(such as tariffs, tax incentives, or subsidies\) aimed at steering the public towards less petroleum-dependent modes of transportation, which could reduce demand for our liquid fuels\.",
           2022: _G, 2023: _G, 2024: _G,
           2025: r"Certain government authorities across the world have, in recent years, imposed, announced, or considered various laws, regulations, policies, and actions designed to facilitate less petroleum-dependent modes of transportation, which could reduce demand for our petroleum-based products and/or all liquid transportation fuels\."}
# its words on the climate accord; the FY2025 10-K does not name it but says what the current administration changes
ACCORD = {2021: r"The Paris Agreement requires countries to review and “represent a progression” in their nationally determined contributions, which set emissions reduction goals every five years beginning in 2020\.",
          2022: r"Climate Change Conference in Paris resulted in the creation of the Paris Agreement, which requires countries to review and “represent a progression” in their nationally determined contributions",
          2023: r"there have been various international climate accords and multilateral agreements aimed at reducing GHG emissions, including the Kyoto Protocol in 2005, the Paris Agreement in 2015, and the United Nations Climate Summit in Dubai, United Arab Emirates \(COP 28\) in 2023, which, although not legally binding, have in certain instances resulted in, and are expected to continue to result in, additional government, regulatory, and private industry actions that are adverse to our industry\.",
          2024: r"While the current U\.S\. presidential administration has ordered the U\.S\. withdrawal from the 2015 Paris Agreement, and many international accords and multilateral agreements are not legally binding, they have in certain instances resulted in, and are expected to continue to result in, additional government and regulatory actions across the world that are adverse to our industry\.",
          2025: r"Under the current administration in the U\.S\., a number of legal, regulatory, and political actions have been taken or proposed that have resulted in, or may result in, many of these laws, regulations, policies, and actions being modified, rescinded, invalidated, revoked, or eliminated, and others have been delayed or relaxed across the world\."}
SENT = {2021: r"Investor and market sentiment towards climate change, fossil fuels, GHG emissions, environmental justice, and other ESG matters could adversely affect our business, cost of capital, and the price of our common stock and debt securities\.",
        2022: r"Sentiment towards climate change, fossil fuels, GHG emissions, environmental justice, and other ESG matters could adversely affect our business and cost of capital\."}
LENDERS = {y: r"we believe some parties have reduced or ceased lending to, investing in, or insuring fossil fuel companies\." for y in (2023, 2024)}
EVQ = {2021: r"A reduction in the demand for our products could result from a transition to alternative fuel vehicles by consumers, such as electric vehicles \(EVs\) and hybrid vehicles, whether as a result of technological or scientific advances, government mandates, or consumer or investor sentiment towards fossil fuels and GHG emissions\.",
       **{y: r"A reduction in the demand for our products could result from a transition by consumers to alternative fuel vehicles, such as electric vehicles \(EVs\) and hybrid vehicles, whether as a result of government mandates or incentives, industry developments, or consumer or investor sentiment towards fossil fuels and GHG emissions\." for y in (2022, 2023)},
       2024: r"A reduction in the demand for our products could result from events and trends such as increases in fuel efficiency, decreases in travel or fuel consumption levels, and a transition by consumers to alternative fuel vehicles, such as electric vehicles \(EVs\) and hybrid vehicles",
       2025: r"A reduction in the demand for our products could result from events and trends such as increases in fuel efficiency, decreases in travel or fuel consumption levels, and a transition by consumers to alternative fuel vehicles, such as electric vehicles and hybrid vehicles"}
# from the FY2023 10-K the words of three live themes stand together once, in a sentence on the electricity it buys
POWER = "names cloud storage, cryptocurrency mining and artificial intelligence once, together, as users of electricity that strain the grids its plants buy from"
OUTLET = r"These sites are independently owned and are supplied by us under multi-year contracts\."
CF = r"^CONSOLIDATED STATEMENTS OF CASH FLOWS\s*$"
VINTAGES = []
for v in TENK:
    p, yrs = P10K[v], range(v - 9, v + 1)
    e, r, s = ({y: f_(y, v) for y in yrs if not (f_ is eps_of and y == 2020)} for f_ in (eps_of, rev_of, shares_of))
    excluded, ex_src = {}, []
    assert (2020 in yrs) and (2020 not in e) and EPS[(min(v, 2022), 2020)] == -3.50      # a loss in the latest 10-K that reports it, and in the company's own figure
    excluded["2020"] = LOSS20
    ex_src.append("VL106")
    assert all(x[0] > 0 for x in e.values()), e
    pre3 = row(p, PREL_, 3, ST)
    tax = row(p, TAXL, 3, ST)[0]
    ocf = row(p, r"Net cash provided by operating activities", 3, CF)[0]
    spent = {"capital expenditures": [r"Capital expenditures \(excluding variable interest entities \(VIEs\)\)", r"Diamond Green Diesel Holdings LLC \(DGD\)", r"Other VIEs"],
             "deferred turnaround and catalyst costs": [r"Deferred turnaround and catalyst cost expenditures \(excluding VIEs\)", r"Deferred turnaround and catalyst cost expenditures of DGD"]}
    parts = {k: [-row(p, lab, 3, CF)[0] for lab in labs] for k, labs in spent.items()}
    cap, ta = (sum(x) for x in parts.values())
    said = {k: " + ".join(f"${x:,.0f}M" for x in xs) for k, xs in parts.items()}
    bb, paid = (abs(row(p, lab, 3, CF)[0]) for lab in (r"Purchases? of common stock for treasury", r"Common stock dividends?( payments)?"))
    inc, pre = rev_of(v, v)[0], pre3[0]
    thr = row(p, r"Throughput volumes \(thousand BPD\) \(see note \(\w\)\)", 3)[:2]
    # the segment note: the columns in the order of its own header
    lines = [clean(l) for l in text(p).split("\n")]
    head = next(l for l in lines if re.match(r"Refining \| (Ethanol|Renewable ?Diesel) \| .*Total", l))
    names = [re.sub(r"RenewableDiesel", "Renewable Diesel", c.strip()) for c in head.split("|")]
    a, b = (dict(zip(names, row(p, r"(Operating )?revenues from external ?customers", len(names), nth=i))) for i in (0, 1))
    assert a["Total"] == inc == sum(x for k, x in a.items() if k != "Total") and b["Total"] == REV[(v, v - 1)], (v, a, b, inc)
    q4 = next(x for x in PRINTS if x["quarter"] == f"Q4 {v}")["fy_actual"]        # the 10-K agrees with the Q4 release
    assert (q4["revenue_usd_b"], q4["diluted_shares_m"], q4["pretax_margin"], q4["tax_rate"]) == (inc / 1000, s[v][0], round(pre / inc * 100, 2), round(tax / pre, 4)), v
    low = text(p).lower()
    assert not re.search(r"cyclical|streaming|e-?commerce|electronic commerce|bitcoin|obesity|glp-1", low), v
    assert "electric vehicle" in low, v
    n_ = {w: low.count(w) for w in ("cloud", "crypto", "artificial intelligence")}
    assert set(n_.values()) == ({0} if v <= 2022 else {1}), (v, n_)
    if v >= 2023:
        sentence(p, r"technology use \(such as artificial intelligence( \(AI\))?, computer processing, cryptocurrency mining, and cloud storage")
    biz, mk, eth, risk, hist = (sentence(p, x) for x in (BIZ, MK, ETH, RISK[v], HIST[v]))
    dgd = sentence(p, DGD[v])
    env = sentence(p, r"(new environmental, health, and safety|new or revised) laws and regulations are continuously being enacted or proposed")
    adj = "; ".join(f"{y} ${e[y][0]:.2f} ({ADJ_DOC[e[y][1]]})" for y in yrs if y in ADJ and y in e)
    gaap = [y for y in yrs if y not in ADJ and y in e]
    assert gaap == ([2012] if v == 2021 else []), gaap
    note = ("diluted EPS from continuing operations, each year from the latest filing that reports it; the company's own figure without its special items replaces it "
            f"where a filing publishes one for the whole year, on the share basis of that filing: {adj}"
            + ("; 2012 is GAAP (no filing read gives another figure), without the Aruba refinery, from the latest 10-K that reports it" if gaap else "")
            + ("; 2013 holds four months of the retail business" + (" and 2012 the whole" if v == 2021 else "") if v <= 2022 else "")
            + "".join(f"; {y} is excluded: {w}" for y, w in excluded.items()))
    seg = ["Refining", "Ethanol", "Renewable Diesel"]
    assert all(a[k] == 0 for k in names if k not in seg + ["Total"]), (v, a)      # the bridge leaves nothing out
    gp = [[nm, a[nm] / 1000, pct(b[nm], a[nm])] for nm in seg]
    fl = f"FY{v % 100:02d}"
    rate, on = RATE[v]
    rx = rf"On {on}, our Board declared a quarterly cash dividend of \${rate:.2f} per common share".replace(f"{rate:.2f}", f"{rate:.2f}".replace(".", r"\."))
    VINTAGES.append({
        "published": pub(K[v]), "source": K[v],
        "sources": list(dict.fromkeys([K[v]] + sorted({x[1] for d_ in (e, r, s) for x in d_.values()} | set(ex_src), key=lambda t: -int(t[2:])))),
        "company": "Valero Energy Corporation", "exchange": "NYSE", "fy_label": fl,
        "why": (f"Valero: '{biz}'; '{mk}'; '{eth}{chr(39)}{'' if eth.endswith('.') else ';'} " + (f"'{dgd}' " if dgd else "")
                + f"Its first risk factor: '{risk}' '{hist}'; and '{env}' (its own FY{v} 10-K): earnings that move with refining margins, by the company's own account"),
        "why_theme_tail": True,
        "theme_words": {"CLOUD": "cloud", "ECOMMERCE": "e-commerce", "STREAMING": "streaming", "CRYPTO": "crypto", "GENAI": "artificial intelligence", "GLP1": "obesity"},
        **({"theme_mentions": {"CLOUD": POWER, "CRYPTO": POWER, "GENAI": POWER}} if v >= 2023 else {}),
        "transition_quote": sentence(p, CLIMATE[v]),
        "paris_quote": sentence(p, ACCORD[v]),
        **({"sentiment_quote": sentence(p, SENT[v])} if v in SENT else {}),
        **({"lenders_quote": sentence(p, LENDERS[v])} if v in LENDERS else {}),
        "outlet_quote": sentence(p, OUTLET), "ev_quote": sentence(p, EVQ[v]),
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
        "business_line": "Refining, Renewable Diesel and Ethanol",
        "normalization": note, "groups": gp,
        "groups_basis": f"{fl} operating revenues from external customers (FY{v} 10-K)",
        "dividend_annual": round(rate * 4, 2), "dividend_note": f"'{sentence(p, rx)}' (FY{v} 10-K)"})

# ── dividends: each rate from the first filing read that states it ──
DIVIDENDS = []
for src, rate, rx in (("Q4 2023", 1.07, r"On January 18, Valero announced an increase of its quarterly cash dividend on common stock from \$1\.02 per share to \$1\.07 per share\."),
                      ("Q4 2024", 1.13, r"On January 16, 2025, Valero announced an increase of its quarterly cash dividend on common stock from \$1\.07 per share to \$1\.13 per share"),
                      ("Q4 2025", 1.20, r"On January 22, 2026, Valero announced an increase of its quarterly cash dividend on common stock from \$1\.13 per share to \$1\.20 per share")):
    DIVIDENDS.append({"published": pub(SID[src]), "source": SID[src], "quarterly": rate, "note": f"'{sentence(PREL[src], rx)}' ({src} release)"})

# ══════════════════════════════════════════════════════════════════
# 7. The sheet: 2008-2021 unchanged, the new facts appended
# ══════════════════════════════════════════════════════════════════
F["_doc"] += (" 2022-2026 is appended by gen_vlo_2022.py: 'lenders_quote' is a 10-K's words on lenders and investors leaving fossil fuel companies, and from FY2025 'paris_quote' holds its words on "
              "what the U.S. administration changes, because that 10-K does not name the climate accord.")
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
with open(os.path.join(D, "checklist_vlo_2022.json"), "w", encoding="utf-8") as fh:
    json.dump(ck, fh, indent=1, ensure_ascii=False)
print(f"checklist: {sum(len(v) for v in ck.values())} strings in {len(ck)} files")
