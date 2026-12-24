#!/usr/bin/env python3
"""
Extend retro/facts/MDLZ.json to 2018-2021: Mondelēz International, Inc. (NASDAQ: MDLZ), CIK 1103982.

    python3 -I retro/generators/mdlz/gen_mdlz_2018.py --filings <dir> [--out retro/facts/MDLZ.json]

<dir> is the edgar.py download folder of the three generators before it, plus
    edgar.py fetch 1103982 <dir> --from 2018-01-01 --to 2022-01-31 --forms 8-K 8-K/A 10-K 10-K/A 10-Q 10-Q/A
gen_mdlz_2014.py is run first into a scratch file; every fact it writes stays unchanged (asserted) and the facts below are appended.

Rules (retro/README.md, "MDLZ 2018-2021"): the section's EPS rule stands (diluted GAAP EPS from continuing operations; Adjusted EPS and the Adjusted
Operating Income margin shown only). Every annual figure, guide and dividend has the basis 'snacks'. Two changes in how the coffee investments are
booked restate EPS between 10-Ks ('restatements'); the 8-K of 2018-04-13 moves operating income and is a vintage; the outlook of 2020 was withdrawn
('withdrawn'). No year of the range is distorted under the one-off tests.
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
    """(the percent cells, the pp cells) of a reconciliation row, signs from the parentheses, a unit in its own cell joined to its number."""
    ln = re.sub(r"\s*\|\s*(\)?)\s*(pp|%)", r"\1\2", ln)
    val = lambda c: (-1 if c.startswith("(") else 1) * float(re.search(r"\d+\.\d", c).group(0))
    cs = [c.strip() for c in ln.split("|")[1:]]
    return [val(c) for c in cs if re.search(r"\d\.\d\)?%$", c)], [val(c) for c in cs if re.search(r"\d\.\d\)?pp$", c)]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--filings", required=True)
    ap.add_argument("--out", default=os.path.join(HERE, "..", "..", "facts", "MDLZ.json"))
    a = ap.parse_args()
    with tempfile.TemporaryDirectory() as t:
        subprocess.run([sys.executable, "-I", os.path.join(HERE, "gen_mdlz_2014.py"), "--filings", a.filings, "--out", os.path.join(t, "b.json")],
                       check=True, stdout=subprocess.DEVNULL)
        base = json.load(open(os.path.join(t, "b.json"), encoding="utf-8"))
    CHECK.update(json.load(open(os.path.join(a.filings, "checklist_mdlz_2014.json"), encoding="utf-8")))
    facts = copy.deepcopy(base)
    F = lambda acc, pat="*.rows.txt": Filing(a.filings, acc, pat)
    sources, sid = facts["sources"], {}

    def add_source(key, published, filed, title, acc, supports):
        n = f"KFT{len(sources) + 1}"
        sources[n] = {"published": published, "filed": filed, "title": title, "url": URL.format(nodash=acc.replace("-", ""), acc=acc),
                      "supports": supports}
        sid[key] = n
        return n

    late = lambda t, d: f"accepted {t} ET, after the close: counts from {d}"
    early = lambda t: f"accepted {t} ET, before the open"
    X = "EX-99.1__*.rows.txt"

    # ── the quarterly releases (8-K Item 2.02, Exhibit 99.1), each after the close ──
    # quarter, fy, q, accession, published, acceptance, period, next print, organic %, [volume/mix, price] pp, Adjusted EPS
    REL = [
        ("Q4 FY17", 2017, 4, "0001193125-18-027414", "2018-02-01", "2018-01-31 16:12", "October - December 2017", "Q1 FY18 print (early May)",
         2.4, [0.3, 2.1], 0.57),
        ("Q1 FY18", 2018, 1, "0001193125-18-146589", "2018-05-02", "2018-05-01 16:12", "January - March 2018", "Q2 FY18 print (late July)",
         2.4, [1.7, 0.7], 0.62),
        ("Q2 FY18", 2018, 2, "0001193125-18-225944", "2018-07-26", "2018-07-25 16:10", "April - June 2018", "Q3 FY18 print (late October)",
         3.5, [2.1, 1.4], 0.56),
        ("Q3 FY18", 2018, 3, "0001193125-18-310590", "2018-10-30", "2018-10-29 16:12", "July - September 2018", "Q4 FY18 print (late January)",
         1.2, [-0.4, 1.6], 0.62),
        ("Q4 FY18", 2018, 4, "0001193125-19-022578", "2019-01-31", "2019-01-30 16:16", "October - December 2018", "Q1 FY19 print (late April)",
         2.5, [1.0, 1.5], 0.63),
        ("Q1 FY19", 2019, 1, "0001193125-19-129324", "2019-05-01", "2019-04-30 16:11", "January - March 2019", "Q2 FY19 print (late July)",
         3.7, [1.7, 2.0], 0.65),
        ("Q2 FY19", 2019, 2, "0001193125-19-207034", "2019-07-31", "2019-07-30 16:11", "April - June 2019", "Q3 FY19 print (late October)",
         4.6, [1.6, 3.0], 0.57),
        ("Q3 FY19", 2019, 3, "0001193125-19-277801", "2019-10-30", "2019-10-29 19:11", "July - September 2019", "Q4 FY19 print (late January)",
         4.2, [2.1, 2.1], 0.64),
        ("Q4 FY19", 2019, 4, "0001193125-20-018413", "2020-01-30", "2020-01-29 16:13", "October - December 2019", "Q1 FY20 print (late April)",
         4.1, [2.2, 1.9], 0.61),
        ("Q1 FY20", 2020, 1, "0001193125-20-123078", "2020-04-29", "2020-04-28 16:16", "January - March 2020", "Q2 FY20 print (late July)",
         6.4, [4.6, 1.8], 0.69),
        ("Q2 FY20", 2020, 2, "0001193125-20-201004", "2020-07-29", "2020-07-28 16:21", "April - June 2020", "Q3 FY20 print (early November)",
         0.7, [-1.3, 2.0], 0.63),
        ("Q3 FY20", 2020, 3, "0001193125-20-283923", "2020-11-03", "2020-11-02 16:12", "July - September 2020", "Q4 FY20 print (late January)",
         4.4, [2.4, 2.0], 0.63),
        ("Q4 FY20", 2020, 4, "0001193125-21-020776", "2021-01-29", "2021-01-28 16:11", "October - December 2020", "Q1 FY21 print (late April)",
         3.2, [1.3, 1.9], 0.67),
        ("Q1 FY21", 2021, 1, "0001193125-21-134232", "2021-04-28", "2021-04-27 16:10", "January - March 2021", "Q2 FY21 print (late July)",
         3.8, [1.5, 2.3], 0.77),
        ("Q2 FY21", 2021, 2, "0001193125-21-225765", "2021-07-28", "2021-07-27 16:43", "April - June 2021", "Q3 FY21 print (early November)",
         6.2, [4.0, 2.2], 0.66),
        ("Q3 FY21", 2021, 3, "0001193125-21-316945", "2021-11-03", "2021-11-02 16:12", "July - September 2021", "Q4 FY21 print (late January)",
         5.5, [2.4, 3.1], 0.71),
    ]
    PENSION = "the charge for changed pension plan participation in North America in it"
    ONEOFF = {      # items in the reported operating income: (a row of the statement or a quotation, the words)
        "Q2 FY18": ("Impact of pension participation changes | — | — | 408", ", with a $408M charge for changed pension plan participation in it"),
        "Q3 FY18": ("(Gain)/loss on divestitures | — | (187)", ", against a year-ago quarter with a $187M net gain on divestitures in it"),
        "Q2 FY19": ("(Gain)/loss on divestitures | (41) | —", f", with a $41M gain on divestitures in it, against a year-ago quarter with {PENSION}")}
    prints, relf = facts["prints"], {}
    TAX = r"^(Provision for income taxes|Benefit/\(provision\) for income taxes|Income tax \(provision\)/benefit|Income tax provision) \|"
    for quarter, fy, q, acc, pub, acc_t, period, nxt, org, drv, adj in REL:
        f = relf[quarter] = F(acc, X)
        filed = late(acc_t, pub)
        src = add_source(("rel", quarter), pub, filed, f"{CO} {quarter} results ({period}; 8-K Item 2.02, Exhibit 99.1)", acc,
                         f"{quarter}: net revenues, organic net revenue growth and its drivers, gross profit, operating income, diluted EPS and shares"
                         + (", the fiscal year" if q == 4 else "") + "; the outlook")
        i = f.index(r"^Net revenues \|")
        assert f.lines[i + 1].startswith("Cost of sales |") and f.lines[i - 1].startswith(f"{fy} | {fy - 1}"), (quarter, f.lines[i - 1])
        rows, v = {}, {}
        for k, rx in {"sales": r"^Net revenues \|", "gm": r"^Gross profit \|", "oi": r"^Operating income \|", "ebt": r"^Earnings before income taxes \|",
                      "tax": TAX, "eps": r"^Diluted earnings per share attributable to Mondelēz International \|"}.items():
            rows[k], v[k] = f.row(rx, i, end=i + 26)
        s = f.index(r"^Average shares outstanding:", i)
        rows["shares"], v["shares"] = f.row(r"^Diluted \| ", s, end=s + 3)
        assert len({len(x) for x in v.values()}) == 1 and len(v["sales"]) == (2 if q == 1 else 4), (quarter, v)
        own = [ln for ln in f.lines if ln.startswith("Mondelēz International | ")]
        org_row = own[0]                                  # the first table's company row is the quarter's
        pc, pp = cells(org_row)
        assert nums(org_row)[0] == v["sales"][0] and pc[1] == org and pp == [float(x) for x in drv], (quarter, org_row, pc, pp)
        record(f.files, org_row)
        r = {"sales_m": v["sales"][0], "sales_prior_m": v["sales"][1], "gm_m": v["gm"][0], "gm_prior_m": v["gm"][1], "oi_m": v["oi"][0],
             "oi_prior_m": v["oi"][1], "eps_q": v["eps"][0], "eps_q_prior": v["eps"][1], "dil_sh_m": v["shares"][0], "org_pct": org,
             "drivers_pp": drv, "sales_pct_stated": pc[0]}
        gm, gm0, om, om0 = mg(r["gm_m"], r["sales_m"]), mg(r["gm_prior_m"], r["sales_prior_m"]), mg(r["oi_m"], r["sales_m"]), \
            mg(r["oi_prior_m"], r["sales_prior_m"])
        p = {"quarter": quarter, "fy": fy, "q": q, "published": pub, "source": src, "release": pub, "period": period,
             "release_time": f"8-K {filed}", "raw": r, "rows": {**rows, "organic": org_row, "drivers": org_row},
             "sales_b": round(r["sales_m"] / 1000, 3), "sales_pct": g1(r["sales_prior_m"], r["sales_m"]), "org_pct": org, "vol_pct": drv[0],
             "gm": gm, "gm_bp": round((gm - gm0) * 100, 1), "opm": om, "opm_bp": round((om - om0) * 100, 1), "eps_q": r["eps_q"],
             "eps_q_prior": r["eps_q_prior"], "diluted_shares_m": r["dil_sh_m"], "next_print": nxt, "basis": "snacks"}
        p["sales_note"] = f"net revenues ${r['sales_m']:,.0f}M vs ${r['sales_prior_m']:,.0f}M a year earlier"
        p["org_note"] = f"organic net revenues {org:+.1f}%: volume/mix {drv[0]:+.1f}pp, price {drv[1]:+.1f}pp (the release's reconciliation)"
        oneoff = ""
        if quarter in ONEOFF:
            p["rows"]["one_off"], oneoff = f.quote(ONEOFF[quarter][0]), ONEOFF[quarter][1]
        p["margin_note"] = (f"gross margin {gm:.2f}% ({p['gm_bp']:+.0f}bp), operating income {usm(r['oi_m'])}{oneoff}, a {om:.2f}% operating margin "
                            f"({p['opm_bp']:+.0f}bp)")
        ln = f.row(rf"^Adjusted EPS \(Non-GAAP\) \| {adj:.2f} \|")[0]
        p["rows"]["adjusted_eps"] = ln
        p["eps_note"] = (f"diluted {usd(r['eps_q'])} vs {usd(r['eps_q_prior'])}; Adjusted EPS ${adj:.2f}, shown only (it leaves out the restructuring and "
                         "other costs and gains the company lists)")
        if q == 4:
            y = {k: x[2:] for k, x in v.items()}
            lab, tax = f"FY{fy % 100:02d}", -y["tax"][0]
            assert tax > 0
            p["fy_actual"] = {
                "fy": fy, "fy_label": lab, "eps": y["eps"][0], "eps_gaap": y["eps"][0], "revenue_usd_b": round(y["sales"][0] / 1000, 3),
                "diluted_shares_m": y["shares"][0], "margin": mg(y["oi"][0], y["sales"][0]),
                "margin_note": f"{lab} operating income ${y['oi'][0]:,.0f}M / net revenues ${y['sales'][0]:,.0f}M ({quarter} release)",
                "pretax_margin": mg(y["ebt"][0], y["sales"][0]),
                "pretax_note": f"{lab} earnings before income taxes ${y['ebt'][0]:,.0f}M / net revenues ${y['sales'][0]:,.0f}M ({quarter} release)",
                "gross_margin": mg(y["gm"][0], y["sales"][0]), "tax_rate": round(tax / y["ebt"][0], 4),
                "tax_note": f"{lab} income taxes ${tax:,.0f}M / earnings before income taxes ${y['ebt'][0]:,.0f}M ({quarter} release"
                            + (", with the Swiss tax reform benefit in them)" if fy == 2019 else ")"),
                "sales_growth": g1(y["sales"][1], y["sales"][0]), "rows": rows,
                "note": f"the {quarter} release's fiscal year: diluted EPS ${y['eps'][0]:.2f}, net revenues ${y['sales'][0]:,.0f}M, "
                        f"{y['shares'][0]:,.0f}M diluted shares (the 10-K replaces them)"}
        prints.append(p)

    # ── the 10-Ks, and the 8-K of 2018-04-13 (the presentation of pension cost: gross profit and operating income move) ──
    DAY = "during the session"
    TENK = {2017: ("0001193125-18-037332", "2018-02-09", f"accepted 2018-02-09 10:33 ET, {DAY}"),
            2018: ("0001103982-19-000005", "2019-02-08", f"accepted 2019-02-08 10:34 ET, {DAY}"),
            2019: ("0001103982-20-000003", "2020-02-07", f"accepted 2020-02-07 11:22 ET, {DAY}"),
            2020: ("0001103982-21-000004", "2021-02-05", f"accepted 2021-02-05 10:23 ET, {DAY}")}
    SN = "snacks (biscuits, chocolate, gum and candy), powdered beverages, cheese and grocery products; "
    # business line; the competition risk's heading; the start of the e-commerce sentence; quotations behind the business line; the cloud reading
    CLOUD = "Our use of new and emerging technologies such as cloud-based services and mobile applications continues to"
    NOTE = "names the cloud only for its own systems ('{}')"
    TEXT = {
        2017: (SN + "interests at the FY2017 10-K of 26.4% in Jacobs Douwe Egberts and 24.2% in Keurig (coffee), the second to become 13-14% of Keurig Dr "
               "Pepper when a planned merger closes", "We operate in a highly competitive industry.", "The rapid emergence of new distribution channels",
               ["we hold a 26.5% voting interest, a 26.4% ownership interest", "we owned a 24.2% interest in Keurig",
                "Following the close of the merger in mid-2018, we expect our ownership in Keurig Dr Pepper to be 13-14%."],
               "migration of applications to the cloud"),
        2018: (SN + "interests at the FY2018 10-K of 26.4% in Jacobs Douwe Egberts and 13.8% in Keurig Dr Pepper (coffee and drinks)",
               "We operate in a highly competitive industry and could be adversely affected if we do not effectively execute our strategy and timely respond to "
               "pricing and other competitive pressures.", "The rapid emergence of new distribution channels",
               ["we held a 26.5% voting interest, a 26.4% ownership interest", "we held a 13.8% ownership interest in KDP."], CLOUD + " evolve"),
        2019: (SN + "interests at the FY2019 10-K of 26.4% in Jacobs Douwe Egberts and 13.6% in Keurig Dr Pepper (coffee and drinks)",
               "We operate in a highly competitive industry and we face risks related to the execution of our strategy and our timely response to pricing and other "
               "competitive pressures.", "The rapid evolution of new distribution channels",
               ["we held a 26.5% voting interest, a 26.4% ownership interest", "we held a 13.6% ownership interest in KDP"], CLOUD),
        2020: (SN + "interests at the FY2020 10-K of 22.9% in JDE Peet's and 8.4% in Keurig Dr Pepper (coffee and drinks)",
               "We operate in a highly competitive industry and we face risks related to the execution of our strategy and our timely response to channel shifts and "
               "pricing and other competitive pressures.", "The rapid growth of some channels",
               ["we owned 22.9%, 8.4%, 50.0% and 49.0%, respectively"], CLOUD + " evolve"),
    }
    vint = facts["history_vintages"]
    pv = vint[-1]
    assert (pv["doc"], pv["published"]) == ("FY2016 10-K", "2017-02-24")
    table = {}
    for d, s, k in (("eps_normalized", "eps_sources", "eps"), ("revenue_usd_b", "revenue_sources", "rev"), ("diluted_shares_m", "shares_sources", "sh")):
        for y, x in pv[d].items():
            table.setdefault(k, {})[y] = (x, pv[s][y])
    excluded = {y: dict(x) for y, x in pv["eps_excluded"].items()}
    margins, net = dict(pv["op_margins"]), dict(pv["eps_gaap"])
    NAMES = {"AMEA": "Asia, Middle East & Africa"}
    for fy, (acc, pub, filed) in TENK.items():
        f = F(acc, "10-K__*.rows.txt")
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
        for k, rx in {"gm": r"^Gross profit \|", "oi": r"^Operating income \|", "ebt": r"^Earnings before income taxes \|", "tax": TAX}.items():
            rows[k], st[k] = f.row(rx, i, end=i + 18)
        rows["shares"], sh = f.row(r"^Weighted-average shares for diluted EPS \| \d,\d{3} \| \d,\d{3} \| \d,\d{3}$")
        for y, s, e in zip(years, sv, ev):
            y = str(y)
            table["rev"][y], net[y] = (round(s / 1000, 3), src), {"2013": 2.19}.get(y, e)
            if y in excluded:
                assert e == excluded[y]["eps"], (fy, y, e)
            else:
                table["eps"][y] = (e, src)
        for y, s, o in zip(years, sh, st["oi"]):
            table["sh"][str(y)] = (s, src)
            margins[str(y)] = mg(o, sv[years.index(y)])
        f.quote(f"Diluted EPS Attributable to Mondelēz International for the Year Ended December 31, {fy} | {ev[0]:.2f}")
        low = f.text.lower()
        for w in ("cyclical", "streaming", "electric vehicle", "electric car", "cryptocurrenc", "bitcoin", "blockchain", "digital currenc"):
            assert w not in low, (fy, w)
        assert len(re.findall(r"\bcloud\b", low)) == 1, (fy, "cloud")
        bl, q2, ecs, extra, cl_q = TEXT[fy]
        sent = re.split(r"(?<=[.])\s", f.ntext)
        ec = next(x for x in sent if x.startswith(ecs) and "e-commerce" in x).strip()
        q1 = next(x for x in sent if x.startswith("We manufacture and market delicious snack food" if fy == 2017 else "We make and sell primarily snacks")).strip()
        cc = "the potential longer-term consequences of climate change on agricultural productivity"
        for x in [q1, q2, ec, cc, cl_q] + extra:
            f.quote(x)
        # the PEP test: does a heading (bold or italic text of the HTML document) name e-commerce?
        with open(f.files[0].replace(".rows.txt", ".htm"), encoding="utf-8", errors="replace") as fh:
            h = fh.read()
        heads = [re.sub(r"<[^>]+>", "", x) for x in re.findall(r"<(?:b|i)\b[^>]*>(.*?)</(?:b|i)>", h, re.S | re.I)] + \
            re.findall(r"font-(?:weight:(?:bold|700)|style:italic)[^>]*>([^<]*)<", h)
        assert [x for x in heads if "We operate in a highly competitive industry" in x] and not \
            [x for x in heads if re.search(r"e-commerce|online retail|internet", x, re.I)], (fy, "a heading names e-commerce")
        if fy == 2017:                                    # its Item 5 still prints the older authorization beside the new one
            tl, amt, yr = f.quote("raising the authorization to $19.7 billion of Common Stock repurchases, and extended the program through December 31, 2020."), "19.7", 2020
        else:
            amt, yr = ("23.7", 2023) if fy == 2020 else ("19.7", 2020)
            tl = f.quote(f"Our Board of Directors has authorized the repurchase of ${amt} billion of our Common Stock through December 31, {yr}.")
        cash = f"share repurchases of up to ${amt} billion authorized through {yr} (the FY{fy} 10-K)"
        i = next(n for n, x in enumerate(f.lines) if x == "Net revenues:" and re.match(r"^Latin America( \(1\))? \| [\d,]+ \| ", f.lines[n + 1])
                 and re.match(three, f.lines[n + 5]))
        gr, grows = [], []
        for x in f.lines[i + 1:i + 5]:
            record(f.files, x)
            nm = re.sub(r" \(\d\)$", "", x.split(" | ")[0])
            gr.append([NAMES.get(nm, nm), round(nums(x)[0] / 1000, 3), g1(nums(x)[1], nums(x)[0])])
            grows.append(x)
        assert abs(sum(x[1] for x in gr) - sv[0] / 1000) < 1e-6, gr
        lab = f"FY{fy % 100:02d}"
        sal, oi, ebt, tax = sv[0], st["oi"][0], st["ebt"][0], -st["tax"][0]
        ey = [y for y in table["eps"] if y not in excluded]
        ex = {y: dict(x) for y, x in sorted(excluded.items())}
        ss = lambda k, i_: {y: table[k][y][i_] for y in sorted(table[k])}
        reads = {"ECOMMERCE": f"the company makes packaged food and sells it through retailers, so it is not a business e-commerce displaces, and no heading of the FY{fy} "
                              "10-K's risk factors names e-commerce" + (" (the competition risk's names 'channel shifts')" if fy == 2020 else "")
                              + f"; a sentence there does: '{ec}'",
                 "STREAMING": f"the FY{fy} 10-K does not contain the word streaming",
                 "ENERGY_TRANSITION": f"the FY{fy} 10-K names '{cc}' among the influences on commodity costs, and the company holds no fuel reserves"}
        if fy >= 2018:                                    # the vintages in force once each theme is live
            reads["EV"] = f"the FY{fy} 10-K does not mention electric vehicles, and the company makes no vehicle, vehicle part or fuel"
        if fy >= 2019:
            reads["CRYPTO"] = f"the FY{fy} 10-K does not mention cryptocurrencies, blockchain or digital currencies, and the company runs no payment or trading network"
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
            "tax_rate": round(tax / ebt, 4), "tax_note": f"{lab} income taxes ${tax:,.0f}M / earnings before income taxes ${ebt:,.0f}M (FY{fy} 10-K"
                                                         + (", with the Swiss tax reform benefit in them)" if fy == 2019 else ")"),
            "prev_fy_sales_growth": g1(sv[1], sal), "gross_margin": mg(st["gm"][0], sal),
            "normalization": "diluted GAAP EPS from continuing operations without Kraft Foods Group, each year from the latest filing that reports it "
                             f"(the FY{fy} 10-K's five years, earlier years from earlier filings); the company's Adjusted EPS is not used (it removes costs booked "
                             "in several years)",
            "shares_note": "diluted weighted average shares, millions, each year from the latest filing that reports it",
            "margin_signal_name": "Operating margin change", "kind": "DURABLE", "kind_text": "A branded snack food and beverage company",
            "why": f"'{q1}' '{q2}' (the FY{fy} 10-K, which does not call the business cyclical, so DURABLE, label only)",
            "cloud_note": f"the FY{fy} 10-K " + NOTE.format(cl_q), "theme_reads": reads, "groups": gr,
            "groups_basis": f"{lab} segment net revenues (FY{fy} 10-K)", "group_rows": grows,
            "fcf_b": round((ov[0] - cv[0]) / 1000, 2), "fcf_label": lab,
            "fcf_note": f"net cash provided by operating activities ${ov[0]:,.0f}M less capital expenditures ${cv[0]:,.0f}M (the selected financial data)",
            "cash_return_text": cash, "rows": {**rows, "cfo": ol, "capex": cl, "buyback": tl}}
        vint.append(v)
        if fy == 2017:                                    # the presentation of pension cost, before Q1 FY18: a consolidated figure moves
            acc = "0001193125-18-116227"
            fr = F(acc, "8-K__*.rows.txt")
            s4 = add_source(("8-K", "2018-04-13"), "2018-04-13", early("2018-04-13 09:00"),
                            f"{CO} 8-K: 2015-2017 on the new presentation of pension cost (Item 7.01)", acc, "revised gross profit and operating income, 2015-2017")
            og, gv = fr.row(r"^Gross Profit \| 11,515 \|")
            oo, oov = fr.row(r"^Operating Income \| 8,954 \|")
            v4 = copy.deepcopy(v)
            for y, s, o in zip((2015, 2016, 2017), (29636, 25923, 25896), oov):
                v4["op_margins"][str(y)] = margins[str(y)] = mg(o, s)
            assert (oov[2], gv[2]) == (3462, 10034)
            v4.update(published="2018-04-13", sources=[s4, src], prev_fy_op_margin=mg(oov[2], sal), gross_margin=mg(gv[2], sal),
                      prev_fy_op_margin_note=f"FY17 operating income ${oov[2]:,.0f}M (the 8-K of 2018-04-13, pension cost other than service cost left out) / net "
                                             f"revenues ${sal:,.0f}M",
                      rows={**v["rows"], "gm_revised": og, "oi_revised": oo})
            vint.append(v4)

    # ── two changes of accounting principle restate EPS between 10-Ks: the coffee investments' earnings a quarter late ──
    acc = "0001193125-18-300249"
    fr = F(acc, "8-K__*.rows.txt")
    s_ = add_source(("8-K", "2018-10-17"), "2018-10-17", late("2018-10-16 16:08", "2018-10-17"),
                    f"{CO} 8-K: EPS of 2016-2018 with Keurig Dr Pepper's earnings a quarter late (Item 7.01)", acc, "FY16 and FY17 diluted EPS, revised")
    ln = next(x for x in fr.lines if x.startswith("Diluted earnings per share attributable to Mondelēz International | $1.04 | $1.85 | "))
    record(fr.files, ln)
    R = [{"published": "2018-10-17", "source": s_, "eps": {"2016": 1.04, "2017": 1.85}, "revenue_usd_b": {}, "rows": [ln],
          "why": "FY16 $1.04 and FY17 $1.85 as the 8-K of 2018-10-16 revises them (Keurig Dr Pepper's earnings booked a quarter late)"}]
    acc = "0001193125-20-190451"
    fr = F(acc, "8-K__*.rows.txt")
    s_ = add_source(("8-K", "2020-07-10"), "2020-07-10", late("2020-07-09 16:13", "2020-07-10"),
                    f"{CO} 8-K: EPS of 2018-2020 with JDE Peet's earnings a quarter late (Item 7.01)", acc, "FY18 and FY19 diluted EPS, recast")
    i = fr.index(r"^2018 \| 2019 \| 2018 \| 2019 \| 2020$")
    ln, x = fr.row(r"^Diluted earnings per share attributable to Mondelēz International \|", i, end=i + 8)
    assert x[:2] == [2.23, 2.69], x
    R.append({"published": "2020-07-10", "source": s_, "eps": {"2018": 2.23, "2019": 2.69}, "revenue_usd_b": {}, "rows": [ln],
              "why": "FY18 $2.23 and FY19 $2.69 as the 8-K of 2020-07-09 recasts them (JDE Peet's earnings booked a quarter late)"})
    facts["restatements"] += R

    # ── guides (every one on the basis 'snacks') ──
    rel = {p["quarter"]: p for p in prints if p["quarter"] in relf}
    BOUND = "a one-sided bound, no figure (the last numeric figure for the year, if any, stands)"
    OPW = "the company's EPS without the costs it lists, not a GAAP figure"
    OMW = "the company's margin without the costs it lists, not the reported one"
    guides, n0 = facts["guides"], len(facts["guides"])
    sid_day = add_source(("8-K", "2018-09-07"), "2018-09-07", early("2018-09-07 08:04"), f"{CO} 8-K: the investor day and the Simplify to Grow Program (Items 2.05, 7.01)",
                         "0001193125-18-268664", "the 2018 and 2019 outlooks; the restructuring program to 2022")
    AT = {**{k: (p["published"], p["source"], f"{k} release", relf[k]) for k, p in rel.items()},
          "DAY": ("2018-09-07", sid_day, "8-K of 2018-09-07", F("0001193125-18-268664"))}

    def G(kind, at, fy, quote, **kw):
        pub, src, doc, f = AT[at]
        guides.append({"kind": kind, "fy": fy, "published": pub, "source": src, "doc": doc, "quote": f.quote(quote), "basis": "snacks", **kw})

    G("fy_org", "Q4 FY17", 2018, "For 2018, the company expects Organic Net Revenue to increase 1 to 2 percent.", org_pct=[1, 2])
    G("op_eps", "Q4 FY17", 2018, "The company also expects double-digit Adjusted EPS growth on a constant-currency basis.", why=OPW)
    G("op_margin", "Q4 FY17", 2018, "The company expects Adjusted Operating Income margin of approximately 17 percent.", why=OMW, level=[17, 17], base=16.3)
    s = ("The company maintains its full year 2018 outlook of Organic Net Revenue growth of 1 to 2 percent, Adjusted Operating Income margin of approximately 17 "
         "percent and double-digit Adjusted EPS growth on a constant-currency basis.")
    G("fy_org", "Q1 FY18", 2018, s, org_pct=[1, 2])
    G("op_eps", "Q1 FY18", 2018, s, why=OPW)
    G("op_margin", "Q1 FY18", 2018, s, why=OMW, level=[17, 17], base=16.3)
    G("fy_org", "Q2 FY18", 2018, "The company raised its full year 2018 outlook for Organic Net Revenue growth to the high end of the previous range of 1 to 2 percent.",
      org_pct=[1, 2])
    s = "The company maintained its outlook for Adjusted Operating Income margin of approximately 17 percent and double-digit Adjusted EPS growth on a constant-currency basis."
    G("op_eps", "Q2 FY18", 2018, s, why=OPW)
    G("op_margin", "Q2 FY18", 2018, s, why=OMW, level=[17, 17], base=16.3)
    G("fy_org", "DAY", 2018, "the company reaffirmed its full-year 2018 outlook with Organic Net Revenue growth at the high end of the range of 1 to 2 percent.", org_pct=[1, 2])
    s = "It expects Organic Net Revenue to increase 2 to 3 percent, Adjusted EPS to grow 3 to 5 percent on a constant currency basis"
    G("fy_org", "DAY", 2019, s, org_pct=[2, 3])
    G("op_eps", "DAY", 2019, s, why=OPW)
    G("fy_org", "Q3 FY18", 2018, "The company now expects full year 2018 Organic Net Revenue growth to be approximately 2 percent.", org_pct=[2, 2])
    s = "The company maintains its outlook for Adjusted Operating Income margin of approximately 17 percent and double-digit Adjusted EPS growth on a constant-currency basis."
    G("op_eps", "Q3 FY18", 2018, s, why=OPW)
    G("op_margin", "Q3 FY18", 2018, s, why=OMW, level=[17, 17], base=16.3)
    G("fy_org", "Q4 FY18", 2019, "The company continues to expect Organic Net Revenue growth to be between 2 and 3 percent.", org_pct=[2, 3])
    s = "The company maintains its outlook for Adjusted EPS growth of 3 to 5 percent on a constant-currency basis."
    G("op_eps", "Q4 FY18", 2019, s, why=OPW)
    G("fy_org", "Q1 FY19", 2019, "The company continues to expect Organic Net Revenue growth of between 2 and 3 percent.", org_pct=[2, 3])
    G("op_eps", "Q1 FY19", 2019, s, why=OPW)
    G("org_bound", "Q2 FY19", 2019, "the company now expects Organic Net Revenue growth of 3+ percent.", why=BOUND, level=3)
    G("op_eps", "Q2 FY19", 2019, "The company also increases its outlook for Adjusted EPS growth to ~5 percent on a constant-currency basis.", why=OPW)
    G("org_bound", "Q3 FY19", 2019, "the company now expects Organic Net Revenue growth of 3.5+ percent.", why=BOUND, level=3.5)
    G("op_eps", "Q3 FY19", 2019, "The company now expects Adjusted EPS growth of 5 to 7 percent on a constant-currency basis.", why=OPW)
    s = ("For 2020, the company expects performance in line with its long-term growth algorithm of 3+ percent Organic Net Revenue growth, high-single-digit percent "
         "Adjusted EPS growth on a constant-currency basis and Free Cash Flow of approximately $3 billion.")
    G("org_bound", "Q4 FY19", 2020, s, why=BOUND, level=3)
    G("op_eps", "Q4 FY19", 2020, s, why=OPW)
    G("withdrawn", "Q1 FY20", 2020, "Due to the COVID-19 pandemic, visibility is limited at this time in a number of markets, so the company is temporarily withdrawing its "
      "full-year outlook.")
    G("org_bound", "Q3 FY20", 2020, "For 2020, the company expects Organic Net Revenue growth of 3.5+ percent.", why=BOUND, level=3.5)
    G("op_eps", "Q3 FY20", 2020, "The company expects Adjusted EPS growth of 5+ percent on a constant-currency basis.", why=OPW)
    s = ("For 2021, the company expects performance in line with its long-term growth algorithm of 3+ percent Organic Net Revenue growth, high single-digit percent "
         "Adjusted EPS growth on a constant currency basis and Free Cash Flow of $3+ billion.")
    G("org_bound", "Q4 FY20", 2021, s, why=BOUND, level=3)
    G("op_eps", "Q4 FY20", 2021, s, why=OPW)
    hs = "Adjusted EPS Growth (at cst FX) | High single-digit"
    G("org_bound", "Q1 FY21", 2021, "Organic Net Revenue Growth | 3%+", why=BOUND, level=3)
    G("op_eps", "Q1 FY21", 2021, hs, why=OPW)
    G("org_bound", "Q2 FY21", 2021, "Organic Net Revenue Growth | 4%+", why=BOUND, level=4)
    G("op_eps", "Q2 FY21", 2021, hs, why=OPW)
    G("fy_org", "Q3 FY21", 2021, "Organic Net Revenue Growth | ~+4.5%", org_pct=[4.5, 4.5])
    G("op_eps", "Q3 FY21", 2021, hs, why=OPW)
    assert guides[:n0] == base["guides"] and all(x["published"] <= y["published"] for x, y in zip(guides, guides[1:]))
    relf["Q4 FY17"].quote("Adjusted Operating Income margin expanded 130 basis points to 16.3 percent.")      # the base of the 17 percent

    # ── dividends: the first filing read that states each rate ──
    for at, rate, rise, txt in (("Q2 FY18", 0.26, 18, "$0.26"), ("Q2 FY19", 0.285, 10, "$0.285"), ("Q2 FY20", 0.315, 11, "$0.315"), ("Q2 FY21", 0.35, 11, "$0.35")):
        facts["dividends"].append({"published": rel[at]["published"], "source": rel[at]["source"], "quarterly": rate, "basis": "snacks",
                                   "quote": relf[at].quote(f"declared a quarterly cash dividend of {txt} per share of Class A common stock, an increase of {rise} percent."),
                                   "note": f"{txt} a quarter ({at} release)"})

    # ── announced and closed deals and other events (text only): each from its first company filing until the next history vintage ──
    deals = facts["deals"]

    def D(topic, acc, pub, filed, title, quote, text, pat="*.rows.txt", at=None):
        s = rel[at]["source"] if at else sid.get(("8-K", pub)) or add_source(("8-K", pub), pub, filed, title, acc, text)
        deals.append({"topic": topic, "published": rel[at]["published"] if at else pub, "source": s,
                      "quote": (relf[at] if at else F(acc, pat)).quote(quote), "text": text})
    R_ = lambda topic, at, quote, text: D(topic, None, None, None, None, quote, text, at=at)
    D("keurig", "0001193125-18-022480", "2018-01-29", early("2018-01-29 07:48"), f"{CO} 8-K: the merger of Keurig and Dr Pepper Snapple (Item 8.01)",
      "Following the closing of the transaction, we expect our equity interest in KDP will be 13-14%.",
      "the 24.24% interest in Keurig is to become 13-14% of Keurig Dr Pepper, formed by a merger with Dr Pepper Snapple, pending")
    R_("buyback", "Q4 FY17", "approved a $6 billion increase to the company’s share repurchase authorization from $13.7 billion to $19.7 billion and extended the "
       "expiration date of the program to December 31, 2020.", "the share repurchase authorization is $19.7 billion through 2020")
    D("keurig", "0001193125-18-215145", "2018-07-10", early("2018-07-10 09:10"), f"{CO} 8-K: the Keurig Dr Pepper merger closed (Items 1.01, 1.02)",
      "Our 24.24% ownership interest in Keurig, inclusive of our loan receivable, has been exchanged for a 13.8% equity interest in KDP.",
      "the interest in Keurig was exchanged for 13.8% of Keurig Dr Pepper on 2018-07-09")
    R_("tates", "Q2 FY18", "On June 7, 2018, the company acquired a U.S. premium biscuit company, Tate’s Bake Shop", "Tate's Bake Shop (premium biscuits, U.S.) was acquired on 2018-06-07")
    D("program", "0001193125-18-268664", "2018-09-07", None, None, "the extension of our current restructuring program through 2022;",
      "the restructuring program, now Simplify to Grow, was extended to 2022 and raised by $1.3 billion to $5.4 billion of one-time costs")
    R_("cheese", "Q4 FY18", "On December 13, 2018, the company announced an agreement to sell its Kraft-branded cheese business in Middle East and Africa (MEA) to Arla Foods "
       "of Denmark.", "the Kraft-branded cheese business in the Middle East and Africa is to be sold to Arla Foods, pending")
    D("cheese", "0001193125-19-192402", "2019-07-12", late("2019-07-11 16:06", "2019-07-12"), f"{CO} 8-K: the cheese divestiture and the non-GAAP measures (Item 7.01)",
      "On May 28, 2019, we completed the sale of our Kraft-branded cheese business in the Middle East and Africa",
      "the Kraft-branded cheese business in the Middle East and Africa was sold on 2019-05-28", "8-K__*.rows.txt")
    R_("perfect", "Q2 FY19", "On June 19, 2019, the company announced an agreement to acquire a majority interest in Perfect Snacks",
       "a majority interest in Perfect Snacks (refrigerated nutrition bars) was agreed to be acquired")
    D("pandemic", "0001193125-20-100062", "2020-04-07", early("2020-04-07 09:22"), f"{CO} 8-K: supplemental disclosure on COVID-19 (Item 7.01)",
      "The rapid, worldwide spread of COVID-19 has created global economic disruption and uncertainty, including in our business.",
      "COVID-19: the company expects higher sales in the United States and some European markets and lower ones in some emerging markets, travel retail and foodservice")
    D("giveandgo", "0001193125-20-100062", "2020-04-07", None, None, "to fund the completion of our previously announced acquisition of Give & Go Prepared Foods Corp.",
      "borrowings funded the acquisition of Give & Go (sweet baked goods)")
    R_("buyback", "Q1 FY20", "The company suspended its share repurchase program in March, providing flexibility and prioritizing cash and liquidity while managing the "
       "COVID-19 situation and response.", "share repurchases of up to $19.7 billion are authorized through 2020, suspended since March 2020")
    R_("kdp", "Q1 FY20", "which reduced its ownership interest by 0.5% to 13.1% of the total outstanding shares.", "Keurig Dr Pepper shares were sold, leaving 13.1%")
    D("jde", "0001193125-20-157978", "2020-06-02", early("2020-06-02 09:07"), f"{CO} 8-K: the JDE Peet's share offering (Items 1.01, 1.02, 8.01)",
      "Following Settlement, we will hold between 22.9% and 23.4% of JDE Peet’s depending upon the exercise of the over-allotment option.",
      "the Jacobs Douwe Egberts interest became one in JDE Peet's, listed in Amsterdam, and a part was sold, leaving between 22.9% and 23.4%", "8-K__*.rows.txt")
    D("jde", "0001193125-20-190451", "2020-07-10", None, None, "Following Settlement and the exercise of the over-allotment option, we hold 22.9% equity interest in JDE Peet’s.",
      "the Jacobs Douwe Egberts interest became one in JDE Peet's, listed in Amsterdam, and a part was sold, leaving 22.9%", "8-K__*.rows.txt")
    R_("kdp", "Q3 FY20", "which reduced its ownership interest by 0.9% to 11.2% of the total outstanding shares.", "more Keurig Dr Pepper shares were sold, leaving 11.2%")
    R_("buyback", "Q4 FY20", "The company resumed its share repurchase program in November after suspending it in March",
       "share repurchases resumed in November 2020 under the $19.7 billion authorization")
    R_("kdp", "Q4 FY20", "which reduced the company’s ownership interest by 2.8% to 8.4% of the total outstanding shares.",
       "more Keurig Dr Pepper shares were sold, leaving 8.4%")
    R_("acquisitions", "Q1 FY21", "On April 1, 2021, the company acquired Gourmet Food Holdings Pty Ltd, a leading Australian food company in the premium biscuit and cracker "
       "category.", "the rest of Hu (chocolate, U.S.), a majority of Grenade (nutrition bars, U.K.) and Gourmet Food (biscuits, Australia) were acquired in 2021")
    relf["Q1 FY21"].quote("On March 25, 2021, the company acquired a majority interest in Lion/Gemstone Topco Ltd (“Grenade”)")
    relf["Q1 FY21"].quote("On January 4, 2021, the company acquired the remaining 93% of equity of Hu Master Holdings")
    R_("chipita", "Q2 FY21", "On May 26, 2021, the company announced an agreement to acquire Chipita S.A.", "Chipita (croissants and baked snacks, Central and Eastern "
       "Europe) is agreed to be acquired")
    R_("kdp", "Q2 FY21", "which reduced its ownership interest by 2% to 6.4% of the total outstanding shares.", "more Keurig Dr Pepper shares were sold, leaving 6.4%")
    R_("kdp", "Q3 FY21", "which reduced its ownership interest by 1% to 5.3% of the total outstanding shares.", "more Keurig Dr Pepper shares were sold, leaving 5.3%")
    assert all(x["published"] <= y["published"] for x, y in zip(deals[len(base["deals"]):], deals[len(base["deals"]) + 1:]))

    # ── the one-off tests, per share after tax, each on its own Q4 release (under half, or over double, the EPS without the items: distorted) ──
    t = facts["one_off_tests"]
    t["rows_2018"], t["tests_2018"] = [], {}
    for fy, eps, adj in ((2017, 1.91, 2.14), (2018, 2.28, 2.43), (2019, 2.65, 2.47), (2020, 2.47, 2.59)):
        f = relf[f"Q4 FY{fy % 100}"]
        i = f.index(rf"^Diluted EPS attributable to Mondelēz International \(GAAP\) \| {eps:.2f} \|")
        j = f.index(rf"^Adjusted EPS \(Non-GAAP\) \| {adj:.2f} \|", i)
        items = []
        for x in f.lines[i + 1:j]:                        # each item's first cell: a cost is added back, a benefit (in parentheses) taken out
            c = x.split("|")[1].strip()
            record(f.files, x)
            items.append(0.0 if c == "—" else float(c.strip("()")) * (-1 if c.startswith("(") else 1))
        assert 10 < len(items) < 25 and abs(eps + sum(items) - adj) < 0.03, (fy, eps, sum(items), adj)
        cost, ben = round(sum(x for x in items if x > 0), 2), round(-sum(x for x in items if x < 0), 2)
        x = {"eps": eps, "without_items": adj, "costs": cost, "without_costs": round(eps + cost, 2), "share": round(eps / (eps + cost), 2), "benefits": ben,
             "without_benefits": round(eps - ben, 2), "ratio_to_ex_benefits": round(eps / (eps - ben), 2), "distorted": False}
        assert (x["share"] < 0.5 or x["ratio_to_ex_benefits"] > 2) == x["distorted"], (fy, x)
        t["tests_2018"][f"{fy} snacks"] = x
        t["rows_2018"] += [f.lines[i], f.lines[j]]
        record(f.files, f.lines[i])

    # ── every earlier fact unchanged ──
    for k, x in base.items():
        if k == "_doc":
            continue
        y = facts[k]
        assert (y[:len(x)] == x) if isinstance(x, list) else all(y[z] == x[z] for z in x) if isinstance(x, dict) else x == y, (k, "an earlier fact changed")
    facts["_doc"] = ("Dated facts for the MDLZ retrospective series (Kraft Foods Inc., KFT, to 2012-10-01; Mondelēz International, Inc., MDLZ, from 2012-10-02), "
                     "2008-2021, generated by retro/generators/mdlz/gen_mdlz.py, gen_mdlz_2010.py, gen_mdlz_2014.py and gen_mdlz_2018.py from the filings; do not edit "
                     "by hand. Every value has a source and the date it became public.")
    with open(a.out, "w", encoding="utf-8") as fh:
        json.dump(facts, fh, ensure_ascii=False, indent=1)
        fh.write("\n")
    with open(os.path.join(a.filings, "checklist_mdlz_2018.json"), "w", encoding="utf-8") as fh:
        json.dump(CHECK, fh, ensure_ascii=False, indent=1)
    print(json.dumps(t["tests_2018"]))
    print(f"{a.out}: {len(sources)} sources, {len(prints)} prints, {len(vint)} vintages, {len(facts['restatements'])} restatements, {len(guides)} guides, "
          f"{len(deals)} deals; {sum(map(len, CHECK.values()))} strings to check")


if __name__ == "__main__":
    main()
