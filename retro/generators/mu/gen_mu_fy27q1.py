#!/usr/bin/env python3
"""
Append Micron's Q1 FY27 print and Q2 FY27 guide to retro/facts/MU.json (the MU gap fill of 2026-12-28).

    python3 -I retro/generators/mu/gen_mu_fy27q1.py RELEASE_ROWS TENQ_FY26Q1_ROWS CHECKLIST_OUT

RELEASE_ROWS      the converted Q1 FY27 release, 8-K 0000723125-26-000042 ex.99.1 (edgar.py fetch: EX-99.1__a2027q1ex991-pressrelease.rows.txt)
TENQ_FY26Q1_ROWS  the converted Q1 FY26 10-Q, 0000723125-25-000046 (10-Q__mu-20251127.rows.txt): the year-ago quarter's inventories
CHECKLIST_OUT     the verbatim checklist written for retro/tools/verbatim.py

Each raw figure is read from its own row, selected by its label as an exact line of the converted filing, and every rate is
computed from those figures as in the earlier prints. The script refuses to run twice (Q1 FY27 already present).
"""
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
FACTS = os.path.join(HERE, "..", "..", "facts", "MU.json")
rel_path, tenq_path, check_out = sys.argv[1:4]
rel = open(rel_path, encoding="utf-8").read().splitlines()
tenq = open(tenq_path, encoding="utf-8").read().splitlines()


def row(lines, label, n=None, start=0):
    """The first line from `start` that begins with 'label |' (and has n cells after the label, if given)."""
    for i in range(start, len(lines)):
        l = lines[i]
        if l.startswith(label + " |") and (n is None or len(l.split(" | ")) - 1 == n):
            return i, l
    raise SystemExit(f"row not found: {label}")


def nums(line):
    out = []
    for c in line.split(" | ")[1:]:
        c = c.strip().replace(",", "").replace("$", "")
        neg = c.startswith("(") and c.endswith(")")
        out.append(None if c in ("—", "") else (-1 if neg else 1) * float(c.strip("()")))
    return out


# the statement of operations, balance sheet: start after their headings so the highlights table is not read
i_ops = rel.index("CONSOLIDATED STATEMENTS OF OPERATIONS")
i_bs = rel.index("CONSOLIDATED BALANCE SHEETS")
R = {}
for key, label in (("sales", "Revenue"), ("gp", "Gross margin"), ("rd", "Research and development"),
                   ("sga", "Selling, general, and administrative"), ("op", "Operating income"),
                   ("tax", "Income tax (provision) benefit"), ("eps", "Diluted"), ("shares", "Diluted")):
    start = i_ops if key != "shares" else rel.index("Number of shares used in per share calculations", i_ops)
    _, R[key] = row(rel, label, 3, start)
i_tax = rel.index(R["tax"], i_ops)
R["pt"] = rel[i_tax - 1]                     # income before taxes: the unlabeled line above the tax row
assert re.fullmatch(r"[\d,]+ \| [\d,]+ \| [\d,]+", R["pt"]), R["pt"]
for key, label in (("inv", "Inventories"), ("cash", "Cash and equivalents"), ("sti", "Short-term investments"),
                   ("ltd", "Long-term debt"), ("cur", "Current debt")):
    _, R[key] = row(rel, label, 2, i_bs)
_, inv_prior_row = row(tenq, "Inventories", 2)

v = {k: nums(l) for k, l in R.items()}
sales, sales_prev_q, sales_prior = v["sales"]
gp, _, gp_prior = v["gp"]
rd, _, rd_prior = v["rd"]
sga, _, sga_prior = v["sga"]
op, _, op_prior = v["op"]
eps, _, eps_prior = v["eps"]
shares = v["shares"][0]
inv = v["inv"][0]
inv_prior = nums(inv_prior_row)[0]
cash, sti, ltd, cur = v["cash"][0], v["sti"][0], v["ltd"][0], v["cur"][0]
# cross-checks against the release's highlights (typed from the release, asserted against the statements)
assert (sales, sales_prev_q, sales_prior) == (63613, 54229, 13643)
assert (eps, eps_prior) == (41.19, 4.60) and inv_prior == 8205

gm, gm_p = gp / sales * 100, gp_prior / sales_prior * 100
om, om_p = op / sales * 100, op_prior / sales_prior * 100
sales_pct = (sales / sales_prior - 1) * 100
opex_pct = ((rd + sga) / (rd_prior + sga_prior) - 1) * 100
inv_pct = (inv / inv_prior - 1) * 100
r1 = lambda x: round(x, 1)  # noqa: E731
r2 = lambda x: round(x, 2)  # noqa: E731

F = json.load(open(FACTS, encoding="utf-8"))
if any(p["quarter"] == "Q1 FY27" for p in F["prints"]):
    raise SystemExit("Q1 FY27 is already in the fact sheet")
q2fy26 = next(p for p in F["prints"] if p["quarter"] == "Q2 FY26")

div = next(l for l in rel if l.startswith("For the first quarter of 2027"))
a = div.index("On December 17, 2026, Micron’s Board of Directors declared a quarterly dividend")
div_sentence = div[a:div.index("December 28, 2026.", a) + len("December 28, 2026.")]
assert div_sentence and div_sentence.endswith("December 28, 2026."), div_sentence
venue = next(l for l in rel if l.startswith("Further information regarding Micron’s business outlook"))
_, guide_row = row(rel, "Revenue", 2, rel.index("Business Outlook"))
m = re.fullmatch(r"Revenue \| \$(\d+\.\d) billion ± \$(\d+\.\d) billion \| \$\1 billion ± \$\2 billion", guide_row)
center, pm = float(m.group(1)) * 1000, float(m.group(2)) * 1000
_, gm_g = row(rel, "Gross margin", 2, rel.index("Business Outlook"))
_, eps_g = row(rel, "Diluted earnings per share", 2, rel.index("Business Outlook"))
_, opex_g = row(rel, "Operating expenses", 4, rel.index("RECONCILIATION OF GAAP TO NON-GAAP OUTLOOK"))

F["sources"]["MU188"] = {
    "published": "2026-12-18", "filed": "accepted 2026-12-17 16:02 ET (after the 16:00 ET close)",
    "title": "Micron Q1 FY27 results (8-K ex.99.1)",
    "url": "https://www.sec.gov/Archives/edgar/data/723125/000072312526000042/a2027q1ex991-pressrelease.htm",
    "supports": "Q1 FY27 revenue, gross margin, SG&A, R&D, operating income, diluted EPS and shares against the year-ago quarter; "
                "inventories, cash and debt; Q2 FY27 guidance"}
F["prints"].append({
    "quarter": "Q1 FY27", "fy": 2027, "q": 1, "published": "2026-12-18", "source": "MU188", "release": "Dec 17",
    "release_time": "after the close on Dec 17: 8-K accepted 2026-12-17 16:02 ET; public before the open of the next trading day",
    "period_end": "2026-12-03",
    "raw": {"sales_m": sales, "sales_prior_m": sales_prior, "sales_prev_q_m": sales_prev_q, "gross_profit_m": gp,
            "gross_profit_prior_m": gp_prior, "rd_m": rd, "rd_prior_m": rd_prior, "sga_m": sga, "sga_prior_m": sga_prior,
            "op_income_m": op, "op_income_prior_m": op_prior, "inventory_m": inv, "inventory_prior_m": inv_prior},
    "rows": {k: R[k] for k in ("sales", "gp", "sga", "rd", "op", "pt", "tax", "eps", "shares", "inv", "cash", "sti", "ltd", "cur")},
    "inventory_prior_row": {"source": "MU160", "row": inv_prior_row},
    "extra_sources": ["MU160"],
    "sales_b": round(sales / 1000, 3), "sales_pct": r1(sales_pct), "seq_pct": r1((sales / sales_prev_q - 1) * 100),
    "gross_margin": r2(gm), "gross_margin_bp": round((gm - gm_p) * 100, 1), "op_margin": r2(om),
    "op_margin_bp": round((om - om_p) * 100, 1), "opex_pct": r1(opex_pct), "opex_gap_pp": r1(opex_pct - sales_pct),
    "inventory_b": round(inv / 1000, 3), "inventory_pct": r1(inv_pct), "inventory_gap_pp": r1(inv_pct - sales_pct),
    "eps_q": eps, "eps_q_prior": eps_prior, "diluted_shares_m": shares, "cash_b": round((cash + sti) / 1000, 3),
    "ltd_b": round(ltd / 1000, 3), "debt_note": f"long-term debt ${ltd:,.0f}M and current debt ${cur:,.0f}M",
    "sales_note": f"revenue ${sales:,.0f}M vs ${sales_prior:,.0f}M a year earlier, ${sales_prev_q:,.0f}M the quarter before",
    "inventory_note": f"inventories ${inv:,.0f}M (2026-12-03) vs ${inv_prior:,.0f}M a year earlier (Q1 FY26 10-Q)",
    "eps_note": f"GAAP diluted EPS ${eps:.2f} vs ${eps_prior:.2f}", "shares_note": f"diluted shares {shares:.1f}M",
    "next_print": "Q2 FY27 print (the quarter ends in early March)",
    "cash_return_text": f"'{div_sentence}' (Q1 FY27 results (8-K ex.99.1))",
    "note": None, "outlook_venue": venue})
lo, hi = center - pm, center + pm
prior = q2fy26["raw"]["sales_m"]
F["guides"].append({
    "fy": 2027, "published": "2026-12-18", "source": "MU188", "doc": "Q1 FY27 results (8-K ex.99.1, Business Outlook)",
    "quarter": "Q2 FY27", "level_stated": True, "level_center_m": center, "level_pm_m": pm, "level_m": [lo, hi],
    "prior_label": "Q2 FY26", "prior_sales_m": prior, "prior_source": q2fy26["source"],
    "yoy_pct": [r1((lo / prior - 1) * 100), r1((hi / prior - 1) * 100)], "quote": guide_row,
    "display": "GAAP (non-GAAP) gross margin {} ({}), operating expenses {} ({}), diluted EPS {} ({})".format(
        gm_g.split(" | ")[1], gm_g.split(" | ")[2], opex_g.split(" | ")[1], opex_g.split(" | ")[4],
        eps_g.split(" | ")[1], eps_g.split(" | ")[2])})
with open(FACTS, "w", encoding="utf-8") as fh:
    fh.write(json.dumps(F, indent=1, ensure_ascii=False))
checklist = {rel_path: list(R.values()) + [div_sentence, venue, guide_row, gm_g, eps_g, opex_g,
                                            "which ended December 3, 2026"],
             tenq_path: [inv_prior_row]}
json.dump(checklist, open(check_out, "w"), indent=1, ensure_ascii=False)
print("Q1 FY27:", F["prints"][-1]["sales_pct"], "% revenue,", F["prints"][-1]["gross_margin"], "% GM, EPS", eps,
      "| guide Q2 FY27", F["guides"][-1]["level_m"], F["guides"][-1]["yoy_pct"])
