#!/usr/bin/env python3
"""
Append Adobe's Q4 FY26 print, its full year and its Q1 FY27 and FY2027 targets to retro/facts/ADBE.json (the ADBE gap fill of
2026-12-28; retro/README.md, "ADBE 2026 (gap fill)").

    python3 retro/tools/edgar.py index 796343 DIR
    python3 retro/tools/edgar.py fetch 796343 DIR --from 2025-12-01 --to 2026-12-28 --forms 8-K 8-K/A 10-K
    python3 -I retro/generators/adbe/gen_adbe_fy26q4.py DIR            # appends; DIR/checklist_adbe_fy26q4.json
    python3 -I retro/generators/adbe/gen_adbe_fy26q4.py DIR --check    # compares with the committed sheet instead of writing it
    python3 -I retro/tools/verbatim.py DIR/checklist_adbe_fy26q4.json

The one filing that adds facts is the release, 8-K 0000796343-26-000177 ex. 99.1 (accepted 2026-12-09 16:05 ET). Each figure is read
from its own row after its statement's heading, in $ millions, and kept in $ thousands; every rate is computed as in gen_adbe_2226.py.
Asserted: the identities of the statement in all four columns, the year-ago quarter and year against the Q4 FY25 print, the year less
nine months against the Q3 FY26 print's nine-month columns, the revenue of the year-ago quarter of the Q1 FY27 target in its own release
(Q1 FY26), the release's published rates against the computed ones, and every earlier fact unchanged. The script refuses to run twice.
"""
import copy
import glob
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "..", "..", "facts", "ADBE.json")
DIR, CHECK = sys.argv[1], "--check" in sys.argv
START, SID, PUB = "2026-11-28", "AD139", "2026-12-10"
DOC_ADD = (" The Q4 FY26 print and its targets were added by retro/generators/adbe/gen_adbe_fy26q4.py (retro/README.md, 'ADBE 2026 (gap "
           "fill)'); every earlier fact unchanged.")

with open(OUT, encoding="utf-8") as fh:
    committed = fh.read()
F = json.loads(committed)
if CHECK:      # the sheet without this script's facts
    F["_doc"] = F["_doc"].replace(DOC_ADD, "")
    F["sources"].pop(SID)
    F["prints"] = [p for p in F["prints"] if p["published"] < START]
    F["guides"] = [g for g in F["guides"] if g["published"] < START]
    F["one_off_tests"].pop("2026")
    for k in ("fy_ends", "fy_end_sources"):
        F["fiscal_calendar"][k].pop("2026")
else:
    assert json.dumps(F, ensure_ascii=False, indent=1) + "\n" == committed
if any(p["quarter"] == "Q4 FY26" for p in F["prints"]) or SID in F["sources"]:
    raise SystemExit("Q4 FY26 is already in the fact sheet")
BASE = copy.deepcopy(F)


def rows_of(acc):
    hits = glob.glob(os.path.join(DIR, "eightk", acc, "EX-99.1__*.rows.txt"))
    assert len(hits) == 1, (acc, hits)
    return hits[0]


REL, Q1_REL = rows_of("0000796343-26-000177"), rows_of("0000796343-26-000048")
LINES = {}
for f in (REL, Q1_REL):
    with open(f, encoding="utf-8") as fh:
        LINES[f] = fh.read().splitlines()
L = LINES[REL]
checks = {REL: [], Q1_REL: []}


def note(s, path=REL):
    if s not in checks[path]:
        checks[path].append(s)
    return s


def quote(s, path=REL):
    assert any(s in ln for ln in LINES[path]), ("not found", s)
    return note(s, path)


def num(c):
    c = c.strip().replace(",", "").rstrip("%")
    return 0.0 if c == "—" else -float(c.strip("()")) if c.startswith("(") else float(c)


def row(label, n, start, nth=1):
    """The nth row from `start` that is 'label | ' and exactly n cells: the row and its figures."""
    k = 0
    for ln in L[start:]:
        c = ln.split(" | ")
        if c[0] == label and len(c) - 1 == n:
            k += 1
            if k == nth:
                return note(ln), [num(x) for x in c[1:]]
    raise SystemExit(f"row not found: {label} ({n} cells)")


# ── the statement of income: Q4 FY26, Q4 FY25, FY2026, FY2025 ──
inc = L.index("Condensed Consolidated Statements of Income")
HDR = note("November 27, 2026 | November 28, 2025 | November 27, 2026 | November 28, 2025")
assert [ln for ln in L[inc + 1:inc + 6] if ln][:3] == ["(In millions, except per share data; unaudited)", "Three Months Ended | Twelve Months Ended", HDR]
R, V = {}, {}
for k, lab in (("sales", "Total revenue"), ("cost", "Total cost of revenue"), ("gp", "Gross profit"), ("rd", "Research and development"),
               ("ms", "Sales and marketing"), ("ga", "General and administrative"), ("am", "Amortization of intangibles"),
               ("opex", "Total operating expenses"), ("op", "Operating income"), ("inv", "Investment gains (losses), net"),
               ("nonop", "Total non-operating income (expense), net"), ("pre", "Income before income taxes"),
               ("tax", "Provision for income taxes"), ("ni", "Net income"), ("eps", "Diluted net income per share"),
               ("shares", "Shares used to compute diluted net income per share")):
    R[k], V[k] = row(lab, 4, inc)
for i in range(4):
    v = {k: x[i] for k, x in V.items()}
    assert v["sales"] - v["cost"] == v["gp"] and v["rd"] + v["ms"] + v["ga"] + v["am"] == v["opex"] and v["gp"] - v["opex"] == v["op"], i
    assert v["op"] + v["nonop"] == v["pre"] and v["pre"] - v["tax"] == v["ni"], i
bs = L.index("Condensed Consolidated Balance Sheets")
assert note("November 27, 2026 | November 28, 2025") in L[bs:bs + 5]
cash, sti = row("Cash and cash equivalents", 2, bs), row("Short-term investments", 2, bs)
def1, def2 = row("Deferred revenue", 2, bs), row("Deferred revenue", 2, bs, nth=2)
debt = row("Debt", 2, next(i for i, ln in enumerate(L) if ln.startswith("Total current liabilities | ")))   # the long-term line

P = {p["quarter"]: p for p in F["prints"]}
ago, q3, q1 = P["Q4 FY25"], P["Q3 FY26"], P["Q1 FY26"]
K = lambda x: x * 1000.0
for k, key in (("sales", "sales_k"), ("gp", "gross_profit_k"), ("rd", "rd_k"), ("ms", "ms_k"), ("ga", "ga_k"), ("op", "op_income_k")):
    assert K(V[k][1]) == ago["raw"][key], (k, "the year-ago quarter differs from the Q4 FY25 print")
    nine = num(q3["rows"][k].split(" | ")[3])          # Q3 FY26's nine-month column
    assert abs(nine + V[k][0] - V[k][2]) <= 1, (k, "the year differs from nine months plus the quarter", nine, V[k])
assert V["eps"][1] == ago["eps_q"] and V["eps"][3] == ago["fy_actual"]["eps_normalized"]
assert round(V["sales"][3] / 1000, 6) == ago["fy_actual"]["revenue_usd_b"] and V["shares"][3] == ago["fy_actual"]["diluted_shares_m"]
deferred, deferred_prior = K(def1[1][0] + def2[1][0]), K(def1[1][1] + def2[1][1])
assert deferred_prior == ago["raw"]["deferred_k"]

r1, r2 = (lambda x: round(x + 0.0, 1)), (lambda x: round(x + 0.0, 2))
pct = lambda a, b: (b / a - 1) * 100
raw = {}
for k, key in (("sales", "sales"), ("gp", "gross_profit"), ("rd", "rd"), ("ms", "ms"), ("ga", "ga"), ("op", "op_income")):
    raw[key + "_k"], raw[key + "_prior_k"] = K(V[k][0]), K(V[k][1])
raw.update(deferred_k=deferred, deferred_prior_k=deferred_prior, sales_prev_q_k=q3["raw"]["sales_k"])
assert list(raw) == list(q3["raw"])
s, s0 = raw["sales_k"], raw["sales_prior_k"]
gm, gm0 = raw["gross_profit_k"] / s * 100, raw["gross_profit_prior_k"] / s0 * 100
om, om0 = raw["op_income_k"] / s * 100, raw["op_income_prior_k"] / s0 * 100
ox, ox0 = raw["rd_k"] + raw["ms_k"] + raw["ga_k"], raw["rd_prior_k"] + raw["ms_prior_k"] + raw["ga_prior_k"]
# the rates and per-share figures the release publishes agree with the computed ones
quote("•Adobe achieved record revenue of $6.87 billion in its fourth quarter of FY2026, which represents 11% year-over-year growth, or 10% in "
      "constant currency. Diluted earnings per share was $4.80 on a GAAP basis and $6.38 on a non-GAAP basis.")
quote("•Adobe achieved revenue of $26.64 billion in FY2026, which represents 12% year-over-year growth as reported or 11% in constant currency. "
      "Diluted earnings per share was $18.27 on a GAAP basis and $24.52 on a non-GAAP basis.")
assert (round(pct(s0, s)), round(pct(V["sales"][3], V["sales"][2])), V["eps"][0], V["eps"][2]) == (11, 12, 4.80, 18.27)
quote("fourth quarter and FY2026 ended Nov. 27, 2026")
rec = L.index("Non-GAAP Results")
restr = row("Restructuring and other related charges", 5, rec)
yr = lambda lab: row(lab, 5, rec)                      # columns: Q4 FY26, Q4 FY25, Q3 FY26, FY2026, FY2025
charges = [restr, yr("Impairment of goodwill"), yr("Acquisition-related expenses"), yr("Loss contingency")]
cash_k = K(cash[1][0] + sti[1][0])
accepted = "2026-12-09 16:05 ET"
new = {
    "quarter": "Q4 FY26", "fy": 2026, "q": 4, "published": PUB, "source": SID, "release": "December 9",
    "release_time": f"after the close on December 9: 8-K accepted {accepted}; public before the open of the next trading day {PUB}",
    "period_end": "2026-11-27", "raw": raw,
    "rows": {**{k: R[k] for k in ("sales", "gp", "rd", "ms", "ga", "op", "eps", "shares")}, "deferred": [def1[0], def2[0]],
             "cash": [cash[0], sti[0]], "debt": debt[0]},
    "deferred_prior_row": {"source": SID, "rows": [def1[0], def2[0]]},
    "sales_prev_q_row": {"source": q3["source"], "row": q3["rows"]["sales"]}, "extra_sources": [q3["source"]],
    "sales_b": round(s / 1e6, 4), "sales_pct": r1(pct(s0, s)), "seq_pct": r1(pct(raw["sales_prev_q_k"], s)),
    "deferred_b": round(deferred / 1e6, 4), "deferred_pct": r1(pct(deferred_prior, deferred)), "gross_margin": r2(gm),
    "gross_margin_bp": r1((gm - gm0) * 100), "op_margin": r2(om), "op_margin_bp": r1((om - om0) * 100), "opex_pct": r1(pct(ox0, ox)),
    "opex_gap_pp": r1(pct(ox0, ox) - pct(s0, s)), "eps_q": V["eps"][0], "eps_q_prior": V["eps"][1],
    "diluted_shares_m": V["shares"][0], "cash_b": round(cash_k / 1e6, 4),
    "sales_note": f"revenue ${s / 1000:,.1f}M vs ${s0 / 1000:,.1f}M a year earlier, ${raw['sales_prev_q_k'] / 1000:,.1f}M the quarter before",
    "deferred_note": f"deferred revenue ${deferred / 1000:,.1f}M (2026-11-27) vs ${deferred_prior / 1000:,.1f}M a year earlier, current and "
                     "long-term (the balance sheets)",
    "eps_note": f"GAAP diluted EPS ${V['eps'][0]:.2f} vs ${V['eps'][1]:.2f}", "shares_note": f"diluted shares {V['shares'][0]:,.1f}M",
    "next_print": "Q1 FY27 print (March)", "debt_note": f"debt ${debt[1][0]:,.1f}M (the balance sheet's long-term 'Debt' line)",
    "note": f"the quarter's operating income carries restructuring and other related charges, as published: '{restr[0]}' (the non-GAAP "
            "reconciliation, no line of its own in the statement of income)",
    "fy_actual": {
        "fy": 2026, "fy_label": "FY26", "eps_normalized": V["eps"][2], "revenue_usd_b": round(V["sales"][2] / 1000, 6),
        "diluted_shares_m": V["shares"][2],
        "normalization_note": f"FY26 GAAP diluted EPS ${V['eps'][2]:.2f} from the Q4 FY26 release (the statement of income's year column: "
                              f"'{R['eps']}')",
        "op_margin": r2(V["op"][2] / V["sales"][2] * 100),
        "op_margin_note": f"FY26 operating income ${V['op'][2]:,.1f}M / revenue ${V['sales'][2]:,.1f}M (Q4 FY26 release)",
        "pretax_margin": r2(V["pre"][2] / V["sales"][2] * 100),
        "pretax_margin_note": f"FY26 income before income taxes ${V['pre'][2]:,.1f}M / revenue ${V['sales'][2]:,.1f}M (Q4 FY26 release)",
        "gross_margin": r2(V["gp"][2] / V["sales"][2] * 100), "sales_growth": r1(pct(V["sales"][3], V["sales"][2])),
        "tax_rate": round(V["tax"][2] / V["pre"][2], 3),
        "tax_note": f"FY26 provision for income taxes ${V['tax'][2]:,.1f}M / pre-tax ${V['pre'][2]:,.1f}M",
        "rows": [R[k] for k in ("sales", "gp", "op", "pre", "tax", "eps", "shares")]}}
assert [k for k in new if k != "note"] == list(ago) and list(new["fy_actual"]) == list(ago["fy_actual"]) and list(new["rows"]) == list(ago["rows"])

# ── the one-off test (the AAPL FY2002 test and its mirror): every special item the release lists, the charges with no tax relief ──
tot, gain = sum(c[1][3] for c in charges), max(V["inv"][2], 0)
net = tot - gain * (1 - 0.21)
share = r1(net / (V["ni"][2] + net) * 100)
assert V["inv"][2] > 0 and abs(share) < 50
one_off = dict(charges_k=K(tot), gains_k=K(gain), net_income_k=K(V["ni"][2]), source=SID, share_of_net_income_without_pct=share,
               rows=[c[0] for c in charges] + [R["inv"], R["ni"]],
               note="the special charges of the release's non-GAAP reconciliation (restructuring, goodwill impairment, acquisition-related "
                    "expenses and a loss contingency), with no tax relief (an upper bound), less the statement of income's investment gains "
                    "after tax at the statutory rate, against net income without them")

# ── the targets ──
qh = L.index(quote("The following table summarizes Adobe’s first quarter FY2027 targets:"))
fh_ = L.index(quote("The following table summarizes Adobe’s FY2027 targets:"))
assert qh < fh_


def target(i):
    blk = [ln for ln in L[i + 1:i + 6] if ln][:2]
    m = re.fullmatch(r"Total revenue \| \$(\d+\.\d+) billion to \$(\d+\.\d+) billion", blk[0])
    e = re.fullmatch(r"Earnings per share\d \| GAAP: \$(\d+\.\d+) to \$(\d+\.\d+) \| (Non-GAAP: .*)", blk[1])
    note(blk[0]), note(blk[1])
    return blk[0], [round(float(x) * 1000, 1) for x in m.groups()], blk[1], [float(e.group(1)), float(e.group(2))], e.group(3)


def recon(label, eps):
    """The reconciliation's GAAP EPS row and GAAP operating margin row under the label's own tables."""
    i = next(j for j, ln in enumerate(L) if ln.startswith("(Shares in millions) | ") and ln.split(" | ")[1].replace(" ", "") == label)
    e = next(ln for ln in L[i:i + 6] if ln.startswith("GAAP diluted net income per share | "))
    assert [num(c) for c in e.split(" | ")[1:]] == eps, (label, e)
    j = next(j for j in range(i, i + 30) if L[j].startswith("GAAP operating margin | "))
    assert "Operating margin:" in L[j - 2:j] and any(ln.replace(" ", "") == label for ln in L[j - 4:j]), label
    return note(e), note(L[j])


rq, lvl, eq, eps_q, _ = target(qh)
rf, rev_fy, ef, eps_fy, ng_fy = target(fh_)
_, m_q = recon("FirstQuarterFiscal2027", eps_q)
e_row, m_row = recon("FiscalYear2027", eps_fy)
margin = num(m_row.split(" | ")[1])
prior_row = q1["rows"]["sales"]
quote(prior_row, Q1_REL)
prior = q1["raw"]["sales_k"] / 1000
base_m = V["sales"][2]
gp = [r1(pct(base_m, x)) for x in rev_fy]
week = quote("FY2027 is a 53-week fiscal year, with the additional week occurring in Q1. We expect the additional week to contribute approximately "
             "$520 million to Q1 and full-year revenue compared to a typical 52-week fiscal year.")
arr = quote("we expect ending ARR to grow approximately 3%, Creativity subscription revenue to be relatively flat year over year, Productivity "
            "subscription revenue to grow high single digits year over year and CXO subscription revenue to grow low double digits year over year.")
guide = {
    "fy": 2027, "published": PUB, "source": SID, "doc": "Q4 FY26 release", "quarter": "Q1 FY27", "level_stated": True, "level_m": lvl,
    "prior_label": "Q1 FY26", "prior_sales_m": round(prior, 3), "prior_source": q1["source"], "prior_row": prior_row,
    "yoy_pct": [r1(pct(prior, x)) for x in lvl], "quote": rq, "display": f"{eq}; '{m_q}' (a quarter's margin, display only)",
    "eps_guide": eps_fy, "eps_quote": ef, "eps_row": e_row, "eps_non_gaap": ng_fy, "eps_guide_note": "GAAP diluted EPS, a range, as published",
    "rev_guide_pct": gp, "rev_quote": rf, "op_margin_guide_pct": [margin, margin], "margin_row": m_row,
    "note": f"'{week}': the Q1 FY27 target includes the 14-week quarter, as published; FY2027 revenue ${rev_fy[0]:,.0f}-{rev_fy[1]:,.0f}M is "
            f"{gp[0]:+.1f}% to {gp[1]:+.1f}% on FY2026's ${base_m / 1000:.3f}B ({SID}) (the segment bridge only); '{arr}' (words, display "
            "only); the fiscal year's GAAP operating margin from the filed reconciliation of the targets' non-GAAP operating margin, a "
            "guided step (the ACN rule)"}
assert set(guide) == set(next(g for g in F["guides"] if g["doc"] == "Q4 FY25 release"))

# ── append ──
F["_doc"] += DOC_ADD
F["sources"][SID] = dict(
    published=PUB, filed=f"accepted {accepted} (after the close); public before the open of {PUB}",
    title="Adobe Q4 FY26 earnings release (8-K exhibit 99.1)",
    url="https://www.sec.gov/Archives/edgar/data/796343/000079634326000177/0000796343-26-000177.txt",
    supports="the Q4 FY26 statement of income and balance sheet; the next quarter's targets; the fiscal year's targets")
F["fiscal_calendar"]["fy_ends"]["2026"], F["fiscal_calendar"]["fy_end_sources"]["2026"] = "2026-11-27", SID
F["prints"].append(new)
F["guides"].append(guide)
F["one_off_tests"]["2026"] = one_off
for k in BASE:
    if k in ("prints", "guides"):
        assert F[k][:-1] == BASE[k], k
    elif k in ("sources", "one_off_tests"):
        assert {x: v for x, v in F[k].items() if x not in (SID, "2026")} == BASE[k], k
    elif k not in ("_doc", "fiscal_calendar"):
        assert F[k] == BASE[k], k
out = json.dumps(F, ensure_ascii=False, indent=1) + "\n"
with open(os.path.join(DIR, "checklist_adbe_fy26q4.json"), "w", encoding="utf-8") as fh:
    json.dump(checks, fh, ensure_ascii=False, indent=1)
if CHECK:
    print("fact sheet matches" if out == committed else "fact sheet DIFFERS")
    sys.exit(out != committed)
with open(OUT, "w", encoding="utf-8") as fh:
    fh.write(out)
print(json.dumps([new, guide, one_off], indent=1, ensure_ascii=False))
