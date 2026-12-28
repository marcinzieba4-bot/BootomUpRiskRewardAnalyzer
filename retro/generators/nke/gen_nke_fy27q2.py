#!/usr/bin/env python3
"""
Append NIKE's Q2 FY27 print and the fiscal 2027 outlook of its release to retro/facts/NKE.json (the NKE gap fill of 2026-12-28).

    python3 -I retro/generators/nke/gen_nke_fy27q2.py RELEASE_ROWS INVESTOR_DAY_ROWS CHECKLIST_OUT

RELEASE_ROWS       Q2 FY27 release, 8-K 0000320187-26-000222 ex.99.1 (edgar.py fetch: EX-99.1__q2fy27exhibit991er.rows.txt)
INVESTOR_DAY_ROWS  Investor Day release, 8-K 0000320187-26-000207 ex.99.1 (EX-99.1__q2fy27exhibit991investorday.rows.txt): no fact
                   enters from it; read to assert that it leaves the fiscal 2027 range as it was, and for the strategy's name
CHECKLIST_OUT      the verbatim checklist for retro/tools/verbatim.py

Each figure is read from its own row, selected by label; every rate is computed as in the earlier prints. The year-ago quarter is
checked against the Q2 FY26 print, and the six months against Q1 FY27 plus Q2 FY27. The script refuses to run twice.
"""
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
FACTS = os.path.join(HERE, "..", "..", "facts", "NKE.json")
TAXO = os.path.join(HERE, "..", "..", "taxonomy_eras.json")
rel_p, inv_p, check_out = sys.argv[1:4]
rel, inv = (open(p, encoding="utf-8").read().splitlines() for p in (rel_p, inv_p))
checks = {rel_p: [], inv_p: []}


def row(label, n, start):
    """The first row from `start` that is 'label | ' and n cells: its figures (parentheses negative, percent and bps cells None)."""
    for l in rel[start:]:
        c = l.split(" | ")
        if c[0] == label and len(c) - 1 == n:
            checks[rel_p].append(l)
            return [None if x == "—" or x.endswith(("%", "bps")) else float(x.replace(",", "").replace("(", "-").replace(")", ""))
                    for x in c[1:]]
    raise SystemExit(f"row not found: {label} ({n} cells)")


def quote(lines, path, text):
    if not any(text in l for l in lines):
        raise SystemExit(f"not found: {text}")
    checks[path].append(text)
    return text


q = lambda t: quote(rel, rel_p, t)  # noqa: E731

# --- the release: columns Q2 FY27, Q2 FY26, change, six months FY27, six months FY26, change
ops = rel.index("CONSOLIDATED STATEMENTS OF INCOME")
q("(In millions, except per share data) | 11/30/2026 | 11/30/2025 | Change | 11/30/2026 | 11/30/2025 | Change")
sales = row("Revenues", 6, ops)
gp = row("Gross profit", 6, ops)
pt = row("Income before income taxes", 6, ops)
eps = row("Diluted", 4, ops)
shares = row("Diluted", 4, rel.index("Weighted average common shares outstanding:", ops))
dps = row("Dividends declared per common share", 4, ops)
bs = rel.index("CONSOLIDATED BALANCE SHEETS")
q("(Dollars in millions) | 11/30/2026 | 11/30/2025 | Change")
cash = row("Cash and equivalents", 3, bs)[0]
sti = row("Short-term investments", 3, bs)[0]
invt = row("Inventories", 3, bs)
div = rel.index("DIVISIONAL REVENUES")
lc_row = next(l for l in rel[div:] if l.startswith("TOTAL NIKE, INC. REVENUES | "))
checks[rel_p].append(lc_row)
cells = lc_row.split(" | ")[1:]               # revenue, year ago, reported change, change excluding currency, and the six months
assert len(cells) == 8 and cells[0] == "11,023" and cells[2:4] == ["-11%", "-11%"]
lc = float(cells[3].rstrip("%"))
q("Second quarter revenues were $11.0 billion, down 11 percent on a reported and currency-neutral basis")
returned = q("returned approximately $617 million to shareholders through dividends")
q("today reported fiscal 2027 financial results for its second quarter ended November 30, 2026")
q("beginning at approximately 2:00 p.m. PT on December 17, 2026")
q("primarily due to recognition of valuation allowance on deferred tax assets in China")
q("NIKE, Inc. is reaffirming its guidance for fiscal 2027 and continues to expect:")
words = [q("Revenues to decline in the high-single digit range"),
         q("Operating income to decline faster than revenue, resulting in an adjusted operating margin* of approximately 6 percent"),
         q("Effective tax rate to be in the mid-20 percent range, subject to changes in earnings mix and discrete tax items")]
rng = q("to be in the range of $1.15 to $1.35, which excludes approximately $0.15 of restructuring expenses related to Pace for fiscal 2027")
q("Adjusted diluted earnings per share* " + rng)

# --- the Investor Day release: the range is unchanged, so it adds no fact
quote(inv, inv_p, "NIKE, Inc. is reaffirming its guidance for fiscal 2027.")
quote(inv, inv_p, "adjusted EPS of $1.15 to $1.35, which excludes approximately $0.15 per share of restructuring expenses related to Pace")
quote(inv, inv_p, "NIKE, Inc. Announces Full Stride Ahead Strategy and 2031 Financial Framework at Investor Day")

F = json.load(open(FACTS, encoding="utf-8"))
P = {p["quarter"]: p for p in F["prints"]}
if "Q2 FY27" in P:
    raise SystemExit("Q2 FY27 is already in the fact sheet")
ago, q1 = P["Q2 FY26"], P["Q1 FY27"]
k = lambda x: round(x / 1000, 3)  # noqa: E731
assert (k(sales[1]), eps[1], k(invt[1]), shares[1]) == (ago["sales_b"], ago["eps_q"], ago["inventory_b"], ago["diluted_shares_m"])
assert round(q1["sales_b"] * 1000 + sales[0]) == sales[3]
assert q1["gross_margin_note"].startswith("gross profit $4,798M") and 4798 + gp[0] == gp[3]
assert q1["pretax_note"].startswith("income before income taxes $921M") and 921 + pt[0] == pt[3]
assert dps[0] == F["dividends"][-1]["quarterly"] == 0.41       # the rate is unchanged: no new dividend entry
assert F["guides"][-1]["eps_guide"] == [1.15, 1.35]

pct = lambda a, b: (a / b - 1) * 100  # noqa: E731
m = lambda a, i: a[i] / sales[i] * 100  # noqa: E731
F["sources"]["N158"] = {
    "published": "2026-12-18", "filed": "2026-12-17 16:15 ET (after the close)", "title": "NIKE Q2 FY27 results (8-K ex.99.1)",
    "url": "https://www.sec.gov/Archives/edgar/data/320187/000032018726000222/q2fy27exhibit991er.htm",
    "supports": "Q2 FY27 income statement and balance sheet; the fiscal 2027 outlook reaffirmed: revenues to decline in the high-single "
                "digit range, an adjusted operating margin of approximately 6 percent, adjusted diluted EPS of $1.15 to $1.35 excluding "
                "Pace restructuring expenses; dividends of $0.410 a share declared"}
F["prints"].append({
    "quarter": "Q2 FY27", "fy": 2027, "q": 2, "published": "2026-12-18", "source": "N158", "release": "Dec 17",
    "release_time": "after the close on Dec 17: 8-K accepted 16:15 ET; public before the open of the next trading day",
    "period_end": "2026-11-30", "sales_b": k(sales[0]), "sales_pct": round(pct(sales[0], sales[1]), 1),
    "sales_note": f"revenues ${sales[0]:,.0f}M vs ${sales[1]:,.0f}M", "lc_pct": lc,
    "lc_note": f"the release's revenue table: {cells[3]} excluding currency changes",
    "futures_pct": None, "futures_fx_pp": None, "futures_b": None, "futures_note": q1["futures_note"],
    "gross_margin": round(m(gp, 0), 2), "gross_margin_bp": round((m(gp, 0) - m(gp, 1)) * 100, 1),
    "gross_margin_note": f"gross profit ${gp[0]:,.0f}M / ${sales[0]:,.0f}M vs ${gp[1]:,.0f}M / ${sales[1]:,.0f}M",
    "pretax_margin": round(m(pt, 0), 2), "pretax_margin_bp": round((m(pt, 0) - m(pt, 1)) * 100, 1),
    "pretax_note": f"income before income taxes ${pt[0]:,.0f}M / ${sales[0]:,.0f}M vs ${pt[1]:,.0f}M / ${sales[1]:,.0f}M",
    "inventory_b": k(invt[0]), "inventory_pct": round(pct(invt[0], invt[1]), 1),
    "inventory_gap_pp": round(pct(invt[0], invt[1]) - pct(sales[0], sales[1]), 1),
    "inventory_note": f"inventories ${invt[0]:,.0f}M vs ${invt[1]:,.0f}M a year earlier",
    "eps_q": eps[0], "eps_q_prior": eps[1], "diluted_shares_m": shares[0], "cash_b": k(cash + sti),
    "cash_note": f"cash and equivalents ${cash:,.0f}M + short-term investments ${sti:,.0f}M",
    "next_print": "Q3 FY27 print (late March)", "cash_return_text": f"no repurchases in Q2 FY27: NIKE '{returned}'"})
assert set(F["prints"][-1]) == set(q1)
F["guides"].append({
    "fy": 2027, "published": "2026-12-18", "source": "N158", "doc": "Q2 FY27 release", "words": words,
    "eps_guide": [1.15, 1.35], "eps_guide_note": f"adjusted diluted EPS '{rng}'",
    "no_guide_text": "no FY27 revenue guide in numbers, and no guide for the pre-tax margin the signal uses"})
with open(FACTS, "w", encoding="utf-8") as fh:
    fh.write(json.dumps(F, indent=1, ensure_ascii=False))

# anachronism: the strategy named on the Investor Day, inserted as text after "Consumer Direct Acceleration" (a hand-formatted file)
taxo = open(TAXO, encoding="utf-8").read()
if '"term": "Full Stride Ahead"' not in taxo:
    anchor = """    "note": "NIKE's strategy announced with its Q4 FY20 results"
   },
"""
    assert taxo.count(anchor) == 1
    taxo = taxo.replace(anchor, anchor + """   {
    "term": "Full Stride Ahead",
    "first_seen": "2026-11-17",
    "note": "NIKE's strategy announced at its 2026 Investor Day (8-K accepted 2026-11-17 09:01 ET)"
   },
""")
    json.loads(taxo)
    with open(TAXO, "w", encoding="utf-8") as fh:
        fh.write(taxo)
json.dump(checks, open(check_out, "w"), indent=1, ensure_ascii=False)
print(json.dumps(F["prints"][-1], indent=1, ensure_ascii=False))
