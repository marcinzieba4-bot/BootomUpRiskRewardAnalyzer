#!/usr/bin/env python3
"""Extend retro/facts/TT.json (Ingersoll-Rand plc, NYSE: IR; TT is the series key) with 2014-2017, asserting every earlier fact unchanged.

gen_tt_2010.py runs first, in memory (it runs gen_tt.py): the sheet on disk, less everything published from 2014-01-01, must equal what the
two regenerate from the filings. Each new figure comes from its own labelled row, every rate is computed, and every quotation is asserted word
for word in its own filing and goes on the verbatim checklist. Two slide decks are filed as images (8-Ks of 2015-05-13 and 2017-05-10): their
figures were read by eye, the image files are asserted by their hashes, and the figures against the releases where both print them.
Downloads: those of gen_tt_2010.py's docstring, then

    $E fetch 1466258 DIR/irplc --from 2014-01-21 --to 2018-01-15 --forms 8-K 8-K/A 10-Q 10-K
    python3 -I retro/generators/tt/gen_tt_2014.py DIR [--check]     # -> retro/facts/TT.json, DIR/checklist_2014.json
    python3 -I retro/tools/verbatim.py DIR/checklist_2014.json

(The two earlier generators run on their own write the shorter sheets: run this file last.) What it reads and decides: retro/README.md, "TT 2014-2017".
"""
import contextlib
import hashlib
import io
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
SHEET = os.path.join(HERE, "..", "..", "facts", "TT.json")
DIR, CHECK_ONLY = sys.argv[1], "--check" in sys.argv
START, CUT = "2014-01-01", "2017-12-31"

# ── the 2008-2013 sheet, regenerated (its --check mode writes nothing), and the sheet on disk without the later facts ──
P = os.path.join(HERE, "gen_tt_2010.py")
g2 = {"__name__": "gen_tt_2010", "__file__": P}
argv, sys.argv = sys.argv, ["gen_tt_2010.py", DIR, "--check"]
with contextlib.redirect_stdout(io.StringIO()), contextlib.suppress(SystemExit):
    exec(compile(open(P, encoding="utf-8").read(), P, "exec"), g2)
sys.argv = argv
F, g = json.loads(json.dumps(g2["facts"])), g2["g"]
disk = json.load(open(SHEET, encoding="utf-8"))
for k in ("history_vintages", "prints", "guides", "dividends", "company_names", "events", "splits", "distributions"):
    assert [x for x in disk[k] if x["published"] < START] == F[k], (k, "an earlier fact differs")
assert {s: v for s, v in disk["sources"].items() if v["published"] < START} == F["sources"] and disk["rule_t"] == F["rule_t"], "an earlier source or rule T differs"
row, sec, need, num, norm, pct, r4, is_num = (g[k] for k in ("row", "sec", "need", "num", "norm", "pct", "r4", "is_num"))
SRC, ROWS, TXT, FIVE, load = g["SRC"], g["ROWS"], g["TXT"], g["FIVE"], g["load"]
DIL = g2["DIL"]
g["CHECK"].clear()

# ── the new sources ──
EX, K, Q = "EX-99.1__*.rows.txt", "10-K__*.rows.txt", "10-Q__*.rows.txt"
NEW = {
    "IR66": ("0001466258-14-000004", "8-K__*.rows.txt", "dividend and share repurchase program (8-K)", "the $0.25 quarterly dividend"),
    "IR67": ("0001193125-14-044521", EX, "Q4 and full-year 2013 results (8-K)", "the Q4 2013 print, the 2013 and 2012 figures as reported and as adjusted, the FY2014 and Q1 2014 guides"),
    "IR68": ("0001466258-14-000009", K, "FY2013 Form 10-K", "the FY2013 history vintage: 2009-2013; the business sentences"),
    "IR69": ("0001466258-14-000019", EX, "Q1 2014 results (8-K)", "the Q1 2014 print and its guides"),
    "IR70": ("0001466258-14-000043", EX, "Q2 2014 results (8-K)", "the Q2 2014 print and its guides"),
    "IR71": ("0001466258-14-000065", EX, "Q3 2014 results (8-K)", "the Q3 2014 print and its guides"),
    "IR72": ("0001466258-15-000009", EX, "Q4 and full-year 2014 results (8-K)", "the Q4 2014 print, the 2014 figures as reported and as adjusted, the FY2015 and Q1 2015 guides"),
    "IR73": ("0001466258-15-000045", K, "FY2014 Form 10-K", "the FY2014 history vintage: 2010-2014; the $0.29 quarterly dividend; the business sentences"),
    "IR74": ("0001466258-15-000180", EX, "Q1 2015 results (8-K)", "the Q1 2015 print and its guides"),
    "IR75": ("0001466258-15-000187", "8-K__*.rows.txt", "analyst investor meeting slides (8-K)", "2011 adjusted without Allegion; the 2015 operating margin forecast"),
    "IR76": ("0001466258-15-000247", EX, "Q2 2015 results (8-K)", "the Q2 2015 print and its guides"),
    "IR77": ("0001466258-15-000265", EX, "Q3 2015 results (8-K)", "the Q3 2015 print and its guides"),
    "IR78": ("0001466258-16-000304", EX, "Q4 and full-year 2015 results (8-K)", "the Q4 2015 print, the 2015 figures as reported and as adjusted, the FY2016 and Q1 2016 guides"),
    "IR79": ("0001466258-16-000319", K, "FY2015 Form 10-K", "the FY2015 history vintage: 2011-2015; the $0.32 quarterly dividend; the business sentences"),
    "IR80": ("0001466258-16-000401", EX, "Q1 2016 results (8-K)", "the Q1 2016 print and its guides"),
    "IR81": ("0001466258-16-000490", EX, "Q2 2016 results (8-K)", "the Q2 2016 print and its guides"),
    "IR82": ("0001466258-16-000518", EX, "Q3 2016 results (8-K)", "the Q3 2016 print and its guides"),
    "IR83": ("0001466258-16-000519", Q, "Q3 2016 Form 10-Q", "the $0.40 quarterly dividend"),
    "IR84": ("0001466258-17-000007", EX, "Q4 and full-year 2016 results (8-K)", "the Q4 2016 print, the 2016 figures as reported and as adjusted, the FY2017 guide"),
    "IR85": ("0001466258-17-000053", K, "FY2016 Form 10-K", "the FY2016 history vintage: 2012-2016; the business sentences"),
    "IR86": ("0001466258-17-000121", EX, "Q1 2017 results (8-K)", "the Q1 2017 print and its guide"),
    "IR87": ("0001466258-17-000130", "8-K__*.rows.txt", "analyst and investor meeting slides (8-K)", "the 2017 operating margin guidance"),
    "IR88": ("0001466258-17-000209", EX, "Q2 2017 results (8-K)", "the Q2 2017 print and its guide"),
    "IR89": ("0001466258-17-000229", EX, "Q3 2017 results (8-K)", "the Q3 2017 print and its guide"),
    "IR90": ("0001466258-17-000232", Q, "Q3 2017 Form 10-Q", "the $0.45 quarterly dividend"),
}
SOURCES = {}
dt, ET, DAYS, PX = g["dt"], g["ET"], g["DAYS"], g["PX"]
for sid, (acc, pat, title, supports) in NEW.items():
    SRC[sid] = ("irplc", acc, "tenk" if title.endswith("Form 10-K") else "tenq" if title.endswith("Form 10-Q") else "eightk", pat, title, supports)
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
assert [pub(s) for s in NEW] == sorted(pub(s) for s in NEW) and pub("IR66") >= START and pub("IR90") <= CUT

# ── the slides filed as images: the files the figures were read from ──
IMG = {("0001466258-15-000187", "financialslidesinvestord002"): "bec43b45f1754b968ac65e777a6ed3ec37616732b1137f7730a951e2807dea84", ("0001466258-15-000187", "financialslidesinvestord006"): "5f5c89d11ade0dc4aeaab2e8a8ea60798a136c2f47101b3a1818188c0b2a31e4", ("0001466258-15-000187", "financialslidesinvestord011"): "6092bdb087e072ae74009778674bfdc7377f8347aabac475d8c6b6f37e2c53f5",
       ("0001466258-17-000130", "a2017investordayfinalppt114"): "24842e1b84ad3aaa5ca581cc9772527d90b8b8aebb5f8333fadb3e761403d397", ("0001466258-17-000130", "a2017investordayfinalppt122"): "a3dfbcd795c14a8cadc7e34a17f90c2ee59ddb1af350a0debfed193840286014"}
for (acc, name), h in IMG.items():
    with open(os.path.join(DIR, "irplc", "eightk", acc, f"GRAPHIC__{name}.jpg"), "rb") as fh:
        assert hashlib.sha256(fh.read()).hexdigest() == h, (name, "the slide differs from the one read")
SL15 = {"adjusted_eps": {2011: 2.08, 2012: 2.57, 2013: 2.67, 2014: 3.33}, "adjusted_margin": {2011: 8.7, 2012: 9.2, 2013: 9.6, 2014: 11.0}, "margin_2015": [11, 12]}
SL17 = {"margin_2017": [12.4, 12.8], "points_2013_2016": 2.5}

# ── the 10-Ks: five-year tables, diluted shares, quarters ──
TENK = {"IR68": 2013, "IR73": 2014, "IR79": 2015, "IR85": 2016}
QREV = {}
for sid, last in TENK.items():
    s = sec(sid, r"^Item 6\. SELECTED FINANCIAL DATA", -1, r"^Item 7\.")
    rev, eps, inc = row(s, "Net revenues", 5), row(s, "Continuing operations", 5, r"^Diluted:"), row(s, "Continuing operations", 5)
    FIVE[sid] = {last - i: {"rev": rev[i], "eps": eps[i]} for i in range(5)}
    DIL[sid] = {last - i: v for i, v in enumerate(row(sec(sid, "."), "Weighted-average number of diluted shares(?: outstanding)?", 3))}
    qs = [[num(c) for c in norm(l).split(" | ")[1:]] for l in ROWS[sid] if re.match(r"Net revenues \|", norm(l)) and len(norm(l).split(" | ")) == 5 and all(is_num(c) for c in norm(l).split(" | ")[1:])]
    QREV[sid] = {last - i: next(q for q in qs if abs(sum(q) - rev[i]) < 0.35) for i in (0, 1)}
for a, b in (("IR73", "IR68"), ("IR79", "IR73"), ("IR85", "IR79")):
    assert all(FIVE[a][y] == FIVE[b][y] for y in set(FIVE[a]) & set(FIVE[b])), (a, b, "a restated year")
# 2011 without Allegion in the 10-K, and its one-off test
need("IR68", "2011 Earnings (loss) from continuing operations include an after-tax loss on sale and impairment charges related to the Hussmann divestiture of $546 million.")
need("IR68", "2012-2009 amounts have been recast to reflect the Allegion spin-off as a discontinued operation.")
i11 = row(sec("IR68", r"^Item 6\. SELECTED FINANCIAL DATA", -1), "Continuing operations", 5)[2]
T11 = {"source": "IR68", "income_m": i11, "charges_after_tax_m": -546.0, "without_m": round(i11 + 546.0, 1), "eps_reported": FIVE["IR68"][2011]["eps"], "ratio": round(i11 / (i11 + 546.0), 2),
       "note": "under half of the figure without the loss on the sale of Hussmann: distorted, and no filing to date prints the year without it on this basis, so 2011 leaves the EPS history"}
assert T11["ratio"] < 0.5 and FIVE["IR68"][2011]["eps"] == 0.36
# the slide's $2.08 takes out one-off items only: income without the loss and without restructuring, Hussmann's own results still in
need("IR68", "During 2013, 2012, and 2011, the Company incurred costs of $82.3 million, $23.3 million, and $24.1 million respectively, associated with ongoing restructuring actions.")
hi_ = (i11 + 546.0 + 24.1) / DIL["IR68"][2011]                          # restructuring before tax
without_h = hi_ - 58.6 * 0.65 / DIL["IR68"][2011]                       # Hussmann's $58.6M of segment operating income out as well, after tax at 35%
need("IR68", "Segment operating income | 58.6")
assert abs(hi_ - 2.08) < 0.05 < abs(without_h - 2.08), (hi_, without_h)

# ── prints ──
QEND = {1: "March 31", 2: "June 30", 3: "September 30", 4: "December 31"}
PRINTS = [("Q4 2013", "IR67"), ("Q1 2014", "IR69"), ("Q2 2014", "IR70"), ("Q3 2014", "IR71"), ("Q4 2014", "IR72"), ("Q1 2015", "IR74"), ("Q2 2015", "IR76"), ("Q3 2015", "IR77"), ("Q4 2015", "IR78"),
          ("Q1 2016", "IR80"), ("Q2 2016", "IR81"), ("Q3 2016", "IR82"), ("Q4 2016", "IR84"), ("Q1 2017", "IR86"), ("Q2 2017", "IR88"), ("Q3 2017", "IR89")]
ITEMS = {
    "IR67": "restructuring costs of $44.2M and tax charges of the spin-off of Allegion left out ($0.35 a share); small items left out of the year-ago quarter", "IR69": "restructuring costs of $8.9M left out ($0.02 a share), $22.1M in the year-ago quarter",
    "IR70": "no one-off item in the quarter; restructuring costs of $7.3M and other one-time costs left out of the year-ago quarter", "IR71": "restructuring costs of $1.2M left out; restructuring, early debt retirement and other one-time costs left out of the year-ago quarter",
    "IR72": "restructuring costs of $2.4M and a debt refinancing premium of $10.2M left out ($0.03 a share); restructuring and the tax charges of the spin-off left out of the year-ago quarter",
    "IR74": "restructuring, the inventory step-up of a purchase and a $42.6M currency loss in Venezuela left out ($0.16 a share); restructuring left out of the year-ago quarter",
    "IR76": "a $226.6M tax charge for the agreement with the IRS, restructuring and the inventory step-up of a purchase left out ($0.89 a share)", "IR77": "restructuring and the inventory step-up of a purchase left out ($0.04 a share)",
    "IR78": "restructuring costs of $18.1M left out ($0.06 a share); restructuring and a debt refinancing premium left out of the year-ago quarter", "IR80": "restructuring left out ($0.02 a share); restructuring, the inventory step-up of a purchase and a currency loss in Venezuela left out of the year-ago quarter",
    "IR81": "a $397.8M gain on the sale of the remaining Hussmann stake and restructuring left out ($1.50 a share, net); the IRS agreement, restructuring and an inventory step-up left out of the year-ago quarter",
    "IR82": "restructuring left out ($0.02 a share); restructuring and an inventory step-up left out of the year-ago quarter", "IR84": "restructuring costs of $14.7M and a legal settlement of $16.4M left out ($0.08 a share); restructuring left out of the year-ago quarter",
    "IR86": "restructuring costs of $32.7M left out ($0.10 a share); restructuring left out of the year-ago quarter, restated for a pension accounting standard",
    "IR88": "a $33.3M non-cash tax adjustment in Latin America and restructuring left out ($0.14 a share); the Hussmann gain and restructuring left out of the year-ago quarter",
    "IR89": "restructuring costs of $10.0M left out ($0.03 a share); restructuring left out of the year-ago quarter"}
IQ = {"IR67": ["Restructuring costs | 44.2 | 83.0", "Spin-related tax charges | 73.9 | 73.9"], "IR69": ["Restructuring costs | 8.9 | 0.3% | 22.1 | 0.9%"], "IR70": ["Restructuring costs | — | —% | 7.3 | 0.2%"], "IR71": ["$1.2 million of restructuring expense"],
      "IR72": ["Restructuring costs | 2.4 | 12.5", "Refinancing premium | 10.2 | 10.2"], "IR74": ["the company recorded a pretax charge of $(42.6) million, or EPS of $(0.13)"], "IR76": ["IRS agreement | 226.6 | 226.6", "or EPS of $(0.89)"],
      "IR77": ["or EPS of $(0.04) from restructuring and acquisition-related inventory step-up costs"], "IR78": ["Restructuring costs | 18.1 | 34.3"], "IR81": ["Hussmann Gain | (397.8) | (397.8)"], "IR84": ["Restructuring costs | 14.7 | 35.5", "Legal Settlement | 16.4 | 16.4"],
      "IR86": ["Operating income | 215.0 | 32.7 | (a) | 247.7", "** Restated for adoption of ASU 2017-07."], "IR88": ["Latin American discrete non-cash tax adjustment | 33.3 | 33.3"], "IR89": ["Restructuring costs | 10.0 | 48.2"]}
# the opening clause of each release's Outlook on its markets; from Q4 2016 the releases have none, so the first highlight on the two segments
OUTLOOK = {
    "IR67": "Based on a forecast of slow-to-moderate growth in global industrial and construction markets for the year", "IR69": "Based on a forecast of moderate growth in worldwide construction and slow growth in industrial markets for the remainder of the year",
    "IR70": "Based on a forecast of moderate growth in worldwide construction and modest growth in industrial markets for the remainder of the year", "IR71": "Based on a forecast of moderate growth in worldwide construction and modest growth in industrial markets for the remainder of the year",
    "IR72": "Based on a forecast of slow-to-moderate growth in global industrial and construction markets for the year", "IR74": "Based on a forecast of slow-to-moderate growth in worldwide construction and industrial markets for the remainder of the year",
    "IR76": "Based on a forecast of slow-to-moderate growth in worldwide construction and retrofit markets, and recovering but slow industrial markets for the remainder of the year",
    "IR77": "Based on a forecast of slow-to-moderate growth in worldwide construction and retrofit markets, and softer industrial markets for the remainder of the year",
    "IR78": "Based on a forecast of slow-to-moderate growth in global construction markets and weak industrial markets for 2016", "IR80": "Based on a forecast of slow-to-moderate growth in global construction markets and weak industrial markets for 2016",
    "IR81": "Based on the company’s outlook for continuing global trends toward energy efficiency, sustainability and the safe transport of perishables and continued weakness in industrial markets in 2016",
    "IR82": "Based on the company’s outlook for continuing global trends toward energy efficiency, sustainability, the safe transport of perishables and continued weakness in industrial markets in 2016",
    "IR84": "Continued strong Climate segment and improving Industrial segment results", "IR86": "Ongoing strength in Climate and continued solid improvement in Industrial",
    "IR88": "Revenues up 6 percent, organic revenues* up 7 percent with strength in Climate and continuing improvement in Industrial", "IR89": "Bookings growth up 6 percent; organic bookings* up 5 percent in Industrial and Climate"}
F13 = "2013 $2.67, the company's figure without restructuring, a refinancing premium and tax charges of the spin-off ($2.08 with them), from the Q4 2013 release"
YNOTE = {"IR67": ("without $83.0M of restructuring costs", F13),
         "IR72": ("without $12.5M of restructuring costs", "2014 $3.33, the company's figure without restructuring and a refinancing premium ($3.27 with them), from the Q4 2014 release"),
         "IR78": ("without $59.0M of restructuring and inventory step-up costs", "2015 $3.73, the company's figure without restructuring, an inventory step-up, a currency loss in Venezuela and the tax charge of the IRS agreement ($2.57 with them), from the Q4 2015 release"),
         "IR84": ("without $35.5M of restructuring costs", "2016 $4.13, the company's figure without the gain on the Hussmann stake, restructuring and a legal settlement ($5.52 with them), from the Q4 2016 release")}


def sentence(sid, pattern, what):
    """The first sentence of the document that matches, as printed (None: there is none)."""
    load(sid)
    for l in ROWS[sid]:
        for x in re.split(r"(?<=[a-z)%\d]\.)\s+(?=[A-Z])", norm(l).removeprefix("• | ")):
            if re.search(pattern, x):
                return need(sid, x)
    assert what is None, (sid, what)


def nums(sid, s, lab, after=None):
    """Every number of the first row with this label (note letters left out)."""
    on = after is None
    for l in ROWS[sid][s[1]:s[2]]:
        c = [x.strip() for x in norm(l).split(" | ")]
        if not on:
            on = re.search(after, norm(l)) is not None
            continue
        if re.fullmatch(lab, c[0]) and any(is_num(x) for x in c[1:]):
            return [num(x) for x in c[1:] if is_num(x)], need(sid, l)
    raise AssertionError((sid, lab))


out, by, moved, AGO = [], {p["quarter"]: p for p in F["prints"]}, [], {}
INC, SHR = r"^(?:Condensed )?Consolidated Income Statement", "^Weighted-average number of"
for qn, sid in PRINTS:
    q, fy = int(qn[1]), int(qn[-4:])
    s, n = sec(sid, INC, 0, "^Business Review"), 4 if q != 1 else 2
    rev, op = row(s, "Net revenues", 2), row(s, "Operating income", 2)
    ge, sh = row(s, "Continuing operations", 2, r"^Diluted earnings"), row(s, "Diluted", 1, SHR)[0]
    b = sec(sid, "^Business Review", 0, "^Table 3$")
    seg = {k: row(b, "Net revenues", n, f"^{name}$") for k, name in (("climate", "Climate"), ("ind", "Industrial"))}
    assert all(abs(sum(v[i] for v in seg.values()) - rev[i]) < 0.35 for i in (0, 1)), (sid, rev, seg)
    raw = {"rev_m": rev[0], "rev_prior_m": rev[1], **{f"{k}{x}_m": seg[k][i] for k in seg for i, x in ((0, ""), (1, "_prior"))}, "op_m": op[0], "op_prior_m": op[1]}
    # the two reconciliation tables, this year's and last year's: as reported, adjusted
    t1, t0 = sec(sid, "^Table 3$", 0, "^Table 4$"), sec(sid, "^Table 4$", 0, "^Table 5$")
    (m1, mq), (m0, _) = nums(sid, t1, "Operating margin"), nums(sid, t0, "Operating margin")
    (e1, _), (e0, _) = (nums(sid, t, "Continuing operations", "^Diluted earnings per common share") for t in (t1, t0))
    if sid == "IR80":                             # its table prints 0.48 | 0.02 | 0.02, a slip: the headline (and 0.48 + 0.02) give $0.50
        need(sid, "Strong Operating Performance Delivers Adjusted Continuing EPS up 32 Percent to $0.50")
        assert e1 == [0.48, 0.02, 0.02]
        e1 = [0.48, 0.02, 0.50]
    om, op0, eq, eq0 = m1[1], m0[1], e1[2], e0[2]
    assert e1[0] == ge[0] and e0[0] == ge[1] and abs(e1[0] + e1[1] - e1[2]) < 0.011 and abs(e0[0] + e0[1] - e0[2]) < 0.011, (sid, e1, e0, ge)
    assert m1[0] == round(op[0] / rev[0] * 100 + 1e-9, 1) and m0[0] == round(op[1] / rev[1] * 100 + 1e-9, 1), (sid, m1, m0)
    ago = by[f"Q{q} {fy - 1}"]
    if ago["raw"]["rev_m"] != rev[1]:
        moved.append((qn, ago["raw"]["rev_m"], rev[1]))
    if ago["eps_q"] != eq0 or ago["op_margin"] != op0:
        AGO[qn] = (ago["eps_q"], eq0, ago["op_margin"], op0)
    for x in IQ.get(sid, []) + [OUTLOOK[sid]]:
        need(sid, x)
    d_ = sentence(sid, r"total debt balances were", None)
    if d_:
        debt = float(re.search(r"and \$([\d.]+) billion", d_)[1])
    else:
        debt = round(nums(sid, sec(sid, "."), r"Debt Balance.*")[0][0] / 1000, 1)
    buy = sentence(sid, r"^(?:During the .*quarter.*, )?(?:[Tt]he|T.e) company repurchased ", None) or ""
    p = {"quarter": qn, "fy": fy, "q": q, "published": pub(sid), "source": sid, "release": pub(sid), "release_time": f"8-K {SOURCES[sid]['filed']}", "raw": raw,
         "sales_b": r4(rev[0] / 1000), "sales_pct": pct(rev[1], rev[0]), "clim_pct": None, "ind_pct": pct(seg["ind"][1], seg["ind"][0]), "sec_pct": None,
         "op_margin": om, "op_margin_prior": op0, "op_margin_bp": round((om - op0) * 100 + 0.0, 1), "margin_quote": mq,
         "eps_q": eq, "eps_q_prior": eq0, "eps_gaap": ge[0], "eps_gaap_prior": ge[1], "items_note": ITEMS[sid], "diluted_shares_m": sh, "debt_b": debt, "debt_date": f"{QEND[q]}, {fy}",
         "outlook": OUTLOOK[sid], "buyback_quote": buy, "next_print": f"Q{q % 4 + 1} {fy + (q == 4)} results (the next quarterly release)"}
    if q == 4:
        yv = lambda lab, aft=None: row(s, lab, 4, aft)[2:]
        yr, ye, ys = yv("Net revenues"), yv("Continuing operations", r"^Diluted earnings"), yv("Diluted", SHR)
        # each row of the reconciliation: reported, adjustment, adjusted for the quarter, then for the year
        last = lambda lab, aft=None: nums(sid, t1, lab, aft)[0][-1]
        oa, pa, ta, ea = last("Operating income"), last("Earnings from continuing operations before income taxes"), -last("Provision for income taxes"), last("Continuing operations", "^Diluted earnings per common share")
        assert all(abs(sum(v[i] for v in seg.values()) - yr[i - 2]) < 0.35 for i in (2, 3)) and 0.5 < ye[0] / ea < 2, (sid, ye, ea)     # neither distorted by charges nor by gains
        what, note = YNOTE[sid]
        assert f"${ea:.2f}" in note and f"${ye[0]:.2f}" in note
        p["fy_actual"] = {
            "fy": fy, "fy_label": f"FY{fy % 100:02d}", "eps_normalized": ea, "revenue_usd_b": r4(yr[0] / 1000), "diluted_shares_m": ys[0], "sales_growth": pct(yr[1], yr[0]),
            "op_margin": round(oa / yr[0] * 100, 2), "op_margin_note": f"operating income ${oa:,.1f}M, {what}, on net revenues of ${yr[0]:,.1f}M",
            "pretax_margin": round(pa / yr[0] * 100, 2), "pretax_margin_note": f"earnings before income taxes ${pa:,.1f}M, without the one-off items the company lists, on the same net revenues",
            "tax_rate": r4(ta / pa), "tax_note": f"${ta:,.1f}M on those earnings before income taxes",
            "groups": [[name, seg[k][2], pct(seg[k][3], seg[k][2])] for k, name in (("climate", "Climate"), ("ind", "Industrial"))], "groups_basis": f"FY{fy % 100:02d} net revenues by segment, $M ({sid})", "eps_note": note}
        if sid == "IR67":
            e12 = nums(sid, t0, "Continuing operations", "^Diluted earnings per common share")[0][-1]
            assert (ye[1], e12) == (2.49, 2.57)
            p["restates"] = {"2012": {"eps_normalized": e12, "revenue_usd_b": r4(yr[1] / 1000), "diluted_shares_m": ys[1]}}
            p["restates_note"] = "2012 $2.57, the company's figure without restructuring and other one-time items on the operations without Allegion ($2.49 with them), as the Q4 2013 release restates it"
    by[qn] = p
    out.append(p)
for sid, fy, qs in (("IR68", 2013, (4,)), ("IR73", 2014, (1, 2, 3, 4)), ("IR79", 2015, (1, 2, 3, 4)), ("IR85", 2016, (1, 2, 3, 4))):
    for q in qs:
        assert abs(QREV[sid][fy][q - 1] - by[f"Q{q} {fy}"]["raw"]["rev_m"]) < 0.06, (sid, fy, q)

# ── guides: growth without currency and purchases where the release gives it (method r2's local-currency guide), else as stated ──
CO = "continuing operations, adjusted: without restructuring"
ONE = f"{CO} and other one-time costs"


def organic(quarter, org, rep):
    f = lambda v: f"{v[0]:+g}%" if v[0] == v[1] else f"{v[0]:+g} to {v[1]:+g}%"
    return dict(quarter=quarter, growth=org, basis=f"organic, without currency and purchases ({f(rep)} as reported)")


def year(sid, y, org, rep, stated=False):
    """The fiscal-year growth, and the revenue in dollars it gives on the last year's (as reported) for the bridge."""
    base = by[f"Q4 {y - 1}"]["fy_actual"]["revenue_usd_b"]
    f = lambda v: f"{v[0]:+g}%" if v[0] == v[1] else f"{v[0]:+g} to {v[1]:+g}%"
    return dict(fy_growth=org, fy_growth_note="as stated" if stated else f"organic, without currency and purchases ({f(rep)} as reported)", fy_revenue_b=[round(base * (1 + v / 100), 3) for v in rep])


ST = lambda quarter, v: dict(quarter=quarter, growth=v, basis="as stated")
G = [
    dict(fy=2014, source="IR67", doc="Q4 2013 release", eps_guide=[3.05, 3.20], eps_note=CO, q=ST("Q1 2014", [2, 3]), **year("IR67", 2014, [3, 4], [3, 4], True),
         quotes=["the company expects revenues for full-year 2014 to increase in the range of 3 to 4 percent compared with 2013. Full-year adjusted EPS from continuing operations is expected to be in the range of $3.05 to $3.20",
                 "First-quarter 2014 revenues are expected to increase in the range of 2 to 3 percent compared with 2013."]),
    dict(fy=2014, source="IR69", doc="Q1 2014 release", eps_guide=[3.05, 3.20], eps_note=CO, q=ST("Q2 2014", [4, 5]), **year("IR69", 2014, [3, 4], [3, 4], True),
         quotes=["Revenues for the full-year 2014 are expected to increase 3 percent to 4 percent", "adjusted EPS for 2014 continuing operations are expected to be in the range of $3.05 to $3.20.", "Second-quarter 2014 revenues are expected to increase 4 percent to 5 percent"]),
    dict(fy=2014, source="IR70", doc="Q2 2014 release", eps_guide=[3.18, 3.26], eps_note=CO, q=ST("Q3 2014", [4, 4]), **year("IR70", 2014, [4, 4], [4, 4], True),
         quotes=["the company expects revenues for the full-year 2014 to increase by approximately 4 percent", "adjusted EPS for 2014 continuing operations are expected to be in the range of $3.18 to $3.26.", "Third-quarter 2014 revenues are expected to increase approximately 4 percent"]),
    dict(fy=2014, source="IR71", doc="Q3 2014 release", eps_guide=[3.20, 3.24], eps_note=CO, q=ST("Q4 2014", [3, 4]), **year("IR71", 2014, [4, 4], [4, 4], True),
         quotes=["the company expects revenues for full-year 2014 to increase approximately 4 percent", "adjusted EPS for 2014 continuing operations are expected to be in the range of $3.20 to $3.24.", "Fourth-quarter 2014 revenues are expected to increase approximately 3 to 4 percent"]),
    dict(fy=2015, source="IR72", doc="Q4 2014 release", eps_guide=[3.66, 3.81], eps_note=ONE, q=organic("Q1 2015", [5, 6], [4, 5]), **year("IR72", 2015, [4, 5], [4, 5]),
         quotes=["the company expects organic revenues, which exclude currency and acquisitions, for full-year 2015 to increase in the range of 4 to 5 percent compared with 2014. Full–year reported revenues are also forecasted to increase in the range of 4 percent to 5 percent compared with 2014. Full-year adjusted EPS from continuing operations is expected to be in the range of $3.66 to $3.81",
                 "First-quarter 2015 organic revenues are expected to increase in the range of 5 percent to 6 percent compared with 2014 with reported revenues expected to increase 4 percent to 5 percent."]),
    dict(fy=2015, source="IR74", doc="Q1 2015 release", eps_guide=[3.66, 3.81], eps_note=ONE, q=organic("Q2 2015", [5, 6], [4, 5]), **year("IR74", 2015, [4, 5], [4, 5]),
         quotes=["Organic revenues, which exclude currency and acquisitions, for the full-year 2015 are expected to increase in the range of 4 to 5 percent. Full-year reported revenues are also expected to increase in the range of 4 to 5 percent compared with 2014. Full-year adjusted EPS from continuing operations are expected to be in the range of $3.66 to $3.81",
                 "Second-quarter 2015 organic revenues are expected to increase in the range of 5 to 6 percent compared with 2014 and reported revenues are expected to be up 4 to 5 percent."]),
    dict(fy=2015, source="IR75", doc="slides of May 13, 2015", op_margin_guide=SL15["margin_2015"], op_margin_scope="the whole company, adjusted, purchases in", quotes=["The financial portion of the presentation is furnished as Exhibit 99.1"]),
    dict(fy=2015, source="IR76", doc="Q2 2015 release", eps_guide=[3.66, 3.81], eps_note=ONE, q=organic("Q3 2015", [5, 6], [4, 5]), **year("IR76", 2015, [4, 5], [4, 5]),
         quotes=["for the full-year 2015 are expected to increase in the range of 4 to 5 percent. Full-year reported revenues are also expected to increase in the range of 4 to 5 percent compared with 2014. Full-year adjusted EPS from continuing operations are expected to be in the range of $3.66 to $3.81",
                 "Third-quarter 2015 organic revenues are expected to increase in the range of 5 to 6 percent compared with 2014 and reported revenues are expected to be up 4 to 5 percent."]),
    dict(fy=2015, source="IR77", doc="Q3 2015 release", eps_guide=[3.69, 3.74], eps_note=ONE, q=organic("Q4 2015", [2, 3], [2, 3]), **year("IR77", 2015, [4, 5], [3, 3]),
         quotes=["the company expects fourth-quarter 2015 organic revenues, which exclude currency and acquisitions, to increase in the range of 2 to 3 percent compared with 2014, and reported revenues are also expected to be up 2 to 3 percent.",
                 "Organic revenues for the full-year 2015 are expected to increase in the range of 4 to 5 percent. Full-year reported revenues are expected to increase by approximately 3 percent compared with 2014. Full-year adjusted EPS from continuing operations are expected to be in the range of $3.69 to $3.74"]),
    dict(fy=2016, source="IR78", doc="Q4 2015 release", eps_guide=[3.80, 4.00], eps_note=CO, q=organic("Q1 2016", [3, 5], [0, 2]), **year("IR78", 2016, [2, 4], [0, 2]),
         quotes=["the company expects organic revenues, which exclude currency, for full-year 2016 to increase in the range of 2 to 4 percent compared with 2015. Full-year reported revenues are forecasted to be in the range of flat to up 2 percent compared with 2015.",
                 "expected to be in the range of $3.80 to $4.00, with full-year reported continuing EPS expected to be $3.75 to $3.95", "First-quarter 2016 organic revenues are expected to increase in the range of 3 percent to 5 percent compared with 2015, with reported revenues expected to be in the range of flat to up 2 percent."]),
    dict(fy=2016, source="IR80", doc="Q1 2016 release", eps_guide=[3.95, 4.10], eps_note=f"{CO} and the gain on the Hussmann stake", q=organic("Q2 2016", [4, 6], [2, 4]), **year("IR80", 2016, [2, 4], [0, 2]),
         quotes=["Reported revenues in the range of flat to up 2 percent; organic up 2 percent to 4 percent compared with 2015.", "Adjusted EPS from continuing operations of $3.95 to $4.10, compared with a prior guidance of $3.80 to $4.00.", "Reported revenues up 2 percent to 4 percent; organic up 4 percent to 6 percent compared with 2015."]),
    dict(fy=2016, source="IR81", doc="Q2 2016 release", eps_guide=[4.00, 4.10], eps_note=f"{CO} and the gain on the Hussmann stake", q=organic("Q3 2016", [3, 3], [2, 2]), **year("IR81", 2016, [2, 3], [1, 2]),
         quotes=["Revenues up 1 percent to 2 percent; organic revenues up 2 percent to 3 percent compared with 2015.", "Adjusted EPS from continuing operations of $4.00 to $4.10, compared with prior guidance of $3.95 to $4.10.", "Revenues up approximately 2 percent; organic revenues up 3 percent compared with 2015."]),
    dict(fy=2016, source="IR82", doc="Q3 2016 release", eps_guide=[4.17, 4.22], eps_note=f"{CO} and the gain on the Hussmann stake", q=organic("Q4 2016", [0, 1], [0, 1]), **year("IR82", 2016, [2, 2], [1, 1]),
         quotes=["Revenues up approximately 1 percent; organic revenues up 2 percent compared with 2015.", "Adjusted EPS from continuing operations of $4.17 to $4.22, compared with prior guidance of $4.00 to $4.10.", "Both reported and organic revenues expected to be flat to up 1 percent compared with 2015."]),
    dict(fy=2017, source="IR84", doc="Q4 2016 release", eps_guide=[4.30, 4.50], eps_note=CO, **year("IR84", 2017, [3, 3], [2, 2]),
         quotes=["Revenues up ~2 percent; organic revenues up ~3 percent compared with 2016.", "Continuing EPS of $4.15 to $4.35, including EPS of ($0.15) for restructuring; adjusted EPS from continuing operations of $4.30 to $4.50."]),
    dict(fy=2017, source="IR86", doc="Q1 2017 release", eps_guide=[4.35, 4.50], eps_note=CO, **year("IR86", 2017, [3, 3], [2, 2]),
         quotes=["Revenues up ~2 percent; organic revenues up ~3 percent compared with 2016.", "Continuing EPS of $4.20 to $4.35, including EPS of $(0.15) for restructuring; adjusted continuing EPS of $4.35 to $4.50."]),
    dict(fy=2017, source="IR87", doc="slides of May 10, 2017", op_margin_step_bp=[round((v - 9.6 - SL17["points_2013_2016"]) * 100) for v in SL17["margin_2017"]],
         op_margin_scope="the whole company, adjusted (12.4-12.8% on 12.1% for 2016, restated for a pension accounting standard)", quotes=["The presentation is furnished as Exhibit 99.2 to this report"]),
    dict(fy=2017, source="IR88", doc="Q2 2017 release", eps_guide=[4.50, 4.50], eps_note=f"{CO} and a tax adjustment", **year("IR88", 2017, [4.5, 4.5], [4.5, 4.5]),
         quotes=["Revenues up ~4.5 percent; organic revenues up ~4.5 percent compared with 2016.", "adjusted continuing EPS of ~$4.50."]),
    dict(fy=2017, source="IR89", doc="Q3 2017 release", eps_guide=[4.50, 4.50], eps_note=f"{CO} and a tax adjustment", **year("IR89", 2017, [4.5, 4.5], [4.5, 4.5], True),
         quotes=["Revenues up ~4.5 percent compared with 2016.", "adjusted continuing EPS of ~$4.50."]),
]
need("IR67", "Operating margin | 7.0% | 8.5% | 8.9% | 9.6%")
assert next(x for x in G if x["source"] == "IR87")["op_margin_step_bp"] == [30, 70]
GUIDES = [{"fy": x["fy"], "published": pub(x["source"]), "source": x["source"], "also_sources": [], "doc": x["doc"], "quotes": [need(x["source"], t_) for t_ in x["quotes"]], "also_quotes": {}, "q_guide": x.get("q"), "trane_revenue_b": None,
           **{k: x.get(k) for k in ("eps_guide", "eps_note", "fy_growth", "fy_growth_note", "fy_revenue_b", "op_margin_step_bp", "op_margin_guide", "op_margin_scope")}} for x in G]
assert all(set(x) == set(F["guides"][0]) for x in GUIDES)

# ── dividends ──
DIV = [{"published": pub(s), "source": s, "quarterly": v, "quote": need(s, t_), "note": n} for s, v, t_, n in (
    ("IR66", 0.25, "declared a $0.25 cents per share quarterly dividend on the Company’s ordinary shares, representing an increase of approximately 19 percent", "$0.25 a quarter, raised from $0.21, from March 2014"),
    ("IR73", 0.29, "In February 2015, we announced an increase in our quarterly dividend from $0.25 to $0.29 per share beginning with our March 2015 payment.", "$0.29 a quarter, raised from $0.25, from March 2015"),
    ("IR79", 0.32, "In February 2016, we announced an increase in our quarterly share dividend of 10% from $0.29 to $0.32 per share beginning with our March 2016 payment.", "$0.32 a quarter, raised from $0.29, from March 2016"),
    ("IR83", 0.40, "In October 2016, we announced an increase in our quarterly share dividend from $0.32 to $0.40 per ordinary share.", "$0.40 a quarter, raised from $0.32, from December 2016"),
    ("IR90", 0.45, "In August 2017, we announced an increase in our quarterly share dividend from $0.40 to $0.45 per ordinary share.", "$0.45 a quarter, raised from $0.40, announced in August 2017"))]

# ── vintages ──
BIZ = {k: "provides products, services and solutions to enhance the quality and comfort of air in homes and buildings, transport and protect food and perishables, and increase industrial productivity and efficiency" for k in ("IR68", "IR73", "IR79")}
BIZ["IR85"] = "provides products, services and solutions to enhance the quality, energy efficiency and comfort of air in homes and buildings, transport and protect food and perishables and increase industrial productivity and efficiency"
CYC = "Some of the markets in which we operate are cyclical and seasonal and demand for our products and services could be adversely affected by downturns in these industries."
VINT, OLD10 = [], ["IR59", "IR53", "IR45", "IR39", *g2["OLD_"]]
C334, HEAD, KEEP, SPL = (g2[k] for k in ("C334", "HEAD", "KEEP", "SPL"))
WORDS = {"ECOMMERCE": r"e-commerce|\bonline\b|retailer", "STREAMING": r"streaming|television|\bcable\b", "CLOUD": r"\bcloud"}


def reads(k):
    """Each theme's reading on the 10-K's own words; the scopes are the registry's, applied as written."""
    load(k)
    t, doc = TXT[k], SRC[k][4]
    r = {}
    assert not re.search(WORDS["ECOMMERCE"], t, re.I) and not re.search(r"streaming|television|cable network", t, re.I), k
    if k in ("IR68", "IR73"):
        assert not re.search(WORDS["CLOUD"], t, re.I), k
        r["CLOUD"] = f"which the {doc} does not mention"
    else:
        need(k, "Accounting for Fees Paid in a Cloud Computing Arrangement")
        r["CLOUD"] = f"which the {doc} names only in an accounting standard" + (f" and among the outside services the company uses ('{need(k, 'third party vendors including cloud services')}')" if k == "IR85" else "")
    r["ECOMMERCE"] = f"which the {doc} does not mention: the company makes and services equipment and runs no stores of the kind in the scope"
    r["STREAMING"] = f"which the {doc} does not mention"
    if k in ("IR73", "IR79", "IR85"):
        q_ = need(k, "Such regulatory uncertainty extends to future incentives for energy efficient buildings and vehicles and costs of compliance, which may impact the demand for")
        r["ENERGY_TRANSITION"] = f"is not this company's business: it holds no reserves and no refinery; the {doc} speaks of climate rules as a cost and a source of demand ('{q_} our products')"
        need(k, q_ + " our products")
    return r


def why(k):
    doc = SRC[k][4]
    if k == "IR85":
        a = f"CYCLICAL: the {doc} says '{need(k, CYC)}'"
    else:
        assert not re.search(r"(?<!re)cyclical", TXT[load(k)], re.I), k
        a = f"DURABLE: the {doc} calls none of the company's businesses cyclical"
    return f"{a}; the company '{need(k, BIZ[k])}'; and '{need(k, g['ECO'])}'"


def add(sid, doc, k, qn, over, normalization, excluded=None):
    a, fy = by[qn]["fy_actual"], by[qn]["fy"]
    eps, rev, sh, de, ds, src = g2["history"](fy, [*[x for x in ("IR85", "IR79", "IR73", "IR68") if pub(x) <= pub(k)], *OLD10], over)
    assert FIVE[k][fy]["rev"] == round(a["revenue_usd_b"] * 1000, 1) and DIL[k][fy] == a["diluted_shares_m"] and FIVE[k][fy]["eps"] == by[qn]["fy_gaap"], (k, "the 10-K against the release")
    for name, v, _ in a["groups"]:
        assert any(norm(l).startswith(f"Net revenues | {v:,.1f} |") for l in ROWS[k]), (k, name)
    for y in excluded or {}:
        eps.pop(y), de.pop(y)
    v = {"published": pub(sid), "doc": doc, "sources": sorted({sid, k, *src}, key=lambda s: int(s[2:]), reverse=True), "fy_label": f"FY{fy % 100:02d}", "eps_normalized": eps, "revenue_usd_b": rev, "diluted_shares_m": sh, "eps_detail": de, "shares_detail": ds,
         "why": why(k), "kind": "CYCLICAL" if k == "IR85" else "DURABLE", "one_off_test": {"2011": T11} if excluded else {}, "normalization": normalization, **{"prev_fy_" + x: a[x] for x in ("sales_growth", "op_margin", "op_margin_note", "pretax_margin", "pretax_margin_note")},
         "tax_rate": a["tax_rate"], "tax_note": f"{a['tax_note']} ({by[qn]['source']})", "groups": a["groups"], "groups_basis": f"FY{fy % 100:02d} net revenues by segment, $M ({k})", "business_line": "climate and industrial products, services and solutions", "theme_reads": reads(k)}
    if excluded:
        v["eps_excluded"] = excluded
    assert v["eps_normalized"].keys() | v.get("eps_excluded", {}).keys() == rev.keys() == sh.keys() and len(rev) == 10 and all(pub(s) <= v["published"] for s in v["sources"]), doc
    VINT.append(v)


for qn, sid in PRINTS:                       # GAAP for the year, kept aside for the check against the 10-K
    if qn[1] == "4":
        by[qn]["fy_gaap"] = row(sec(sid, INC, 0, "^Business Review"), "Continuing operations", 4, r"^Diluted earnings")[2]
C12 = ("IR67", 2.57, "the company's figure without restructuring and other one-time items, on the operations without Allegion")
C13 = ("IR67", 2.67, "the company's figure without restructuring, a refinancing premium and tax charges of the spin-off")
C14 = ("IR72", 3.33, "the company's figure without restructuring and a refinancing premium")
C15 = ("IR78", 3.73, "the company's figure without restructuring, an inventory step-up, a currency loss in Venezuela and the tax charge of the IRS agreement")
C16 = ("IR84", 4.13, "the company's figure without the gain on the Hussmann stake, restructuring and a legal settlement")
C11 = ("IR75", SL15["adjusted_eps"][2011], "the company's adjusted figure without Allegion, on a slide")
for y, c in ((2012, C12), (2013, C13), (2014, C14)):
    assert SL15["adjusted_eps"][y] == c[1]                                 # the slide repeats the releases' figures
T334 = g2["T334"]
OWN = {2012: "2012 its $2.57 ($2.49 with restructuring and other one-time items)", 2013: "2013 its $2.67 ($2.08 with restructuring, a refinancing premium and tax charges of the spin-off)", 2014: "2014 its $3.33 ($3.27 with restructuring and a refinancing premium)",
       2015: "2015 its $3.73 ($2.57 with restructuring, an inventory step-up, a currency loss in Venezuela and the tax charge of the IRS agreement)", 2016: "2016 its $4.13 ($5.52 with the gain on the Hussmann stake, restructuring and a legal settlement)"}
own = lambda a, b: ", ".join(OWN[y] for y in range(a, b + 1))
X11 = "2011 left out (the loss on the sale of Hussmann distorts its $0.36)"
Y11 = "2011 its $2.08 without Allegion, from a slide of May 13, 2015 ($0.36 with the loss on the sale of Hussmann)"
SEAM = "2009 and later without Allegion, 2008 and before with it"
EXC = {"2011": "2011 $0.36 without Allegion: the after-tax loss of $546M on the sale of Hussmann exceeds the year's $123.4M, and no filing to date prints the year without it on this basis"}
O = {2008: C334, 2012: C12, 2013: C13, 2014: C14, 2015: C15, 2016: C16}
over = lambda last, **k: {**{y: c for y, c in O.items() if y <= last}, **({2011: C11} if k else {})}
add("IR68", "FY2013 Form 10-K", "IR68", "Q4 2013", over(2013), f"{HEAD}{T334}{KEEP}, {own(2012, 2013)}; {X11}; {SEAM}; {SPL}", EXC)
add("IR73", "FY2014 Form 10-K", "IR73", "Q4 2014", over(2014), f"{HEAD}{T334}{KEEP}, {own(2012, 2014)}; {X11}; {SEAM}; {SPL}", EXC)
add("IR75", "FY2014 Form 10-K, with 2011 as the slides of May 13, 2015 print it", "IR73", "Q4 2014", over(2014, s=1), f"{HEAD}{T334}{KEEP}, {Y11}, {own(2012, 2014)}; {SEAM}; {SPL}")
add("IR79", "FY2015 Form 10-K", "IR79", "Q4 2015", over(2015, s=1), f"{HEAD}{T334}{KEEP}, {Y11}, {own(2012, 2015)}; {SEAM}")
add("IR85", "FY2016 Form 10-K", "IR85", "Q4 2016", over(2016, s=1), f"{HEAD}{T334}{KEEP}, {Y11}, {own(2012, 2016)}; {SEAM}")
for qn, _ in PRINTS:
    by[qn].pop("fy_gaap", None)
# the December 2013 vintage is still the history in January 2014 and until the FY2013 10-K; every theme live by then has its reading

# ── prices: the 10-Ks' quarterly highs and lows against Yahoo's with its later factors undone ──
NQ, Q_ = g["NQ"], g["Q_"]
pc, off = 0, []
for sid, y in (("IR68", 2013), ("IR73", 2014), ("IR79", 2015), ("IR85", 2016)):
    for i, (a, b) in enumerate(Q_):
        ls = [l for l in ROWS[sid] if re.match(rf"{NQ[i]}(?: \*+)? \| \$? ?\d\d\.\d\d \| \$? ?\d\d\.\d\d \|", norm(l))]
        need(sid, ls[0])
        hi, lo = [num(norm(c)) for c in ls[0].split(" | ")[1:3]]
        ds_ = [d for d in DAYS if f"{y}-{a}" <= d <= f"{y}-{b}"]
        for v_, best in ((hi, [max(PX[d][k] for d in ds_) for k in (0, 2)]), (lo, [min(PX[d][k] for d in ds_) for k in (1, 2)])):
            pc += 1
            if all(abs(v_ / x - 1) > 0.012 for x in best):
                off.append((y, i + 1, v_, [round(x, 2) for x in best]))

facts = {**F, "sources": {**F["sources"], **SOURCES}, "history_vintages": F["history_vintages"] + VINT, "prints": F["prints"] + out, "guides": F["guides"] + GUIDES, "dividends": F["dividends"] + DIV}
facts = json.loads(json.dumps(facts))
print("prices:", pc, "off by more than 1.2%:", off)
print("year-ago quarters whose revenue was recast since their own release:", moved)
print("year-ago quarters whose adjusted EPS or margin differs from their own release (own EPS, now, own margin, now):", AGO)
if CHECK_ONLY:
    same = disk == facts
    print("fact sheet", "unchanged" if same else "DIFFERS")
    sys.exit(not same)
with open(SHEET, "w", encoding="utf-8") as fh:
    json.dump(facts, fh, ensure_ascii=False, indent=1)
    fh.write("\n")
with open(os.path.join(DIR, "checklist_2014.json"), "w", encoding="utf-8") as fh:
    json.dump(g["CHECK"], fh, ensure_ascii=False, indent=1)
print(f"{len(SOURCES)} new sources, {len(VINT)} vintages, {len(out)} prints, {len(GUIDES)} guides, {sum(map(len, g['CHECK'].values()))} strings on the checklist")
