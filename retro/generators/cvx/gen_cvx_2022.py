#!/usr/bin/env python3
"""
Extend retro/facts/CVX.json (Chevron Corporation, NYSE: CVX, CIK 93410) with 2022-2026 from the filings' converted rows.

    python3 -I retro/generators/cvx/gen_cvx_2022.py CVX_DIR [--check]

CVX_DIR is the edgar.py download directory of the older generators (their docstrings list the downloads) plus:
    python3 retro/tools/edgar.py fetch 93410 CVX_DIR --from 2022-01-01 --to 2026-12-18 --forms 8-K 8-K/A 10-Q 10-K 10-K/A
gen_cvx_2018.py is run in memory up to its output (it runs the three older ones the same way), so every fact of 2008-2021 is read again from
its filing, and the result must be the committed 2008-2021 sheet byte for byte (OLD_SHA). The new facts are only appended to it, with the
same readers: each figure from its own labelled row, every rate computed, every quoted sentence asserted in its own filing,
CVX_DIR/checklist_cvx_2022.json written for retro/tools/verbatim.py. No filing accepted after 2026-12-18 is read. --check compares the
output with the committed sheet, and CVX_DIR/CVX_2021.json is written with the 2008-2021 sheet either way.
"""
import copy
import functools
import hashlib
import json
import os
import re

HERE = os.path.dirname(os.path.abspath(__file__))
OLD_SHA = "770573d7229169eccfbd8bc50a7a3d0567352e8ac2ded0d623875c65e5cdd7e9"
END = "2026-12-18"
_p = os.path.join(HERE, "gen_cvx_2018.py")
with open(_p, encoding="utf-8") as _fh:
    _head, _tail = _fh.read().split("out = dump(F)\n")
o = {"__file__": _p, "__name__": "gen_cvx_2018"}
exec(compile(_head, _p, "exec"), o)
OLD, g, dump = o["F"], o["g"], o["dump"]
assert hashlib.sha256(dump(OLD).encode()).hexdigest() == OLD_SHA, "the 2008-2021 facts differ from the committed 2008-2021 sheet"
F = copy.deepcopy(OLD)
D, CHECK, OUT = g["D"], g["CHECK"], g["OUT"]
g["norm"] = functools.lru_cache(maxsize=None)(g["norm"])     # the same text is searched many times
g["CHECKLIST"].clear()                            # the checklist of this range only (the earlier generators write their own)
path, text, norm, quote, row, cells, dated, pct, url = (g[k] for k in ("path", "text", "norm", "quote", "row", "cells", "dated", "pct", "url"))
FIVE, EPS, SH, K, P10K, NEXT, MONTH = (g[k] for k in ("FIVE", "EPS", "SH", "K", "P10K", "NEXT", "MONTH"))
MONTH = {**MONTH, 4: "Apr", 5: "May", 8: "Aug", 9: "Sep"}


def part(p, rx):
    """The words of file p that match rx exactly, quoted."""
    m = re.search(rx, norm(text(p)))
    assert m, (p, rx)
    return quote(p, m.group(0))


def rown(p, label, n, sign=0, nth=0):
    """The nth row of file p with this label and exactly n numeric cells (sign -1 or 1: whose first cell has that sign), quoted. The 10-Ks from FY2021 on have
    no five-year summary, so the three years of the statements are read, and the quarterly tables' rows have eight cells."""
    hits = [l for l in text(p).split("\n") if "|" in l and re.fullmatch(label, l.split("|")[0].strip(), re.I) and len(cells(l)) == n
            and (not sign or cells(l)[0] * sign > 0)]
    quote(p, hits[nth])
    return cells(hits[nth])


usd = lambda x: f"{'-' if x < 0 else ''}${abs(x):,.0f}M"
eps2 = lambda x: f"{'-' if x < 0 else ''}${abs(x):.2f}"

# ══════════════════════════════════════════════════════════════════
# 1. Sources
# ══════════════════════════════════════════════════════════════════
A = lambda s: f"0000093410-{s}"
PRINT_SPEC = [("Q4 2021", "CV136", A("22-000004")), ("Q1 2022", "CV139", A("22-000023")), ("Q2 2022", "CV141", A("22-000062")),
              ("Q3 2022", "CV142", A("22-000072")), ("Q4 2022", "CV143", A("23-000003")), ("Q1 2023", "CV145", A("23-000063")),
              ("Q2 2023", "CV147", A("23-000076")), ("Q3 2023", "CV150", A("23-000085")), ("Q4 2023", "CV154", A("24-000006")),
              ("Q1 2024", "CV156", A("24-000017")), ("Q2 2024", "CV158", A("24-000035")), ("Q3 2024", "CV162", A("24-000055")),
              ("Q4 2024", "CV163", A("25-000004")), ("Q1 2025", "CV166", A("25-000016")), ("Q2 2025", "CV169", A("25-000058")),
              ("Q3 2025", "CV172", A("25-000103")), ("Q4 2025", "CV174", A("26-000019")), ("Q1 2026", "CV177", A("26-000110")),
              ("Q2 2026", "CV179", A("26-000162")), ("Q3 2026", "CV181", A("26-000196"))]
TENK = {2021: ("CV137", A("22-000019")), 2022: ("CV144", A("23-000009")), 2023: ("CV155", A("24-000013")), 2024: ("CV164", A("25-000009")),
        2025: ("CV175", A("26-000078"))}
TENQ = {"Q3 2023": ("CV151", A("23-000088"), "the shares issued for PDC Energy"),
        "Q1 2025": ("CV167", A("25-000019"), "the wind-down of activities in Venezuela"),
        "Q2 2025": ("CV170", A("25-000062"), "the shares issued for Hess; the presence in Venezuela"),
        "Q3 2025": ("CV173", A("25-000108"), "no further guidance on lower carbon capital spend"),
        "Q1 2026": ("CV178", A("26-000113"), "the conflict in the Middle East")}
# the 8-Ks other than earnings releases: (id, accession, document pattern, title, what it supports)
B = lambda s: f"0000950142-{s}"
X1, F8 = "EX-99.1__*.rows.txt", "8-K__*.rows.txt"
OTHER = {"reg": ("CV138", B("22-000839"), X1, "Chevron news release of 2022-02-28 on Renewable Energy Group (8-K, exhibit 99.1)", "the agreement to acquire Renewable Energy Group"),
         "reg_done": ("CV140", B("22-001875"), X1, "Chevron news release of 2022-06-13 on Renewable Energy Group (8-K, exhibit 99.1)", "the acquisition of Renewable Energy Group completed"),
         "pdc": ("CV146", B("23-001491"), X1, "Chevron news release of 2023-05-22 on PDC Energy (8-K, exhibit 99.1)", "the agreement to acquire PDC Energy"),
         "pdc_done": ("CV148", "0001193125-23-204557", X1, "Chevron news release of 2023-08-07 on PDC Energy (8-K, exhibit 99.1)", "the acquisition of PDC Energy completed"),
         "hess": ("CV149", B("23-002657"), X1, "Chevron news release of 2023-10-23 on Hess (8-K, exhibit 99.1)", "the agreement to acquire Hess"),
         "hess_ftc": ("CV152", B("23-002919"), F8, "Chevron 8-K of 2023-12-08 (item 8.01)", "the Federal Trade Commission's second request on the Hess merger"),
         "q4_23": ("CV153", A("24-000002"), F8, "Chevron 8-K of 2024-01-02 (item 2.02)", "the charges expected in Q4 2023"),
         "hess_arb": ("CV157", B("24-002067"), F8, "Chevron 8-K of 2024-07-31 (item 8.01)", "the arbitration hearing on the Stabroek right of first refusal"),
         "hq": ("CV159", A("24-000037"), X1, "Chevron news release of 2024-08-02 on its headquarters (8-K, exhibit 99.1)", "the move of the headquarters to Houston"),
         "hess_cons": ("CV160", B("24-002464"), F8, "Chevron 8-K of 2024-09-30 (item 8.01)", "the Federal Trade Commission's review of the Hess merger completed"),
         "canada": ("CV161", A("24-000052"), X1, "Chevron news release of 2024-10-07 on its Canadian assets (8-K, exhibit 99.1)", "the agreement to sell the Athabasca and Duvernay interests"),
         "hess_shares": ("CV165", B("25-000756"), F8, "Chevron 8-K of 2025-03-17 (item 8.01)", "the Hess shares bought in the open market"),
         "hess_done": ("CV168", B("25-001949"), X1, "Chevron news release of 2025-07-18 on Hess (8-K, exhibit 99.1)", "the acquisition of Hess completed"),
         "q3_25": ("CV171", A("25-000098"), F8, "Chevron 8-K of 2025-09-25 (item 7.01)", "the Hess-related effects expected in Q3 2025"),
         "q1_26": ("CV176", A("26-000108"), F8, "Chevron 8-K of 2026-04-09 (item 2.02)", "the items expected in Q1 2026"),
         "hesm": ("CV180", A("26-000192"), X1, "Chevron news release of 2026-10-06 on Hess Midstream (8-K, exhibit 99.1)", "the agreements to divest Hess Midstream and DJ Basin midstream assets")}
SOURCES = {}


def add(sid, acc, title, u, supports):
    p, filed = dated(acc)
    assert p <= END, (sid, p)
    SOURCES[sid] = {"published": p, "title": title, "url": u, "filed": filed, "supports": supports}


PREL = {q: path("eightk", a, X1) for q, _, a in PRINT_SPEC}
POTH = {k: path("eightk", a, pat) for k, (_, a, pat, _, _) in OTHER.items()}
P10Q = {q: path("tenq", a, "10-Q__*.rows.txt") for q, (_, a, _) in TENQ.items()}
for y, (sid, a) in TENK.items():
    P10K[y], K[y] = path("tenk", a, "10-K__*.rows.txt"), sid
    add(sid, a, f"Chevron FY{y} 10-K", url(a, P10K[y]), f"FY{y} history vintage: statements (three years), segment note, selected operating data, "
                                                        f"risk factors; the {y + 1} production outlook; the company's words on the matters listed")
for q, sid, a in PRINT_SPEC:
    add(sid, a, f"Chevron {q} results (8-K, exhibit 99.1)", url(a, PREL[q]), f"{q} results, operating figures, capital expenditures")
for k, (sid, a, _, title, what) in OTHER.items():
    add(sid, a, title, url(a, POTH[k]), what)
for q, (sid, a, what) in TENQ.items():
    add(sid, a, f"Chevron {q} 10-Q", url(a, P10Q[q]), what)
pub = lambda sid: SOURCES[sid]["published"]
_order = sorted(SOURCES, key=lambda i: int(i[2:]))
assert [pub(i) for i in _order] == sorted(pub(i) for i in _order) and _order[0] == "CV136" and len(_order) == 46, [(i, pub(i)) for i in _order]

# ══════════════════════════════════════════════════════════════════
# 2. The annual figures of each new 10-K: three years of statements (the five-year summary ends with the FY2020 10-K; earlier years keep the
#    latest 10-K that reports them, the ACN FY21 rule)
# ══════════════════════════════════════════════════════════════════
PRETAX = r"Income (\(Loss\) )?Before Income Tax Expense( \(Benefit\))?"
TAX = r"Income tax expense( \(benefit\))?"
for y in TENK:
    p, yrs = P10K[y], range(y, y - 3, -1)
    FIVE[y] = {yy: {"rev": r, "pretax": t} for yy, r, t in zip(yrs, rown(p, r"Total Revenues and Other Income", 3), rown(p, PRETAX, 3))}
    for yy, e in zip(yrs, rown(p, r"[–-] Diluted", 3)):
        EPS[(y, yy)] = e
    for yy, s in zip(yrs, row(p, r"Total weighted-average number of common shares outstanding", 3, r"(?i)^DILUTED EPS CALCULATION")):
        SH[(y, yy)] = s

# ══════════════════════════════════════════════════════════════════
# 3. Prints (the 2008-2021 encoding)
# ══════════════════════════════════════════════════════════════════
# the release's sentence on the items included in the quarter; the releases of Q1 to Q3 2024 have none
ITEM = r"Included in the (?:current )?quarter (?:was|were) (?:[^.]|\.(?=\d)|(?<=U\.S)\.)*\."
NO_ITEM = {"Q1 2024", "Q2 2024", "Q3 2024"}
ITEM2 = {"Q4 2023": r"Included in the current quarter were \$1\.8 billion of U\.S\. upstream impairment charges and \$1\.9 billion of decommissioning obligations from previously sold assets in the U\.S\. Gulf of Mexico\."}
# the quarter's production, in the release's words; the releases for fourth quarters 2023 to 2025 speak of the full year only, so their table's row is quoted
PROD = {"Q4 2021": r"Worldwide net oil-equivalent production was 3\.12 million barrels per day in fourth quarter 2021, a decrease of 5 percent from a year ago\.",
        "Q1 2022": r"Worldwide net oil-equivalent production was 3\.06 million barrels per day in first quarter 2022\.",
        "Q2 2022": r"Worldwide net oil-equivalent production was 2\.90 million barrels per day in second quarter 2022\.",
        "Q3 2022": r"Worldwide net oil-equivalent production was 3\.03 million barrels per day in third quarter 2022\.",
        "Q4 2022": r"Worldwide net oil-equivalent production was 3\.01 million barrels per day in fourth quarter 2022",
        "Q1 2023": r"Worldwide net oil-equivalent production was down 3 percent from the year ago quarter primarily on lower international production due to the end of the Erawan concession in Thailand\.",
        "Q2 2023": r"Worldwide net oil-equivalent production was up 2 percent from the year-ago quarter",
        "Q3 2023": r"Worldwide net oil-equivalent production was up 4 percent from the year-ago quarter primarily due to the acquisition of PDC Energy, Inc\.",
        "Q1 2024": r"Worldwide production was up 12 percent from a year ago primarily due to the acquisition of PDC and strong operational performance in the Permian and DJ Basins in the U\.S\. and the Tengizchevroil affiliate in Kazakhstan",
        "Q2 2024": r"Worldwide net oil-equivalent production was up 11 percent from a year ago primarily due to the PDC acquisition",
        "Q3 2024": r"Worldwide net oil-equivalent production was up 7 percent from a year ago primarily due to record production in the Permian Basin and the acquisition of PDC Energy, Inc\. \(PDC\)\.",
        "Q1 2025": r"Worldwide production was relatively flat from a year ago as the impacts of asset sales were mostly offset by growth at TCO \(20 percent\), in the Permian Basin \(12 percent\), and in the Gulf of America \(7 percent\)\.",
        "Q2 2025": r"Worldwide production was up from a year ago as growth at the company’s Tengizchevroil \(TCO\) affiliate \(34 percent\), in the Gulf of America \(22 percent\), and in the Permian Basin \(14 percent\) more than offset the impacts of asset sales\.",
        "Q3 2025": r"Worldwide and U\.S\. net oil-equivalent production set quarterly records, with the Hess acquisition contributing 495 MBOED\.",
        "Q1 2026": r"Production in the first quarter of 2026 was higher than first quarter last year largely due to the acquisition of Hess Corporation \(Hess\) and growth in the Gulf of America and the Permian Basin",
        "Q2 2026": r"Production in the second quarter of 2026 was 20 percent higher than second quarter last year largely due to the contribution from legacy Hess assets, and growth in the Permian Basin and Gulf of America\.",
        "Q3 2026": r"Production in the third quarter of 2026 was lower than a year ago primarily due to lower entitlements from higher prices and impacts from the Middle East conflict"}
# the release's own words on share repurchases; where it has none, its cash flow table's row (in billions, then millions, of dollars)
BUYBACK = {"Q4 2021": r"repurchased \$1\.4 billion of company stock", "Q2 2022": r"increased the top end of its annual share repurchase guidance range to \$15 billion",
           "Q3 2022": r"repurchased \$3\.75 billion of shares \(more than 1 percent of shares outstanding\)", "Q4 2022": r"approved a new \$75 billion share repurchase program",
           "Q1 2023": r"dividends of \$2\.9 billion and share repurchases of \$3\.75 billion", "Q2 2023": r"dividends of \$2\.8 billion and share repurchases of \$4\.4 billion",
           "Q3 2023": r"dividends of \$2\.9 billion and share repurchases of \$3\.4 billion",
           "Q4 2023": r"returned a record \$26\.3 billion of cash to shareholders during 2023, including dividends of \$11\.3 billion \(3 percent higher than 2022\) and share repurchases of \$14\.9 billion",
           "Q1 2024": r"dividends of \$3\.0 billion and share repurchases of nearly \$3\.0 billion", "Q2 2024": r"dividends of \$3\.0 billion and share repurchases of \$3\.0 billion",
           "Q3 2024": r"share repurchases of \$4\.7 billion and dividends of \$2\.9 billion",
           "Q4 2024": r"returned a record \$27\.0 billion of cash to shareholders during the year, including share repurchases of \$15\.2 billion and dividends of \$11\.8 billion",
           "Q1 2025": r"share repurchases of \$3\.9 billion and dividends of \$3\.0 billion", "Q2 2025": r"share repurchases of \$2\.6 billion and dividends of \$2\.9 billion",
           "Q3 2025": r"share repurchases of \$2\.6 billion and dividends of \$3\.4 billion",
           "Q4 2025": r"returned \$27\.1 billion of cash to shareholders during the year, including share repurchases of \$12\.1 billion, dividends of \$12\.8 billion, and \$2\.2 billion of Hess share purchases in early 2025",
           "Q1 2026": r"share repurchases of \$2\.5 billion and dividends of \$3\.5 billion"}
ADJ = {}      # the company's earnings per share excluding special items and foreign currency effects, as each release gives them
ADJ_ROW = r"Total Adjusted Earnings/\(Loss\) per share"
ANNUAL = {2021: (8.14, 8.13), 2022: (18.28, 18.83), 2023: (11.36, 13.13), 2024: (9.72, 10.05), 2025: (6.63, 7.29)}   # (GAAP, adjusted)
RECAST20 = 0.09                                    # 2020 on the Q4 2021 release's basis, first published as $(0.20)
PRINTS = []
for q, sid, acc in PRINT_SPEC:
    p, nq, fy = PREL[q], int(q[1]), int(q[3:])
    n = 2 if nq == 1 else 4
    inc, per = r"^CONSOLIDATED STATEMENT OF INCOME", r"(?i)^PER.SHARE OF COMMON STOCK"
    rev = row(p, r"Total Revenues and Other Income", n, inc)
    pre = row(p, PRETAX, n, inc)
    tax = row(p, TAX, n, inc)
    dil = [row(p, r"[–—-]\s?Diluted", n, per, nth=k) for k in (0, 1)]       # EPS, then the average shares (thousands)
    assert not any(l.startswith("Dividends |") for l in text(p).split("\n")), q       # no line gives the quarter's dividend per share paid
    if (fy, nq) < (2023, 1):                      # worldwide tables: this quarter, a year ago (then the year to date)
        oe = row(p, r"Worldwide", n, r"^TOTAL NET OIL-EQUIVALENT PRODUCTION")
        pps = row(p, r"Worldwide", n, r"^SALES OF REFINED PRODUCTS")
        ref = row(p, r"Worldwide", n, r"^REFINERY INPUT")
        cname = "Capital and exploratory expenditures"          # with affiliates to Q2 2022, of the consolidated companies from Q3 2022 (both years of a row alike)
        capex = (row(p, r"Capital and Exploratory Expenditures \(C&E\)", n) if q in ("Q3 2022", "Q4 2022") else
                 row(p, r"Worldwide", n, r"^(CAPITAL AND EXPLORATORY EXPENDITURES ?(\(\d\)|\*)|TOTAL C&E BY SEGMENT)"))
    else:                                         # highlight tables: this quarter, the quarter before, a year ago (then the year to date);
        m5 = 3 if nq == 1 else 5                  # refined product sales and refinery inputs by U.S. and International only: their sum
        pick3 = lambda c: [c[0], c[2]] + c[3:]
        oe = pick3(row(p, r"Net Oil-Equivalent Production", m5))
        us, intl = ([pick3(row(p, rx, m5, nth=k)) for rx in (r"Refined Product Sales", r"Refinery Crude (Oil|Unit) Inputs")] for k in (0, 1))
        pps, ref = ([a + b for a, b in zip(us[k], intl[k])] for k in (0, 1))
        cname, capex = "Capital expenditures", [a + b for a, b in zip(*(row(p, rx, n, r"^CAPEX BY SEGMENT") for rx in (r"Total United States", r"Total International")))]
        assert abs(capex[0] / 1000 - row(p, r"Capital Expenditures \(Capex\)", m5)[0]) < 0.06, q
    cash = row(p, r"Cash and Cash Equivalents", 2)
    assert all(1000 < b < 4500 for b in oe) and 1500 < capex[0] < 8000 and pps[0] > ref[0] > 1000, (q, "a row was read from the wrong table")
    pubd, filed = dated(acc)
    assert "before the open" in filed, (q, filed)
    m, m0 = pre[0] / rev[0] * 100, pre[1] / rev[1] * 100
    if q in NO_ITEM:
        assert not re.search(r"Included in the (current )?quarter", norm(text(p))), q
        items = []
    else:
        items = [part(p, ITEM2.get(q, ITEM))]
    call, rel = part(p, r"(8:00 a\.m\. PT|10:00 a\.m\. CT)"), part(p, r"FOR RELEASE AT \d:\d\d AM (PT|CT)")
    if q in BUYBACK:
        ret = f"'{part(p, BUYBACK[q])}' ({q} release)"
    else:
        sr = row(p, r"Shares repurchased( \(1\))?", n)
        ret = "'Shares repurchased' of " + (f"${-sr[0]:.1f} billion" if q == "Q1 2022" else usd(-sr[0])) + f" in the quarter ({q} release's cash flow table)"
        assert (q in ("Q1 2022", "Q2 2026", "Q3 2026")) and sr[0] < 0, (q, sr)
    pnote = part(p, PROD[q]) if q in PROD else quote(p, next(l for l in text(p).split("\n") if l.startswith("Net Oil-Equivalent Production |")))
    mon, day = int(pubd[5:7]), int(pubd[8:])
    P = {"quarter": q, "fy": fy, "q": nq, "published": pubd, "source": sid, "release": f"{MONTH[mon]} {day}",
         "release_time": f"before the open on {MONTH[mon]} {day}: '{rel}'; 8-K accepted {filed.split(',')[0].split(' ', 1)[1]}; call at {call}",
         "period_end": f"{fy}-" + {1: "03-31", 2: "06-30", 3: "09-30", 4: "12-31"}[nq],
         "raw": {"rev_m": rev[0], "rev_prior_m": rev[1], "pretax_m": pre[0], "pretax_prior_m": pre[1], "oe_kbd": oe[0], "oe_prior_kbd": oe[1],
                 "pps_kbd": pps[0], "pps_prior_kbd": pps[1], "ref_kbd": ref[0], "ref_prior_kbd": ref[1]},
         "sales_note": f"total revenues and other income ${rev[0]:,.0f}M vs ${rev[1]:,.0f}M",
         "pretax_margin_note": f"income (loss) before income tax expense {usd(pre[0])} vs {usd(pre[1])}",
         "production_note": pnote,
         "eps_q": dil[0][0], "eps_q_prior": dil[0][1],
         "eps_note": ("the release names, among other items: " + " ".join(f"'{i}'" for i in items) + " ") if items else "",
         "diluted_shares_m": round(dil[1][0] / 1000, 3), "cash_b": round(cash[0] / 1000, 3),
         "cash_note": f"cash and cash equivalents ${cash[0]:,.0f}M", "capex_name": cname, "capex_note": f"${capex[0]:,.0f}M vs ${capex[1]:,.0f}M",
         "next_print": f"Q{nq % 4 + 1} {fy + (nq == 4)} print ({NEXT[nq]})", "cash_return_text": ret,
         "sales_b": rev[0] / 1000, "sales_pct": pct(rev[1], rev[0]), "pretax_margin": round(m, 2), "pretax_margin_bp": round((m - m0) * 100, 1),
         "production_pct": pct(oe[1], oe[0]), "product_sales_pct": pct(pps[1], pps[0]), "refinery_pct": pct(ref[1], ref[0])}
    a = ADJ[q] = row(p, ADJ_ROW, n)
    P["eps_note"] += (f"The release's earnings per share excluding special items and foreign currency effects: {eps2(a[0])} vs {eps2(a[1])} for the quarter (shown only).")
    if nq == 4:
        L, gaap, adj = f"FY{fy % 100:02d}", dil[0][2], a[2]
        assert (gaap, adj) == ANNUAL[fy] and a[3] == (RECAST20 if fy == 2021 else ANNUAL[fy - 1][1]), (q, gaap, a)
        P["fy_actual"] = {
            "fy": fy, "fy_label": L, "eps_normalized": adj, "revenue_usd_b": rev[2] / 1000, "diluted_shares_m": round(dil[1][2] / 1000, 3),
            "normalization_note": f"{L} ${adj:.2f}, the company's diluted earnings per share excluding special items (among them pension settlement costs) and foreign currency effects, {q} release (GAAP ${gaap:.2f})",
            "pretax_margin": round(pre[2] / rev[2] * 100, 2),
            "pretax_margin_note": f"{L} income (loss) before income tax expense {usd(pre[2])} / total revenues and other income ${rev[2]:,.0f}M ({q} release)",
            "sales_growth": pct(rev[3], rev[2]), "production_pct": pct(oe[3], oe[2]),
            "production_note": f"{oe[2]:,.0f} thousand barrels a day vs {oe[3]:,.0f}, {q} release",
            "tax_rate": round(tax[2] / pre[2], 4),
            "tax_note": f"{L} effective rate: income tax expense (benefit) {usd(tax[2])} / income (loss) before income tax expense {usd(pre[2])}"}
        if fy == 2021:
            # the release recasts 2020 without pension settlement costs: $0.09 instead of $(0.20). The year stays out of the history (the range's brief;
            # a GAAP loss of $2.96): the recast is stated, never used, and nothing is restated for 2019
            part(p, r"Adjusted earnings of \$15\.6 billion \(\$8\.13 per share - diluted\) in 2021 compares to adjusted earnings of \$172 million \(\$0\.09 per share - diluted\) in 2020\.")
            part(p, r"Amounts recast to conform with the current presentation of excluding pension settlement costs\.")
            P["fy_actual"]["normalization_note"] += (f"; the release recasts FY20's figure on this basis to ${RECAST20:.2f} by also leaving out pension settlement costs (first published as a loss of $0.20); "
                                                     "FY20 stays excluded (a net loss of $2.96 a share)")
    PRINTS.append(P)
allp = {p["quarter"]: p for p in OLD["prints"] + PRINTS}
SEAMS = {}
for q, p in allp.items():                              # each year-ago figure against the year-ago release: a difference is a restatement
    b0 = allp.get(f"{q[:3]}{int(q[3:]) - 1}")
    if b0 and p["published"] > "2021-12-31":
        for a, b in (("rev_prior_m", "rev_m"), ("pretax_prior_m", "pretax_m"), ("oe_prior_kbd", "oe_kbd"), ("pps_prior_kbd", "pps_kbd"), ("ref_prior_kbd", "ref_kbd")):
            if p["raw"][a] != b0["raw"][b]:
                SEAMS[(q, a)] = (p["raw"][a], b0["raw"][b])
# from Q1 2024 the refinery figure counts crude unit inputs, and the release gives the year-ago quarter on the same basis; nothing else is restated
assert {k[1] for k in SEAMS} <= {"ref_prior_kbd", "pps_prior_kbd"}, SEAMS

# ══════════════════════════════════════════════════════════════════
# 5. History vintages
# ══════════════════════════════════════════════════════════════════
_G = ("Legislation, regulation, and other government actions and shifting {} preferences and other private efforts related to greenhouse gas (GHG) emissions and climate change could continue "
      "to increase Chevron’s operational costs and reduce demand for Chevron’s hydrocarbon and other products")
GHG = {y: _G.format("customer" if y == 2021 else "customer and consumer") for y in TENK}
_C = "Chevron is primarily in a commodities business that has a history of price volatility. The "
COMMODITY = {2021: _C + "single largest variable that affects the company’s results of operations is the price of crude oil",
             **{y: _C + "most significant factor that affects the company’s results of operations is the price of crude oil" for y in (2022, 2023)},
             **{y: _C + "most significant factor that affects the company’s results of operations are the prices of crude oil, natural gas, and natural gas liquids" for y in (2024, 2025)}}
_O = "The company estimates its average worldwide oil-equivalent production in "
OUTLOOK = {2021: _O + "2022 to be flat to down three percent compared to 2021 assuming a Brent crude oil price of $60 per barrel and excluding the impact of asset sales that may close in 2022.",
           2022: _O + "2023, assuming a Brent crude oil price of $80 per barrel, to be flat to up three percent compared to 2022.",
           2023: _O + "2024 to increase four to seven percent over 2023, assuming a Brent crude oil price of $80 per barrel and including expected asset sales.",
           2024: _O + "2025 to increase six to eight percent over 2024, assuming a Brent crude oil price of $70 per barrel and excluding the impact of asset sales.",
           2025: _O + "2026 to increase 7 to 10 percent over 2025, assuming a Brent crude oil price of $60 per barrel and excluding the impact of asset sales."}
RETAIL = r"the company supplied directly or through retailers and marketers (to )?approximately [\d,]+ Chevron- and Texaco-\s?branded (motor vehicle )?service stations"
# 'electric vehicle' is in the 10-Ks from FY2022, among the effects its long-range price and demand forecasts reflect
EVW = r"These forecasts reflect estimates of long-range effects from climate change-related policy actions, such as electric vehicle and renewable fuel penetration, energy efficiency standards,? and demand response to oil and natural gas prices\."
# 'artificial intelligence' is in the 10-Ks from FY2023: tools of its own operations; the FY2025 10-K adds a risk factor on them
AIW = {2023: r"the company accelerated its application of artificial intelligence in 2023 to drive innovation, increase employee productivity and deliver business outcomes",
       2024: r"Chevron is applying artificial intelligence \(AI\) to drive productivity, efficiency and value to its global operations",
       2025: r"Chevron is incorporating artificial intelligence technologies into its processes and these technologies may present business, compliance, and reputational risks"}
# the company's figures excluding special items and foreign currency effects, each from the release that first publishes the year
SID = {q: sid for q, sid, _ in PRINT_SPEC}
ADJUSTED = {**o["ADJUSTED"], **{y: (a, SID[f"Q4 {y}"]) for y, (_, a) in ANNUAL.items()}}
assert {y: x[0] for y, x in ADJUSTED.items()} == {2018: 8.07, 2019: 6.27, 2021: 8.13, 2022: 18.83, 2023: 13.13, 2024: 10.05, 2025: 7.29}
QOF = {**{sid: q for q, sid in SID.items()}, "CV120": "Q4 2019"}
allsrc = lambda i: (SOURCES.get(i) or OLD["sources"][i])["published"]
VINTAGES, GUIDES = [], []
for v in TENK:
    p, yrs, L = P10K[v], range(v - 9, v + 1), f"FY{v % 100:02d}"
    e = {y: g["eps_of"](y, v) for y in yrs}
    gaap = dict(e)
    e.update({y: x for y, x in ADJUSTED.items() if y in e})      # no 10-K gives the company's figure: the release that publishes it does
    gone = {y: x for y, x in e.items() if x[0] <= 0}
    assert set(gone) == {2016, 2020}                             # net losses: 2020 on the company's figure too, as first published
    e = {y: x for y, x in e.items() if y not in gone}
    assert all(gaap[y][0] == GA for y, (GA, _) in ANNUAL.items() if y <= v), v
    lk = lambda y: max(k for k in FIVE if k <= v and y in FIVE[k])
    r = {y: (FIVE[lk(y)][y]["rev"], K[lk(y)]) for y in yrs}
    s = {y: g["shares_of"](y, v) for y in yrs}
    inc, pre = FIVE[v][v]["rev"], FIVE[v][v]["pretax"]
    tax = rown(p, TAX, 3)[0]
    ocf = rown(p, r"Net Cash Provided by Operating Activities", 3)[0]
    cap = -rown(p, r"Capital expenditures", 3, sign=-1)[0]
    paid = -rown(p, r"Cash dividends [–-] common stock", 3, sign=-1)[0]
    bb = -rown(p, r"Net sales \(purchases\) of treasury shares", 3)[0]
    q4 = next(P for P in PRINTS if P["quarter"] == f"Q4 {v}")["fy_actual"]
    assert (inc / 1000, round(pre / inc * 100, 2), round(tax / pre, 4)) == (q4["revenue_usd_b"], q4["pretax_margin"], q4["tax_rate"]), v     # the 10-K repeats its Q4 release
    oe = row(p, r"Total", 3, [r"^Selected Operating Data1,2$", r"^Worldwide Upstream$"])
    if v <= 2023:
        seg = [[name, a / 1000, pct(b, a)] for name in ("Upstream", "Downstream")
               for a, b, _ in [row(p, rf"Total {name}\*?", 3, r"^Segment Sales and Other Operating Revenues Operating segment sales")]]
    else:                                              # segmented income statements, one a year: the same lines after eliminations, U.S. plus International
        t = [row(p, r"Sales and Other Operating Revenues", 7, r"^Segmented income statements for the years ended", nth=k) for k in (0, 1)]
        assert t[1][0] + t[1][1] == {2024: 45742, 2025: 46848}[v] and t[0][6] == rown(p, r"Sales and Other Operating Revenues", 7)[6], (v, t)
        seg = [[name, (t[0][i] + t[0][i + 1]) / 1000, pct(t[1][i] + t[1][i + 1], t[0][i] + t[0][i + 1])] for name, i in (("Upstream", 0), ("Downstream", 2))]
    comp = quote(p, "Strong competition exists in all sectors of the petroleum and petrochemical industries")
    biz = part(p, r"manages its investments in subsidiaries and affiliates and provides administrative, financial, management and technology support to U\.S\. and international subsidiaries that engage in "
                  r"integrated energy and chemicals operations")
    assert not re.search(r"excluding special items|adjusted (earnings|loss)", norm(text(p)), re.I), v
    note = ("diluted EPS (net income attributable to Chevron where the filing reports it so, income from continuing operations otherwise), before extraordinary items and the cumulative effect of "
            "accounting changes, each year from the latest filing that reports it"
            + "".join(f"; {y} is the company's earnings per share excluding special items and foreign currency effects, ${e[y][0]:.2f} (GAAP ${gaap[y][0]:.2f}), from the {QOF[x[1]]} release"
                      for y, x in ADJUSTED.items() if y in e)
            + "; from 2021 that figure also leaves out pension settlement costs"
            + f"; 2016 (a net loss of ${-gone[2016][0]:.2f} a share, diluted) is excluded, with no company figure excluding its items"
            + f"; 2020 (a net loss of ${-gone[2020][0]:.2f} a share, diluted) is excluded: the company's figure excluding special items and foreign currency effects was first published as a loss of $0.20 "
              f"and recast in the Q4 2021 release to ${RECAST20:.2f} by also leaving out pension settlement costs")
    V = {"published": pub(K[v]), "source": K[v],
         "sources": list(dict.fromkeys([K[v]] + sorted({x[1] for d in (e, r, s) for x in d.values()}, key=lambda t: -int(t[2:])))),
         "company": "Chevron Corporation", "exchange": "NYSE", "fy_label": L,
         "why": (f"Chevron '{biz}'; '{quote(p, 'Chevron is exposed to the effects of changing commodity prices')}' '{quote(p, COMMODITY[v])}'; "
                 f"'{comp}'; and among its risk factors '{quote(p, GHG[v])}' (its own FY{v} 10-K): earnings that move with the commodity cycle, by the "
                 "company's own account"),
         "why_theme_tail": True,                       # the builder adds the clause on the themes' status on AS_OF
         "fiscal_year_ends": {str(v): f"{v}-12-31"},
         "eps_normalized": {str(y): x[0] for y, x in e.items()}, "eps_sources": {str(y): x[1] for y, x in e.items()},
         "eps_published": {str(y): allsrc(x[1]) for y, x in e.items()},
         "revenue_usd_b": {str(y): x[0] / 1000 for y, x in r.items()}, "revenue_sources": {str(y): x[1] for y, x in r.items()},
         "diluted_shares_m": {str(y): x[0] for y, x in s.items()}, "shares_sources": {str(y): x[1] for y, x in s.items()},
         "shares_published": {str(y): allsrc(x[1]) for y, x in s.items()},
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
         "groups_basis": f"{L} segment sales and other operating revenues, after intersegment eliminations (FY{v} 10-K; all other not shown)",
         "eps_excluded": {"2016": f"a net loss of ${-gone[2016][0]:.2f} a share, diluted, with no company figure excluding its items, FY{v} 10-K",
                          "2020": f"a net loss of ${-gone[2020][0]:.2f} a share, diluted, FY{v} 10-K; a loss of $0.20 on the company's figure excluding special items and foreign currency effects as first published"}}
    d8 = rown(p, r"Dividends per share", 8)
    V.update(dividend_annual=round(d8[0] * 4, 2), dividend_note=f"${d8[0]:.2f} in the fourth quarter of {v} (FY{v} 10-K's quarterly table)")
    # the themes whose registered scope names no oil and gas producer are read on the 10-K in force; the builder quotes the live ones only
    V["theme_words"] = {"ECOMMERCE": "e-commerce", "STREAMING": "streaming", "CRYPTO": "cryptocurrency", "GENAI": "artificial intelligence", "GLP1": "GLP-1"}
    for w in (r"e-?commerce", "streaming", "crypto", r"GLP-?1", "obesity", "chatbot", "ChatGPT"):
        assert not re.search(w, text(p), re.I), (v, w)
    own = V["theme_own_words"] = {"CLOUD": ["cloud", part(p, r"the IT systems of cloud providers")]}
    cl = [l for l in re.split(r"(?<=\.)\s+(?=[A-Z])", norm(text(p))) if re.search(r"\bcloud\b", l, re.I) and not re.search(r"IT systems", l)]
    if v == 2021:                                      # one more sentence: a fuel-data trial with an airline and a technology company
        assert len(cl) == 1 and "sustainable aviation fuel" in cl[0], cl
        own["CLOUD"].append(f"only of its own computer systems and of a trial of fuel data '{part(p, r'using cloud-based technology')}'")
    else:
        assert not cl, (v, cl)
    if v in AIW:
        own["GENAI"] = ["artificial intelligence", part(p, AIW[v]), "of tools it applies in its own operations, never of a substitute for its products"]
    else:
        assert not re.search(r"artificial intelligence|generative", text(p), re.I), v
    V["fuel_retail_words"] = part(p, RETAIL)
    if v >= 2022:
        V["ev_words"] = part(p, EVW)
    else:
        assert not re.search(r"electric (vehicle|car)", text(p), re.I), v
    VINTAGES.append(V)
    GUIDES.append({"fy": v + 1, "published": pub(K[v]), "source": K[v], "doc": f"FY{v} 10-K", "production_quote": quote(p, OUTLOOK[v]),
                   "note": "a growth range" + f", against {v}'s {oe[0]:,.0f} thousand barrels a day"})
EXPECT = {2012: 13.32, 2013: 11.09, 2014: 10.14, 2015: 2.45, 2017: 4.85, 2018: 8.07, 2019: 6.27, 2021: 8.13, 2022: 18.83, 2023: 13.13, 2024: 10.05, 2025: 7.29}
for v, V in zip(TENK, VINTAGES):
    want = {y: x for y, x in EXPECT.items() if v - 9 <= y <= v}
    assert {int(y): x for y, x in V["eps_normalized"].items()} == want and len(want) == 8, v
# no release, 8-K or 10-Q of the range gives a production outlook for a year or revises the 10-K's: the 10-Ks are the only ones ('guides')
for q, p in {**PREL, **{f"10-Q {k}": x for k, x in P10Q.items()}}.items():
    for l in re.split(r"(?<=\.)\s+(?=[A-Z])", norm(text(p))):
        assert not (re.search(r"production in 20\d\d|full-year (20\d\d )?(net )?(oil-equivalent )?production", l) and re.search(r"expects?|estimates?|expected|guidance", l)), (q, l[:300])

# ── interim updates: three 8-Ks on a quarter not yet released, words only (the 2008-2014 encoding). That of 2023-07-24 on Q2 2023 was followed by the
#    release in the same week, so it is in force on no date and adds nothing ──
def IU(key, q, rx):
    return {"quarter": q, "published": pub(OTHER[key][0]), "source": OTHER[key][0], "quote": part(POTH[key], rx)}


INTERIM = [IU("q4_23", "Q4 2023", r"These actions in the aggregate are currently estimated to result in non-cash, after-tax charges of \$3\.5 billion to \$4\.0 billion in the Company’s fourth quarter 2023 results\."),
           IU("q3_25", "Q3 2025", r"In third quarter 2025, Hess-related impacts on the Company’s earnings are estimated to be a loss of \$\(200\) to \$\(400\) million\."),
           IU("q1_26", "Q1 2026", r"In a rising commodity price environment, timing effects are generally negative, which the Company expects to adversely affect first quarter 2026 earnings and cash flow from operations excluding working capital by approximately \$2\.7 to \$3\.7 billion\.")]

# ── dividends: each rate from the first filing that states it (the Q4 release), and again from the 10-K's sentence, whose quarterly table ends with the old rate ──
DIVIDENDS = []
for y, rate, rx in ((2021, 1.42, r"The company raised its dividend per share an additional 6 percent to \$1\.42 earlier this week"),
                    (2022, 1.51, r"the company raised its quarterly dividend per share an additional 6 percent, to \$1\.51 per share"),
                    (2023, 1.63, r"declared an 8 percent increase in the quarterly dividend to one dollar and sixty-three cents \(\$1\.63\) per share, payable March 11, 2024"),
                    (2024, 1.71, r"declared a 5 percent increase in the quarterly dividend to one dollar and seventy-one cents \(\$1\.71\) per share, payable March 10, 2025"),
                    (2025, 1.78, r"declared a 4 percent increase in the quarterly dividend to one dollar and seventy-eight cents \(\$1\.78\) per share, payable March 10, 2026")):
    DIVIDENDS.append({"published": pub(SID[f"Q4 {y}"]), "source": SID[f"Q4 {y}"], "quarterly": rate, "note": f"'{part(PREL[f'Q4 {y}'], rx)}' (Q4 {y} release)"})
    rk = rf"increased its quarterly dividend by \$0\.\d\d per share, approximately \w+ percent, to \${rate:.2f} per share payable in March {y + 1}".replace(f"{rate:.2f}", re.escape(f"{rate:.2f}"))
    DIVIDENDS.append({"published": pub(K[y]), "source": K[y], "quarterly": rate, "note": f"'{part(P10K[y], rk)}' (FY{y} 10-K)"})
for q, p in PREL.items():                              # the releases from Q1 2023 repeat the rate in force each quarter: no other rate appears
    for x in re.findall(r"cents \(\$(\d\.\d\d)\) per share, payable", norm(text(p))):
        assert float(x) == [d["quarterly"] for d in DIVIDENDS if d["published"] <= pub(SID[q])][-1], (q, x)

# ══════════════════════════════════════════════════════════════════
# 6. ENERGY_TRANSITION: each 10-K's own words on greenhouse-gas regulation, and on its lower-carbon businesses
# ══════════════════════════════════════════════════════════════════
def transition(v, offer, offer_short):
    p, short = P10K[v], "reduce demand for hydrocarbons and the company’s hydrocarbon-based products"
    q = part(p, r"other private efforts aimed at reducing GHG emissions may result in increased and substantial capital, compliance, operating, and maintenance costs and could, among other things, reduce demand for hydrocarbons "
                r"and the company’s hydrocarbon-based products; [^.]*revenues, margins and reputation\.")
    assert short in q
    of = part(p, offer)
    assert all(x in of for x in re.findall(r"'([^']+)'", offer_short)), (v, offer_short)
    return {"id": K[v], "published": pub(K[v]), "theme": "ENERGY_TRANSITION", "kind": "transition_company_acknowledged", "doc": f"FY{v} 10-K",
            "heading": quote(p, GHG[v]), "risk_quote": q, "risk_short": f"'{short}'", "offering": of, "offering_short": offer_short}


ACES = r"Chevron (also )?owns a majority interest in ACES Delta, LLC, a joint venture developing the Advanced Clean Energy Storage Project in Delta, Utah\."
EVENTS = [
    transition(2021, r"At the El Segundo Refinery in California, production of renewable fuels from bio-feedstocks was achieved in third quarter 2021\.", "'production of renewable fuels' at the El Segundo Refinery"),
    transition(2022, r"REG utilizes a global integrated production, procurement, distribution and logistics network to operate 11 biorefineries in the U\.S\. and Europe\.", "'11 biorefineries in the U.S. and Europe'"),
    transition(2023, r"In September 2023, Chevron acquired a majority interest in ACES Delta, LLC, a joint venture developing the Advanced Clean Energy Storage \(ACES Delta\) Project in Delta, Utah\.", "'a majority interest in ACES Delta, LLC'"),
    transition(2024, ACES, "'a majority interest in ACES Delta, LLC'"),
    transition(2025, ACES, "'a majority interest in ACES Delta, LLC'")]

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
        sid, p, doc = SID[q], PREL[q], f"{q} release"
    else:
        q = where[5:]
        sid, p, doc = TENQ[q][0], P10Q[q], f"{q} 10-Q"
    return {"key": key, "published": pub(sid), "source": sid, "doc": doc + unit, "quote": part(p, rx)}


VENEZUELA = r"In {}, the company conducted activities in Venezuela consistent with the authorization provided pursuant to {}licenses issued by the United States government\."
PROGRAM = r"The company repurchased \${} billion of its common stock in {} under its stock repurchase program\."
FTC2 = r"On December 7, 2023, Chevron and Hess each received a request for additional information and documentary materials \(the “Second Request”\) from the FTC in connection with the FTC’s review of the Merger\."
MATTERS = [
    M("share repurchases", "release Q4 2021", r"guided first quarter 2022 buybacks to the top of its \$3 to \$5 billion annual guidance range\."),
    M("capital spending", 2021, r"The company estimates that 2022 organic capital and exploratory expenditures will be approximately \$15 billion, including \$3\.6 billion of spending by affiliates, an increase of over 25 percent from 2021 expenditures\."),
    M("share repurchases", 2021, r"The company resumed stock repurchases in third quarter 2021 and purchased \$1\.4 billion of its common stock in 2021 under its stock repurchase program\."),
    M("lower-carbon spending", 2021, r"The company increased its planned capital spend to approximately \$10 billion through 2028 to advance its lower carbon strategy"),
    M("Tengiz expansion", 2021, r"Due to pandemic impacts, it is expected that the WPMP portion will start up in mid-2023, with FGP expected to come online in late-2023 to mid-2024\."),
    M("Venezuela", 2021, VENEZUELA.format(2021, "general ")),
    M("Renewable Energy Group", "reg", r"a definitive agreement under which Chevron will acquire the outstanding shares of REG in an all-cash transaction valued at \$3\.15 billion, or \$61\.50 per share\."),
    M("Renewable Energy Group", "reg_done", r"Chevron Corporation \(NYSE: CVX\) today completed its previously announced acquisition of Renewable Energy Group, Inc\. \(NASDAQ: REGI\) \(REG\) following approval by REG stockholders\."),
    M("share repurchases", "release Q2 2022", r"increased the top end of its annual share repurchase guidance range to \$15 billion\."),
    M("share repurchases", "release Q4 2022", r"the company’s board also approved a new \$75 billion share repurchase program\."),
    M("impairments", "release Q4 2022", r"Included in the current quarter were \$1\.1 billion of international upstream write-off and impairment charges"),
    M("capital spending", 2022, r"The company estimates that 2023 Capex will be approximately \$14 billion\."),
    M("share repurchases", 2022, r"On January 25, 2023, the Board of Directors authorized the repurchase of the company’s shares of common stock in an aggregate amount of \$75 billion\."),
    M("lower-carbon spending", 2022, r"During 2021 and 2022, the company spent \$4\.8 billion in lower carbon investments, including \$2\.9 billion associated with the acquisition of REG\."),
    M("Tengiz expansion", 2022, r"FGP is expected to commence operations by mid-2024 with production expected to ramp up through year end\."),
    M("Venezuela", 2022, r"In fourth quarter 2022, Chevron received License 41 from the United States government, enabling the company to resume activity in Venezuela subject to certain limitations\."),
    M("share repurchases", "release Q1 2023", r"increased its targeted annual share repurchase rate to \$17\.5 billion\."),
    M("PDC Energy", "pdc", r"it has entered into a definitive agreement with PDC Energy, Inc\. \(NASDAQ: PDCE\) to acquire all of the outstanding shares of PDC in an all-stock transaction valued at \$6\.3 billion, or \$72 per share\."),
    M("PDC Energy", "pdc_done", r"its acquisition of PDC Energy, Inc\. \(NASDAQ: PDCE\) has been completed following approval by PDC Energy shareholders\."),
    M("Hess", "hess", r"it has entered into a definitive agreement with Hess Corporation \(NYSE: HES\) to acquire all of the outstanding shares of Hess in an all-stock transaction valued at \$53 billion, or \$171 per share based on Chevron’s closing price on October 20, 2023\."),
    M("PDC Energy", "10-Q Q3 2023", r"The aggregate purchase price of PDC was \$6\.5 billion, with approximately 41 million shares of Chevron common stock issued as consideration in the transaction\."),
    M("Hess", "hess_ftc", FTC2),
    M("impairments", "release Q4 2023", ITEM2["Q4 2023"]),
    M("capital spending", 2023, r"The company estimates that 2024 Capex will be approximately \$16 billion\."),
    M("share repurchases", 2023, PROGRAM.format(r"14\.9", 2023)),
    M("lower-carbon spending", 2023, r"Since 2021, the company has spent \$6\.5 billion in lower carbon investments, including \$2\.9 billion associated with the acquisition of REG in 2022\."),
    M("PDC Energy", 2023, r"The aggregate purchase price of PDC was \$6,520, with approximately 41 million shares of Chevron common stock issued as consideration in the transaction\.", " (in millions)"),
    M("Hess", 2023, r"Hess and Chevron have been engaged in discussions with Exxon Mobil Corporation and China National Offshore Oil Corporation regarding a right of first refusal provision in the joint operating agreement for the Stabroek Block offshore Guyana\."),
    M("impairments", 2023, r"\$1,765 for upstream impairments, mainly in California", " (in millions)"),
    M("Tengiz expansion", 2023, r"FGP is expected to start-up during first half 2025 and ramp up to full production within three months\."),
    M("Venezuela", 2023, VENEZUELA.format(2023, "general ")),
    M("Hess", "hess_arb", r"The arbitration merits hearing about the applicability of the Stabroek ROFR to the Merger has been scheduled for May 2025, with a decision expected in the following three months\."),
    M("headquarters", "hq", r"The company’s headquarters will move from San Ramon, California, to Houston, Texas\."),
    M("Hess", "hess_cons", r"a majority of the FTC Commissioners voted to accept a consent agreement among the FTC, Chevron and Hess"),
    M("asset sales", "canada", r"it and a related entity have entered into a definitive agreement to sell their 20 percent non-operated interest in the Athabasca Oil Sands Project, 70 percent operated interest in the Duvernay shale, and related interests, all located in Alberta, Canada, to Canadian Natural Resources Limited\."),
    M("cost reductions", "release Q3 2024", r"the company is targeting \$2-3 billion of structural cost reductions from 2024 by the end of 2026\."),
    M("cost reductions", "release Q4 2024", r"Included in the quarter were severance charges of \$715 million and impairment charges of \$400 million\."),
    M("asset sales", "release Q4 2024", r"Completed the sale of the company’s interest in the Athabasca Oil Sands Project and Duvernay shale assets in Canada, certain assets in Alaska, and in 2025, the Republic of Congo\."),
    M("Tengiz expansion", "release Q4 2024", r"Started production at the Future Growth Project in January 2025"),
    M("capital spending", 2024, r"The company estimates that 2025 Capex will range from \$14\.5 to \$15\.5 billion\."),
    M("share repurchases", 2024, PROGRAM.format(r"15\.2", 2024)),
    M("lower-carbon spending", 2024, r"Since 2021, the company has spent \$7\.7 billion in lower carbon investments, including \$2\.9 billion associated with the acquisition of REG in 2022\."),
    M("Hess", 2024, r"The arbitration merits hearing about the applicability of the Stabroek ROFR to the merger has been scheduled for May 2025, with a decision expected in approximately the following three months\."),
    M("cost reductions", 2024, r"In fourth quarter 2024, the company announced plans to achieve \$2-3 billion in structural cost reductions by the end of 2026\."),
    M("asset sales", 2024, r"The company is targeting \$10-15 billion of asset sales over the five-year period ending in 2028\."),
    M("Tengiz expansion", 2024, r"In early 2025, TCO started oil production at the Future Growth Project \(FGP\)\."),
    M("Venezuela", 2024, VENEZUELA.format(2024, "")),
    M("Hess", "hess_shares", r"Between January and March 2025, Chevron Corporation \(“Chevron” or the “company”\) purchased 15,380,000 shares of Hess Corporation \(“Hess”\) common stock at prevailing market prices in open market transactions\."),
    M("Venezuela", "10-Q Q1 2025", r"On March 4, 2025, Chevron received General License 41A requiring a wind-down of Chevron’s activities in Venezuela by April 3, 2025\."),
    M("Hess", "hess_done", r"it has completed its acquisition of Hess Corporation \(NYSE: HES\) following the satisfaction of all necessary closing conditions, including a favorable arbitration outcome regarding Hess’ offshore Guyana asset\."),
    M("Hess", "10-Q Q2 2025", r"The shares issued represented approximately 15 percent of the shares of Chevron common stock outstanding immediately after the transaction closed on July 18, 2025\."),
    M("Venezuela", "10-Q Q2 2025", r"As of July 21, 2025, Chevron is maintaining its presence in Venezuela consistent with the U\.S\. government sanctions policy"),
    M("lower-carbon spending", "10-Q Q3 2025", r"Due to evolving market conditions, the company has determined that it will no longer provide forward-looking guidance with respect to planned lower carbon capital spend\."),
    M("capital spending", 2025, r"The company estimates that 2026 organic capex will range from \$18 to \$19 billion\."),
    M("share repurchases", 2025, PROGRAM.format(r"12\.1", 2025)),
    M("Hess", 2025, r"The aggregate purchase price of Hess was approximately \$48 billion, including 15\.38 million shares of Hess common stock purchased in open market transactions in the first quarter of 2025 and 301\.25 million shares of Chevron common stock issued as closing consideration in July\."),
    M("cost reductions", 2025, r"The company has announced plans to achieve \$3-4 billion in structural cost reductions by the end of 2026\."),
    M("asset sales", 2025, r"From 2024 through January 2026, the company has generated approximately \$9 billion of asset sales proceeds\."),
    M("Tengiz expansion", 2025, r"In 2025, TCO completed the Future Growth Project \(FGP\) at the Tengiz oil field, which increased crude oil production by 260,000 barrels per day with a total gross output of one million barrels of oil-equivalent per day\."),
    M("Venezuela", 2025, VENEZUELA.format(2025, "")),
    M("Middle East", "10-Q Q1 2026", r"Recent geopolitical conditions in the Middle East have impacted, and are expected to continue to impact, the company’s business\."),
    M("cost reductions", "release Q2 2026", r"the company achieved its structural cost reduction target six months early by capturing \$3 billion in annual run-rate savings\."),
    M("asset sales", "hesm", r"Chevron to divest its ownership interests in Hess Midstream and DJ Basin crude oil midstream assets in exchange for extended and improved Bakken midstream commercial terms"),
    M("Venezuela", "release Q3 2026", r"In Venezuela, Chevron’s joint ventures plan to invest \$7 billion over the next five years"),
]
MATTERS.sort(key=lambda m: m["published"])              # stable: statements of one filing keep their order

# ══════════════════════════════════════════════════════════════════
# 8. Append to the 2008-2021 sheet
# ══════════════════════════════════════════════════════════════════
F["_doc"] += (" 2022-2026 (gen_cvx_2022.py) only appends: the company's earnings per share excluding special items and foreign currency effects for 2021 to 2025, each from its Q4 release; "
              "FY2020 stays excluded though the Q4 2021 release recasts that year's figure to $0.09 (stated in the notes, never used); from Q1 2023 the releases give refined product sales and refinery "
              "inputs by U.S. and International only, so a print's worldwide figure is their sum, and capital expenditures without exploratory ones ('capex_name'); 'interim_updates' holds three later "
              "8-Ks on a quarter not yet released; 'ev_words' and the third item of 'theme_own_words' carry the 10-K's words on electric vehicles and artificial intelligence.")
F["sources"] = dict(sorted({**F["sources"], **SOURCES}.items(), key=lambda kv: int(kv[0][2:])))
for k, x in (("history_vintages", VINTAGES), ("prints", PRINTS), ("guides", GUIDES), ("dividends", DIVIDENDS), ("interim_updates", INTERIM),
             ("events", EVENTS), ("company_matters", MATTERS)):
    assert not F[k] or F[k][-1]["published"] < x[0]["published"], k
    assert [y["published"] for y in x] == sorted(y["published"] for y in x), k
    F[k] += x
for k, x in OLD.items():                               # every earlier fact unchanged
    if k == "_doc":
        assert F[k].startswith(x)
    elif isinstance(x, list):
        assert F[k][:len(x)] == x and all(y["published"] > "2021-12-31" for y in F[k][len(x):]), k
    elif k == "sources":
        assert all(F[k][i] == s for i, s in x.items()) and all(F[k][i]["published"] > "2021-12-31" for i in F[k] if i not in x)
    else:
        assert F[k] == x, k
used = json.dumps({k: v for k, v in F.items() if k != "sources"})
assert all(f'"{i}"' in used for i in SOURCES), [i for i in SOURCES if f'"{i}"' not in used]
out = dump(F)
with open(os.path.join(D, "CVX_2021.json"), "w", encoding="utf-8") as fh:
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
with open(os.path.join(D, "checklist_cvx_2022.json"), "w", encoding="utf-8") as fh:
    json.dump(ck, fh, indent=1, ensure_ascii=False)
print(f"checklist: {sum(len(v) for v in ck.values())} strings in {len(ck)} files; year-ago figures restated in a later release: {len(SEAMS)}")
for k, v in SEAMS.items():
    print("  ", *k, "now", v[0], "was", v[1])
