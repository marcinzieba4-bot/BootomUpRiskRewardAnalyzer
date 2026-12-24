#!/usr/bin/env python3
"""Extend retro/facts/TT.json (Ingersoll-Rand plc, NYSE: IR; from 2020-03-02 Trane Technologies plc, NYSE: TT) with 2018-2021, asserting every earlier
fact unchanged.

gen_tt_2014.py runs first, in memory (it runs the two before it): the sheet on disk, less everything published from 2018-01-01, must equal what the
three regenerate from the filings. Each new figure comes from its own labelled row, every rate is computed, and every quotation is asserted word for
word in its own filing and goes on the verbatim checklist. Downloads: those of gen_tt_2014.py's docstring, then

    $E fetch 1466258 DIR/irplc --from 2018-01-16 --to 2022-01-15 --forms 8-K 8-K/A 10-Q 10-K
    $E fetch 1466258 DIR/irplc --from 2019-04-29 --to 2020-03-31 --forms 425          # read, no field taken
    python3 -I retro/generators/tt/gen_tt_2018.py DIR [--check]     # -> retro/facts/TT.json, DIR/checklist_2018.json
    python3 -I retro/tools/verbatim.py DIR/checklist_2018.json

(The earlier generators run on their own write the shorter sheets: run this file last.) What it reads and decides: retro/README.md, "TT 2018-2021".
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
START, CUT = "2018-01-01", "2021-12-31"

# ── the 2008-2017 sheet, regenerated (its --check mode writes nothing), and the sheet on disk without the later facts ──
P = os.path.join(HERE, "gen_tt_2014.py")
g4 = {"__name__": "gen_tt_2014", "__file__": P}
argv, sys.argv = sys.argv, ["gen_tt_2014.py", DIR, "--check"]
with contextlib.redirect_stdout(io.StringIO()), contextlib.suppress(SystemExit):
    exec(compile(open(P, encoding="utf-8").read(), P, "exec"), g4)
sys.argv = argv
F, g, g2 = json.loads(json.dumps(g4["facts"])), g4["g"], g4["g2"]
disk = json.load(open(SHEET, encoding="utf-8"))
for k in ("history_vintages", "prints", "guides", "dividends", "company_names", "events", "splits", "distributions"):
    assert [x for x in disk[k] if x["published"] < START] == F[k], (k, "an earlier fact differs")
assert {s: v for s, v in disk["sources"].items() if v["published"] < START} == F["sources"] and disk["rule_t"] == F["rule_t"], "an earlier source or rule T differs"
row, sec, need, num, norm, pct, r4, is_num = (g[k] for k in ("row", "sec", "need", "num", "norm", "pct", "r4", "is_num"))
SRC, ROWS, TXT, FIVE, load = g["SRC"], g["ROWS"], g["TXT"], g["FIVE"], g["load"]
DIL, by, nums, sentence, year, INC, SHR, QEND = g2["DIL"], *(g4[k] for k in ("by", "nums", "sentence", "year", "INC", "SHR", "QEND"))
g["CHECK"].clear()

# ── the new sources ──
EX, K = "EX-99*1__*.rows.txt", "10-K__*.rows.txt"
OLDCO, NEWCO = "Ingersoll-Rand plc", "Trane Technologies plc"
NEW = {
    "IR91": ("0001466258-18-000006", EX, "Q4 and full-year 2017 results (8-K)", "the Q4 2017 print, the 2017 figures as reported and as adjusted, the FY2018 guide"),
    "IR92": ("0001466258-18-000063", K, "FY2017 Form 10-K", "the FY2017 history vintage: 2013-2017; the business sentences"),
    "IR93": ("0001466258-18-000121", EX, "Q1 2018 results (8-K)", "the Q1 2018 print"),
    "IR94": ("0001466258-18-000195", EX, "Q2 2018 results (8-K)", "the Q2 2018 print and its guide; the $0.53 quarterly dividend"),
    "IR95": ("0001466258-18-000220", EX, "Q3 2018 results (8-K)", "the Q3 2018 print and its EPS guide"),
    "IR96": ("0001466258-19-000005", EX, "Q4 and full-year 2018 results (8-K)", "the Q4 2018 print, the 2018 figures as reported and as adjusted, the FY2019 guide"),
    "IR97": ("0001466258-19-000073", K, "FY2018 Form 10-K", "the FY2018 history vintage: 2014-2018; the business sentences"),
    "IR98": ("0001466258-19-000141", EX, "Q1 2019 results (8-K)", "the Q1 2019 print and its EPS guide"),
    "IR99": ("0001466258-19-000248", EX, "Q2 2019 results (8-K)", "the Q2 2019 print and its EPS guide"),
    "IR100": ("0001466258-19-000262", EX, "Q3 2019 results (8-K)", "the Q3 2019 print and its EPS guide"),
    "IR101": ("0001466258-20-000005", EX, "Q4 and full-year 2019 results (8-K)", "the Q4 2019 print, the 2019 figures as reported and as adjusted"),
    "IR102": ("0001466258-20-000005", "EX-99.2__*.rows.txt", "2020 guidance slide (8-K)", "the 2020 revenue guide for the company without its Industrial segment"),
    "IR103": ("0001466258-20-000064", K, "FY2019 Form 10-K", "the FY2019 history vintage: 2015-2019; the business sentences"),
    "IR104": ("0001140361-20-004470", EX, "completion of the separation of Industrial, new name and symbol (8-K)", "0.8824 of a Gardner Denver share for each share, distributed on February 29, 2020; the name and the symbol TT"),
    "IR105": ("0001466258-20-000089", "EX-99.1__*.rows.txt", "pro forma statements without Industrial (8-K)", "2017-2019 without Industrial"),
    "IR106": ("0001466258-20-000089", "EX-99.2__*.rows.txt", "selected adjusted figures without Industrial (8-K)", "2018 and 2019 adjusted, without Industrial"),
    "IR107": ("0001466258-20-000110", EX, "recast business segments (8-K)", "2018 and 2019 net revenues by the three regional segments"),
    "IR108": ("0001466258-20-000115", EX, "Q1 2020 results (8-K)", "the Q1 2020 print; the 2020 guidance suspended"),
    "IR109": ("0001466258-20-000188", EX, "Q2 2020 results (8-K)", "the Q2 2020 print; the 2020 guidance not reinstated"),
    "IR110": ("0001466258-20-000229", EX, "Q3 2020 results (8-K)", "the Q3 2020 print"),
    "IR111": ("0001466258-21-000006", EX, "Q4 and full-year 2020 results (8-K)", "the Q4 2020 print, the 2020 figures as reported and as adjusted, the FY2021 EPS guide"),
    "IR112": ("0001466258-21-000027", K, "FY2020 Form 10-K", "the FY2020 history vintage: 2016-2020 without Industrial; the $0.59 quarterly dividend; the business sentences"),
    "IR113": ("0001466258-21-000086", EX, "Q1 2021 results (8-K)", "the Q1 2021 print and its guide"),
    "IR114": ("0001466258-21-000167", EX, "Q2 2021 results (8-K)", "the Q2 2021 print and its guide"),
    "IR115": ("0001466258-21-000186", EX, "Q3 2021 results (8-K)", "the Q3 2021 print and its guide"),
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
    SOURCES[sid] = {"published": day, "filed": how, "title": f"{OLDCO if int(sid[2:]) < 104 else NEWCO}, {title} (accession {acc})",
                    "url": f"https://www.sec.gov/Archives/edgar/data/1466258/{acc.replace('-', '')}/{r[4]}", "supports": supports}
g["SOURCES"].update(SOURCES)
pub = g["pub"]
assert [pub(s) for s in NEW] == sorted(pub(s) for s in NEW) and pub("IR91") >= START and pub("IR115") <= CUT

# ── the 10-Ks: five-year tables, diluted shares, quarters ──
TENK = {"IR92": 2017, "IR97": 2018, "IR103": 2019, "IR112": 2020}
QREV = {}
for sid, last in TENK.items():
    s = sec(sid, r"^Item 6\. SELECTED FINANCIAL DATA", -1, r"^Item 7\.")
    rev, eps, inc = row(s, "Net revenues", 5), row(s, "Continuing operations", 5, r"^Diluted:"), row(s, "Continuing operations", 5)
    FIVE[sid] = {last - i: {"rev": rev[i], "eps": eps[i], "inc": inc[i]} for i in range(5)}
    DIL[sid] = {last - i: v for i, v in enumerate(row(sec(sid, "."), "Weighted-average number of diluted shares(?: outstanding)?", 3))}
    qs = [[num(c) for c in norm(l).split(" | ")[1:]] for l in ROWS[sid] if re.match(r"Net revenues \|", norm(l)) and len(norm(l).split(" | ")) == 5 and all(is_num(c) for c in norm(l).split(" | ")[1:])]
    QREV[sid] = {last - i: next(q for q in qs if abs(sum(q) - rev[i]) < 0.35) for i in (0, 1)}
same = lambda a, b, y: all(FIVE[a][y][k] == FIVE[b][y][k] for k in ("rev", "eps"))
for a, b in (("IR92", "IR85"), ("IR97", "IR92"), ("IR103", "IR97")):
    assert all(same(a, b, y) for y in set(FIVE[a]) & set(FIVE[b])), (a, b, "a restated year")
assert not any(same("IR112", "IR103", y) for y in range(2016, 2020))          # the FY2020 10-K restates every year it shares, without Industrial

# ── prints ──
PRINTS = [("Q4 2017", "IR91"), ("Q1 2018", "IR93"), ("Q2 2018", "IR94"), ("Q3 2018", "IR95"), ("Q4 2018", "IR96"), ("Q1 2019", "IR98"), ("Q2 2019", "IR99"), ("Q3 2019", "IR100"), ("Q4 2019", "IR101"),
          ("Q1 2020", "IR108"), ("Q2 2020", "IR109"), ("Q3 2020", "IR110"), ("Q4 2020", "IR111"), ("Q1 2021", "IR113"), ("Q2 2021", "IR114"), ("Q3 2021", "IR115")]
# what the company leaves out, with the rows that print it: (text, rows of this year's table, rows of last year's)
ITEMS = {
    "IR91": ("a net benefit of $241.2M from the US tax law and other discrete items and restructuring costs of $13.6M left out ($0.91 a share, net); restructuring and a legal settlement left out of the year-ago quarter",
             ["(a) | Restructuring costs | 13.6 | 61.7", "(d) | US tax legislation and other discrete items | (232.7) | (232.7)", "(e) | US tax legislation impact on NCI | (8.5) | (8.5)", "(c) | Legal Settlement | 16.4 | 16.4"]),
    "IR93": ("restructuring costs of $44.4M and debt redemption charges of $16.6M left out ($0.19 a share); restructuring left out of the year-ago quarter", ["(a) | Restructuring costs | 44.4", "(b) | Debt redemption premium and related charges | 16.6", "(a) | Restructuring costs | 32.7"]),
    "IR94": ("restructuring costs of $7.1M and a provisional tax-reform adjustment left out ($0.03 a share); restructuring and a tax adjustment in Latin America left out of the year-ago quarter",
             ["(a) | Restructuring costs | 7.1 | 51.5", "(d) | Tax impact for provisional adjustments derived from Tax Reform | 1.6 | 1.6", "(c) | Latin America discrete non-cash tax adjustment | 33.3 | 33.3"]),
    "IR95": ("tax benefits of $105.6M and restructuring costs of $20.1M left out ($0.36 a share, net); restructuring left out of the year-ago quarter",
             ["(a) | Restructuring costs | 20.1 | 71.6", "(d) | Tax Reform non-cash measurement period adjustments | (77.1) | (75.5)", "(e) | U.S. discrete non-cash tax adjustment | (28.5) | (28.5)"]),
    "IR96": ("tax charges of $60.0M, net, and restructuring costs of $21.8M left out ($0.32 a share); the benefit of the US tax law and restructuring left out of the year-ago quarter",
             ["(a) | Restructuring costs | 21.8 | 93.4", "(d) | Tax Reform non-cash measurement period adjustments | 66.5 | (9.0)", "(e) | U.S. discrete non-cash tax adjustment | (6.5) | (35.0)"]),
    "IR98": ("restructuring costs of $17.1M and purchase costs of $1.9M left out ($0.07 a share); restructuring and debt redemption charges left out of the year-ago quarter", ["(a) | Restructuring costs | 17.1", "(b) | Acquisition related transaction costs | 1.9"]),
    "IR99": ("restructuring costs of $26.4M, costs of the purchase of Precision Flow Systems of $17.1M and of the Industrial separation of $16.1M left out ($0.21 a share); restructuring left out of the year-ago quarter",
             ["(a) | Restructuring costs | 26.4 | 43.5", "(b) | PFS acquisition-related transaction costs | 10.3 | 12.2", "(c) | PFS inventory step-up and backlog amortization | 6.8 | 6.8", "(d) | Industrial Segment separation-related costs | 16.1 | 16.1"]),
    "IR100": ("restructuring costs of $24.5M, costs of the purchase of Precision Flow Systems of $7.7M and of the Industrial separation of $29.0M left out ($0.21 a share); tax benefits and restructuring left out of the year-ago quarter",
              ["(a) | Restructuring costs | 24.5 | 68.0", "(b) | PFS acquisition-related transaction costs | 0.5 | 12.7", "(c) | PFS inventory step-up and backlog amortization | 7.2 | 14.0", "(d) | Industrial Segment separation-related costs | 29.0 | 45.1"]),
    "IR101": ("costs of the Industrial separation of $51.4M, restructuring costs of $22.1M and costs of the purchase of Precision Flow Systems of $4.6M left out ($0.28 a share); tax charges and restructuring left out of the year-ago quarter",
              ["(a) | Restructuring costs (COGS & SG&A) | 22.1 | 90.1", "(b) | PFS acquisition-related transaction costs (SG&A) | 0.2 | 12.9", "(c) | PFS inventory step-up and backlog amortization (COGS & SG&A) | 4.4 | 18.4",
               "(d) | Industrial Segment separation-related costs (SG&A) | 49.5 | 94.6", "(e) | Industrial Segment separation activities resulting in foreign exchange losses | 1.9 | 1.9"]),
    "IR108": ("restructuring and transformation costs of $36.5M, a separation tax charge of $40.3M and a legal liability gain of $17.4M left out ($0.22 a share, net); restructuring left out of the year-ago quarter, restated without Industrial",
              ["(a) | Restructuring costs (COGS & SG&A) | 25.6", "(b) | Transformation Costs (SG&A) | 10.9", "(c) | Legacy Legal Liability Adjustment | (17.4)", "(e) | Separation-related tax adjustments | 40.3"]),
    "IR109": ("restructuring and transformation costs of $47.1M left out ($0.13 a share); restructuring left out of the year-ago quarter, restated without Industrial", ["(a) | Restructuring costs (COGS & SG&A) | 37.5 | 63.1", "(b) | Transformation costs (SG&A) | 9.6 | 20.5"]),
    "IR110": ("restructuring and transformation costs of $18.3M left out ($0.05 a share); restructuring left out of the year-ago quarter, restated without Industrial", ["(a) | Restructuring costs (COGS & SG&A) | 8.2 | 71.3", "(b) | Transformation costs (SG&A) | 10.1 | 30.6"]),
    "IR111": ("restructuring and transformation costs of $5.9M and a gain of $2.4M left out ($0.02 a share, net); restructuring left out of the year-ago quarter, restated without Industrial",
              ["(a) | Restructuring costs (COGS & SG&A) | 4.4 | 75.7", "(b) | Transformation costs (SG&A) | 1.5 | 32.1", "(e) | Gain on M&A transaction | (2.4) | (2.4)", "(g) | Separation-related tax costs | 0.8 | 41.1"]),
    "IR113": ("restructuring and transformation costs of $14.7M left out ($0.05 a share); restructuring, a separation tax charge and a legal liability gain left out of the year-ago quarter", ["(a) | Restructuring costs (COGS & SG&A) | 10.3", "(b) | Transformation costs (SG&A) | 4.4"]),
    "IR114": ("restructuring and transformation costs of $5.3M left out ($0.01 a share); the same costs left out of the year-ago quarter", ["(a) | Restructuring costs (COGS & SG&A) | 1.5 | 11.8", "(b) | Transformation costs (SG&A) | 3.8 | 8.2"]),
    "IR115": ("restructuring and transformation costs of $12.5M, purchase costs of $1.8M and a charge of $7.2M for two subsidiaries in Chapter 11 left out ($0.07 a share); restructuring and transformation costs left out of the year-ago quarter",
              ["(a) | Restructuring costs (COGS & SG&A) | 7.9 | 19.7", "(b) | Transformation costs (SG&A) | 4.6 | 12.8", "(c) | M&A transaction costs (SG&A) | 1.8 | 1.8", "(d) | Charges related to certain entities deconsolidated under Chapter 11 | 7.2 | 7.2"])}
# to 2019 the first highlight that names a segment (the rule of 2017); from 2020, with one business, the first highlight on bookings
OUTLOOK = {
    "IR91": "Bookings up 10 percent; organic bookings* up 8 percent with strength in both Climate and Industrial", "IR93": "Bookings growth up 14 percent; organic bookings* up 9 percent with growth in both Climate and Industrial",
    "IR94": "Bookings growth up 18 percent; organic bookings* up 15 percent with growth in both Climate and Industrial", "IR95": "Reported and organic bookings* up 11 percent; sustained growth in Climate and Industrial",
    "IR96": "Bookings up 16 percent; organic bookings* up 17 percent with strength in both Climate and Industrial", "IR98": "Reported revenues up 6 percent; organic revenues* up 8 percent led by the Climate segment",
    "IR99": "Strong HVAC and Industrial bookings growth", "IR100": "Reported revenues up 8 percent and organic revenues* up 6 percent led by the Climate segment", "IR101": "Reported revenues up 7 percent; organic revenues* up 5 percent led by the Climate segment",
    "IR108": "Reported bookings up 5 percent; organic bookings* up 6 percent led by strength in the Americas", "IR109": "Reported bookings of $3.3 billion, reported and organic bookings* down 7 percent",
    "IR110": "Reported bookings of $3.5 billion, reported and organic bookings* up 7 percent", "IR111": "Enterprise reported bookings up 4 percent; enterprise organic bookings up 3 percent driven by growth in all segments",
    "IR113": "Reported bookings of $4.1 billion, up 34 percent; organic bookings* up 31 percent", "IR114": "Reported bookings of $4.4 billion, up 34 percent; organic bookings* up 30 percent",
    "IR115": "Reported bookings of $4.3 billion, up 22 percent; organic bookings* up 20 percent"}
BUY = {
    "IR91": "The company repurchased $1 billion or 11.8 million shares during 2017; $106 million or 1.2 million shares repurchased in the fourth quarter.", "IR93": "The company repurchased $250 million or 2.8 million shares in the first quarter.",
    "IR94": "Repurchased $500 million or 5.6 million shares year to date through June 30; $250 million or 2.8 million shares repurchased in the second quarter.",
    "IR95": "Year to date, the company has returned over $850 million to shareholders through share repurchases ($514 million) and dividends ($351 million).",
    "IR96": "During 2018, the company deployed $285 million in acquisitions and returned a significant amount of cash to shareholders with $480 million in dividends and $900 million in share repurchases.",
    "IR98": "Year to date, the Company has returned approximately $378 million to shareholders through share repurchases ($250 million) and dividends ($128 million).",
    "IR99": "Year to date, the Company has returned approximately $509 million to shareholders through share repurchases ($250 million) and dividends ($259 million).",
    "IR100": "Year to date, the Company has returned approximately $883 million to shareholders through share repurchases ($500 million) and dividends ($383 million).",
    "IR101": "Fiscal 2019 capital deployment of $510 million in dividends, $1.5 billion in acquisitions and $750 million in share repurchases", "IR108": "The Company does not plan to repurchase shares in the first half of 2020.",
    "IR109": "The Company did not repurchase shares in the first half of 2020.",
    "IR111": "For the full-year 2020, the company deployed capital of $183 million for acquisitions, $507 million in dividends, $300 million in debt retirement and $250 million in share repurchases.",
    "IR113": "The Company deployed capital of $70 million for acquisitions and investments, $104 million in share repurchases and $300 million in debt retirement in the quarter.",
    "IR114": "The Company deployed capital of $85 million for acquisitions and investments, $300 million for debt retirement and executed approximately $600 million in share repurchases through August 4, 2021.",
    "IR115": "The Company has deployed approximately $1.8 billion year-to-date including $422 million in dividends, $340 million for acquisitions and related investments, $600 million in share repurchases and $425 million for debt retirement."}
YNOTE = {
    "IR91": ("without $61.7M of restructuring costs", "2017 $4.51, the company's figure without the benefits of the US tax law, restructuring and a tax adjustment in Latin America ($5.14 with them), from the Q4 2017 release"),
    "IR96": ("without $93.4M of restructuring costs", "2018 $5.61, the company's figure without restructuring, debt redemption charges and tax-reform adjustments ($5.43 with them), from the Q4 2018 release"),
    "IR101": ("without $216.0M of restructuring, purchase and separation costs", "2019 $6.37, the company's figure without restructuring and the costs of the purchase of Precision Flow Systems and of the Industrial separation ($5.61 with them), from the Q4 2019 release"),
    "IR111": ("without $107.8M of restructuring and transformation costs", "2020 $4.46, the company's figure without restructuring, transformation costs and a separation tax charge ($4.02 with them), from the Q4 2020 release")}
REGION = (("amer", "Americas"), ("emea", "Europe, Middle East & Africa"), ("apac", "Asia Pacific"))


def region(sid, table, end):
    """Net revenues by region from the table's 'Americas | Net revenues | now | year ago' rows."""
    _, a, b = sec(sid, table, 0, end)
    out = {}
    for k, name in REGION:
        l = next(norm(l) for l in ROWS[sid][a:b] if norm(l).startswith(f"{name} | Net revenues |"))
        out[k] = [num(c) for c in need(sid, l).split(" | ")[2:4]]
    return out


out, moved, AGO = [], [], {}
for qn, sid in PRINTS:
    q, fy = int(qn[1]), int(qn[-4:])
    new = int(sid[2:]) >= 104                    # Trane Technologies: three regions, the reconciliation in tables 2 and 3
    s, n = sec(sid, r"^(?:Condensed )?Consolidated Income (?:\(Loss\) )?Statement", 0, "^SEE ATTACHED|^Business Review"), 4 if q != 1 else 2
    rev, op = row(s, "Net revenues", 2), row(s, "Operating income", 2)
    ge, sh = row(s, "Continuing operations", 2, r"^Diluted earnings"), row(s, "Diluted:?", 1, SHR)[0]
    if new:
        seg = region(sid, "^Table 4$", "^Table 5$")
    else:
        b = sec(sid, "^Business Review", 0, "^Table 3$")
        seg = {k: row(b, "Net revenues", n, f"^{name}$") for k, name in (("climate", "Climate"), ("ind", "Industrial"))}
    assert all(abs(sum(v[i] for v in seg.values()) - rev[i]) < 0.35 for i in (0, 1)), (sid, rev, seg)
    raw = {"rev_m": rev[0], "rev_prior_m": rev[1], **{f"{k}{x}_m": seg[k][i] for k in seg for i, x in ((0, ""), (1, "_prior"))}, "op_m": op[0], "op_prior_m": op[1]}
    a_ = 2 if new else 3
    t1, t0 = sec(sid, f"^Table {a_}$", 0, f"^Table {a_ + 1}$"), sec(sid, f"^Table {a_ + 1}$", 0, f"^Table {a_ + 2}$")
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
    for x in [*ITEMS[sid][1], OUTLOOK[sid]]:
        need(sid, x)
    assert f"${abs(e1[1]):.2f} a share" in ITEMS[sid][0], (sid, e1)
    debt = round(nums(sid, sec(sid, "."), r"Debt Balance.*")[0][0] / 1000, 1)
    p = {"quarter": qn, "fy": fy, "q": q, "published": pub(sid), "source": sid, "release": pub(sid), "release_time": f"8-K {SOURCES[sid]['filed']}", "raw": raw,
         "sales_b": r4(rev[0] / 1000), "sales_pct": pct(rev[1], rev[0]), "clim_pct": None, "ind_pct": None if new else pct(seg["ind"][1], seg["ind"][0]), "sec_pct": None,
         "op_margin": om, "op_margin_prior": op0, "op_margin_bp": round((om - op0) * 100 + 0.0, 1), "margin_quote": mq,
         "eps_q": eq, "eps_q_prior": eq0, "eps_gaap": ge[0], "eps_gaap_prior": ge[1], "items_note": ITEMS[sid][0], "diluted_shares_m": sh, "debt_b": debt, "debt_date": f"{QEND[q]}, {fy}",
         "outlook": OUTLOOK[sid], "buyback_quote": need(sid, BUY[sid]) if sid in BUY else "", "next_print": f"Q{q % 4 + 1} {fy + (q == 4)} results (the next quarterly release)"}
    if q == 4:
        yv = lambda lab, aft=None: row(s, lab, 4, aft)[2:]
        yr, ye, ys = yv("Net revenues"), yv("Continuing operations", r"^Diluted earnings"), yv("Diluted:?", SHR)
        last = lambda lab, aft=None: nums(sid, t1, lab, aft)[0][-1]
        oa, pa, ta, ea = last("Operating income"), last("Earnings from continuing operations before income taxes"), -last(r"(?:Benefit \(provision\)|Provision) for income taxes"), last("Continuing operations", "^Diluted earnings per common share")
        what, note = YNOTE[sid]
        assert f"${ea:.2f}" in note and f"${ye[0]:.2f}" in note and 0.5 < ye[0] / ea < 2, (sid, ye, ea)     # neither distorted by charges nor by gains
        yop = row(s, "Operating income", 4)[2]
        assert abs(float(re.search(r"\$([\d.]+)M", what)[1]) - (oa - yop)) < 0.06, (sid, what, oa - yop)
        if new:
            sy = region(sid, "^Table 5$", "^Table 6$")
            grp, basis = [[name, sy[k][0], pct(sy[k][1], sy[k][0])] for k, name in REGION], f"FY{fy % 100:02d} net revenues by region, $M ({sid})"
        else:
            grp, basis = [[name, seg[k][2], pct(seg[k][3], seg[k][2])] for k, name in (("climate", "Climate"), ("ind", "Industrial"))], f"FY{fy % 100:02d} net revenues by segment, $M ({sid})"
        assert abs(sum(x[1] for x in grp) - yr[0]) < 0.35, (sid, grp, yr)
        p["fy_actual"] = {
            "fy": fy, "fy_label": f"FY{fy % 100:02d}", "eps_normalized": ea, "revenue_usd_b": r4(yr[0] / 1000), "diluted_shares_m": ys[0], "sales_growth": pct(yr[1], yr[0]),
            "op_margin": round(oa / yr[0] * 100, 2), "op_margin_note": f"operating income ${oa:,.1f}M, {what}, on net revenues of ${yr[0]:,.1f}M",
            "pretax_margin": round(pa / yr[0] * 100, 2), "pretax_margin_note": f"earnings before income taxes ${pa:,.1f}M, without the one-off items the company lists, on the same net revenues",
            "tax_rate": r4(ta / pa), "tax_note": f"${ta:,.1f}M on those earnings before income taxes", "groups": grp, "groups_basis": basis, "eps_note": note}
        p["fy_gaap"] = ye[0]                     # kept aside for the check against the 10-K
    by[qn] = p
    out.append(p)
for sid, last in TENK.items():
    for q in (1, 2, 3, 4):
        assert abs(QREV[sid][last][q - 1] - by[f"Q{q} {last}"]["raw"]["rev_m"]) < 0.06, (sid, last, q)
for q in (1, 2, 3, 4):                           # 2019's quarters without Industrial: the FY2020 10-K against the releases of 2020
    assert abs(QREV["IR112"][2019][q - 1] - by[f"Q{q} 2020"]["raw"]["rev_prior_m"]) < 0.06, q

# ── guides: the fiscal year's organic growth (method r2's local-currency guide), as from the Q4 2016 release no quarter is guided ──
CO = "continuing operations, adjusted: without restructuring"
TAXN, SEPN, TRN = f"{CO}, debt redemption charges and tax-reform items", f"{CO} and the costs of the purchase of Precision Flow Systems and of the Industrial separation", f"{CO} and transformation costs"
WITHOUT = "as stated, reported and organic, for the company without its Industrial segment"
G = [
    dict(fy=2018, source="IR91", doc="Q4 2017 release", eps_guide=[5.00, 5.20], eps_note=CO, **year("IR91", 2018, [3, 3.5], [5, 5.5]),
         quotes=["Revenues up 5 percent to 5.5 percent; organic revenues up 3 percent to 3.5 percent compared with 2017.", "adjusted EPS from continuing operations of $5.00 to $5.20."]),
    dict(fy=2018, source="IR94", doc="Q2 2018 release", eps_guide=[5.50, 5.50], eps_note=TAXN, **year("IR94", 2018, [7, 8], [9, 10]),
         quotes=["Reported | 5.0% to 5.5% | 9.0% to 10.0%", "Organic | 3.0% to 3.5% | 7.0% to 8.0%", "EPS continuing - adjusted | $5.00 to $5.20 | ~$5.50"]),
    dict(fy=2018, source="IR95", doc="Q3 2018 release", eps_guide=[5.55, 5.60], eps_note=TAXN, quotes=["EPS continuing - adjusted | ~$5.50 | $5.55 to $5.60"]),
    dict(fy=2019, source="IR96", doc="Q4 2018 release", eps_guide=[6.15, 6.35], eps_note=CO, **year("IR96", 2019, [5, 6], [4, 5]),
         quotes=["Revenues up 4 percent to 5 percent; organic revenues up 5 percent to 6 percent compared with 2018.", "adjusted EPS from continuing operations of $6.15 to $6.35."]),
    dict(fy=2019, source="IR98", doc="Q1 2019 release", eps_guide=[6.35, 6.35], eps_note=CO, quotes=["Full year adjusted continuing EPS guidance is raised from $6.15 to $6.35 to approximately $6.35."]),
    dict(fy=2019, source="IR99", doc="Q2 2019 release", eps_guide=[6.40, 6.40], eps_note=SEPN, quotes=["increase our fiscal 2019 adjusted continuing EPS guidance from approximately $6.35 to approximately $6.40."]),
    dict(fy=2019, source="IR100", doc="Q3 2019 release", eps_guide=[6.40, 6.40], eps_note=SEPN, quotes=["we remain confident in our ability to deliver our full year guidance of approximately $6.40 in adjusted continuing EPS for 2019."]),
    dict(fy=2020, source="IR102", doc="2020 guidance slide of January 29, 2020", fy_growth=[3, 5], fy_growth_note=WITHOUT, quotes=["Reported / Organic** Revenue ~$13.5B to ~$13.7B ~3.0% to ~5.0% growth"]),
    dict(fy=2020, source="IR104", doc="2020 guidance slide of January 29, 2020, from the separation of Industrial", also=["IR102"], fy_growth=[3, 5], fy_growth_note=WITHOUT, fy_revenue_b=[13.5, 13.7],
         quotes=["The Industrial segment of the former Ingersoll-Rand plc has been separated and combined with Gardner Denver."], also_quotes={"IR102": ["Reported / Organic** Revenue ~$13.5B to ~$13.7B ~3.0% to ~5.0% growth"]}),
    dict(fy=2020, source="IR108", doc="Q1 2020 release", withdrawn="the Company is suspending previously communicated financial guidance for 2020", quotes=["the Company is suspending previously communicated financial guidance for 2020"]),
    dict(fy=2020, source="IR109", doc="Q2 2020 release", withdrawn="the Company has not reinstated financial guidance for 2020", quotes=["the Company has not reinstated financial guidance for 2020"]),
    dict(fy=2021, source="IR111", doc="Q4 2020 release", eps_guide=[5.30, 5.50], eps_note=TRN, quotes=["adjusted EPS of $5.30 to $5.50, up 19 percent to 23 percent."]),
    dict(fy=2021, source="IR113", doc="Q1 2021 release", eps_guide=[6.00, 6.00], eps_note=TRN, **year("IR113", 2021, [9, 9], [10.5, 10.5]),
         quotes=["Reported revenues up approximately 10.5 percent; organic revenues up approximately 9 percent versus 2020.", "adjusted continuing EPS of $6.00, up 35 percent versus 2020."]),
    dict(fy=2021, source="IR114", doc="Q2 2021 release", eps_guide=[6.05, 6.05], eps_note=TRN, **year("IR114", 2021, [11, 11], [13.5, 13.5]),
         quotes=["Reported revenues up approximately 13.5 percent; organic revenues up approximately 11 percent versus 2020.", "adjusted continuing EPS of $6.05, up 36 percent versus 2020."]),
    dict(fy=2021, source="IR115", doc="Q3 2021 release", eps_guide=[6.05, 6.05], eps_note=TRN, **year("IR115", 2021, [11, 11], [13.5, 13.5]),
         quotes=["Reported revenues up approximately 13.5 percent; organic revenues up approximately 11 percent versus 2020.", "adjusted continuing EPS of $6.05, up 36 percent versus 2020."]),
]
need("IR93", "Expect to exceed high end of annual guidance range on enterprise revenue and earnings per share")      # a guide restated in words: the range stands
need("IR102", "“Apples to Apples” Climate Segment Adj. OI Margin 15.3% to 15.7% +30 to +70 bps Unallocated Corporate Costs ~$260M -- Stranded Costs see slide 20")   # a segment's margin: no field
GUIDES = [{"fy": x["fy"], "published": pub(x["source"]), "source": x["source"], "also_sources": x.get("also", []), "doc": x["doc"], "quotes": [need(x["source"], t_) for t_ in x["quotes"]],
           "also_quotes": {s: [need(s, t_) for t_ in v] for s, v in x.get("also_quotes", {}).items()}, "q_guide": None, "trane_revenue_b": None,
           **{k: x.get(k) for k in ("eps_guide", "eps_note", "fy_growth", "fy_growth_note", "fy_revenue_b", "op_margin_step_bp", "op_margin_guide", "op_margin_scope")},
           **({"withdrawn": x["withdrawn"]} if "withdrawn" in x else {})} for x in G]
assert all(set(x) - {"withdrawn"} == set(F["guides"][0]) for x in GUIDES)

# ── dividends, the name, the distribution of Industrial ──
DIV = [{"published": pub(s), "source": s, "quarterly": v, "quote": need(s, t_), "note": n} for s, v, t_, n in (
    ("IR94", 0.53, "Increased the quarterly dividend 18 percent to $0.53 per share; $2.12 per share annualized.", "$0.53 a quarter, raised from $0.45, announced in June 2018"),
    ("IR112", 0.59, "In February 2021, we announced an 11% increase in our quarterly share dividend from $0.53 to $0.59 per ordinary share that will begin with our March 2021 payment.", "$0.59 a quarter, raised from $0.53, from March 2021"))]
NAMES = [{"published": pub("IR104"), "source": "IR104", "company": NEWCO, "symbol": "TT", "exchange": "NYSE", "quote": need("IR104", "begins trading today on the New York Stock Exchange under the new ticker symbol “TT.”")}]
DIST = [{"published": pub("IR104"), "source": "IR104", "effective": "2020-03-02", "yahoo_factor": 1.289, "shares_per_share": "0.8824",
         "quote": need("IR104", "As a result of the transaction, our shareholders received 0.8824 shares of Gardner Denver common stock with respect to each of our shares owned as of February 24, 2020."),
         "note": "a distribution, not a split: the factor Yahoo books on the first day without the Industrial segment is undone for the days before it, and no per-share fact is restated"}]

# ── 2017-2019 without Industrial (8-K of March 5, 2020), and the one-off tests on that basis ──
PF = {}
for y in (2019, 2018, 2017):
    s = sec("IR105", rf"^For the Year Ended December 31, {y}$", 0, "^See Notes")
    v = lambda lab, n_=3, aft=None: row(s, lab, n_, aft)
    rv, oi, pt, tx, ni = v("Net revenues"), v("Operating income"), v("Earnings before income taxes"), v(r"Benefit \(provision\) for income taxes"), v(r"Net earnings from continuing operations attributable to Trane Technologies plc")
    ep, shs = v("Diluted", 2, "^Earnings per share"), v("Diluted", 2, "^Weighted-average number")
    assert rv[0] == FIVE["IR103"][y]["rev"] and ep[0] == FIVE["IR103"][y]["eps"] and shs[0] == shs[1] == DIL["IR103"][y], (y, "the reported column against the 10-K")
    assert (rv[2], ep[1]) == (FIVE["IR112"][y]["rev"], FIVE["IR112"][y]["eps"]), (y, "the pro forma figures against the FY2020 10-K")
    PF[y] = {"rev": rv[2], "oi": oi[2], "pt": pt[2], "tx": -tx[2], "ni": ni[2], "gaap": ep[1], "eps": ep[1], "sh": shs[1]}
for y in (2019, 2018):
    s = sec("IR106", rf"^For the Year Ended December 31, {y}$|^For the year ended December 31, {y}$", 0, "^See Notes")
    a = lambda lab, aft=None: nums("IR106", s, lab, aft)[0]
    e, o, t_, x_ = a(r"Continuing operations attributable to Trane Technologies plc"), a(r"Operating income.*"), a("Earnings from continuing operations before income taxes"), a("Provision for income taxes")
    assert e[0] == PF[y]["gaap"] and o[0] == PF[y]["oi"]
    PF[y].update(eps=e[-1], oi_adj=o[-1], pt_adj=t_[-1], tx_adj=-x_[-1])
assert (PF[2017]["eps"], PF[2018]["eps"], PF[2019]["eps"]) == (4.16, 4.15, 4.86)
assert by["Q4 2020"]["raw"]["rev_prior_m"] == 3183.7 and nums("IR111", sec("IR111", "^Table 3$", 0, "^Table 4$"), "Continuing operations", "^Diluted earnings per common share")[0][-1] == PF[2019]["eps"]
T17 = {"source": "IR105", "income_m": PF[2017]["ni"], "benefits_after_tax_m": 241.2, "charges_after_tax_m": -33.3, "without_m": round(PF[2017]["ni"] - 241.2 + 33.3, 1), "eps_reported": PF[2017]["gaap"],
       "ratio": round(PF[2017]["ni"] / (PF[2017]["ni"] - 241.2 + 33.3), 2), "note": "the benefits of the US tax law and the tax adjustment in Latin America (IR91): under twice the figure without them, so the year is not distorted and stays at GAAP; no filing to date prints it adjusted without Industrial"}
i16 = FIVE["IR112"][2016]["inc"]
T16 = {"source": "IR112", "income_m": i16, "benefits_after_tax_m": 362.9, "charges_after_tax_m": 0.0, "without_m": round(i16 - 362.9, 1), "eps_reported": FIVE["IR112"][2016]["eps"], "ratio": round(i16 / (i16 - 362.9), 2),
       "note": "the gain on the Hussmann stake less restructuring and a legal settlement, Industrial's part in (IR91): under twice the figure without them, so the year is not distorted and stays at GAAP; the company's $4.13 holds Industrial"}
assert 1 < T17["ratio"] < 2 and 1 < T16["ratio"] < 2 and FIVE["IR112"][2016]["eps"] == 4.67
need("IR91", "(e) | Impact of adjustments on earnings from continuing operations attributable to Ingersoll-Rand plc | 20.4 | (362.9)")

# ── vintages ──
BIZ, CYC, C334 = g4["BIZ"]["IR85"], g4["CYC"], g2["C334"]
CLIMATE = "bring efficient and sustainable climate solutions to buildings, homes and transportation"
VINT, OLD10 = [], ["IR85", "IR79", "IR73", "IR68", *g4["OLD10"]]


def reads(k):
    """Each theme's reading on the 10-K's own words; the scopes are the registry's, applied as written."""
    load(k)
    t, doc = TXT[k], SRC[k][4]
    r = {}
    assert not re.search(r"streaming|television|cable network|e-commerce|retailer|electric vehicle(?!s? business)|crypto|bitcoin|blockchain", t.replace("Small Electric Vehicle", ""), re.I), k
    v_ = f"among the outside services the company uses ('{need(k, 'third party vendors including cloud services')}')"
    acct = "Customer's Accounting for Implementation Costs Incurred in a Cloud Computing Arrangement"
    r["CLOUD"] = f"which the {doc} names only " + (f"in an accounting standard and {v_}" if acct in t else v_)
    assert (acct in t) == (k != "IR92")
    if k == "IR112":
        need(k, "online learning courses")
        r["ECOMMERCE"] = f"which the {doc} does not mention (its word 'online' stands for staff courses and surveys): the company makes and services equipment and runs no stores of the kind in the scope"
    else:
        assert not re.search(r"\bonline\b", t, re.I), k
        r["ECOMMERCE"] = f"which the {doc} does not mention: the company makes and services equipment and runs no stores of the kind in the scope"
    r["STREAMING"] = f"which the {doc} does not mention"
    q_ = need(k, "Such regulatory uncertainty extends to future incentives for energy efficient buildings and vehicles and costs of compliance, which may impact the demand for our products")
    r["ENERGY_TRANSITION"] = f"is not this company's business: it holds no reserves and no refinery; the {doc} speaks of climate rules as a cost and a source of demand ('{q_}')"
    if k != "IR112":
        r["EV"] = f"is not this company's business: it makes no powertrains or car parts and sells no fuel; the {doc} names no electric cars, and the company's own are golf, utility and '{need(k, 'consumer low-speed vehicles')}'"
    return r


SEP_READ = lambda doc: {"EV": f"is not this company's business: it makes heating, cooling and transport refrigeration equipment, no powertrains or car parts, and sells no fuel; the {doc} names no electric cars",
                        "CRYPTO": f"which the {doc} does not mention"}


def why(k, after=None):
    doc = SRC[k][4]
    a = f"CYCLICAL: the {doc} says '{need(k, CYC)}'"
    if k == "IR112":
        return f"{a}; the company says 'We {need(k, CLIMATE)}'; and '{need(k, 'our operations are affected by worldwide, regional and industry-specific economic factors as well as political and social factors wherever we operate or do business')}'"
    eco = f"and '{need(k, g['ECO'])}'"
    if after:
        return f"{a}; the company, since the separation of its Industrial segment, says 'we {need(after, CLIMATE)}'; {eco}"
    return f"{a}; the company '{need(k, BIZ)}'; {eco}"


need("IR112", "We " + CLIMATE)


def put(sid, doc, k, last, hist, normalization, extra):
    eps, rev, sh, de, ds, src = hist
    v = {"published": pub(sid), "doc": doc, "sources": sorted({sid, k, *src}, key=lambda s: int(s[2:]), reverse=True), "fy_label": f"FY{last % 100:02d}", "eps_normalized": eps, "revenue_usd_b": rev, "diluted_shares_m": sh, "eps_detail": de, "shares_detail": ds,
         "why": why(k), "kind": "CYCLICAL", "one_off_test": {}, "normalization": normalization, "business_line": "climate and industrial products, services and solutions", "theme_reads": reads(k), **extra}
    assert v["eps_normalized"].keys() == rev.keys() == sh.keys() and len(rev) == 10 and all(pub(s) <= v["published"] for s in v["sources"]), doc
    VINT.append(json.loads(json.dumps(v)))


def from_print(qn, k):
    p = by[qn]
    a, fy = p["fy_actual"], p["fy"]
    assert FIVE[k][fy]["rev"] == round(a["revenue_usd_b"] * 1000, 1) and DIL[k][fy] == a["diluted_shares_m"] and FIVE[k][fy]["eps"] == p["fy_gaap"], (k, "the 10-K against the release")
    for name, v, _ in a["groups"]:
        assert any(norm(l).startswith(f"Net revenues | {v:,.1f} |") for l in ROWS[k]), (k, name)
    return {**{"prev_fy_" + x: a[x] for x in ("sales_growth", "op_margin", "op_margin_note", "pretax_margin", "pretax_margin_note")}, "tax_rate": a["tax_rate"], "tax_note": f"{a['tax_note']} ({p['source']})",
            "groups": a["groups"], "groups_basis": a["groups_basis"].replace(p["source"], k)}


HEAD, KEEP, T334, OWN, Y11, SEAM = (g4[k] for k in ("HEAD", "KEEP", "T334", "OWN", "Y11", "SEAM"))
Y11N = Y11.replace("2011 its $2.08", "2011 is the company's $2.08")          # the first exception once 2008 has left the ten years
assert Y11N != Y11
OWN = {**OWN, 2017: "2017 its $4.51 ($5.14 with the benefits of the US tax law, restructuring and a tax adjustment in Latin America)", 2018: "2018 its $5.61 ($5.43 with restructuring, debt redemption charges and tax-reform adjustments)",
       2019: "2019 its $6.37 ($5.61 with restructuring and the costs of the purchase of Precision Flow Systems and of the Industrial separation)"}
own = lambda a, b: ", ".join(OWN[y] for y in range(a, b + 1))
O = {**g4["O"], 2011: g4["C11"], 2017: ("IR91", 4.51, "the company's figure without the benefits of the US tax law, restructuring and a tax adjustment in Latin America"),
     2018: ("IR96", 5.61, "the company's figure without restructuring, debt redemption charges and tax-reform adjustments"),
     2019: ("IR101", 6.37, "the company's figure without restructuring and the costs of the purchase of Precision Flow Systems and of the Industrial separation")}
over = lambda last, drop=(): {y: c for y, c in O.items() if y <= last and y not in drop}
hist = lambda last, k, ov: g2["history"](last, [*[x for x in ("IR112", "IR103", "IR97", "IR92") if pub(x) <= pub(k)], *OLD10], ov)
ALL = "every year without Allegion"
put("IR92", "FY2017 Form 10-K", "IR92", 2017, hist(2017, "IR92", over(2017)), f"{HEAD}{T334}{KEEP}, {Y11}, {own(2012, 2017)}; {SEAM}", from_print("Q4 2017", "IR92"))
put("IR97", "FY2018 Form 10-K", "IR97", 2018, hist(2018, "IR97", over(2018)), f"{HEAD}{Y11N}, {own(2012, 2018)}; {ALL}", from_print("Q4 2018", "IR97"))
H19 = hist(2019, "IR103", over(2019))
put("IR103", "FY2019 Form 10-K", "IR103", 2019, H19, f"{HEAD}{Y11N}, {own(2012, 2019)}; {ALL}", from_print("Q4 2019", "IR103"))
# the 8-K of March 5, 2020: 2017-2019 without Industrial (the reading of the 8-Ks of December 2007 and December 2013)
eps, rev, sh, de, ds, src = json.loads(json.dumps(H19))
SEPB = "without Industrial, from the 8-K of March 5, 2020"
for y, x in PF.items():
    ks, basis = ("IR105", f"GAAP, {SEPB}") if y == 2017 else ("IR106", f"the company's adjusted figure {SEPB}")
    eps[str(y)], rev[str(y)], sh[str(y)] = x["eps"], r4(x["rev"] / 1000), x["sh"]
    de[str(y)], ds[str(y)] = {"printed": x["eps"], "source": ks, "divided_by": 1, "basis": basis}, {"printed_m": x["sh"], "source": "IR105", "times": 1}
src = [d["source"] for d in [*de.values(), *ds.values()]] + [next(c for c in ["IR103", "IR97", "IR92", *OLD10] if y in FIVE[c]) for y in range(2010, 2017)]
p9, p8 = PF[2019], PF[2018]
NSEP = (f"{HEAD}{Y11N}, {own(2012, 2016)}; from 2017 without Industrial: 2017 $4.16, GAAP (the company's $4.51 holds Industrial, and no filing to date prints the year adjusted without it), 2018 the company's $4.15 without restructuring, debt redemption charges and "
        f"tax-reform adjustments ($4.03 with them) and 2019 its $4.86 without restructuring ($4.69 with it); 2010-2016 with Industrial; {ALL}")
XSEP = dict(why=why("IR103", "IR104"), one_off_test={"2017": T17}, prev_fy_sales_growth=pct(p8["rev"], p9["rev"]), prev_fy_op_margin=round(p9["oi_adj"] / p9["rev"] * 100, 2),
            prev_fy_op_margin_note=f"operating income ${p9['oi_adj']:,.1f}M, without $52.6M of restructuring costs, on net revenues of ${p9['rev']:,.1f}M, {SEPB}", prev_fy_pretax_margin=round(p9["pt_adj"] / p9["rev"] * 100, 2),
            prev_fy_pretax_margin_note=f"earnings before income taxes ${p9['pt_adj']:,.1f}M, without restructuring costs, on the same net revenues", tax_rate=r4(p9["tx_adj"] / p9["pt_adj"]),
            tax_note=f"${p9['tx_adj']:,.1f}M on those earnings before income taxes (IR106)", business_line="heating, cooling and transport refrigeration systems, services and solutions",
            company_kind="heating, cooling and transport refrigeration company", theme_reads={**reads("IR103"), **SEP_READ("FY2019 Form 10-K")})
need("IR104", "through heating, cooling and transport refrigeration solutions")
SG = {y: next(x[1] for x in by[f"Q4 {y}"]["fy_actual"]["groups"] if x[0] == "Climate") for y in (2018, 2019)}
assert SG == {2018: p8["rev"], 2019: p9["rev"]}                              # the company without Industrial is its Climate segment
put("IR105", "FY2019 Form 10-K, with 2017-2019 as the 8-K of March 5, 2020 publishes them without Industrial", "IR103", 2019, (eps, rev, sh, de, ds, [*src, "IR106", "IR104"]), NSEP,
    dict(groups=[["Climate", p9["rev"], pct(p8["rev"], p9["rev"])]], groups_basis="FY19 net revenues without Industrial, $M: the former Climate segment (IR105)", **XSEP))
# the 8-K of April 8, 2020: the same figures by region
R7 = {}
sid_, a_, b_ = sec("IR107", "Dollar amounts in millions")
cur = None
for l in ROWS["IR107"][a_:b_]:
    c = norm(l).split(" | ")
    if c[0] in ("Americas", "Europe, Middle East and Africa", "Asia Pacific"):
        cur = c[0].replace(" and Africa", " & Africa")
    if cur and cur not in R7 and c[0] == "Net revenues":
        need("IR107", l)
        R7[cur] = [num(x) for x in c[1:3]]
assert list(R7) == [n for _, n in REGION] and all(abs(sum(v[i] for v in R7.values()) - PF[2019 - i]["rev"]) < 0.06 for i in (0, 1)), R7
put("IR107", "FY2019 Form 10-K, with 2017-2019 without Industrial and the segments as the 8-K of April 8, 2020 recasts them", "IR103", 2019, (eps, rev, sh, de, ds, [*src, "IR105", "IR106", "IR104"]), NSEP,
    dict(groups=[[n, v[0], pct(v[1], v[0])] for n, v in R7.items()], groups_basis="FY19 net revenues by region, $M, without Industrial (IR107)", **XSEP))
# the FY2020 10-K: 2016-2020 without Industrial
O20 = {**over(2015), 2018: ("IR106", 4.15, f"the company's adjusted figure {SEPB}"), 2019: ("IR111", 4.86, "the company's figure without restructuring, on the operations without Industrial"),
       2020: ("IR111", 4.46, "the company's figure without restructuring, transformation costs and a separation tax charge")}
put("IR112", "FY2020 Form 10-K", "IR112", 2020, hist(2020, "IR112", O20),
    (f"{HEAD}{Y11N}, {own(2012, 2015)}; from 2016 without Industrial: 2016 $4.67 and 2017 $4.16, GAAP (the company's $4.13 and $4.51 hold Industrial, and no filing to date prints the years adjusted without it), 2018 the company's $4.15 ($4.03 with "
     f"restructuring, debt redemption charges and tax-reform adjustments), 2019 its $4.86 ($4.69 with restructuring) and 2020 its $4.46 ($4.02 with restructuring, transformation costs and a separation tax charge); 2011-2015 with Industrial; {ALL}"),
    dict(from_print("Q4 2020", "IR112"), one_off_test={"2016": T16, "2017": T17}, business_line=XSEP["business_line"], company_kind=XSEP["company_kind"], theme_reads={**reads("IR112"), **SEP_READ("FY2020 Form 10-K")}))
for p in out:
    p.pop("fy_gaap", None)

# ── prices as traded: the FY2017 10-K's quarterly highs and lows, then the average prices paid in the companies' monthly repurchase tables ──
NQ, Q_ = g["NQ"], g["Q_"]
pc, off, mc = 0, [], 0
for i, (a, b) in enumerate(Q_):
    l = next(l for l in ROWS["IR92"] if re.match(rf"{NQ[i]} \| \$? ?\d\d\.\d\d \| \$? ?\d\d\.\d\d \|", norm(l)))
    hi, lo = [num(norm(c)) for c in need("IR92", l).split(" | ")[1:3]]
    ds_ = [d for d in DAYS if f"2017-{a}" <= d <= f"2017-{b}"]
    for v_, best in ((hi, [max(PX[d][k] for d in ds_) for k in (0, 2)]), (lo, [min(PX[d][k] for d in ds_) for k in (1, 2)])):
        pc += 1
        if all(abs(v_ / x - 1) > 0.012 for x in best):
            off.append((2017, i + 1, v_, [round(x, 2) for x in best]))
MON = "January February March April May June July August September October November December".split()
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

facts = {**F, "sources": {**F["sources"], **SOURCES}, "history_vintages": F["history_vintages"] + VINT, "prints": F["prints"] + out, "guides": F["guides"] + GUIDES, "dividends": F["dividends"] + DIV,
         "company_names": F["company_names"] + NAMES, "distributions": F["distributions"] + DIST}
facts = json.loads(json.dumps(facts))
print("prices: quarterly highs and lows", pc, "monthly average prices paid", mc, "outside:", off)
print("year-ago quarters whose revenue was recast since their own release:", moved)
print("year-ago quarters whose adjusted EPS or margin differs from their own release (own EPS, now, own margin, now):", AGO)
if CHECK_ONLY:
    same_ = disk == facts
    print("fact sheet", "unchanged" if same_ else "DIFFERS")
    sys.exit(not same_)
with open(SHEET, "w", encoding="utf-8") as fh:
    json.dump(facts, fh, ensure_ascii=False, indent=1)
    fh.write("\n")
with open(os.path.join(DIR, "checklist_2018.json"), "w", encoding="utf-8") as fh:
    json.dump(g["CHECK"], fh, ensure_ascii=False, indent=1)
print(f"{len(SOURCES)} new sources, {len(VINT)} vintages, {len(out)} prints, {len(GUIDES)} guides, {sum(map(len, g['CHECK'].values()))} strings on the checklist")
