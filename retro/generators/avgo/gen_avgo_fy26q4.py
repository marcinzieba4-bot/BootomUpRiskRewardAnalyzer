#!/usr/bin/env python3
"""
Append Broadcom's Q4 FY26 print, its Q1 FY27 revenue guide, the $0.72 dividend and the FY2026 10-K vintage and CLOUD event to
retro/facts/AVGO.json (the AVGO gap fill of 2026-12-28).

    python3 -I retro/generators/avgo/gen_avgo_fy26q4.py RELEASE_ROWS FORM8K_ROWS TENK26_ROWS Q3FY26_ROWS Q1FY26_ROWS CHECKLIST_OUT

RELEASE_ROWS   Q4 FY26 release, 8-K 0001730168-26-000089 ex.99.1 (EX-99.1__avgo-11012026x8kxex99.rows.txt)
FORM8K_ROWS    the same filing's 8-K (8-K__avgo-20261209.rows.txt): Item 8.01, the dividend
TENK26_ROWS    FY2026 10-K, 0001730168-26-000094 (10-K__avgo-20261101.rows.txt)
Q3FY26_ROWS    Q3 FY26 release, 0001730168-26-000076 ex.99.1: the previous quarter's revenue
Q1FY26_ROWS    Q1 FY26 release, 0001730168-26-000011 ex.99.1: the revenue the Q1 FY27 guide is read against
CHECKLIST_OUT  the verbatim checklist for retro/tools/verbatim.py

Each figure is read from its row, selected by label; every rate is computed by the rules of build_avgo.check_print and check_guide,
which the builder applies again. The vintage's earlier years come from the FY2025 vintage, which took each from the latest 10-K
that reported it; FY2016, a loss left out of the history, leaves the ten years.
"""
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
FACTS = os.path.join(HERE, "..", "..", "facts", "AVGO.json")
rel_p, f8k_p, k26_p, q3_p, q1_p, check_out = sys.argv[1:7]
L = lambda p: open(p, encoding="utf-8").read().splitlines()  # noqa: E731
rel, f8k, k26, q3, q1 = (L(p) for p in (rel_p, f8k_p, k26_p, q3_p, q1_p))
checks = {p: [] for p in (rel_p, f8k_p, k26_p, q3_p, q1_p)}


def row(lines, label, n, start, path):
    """The first row after line `start` with this label and n figures."""
    for l in lines[start:]:
        if l.startswith(label + " |") and len(l.split(" | ")) - 1 == n:
            checks[path].append(l)
            return [None if c == "—" else float(c.replace(",", "").replace("(", "-").replace(")", "").rstrip("%"))
                    for c in l.split(" | ")[1:]]
    raise SystemExit(f"row not found: {label} ({n} cells)")


def quote(lines, text, path):
    if not any(text in l for l in lines):
        raise SystemExit(f"not found: {text}")
    checks[path].append(text)
    return text


# --- the release: columns Q4 FY26, Q3 FY26, Q4 FY25, FY26, FY25
ops = rel.index("CONDENSED CONSOLIDATED STATEMENTS OF OPERATIONS — UNAUDITED")
quote(rel, "November 1,2026 | August 2,2026 | November 2,2025 | November 1,2026 | November 2,2025", rel_p)
R = lambda label, start=ops: [int(x) if x is not None else None for x in row(rel, label, 5, start, rel_p)]  # noqa: E731
sales, cogs, gp, rd, sga = R("Revenue"), R("Total cost of revenue"), R("Gross profit"), R("Research and development"), R("Selling, general and administrative")
op, pt, tax, ni = R("Operating income"), R("Income before income taxes"), R("Provision for (benefit from) income taxes"), R("Net income")
eps = row(rel, "Diluted", 5, rel.index("Net income per share:", ops), rel_p)
shares = R("Diluted", rel.index("Weighted-average shares used in per share calculations:", ops))
recon = rel.index("FINANCIAL RECONCILIATION: GAAP TO NON-GAAP — UNAUDITED")
acq, debt_ext, inv_loss, excise = (R(x, recon) for x in (
    "Acquisition-related costs", "Loss on debt extinguishment", "Losses on investments", "Excise tax benefit"))
restr = R("Restructuring and other charges", rel.index("Operating income on GAAP basis | 19,436 | 15,955 | 7,508 | 54,742 | 25,484", recon))
bs = rel.index("CONDENSED CONSOLIDATED BALANCE SHEETS — UNAUDITED")
quote(rel, "November 1,2026 | November 2,2025", rel_p)
inv = [int(x) for x in row(rel, "Inventory", 2, bs, rel_p)]
cash = int(row(rel, "Cash and cash equivalents", 2, bs, rel_p)[0])
ltd = int(row(rel, "Long-term debt", 2, bs, rel_p)[0])
cf = rel.index("CONDENSED CONSOLIDATED STATEMENTS OF CASH FLOWS — UNAUDITED")
cfo = R("Net cash provided by operating activities", cf)
capex = R("Purchases of property, plant and equipment", cf)
q_sales = quote(rel, "Revenue of $35.4 billion for the fourth quarter, up 97 percent from the prior year period", rel_p)
g_quote = quote(rel, "First quarter fiscal year 2027 revenue guidance of approximately $38.7 billion", rel_p)
quote(rel, g_quote + ", an increase of 100 percent from the prior year period", rel_p)
quote(rel, "First quarter fiscal year 2027 Non-GAAP operating income guidance of approximately 66 percent of projected revenue", rel_p)
quote(rel, "Quarterly common stock dividend increased by 11 percent from the prior quarter to $0.72 per share", rel_p)
quote(rel, "On September 30, 2026, the Company paid a cash dividend of $0.65 per share, totaling $3.1 billion.", rel_p)
quote(rel, "authorized aggregate share repurchases of up to $20 billion of its common stock through December 31, 2027", rel_p)
quote(rel, "today at 2:00 p.m. Pacific Time", rel_p)
quote(f8k, "the Board of Directors has declared a quarterly cash dividend on the Company’s common stock of $0.72 per share", f8k_p)
guide_m = 38700.0

# --- the figures the print and the guide are read against, from their own releases
q3_ops = q3.index("CONDENSED CONSOLIDATED STATEMENTS OF OPERATIONS — UNAUDITED")
q1_ops = q1.index("CONDENSED CONSOLIDATED STATEMENTS OF OPERATIONS — UNAUDITED")
# (the FY2026 releases to Q3 label the row "Net revenue"; the Q4 FY26 release and the FY2026 10-K say "Revenue")
q3_sales = int(row(q3, "Net revenue", 5, q3_ops, q3_p)[0])
q1_sales = int(row(q1, "Net revenue", 3, q1_ops, q1_p)[0])
assert q3_sales == sales[1]

# --- the 10-K: FY26, FY25, FY24
ko = k26.index("CONSOLIDATED STATEMENTS OF OPERATIONS")
quote(k26, "November 1,2026 | November 2,2025 | November 3,2024", k26_p)
K = lambda label, start=ko: [int(x) if x is not None else None for x in row(k26, label, 3, start, k26_p)]  # noqa: E731
k_sales, k_cogs, k_gp, k_op = K("Total revenue"), K("Total cost of revenue"), K("Gross profit"), K("Operating income")
k_pt, k_tax = K("Income from continuing operations before income taxes"), K("Provision for (benefit from) income taxes")
k_ni = K("Income from continuing operations")
k_eps = row(k26, "Income per share from continuing operations", 3, k26.index("Diluted income per share:", ko), k26_p)
k_sh = K("Diluted")
kcf = k26.index("CONSOLIDATED STATEMENTS OF CASH FLOWS")
k_cfo, k_capex = K("Net cash provided by operating activities", kcf), K("Purchases of property, plant and equipment", kcf)
seg = k26.index("13. Segment Information")
semi = K("Revenue", k26.index("Semiconductor solutions:", seg))
soft = K("Revenue", k26.index("Infrastructure software:", seg))
why1 = quote(k26, "We are a global infrastructure technology leader that designs, develops and supplies a broad range of semiconductor and "
                  "semiconductor-based solutions and infrastructure software solutions", k26_p)
why2 = quote(k26, "We have two reportable segments: semiconductor solutions and infrastructure software", k26_p)
why3 = quote(k26, "we operate a primarily outsourced manufacturing business model", k26_p)
why4 = quote(k26, "The markets in which we participate are highly competitive", k26_p)
why5 = quote(k26, "The semiconductor industry is highly cyclical", k26_p)
why6 = quote(k26, "The semiconductor industry is undergoing profound change due to AI", k26_p)
risk = quote(k26, "the shift to cloud-based IT solutions and services, such as hyperscale computing and related AI services, which may "
                  "adversely affect the timing and volume of sales of our non-AI semiconductor products for use in enterprise data centers", k26_p)
risk_s = quote(k26, "the shift to cloud-based IT solutions and services, such as hyperscale computing and related AI services", k26_p)
offer = quote(k26, "We offer a broad set of Ethernet switching and routing products that are optimized for enterprise and AI data center, "
                   "service provider and enterprise networks", k26_p)
quote(k26, "We operate on a 52- or 53-week fiscal year ending on the Sunday closest to October 31. The fiscal year ended November 1, 2026 "
           "was a 52-week year.", k26_p)
quote(k26, "On December 7, 2026, our Board of Directors declared a quarterly cash dividend of $0.72 per share on our common stock", k26_p)
# read for GENAI and left off the watch list: AI affects the software industry, no product is said to be substituted
quote(k26, "The infrastructure software solutions industry is highly competitive and we expect the advancement of AI to affect the industry "
           "and markets in which we compete.", k26_p)

# --- cross-checks
assert sales[0] - cogs[0] == gp[0] and sales[3] - cogs[3] == gp[3]
assert (sales[3], cogs[3], op[3], pt[3], tax[3], ni[3], eps[3], shares[3]) == (k_sales[0], k_cogs[0], k_op[0], k_pt[0], k_tax[0], k_ni[0], k_eps[0], k_sh[0])
assert (sales[4], op[4], eps[4], shares[4]) == (k_sales[1], k_op[1], k_eps[1], k_sh[1])
assert (cfo[3], capex[3]) == (k_cfo[0], k_capex[0])
assert semi[0] + soft[0] == k_sales[0] and semi[1] + soft[1] == k_sales[1]

text = open(FACTS, encoding="utf-8").read()
F, tail = json.loads(text), "\n" if text.endswith("\n") else ""
if "V125" in F["sources"]:
    raise SystemExit("the Q4 FY26 facts are already in the fact sheet")
prev = F["history_vintages"][-1]
P = {p["quarter"]: p for p in F["prints"][-5:]}
assert prev["fy_label"] == "FY25" and (prev["eps_normalized"]["2025"], prev["revenue_usd_b"]["2025"], prev["diluted_shares_m"]["2025"]) == \
       (k_eps[1], k_sales[1] / 1000, k_sh[1])
assert (prev["revenue_usd_b"]["2024"], prev["diluted_shares_m"]["2024"], k_eps[2], k_ni[2]) == (k_sales[2] / 1000, k_sh[2], 1.29, 6168)
assert [[g[0], g[1]] for g in prev["groups"]] == [["Semiconductor solutions", semi[1] / 1000], ["Infrastructure software", soft[1] / 1000]]
# the year is the four quarters' prints; Q4 FY25 is the year-ago column
assert sum(P[f"Q{i} FY26"]["raw"]["sales_m"] for i in (1, 2, 3)) + sales[0] == sales[3]
assert sum(P[f"Q{i} FY26"]["raw"]["op_income_m"] for i in (1, 2, 3)) + op[0] == op[3]
a = P["Q4 FY25"]["raw"]
assert (a["sales_m"], a["cogs_m"], a["rd_m"], a["sga_m"], a["op_income_m"], a["inventory_m"]) == (sales[2], cogs[2], rd[2], sga[2], op[2], inv[1])
assert P["Q1 FY26"]["raw"]["sales_m"] == q1_sales and P["Q3 FY26"]["raw"]["sales_m"] == q3_sales
# the distorted-year test: the listed one-off charges against the year's income
one_off = restr[3] + acq[3] + debt_ext[3] + inv_loss[3]
assert one_off < ni[3] / 2 and -excise[3] < ni[3] / 2

r1 = lambda x: round(x + 0.0, 1)  # noqa: E731
pct = lambda old, new: (new / old - 1) * 100  # noqa: E731
sp, opex, ip = pct(sales[2], sales[0]), pct(rd[2] + sga[2], rd[0] + sga[0]), pct(inv[1], inv[0])
gm, gm_p, om, om_p = (sales[0] - cogs[0]) / sales[0], (sales[2] - cogs[2]) / sales[2], op[0] / sales[0], op[2] / sales[2]
items = (f"${restr[3]}M of restructuring and other charges, a ${debt_ext[3]}M loss on debt extinguishment, ${inv_loss[3]}M of losses on "
         f"investments, ${acq[3]}M of acquisition-related costs and a ${-excise[3]}M excise tax benefit")
url = "https://www.sec.gov/Archives/edgar/data/1730168/"
F["sources"]["V125"] = {
    "published": "2026-12-10", "filed": "2026-12-09 16:17 ET (after the close)",
    "title": "Broadcom Inc. Q4 FY26 and FY2026 results (8-K, exhibit 99.1)", "url": url + "000173016826000089/avgo-11012026x8kxex99.htm",
    "supports": "Q4 FY26 (quarter ended November 1, 2026) and FY2026 statements of operations, balance sheet, diluted EPS and shares; the "
                "dividends paid and the common dividend raised to $0.72; a new share repurchase authorization of up to $20 billion; the FY2026 "
                "restructuring, loss on debt extinguishment, losses on investments and excise tax benefit (reconciliation); the first-quarter "
                "outlook (revenue of approximately $38.7 billion)"}
F["sources"]["V126"] = {
    "published": "2026-12-17", "filed": "2026-12-16 16:55 ET (after the close)", "title": "Broadcom Inc. FY2026 10-K",
    "url": url + "000173016826000094/avgo-20261101.htm",
    "supports": "FY2024-FY2026 statements of operations with diluted EPS from continuing operations and diluted shares (Item 6 reserved); "
                "FY2025-FY2026 net revenue by segment; cash flows; the FY2026 provision for income taxes ($6,789M); the dividend declared on "
                "December 7, 2026; business, competition and cyclicality wording; the shift to cloud-based IT named as a risk"}

F["prints"].append({
    "quarter": "Q4 FY26", "fy": 2026, "q": 4, "published": "2026-12-10", "source": "V125", "release": "Dec 9",
    "release_time": "after the close on Dec 9: accepted 16:17 ET; public before the open of the next trading day",
    "period_end": "2026-11-01",
    "raw": {"sales_m": sales[0], "sales_prior_m": sales[2], "sales_prev_q_m": sales[1], "cogs_m": cogs[0], "cogs_prior_m": cogs[2],
            "rd_m": rd[0], "rd_prior_m": rd[2], "sga_m": sga[0], "sga_prior_m": sga[2], "op_income_m": op[0], "op_income_prior_m": op[2],
            "inventory_m": inv[0], "inventory_prior_m": inv[1]},
    "sales_b": sales[0] / 1000, "sales_pct": r1(sp), "seq_pct": r1(pct(sales[1], sales[0])), "gross_margin": round(gm * 100, 2),
    "gross_margin_bp": r1((gm - gm_p) * 10000), "op_margin": round(om * 100, 2), "op_margin_bp": r1((om - om_p) * 10000),
    "opex_pct": r1(opex), "opex_gap_pp": r1(opex - sp), "inventory_b": inv[0] / 1000, "inventory_pct": r1(ip), "inventory_gap_pp": r1(ip - sp),
    "inventory_note": f"inventory ${inv[0]:,}M (November 1, 2026) vs ${inv[1]:,}M (November 2, 2025)",
    "eps_q": eps[0], "eps_q_prior": eps[2], "diluted_shares_m": shares[0], "cash_b": cash / 1000, "ltd_b": ltd / 1000,
    "sales_note": f"net revenue ${sales[0]:,}M vs ${sales[2]:,}M: '{q_sales}'",
    "eps_note": f"diluted EPS ${eps[0]:.2f} vs ${eps[2]:.2f} (net income per share; no discontinued operations)",
    "shares_note": f"diluted shares {shares[0]:,}M in Q4 FY26", "next_print": "Q1 FY27 print",
    "cash_return_text": "$0.65 a share paid on September 30, 2026 ($3.1 billion); the common dividend raised by 11 percent to $0.72; a new share "
                        f"repurchase authorization of up to $20 billion; long-term debt ${ltd:,}M at November 1, 2026",
    "fy_actual": {
        "fy": 2026, "fy_label": "FY26", "eps_normalized": eps[3], "revenue_usd_b": sales[3] / 1000, "diluted_shares_m": shares[3],
        "op_margin": round(op[3] / sales[3] * 100, 2),
        "op_margin_note": f"FY26 operating income ${op[3]:,}M / net revenue ${sales[3]:,}M (Q4 FY26 release)",
        "pretax_margin": round(pt[3] / sales[3] * 100, 2),
        "pretax_margin_note": f"FY26 income before income taxes ${pt[3]:,}M / ${sales[3]:,}M (Q4 FY26 release)",
        "gross_margin": round(gp[3] / sales[3] * 100, 2), "sales_growth": r1(pct(sales[4], sales[3])),
        "normalization_note": f"FY26 from the Q4 FY26 release: GAAP ${eps[3]:.2f}; its listed items ({items}) are a fraction of its "
                              f"${ni[3]:,}M net income (the AAPL FY2003 test and its mirror)"}})
yoy = r1((guide_m / q1_sales - 1) * 100)
F["guides"].append({
    "fy": 2027, "published": "2026-12-10", "source": "V125", "doc": "Q4 FY26 release", "quarter": "Q1 FY27", "level_stated": True,
    "level_m": [guide_m, guide_m], "prior_label": "Q1 FY26", "prior_sales_m": q1_sales, "prior_source": "V122", "yoy_pct": [yoy, yoy],
    "quote": g_quote,
    "display": "approximately $38.7 billion, 'an increase of 100 percent from the prior year period'; non-GAAP operating income approximately "
               "66 percent of projected revenue (non-GAAP)"})
F["dividends"].append({
    "published": "2026-12-10", "source": "V125", "quarterly": 0.72,
    "note": "$0.72 quarterly, raised by 11 percent, announced on December 9, 2026 with the Q4 FY26 results (8-K)"})
F["events"].append({
    "id": "V126", "published": "2026-12-17", "theme": "CLOUD", "kind": "cloud_company_acknowledged", "doc": "FY2026 10-K", "risk_quote": risk,
    "risk_short": f"'{risk_s}' may hurt its non-AI semiconductor sales into enterprise data centers",
    "offering": f"it sells into data centers itself: '{offer}'", "offering_short": "data-center Ethernet switching and routing"})

# --- the FY2026 vintage: the FY2025 one with FY2016 gone and FY2026 added
norm = prev["normalization"]


def swap(text, old, new):
    assert text.count(old) == 1, (text.count(old), old)
    return text.replace(old, new)


norm = swap(norm, "the ten years FY16-FY25", "the ten years FY17-FY26")
norm = swap(norm, "FY22 from the FY2024 10-K's, FY23-FY25 from the FY2025 10-K's",
            "FY22 from the FY2024 10-K's, FY23 from the FY2025 10-K's, FY24-FY26 from the FY2026 10-K's")
norm = swap(norm, "FY22-FY25 are on the basis of the 10-for-1 split of July 2024 as the FY2024 and FY2025 10-Ks report them",
            "FY22-FY26 are on the basis of the 10-for-1 split of July 2024 as the FY2024, FY2025 and FY2026 10-Ks report them")
i, j = norm.index("FY16 ($(4.57) from continuing operations"), norm.index("FY17 = GAAP $4.03")
norm = norm[:i] + norm[j:]
norm += f"; FY26 = GAAP ${k_eps[0]:.2f} from continuing operations (no discontinued operations); its listed items ({items}) are a fraction of its ${k_ni[0]:,}M net income"
years = [str(y) for y in range(2017, 2027)]
ext = lambda d, new: {**{y: d[y] for y in years if y in d}, "2026": new}  # noqa: E731
v = json.loads(json.dumps(prev))
v.update({
    "published": "2026-12-17", "sources": ["V126", "V121", "V116", "V111", "V106", "V101", "V95", "V1", "V2", "V3", "V124"], "fy_label": "FY26",
    "why": f"Broadcom: '{why1}', '{why2}', and '{why3}' (its own FY2026 10-K); '{why4}', '{why5}', and '{why6}': a cyclical and competitive "
           "risk, not an obsolescence one",
    "fiscal_year_ends": {"2024": "2024-11-03", "2025": "2025-11-02", "2026": "2026-11-01"},
    "eps_first_excluded": {}, "eps_normalized": ext(prev["eps_normalized"], k_eps[0]),
    "revenue_usd_b": ext(prev["revenue_usd_b"], k_sales[0] / 1000), "diluted_shares_m": ext(prev["diluted_shares_m"], k_sh[0]),
    "prev_fy_op_margin": round(k_op[0] / k_sales[0] * 100, 2),
    "prev_fy_op_margin_note": f"FY26 operating income ${k_op[0]:,}M / net revenue ${k_sales[0]:,}M (FY2026 10-K)",
    "prev_fy_pretax_margin": round(k_pt[0] / k_sales[0] * 100, 2),
    "prev_fy_pretax_margin_note": f"FY26 income from continuing operations before income taxes ${k_pt[0]:,}M / ${k_sales[0]:,}M (FY2026 10-K)",
    "prev_fy_gross_margin": round(k_gp[0] / k_sales[0] * 100, 2), "prev_fy_sales_growth": r1(pct(k_sales[1], k_sales[0])),
    "tax_rate": round(k_tax[0] / k_pt[0], 3),
    "tax_note": f"FY26 provision for income taxes ${k_tax[0]:,}M / income from continuing operations before income taxes ${k_pt[0]:,}M (FY2026 10-K)",
    "fcf_b": (k_cfo[0] + k_capex[0]) / 1000, "fcf_label": "FY26",
    "fcf_note": f"net cash provided by operating activities ${k_cfo[0]:,}M less purchases of property, plant and equipment ${-k_capex[0]:,}M",
    "prev_q_sales_pct": P["Q3 FY26"]["sales_pct"], "prev_q_label": "Q3 FY26", "prev_q_source": "V124",
    "dividend_annual": 2.88, "dividend_note": "$0.72 quarterly, declared on December 7, 2026 (FY2026 10-K)", "normalization": norm,
    "groups": [["Semiconductor solutions", semi[0] / 1000, r1(pct(semi[1], semi[0]))],
               ["Infrastructure software", soft[0] / 1000, r1(pct(soft[1], soft[0]))]],
    "groups_basis": "FY26 net revenue by segment (FY2026 10-K)"})
assert list(v) == list(prev)
assert v["eps_published"] == {y: d for y, d in prev["eps_published"].items() if y in years} and "2016" not in str(list(v["revenue_usd_b"]))
F["history_vintages"].append(v)
# some older lines hold \\u escapes; they are written back byte for byte
unescape = lambda l: re.sub(r"\\u([0-9a-f]{4})", lambda m: chr(int(m.group(1), 16)), l)  # noqa: E731
escaped = {unescape(l): l for l in text.split("\n") if re.search(r"\\u[0-9a-f]{4}", l)}
with open(FACTS, "w", encoding="utf-8") as fh:
    fh.write("\n".join(escaped.get(l, l) for l in json.dumps(F, indent=1, ensure_ascii=False).split("\n")) + tail)
json.dump(checks, open(check_out, "w", encoding="utf-8"), indent=1, ensure_ascii=False)
p = F["prints"][-1]
print({k: x for k, x in p.items() if k not in ("raw", "fy_actual")}, "\n", p["fy_actual"], "\n", F["guides"][-1], "\n", v)
