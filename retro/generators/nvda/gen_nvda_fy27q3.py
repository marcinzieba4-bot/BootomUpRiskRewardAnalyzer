#!/usr/bin/env python3
"""
Append NVIDIA's Q3 FY27 print and its Q4 FY27 outlook to retro/facts/NVDA.json (the NVDA gap fill of 2026-12-28).

    python3 -I retro/generators/nvda/gen_nvda_fy27q3.py RELEASE_ROWS COMMENTARY_ROWS TENQ_ROWS PRIOR_TENQ_ROWS CHECKLIST_OUT

RELEASE_ROWS     Q3 FY27 release, 8-K 0001045810-26-000088 ex.99.1 (edgar.py fetch: EX-99.1__q3fy27pr.rows.txt)
COMMENTARY_ROWS  the same 8-K's ex.99.2, the CFO commentary (EX-99.2__q3fy27cfocommentary.rows.txt): no fact enters from it; read to
                 assert that it repeats the outlook
TENQ_ROWS        Q3 FY27 10-Q, 0001045810-26-000101 (10-Q__nvda-20261025.rows.txt), filed late: no fact enters from it; read to assert
                 that every row the print takes from the release stands in it word for word
PRIOR_TENQ_ROWS  Q3 FY26 10-Q, 0001045810-25-000230 (10-Q__nvda-20251026.rows.txt): the year-ago inventories
CHECKLIST_OUT    the verbatim checklist for retro/tools/verbatim.py

Each figure is read from its own row, selected by label after its statement's heading; every rate is computed as in the earlier prints.
The year-ago quarter is checked against the Q3 FY26 print, and the nine months against Q1 + Q2 + Q3. The script refuses to run twice.
"""
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
FACTS = os.path.join(HERE, "..", "..", "facts", "NVDA.json")
TAXO = os.path.join(HERE, "..", "..", "taxonomy_eras.json")
rel_p, com_p, tenq_p, prior_p, check_out = sys.argv[1:6]
text = {p: open(p, encoding="utf-8").read().splitlines() for p in (rel_p, com_p, tenq_p, prior_p)}
checks = {p: [] for p in text}
rel = text[rel_p]


def row(label, n, start, path=rel_p):
    """The first row from `start` that is 'label | ' and n cells, kept for the checklist: the row and its figures."""
    for l in text[path][start:]:
        c = l.split(" | ")
        if c[0] == label and len(c) - 1 == n:
            checks[path].append(l)
            return l, [None if x == "—" else float(x.replace(",", "").replace("(", "-").replace(")", "")) for x in c[1:]]
    raise SystemExit(f"row not found: {label} ({n} cells)")


def quote(t, path=rel_p):
    if not any(t in l for l in text[path]):
        raise SystemExit(f"not found: {t}")
    checks[path].append(t)
    return t


# --- the release: columns Q3 FY27, Q3 FY26, nine months FY27, nine months FY26; the balance sheet 2026-10-25, 2026-01-25
ops = rel.index("CONDENSED CONSOLIDATED STATEMENTS OF INCOME")
assert rel[ops + 1:ops + 6] == ["(In millions, except per share data)", "(Unaudited)", "Three Months Ended | Nine Months Ended",
                                "October 25, | October 26, | October 25, | October 26,", "2026 | 2025 | 2026 | 2025"]
R, V = {}, {}
for k, label in (("sales", "Revenue"), ("gp", "Gross profit"), ("rd", "Research and development"),
                 ("sga", "Sales, general and administrative"), ("op", "Operating income"), ("eps", "Diluted")):
    R[k], V[k] = row(label, 4, ops)
R["shares"], V["shares"] = row("Diluted", 4, rel.index("Weighted average shares used in per share computation:", ops))
bs = rel.index("CONDENSED CONSOLIDATED BALANCE SHEETS")
assert rel[bs + 3:bs + 5] == ["October 25, | January 25,", "2026 | 2026"]
R["inv"], V["inv"] = row("Inventories", 2, bs)
cash = [row(l, 2, bs) for l in ("Cash and cash equivalents", "Marketable debt securities", "Marketable equity securities")]
debt = [row(l, 2, bs) for l in ("Long-term debt", "Short-term debt")]
R["cash"], R["debt"] = [c[0] for c in cash], [d[0] for d in debt]
assert debt[1][1][0] is None                                            # no short-term debt: the $1.0 billion of notes were repaid
inv0_row, inv0 = row("Inventories", 2, 0, prior_p)                      # checked below against the Q3 FY26 print

quote("today reported revenue for the third quarter ended October 25, 2026, of $115.8 billion, up 20% from the previous quarter and "
      "up 103% from a year ago")
returned = quote("During the third quarter of fiscal 2027, NVIDIA returned $28.1 billion to shareholders in the form of shares "
                 "repurchased and cash dividends.")
quote("NVIDIA will pay its next quarterly cash dividend of $0.25 per share on December 23, 2026, to all shareholders of record on "
      "December 2, 2026.")
nongaap = quote("These reconciliations adjust the related GAAP financial measures to exclude acquisition-related and other costs, "
                "other, legal settlement costs, gains/losses from equity securities, net, certain other income and expense, and the "
                "associated tax impact of these items where applicable.")
quote("Beginning in the first quarter of fiscal 2027, NVIDIA’s non-GAAP financial measures no longer exclude stock-based compensation expense.")
week = quote("NVIDIA’s outlook for the fourth quarter of fiscal 2027, which includes an additional week")
rev_q = quote("Revenue is expected to be $130.0 billion, plus or minus 3%.")
china = quote("NVIDIA is not assuming any Data Center compute revenue from China in its outlook.")
gm_q = quote("GAAP and non-GAAP gross margins are expected to be between 71.0% and 72.0%.")
quote("Introduced NVIDIA Rubin HPC, a new GPU in the Vera Rubin platform")
quote("Introduced DSX POD, a reference design for complete Vera Rubin AI factories")

# --- the CFO commentary repeats the outlook; the 10-Q repeats every row the print takes
quote("Outlook for the fourth quarter of fiscal 2027, which includes an additional week, is as follows:", com_p)
quote(rev_q, com_p)
quote(gm_q, com_p)
for r in [R[k] for k in ("sales", "gp", "rd", "sga", "op", "eps", "shares", "inv")] + R["cash"] + R["debt"]:
    if r not in text[tenq_p]:
        raise SystemExit(f"the 10-Q does not repeat: {r}")
    checks[tenq_p].append(r)
quote("Fiscal year 2027 is a 53-week year, and fiscal year 2026 was a 52-week year, both ending on the last Sunday in January.", tenq_p)
quote("The fourth quarter of fiscal year 2027 will be a 14-week quarter.", tenq_p)
quote("These material weaknesses did not result in a misstatement of our previously issued historical consolidated financial statements or "
      "the Condensed Consolidated Financial Statements for the fiscal quarter ended October 25, 2026.", tenq_p)

raw_facts = open(FACTS, encoding="utf-8").read()
F = json.loads(raw_facts)
assert json.dumps(F, indent=1, ensure_ascii=False) == raw_facts          # an append: nothing else in the file moves
P = {p["quarter"]: p for p in F["prints"]}
if "Q3 FY27" in P:
    raise SystemExit("Q3 FY27 is already in the fact sheet")
ago, q1, q2, q4 = P["Q3 FY26"], P["Q1 FY27"], P["Q2 FY27"], P["Q4 FY26"]
K = lambda x: x * 1000.0  # noqa: E731   ($ millions to $ thousands)
for k, key in (("sales", "sales_k"), ("gp", "gross_profit_k"), ("rd", "rd_k"), ("sga", "sga_k"), ("op", "op_income_k")):
    assert K(V[k][1]) == ago["raw"][key], (k, "the year-ago quarter differs from the Q3 FY26 print")
    nine = q1["raw"][key] + q2["raw"][key] + K(V[k][0])
    assert abs(nine - K(V[k][2])) <= 1000, (k, "the nine months differ from the three quarters", nine, V[k][2])
assert (V["eps"][1], V["shares"][1]) == (ago["eps_q"], ago["diluted_shares_m"]) and K(inv0[0]) == ago["raw"]["inventory_k"]
assert F["dividends"][-1]["quarterly"] == 0.25                           # the rate is unchanged: no new dividend entry
assert F["guides"][-1]["quarter"] == "Q3 FY27" and q4["raw"]["sales_k"] == 68127000.0

raw = {"sales_k": K(V["sales"][0]), "sales_prior_k": K(V["sales"][1]), "sales_prev_q_k": q2["raw"]["sales_k"],
       "gross_profit_k": K(V["gp"][0]), "gross_profit_prior_k": K(V["gp"][1]), "rd_k": K(V["rd"][0]), "rd_prior_k": K(V["rd"][1]),
       "sga_k": K(V["sga"][0]), "sga_prior_k": K(V["sga"][1]), "op_income_k": K(V["op"][0]), "op_income_prior_k": K(V["op"][1]),
       "inventory_k": K(V["inv"][0]), "inventory_prior_k": K(inv0[0])}
pct = lambda a, b: (b / a - 1) * 100  # noqa: E731
r1 = lambda x: round(x + 0.0, 1)  # noqa: E731
s, s0 = raw["sales_k"], raw["sales_prior_k"]
gm, gm0 = raw["gross_profit_k"] / s * 100, raw["gross_profit_prior_k"] / s0 * 100
om, om0 = raw["op_income_k"] / s * 100, raw["op_income_prior_k"] / s0 * 100
ox, ox0 = raw["rd_k"] + raw["sga_k"], raw["rd_prior_k"] + raw["sga_prior_k"]
grow, inv_g = pct(s0, s), pct(raw["inventory_prior_k"], raw["inventory_k"])
# the rates and per-share figures the release publishes must agree with the computed ones
quote("GAAP and non-GAAP gross margins were 74.8% and 74.9%, respectively")
assert (round(grow), round(pct(raw["sales_prev_q_k"], s)), round(gm, 1), round(gm0, 1), round(pct(ox0, ox))) == (103, 20, 74.8, 73.4, 57)
cash_m = sum(c[1][0] for c in cash)

base = "https://www.sec.gov/Archives/edgar/data/1045810/"
F["sources"]["NV180"] = {
    "published": "2025-11-20", "filed": "accepted 2025-11-19 16:36 ET, after the close; dated the next trading day",
    "title": "NVIDIA Q3 FY26 10-Q", "url": base + "000104581025000230/nvda-20251026.htm",
    "supports": "inventories at 2025-10-26, the year-ago quarter of Q3 FY27"}
F["sources"]["NV181"] = {
    "published": "2026-11-18", "filed": "accepted 2026-11-17 16:20 ET, after the close; dated the next trading day",
    "title": "NVIDIA Q3 FY27 results (8-K)", "url": base + "000104581026000088/q3fy27pr.htm",
    "supports": "Q3 FY27 statements and balance sheet; the Q4 FY27 outlook"}
F["prints"].append({
    "quarter": "Q3 FY27", "fy": 2027, "q": 3, "published": "2026-11-18", "source": "NV181", "release": "Nov 17",
    "release_time": "after the close on Nov 17: 8-K accepted 2026-11-17 16:20 ET; public before the open of the next trading day",
    "period_end": "2026-10-25", "raw": raw,
    "rows": {k: R[k] for k in ("sales", "gp", "rd", "sga", "op", "eps", "shares", "inv", "cash", "debt")}, "rows_unit": "$ millions",
    "inventory_prior_row": {"source": "NV180", "row": inv0_row},
    "sales_prev_q_row": {"source": "NV179", "row": q2["rows"]["sales"]}, "extra_sources": ["NV180", "NV179"],
    "sales_b": round(V["sales"][0] / 1000, 3), "sales_pct": r1(grow), "seq_pct": r1(pct(raw["sales_prev_q_k"], s)),
    "gross_margin": round(gm, 2), "gross_margin_bp": r1((gm - gm0) * 100), "op_margin": round(om, 2), "op_margin_bp": r1((om - om0) * 100),
    "opex_pct": r1(pct(ox0, ox)), "opex_gap_pp": r1(pct(ox0, ox) - grow), "inventory_b": round(V["inv"][0] / 1000, 3),
    "inventory_pct": r1(inv_g), "inventory_gap_pp": r1(inv_g - grow), "eps_q": V["eps"][0], "eps_q_prior": V["eps"][1],
    "diluted_shares_m": V["shares"][0], "cash_b": round(cash_m / 1000, 3), "ltd_b": round(debt[0][1][0] / 1000, 3),
    "debt_note": f"long-term debt ${debt[0][1][0]:,.0f}M",
    "sales_note": f"revenue ${V['sales'][0]:,.0f}M vs ${V['sales'][1]:,.0f}M a year earlier, ${raw['sales_prev_q_k'] / 1000:,.0f}M the quarter before",
    "inventory_note": f"inventories ${V['inv'][0]:,.0f}M (2026-10-25) vs ${inv0[0]:,.0f}M a year earlier (Q3 FY26 10-Q)",
    "eps_note": f"GAAP diluted EPS ${V['eps'][0]:.2f} vs ${V['eps'][1]:.2f}; from Q1 FY27 the release's non-GAAP figure includes stock-based "
                "compensation but still excludes acquisition-related costs, legal settlement costs and gains and losses from equity "
                f"securities ('{nongaap}'), and no fiscal-year figure on that basis is published, so it is not used",
    "shares_note": f"diluted shares {V['shares'][0]:,.1f}M", "next_print": "Q4 FY27 print (February)",
    "cash_return_text": f"'{returned}' (Q3 FY27 release)", "note": q2["note"], "fy_actual": None})
assert set(F["prints"][-1]) == set(q2) and set(F["prints"][-1]["rows"]) == set(q2["rows"])
prior = q4["raw"]["sales_k"] / 1000
level = [round(130000.0 * (1 - 3 / 100), 2), round(130000.0 * (1 + 3 / 100), 2)]
F["guides"].append({
    "fy": 2027, "published": "2026-11-18", "source": "NV181", "doc": "Q3 FY27 release", "quarter": "Q4 FY27", "level_stated": True,
    "level_center_m": 130000.0, "level_pm_pct": 3.0, "level_m": level, "prior_label": "Q4 FY26", "prior_sales_m": int(prior),
    "prior_source": "NV176", "yoy_pct": [r1(pct(prior, x)) for x in level], "quote": rev_q,
    "display": f"'{week}' (the year-ago quarter had no additional week; the guide is used as published); '{china}'; '{gm_q}'"})
assert set(F["guides"][-1]) == set(F["guides"][-2])
with open(FACTS, "w", encoding="utf-8") as fh:
    fh.write(json.dumps(F, indent=1, ensure_ascii=False))

# anachronism list: the two product names first used in this release, inserted as text after NVDA's last entry (a hand-formatted file)
taxo = open(TAXO, encoding="utf-8").read()
if '"term": "Rubin HPC"' not in taxo:
    i = taxo.index('"term": "Omniverse"')
    j = taxo.index("   },\n", i) + len("   },\n")
    taxo = taxo[:j] + """   {
    "term": "Rubin HPC",
    "first_seen": "2026-11-18",
    "note": "NVIDIA's GPU for scientific computing; first in an NVIDIA filing in its Q3 FY27 earnings 8-K (accepted 2026-11-17 16:20 ET, after the close, so it counts from the next trading day), EDGAR full-text search"
   },
   {
    "term": "DSX POD",
    "first_seen": "2026-11-18",
    "note": "NVIDIA's reference design for modular Vera Rubin AI factories; first in an NVIDIA filing in the same 8-K, EDGAR full-text search"
   },
""" + taxo[j:]
    json.loads(taxo)
    with open(TAXO, "w", encoding="utf-8") as fh:
        fh.write(taxo)
json.dump(checks, open(check_out, "w"), indent=1, ensure_ascii=False)
print(json.dumps([F["prints"][-1], F["guides"][-1]], indent=1, ensure_ascii=False))
