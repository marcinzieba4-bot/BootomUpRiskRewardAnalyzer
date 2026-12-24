#!/usr/bin/env python3
"""
Extend retro/facts/MDLZ.json to 2010-2013: Kraft Foods Inc. (NYSE, then NASDAQ: KFT) to 2012-10-01, Mondelēz International, Inc. (NASDAQ: MDLZ)
from 2012-10-02, both CIK 1103982.

    python3 -I retro/generators/mdlz/gen_mdlz_2010.py --filings <dir> [--out retro/facts/MDLZ.json]

<dir> is the edgar.py download folder of gen_mdlz.py, plus
    edgar.py fetch 1103982 <dir> --from 2010-01-01 --to 2014-01-31 --forms 8-K 8-K/A 10-K 10-K/A 10-Q 10-Q/A
gen_mdlz.py is run first into a scratch file; every fact it writes stays unchanged (asserted) and the facts below are appended.

Rules (retro/README.md, "MDLZ 2010-2013"): the section's EPS rule stands (diluted GAAP EPS from continuing operations; the company's Operating
or Adjusted EPS shown only). Every annual figure carries its basis: 'with_grocery' (the businesses one share held to 2012-10-01) or 'snacks' (the
company without Kraft Foods Group). A year distorted by one-off items on its basis is in 'eps_excluded' (the AAPL FY2002 test).
"""
import argparse
import copy
import json
import os
import re
import subprocess
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import gen_mdlz as G0  # noqa: E402
from gen_mdlz import CHECK, URL, Filing, g1, mg, nums, record  # noqa: E402

KFT, MDLZ = "Kraft Foods Inc.", "Mondelēz International, Inc."


def nums_dash(ln):
    """nums(), with a dash cell read as zero (the 10-Ks' 'Repurchase of Common Stock | - | - | (777)')."""
    return nums(re.sub(r"\| [-–—](?= \||$)", "| 0", ln))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--filings", required=True)
    ap.add_argument("--out", default=os.path.join(HERE, "..", "..", "facts", "MDLZ.json"))
    a = ap.parse_args()
    with tempfile.TemporaryDirectory() as t:
        subprocess.run([sys.executable, "-I", os.path.join(HERE, "gen_mdlz.py"), "--filings", a.filings, "--out", os.path.join(t, "b.json")],
                       check=True, stdout=subprocess.DEVNULL)
        base = json.load(open(os.path.join(t, "b.json"), encoding="utf-8"))
    CHECK.update(json.load(open(os.path.join(a.filings, "checklist_mdlz.json"), encoding="utf-8")))
    facts = copy.deepcopy(base)
    F = lambda acc, pat="*.rows.txt": Filing(a.filings, acc, pat)
    sources, sid = facts["sources"], {}

    def add_source(key, published, filed, title, acc, supports):
        n = f"KFT{len(sources) + 1}"
        sources[n] = {"published": published, "filed": filed, "title": title, "url": URL.format(nodash=acc.replace("-", ""), acc=acc),
                      "supports": supports}
        sid[key] = n
        return n

    OPEN, DAY = "before the open", "during the session"
    late = lambda t, d: f"accepted {t} ET, after the close: counts from {d}"

    # ── the quarterly releases (8-K Item 2.02, Exhibit 99.1) ──
    # quarter, fy, q, accession, published, acceptance, period, next print, (organic %, [volume/mix, price] pp), Operating/Adjusted EPS, EPS rows, scope
    BASEORG = "the base business, without Cadbury; {c} with Cadbury in both years (Combined Organic Net Revenues)"
    REL = [
        ("Q4 FY09", 2009, 4, "0001193125-10-031429", "2010-02-16", f"accepted 2010-02-16 06:43 ET, {OPEN}", "October - December 2009",
         "Q1 FY10 print (early May)", (0.4, [1.6, -1.2]), None, "cont", ""),
        ("Q1 FY10", 2010, 1, "0001193125-10-110937", "2010-05-07", late("2010-05-06 16:25", "2010-05-07"), "January - March 2010",
         "Q2 FY10 print (early August)", (3.3, [3.1, 0.2]), 0.49, "cont", BASEORG.format(c="+3.9%")),
        ("Q2 FY10", 2010, 2, "0001193125-10-179497", "2010-08-06", late("2010-08-05 16:53", "2010-08-06"), "April - June 2010",
         "Q3 FY10 print (early November)", (2.0, [2.2, -0.2]), 0.60, "cont", BASEORG.format(c="+2.2%")),
        ("Q3 FY10", 2010, 3, "0001193125-10-248086", "2010-11-05", late("2010-11-04 16:14", "2010-11-05"), "July - September 2010",
         "Q4 FY10 print (February)", (2.5, [0.2, 2.3]), 0.47, "cont", BASEORG.format(c="+2.1%")),
        ("Q4 FY10", 2010, 4, "0001193125-11-030680", "2011-02-11", late("2011-02-10 16:21", "2011-02-11"), "October - December 2010",
         "Q1 FY11 print (early May)", (6.5, [4.6, 1.9]), 0.46, "cont", BASEORG.format(c="+5.7%")),
        ("Q1 FY11", 2011, 1, "0001193125-11-128541", "2011-05-06", late("2011-05-05 16:24", "2011-05-06"), "January - March 2011",
         "Q2 FY11 print (early August)", (4.6, [0.9, 3.7]), 0.52, "cont", ""),
        ("Q2 FY11", 2011, 2, "0001193125-11-209125", "2011-08-04", f"accepted 2011-08-04 06:16 ET, {OPEN}", "April - June 2011",
         "Q3 FY11 print (early November)", (7.1, [1.6, 5.5]), 0.62, "cont", ""),
        ("Q3 FY11", 2011, 3, "0001193125-11-292866", "2011-11-03", late("2011-11-02 16:33", "2011-11-03"), "July - September 2011",
         "Q4 FY11 print (February)", (8.4, [1.4, 7.0]), 0.58, "cont", ""),
        ("Q4 FY11", 2011, 4, "0001193125-12-069057", "2012-02-21", f"accepted 2012-02-21 06:48 ET, {OPEN}", "October - December 2011",
         "Q1 FY12 print (early May)", (6.1, [-1.5, 7.6]), 0.57, "cont", ""),
        ("Q1 FY12", 2012, 1, "0001193125-12-208501", "2012-05-04", late("2012-05-03 16:14", "2012-05-04"), "January - March 2012",
         "Q2 FY12 print (early August)", (6.5, [1.0, 5.5]), 0.57, "one", ""),
        ("Q2 FY12", 2012, 2, "0001193125-12-331898", "2012-08-03", late("2012-08-02 16:15", "2012-08-03"), "April - June 2012",
         "Q3 FY12 print (early November)", (3.4, [-0.6, 4.0]), 0.68, "one", ""),
        ("Q3 FY12", 2012, 3, "0001193125-12-457485", "2012-11-08", late("2012-11-07 16:18", "2012-11-08"), "July - September 2012",
         "Q4 FY12 print (February)", (1.5, [-0.7, 2.2]), 0.64, "one", ""),
        ("Q4 FY12", 2012, 4, "0001193125-13-055382", "2013-02-14", late("2013-02-13 16:16", "2013-02-14"), "October - December 2012",
         "Q1 FY13 print (early May)", (3.7, [2.1, 1.6]), 0.36, "cont", ""),
        ("Q1 FY13", 2013, 1, "0001193125-13-204395", "2013-05-08", late("2013-05-07 16:07", "2013-05-08"), "January - March 2013",
         "Q2 FY13 print (early August)", (3.8, [2.5, 1.3]), 0.34, "cont", ""),
        ("Q2 FY13", 2013, 2, "0001193125-13-324170", "2013-08-08", late("2013-08-07 16:11", "2013-08-08"), "April - June 2013",
         "Q3 FY13 print (early November)", (3.8, [3.6, 0.2]), 0.37, "cont", ""),
        ("Q3 FY13", 2013, 3, "0001193125-13-430088", "2013-11-07", late("2013-11-06 16:11", "2013-11-07"), "July - September 2013",
         "Q4 FY13 print (February)", (5.3, [5.3, 0.0]), 0.41, "cont", ""),
    ]
    prints, relf = facts["prints"], {}
    for quarter, fy, q, acc, pub, acc_t, period, nxt, (org, drv), op_eps, shape, scope in REL:
        f = relf[quarter] = F(acc, "EX-99.1__*.rows.txt")
        snacks = (fy, q) >= (2012, 3)
        co, row_name = (MDLZ, "Mondelēz International") if snacks else (KFT, "Kraft Foods")
        src = add_source(("rel", quarter), pub, acc_t, f"{co} {quarter} results ({period}; 8-K Item 2.02, Exhibit 99.1)", acc,
                         f"{quarter}: net revenues, organic net revenue growth and its drivers, gross profit, operating income, diluted EPS and shares"
                         + (", the fiscal year" if q == 4 else "") + "; the outlook")

        def stmt(nth):
            i = f.index(r"^Net revenues \|", nth=nth)
            rows, v = {}, {}
            for k, rx in {"sales": r"^Net revenues \|", "gm": r"^Gross profit \|", "oi": r"^Operating income \|",
                          "ebt": r"^Earnings (from continuing operations )?before income taxes \|", "tax": r"^Provision for income taxes \|"}.items():
                if k == "tax" and q != 4:
                    continue                # used for the fiscal year only
                rows[k], v[k] = f.row(rx, i, end=i + 18)
            j = f.index(r"^Diluted", i)
            if shape == "cont":
                rows["eps"], v["eps"] = f.row(r"^- Continuing operations \|", j, end=j + 2)
                rows["eps_total"], v["eps_total"] = f.row(
                    r"^(- Net earnings attributable to Kraft Foods|Diluted earnings per share attributable to Mondelēz International|"
                    r"Net earnings attributable to Mondelēz International) \|", j, end=j + 5)
            else:
                rows["eps"], v["eps"] = f.row(r"^Diluted earnings per share attributable to (Kraft Foods|Mondelēz International) \|", j, end=j + 1)
            s = f.index(r"^Average shares outstanding:", j)
            rows["shares"], v["shares"] = f.row(r"^Diluted \| ", s, end=s + 3)
            return rows, v
        rows, v = stmt(0)
        s2, s3 = f.index(r"^Schedule 2$"), f.index(r"^Schedule 3$")
        if quarter == "Q3 FY12":
            # the statement still has the grocery business, which the share no longer held: the release's own columns without it (GAAP less the
            # 'Kraft Foods Group Operation' column of Schedules 13 and 15; Schedule 19 for the growth rates)
            alt, w = {}, {}
            for lab, sch in (("now", 13), ("prior", 15)):
                i = f.index(rf"^Schedule {sch}$")
                for k, rx in (("sales", r"^Net Revenues \|"), ("gm", r"^Gross Profit \|"), ("oi", r"^Operating Income \|")):
                    alt[f"{k}_{lab}"], x = f.row(rx, i, end=i + 24)
                    w[k, lab] = x[0] + x[1]                             # the GAAP column less Kraft Foods Group's
            i = f.index(r"^Schedule 19$")
            org_row = f.row(r"^Mondelēz International \| 12,909 \|", i)[0]
            assert "(5.1 | )% | 1.5%" in org_row and nums(org_row)[2] == w["sales", "now"] == 8326 and w["sales", "prior"] == 8778
            drv_row = f.quote("Favorable pricing of 2.2 percentage points was partially offset by 0.7 percentage points from lower volume/mix.")
            rows.update(alt)
            for k in ("sales", "gm", "oi"):
                v[k] = [w[k, "now"], w[k, "prior"]]
            rep = -5.1
        else:
            sec = [ln for ln in f.lines[s2:s3] if ln.startswith(row_name + " | ")]
            flat = lambda ln: re.sub(r"\s*\|\s*(\)?)(pp|%)", r"\1\2", ln)
            vals = lambda ln: [(-1 if c.startswith("(") else 1) * float(re.search(r"\d+\.\d", c).group(0))
                               for c in (x.strip() for x in flat(ln).split("|")[1:]) if re.search(r"\d\.\d\)?(pp)?$", c)]
            drv_row = next(ln for ln in sec if vals(ln)[-2:] == [float(x) for x in drv])
            pcs = lambda ln: [(-1 if c.startswith("(") else 1) * float(re.search(r"\d+\.\d", c).group(0))
                              for c in (x.strip() for x in flat(ln).split("|")[1:]) if c.endswith("%")]
            rep0 = g1(v["sales"][1], v["sales"][0])
            org_row = next(ln for ln in sec if len(pcs(ln)) >= 2 and pcs(ln)[1] == org)
            rep = pcs(org_row)[0]
            assert abs(rep - rep0) < 0.11, (quarter, rep, rep0)
            record(f.files, org_row)
            record(f.files, drv_row)
        vol = drv[0]
        r = {"sales_m": v["sales"][0], "sales_prior_m": v["sales"][1], "gm_m": v["gm"][0], "gm_prior_m": v["gm"][1], "oi_m": v["oi"][0],
             "oi_prior_m": v["oi"][1], "eps_q": v["eps"][0], "eps_q_prior": v["eps"][1], "dil_sh_m": v["shares"][0], "org_pct": org,
             "drivers_pp": drv, "sales_pct_stated": rep}
        gm, gm0, om, om0 = mg(r["gm_m"], r["sales_m"]), mg(r["gm_prior_m"], r["sales_prior_m"]), mg(r["oi_m"], r["sales_m"]), \
            mg(r["oi_prior_m"], r["sales_prior_m"])
        p = {"quarter": quarter, "fy": fy, "q": q, "published": pub, "source": src, "release": pub, "period": period,
             "release_time": f"8-K {acc_t}" + ("" if "after the close" in acc_t else ": public before that day's open"),
             "raw": r, "rows": {**rows, "organic": org_row, "drivers": drv_row}, "sales_b": round(r["sales_m"] / 1000, 3),
             "sales_pct": g1(r["sales_prior_m"], r["sales_m"]), "org_pct": org, "vol_pct": vol, "gm": gm, "gm_bp": round((gm - gm0) * 100, 1),
             "opm": om, "opm_bp": round((om - om0) * 100, 1), "eps_q": r["eps_q"], "eps_q_prior": r["eps_q_prior"],
             "diluted_shares_m": r["dil_sh_m"], "next_print": nxt, "basis": "snacks" if snacks else "with_grocery"}
        disc = {2010: "; continuing operations (the North American frozen pizza business discontinued), the year-ago quarter as the release shows it",
                2011: "", 2012: "", 2009: "", 2013: "; continuing operations, the year-ago quarter as the release shows it"}[fy]
        if quarter == "Q3 FY12":
            disc = ("; the release's figures without Kraft Foods Group, which the share no longer holds (the statement with it: $12,909M vs $13,226M, "
                    "organic +2.1%)")
        elif quarter == "Q4 FY12":
            disc = "; continuing operations (Kraft Foods Group discontinued), the year-ago quarter as the release shows it"
        p["sales_note"] = f"net revenues ${r['sales_m']:,.0f}M vs ${r['sales_prior_m']:,.0f}M a year earlier" + disc
        p["org_note"] = (f"organic net revenues {org:+.1f}%" + (f" ({scope})" if scope else "") + f": volume/mix {vol:+.1f}pp, price {drv[-1]:+.1f}pp "
                         "(the release's " + ("text and Schedule 19)" if quarter == "Q3 FY12" else "reconciliation)"))
        p["margin_note"] = f"gross margin {gm:.2f}% ({p['gm_bp']:+.0f}bp), operating income ${r['oi_m']:,.0f}M, a {om:.2f}% operating margin ({p['opm_bp']:+.0f}bp)"
        p["eps_note"] = f"diluted ${r['eps_q']:.2f} vs ${r['eps_q_prior']:.2f}"
        if quarter == "Q3 FY12":
            p["eps_note"] += " as reported, with Kraft Foods Group"
        elif shape == "cont" and v["eps_total"][:2] != v["eps"][:2]:
            p["eps_note"] += (f" from continuing operations (net ${v['eps_total'][0]:.2f} vs ${v['eps_total'][1]:.2f} with the discontinued business)")
        if op_eps:
            name = "Adjusted EPS" if (fy, q) >= (2013, 2) else "Operating EPS"
            ln = next(x for x in f.lines if name in x and f"${op_eps:.2f}" in x)
            assert name in ln
            p["eps_note"] += f"; {name} ${op_eps:.2f}, shown only (it leaves out the integration, restructuring and other costs the company lists)"
        if q == 4:
            yr_rows, y = stmt(1)
            lab = f"FY{fy % 100:02d}"
            tot = y["eps_total"][0]
            p["fy_actual"] = {
                "fy": fy, "fy_label": lab, "eps": y["eps"][0], "eps_gaap": tot, "revenue_usd_b": round(y["sales"][0] / 1000, 3),
                "diluted_shares_m": y["shares"][0], "margin": mg(y["oi"][0], y["sales"][0]),
                "margin_note": f"{lab} operating income ${y['oi'][0]:,.0f}M / net revenues ${y['sales'][0]:,.0f}M ({quarter} release)",
                "pretax_margin": mg(y["ebt"][0], y["sales"][0]),
                "pretax_note": f"{lab} earnings before income taxes ${y['ebt'][0]:,.0f}M / net revenues ${y['sales'][0]:,.0f}M ({quarter} release)",
                "gross_margin": mg(y["gm"][0], y["sales"][0]), "tax_rate": round(y["tax"][0] / y["ebt"][0], 4),
                "tax_note": f"{lab} income taxes ${y['tax'][0]:,.0f}M / earnings before income taxes ${y['ebt'][0]:,.0f}M ({quarter} release)",
                "sales_growth": g1(y["sales"][1], y["sales"][0]), "rows": yr_rows,
                "note": (f"the {quarter} release's fiscal year: diluted EPS ${y['eps'][0]:.2f} from continuing operations"
                         + (f" (net ${tot:.2f})" if tot != y["eps"][0] else "")
                         + f", net revenues ${y['sales'][0]:,.0f}M, {y['shares'][0]:,.0f}M diluted shares (the 10-K replaces them)")}
            if quarter == "Q4 FY10":           # the first filing that prints FY2009 without the frozen pizza business
                assert (y["eps"][1], y["sales"][1]) == (1.89, 38754)
                facts["restatements"].append({
                    "published": pub, "source": src, "eps": {"2009": y["eps"][1]}, "revenue_usd_b": {"2009": round(y["sales"][1] / 1000, 3)},
                    "rows": [yr_rows["eps"], yr_rows["sales"]],
                    "why": "FY09 $1.89 diluted from continuing operations and net revenues $38,754M without the North American frozen pizza business "
                           "(sold on 2010-03-01), as the Q4 FY10 release first prints them; earlier years keep the business (a seam)"})
            if quarter == "Q4 FY12":           # FY2011 on the same basis, as the 8-K of 2012-10-05 already had it
                assert (y["eps"][1], y["sales"][1]) == (0.97, 35810)
        prints.append(p)

    # ── the 10-Ks and the two 8-Ks that carry annual figures ──
    TENK = {2009: ("0001193125-10-040106", "2010-02-25", f"accepted 2010-02-25 11:55 ET, {DAY}"),
            2010: ("0001193125-11-048979", "2011-02-28", f"accepted 2011-02-28 10:44 ET, {DAY}"),
            2011: ("0001193125-12-080318", "2012-02-27", f"accepted 2012-02-27 10:45 ET, {DAY}"),
            2012: ("0001193125-13-073227", "2013-02-25", f"accepted 2013-02-25 11:38 ET, {DAY}")}
    K = {fy: F(v[0], "10-K__*.rows.txt") for fy, v in TENK.items()}
    US = ["U.S. Beverages", "U.S. Cheese", "U.S. Convenient Meals", "U.S. Grocery", "U.S. Snacks", "Canada & N.A. Foodservice", "Kraft Foods Europe",
          "Kraft Foods Developing Markets"]

    def segs(f, names, total, start=0):
        """The first run of rows whose latest year sums to the company's net revenues."""
        for i in range(start, len(f.lines)):
            if f.lines[i].startswith(names[0] + " | "):
                pick = [next((x for x in f.lines[i:i + len(names) + 4] if x.startswith(nm + " | ")), None) for nm in names]
                if all(pick) and all(len(nums(x)) >= 3 for x in pick) and sum(nums(x)[0] for x in pick) == total:
                    for x in pick:
                        record(f.files, x)
                    return [[nm, round(nums(x)[0] / 1000, 3), g1(nums(x)[1], nums(x)[0])] for nm, x in zip(names, pick)], pick
        raise AssertionError((f.acc, "no segment table sums to", total))

    pv = facts["history_vintages"][-1]                   # the 8-K of 2009-11-03: FY1999-FY2008
    assert pv["published"] == "2009-11-04"
    table = {y: dict(eps=pv["eps_normalized"][y], net=pv["eps_gaap"][y], rev=pv["revenue_usd_b"][y], sh=pv["diluted_shares_m"][y],
                     om=pv["op_margins"][y], src=(pv["eps_sources"][y], pv["revenue_sources"][y], pv["shares_sources"][y])) for y in pv["eps_normalized"]}
    line0 = "packaged food: snacks (biscuits, chocolate and, with Cadbury, gum and candy), beverages, cheese, convenient meals and grocery products"
    TEXT = {
        2009: ("packaged food: snacks (biscuits and chocolate), beverages, cheese, convenient meals and grocery products; Cadbury acquired in February 2010; "
               "the North American frozen pizza business agreed to be sold",
               "We manufacture and market packaged food products, including snacks, beverages, cheese, convenient meals and various packaged grocery "
               "products, in approximately 160 countries.", "We operate in a highly competitive industry, which may affect our profitability.",
               ["On January 4, 2010, we entered into an agreement to sell the assets of our North American frozen pizza business"],
               "from FY05 on the 2009 basis with the North American frozen pizza business; the Post cereals business discontinued from FY04, so FY03 and "
               "earlier keep it: a seam"),
        2010: (line0 + "; the North American frozen pizza business sold in March 2010",
               "We manufacture and market packaged food products, including snacks, beverages, cheese, convenient meals and various packaged grocery "
               "products.", "We operate in a highly competitive industry.", [],
               "the North American frozen pizza business discontinued from FY06, so FY05 and earlier keep it, and FY03 and earlier keep the Post cereals "
               "business: seams"),
        2011: (line0 + "; the North American grocery business planned to be spun off",
               "We manufacture and market packaged food products, including snacks, beverages, cheese, convenient meals and various packaged grocery "
               "products.", "We operate in a highly competitive industry.",
               ["On August 4, 2011, we announced that our Board of Directors intends to create two independent public companies"],
               "the North American frozen pizza business discontinued from FY06, so FY05 and earlier keep it, and FY03 and earlier keep the Post cereals "
               "business: seams"),
    }
    vint = facts["history_vintages"]
    for fy, (acc, pub, filed) in list(TENK.items())[:3]:
        f = K[fy]
        src = add_source(("10-K", fy), pub, filed, f"Kraft Foods Inc. FY{fy} 10-K", acc, "the five-year selected financial data; history vintage")
        hdr_rx = r"^%d \| %d \| %d \| %d \| %d$" % tuple(fy - k for k in range(5))
        i = f.index(hdr_rx)
        years = [int(x) for x in f.row(hdr_rx, i)[0].split(" | ")]
        j = f.index(r"^Diluted EPS attributable to Kraft Foods:", i)
        rows, S = {}, {}
        for k, (rx, s, e) in {"sales": (r"^Net revenues \|", i, i + 8), "cogs": (r"^Cost of sales \|", i, i + 8), "oi": (r"^Operating income \|", i, i + 9),
                              "ebt": (r"^Earnings from continuing operations ?before income taxes \|", i, i + 11),
                              "tax": (r"^Provision for income taxes \|", i, i + 12), "eps": (r"^Continuing operations \|", j, j + 2),
                              "net": (r"^Net earnings attributable to Kraft Foods \|", j, j + 4),
                              "shares": (r"^Weighted-average shares ?- ?[Dd]iluted \|", i, i + 34)}.items():
            rows[k], v = f.row(rx, s, end=e)
            assert len(v) == 5, (fy, k, rows[k])
            S[k] = dict(zip(years, v))
        for y in years:
            table[str(y)] = dict(eps=S["eps"][y], net=S["net"][y], rev=round(S["sales"][y] / 1000, 3), sh=S["shares"][y],
                                 om=mg(S["oi"][y], S["sales"][y]), src=(src, src, src))
        yrs = [str(y) for y in range(fy - 9, fy + 1)]
        T = {y: table[y] for y in yrs}
        assert "cyclical" not in f.text.lower(), (fy, "cyclical")
        assert "cloud comput" not in f.text.lower() and not re.search(r"\bcloud\b", f.text.lower()), (fy, "cloud")
        bl, q1, q2, extra, basis = TEXT[fy]
        for x in [q1, q2] + extra:
            f.quote(x)
        ol, ov = f.row(r"^Net cash provided by operating activities \|", nth=-1)
        cl, cv = f.row(r"^Capital expenditures \| \(")
        if fy < 2011:
            tl = f.row(r"^Repurchase of Common Stock \| ")[0]
            assert nums_dash(tl)[0] == 0, tl
            cash = f"no share repurchases in FY{fy % 100:02d} (the statement of cash flows)"
        else:
            tl = f.quote("There are currently no share repurchase programs authorized by our Board of Directors.")
            cash = "no share repurchase program authorized (the FY2011 10-K)"
        lab = f"FY{fy % 100:02d}"
        sv, oi, ebt, tax, cg = (S[k][fy] for k in ("sales", "oi", "ebt", "tax", "cogs"))
        gr, grows = segs(f, US, sv)
        vint.append({
            "published": pub, "sources": [src], "basis": "with_grocery", "company": KFT, "exchange": "NYSE", "symbol": "KFT", "business_line": bl,
            "doc": f"FY{fy} 10-K", "fy_label": lab, "fiscal_year_ends": {y: f"{y}-12-31" for y in yrs},
            "eps_normalized": {y: T[y]["eps"] for y in yrs}, "eps_gaap": {y: T[y]["net"] for y in yrs},
            "eps_sources": {y: T[y]["src"][0] for y in yrs}, "eps_excluded": {}, "revenue_usd_b": {y: T[y]["rev"] for y in yrs},
            "revenue_sources": {y: T[y]["src"][1] for y in yrs}, "diluted_shares_m": {y: T[y]["sh"] for y in yrs},
            "shares_sources": {y: T[y]["src"][2] for y in yrs}, "pe_window_start": "2001-06-13", "op_margins": {y: T[y]["om"] for y in yrs},
            "prev_fy_op_margin": mg(oi, sv), "prev_fy_op_margin_note": f"{lab} operating income ${oi:,.0f}M / net revenues ${sv:,.0f}M (FY{fy} 10-K)",
            "check_pretax_margin": mg(ebt, sv),
            "check_pretax_note": f"{lab} earnings before income taxes ${ebt:,.0f}M / net revenues ${sv:,.0f}M (FY{fy} 10-K)",
            "tax_rate": round(tax / ebt, 4), "tax_note": f"{lab} income taxes ${tax:,.0f}M / earnings before income taxes ${ebt:,.0f}M (FY{fy} 10-K)",
            "prev_fy_sales_growth": g1(S["sales"][fy - 1], sv), "gross_margin": mg(sv - cg, sv),
            "normalization": f"diluted GAAP EPS from continuing operations, each year from the latest filing that reports it: the FY{fy} 10-K's five years, "
                             f"earlier years from earlier filings ({basis}); the company's EPS without listed items is not used (it removes costs booked in "
                             "several years)",
            "shares_note": "diluted weighted average shares, millions, each year from the latest filing that reports it"
                           + ("; 1,455M before the June 2001 initial public offering" if fy - 9 <= 2000 else ""),
            "margin_signal_name": "Operating margin change", "kind": "DURABLE", "kind_text": "A branded packaged food company",
            "why": f"'{q1}' '{q2}' (the FY{fy} 10-K, which does not call the business cyclical, so DURABLE, label only)",
            "groups": gr, "groups_basis": f"{lab} segment net revenues (FY{fy} 10-K)", "group_rows": grows,
            "fcf_b": round((ov[0] + cv[0]) / 1000, 2), "fcf_label": lab,
            "fcf_note": f"net cash provided by operating activities ${ov[0]:,.0f}M less capital expenditures ${-cv[0]:,.0f}M (the statement of cash flows)",
            "cash_return_text": cash, "rows": {**rows, "cfo": ol, "capex": cl, "buyback": tl}})
        if fy == 2011:
            vint[-1]["cloud_note"] = "the FY2011 10-K does not contain the word cloud"

    # ── the 8-K of 2012-10-05: FY2009-FY2011 without Kraft Foods Group ('Mondelēz International Continuing Operations') ──
    acc = "0001193125-12-416762"
    f = F(acc, "EX-99.1__*.rows.txt")
    src = add_source(("8-K", "2012-10-08"), "2012-10-08", late("2012-10-05 16:05", "2012-10-08"),
                     "Mondelēz International, Inc. 8-K: unaudited pro forma financial information, the spin-off of Kraft Foods Group (Items 2.01, 9.01)", acc,
                     "FY2009-FY2011 net revenues, earnings and diluted EPS from continuing operations without Kraft Foods Group; history vintage")
    S, rows = {}, {}
    for y in (2011, 2010, 2009):
        i = f.index(r"^For the Year Ended December 31, %d$" % y)
        col = 2                                  # Historical | KFG Discontinued Operation | Continuing Operations (| Pro Forma ... in 2011)
        got = {}
        for k, rx in {"sales": r"^Net revenues \|", "gm": r"^Gross profit \|", "oi": r"^Operating income \|", "ebt": r"^Earnings before income taxes \|",
                      "tax": r"^Provision for income taxes \|", "ni": r"^Net earnings from continuing operations \|"}.items():
            rows[f"{k}_{y}"], v = f.row(rx, i, end=i + 26)
            assert v[0] - v[1] == v[col], (y, k, v)
            got[k] = v[col]
        rows[f"eps_{y}"], v = f.row(r"^Diluted earnings per share from continuing operations \|", i, end=i + 26)
        rows[f"shares_{y}"], w = f.row(r"^Diluted \| ", i, end=i + 30)
        got.update(eps_printed=v[1], eps_total=v[0], sh=w[0], eps=round(got["ni"] / w[0] + 1e-9, 2))
        S[y] = got
    # the 2009 and 2010 columns print the per-share figure and earnings / shares gives it; 2011's printed $1.02 has pro forma adjustments in it
    assert [S[y]["eps"] for y in (2009, 2010, 2011)] == [0.57, 0.38, 0.97] and [S[y]["eps_printed"] for y in (2009, 2010, 2011)] == [0.57, 0.38, 1.02]
    kft11 = vint[-1]
    y = S[2011]
    note10 = ("the Cadbury integration ($0.29), acquisition-related ($0.21) and U.S. health care tax ($0.08) charges the Q4 FY10 release lists for the year "
              "exceed $0.38 (under half of the $0.96 without them), and no figure leaving out only them was published")
    r10 = relf["Q4 FY10"].row(r"^- Continuing operations \| 1\.44 \| 0\.29 \| 0\.21 \| 0\.08 \| 2\.02")[0]
    snack_line = "snacks (biscuits, chocolate, gum and candy), coffee, powdered beverages, cheese and grocery products"
    q1 = "We operate in a highly competitive industry."
    dfacts = {
        "published": "2012-10-08", "sources": [src], "basis": "snacks", "company": MDLZ, "exchange": "NASDAQ", "symbol": "MDLZ",
        "business_line": snack_line + "; the North American grocery business (Kraft Foods Group) spun off on 2012-10-01", "doc": "8-K of 2012-10-05",
        "fy_label": "FY11", "fiscal_year_ends": {str(k): f"{k}-12-31" for k in (2009, 2011)},
        "eps_normalized": {"2009": 0.57, "2011": 0.97}, "eps_gaap": {str(k): S[k]["eps_total"] for k in (2009, 2010, 2011)},
        "eps_sources": {"2009": src, "2011": src}, "eps_excluded": {"2010": {"eps": 0.38, "why": note10, "row": r10}},
        "revenue_usd_b": {str(k): round(S[k]["sales"] / 1000, 3) for k in (2009, 2010, 2011)}, "revenue_sources": {str(k): src for k in (2009, 2010, 2011)},
        "diluted_shares_m": {str(k): S[k]["sh"] for k in (2009, 2010, 2011)}, "shares_sources": {str(k): src for k in (2009, 2010, 2011)},
        "pe_window_start": "2001-06-13", "op_margins": {str(k): mg(S[k]["oi"], S[k]["sales"]) for k in (2009, 2011)},
        "prev_fy_op_margin": mg(y["oi"], y["sales"]),
        "prev_fy_op_margin_note": f"FY11 operating income ${y['oi']:,.0f}M / net revenues ${y['sales']:,.0f}M, continuing operations (8-K of 2012-10-05)",
        "check_pretax_margin": mg(y["ebt"], y["sales"]),
        "check_pretax_note": f"FY11 earnings before income taxes ${y['ebt']:,.0f}M / net revenues ${y['sales']:,.0f}M, continuing operations (8-K of 2012-10-05)",
        "tax_rate": round(y["tax"] / y["ebt"], 4),
        "tax_note": f"FY11 income taxes ${y['tax']:,.0f}M / earnings before income taxes ${y['ebt']:,.0f}M, continuing operations (8-K of 2012-10-05)",
        "prev_fy_sales_growth": g1(S[2010]["sales"], y["sales"]), "gross_margin": mg(y["gm"], y["sales"]),
        "normalization": "diluted GAAP EPS from continuing operations without Kraft Foods Group: FY09 $0.57 as printed; FY11 $0.97, the column's $1,718M of net "
                         "earnings over 1,772M diluted shares (the printed $1.02 has pro forma adjustments in it)",
        "shares_note": kft11["shares_note"], "margin_signal_name": "Operating margin change", "kind": "DURABLE",
        "kind_text": "A branded snack food and beverage company",
        "why": f"'{q1}' (the FY2011 10-K, which does not call the business cyclical, so DURABLE, label only)", "cloud_note": kft11["cloud_note"],
        "groups": [["Continuing operations", round(y["sales"] / 1000, 3), g1(S[2010]["sales"], y["sales"])]],
        "groups_basis": "FY11 net revenues without Kraft Foods Group (8-K of 2012-10-05, no segment split)", "group_rows": [rows["sales_2011"]],
        "fcf_b": kft11["fcf_b"], "fcf_label": "FY11", "fcf_note": kft11["fcf_note"] + ", with Kraft Foods Group",
        "cash_return_text": kft11["cash_return_text"], "rows": rows}
    vint.append(dfacts)

    # ── the FY2012 10-K and the 8-K of 2013-04-08 (the five new segments; no consolidated figure moves) ──
    acc, pub, filed = TENK[2012]
    f = K[2012]
    src = add_source(("10-K", 2012), pub, filed, "Mondelēz International, Inc. FY2012 10-K", acc, "the five-year selected financial data; history vintage")
    i = f.index(r"^2012 \| 2011 \| 2010 \| 2009 \| 2008$")
    rows = {}
    f.row(r"^2012 \| 2011 \| 2010 \| 2009 \| 2008$", i)
    rows["sales"], sv = f.row(r"^Net revenues \|", i, end=i + 5)
    rows["eps"], ev = f.row(r"^Per share, diluted \|", i, end=i + 9)
    years = [2012, 2011, 2010, 2009, 2008]
    sales, eps = dict(zip(years, sv)), dict(zip(years, ev))
    assert ev == [0.86, 0.97, 0.38, 0.57, 0.09] and sv == [35015, 35810, 31489, 21559, 22872]
    i = f.index(r"^Net revenues \| 35,015 \| 35,810 \| 31,489$", nth=1)
    st = {}
    for k, rx in {"gm": r"^Gross profit \|", "oi": r"^Operating income \|", "ebt": r"^Earnings from continuing operations before income taxes \|",
                  "tax": r"^Provision for income taxes \|"}.items():
        rows[k], st[k] = f.row(rx, i, end=i + 14)
    j = f.index(r"^Diluted earnings per share attributable to Mondelēz International:", i)
    rows["net"], tot = f.row(r"^Net earnings", j, end=j + 5)
    for w in ("cyclical",):
        assert w not in f.text.lower()
    assert not re.search(r"\bcloud\b", f.text.lower())
    # FY2008: the restructuring and impairment charges of the businesses that stayed, by segment, against the year's earnings on this basis
    k8 = F("0001193125-09-040798", "10-K__*.rows.txt")
    i8 = k8.index(r"^RestructuringCosts \| AssetImpairment")
    kept = [k8.row(rx, i8, end=i8 + 14) for rx in (r"^U\.S\. Snacks \|", r"^European Union \|", r"^Developing Markets \|")]
    ch = sum(v[-1] for _, v in kept)
    ln_e, v_e = f.row(r"^Earnings from continuing operations, net of taxes \| 1,567")
    assert ch == 835 and v_e[-1] == 147
    after = ch * (1 - 755 / 2603)                # at the year's tax rate (FY2008 10-K)
    assert 0.09 / (0.09 + after / 1515) < 0.5
    ex08 = (f"the FY2008 10-K lists ${ch:.0f}M of asset impairment, exit and implementation costs in the segments that stayed (U.S. Snacks, European Union, "
            "Developing Markets) against $147M of earnings from continuing operations, so $0.09 is under half the EPS without them, and no figure "
            "leaving out only them was published")
    r12 = f.quote("Acquisition-related costs | 0.13")
    ex10 = ("the integration ($0.29), acquisition-related ($0.22) and U.S. health care tax ($0.03) charges the FY2012 10-K lists for the year exceed $0.38 "
            "(under half of the $0.92 without them), and the company's $1.06 also carries spin-off interest and pension adjustments, so no figure "
            "leaving out only them was published")
    for x in ("Integration Program costs | 0.29", "Acquisition-related interest and other expense, net | 0.09",
              "U.S. health care legislation impact on deferred taxes | 0.03"):
        f.quote(x)
    gr, grows = segs(f, ["Developing Markets", "Europe", "North America"], 35015)
    ol, ov = f.row(r"^Net cash provided by operating activities \| 3,923 \| 4,520 \| 3,748$")
    cl, cv = f.row(r"^Capital expenditures \| \(")
    b1 = f.quote("We manufacture and market primarily snack food and beverage products, including biscuits, chocolate, gum & candy, beverages and various cheese "
                 "& grocery products.")
    f.quote(q1)
    nb = f.quote("There are currently no share repurchase programs authorized by our Board of Directors.")
    oi, ebt, tax = st["oi"][0], st["ebt"][0], st["tax"][0]
    sh = {"2012": 1789, "2011": 1772, "2010": 1720}
    rows["shares"], v = f.row(r"^Diluted \| 1,789 \| 1,772 \| 1,720$") if any(re.match(r"^Diluted \| 1,789 \| 1,772 \| 1,720$", x) for x in f.lines) else \
        f.row(r"^.*[Dd]iluted.* \| 1,789 \| 1,772 \| 1,720$")
    vk = {
        "published": pub, "sources": [src], "basis": "snacks", "company": MDLZ, "exchange": "NASDAQ", "symbol": "MDLZ",
        "business_line": snack_line + "; the North American grocery business (Kraft Foods Group) spun off on 2012-10-01", "doc": "FY2012 10-K",
        "fy_label": "FY12", "fiscal_year_ends": {str(k): f"{k}-12-31" for k in (2009, 2011, 2012)},
        "eps_normalized": {str(k): eps[k] for k in (2009, 2011, 2012)},
        "eps_gaap": {str(k): x for k, x in zip((2012, 2011, 2010), tot)}, "eps_sources": {str(k): src for k in (2009, 2011, 2012)},
        "eps_excluded": {"2008": {"eps": eps[2008], "why": ex08, "row": " / ".join(x for x, _ in kept) + " / " + ln_e},
                         "2010": {"eps": eps[2010], "why": ex10, "row": r12}},
        "revenue_usd_b": {str(k): round(x / 1000, 3) for k, x in sorted(sales.items())}, "revenue_sources": {str(k): src for k in sorted(sales)},
        "diluted_shares_m": dict(sorted(sh.items())), "shares_sources": {k: src for k in sorted(sh)}, "pe_window_start": "2001-06-13",
        "op_margins": {str(k): mg(o, sales[k]) for k, o in zip((2012, 2011), st["oi"])}, "prev_fy_op_margin": mg(oi, sales[2012]),
        "prev_fy_op_margin_note": f"FY12 operating income ${oi:,.0f}M / net revenues ${sales[2012]:,.0f}M (FY2012 10-K)",
        "check_pretax_margin": mg(ebt, sales[2012]),
        "check_pretax_note": f"FY12 earnings before income taxes ${ebt:,.0f}M / net revenues ${sales[2012]:,.0f}M (FY2012 10-K)",
        "tax_rate": round(tax / ebt, 4), "tax_note": f"FY12 income taxes ${tax:,.0f}M / earnings before income taxes ${ebt:,.0f}M (FY2012 10-K)",
        "prev_fy_sales_growth": g1(sales[2011], sales[2012]), "gross_margin": mg(st["gm"][0], sales[2012]),
        "normalization": "diluted GAAP EPS from continuing operations without Kraft Foods Group, as the FY2012 10-K prints them for FY09, FY11 and FY12; the "
                         "company's Operating EPS is not used (it removes costs booked in several years)",
        "shares_note": "diluted weighted average shares, millions, each year from the latest filing that reports it",
        "margin_signal_name": "Operating margin change", "kind": "DURABLE", "kind_text": "A branded snack food and beverage company",
        "why": f"'{b1}' '{q1}' (the FY2012 10-K, which does not call the business cyclical, so DURABLE, label only)",
        "cloud_note": "the FY2012 10-K does not contain the word cloud", "groups": gr, "groups_basis": "FY12 segment net revenues (FY2012 10-K)",
        "group_rows": grows, "fcf_b": round((ov[0] + cv[0]) / 1000, 2), "fcf_label": "FY12",
        "fcf_note": f"net cash provided by operating activities ${ov[0]:,.0f}M less capital expenditures ${-cv[0]:,.0f}M (the statement of cash flows, with "
                    "Kraft Foods Group to 2012-10-01)",
        "cash_return_text": "no share repurchase program authorized (the FY2012 10-K)", "rows": {**rows, "cfo": ol, "capex": cl, "buyback": nb}}
    vint.append(vk)
    acc = "0001193125-13-145158"
    f = F(acc, "EX-99.1__*.rows.txt")
    src5 = add_source(("8-K", "2013-04-08"), "2013-04-08", f"accepted 2013-04-08 09:15 ET, {OPEN}",
                      "Mondelēz International, Inc. 8-K: 2010-2012 results on the five segments of 2013 (Item 7.01)", acc, "FY2012 net revenues by the new segments")
    names5 = ["Latin America", "Asia Pacific", "Eastern Europe, Middle East & Africa", "Europe", "North America"]
    i12, i11 = f.index(r"^Net Revenues - As Revised$"), f.index(r"^Net Revenues - As Revised$", nth=1)
    gr, grows = [], []
    for nm in names5:
        l12, v12 = f.row("^" + re.escape(nm) + r" \|", i12, end=i12 + 7)
        l11, v11 = f.row("^" + re.escape(nm) + r" \|", i11, end=i11 + 7)
        gr.append([nm, round(v12[-1] / 1000, 3), g1(v11[-1], v12[-1])])
        grows += [l12, l11]
    assert round(sum(x[1] for x in gr), 3) == 35.015, gr
    v5 = copy.deepcopy(vk)
    v5.update(published="2013-04-08", sources=[src5, src], groups=gr, group_rows=grows,
              groups_basis="FY12 net revenues on the five segments of 2013 (8-K of 2013-04-08)")
    vint.append(v5)

    # ── guides ──
    rel = {p["quarter"]: p for p in prints if p["quarter"] in relf}
    E8 = {}
    for key, acc, pub, filed, title in [
            ("2010-01-12", "0001193125-10-005275", "2010-01-13", late("2010-01-12 19:30", "2010-01-13"),
             "Kraft Foods Inc. 8-K: 2009 EPS guidance raised (Items 2.02, 7.01)"),
            ("2012-01-17", "0001193125-12-013214", "2012-01-17", f"accepted 2012-01-17 11:35 ET, {DAY}",
             "Kraft Foods Inc. 8-K: preliminary 2011 results (Item 2.02)"),
            ("2012-09-06", "0001193125-12-382930", "2012-09-07", late("2012-09-06 16:12", "2012-09-07"),
             "Kraft Foods Inc. 8-K: the outlook of the company without the grocery business, an investor day (Item 7.01)")]:
        E8[key] = (pub, add_source(("8-K", key), pub, filed, title, acc, "organic net revenue and EPS guidance"), f"8-K of {key}", F(acc))
    BOUND = "a one-sided bound, no figure (the last numeric figure for the year, if any, stands)"
    OPW = "the company's EPS without the costs it lists, not a GAAP figure"
    guides = facts["guides"]
    n0 = len(guides)

    def G(kind, at, fy, quote, **kw):
        pub, src, doc, f = (rel[at]["published"], rel[at]["source"], f"{at} release", relf[at]) if at in rel else E8[at]
        guides.append({"kind": kind, "fy": fy, "published": pub, "source": src, "doc": doc, "quote": f.quote(quote),
                       "basis": "snacks" if fy >= 2013 else "with_grocery", **kw})

    G("eps_bound", "2010-01-12", 2009, "increased its guidance for 2009 diluted earnings per share to at least $2.00 versus the previous expectation of at least "
      "$1.97.", why=BOUND, level=2.00)
    G("org_bound", "Q4 FY09", 2010, "In the near term, for its base business, the company continues to target organic net revenue1 growth of 4 percent or more and "
      "the high end of its 7 to 9 percent long-term EPS growth objective.", why=BOUND, level=4)
    G("org_bound", "Q1 FY10", 2010, "The company expects Combined Organic Net Revenue7 growth of at least 4 percent in 2010, driven by approximately 4 percent "
      "organic net revenue growth7 of Kraft Foods’ base business and approximately 5 percent organic net revenue growth of Cadbury.", why=BOUND, level=4)
    G("eps_bound", "Q1 FY10", 2010, "Diluted EPS is expected to be at least $2.35 in 2010.", why=BOUND, level=2.35, ex_items=2.00)
    G("fy_org", "Q2 FY10", 2010, "Kraft Foods adjusted its forecast for 2010 Combined Organic Net Revenue growth to a range of 3 to 4 percent from prior guidance "
      "of at least 4 percent.", org_pct=[3, 4])
    G("op_eps", "Q2 FY10", 2010, "The company also confirmed its guidance for 2010 operating earnings per share of at least $2.00.", why=OPW, level=[2.00, 2.00])
    s = "Kraft Foods confirmed its 2010 guidance for Combined Organic Net Revenue1 growth in a range of 3 to 4 percent and Operating EPS1 of at least $2.00."
    G("fy_org", "Q3 FY10", 2010, s, org_pct=[3, 4])
    G("op_eps", "Q3 FY10", 2010, s, why=OPW, level=[2.00, 2.00])
    s = ("The company expects to deliver organic net revenue growth of at least 5 percent, or approximately 4 percent excluding the impact of accounting calendar "
         "changes, and Operating EPS growth of 11 to 13 percent.")
    G("fy_org", "Q4 FY10", 2011, s, org_pct=[4, 4])
    G("op_eps", "Q4 FY10", 2011, s, why=OPW, level=[round(2.02 * 1.11, 2), round(2.02 * 1.13, 2)])
    s = ("the company now expects to deliver organic net revenue growth of at least 4 percent, excluding the impact of accounting calendar changes, and Operating "
         "EPS of at least $2.20.")
    G("org_bound", "Q1 FY11", 2011, s, why=BOUND, level=4)
    G("op_eps", "Q1 FY11", 2011, s, why=OPW, level=[2.20, 2.20])
    s = ("The company increased its expectations for organic net revenue growth from at least 4 percent to at least 5 percent, and Operating EPS from at least "
         "$2.20 to at least $2.25.")
    G("org_bound", "Q2 FY11", 2011, s, why=BOUND, level=5)
    G("op_eps", "Q2 FY11", 2011, s, why=OPW, level=[2.25, 2.25])
    s = ("the company revised its organic revenue guidance for 2011 to at least 6 percent from at least 5 percent and increased its Operating EPS guidance to at "
         "least $2.27 from at least $2.25.")
    G("org_bound", "Q3 FY11", 2011, s, why=BOUND, level=6)
    G("op_eps", "Q3 FY11", 2011, s, why=OPW, level=[2.27, 2.27])
    G("fy_org", "2012-01-17", 2011, "Organic Net Revenue is expected to increase approximately 6.5 percent, compared to a previous outlook of at least 6 percent",
      org_pct=[6.5, 6.5])
    G("eps_bound", "2012-01-17", 2011, "Diluted earnings per share are expected to be at least $1.95.", why=BOUND, level=1.95, ex_items=2.28)
    G("fy_org", "Q4 FY11", 2012, "In 2012, Kraft Foods expects to deliver Organic Net Revenue growth of approximately 5 percent", org_pct=[5, 5])
    G("op_eps", "Q4 FY11", 2012, "Operating EPS is expected to grow at least 9 percent on a constant currency basis", why=OPW,
      level=[round(2.29 * 1.09, 2)] * 2)
    s = "We continue to expect 2012 Organic Net Revenue growth of approximately 5 percent and Operating EPS growth of at least 9 percent on a constant currency basis."
    G("fy_org", "Q1 FY12", 2012, s, org_pct=[5, 5])
    G("op_eps", "Q1 FY12", 2012, s, why=OPW, level=[round(2.29 * 1.09, 2)] * 2)
    s = ("Our first half results are on-track with our previous annual guidance of Organic Net Revenue growth of approximately 5 percent and Operating EPS growth of "
         "at least 9 percent on a constant currency basis")
    G("fy_org", "Q2 FY12", 2012, s, org_pct=[5, 5])
    G("op_eps", "Q2 FY12", 2012, s, why=OPW, level=[round(2.29 * 1.09, 2)] * 2)
    s = ("For 2013, we expect to deliver results that are consistent with our long-term profile, specifically, organic net revenue growth of 5 to 7 percent and "
         "Operating EPS of $1.50 to $1.55")
    G("fy_org", "2012-09-06", 2013, s, org_pct=[5, 7])
    G("op_eps", "2012-09-06", 2013, s, why=OPW, level=[1.50, 1.55])
    s = ("we are reaffirming our 2013 Organic Net Revenue growth outlook to be at the low end of our long-term growth target of 5 to 7 percent, and Operating EPS1 to "
         "be $1.50 to $1.55")
    G("fy_org", "Q3 FY12", 2013, s, org_pct=[5, 7])
    G("op_eps", "Q3 FY12", 2013, s, why=OPW, level=[1.50, 1.55])
    G("fy_org", "Q4 FY12", 2013, "are reaffirming our 2013 Organic Net Revenue growth outlook to be at the low end of our long-term growth target of 5 to 7 percent.",
      org_pct=[5, 7])
    G("op_eps", "Q4 FY12", 2013, "we’re increasing our Operating EPS guidance to $1.52 - $1.57", why=OPW, level=[1.52, 1.57])
    G("fy_org", "Q1 FY13", 2013, "we remain on track to deliver Organic Net Revenue growth at the low end of our long-term growth target of 5 to 7 percent.",
      org_pct=[5, 7])
    G("op_eps", "Q1 FY13", 2013, "raises Operating EPS guidance to $1.55 – $1.60", why=OPW, level=[1.55, 1.60])
    G("fy_org", "Q2 FY13", 2013, "We continue to expect to deliver Organic Net Revenue growth at the low-end of our long term target range of 5 to 7 percent",
      org_pct=[5, 7])
    G("op_eps", "Q2 FY13", 2013, "Adjusted EPS guidance of $1.55-$1.60", why=OPW, level=[1.55, 1.60])
    G("fy_org", "Q3 FY13", 2013, "The company lowered its 2013 Organic Net Revenue growth outlook to approximately 4 percent from its previous guidance of the low "
      "end of 5 to 7 percent", org_pct=[4, 4])
    G("op_eps", "Q3 FY13", 2013, "Company raises 2013 Adjusted EPS guidance to $1.57-$1.62", why=OPW, level=[1.57, 1.62])
    assert guides[:n0] == base["guides"] and all(x["published"] <= y["published"] for x, y in zip(guides, guides[1:]))

    # ── dividends: the first filing read that states a rate for the share as it trades ──
    s_ = add_source(("10-Q", "Q3 FY12"), "2012-11-08", f"accepted 2012-11-08 11:09 ET, {DAY}", "Mondelēz International, Inc. Q3 FY12 10-Q", "0001193125-12-459504",
                    "the dividend rate after the spin-off, $0.52 a year")
    facts["dividends"].append({
        "published": "2012-11-08", "source": s_, "quarterly": 0.13, "basis": "snacks",
        "quote": F("0001193125-12-459504", "10-Q__*.rows.txt").quote("Subsequent to distributing Kraft Foods Group, we expect to pay an annualized dividend rate of "
                                                                     "$0.52."), "note": "$0.52 a year expected after the spin-off (Q3 FY12 10-Q)"})
    s_ = add_source(("8-K", "2013-08-08d"), "2013-08-08", late("2013-08-07 16:09", "2013-08-08"),
                    "Mondelēz International, Inc. 8-K: dividend and share repurchase authorization raised (Item 8.01)", "0001193125-13-324160",
                    "the quarterly dividend rate, $0.14; the $6 billion repurchase authorization")
    fd = F("0001193125-13-324160", "EX-99.1__*.rows.txt")
    facts["dividends"].append({"published": "2013-08-08", "source": s_, "quarterly": 0.14, "basis": "snacks",
                               "quote": fd.quote("The Board also declared a regular quarterly dividend of $0.14 per common share of Class A stock"),
                               "note": "$0.14 a quarter (8-K of 2013-08-07)"})

    # ── the listing, the name and the distribution ──
    s1 = add_source(("8-K", "2012-06-08"), "2012-06-08", f"accepted 2012-06-08 09:07 ET, {OPEN}", "Kraft Foods Inc. 8-K: the listing moves to NASDAQ (Item 3.01)",
                    "0001193125-12-264319", "the NASDAQ listing from 2012-06-26")
    F("0001193125-12-264319", "8-K__*.rows.txt").quote("to commence trading on or about June 26, 2012")
    s2 = add_source(("8-K", "2012-09-14"), "2012-09-14", f"accepted 2012-09-14 08:37 ET, {OPEN}",
                    "Kraft Foods Inc. 8-K: trading of the two companies' shares through the spin-off (Item 8.01)", "0001193125-12-391742",
                    "the symbol MDLZ from 2012-10-02")
    F("0001193125-12-391742", "EX-99.1__*.rows.txt").quote("will start “regular-way” trading on Oct. 2, 2012, on The NASDAQ Global Select Market under the ticker "
                                                          "symbol “MDLZ.”")
    facts["listings"] += [
        {"published": "2012-06-08", "effective": "2012-06-26", "source": s1, "exchange": "NASDAQ", "symbol": "KFT",
         "note": "The NASDAQ Global Select Market from 2012-06-26 (8-K of 2012-06-08); the New York Stock Exchange before"},
        {"published": "2012-09-14", "effective": "2012-10-02", "source": s2, "exchange": "NASDAQ", "symbol": "MDLZ",
         "note": "The NASDAQ Global Select Market; the symbol MDLZ from 2012-10-02 (8-K of 2012-09-14)"}]
    fx = F("0001193125-12-411522", "8-K__*.rows.txt")
    s3 = add_source(("8-K", "2012-10-02"), "2012-10-02", late("2012-10-01 17:12", "2012-10-02"),
                    "Mondelēz International, Inc. 8-K: the spin-off of Kraft Foods Group completed; the change of name (Items 1.01, 2.01, 5.03)",
                    "0001193125-12-411522", "the spin-off, effective after the close of 2012-10-01, and the company's name")
    fx.quote("to change our name to Mondelēz International, Inc.")
    facts["company_names"].append({"published": "2012-10-02", "effective": "2012-10-02", "source": s3, "name": MDLZ})
    facts["distributions"].append({
        "published": "2012-10-02", "effective": "2012-10-02", "source": s3, "name": "Kraft Foods Group, Inc.", "terms": "one share for every three",
        "basis_before": "with_grocery", "basis_after": "snacks", "yahoo_cash": 14.173,
        "quote": fx.quote("Effective as of 5 p.m. (EDT) on October 1, 2012, Mondelēz International, Inc. (formerly Kraft Foods Inc.) completed the previously "
                          "announced spin-off of our North American grocery business, Kraft Foods Group, Inc., to our shareholders")})

    # ── announced and closed deals (text only): each from its first company filing until the next history vintage ──
    deals = []

    def D(topic, acc, pub, filed, title, quote, text, pat="*.rows.txt", key=None):
        s = sid.get(key) or add_source(("deal", topic, pub), pub, filed, title, acc, text)
        deals.append({"topic": topic, "published": pub, "source": s, "quote": F(acc, pat).quote(quote), "text": text})
    D("pizza", "0001193125-10-002085", "2010-01-07", late("2010-01-06 17:07", "2010-01-07"),
      "Kraft Foods Inc. 8-K: agreement to sell the frozen pizza business to Nestlé (Items 1.01, 8.01)",
      "Kraft Foods has agreed to sell the assets of its frozen pizza products and certain related frozen food products business (the “Business”) to Nestlé for $3.7 "
      "billion in cash", "the North American frozen pizza business is agreed to be sold for $3.7 billion")
    D("cadbury", "0001193125-10-008327", "2010-01-20", late("2010-01-19 19:58", "2010-01-20"),
      "Kraft Foods Inc. 8-K: the recommended final offer for Cadbury plc (Items 1.01, 7.01)", "to finance the proposed acquisition of Cadbury plc",
      "the offer for Cadbury plc is recommended by its board, pending")
    D("cadbury", "0001193125-10-020807", "2010-02-04", late("2010-02-03 16:25", "2010-02-04"),
      "Kraft Foods Inc. 8-K: the offer for Cadbury unconditional (Item 2.01)", "our recommended final offer is unconditional in all respects",
      "the offer for Cadbury plc became unconditional on 2010-02-02")
    D("pizza", "0001181431-10-013041", "2010-03-03", late("2010-03-02 16:33", "2010-03-03"), "Kraft Foods Inc. 8-K: the pizza sale completed (Item 8.01)",
      "completed the sale of the assets of our frozen pizza products and certain related frozen food products business to Nestle USA, Inc. for $3.7 billion in cash",
      "the North American frozen pizza business was sold on 2010-03-01 for $3.7 billion")
    D("separation", "0001193125-11-209127", "2011-08-04", f"accepted 2011-08-04 06:18 ET, {OPEN}",
      "Kraft Foods Inc. 8-K: the intent to create two public companies (Item 7.01)",
      "today announced that its Board of Directors intends to create two independent public companies",
      "the company intends to spin off its North American grocery business to shareholders")
    D("separation", "0001193125-12-331898", "2012-08-03", None, None, "The company intends to spin-off to its shareholders its North American grocery business, "
      "Kraft Foods Group, Inc. The spin-off is expected to occur at 5 p.m. EDT on Oct. 1, 2012.",
      "the spin-off of the North American grocery business, Kraft Foods Group, is expected on October 1, 2012, one of its shares for every three", "EX-99.1__*.rows.txt",
      ("rel", "Q2 FY12"))
    D("buyback", "0001181431-13-016825", "2013-03-14", f"accepted 2013-03-14 09:14 ET, {OPEN}",
      "Mondelēz International, Inc. 8-K: a share repurchase program (Item 8.01)",
      "authorized the repurchase of up to the lesser of 40 million shares or $1.2 billion of Mondelez International’s Class A Common Stock",
      "the Board authorized share repurchases of up to $1.2 billion")
    D("buyback", "0001193125-13-324160", "2013-08-08", None, None,
      "The company is now authorized to repurchase up to $6 billion of Mondelēz International Class A Common Stock through 2016",
      "the share repurchase authorization is $6 billion through 2016", "EX-99.1__*.rows.txt", ("8-K", "2013-08-08d"))
    facts["deals"] = deals

    # ── the one-off tests: reported EPS over the EPS without the items each filing lists (under half: distorted) ──
    r11 = relf["Q4 FY11"].quote("Operating EPS for the Twelve Months Ended December 31, 2011 (Non-GAAP) | 2.29 | 13.4%")
    r12_ = relf["Q4 FY12"].quote("Operating EPS for the Twelve Months Ended December 31, 2012 (Non-GAAP) | 1.39 | 0.7%")
    r09 = K[2009].row(r"^Asset impairment and exit costs(, net)? \|")[0]
    t = facts["one_off_tests"]
    t["rows_2010"] = [r09, r10, r11, r12_] + [x for x, _ in kept]
    t["tests_2010"] = {
        "2009 with_grocery": {"eps": 2.03, "listed": "a net credit of asset impairment and exit costs", "distorted": False},
        "2010 with_grocery": {"eps": 1.44, "without_items": 2.02, "share": round(1.44 / 2.02, 2), "distorted": False},
        "2011 with_grocery": {"eps": 1.99, "without_items": 2.29, "share": round(1.99 / 2.29, 2), "distorted": False},
        "2008 snacks": {"eps": 0.09, "listed_m": ch, "share": round(0.09 / (0.09 + after / 1515), 2), "distorted": True},
        "2010 snacks": {"eps": 0.38, "without_items": 0.92, "share": round(0.38 / 0.92, 2), "distorted": True},
        "2011 snacks": {"eps": 0.97, "without_items": 1.38, "share": round(0.97 / 1.38, 2), "distorted": False},
        "2012 snacks": {"eps": 0.86, "without_items": 1.39, "share": round(0.86 / 1.39, 2), "distorted": False}}
    for k, x in t["tests_2010"].items():
        assert "share" not in x or (x["share"] < 0.5) == x["distorted"], (k, x)

    # ── every earlier fact unchanged ──
    for k, x in base.items():
        if k in ("_doc",):
            continue
        y = facts[k]
        assert (y[:len(x)] == x) if isinstance(x, list) else all(y[z] == x[z] for z in x) if isinstance(x, dict) else x == y, (k, "an earlier fact changed")
    facts["_doc"] = ("Dated facts for the MDLZ retrospective series (Kraft Foods Inc., KFT, to 2012-10-01; Mondelēz International, Inc., MDLZ, from 2012-10-02), "
                     "2008-2013, generated by retro/generators/mdlz/gen_mdlz.py and gen_mdlz_2010.py from the filings; do not edit by hand. Every value has a "
                     "source and the date it became public.")
    with open(a.out, "w", encoding="utf-8") as fh:
        json.dump(facts, fh, ensure_ascii=False, indent=1)
        fh.write("\n")
    with open(os.path.join(a.filings, "checklist_mdlz_2010.json"), "w", encoding="utf-8") as fh:
        json.dump(CHECK, fh, ensure_ascii=False, indent=1)
    print(f"{a.out}: {len(sources)} sources, {len(prints)} prints, {len(vint)} vintages, {len(facts['restatements'])} restatements, {len(guides)} guides, "
          f"{len(deals)} deals; {sum(map(len, CHECK.values()))} strings to check")


if __name__ == "__main__":
    main()
