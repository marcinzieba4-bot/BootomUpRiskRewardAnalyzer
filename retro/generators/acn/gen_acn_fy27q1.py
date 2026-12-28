#!/usr/bin/env python3
"""
Append Accenture's Q1 FY27 print to retro/facts/ACN.json (the ACN gap fill of 2026-12-28).

    python3 -I retro/generators/acn/gen_acn_fy27q1.py RELEASE_ROWS TENQ_ROWS CHECKLIST_OUT

RELEASE_ROWS   the converted Q1 FY27 release, 8-K 0001467373-26-000056 ex.99 (edgar.py fetch: EX-99__q1fy27earnings8-kexhibit.rows.txt)
TENQ_ROWS      the converted Q1 FY27 10-Q, 0001467373-26-000057 (10-Q__acn-20261130.rows.txt): a cross-check only, it adds no fact
CHECKLIST_OUT  the verbatim checklist written for retro/tools/verbatim.py

Each figure is read from its own row or sentence of the release; every sentence is asserted. The script inserts the source after
S116 and the print after Q4 FY26 as text, so no other byte of the sheet changes, and refuses to run twice.
"""
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
FACTS = os.path.join(HERE, "..", "..", "facts", "ACN.json")
rel_path, tenq_path, check_out = sys.argv[1:4]
rel = open(rel_path, encoding="utf-8").read().splitlines()
tenq = open(tenq_path, encoding="utf-8").read().splitlines()
used, used_q = [], []


def row(label, n, after, lines=rel, log=used):
    """The first line after the heading `after` that begins with 'label |' and has n cells after the label."""
    for l in lines[lines.index(after):]:
        if l.startswith(label + " |") and len(l.split(" | ")) - 1 == n:
            log.append(l)
            return [c.strip() for c in l.split(" | ")[1:]]
    raise SystemExit(f"row not found: {label}")


def say(pattern):
    """The one place the release matches `pattern` (at least once, always with the same words); its groups."""
    hits = {m.group(0): m for l in rel for m in re.finditer(pattern, l)}
    if len(hits) != 1:
        raise SystemExit(f"{len(hits)} different matches: {pattern}")
    used.append(next(iter(hits)))
    return next(iter(hits.values())).groups()


num = lambda s: float(re.sub(r"[$,%BM]", "", s))                             # noqa: E731
rng = lambda s, pat: [float(x) for x in re.match(pat, s).groups()]           # noqa: E731
neg = lambda s: -float(re.fullmatch(r"approx\. negative (\d+)%", s).group(1))   # noqa: E731

# ── the quarter: tables in $ billions (type of work), in thousands (industry groups) ──
cons, _, cons_lc = row("Consulting", 3, "Revenues by Type of Work")
ms, _, ms_lc = row("Managed Services", 3, "Revenues by Type of Work")
total, _, total_lc = row("Total", 3, "Revenues by Type of Work")
groups = []
for label, short in (("Communications, Media & Technology", "Comms, Media & Tech"), ("Financial Services", "Financial Services"),
                     ("Health & Public Service", "Health & Public Service"), ("Products", "Products"), ("Resources", "Resources")):
    now, prior, usd, lc = row(label, 4, "INDUSTRY GROUPS")
    groups.append([short, round(num(now) / 1e6, 3), int(num(lc))])
    assert row(label, 2, "Industry Groups", tenq, used_q) == [now, prior], label
groups.sort(key=lambda g: -g[1])
revenue, *_ = row("Revenues", 4, "Consolidated Income Statements")
assert abs(sum(g[1] for g in groups) - num(revenue) / 1e6) < 0.003 and round(num(revenue) / 1e6, 2) == num(total)
assert row("Revenues", 4, "Consolidated Income Statements")[0] == row("Total Revenues", 4, "INDUSTRY GROUPS")[0]
diluted, _ = row("Diluted", 2, "WEIGHTED AVERAGE SHARES:")
eps, eps_prior = row("Diluted", 2, "EARNINGS PER SHARE:")
cash, _ = row("Cash and cash equivalents", 2, "Consolidated Balance Sheets")

bookings, bk_usd, bk_lc = say(r"New bookings for the first quarter of fiscal 2027 were \$([\d.]+) billion, an increase of (\d+)% in U\.S\. "
                              r"dollars and (\d+)% in local currency")
cons_bk, = say(r"Consulting new bookings were \$([\d.]+) billion")
margin, gaap_prior, adj_prior = say(r"GAAP operating margin \(operating income as a percentage of revenues\) for the quarter was ([\d.]+)%, "
                                    r"compared to GAAP operating margin of ([\d.]+)%, and adjusted operating margin of ([\d.]+)% for the first quarter of fiscal 2026")
bp, = say(r"an increase of (\d+) basis points compared to adjusted")
assert round((float(margin) - float(adj_prior)) * 100) == int(bp)
eps_s, eps_prior_s = say(r"GAAP diluted EPS for the quarter were \$([\d.]+), a 15% increase over \$([\d.]+) for the first quarter of fiscal 2026")
assert (eps, eps_prior) == (eps_s, eps_prior_s)
div, = say(r"Accenture plc has declared another quarterly cash dividend of \$([\d.]+) per share for shareholders of record at the close of "
           r"business on January 13, 2027")
authority, = say(r"total remaining share repurchase authority at November 30, 2026 was approximately \$([\d.]+) billion")
say(r"Accenture will host a conference call at 8:00 a\.m\. ET today")

# ── the outlook: [as of December 17, as of October 1] ──
fy = "Full Year Fiscal 2027 Outlook"
q2 = "Second Quarter Fiscal 2027 Outlook"
q2_rev = rng(row("Revenues", 1, q2)[0], r"\$([\d.]+)B – \$([\d.]+)B$")
q2_lc = [int(x) for x in rng(row("Revenue Growth (Local Currency)", 1, q2)[0], r"(\d+)% – (\d+)%$")]
q2_fx = neg(row("Foreign-Exchange Impact on Results", 1, q2)[0])
fy_lc = [[int(x) for x in rng(c, r"(\d+)% – (\d+)%$")] for c in row("Revenue Growth (Local Currency)", 2, fy)]
fx_now, fx_was = row("Foreign-Exchange Impact on Results*", 2, fy)
fy_fx = neg(fx_now)
mg = [rng(c, r"([\d.]+)% – ([\d.]+)%50 bps") for c in row("Operating Margin", 2, fy)]
tax = [rng(c, r"([\d.]+)% – ([\d.]+)%$") for c in row("Annual Effective Tax Rate", 2, fy)]
eps_now, eps_was = [rng(c, r"\$([\d.]+) – \$(\d+\.\d\d)") for c in row("Diluted Earnings Per Share*", 2, fy)]
eps_exfx = rng(row("Diluted Earnings Per Share Excluding FX Impact on Results**", 2, fy)[0], r"\$([\d.]+) – \$(\d+\.\d\d)")
fcf = [rng(c, r"\$([\d.]+)B – \$([\d.]+)B$") for c in row("Free Cash Flow", 2, fy)]
fx_ps, = say(r"Excludes expected foreign-exchange impact of approximately \$([\d.]+) per share")
say(r"\*Updated from outlook provided in previous quarter, solely due to updated FX assumption\.")
growth, = re.search(r"(\d+% – \d+%) increase over FY26 adjusted EPS", row("Diluted Earnings Per Share*", 2, fy)[0]).groups()

text = open(FACTS, encoding="utf-8").read()
F = json.loads(text)
last = F["prints"][-1]
if any(p["quarter"] == "Q1 FY27" for p in F["prints"]):
    raise SystemExit("Q1 FY27 is already in the fact sheet")
assert last["quarter"] == "Q4 FY26" and list(F["sources"])[-1] == "S116"
# the release's own "as of October 1" column is the Q4 FY26 print's guide
assert last["fy_eps_guide"] == eps_was == eps_exfx and last["fy_rev_guide_lc"] == fy_lc[1] and last["fy_margin_guide"] == mg[1]
assert last["fcf_guide_b"] == fcf[1] and fx_was == "flat" and last["fy_fx"] == 0.0 and fcf[0] == fcf[1] and tax[0] == tax[1]
assert mg[0] == mg[1] and fy_lc[0] == fy_lc[1] and round(sum(tax[0]) / 200, 3) == last["tax_rate"]
assert round(eps_exfx[0] - eps_now[0], 2) == round(eps_exfx[1] - eps_now[1], 2) == float(fx_ps)

source = {
    "published": "2026-12-17",
    "filed": "accepted 2026-12-17 06:41 ET, before the open",
    "title": "Accenture plc Q1 FY27 results (8-K ex.99)",
    "url": "https://www.sec.gov/Archives/edgar/data/1467373/000146737326000056/q1fy27earnings8-kexhibit.htm",
    "supports": f"Q1 FY27 revenues by type of work and industry group, bookings with local-currency growth, margin, EPS, cash, diluted shares; "
                f"${div} quarterly dividend; FY27 and Q2 guidance (Q2 in local currency), EPS with and without the foreign-exchange impact; "
                "no AI bookings figure; released before the open"}
d2 = lambda r: f"${r[0]:.2f}-{r[1]:.2f}"                                     # noqa: E731
pr = {
    "quarter": "Q1 FY27",
    "published": "2026-12-17",
    "source": "S117",
    "release": "Dec 17",
    "release_time": "before the open (8:00 a.m. ET call)",
    "revenue_b": num(total),
    "revenue_lc": int(num(total_lc)),
    "consulting_lc": int(num(cons_lc)),
    "managed_lc": int(num(ms_lc)),
    "bookings_b": float(bookings),
    "bookings_lc": int(bk_lc),
    "bookings_lc_note": f"stated in the release (+{bk_usd}% USD)",
    "consulting_bookings_b": float(cons_bk),
    "consulting_revenue_b": num(cons),
    "margin_label": "op margin",
    "margin": float(margin),
    "margin_bp": int(bp),
    "margin_note": f"vs Q1 FY26 {adj_prior}% excluding business optimization costs ({gaap_prior}% GAAP)",
    "groups_basis": "Q1 actuals by industry group",
    "groups": groups,
    "eps_label": "EPS",
    "fy_eps_guide": eps_now,
    "fy_eps_guide_note": f"lowered from {d2(eps_was)} solely on the FX assumption (about ${fx_ps} a share); GAAP; "
                         f"{growth.replace('% – ', '-')} above adjusted FY26 EPS; {d2(eps_exfx)} excluding the FX impact",
    "fy_rev_guide_lc": fy_lc[0],
    "fy_rev_guide_note": "unchanged",
    "fy_fx": fy_fx,
    "fy_fx_note": f"FY27 outlook now assumes about {fy_fx:.0f}% FX vs FY26 (was flat)",
    "fy_margin_guide": mg[0],
    "fy_margin_guide_note": "unchanged; 10-30bp above the 15.8% adjusted FY26 margin (50-70bp above the 15.4% GAAP)",
    "next_q": "Q2",
    "next_q_guide_b": q2_rev,
    "next_q_guide_lc": q2_lc,
    "next_q_guide_note": f"on a {q2_fx:.0f}% FX assumption",
    "next_print": "Q2 FY27 print (late March)",
    "fcf_guide_b": fcf[0],
    "cash_b": round(num(cash) / 1e6, 1),
    "diluted_shares_m": round(num(diluted) / 1e6, 1),
    "optimization": "",
    "tax_rate": round(sum(tax[0]) / 200, 3),
    "cash_return_text": f"${authority}B buyback authority",
    "dividend_annual": round(4 * float(div), 2),
    "dividend_note": f"${div} quarterly, declared 2026-12-17 (S117)",
}
assert set(pr) - {"margin_note"} <= set(F["prints"][-4]) | {"tax_note"}, "an unknown field"

def block(o, pad):                                                           # noqa: E302
    return "\n".join(pad + l for l in json.dumps(o, indent=1, ensure_ascii=False).splitlines())


def insert(text, key, old, new):
    """Insert `new` (its text) after `old`, the last value of the block under `key`."""
    at = text.index(old, text.index(f'\n "{key}"')) + len(old)
    return text[:at] + ",\n" + new + text[at:]


out = insert(text, "sources", '  "S116": ' + block(F["sources"]["S116"], "  ").lstrip(), '  "S117": ' + block(source, "  ").lstrip())
out = insert(out, "prints", block(last, "  "), block(pr, "  "))
G = json.loads(out)
assert G["sources"].pop("S117") == source and G["prints"].pop() == pr and G == F
with open(FACTS, "w", encoding="utf-8") as fh:
    fh.write(out)
used_q += ["Operating margin of 17.2%, compared to operating margin of 15.3% and adjusted operating margin of 17.0% in the first quarter of fiscal 2026",
           "There have been no material changes to the risk factors disclosed in our Annual Report"]
json.dump({rel_path: list(dict.fromkeys(used)), tenq_path: used_q}, open(check_out, "w"), indent=1, ensure_ascii=False)
print(json.dumps(pr, indent=1, ensure_ascii=False))
