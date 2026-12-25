#!/usr/bin/env python3
"""
Extend retro/facts/TRV.json with 2010-2013 (filings accepted 2010-01-01 to 2013-12-31), asserting that every earlier fact is unchanged.

    git show ad04938c2:retro/facts/TRV.json > <sheet0809>             # or gen_trv.py --out <sheet0809>
    python3 -I retro/generators/trv/gen_trv_2010.py --filings <dir> --facts-in <sheet0809> [--out retro/facts/TRV.json]

Downloads (retro/tools/edgar.py, a generic client name; never the owner's email):

    python3 retro/tools/edgar.py index 86312 <dir>
    python3 retro/tools/edgar.py fetch 86312 <dir> --from 2010-01-01 --to 2013-12-31 --forms 10-K 10-K/A 10-Q 8-K 8-K/A

Same discipline as gen_trv.py, whose document reader it uses: every figure from its own labelled row (kept in the fact), every rate, margin
and ratio change computed here and again by the builder, every quotation asserted in its own filing and written to
<dir>/checklist_trv_2010.json for retro/tools/verbatim.py. No filing accepted after 2013-12-31 is opened.

Rules (retro/README.md, "TRV 2010-2013"; decided before any 2010-2013 model was built or scored):
  - EPS as before: GAAP diluted EPS from continuing operations, each year from the latest 10-K that reports it. The FY2009 10-K restates
    2005-2008 for the participating-securities guidance ($2.93, $5.89, $6.85, $4.81); the releases before it move no earlier year. From the
    FY2010 10-K on there is no discontinued operation in the table, so its line is net income per diluted share;
  - FY2011 ($3.36) is kept at GAAP: its catastrophe losses exceed the year's net income but recur every year, so they are no one-off (the
    section's FY2005 rule);
  - the guides of 2010 are on operating income per share: display only. No release from January 2011 on guides a year's earnings;
  - rule T, the signals and the thresholds are unchanged;
  - share repurchases and agreed or closed deals are text ('capital'): no number of them enters a rule;
  - CYCLICAL where the 10-K calls the property and casualty industry cyclical (FY2009 and FY2010: the CB and PGR reading), DURABLE where the
    word is absent (FY2011 and FY2012). The label only.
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
    "TV20": REL("0001104659-10-002823", "2010-01-26", "07:42", "Q4 2009", ", full-year 2009, the 2010 guidance and the repurchases"),
    "TV21": KS("0001047469-10-000972", "2010-02-18", "06:26", 2009, "2005-2009 EPS and revenue, 2007-2009 diluted shares, the business and its segments"),
    "TV22": REL("0001104659-10-021359", "2010-04-23", "07:03", "Q1 2010", ", the 2010 guidance, the $0.36 dividend and the repurchases"),
    "TV23": REL("0001104659-10-038984", "2010-07-22", "06:41", "Q2 2010", ", the 2010 guidance and the repurchases"),
    "TV24": REL("0001104659-10-053026", "2010-10-21", "06:25", "Q3 2010", ", the 2010 guidance and the repurchases"),
    "TV25": (86312, "0001104659-10-056819", "eightk", "2010-11-08", "accepted 2010-11-08 14:08 ET, during the session", "Travelers 8-K of 2010-11-08 (Item 8.01)", "the agreement to buy 43 percent of J. Malucelli"),
    "TV26": REL("0001104659-11-002747", "2011-01-25", "06:39", "Q4 2010", ", full-year 2010 and the repurchase authorization"),
    "TV27": KS("0001047469-11-001001", "2011-02-17", "06:47", 2010, "2006-2010 EPS and revenue, 2008-2010 diluted shares, the business and its segments"),
    "TV28": REL("0001104659-11-021489", "2011-04-21", "06:39", "Q1 2011", ", the $0.41 dividend and the repurchases"),
    "TV29": REL("0001104659-11-040029", "2011-07-21", "06:41", "Q2 2011", " and the repurchases"),
    "TV30": (86312, "0001104659-11-040031", "tenq", "2011-07-21", BO("2011-07-21", "06:50"), "Travelers Q2 2011 10-Q", "the closing of the J. Malucelli investment"),
    "TV31": REL("0001104659-11-056650", "2011-10-19", "07:05", "Q3 2011", " and the repurchases"),
    "TV32": REL("0001104659-12-003494", "2012-01-24", "07:06", "Q4 2011", ", full-year 2011 and the repurchases"),
    "TV33": KS("0001047469-12-001096", "2012-02-16", "06:20", 2011, "2007-2011 EPS and revenue, 2009-2011 diluted shares, the business and its segments"),
    "TV34": REL("0001104659-12-026314", "2012-04-19", "07:13", "Q1 2012", ", the $0.46 dividend and the repurchases"),
    "TV35": REL("0001104659-12-049704", "2012-07-19", "07:05", "Q2 2012", " and the repurchases"),
    "TV36": REL("0001104659-12-069749", "2012-10-18", "07:03", "Q3 2012", " and the repurchases"),
    "TV37": REL("0001104659-13-003557", "2013-01-22", "07:03", "Q4 2012", ", full-year 2012 and the repurchases"),
    "TV38": KS("0001047469-13-001211", "2013-02-19", "07:08", 2012, "2008-2012 EPS and revenue, 2010-2012 diluted shares, the business and its segments"),
    "TV39": REL("0001104659-13-031451", "2013-04-23", "07:02", "Q1 2013", ", the $0.50 dividend and the repurchases"),
    "TV40": (86312, "0001104659-13-047932", "eightk", "2013-06-10", BO("2013-06-10", "09:11"), "Travelers 8-K of 2013-06-10 (Item 8.01)", "the agreement to buy The Dominion of Canada General Insurance Company"),
    "TV41": REL("0001104659-13-055743", "2013-07-23", "07:01", "Q2 2013", " and the repurchases"),
    "TV42": REL("0001104659-13-076857", "2013-10-22", "07:01", "Q3 2013", " and the repurchase authorization"),
}
# source -> (year, quarter, the 10-Q whose statement of income must agree), next print
_N = {1: "Q2 {} earnings (late July)", 2: "Q3 {} earnings (late October)", 3: "Q4 {} earnings (late January)", 4: "Q1 {} earnings (late April)"}
RELEASES = [(s, y, q, t, _N[q].format(y + (q == 4))) for s, y, q, t in (
    ("TV20", 2009, 4, None), ("TV22", 2010, 1, "0001104659-10-021504"), ("TV23", 2010, 2, "0001104659-10-038985"), ("TV24", 2010, 3, "0001104659-10-053028"),
    ("TV26", 2010, 4, None), ("TV28", 2011, 1, "0001104659-11-021496"), ("TV29", 2011, 2, "0001104659-11-040031"), ("TV31", 2011, 3, "0001104659-11-056652"),
    ("TV32", 2011, 4, None), ("TV34", 2012, 1, "0001104659-12-026316"), ("TV35", 2012, 2, "0001104659-12-049705"), ("TV36", 2012, 3, "0001104659-12-069751"),
    ("TV37", 2012, 4, None), ("TV39", 2013, 1, "0001104659-13-031454"), ("TV41", 2013, 2, "0001104659-13-055745"), ("TV42", 2013, 3, "0001104659-13-076858"))]
GUIDES = [
    ("TV20", 2010, "Travelers expects 2010 operating income per diluted share in the range of $5.20 to $5.55."),
    ("TV22", 2010, "Travelers continues to expect that its full year 2010 operating income per diluted share will be in the range of $5.20 to $5.55, unchanged from the previously announced guidance range."),
    ("TV23", 2010, "The upper end of the company’s full year 2010 operating income per diluted share guidance is being lowered by $0.10, resulting in a range of $5.20 to $5.45, compared to the previously announced range of $5.20 to $5.55."),
    ("TV24", 2010, "Travelers expects that its full year 2010 operating income per diluted share will be in the range of $5.75 to $5.95, as compared to the previously announced range of $5.20 to $5.45."),
]
TENK = {"TV21": 2009, "TV27": 2010, "TV33": 2011, "TV38": 2012}
FIRST_FY = 2005
# the repurchases, in each release's own words
BUYBACKS = {
    "TV20": "Repurchased 30.1 million common shares for $1.55 billion in fourth quarter and 69.4 million common shares for $3.30 billion in full year 2009.",
    "TV22": "the company repurchased 27.0 million of its common shares under its share repurchase authorization for a total cost of $1.4 billion, leaving $5.1 billion of capacity",
    "TV23": "the company repurchased 28.0 million of its common shares under its existing Board of Directors’ share repurchase authorization at a total cost of $1.4 billion, leaving $3.7 billion of capacity",
    "TV24": "Repurchased 11.8 million common shares in the quarter for $600 million. Year-to-date repurchased 66.8 million common shares for $3.4 billion.",
    "TV26": "the company repurchased 95.7 million common shares for $5.0 billion|has authorized an additional $5.0 billion of common share repurchases. This amount is in addition to the $1.5 billion remaining under previous authorizations as of December 31, 2010.",
    "TV28": "Repurchased 18.9 million common shares for $1.1 billion.",
    "TV29": "the company repurchased 3.9 million of its common shares under its existing Board of Directors’ share repurchase authorization at a total cost of $237 million",
    "TV31": "repurchasing 7.3 million of our common shares for $375 million",
    "TV32": "For full year 2011, we repurchased 51.0 million common shares for $2.9 billion, leaving $3.6 billion approved for future common share repurchases",
    "TV34": "the company repurchased 6.0 million common shares under its existing share repurchase authorization for a total cost of $350 million",
    "TV35": "the company repurchased 5.6 million common shares under its existing share repurchase authorization for a total cost of $350 million",
    "TV36": "We repurchased 5.4 million shares for $350 million",
    "TV37": "the company repurchased 22.4 million common shares under its existing share repurchase authorization at a total cost of $1.450 billion, leaving $2.159 billion of capacity",
    "TV39": "the company repurchased 3.7 million shares under its existing share repurchase authorization at a total cost of $300 million, leaving $1.859 billion of capacity",
    "TV41": "Repurchased 3.6 million shares for $300 million in the quarter.",
    "TV42": "The company repurchased 9.7 million shares during the quarter and 17.0 million shares year-to-date|has authorized an additional $5.0 billion of share repurchases. This amount is in addition to the $759 million that remained from previous authorizations as of September 30, 2013.",
}
g.SRC = SRC                                                            # gen_trv's Doc looks its files up here


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--filings", required=True)
    ap.add_argument("--facts-in", required=True, help="the committed 2008-2009 sheet")
    ap.add_argument("--out", default=os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "facts", "TRV.json"))
    a = ap.parse_args()
    old = json.load(open(a.facts_in, encoding="utf-8"))
    assert max(s["published"] for s in old["sources"].values()) < "2010-01-01" and len(old["sources"]) == 19, "--facts-in must be the 2008-2009 sheet"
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

    for sid, y in TENK.items():
        f = K[sid]
        s0 = f.index(r"^Item 6\. SELECTED FINANCIAL DATA", 400)
        assert f.lines[s0 + 2].split(" | ") == [str(y - i) for i in range(5)], (sid, f.lines[s0 + 2])
        for key, lab in (("npe", "Premiums"), ("nii", "Net investment income"), ("rev", "Total revenues"), ("pre", "Income before income taxes"), ("cr", "GAAP combined ratio"),
                         ("tax", r"Income tax expense( \(benefit\))?")):
            put(sid, key, y, f.row(lab, 3, s0))
        put(sid, "rev5", y, f.row("Total revenues", 5, s0))
        put(sid, "bvps", y, f.row("Book value", 5, s0))
        put(sid, "ni5", y, f.row("Net income", 5, s0))
        put(sid, "eps", y, f.row("Income from continuing operations", 5, f.index(r"^Diluted earnings per share", s0)) if y == 2009 else
            f.row("Diluted", 5, f.index(r"^Net income per share", s0)))
        i = next(i for i, x in enumerate(f.lines) if re.fullmatch(r"Diluted \| \d{3}\.\d \| \d{3}\.\d \| \d{3}\.\d", x))
        put(sid, "shares", y, f.row("Diluted", 3, i))
        assert all(T[sid]["rev5"][yy] == T[sid]["rev"][yy] for yy in (y, y - 1, y - 2)), (sid, "selected data against the statement")
        assert abs(T[sid]["ni5"][y] / T[sid]["shares"][y] - T[sid]["eps"][y]) < 0.06, (sid, "EPS against net income over shares")
        assert (T[sid]["ni5"][y - 4] < T[sid]["rev5"][y - 4]) and T[sid]["pre"][y] - T[sid]["tax"][y] == T[sid]["ni5"][y], (sid, "pre-tax less tax")
    for sid, prev in (("TV27", "TV21"), ("TV33", "TV27"), ("TV38", "TV33")):   # a year repeated in the next 10-K is unchanged
        for k in ("eps", "rev5", "bvps", "shares", "npe"):
            assert all(T[sid][k][yy] == v for yy, v in T[prev][k].items() if yy in T[sid][k]), (sid, k, "a later 10-K restates a year")
    v08 = old["history_vintages"][-1]
    assert v08["fy_label"] == "FY08"
    restated = {yy: (v08["eps_normalized"][str(yy)], T["TV21"]["eps"][yy]) for yy in range(2005, 2009)}
    assert restated == {2005: (2.95, 2.93), 2006: (5.91, 5.89), 2007: (6.86, 6.85), 2008: (4.82, 4.81)}, restated
    assert all(v08["revenue_usd_b"][str(yy)] == round(T["TV21"]["rev5"][yy] / 1000, 3) for yy in range(2005, 2009))

    act = "is a holding company principally engaged, through its subsidiaries, in providing a wide range of commercial and personal property and casualty insurance products and services to businesses, government units, associations and individuals."
    comp = "The property and casualty insurance industry is highly competitive, and we believe that it will remain highly competitive for the foreseeable future."
    cyc = "The property and casualty insurance industry has historically been cyclical, with periods characterized by intense price competition and less restrictive underwriting standards followed by periods of higher premium rates and more selective underwriting standards."
    sur = "frequency of losses in surety generally correlates with economic cycles as the primary cause of surety loss is the inability of an insured contractor to fulfill its contractual obligations."
    out3 = "We have increasingly outsourced certain technology and business process functions to third parties and may continue to do so in the future."
    cat11 = "Catastrophe losses of $2.56 billion ($1.67 billion after-tax)"
    eps_note = "On January 1, 2009, the Company adopted the FASB's updated accounting guidance related to earnings per share."

    def groups(sid, y):
        """Net premiums earned by segment (note 2): the year's and the prior year's rows of the reportable segments."""
        f = K[sid]
        rows = [ln for ln in f.lines if re.fullmatch(r"Premiums \| [\d,]+ \| [\d,]+ \| [\d,]+ \| [\d,]+", ln)]
        hd = f.index(r"Business Insurance \| Financial, Professional & International Insurance \| Personal Insurance \| Total Reportable Segments")
        assert f.lines.index(rows[0]) > hd
        c, p = ([num(x) for x in ln.split("|")[1:]] for ln in rows[:2])
        assert sum(c[:3]) == c[3] == T[sid]["npe"][y] and sum(p[:3]) == p[3] == T[sid]["npe"][y - 1], (sid, "segment premiums")
        for ln in rows[:2]:
            f.quote(ln)
        names = ["Business Insurance", "Financial, Prof. & Intl", "Personal Insurance"]
        return {"groups": [[n, round(v / 1000, 3), r1(pct(w, v))] for n, v, w in zip(names, c, p)], "group_rows": rows[:2],
                "groups_basis": f"FY{y % 100:02d} net premiums earned by segment (FY{y % 100:02d} growth)"}

    vs = []
    for sid, y in TENK.items():
        order = [s for s in TENK if TENK[s] <= y]
        t, f, lbl = T[sid], K[sid], f"FY{y % 100:02d}"
        years = range(max(FIRST_FY, y - 9), y + 1)
        es = {yy: next(s for s in reversed(order) if yy in T[s]["eps"]) for yy in years}
        eps, rev = {str(yy): T[s]["eps"][yy] for yy, s in es.items()}, {str(yy): round(T[s]["rev5"][yy] / 1000, 3) for yy, s in es.items()}
        sh, ss = {}, {}
        for yy in years:                                                # three years in each 10-K; the older ones stay with the 10-K that last had them
            s = next((s for s in reversed(order) if yy in T[s]["shares"]), None)
            sh[str(yy)], ss[str(yy)] = (T[s]["shares"][yy], s) if s else (v08["diluted_shares_m"][str(yy)], v08["shares_sources"][str(yy)])
        f.quote(act), f.quote(comp), f.quote(eps_note)
        if y <= 2010:
            assert len(re.findall("cyclical", f.flat, re.I)) == 1, (sid, "the word cyclical")
            kind, reads = "CYCLICAL", None
            why = (f"the company '{act}' (FY{y} 10-K, Item 1); '{comp}' '{f.quote(cyc)}' (Item 1A): the company's own industry, called cyclical in the 10-K's own words, so CYCLICAL (label only)")
        else:
            assert "cyclical" not in f.flat.lower() and not re.search(r"\bcloud", f.flat, re.I), (sid, "read it before DURABLE")
            f.quote(sur), f.quote(out3)
            kind = "DURABLE"
            why = (f"the company '{act}' (FY{y} 10-K, Item 1); '{comp}' (Item 1A); the 10-K never calls the company or its industry cyclical ('{sur}' is one line of business), so DURABLE (label only)")
            reads = {"CLOUD": f"the FY{y} 10-K does not contain the word; '{out3}' (Item 1A) makes the company a buyer of technology, not a seller of what the theme displaces, so out of scope"}
        base = v08["normalization"] + ("; the FY2009 10-K restates 2005 to 2008 by one or two cents for the earnings-per-share guidance adopted on January 1, 2009" if y == 2009 else
                                       "; 2005 to 2008 are on the earnings-per-share guidance adopted on January 1, 2009; the table reports net income per share, with no discontinued operation")
        if y >= 2011:
            if y == 2011:
                f.quote(cat11)
            base += f"; FY2011 is kept at ${t['eps'][2011]:.2f}: '{cat11}' (FY2011 10-K) exceed the year's ${t['ni5'][2011]:,.0f}M of net income, but catastrophe losses recur, so they are no one-off"
        v = {"published": pub(sid), "sources": [sid, "TV5", "TV4"], "company": "The Travelers Companies, Inc.", "exchange": "NYSE", "business_line": v08["business_line"], "fy_label": lbl,
             "eps_normalized": eps, "eps_sources": {str(yy): s for yy, s in es.items()}, "eps_excluded": {}, "eps_first_excluded": v08["eps_first_excluded"], "normalization": base,
             "revenue_usd_b": rev, "diluted_shares_m": sh, "shares_sources": ss, "margin_signal_name": "Pre-tax margin change",
             "prev_fy_op_margin": round(t["pre"][y] / t["rev"][y] * 100, 2),
             "prev_fy_op_margin_note": f"{lbl} income before income taxes ${t['pre'][y]:,.0f}M / total revenues ${t['rev'][y]:,.0f}M (FY{y} 10-K)",
             "prev_fy_combined_ratio": t["cr"][y], "prev_fy_sales_growth": r1(pct(t["rev"][y - 1], t["rev"][y])), "prev_fy_npe_growth": r1(pct(t["npe"][y - 1], t["npe"][y])),
             "book_value_ps": t["bvps"][y], "tax_rate": round(t["tax"][y] / t["pre"][y], 4), "tax_note": taxnote(lbl, t["tax"][y], t["pre"][y]), "pe_window_start": f"{FIRST_FY}-01-01",
             "fiscal_year": "years ended December 31", "kind": kind, "why": why, **({"theme_reads": reads} if reads else {}), **groups(sid, y), "rows": ROWS[sid]}
        if y >= 2011:                                                   # the FY2011 10-K's sentence stands behind the note of each later vintage
            v["sources"] = list(dict.fromkeys([sid, "TV33", "TV5", "TV4"]))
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
        c0 = x.index(r"^GAAP [Cc]ombined ratio", s0)
        gg["cr"] = x.row("Combined ratio", n, c0, c0 + 6)
        gg["ci"] = x.row("Impact of catastrophes on combined ratio", n, c0, c0 + 8)
        gg["pi"] = x.row("Impact of prior year reserve development on combined ratio", n, c0, c0 + 8)
        gg["npw"] = x.row("Net written premiums", n, x.index(r"^Net written premiums", c0))
        f0 = x.index(r"^(The Travelers Companies, Inc\. )?Financial Highlights( \(\$|$)")
        d0 = x.index(r"^Net income( \(loss\))? per share", f0)
        gg["eps"] = x.row("Diluted", n, d0, d0 + 5)
        o0 = x.index(r"^Operating income( \(loss\))? per share", f0)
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
        for lab, k in (("GAAP combined ratio", "cr"), ("Book value per share", "bv"), ("Net written premiums", "npw")):   # the release's highlights agree
            ln = next(z for z in rel.lines if re.match(lab + r"( \(\d\))? \|", z))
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
             "eps_note": f"quarter EPS {us(v('eps'))} vs {us(v('eps', ago))} (diluted); operating income per diluted share {us(v('op'))} vs {us(v('op', ago))}, without net realized investment gains and losses (display only)",
             "shares_note": f"{v('sh'):,.1f}M average diluted shares in the quarter; {v('out'):,.1f}M shares outstanding vs {v('out', ago):,.1f}M a year earlier; book value per share {us(v('bv'))} vs {us(v('bv', ago))}",
             "rows": [z[0] for z in gg.values()]}
        if q == 4:
            i, j = n - 1, n - 2
            fe, fr, fs = v("eps", i), v("rev", i), v("sh", i)
            fp, ft = v("pre", i), tx[1][i]
            lb = f"FY{y % 100:02d}"
            pmn = f"{lb} income before income taxes ${fp:,.0f}M / total revenues ${fr:,.0f}M (Q4 {y} release)"
            keep = ""
            if y == 2011:                                                # the after-tax catastrophe losses of the year, a row of the supplement
                ac = x.row("After-tax", n, i_cat, i_cat + 3)
                assert ac[1][i] > fe * fs > 0, "catastrophes above net income"
                p["rows"].append(ac[0])
                keep = f"; catastrophe losses of ${ac[1][i]:,.0f}M after tax exceed the year's net income, but they recur, so the year is kept"
            p["fy_actual"] = {"fy": y, "fy_label": lb, "eps_normalized": fe, "revenue_usd_b": round(fr / 1000, 3), "diluted_shares_m": fs,
                              "normalization_note": f"{lb} ${fe:.2f} diluted EPS from the Q4 {y} release (operating income ${v('op', i):.2f} a share, display only){keep}",
                              "op_margin": round(fp / fr * 100, 2), "op_margin_note": pmn, "pretax_margin": round(fp / fr * 100, 2), "pretax_margin_note": pmn, "combined_ratio": v("cr", i),
                              "sales_growth": r1(pct(v("rev", j), fr)), "npe_growth": r1(pct(v("npe", j), v("npe", i))), "book_value_ps": v("bv", i), "tax_rate": round(ft / fp, 4),
                              "tax_note": taxnote(lb, ft, fp), "row": tx[0]}
            nk = next(w for w in vs if w["fy_label"] == lb)
            assert (fe, round(fr / 1000, 3), fs, v("cr", i)) == (nk["eps_normalized"][str(y)], nk["revenue_usd_b"][str(y)], nk["diluted_shares_m"][str(y)], nk["prev_fy_combined_ratio"]), (y, "release against 10-K")
        prints.append(p)
    allp = old["prints"] + prints
    diffs = []
    for p in prints:                                                     # each year-ago column against the print of a year before
        o = next(w for w in allp if (w["fy"], w["q"]) == (p["fy"] - 1, p["q"]))
        for k in ("revenue", "npe", "nii", "pretax", "npw"):
            assert o["raw"][f"{k}_m"] == p["raw"][f"{k}_prior_m"], (p["quarter"], k, "year-ago column", o["raw"][f"{k}_m"], p["raw"][f"{k}_prior_m"])
        for k in ("cr", "bvps"):
            if o["raw"][k] != p["raw"][f"{k}_prior"]:
                diffs.append((p["quarter"], k, o["raw"][k], p["raw"][f"{k}_prior"]))

    # ── guides: a range of operating income per diluted share (the guide line only) ──
    guides = []
    for sid, fy, s in GUIDES:
        f = R[sid]
        f.quote(s)
        lo, hi = (float(z) for z in re.search(r"range of \$(\d\.\d\d) to \$(\d\.\d\d)", s).groups())
        i = f.index(r"Annual Guidance")
        cat = next(ln for ln in f.lines[i:i + 12] if re.match(r"\W*Catastrophe losses of", ln))
        cat = f.quote(re.search(r"Catastrophe losses of .*", cat).group(0).rstrip(" ;"))
        doc = f"{next(p['quarter'] for p in prints if p['source'] == sid)} release"
        guides.append({"fy": fy, "published": pub(sid), "source": sid, "doc": doc, "eps_guide_operating": [lo, hi],
                       "eps_guide_operating_note": "it also removes net realized investment gains and losses, so no field", "quotes": [s, cat],
                       "note": f"operating income of ${lo:.2f}-{hi:.2f} a diluted share ({doc}), assuming '{cat}' and no further prior year reserve development; no figure on the GAAP basis"})
        f.quote(re.search(r"No (additional )?prior year reserve development, favorable or unfavorable", f.flat).group(0))
    for sid, f in R.items():
        assert bool(re.search(r"\d{4} Annual Guidance", f.flat)) == (sid in {s for s, *_ in GUIDES}), (sid, "an annual guidance section")

    # ── dividends: each quarterly rate from the first filing that states it ──
    def D(sid, r, s):
        return {"published": pub(sid), "quarterly": r, "source": sid, "note": f"${r * 4:.2f} a year, ${r:.2f} a quarter ('{R[sid].quote(s)}')"}
    dividends = [D("TV22", 0.36, "The Board of Directors declared a regular quarterly dividend of $0.36 per common share."),
                 D("TV28", 0.41, "The Board of Directors declared a regular quarterly dividend of $0.41 per common share."),
                 D("TV34", 0.46, "The Board of Directors declared a regular quarterly dividend of $0.46 per common share."),
                 D("TV39", 0.50, "The Board of Directors declared a regular quarterly dividend of $0.50 per share.")]
    rate = 0.33                                                          # every release's declared rate is the one in force
    for sid in R:
        rate = next((d["quarterly"] for d in dividends if d["source"] == sid), rate)
        said = {float(z) for z in re.findall(r"quarterly dividend (?:of|per share of) \$(\d\.\d\d)", R[sid].flat)}
        assert said <= {rate}, (sid, said, rate)

    # ── capital: the latest repurchases and the latest deal, text only ──
    capital = []
    for sid, s in BUYBACKS.items():
        q = next(p["quarter"] for p in prints if p["source"] == sid)
        capital.append({"published": pub(sid), "source": sid, "kind": "buyback", "text": f"repurchases ({q} release): " + "; ".join(f"'{R[sid].quote(z)}'" for z in s.split("|"))})
    deal = lambda sid, pat, lead, s: capital.append({"published": pub(sid), "source": sid, "kind": "deal", "text": f"{lead}: '{Doc(a.filings, sid, pat).quote(s)}'"})
    deal("TV25", "8-K", "deal (8-K of 2010-11-08)", "Travelers has entered into a definitive agreement to acquire approximately 43 percent of the common stock of J. Malucelli Participações em Seguros e Resseguros S.A., the market leader in Brazilian surety.")
    deal("TV30", "10-Q", "deal (Q2 2011 10-Q)", "On June 17, 2011, the Company acquired 43% of the common stock of J. Malucelli Participações em Seguros e Resseguros S.A, a Brazilian company")
    deal("TV40", "8-K", "deal (8-K of 2013-06-10)", "Travelers will acquire all of the issued and outstanding shares of The Dominion of Canada General Insurance Company from E-L Financial Corporation Limited for an aggregate cash purchase price of C$1.125 billion (approximately US$1.1 billion)")
    capital.sort(key=lambda c: (c["published"], int(c["source"][2:])))

    out["history_vintages"] += vs
    out["prints"] += prints
    out["guides"] += guides
    out["dividends"] += dividends
    out["capital"] = capital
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
    json.dump(chk, open(os.path.join(a.filings, "checklist_trv_2010.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print(f"{a.out}: +{len(vs)} vintages, +{len(prints)} prints, +{len(guides)} guides, +{len(dividends)} dividends, +{len(capital)} capital notes, +{len(SRC)} sources; "
          f"{sum(map(len, chk.values()))} strings to verify; {agree} quarter rows equal the 10-Qs', {hlrows} the releases' tables; year-ago columns that differ from the print a year before: {diffs}")


def taxnote(lb, tax, pre):
    return f"{lb} income tax {'expense' if tax >= 0 else 'benefit'} ${abs(tax):,.0f}M on pre-tax ${pre:,.0f}M"


if __name__ == "__main__":
    main()
