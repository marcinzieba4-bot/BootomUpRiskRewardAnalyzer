#!/usr/bin/env python3
"""Extend retro/facts/TT.json (Ingersoll-Rand plc, NYSE: IR; TT is the series key) with 2010-2013, asserting every earlier fact unchanged.

gen_tt.py runs first, in memory: it regenerates the 2008-2009 sheet from the filings, and the sheet on disk, less everything published
from 2010-01-01, must equal it. The same discipline holds for the new filings: each figure comes from its own labelled row, every rate is
computed, every quotation is asserted word for word in its own filing and goes on the verbatim checklist. Downloads: those of gen_tt.py's
docstring, then

    $E fetch 1466258 DIR/irplc --from 2010-03-02 --to 2014-01-20 --forms 8-K 8-K/A 10-Q 10-K
    python3 -I retro/generators/tt/gen_tt_2010.py DIR [--check]     # -> retro/facts/TT.json, DIR/checklist_2010.json
    python3 -I retro/tools/verbatim.py DIR/checklist_2010.json

(gen_tt.py run on its own writes the 2008-2009 sheet: run this file after it.) What the batch reads and decides: retro/README.md, "TT 2010-2013".
"""
import contextlib
import io
import json
import os
import re
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
SHEET = os.path.join(HERE, "..", "..", "facts", "TT.json")
DIR, CHECK_ONLY = sys.argv[1], "--check" in sys.argv
START, CUT = "2010-01-01", "2013-12-31"

# ── the 2008-2009 sheet, regenerated, and the sheet on disk without the later facts ──
code = open(os.path.join(HERE, "gen_tt.py"), encoding="utf-8").read()
OLD = 'OUT = os.path.join(ROOT, "retro", "facts", "TT.json")'
assert code.count(OLD) == 1
with tempfile.TemporaryDirectory() as tmp, contextlib.redirect_stdout(io.StringIO()):
    argv, sys.argv = sys.argv, ["gen_tt.py", DIR]
    g = {"__name__": "gen_tt", "__file__": os.path.join(HERE, "gen_tt.py")}
    exec(compile(code.replace(OLD, f"OUT = {os.path.join(tmp, 'TT.json')!r}"), g["__file__"], "exec"), g)
    sys.argv = argv
F = json.loads(json.dumps(g["facts"]))
disk = json.load(open(SHEET, encoding="utf-8"))
for k in ("history_vintages", "prints", "guides", "dividends", "company_names", "events", "splits"):
    assert [x for x in disk[k] if x["published"] < START] == F[k], (k, "an earlier fact differs")
assert {s: v for s, v in disk["sources"].items() if v["published"] < START} == F["sources"] and disk["rule_t"] == F["rule_t"], "an earlier source or rule T differs"
row, sec, need, num, norm, pct, r4 = (g[k] for k in ("row", "sec", "need", "num", "norm", "pct", "r4"))
SRC, ROWS, TXT, FIVE, load = g["SRC"], g["ROWS"], g["TXT"], g["FIVE"], g["load"]
g["CHECK"].clear()

# ── the new sources ──
EX, K = "EX-99.1__*.rows.txt", "10-K__*.rows.txt"
NEW = {
    "IR37": ("0001193125-10-007231", EX, "historical sector results on the new segments (8-K)", "2007 to Q3 2009 on the segments used from the fourth quarter of 2009"),
    "IR38": ("0001193125-10-029786", EX, "Q4 and full-year 2009 results (8-K)", "the Q4 2009 print, the 2009 figures as reported and as adjusted, the FY2010 and Q1 2010 guides"),
    "IR39": ("0001193125-10-043035", K, "FY2009 Form 10-K", "the FY2009 history vintage: 2005-2009; the business sentences"),
    "IR40": ("0001193125-10-090952", EX, "Q1 2010 results (8-K)", "the Q1 2010 print and its guides"),
    "IR41": ("0001193125-10-159809", EX, "expected Q2 2010 results and a planned divestiture (8-K)", "the Q2 2010 revenue forecast"),
    "IR42": ("0001193125-10-164595", EX, "Q2 2010 results (8-K)", "the Q2 2010 print and its guides"),
    "IR43": ("0001193125-10-234225", EX, "Q3 2010 results (8-K)", "the Q3 2010 print and its guides"),
    "IR44": ("0001193125-11-028279", EX, "Q4 and full-year 2010 results (8-K)", "the Q4 2010 print, the 2010 figures, 2009 restated, the FY2011 and Q1 2011 guides"),
    "IR45": ("0001193125-11-042044", K, "FY2010 Form 10-K", "the FY2010 history vintage: 2006-2010; the business sentences"),
    "IR46": ("0001193125-11-093622", EX, "dividend and share repurchase program (8-K)", "the $0.12 quarterly dividend"),
    "IR47": ("0001193125-11-104591", EX, "Q1 2011 results (8-K)", "the Q1 2011 print and its guides"),
    "IR48": ("0001193125-11-193139", EX, "Q2 2011 results (8-K)", "the Q2 2011 print and its guides; 2010 without Hussmann"),
    "IR49": ("0001193125-11-213283", EX, "agreement to sell a majority of Hussmann (8-K)", "the FY2011 EPS guide maintained"),
    "IR50": ("0001445305-11-002858", "EX-99.1__*.rows.txt", "revised 2011 estimates (8-K)", "the lower FY2011 EPS guide and the Q3 2011 revenue estimate"),
    "IR51": ("0001193125-11-275508", EX, "Q3 2011 results (8-K)", "the Q3 2011 print and its guides; Hussmann back in continuing operations"),
    "IR52": ("0001193125-12-045319", EX, "Q4 and full-year 2011 results (8-K)", "the Q4 2011 print, the 2011 figures as reported and as adjusted, 2010 restated, the FY2012 and Q1 2012 guides"),
    "IR53": ("0001445305-12-000370", K, "FY2011 Form 10-K", "the FY2011 history vintage: 2007-2011; the $0.16 quarterly dividend; the 2011 quarters; the business sentences"),
    "IR54": ("0001193125-12-171911", EX, "Q1 2012 results (8-K)", "the Q1 2012 print and its guides"),
    "IR55": ("0001193125-12-308231", EX, "Q2 2012 results (8-K)", "the Q2 2012 print and its guides"),
    "IR56": ("0001193125-12-427922", EX, "Q3 2012 results (8-K)", "the Q3 2012 print and its guides"),
    "IR57": ("0001193125-12-496101", "8-K__*.rows.txt", "plan to spin off the security businesses, repurchase program and dividend (8-K)", "the $0.21 quarterly dividend"),
    "IR58": ("0001193125-13-033575", EX, "Q4 and full-year 2012 results (8-K)", "the Q4 2012 print, the 2012 figures as reported and as adjusted, the FY2013 and Q1 2013 guides"),
    "IR59": ("0001466258-13-000006", K, "FY2012 Form 10-K", "the FY2012 history vintage: 2008-2012; the business sentences"),
    "IR60": ("0001193125-13-166176", EX, "Q1 2013 results (8-K)", "the Q1 2013 print and its guides"),
    "IR61": ("0001193125-13-294972", EX, "Q2 2013 results (8-K)", "the Q2 2013 print and its guides"),
    "IR62": ("0001193125-13-403293", EX, "Q3 2013 results (8-K)", "the Q3 2013 print and its guides"),
    "IR63": ("0001466258-13-000062", EX, "analyst and investor meeting slides (8-K)", "the 2013 operating margin forecast; the 2013 forecast for the company without its security businesses"),
    "IR64": ("0001466258-13-000066", "8-K__*.rows.txt", "completion of the spin-off of Allegion (8-K)", "one Allegion share for every three shares, distributed on December 1, 2013"),
    "IR65": ("0001466258-13-000069", EX, "pro forma statements without Allegion (8-K)", "2010-2012 without Allegion"),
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
    SOURCES[sid] = {"published": day, "filed": how, "title": f"Ingersoll-Rand plc, {title} (accession {acc})",
                    "url": f"https://www.sec.gov/Archives/edgar/data/1466258/{acc.replace('-', '')}/{r[4]}", "supports": supports}
g["SOURCES"].update(SOURCES)
pub, f_ = g["pub"], g["f_"]
assert [pub(s) for s in NEW] == sorted(pub(s) for s in NEW) and pub("IR37") >= START and pub("IR65") <= CUT

# ── the 10-Ks: five-year tables, diluted shares, segments, quarters ──
TENK = {"IR39": 2009, "IR45": 2010, "IR53": 2011, "IR59": 2012}
SEG4 = ("Climate Solutions", "Residential Solutions", "Industrial Technologies", "Security Technologies")
DIL, SEGS, QREV = {}, {}, {}
for sid, last in TENK.items():
    s = sec(sid, r"^Item 6\. SELECTED FINANCIAL DATA", -1, r"^Item 7\.")
    rev, eps = row(s, "Net revenues", 5), row(s, "Continuing operations", 5, r"^Diluted:")
    FIVE[sid] = {last - i: {"rev": rev[i], "eps": eps[i]} for i in range(5)}
    DIL[sid] = {last - i: v for i, v in enumerate(row(sec(sid, "."), "Weighted-average number of diluted shares", 3))}
    s = sec(sid, r"summary of operations by reportable segments", -1)
    SEGS[sid] = {n: row(s, "Net revenues|Revenues", 3, f"^{n}$") for n in SEG4}
    assert all(abs(sum(v[i] for v in SEGS[sid].values()) - rev[i]) < 0.35 for i in range(3)), (sid, "segments against net revenues")
    qs = [norm(l) for l in ROWS[sid] if re.match(r"Net revenues \|", norm(l)) and len(norm(l).split(" | ")) == 5]
    qs = [[num(c) for c in l.split(" | ")[1:]] for l in qs]
    QREV[sid] = {last - i: next(q for q in qs if abs(sum(q) - rev[i]) < 0.35) for i in (0, 1)}
for a, b in (("IR45", "IR39"), ("IR53", "IR45"), ("IR59", "IR53")):
    for y in set(FIVE[a]) & set(FIVE[b]):
        same = FIVE[a][y] == FIVE[b][y]
        assert same or (a, b) != ("IR59", "IR53"), (a, b, y)       # the FY2010 and FY2011 10-Ks restate the years before them
assert FIVE["IR39"][2008]["eps"] == -8.54 and FIVE["IR45"][2008]["eps"] == FIVE["IR53"][2008]["eps"] == FIVE["IR59"][2008]["eps"] == -8.41

# ── prints ──
LINES = {"csol": "Climate Solutions", "res": "Residential Solutions", "ind": "Industrial Technologies", "sec": "Security Technologies"}
QEND = {1: "March 31", 2: "June 30", 3: "September 30", 4: "December 31"}
PRINTS = [("Q4 2009", "IR38"), ("Q1 2010", "IR40"), ("Q2 2010", "IR42"), ("Q3 2010", "IR43"), ("Q4 2010", "IR44"), ("Q1 2011", "IR47"), ("Q2 2011", "IR48"), ("Q3 2011", "IR51"), ("Q4 2011", "IR52"),
          ("Q1 2012", "IR54"), ("Q2 2012", "IR55"), ("Q3 2012", "IR56"), ("Q4 2012", "IR58"), ("Q1 2013", "IR60"), ("Q2 2013", "IR61"), ("Q3 2013", "IR62")]
# the company's figures without the items it names, this quarter's then the year-ago quarter's: ((operating margin, row), (...)), ((EPS, row), (...)); None: as reported
ADJ = {
    "IR38": (((8.2, "Operating margin | 6.7% | n/a | 8.2% | -96.2% | n/a | 7.5%"), (7.5, None)), ((0.48, "Adjusted Continuing EPS | 0.48 | 0.53"), (0.53, None))),
    "IR40": ((None, None), ((0.16, "Total Adjusted EPS | 0.16 | (0.06)"), (-0.06, None))),
    "IR51": (((11.3, "Operating margin | 4.6% | 11.3%"), None), ((0.81, "Adjusted EPS Continuing Operations | 0.81 | 0.80"), (0.80, None))),
    "IR52": (((9.5, "Operating margin | 9.7% | 9.5%"), None), ((0.76, "Adjusted EPS from Continuing Operations | 0.76 | 0.62 | 2.82 | 2.36"), (0.62, None))),
    "IR54": (((6.7, "Operating margin | 6.7% | 6.7%"), (7.0, "Operating margin | 1.3% | 7.0%")), ((0.31, "Continuing operations | 0.31 | — | 0.31"), (0.34, "Continuing operations | (0.21) | 0.55 | 0.34"))),
    "IR55": (((12.4, "Operating margin | 12.5% | 12.4%"), (12.2, "Operating margin | 7.3% | 12.2%")), ((1.15, "Adjusted EPS Continuing Operations | 1.15 | 0.92"), (0.92, None))),
    "IR56": (((12.5, "Operating margin | 12.5% | 12.5% | 10.8% | 10.7%"), (11.4, "Operating margin | 4.6% | 11.4% | 4.6% | 10.4%")), ((1.07, "Continuing operations | 1.07 | — | 1.07 | 2.52 | 0.01 | 2.53"), (0.81, "Continuing operations | 0.28 | 0.53 | 0.81 | 0.43 | 1.64 | 2.07"))),
    "IR58": (((10.6, "Operating margin | 10.6% | 10.6% | 10.7% | 10.7%"), (9.5, "Operating margin | 9.7% | 9.5% | 5.8% | 10.2%")), ((0.76, "Adjusted EPS from Continuing Operations | 0.76 | 0.76 | 3.29 | 2.82"), (0.76, None))),
    "IR60": (((7.4, "Operating margin | 6.2% | 7.4%"), (7.5, "Operating margin | 6.7% | 7.5%")), ((0.42, "Continuing operations | 0.31 | 0.11 | 0.42"), (0.37, "Continuing operations | 0.31 | 0.06 | 0.37"))),
    "IR61": (((13.0, "Operating margin | 12.3% | 13.0% | 9.6% | 10.5%"), (12.8, "Operating margin | 12.5% | 12.8% | 9.9% | 10.4%")), ((1.14, "Continuing operations | 1.03 | 0.11 | 1.14 | 1.35 | 0.20 | 1.55"), (1.18, "Continuing operations | 1.14 | 0.04 | 1.18 | 1.45 | 0.11 | 1.56"))),
    "IR62": (((14.0, "Operating margin | 10.0% | 14.0% | 9.8% | 11.7%"), (12.6, "Operating margin | 12.5% | 12.6% | 10.8% | 11.1%")), ((1.16, "Continuing operations | 0.57 | 0.59 | 1.16 | 1.92 | 0.79 | 2.71"), (1.08, "Continuing operations | 1.07 | 0.01 | 1.08 | 2.52 | 0.11 | 2.63"))),
}
NOITEM = "no one-off item taken out by the company"
ITEMS = {"IR38": "about $50M of restructuring costs left out", "IR40": "a health-care tax charge of $0.12 a share left out of EPS; restructuring costs of about $0.02 stay in",
         "IR42": f"{NOITEM}; about $17M of restructuring and productivity investments stay in", "IR43": f"{NOITEM}; about $25M of restructuring and productivity investments stay in",
         "IR44": f"{NOITEM} in the quarter", "IR47": f"{NOITEM}; the Hussmann display case business is in discontinued operations in both years", "IR48": f"{NOITEM}; Hussmann is in discontinued operations in both years",
         "IR51": "a $265M loss on the sale of Hussmann left out; Hussmann is back in continuing operations in both years", "IR52": "a $5M gain on the sale of Hussmann left out; the year-ago quarter holds Hussmann",
         "IR54": "impairment on the sale of Hussmann left out of the year-ago quarter, which holds Hussmann", "IR55": "the Hussmann sale left out of both quarters; EPS includes a discrete tax benefit of $0.15; the year-ago quarter holds Hussmann",
         "IR56": "the Hussmann loss left out of the year-ago quarter, which holds Hussmann; EPS includes a net discrete tax benefit of $0.09", "IR58": "tax benefits of $0.01 a share from the Hussmann sale left out",
         "IR60": "restructuring and one-time costs of $0.11 a share left out, $0.06 in the year-ago quarter", "IR61": "restructuring and one-time costs of the planned spin-off, $0.11 a share, left out, $0.04 in the year-ago quarter",
         "IR62": "restructuring, spin-off costs, impairment and early debt retirement, $0.59 a share, left out; EPS includes a $0.03 gain on a property sale"}
IQ = {"IR38": ["excluding approximately $50 million of pre-tax restructuring costs, was $0.48"], "IR40": ["excluding a health- care legislation related tax expense of $(0.12), and including $(0.02) of restructuring/productivity investments"],
      "IR42": ["approximately $17 million of pre-tax restructuring/productivity investments"], "IR43": ["approximately $25 million of pre-tax restructuring/productivity investments"],
      "IR47": ["Reported operating results for 2010 and 2011 exclude the Hussmann businesses being divested."], "IR51": ["a pre-tax impairment charge/loss on sale of $265 million", "The results of the recently divested Hussmann refrigeration business are included for the third quarter of 2011 and in all prior periods."],
      "IR55": ["a discrete tax benefit equal to $0.15 of EPS"], "IR56": ["Reported and adjusted EPS included $0.09 from a net discrete tax benefit"], "IR62": ["including a gain of $0.03 per share from a property sale"]}
CASH = "Cash balances and total debt balances were {} {}, respectively"
D9 = (4.1, "December 31, 2009", "IR39", "Total debt | 4,096.6 | 5,124.1 | 1,453.7 | 1,984.6 | 2,117.0")      # the 2010 releases give no total at the quarter end: the last one filed
DEBT = {"IR38": (4.1, None, None, "total financing was reduced by $1.1 billion to a year ending level of approximately $4.1 billion"), "IR40": D9, "IR42": D9, "IR43": D9,
        "IR44": (3.7, None, None, "Year-end debt totaled approximately $3.7 billion"),
        **{s: (d, None, None, CASH.format(c, f"and ${d} billion")) for s, c, d in (("IR47", "$918 million", 3.7), ("IR48", "$1.3 billion", 3.6), ("IR51", "$1.4 billion", 3.6), ("IR52", "$1.2 billion", 3.6), ("IR54", "$1.1 billion", 3.6),
           ("IR55", "$0.9 billion", 3.3), ("IR56", "$0.9 billion", 3.3), ("IR58", "$0.9 billion", 3.2), ("IR60", "$833 million", 3.2), ("IR61", "$2.2 billion", 4.8), ("IR62", "$1.1 billion", 3.5))}}
BUY = {"IR48": "The company also purchased 1.3 million shares during the second quarter as part of a $2 billion share repurchase program", "IR51": "The company purchased 16 million shares during the third quarter",
       "IR52": "The company purchased 19 million shares during the fourth quarter and purchased 36 million shares for approximately $1.2 billion during 2011.",
       "IR55": "The company resumed its share repurchase program in June and has purchased approximately 2.2 million shares for approximately $90 million as of July 19, 2012.",
       "IR56": "The company repurchased 7.6 million shares during the third quarter.", "IR58": "The company purchased approximately 10 million shares during the fourth quarter and purchased a total of 18.4 million shares for $840 million during 2012.",
       "IR61": "the company repurchased approximately 9 million shares for approximately $480 million", "IR62": "the company repurchased approximately 5 million shares for approximately $320 million"}
# the first sentence of each release's Outlook; the 2013 ones open on the structure behind the forecast, so the sentence is the first on markets or, for Q3 2013, on revenues
OUTLOOK = {
    "IR38": "“Ingersoll Rand’s major end markets were showing mixed year-over-year results at the close of 2009,”", "IR40": "“A number of Ingersoll Rand’s major end markets were beginning to show signs of recovery in the first quarter of 2010,”",
    "IR42": "“A number of Ingersoll Rand’s major end markets continued to show signs of recovery in the second quarter of 2010, although some challenges remain,”",
    "IR43": "“A number of Ingersoll Rand’s major end markets continued to recover in the third quarter of 2010, although some notable challenges remain,”",
    "IR44": "“The majority of Ingersoll Rand’s major end-markets continued to recover in the fourth quarter of 2010, although some challenges remain, especially in the commercial building markets in North America and Europe,”",
    "IR47": "The majority of Ingersoll Rand’s major end markets continued to recover in the first quarter of 2011.", "IR48": "The majority of Ingersoll Rand’s major end markets continued to recover in the second quarter of 2011.",
    "IR51": "Ingersoll Rand’s major end markets continued to show a mixed demand pattern in the third quarter of 2011.", "IR52": "Ingersoll Rand’s major end markets showed a mixed and slowing demand pattern in the fourth quarter of 2011.",
    "IR54": "Ingersoll Rand’s major end markets showed a mixed demand pattern in the first quarter of 2012.",
    "IR55": "Ingersoll Rand’s major end markets showed an uneven demand pattern in the second quarter of 2012 with moderate organic growth rates in the United States; slowing, but positive growth in Asia and Latin America; and declining activity in Western Europe.",
    "IR56": "Ingersoll Rand’s major end markets showed an uneven and choppy demand pattern in the third quarter of 2012 with moderate organic growth rates in the United States and Latin America, and declining activity in Western Europe and in Asia.",
    "IR58": "For 2013 the company expects moderate growth in industrial markets, global parts and service, and across most of the company’s businesses in Asia and Latin America.",
    "IR60": "With that backdrop, we will continue to drive our operational excellence initiatives to improve margin", "IR61": "The quarter demonstrated our continued ability to successfully navigate challenging market environments",
    "IR62": "Revenues of $3.7 billion in the third quarter, up 4 percent compared with 2012"}
out, by, moved = [], {p["quarter"]: p for p in F["prints"]}, []
INC = r"^(?:Condensed )?Consolidated Income Statement"
SHR = "^Weighted-average number of"
for qn, sid in PRINTS:
    q, fy = int(qn[1]), int(qn[-4:])
    s = sec(sid, INC, 0, "^Business Review")
    rev, op = row(s, "Net revenues", 2), row(s, r"Operating income(?: \(loss\))?", 2)
    ge, sh = row(s, "Continuing operations", 2, r"^Diluted earnings (?:\(loss\) )?per"), row(s, "Diluted", 1, SHR)[0]
    b = sec(sid, "^Business Review", 0)
    n = 4 if q == 4 else 2
    seg = {k: row(b, "Net revenues", n, f"^{name}") for k, name in LINES.items()}
    assert all(abs(sum(v[i] for v in seg.values()) - rev[i]) < 0.35 for i in (0, 1)), (sid, rev, seg)
    raw = {"rev_m": rev[0], "rev_prior_m": rev[1], **{f"{k}{x}_m": seg[k][i] for k in LINES for i, x in ((0, ""), (1, "_prior"))}, "op_m": op[0], "op_prior_m": op[1]}
    r1 = lambda x, r_: round(x / r_ * 100 + 0.0, 1)
    (m1, m0), (e1, e0) = ADJ.get(sid, ((None, None), (None, None)))
    for x in (m1, m0, e1, e0):
        if x and x[1]:
            need(sid, x[1])
            assert x[0] in [num(c.strip()) for c in x[1].split(" | ")[1:] if g["is_num"](c.strip())], (sid, x)
    om, op0 = m1[0] if m1 else r1(op[0], rev[0]), m0[0] if m0 else r1(op[1], rev[1])
    eq, eq0 = e1[0] if e1 else ge[0], e0[0] if e0 else ge[1]
    ago = by.get(f"Q{q} {fy - 1}")
    if ago["raw"]["rev_m"] != rev[1]:
        moved.append((qn, ago["raw"]["rev_m"], rev[1]))                                    # businesses moved into or out of continuing operations since
    for x in IQ.get(sid, []) + [OUTLOOK[sid]] + ([BUY[sid]] if sid in BUY else []):
        need(sid, x)
    d_ = DEBT[sid]
    need(d_[2] or sid, d_[3])
    p = {"quarter": qn, "fy": fy, "q": q, "published": pub(sid), "source": sid, "release": pub(sid), "release_time": f"8-K {SOURCES[sid]['filed']}", "raw": raw,
         "sales_b": r4(rev[0] / 1000), "sales_pct": pct(rev[1], rev[0]), "clim_pct": None, **{f"{k}_pct": pct(seg[k][1], seg[k][0]) for k in ("ind", "sec")},
         "op_margin": om, "op_margin_prior": op0, "op_margin_bp": round((om - op0) * 100 + 0.0, 1), "margin_quote": m1[1] if m1 else "as reported",
         "eps_q": eq, "eps_q_prior": eq0, "eps_gaap": ge[0], "eps_gaap_prior": ge[1], "items_note": ITEMS[sid], "diluted_shares_m": sh, "debt_b": d_[0], "debt_date": d_[1] or f"{QEND[q]}, {fy}",
         "outlook": OUTLOOK[sid], "buyback_quote": BUY.get(sid, ""), "next_print": f"Q{q % 4 + 1} {fy + (q == 4)} results (the next quarterly release)"}
    if q == 4:
        yv = lambda lab, aft=None: row(s, lab, 4, aft)[2:]
        yr, yo, yp = yv("Net revenues"), yv(r"Operating income(?: \(loss\))?"), yv(r"Earnings (?:\(loss\) )?before income taxes")
        yt, ye, ys = yv("Provision for income taxes"), yv("Continuing operations", r"^Diluted earnings (?:\(loss\) )?per"), yv("Diluted", SHR)
        assert all(abs(sum(v[i] for v in seg.values()) - yr[i - 2]) < 0.35 for i in (2, 3))
        # the year without the items the company lists: (EPS, its row or sentence, operating income, pre-tax, tax without them, what they are)
        if sid == "IR38":
            t4 = sec(sid, r"^For the year ended December 31, 2009", 0)
            oa, ta = row(t4, "Operating income", 3), row(t4, "Tax impact", 1)[0]
            ea = row(t4, "Continuing operations", 3, "^Diluted earnings per common share")
            assert ea == [1.41, 0.24, 1.65] and oa[2] == 953.0
            y = dict(eps=1.65, oi=oa[2], pt=yp[0] + oa[1], tx=-yt[0] - ta, what="without $111.4M of restructuring costs", note="2009 $1.65, the company's figure without restructuring ($1.41 with it), from the Q4 2009 release")
        elif sid == "IR44":
            need(sid, "Full-year 2010 EPS from continuing operations up 60 percent to $2.35 excluding $(0.12) of healthcare tax expense.")
            assert round(ye[0] + 0.12, 2) == 2.35
            y = dict(eps=2.35, oi=yo[0], pt=yp[0], tx=-yt[0], what="as reported", note="2010 $2.35, the company's figure without a health-care tax charge ($2.23 with it), from the Q4 2010 release")
        elif sid == "IR52":
            t4 = sec(sid, r"^Operating margin \| 5\.8% \| 10\.2%$", 0)
            t4 = (sid, t4[1] - 8, t4[2])
            oa, pa, ta = row(t4, "Operating income", 2), row(t4, "Earnings from continuing operations before income taxes", 2), row(t4, "Provision for income taxes", 2)
            assert oa[0] == yo[0] and pa[0] == yp[0] and row(t4, "Continuing operations", 3, "^Diluted earnings per common share") == [1.18, 1.64, 2.82]
            nums = lambda lab: [num(c.strip()) for c in next(norm(l) for l in ROWS[sid][t4[1]:t4[2]] if norm(l).startswith(lab + " |")).split(" | ")[1:] if g["is_num"](c.strip())]
            y = dict(eps=2.82, oi=nums("Operating income")[-1], pt=nums("Earnings from continuing operations before income taxes")[-1], tx=-nums("Provision for income taxes")[-1], what="without the $646.9M loss on the sale of Hussmann",
                     note="2011 $2.82, the company's figure without the loss on the sale of Hussmann ($1.18 with it), from the Q4 2011 release")
            assert abs(y["oi"] - yo[0] - 646.9) < 0.11 and abs(y["pt"] - yp[0] - 646.9) < 0.11 and abs(y["tx"] + yt[0] - 88.9) < 0.11, y
        else:
            need(sid, "Operating income for 2012 totaled $1,505 million ($1,501 million when adjusted for impairment)")
            oi_ = next(norm(l) for l in ROWS[sid] if norm(l).startswith("Operating income | 367.5 | ") and "1,505.2" in l and "AsAdjusted" not in l and len(norm(l).split(" | ")) > 5)
            need(sid, oi_)
            v = [num(c.strip()) for c in oi_.split(" | ")[1:] if g["is_num"](c.strip())]
            assert v[-1] == 1500.7, v
            y = dict(eps=3.29, oi=v[-1], pt=yp[0] - 4.5, tx=-yt[0], what="without a $4.5M gain on the Hussmann sale", note="2012 $3.29, the company's figure without tax benefits and a gain on the sale of Hussmann ($3.30 with them), from the Q4 2012 release")
        a = {"fy": fy, "fy_label": f"FY{fy % 100:02d}", "eps_normalized": y["eps"], "revenue_usd_b": r4(yr[0] / 1000), "diluted_shares_m": ys[0], "sales_growth": pct(yr[1], yr[0]),
             "op_margin": round(y["oi"] / yr[0] * 100, 2), "op_margin_note": f"operating income ${y['oi']:,.1f}M, {y['what']}, on net revenues of ${yr[0]:,.1f}M",
             "pretax_margin": round(y["pt"] / yr[0] * 100, 2), "pretax_margin_note": f"earnings before income taxes ${y['pt']:,.1f}M, {y['what']}, on the same net revenues",
             "tax_rate": r4(y["tx"] / y["pt"]), "tax_note": f"${y['tx']:,.1f}M on those earnings before income taxes",
             "groups": [[name, seg[k][2], pct(seg[k][3], seg[k][2])] for k, name in LINES.items()], "groups_basis": f"FY{fy % 100:02d} net revenues by segment, $M ({sid})", "eps_note": y["note"]}
        p["fy_actual"] = a
        if sid == "IR44":
            p["restates"] = {"2009": {"eps_normalized": ye[1], "revenue_usd_b": r4(yr[1] / 1000), "diluted_shares_m": ys[1]}}
            p["restates_note"] = f"2009 ${ye[1]:.2f}, GAAP, as the Q4 2010 release restates it without two businesses sold in 2010 (it prints no figure for the year without restructuring)"
        if sid == "IR52":
            p["restates"] = {"2010": {"eps_normalized": 2.36, "revenue_usd_b": r4(yr[1] / 1000), "diluted_shares_m": ys[1]}}
            p["restates_note"] = "2010 $2.36 without the health-care tax charge, as the Q4 2011 release restates it"
            assert round(2.36 - ye[1], 2) == 0.12
    if sid == "IR48":                             # its table of 2010 without Hussmann, then in discontinued operations
        t5 = sec(sid, "^2010 Restatement for Hussmann$", 0)
        rv, ep = row(t5, "Net revenues", 5), row(t5, "Diluted earnings per share from continuing operations", 5)
        p["restates"] = {"2010": {"eps_normalized": ep[4], "revenue_usd_b": r4(rv[4] / 1000)}}
        p["restates_note"] = f"2010 ${ep[4]:.2f}, GAAP, as the Q2 2011 release restates it without Hussmann"
    if sid == "IR51":
        a10 = by["Q4 2010"]["fy_actual"]
        p["restates"] = {"2010": {"eps_normalized": a10["eps_normalized"], "revenue_usd_b": a10["revenue_usd_b"]}}
        p["restates_note"] = "2010 $2.35 again, with Hussmann, which the Q3 2011 release puts back into all prior periods"
    by[qn] = p
    out.append(p)
# the latest 10-K's quarters against the releases: the quarters of a year whose own releases already stand on the 10-K's basis
for sid, fy, qs in (("IR45", 2010, (3, 4)), ("IR53", 2011, (4,)), ("IR59", 2012, (1, 2, 3, 4))):
    for q in qs:
        assert QREV[sid][fy][q - 1] == by[f"Q{q} {fy}"]["raw"]["rev_m"] or abs(QREV[sid][fy][q - 1] - by[f"Q{q} {fy}"]["raw"]["rev_m"]) < 0.06, (sid, fy, q, QREV[sid][fy])

# ── guides ──
def dollars(sid, lo, hi, quarter, base, src, unit="B"):
    """A quarter's guide in dollars only, on the year-ago quarter as the latest filing prints it."""
    assert pub(src) <= pub(sid)
    return dict(quarter=quarter, growth=[round((v * 1000 / base - 1) * 100 + 0.0, 1) for v in (lo, hi)], basis=f"in dollars, ${lo:g}-{hi:g}B on the ${base:,.1f}M of Q{quarter[1]} {int(quarter[-4:]) - 1} as published")


def year(lo, hi, base, y):
    return dict(fy_growth=[round((v * 1000 / base - 1) * 100 + 0.0, 1) for v in (lo, hi)], fy_growth_note=f"in dollars, on {y} net revenues of ${base:,.1f}M as published", fy_revenue_b=[lo, hi])


CO = "continuing operations"
Q11 = QREV["IR53"][2011]
R = lambda q: by[q]["raw"]["rev_m"]
S11 = f"{CO}, without the charges of the Hussmann sale"
A13 = f"{CO}, adjusted: without restructuring and the costs of the planned spin-off of the security businesses"
G = [
    dict(fy=2010, source="IR38", doc="Q4 2009 release", eps_guide=[2.20, 2.60], eps_note=f"{CO}, without restructuring ($1.95-2.35 with it)", q=dict(quarter="Q1 2010", growth=[2, 5], basis="as stated"), fy_growth=[2, 5], fy_growth_note="as stated", fy_revenue_b=[13.5, 13.8],
         quotes=["Excluding restructuring, forecast $2.20 to $2.60 earnings per share compared to prior framework of $2.00 to $2.40.", "in the range of $13.5 to $13.8 billion, or an increase of 2% to 5%", "which would be an increase of approximately 2% to 5% compared with the first quarter of 2009"]),
    dict(fy=2010, source="IR40", doc="Q1 2010 release", eps_guide=[2.00, 2.35], eps_note=f"{CO}, without the health-care tax charge, with $0.25 of restructuring and productivity investments", q=dict(quarter="Q2 2010", growth=[3, 6], basis="as stated"), fy_growth=[3, 5], fy_growth_note="as stated", fy_revenue_b=[13.6, 13.8],
         quotes=["Revised range of $2.00 to $2.35 from continuing operations excluding $(0.12) of health-care tax expense.", "in the range of $13.6 to $13.8 billion, or an increase of 3% to 5%", "which would be an increase of approximately 3% to 6% compared with the second quarter of 2009",
                 "also includes the effect of $0.25 per share of restructuring/productivity investments"]),
    dict(fy=2010, source="IR41", doc="8-K of July 16, 2010", q=dict(quarter="Q2 2010", growth=[7, 7], basis="as stated"), quotes=["Second quarter revenues are anticipated to approximate $3.7 billion, which would be an increase of seven percent compared with 2009"]),
    dict(fy=2010, source="IR42", doc="Q2 2010 release", eps_guide=[2.18, 2.38], eps_note=f"{CO}, without the health-care tax charge, with $0.25 of restructuring and productivity investments", q=dict(quarter="Q3 2010", growth=[5, 8], basis="as stated"), fy_growth=[4, 6], fy_growth_note="as stated", fy_revenue_b=[13.7, 13.9],
         quotes=["Full-year EPS guidance increased to a range of $2.18 to $2.38 from continuing operations excluding $(0.12) of health-care tax expense.", "in the range of $13.7 to $13.9 billion, an increase of 4% to 6%", "which would be an increase of approximately 5% to 8% compared with the third quarter of 2009",
                 "includes the effect of $0.25 per share of restructuring/productivity investments"]),
    dict(fy=2010, source="IR43", doc="Q3 2010 release", eps_guide=[2.30, 2.40], eps_note=f"{CO}, without the health-care tax charge, with $0.18 of restructuring and productivity investments", q=dict(quarter="Q4 2010", growth=[7, 10], basis="as stated"), fy_growth=[6, 7], fy_growth_note="as stated", fy_revenue_b=[13.85, 13.95],
         quotes=["Full-year EPS guidance increased to a range of $2.30 to $2.40 from continuing operations excluding $(0.12) of healthcare tax expense.", "in the range of $13,850 to $13,950 million, an increase of 6 to 7 percent", "which would be an increase of approximately 7 to 10 percent compared with the fourth quarter of 2009",
                 "includes the effect of $0.18 per share of restructuring/productivity investments"]),
    dict(fy=2011, source="IR44", doc="Q4 2010 release", eps_guide=[2.90, 3.10], eps_note=CO, q=dict(quarter="Q1 2011", growth=[6, 9], basis="as stated"), fy_growth=[7, 9], fy_growth_note="as stated", fy_revenue_b=[15.0, 15.3],
         quotes=["Full-year 2011 EPS from continuing operations are expected to be in the range of $2.90 to $3.10.", "in the range of $15 to $15.3 billion, an increase of 7 to 9 percent", "which would be an increase of approximately 6 to 9 percent compared with the first quarter of 2010"]),
    dict(fy=2011, source="IR47", doc="Q1 2011 release", eps_guide=[2.90, 3.10], eps_note=CO, q=dict(quarter="Q2 2011", growth=[10, 13], basis="as stated, without Hussmann in either year"), fy_growth=[10, 11], fy_growth_note="as stated, without Hussmann in either year", fy_revenue_b=[14.6, 14.8],
         quotes=["Full-year EPS from continuing operations are expected to be in the range of $2.90 to $3.10.", "in the range of $14.6 billion to $14.8 billion, an increase of 10 to 11 percent", "which would be an increase of approximately 10 to 13 percent compared with the second quarter of 2010"]),
    dict(fy=2011, source="IR48", doc="Q2 2011 release", eps_guide=[2.90, 3.10], eps_note=CO, q=dict(quarter="Q3 2011", growth=[10, 13], basis="as stated, without Hussmann in either year"), fy_growth=[11, 12], fy_growth_note="as stated, without Hussmann in either year", fy_revenue_b=[14.7, 14.9],
         quotes=["Full-year EPS from continuing operations are expected to be in the range of $2.90 to $3.10.", "in the range of $14.7 billion to $14.9 billion, an increase of 11 to 12 percent", "which would be an increase of approximately 10 to 13 percent compared with the third quarter of 2010"]),
    dict(fy=2011, source="IR49", doc="8-K of August 8, 2011", eps_guide=[2.90, 3.10], eps_note=S11, quotes=["The company is maintaining its 2011 full-year EPS from continuing operations guidance range of $2.90 – $3.10, excluding the impact of Hussmann impairment charges."]),
    dict(fy=2011, source="IR50", doc="8-K of September 30, 2011", eps_guide=[2.70, 2.80], eps_note=S11, q=dollars("IR50", 3.90, 3.95, "Q3 2011", R("Q3 2010"), "IR43"), **year(14.85, 15.00, 14079.1, 2010),
         quotes=["Full-year EPS from continuing operations, excluding impairment charges, are preliminarily projected to be in the range of $2.70 to $2.80, including approximately $0.07 per share from Hussmann.",
                 "Third-quarter reported revenues are now expected to be in the range of $3.90 to $3.95 billion, including approximately $200 million of revenue from Hussmann.",
                 "Full-year reported revenues are now expected to be in the range of $14.85 to $15.00 billion, including approximately $600 million of revenue from Hussmann."]),
    dict(fy=2011, source="IR51", doc="Q3 2011 release", eps_guide=[2.70, 2.76], eps_note=S11, q=dollars("IR51", 3.525, 3.625, "Q4 2011", R("Q4 2010"), "IR44"), **year(14.85, 14.95, 14079.1, 2010),
         quotes=["Full-year 2011 guidance for adjusted EPS from continuing operations is $2.70 to $2.76.", "Fourth-quarter revenues are expected to be in the range of $3,525 million to $3,625 million.", "in the range of $14,850 million to $14,950 million"]),
    dict(fy=2012, source="IR52", doc="Q4 2011 release", eps_guide=[2.90, 3.10], eps_note=CO, q=dollars("IR52", 2.975, 3.075, "Q1 2012", R("Q1 2011"), "IR47"), **year(14.0, 14.4, 14782.0, 2011),
         quotes=["Full-year EPS from continuing operations are expected to be in the range of $2.90 to $3.10.", "First-quarter 2012 revenues are expected to be in the range of $2,975 million to $3,075 million.", "in the range of $14,000 million to $14,400 million"]),
    dict(fy=2012, source="IR54", doc="Q1 2012 release", eps_guide=[2.90, 3.10], eps_note=CO, q=dollars("IR54", 3.8, 3.9, "Q2 2012", Q11[1], "IR53"), **year(14.0, 14.4, 14782.0, 2011),
         quotes=["Full-year EPS from continuing operations are expected to be in the range of $2.90 to $3.10.", "Second-quarter 2012 revenues are expected to be in the range of $3.8 billion to $3.9 billion", "in the range of $14.0 billion to $14.4 billion"]),
    dict(fy=2012, source="IR55", doc="Q2 2012 release", eps_guide=[3.15, 3.25], eps_note=CO, q=dollars("IR55", 3.6, 3.7, "Q3 2012", Q11[2], "IR53"), **year(14.0, 14.2, 14782.0, 2011),
         quotes=["Full-year EPS from continuing operations are expected to be in the range of $3.15 to $3.25.", "Third-quarter 2012 revenues are expected to be in the range of $3.6 billion to $3.7 billion", "in the range of $14.0 billion to $14.2 billion"]),
    dict(fy=2012, source="IR56", doc="Q3 2012 release", eps_guide=[3.17, 3.23], eps_note=CO, q=dollars("IR56", 3.4, 3.5, "Q4 2012", Q11[3], "IR53"), **year(13.95, 14.05, 14782.0, 2011),
         quotes=["Full-year EPS from continuing operations are expected to be in the range of $3.17 to $3.23.", "Fourth-quarter 2012 revenues are expected to be in the range of $3.4 billion to $3.5 billion", "in the range of $13.95 billion to $14.05 billion"]),
    dict(fy=2013, source="IR58", doc="Q4 2012 release", eps_guide=[3.45, 3.65], eps_note=A13, q=dollars("IR58", 3.1, 3.2, "Q1 2013", R("Q1 2012"), "IR54"), **year(14.2, 14.6, 14034.9, 2012),
         quotes=["Full-year adjusted EPS from continuing operations are expected to be in the range of $3.45 to $3.65.", "First-quarter 2013 revenues are expected to be in the range of $3.1 billion to $3.2 billion.", "in the range of $14.2 billion to $14.6 billion"]),
    dict(fy=2013, source="IR60", doc="Q1 2013 release", eps_guide=[3.45, 3.65], eps_note=A13, q=dollars("IR60", 3.8, 3.9, "Q2 2013", R("Q2 2012"), "IR55"), **year(14.2, 14.6, 14034.9, 2012),
         quotes=["in the range of $14.2 billion to $14.6 billion with full-year adjusted EPS from continuing operations expected to be in the range of $3.45 to $3.65", "Second-quarter 2013 revenues are expected to be in the range of $3.8 billion to $3.9 billion."]),
    dict(fy=2013, source="IR61", doc="Q2 2013 release", eps_guide=[3.50, 3.60], eps_note=f"{A13}, and early debt retirement", q=dollars("IR61", 3.65, 3.75, "Q3 2013", R("Q3 2012"), "IR56"), **year(14.2, 14.4, 14034.9, 2012),
         quotes=["to be in the range of $14.2 billion to $14.4 billion with full-year adjusted EPS from continuing operations expected to be in the range of $3.50 to $3.60", "Third-quarter 2013 revenues are expected to be in the range of $3.65 billion to $3.75 billion."]),
    dict(fy=2013, source="IR62", doc="Q3 2013 release", eps_guide=[3.55, 3.60], eps_note=f"{A13}, impairment and early debt retirement", q=dollars("IR62", 3.5, 3.6, "Q4 2013", R("Q4 2012"), "IR58"), **year(14.3, 14.4, 14034.9, 2012),
         quotes=["Full-year adjusted EPS from continuing operations is expected to be in the range of $3.55 to $3.60.", "Fourth-quarter 2013 revenues are expected to be in the range of $3.5 billion to $3.6 billion.", "in the range of $14.3 billion to $14.4 billion"]),
    dict(fy=2013, source="IR63", doc="slides of November 12, 2013", op_margin_guide=[11.4, 11.6], op_margin_scope="the company with its security businesses, on 10.7% for 2012",
         quotes=["Operating Margin Improvement 2009 2010 2011 2012 2013F", "10.7% Margins and Leverage 38% 31% 73% 38% 14.1% to 14.3% 11.4% to 11.6%"]),
    dict(fy=2013, source="IR64", doc="slides of November 12, 2013, from the spin-off of Allegion", also=["IR63"], eps_guide=[2.55, 2.60], eps_note="adjusted, pro forma for the company without Allegion ($3.55-3.60 with it)", fy_growth=[2, 3], fy_growth_note="pro forma without Allegion",
         fy_revenue_b=[12.2, 12.3], op_margin_step_bp=[50, 60], op_margin_scope="the company without Allegion", quotes=["On December 1, 2013, Ingersoll Rand completed the Distribution."],
         also_quotes={"IR63": ["Proforma 2013 F Revenue $12.2B to $12.3B Revenue Growth 2% to 3% Operating Income Growth +8% to 9% Operating Margin Change +50 bps to +60 bps Adjusted EPS Pre-Spin $3.55 to $3.60* Stranded Costs (0.10) Security Earnings (0.90) Adjusted EPS Proforma Post Spin $2.55 to $2.60"]}),
]
assert FIVE["IR45"][2010]["rev"] == 14079.1 and FIVE["IR53"][2011]["rev"] == 14782.0 and FIVE["IR59"][2012]["rev"] == 14034.9 and R("Q3 2010") == 3730.3
GUIDES = []
for x in G:
    for s_, qs in x.get("also_quotes", {}).items():
        for t_ in qs:
            need(s_, t_)
    GUIDES.append({"fy": x["fy"], "published": pub(x["source"]), "source": x["source"], "also_sources": x.get("also", []), "doc": x["doc"], "quotes": [need(x["source"], t_) for t_ in x["quotes"]], "also_quotes": x.get("also_quotes", {}),
                   "q_guide": x.get("q"), "trane_revenue_b": None, **{k: x.get(k) for k in ("eps_guide", "eps_note", "fy_growth", "fy_growth_note", "fy_revenue_b", "op_margin_step_bp", "op_margin_guide", "op_margin_scope")}})
assert all(pub(a) <= x["published"] and set(x) == set(F["guides"][0]) for x in GUIDES for a in x["also_sources"] or [x["source"]])

# ── dividends ──
DIV = [{"published": pub(s), "source": s, "quarterly": v, "quote": need(s, t_), "note": n} for s, v, t_, n in (
    ("IR46", 0.12, "declared a quarterly dividend of 12 cents per ordinary share of the company, reflecting a 71 percent increase", "$0.12 a quarter, raised from $0.07, from June 2011"),
    ("IR53", 0.16, "In December 2011, we declared a dividend of $0.16 per ordinary share payable on March 30, 2012 to shareholders of record on March 12, 2012.", "$0.16 a quarter, raised from $0.12, from March 2012"),
    ("IR57", 0.21, "declared a $0.21 cents per share quarterly dividend on the Company’s ordinary shares, representing an increase of approximately 31 percent", "$0.21 a quarter, raised from $0.16, from March 2013"))]

# ── the distribution of Allegion ──
DIST = [{"published": pub("IR64"), "source": "IR64", "effective": "2013-12-02", "yahoo_factor": 1.252, "shares_per_share": "1/3",
         "quote": need("IR64", "In the Distribution, Allegion issued one ordinary share for every three ordinary shares of Ingersoll Rand held of record as of 5:00 p.m., New York City time on November 22, 2013."),
         "note": "a distribution, not a split: the factor Yahoo books on the first day without Allegion is undone for the days before it, and no per-share fact is restated"}]

# ── 2010-2012 without Allegion, and the one-off test of 2011 on that basis ──
PF = {}
for y in (2012, 2011, 2010):
    s = sec("IR65", rf"^For the Year Ended December 31, {y}$", 0, "^See Notes")
    last = lambda lab, aft=None: [num(c.strip()) for c in next(norm(l) for l in ROWS["IR65"][s[1]:s[2]] if norm(l).split(" | ")[0].rstrip(":") == lab).split(" | ")[1:] if g["is_num"](c.strip())]
    rv, oi, pt, tx, ni, ep = (last(x) for x in ("Net revenues", "Operating income", "Earnings before income taxes", "Provision for income taxes", "Net earnings from continuing operations attributable to Ingersoll-Rand plc", "Diluted"))
    shs = row(s, "Diluted:?", 2, "^Weighted-average shares")
    row(s, "Net revenues", 3), row(s, "Diluted:?", 2)
    assert rv[0] == FIVE["IR59"][y]["rev"] and ep == [FIVE["IR59"][y]["eps"], ep[1]] and shs[0] == DIL["IR59"][y], (y, "the reported column against the 10-K")
    PF[y] = {"rev": rv[-1], "oi": oi[-1], "pt": pt[-1], "tx": -tx[-1], "ni": ni[-1], "eps": ep[1], "sh": shs[1]}
need("IR65", "derived from the historical consolidated financial statements of Ingersoll-Rand plc")
need("IR52", "after-tax impairment charge/loss on sale of $558 million")
w11 = round(PF[2011]["ni"] + 558.0, 1)
T11 = {"source": "IR65", "income_m": PF[2011]["ni"], "charges_after_tax_m": -558.0, "without_m": w11, "eps_reported": PF[2011]["eps"], "ratio": round(PF[2011]["ni"] / w11, 2),
       "note": "under half of the figure without the loss on the sale of Hussmann (IR52): distorted, and no filing prints the year without it on this basis, so 2011 leaves the EPS history; the company's $2.82 is on operations that hold Allegion"}
assert T11["ratio"] < 0.5

# ── vintages ──
BIZ = "provides products, services and solutions to enhance the quality and comfort of air in homes and buildings, transport and protect food and perishables, secure homes and commercial properties, and increase industrial productivity and efficiency"
CYC = {"IR39": "we transformed our enterprise portfolio by divesting cyclical, low-growth and asset-intensive businesses", "IR45": "we transformed our enterprise portfolio by divesting cyclical, low-growth and asset-intensive businesses",
       "IR53": "we began transforming our enterprise portfolio in recent years by divesting cyclical, low-growth and asset-intensive businesses"}
SPL = "figures printed before the 2-for-1 split of 2005 are halved"
V08 = F["history_vintages"][-1]
OLDSH = {int(y): (d["printed_m"], d["source"]) for y, d in V08["shares_detail"].items()}
VINT = []


def why(k):
    a = (f"says '{need(k, CYC[k])}', of the businesses the company has sold, and calls none of those it keeps cyclical" if k in CYC else "calls none of the company's businesses cyclical")
    if k not in CYC:
        assert "cyclical" not in TXT[load(k)].lower()
    return f"DURABLE: the {SRC[k][4]} {a}; the company '{need(k, BIZ)}'; and '{need(k, g['ECO'])}'"


def history(last, chain, over):
    """The ten fiscal years to 'last', each from the first filing of 'chain' (newest first) that reports it; 'over': {year: (source, eps, basis, note)}, the company's own figure without its items."""
    eps, rev, sh, de, ds, src = {}, {}, {}, {}, {}, []
    for y in range(last - 9, last + 1):
        k = next(c for c in chain if y in FIVE[c])
        e, basis, ke = FIVE[k][y]["eps"], "GAAP", k
        if y in over:
            ke, e, basis = over[y]
        n, ks = next(((DIL[c][y], c) for c in chain if c in DIL and y in DIL[c]), None) or OLDSH[y]
        eps[str(y)], rev[str(y)], sh[str(y)] = r4(e / f_(ke)), r4(FIVE[k][y]["rev"] / 1000), round(n * f_(ks), 1)
        de[str(y)], ds[str(y)] = {"printed": e, "source": ke, "divided_by": f_(ke), "basis": basis}, {"printed_m": n, "source": ks, "times": f_(ks)}
        src += [k, ke, ks]
    return eps, rev, sh, de, ds, src


def add(sid, doc, fy, hist, k, extra):
    eps, rev, sh, de, ds, src = hist
    VINT.append({"published": pub(sid), "doc": doc, "sources": sorted({sid, k, *src}, key=lambda s: int(s[2:]), reverse=True), "fy_label": f"FY{fy % 100:02d}", "eps_normalized": eps, "revenue_usd_b": rev, "diluted_shares_m": sh,
                 "eps_detail": de, "shares_detail": ds, "why": why(k), "one_off_test": V08["one_off_test"] if "2001" in eps else {}, **extra})


# the 8-K of January 15, 2010: the FY2008 history with 2008 by the new segments; no consolidated figure moves
seg08 = {}
for y in (2007, 2008):
    s = sec("IR37", rf"^For the Year Ended December 31, {y}$", 0, "^OperatingIncome")
    rows_ = [[norm(c) for c in l.split(" | ")] for l in ROWS["IR37"][s[1]:s[2]] if norm(l).split(" | ")[-1] in SEG4]
    seg08[y] = {r[-1]: num([c for c in r[1:-1] if not re.fullmatch(r"\([a-g]\)", c)][-1]) for r in rows_}
    for l in ROWS["IR37"][s[1]:s[2]]:
        if norm(l).split(" | ")[-1] in SEG4:
            need("IR37", l)
    assert set(seg08[y]) == set(SEG4) and abs(sum(seg08[y].values()) - V08["revenue_usd_b"][str(y)] * 1000) < 0.2, seg08
v = {k: x for k, x in json.loads(json.dumps(V08)).items()}
v.update(published=pub("IR37"), doc="FY2008 Form 10-K, with the segments as the 8-K of January 15, 2010 recasts them", sources=["IR37", *V08["sources"]],
         groups=[[n, seg08[2008][n], pct(seg08[2007][n], seg08[2008][n])] for n in SEG4], groups_basis="FY08 net revenues by the segments used from the fourth quarter of 2009, $M, with Trane from its closing (IR37)", business_line="climate, residential, industrial and security solutions")
VINT.append(v)

OLD_ = ["IR31", "IR22", "IR16", "IR15", "IR13", "IR11", "IR9", "IR6"]
C334 = ("IR30", 3.34, "the company's figure without the impairment, the costs of the Trane purchase and restructuring")
C09 = ("IR38", 1.65, "the company's figure without restructuring")
C10 = ("IR44", 2.35, "the company's figure without the health-care tax charge")
C10B = ("IR52", 2.36, "the company's figure without the health-care tax charge")
C11 = ("IR52", 2.82, "the company's figure without the loss on the sale of Hussmann")
C12 = ("IR58", 3.29, "the company's figure without tax benefits and a gain on the sale of Hussmann")
T334 = "2008 is the company's own $3.34 without the impairment, the costs of the Trane purchase and restructuring"
KEEP = " ($(8.41) with them after the sales of 2010; the $3.34 was printed before those sales and is the only figure the company gives)"
HEAD = "GAAP diluted EPS from continuing operations, each year from the latest filing that reports it, but "
CLOUD = "which the {} does not mention"


def from_print(qn, sid, last):
    a = by[qn]["fy_actual"]
    x = {"prev_fy_" + k: a[k] for k in ("sales_growth", "op_margin", "op_margin_note", "pretax_margin", "pretax_margin_note")}
    grp = [[n, SEGS[sid][n][0], pct(SEGS[sid][n][1], SEGS[sid][n][0])] for n in SEG4]
    assert grp == a["groups"] and FIVE[sid][last]["rev"] == a["revenue_usd_b"] * 1000 and DIL[sid][last] == a["diluted_shares_m"], (sid, grp, a["groups"])
    return dict(x, tax_rate=a["tax_rate"], tax_note=f"{a['tax_note']} ({by[qn]['source']})", groups=grp, groups_basis=f"FY{last % 100:02d} net revenues by segment, $M ({sid})", business_line="climate, residential, industrial and security solutions")


add("IR39", "FY2009 Form 10-K", 2009, history(2009, ["IR39", *OLD_], {2008: C334, 2009: C09}), "IR39", dict(
    normalization=f"{HEAD}{T334} ($(8.54) with them), and 2009 its $1.65 without restructuring ($1.41 with it); 2003-2009 without the businesses sold in 2007, 2002 and before with them; {SPL}", **from_print("Q4 2009", "IR39", 2009)))
add("IR45", "FY2010 Form 10-K", 2010, history(2010, ["IR45", "IR39", *OLD_], {2008: C334, 2010: C10}), "IR45", dict(
    normalization=(f"{HEAD}{T334}{KEEP}, and 2010 its $2.35 without a health-care tax charge ($2.23 with it); 2009 at GAAP $1.47: the $1.65 without restructuring was printed before the sales of 2010; "
                   f"2006-2010 without the two businesses sold in 2010, 2003-2005 with them, 2002 and before also with the businesses sold in 2007; {SPL}"), **from_print("Q4 2010", "IR45", 2010)))
for k in ("IR53", "IR59"):
    assert not re.search(r"\bcloud", TXT[load(k)], re.I), k
add("IR53", "FY2011 Form 10-K", 2011, history(2011, ["IR53", "IR45", "IR39", *OLD_], {2008: C334, 2010: C10B, 2011: C11}), "IR53", dict(
    normalization=(f"{HEAD}{T334}{KEEP}, 2010 its $2.36 without a health-care tax charge ($2.24 with it) and 2011 its $2.82 without the loss on the sale of Hussmann ($1.18 with it); 2007-2011 without the "
                   f"businesses sold in 2010 and 2011 that are discontinued operations, 2006 without those of 2010, 2003-2005 with them, 2002 also with the businesses sold in 2007; {SPL}"),
    theme_reads={"CLOUD": CLOUD.format("FY2011 Form 10-K")}, **from_print("Q4 2011", "IR53", 2011)))
N12 = (f"2010 its $2.36 without a health-care tax charge ($2.24 with it), 2011 its $2.82 without the loss on the sale of Hussmann ($1.18 with it) and 2012 its $3.29 without small gains on that sale ($3.30 with them)")
B12 = "2007-2012 without the businesses sold in 2010 and 2011 that are discontinued operations, 2006 without those of 2010, 2003-2005 with them"
H12 = history(2012, ["IR59", "IR53", "IR45", "IR39", *OLD_], {2008: C334, 2010: C10B, 2011: C11, 2012: C12})
X12 = from_print("Q4 2012", "IR59", 2012)
add("IR59", "FY2012 Form 10-K", 2012, H12, "IR59", dict(normalization=f"{HEAD}{T334}{KEEP}, {N12}; {B12}; {SPL}", theme_reads={"CLOUD": CLOUD.format("FY2012 Form 10-K")}, **X12))
# the 8-K of December 5, 2013: 2010-2012 without Allegion (the reading of the 8-K of December 4, 2007 for the businesses sold in 2007)
eps, rev, sh, de, ds, src = json.loads(json.dumps(H12))
PFB = "without Allegion, from the 8-K of December 5, 2013"
for y, x in PF.items():
    eps[str(y)], rev[str(y)], sh[str(y)] = x["eps"], r4(x["rev"] / 1000), x["sh"]
    de[str(y)], ds[str(y)] = {"printed": x["eps"], "source": "IR65", "divided_by": 1, "basis": PFB}, {"printed_m": x["sh"], "source": "IR65", "times": 1}
del eps["2011"], de["2011"]
src = [d["source"] for d in [*de.values(), *ds.values()]] + [next(c for c in ["IR59", "IR53", "IR45", "IR39", *OLD_] if y in FIVE[c]) for y in range(2003, 2010)]
p2, p1 = PF[2012], PF[2011]
ind = SEGS["IR59"]["Industrial Technologies"]
cl = [round(x["rev"] - i, 1) for x, i in ((p2, ind[0]), (p1, ind[1]))]
need("IR65", "UNAUDITED PRO FORMA CONSOLIDATED FINANCIAL INFORMATION")
add("IR65", "FY2012 Form 10-K, with 2010-2012 as the 8-K of December 5, 2013 publishes them without Allegion", 2012, (eps, rev, sh, de, ds, src), "IR59", dict(
    eps_excluded={"2011": f"2011 $0.35 {PFB}: the after-tax loss of $558M on the sale of Hussmann exceeds the year's $119.7M, and no filing prints the year without it on this basis"},
    normalization=(f"{HEAD}{T334}{KEEP}; 2010 $1.44 and 2012 $2.45, GAAP, {PFB}, and 2011 left out (the loss on the sale of Hussmann distorts its $0.35); 2003-2009 with Allegion; "
                   f"2007-2012 without the businesses sold in 2010 and 2011 that are discontinued operations, 2006 without those of 2010, 2003-2005 with them; {SPL}"),
    prev_fy_sales_growth=pct(p1["rev"], p2["rev"]), prev_fy_op_margin=round(p2["oi"] / p2["rev"] * 100, 2), prev_fy_op_margin_note=f"operating income ${p2['oi']:,.1f}M on net revenues of ${p2['rev']:,.1f}M, {PFB}",
    prev_fy_pretax_margin=round(p2["pt"] / p2["rev"] * 100, 2), prev_fy_pretax_margin_note=f"earnings before income taxes ${p2['pt']:,.1f}M on the same net revenues", tax_rate=r4(p2["tx"] / p2["pt"]), tax_note=f"${p2['tx']:,.1f}M on earnings before income taxes (IR65)",
    groups=[["Climate", cl[0], pct(cl[1], cl[0])], ["Industrial", ind[0], pct(ind[1], ind[0])]], groups_basis="FY12 net revenues without Allegion, $M: Industrial Technologies as reported, the rest as Climate (IR59, IR65)",
    business_line="climate and industrial technologies", theme_reads={"CLOUD": CLOUD.format("FY2012 Form 10-K")}))
VINT[-1]["one_off_test"] = {"2011": T11}
for v in VINT:
    v["sources"] = [s for s in v["sources"] if s]
    assert all(pub(s) <= v["published"] for s in v["sources"]), v["doc"]
    assert v["eps_normalized"].keys() | v.get("eps_excluded", {}).keys() == v["revenue_usd_b"].keys() == v["diluted_shares_m"].keys() and len(v["revenue_usd_b"]) == 10

# ── prices: the 10-Ks' quarterly highs and lows against Yahoo's with its later factors undone ──
NQ, Q_ = g["NQ"], g["Q_"]
pc, off = 0, []
for sid, y, nth in (("IR39", 2009, 0), ("IR39", 2008, 1), ("IR45", 2010, 0), ("IR53", 2011, 0), ("IR59", 2012, 0)):
    load(sid)
    for i, (a, b) in enumerate(Q_):
        ls = [l for l in ROWS[sid] if re.match(rf"{NQ[i]}(?: \*+)? \| \$? ?\d\d\.\d\d \| \$? ?\d\d\.\d\d \|", norm(l))]
        need(sid, ls[nth])
        hi, lo = [num(norm(c)) for c in ls[nth].split(" | ")[1:3]]
        ds_ = [d for d in DAYS if f"{y}-{a}" <= d <= f"{y}-{b}"]
        hl = (2, 2) if y == 2010 or (y, i) == (2011, 3) else (0, 1)         # those rows print the highs and lows of closing prices
        w = (max(PX[d][hl[0]] for d in ds_), min(PX[d][hl[1]] for d in ds_))
        for v_, x in zip((hi, lo), w):
            pc += 1
            if abs(v_ / x - 1) > 0.012:
                off.append((y, i + 1, v_, round(x, 2)))

facts = {**F, "sources": {**F["sources"], **SOURCES}, "history_vintages": F["history_vintages"] + VINT, "prints": F["prints"] + out, "guides": F["guides"] + GUIDES, "dividends": F["dividends"] + DIV, "distributions": DIST}
facts = json.loads(json.dumps(facts))
print("prices:", pc, "off by more than 1.2%:", off)
print("year-ago quarters recast since their own release:", moved)
if CHECK_ONLY:
    same = disk == facts
    print("fact sheet", "unchanged" if same else "DIFFERS")
    sys.exit(not same)
with open(SHEET, "w", encoding="utf-8") as fh:
    json.dump(facts, fh, ensure_ascii=False, indent=1)
    fh.write("\n")
with open(os.path.join(DIR, "checklist_2010.json"), "w", encoding="utf-8") as fh:
    json.dump(g["CHECK"], fh, ensure_ascii=False, indent=1)
print(f"{len(SOURCES)} new sources, {len(VINT)} vintages, {len(out)} prints, {len(GUIDES)} guides, {sum(map(len, g['CHECK'].values()))} strings on the checklist")
