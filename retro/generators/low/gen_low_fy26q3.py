#!/usr/bin/env python3
"""
Append Lowe's Q3 FY26 print and its updated fiscal 2026 guide to retro/facts/LOW.json (the LOW gap fill of 2026-12-28).

    python3 -I retro/generators/low/gen_low_fy26q3.py RELEASE_ROWS INFOGRAPHIC_ROWS CHECKLIST_OUT

RELEASE_ROWS      the converted Q3 FY26 release, 8-K 0000060667-26-000126 ex.99.1 (edgar.py fetch: EX-99.1__exhibit991-10302026.rows.txt)
INFOGRAPHIC_ROWS  the same 8-K's ex.99.2, infographic and non-GAAP reconciliation (EX-99.2__exhibit992-10302026.rows.txt)
CHECKLIST_OUT     the verbatim checklist written for retro/tools/verbatim.py

Each raw figure is read from its own row by label, every rate is computed from those figures as in the earlier prints and compared
with the rate the filing publishes, and each quotation must be in its own exhibit. The script refuses to run twice.
"""
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
FACTS = os.path.join(HERE, "..", "..", "facts", "LOW.json")
rel_path, info_path, check_out = sys.argv[1:4]
rel_text, info = (open(p, encoding="utf-8").read() for p in (rel_path, info_path))
rel = rel_text.splitlines()
checks = {rel_path: [], info_path: []}


def row(label, n, start=0):
    """the first line from `start` that is 'label | ...' with n cells after the label, kept for the checklist"""
    for l in rel[start:]:
        if l.startswith(label + " | ") and len(l.split(" | ")) - 1 == n:
            checks[rel_path].append(l)
            return [None if c in ("—", "") else (-1 if c.startswith("(") else 1) * float(c.strip("()").replace(",", ""))
                    for c in l.split(" | ")[1:]]
    raise SystemExit(f"row not found: {label}")


def quote(text, path=rel_path):
    """a string that must be in its exhibit word for word"""
    assert text in (rel_text if path == rel_path else info), text
    checks[path].append(text)
    return text


def found(pattern, path=rel_path):
    """the one match of a pattern in its exhibit, as (whole string, its numbers)"""
    ms = list(re.finditer(pattern, rel_text if path == rel_path else info))
    assert len({m.group(0) for m in ms}) == 1, (pattern, [m.group(0) for m in ms])
    checks[path].append(ms[0].group(0))
    return [float(g.replace(",", "")) for g in ms[0].groups()]


i_is = rel.index("Consolidated Statements of Current Earnings and Accumulated Deficit (Unaudited)")
i_bs = rel.index("Consolidated Balance Sheets (Unaudited)")
i_cf = rel.index("Consolidated Statements of Cash Flows (Unaudited)")
quote("October 30, 2026 | October 31, 2025 | October 30, 2026 | October 31, 2025")
# statement of earnings: this quarter, % of sales, year-ago quarter, % of sales, then nine months
sales, _, sales_p, _ = row("Net sales", 8, i_is)[:4]
_, gm, _, gm_p = row("Gross margin", 8, i_is)[:4]
_, oi, _, oi_p = row("Operating income", 8, i_is)[:4]
_, intr, _, intr_p = row("Interest – net", 8, i_is)[:4]
_, pt, _, pt_p = row("Pre-tax earnings", 8, i_is)[:4]
shares = row("Weighted average common shares outstanding – diluted", 4, i_is)[0]
eps, eps_p = row("Diluted earnings per common share (1)", 4, i_is)[:2]
div = row("Cash dividends per share", 4, i_is)[0]
cash = row("Cash and cash equivalents", 2, i_bs)[0]
sti = row("Short-term investments", 2, i_bs)[0]
inv, inv_p = row("Merchandise inventory - net", 2, i_bs)
buyback = -row("Repurchases of common stock", 2, i_cf)[0]
adj_eps, adj_eps_p = row("Adjusted Diluted Earnings Per Share", 2)
# text of the release
stores, sq_ft = found(r"Lowe’s operated ([\d,]+) stores, representing ([\d.]+) million square feet of retail selling space")
comps, = found(r"— Comparable Sales Increased ([\d.]+)% —")
sales_stated, = found(r"— Total Sales Increased ([\d.]+)% —")
outlook = quote("We just delivered our sixth consecutive quarter of positive comp sales driven by continued growth across Pro, "
                "Online and Home Services.")
one_off = quote("In the third quarter of fiscal 2026, the Company recognized pre-tax expenses of $96 million consisting of "
                "intangible asset amortization related to the acquisitions of Artisan Design Group and Foundation Building Materials")
tariff = quote("Both diluted EPS and adjusted diluted EPS1 include a $0.34 positive impact from IEEPA tariff refunds.")
quote("For 6:00 a.m. ET Release")
# the infographic and its reconciliation: published margins and changes
gm_bp = -found(r"GROSS MARGIN -(\d+) basis points vs\. LY", info_path)[0]
oi_bp = -found(r"11\.3% OPERATING MARGIN -(\d+) basis points vs\. LY", info_path)[0]
adj_bp = -found(r"ADJ\. OPERATING MARGIN1 -(\d+) basis points vs\. LY ADJ\. OPERATING MARGIN", info_path)[0]
adj, adj_p = found(r"Adjusted Operating Margin, % of Sales ([\d.]+) % ([\d.]+) %", info_path)
oi_i, oi_ip = found(r"Operating Margin, % of Sales (11\.32) % (11\.92) %", info_path)
found(r"COMP SALES Q3 2026 RESULTS", info_path)
# the outlook, each line by its own words
g_sales, g_sales_prev = found(r"•Total sales of approximately \$([\d.]+) billion \(previously \$([\d.]+) billion\)")
g_comps, = found(r"•Comparable sales expected to be up approximately \+([\d.]+)% compared to prior year \(previously flat\)")
g_om, g_om_prev = found(r"•Operating income as a percentage of sales \(operating margin\) of approximately ([\d.]+)% \(previously ([\d.]+)%\)")
margin_quote = quote("Adjusted1 operating income as a percentage of sales (adjusted operating margin) of approximately 11.5%")
g_adj, = found(r"\(adjusted operating margin\) of approximately ([\d.]+)%")
quote("(previously 11.6%)")
g_tax, = found(r"•Effective income tax rate of approximately ([\d.]+)%")
g_eps, = found(r"•Diluted earnings per share of approximately \$([\d.]+)")
g_adj_eps, = found(r"•Adjusted1 diluted earnings per share of approximately \$([\d.]+)")
quote("•Net interest expense of approximately $1.5 billion (previously $1.6 billion)")
quote("•Capital expenditures of up to $2.5 billion")
basis = quote("The company is updating its outlook for fiscal year 2026 to reflect operational results for the first three quarters of "
              "the year as well as current demand trends and cost pressures across the business.")
quote("Our adjusted operating margin and adjusted diluted earnings per share guidance for fiscal 2026 excludes an expected 40 basis")
quote("points and $0.50 after tax impact, respectively, from intangible asset amortization.")

F = json.load(open(FACTS, encoding="utf-8"))
if any(p["quarter"] == "Q3 FY26" for p in F["prints"]) or "L169" in F["sources"]:
    raise SystemExit("Q3 FY26 is already in the fact sheet")
r1 = lambda x: round(x, 1)  # noqa: E731
bp = lambda a, b: round((a - b) * 100)  # noqa: E731
sales_pct, inv_pct = r1((sales / sales_p - 1) * 100), r1((inv / inv_p - 1) * 100)
ebit, ebit_p = round(pt + intr, 2), round(pt_p + intr_p, 2)
# cross-checks: derived against published, and the year-ago quarter against the print the fact sheet already holds
prior = next(p for p in F["prints"] if p["quarter"] == "Q3 FY25")
assert sales_pct == sales_stated and bp(gm, gm_p) == gm_bp and bp(adj, adj_p) == adj_bp and bp(oi, oi_p) == oi_bp
assert (oi, oi_p) == (oi_i, oi_ip) == (ebit, ebit_p), "EBIT margin (pre-tax + interest) equals the operating margin line"
assert (round(sales_p / 1000, 3), gm_p, adj_p, adj_eps_p) == (prior["sales_b"], prior["gross_margin"], prior["margins"]["operating margin"][0], prior["eps_q"])
assert div == max(F["dividends"], key=lambda d: d["published"])["quarterly"], "the dividend changed: it needs its own entry"
assert round(g_adj_eps - g_eps, 2) == 0.50 and round(g_adj - g_om, 1) == 0.4

BASE = "https://www.sec.gov/Archives/edgar/data/60667/000006066726000126/"
F["sources"]["L169"] = {
    "published": "2026-11-18", "filed": "2026-11-18 08:45 ET (before the open)", "title": "Lowe's Q3 2026 results (8-K ex.99.1)",
    "url": BASE + "exhibit991-10302026.htm",
    "supports": f"Q3 2026 results (diluted EPS ${eps}, adjusted ${adj_eps:.2f}, excluding $96 million of ADG and FBM intangible asset amortization; "
                f"both include a $0.34 positive impact from IEEPA tariff refunds; total sales +{sales_stated}%, comparable sales +{comps}%; "
                f"{stores:,.0f} stores, {sq_ft} million square feet) and the Fiscal Year 2026 Outlook: total sales of approximately ${g_sales} billion, "
                f"comparable sales up approximately {g_comps}%, operating margin of approximately {g_om}%, adjusted operating margin of approximately "
                f"{g_adj}%, net interest expense of approximately $1.5 billion, effective tax rate of approximately {g_tax}%, diluted EPS of "
                f"approximately ${g_eps}, adjusted diluted EPS of approximately ${g_adj_eps}, capital expenditures of up to $2.5 billion"}
F["sources"]["L170"] = {
    "published": "2026-11-18", "filed": "2026-11-18 08:45 ET (before the open)",
    "title": "Lowe's Q3 2026 results infographic and non-GAAP reconciliation (8-K ex.99.2)", "url": BASE + "exhibit992-10302026.htm",
    "supports": f"Q3 2026 gross margin '{gm_bp:.0f} basis points vs. LY'; adjusted operating margin {adj}%, '{adj_bp:.0f} basis points vs. LY' "
                f"({adj_p}% in Q3 2025; GAAP {oi}%, '{oi_bp:.0f} basis points vs. LY'); adjusted diluted EPS ${adj_eps:.2f}"}
F["prints"].append({
    "quarter": "Q3 FY26", "fy": 2026, "q": 3, "published": "2026-11-18", "source": "L169", "extra_sources": ["L170"], "release": "Nov 18",
    "release_time": "'For 6:00 a.m. ET Release', before the open (8-K accepted 08:45 ET)", "period_end": "2026-10-30",
    "sales_b": round(sales / 1000, 3), "sales_pct": sales_pct, "comps_pct": comps, "gross_margin": gm, "gross_margin_bp": bp(gm, gm_p),
    "gross_margin_note": f"{gm:.2f}% vs {gm_p:.2f}% of sales a year earlier (the release's percent-of-sales column; "
                         f"'{gm_bp:.0f} basis points vs. LY' in the earnings 8-K's infographic)",
    "margins": {"operating margin": [adj, bp(adj, adj_p)], "EBIT margin": [ebit, bp(ebit, ebit_p)]},
    "margins_note": f"operating margin adjusted, {adj}% against the prior year's adjusted {adj_p}% ({adj_bp:.0f}bp), as the earnings 8-K's infographic "
                    f"and reconciliation publish them, excluding $96 million of ADG and FBM intangible asset amortization (GAAP {oi}%, {oi_bp:.0f}bp); "
                    f"EBIT margin GAAP, no adjusted figure published: pre-tax + interest ({pt} + {intr} = {ebit}% vs {pt_p} + {intr_p} = {ebit_p}%)",
    "inventory_pct": inv_pct, "inventory_gap_pp": r1(inv_pct - sales_pct),
    "inventory_note": f"merchandise inventory ${inv:,.0f}M vs ${inv_p:,.0f}M a year earlier ({inv_pct:+}%), against net sales {sales_pct:+}%",
    "eps_q": adj_eps, "eps_q_prior": adj_eps_p, "diluted_shares_m": shares, "cash_b": round((cash + sti) / 1000, 3),
    "stores": int(stores), "sq_ft_m": sq_ft, "sq_ft_pct": None, "dividend_q": div, "outlook_short": outlook,
    "next_print": "Q4 FY26 print (late February)",
    "cash_return_text": f"repurchases ${buyback / 1000:.2f}B year to date (cash flow statement)",
    "eps_note": f"adjusted diluted EPS ${adj_eps:.2f} against an adjusted ${adj_eps_p:.2f}, as the company published them (GAAP ${eps} and ${eps_p}); "
                f"'{tariff}'; sales {sales_pct:+}%, as the release states it, including FBM and ADG",
    "one_off_note": one_off})
F["guides"].append({
    "fy": 2026, "published": "2026-11-18", "source": "L169", "doc": "Q3 FY26 release",
    "eps_guide": [g_adj_eps, g_adj_eps],
    "eps_guide_note": f"unchanged; adjusted diluted EPS, excluding the ADG and FBM intangible asset amortization, an expected $0.50 after tax (GAAP "
                      f"approximately ${g_eps}); '{basis}'",
    "rev_guide_usd_b": [g_sales, g_sales], "rev_guide_note": f"previously ${g_sales_prev} billion; no percentage stated",
    "comps_guide": [g_comps, g_comps], "op_margin_guide_pct": [g_adj, g_adj], "margin_def": "operating margin",
    "op_margin_guide_quote": margin_quote,
    "op_margin_guide_note": f"previously 11.6%; adjusted, excluding the ADG and FBM intangible asset amortization, an expected 40 basis points (GAAP "
                            f"{g_om}%, previously {g_om_prev}%); net interest expense of approximately $1.5 billion has no field",
    "tax_rate_guide": g_tax})
with open(FACTS, "w", encoding="utf-8") as fh:
    fh.write(json.dumps(F, indent=1, ensure_ascii=False))
json.dump({k: list(dict.fromkeys(v)) for k, v in checks.items()}, open(check_out, "w", encoding="utf-8"), indent=1, ensure_ascii=False)
print(json.dumps(F["prints"][-1], indent=1, ensure_ascii=False))
print(json.dumps(F["guides"][-1], indent=1, ensure_ascii=False))
