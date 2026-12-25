#!/usr/bin/env python3
"""
Extend retro/facts/TRV.json with 2018-2021 (filings accepted 2018-01-01 to 2021-12-31), asserting that every earlier fact is unchanged.

    git show 9e0196142:retro/facts/TRV.json > <sheet0817>
    python3 -I retro/generators/trv/gen_trv_2018.py --filings <dir> --facts-in <sheet0817> [--out retro/facts/TRV.json]

Downloads (retro/tools/edgar.py, a generic client name; never the owner's email):

    python3 retro/tools/edgar.py index 86312 <dir>
    python3 retro/tools/edgar.py fetch 86312 <dir> --from 2018-01-01 --to 2021-12-31 --forms 10-K 10-K/A 10-Q 10-Q/A 8-K 8-K/A

Same discipline as gen_trv.py, gen_trv_2010.py and gen_trv_2014.py: every figure from its own labelled row (kept in the fact), every rate,
margin and ratio change computed here and again by the builder, every quotation asserted in its own filing and written to
<dir>/checklist_trv_2018.json for retro/tools/verbatim.py. No filing accepted after 2021-12-31 is opened.

Rules (retro/README.md, "TRV 2018-2021"; decided before any 2018-2021 model was built or scored):
  - EPS as before: GAAP diluted EPS, each year from the latest 10-K that reports it. No 10-K of the range restates a year's EPS or revenues;
  - FY2017 is kept at GAAP: the Tax Act's net charge of $129 million is about 6% of the year's net income;
  - no filing of the range guides a year's earnings or revenues; the preliminary second quarter of the 8-K of 2020-07-14 (EPS, catastrophes,
    an expected subrogation gain in the third) adds nothing: an item before its print, as in every earlier range;
  - no deal is in a filing of the range, so the last one (Simply Business, closed) stands. Rule T, the signals and the thresholds are unchanged;
  - EV (live from 2020-01-01) and CRYPTO (2020-10-21) are read in 'theme_reads'. DURABLE: no 10-K of the range says cyclical.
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
    "TV66": REL("0001104659-18-003409", "2018-01-23", "07:02", "Q4 2017", ", full-year 2017, the Tax Act charge and the repurchases"),
    "TV67": KS("0001047469-18-000812", "2018-02-15", "07:04", 2017, "2013-2017 EPS and revenue, 2015-2017 diluted shares, the business and its segments"),
    "TV68": REL("0001104659-18-025943", "2018-04-24", "07:01", "Q1 2018", ", the $0.77 dividend and the repurchases"),
    "TV69": REL("0001104659-18-045893", "2018-07-19", "07:00", "Q2 2018", " and the repurchases"),
    "TV70": REL("0000086312-18-000037", "2018-10-18", "07:02", "Q3 2018", " and the repurchases"),
    "TV71": REL("0000086312-19-000005", "2019-01-22", "07:01", "Q4 2018", ", full-year 2018 and the repurchases"),
    "TV72": KS("0000086312-19-000009", "2019-02-14", "08:46", 2018, "2014-2018 EPS and revenue, 2016-2018 diluted shares, the business and its segments"),
    "TV73": REL("0000086312-19-000020", "2019-04-18", "07:00", "Q1 2019", ", the $0.82 dividend and the repurchases"),
    "TV74": REL("0000086312-19-000034", "2019-07-23", "07:00", "Q2 2019", " and the repurchases"),
    "TV75": REL("0000086312-19-000045", "2019-10-22", "07:02", "Q3 2019", " and the repurchases"),
    "TV76": REL("0000086312-20-000005", "2020-01-23", "07:01", "Q4 2019", ", full-year 2019 and the repurchases"),
    "TV77": KS("0000086312-20-000011", "2020-02-13", "06:52", 2019, "2015-2019 EPS and revenue, 2017-2019 diluted shares, the business and its segments"),
    "TV78": REL("0000086312-20-000020", "2020-04-21", "07:00", "Q1 2020", ", the $0.85 dividend and the repurchases"),
    "TV79": REL("0000086312-20-000038", "2020-07-23", "06:59", "Q2 2020", " and the repurchases"),
    "TV80": REL("0000086312-20-000048", "2020-10-20", "07:02", "Q3 2020", " and the repurchases"),
    "TV81": REL("0000086312-21-000005", "2021-01-21", "06:59", "Q4 2020", ", full-year 2020 and the repurchases"),
    "TV82": KS("0000086312-21-000011", "2021-02-11", "06:49", 2020, "2016-2020 EPS and revenue, 2018-2020 diluted shares, the business and its segments"),
    "TV83": REL("0000086312-21-000017", "2021-04-20", "07:00", "Q1 2021", ", the $0.88 dividend and the repurchase authorization"),
    "TV84": REL("0000086312-21-000033", "2021-07-20", "07:01", "Q2 2021", " and the repurchases"),
    "TV85": REL("0000086312-21-000041", "2021-10-19", "06:59", "Q3 2021", " and the repurchases"),
}
# source -> (year, quarter, the 10-Q whose statement of income must agree), next print
_N = {1: "Q2 {} earnings (late July)", 2: "Q3 {} earnings (late October)", 3: "Q4 {} earnings (late January)", 4: "Q1 {} earnings (late April)"}
RELEASES = [(s, y, q, t, _N[q].format(y + (q == 4))) for s, y, q, t in (
    ("TV66", 2017, 4, None), ("TV68", 2018, 1, "0000086312-18-000008"), ("TV69", 2018, 2, "0000086312-18-000024"),
    ("TV70", 2018, 3, "0000086312-18-000038"), ("TV71", 2018, 4, None), ("TV73", 2019, 1, "0000086312-19-000021"),
    ("TV74", 2019, 2, "0000086312-19-000035"), ("TV75", 2019, 3, "0000086312-19-000046"), ("TV76", 2019, 4, None),
    ("TV78", 2020, 1, "0000086312-20-000021"), ("TV79", 2020, 2, "0000086312-20-000039"), ("TV80", 2020, 3, "0000086312-20-000049"),
    ("TV81", 2020, 4, None), ("TV83", 2021, 1, "0000086312-21-000018"), ("TV84", 2021, 2, "0000086312-21-000034"),
    ("TV85", 2021, 3, "0000086312-21-000042"))]
TENK = {"TV67": 2017, "TV72": 2018, "TV77": 2019, "TV82": 2020}
FIRST_FY = 2005
# the repurchases, in each release's own words
BUYBACKS = {
    "TV66": "The Company repurchased 2.6 million shares during the fourth quarter at an average price of $133.69 per share for a total cost of $351 million.|Capacity remaining under the existing share repurchase authorization was $4.556 billion at the end of the quarter.",
    "TV68": "The Company repurchased 2.8 million shares during the first quarter at an average price of $142.19 per share for a total cost of $401 million.|Capacity remaining under the existing share repurchase authorization was $4.206 billion at the end of the quarter.",
    "TV69": "The Company repurchased 2.7 million shares during the second quarter at an average price of $129.66 per share for a total cost of $350 million.|Capacity remaining under the existing share repurchase authorization was $3.856 billion at the end of the quarter.",
    "TV70": "The Company repurchased 3.1 million shares during the third quarter at an average price of $130.22 per share for a total cost of $400 million.|Capacity remaining under the existing share repurchase authorization was $3.456 billion at the end of the quarter.",
    "TV71": "The Company repurchased 1.4 million shares during the fourth quarter at an average price of $125.07 per share for a total cost of $170 million.|Capacity remaining under the existing share repurchase authorization was $3.286 billion at the end of the quarter.",
    "TV73": "The Company repurchased 3.3 million shares during the first quarter at an average price of $129.20 per share for a total cost of $421 million.|Capacity remaining under the existing share repurchase authorization was $2.911 billion at the end of the quarter.",
    "TV74": "The Company repurchased 2.6 million shares during the second quarter at an average price of $145.87 per share for a total cost of $376 million.|Capacity remaining under the existing share repurchase authorization was $2.536 billion at the end of the quarter.",
    "TV75": "The Company repurchased 2.5 million shares during the third quarter at an average price of $147.23 per share for a total cost of $375 million.|Capacity remaining under the existing share repurchase authorization was $2.161 billion at the end of the quarter.",
    "TV76": "The Company repurchased 2.9 million shares during the fourth quarter at an average price of $134.34 per share for a total cost of $376 million.|Capacity remaining under the existing share repurchase authorization was $1.786 billion at the end of the quarter.",
    "TV78": "The Company repurchased 3.8 million shares during the first quarter at an average price of $124.20 per share for a total cost of $471 million.|Capacity remaining under the existing share repurchase authorization was $1.361 billion at the end of the quarter.",
    "TV79": "The Company did not repurchase any shares during the second quarter under its share repurchase authorization.|Capacity remaining under the existing share repurchase authorization was $1.361 billion at the end of the quarter.",
    "TV80": "The Company did not repurchase any shares during the third quarter under its share repurchase authorization.|Capacity remaining under the existing share repurchase authorization was $1.361 billion at the end of the quarter.",
    "TV81": "The Company repurchased 1.4 million shares during the fourth quarter at an average price of $136.78 per share for a total of $201 million.|Capacity remaining under the existing share repurchase authorization was $1.161 billion at the end of the quarter.",
    "TV83": "The Company repurchased 2.7 million shares during the first quarter at an average price of $147.71 per share for a total of $397 million.|The Board of Directors also authorized an additional $5.0 billion of share repurchases. This amount is in addition to the $805 million that remained from previous authorizations as of March 31, 2021.",
    "TV84": "The Company repurchased 2.6 million shares during the second quarter at an average price of $157.18 per share for a total of $401 million.",
    "TV85": "The Company repurchased 3.8 million shares during the third quarter at an average price of $155.56 per share for a total of $601 million.",
}
g.SRC = SRC                                                            # gen_trv's Doc looks its files up here


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--filings", required=True)
    ap.add_argument("--facts-in", required=True, help="the committed 2008-2017 sheet")
    ap.add_argument("--out", default=os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "facts", "TRV.json"))
    a = ap.parse_args()
    old = json.load(open(a.facts_in, encoding="utf-8"))
    assert max(s["published"] for s in old["sources"].values()) < "2018-01-01" and len(old["sources"]) == 65, "--facts-in must be the 2008-2017 sheet"
    out = json.loads(json.dumps(old))
    pub = lambda sid: SRC[sid][3]
    assert [pub(s) for s in SRC] == sorted(pub(s) for s in SRC), "source ids follow publication order"
    K = {sid: Doc(a.filings, sid, "10-K") for sid in TENK}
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
        assert f.lines[s0 + 2].split(" | ")[-5:] == [str(y - i) for i in range(5)], (sid, f.lines[s0 + 2])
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
    v16 = old["history_vintages"][-1]
    assert v16["fy_label"] == "FY16"
    for sid, prev in (("TV67", None), ("TV72", "TV67"), ("TV77", "TV72"), ("TV82", "TV77")):   # a year repeated in the next 10-K: none is restated
        for k in ("eps", "bvps", "shares", "npe", "rev5"):
            was = T[prev][k] if prev else {int(yy): v * (1000 if k == "rev5" else 1) for yy, v in
                                           {"eps": v16["eps_normalized"], "rev5": v16["revenue_usd_b"], "shares": v16["diluted_shares_m"]}.get(k, {}).items()}
            for yy, v in was.items():
                assert yy not in T[sid][k] or abs(T[sid][k][yy] - v) < 1e-6, (sid, k, yy, "restated", v, T[sid][k][yy])

    act = "is a holding company principally engaged, through its subsidiaries, in providing a wide range of commercial and personal property and casualty insurance products and services to businesses, government units, associations and individuals."
    comp = "The property and casualty insurance industry is highly competitive, and we believe that it will remain highly competitive for the foreseeable future."
    sur = {y: "frequency of losses in surety generally correlates with economic cycles as the primary cause of surety loss is the inability of an insured to fulfill its contractual obligations." if y < 2020 else
           "frequency of losses in surety generally has a lagging correlation with economic cycles" for y in TENK.values()}
    outs = "We have outsourced certain technology and business process functions to third parties and may increasingly do so in the future."
    cl = {y: ("our information technology and telecommunications systems" if y < 2020 else "our systems") + " increasingly interface with and depend on third-party systems, including cloud-based" for y in TENK.values()}
    dtc = "The Company also markets its insurance products directly to consumers, largely through online channels."
    cars = "technologies such as driverless vehicles, assisted-driving or accident prevention technologies"
    skill = "underwriting, data and analytics, technology and e-commerce"
    carbon = "insureds faced with carbon management regulatory requirements may have less available capital for investment in loss prevention and safety features"   # a page number follows in the FY2020 10-K
    cat11 = "Catastrophe losses of $2.56 billion ($1.67 billion after-tax)"
    assert cat11 in v16["normalization"] and "revenues of 2012 to 2015 are on the 2016 presentation" in v16["normalization"]
    tcja = "included a net charge of $129 million to reflect the change in tax laws and tax rates enacted in the United States on December 22, 2017 as part of the Tax Cuts and Jobs Act of 2017"
    K["TV67"].quote(tcja)
    share = 129 / T["TV67"]["ni5"][2017] * 100
    assert 6 < share < 6.5
    norm17 = ("diluted EPS, GAAP (net income per diluted share), each year from the latest 10-K that reports it; the company's core income per share (operating income before 2017) also removes net realized "
              f"investment gains and losses, which recur, so it is not used (display only); FY2011 is kept at $3.36: '{cat11}' (FY2011 10-K) exceed the year's $1,426M of net income, but catastrophe losses "
              f"recur, so they are no one-off; FY2017 is kept at $7.33: its income tax expense '{tcja}' (FY2017 10-K), about {share:.0f}% of the year's $2,056M of net income; revenues of 2012 to 2015 are on the "
              "2016 presentation, $12-16M a year above the first prints")

    def reads(y, f):
        """The reading of each theme that goes live while this year's 10-K is the latest: the 10-K's own words."""
        n = lambda w: len(re.findall(w, f.flat, re.I))
        f.quote(outs), f.quote(dtc), f.quote(carbon), f.quote(cars)
        assert n("streaming") == n("decarboni") == n("electric (vehicle|car)") == n("crypto|bitcoin|blockchain") == 0 and n(r"\bcloud") and n("e-commerce") == 1, (y, "read the words again")
        r = {"CLOUD": f"the FY{y} 10-K names it only as something the company buys and depends on ('{f.quote(cl[y])}', Item 1A), and '{outs}' (Item 1A) makes it a buyer of technology, not a seller of what the theme "
                      "displaces, so out of scope",
             "ECOMMERCE": f"the FY{y} 10-K uses the word only for skills it hires for ('{f.quote(skill)}', Item 1A); '{dtc}' (Item 1) is a sales channel of its own: the company sells insurance policies, not goods "
                          "through stores, so out of scope",
             "STREAMING": f"the FY{y} 10-K does not contain the word, and the company has no television business, so out of scope",
             "ENERGY_TRANSITION": f"the FY{y} 10-K speaks of customers' costs ('{carbon}', Item 7): the company insures businesses and owns no reserves or refineries of its own to strand, so out of scope"}
        if y > 2017:
            r["EV"] = (f"the FY{y} 10-K does not name electric vehicles; of changes in cars it names '{cars}' as a possible drag on demand for its policies (Item 1A): the company insures vehicles and makes, "
                       "supplies and fuels none, so out of scope")
        if y > 2018:
            r["CRYPTO"] = (f"the FY{y} 10-K names no cryptocurrency and no blockchain, and the company insures property and casualty risks: it runs no payments network, bank or exchange, so out of scope")
        return r

    def groups(sid, y):
        """Net premiums earned by segment (note 2): the year's and the prior year's rows of the reportable segments."""
        f, t = K[sid], T[sid]
        names = ["Business Insurance", "Bond & Specialty Insurance", "Personal Insurance"]
        rows = [ln for ln in f.lines if re.fullmatch(r"Premiums \| [\d,]+ \| [\d,]+ \| [\d,]+ \| [\d,]+", ln)]
        hd = next(i for i, ln in enumerate(f.lines) if "".join(ln.split()).endswith("|" + "|".join(names + ["Total Reportable Segments"]).replace(" ", "")))   # some print no spaces
        assert 0 < f.lines.index(rows[0]) - hd < 4, (sid, "the first segment table")
        c, p = ([num(x) for x in ln.split("|")[1:]] for ln in rows[:2])
        assert sum(c[:3]) == c[3] == t["npe"][y] and sum(p[:3]) == p[3] == t["npe"][y - 1], (sid, "segment premiums")
        for ln in rows[:2]:
            f.quote(ln)
        return {"business_line": f"property and casualty insurance: {', '.join(names)}",
                "groups": [[n, round(v / 1000, 3), r1(pct(w, v)) + 0.0] for n, v, w in zip(names, c, p)], "group_rows": rows[:2],
                "groups_basis": f"FY{y % 100:02d} net premiums earned by segment (FY{y % 100:02d} growth)"}

    vs = []
    for sid, y in TENK.items():
        order = [s for s in TENK if TENK[s] <= y]
        t, f, lbl = T[sid], K[sid], f"FY{y % 100:02d}"
        years = range(max(FIRST_FY, y - 9), y + 1)
        last = lambda k, yy: next((s for s in reversed(order) if yy in T[s][k]), None)
        eps, rev, es, sh, ss = {}, {}, {}, {}, {}
        for yy in years:                                                # five years in each 10-K (shares: three); the older ones stay with the 10-K that last had them
            z, s, w = str(yy), last("eps", yy), last("shares", yy)
            eps[z], rev[z], es[z] = (T[s]["eps"][yy], round(T[s]["rev5"][yy] / 1000, 3), s) if s else (v16["eps_normalized"][z], v16["revenue_usd_b"][z], v16["eps_sources"][z])
            sh[z], ss[z] = (T[w]["shares"][yy], w) if w else (v16["diluted_shares_m"][z], v16["shares_sources"][z])
        f.quote(act), f.quote(comp), f.quote(sur[y])
        assert "cyclical" not in f.flat.lower(), (sid, "read it before DURABLE")
        why = (f"the company '{act}' (FY{y} 10-K, Item 1); '{comp}' (Item 1A); the 10-K never calls the company or its industry cyclical ('{sur[y]}' is one line of business), so DURABLE (label only)")
        v = {"published": pub(sid), "sources": list(dict.fromkeys([sid, "TV33", "TV67"])), "company": "The Travelers Companies, Inc.", "exchange": "NYSE", "business_line": "", "fy_label": lbl,
             "eps_normalized": eps, "eps_sources": es, "eps_excluded": {}, "eps_first_excluded": {}, "normalization": norm17,
             "revenue_usd_b": rev, "diluted_shares_m": sh, "shares_sources": ss, "margin_signal_name": "Pre-tax margin change",
             "prev_fy_op_margin": round(t["pre"][y] / t["rev"][y] * 100, 2),
             "prev_fy_op_margin_note": f"{lbl} income before income taxes ${t['pre'][y]:,.0f}M / total revenues ${t['rev'][y]:,.0f}M (FY{y} 10-K)",
             "prev_fy_combined_ratio": t["cr"][y], "prev_fy_sales_growth": r1(pct(t["rev"][y - 1], t["rev"][y])), "prev_fy_npe_growth": r1(pct(t["npe"][y - 1], t["npe"][y])),
             "book_value_ps": t["bvps"][y], "tax_rate": round(t["tax"][y] / t["pre"][y], 4), "tax_note": taxnote(lbl, t["tax"][y], t["pre"][y]), "pe_window_start": None,
             "fiscal_year": "years ended December 31", "kind": "DURABLE", "why": why, "theme_reads": reads(y, f),
             **groups(sid, y), "rows": ROWS[sid]}
        v["prev_fy_pretax_margin"], v["prev_fy_pretax_margin_note"] = v["prev_fy_op_margin"], v["prev_fy_op_margin_note"]
        vs.append(v)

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
        h = next(i for i in range(s0, s0 + 9) if re.search(r"(^|\| )1Q ?(\d{4})? \| 2Q", x.lines[i]))
        h += not re.search(r"1Q ?\d{4}", x.lines[h])
        yr = [int(c.strip()[-4:]) for c in x.lines[h].split("|") if re.search(r"20\d\d$", c.strip())]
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
        gg["pi"] = x.row("Impact of prior year reserve development on combined ratio|Net favorable prior year reserve development|Net \\(favorable\\) unfavorable prior year reserve development", n, c0, c0 + 8)
        gg["npw"] = x.row("Net", n, c0)                                   # the gross-to-net table
        stat = x.row("Net written premiums", n, x.index(r"^Net written premiums", c0))[1]
        assert gg["npw"][1] == stat, (sid, "written premiums")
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
        assert re.match("Core", x.lines[o0]), (sid, "the company's name for its own measure")
        for lab, k in ((r"(?:GAAP )?[Cc]ombined ratio", "cr"), ("Book value per share", "bv"), ("Net written premiums", "npw")):   # the release's highlights agree
            ln = next(z for z in rel.lines if re.match(lab + r"( \(\d\))? \|", z) and len([1 for u in z.split("|")[1:] if num(u) is not None]) >= 2)
            c = [num(z) for z in ln.split("|")[1:3]]
            # from Q2 2013 the release compares book value per share with the end of the year before (the supplement's fourth column)
            assert c == [v(k), v(k, 3 if k == "bv" else ago)], (sid, lab, c, v(k), v(k, ago))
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
             "eps_note": f"quarter EPS {us(v('eps'))} vs {us(v('eps', ago))} (diluted); core income per diluted share {us(v('op'))} vs {us(v('op', ago))}, without net realized investment gains and losses{tax17(y, q)} (display only)",
             "shares_note": f"{v('sh'):,.1f}M average diluted shares in the quarter; {v('out'):,.1f}M shares outstanding vs {v('out', ago):,.1f}M a year earlier; book value per share {us(v('bv'))} vs {us(v('bv', ago))}",
             "rows": [z[0] for z in gg.values()]}
        if q == 4:
            i, j = n - 1, n - 2
            fe, fr, fs = v("eps", i), v("rev", i), v("sh", i)
            fp, ft = v("pre", i), tx[1][i]
            lb = f"FY{y % 100:02d}"
            pmn = f"{lb} income before income taxes ${fp:,.0f}M / total revenues ${fr:,.0f}M (Q4 {y} release)"
            p["fy_actual"] = {"fy": y, "fy_label": lb, "eps_normalized": fe, "revenue_usd_b": round(fr / 1000, 3), "diluted_shares_m": fs,
                              "normalization_note": f"{lb} ${fe:.2f} diluted EPS from the Q4 {y} release (core income ${v('op', i):.2f} a share, display only){tax18(y, rel)}",
                              "op_margin": round(fp / fr * 100, 2), "op_margin_note": pmn, "pretax_margin": round(fp / fr * 100, 2), "pretax_margin_note": pmn, "combined_ratio": v("cr", i),
                              "sales_growth": r1(pct(v("rev", j), fr)), "npe_growth": r1(pct(v("npe", j), v("npe", i))), "book_value_ps": v("bv", i), "tax_rate": round(ft / fp, 4),
                              "tax_note": taxnote(lb, ft, fp), "row": tx[0]}
            nk = next(w for w in vs if w["fy_label"] == lb)
            assert (fe, round(fr / 1000, 3), fs, v("cr", i)) == (nk["eps_normalized"][str(y)], nk["revenue_usd_b"][str(y)], nk["diluted_shares_m"][str(y)], nk["prev_fy_combined_ratio"]), (y, "release against 10-K")
        prints.append(p)
    # each year-ago column against the print of a year before
    allp = old["prints"] + prints
    for p in prints:
        o = next(w for w in allp if (w["fy"], w["q"]) == (p["fy"] - 1, p["q"]))
        for k in ("revenue", "npe", "nii", "pretax", "npw"):
            assert o["raw"][f"{k}_m"] == p["raw"][f"{k}_prior_m"], (p["quarter"], k, "year-ago column", o["raw"][f"{k}_m"], p["raw"][f"{k}_prior_m"])
        for k in ("cr", "bvps"):
            assert o["raw"][k] == p["raw"][f"{k}_prior"], (p["quarter"], k, "year-ago column", o["raw"][k], p["raw"][f"{k}_prior"])

    # ── no guide: no release or 10-Q of the range gives a range for a year's earnings or revenues ──
    for sid, f in R.items():
        assert not re.search(r"\d{4} Annual Guidance|(per diluted share|earnings|revenues)[^.]{0,60} (is|are|will be) (expected|in the range)|guidance range", f.flat), (sid, "a guide")

    # ── dividends: each quarterly rate from the first filing that states it ──
    def D(sid, r, s):
        return {"published": pub(sid), "quarterly": r, "source": sid, "note": f"${r * 4:.2f} a year, ${r:.2f} a quarter ('{R[sid].quote(s)}')"}
    dividends = [D("TV68", 0.77, "The Board of Directors declared a quarterly dividend of $0.77 per share, an increase of 7%."),
                 D("TV73", 0.82, "The Board of Directors declared a quarterly dividend of $0.82 per share, an increase of 6.5%."),
                 D("TV78", 0.85, "The Board of Directors declared a regular quarterly dividend of $0.85 per share, an increase of 4%."),
                 D("TV83", 0.88, "The Board of Directors declared a regular quarterly dividend of $0.88 per share, an increase of 4%.")]
    rate = 0.72                                                          # every release's declared rate is the one in force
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
    json.dump(chk, open(os.path.join(a.filings, "checklist_trv_2018.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print(f"{a.out}: +{len(vs)} vintages, +{len(prints)} prints, +{len(dividends)} dividends, +{len(capital)} capital notes, +{len(SRC)} sources; {sum(map(len, chk.values()))} strings to verify; "
          f"{agree} quarter rows equal the 10-Qs', {hlrows} the releases' tables")


def tax17(y, q):
    """Core income also leaves out the Tax Act's charge, booked in the fourth quarter of 2017."""
    return " and, in Q4 2017, the Tax Act's charge" if q == 4 and y in (2017, 2018) else ""


def tax18(y, rel):
    return f"; GAAP, so with the quarter's Tax Act charge ('{rel.quote('Net income in the quarter included a charge of $129 million related to the passage of the Tax Cuts and Jobs Act of 2017 (TCJA).')}')" if y == 2017 else ""


def taxnote(lb, tax, pre):
    return f"{lb} income tax {'expense' if tax >= 0 else 'benefit'} ${abs(tax):,.0f}M on pre-tax ${pre:,.0f}M"


if __name__ == "__main__":
    main()
