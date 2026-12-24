#!/usr/bin/env python3
"""Extend retro/facts/TT.json (Trane Technologies plc, NYSE: TT) with 2022-2026, asserting every earlier fact unchanged.

gen_tt_2018.py runs first, in memory (it runs the three before it): the sheet on disk, less everything published from 2022-01-01, must equal what
the four regenerate from the filings. Each new figure comes from its own labelled row, every rate is computed, and every quotation is asserted word
for word in its own filing and goes on the verbatim checklist. Downloads: those of gen_tt_2018.py's docstring, then

    $E fetch 1466258 DIR/irplc --from 2022-01-16 --to 2026-12-20 --forms 8-K 8-K/A 10-Q 10-K
    python3 -I retro/generators/tt/gen_tt_2022.py DIR [--check]     # -> retro/facts/TT.json, DIR/checklist_2022.json
    python3 -I retro/tools/verbatim.py DIR/checklist_2022.json

(The earlier generators run on their own write the shorter sheets: run this file last.) What it reads and decides: retro/README.md, "TT 2022-2026".
"""
import contextlib
import glob
import io
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
SHEET = os.path.join(HERE, "..", "..", "facts", "TT.json")
DIR, CHECK_ONLY = sys.argv[1], "--check" in sys.argv
START, CUT = "2022-01-01", "2026-12-18"

# ── the 2008-2021 sheet, regenerated (its --check mode writes nothing), and the sheet on disk without the later facts ──
P = os.path.join(HERE, "gen_tt_2018.py")
g8 = {"__name__": "gen_tt_2018", "__file__": P}
argv, sys.argv = sys.argv, ["gen_tt_2018.py", DIR, "--check"]
with contextlib.redirect_stdout(io.StringIO()), contextlib.suppress(SystemExit):
    exec(compile(open(P, encoding="utf-8").read(), P, "exec"), g8)
sys.argv = argv
F, g, g2 = json.loads(json.dumps(g8["facts"])), g8["g"], g8["g2"]
disk = json.load(open(SHEET, encoding="utf-8"))
for k in ("history_vintages", "prints", "guides", "dividends", "company_names", "events", "splits", "distributions"):
    assert [x for x in disk[k] if x["published"] < START] == F[k], (k, "an earlier fact differs")
assert {s: v for s, v in disk["sources"].items() if v["published"] < START} == F["sources"] and disk["rule_t"] == F["rule_t"], "an earlier source or rule T differs"
row, sec, need, num, norm, pct, r4 = (g[k] for k in ("row", "sec", "need", "num", "norm", "pct", "r4"))
SRC, ROWS, TXT, FIVE, load = g["SRC"], g["ROWS"], g["TXT"], g["FIVE"], g["load"]
DIL, by, nums, year, SHR, QEND, NEWCO, EX, K = g2["DIL"], *(g8[k] for k in ("by", "nums", "year", "SHR", "QEND", "NEWCO", "EX", "K"))
g["CHECK"].clear()

# ── the new sources ──
R_ = lambda q, y, x="and its guide": f"the {q} {y} print {x}"
Q4 = lambda y: f"the Q4 {y} print, the {y} figures as reported and as adjusted, the FY{y + 1} guide"
TEN = lambda y: f"the FY{y} history vintage; the quarterly dividend; the business sentences"
NEW = {
    "IR116": ("0001466258-22-000010", EX, "Q4 and full-year 2021 results (8-K)", Q4(2021) + "; the $2.68 annual dividend"),
    "IR117": ("0001466258-22-000031", K, "FY2021 Form 10-K", TEN(2021)),
    "IR118": ("0001466258-22-000101", EX, "Q1 2022 results (8-K)", R_("Q1", 2022)),
    "IR119": ("0001466258-22-000169", EX, "Q2 2022 results (8-K)", R_("Q2", 2022)),
    "IR120": ("0001466258-22-000184", EX, "Q3 2022 results (8-K)", R_("Q3", 2022)),
    "IR121": ("0001466258-23-000005", EX, "Q4 and full-year 2022 results (8-K)", Q4(2022)),
    "IR122": ("0001466258-23-000058", K, "FY2022 Form 10-K", TEN(2022)),
    "IR123": ("0001466258-23-000115", EX, "Q1 2023 results (8-K)", R_("Q1", 2023)),
    "IR124": ("0001466258-23-000184", EX, "Q2 2023 results (8-K)", R_("Q2", 2023)),
    "IR125": ("0001466258-23-000207", EX, "Q3 2023 results (8-K)", R_("Q3", 2023)),
    "IR126": ("0001466258-24-000011", EX, "Q4 and full-year 2023 results (8-K)", Q4(2023)),
    "IR127": ("0001466258-24-000047", K, "FY2023 Form 10-K", TEN(2023)),
    "IR128": ("0001466258-24-000158", EX, "Q1 2024 results (8-K)", R_("Q1", 2024)),
    "IR129": ("0001466258-24-000232", EX, "Q2 2024 results (8-K)", R_("Q2", 2024)),
    "IR130": ("0001466258-24-000242", EX, "Q3 2024 results (8-K)", R_("Q3", 2024)),
    "IR131": ("0001466258-25-000005", EX, "Q4 and full-year 2024 results (8-K)", Q4(2024)),
    "IR132": ("0001466258-25-000039", K, "FY2024 Form 10-K", TEN(2024)),
    "IR133": ("0001466258-25-000121", EX, "Q1 2025 results (8-K)", R_("Q1", 2025)),
    "IR134": ("0001466258-25-000149", EX, "Q2 2025 results (8-K)", R_("Q2", 2025)),
    "IR135": ("0001628280-25-047261", EX, "Q3 2025 results (8-K)", R_("Q3", 2025)),
    "IR136": ("0001628280-26-003953", EX, "Q4 and full-year 2025 results (8-K)", Q4(2025)),
    "IR137": ("0001628280-26-005731", K, "FY2025 Form 10-K", TEN(2025)),
    "IR138": ("0001628280-26-028547", EX, "Q1 2026 results (8-K)", R_("Q1", 2026)),
    "IR139": ("0001628280-26-050743", EX, "Q2 2026 results (8-K)", R_("Q2", 2026)),
    "IR140": ("0001466258-26-000001", EX, "Q3 2026 results (8-K)", R_("Q3", 2026)),
}
SOURCES = {}
dt, ET, DAYS, PX = g["dt"], g["ET"], g["DAYS"], g["PX"]
for sid, (acc, pat, title, supports) in NEW.items():
    SRC[sid] = ("irplc", acc, "tenk" if title.endswith("Form 10-K") else "eightk", pat, title, supports)
    r = g["ACC"][("irplc", acc)]
    t = dt.datetime.fromisoformat(r[1].replace("Z", "+00:00")).astimezone(ET)
    day, how = t.date().isoformat(), f"accepted {t:%Y-%m-%d %H:%M} ET"
    if t.hour >= 16:
        day = min(x for x in DAYS if x > day)
        how += ", after the close: counted from the next trading day"
    else:
        how += ", before the open" if (t.hour, t.minute) < (9, 30) else ", during the session, before the close"
        assert day in PX, (sid, day, "not a trading day")
    SOURCES[sid] = {"published": day, "filed": how, "title": f"{NEWCO}, {title} (accession {acc})",
                    "url": f"https://www.sec.gov/Archives/edgar/data/1466258/{acc.replace('-', '')}/{r[4]}", "supports": supports}
g["SOURCES"].update(SOURCES)
pub = g["pub"]
assert [pub(s) for s in NEW] == sorted(pub(s) for s in NEW) and pub("IR116") >= START and pub("IR140") <= CUT

# ── the 10-Ks: three years in the income statement (Item 6 is reserved from the FY2021 one), diluted shares ──
TENK = {"IR117": 2021, "IR122": 2022, "IR127": 2023, "IR132": 2024, "IR137": 2025}
for sid, last in TENK.items():
    load(sid)
    j = next(i for i, l in enumerate(ROWS[sid]) if norm(l) == "Consolidated Statements of Earnings" and norm(ROWS[sid][i + 1]).startswith("In millions"))
    s = (sid, j, j + 45)
    need(sid, f"For the years ended December 31, | {last} | {last - 1} | {last - 2}")
    prod, serv = row(s, "Products", 3), row(s, "Services", 3)
    rev = [num(c) for c in need(sid, norm(next(l for l in ROWS[sid][j:j + 12] if len(norm(l).split(" | ")) == 3 and all(g["is_num"](c) for c in norm(l).split(" | "))))).split(" | ")]     # the total has no label
    assert all(abs(x + y - z) < 0.06 for x, y, z in zip(prod, serv, rev)), (sid, prod, serv, rev)
    inc, eps = row(s, "Continuing operations", 3), row(s, "Continuing operations", 3, r"^Diluted:")
    FIVE[sid] = {last - i: {"rev": rev[i], "eps": eps[i], "inc": inc[i]} for i in range(3)}
    DIL[sid] = {last - i: v for i, v in enumerate(row(sec(sid, "."), "Weighted-average number of diluted shares outstanding", 3))}
for a, b in (("IR117", "IR112"), ("IR122", "IR117"), ("IR127", "IR122"), ("IR132", "IR127"), ("IR137", "IR132")):
    for y in set(FIVE[a]) & set(FIVE[b]):
        assert all(FIVE[a][y][k] == FIVE[b][y][k] for k in ("rev", "eps")) and DIL[a][y] == DIL[b].get(y, DIL[a][y]), (a, b, y, "a restated year")

# ── prints ──
PRINTS = [(f"Q{q} {y}", s) for (q, y), s in zip([(4, 2021)] + [(q, y) for y in range(2022, 2027) for q in (1, 2, 3, 4)], [s for s in NEW if s not in TENK])]
assert PRINTS[-1] == ("Q3 2026", "IR140") and all(NEW[s][2].startswith(q[:2]) and q[-4:] in NEW[s][2] for q, s in PRINTS)
# what the company leaves out, item by item, from the rows of its reconciliation: label -> (a charge, a gain), $M filled in
KIND = [
    (r"Restructuring costs.*", "restructuring costs of ${}M", "a net reversal of restructuring costs of ${}M"),
    (r"Transformation costs.*", "transformation costs of ${}M", None),
    (r"M&A transaction costs.*", "purchase costs of ${}M", None),
    (r"Acquisition inventory step-up and backlog amortization.*", "inventory step-up and backlog amortization of purchases of ${}M", None),
    (r"Amortization of acquired backlog intangible asset.*", "amortization of a purchased order backlog of ${}M", None),
    (r"Non-cash adjustments? for contingent consideration.*", "a contingent-consideration charge of ${}M", "a contingent-consideration gain of ${}M"),
    (r"Charges related to certain entities deconsolidated under Chapter 11", "a charge of ${}M for two subsidiaries in Chapter 11", None),
    (r"Gain on release of a pension indemnification liability", None, "a gain of ${}M on the release of a pension indemnification liability"),
    (r"Insurance settlement on (?:a )?property claim.*", None, "an insurance settlement gain of ${}M"),
    (r"Settlement charge for retired executive.*", "a settlement charge of ${}M for a retired executive", None),
    (r"(?:U\.S\.|International) discrete (?:non-cash )?tax benefit", None, "a discrete tax benefit of ${}M"),
    (r"Impairment of [Ee]quity [Ii]nvestment.*", "an impairment of an equity investment of ${}M", None),
    (r"Legacy legal liability.*", "a legacy legal liability charge of ${}M", "a legacy legal liability gain of ${}M"),
    (r"Non-cash settlement charge related to the transfer of a pension liability.*", "a pension settlement charge of ${}M", None),
    (r"Non-cash gain from acquisition of a previously held investment.*", None, "a gain of ${}M on an investment held before a purchase"),
    (r"Gain from deconsolidation of certain entities under Chapter 11", None, "a gain of ${}M from the deconsolidation of two subsidiaries in Chapter 11"),
    (r"Gain on M&A transaction", None, "a gain of ${}M on a purchase"),
    (r"Separation-related tax costs", "a separation tax charge of ${}M", None)]
SKIP = r"Tax impact of adjustments.*|Impact of adjustments on earnings.*"


def items(sid, t, pick=0):
    """The items of one reconciliation table: every lettered row, classified by label (an unknown label is refused)."""
    out = []
    for l in ROWS[sid][t[1]:t[2]]:
        c = norm(l).split(" | ")
        if not re.fullmatch(r"\([a-j]\)", c[0]) or len(c) < 3 or re.fullmatch(SKIP, c[1]):
            continue
        k = next((k for k in KIND if re.fullmatch(k[0], c[1])), None)
        assert k, (sid, c, "an item with no reading yet")
        v = num(c[2 + pick])
        need(sid, norm(l))
        if v:
            word = k[1] if v > 0 else k[2]
            assert word, (sid, c)
            out.append(word.format(f"{abs(v):.1f}"))
    return out


join = lambda x: x[0] if len(x) == 1 else ", ".join(x[:-1]) + " and " + x[-1]
YNOTE = {      # the full year: what operating income leaves out (its net amount asserted), and the year's EPS note
    "IR116": ("without $45.5M of restructuring, transformation and purchase costs and a charge for two subsidiaries in Chapter 11", "2021 $6.09, the company's figure without restructuring, transformation and purchase costs, a charge for two subsidiaries in Chapter 11 and a pension gain ($5.96 with them), from the Q4 2021 release"),
    "IR121": ("without $39.8M of net gains (contingent consideration and an insurance settlement, less restructuring and other costs)", "2022 $7.36, the company's figure without gains on contingent consideration, an insurance settlement and a tax benefit, and without restructuring and other one-off costs ($7.57 with them), from the Q4 2022 release"),
    "IR126": ("without $5.6M of net gains (contingent consideration and an insurance settlement, less purchase, restructuring and other costs)", "2023 $9.04, the company's figure without an impairment, purchase and restructuring costs, gains on contingent consideration and an insurance settlement and a tax benefit ($8.89 with them), from the Q4 2023 release"),
    "IR131": ("without $13.3M of net gains (contingent consideration, less restructuring and other costs)", "2024 $11.22, the company's figure without gains on contingent consideration, a tax benefit and restructuring and purchase costs ($11.35 with them), from the Q4 2024 release"),
    "IR136": ("without $22.8M of net gains (contingent consideration, less restructuring and purchase costs)", "2025 $13.06, the company's figure without a gain on contingent consideration, restructuring and purchase costs and a pension settlement charge ($13.14 with them), from the Q4 2025 release")}
REGION = (("amer", "Americas", "Americas"), ("emea", "Europe, Middle East & Africa", "Europe, Middle East & Africa|EMEA"), ("apac", "Asia Pacific", "Asia Pacific"))


def region(sid, table, end):
    """Net revenues by region from the table's 'Americas | Net revenues | now | year ago' rows (EMEA is spelled out here)."""
    _, a, b = sec(sid, table, 0, end)
    return {k: [num(c) for c in need(sid, next(norm(l) for l in ROWS[sid][a:b] if re.match(rf"(?:{pat}) \| Net revenues \|", norm(l)))).split(" | ")[2:4]] for k, _, pat in REGION}


def first(sid, pattern, marks=("l |", "•")):
    """The first highlight that matches, else the first bullet: its text as printed, without the mark."""
    load(sid)
    for mark in marks:
        for x in map(norm, ROWS[sid]):
            if x.startswith(mark) and re.search(pattern, x):
                return need(sid, x.removeprefix(mark).strip())
    raise AssertionError((sid, pattern))


out, moved, AGO = [], [], {}
for qn, sid in PRINTS:
    q, fy = int(qn[1]), int(qn[-4:])
    s = sec(sid, r"^(?:Condensed )?Consolidated Income (?:\(Loss\) )?Statement", 0, "^SEE ATTACHED")
    rev, op = row(s, "Net revenues", 2), row(s, "Operating income", 2)
    ge, sh = row(s, "Continuing operations", 2, r"^Diluted earnings"), row(s, "Diluted:?", 1, SHR)[0]
    seg = region(sid, "^Table 4$", "^Table 5$")
    assert all(abs(sum(v[i] for v in seg.values()) - rev[i]) < 0.35 for i in (0, 1)), (sid, rev, seg)
    raw = {"rev_m": rev[0], "rev_prior_m": rev[1], **{f"{k}{x}_m": seg[k][i] for k in seg for i, x in ((0, ""), (1, "_prior"))}, "op_m": op[0], "op_prior_m": op[1]}
    t1, t0 = sec(sid, "^Table 2$", 0, "^Table 3$"), sec(sid, "^Table 3$", 0, "^Table 4$")
    (m1, mq), (m0, _) = nums(sid, t1, "Operating margin"), nums(sid, t0, "Operating margin")
    (e1, _), (e0, _) = (nums(sid, t, "Continuing operations", "^Diluted earnings per common share") for t in (t1, t0))
    om, op0, eq, eq0 = m1[1], m0[1], e1[2], e0[2]
    assert e1[0] == ge[0] and e0[0] == ge[1] and abs(e1[0] + e1[1] - e1[2]) < 0.011 and abs(e0[0] + e0[1] - e0[2]) < 0.011, (sid, e1, e0, ge)
    assert abs(m1[0] - op[0] / rev[0] * 100) < 0.0501 and abs(m0[0] - op[1] / rev[1] * 100) < 0.0501, (sid, m1, m0)
    ago = by[f"Q{q} {fy - 1}"]
    if ago["raw"]["rev_m"] != rev[1]:
        moved.append((qn, ago["raw"]["rev_m"], rev[1]))
    if ago["eps_q"] != eq0 or ago["op_margin"] != op0:
        AGO[qn] = (ago["eps_q"], eq0, ago["op_margin"], op0)
    now_, ago_ = items(sid, t1), items(sid, t0)
    note = f"{join(now_)} left out (${abs(e1[1]):.2f} a share, net); " + (f"in the year-ago quarter {join(ago_)}" if ago_ else "nothing in the year-ago quarter")
    debt = round(nums(sid, sec(sid, "."), r"Debt Balance.*")[0][0] / 1000, 1)
    p = {"quarter": qn, "fy": fy, "q": q, "published": pub(sid), "source": sid, "release": pub(sid), "release_time": f"8-K {SOURCES[sid]['filed']}", "raw": raw,
         "sales_b": r4(rev[0] / 1000), "sales_pct": pct(rev[1], rev[0]), "clim_pct": None, "ind_pct": None, "sec_pct": None,
         "op_margin": om, "op_margin_prior": op0, "op_margin_bp": round((om - op0) * 100 + 0.0, 1), "margin_quote": mq,
         "eps_q": eq, "eps_q_prior": eq0, "eps_gaap": ge[0], "eps_gaap_prior": ge[1], "items_note": note, "diluted_shares_m": sh, "debt_b": debt, "debt_date": f"{QEND[q]}, {fy}",
         "outlook": first(sid, "[Bb]ookings"), "buyback_quote": re.match(r".*?share repurchases.*?\.(?= |$)", first(sid, "share repurchases", ("•",)))[0],
         "next_print": f"Q{q % 4 + 1} {fy + (q == 4)} results (the next quarterly release)"}
    need(sid, p["buyback_quote"])
    if q == 4:
        yv = lambda lab, aft=None: row(s, lab, 4, aft)[2:]
        yr, ye, ys = yv("Net revenues"), yv("Continuing operations", r"^Diluted earnings"), yv("Diluted:?", SHR)
        last = lambda lab, aft=None: nums(sid, t1, lab, aft)[0][-1]
        oa, pa, ta, ea = last("Operating income"), last("Earnings from continuing operations before income taxes"), -last(r"(?:Benefit \(provision\)|Provision) for income taxes"), last("Continuing operations", "^Diluted earnings per common share")
        what, ynote = YNOTE[sid]
        assert f"${ea:.2f}" in ynote and f"${ye[0]:.2f}" in ynote and 0.5 < ye[0] / ea < 2, (sid, ye, ea)     # neither distorted by charges (AAPL FY2002) nor by gains (its mirror)
        yop = row(s, "Operating income", 4)[2]
        assert abs(float(re.search(r"\$([\d.]+)M", what)[1]) - abs(oa - yop)) < 0.06 and ("net gains" in what) == (oa < yop), (sid, what, oa - yop)
        assert abs(sum(by[f"Q{i} {fy}"]["raw"]["rev_m"] for i in (1, 2, 3)) + rev[0] - yr[0]) < 0.35, (sid, "the quarters against the year")
        sy = region(sid, "^Table 5$", "^Table 6$")
        grp = [[name, sy[k][0], pct(sy[k][1], sy[k][0])] for k, name, _ in REGION]
        assert abs(sum(x[1] for x in grp) - yr[0]) < 0.35, (sid, grp, yr)
        p["fy_actual"] = {
            "fy": fy, "fy_label": f"FY{fy % 100:02d}", "eps_normalized": ea, "revenue_usd_b": r4(yr[0] / 1000), "diluted_shares_m": ys[0], "sales_growth": pct(yr[1], yr[0]),
            "op_margin": round(oa / yr[0] * 100, 2), "op_margin_note": f"operating income ${oa:,.1f}M, {what}, on net revenues of ${yr[0]:,.1f}M",
            "pretax_margin": round(pa / yr[0] * 100, 2), "pretax_margin_note": f"earnings before income taxes ${pa:,.1f}M, without the one-off items the company lists, on the same net revenues",
            "tax_rate": r4(ta / pa), "tax_note": f"${ta:,.1f}M on those earnings before income taxes", "groups": grp, "groups_basis": f"FY{fy % 100:02d} net revenues by region, $M ({sid})", "eps_note": ynote}
        p["fy_gaap"] = ye[0]                     # kept aside for the check against the 10-K
    by[qn] = p
    out.append(p)

# ── guides: the fiscal year's organic growth (no quarter is guided); the Q4 2021 release gives an EPS guide and no growth in numbers ──
TRN = "continuing operations, adjusted: without restructuring and transformation costs"
ADJ = "continuing operations, adjusted: without the one-off items the company lists"
BOTH = "continuing operations, the same figure as reported and adjusted"
GD = [      # fy, source, EPS guide, note, organic growth, growth as reported, quotations
    (2022, "IR116", [6.95, 7.15], TRN, None, None, ["adjusted EPS of $6.95 to $7.15, up 14 percent to 17 percent."]),
    (2022, "IR118", [6.95, 7.15], TRN, [10, 10], [9, 9], ["full-year reported revenue guidance up ~9 percent; organic revenues up ~10 percent versus 2021", "adjusted continuing EPS of $6.95 to $7.15."]),
    (2022, "IR119", [7.05, 7.15], ADJ, [12, 12], [11, 11], ["full-year reported revenue growth of approximately 11 percent; organic revenue growth of approximately 12 percent versus full-year 2021.", "adjusted continuing EPS of $7.05 to $7.15."]),
    (2022, "IR120", [7.15, 7.20], ADJ, [13, 14], [11, 12], ["full-year reported revenue growth of approximately 11 percent to 12 percent; organic revenue growth of approximately 13 percent to 14 percent versus full-year 2021.", "adjusted continuing EPS for full-year 2022 of $7.15 to $7.20."]),
    (2023, "IR121", [8.20, 8.50], ADJ, [6, 8], [7, 9], ["full-year 2023 reported revenue growth of approximately 7 percent to 9 percent; organic revenue growth of approximately 6 percent to 8 percent versus full-year 2022.", "adjusted continuing EPS for full-year 2023 of $8.20 to $8.50."]),
    (2023, "IR123", [8.30, 8.50], ADJ, [7, 8], [9, 10], ["full-year reported revenue growth of approximately 9 percent to 10 percent; organic revenue growth of approximately 7 percent to 8 percent versus full-year 2022.", "adjusted continuing EPS for full-year 2023 of $8.30 to $8.50."]),
    (2023, "IR124", [8.80, 8.90], ADJ, [8, 8], [10, 10], ["full-year reported revenue growth of approximately 10 percent; organic revenue growth of approximately 8 percent versus full-year 2022.", "adjusted continuing EPS for full-year 2023 of $8.80 to $8.90."]),
    (2023, "IR125", [9.00, 9.00], ADJ, [8, 9], [10, 11], ["full-year reported revenue growth of approximately 10 percent to 11 percent; organic revenue growth of approximately 8 percent to 9 percent versus full-year 2022.", "adjusted continuing EPS for full-year 2023 of approximately $9.00."]),
    (2024, "IR126", [10.00, 10.30], ADJ, [6, 7], [7, 8], ["full-year 2024 reported revenue growth of approximately 7 percent to 8 percent; organic revenue growth of approximately 6 percent to 7 percent versus full-year 2023.", "adjusted continuing EPS for full-year 2024 of $10.00 to $10.30."]),
    (2024, "IR128", [10.40, 10.50], ADJ, [8, 9], [8, 9], ["full-year reported and organic revenue growth of 8 to 9 percent", "adjusted continuing EPS for full-year 2024 of $10.40 to $10.50."]),
    (2024, "IR129", [10.80, 10.80], BOTH, [10, 10], [10, 10], ["full-year reported and organic revenue growth of approximately 10 percent", "GAAP and adjusted continuing EPS for full-year 2024 of approximately $10.80."]),
    (2024, "IR130", [11.10, 11.10], BOTH, [11, 11], [11, 11], ["full-year reported and organic revenue growth of approximately 11 percent.", "GAAP and adjusted continuing EPS for full-year 2024 of approximately $11.10."]),
    (2025, "IR131", [12.70, 12.90], BOTH, [7, 8], [6.5, 7.5], ["full-year 2025 reported revenue growth of approximately 6.5 percent to 7.5 percent; organic revenue growth of approximately 7 percent to 8 percent versus full-year 2024.", "GAAP and adjusted continuing EPS for full-year 2025 of $12.70 to $12.90."]),
    (2025, "IR133", [12.70, 12.90], ADJ, [7, 8], [7.5, 8.5], ["full-year 2025 reported revenue growth of approximately 7.5 percent to 8.5", "organic revenue growth of approximately 7 percent to 8 percent versus full-year 2024.", "adjusted continuing EPS for full-year 2025 of $12.70 to $12.90."]),
    (2025, "IR134", [13.05, 13.05], ADJ, [8, 8], [9, 9], ["full-year 2025 reported revenue growth of approximately 9 percent, including 100 basis points related to acquisitions, and organic revenue growth of approximately 8 percent versus full-year 2024.", "adjusted continuing EPS for full-year 2025 of approximately $13.05."]),
    (2025, "IR135", [12.95, 13.05], ADJ, [6, 6], [7, 7], ["full-year 2025 reported revenue growth of approximately 7 percent, including 1 percentage point related to acquisitions, and organic revenue growth of approximately 6 percent versus full-year 2024.", "adjusted continuing EPS for full-year 2025 of $12.95 to $13.05."]),
    (2026, "IR136", [14.65, 14.85], BOTH, [6, 7], [8.5, 9.5], ["full-year 2026 reported revenue growth of approximately 8.5 percent to 9.5 percent; organic revenue growth of approximately 6 percent to 7 percent versus full-year 2025.", "GAAP and adjusted continuing EPS for full-year 2026 of $14.65 to $14.85."]),
    (2026, "IR138", [14.75, 14.95], BOTH, [7, 7], [9.5, 9.5], ["full-year 2026 reported revenue growth of approximately 9.5 percent and organic revenue growth of approximately 7 percent versus full-year 2025.", "GAAP and adjusted continuing EPS for full-year 2026 of approximately $14.75 to $14.95."]),
    (2026, "IR139", [15.20, 15.30], ADJ, [9, 9], [11.5, 11.5], ["full-year 2026 reported revenue growth of approximately 11.5 percent and organic revenue growth of approximately 9 percent versus full-year 2025.", "adjusted continuing EPS for full- year 2026 of $15.20 to $15.30."]),
    (2026, "IR140", [15.20, 15.30], ADJ, [11, 11], [13.5, 13.5], ["full-year 2026 reported revenue growth of approximately 13.5 percent and organic revenue growth of approximately 11 percent versus full-year 2025.", "adjusted continuing EPS for full- year 2026 of $15.20 to $15.30."]),
]
need("IR133", "The Company expects to perform towards the high-end of revenue and EPS guidance.")      # a guide restated in words: the range stands
GUIDES = []
for fy, sid, eps_, note, org, rep, quotes in GD:
    x = {**dict(eps_guide=eps_, eps_note=note), **(year(sid, fy, org, rep) if org else {})}
    if org == rep and org:
        x["fy_growth_note"] = "organic, the same figure as reported"
    qn = next(q for q, s in PRINTS if s == sid)
    GUIDES.append({"fy": fy, "published": pub(sid), "source": sid, "also_sources": [], "doc": f"{qn} release", "quotes": [need(sid, t_) for t_ in quotes], "also_quotes": {}, "q_guide": None, "trane_revenue_b": None,
                   **{k: x.get(k) for k in ("eps_guide", "eps_note", "fy_growth", "fy_growth_note", "fy_revenue_b", "op_margin_step_bp", "op_margin_guide", "op_margin_scope")}})
assert all(set(x) == set(F["guides"][0]) for x in GUIDES) and [x["source"] for x in GUIDES] == [s for _, s in PRINTS]

# ── dividends ──
DECL = "from ${} to ${} per ordinary share, or ${} to ${} per share annualized starting in the first quarter of {}."
DIV = [{"published": pub(s), "source": s, "quarterly": v, "quote": need(s, t_), "note": n} for s, v, t_, n in [
    ("IR116", 0.67, "The Company recently announced its intention to increase its annual dividend by 14 percent, to $2.68 per share annualized, starting in the first quarter of 2022.", "$0.67 a quarter ($2.68 a year), raised from $0.59, from the first quarter of 2022")]
    + [(s, b, DECL.format(f"{a:.2f}", f"{b:.2f}", f"{4 * a:.2f}", f"{4 * b:.2f}", y), f"${b:.2f} a quarter, raised from ${a:.2f}, from the first quarter of {y}")
       for s, a, b, y in (("IR122", 0.67, 0.75, 2023), ("IR127", 0.75, 0.84, 2024), ("IR132", 0.84, 0.94, 2025), ("IR137", 0.94, 1.05, 2026))]]
need("IR117", DECL.format("0.59", "0.67", "2.36", "2.68", 2022))

# ── vintages ──
SOL = "bring sustainable and efficient solutions to buildings, homes and transportation"
VINT = []


def reads(k):
    """Each theme's reading on the 10-K's own words; the scopes are the registry's, applied as written."""
    load(k)
    t, doc = TXT[k], SRC[k][4]
    r = {}
    assert not re.search(r"streaming|television|cable network|e-commerce|retailer|electric vehicle|crypto|bitcoin|blockchain|GLP-1|obesity|semaglutide|weight[- ]loss|snack|beverage|generative|ChatGPT", t, re.I), (k, re.findall(r".{40}(?:retailer|weight[- ]loss|snack|beverage|generative).{40}", t, re.I)[:4])
    v_ = f"among the outside services the company uses ('{need(k, 'third party vendors including cloud-based systems')}')"
    nuv = "modern, cloud-based"
    r["CLOUD"] = f"which the {doc} names only {v_}" + (f" and in software it bought in 2023 ('{need(k, 'a global leader in ' + nuv)} enterprise asset management'), which runs on the cloud itself" if nuv in t else "")
    assert (nuv in t) == (int(k[2:]) >= 127)
    need(k, "online courses")
    r["ECOMMERCE"] = f"which the {doc} does not mention (its word 'online' stands for staff courses): the company makes and services equipment and runs no stores of the kind in the scope"
    r["STREAMING"] = f"which the {doc} does not mention"
    q_ = need(k, "Such regulatory uncertainty extends to future incentives for energy efficient buildings and vehicles and costs of compliance, which may impact the demand for our products")
    r["ENERGY_TRANSITION"] = f"is not this company's business: it holds no reserves and no refinery; the {doc} speaks of climate rules as a cost and a source of demand ('{q_}')"
    r["EV"] = f"is not this company's business: it makes heating, cooling and transport refrigeration equipment, no powertrains or car parts, and sells no fuel; the {doc} names no electric cars"
    r["CRYPTO"] = f"which the {doc} does not mention"
    soft = "; the workplace software it bought in 2023 is a small part of what it sells" if nuv in t else ""
    if "artificial intelligence" in t:
        q_ = need(k, "a building management platform for HVAC optimization, using advanced artificial intelligence technologies")
        r["GENAI"] = f"which is not aimed at this company's products, equipment and its service: the {doc} names artificial intelligence in its own controls, in cyber risk and in a purchase ('{q_}'), not as a substitute for what it sells{soft}"
    else:
        r["GENAI"] = f"which the {doc} does not mention: the company makes and services equipment{soft}"
    assert ("artificial intelligence" in t) == (int(k[2:]) >= 132)
    r["GLP1"] = f"which the {doc} does not mention: the company sells no food, drinks or medical devices"
    return r


def why(k):
    """No 10-K from the FY2021 one contains 'cyclic' in any form: DURABLE by the rule that reads CYCLICAL from the 10-K's own word (the HON FY2019 change). Label only."""
    doc = SRC[k][4]
    assert "cyclic" not in TXT[k].lower(), k
    eco = "our operations are affected by worldwide, regional and industry-specific economic factors as well as " + ("political and social" if int(k[2:]) < 132 else "geopolitical, environmental and social") + " factors wherever we operate or do business"
    return f"DURABLE: the {doc} calls none of the company's businesses cyclical; the company says 'We {need(k, SOL)}'; and '{need(k, eco)}'"


def from_print(qn, k):
    p = by[qn]
    a, fy = p["fy_actual"], p["fy"]
    assert FIVE[k][fy]["rev"] == round(a["revenue_usd_b"] * 1000, 1) and DIL[k][fy] == a["diluted_shares_m"] and FIVE[k][fy]["eps"] == p["fy_gaap"], (k, "the 10-K against the release")
    for name, v, _ in a["groups"]:
        assert any(norm(l).startswith(f"Net revenues | {v:,.1f} |") for l in ROWS[k]), (k, name)
    return {**{"prev_fy_" + x: a[x] for x in ("sales_growth", "op_margin", "op_margin_note", "pretax_margin", "pretax_margin_note")}, "tax_rate": a["tax_rate"], "tax_note": f"{a['tax_note']} ({p['source']})",
            "groups": a["groups"], "groups_basis": a["groups_basis"].replace(p["source"], k)}


HEAD, own_, T16, T17 = g8["HEAD"], g8["OWN"], g8["T16"], g8["T17"]
Q4S = {2021: "IR116", 2022: "IR121", 2023: "IR126", 2024: "IR131", 2025: "IR136"}
short = {y: YNOTE[s][1].split(", from the Q4")[0] for y, s in Q4S.items()}
O = {**{y: c for y, c in g8["O20"].items() if y >= 2012}, **{y: (s, by[f"Q4 {y}"]["fy_actual"]["eps_normalized"], short[y].split(", ", 1)[1].split(" ($")[0]) for y, s in Q4S.items()}}
CHAIN = [*reversed(TENK), "IR112", *[k for k in ("IR103", "IR97", "IR92")], *g8["OLD10"]]
N1618 = "2016 $4.67 and 2017 $4.16, GAAP (the company's $4.13 and $4.51 hold Industrial, and no filing to date prints the years adjusted without it), 2018 the company's $4.15 ($4.03 with restructuring, debt redemption charges and tax-reform adjustments), 2019 its $4.86 ($4.69 with restructuring) and 2020 its $4.46 ($4.02 with restructuring, transformation costs and a separation tax charge)"


def put(sid, last):
    doc = SRC[sid][4]
    chain = [x for x in CHAIN if not (x in TENK and TENK[x] > last)]
    over = {y: c for y, c in O.items() if last - 9 <= y <= last}
    eps, rev, sh, de, ds, src = g2["history"](last, chain, over)
    y0 = last - 9
    older = ", ".join(own_[y] for y in range(y0, 2016))
    ind = f"{older.replace(str(y0) + ' its', str(y0) + ' is the company' + chr(39) + 's', 1)}; from 2016 without Industrial: " if older else ""
    tail = f"; {y0}{'-2015' if y0 < 2015 else ''} with Industrial" if older else "; every year without Industrial"
    later = ", ".join(short[y] for y in range(2021, last + 1))
    v = {"published": pub(sid), "doc": doc, "sources": sorted({sid, *src}, key=lambda s: int(s[2:]), reverse=True), "fy_label": f"FY{last % 100:02d}", "eps_normalized": eps, "revenue_usd_b": rev, "diluted_shares_m": sh, "eps_detail": de, "shares_detail": ds,
         "why": why(sid), "kind": "DURABLE", "one_off_test": {"2016": T16, "2017": T17}, "normalization": f"{HEAD}{ind}{N1618}; {later}{tail}; every year without Allegion",
         "business_line": g8["XSEP"]["business_line"], "company_kind": g8["XSEP"]["company_kind"], "theme_reads": reads(sid), **from_print(f"Q4 {last}", sid)}
    assert v["eps_normalized"].keys() == rev.keys() == sh.keys() and len(rev) == 10 and all(pub(s) <= v["published"] for s in v["sources"]), doc
    VINT.append(json.loads(json.dumps(v)))


for sid, last in TENK.items():
    put(sid, last)
for p in out:
    p.pop("fy_gaap", None)

# ── prices as traded: the average prices paid in the company's monthly repurchase tables, each inside its month's traded range ──
MON = g8["MON"]
off, mc = [], 0
for r in sorted(g["ACC"].values()):
    if r[2] in ("10-K", "10-Q") and START <= r[0] <= CUT:
        fs = glob.glob(os.path.join(DIR, "irplc", "ten" + r[2][-1].lower(), r[3], f"{r[2]}__*.rows.txt"))
        assert len(fs) == 1, r
        y = int(r[0][:4]) - (r[2] == "10-K")
        for l in open(fs[0], encoding="utf-8"):
            m = re.match(rf"({'|'.join(MON)}) 1 ?- (?:{'|'.join(MON)}) \d+ \| (?:[\d,.]+|—) \| \$? ?([\d.]+) \| ", norm(l))
            if m:
                mm = f"{y}-{MON.index(m[1]) + 1:02d}"
                ds_ = [d for d in DAYS if d[:7] == mm]
                mc += 1
                if not min(PX[d][1] for d in ds_) * 0.995 <= float(m[2]) <= max(PX[d][0] for d in ds_) * 1.005:
                    off.append((mm, float(m[2]), round(min(PX[d][1] for d in ds_), 2), round(max(PX[d][0] for d in ds_), 2)))

facts = {**F, "sources": {**F["sources"], **SOURCES}, "history_vintages": F["history_vintages"] + VINT, "prints": F["prints"] + out, "guides": F["guides"] + GUIDES, "dividends": F["dividends"] + DIV}
facts = json.loads(json.dumps(facts))
print("prices: monthly average prices paid", mc, "outside:", off)
print("year-ago quarters whose revenue was recast since their own release:", moved)
print("year-ago quarters whose adjusted EPS or margin differs from their own release (own EPS, now, own margin, now):", AGO)
if CHECK_ONLY:
    same_ = disk == facts
    print("fact sheet", "unchanged" if same_ else "DIFFERS")
    sys.exit(not same_)
with open(SHEET, "w", encoding="utf-8") as fh:
    json.dump(facts, fh, ensure_ascii=False, indent=1)
    fh.write("\n")
with open(os.path.join(DIR, "checklist_2022.json"), "w", encoding="utf-8") as fh:
    json.dump(g["CHECK"], fh, ensure_ascii=False, indent=1)
print(f"{len(SOURCES)} new sources, {len(VINT)} vintages, {len(out)} prints, {len(GUIDES)} guides, {sum(map(len, g['CHECK'].values()))} strings on the checklist")
