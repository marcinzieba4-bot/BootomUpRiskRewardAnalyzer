#!/usr/bin/env python3
"""
Extend retro/facts/MDLZ.json to 2014-2017: Mondelēz International, Inc. (NASDAQ: MDLZ), CIK 1103982.

    python3 -I retro/generators/mdlz/gen_mdlz_2014.py --filings <dir> [--out retro/facts/MDLZ.json]

<dir> is the edgar.py download folder of gen_mdlz.py and gen_mdlz_2010.py, plus
    edgar.py fetch 1103982 <dir> --from 2014-01-01 --to 2018-01-31 --forms 8-K 8-K/A 10-K 10-K/A 10-Q 10-Q/A
gen_mdlz_2010.py is run first into a scratch file; every fact it writes stays unchanged (asserted) and the facts below are appended.

Rules (retro/README.md, "MDLZ 2014-2017"): the section's EPS rule stands (diluted GAAP EPS from continuing operations; Adjusted EPS and the
Adjusted Operating Income margin shown only). Every annual figure, guide and dividend has the basis 'snacks'. FY2015 is out of the EPS history: the
gain on the coffee business transactions is larger than the rest of the year's earnings (the mirror test).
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
from gen_mdlz import CHECK, URL, Filing, g1, mg, nums, record  # noqa: E402

CO = "Mondelēz International, Inc."
usd = lambda x: f"${x:.2f}" if x >= 0 else f"$({-x:.2f})"
usm = lambda x: f"${x:,.0f}M" if x >= 0 else f"$({-x:,.0f})M"


def cells(ln):
    """(the percent cells, the pp cells) of a reconciliation row, signs from the parentheses; a bare number after a pp column is skipped."""
    ln = re.sub(r"\s*\|\s*(\)?)(pp|%)", r"\1\2", ln)
    val = lambda c: (-1 if c.startswith("(") else 1) * float(re.search(r"\d+\.\d", c).group(0))
    cs = [c.strip() for c in ln.split("|")[1:]]
    return [val(c) for c in cs if re.search(r"\d\.\d\)?%$", c)], [val(c) for c in cs if re.search(r"\d\.\d\)?pp$", c)]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--filings", required=True)
    ap.add_argument("--out", default=os.path.join(HERE, "..", "..", "facts", "MDLZ.json"))
    a = ap.parse_args()
    with tempfile.TemporaryDirectory() as t:
        subprocess.run([sys.executable, "-I", os.path.join(HERE, "gen_mdlz_2010.py"), "--filings", a.filings, "--out", os.path.join(t, "b.json")],
                       check=True, stdout=subprocess.DEVNULL)
        base = json.load(open(os.path.join(t, "b.json"), encoding="utf-8"))
    CHECK.update(json.load(open(os.path.join(a.filings, "checklist_mdlz_2010.json"), encoding="utf-8")))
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
    early = lambda t: f"accepted {t} ET, {OPEN}"

    # ── the quarterly releases (8-K Item 2.02, Exhibit 99.1) ──
    # quarter, fy, q, accession, published, acceptance, period, next print, organic %, [volume/mix, price] pp, Adjusted EPS
    REL = [
        ("Q4 FY13", 2013, 4, "0001193125-14-048128", "2014-02-13", late("2014-02-12 16:14", "2014-02-13"), "October - December 2013",
         "Q1 FY14 print (early May)", 2.5, [2.3, 0.2], 0.42),
        ("Q1 FY14", 2014, 1, "0001193125-14-186128", "2014-05-07", early("2014-05-07 07:13"), "January - March 2014",
         "Q2 FY14 print (early August)", 2.8, [0.3, 2.5], 0.39),
        ("Q2 FY14", 2014, 2, "0001193125-14-296981", "2014-08-06", early("2014-08-06 08:09"), "April - June 2014",
         "Q3 FY14 print (early November)", 1.2, [-2.4, 3.6], 0.40),
        ("Q3 FY14", 2014, 3, "0001193125-14-397399", "2014-11-05", early("2014-11-05 08:06"), "July - September 2014",
         "Q4 FY14 print (February)", 2.7, [-3.1, 5.8], 0.50),
        ("Q4 FY14", 2014, 4, "0001193125-15-042892", "2015-02-11", early("2015-02-11 08:08"), "October - December 2014",
         "Q1 FY15 print (late April)", 2.9, None, 0.47),
        ("Q1 FY15", 2015, 1, "0001193125-15-154540", "2015-04-29", early("2015-04-29 08:06"), "January - March 2015",
         "Q2 FY15 print (late July)", 3.8, [-2.7, 6.5], 0.41),
        ("Q2 FY15", 2015, 2, "0001193125-15-269412", "2015-07-30", early("2015-07-30 08:09"), "April - June 2015",
         "Q3 FY15 print (late October)", 4.3, [-2.3, 6.6], 0.47),
        ("Q3 FY15", 2015, 3, "0001193125-15-355478", "2015-10-28", early("2015-10-28 08:11"), "July - September 2015",
         "Q4 FY15 print (early February)", 3.7, [-3.7, 7.4], 0.42),
        ("Q4 FY15", 2015, 4, "0001193125-16-448485", "2016-02-03", early("2016-02-03 08:07"), "October - December 2015",
         "Q1 FY16 print (late April)", 4.7, [-3.1, 7.8], 0.46),
        ("Q1 FY16", 2016, 1, "0001193125-16-557723", "2016-04-27", early("2016-04-27 08:10"), "January - March 2016",
         "Q2 FY16 print (late July)", 2.1, [-0.7, 2.8], 0.48),
        ("Q2 FY16", 2016, 2, "0001193125-16-659201", "2016-07-27", early("2016-07-27 08:04"), "April - June 2016",
         "Q3 FY16 print (late October)", 1.5, [-0.1, 1.6], 0.44),
        ("Q3 FY16", 2016, 3, "0001193125-16-747312", "2016-10-26", early("2016-10-26 08:08"), "July - September 2016",
         "Q4 FY16 print (February)", 1.1, [0.5, 0.6], 0.52),
        ("Q4 FY16", 2016, 4, "0001193125-17-033189", "2017-02-08", late("2017-02-07 16:04", "2017-02-08"), "October - December 2016",
         "Q1 FY17 print (early May)", 0.6, [-0.5, 1.1], 0.47),
        ("Q1 FY17", 2017, 1, "0001193125-17-153945", "2017-05-03", late("2017-05-02 16:04", "2017-05-03"), "January - March 2017",
         "Q2 FY17 print (early August)", 0.6, [-0.5, 1.1], 0.53),
        ("Q2 FY17", 2017, 2, "0001193125-17-244956", "2017-08-02", early("2017-08-02 07:13"), "April - June 2017",
         "Q3 FY17 print (late October)", -2.7, [-3.8, 1.1], 0.48),
        ("Q3 FY17", 2017, 3, "0001193125-17-324893", "2017-10-31", late("2017-10-30 16:06", "2017-10-31"), "July - September 2017",
         "Q4 FY17 print (early February)", 2.8, [1.3, 1.5], 0.57),
    ]
    # items in the reported operating income that the quarter's statement lists on their own line (the margin change is the reported one)
    ONEOFF = {"Q3 FY15": [(r"^Gain on coffee business transactions and divestitures \|", "a {x} gain on the coffee business transactions and divestitures")],
              "Q4 FY15": [(r"^Venezuela deconsolidation loss \|", "a {x} loss on the deconsolidation of Venezuela"),
                          (r"^\(Gain\) / Loss on coffee business transactions and divestitures \|", "a {x} loss on the coffee business transactions")],
              "Q3 FY17": [(r"^Net gain on divestitures \|", "a {x} net gain on divestitures")]}
    prints, relf = facts["prints"], {}
    for quarter, fy, q, acc, pub, acc_t, period, nxt, org, drv, adj in REL:
        f = relf[quarter] = F(acc, "EX-99.1__*.rows.txt")
        src = add_source(("rel", quarter), pub, acc_t, f"{CO} {quarter} results ({period}; 8-K Item 2.02, Exhibit 99.1)", acc,
                         f"{quarter}: net revenues, organic net revenue growth and its drivers, gross profit, operating income, diluted EPS and shares"
                         + (", the fiscal year" if q == 4 else "") + "; the outlook")

        def stmt(nth):
            i = f.index(r"^Net revenues \|", nth=nth)
            rows, v = {}, {}
            for k, rx in {"sales": r"^Net revenues \|", "gm": r"^Gross profit \|", "oi": r"^Operating income \|",
                          "ebt": r"^Earnings (from continuing operations )?before income taxes \|",
                          "tax": r"^Provision (/ \(benefit\) )?for income taxes \|"}.items():
                rows[k], v[k] = f.row(rx, i, end=i + 20)
            j = f.index(r"^Diluted earnings per share", i)
            if quarter in ("Q4 FY13", "Q4 FY14"):
                rows["eps"], v["eps"] = f.row(r"^- Continuing operations \|", j, end=j + 2)
                rows["eps_total"], v["eps_total"] = f.row(r"^(Net earnings|Diluted earnings per share) attributable to Mondelēz International \|", j + 1, end=j + 5)
            else:
                rows["eps"], v["eps"] = f.row(r"^Diluted earnings per share attributable to Mondelēz International \|", j, end=j + 1)
                v["eps_total"] = v["eps"]
            s = f.index(r"^Average shares outstanding:", j)
            rows["shares"], v["shares"] = f.row(r"^Diluted \| ", s, end=s + 3)
            return rows, v, i
        rows, v, i0 = stmt(0)
        rep0 = g1(v["sales"][1], v["sales"][0])
        own = [ln for ln in f.lines if ln.startswith("Mondelēz International | ")]
        if drv is None:                                   # Q4 FY14: the highlights give no drivers, the reconciliation does
            org_row = next(ln for ln in own if cells(ln)[0][:2] == [rep0, org])
            vol_row, _ = f.row(r"^Vol/Mix \|", nth=0)
            pr_row, pr = f.row(r"^Pricing \|", nth=0)
            m = re.findall(r"\((\d+\.\d) \| \) pp", vol_row)
            assert len(m) == 6 and len(pr) == 6, (vol_row, pr_row)      # five regions, then the company
            drv, drv_row = [-float(m[-1]), pr[-1]], vol_row + " / " + pr_row
        else:
            org_row = drv_row = next(ln for ln in own if len(cells(ln)[0]) >= 2 and org in cells(ln)[0][1:2] and cells(ln)[1][-2:] == [float(x) for x in drv]
                                     and abs(cells(ln)[0][0] - rep0) < 0.11)
        rep = cells(org_row)[0][0]
        record(f.files, org_row)
        for x in drv_row.split(" / "):
            record(f.files, x)
        r = {"sales_m": v["sales"][0], "sales_prior_m": v["sales"][1], "gm_m": v["gm"][0], "gm_prior_m": v["gm"][1], "oi_m": v["oi"][0],
             "oi_prior_m": v["oi"][1], "eps_q": v["eps"][0], "eps_q_prior": v["eps"][1], "dil_sh_m": v["shares"][0], "org_pct": org,
             "drivers_pp": drv, "sales_pct_stated": rep}
        gm, gm0, om, om0 = mg(r["gm_m"], r["sales_m"]), mg(r["gm_prior_m"], r["sales_prior_m"]), mg(r["oi_m"], r["sales_m"]), \
            mg(r["oi_prior_m"], r["sales_prior_m"])
        p = {"quarter": quarter, "fy": fy, "q": q, "published": pub, "source": src, "release": pub, "period": period,
             "release_time": f"8-K {acc_t}" + ("" if "after the close" in acc_t else ": public before that day's open"),
             "raw": r, "rows": {**rows, "organic": org_row, "drivers": drv_row}, "sales_b": round(r["sales_m"] / 1000, 3),
             "sales_pct": g1(r["sales_prior_m"], r["sales_m"]), "org_pct": org, "vol_pct": drv[0], "gm": gm, "gm_bp": round((gm - gm0) * 100, 1),
             "opm": om, "opm_bp": round((om - om0) * 100, 1), "eps_q": r["eps_q"], "eps_q_prior": r["eps_q_prior"],
             "diluted_shares_m": r["dil_sh_m"], "next_print": nxt, "basis": "snacks"}
        p["sales_note"] = f"net revenues ${r['sales_m']:,.0f}M vs ${r['sales_prior_m']:,.0f}M a year earlier" + \
            ("; continuing operations, the year-ago quarter as the release shows it" if quarter in ("Q4 FY13", "Q4 FY14") else "")
        p["org_note"] = f"organic net revenues {org:+.1f}%: volume/mix {drv[0]:+.1f}pp, price {drv[1]:+.1f}pp (the release's reconciliation)"
        oneoff = ""
        if quarter in ONEOFF:
            got = [f.row(rx, i0, end=i0 + 14) + (w,) for rx, w in ONEOFF[quarter]]
            oneoff = ", with " + " and ".join(w.format(x=usm(abs(x[0]))) for _, x, w in got) + " in it"
            p["rows"]["one_off"] = " / ".join(ln for ln, _, _ in got)
        elif quarter in ("Q3 FY16", "Q4 FY16"):          # the year-ago quarter holds the item
            oneoff = {"Q3 FY16": ", against a year-ago quarter with the gain on the coffee business transactions in it",
                      "Q4 FY16": ", against a year-ago quarter with the losses on Venezuela and the coffee business transactions in it"}[quarter]
        p["margin_note"] = (f"gross margin {gm:.2f}% ({p['gm_bp']:+.0f}bp), operating income {usm(r['oi_m'])}{oneoff}, a {om:.2f}% operating margin "
                            f"({p['opm_bp']:+.0f}bp)")
        p["eps_note"] = f"diluted {usd(r['eps_q'])} vs {usd(r['eps_q_prior'])}"
        if v["eps_total"][:2] != v["eps"][:2]:
            p["eps_note"] += f" from continuing operations (net {usd(v['eps_total'][0])} vs {usd(v['eps_total'][1])} with the discontinued business)"
        ln = next(x for x in f.lines if "Adjusted EPS" in x and (re.search(rf"\| \$? ?{adj:.2f}(?!\d)", x) or f"${adj:.2f}" in x))
        record(f.files, ln)
        p["eps_note"] += f"; Adjusted EPS ${adj:.2f}, shown only (it leaves out the restructuring and other costs the company lists)"
        if q == 4:
            if quarter == "Q4 FY13":
                yr_rows, y, _ = stmt(1)
            else:                                         # one statement: the quarter's two columns, then the year's
                yr_rows, y = rows, {k: x[2:] for k, x in v.items()}
            assert all(len(x) >= 2 for x in y.values()), (quarter, y)
            lab, tot, tax = f"FY{fy % 100:02d}", y["eps_total"][0], abs(y["tax"][0])
            p["fy_actual"] = act = {
                "fy": fy, "fy_label": lab, "eps": y["eps"][0], "eps_gaap": tot, "revenue_usd_b": round(y["sales"][0] / 1000, 3),
                "diluted_shares_m": y["shares"][0], "margin": mg(y["oi"][0], y["sales"][0]),
                "margin_note": f"{lab} operating income ${y['oi'][0]:,.0f}M / net revenues ${y['sales'][0]:,.0f}M ({quarter} release)",
                "pretax_margin": mg(y["ebt"][0], y["sales"][0]),
                "pretax_note": f"{lab} earnings before income taxes ${y['ebt'][0]:,.0f}M / net revenues ${y['sales'][0]:,.0f}M ({quarter} release)",
                "gross_margin": mg(y["gm"][0], y["sales"][0]), "tax_rate": round(tax / y["ebt"][0], 4),
                "tax_note": f"{lab} income taxes ${tax:,.0f}M / earnings before income taxes ${y['ebt'][0]:,.0f}M ({quarter} release)",
                "sales_growth": g1(y["sales"][1], y["sales"][0]), "rows": yr_rows,
                "note": (f"the {quarter} release's fiscal year: diluted EPS ${y['eps'][0]:.2f}"
                         + (f" from continuing operations (net ${tot:.2f})" if tot != y["eps"][0] else "")
                         + f", net revenues ${y['sales'][0]:,.0f}M, {y['shares'][0]:,.0f}M diluted shares (the 10-K replaces them)")}
            if quarter == "Q4 FY13":                      # the first filing that prints FY2012 with the tax errors corrected
                assert (y["eps"][1], y["sales"][1]) == (0.88, 35015)
                f.quote("As Reported/Revised (GAAP)")
                facts["restatements"].append({
                    "published": pub, "source": src, "eps": {"2012": 0.88}, "revenue_usd_b": {"2012": 35.015}, "rows": [yr_rows["eps"], yr_rows["sales"]],
                    "why": "FY12 $0.88 diluted from continuing operations as the Q4 FY13 release revises it (net revenues unchanged)"})
            if quarter == "Q4 FY15":                      # the mirror test: the one-off benefit is larger than the rest of the year's earnings
                g = f.quote("Gain on the coffee business transactions | (0.19) | 4.05")
                w = f.quote("Venezuela deconsolidation loss | (0.48) | (0.48)")
                assert y["eps"][0] == 4.44 and 4.05 > 4.44 - 4.05
                act["excluded"] = {"eps": 4.44, "row": g + " / " + w, "why":
                                   "the gain on the coffee business transactions ($4.05 a share) is larger than the $0.39 the year earned without it, and no figure "
                                   "leaving out only such gains was published (Adjusted EPS of $1.75 also leaves out the restructuring program's costs)"}
                act["note"] += "; FY15's EPS is left out of the history"
        prints.append(p)

    # ── the 10-Ks and the 8-K of 2016-12-12 (four segments; no consolidated figure moves) ──
    TENK = {2013: ("0001193125-14-079175", "2014-03-03", f"accepted 2014-03-03 09:54 ET, {DAY}"),
            2014: ("0001193125-15-055355", "2015-02-20", f"accepted 2015-02-20 10:47 ET, {DAY}"),
            2015: ("0001193125-16-469394", "2016-02-19", f"accepted 2016-02-19 11:41 ET, {DAY}"),
            2016: ("0001193125-17-055858", "2017-02-24", f"accepted 2017-02-24 13:04 ET, {DAY}")}
    SN = "snacks (biscuits, chocolate, gum and candy)"
    TEXT = {
        2013: (SN + ", coffee, powdered beverages, cheese and grocery products",
               "We manufacture and market delicious food and beverage products for consumers in approximately 165 countries around the world.",
               "The emergence of new distribution channels, such as Internet sales directly to consumers, may affect customer and consumer preferences.",
               [], "the FY2013 10-K does not contain the word cloud"),
        2014: (SN + ", coffee, powdered beverages, cheese and grocery products; the coffee business agreed, at the FY2014 10-K, to be combined with that "
               "of D.E Master Blenders 1753",
               "We manufacture and market delicious snack food and beverage products for consumers in approximately 165 countries around the world.",
               "The emergence of new distribution channels, such as Internet sales directly to consumers, may affect customer and consumer preferences, cost "
               "structures or margins.", [], "the FY2014 10-K does not contain the word cloud"),
        2015: (SN + ", powdered beverages, cheese and grocery products; the coffee business combined into Jacobs Douwe Egberts on 2015-07-02 (a 43.5% "
               "interest at the FY2015 10-K); Venezuela deconsolidated at the end of 2015",
               None,
               None, ["We currently hold a 43.5% equity interest in JDE"],
               "the FY2015 10-K names the cloud only for its own systems ('migration of applications to the cloud') and an accounting standard"),
        2016: (SN + ", powdered beverages, cheese and grocery products; interests of 26.5% in Jacobs Douwe Egberts and 24.2% in Keurig "
               "(coffee)",
               None, "The rapid emergence of new distribution channels, such as e-commerce, may create consumer price deflation, affecting our retail customer "
               "relationships", ["our ownership interest in JDE became 26.5% and we owned a 24.2% interest in Keurig"],
               "the FY2016 10-K names the cloud only for its own systems ('migration of applications to the cloud')"),
    }
    pv = facts["history_vintages"][-1]                    # the 8-K of 2013-04-08, on the FY2012 10-K
    assert pv["published"] == "2013-04-08"
    table = {}
    for d, s, k in (("eps_normalized", "eps_sources", "eps"), ("revenue_usd_b", "revenue_sources", "rev"), ("diluted_shares_m", "shares_sources", "sh")):
        for y, x in pv[d].items():
            table.setdefault(k, {})[y] = (x, pv[s][y])
    excluded = {y: dict(x) for y, x in pv["eps_excluded"].items()}
    margins = dict(pv["op_margins"])
    net = dict(pv["eps_gaap"])
    q2 = "We operate in a highly competitive industry."
    vint, K = facts["history_vintages"], {}
    NAMES = {"EEMEA": "Eastern Europe, Middle East & Africa", "AMEA": "Asia, Middle East & Africa"}
    for fy, (acc, pub, filed) in TENK.items():
        f = K[fy] = F(acc, "10-K__*.rows.txt")
        src = add_source(("10-K", fy), pub, filed, f"{CO} FY{fy} 10-K", acc, "the five-year selected financial data; history vintage")
        years = [fy - k for k in range(5)]
        i = f.index("^" + r" \| ".join(map(str, years)) + "$")
        rows = {}
        rows["sales"], sv = f.row(r"^Net revenues \|", i, end=i + 5)
        rows["eps"], ev = f.row(r"^Per share, diluted \|", i, end=i + 9)
        ol, ov = f.row(r"^Net cash provided by operating activities \|", i, end=i + 13)
        cl, cv = f.row(r"^Capital expenditures \|", i, end=i + 13)
        assert len(sv) == len(ev) == len(ov) == len(cv) == 5, (fy, rows)
        three = r"^Net revenues \| " + r" \| ".join(f"{x:,.0f}" for x in sv[:3]) + "$"
        i = next(n for n, x in enumerate(f.lines) if re.match(three, x) and f.lines[n + 1].startswith("Cost of sales |"))
        st = {}
        for k, rx in {"gm": r"^Gross profit \|", "oi": r"^Operating income \|", "ebt": r"^Earnings (from continuing operations )?before income taxes \|",
                      "tax": r"^Provision for income taxes \|"}.items():
            rows[k], st[k] = f.row(rx, i, end=i + 18)
        rows["shares"], sh = f.row(r"^Weighted-average shares for diluted EPS \| \d,\d{3} \| \d,\d{3} \| \d,\d{3}$")
        for y, s, e in zip(years, sv, ev):
            y = str(y)
            table["rev"][y] = (round(s / 1000, 3), src)
            if y == "2015":
                excluded[y] = {"eps": e, "row": f.quote("Gain on the coffee business transactions (7) | 4.05" if fy == 2015 else
                                                       "Gain on the JDE coffee business transactions (4) | (4.05)"),
                               "why": "the gain on the coffee business transactions ($4.05 a share) is larger than the $0.39 the year earned without it, and no "
                                      "figure leaving out only such gains was published (Adjusted EPS also leaves out the restructuring program's costs)"}
                assert e == 4.44
            elif y in excluded:
                assert e == excluded[y]["eps"], (fy, y, e)
            else:
                table["eps"][y] = (e, src)
        for y, s, o in zip(years, sh, st["oi"]):
            table["sh"][str(y)] = (s, src)
            margins[str(y)] = mg(o, sv[years.index(y)])
        for y, e in zip(years, ev):
            net[str(y)] = {2013: 2.19, 2012: 1.71}.get(y, e) if y >= 2012 else net.get(str(y), e)
        f.quote({2013: "Diluted EPS Attributable to Mondelēz International for the Year Ended December 31, 2013 | 2.19"}.get(
            fy, f"Diluted EPS Attributable to Mondelēz International for the Year Ended December 31, {fy} | {ev[0]:.2f}"))
        yrs = [str(y) for y in range(fy - 9, fy + 1)]
        low = f.text.lower()
        assert "cyclical" not in low and "streaming" not in low, fy
        assert bool(re.search(r"\bcloud\b", low)) == (fy >= 2015) and \
            len(re.findall(r"\bcloud\b", low)) == {2015: 2, 2016: 1}.get(fy, 0), (fy, "cloud")
        bl, q1, ec, extra, cloud = TEXT[fy]
        if fy == 2015:
            ec = next(x for x in re.split(r"(?<=[.])\s", f.ntext) if "goal of developing and building an industry-leading e-commerce snacks business" in x).strip()
        if fy >= 2015:
            q1 = next(x for x in re.split(r"(?<=[.])\s", f.ntext) if x.startswith("We manufacture and market delicious snack food")).strip()
        for x in [q1, q2, ec] + extra:
            f.quote(x)
        if fy >= 2015:
            f.quote("migration of applications to the cloud")
        cc = f.quote("the potential longer-term consequences of climate change on agricultural productivity")
        if fy == 2013:
            tl, cash = f.quote("During 2013, our Board of Directors authorized the repurchase of $7.7 billion of our Common Stock"), \
                "share repurchases of up to $7.7 billion authorized (the FY2013 10-K)"
        elif fy == 2014:
            tl, cash = f.quote("authorization to repurchase up to $7.7 billion of our Common Stock through December 31, 2016"), \
                "share repurchases of up to $7.7 billion authorized through 2016 (the FY2014 10-K)"
        else:
            tl, cash = f.quote("Our Board of Directors authorized the repurchase of $13.7 billion of our Common Stock through December 31, 2018."), \
                f"share repurchases of up to $13.7 billion authorized through 2018 (the FY{fy} 10-K)"
        i = next(n for n, x in enumerate(f.lines) if x == "Net revenues:" and re.match(r"^Latin America( \(1\))? \| [\d,]+ \| ", f.lines[n + 1])
                 and re.match(three, f.lines[n + (6 if fy < 2016 else 5)]))
        gr, grows = [], []
        for x in f.lines[i + 1:i + (6 if fy < 2016 else 5)]:
            record(f.files, x)
            nm = re.sub(r" \(\d\)$", "", x.split(" | ")[0])
            gr.append([NAMES.get(nm, nm), round(nums(x)[0] / 1000, 3), g1(nums(x)[1], nums(x)[0])])
            grows.append(x)
        assert abs(sum(x[1] for x in gr) - sv[0] / 1000) < 1e-6, gr
        lab = f"FY{fy % 100:02d}"
        sal, oi, ebt, tax = sv[0], st["oi"][0], st["ebt"][0], abs(st["tax"][0])
        ey = [y for y in table["eps"] if y not in excluded]
        ex = {y: x for y, x in sorted(excluded.items())}
        out = " and ".join([", ".join(f"FY{y[2:]}" for y in sorted(ex)[:-1])] + [f"FY{y[2:]}" for y in sorted(ex)[-1:]])
        ss = lambda k, i_: {y: table[k][y][i_] for y in sorted(table[k])}
        reads = {"ECOMMERCE": f"the company makes packaged food and sells it through retailers, so it is not a business e-commerce displaces; its FY{fy} 10-K: '{ec}'",
                 "STREAMING": f"the FY{fy} 10-K does not contain the word streaming",
                 "ENERGY_TRANSITION": f"the FY{fy} 10-K names '{cc}' among the influences on commodity costs, and the company holds no fuel reserves"}
        v = {
            "published": pub, "sources": [src], "basis": "snacks", "company": CO, "exchange": "NASDAQ", "symbol": "MDLZ", "business_line": bl,
            "doc": f"FY{fy} 10-K", "fy_label": lab, "fiscal_year_ends": {y: f"{y}-12-31" for y in ey},
            "eps_normalized": {y: table["eps"][y][0] for y in sorted(ey)}, "eps_gaap": dict(sorted(net.items())),
            "eps_sources": {y: table["eps"][y][1] for y in sorted(ey)}, "eps_excluded": ex,
            "revenue_usd_b": ss("rev", 0), "revenue_sources": ss("rev", 1), "diluted_shares_m": ss("sh", 0), "shares_sources": ss("sh", 1),
            "pe_window_start": "2001-06-13", "op_margins": dict(sorted(margins.items())), "prev_fy_op_margin": mg(oi, sal),
            "prev_fy_op_margin_note": f"{lab} operating income ${oi:,.0f}M / net revenues ${sal:,.0f}M (FY{fy} 10-K)",
            "check_pretax_margin": mg(ebt, sal),
            "check_pretax_note": f"{lab} earnings before income taxes ${ebt:,.0f}M / net revenues ${sal:,.0f}M (FY{fy} 10-K)",
            "tax_rate": round(tax / ebt, 4), "tax_note": f"{lab} income taxes ${tax:,.0f}M / earnings before income taxes ${ebt:,.0f}M (FY{fy} 10-K)",
            "prev_fy_sales_growth": g1(sv[1], sal), "gross_margin": mg(st["gm"][0], sal),
            "normalization": "diluted GAAP EPS from continuing operations without Kraft Foods Group, each year from the latest filing that reports it "
                             f"(the FY{fy} 10-K's five years, earlier years from earlier filings); the company's Adjusted EPS is not used (it removes costs booked "
                             "in several years)",
            "shares_note": "diluted weighted average shares, millions, each year from the latest filing that reports it",
            "margin_signal_name": "Operating margin change", "kind": "DURABLE", "kind_text": "A branded snack food and beverage company",
            "why": f"'{q1}' '{q2}' (the FY{fy} 10-K, which does not call the business cyclical, so DURABLE, label only)",
            "cloud_note": cloud, "theme_reads": reads, "groups": gr, "groups_basis": f"{lab} segment net revenues (FY{fy} 10-K)", "group_rows": grows,
            "fcf_b": round((ov[0] - cv[0]) / 1000, 2), "fcf_label": lab,
            "fcf_note": f"net cash provided by operating activities ${ov[0]:,.0f}M less capital expenditures ${cv[0]:,.0f}M (the selected financial data)",
            "cash_return_text": cash, "rows": {**rows, "cfo": ol, "capex": cl, "buyback": tl}}
        assert out
        vint.append(v)
        if fy == 2015:                                    # the recast of the segments, before the FY2016 10-K
            acc = "0001193125-16-790727"
            fr = F(acc, "EX-99.1__*.rows.txt")
            s4 = add_source(("8-K", "2016-12-13"), "2016-12-13", late("2016-12-12 16:06", "2016-12-13"),
                            f"{CO} 8-K: the four operating segments from October 1, 2016 (Item 7.01)", acc, "FY2015 net revenues by the four segments")
            i = fr.index(r"^Net Revenues - As Revised$", nth=1)
            gr, grows = [], []
            for nm in ("Latin America", "Asia, Middle East and Africa", "Europe", "North America"):
                ln, x = fr.row("^" + nm + r" \|", i, end=i + 6)
                gr.append([nm.replace(" and ", " & "), round(x[-1] / 1000, 3), g1(x[0], x[-1])])
                grows.append(ln)
            assert round(sum(x[1] for x in gr), 3) == 29.636, gr
            v4 = copy.deepcopy(v)
            v4.update(published="2016-12-13", sources=[s4, src], groups=gr, group_rows=grows,
                      groups_basis="FY15 net revenues on the four segments in place from October 1, 2016 (8-K of 2016-12-12)")
            vint.append(v4)

    # ── guides (every one on the basis 'snacks') ──
    rel = {p["quarter"]: p for p in prints if p["quarter"] in relf}
    BOUND = "a one-sided bound, no figure (the last numeric figure for the year, if any, stands)"
    OPW = "the company's EPS without the costs it lists, not a GAAP figure"
    OMW = "the company's margin without the costs it lists, not the reported one"
    guides, n0 = facts["guides"], len(facts["guides"])

    def G(kind, at, fy, quote, **kw):
        guides.append({"kind": kind, "fy": fy, "published": rel[at]["published"], "source": rel[at]["source"], "doc": f"{at} release",
                       "quote": relf[at].quote(quote), "basis": "snacks", **kw})

    G("fy_org", "Q4 FY13", 2014, "We expect organic revenues to grow approximately 4 percent in 2014", org_pct=[4, 4])
    G("op_eps", "Q4 FY13", 2014, "Adjusted EPS of $1.73 to $1.78, up double digits on a constant currency basis", why=OPW, level=[1.73, 1.78])
    G("op_margin", "Q4 FY13", 2014, "an expected Adjusted Operating Income margin in the high 12% range", why=OMW)
    G("fy_org", "Q1 FY14", 2014, "we expect our Organic Net Revenue growth to be in line with global category growth of approximately 3 percent.", org_pct=[3, 3])
    G("op_eps", "Q1 FY14", 2014, "Adjusted EPS | $ 1.67 | $ 1.72", why=OPW, level=[1.67, 1.72])
    G("op_margin", "Q1 FY14", 2014, "Adjusted Operating Income Margin | High 12 percent range", why=OMW)
    G("fy_org", "Q2 FY14", 2014, "we expect Organic Net Revenue growth in the range of 2 to 2.5 percent for the full year, down from our previous expectation of "
      "approximately 3 percent.", org_pct=[2, 2.5])
    G("op_eps", "Q2 FY14", 2014, "Adjusted EPS | $ 1.64 | $ 1.69", why=OPW, level=[1.64, 1.69])
    G("op_margin", "Q2 FY14", 2014, "Adjusted Operating Income Margin | High 12 percent range", why=OMW)
    G("fy_org", "Q3 FY14", 2014, "Organic Net Revenue Growth | 2.0% to 2.5%", org_pct=[2, 2.5])
    G("op_eps", "Q3 FY14", 2014, "Adjusted EPS | 1.67 | 1.72", why=OPW, level=[1.67, 1.72])
    G("op_margin", "Q3 FY14", 2014, "we now anticipate Adjusted Operating Income margin of approximately 13 percent for 2014.", why=OMW, level=[13, 13], base=12.0)
    G("org_bound", "Q4 FY14", 2015, "the company expects Organic Net Revenue growth of at least 2 percent", why=BOUND, level=2)
    G("op_eps", "Q4 FY14", 2015, "Adjusted EPS is expected to increase at a double-digit rate on a constant-currency basis.", why=OPW)
    G("op_margin", "Q4 FY14", 2015, "Adjusted Operating Income margin is expected to be approximately 14 percent for the year", why=OMW, level=[14, 14], base=12.9)
    s = ("the company continues to expect Organic Net Revenue growth of at least 2 percent, Adjusted Operating Income margin of approximately 14 percent, Adjusted "
         "EPS growth at a double-digit rate on a constant-currency basis")
    G("org_bound", "Q1 FY15", 2015, s, why=BOUND, level=2)
    G("op_eps", "Q1 FY15", 2015, s, why=OPW)
    G("op_margin", "Q1 FY15", 2015, s, why=OMW, level=[14, 14], base=12.9)
    G("org_bound", "Q2 FY15", 2015, "the company increased its Organic Net Revenue growth outlook to at least 3 percent", why=BOUND, level=3)
    G("op_eps", "Q2 FY15", 2015, "the company reaffirmed its target of double-digit Adjusted EPS growth on a constant-currency basis", why=OPW)
    G("op_margin", "Q2 FY15", 2015, "the company expects Adjusted Operating Income margin to be approximately 14 percent, excluding a negative 20 to 30 basis point "
      "impact from stranded overhead costs.", why=OMW, level=[14, 14], base=12.9)
    G("org_bound", "Q3 FY15", 2015, "• 2015: 3%+", why=BOUND, level=3)
    G("op_eps", "Q3 FY15", 2015, "• 2015: Double-digit growth on a constant currency basis", why=OPW)
    G("op_margin", "Q3 FY15", 2015, "~14% excluding (20)-(30) basis points of stranded overhead costs", why=OMW, level=[14, 14], base=12.9)
    G("org_bound", "Q4 FY15", 2016, "The company expects Organic Net Revenue growth of at least 2 percent, including a headwind of up to 125 basis points from a "
      "combination of trade optimization and elimination of less profitable SKUs.", why=BOUND, level=2)
    G("op_eps", "Q4 FY15", 2016, "The company expects to deliver double-digit Adjusted EPS growth on a constant-currency basis.", why=OPW)
    G("op_margin", "Q4 FY15", 2016, "the company continues to expect Adjusted Operating Income margin to be 15 to 16 percent, and expects to be at the lower end of "
      "that range", why=OMW, level=[15, 16], base=13.7)
    G("org_bound", "Q1 FY16", 2016, "• At least 2%", why=BOUND, level=2)
    G("op_eps", "Q1 FY16", 2016, "• Double-digit growth on a constant currency basis", why=OPW)
    G("op_margin", "Q1 FY16", 2016, "Adjusted Operating Income Margin | • 15% to 16%", why=OMW, level=[15, 16], base=13.7)
    G("fy_org", "Q2 FY16", 2016, "Organic NetRevenue Growth | • ~2%", org_pct=[2, 2])
    G("op_eps", "Q2 FY16", 2016, "• Double-digit growth on a constant-currency basis", why=OPW)
    G("op_margin", "Q2 FY16", 2016, "Adjusted Operating Income Margin | • 15% to 16%", why=OMW, level=[15, 16], base=13.7)
    G("fy_org", "Q3 FY16", 2016, "the company now expects Organic Net Revenue growth of approximately 1.6 percent, in line with year-to-date growth.",
      org_pct=[1.6, 1.6])
    G("op_eps", "Q3 FY16", 2016, "the company has increased its full-year Adjusted EPS outlook and now expects growth of approximately 25 percent on a "
      "constant-currency basis.", why=OPW)
    G("op_margin", "Q3 FY16", 2016, "The company continues to expect Adjusted Operating Income margin of 15 to 16 percent.", why=OMW, level=[15, 16], base=13.7)
    for at, s in (("Q4 FY16", "The company expects Organic Net Revenue to increase at least 1 percent in 2017 and Adjusted Operating Income margin in the mid-16 "
                              "percent range."),
                  ("Q1 FY17", "The company continues to expect Organic Net Revenue to increase at least 1 percent in 2017 and Adjusted Operating Income margin in "
                              "the mid-16 percent range."),
                  ("Q2 FY17", "The company continues to expect 2017 Organic Net Revenue to increase at least 1 percent, Adjusted Operating Income margin in the "
                              "mid-16 percent range and double-digit Adjusted EPS growth on a constant-currency basis.")):
        G("org_bound", at, 2017, s, why=BOUND, level=1)
        G("op_eps", at, 2017, s if at == "Q2 FY17" else "The company also expects double-digit Adjusted EPS growth on a constant-currency basis.", why=OPW)
        G("op_margin", at, 2017, s, why=OMW, level=[16.5, 16.5], base=15.3)
    G("fy_org", "Q3 FY17", 2017, "the company now expects Organic Net Revenue growth to be approximately 1 percent given the larger than expected impact from the "
      "malware incident.", org_pct=[1, 1])
    s = ("The company still expects Adjusted Operating Income margin in the mid-16 percent range and double-digit Adjusted EPS growth on a constant-currency "
         "basis.")
    G("op_eps", "Q3 FY17", 2017, s, why=OPW)
    G("op_margin", "Q3 FY17", 2017, s, why=OMW, level=[16.5, 16.5], base=15.3)
    assert guides[:n0] == base["guides"] and all(x["published"] <= y["published"] for x, y in zip(guides, guides[1:]))
    # the prior years' adjusted margins those guides are set against (used by the sensitivity script only)
    relf["Q4 FY13"].quote("Adjusted Operating Income1 margin was 12.0%")
    relf["Q4 FY14"].quote("Adjusted Operating Income margin expanded 0.8 percentage points to 12.9 percent")
    relf["Q4 FY15"].quote("Adjusted Operating Income margin expanded 170 basis points to 13.7 percent.")
    relf["Q4 FY16"].quote("Adjusted Operating Income margin expanded 230 basis points to 15.3 percent.")

    # ── dividends: the first filing read that states each rate ──
    def DV(at, rate, quote, note, src=None, pub=None, f=None):
        facts["dividends"].append({"published": pub or rel[at]["published"], "source": src or rel[at]["source"], "quarterly": rate, "basis": "snacks",
                                   "quote": (f or relf[at]).quote(quote), "note": note})
    DV("Q2 FY14", 0.15, "the company declared a regular quarterly dividend of $0.15 per common share of Class A stock", "$0.15 a quarter (Q2 FY14 release)")
    DV("Q2 FY15", 0.17, "the company’s Board of Directors declared a regular quarterly dividend of $0.17 per share, an increase of 13 percent.",
       "$0.17 a quarter (Q2 FY15 release)")
    s_ = add_source(("10-Q", "Q2 FY16"), "2016-07-28", late("2016-07-27 16:22", "2016-07-28"), f"{CO} Q2 FY16 10-Q", "0001193125-16-660006",
                    "the quarterly dividend rate, $0.19")
    DV(None, 0.19, "our Board of Directors approved a 12% increase in the quarterly dividend to $0.19 per common share or $0.76 per common share on an annual basis.",
       "$0.19 a quarter (Q2 FY16 10-Q)", s_, "2016-07-28", F("0001193125-16-660006", "10-Q__*.rows.txt"))
    DV("Q2 FY17", 0.22, "declared a quarterly cash dividend of $0.22 per share, an increase of 16 percent.", "$0.22 a quarter (Q2 FY17 release)")

    # ── announced and closed deals and other events (text only): each from its first company filing until the next history vintage ──
    deals = facts["deals"]

    def D(topic, acc, pub, filed, title, quote, text, pat="*.rows.txt", key=None):
        s = sid.get(key) or add_source(("deal", topic, pub), pub, filed, title, acc, text)
        deals.append({"topic": topic, "published": pub, "source": s, "quote": F(acc, pat).quote(quote), "text": text})
    X = "EX-99.1__*.rows.txt"
    # announced on 2013-12-03, inside the range built before, whose models stay as they are: it enters at this range's first Monday
    s_ = add_source(("8-K", "2013-12-03"), "2013-12-03", early("2013-12-03 09:08"), f"{CO} 8-K: the share repurchase authorization raised (Item 8.01)",
                    "0001193125-13-460029", "the $7.7 billion repurchase authorization")
    deals.append({"topic": "buyback", "published": "2014-01-06", "source": s_, "quote": F("0001193125-13-460029", X).quote(
        "The company is now authorized to repurchase up to $7.7 billion of Mondelēz International Class A Common Stock"),
        "text": "the share repurchase authorization is $7.7 billion"})
    D("coffee", "0001193125-14-186113", "2014-05-07", early("2014-05-07 07:08"),
      f"{CO} 8-K: agreement to combine the coffee business with D.E Master Blenders 1753 (Items 1.01, 2.05)",
      "Upon completion of all proposed transactions, the Company and Acorn will receive approximately 49% and 51%, respectively, of the JDE shares.",
      "the coffee business is to be combined with D.E Master Blenders 1753 into a new company for about €4 billion in cash and a 49% interest, pending")
    D("program", "0001193125-14-186128", "2014-05-07", None, None, "$3.5 billion restructuring program, of which $2.5 billion is cash, expected to generate at least "
      "$1.5 billion in cost savings by 2018", "a $3.5 billion restructuring program to 2018 was announced", X, ("rel", "Q1 FY14"))
    D("kinhdo", "0001193125-14-408063", "2014-11-12", early("2014-11-12 09:00"), f"{CO} 8-K: agreement to acquire 80% of Kinh Do's snacks business (Item 8.01)",
      "announced that it will acquire an 80 percent stake in Kinh Do Corporation’s category-leading snacks business in Vietnam",
      "80% of Kinh Do's snacks business in Vietnam is agreed to be acquired")
    D("coffee", "0001193125-15-247376", "2015-07-08", early("2015-07-08 09:06"), f"{CO} 8-K: the coffee transactions completed (Items 2.01, 7.01)",
      "Upon closing, the consideration we received for our coffee businesses was €3.8 billion ($4.2 billion U.S. dollars as of July 2, 2015) and a 43.5 percent "
      "equity interest in JDE.", "the coffee business left on 2015-07-02 for €3.8 billion in cash and 43.5% of Jacobs Douwe Egberts")
    D("kinhdo", "0001193125-15-254386", "2015-07-16", early("2015-07-16 08:39"), f"{CO} 8-K: the Kinh Do acquisition completed (Item 7.01)",
      "it has completed the acquisition of an 80 percent stake in Kinh Do", "80% of Kinh Do's snacks business in Vietnam has been acquired")
    D("buyback", "0001193125-15-269412", "2015-07-30", None, None, "approved a $6.0 billion increase to the company’s share repurchase authorization from $7.7 billion to "
      "$13.7 billion and extended the expiration by two years to December 31, 2018.", "the share repurchase authorization is $13.7 billion through 2018", X,
      ("rel", "Q2 FY15"))
    D("keurig", "0001193125-15-395952", "2015-12-07", early("2015-12-07 08:08"), f"{CO} 8-K: the planned exchange of a part of JDE for Keurig (Item 8.01)",
      "we intend to exchange a portion of our equity ownership in Jacobs Douwe Egberts B.V. (“JDE”) for equity in the new holding company of Keurig Green Mountain.",
      "a part of the Jacobs Douwe Egberts interest is to be exchanged for an interest in Keurig Green Mountain")
    D("venezuela", "0001193125-16-448485", "2016-02-03", None, None, "Beginning in 2016, the company will no longer include net revenues, earnings or net assets of its "
      "Venezuelan subsidiaries within its consolidated financial statements.", "the Venezuelan subsidiaries are out of the accounts from 2016", X, ("rel", "Q4 FY15"))
    D("keurig", "0001193125-16-495285", "2016-03-08", late("2016-03-07 16:31", "2016-03-08"), f"{CO} 8-K: the Keurig exchange completed (Item 1.01)",
      "exchanged a portion of its equity ownership in Jacobs Douwe Egberts B.V. (“JDE”) for equity in the new holding company of Keurig",
      "a part of the Jacobs Douwe Egberts interest was exchanged for an interest in Keurig on 2016-03-07")
    D("malware", "0001193125-17-223353", "2017-07-07", late("2017-07-06 19:28", "2017-07-07"), f"{CO} 8-K: the malware incident (Item 7.01)",
      "Our preliminary estimate of the revenue impact of this event is a negative 300 basis points on our second quarter growth rate.",
      "a cyber-attack of 2017-06-27 delayed shipments")
    D("divestitures", "0001193125-17-234016", "2017-07-25", late("2017-07-24 17:22", "2017-07-25"),
      f"{CO} 8-K: two divestitures and the non-GAAP measures (Item 7.01)",
      "On July 4, 2017, we completed the sale of most of our grocery business in Australia and New Zealand to Bega Cheese Limited.",
      "several French confectionery brands and most of the grocery business in Australia and New Zealand have been sold", "8-K__*.rows.txt")
    assert all(x["published"] <= y["published"] for x, y in zip(deals[len(base["deals"]):], deals[len(base["deals"]) + 1:]))

    # ── the one-off tests, per share after tax, each on its own Q4 release (under half, or over double, the EPS without the items: distorted) ──
    t = facts["one_off_tests"]
    q13, q14, q15, q16 = (relf[f"Q4 FY{y}"] for y in (13, 14, 15, 16))
    t["rows_2014"] = [q13.quote("- Continuing operations | 1.29 | 0.10 | 0.02 | — | — | 0.14 | (0.20) | 0.22 | (0.02) | — | (0.04) | — | 1.51"),
                      q14.row(r"^2014 Adjusted EPS \(Non-GAAP\) \|")[0], q14.row(r"^Income / \(costs\) associated with the JDE coffee transactions \| 77 \|")[0],
                      q15.quote("Gain on the coffee business transactions | (0.19) | 4.05"), q16.row(r"^Adjusted EPS \(Non-GAAP\) \| 1\.94 \|")[0]]
    t["tests_2014"] = {
        "2013 snacks": {"eps": 1.29, "without_items": 1.51, "share": round(1.29 / 1.51, 2), "benefits": 0.26, "without_benefits": 1.03,
                        "ratio_to_ex_benefits": round(1.29 / 1.03, 2), "distorted": False},
        "2014 snacks": {"eps": 1.28, "without_items": 1.76, "share": round(1.28 / 1.76, 2), "benefits": 0.19, "without_benefits": 1.09,
                        "ratio_to_ex_benefits": round(1.28 / 1.09, 2), "distorted": False},
        "2015 snacks": {"eps": 4.44, "benefits": 4.05, "without_benefits": 0.39, "ratio_to_ex_benefits": round(4.44 / 0.39, 2), "distorted": True},
        "2016 snacks": {"eps": 1.05, "without_items": 1.94, "share": round(1.05 / 1.94, 2), "distorted": False}}
    for k, x in t["tests_2014"].items():
        assert (x.get("share", 1) < 0.5 or x.get("ratio_to_ex_benefits", 1) > 2) == x["distorted"], (k, x)

    # ── every earlier fact unchanged ──
    for k, x in base.items():
        if k == "_doc":
            continue
        y = facts[k]
        assert (y[:len(x)] == x) if isinstance(x, list) else all(y[z] == x[z] for z in x) if isinstance(x, dict) else x == y, (k, "an earlier fact changed")
    facts["_doc"] = ("Dated facts for the MDLZ retrospective series (Kraft Foods Inc., KFT, to 2012-10-01; Mondelēz International, Inc., MDLZ, from 2012-10-02), "
                     "2008-2017, generated by retro/generators/mdlz/gen_mdlz.py, gen_mdlz_2010.py and gen_mdlz_2014.py from the filings; do not edit by hand. Every "
                     "value has a source and the date it became public.")
    with open(a.out, "w", encoding="utf-8") as fh:
        json.dump(facts, fh, ensure_ascii=False, indent=1)
        fh.write("\n")
    with open(os.path.join(a.filings, "checklist_mdlz_2014.json"), "w", encoding="utf-8") as fh:
        json.dump(CHECK, fh, ensure_ascii=False, indent=1)
    print(f"{a.out}: {len(sources)} sources, {len(prints)} prints, {len(vint)} vintages, {len(facts['restatements'])} restatements, {len(guides)} guides, "
          f"{len(deals)} deals; {sum(map(len, CHECK.values()))} strings to check")


if __name__ == "__main__":
    main()
