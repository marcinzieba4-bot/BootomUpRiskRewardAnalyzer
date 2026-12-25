#!/usr/bin/env python3
"""
Extend retro/facts/TRV.json with 2014-2017 (filings accepted 2014-01-01 to 2017-12-31), asserting that every earlier fact is unchanged.

    git show db9cbf8ca:retro/facts/TRV.json > <sheet0813>
    python3 -I retro/generators/trv/gen_trv_2014.py --filings <dir> --facts-in <sheet0813> [--out retro/facts/TRV.json]

Downloads (retro/tools/edgar.py, a generic client name; never the owner's email):

    python3 retro/tools/edgar.py index 86312 <dir>
    python3 retro/tools/edgar.py fetch 86312 <dir> --from 2014-01-01 --to 2017-12-31 --forms 10-K 10-K/A 10-Q 10-Q/A 8-K 8-K/A

Same discipline as gen_trv.py and gen_trv_2010.py: every figure from its own labelled row (kept in the fact), every rate, margin and ratio
change computed here and again by the builder, every quotation asserted in its own filing and written to <dir>/checklist_trv_2014.json for
retro/tools/verbatim.py. No filing accepted after 2017-12-31 is opened.

Rules (retro/README.md, "TRV 2014-2017"; decided before any 2014-2017 model was built or scored):
  - EPS as before: GAAP diluted EPS, each year from the latest 10-K that reports it. No 10-K of the range restates a year's EPS;
  - the FY2016 10-K restates 2012-2015 revenues by $12-16 million for the 2016 presentation; each year's revenue comes from the latest 10-K;
  - FY2005 leaves the ten years with the FY2015 10-K, and with it the note on the distorted FY2004 and the start of the window;
  - two 8-Ks (2014-09-10, 2017-06-20) recast the segments: a vintage of the same year each, from its own day (only the segment lines move);
  - no filing of the range guides a year's earnings or revenues; estimates of single catastrophes or settlements between prints add nothing;
  - rule T, the signals and the thresholds are unchanged; repurchases and deals are text ('capital');
  - the words "cloud" and "e-commerce", where a 10-K uses them, are read in 'theme_reads'. DURABLE: no 10-K of the range says cyclical.
"""
import argparse
import importlib.util
import json
import os
import re

_s = importlib.util.spec_from_file_location("gen_trv", os.path.join(os.path.dirname(os.path.abspath(__file__)), "gen_trv.py"))
g = importlib.util.module_from_spec(_s)
_s.loader.exec_module(g)
num, pct, r1, derived, CHECK, Doc = g.num, g.pct, g.r1, g.derived, g.CHECK, g.Doc

BO = lambda d, t: f"accepted {d} {t} ET, before the open"
REL = lambda acc, d, t, q, more="": (86312, acc, "eightk", d, BO(d, t), f"Travelers {q} results release and financial supplement (8-K, exhibits 99.1 and 99.2)", f"the {q} print{more}")
KS = lambda acc, d, t, y, s: (86312, acc, "tenk", d, BO(d, t), f"Travelers FY{y} 10-K", s)
SRC = {
    "TV43": REL("0001104659-14-003209", "2014-01-21", "07:09", "Q4 2013", ", full-year 2013, the closing of the Dominion purchase and the repurchases"),
    "TV44": KS("0001047469-14-000854", "2014-02-13", "07:11", 2013, "2009-2013 EPS and revenue, 2011-2013 diluted shares, the business and its segments"),
    "TV45": REL("0001104659-14-029035", "2014-04-22", "07:09", "Q1 2014", ", the $0.55 dividend and the repurchases"),
    "TV46": REL("0001104659-14-052574", "2014-07-22", "07:05", "Q2 2014", " and the repurchases"),
    "TV47": (86312, "0001104659-14-065545", "eightk", "2014-09-10", BO("2014-09-10", "07:59"), "Travelers 8-K of 2014-09-10 (Item 8.01, exhibit 99.1)", "2013 and 2012 net premiums earned on the realigned segments"),
    "TV48": REL("0001104659-14-072592", "2014-10-21", "07:04", "Q3 2014", " and the repurchases"),
    "TV49": REL("0001104659-15-003844", "2015-01-22", "07:03", "Q4 2014", ", full-year 2014 and the repurchases"),
    "TV50": KS("0001047469-15-000743", "2015-02-12", "07:04", 2014, "2010-2014 EPS and revenue, 2012-2014 diluted shares, the business and its segments; the Colombian purchase of the joint venture"),
    "TV51": REL("0001104659-15-028878", "2015-04-21", "07:06", "Q1 2015", ", the $0.61 dividend and the repurchase authorization"),
    "TV52": REL("0001104659-15-051989", "2015-07-21", "07:01", "Q2 2015", " and the repurchases"),
    "TV53": REL("0001104659-15-071487", "2015-10-20", "07:03", "Q3 2015", " and the repurchases"),
    "TV54": REL("0001104659-16-090717", "2016-01-21", "07:07", "Q4 2015", ", full-year 2015 and the repurchases"),
    "TV55": KS("0001047469-16-010107", "2016-02-11", "07:00", 2015, "2011-2015 EPS and revenue, 2013-2015 diluted shares, the business and its segments; the purchase of the Brazilian property and casualty business"),
    "TV56": REL("0001104659-16-113035", "2016-04-21", "07:02", "Q1 2016", ", the $0.67 dividend and the repurchases"),
    "TV57": REL("0001104659-16-133592", "2016-07-21", "07:01", "Q2 2016", " and the repurchases"),
    "TV58": REL("0001104659-16-151038", "2016-10-20", "07:01", "Q3 2016", " and the repurchases"),
    "TV59": REL("0001104659-17-003674", "2017-01-24", "07:01", "Q4 2016", ", full-year 2016 and the repurchases"),
    "TV60": KS("0001047469-17-000695", "2017-02-16", "07:07", 2016, "2012-2016 EPS and revenue, 2014-2016 diluted shares, the business and its segments"),
    "TV61": REL("0001104659-17-024698", "2017-04-20", "07:02", "Q1 2017", ", the $0.72 dividend, the repurchase authorization and the agreement to buy Simply Business"),
    "TV62": (86312, "0001104659-17-040284", "eightk", "2017-06-20", BO("2017-06-20", "06:52"), "Travelers 8-K of 2017-06-20 (Item 8.01, exhibit 99.1)", "2016 and 2015 net premiums earned on the realigned segments"),
    "TV63": REL("0001104659-17-045894", "2017-07-20", "07:00", "Q2 2017", " and the repurchases"),
    "TV64": REL("0001104659-17-062841", "2017-10-19", "07:03", "Q3 2017", " and the repurchases"),
    "TV65": (86312, "0001104659-17-062842", "tenq", "2017-10-19", BO("2017-10-19", "07:09"), "Travelers Q3 2017 10-Q", "the closing of the Simply Business purchase"),
}
# source -> (year, quarter, the 10-Q whose statement of income must agree), next print
_N = {1: "Q2 {} earnings (late July)", 2: "Q3 {} earnings (late October)", 3: "Q4 {} earnings (late January)", 4: "Q1 {} earnings (late April)"}
RELEASES = [(s, y, q, t, _N[q].format(y + (q == 4))) for s, y, q, t in (
    ("TV43", 2013, 4, None), ("TV45", 2014, 1, "0001104659-14-029036"), ("TV46", 2014, 2, "0001104659-14-052582"),
    ("TV48", 2014, 3, "0001104659-14-072594"), ("TV49", 2014, 4, None), ("TV51", 2015, 1, "0001104659-15-028880"),
    ("TV52", 2015, 2, "0001104659-15-051991"), ("TV53", 2015, 3, "0001104659-15-071489"), ("TV54", 2015, 4, None),
    ("TV56", 2016, 1, "0001104659-16-113040"), ("TV57", 2016, 2, "0001104659-16-133593"), ("TV58", 2016, 3, "0001104659-16-151040"),
    ("TV59", 2016, 4, None), ("TV61", 2017, 1, "0001104659-17-024701"), ("TV63", 2017, 2, "0001104659-17-045895"),
    ("TV64", 2017, 3, "0001104659-17-062842"))]
TENK = {"TV44": 2013, "TV50": 2014, "TV55": 2015, "TV60": 2016}
RECAST = {"TV47": ("TV44", 2013, "Business and International Insurance"), "TV62": ("TV60", 2016, "Business Insurance")}   # -> the 10-K whose segments it recasts
FIRST_FY = 2005
# the repurchases, in each release's own words
BUYBACKS = {
    "TV43": "The company repurchased 11.4 million shares during the fourth quarter and 28.4 million shares during the full year under its existing share repurchase authorization at a total cost of $1.0 billion and $2.4 billion, respectively, leaving $4.759 billion of capacity",
    "TV45": "The company repurchased 8.5 million shares during the first quarter at a total cost of $705 million|leaving $4.109 billion of capacity",
    "TV46": "The company repurchased 9.5 million shares during the second quarter and 18.0 million shares year-to-date at a total cost of $876 million and $1.581 billion, respectively.|The company has $3.234 billion of remaining capacity under its existing share repurchase authorization.",
    "TV48": "The company repurchased 8.1 million shares during the third quarter and 26.1 million shares year-to-date at a total cost of $751 million and $2.332 billion, respectively.|The company has $2.484 billion of remaining capacity under its existing share repurchase authorization.",
    "TV49": "The company repurchased 9.7 million shares during the fourth quarter and 35.8 million shares year-to-date at a total cost of $1.001 billion and $3.333 billion, respectively.",
    "TV51": "The Company repurchased 6.3 million shares during the first quarter at an average price of $107.04 for a total cost of $672 million.|The Board of Directors also authorized an additional $5.0 billion of share repurchases. This amount is in addition to the $884 million that remained from previous authorizations as of March 31, 2015.",
    "TV52": "The Company repurchased 7.9 million shares during the second quarter and 14.2 million shares year-to-date at a total cost of $801 million and $1.473 billion, respectively, leaving $5.084 billion of remaining capacity",
    "TV53": "The Company repurchased 7.3 million shares during the third quarter and 21.5 million shares year-to-date at a total cost of $750 million and $2.223 billion, respectively, leaving $4.334 billion of remaining capacity",
    "TV54": "The Company repurchased 8.8 million shares during the fourth quarter and 30.3 million shares year-to-date at a total cost of $1.001 billion and $3.224 billion, respectively, leaving $3.334 billion of remaining capacity",
    "TV56": "The Company repurchased 5.6 million shares during the first quarter at an average price of $108.40 for a total cost of $609 million.",
    "TV57": "The Company repurchased 4.9 million shares during the second quarter at an average price of $112.12 per share for a total cost of $550 million, leaving $2.234 billion of remaining capacity",
    "TV58": "The Company repurchased 4.8 million shares during the third quarter at an average price of $117.28 per share for a total cost of $562 million.|Capacity remaining under the existing share repurchase authorization was $1.684 billion at the end of the quarter.",
    "TV59": "The Company repurchased 6.6 million shares during the fourth quarter at an average price of $113.53 per share for a total cost of $751 million.|Capacity remaining under the existing share repurchase authorization was $934 million at the end of the quarter.",
    "TV61": "The Company repurchased 2.4 million shares during the first quarter at an average price of $120.68 per share for a total cost of $286 million, which was reduced from recent quarters to provide financing flexibility for the pending acquisition of Simply Business.|The Board of Directors also authorized an additional $5.0 billion of share repurchases.",
    "TV63": "The Company repurchased 3.8 million shares during the second quarter at an average price of $123.04 per share for a total cost of $475 million.|Capacity remaining under the existing share repurchase authorization was $5.234 billion at the end of the quarter.",
    "TV64": "The Company repurchased 2.6 million shares during the third quarter at an average price of $128.11 per share for a total cost of $328 million.|Capacity remaining under the existing share repurchase authorization was $4.906 billion at the end of the quarter.",
}
g.SRC = SRC                                                            # gen_trv's Doc looks its files up here


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--filings", required=True)
    ap.add_argument("--facts-in", required=True, help="the committed 2008-2013 sheet")
    ap.add_argument("--out", default=os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "facts", "TRV.json"))
    a = ap.parse_args()
    old = json.load(open(a.facts_in, encoding="utf-8"))
    assert max(s["published"] for s in old["sources"].values()) < "2014-01-01" and len(old["sources"]) == 42, "--facts-in must be the 2008-2013 sheet"
    out = json.loads(json.dumps(old))
    pub = lambda sid: SRC[sid][3]
    assert [pub(s) for s in SRC] == sorted(pub(s) for s in SRC), "source ids follow publication order"
    K = {sid: Doc(a.filings, sid, "10-K") for sid in TENK}
    K.update({sid: Doc(a.filings, sid, "EX-99.1") for sid in RECAST})
    R = {r[0]: Doc(a.filings, r[0], "EX-99.1") for r in RELEASES}
    X = {r[0]: Doc(a.filings, r[0], "EX-99.2") for r in RELEASES}
    out["sources"].update({sid: {"published": s[3], "filed": s[4], "title": s[5],
                                 "url": f"https://www.sec.gov/Archives/edgar/data/{s[0]}/{s[1].replace('-', '')}/{s[1]}.txt", "supports": s[6]} for sid, s in SRC.items()})

    # ── the 10-Ks: statement of income (three years), combined ratio, selected financial data (five years) ──
    T, ROWS = {}, {}

    def put(sid, key, y, got):
        T.setdefault(sid, {})[key] = {y - i: v for i, v in enumerate(got[1])}
        ROWS.setdefault(sid, []).append(got[0])

    STMT = (("npe", "Premiums"), ("nii", "Net investment income"), ("rev", "Total revenues"), ("pre", "Income before income taxes"), ("cr", "(GAAP )?[Cc]ombined ratio"),
            ("tax", r"Income tax expense( \(benefit\))?"))
    SHARES = r"Diluted \| \d{3}\.\d \| \d{3}\.\d \| \d{3}\.\d"
    for sid, y in TENK.items():
        f = K[sid]
        s0 = f.index(r"^Item 6\. SELECTED FINANCIAL DATA", 400)
        assert f.lines[s0 + 2].split(" | ") == [str(y - i) for i in range(5)], (sid, f.lines[s0 + 2])
        for key, lab in STMT:
            put(sid, key, y, f.row(lab, 3, s0))
        put(sid, "rev5", y, f.row("Total revenues", 5, s0))
        put(sid, "bvps", y, f.row("Book value", 5, s0))
        put(sid, "ni5", y, f.row("Net income", 5, s0))
        put(sid, "eps", y, f.row("Diluted", 5, f.index(r"^Net income per share", s0)))
        put(sid, "shares", y, f.row("Diluted", 3, next(i for i, x in enumerate(f.lines) if re.fullmatch(SHARES, x))))
        assert all(T[sid]["rev5"][yy] == T[sid]["rev"][yy] for yy in (y, y - 1, y - 2)), (sid, "selected data against the statement")
        assert abs(T[sid]["ni5"][y] / T[sid]["shares"][y] - T[sid]["eps"][y]) < 0.11, (sid, "EPS against net income over shares")
        assert T[sid]["pre"][y] - T[sid]["tax"][y] == T[sid]["ni5"][y], (sid, "pre-tax less tax")
    v12 = old["history_vintages"][-1]
    assert v12["fy_label"] == "FY12"
    restated = {}
    for sid, prev in (("TV44", None), ("TV50", "TV44"), ("TV55", "TV50"), ("TV60", "TV55")):   # a year repeated in the next 10-K
        for k in ("eps", "bvps", "shares", "npe", "rev5"):
            was = T[prev][k] if prev else {int(yy): v * (1000 if k == "rev5" else 1) for yy, v in
                                           {"eps": v12["eps_normalized"], "rev5": v12["revenue_usd_b"], "shares": v12["diluted_shares_m"]}.get(k, {}).items()}
            for yy, v in was.items():
                if yy in T[sid][k] and abs(T[sid][k][yy] - v) > 1e-6:
                    restated[(sid, k, yy)] = (round(v, 3), T[sid][k][yy])
    assert {(s, k) for s, k, _ in restated} == {("TV60", "rev5")} and {yy for *_, yy in restated} == {2012, 2013, 2014, 2015}, restated
    assert all(0 < b - w < 20 for w, b in restated.values()), restated
    for sid, (kid, y, _) in RECAST.items():                              # the recast moves no consolidated figure
        f = K[sid]
        s0 = f.index(r"^Consolidated Results of Operations|^Total revenues \|")
        for key, lab in STMT:
            if key != "tax":
                assert f.row(lab, 3, s0 if key != "cr" else 0)[1] == list(T[kid][key].values()), (sid, key, "the recast moves a consolidated figure")
        assert f.row("Diluted", 3, next(i for i, x in enumerate(f.lines) if re.fullmatch(SHARES, x)))[1] == list(T[kid]["shares"].values())
        assert f.row("Diluted", 3)[1] == [T[kid]["eps"][yy] for yy in (y, y - 1, y - 2)]

    act = "is a holding company principally engaged, through its subsidiaries, in providing a wide range of commercial and personal property and casualty insurance products and services to businesses, government units, associations and individuals."
    comp = "The property and casualty insurance industry is highly competitive, and we believe that it will remain highly competitive for the foreseeable future."
    sur = {y: f"frequency of losses in surety generally correlates with economic cycles as the primary cause of surety loss is the inability of an insured {'contractor ' if y == 2013 else ''}to fulfill its contractual obligations." for y in TENK.values()}
    outs = {y: "We have increasingly outsourced certain technology and business process functions to third parties and may continue to do so in the future." if y < 2016 else
            "We have outsourced certain technology and business process functions to third parties and may increasingly do so in the future." for y in TENK.values()}
    cl = "our information technology and telecommunications systems increasingly interface with and depend on third-party systems, including cloud-based"
    dtc = {y: "In 2009, the Company began marketing its insurance products directly to consumers, largely through online channels." if y < 2016 else
           "The Company also markets its insurance products directly to consumers, largely through online channels." for y in TENK.values()}
    skill = "underwriting, data and analytics, technology and e-commerce"
    carbon = "insureds faced with carbon management regulatory requirements may have less available capital for investment in loss prevention and safety features which may, over time, increase loss exposures"
    cat11 = "Catastrophe losses of $2.56 billion ($1.67 billion after-tax)"
    assert cat11 in v12["normalization"]
    norm15 = ("diluted EPS, GAAP (net income per diluted share), each year from the latest 10-K that reports it; the company's operating income per share also removes net realized investment gains and "
              f"losses, which recur, so it is not used (display only); FY2011 is kept at $3.36: '{cat11}' (FY2011 10-K) exceed the year's $1,426M of net income, but catastrophe losses recur, so they are "
              "no one-off")

    def reads(y, f):
        """The reading of each theme that goes live while this year's 10-K is the latest: the 10-K's own words."""
        n = lambda w: len(re.findall(w, f.flat, re.I))
        f.quote(outs[y]), f.quote(dtc[y]), f.quote(carbon)
        assert n("streaming") == 0 and n("decarboni") == 0 and (n(r"\bcloud"), n("e-commerce")) == ((0, 0) if y < 2015 else (2, 0) if y == 2015 else (3, 1)), (y, "read the words again")
        r = {"CLOUD": (f"the FY{y} 10-K does not contain the word; '{outs[y]}' (Item 1A) makes the company a buyer of technology, not a seller of what the theme displaces, so out of scope" if y < 2015 else
                       f"the FY{y} 10-K names it only as something the company depends on ('{f.quote(cl)}', Item 1A), and '{outs[y]}' (Item 1A) makes it a buyer of technology, not a seller of what the theme "
                       "displaces, so out of scope"),
             "ECOMMERCE": (f"the FY{y} 10-K " + ("does not contain the word" if y < 2016 else f"uses the word only for skills it hires for ('{f.quote(skill)}', Item 1A)") +
                           f"; '{dtc[y]}' (Item 1) is a sales channel of its own: the company sells insurance policies, not goods through stores, so out of scope")}
        if y > 2013:
            r["STREAMING"] = f"the FY{y} 10-K does not contain the word, and the company has no television business, so out of scope"
            r["ENERGY_TRANSITION"] = (f"the FY{y} 10-K speaks of customers' costs ('{carbon}', Item 1): the company insures businesses and owns no reserves or refineries of its own to strand, so out of scope")
        return r

    def groups(sid, y, biz, tail=""):
        """Net premiums earned by segment (note 2): the year's and the prior year's rows of the reportable segments."""
        f, t = K[sid], T[RECAST[sid][0] if sid in RECAST else sid]
        rows = [ln for ln in f.lines if re.fullmatch(r"Premiums \| [\d,]+ \| [\d,]+ \| [\d,]+ \| [\d,]+", ln)]
        two = "Financial, Professional & International Insurance" if sid == "TV44" else "Bond & Specialty Insurance"
        hd = f.index(re.escape(f"| {biz} | {two} | Personal Insurance | Total Reportable Segments"))
        assert 0 < f.lines.index(rows[0]) - hd < 4, (sid, "the first segment table")
        c, p = ([num(x) for x in ln.split("|")[1:]] for ln in rows[:2])
        assert sum(c[:3]) == c[3] == t["npe"][y] and sum(p[:3]) == p[3] == t["npe"][y - 1], (sid, "segment premiums")
        for ln in rows[:2]:
            f.quote(ln)
        names = [biz.replace(" and International Insurance", " & International"), two if sid != "TV44" else "Financial, Prof. & Intl", "Personal Insurance"]
        return {"business_line": f"property and casualty insurance: {biz}, {two}, Personal Insurance",
                "groups": [[n, round(v / 1000, 3), r1(pct(w, v))] for n, v, w in zip(names, c, p)], "group_rows": rows[:2],
                "groups_basis": f"FY{y % 100:02d} net premiums earned by segment (FY{y % 100:02d} growth){tail}"}

    vs = []
    for sid, y in TENK.items():
        order = [s for s in TENK if TENK[s] <= y]
        t, f, lbl = T[sid], K[sid], f"FY{y % 100:02d}"
        years = range(max(FIRST_FY, y - 9), y + 1)
        last = lambda k, yy: next((s for s in reversed(order) if yy in T[s][k]), None)
        eps, rev, es, sh, ss = {}, {}, {}, {}, {}
        for yy in years:                                                # five years in each 10-K (shares: three); the older ones stay with the 10-K that last had them
            z, s, w = str(yy), last("eps", yy), last("shares", yy)
            eps[z], rev[z], es[z] = (T[s]["eps"][yy], round(T[s]["rev5"][yy] / 1000, 3), s) if s else (v12["eps_normalized"][z], v12["revenue_usd_b"][z], v12["eps_sources"][z])
            sh[z], ss[z] = (T[w]["shares"][yy], w) if w else (v12["diluted_shares_m"][z], v12["shares_sources"][z])
        f.quote(act), f.quote(comp), f.quote(sur[y])
        assert "cyclical" not in f.flat.lower(), (sid, "read it before DURABLE")
        why = (f"the company '{act}' (FY{y} 10-K, Item 1); '{comp}' (Item 1A); the 10-K never calls the company or its industry cyclical ('{sur[y]}' is one line of business), so DURABLE (label only)")
        first = y < 2015                                                # FY2005 leaves the ten years with the FY2015 10-K, and the notes on FY2004 and FY2005 with it
        base = v12["normalization"] if first else norm15
        if y == 2016:
            base += "; revenues of 2012 to 2015 are on the 2016 presentation, $12-16M a year above the first prints"
            d = [round(b - w) for w, b in restated.values()]
            assert (min(d), max(d)) == (12, 16), d
        v = {"published": pub(sid), "sources": [sid, "TV33"] + (["TV5", "TV4"] if first else []), "company": "The Travelers Companies, Inc.", "exchange": "NYSE", "business_line": "", "fy_label": lbl,
             "eps_normalized": eps, "eps_sources": es, "eps_excluded": {}, "eps_first_excluded": v12["eps_first_excluded"] if first else {}, "normalization": base,
             "revenue_usd_b": rev, "diluted_shares_m": sh, "shares_sources": ss, "margin_signal_name": "Pre-tax margin change",
             "prev_fy_op_margin": round(t["pre"][y] / t["rev"][y] * 100, 2),
             "prev_fy_op_margin_note": f"{lbl} income before income taxes ${t['pre'][y]:,.0f}M / total revenues ${t['rev'][y]:,.0f}M (FY{y} 10-K)",
             "prev_fy_combined_ratio": t["cr"][y], "prev_fy_sales_growth": r1(pct(t["rev"][y - 1], t["rev"][y])), "prev_fy_npe_growth": r1(pct(t["npe"][y - 1], t["npe"][y])),
             "book_value_ps": t["bvps"][y], "tax_rate": round(t["tax"][y] / t["pre"][y], 4), "tax_note": taxnote(lbl, t["tax"][y], t["pre"][y]), "pe_window_start": f"{FIRST_FY}-01-01" if first else None,
             "fiscal_year": "years ended December 31", "kind": "DURABLE", "why": why, "theme_reads": reads(y, f),
             **groups(sid, y, "Business Insurance" if y == 2013 else "Business and International Insurance"), "rows": ROWS[sid]}
        v["prev_fy_pretax_margin"], v["prev_fy_pretax_margin_note"] = v["prev_fy_op_margin"], v["prev_fy_op_margin_note"]
        vs.append(v)
        for rid, (kid, ry, biz) in RECAST.items():                       # the recast: the same year's vintage with the new segment lines, from its own day
            if kid == sid:
                m = Doc(a.filings, rid, "8-K")
                q = m.quote("The reclassification of historical segment information has no effect on the Company’s previously reported consolidated results of operations, financial condition, cash flows or the quantitative value of ")
                vs.append({**json.loads(json.dumps(v)), "published": pub(rid), "sources": [rid] + v["sources"], **groups(rid, ry, biz, f", on the segments realigned in 2{pub(rid)[1:4]} (8-K of {pub(rid)})"),
                           "recast_quote": q.strip()})

    # ── the prints, from each release's financial supplement ──
    prints, agree, hlrows = [], 0, 0
    us = lambda z: f"${z:,.2f}" if z >= 0 else f"$({-z:,.2f})"
    mm = lambda z: f"${z:,.0f}M" if z >= 0 else f"$({-z:,.0f})M"
    pt = lambda z: f"{z:+.1f}"
    for sid, y, q, tenq, nxt in RELEASES:
        x, rel = X[sid], R[sid]
        n = (4 + q) + (0 if q == 1 else 2)
        now, ago, before = 3 + q, q - 1, 2 + q                           # column indices
        s0 = x.index(r"^(The Travelers Companies, Inc\. )?Statement of Income( \(Loss\))? - Consolidated")
        h = next(i for i in range(s0, s0 + 9) if re.match(r"1Q( \d{4})? \| 2Q", x.lines[i]))
        h += not re.match(r"1Q \d{4}", x.lines[h])
        yr = [int(c.split()[-1]) for c in x.lines[h].split("|")]
        assert len(yr) == n and yr[:4 + q] == [y - 1] * 4 + [y] * q, (sid, "the supplement's column heads", yr)
        x.quote(x.lines[h])
        gg = {k: x.row(lab, n, s0) for k, lab in (("npe", "Premiums"), ("nii", "Net investment income"), ("rg", r"Net realized investment gains( \(losses\))?"), ("rev", "Total revenues"),
                                                  ("pre", r"Income( \(loss\))? before income taxes"), ("cat", "Pre-tax"))}
        i_cat = next(i for i in range(s0, len(x.lines)) if x.lines[i] == gg["cat"][0])
        assert re.search("catastrophe", " ".join(x.lines[i_cat - 3:i_cat]), re.I), (sid, "the catastrophe row", x.lines[i_cat - 3:i_cat])
        tx = x.row(r"Income tax expense( \(benefit\))?", n, s0)
        c0 = x.index(r"^(GAAP )?[Cc]ombined ratio( \(\d\))+$", s0)
        gg["cr"] = x.row("Combined ratio", n, c0, c0 + 6)
        gg["ci"] = x.row("Impact of catastrophes on combined ratio|Catastrophes, net of reinsurance", n, c0, c0 + 8)
        gg["pi"] = x.row("Impact of prior year reserve development on combined ratio|Net favorable prior year reserve development", n, c0, c0 + 8)
        gg["npw"] = x.row("Net", n, c0)                                   # the gross-to-net table: the statutory page prints 6,168 for Q2 2014, the release and the 10-Q 6,162
        stat = x.row("Net written premiums", n, x.index(r"^Net written premiums", c0))[1]
        assert {(u, w) for u, w in zip(gg["npw"][1], stat) if u != w} <= {(6162, 6168), (12035, 12041), (18068, 18074), (23904, 23910)}, (sid, "written premiums")
        f0 = x.index(r"^(The Travelers Companies, Inc\. )?Financial Highlights( \(\$|$)")
        d0 = x.index(r"^Net income( \(loss\))? per share", f0)
        gg["eps"] = x.row("Diluted", n, d0, d0 + 5)
        o0 = x.index(r"^(Operating|Core) income( \(loss\))? per share", f0)
        assert d0 < o0 < d0 + 8, (sid, "the per-share rows")
        gg["op"] = x.row("Diluted", n, o0, o0 + 5)
        gg["bv"] = x.row("Book value per share, at period end", n, f0)
        gg["sh"] = x.row(r"Weighted average number of common shares outstanding and common stock equivalents \(diluted\)", n, f0)
        gg["out"] = x.row("Common shares outstanding at period end", n, f0)
        v = lambda k, i=now: gg[k][1][i]
        raw = {"revenue_m": v("rev"), "revenue_prior_m": v("rev", ago), "revenue_prev_q_m": v("rev", before), "npe_m": v("npe"), "npe_prior_m": v("npe", ago), "nii_m": v("nii"),
               "nii_prior_m": v("nii", ago), "pretax_m": v("pre"), "pretax_prior_m": v("pre", ago), "npw_m": v("npw"), "npw_prior_m": v("npw", ago), "cr": v("cr"),
               "cr_prior": v("cr", ago), "bvps": v("bv"), "bvps_prior": v("bv", ago)}
        d = derived(raw)
        core = (y, q) >= (2017, 1)                                        # "what we previously referred to as operating income (loss) ... we now refer to as core income (loss)"
        assert bool(re.match("Core", x.lines[o0])) == core, (sid, "the company's name for its own measure")
        for lab, k in ((r"(?:GAAP )?[Cc]ombined ratio", "cr"), ("Book value per share", "bv"), ("Net written premiums", "npw")):   # the release's highlights agree
            ln = next(z for z in rel.lines if re.match(lab + r"( \(\d\))? \|", z) and len([1 for u in z.split("|")[1:] if num(u) is not None]) >= 2)
            c = [num(z) for z in ln.split("|")[1:3]]
            # from Q2 2013 the release compares book value per share with the end of the year before (the supplement's fourth column)
            assert c == [v(k), v(k, 3 if k == "bv" and (y, q) >= (2013, 2) else ago)], (sid, lab, c, v(k), v(k, ago))
            rel.quote(ln)
            hlrows += 1
        if tenq:                                                         # checked, not used: the 10-Q's own three-month columns
            k10 = Doc(a.filings, tenq, "10-Q", (86312, tenq, "tenq"))
            m = 2 if q == 1 else 4
            for lab, k in (("Premiums", "npe"), ("Net investment income", "nii"), ("Total revenues", "rev"), (r"Income( \(loss\))? before income taxes", "pre")):
                ln = next(z for z in k10.lines if re.fullmatch(lab, z.split("|")[0].strip()) and len([1 for u in z.split("|")[1:] if num(u) is not None]) == m)
                c = [num(u) for u in ln.split("|")[1:]]
                assert [c[0], c[1]] == [v(k), v(k, ago)], (sid, lab, c, "the 10-Q differs")
                agree += 1
        p = {"quarter": f"Q{q} {y}", "fy": y, "q": q, "published": pub(sid), "source": sid, "release": pub(sid), "release_time": SRC[sid][4], "raw": raw, **d,
             "bvps_now": v("bv"), "eps_q": v("eps"), "eps_q_prior": v("eps", ago), "op_eps_q": v("op"), "op_eps_q_prior": v("op", ago), "diluted_shares_m": v("sh"), "next_print": nxt,
             "sales_note": f"total revenues {mm(v('rev'))} vs {mm(v('rev', ago))} a year earlier ({d['sales_pct']:+.1f}%), net realized investment gains (losses) of {mm(v('rg'))} vs {mm(v('rg', ago))} in",
             "npe_note": (f"net premiums earned {mm(v('npe'))} ({d['npe_pct']:+.1f}%), net written premiums {mm(v('npw'))} ({d['npw_pct']:+.1f}%), net investment income {mm(v('nii'))} ({d['nii_pct']:+.1f}%); "
                          f"GAAP combined ratio {v('cr'):.1f}% vs {v('cr', ago):.1f}%, of which catastrophes {pt(v('ci'))} vs {pt(v('ci', ago))} points ({mm(v('cat'))} vs {mm(v('cat', ago))} pre-tax) and prior year "
                          f"reserve development {pt(v('pi'))} vs {pt(v('pi', ago))} points"),
             "eps_note": f"quarter EPS {us(v('eps'))} vs {us(v('eps', ago))} (diluted); {'core' if core else 'operating'} income per diluted share {us(v('op'))} vs {us(v('op', ago))}, without net realized investment gains and losses (display only)",
             "shares_note": f"{v('sh'):,.1f}M average diluted shares in the quarter; {v('out'):,.1f}M shares outstanding vs {v('out', ago):,.1f}M a year earlier; book value per share {us(v('bv'))} vs {us(v('bv', ago))}",
             "rows": [z[0] for z in gg.values()]}
        if q == 4:
            i, j = n - 1, n - 2
            fe, fr, fs = v("eps", i), v("rev", i), v("sh", i)
            fp, ft = v("pre", i), tx[1][i]
            lb = f"FY{y % 100:02d}"
            pmn = f"{lb} income before income taxes ${fp:,.0f}M / total revenues ${fr:,.0f}M (Q4 {y} release)"
            p["fy_actual"] = {"fy": y, "fy_label": lb, "eps_normalized": fe, "revenue_usd_b": round(fr / 1000, 3), "diluted_shares_m": fs,
                              "normalization_note": f"{lb} ${fe:.2f} diluted EPS from the Q4 {y} release (operating income ${v('op', i):.2f} a share, display only)",
                              "op_margin": round(fp / fr * 100, 2), "op_margin_note": pmn, "pretax_margin": round(fp / fr * 100, 2), "pretax_margin_note": pmn, "combined_ratio": v("cr", i),
                              "sales_growth": r1(pct(v("rev", j), fr)), "npe_growth": r1(pct(v("npe", j), v("npe", i))), "book_value_ps": v("bv", i), "tax_rate": round(ft / fp, 4),
                              "tax_note": taxnote(lb, ft, fp), "row": tx[0]}
            nk = next(w for w in vs if w["fy_label"] == lb)
            assert (fe, round(fr / 1000, 3), fs, v("cr", i)) == (nk["eps_normalized"][str(y)], nk["revenue_usd_b"][str(y)], nk["diluted_shares_m"][str(y)], nk["prev_fy_combined_ratio"]), (y, "release against 10-K")
        prints.append(p)
    # each year-ago column against the print of a year before: the 2016 releases restate 2015's revenues (and pre-tax income stays)
    allp, moved = old["prints"] + prints, {}
    for p in prints:
        o = next(w for w in allp if (w["fy"], w["q"]) == (p["fy"] - 1, p["q"]))
        for k in ("npe", "nii", "pretax", "npw"):
            assert o["raw"][f"{k}_m"] == p["raw"][f"{k}_prior_m"], (p["quarter"], k, "year-ago column", o["raw"][f"{k}_m"], p["raw"][f"{k}_prior_m"])
        for k in ("cr", "bvps"):
            assert o["raw"][k] == p["raw"][f"{k}_prior"], (p["quarter"], k, "year-ago column", o["raw"][k], p["raw"][f"{k}_prior"])
        w, b = o["raw"]["revenue_m"], p["raw"]["revenue_prior_m"]
        if w != b:
            moved[p["quarter"]] = (w, b)
            X[p["source"]].quote("Certain prior period amounts have been restated to conform to the 2016 presentation.")
            p["note"] = f"the year-ago revenues are on the 2016 presentation (${b:,.0f}M; ${w:,.0f}M as first printed)"
    assert set(moved) <= {f"Q{i} 2016" for i in (1, 2, 3, 4)} and all(0 < b - w < 10 for w, b in moved.values()), moved

    # ── no guide: no release or 10-Q of the range gives a range for a year's earnings or revenues ──
    for sid, f in R.items():
        assert not re.search(r"\d{4} Annual Guidance|(per diluted share|earnings|revenues)[^.]{0,60} (is|are|will be) (expected|in the range)|guidance range", f.flat), (sid, "a guide")

    # ── dividends: each quarterly rate from the first filing that states it ──
    def D(sid, r, s):
        return {"published": pub(sid), "quarterly": r, "source": sid, "note": f"${r * 4:.2f} a year, ${r:.2f} a quarter ('{R[sid].quote(s)}')"}
    dividends = [D("TV45", 0.55, "The Board of Directors declared a regular quarterly dividend of $0.55 per share."),
                 D("TV51", 0.61, "The Board of Directors today declared a quarterly dividend of $0.61 per share, an increase of 11%."),
                 D("TV56", 0.67, "The Board of Directors today declared a quarterly dividend of $0.67 per share, an increase of 10%."),
                 D("TV61", 0.72, "The Board of Directors today declared a quarterly dividend of $0.72 per share, an increase of 7.5%.")]
    rate = 0.50                                                          # every release's declared rate is the one in force
    for sid in R:
        rate = next((d["quarterly"] for d in dividends if d["source"] == sid), rate)
        said = {float(z) for z in re.findall(r"quarterly (?:cash )?dividend (?:of|to|per share of) \$(\d\.\d\d)", R[sid].flat)}
        assert said == {rate}, (sid, said, rate)

    # ── capital: the latest repurchases and the latest deal, text only ──
    capital = []
    for sid, s in BUYBACKS.items():
        q = next(p["quarter"] for p in prints if p["source"] == sid)
        capital.append({"published": pub(sid), "source": sid, "kind": "buyback", "text": f"repurchases ({q} release): " + "; ".join(f"'{R[sid].quote(z)}'" for z in s.split("|"))})
    assert set(BUYBACKS) == set(R)
    deal = lambda sid, doc, lead, s: capital.append({"published": pub(sid), "source": sid, "kind": "deal", "text": f"{lead}: '{doc.quote(s)}'"})
    deal("TV43", R["TV43"], "deal (Q4 2013 release)", "On November 1, 2013, the company acquired The Dominion of Canada General Insurance Company (Dominion) for an aggregate purchase price of approximately $1.034 billion.")
    deal("TV50", K["TV50"], "deal (FY2014 10-K)", "In December 2014, the Company announced that its joint venture with JMalucelli in Brazil will acquire a majority interest in Cardinal Compañía de Seguros, a Colombian start-up surety provider.")
    deal("TV55", K["TV55"], "deal (FY2015 10-K)", "as a result of a transaction that was completed in October 2015 with Paraná Banco S.A., the Company's joint venture partner in Brazil, the Company acquired 100% of the common stock of Travelers Participações em Seguros Brasil S.A., which comprises JMalucelli's former property and casualty insurance business other than surety.")
    deal("TV61", R["TV61"], "deal (Q1 2017 release)", "during the quarter we announced an agreement to purchase Simply Business, a leading digital provider of insurance to small businesses in the United Kingdom.")
    deal("TV65", Doc(a.filings, "TV65", "10-Q"), "deal (Q3 2017 10-Q)", "On August 4, 2017, the Company completed its previously announced acquisition of all issued and outstanding shares of Simply Business Holdings LTD (Simply Business), a leading provider of small business insurance policies in the United Kingdom, for a purchase price of approximately $464 million, which included the repayment of debt and other obligations of Simply Business.")
    capital.sort(key=lambda c: (c["published"], int(c["source"][2:])))

    out["history_vintages"] += vs
    out["prints"] += prints
    out["dividends"] += dividends
    out["capital"] += capital
    # every earlier fact is unchanged
    for k, w in old.items():
        if isinstance(w, list):
            assert out[k][:len(w)] == w, k
        elif k == "sources":
            assert all(out[k][s] == z for s, z in w.items())
        else:
            assert out[k] == w, k
    json.dump(out, open(a.out, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    chk = {f: list(dict.fromkeys(s)) for f, s in CHECK.items()}
    json.dump(chk, open(os.path.join(a.filings, "checklist_trv_2014.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print(f"{a.out}: +{len(vs)} vintages, +{len(prints)} prints, +{len(dividends)} dividends, +{len(capital)} capital notes, +{len(SRC)} sources; {sum(map(len, chk.values()))} strings to verify; "
          f"{agree} quarter rows equal the 10-Qs', {hlrows} the releases' tables; year-ago revenues restated: {moved}; 10-K revenues restated: {restated}")


def taxnote(lb, tax, pre):
    return f"{lb} income tax {'expense' if tax >= 0 else 'benefit'} ${abs(tax):,.0f}M on pre-tax ${pre:,.0f}M"


if __name__ == "__main__":
    main()
