#!/usr/bin/env python3
"""
Append Salesforce's Q3 FY27 print and its Q4 FY27 and FY27 guides to retro/facts/CRM.json (the CRM gap fill of 2026-12-28).

    python3 -I retro/generators/crm/gen_crm_fy27q3.py RELEASE_ROWS TENQ_ROWS PRIOR_RELEASE_ROWS CHECKLIST_OUT

RELEASE_ROWS        Q3 FY27 release, 8-K 0001108524-26-000258 ex.99.1 (edgar.py fetch: EX-99.1__crm-q3fy27xexhibit991.rows.txt)
TENQ_ROWS           Q3 FY27 10-Q, 0001108524-26-000260 (10-Q__crm-20261031.rows.txt): no fact enters from it; read to assert that
                    every row the print takes from the release stands in it word for word and that the dividend rate is unchanged
PRIOR_RELEASE_ROWS  Q4 FY26 release, 8-K 0001108524-26-000056 ex.99.1: the year-ago quarter's revenues of the Q4 FY27 guide
CHECKLIST_OUT       the verbatim checklist for retro/tools/verbatim.py

Each figure is read from its own row, selected by label after its statement's heading; every rate is computed as in the earlier
full-data prints (CRM 2022-2026). The year-ago quarter is checked against the Q3 FY26 print, the nine months against Q1 + Q2 + Q3,
the statement's own identities and the release's published rates against the computed ones. The script refuses to run twice.
"""
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
FACTS = os.path.join(HERE, "..", "..", "facts", "CRM.json")
TAXO = os.path.join(HERE, "..", "..", "taxonomy_eras.json")
rel_p, tenq_p, prior_p, check_out = sys.argv[1:5]
text = {p: open(p, encoding="utf-8").read().splitlines() for p in (rel_p, tenq_p, prior_p)}
checks = {p: [] for p in text}
rel = text[rel_p]


def row(label, n, start, path=rel_p):
    """The first row from `start` that is 'label | ' and n cells, kept for the checklist: the row and its figures."""
    for l in text[path][start:]:
        c = l.split(" | ")
        if c[0] == label and len(c) - 1 == n:
            checks[path].append(l)
            return l, [float(x.replace(",", "").replace("(", "-").replace(")", "")) for x in c[1:]]
    raise SystemExit(f"row not found: {label} ({n} cells)")


def quote(t, path=rel_p):
    if not any(t in l for l in text[path]):
        raise SystemExit(f"not found: {t}")
    checks[path].append(t)
    return t


# --- the release: columns Q3 FY27, Q3 FY26, nine months FY27, nine months FY26; the balance sheet 2026-10-31, 2026-01-31
ops = rel.index("Condensed Consolidated Statements of Operations")
assert rel[ops + 1:ops + 5] == ["(in millions, except per share data)", "(Unaudited)",
                                "3 | Three Months Ended October 31, | Nine Months Ended October 31,", "2026 | 2025 | 2026 | 2025"]
R, V = {}, {}
for k, label in (("sub", "Subscription and support"), ("ps", "Professional services and other"), ("sales", "Total revenues"),
                 ("cost", "Total cost of revenues"), ("gp", "Gross profit"), ("rd", "Research and development"),
                 ("ms", "Sales and marketing"), ("ga", "General and administrative"), ("rs", "Restructuring"),
                 ("opex", "Total operating expenses"), ("op", "Income from operations"), ("eps", "Diluted net income per share (3)"),
                 ("shares", "Shares used in computing diluted net income per share")):
    R[k], V[k] = row(label, 4, ops)
for i in range(4):          # the identities the statement carries, in every column
    v = {k: x[i] for k, x in V.items()}
    assert v["sub"] + v["ps"] == v["sales"] and v["sales"] - v["cost"] == v["gp"], i
    assert v["rd"] + v["ms"] + v["ga"] + v["rs"] == v["opex"] and v["gp"] - v["opex"] == v["op"], i
bs = rel.index("Condensed Consolidated Balance Sheets")
assert rel[bs + 2] == "October 31, 2026 | January 31, 2026"
cash = [row(l, 2, bs) for l in ("Cash and cash equivalents", "Marketable securities")]
unearned_bs = row("Unearned revenue", 2, bs)
debt = [row(l, 2, bs) for l in ("Debt, current", "Noncurrent debt")]
assert debt[0][1][0] == 0
roll = next(i for i, l in enumerate(rel) if l.startswith("Unearned revenue, beginning of period"))
R["deferred_hdr"] = rel[roll - 1]
assert R["deferred_hdr"] == "2026 | 2025 | 2026 | 2025"
begin = row("Unearned revenue, beginning of period", 4, roll)[1]
moves = [row(l, 4, roll)[1] for l in ("Billings and other (1)", "Revenue recognized over time", "Revenue recognized at a point in time")]
R["deferred"], V["deferred"] = row("Unearned revenue, end of period", 4, roll)
assert all(begin[i] + sum(m[i] for m in moves) == V["deferred"][i] for i in range(4))
assert V["deferred"][0] == unearned_bs[1][0]

# --- the guides
quote("Q4 FY27 Guidance")
quote("Full Year FY27 Guidance")
q4, fy = rel.index("Q4 FY27 Guidance"), rel.index("Full Year FY27 Guidance")
assert q4 < fy and rel[q4 + 1] == rel[fy + 1] == "GAAP | Non-GAAP(1)"


def line(label, lo, hi):
    hit = [l for l in rel[lo:hi] if l.startswith(label + " | ")]
    assert len(hit) == 1, (label, hit)
    checks[rel_p].append(hit[0])
    return hit[0]


rev_q, eps_nq = line("Revenue", q4, fy), line("Diluted net income per share", q4, fy)
end = fy + 14
rev_fy, eps_fy, margin_fy = line("Revenue", fy, end), line("Diluted net income per share", fy, end), line("Operating margin", fy, end)
usd = lambda l: [float(x.strip().lstrip("$")) for x in l.split(" | ")[1].replace(" billion", "").split(" - ")]  # noqa: E731
level, rev_g, eps_g = [round(x * 1000, 2) for x in usd(rev_q)], usd(rev_fy), usd(eps_fy)
margin = float(margin_fy.split(" | ")[1].rstrip("%"))
quote("•Updates full year FY27 GAAP operating margin guidance to 20.0%, and maintains non-GAAP operating margin guidance of 34.3%")
quote("assumes no change to the value of our strategic investment portfolio as it is not possible to forecast future gains and losses")
gains = quote("During the three months ended October 31, 2026 and 2025, gains on strategic investments impacted GAAP diluted net income per "
              "share by $0.45 and $0.21")
quote("Salesforce Intelligence delivers sovereign intelligence that learns from every agent interaction")

# --- the 10-Q repeats every row the print takes, and the dividend rate
bare = lambda r: r.replace(" (3) | ", " | ")  # noqa: E731
for r in [R[k] for k in ("sub", "sales", "gp", "rd", "ms", "ga", "op", "shares", "deferred")] + [c[0] for c in cash] + [d[0] for d in debt] \
        + [R["rs"]]:
    if r not in text[tenq_p]:
        raise SystemExit(f"the 10-Q does not repeat: {r}")
    checks[tenq_p].append(r)
if bare(R["eps"]) not in text[tenq_p]:
    raise SystemExit("the 10-Q does not repeat the diluted EPS row")
checks[tenq_p].append(bare(R["eps"]))
quote("Three months ended October 31, 2026 | September 17, 2026 | October 8, 2026 | 0.440 | 375", tenq_p)

raw_facts = open(FACTS, encoding="utf-8").read()
F = json.loads(raw_facts)
assert json.dumps(F, indent=1, ensure_ascii=False) + "\n" == raw_facts          # an append: nothing else in the file moves
P = {p["quarter"]: p for p in F["prints"] if p.get("full_data")}
if "Q3 FY27" in P:
    raise SystemExit("Q3 FY27 is already in the fact sheet")
ago, q1, q2, q4p = P["Q3 FY26"], P["Q1 FY27"], P["Q2 FY27"], P["Q4 FY26"]
K = lambda x: x * 1000.0  # noqa: E731   ($ millions to $ thousands)
keys = (("sub", "sub_k"), ("sales", "sales_k"), ("gp", "gross_profit_k"), ("rd", "rd_k"), ("ms", "ms_k"), ("ga", "ga_k"), ("op", "op_income_k"))
for k, key in keys:
    assert K(V[k][1]) == ago["raw"][key], (k, "the year-ago quarter differs from the Q3 FY26 print")
    nine = q1["raw"][key] + q2["raw"][key] + K(V[k][0])
    assert abs(nine - K(V[k][2])) <= 1000, (k, "the nine months differ from the three quarters", nine, V[k][2])
assert (V["eps"][1], V["shares"][1]) == (ago["eps_q"], ago["diluted_shares_m"]) and K(V["deferred"][1]) == ago["raw"]["deferred_k"]
assert K(begin[0]) == q2["raw"]["deferred_k"] and F["dividends"][-1]["quarterly"] == 0.44      # the rate is unchanged: no new entry
assert F["guides"][-1]["quarter"] == "Q3 FY27"
prior_row = q4p["rows"]["sales"]
quote(prior_row, prior_p)
prior = q4p["raw"]["sales_k"] / 1000

raw = {}
for k, key in keys:
    raw[key], raw[key.replace("_k", "_prior_k")] = K(V[k][0]), K(V[k][1])
raw.update(deferred_k=K(V["deferred"][0]), deferred_prior_k=K(V["deferred"][1]), sales_prev_q_k=q2["raw"]["sales_k"])
assert list(raw) == list(q2["raw"]), (list(raw), list(q2["raw"]))
pct = lambda a, b: (b / a - 1) * 100  # noqa: E731
r1 = lambda x: round(x + 0.0, 1)  # noqa: E731
s, s0 = raw["sales_k"], raw["sales_prior_k"]
gm, gm0 = raw["gross_profit_k"] / s * 100, raw["gross_profit_prior_k"] / s0 * 100
om, om0 = raw["op_income_k"] / s * 100, raw["op_income_prior_k"] / s0 * 100
ox, ox0 = raw["rd_k"] + raw["ms_k"] + raw["ga_k"], raw["rd_prior_k"] + raw["ms_prior_k"] + raw["ga_prior_k"]
grow, sub_g, def_g = pct(s0, s), pct(raw["sub_prior_k"], raw["sub_k"]), pct(raw["deferred_prior_k"], raw["deferred_k"])
# the rates and per-share figures the release publishes must agree with the computed ones
quote("•Subscription and support revenue of $11.1 billion, up 14% Y/Y and in CC, including $454 million Informatica contribution")
quote("•Revenue of $11.6 billion, up 13% Y/Y and in CC, including $470 million Informatica contribution")
quote("•GAAP operating margin of 22.8% and non-GAAP operating margin of 36.4%")
quote("•GAAP diluted net income per share of $2.47, up 13% Y/Y and non-GAAP diluted net income per share of $4.14, up 27% Y/Y")
assert (round(sub_g), round(grow), round(om, 1), round(om0, 1), round(pct(V["eps"][1], V["eps"][0]))) == (14, 13, 22.8, 21.3, 13)
yoy = [r1(pct(prior, x)) for x in level]
quote("Revenue growth(2) | 8% - 10% | 9% - 10% CC, ($50M) Y/Y FX")
assert [round(x) for x in yoy] == [8, 10]
quote("Revenue growth(2) | 11% - 12% | Approximately 11% CC, $100M Y/Y FX")
assert [round(pct(41525.0, x * 1000)) for x in rev_g] == [11, 12]
cash_m = sum(c[1][0] for c in cash)

accepted = "2026-12-02 16:06 ET"
F["sources"]["CR109"] = {
    "published": "2026-12-03", "filed": f"accepted {accepted} (after the close)",
    "title": "Salesforce Q3 FY27 results (8-K ex. 99.1)",
    "url": "https://www.sec.gov/Archives/edgar/data/1108524/000110852426000258/crm-q3fy27xexhibit991.htm",
    "supports": "Q3 FY27 statements of operations, balance sheet and unearned revenue; the outlook"}
assert "CR77-CR108" in F["reduced_data"]["full_note"]
F["reduced_data"]["full_note"] = F["reduced_data"]["full_note"].replace("CR77-CR108", "CR77-CR109")
F["prints"].append({
    "quarter": "Q3 FY27", "fy": 2027, "q": 3, "published": "2026-12-03", "source": "CR109", "release": "Dec 2",
    "release_time": f"after the close on Dec 2: 8-K accepted {accepted}; public before the open of the next trading day 2026-12-03",
    "period_end": "2026-10-31", "raw": raw,
    "rows": {**{k: R[k] for k in ("sub", "sales", "gp", "rd", "ms", "ga", "op", "eps", "shares", "deferred", "deferred_hdr")},
             "cash": "; ".join(c[0] for c in cash), "notes": [debt[0][0], debt[1][0], R["rs"]]},
    "sales_prev_q_row": {"source": "CR108", "row": q2["rows"]["sales"]}, "extra_sources": ["CR108"],
    "sales_b": round(s / 1e6, 4), "sales_pct": r1(grow), "seq_pct": r1(pct(raw["sales_prev_q_k"], s)), "sub_pct": r1(sub_g),
    "deferred_b": round(raw["deferred_k"] / 1e6, 4), "deferred_pct": r1(def_g), "gross_margin": round(gm, 2),
    "gross_margin_bp": r1((gm - gm0) * 100), "op_margin": round(om, 2), "op_margin_bp": r1((om - om0) * 100),
    "opex_pct": r1(pct(ox0, ox)), "opex_gap_pp": r1(pct(ox0, ox) - grow), "eps_q": V["eps"][0], "eps_q_prior": V["eps"][1],
    "diluted_shares_m": V["shares"][0], "cash_b": round(cash_m / 1000, 3),
    "sales_note": f"revenues ${V['sales'][0]:,.0f}M vs ${V['sales'][1]:,.0f}M a year earlier, ${raw['sales_prev_q_k'] / 1000:,.0f}M the "
                  f"quarter before; subscription and support ${V['sub'][0]:,.0f}M vs ${V['sub'][1]:,.0f}M",
    "deferred_note": f"unearned revenue ${V['deferred'][0]:,.0f}M at the quarter end vs ${V['deferred'][1]:,.0f}M a year earlier (the "
                     "release's unearned revenue roll-forward; the balance sheet's current liability)",
    "eps_note": q2["eps_note"].replace("$4.29 vs $1.96", f"${V['eps'][0]:.2f} vs ${V['eps'][1]:.2f}"),
    "debt_note": f"debt ${debt[1][1][0] / 1000:.3f}B (noncurrent debt ${debt[1][1][0]:,.0f}M; the balance sheet)",
    "shares_note": f"diluted shares {V['shares'][0]:,.0f}M", "next_print": "Q4 FY27 print (February)", "full_data": True,
    "note": f"restructuring ${V['rs'][0]:.0f}M vs ${V['rs'][1]:.0f}M a year earlier, a separately stated operating line outside the opex "
            f"signal; '{gains}' (display)"})
new = F["prints"][-1]
assert list(new) == list(q2) and list(new["rows"]) == list(q2["rows"]) and "$2.47 vs $2.19" in new["eps_note"]
F["guides"].append({
    "fy": 2027, "published": "2026-12-03", "source": "CR109", "doc": "Q3 FY27 release", "quarter": "Q4 FY27", "level_stated": True,
    "level_m": level, "prior_label": "Q4 FY26", "prior_sales_m": prior, "prior_source": "CR105", "prior_row": prior_row, "yoy_pct": yoy,
    "quote": rev_q, "rev_guide_usd_b": rev_g, "rev_quote": rev_fy, "eps_guide": eps_g, "eps_quote": eps_fy,
    "eps_guide_note": "GAAP diluted EPS", "op_margin_guide_pct": [margin, margin], "margin_quote": margin_fy,
    "display": f"'{eps_nq}' (Q4 FY27 GAAP EPS)", "full_data": True})
assert list(F["guides"][-1]) == list(F["guides"][-2])
with open(FACTS, "w", encoding="utf-8") as fh:
    fh.write(json.dumps(F, indent=1, ensure_ascii=False) + "\n")

# anachronism list: the product name first used in this release, inserted as text after CRM's last entry (a hand-formatted file)
taxo = open(TAXO, encoding="utf-8").read()
if '"term": "Salesforce Intelligence"' not in taxo:
    i = taxo.index('"term": "Data 360"')
    j = taxo.index("   },\n", i) + len("   },\n")
    taxo = taxo[:j] + """   {
    "term": "Salesforce Intelligence",
    "first_seen": "2026-12-03",
    "note": "Salesforce's AI models offering; first in a Salesforce filing in its Q3 FY27 release (8-K accepted 2026-12-02 16:06 ET, after the close); EDGAR full-text search, CIK 1108524"
   },
""" + taxo[j:]
    json.loads(taxo)
    with open(TAXO, "w", encoding="utf-8") as fh:
        fh.write(taxo)
json.dump(checks, open(check_out, "w"), indent=1, ensure_ascii=False)
print(json.dumps([new, F["guides"][-1]], indent=1, ensure_ascii=False))
