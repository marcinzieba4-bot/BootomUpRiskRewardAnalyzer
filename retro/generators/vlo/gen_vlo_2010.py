#!/usr/bin/env python3
"""
Extend retro/facts/VLO.json (Valero Energy Corporation, NYSE: VLO, CIK 1035002) with 2010-2013 from the filings' converted rows.

    python3 -I retro/generators/vlo/gen_vlo_2010.py VLO_DIR [--check]

VLO_DIR is the edgar.py download directory of gen_vlo.py (its docstring lists the downloads) plus:
    python3 retro/tools/edgar.py fetch 1035002 VLO_DIR --from 2010-03-01 --to 2013-12-31 --forms 8-K 8-K/A 10-Q 10-K 10-K/A 10-Q/A
gen_vlo.py is run in memory up to its output, so every fact of 2008-2009 is read again from its filing, and the result must be the
committed 2008-2009 sheet byte for byte (OLD_SHA). The new facts are only appended to it, with the same readers: each figure from its
own labelled row, every rate computed, every quoted sentence asserted in its own filing, VLO_DIR/checklist_vlo_2010.json written for
retro/tools/verbatim.py. No filing accepted after 2013-12-31 is read. --check compares the output with the committed sheet.
"""
import copy
import datetime as dt
import hashlib
import json
import os
import re

HERE = os.path.dirname(os.path.abspath(__file__))
OLD_SHA = "10a7a203f5fef06f16e3181a893cdf2164ce8d4580f556c94284e64be678e743"
END = "2013-12-31"
with open(os.path.join(HERE, "gen_vlo.py"), encoding="utf-8") as _fh:
    _src = _fh.read()
_head, _tail = _src.split('out = json.dumps(FACTS, indent=1, ensure_ascii=False) + "\\n"')
g = {"__file__": os.path.join(HERE, "gen_vlo.py"), "__name__": "gen_vlo"}
exec(compile(_head, g["__file__"], "exec"), g)
OLD = g["FACTS"]
dump = lambda o: json.dumps(o, indent=1, ensure_ascii=False) + "\n"
assert hashlib.sha256(dump(OLD).encode()).hexdigest() == OLD_SHA, "the 2008-2009 facts differ from the committed 2008-2009 sheet"
F = copy.deepcopy(OLD)
D, CHECK, OUT = g["D"], g["CHECK"], g["OUT"]
g["CHECKLIST"].clear()                            # the checklist of this range only (gen_vlo.py writes its own)
path, text, norm, quote, cells, sentence, dated, pct, url = (g[k] for k in (
    "path", "text", "norm", "quote", "cells", "sentence", "dated", "pct", "url"))
REV, EPS, SH, ADJ, K, P10K, SEL, ADJ_DOC = (g[k] for k in ("REV", "EPS", "SH", "ADJ", "K", "P10K", "SEL", "ADJ_DOC"))
MONTH = {**g["MONTH"], 5: "May"}

# the converter leaves pieces of broken tags in the FY2010 10-K ('(415< /font>)', '&nb sp;'): they are dropped for reading, never from a quotation
clean = lambda l: re.sub(r"&nb ?sp;?", " ", re.sub(r"< ?/?\s?[a-z][^>|]*>", "", l))


def row(p, label, n, after=None, nth=0, only_n=False):
    """gen_vlo.py's row reader on cleaned lines: the numeric cells of the nth row whose label matches after the lines matching `after`
    (only_n: of those with n figures; a 10-Q's EPS note also has pro forma rows with one)."""
    lines = text(p).split("\n")
    lo = 0
    for a in ([after] if isinstance(after, str) else after or []):
        lo = next(i for i, l in enumerate(lines) if i >= lo and re.search(a, l)) + 1
    hits = [l for l in lines[lo:] if "|" in l and re.fullmatch(label + r"( \(\w\d?\))*", clean(l).split("|")[0].strip(), re.I)]
    if only_n:
        hits = [l for l in hits if len(cells(clean(l))) == n]
    v = cells(clean(hits[nth]))
    assert len(v) == n, (p, label, hits[nth], v)
    quote(p, hits[nth])
    return v


# ══════════════════════════════════════════════════════════════════
# 1. Sources
# ══════════════════════════════════════════════════════════════════
PRINT_SPEC = [("Q4 2009", "VL36", "0000950123-10-005522"), ("Q1 2010", "VL38", "0000950123-10-038558"), ("Q2 2010", "VL39", "0000950123-10-068355"),
              ("Q3 2010", "VL41", "0000950123-10-095919"), ("Q4 2010", "VL42", "0000950123-11-005402"), ("Q1 2011", "VL46", "0001035002-11-000021"),
              ("Q2 2011", "VL47", "0001035002-11-000054"), ("Q3 2011", "VL49", "0001035002-11-000060"), ("Q4 2011", "VL50", "0001035002-12-000003"),
              ("Q1 2012", "VL53", "0001035002-12-000019"), ("Q2 2012", "VL54", "0001035002-12-000046"), ("Q3 2012", "VL55", "0001035002-12-000055"),
              ("Q4 2012", "VL56", "0001035002-13-000002"), ("Q1 2013", "VL58", "0001035002-13-000020"), ("Q2 2013", "VL61", "0001035002-13-000057"),
              ("Q3 2013", "VL64", "0001035002-13-000062")]
TENK = {2009: ("VL37", "0000950123-10-018097"), 2010: ("VL43", "0001035002-11-000013"),
        2011: ("VL51", "0001035002-12-000008"), 2012: ("VL57", "0001035002-13-000008")}
OTHER = {"VL40": ("0000950123-10-089610", "eightk", "EX-99.01__*.rows.txt", "Valero investor presentation, 8-K of 2010-09-28 (exhibit 99.01)", "the agreed sale of the Paulsboro refinery"),
         "VL44": ("0000950123-11-021332", "eightk", "EX-99.01__*.rows.txt", "Valero interim update for Q1 2011 (8-K, exhibit 99.01)", "the company's EPS range for Q1 2011 before the release"),
         "VL45": ("0000950123-11-024463", "eightk", "EX-99.02__*.rows.txt", "Valero 8-K of 2011-03-11 (exhibit 99.02)", "the agreement to acquire the Pembroke refinery"),
         "VL48": ("0000950123-11-083090", "eightk", "EX-99.01__*.rows.txt", "Valero investor presentation, 8-K of 2011-09-07 (exhibit 99.01)", "the agreement to acquire the Meraux refinery"),
         "VL52": ("0001193125-12-129940", "eightk", "EX-99.01__*.rows.txt", "Valero investor presentation, 8-K of 2012-03-23 (exhibit 99.01)", "operations suspended at Aruba"),
         "VL59": ("0001193125-13-190133", "eightk", "8-K__*.rows.txt", "Valero 8-K of 2013-05-01", "the distribution of the retail business, its terms and its completion"),
         "VL60": ("0001193125-13-288271", "eightk", "EX-99.01__*.rows.txt", "Valero interim update for Q2 2013 (8-K, exhibit 99.01)", "the company's EPS range for Q2 2013 before the release"),
         "VL62": ("0001035002-13-000060", "tenq", "10-Q__*.rows.txt", "Valero Q2 2013 10-Q", "the quarterly dividend rate; the retail business not in discontinued operations"),
         "VL63": ("0001193125-13-379130", "eightk", "EX-99.01__*.rows.txt", "Valero investor presentation, 8-K of 2013-09-26 (exhibit 99.01)", "the registration statement of a logistics partnership")}
SOURCES = {}


def add(sid, acc, title, u, supports):
    p, filed = dated(acc)
    assert "2009-12-31" < p <= END, (sid, p)
    SOURCES[sid] = {"published": p, "title": title, "url": u, "filed": filed, "supports": supports}


PREL = {q: path("eightk", a, "EX-99*.rows.txt") for q, _, a in PRINT_SPEC}
for q, sid, a in PRINT_SPEC:
    add(sid, a, f"Valero {q} results (8-K, exhibit 99.01)", url(a, PREL[q]), f"{q} results, refining operating highlights, capital spending")
for y, (sid, a) in TENK.items():
    P10K[y], K[y] = path("tenk", a, "10-K__*.rows.txt"), sid
    add(sid, a, f"Valero FY{y} 10-K", url(a, P10K[y]), f"FY{y} history vintage: selected data, statements, operating highlights, segment note, risk factors")
PO = {}
for sid, (acc, sub, pat, title, sup) in OTHER.items():
    PO[sid] = path(sub, acc, pat)
    add(sid, acc, title, url(acc, PO[sid]), sup)
g["SOURCES"].update(SOURCES)                      # g's pub() and eps_of() read them
pub = g["pub"]
SID = {q: sid for q, sid, _ in PRINT_SPEC}

# ══════════════════════════════════════════════════════════════════
# 2. The annual figures of each new 10-K
# ══════════════════════════════════════════════════════════════════
for y, p in ((y, P10K[y]) for y in TENK):
    yrs = range(y, y - 5, -1)
    REV.update({(y, yy): x for yy, x in zip(yrs, row(p, r"Operating revenues", 5, SEL))})
    EPS.update({(y, yy): x for yy, x in zip(yrs, row(p, r"Earnings (\(loss\) )?per common ?share from continuing ?operations [-–] assuming dilution", 5, SEL))})
    SH.update({(y, yy): x for yy, x in zip(yrs, row(p, r"Weighted-average common shares outstanding [-–] ?assuming dilution \(in millions\)", 3))})
# the company's own full-year figures without its special items: the Q4 2009 release alone of the range gives them (2009 a loss, 2008 again, on
# continuing operations without the Delaware City refinery); no Q4 release or 10-K of 2010 to 2012 does
s09 = sentence(PREL["Q4 2009"], r"the company reported a loss from continuing operations, excluding special items, of \$55 million, or \$0\.10 per share\.")
s08 = sentence(PREL["Q4 2009"], r"This compares to full-year 2008 income from continuing operations, excluding special items, of \$2\.8 billion, or \$5\.35 per share\.")
e4 = row(PREL["Q4 2009"], r"Earnings \(Loss\) per Share Excluding Special Items", 4)
assert e4[2:] == [-0.10, 5.35], e4
ADJ[2008].append((5.35, SID["Q4 2009"]))
ADJ_DOC[SID["Q4 2009"]] = "Q4 2009 release, without the Delaware City refinery"
s10 = sentence(PREL["Q4 2010"], r"The fourth-quarter 2010 results included an after-tax gain of \$36 million, or \$0\.06 per share, on the sale of the company’s interest in the Cameron Highway Oil Pipeline Company and an after-tax loss of \$80 million, or \$0\.14 per share, from the mark-to-market impact of positions related to forward sales of refined products\.")
s10b = sentence(PREL["Q4 2010"], r"The full-year 2009 loss from continuing operations included an after-tax asset impairment loss of \$151 million, or \$0\.28 per share, for project cancellations\.")
s11 = sentence(PREL["Q4 2011"], r"The fourth quarter 2011 results included an after-tax benefit of approximately \$161 million, or \$0\.29 per share, from a year-end LIFO inventory decrement\.")
s12 = sentence(PREL["Q4 2012"], r"Included in the results were noncash asset impairment losses of \$983 million after taxes, or \$1\.77 per share, and severance expense of \$41 million after taxes, or \$0\.07 per share, mainly related to the shutdown and impairment of the Aruba refinery\.")
for q in ("Q4 2010", "Q4 2011", "Q4 2012"):       # no full-year figure without the items: the words the Q4 2009 release uses do not appear
    assert not re.search(r"(?i)excluding (all )?(the )?special items", text(PREL[q])), q

# ── the prices against the 10-Ks' price tables: every quarter's high and low of 2008 to 2012, as traded. The quarters of 2008 are intraday
# extremes; from 2009 the tables' figures are the highest and lowest closes, to the cent
_q = g["_q"]
CLOSE = {g["_day"](t): _q["close"][i] for i, t in enumerate(g["_c"]["timestamp"]) if _q["close"][i] is not None}
PX = {d: (hl if d < "2009-01-01" else (CLOSE[d], CLOSE[d])) for d, hl in g["PX"].items()}
DAYS, WORST = g["DAYS"], 0.0
for y in TENK:
    yy, seen = None, 0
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
            f_ = g["retro_tool"].split_factor(g["_c"], "2010-01-08")
            WORST, seen = max(WORST, abs(max(PX[d][0] for d in ds) * f_ / hi - 1), abs(min(PX[d][1] for d in ds) * f_ / lw - 1)), seen + 1
    assert seen == 8, (y, seen)
assert WORST < 0.0005, WORST
print(f"price tables of 2008-2012 against the price series: widest difference {WORST * 100:.2f}%")

# ══════════════════════════════════════════════════════════════════
# 3. Prints (the 2008-2009 encoding): each figure and its year-ago figure from the release's own tables
# ══════════════════════════════════════════════════════════════════
NEXT = g["NEXT"]
CAP = r"capital (spending|expenditures) (was|were) \$\d+ million, of which \$\d+ million was for (turnaround and catalyst expenditures|turnarounds and catalyst)( and \$34 million was for the retail segment)?\."
CALL = r"1[01](:00)? a\.m\. ET"
LEADS = {   # the release's own words: the items it names, its share purchases
    "Q4 2009": (r"today reported for the fourth quarter of 2009 a loss from continuing operations, excluding special items, of \$155 million, or \$0\.28 per share\.", None),
    "Q1 2010": (None, None), "Q2 2010": (None, None), "Q3 2010": (None, None),
    "Q4 2010": (re.escape(s10), None),
    "Q1 2011": (r"Included in the first quarter 2011 results was an after-tax loss of \$352 million, or \$0\.61 per share, on derivative contracts related to the forward sales of refined products\.", None),
    "Q2 2011": (None, None),
    "Q3 2011": (None, r"paid \$268 million to purchase Valero’s shares\."),
    "Q4 2011": (re.escape(s11), r"paid \$79 million to purchase Valero’s shares\."),
    "Q1 2012": (r"Included in the first quarter 2012 results was a non-cash asset impairment loss of \$605 million after taxes, or \$1\.09 per share, predominately related to the Aruba refinery\.",
                r"\$106 million to purchase 4\.5 million of Valero’s shares\."),
    "Q2 2012": (None, r"\$41 million to purchase 1\.8 million shares\."),
    "Q3 2012": (r"Included in the third quarter 2012 results was a noncash asset impairment loss of \$341 million after taxes, or \$0\.62 per share, and severance expense of \$41 million after taxes, or \$0\.07 per share, primarily related to the Aruba refinery\. Excluding these items, Valero reported net income attributable to Valero stockholders of \$1\.1 billion, or \$1\.90 per share\.", None),
    "Q4 2012": (r"Included in the fourth quarter 2012 results was a noncash asset impairment loss of \$37 million after taxes, or \$0\.06 per share\.",
                r"\$133 million to purchase the company’s shares\."),
    "Q1 2013": (r"Included in the first quarter 2012 results was a noncash asset impairment loss of \$605 million after taxes, or \$1\.09 per share, predominately related to the Aruba refinery\.",
                r"Valero paid \$304 million to purchase 6\.9 million shares of its common stock\."),
    "Q2 2013": (r"Included in the second quarter 2013 results were after-tax charges to general and administrative expenses of \$20 million, or \$0\.04 per share, and income tax expense of \$9 million, or \$0\.01 per share, related to the May 1 spinoff of CST Brands to Valero’s stockholders\.",
                r"\$255 million to purchase 6\.5 million shares of its common stock\."),
    "Q3 2013": (r"The third quarter 2012 results included a noncash asset impairment loss of \$341 million after taxes, or \$0\.62 per share, and severance expense of \$41 million after taxes, or \$0\.07 per share, primarily related to the Aruba refinery\.",
                r"\$29 million to purchase approximately 800,000 shares of its common stock\."),
}
INC = r"(?i)^STATEMENT OF INCOME DATA"
PRINTS = []
for q, sid, acc in PRINT_SPEC:
    p, nq, fy = PREL[q], int(q[1]), int(q[3:])
    n = 2 if nq == 1 else 4
    rev = row(p, r"Operating Revenues", n, INC)
    # the Q1 2010 release breaks two labels over two lines
    pre = row(p, r"Before Income Tax Expense \(Benefit\)" if q == "Q1 2010" else r"Income (\(Loss\) )?(from Continuing Operations )?Before Income Tax Expense( \(Benefit\))?", n, INC)
    tax = row(p, r"Income Tax Expense( \(Benefit\))?", n, INC)
    dil = r"(?i)^(Earnings|Loss)( \(Loss\))? per Common Share [—–-] Assuming Dilution"
    if fy < 2013:
        eps = row(p, r"Continuing Operations", n, [INC, dil])
    else:                                         # no discontinued operations in the table: one line
        eps = row(p, r"Earnings (\(loss\) )?per common share – assuming dilution", n, INC)
    shs = row(p, r"Assuming Dilution \(in millions\)" if q == "Q1 2010" else
              r"Weighted[ -]Average Common Shares Outstanding ?[-—–] ?Assuming Dilution \(in millions\)", n, INC)
    hi = r"(?i)^Operating Highlights"
    thr = row(p, r"Total Throughput Volumes", n, hi)
    tm = row(p, r"Throughput Margin per Barrel", n, hi)
    ox = row(p, r"(Refining )?Operating Expenses", n, [hi, r"(?i)^Throughput Margin per Barrel"])
    cash = row(p, r"Cash and Temporary Cash Investments( included in current assets)?", 2)
    debt = row(p, r"Total Debt", 2)
    us = "U.S. " if fy >= 2012 else ""
    reg = {}
    for r_ in (f"{us}Gulf Coast", f"{us}Mid-Continent", "Northeast" if (fy, nq) < (2011, 3) else "North Atlantic", f"{us}West Coast"):
        a = [r"(?i)^Refining Operating Highlights by Region", rf"^{re.escape(r_)}( \(\w+\))*:"]
        reg[r_] = (row(p, r"Throughput Volumes \((Mbbls|thousand barrels) per Day\)", n, a)[:2], row(p, r"Throughput Margin per Barrel", n, a)[:2])
    assert abs(sum(v[0][0] for v in reg.values()) - thr[0]) <= 2, (q, reg, thr)      # the four regions add up to the total
    pubd, filed = dated(acc)
    d = dt.date.fromisoformat(filed[:10])         # the release's own day; the exchange was closed on 2012-10-30 (the storm), so Q3 2012 counts from the 31st
    shut = "" if filed[:10] == pubd else f"; the exchange was closed, so it counts from {pubd}"
    assert bool(shut) == (q == "Q3 2012"), (q, filed, pubd)
    m, m0 = pre[0] / rev[0] * 100, pre[1] / rev[1] * 100
    item_q, buy_q = LEADS[q]
    call = f"call at {sentence(p, CALL)}" if re.search(CALL, text(p)) else "no call time in the release"
    y_end = {1: "03-31", 2: "06-30", 3: "09-30", 4: "12-31"}[nq]
    usd = lambda x: f"{'-' if x < 0 else ''}${abs(x):,.0f}M"
    excise = bool(re.search(r"(?i)includes excise taxes on sales by (Valero’s|our) U\.S\. retail system", norm(text(p))))
    assert excise == ((fy, nq) < (2013, 2)), (q, "the excise-tax line ends with the retail business")
    P = {"quarter": q, "fy": fy, "q": nq, "published": pubd, "source": sid, "release": f"{MONTH[d.month]} {d.day}",
         "release_time": f"{MONTH[d.month]} {d.day}; 8-K accepted {filed.split(' ', 1)[1]}; {call}{shut}",
         "period_end": f"{fy}-{y_end}",
         "raw": {"rev_m": rev[0], "rev_prior_m": rev[1], "pretax_m": pre[0], "pretax_prior_m": pre[1], "thr_kbd": thr[0], "thr_prior_kbd": thr[1],
                 "tm": tm[0], "tm_prior": tm[1], "opex": ox[0], "opex_prior": ox[1]},
         "sales_note": f"operating revenues ${rev[0]:,.0f}M vs ${rev[1]:,.0f}M" + (", U.S. retail excise taxes included" if excise else ""),
         "pretax_margin_note": f"income {'from continuing operations ' if fy < 2013 else ''}before income tax expense {usd(pre[0])} vs {usd(pre[1])}",
         "throughput_note": f"{thr[0]:,.0f} thousand barrels a day vs {thr[1]:,.0f}",
         "tmargin_note": f"${tm[0]:.2f} vs ${tm[1]:.2f}", "opex_note": f"${ox[0]:.2f} vs ${ox[1]:.2f}",
         "region_note": "; ".join(f"{k} {v[0][0]:,.0f} at ${v[1][0]:.2f} (${v[1][1]:.2f} a year earlier)" for k, v in reg.items()),
         "eps_q": eps[0], "eps_q_prior": eps[1],
         "eps_note": (f"the release names, among its items: '{sentence(p, item_q)}'" if item_q else ""),
         "diluted_shares_m": shs[0], "cash_b": round(cash[0] / 1000, 3), "debt_b": round(debt[0] / 1000, 3),
         "cash_note": f"cash and temporary cash investments ${cash[0]:,.0f}M, total debt ${debt[0]:,.0f}M",
         "capex_note": f"'{sentence(p, CAP)}'",
         "next_print": f"Q{nq % 4 + 1} {fy + (nq == 4)} print ({NEXT[nq]})",
         "cash_return_text": (f"'{sentence(p, buy_q)}' ({q} release)" if buy_q else f"no common stock purchase in the {q} release"),
         "sales_b": rev[0] / 1000, "sales_pct": pct(rev[1], rev[0]), "pretax_margin": round(m, 2), "pretax_margin_bp": round((m - m0) * 100, 1),
         "throughput_pct": pct(thr[1], thr[0]), "tmargin_pct": pct(tm[1], tm[0]), "opex_pct": pct(ox[1], ox[0])}
    if not buy_q:                                 # the release's narrative reports none
        assert not re.search(r"(?i)million (shares|to purchase|to repurchase)", norm(text(p)).split("STATEMENT OF INCOME DATA")[0].split("Statement of Income Data")[0]), q
    if nq == 4:
        fyl = f"FY{fy % 100:02d}"
        assert EPS[(fy, fy)] == eps[2], (fy, eps)
        if fy == 2009:
            e, note = None, (f"2008 is $5.35 from the Q4 2009 release, without the Delaware City refinery and without that year's special items ('{s08}'), in place of $5.42; "
                             f"{fyl} is excluded, a loss of $0.10 a share on the company's own figure and of $0.65 at GAAP ('{s09}'), so its days leave the P/E window")
        else:
            e = eps[2]
            note = f"{fyl} ${e:.2f} at GAAP: no filing gives the year without the items the release names ('{ {2010: s10, 2011: s11, 2012: s12}[fy] }')"
        P["fy_actual"] = {
            "fy": fy, "fy_label": fyl, "eps_normalized": e, "revenue_usd_b": rev[2] / 1000, "diluted_shares_m": shs[2], "normalization_note": note,
            "pretax_margin": round(pre[2] / rev[2] * 100, 2),
            "pretax_margin_note": f"{fyl} income from continuing operations before income tax expense {usd(pre[2])} / operating revenues ${rev[2]:,.0f}M ({q} release)"
                                  + (", after $1,014M of asset impairment losses" if fy == 2012 else ""),
            "sales_growth": pct(rev[3], rev[2]), "throughput_pct": pct(thr[3], thr[2]),
            "throughput_note": f"{thr[2]:,.0f} thousand barrels a day vs {thr[3]:,.0f}, {q} release",
            "tax_rate": round(tax[2] / pre[2], 4),
            "tax_note": f"{fyl} effective rate: income tax expense {usd(tax[2])} / income from continuing operations before income tax expense {usd(pre[2])}"}
        if fy == 2009:
            P["fy_actual"]["restates"] = {"2008": 5.35}
            P["fy_actual"]["excluded_note"] = "a loss, $0.10 a share, even on the company's own figure without special items; $0.65 at GAAP, Q4 2009 release"
        if fy == 2012:
            assert row(p, r"Asset impairment losses", 4, INC)[2] == 1014
    PRINTS.append(P)

# every release against its 10-Q: revenue, pre-tax income and EPS agree
for q, acc in (("Q1 2010", "0000950123-10-046222"), ("Q2 2010", "0000950123-10-073857"), ("Q3 2010", "0000950123-10-100154"),
               ("Q1 2011", "0001035002-11-000035"), ("Q2 2011", "0001035002-11-000057"), ("Q3 2011", "0001035002-11-000064"),
               ("Q1 2012", "0001035002-12-000032"), ("Q2 2012", "0001035002-12-000052"), ("Q3 2012", "0001035002-12-000059"),
               ("Q1 2013", "0001035002-13-000037"), ("Q2 2013", "0001035002-13-000060"), ("Q3 2013", "0001035002-13-000066")):
    P, pq = next(x for x in PRINTS if x["quarter"] == q), path("tenq", acc, "10-Q__*.rows.txt")
    n = 2 if q[1] == "1" else 4
    a = row(pq, r"Operating revenues", n)
    b = row(pq, r"Income (\(loss\) )?(from continuing operations )?before income tax expense( \(benefit\))?", n)
    e = row(pq, r"Earnings (\(loss\) )?per common ?share (from ?continuing operations )?– assuming dilution", 2, only_n=True)
    r_ = P["raw"]
    assert (a[0], a[1], b[0], b[1], e[0], e[1]) == (r_["rev_m"], r_["rev_prior_m"], r_["pretax_m"], r_["pretax_prior_m"], P["eps_q"], P["eps_q_prior"]), (q, a, b, e)
print("12 releases agree with their 10-Qs on revenue, pre-tax income and EPS")

# ══════════════════════════════════════════════════════════════════
# 4. The company's EPS ranges for a quarter before its release (text only, the UNP 2008 rule)
# ══════════════════════════════════════════════════════════════════
INTERIMS = [{"quarter": "Q1 2011", "published": pub("VL44"), "source": "VL44",
             "quote": sentence(PO["VL44"], r"the company expects to report earnings per share in the range of \$0\.15 to \$0\.30 for the first quarter of 2011\.")},
            {"quarter": "Q2 2013", "published": pub("VL60"), "source": "VL60",
             "quote": sentence(PO["VL60"], r"the company expects to report net income attributable to Valero stockholders in the range of \$0\.80 to \$0\.90 per share for the second quarter of 2013\.")}]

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


PAUL, SEP, LOG, REN = "Aruba and Paulsboro refineries", "separation of the retail business", "logistics partnership", "renewable diesel"
matter("Delaware City refinery", "Q4 2009", r"we announced last week that we are in advanced negotiations to sell our assets in Delaware City\.")
matter("Aruba refinery", "Q4 2009", r"we have agreed with the government on a framework for a new tax structure that has the potential to enhance Valero’s strategic alternatives for the refinery\.")
matter("dividend", "Q4 2009", r"we have cut our quarterly dividend to five cents per share")
matter("the year 2010, in words", "Q4 2009", r"assuming another year of low margins like in 2009, Valero should be profitable in 2010 because of the strategic actions we have taken to improve our competitive position")
matter("Delaware City refinery", "Q1 2010", r"the recent agreement to sell the terminal and shutdown refinery assets in Delaware City to PBF Energy Partners for \$220 million\.")
matter(PAUL, "Q1 2010", r"We continue to look for options for our Aruba and Paulsboro refineries\.")
matter("ethanol", "Q1 2010", r"we acquired three ethanol plants at values below replacement cost")
matter("the year 2010, in words", "Q1 2010", r"the strategic actions we have taken should make Valero profitable in 2010, even if we experience a low-margin environment similar to 2009\.")
matter("Delaware City refinery", "Q2 2010", r"In June, we closed on the sale of the Delaware City assets")
matter(PAUL, "VL40", r"Paulsboro refinery: announced sale to PBF for approximately \$360 million plus \$275 million for estimated value of working capital")
matter(PAUL, "Q4 2010", r"received \$877 million in proceeds from the sale of the Paulsboro refinery and the company’s interest in the Cameron Highway Oil Pipeline Company\.")
matter("Pembroke refinery", "VL45", r"it has agreed to acquire Chevron’s Pembroke refinery in Wales, U\.K\., as well as extensive marketing and logistics assets throughout the United Kingdom and Ireland, for \$730 million, excluding working capital\.")
matter(REN, "Q2 2011", r"Valero owns a 50 percent member interest in Diamond Green Diesel Holdings LLC \(DGD\)")
matter("Meraux refinery", "VL48", r"Valero agreed to acquire Murphy Oil Corporation's Meraux refinery in Louisiana and offsite logistics assets for \$325 million")
matter("Pembroke refinery", "Q3 2011", r"adding capacity from the August 1, 2011 acquisition of the Pembroke refinery")
matter("Meraux refinery", "Q3 2011", r"Valero acquired the Meraux refinery and related logistics assets on October 1 for \$586 million in cash")
matter("dividend", "Q3 2011", r"our Board of Directors tripled the quarterly dividend rate last week to 15 cents per share\.")
matter("Aruba refinery", "VL52", r"recently suspended operations at Aruba")
matter("Aruba refinery", "Q1 2012", r"In March 2012, we concluded our evaluation of strategic alternatives for our refinery in Aruba \(Aruba Refinery\) and announced that we would temporarily suspend the refinery’s operations by the end of March\.")
matter(SEP, "Q2 2012", r"its Board of Directors authorized company management to pursue a separation of Valero’s retail business from the remainder of Valero\.")
matter("Aruba refinery", "Q3 2012", r"we elected to reorganize the Aruba refinery into a crude oil and refined products terminal")
matter(SEP, "Q3 2012", r"we expect to complete the retail separation late in the first quarter or early in the second quarter of 2013\.")
matter(SEP, "Q4 2012", r"The separation is planned by way of a pro rata distribution of 80 percent of the outstanding shares of CST common stock to Valero stockholders\.")
matter(SEP, 2012, r"The separation is planned by way of a pro rata distribution of 80 percent of the outstanding shares of CST common stock to Valero stockholders\.")
matter(SEP, "Q1 2013", r"On May 1, Valero intends to distribute 80 percent of the outstanding shares of CST Brands common stock to Valero stockholders\.")
matter(LOG, "Q1 2013", r"we will evaluate a master limited partnership for our growing portfolio of logistics assets")
matter(REN, "Q1 2013", r"start-up of the new hydrocracker and Diamond Green Diesel project both planned by the end of June\.")
matter(SEP, "VL59", r"Valero completed the separation by way of a pro rata distribution of 80 percent of the outstanding common stock of CST Brands, Inc\. \(“CST Brands”\) to Valero’s stockholders\.")
matter(LOG, "Q2 2013", r"We are evaluating the formation of a master limited partnership for our logistics assets")
matter(REN, "Q2 2013", r"we started up the Diamond Green Diesel joint venture biofuels plant")
matter(LOG, "VL63", r"Valero Energy Partners LP \(VLP\) filed a registration statement on Form S-1 with the SEC on September 19, 2013 for logistics MLP")
matter(LOG, "Q3 2013", r"we filed a registration statement with the U\.S\. Securities and Exchange Commission for the proposed initial public offering of common units of Valero Energy Partners LP\.")
MATTERS.sort(key=lambda m_: m_["published"])

# ── the distribution of the retail business: not a split; Yahoo books it as one (1094:1000) on the first day without it ──
p = PO["VL59"]
sentence(p, r"On May 1, 2013, the Valero stockholders of record as of 5:00 p\.m\. Eastern Time on April 19, 2013 \(the “Record Date”\) received one share of CST Brands common stock for every nine shares of Valero common stock held as of the Record Date")
NODISC = sentence(PO["VL62"], r"the historical results of operations of our retail business have not been reported as discontinued operations in our statements of income\.")
DIST = {"published": pub("VL59"), "source": "VL59", "effective": "2013-05-02", "yahoo_factor": 1.094, "of": "the retail business",
        "business_line": "Refining and Ethanol",
        "why": "the retail business the 10-K describes was distributed on May 1, 2013 (8-K of that day), one CST Brands share for nine Valero shares"}

# ══════════════════════════════════════════════════════════════════
# 6. History vintages
# ══════════════════════════════════════════════════════════════════
eps_of, rev_of, shares_of = g["eps_of"], g["rev_of"], g["shares_of"]
BIZ = {2009: r"We own 15 refineries located in the United States, Canada, and Aruba\.", 2010: r"Our 14 petroleum refineries are located in the United States \(U\.S\.\), Canada, and Aruba\.",
       2011: r"Our 16 petroleum refineries are located in the United States \(U\.S\.\), Canada, the United Kingdom \(U\.K\.\), and Aruba\."}
BIZ[2012] = BIZ[2011]
MK = {2009: r"We also sell refined products through a network of about 5,800 retail and wholesale branded outlets in the United States, Canada, and Aruba\.",
      2010: r"We also sell refined products through a network of about 5,800 retail and wholesale branded outlets in the U\.S\., Canada, and Aruba\.",
      2011: r"we sell refined products through a network of about 6,800 retail and branded wholesale outlets in the U\.S\., Canada, the U\.K\., Aruba, and Ireland\.",
      2012: r"we sell refined products through a network of 1,880 company-owned and leased retail sites in the U\.S\. and Canada and 5,450 branded wholesale sites that we neither own nor operate in the U\.S\., Canada, the U\.K\., Aruba, and Ireland\."}
ETH = {2009: r"We own ten ethanol plants in the Midwest with a combined ethanol production capacity of about 1\.1 billion gallons per year\.",
       2010: r"We own 10 ethanol plants with a combined ethanol production capacity of about 1\.1 billion gallons per year\.",
       2011: r"We own 10 ethanol plants with a combined ethanol nameplate production capacity of about 1\.1 billion gallons per year\.", 2012: None}
ETH[2012] = ETH[2011]
RATE = {2009: (0.05, r"On January 26, 2010, our board of directors declared a quarterly cash dividend of \$0\.05 per common share"),
        2010: (0.05, r"On January 25, 2011, our board of directors declared a quarterly cash dividend of \$0\.05 per common share"),
        2011: (0.15, r"On January 24, 2012, our board of directors declared a quarterly cash dividend of \$0\.15 per common share"),
        2012: (0.20, r"On January 23, 2013, our board of directors declared a quarterly cash dividend of \$0\.20 per common share")}
LOSS09 = {2009: "a loss, $0.10 a share, even on the company's own figure without special items; $0.65 at GAAP, Q4 2009 release"}
LOSS09[2010] = LOSS09[2011] = LOSS09[2012] = ("a loss, $0.10 a share, even on the company's own figure without special items, Q4 2009 release; $0.50 at GAAP without the Paulsboro refinery, "
                                              "FY2010 10-K")
VINTAGES = []
for v in TENK:
    p, yrs = P10K[v], range(v - 9, v + 1)
    e, r, s = ({y: f_(y, v) for y in yrs} for f_ in (eps_of, rev_of, shares_of))
    gaap09 = e.pop(2009)
    assert gaap09[0] == (-0.65 if v == 2009 else -0.50), gaap09      # still a loss in the latest filing that reports it
    # the statement of income; in the FY2010 10-K, whose statement's heading the converter breaks, the income tax note
    ST = r"(?i)^NOTES TO CONSOLIDATED FINANCIAL STATEMENTS|^CONSOLIDATED STATEMENTS OF INCOME"
    pre3 = row(p, r"Income (\(loss\) )?from continuing operations before income tax expense( \(benefit\))?", 3, ST)
    tax = row(p, r"Income tax expense( \(benefit\))?", 3, ST)[0]
    CF = r"(?i)^CONSOLIDATED STATEMENTS OF CASH FLOWS"
    ocf, cap, ta, bb, paid = (abs(row(p, lab, 3, CF)[0]) for lab in (r"Net cash provided by operating activities", r"Capital expenditures",
                              r"Deferred turnaround and catalyst costs", r"Purchase of common stock for treasury", r"Common stock dividends"))
    inc, pre = rev_of(v, v)[0], pre3[0]
    thr = row(p, r"Total throughput volumes", 3, nth=0)
    a, b = (row(p, r"Operating revenues from external ?customers", 5, nth=i) for i in (0, 1))
    assert a[4] == inc == a[0] + a[1] + a[2] and b[4] == REV[(v, v - 1)], (v, a, b, inc)
    q4 = next(x for x in PRINTS if x["quarter"] == f"Q4 {v}")["fy_actual"]        # the 10-K agrees with the Q4 release
    assert (q4["revenue_usd_b"], q4["diluted_shares_m"], q4["pretax_margin"], q4["tax_rate"]) == (inc / 1000, s[v][0], round(pre / inc * 100, 2), round(tax / pre, 4)), v
    low = text(p).lower()
    assert "cyclical" not in low and "cloud" not in low, v
    biz, mk, eth = sentence(p, BIZ[v]), sentence(p, MK[v]), sentence(p, ETH[v])
    risk = sentence(p, r"Our financial results are affected by volatile refining margins( and global economic activity\.|, which are dependent upon factors beyond our control\.)")
    hist = sentence(p, r"Historically, refining margins have been volatile, and we believe they will continue to be volatile")
    env = sentence(p, r"new environmental laws and regulations are continuously being enacted or proposed, such as those relating to greenhouse gas emissions and climate change")
    adj = "; ".join(f"{y} ${e[y][0]:.2f} ({ADJ_DOC[e[y][1]]})" for y in yrs if y in ADJ and y in e)
    gaap = [y for y in yrs if y not in ADJ and y in e]
    first = [y for y in gaap if y < 2009]
    spans = ([f"{first[0]} to {first[-1]}" if len(first) > 1 else str(first[0])] if first else []) + [str(y) for y in gaap if y > 2009]
    spans = " and ".join([", ".join(spans[:-1]), spans[-1]]) if len(spans) > 1 else (spans or [""])[0]
    many = len(gaap) > 1
    held = "; as published, the 2005 figure still holds the Lima refinery, those of 2005 to 2007 the Delaware City refinery" + (" and every figure to 2008 the Paulsboro refinery" if v >= 2010 else "")
    note = ("diluted EPS from continuing operations, each year from the latest filing that reports it; the company's own figure without its special items replaces it "
            f"where a filing publishes one for the whole year, on the share basis of that filing: {adj}{held}"
            + (f"; {spans} {'are' if many else 'is'} GAAP (no filing read gives another figure)" if gaap else "")
            + f"; 2009 is excluded: {LOSS09[v]}")
    gp = [[nm, x / 1000, pct(y_, x) if y_ else None] for nm, x, y_ in zip(("Refining", "Retail", "Ethanol"), a, b)]
    fl = f"FY{v % 100:02d}"
    usd = lambda x: f"{'-' if x < 0 else ''}${abs(x):,.0f}M"
    rate, rx = RATE[v]
    VINTAGES.append({
        "published": pub(K[v]), "source": K[v],
        "sources": list(dict.fromkeys([K[v]] + sorted({x[1] for d_ in (e, r, s) for x in d_.values()} | {gaap09[1], SID["Q4 2009"]}, key=lambda t: -int(t[2:])))),
        "company": "Valero Energy Corporation", "exchange": "NYSE", "fy_label": fl,
        "why": (f"Valero: '{biz}'; '{mk}'; '{eth}' Its first risk factor: '{risk}' '{hist}'; and '{env}' (its own FY{v} 10-K): earnings that move with refining "
                "margins, by the company's own account; no disruption theme is live for a refiner, so the greenhouse-gas wording stays here"),
        "cloud_words": f"the FY{v} 10-K does not contain the word cloud",
        "fiscal_year_ends": {str(v): f"{v}-12-31"},
        "eps_normalized": {str(y): x[0] for y, x in e.items()}, "eps_sources": {str(y): x[1] for y, x in e.items()},
        "eps_published": {str(y): pub(x[1]) for y, x in e.items()}, "eps_excluded": {"2009": LOSS09[v]},
        "revenue_usd_b": {str(y): round(x[0] / 1000, 4) for y, x in r.items()}, "revenue_sources": {str(y): x[1] for y, x in r.items()},
        "diluted_shares_m": {str(y): x[0] for y, x in s.items()}, "shares_sources": {str(y): x[1] for y, x in s.items()},
        "shares_published": {str(y): pub(x[1]) for y, x in s.items()},
        "pe_window_start": None, "margin_signal_name": "Pre-tax margin change",
        "prev_fy_pretax_margin": round(pre / inc * 100, 2),
        "prev_fy_pretax_margin_note": f"{fl} income from continuing operations before income tax expense {usd(pre)} / operating revenues ${inc:,.0f}M (FY{v} 10-K)"
                                      + (", after $1,014M of asset impairment losses" if v == 2012 else ""),
        "prev_fy_sales_growth": pct(REV[(v, v - 1)], inc), "prev_fy_throughput_pct": pct(thr[1], thr[0]),
        "prev_fy_throughput_note": f"{thr[0]:,.0f} thousand barrels a day vs {thr[1]:,.0f}, FY{v} 10-K",
        "tax_rate": round(tax / pre, 4),
        "tax_note": f"{fl} effective rate: income tax expense {usd(tax)} / income from continuing operations before income tax expense {usd(pre)} (FY{v} 10-K)",
        "fcf_b": round((ocf - cap - ta) / 1000, 2), "fcf_label": fl,
        "fcf_note": f"operating cash flow ${ocf:,.0f}M less capital expenditures ${cap:,.0f}M and deferred turnaround and catalyst costs ${ta:,.0f}M",
        "cash_return_text": f"${bb:,.0f}M of common stock purchases and ${paid:,.0f}M of dividends paid in {fl}",
        "business_line": "Refining, Retail and Ethanol", "normalization": note, "groups": gp,
        "groups_basis": f"{fl} operating revenues from external customers (FY{v} 10-K)",
        "dividend_annual": round(rate * 4, 2), "dividend_note": f"'{sentence(p, rx)}' (FY{v} 10-K)"})

# ── dividends: each rate from the first filing read that states it ──
DIVIDENDS = []
for src, rate, rx in (("Q4 2009", 0.05, r"we have cut our quarterly dividend to five cents per share"),
                      ("Q3 2011", 0.15, r"our Board of Directors tripled the quarterly dividend rate last week to 15 cents per share\."),
                      ("Q2 2012", 0.175, r"last week our Board of Directors increased our quarterly dividend from \$0\.15 per share to \$0\.175 per share"),
                      ("Q4 2012", 0.20, r"last week, our Board of Directors approved a 14 percent increase in our quarterly dividend to make it 20 cents per share\."),
                      ("VL62", 0.225, r"On July 25, 2013, our board of directors declared a quarterly cash dividend of \$0\.225 per common share")):
    sid, p, doc = (SID[src], PREL[src], f"{src} release") if src in PREL else (src, PO[src], "Q2 2013 10-Q")
    DIVIDENDS.append({"published": pub(sid), "source": sid, "quarterly": rate, "note": f"'{sentence(p, rx)}' ({doc})"})

# ══════════════════════════════════════════════════════════════════
# 7. The sheet: 2008-2009 unchanged, the new facts appended
# ══════════════════════════════════════════════════════════════════
F["_doc"] += (" 2010-2013 is appended by gen_vlo_2010.py: 'eps_excluded' names a year left out of the EPS history (2009) and 'distributions' the business "
              "handed to stockholders, whose Yahoo factor the builder undoes.")
F["sources"].update(dict(sorted(SOURCES.items(), key=lambda kv: int(kv[0][2:]))))
F["history_vintages"] += VINTAGES
F["prints"] += PRINTS
F["interim_updates"] += INTERIMS
F["company_matters"] += MATTERS
F["dividends"] += DIVIDENDS
F["distributions"] = [DIST]
for k, x in OLD.items():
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
if CHECK:
    with open(OUT, encoding="utf-8") as fh:
        assert fh.read() == out, "the generated fact sheet differs from the committed one"
    print("VLO.json matches")
else:
    with open(OUT, "w", encoding="utf-8") as fh:
        fh.write(out)
    print(f"wrote {OUT}: {len(F['prints'])} prints, {len(F['history_vintages'])} vintages, {len(F['sources'])} sources")
ck = {p: sorted(set(v)) for p, v in g["CHECKLIST"].items() if v}
with open(os.path.join(D, "checklist_vlo_2010.json"), "w", encoding="utf-8") as fh:
    json.dump(ck, fh, indent=1, ensure_ascii=False)
print(f"checklist: {sum(len(v) for v in ck.values())} strings in {len(ck)} files")
