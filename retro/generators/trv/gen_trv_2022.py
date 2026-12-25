#!/usr/bin/env python3
"""
Extend retro/facts/TRV.json with 2022-2026 (filings accepted 2022-01-01 to 2026-12-18), asserting that every earlier fact is unchanged.

    git show 5acbbc321:retro/facts/TRV.json > <sheet0821>
    python3 -I retro/generators/trv/gen_trv_2022.py --filings <dir> --facts-in <sheet0821> [--out retro/facts/TRV.json]

Downloads (retro/tools/edgar.py, a generic client name; never the owner's email):

    python3 retro/tools/edgar.py index 86312 <dir>
    python3 retro/tools/edgar.py fetch 86312 <dir> --from 2022-01-01 --to 2026-12-18 --forms 10-K 10-K/A 10-Q 10-Q/A 8-K 8-K/A

Same discipline as gen_trv.py and its three successors: every figure from its own labelled row (kept in the fact), every rate, margin and
ratio change computed here and again by the builder, every quotation asserted in its own filing and written to
<dir>/checklist_trv_2022.json for retro/tools/verbatim.py. No filing accepted after 2026-12-18 is opened.

Rules (retro/README.md, "TRV 2022-2026"; decided before any 2022-2026 model was built or scored):
  - EPS as before: GAAP diluted EPS, each year from the latest 10-K that reports it. From FY2021 the 10-K has no selected financial data
    (Item 6 is reserved), so it supplies the three years of its statement of income and the older years keep the 10-K that last had them.
    No 10-K of the range restates a year's EPS or revenues;
  - book value per share at year-end is no longer in the 10-K: it is the Q4 release's supplement's, checked against the 10-K's equity;
  - FY2023 is kept at GAAP: its one-time tax benefit of $211 million is about 7% of the year's net income; FY2017 as before. FY2011 leaves
    the ten years with the FY2021 10-K, and the sentence on it leaves 'normalization';
  - no filing of the range guides a year's earnings or revenues. The preliminary fourth quarter of the 8-K of 2023-01-17 and the wildfire
    estimate of the 8-K of 2025-02-11 add nothing: items before their print, as in every earlier range;
  - deals (text only): Corvus (bought: Q4 2023 release; closed: FY2023 10-K) and the sale of most of the Canadian business (agreed: 8-K of
    2025-05-27, accepted after the close, so dated 2025-05-28; closed: FY2025 10-K). Rule T, the signals and the thresholds are unchanged;
  - GENAI (live from 2022-11-30) and GLP1 (2023-08-08) are read in 'theme_reads'. DURABLE: no 10-K of the range says cyclical.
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
    "TV86": REL("0000086312-22-000004", "2022-01-20", "06:59", "Q4 2021", ", full-year 2021 and the repurchases"),
    "TV87": KS("0000086312-22-000013", "2022-02-17", "06:48", 2021, "2019-2021 EPS, revenue and diluted shares, the business and its segments"),
    "TV88": REL("0000086312-22-000027", "2022-04-19", "06:59", "Q1 2022", ", the $0.93 dividend and the repurchases"),
    "TV89": REL("0000086312-22-000053", "2022-07-21", "06:59", "Q2 2022", " and the repurchases"),
    "TV90": REL("0000086312-22-000064", "2022-10-19", "06:59", "Q3 2022", " and the repurchases"),
    "TV91": REL("0000086312-23-000005", "2023-01-24", "07:00", "Q4 2022", ", full-year 2022 and the repurchases"),
    "TV92": KS("0000086312-23-000011", "2023-02-16", "06:49", 2022, "2020-2022 EPS, revenue and diluted shares, the business and its segments"),
    "TV93": REL("0000086312-23-000036", "2023-04-19", "06:58", "Q1 2023", ", the $1.00 dividend and the repurchases"),
    "TV94": REL("0000086312-23-000052", "2023-07-20", "06:58", "Q2 2023", " and the repurchases"),
    "TV95": REL("0000086312-23-000062", "2023-10-18", "06:58", "Q3 2023", " and the repurchases"),
    "TV96": REL("0000086312-24-000004", "2024-01-19", "06:59", "Q4 2023", ", full-year 2023, the Corvus acquisition and the repurchases"),
    "TV97": KS("0000086312-24-000012", "2024-02-15", "06:57", 2023, "2021-2023 EPS, revenue and diluted shares, the business and its segments, the Corvus acquisition closed"),
    "TV98": REL("0000086312-24-000031", "2024-04-17", "07:01", "Q1 2024", ", the $1.05 dividend and the repurchases"),
    "TV99": REL("0000086312-24-000050", "2024-07-19", "06:59", "Q2 2024", " and the repurchases"),
    "TV100": REL("0000086312-24-000058", "2024-10-17", "06:59", "Q3 2024", " and the repurchases"),
    "TV101": REL("0000086312-25-000004", "2025-01-22", "06:59", "Q4 2024", ", full-year 2024 and the repurchases"),
    "TV102": KS("0000086312-25-000012", "2025-02-13", "06:48", 2024, "2022-2024 EPS, revenue and diluted shares, the business and its segments"),
    "TV103": REL("0000086312-25-000028", "2025-04-16", "06:58", "Q1 2025", ", the $1.10 dividend and the repurchases"),
    "TV104": (86312, "0001104659-25-053000", "eightk", "2025-05-28", "accepted 2025-05-27 16:23 ET (after the close), so dated the next trading day", "Travelers 8-K on the sale of its Canadian business (exhibit 99.1)", "the agreed sale of most of the Canadian business"),
    "TV105": REL("0000086312-25-000046", "2025-07-17", "06:58", "Q2 2025", " and the repurchases"),
    "TV106": REL("0000086312-25-000068", "2025-10-16", "06:58", "Q3 2025", " and the repurchases"),
    "TV107": REL("0000086312-26-000008", "2026-01-21", "06:58", "Q4 2025", ", full-year 2025 and the repurchases"),
    "TV108": KS("0000086312-26-000065", "2026-02-12", "06:51", 2025, "2023-2025 EPS, revenue and diluted shares, the business and its segments, the sale of the Canadian business closed"),
    "TV109": REL("0000086312-26-000110", "2026-04-16", "06:58", "Q1 2026", ", the $1.25 dividend and the repurchases"),
    "TV110": REL("0000086312-26-000143", "2026-07-17", "06:58", "Q2 2026", " and the repurchases"),
    "TV111": REL("0000086312-26-000180", "2026-10-16", "06:58", "Q3 2026", " and the repurchases"),
}
# source -> (year, quarter, the 10-Q whose statement of income must agree), next print
_N = {1: "Q2 {} earnings (late July)", 2: "Q3 {} earnings (late October)", 3: "Q4 {} earnings (late January)", 4: "Q1 {} earnings (late April)"}
RELEASES = [(s, y, q, t, _N[q].format(y + (q == 4))) for s, y, q, t in (
    ("TV86", 2021, 4, None), ("TV88", 2022, 1, "0000086312-22-000029"), ("TV89", 2022, 2, "0000086312-22-000055"),
    ("TV90", 2022, 3, "0000086312-22-000065"), ("TV91", 2022, 4, None), ("TV93", 2023, 1, "0000086312-23-000037"),
    ("TV94", 2023, 2, "0000086312-23-000053"), ("TV95", 2023, 3, "0000086312-23-000063"), ("TV96", 2023, 4, None),
    ("TV98", 2024, 1, "0000086312-24-000032"), ("TV99", 2024, 2, "0000086312-24-000051"), ("TV100", 2024, 3, "0000086312-24-000059"),
    ("TV101", 2024, 4, None), ("TV103", 2025, 1, "0000086312-25-000029"), ("TV105", 2025, 2, "0000086312-25-000047"),
    ("TV106", 2025, 3, "0000086312-25-000069"), ("TV107", 2025, 4, None), ("TV109", 2026, 1, "0000086312-26-000111"),
    ("TV110", 2026, 2, "0000086312-26-000145"), ("TV111", 2026, 3, "0000086312-26-000181"))]
TENK = {"TV87": 2021, "TV92": 2022, "TV97": 2023, "TV102": 2024, "TV108": 2025}
FIRST_FY = 2005
# the repurchases, in each release's own words
BUYBACKS = {
    "TV86": "The Company repurchased 5.1 million shares during the fourth quarter at an average price of $156.26 per share for a total of $801 million.|At December 31, 2021, the Company had $4.005 billion of capacity remaining under its share repurchase authorization approved by the Board of Directors.",
    "TV88": "The Company repurchased 3.3 million shares during the first quarter at an average price of $172.07 per share for a total of $559 million.|At March 31, 2022, the Company had $3.505 billion of capacity remaining under its share repurchase authorization approved by the Board of Directors.",
    "TV89": "The Company repurchased 2.9 million shares during the second quarter at an average price of $172.57 per share for a total of $500 million.|At June 30, 2022, the Company had $3.005 billion of capacity remaining under its share repurchase authorization approved by the Board of Directors.",
    "TV90": "The Company repurchased 3.1 million shares during the third quarter at an average price of $163.63 per share for a total of $501 million.|At September 30, 2022, the Company had $2.505 billion of capacity remaining under its share repurchase authorization approved by the Board of Directors.",
    "TV91": "The Company repurchased 2.7 million shares during the fourth quarter at an average price of $184.20 per share for a total of $501 million.|At December 31, 2022, the Company had $2.005 billion of capacity remaining under its share repurchase authorization approved by the Board of Directors.",
    "TV93": "The Company repurchased 2.5 million shares during the first quarter at an average price of $183.33 per share for a total cost of $462 million.|The Board of Directors also authorized an additional $5.0 billion of share repurchases. This amount is in addition to the $1.605 billion that remained from previous authorizations as of March 31, 2023.",
    "TV94": "The Company repurchased 2.2 million shares during the second quarter at an average price of $180.13 per share for a total cost of $400 million.|At June 30, 2023, the Company had $6.205 billion of capacity remaining under its share repurchase authorizations approved by the Board of Directors.",
    "TV95": "The Company repurchased 0.6 million shares during the third quarter at an average price of $164.50 per share for a total cost of $101 million.|At September 30, 2023, the Company had $6.105 billion of capacity remaining under its share repurchase authorizations approved by the Board of Directors.",
    "TV96": "The Company repurchased 0.4 million shares during the fourth quarter at an average price of $184.78 per share for a total cost of $66 million.|At December 31, 2023, the Company had $6.040 billion of capacity remaining under its share repurchase authorizations approved by the Board of Directors.",
    "TV98": "The Company repurchased 1.2 million common shares in the open market during the first quarter under its share repurchase authorizations for a total cost of $250 million. The average cost per share repurchased was $217.31.",
    "TV99": "The Company repurchased 1.2 million shares during the second quarter at an average price of $211.24 per share for a total cost of $253 million.|At June 30, 2024, the Company had $5.540 billion of capacity remaining under its share repurchase authorizations approved by the Board of Directors.",
    "TV100": "The Company repurchased 1.1 million shares during the third quarter at an average price of $222.64 per share for a total cost of $253 million.|At September 30, 2024, the Company had $5.290 billion of capacity remaining under its share repurchase authorizations approved by the Board of Directors.",
    "TV101": "The Company repurchased 1.0 million shares during the fourth quarter at an average price of $255.41 per share for a total cost of $252 million.|At December 31, 2024, the Company had $5.040 billion of capacity remaining under its share repurchase authorizations approved by the Board of Directors.",
    "TV103": "The Company repurchased 1.4 million shares during the first quarter at an average price of $252.68 per share for a total cost of $358 million.|At March 31, 2025, the Company had $4.790 billion of capacity remaining under its share repurchase authorizations approved by the Board of Directors.",
    "TV105": "The Company repurchased 2.1 million shares during the second quarter at an average price of $270.27 per share for a total cost of $557 million.|At June 30, 2025, the Company had $4.290 billion of capacity remaining under its share repurchase authorizations approved by the Board of Directors.",
    "TV106": "The Company repurchased 2.3 million shares during the third quarter at an average price of $271.73 per share for a total cost of $628 million.|At September 30, 2025, the Company had $3.665 billion of capacity remaining under its share repurchase authorizations approved by the Board of Directors.",
    "TV107": "The Company repurchased 5.8 million shares during the fourth quarter at an average price of $285.04 per share for a total cost of $1.653 billion.|The Board of Directors also authorized an additional $5.0 billion of share repurchases. This amount is in addition to the $2.015 billion that remained from previous authorizations as of December 31, 2025.",
    "TV109": "The Company repurchased 6.0 million shares in the open market during the first quarter under its share repurchase authorizations at an average price of $300.30 per share for a total cost of $1.800 billion.",
    "TV110": "The Company repurchased 4.3 million shares of its common stock during the second quarter at an average price of $304.06 per share for a total cost of $1.311 billion.|At June 30, 2026, the Company had $3.915 billion of capacity remaining under its share repurchase authorizations approved by the Board of Directors.",
    "TV111": "The Company repurchased 4.0 million shares of its common stock during the third quarter at an average price of $376.00 per share for a total cost of $1.508 billion.|At September 30, 2026, the Company had $2.415 billion of capacity remaining under its share repurchase authorizations approved by the Board of Directors.",
}
g.SRC = SRC                                                            # gen_trv's Doc looks its files up here


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--filings", required=True)
    ap.add_argument("--facts-in", required=True, help="the committed 2008-2021 sheet")
    ap.add_argument("--out", default=os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "facts", "TRV.json"))
    a = ap.parse_args()
    old = json.load(open(a.facts_in, encoding="utf-8"))
    assert max(s["published"] for s in old["sources"].values()) < "2022-01-01" and len(old["sources"]) == 85, "--facts-in must be the 2008-2021 sheet"
    out = json.loads(json.dumps(old))
    pub = lambda sid: SRC[sid][3]
    assert [pub(s) for s in SRC] == sorted(pub(s) for s in SRC), "source ids follow publication order"
    K = {sid: Doc(a.filings, sid, "10-K") for sid in TENK}
    R = {r[0]: Doc(a.filings, r[0], "EX-99.1") for r in RELEASES}
    X = {r[0]: Doc(a.filings, r[0], "EX-99.2") for r in RELEASES}
    out["sources"].update({sid: {"published": s[3], "filed": s[4], "title": s[5],
                                 "url": f"https://www.sec.gov/Archives/edgar/data/{s[0]}/{s[1].replace('-', '')}/{s[1]}.txt", "supports": s[6]} for sid, s in SRC.items()})

    # ── the 10-Ks: statement of income, combined ratio, EPS and diluted shares (three years; Item 6 is reserved) ──
    T, ROWS = {}, {}

    def put(sid, key, y, got):
        T.setdefault(sid, {})[key] = {y - i: v for i, v in enumerate(got[1])}
        ROWS.setdefault(sid, []).append(got[0])

    STMT = (("npe", "Premiums"), ("nii", "Net investment income"), ("rev", "Total revenues"), ("pre", "Income before income taxes"), ("cr", "(GAAP )?[Cc]ombined ratio"),
            ("tax", r"Income tax expense( \(benefit\))?"))
    SHARES = r"Diluted \| \d{3}\.\d \| \d{3}\.\d \| \d{3}\.\d"
    for sid, y in TENK.items():
        f = K[sid]
        s0 = f.index(r"^Item 6\. RESERVED", 400)
        for key, lab in STMT:                                           # Item 7's consolidated overview, then the statement itself
            put(sid, key, y, f.row(lab, 3, s0))
        i8 = f.index(r"^(CONSOLIDATED STATEMENT OF INCOME|.*Consolidated Statement of Income)", s0 + 600)
        assert f.row("Total revenues", 3, i8)[1] == list(T[sid]["rev"].values()) and f.row("Premiums", 3, i8)[1] == list(T[sid]["npe"].values()), (sid, "the overview against the statement")
        T[sid]["rev5"] = dict(T[sid]["rev"])
        put(sid, "ni5", y, f.row("Net income", 3, s0))
        put(sid, "eps", y, f.row("Diluted", 3, f.index(r"^Net income per share", s0)))
        put(sid, "shares", y, f.row("Diluted", 3, next(i for i, x in enumerate(f.lines) if re.fullmatch(SHARES, x))))
        q4 = next(r[0] for r in RELEASES if (r[1], r[2]) == (y, 4))     # book value per share: the Q4 release's supplement, against the 10-K's equity
        x4 = X[q4]
        f4 = x4.index(r"^(The Travelers Companies, Inc\. ?)?Financial Highlights( \(\$|$)")
        bv, out4 = (x4.row(lab, 10, f4)[1][-1] for lab in ("Book value per share, at period end", "Common shares outstanding at period end"))
        T[sid]["bvps"], T[sid]["bvps_source"] = {y: bv}, q4
        eq = f.row("Total shareholders’ equity", 2, i8)
        assert abs(eq[1][0] / out4 - bv) < 0.12, (sid, "book value per share against equity over shares", eq[1][0] / out4, bv)
        assert abs(T[sid]["ni5"][y] / T[sid]["shares"][y] - T[sid]["eps"][y]) < 0.01 * T[sid]["eps"][y], (sid, "EPS against net income over shares (participating securities take under 1%)")
        assert T[sid]["pre"][y] - T[sid]["tax"][y] == T[sid]["ni5"][y], (sid, "pre-tax less tax")
    v20 = old["history_vintages"][-1]
    assert v20["fy_label"] == "FY20"
    prev = None
    for sid in TENK:                                                    # a year repeated in the next 10-K: none is restated
        for k in ("eps", "shares", "npe", "rev5"):
            was = T[prev][k] if prev else {int(yy): v * (1000 if k == "rev5" else 1) for yy, v in
                                           {"eps": v20["eps_normalized"], "rev5": v20["revenue_usd_b"], "shares": v20["diluted_shares_m"]}.get(k, {}).items()}
            for yy, v in was.items():
                assert yy not in T[sid][k] or abs(T[sid][k][yy] - v) < 1e-6, (sid, k, yy, "restated", v, T[sid][k][yy])
        prev = sid

    act = "is a holding company principally engaged, through its subsidiaries, in providing a wide range of commercial and personal property and casualty insurance products and services to businesses, government units, associations and individuals."
    comp = "The property and casualty insurance industry is highly competitive, and we believe that it will remain highly competitive for the foreseeable future."
    sur = "frequency of losses in surety generally has a lagging correlation with economic cycles"
    outs = "We have outsourced certain technology and business process functions to third parties and may increasingly do so in the future."
    cl = "our systems increasingly interface with and depend on third-party systems, including cloud-based"
    dtc = {y: "Personal Insurance also markets and distributes its products directly to consumers, largely through " + ("digital marketing" if y < 2024 else "direct mail and digital marketing") for y in TENK.values()}
    cars = "technologies such as driverless vehicles, assisted-driving or accident prevention technologies"
    skill = "underwriting, data and analytics, technology and e-commerce"
    carbon = "insureds faced with carbon management regulatory requirements may have less available capital for investment in loss prevention and safety features"
    aiq = "we are unable to deploy, in a cost effective and competitive manner, technology such as artificial intelligence and machine learning"
    med = {y: "consists of medical costs" for y in TENK.values()}
    tcja = "included a net charge of $129 million to reflect the change in tax laws and tax rates enacted in the United States on December 22, 2017 as part of the Tax Cuts and Jobs Act of 2017"
    was17 = v20["normalization"]
    assert tcja in was17 and "about 6% of the year's $2,056M of net income" in was17
    tax23 = "a one-time tax benefit of $211 million in the first quarter of 2023 due to the expiration of the statute of limitations with respect to a tax item"
    k23 = next(s for s in TENK if TENK[s] == 2023)
    K[k23].quote(tax23)
    share23 = 211 / T[k23]["ni5"][2023] * 100
    assert 7 < share23 < 7.1
    first = {yy: next(v["revenue_usd_b"][str(yy)] for v in old["history_vintages"] if str(yy) in v["revenue_usd_b"]) for yy in range(2012, 2016)}

    def normal(y):
        """The notes on the history's years, each only while its year is among the vintage's ten."""
        t = ("diluted EPS, GAAP (net income per diluted share), each year from the latest 10-K that reports it; the company's core income per share (operating income before 2017) also removes net realized "
             f"investment gains and losses, which recur, so it is not used (display only); FY2017 is kept at $7.33: its income tax expense '{tcja}' (FY2017 10-K), about 6% of the year's $2,056M of net income")
        if y >= 2023:
            t += f"; FY2023 is kept at $12.79: '{tax23}' (FY2023 10-K) is about {share23:.0f}% of the year's $2,991M of net income"
        old_ = [yy for yy in range(2012, 2016) if yy >= y - 9]
        if old_:
            up = sorted(round((v20["revenue_usd_b"][str(yy)] - first[yy]) * 1000) for yy in old_)
            t += (f"; revenues of {old_[0]}{f' to {old_[-1]}' if len(old_) > 1 else ''} are on the 2016 presentation, $" + (f"{up[0]}-{up[-1]}M a year" if up[0] < up[-1] else f"{up[0]}M") + " above the first prints")
        return t

    def reads(y, f):
        """The reading of each theme that goes live while this year's 10-K is the latest: the 10-K's own words."""
        n = lambda w: len(re.findall(w, f.flat, re.I))
        f.quote(outs), f.quote(dtc[y]), f.quote(carbon), f.quote(cars), f.quote(cl), f.quote(aiq)
        assert n("streaming") == n("decarboni") == n("electric (vehicle|car)") == n("crypto|bitcoin|blockchain") == n(r"GLP-?1|obesity|semaglutide|weight.loss") == 0 and n(r"\bcloud"), (y, "read the words again")
        assert n("e-commerce") == (1 if y < 2023 else 0) and n("generative") == (1 if y == 2024 else 0), (y, "read the words again")
        plat = "vulnerabilities shared by a large number of policyholders, such as cloud-based software platforms"
        assert (plat in f.flat) == (y > 2021), (y, "the policyholders' cloud platforms")
        shared = f" and as a risk its policyholders share ('{f.quote(plat)}', Item 1A)" if y > 2021 else ""
        word = f"uses the word only for skills it hires for ('{f.quote(skill)}', Item 1A)" if y < 2023 else "does not contain the word"
        behind = "including artificial intelligence, it will harm our ability to compete, decrease the value of our products to customers, and materially and adversely affect our business"
        assert (g.norm(behind) in f.flat) == (y == 2025), (y, "the words on falling behind")
        pace = f", and says that if it does not keep pace with changes in its industry, '{f.quote(behind)}' (Item 1A)" if y == 2025 else ""
        r = {"CLOUD": f"the FY{y} 10-K names it only as something the company buys and depends on ('{cl}', Item 1A){shared}, and '{outs}' (Item 1A) makes it a buyer of technology, "
                      "not a seller of what the theme displaces, so out of scope",
             "ECOMMERCE": f"the FY{y} 10-K {word}; '{dtc[y]}' (Item 1) is a sales channel of its own: the company sells insurance policies, not goods through stores, so out of scope",
             "STREAMING": f"the FY{y} 10-K does not contain the word, and the company has no television business, so out of scope",
             "ENERGY_TRANSITION": f"the FY{y} 10-K speaks of customers' costs ('{carbon}', Item 7): the company insures businesses and owns no reserves or refineries of its own to strand, so out of scope",
             "EV": f"the FY{y} 10-K does not name electric vehicles; of changes in cars it names '{cars}' as a possible drag on demand for its policies (Item 1A): the company insures vehicles and makes, "
                   "supplies and fuels none, so out of scope",
             "CRYPTO": f"the FY{y} 10-K names no cryptocurrency and no blockchain, and the company insures property and casualty risks: it runs no payments network, bank or exchange, so out of scope",
             "GENAI": f"the FY{y} 10-K names artificial intelligence as a tool of its own work and of its competitors' (its position could suffer 'if {aiq}', Item 1A)"
                      + (", and generative AI only among new sources of liability claims" if y == 2024 else pace if y == 2025 else "") + ": what it sells is the cover of property and casualty risks, not software, services by the hour or information that such "
                      "models replace, so out of scope"}
        it = [f.flat.index(g.norm(z)) for z in ("Item 1A. RISK FACTORS", "Item 1B. UNRESOLVED STAFF COMMENTS", "Item 7. MANAGEMENT’S DISCUSSION", "ITEM 8. FINANCIAL STATEMENTS")]
        for z in (outs, cl, cars, aiq, *([skill] if y < 2023 else []), *([plat] if y > 2021 else [])):
            assert it[0] < f.flat.index(g.norm(z)) < it[1], (y, z, "not in Item 1A")
        assert f.flat.index(g.norm(dtc[y])) < it[0] and it[2] < f.flat.index(g.norm(carbon)) < it[3], (y, "Item 1 or Item 7")
        if y > 2021:
            f.quote(med[y])
            r["GLP1"] = (f"the FY{y} 10-K names no such drug; medicine enters it as a cost of claims (a large part of claims costs '{med[y]}', Item 1A): the company sells no food, drinks or devices, so out of scope")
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
        for yy in years:                                                # three years in each 10-K; the older ones stay with the 10-K that last had them
            z, s, w = str(yy), last("eps", yy), last("shares", yy)
            eps[z], rev[z], es[z] = (T[s]["eps"][yy], round(T[s]["rev5"][yy] / 1000, 3), s) if s else (v20["eps_normalized"][z], v20["revenue_usd_b"][z], v20["eps_sources"][z])
            sh[z], ss[z] = (T[w]["shares"][yy], w) if w else (v20["diluted_shares_m"][z], v20["shares_sources"][z])
        f.quote(act), f.quote(comp), f.quote(sur)
        assert "cyclical" not in f.flat.lower(), (sid, "read it before DURABLE")
        why = (f"the company '{act}' (FY{y} 10-K, Item 1); '{comp}' (Item 1A); the 10-K never calls the company or its industry cyclical ('{sur}' is one line of business), so DURABLE (label only)")
        v = {"published": pub(sid), "sources": list(dict.fromkeys([sid, t["bvps_source"], "TV67"] + ([k23] if y >= 2023 else []))), "company": "The Travelers Companies, Inc.", "exchange": "NYSE", "business_line": "", "fy_label": lbl,
             "eps_normalized": eps, "eps_sources": es, "eps_excluded": {}, "eps_first_excluded": {}, "normalization": normal(y),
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
    prints, agree, hlrows, npw_differ = [], 0, 0, []
    us = lambda z: f"${z:,.2f}" if z >= 0 else f"$({-z:,.2f})"
    mm = lambda z: f"${z:,.0f}M" if z >= 0 else f"$({-z:,.0f})M"
    pt = lambda z: f"{z:+.1f}"
    for sid, y, q, tenq, nxt in RELEASES:
        x, rel = X[sid], R[sid]
        n = (4 + q) + (0 if q == 1 else 2)
        now, ago, before = 3 + q, q - 1, 2 + q                           # column indices
        s0 = x.index(r"^(The Travelers Companies, Inc\. ?)?Statement of Income( \(Loss\))? - Consolidated")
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
        # display only: the release's own figure is the gross-to-net table's (asserted below); the statutory page can print a slightly different one
        assert all(abs(u / w - 1) < 0.0025 for u, w in zip(gg["npw"][1], stat)), (sid, "written premiums")
        npw_differ += [f"Q{q} {y}"] * (gg["npw"][1][now] != stat[now])
        f0 = x.index(r"^(The Travelers Companies, Inc\. ?)?Financial Highlights( \(\$|$)")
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
             "eps_note": f"quarter EPS {us(v('eps'))} vs {us(v('eps', ago))} (diluted); core income per diluted share {us(v('op'))} vs {us(v('op', ago))}, without net realized investment gains and losses (display only)",
             "shares_note": f"{v('sh'):,.1f}M average diluted shares in the quarter; {v('out'):,.1f}M shares outstanding vs {v('out', ago):,.1f}M a year earlier; book value per share {us(v('bv'))} vs {us(v('bv', ago))}",
             "rows": [z[0] for z in gg.values()]}
        if q == 4:
            i, j = n - 1, n - 2
            fe, fr, fs = v("eps", i), v("rev", i), v("sh", i)
            fp, ft = v("pre", i), tx[1][i]
            lb = f"FY{y % 100:02d}"
            pmn = f"{lb} income before income taxes ${fp:,.0f}M / total revenues ${fr:,.0f}M (Q4 {y} release)"
            p["fy_actual"] = {"fy": y, "fy_label": lb, "eps_normalized": fe, "revenue_usd_b": round(fr / 1000, 3), "diluted_shares_m": fs,
                              "normalization_note": f"{lb} ${fe:.2f} diluted EPS from the Q4 {y} release (core income ${v('op', i):.2f} a share, display only){tax23n(y, rel)}",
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
    dividends = [D("TV88", 0.93, "The Board of Directors declared a 6% increase in the regular quarterly dividend to $0.93 per share."),
                 D("TV93", 1.00, "The Board of Directors declared an 8% increase in the regular quarterly dividend to $1.00 per share."),
                 D("TV98", 1.05, "The Board of Directors declared a 5% increase in the regular quarterly dividend to $1.05 per share."),
                 D("TV103", 1.10, "The Board of Directors declared a 5% increase in the regular quarterly dividend to $1.10 per share."),
                 D("TV109", 1.25, "The Board of Directors declared a 14% increase in the regular quarterly dividend to $1.25 per share.")]
    rate = 0.88                                                          # every release's declared rate is the one in force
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
    C8 = Doc(a.filings, "TV104", "8-K")
    for sid, doc, lab, z in (("TV96", R["TV96"], "Q4 2023 release", "we added to our expert cyber capabilities with the strategic acquisition of Corvus"),
                             ("TV97", K["TV97"], "FY2023 10-K", "On November 3, 2023, the Company announced an agreement to acquire Corvus Insurance Holdings, Inc. (Corvus), a cyber insurance managing general underwriter. On January 2, 2024, the Company completed its acquisition of all issued and outstanding shares of Corvus for consideration transferred of approximately $426 million."),
                             ("TV104", C8, "sale; 8-K of 2025-05-27", "it has entered into a definitive agreement to sell its Canadian personal insurance business and the majority of its Canadian commercial insurance business to Definity Financial Corporation, for approximately US$2.4 billion. The Company will retain its surety business in Canada. The transaction is expected to close in the first quarter of 2026"),
                             ("TV108", K["TV108"], "sale; FY2025 10-K", "On May 27, 2025, the Company entered into an agreement to sell its Canadian personal insurance business and the majority of its Canadian commercial insurance business to Definity Financial Corporation for approximately US$2.4 billion.|The Company retained its surety business in Canada. The sale closed on January 2, 2026.")):
        capital.append({"published": pub(sid), "source": sid, "kind": "deal", "text": f"deal ({lab}): " + "; ".join(f"'{doc.quote(w)}'" for w in z.split("|"))})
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
    json.dump(chk, open(os.path.join(a.filings, "checklist_trv_2022.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print(f"{a.out}: +{len(vs)} vintages, +{len(prints)} prints, +{len(dividends)} dividends, +{len(capital)} capital notes, +{len(SRC)} sources; {sum(map(len, chk.values()))} strings to verify; "
          f"{agree} quarter rows equal the 10-Qs', {hlrows} the releases' tables; statutory written premiums differ in {', '.join(npw_differ)}")


def tax23n(y, rel):
    return f"; GAAP, so with the first quarter's tax benefit ('{rel.quote('a one-time tax benefit of $211 million due to the expiration of the statute of limitations with respect to a tax item')}')" if y == 2023 else ""


def taxnote(lb, tax, pre):
    return f"{lb} income tax {'expense' if tax >= 0 else 'benefit'} ${abs(tax):,.0f}M on pre-tax ${pre:,.0f}M"


if __name__ == "__main__":
    main()
