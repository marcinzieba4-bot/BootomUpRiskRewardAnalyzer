#!/usr/bin/env python3
"""
Append Walmart's Q3 FY27 print and its raised fiscal 2027 guide to retro/facts/WMT.json (the WMT gap fill of 2026-12-28).

    python3 -I retro/generators/wmt/gen_wmt_fy27q3.py RELEASE_ROWS CHECKLIST_OUT

RELEASE_ROWS   the converted Q3 FY27 release, 8-K 0000104169-26-000168 ex.99.1 (edgar.py fetch: EX-99.1__earningsreleasefy27q3.rows.txt)
CHECKLIST_OUT  the verbatim checklist written for retro/tools/verbatim.py

Each raw figure is read from its own row by label, every rate is computed from those figures as in the earlier prints and compared with
the rate the release publishes, the year-ago quarter is compared with the Q3 FY26 print the fact sheet already holds, and each quotation
must be in the release. The script refuses to run twice.
"""
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
FACTS = os.path.join(HERE, "..", "..", "facts", "WMT.json")
rel_path, check_out = sys.argv[1:3]
text = open(rel_path, encoding="utf-8").read()
rel = text.splitlines()
checks = []


def num(c):
    return None if c in ("—", "", "NP", "NM", "N/A") else (-1 if c.startswith("(") else 1) * float(c.strip("()$%").replace(",", ""))


def row(label, start, n):
    """the first line from `start` that is 'label | ...' with n cells after the label, kept for the checklist"""
    for l in rel[start:]:
        if l.startswith(label + " | ") and len(l.split(" | ")) - 1 == n:
            checks.append(l)
            return l, l.split(" | ")[1:]
    raise SystemExit(f"row not found: {label}")


def quote(s):
    assert s in text, s
    checks.append(s)
    return s


def at(s, start=0):
    return next(i for i in range(start, len(rel)) if rel[i].startswith(s))


i_is = at("Walmart Inc. Condensed Consolidated Statements of Income")
i_bs = at("Walmart Inc. Condensed Consolidated Balance Sheets")
i_cf = at("Walmart Inc. Condensed Consolidated Statements of Cash Flows")
i_seg = at("Walmart Inc. Supplemental Financial Information")
i_us, i_int, i_sam = at("Walmart U.S. | % of Net Sales1", i_seg), at("Walmart International", i_seg), at("Sam’s Club U.S.", i_seg)
i_comp = at("U.S. comparable sales results")
i_cc = at("Walmart International | Consolidated | Walmart International | Consolidated")
i_adj = at("Three Months Ended October 31,", i_cc + 1)
i_eps = at("Three Months Ended October 31, 20261")
i_eps0 = at("Three Months Ended October 31, 20251")

# statement of income: this quarter, the year-ago quarter, percent change, then nine months
quote("(Amounts in millions, except per share data) | 2026 | 2025 | Percent Change | 2026 | 2025 | Percent Change")
inc = lambda label, n=6: [int(num(c)) for c in row(label, i_is, n)[1][:2]]
ns, ns0 = inc("Net sales")
other, other0 = inc("Membership and other income")
cogs, cogs0 = inc("Cost of sales")
sga, sga0 = inc("Operating, selling, general and administrative expenses")
op, op0 = inc("Operating income")
sh = int(num(row("Diluted", i_is, 4)[1][0]))
eps, eps0 = [num(c) for c in row("Diluted net income per common share attributable to Walmart", i_is, 8)[1][:2]]
div = num(row("Dividends declared per common share", i_is, 4)[1][2])
sales_stated = num(row("Net sales", i_is, 6)[1][2])
quote("October 31, | January 31, | October 31,")
cash = num(row("Cash and cash equivalents", i_bs, 3)[1][0])
inv, _, inv0 = [int(num(c)) for c in row("Inventories", i_bs, 3)[1]]
quote("Nine Months Ended")
buyback = -int(num(row("Purchase of Company stock", i_cf, 2)[1][0]))
# segments: this quarter, NP, the year-ago quarter, NP, percent change
segs = []
for name, i in (("Walmart U.S.", i_us), ("Walmart International", i_int), ("Sam's Club U.S.", i_sam)):
    c = row("Net sales", i, 10)[1]
    v, v0, g = num(c[0]), num(c[2]), num(c[4])
    assert round((v / v0 - 1) * 100, 1) == g, name
    segs.append([name, round(v / 1000, 3), g])
assert sum(round(s[1] * 1000) for s in segs) == ns
# comparable sales: with fuel, without fuel, fuel impact; this year first. No Total U.S. row
quote("With Fuel | Without Fuel | Fuel Impact")
quote("10/30/2026 | 10/31/2025 | 10/30/2026 | 10/31/2025 | 10/30/2026 | 10/31/2025")
comp_us, comp_sam = row("Walmart U.S.", i_comp, 6)[0], row("Sam’s Club U.S.", i_comp, 6)[0]
assert "Total U.S." not in text, "the release gives a Total U.S. figure: use it"
# constant currency: consolidated is the second pair of each half
i_nsc = at("Net sales:", i_cc)
cc = row("Currency exchange rate fluctuations", i_nsc, 8)[1]
currency = -int(num(cc[2]))
ns_cc, lc_stated = [num(c) for c in row("Net sales (cc)", i_nsc, 8)[1][2:4]]
assert ns - currency == ns_cc
# adjusted operating income: International 2026, 2025, then consolidated 2026, 2025
quote("(Dollars in millions) | 2026 | 2025 | 2026 | 2025")
sbc = int(num(row("Incremental non-cash share-based compensation expense1", i_adj, 4)[1][3]))
legal = int(num(row("Certain legal matter2", i_adj, 4)[1][3]))
adj, adj0 = [int(num(c)) for c in row("Adjusted operating income", i_adj, 4)[1][2:4]]
row("Operating income, as reported", i_adj, 4)
assert adj == op and op0 + sbc + legal == adj0, "no operating one-off this quarter; the year-ago ones are the Q3 FY26 print's"
# adjusted EPS
gain = num(row("Unrealized and realized (gains) and losses on equity and other investments", i_eps, 4)[1][3])
adj_eps, adj_eps0 = num(row("Adjusted EPS", i_eps, 1)[1][0]), num(row("Adjusted EPS", i_eps0, 1)[1][0])
assert round(eps + gain, 2) == adj_eps
quote("•Adjusted EPS1 of $0.65 excludes the impact, net of tax, from a net loss of $0.03 on equity and other investments")
# the guide, each column by its own date
quote("Consolidated metric | Original from 2.19.2026 | As of 8.20.2026 | As of 11.19.26")
i_g = at("Consolidated metric")
g_ns, g_op, g_eps = (row(k, i_g, 3)[1] for k in ("Net sales (cc)", "Adj. operating income (cc)", "Adj. EPS"))
rng = lambda s: [float(x) for x in re.findall(r"\$?([\d.]+)(?:%| to|$)", s)]
quote("Net sales for FY27 are expected to grow 4.9% to 5.2% and adjusted operating income to grow 8.0% to 8.6%, all in constant currency")
quote("Adjusted EPS1 is expected to be $2.84 to $2.89 for FY27.")
quote("Fiscal year 2027")
assert "Q4 FY27" not in text and "fourth quarter" not in text.lower(), "a next-quarter guide: it needs its own field"
bbd = quote("Timing of BBD negatively affected net sales growth by about 500 bps with a corresponding benefit expected in Q4")

raw = open(FACTS, encoding="utf-8").read()
F = json.loads(raw)
assert json.dumps(F, indent=1, ensure_ascii=False) + "\n" == raw
if any(p["quarter"] == "Q3 FY27" for p in F["prints"]) or "WM116" in F["sources"]:
    raise SystemExit("Q3 FY27 is already in the fact sheet")
prior = next(p for p in F["prints"] if p["quarter"] == "Q3 FY26")
pr = prior["raw"]
assert (ns0, other0, cogs0, sga0, op0, inv0) == tuple(pr[k] for k in ("ns_m", "other_m", "cogs_m", "sga_m", "op_m", "inv_m"))
assert eps0 == prior["eps_q"] and op0 - adj0 == pr["op_oneoff_m"]
assert [s[0] for s in segs] == [s[0] for s in prior["segments"]]
assert div == round(max(F["dividends"], key=lambda d: d["published"])["quarterly"] * 4, 2), "the dividend changed: it needs its own entry"
last_g = F["guides"][-1]
assert rng(g_ns[1]) == last_g["rev_guide"] and rng(g_eps[1]) == last_g["eps_guide"], "the August column is the stored Q2 FY27 guide"
pct = round((ns / ns0 - 1) * 100, 1)
lc = round(((ns - currency) / ns0 - 1) * 100, 1)
gm, gm0 = (ns - cogs) / ns * 100, (ns0 - cogs0) / ns0 * 100
om, om0 = op / ns * 100, adj0 / ns0 * 100
ipct = round((inv / inv0 - 1) * 100, 1)
assert pct == sales_stated and lc == lc_stated and round((gm - gm0) * 100) == 28 and ipct == 8.1
quote("•Gross profit rate up 28 bps, led by Walmart U.S.")
quote("•Inventory of $70.6 billion, an increase of $5.3 billion, or 8.1%")

F["sources"]["WM116"] = {
    "published": "2026-11-19", "filed": "2026-11-19 06:58 ET, before the open",
    "title": "Walmart Q3 FY2027 results (8-K, Exhibit 99.1)",
    "url": "https://www.sec.gov/Archives/edgar/data/104169/000010416926000168/earningsreleasefy27q3.htm",
    "supports": f"Q3 FY27 results; FY27 net sales +{rng(g_ns[2])[0]}-{rng(g_ns[2])[1]}% cc, adjusted EPS "
                f"${rng(g_eps[2])[0]:.2f}-{rng(g_eps[2])[1]:.2f}; adjusted operating income"}
F["prints"].append({
    "quarter": "Q3 FY27", "fy": 2027, "q": 3, "published": "2026-11-19", "source": "WM116", "release": "Nov 19",
    "release_time": "before the open on Nov 19: 8-K accepted 06:58 ET", "period_end": "2026-10-31",
    "raw": {"ns_m": ns, "ns_prior_m": ns0, "other_m": other, "other_prior_m": other0, "cogs_m": cogs, "cogs_prior_m": cogs0,
            "sga_m": sga, "sga_prior_m": sga0, "op_m": op, "op_prior_m": op0, "inv_m": inv, "inv_prior_m": inv0,
            "diluted_shares_m": sh, "op_oneoff_prior_m": op0 - adj0},
    "sales_b": round(ns / 1000, 3), "sales_pct": pct, "gross_margin": round(gm, 2), "gross_margin_bp": round((gm - gm0) * 100, 1),
    "op_margin": round(om, 2), "op_margin_bp": round((om - om0) * 100, 1), "inventory_pct": ipct,
    "inventory_gap_pp": round(ipct - pct, 1), "comps_pct": None,
    "comps_note": "not reported: the release's U.S. comparable sales table has no Total U.S. row, and no other filing gives the figure "
                  f"(the segments, with fuel first: {comp_us}; {comp_sam})",
    "op_margin_note": f"against the year-ago quarter excluding ${sbc} million of incremental non-cash share-based compensation expense and a "
                      f"${-legal} million reversal of a legal accrual (the release's adjusted operating income of ${adj0:,} million for Q3 FY26)",
    "segments": segs, "eps_q": eps, "eps_q_prior": eps0, "diluted_shares_m": sh, "cash_b": round(cash / 1000, 3),
    "cash_return_text": f"Purchase of Company stock ${buyback:,}M in the nine months", "next_print": "Q4 FY27 print (mid-February)",
    "lc_pct": lc, "currency_m": currency, "lc_basis": "derived",
    "currency_note": f"currency exchange rate fluctuations of ${currency:,} million (favourable) (the release's constant-currency table)",
    "eps_note": f"reported; the company's adjusted ${adj_eps:.2f} excludes ${gain:.2f} of net losses on equity and other investments; "
                f"Walmart International: '{bbd}' (BBD: Flipkart's Big Billion Days)"})
F["guides"].append({
    "fy": 2027, "published": "2026-11-19", "source": "WM116", "doc": "Q3 FY27 release", "eps_guide": rng(g_eps[2]),
    "eps_guide_note": "adjusted", "rev_guide": rng(g_ns[2]), "rev_basis": "at constant currency", "rev_guide_note": f"'{g_ns[2]}'"})
with open(FACTS, "w", encoding="utf-8") as fh:
    fh.write(json.dumps(F, indent=1, ensure_ascii=False) + "\n")
json.dump({rel_path: list(dict.fromkeys(checks))}, open(check_out, "w", encoding="utf-8"), indent=1, ensure_ascii=False)
print(json.dumps(F["prints"][-1], indent=1, ensure_ascii=False))
print(json.dumps(F["guides"][-1], indent=1, ensure_ascii=False))
