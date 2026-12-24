#!/usr/bin/env python3
"""
Extend retro/facts/MDLZ.json to 2022-2026: Mondelēz International, Inc. (NASDAQ: MDLZ), CIK 1103982.

    python3 -I retro/generators/mdlz/gen_mdlz_2022.py --filings <dir> [--out retro/facts/MDLZ.json]

<dir> is the edgar.py download folder of the four generators before it, plus
    edgar.py fetch 1103982 <dir> --from 2022-01-01 --to 2026-12-31 --forms 8-K 8-K/A 10-K 10-K/A 10-Q 10-Q/A
gen_mdlz_2018.py is run first into a scratch file; every fact it writes stays unchanged (asserted) and the facts below are appended.

Rules (retro/README.md, "MDLZ 2022-2026"): the section's EPS rule stands (diluted GAAP EPS from continuing operations; Adjusted EPS shown only).
The 10-Ks from FY2021 have no five-year table: each gives its three statement years and earlier years keep the latest filing that reported them.
No filing of the range restates a year's GAAP EPS, and no year is distorted under the one-off tests. GLP1 is read on the 10-Ks' words
('theme_reads'; 'glp1_acknowledged' from the FY2023 10-K, the first that names weight-loss drugs).
"""
import argparse
import copy
import glob
import json
import os
import re
import subprocess
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from gen_mdlz import CHECK, URL, Filing, g1, mg, nums, record  # noqa: E402
from gen_mdlz_2018 import CO, cells, usd, usm  # noqa: E402


def money_cells(ln):
    """The dollar cells of a reconciliation row, a dash read as zero and percent cells left out."""
    out = []
    for c in [c.strip() for c in ln.split("|")[1:]]:
        if c in ("—", "–", "-"):
            out.append(0.0)
        elif re.fullmatch(r"\(?\$?[\d,]+(\.\d+)?\)?", c):
            out.append(float(c.strip("()").replace("$", "").replace(",", "")) * (-1 if c.startswith("(") else 1))
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--filings", required=True)
    ap.add_argument("--out", default=os.path.join(HERE, "..", "..", "facts", "MDLZ.json"))
    a = ap.parse_args()
    with tempfile.TemporaryDirectory() as t:
        subprocess.run([sys.executable, "-I", os.path.join(HERE, "gen_mdlz_2018.py"), "--filings", a.filings, "--out", os.path.join(t, "b.json")],
                       check=True, stdout=subprocess.DEVNULL)
        base = json.load(open(os.path.join(t, "b.json"), encoding="utf-8"))
    CHECK.update(json.load(open(os.path.join(a.filings, "checklist_mdlz_2018.json"), encoding="utf-8")))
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
    P = {1: "January - March", 2: "April - June", 3: "July - September", 4: "October - December"}
    N = {1: "Q2 FY{} print (late July)", 2: "Q3 FY{} print (around the end of October)", 3: "Q4 FY{} print (around the end of January)", 4: "Q1 FY{} print (late April)"}
    REL = [
        (2021, 4, "0001193125-22-019794", "2022-01-28", "2022-01-27 16:15", 5.4, [2.8, 2.6], 0.71),
        (2022, 1, "0001193125-22-120254", "2022-04-27", "2022-04-26 16:12", 8.6, [3.8, 4.8], 0.84),
        (2022, 2, "0001193125-22-202055", "2022-07-27", "2022-07-26 16:10", 13.1, [5.1, 8.0], 0.67),
        (2022, 3, "0001193125-22-274924", "2022-11-02", "2022-11-01 16:12", 12.1, [0.7, 11.4], 0.74),
        (2022, 4, "0001193125-23-020409", "2023-02-01", "2023-01-31 16:34", 15.4, [1.6, 13.8], 0.73),
        (2023, 1, "0001103982-23-000017", "2023-04-28", "2023-04-27 16:09", 19.4, [3.2, 16.2], 0.89),
        (2023, 2, "0001103982-23-000041", "2023-07-28", "2023-07-27 16:08", 15.8, [0.0, 15.8], 0.76),
        (2023, 3, "0001103982-23-000073", "2023-11-02", "2023-11-01 16:08", 15.7, [3.8, 11.9], 0.82),
        (2023, 4, "0001103982-24-000011", "2024-01-31", "2024-01-30 16:10", 9.8, [-0.4, 10.2], 0.84),
        (2024, 1, "0001103982-24-000052", "2024-05-01", "2024-04-30 16:07", 4.2, [-2.1, 6.3], 0.95),
        (2024, 2, "0001103982-24-000091", "2024-07-31", "2024-07-30 16:07", 2.5, [-2.2, 4.7], 0.86),
        (2024, 3, "0001103982-24-000102", "2024-10-30", "2024-10-29 16:07", 5.4, [0.3, 5.1], 0.99),
        (2024, 4, "0001103982-25-000024", "2025-02-05", "2025-02-04 16:12", 5.2, [0.1, 5.1], 0.65),
        (2025, 1, "0001103982-25-000126", "2025-04-30", "2025-04-29 16:09", 3.1, [-3.5, 6.6], 0.74),
        (2025, 2, "0001103982-25-000187", "2025-07-30", "2025-07-29 16:10", 5.6, [-1.5, 7.1], 0.73),
        (2025, 3, "0001628280-25-046750", "2025-10-29", "2025-10-28 16:09", 3.4, [-4.6, 8.0], 0.73),
        (2025, 4, "0001628280-26-005016", "2026-02-04", "2026-02-03 16:17", 5.1, [-4.8, 9.9], 0.72),
        (2026, 1, "0001628280-26-027915", "2026-04-29", "2026-04-28 16:07", 3.0, [-0.5, 3.5], 0.67),
        (2026, 2, "0001628280-26-050157", "2026-07-29", "2026-07-28 16:09", 2.2, [0.7, 1.5], 0.73),
        (2026, 3, "0001628280-26-068233", "2026-10-30", "2026-10-29 16:09", 2.1, [1.8, 0.3], 0.78),
    ]
    # the items of $100M or more in the reported operating income, from the release's own reconciliation: row -> (words for a cost, words for a gain)
    ITEMS = [
        (r"Mark-to-market \(gains\)/losses from derivatives", "a ${}M mark-to-market loss on derivatives", "a ${}M mark-to-market gain on derivatives"),
        (r"European Commission legal matter", "a ${}M charge for the European Commission legal matter", None),
        (r"Incremental costs due to war in Ukraine", "${}M of costs of the war in Ukraine", None),
        (r"Acquisition-related (?:costs|items)", "${}M of acquisition-related costs", "${}M of acquisition-related gains"),
        (r"Acquisition integration costs and contingent consideration adjustments", "${}M of acquisition integration costs and contingent consideration adjustments",
         "a ${}M benefit in acquisition integration costs and contingent consideration adjustments"),
        (r"Intangible asset impairment charges", "${}M of intangible asset impairment charges", None),
        (r"Gain on divestiture", None, "a ${}M gain on a divestiture"),
    ]

    def items_of(f, sales, gp, oi):
        """The listed items of one quarter in its operating income: the reconciliation that starts from its reported figures. The last cell of a row is
        operating income in both layouts (three columns to Q1 FY26, one per segment from Q2 FY26)."""
        heads = [i for i, x in enumerate(f.lines) if x.startswith(f"Reported (GAAP) | {sales:,.0f} | {gp:,.0f} | ") and f"| {oi:,.0f} |" in x] or \
            [i for i, x in enumerate(f.lines) if x.startswith(f"Reported (GAAP) | {gp:,.0f} | ") and x.endswith(f" | {oi:,.0f}")]
        assert heads, (f.acc, sales, "no reconciliation of the quarter")
        i = heads[0]
        j = next(k for k in range(i, i + 30) if f.lines[k].startswith("Adjusted (Non-GAAP) |"))
        out, rows = [], []
        for x in f.lines[i + 1:j]:
            for rx, cost, gain in ITEMS:
                if re.match(rx + r" \|", x) and abs(v := money_cells(x)[-1]) >= 100:
                    assert (cost if v > 0 else gain), (f.acc, x)
                    out.append((cost if v > 0 else gain).format(f"{abs(v):,.0f}"))
                    rows.append(x)
                    record(f.files, x)
        return " and ".join(out) if len(out) < 3 else ", ".join(out[:-1]) + " and " + out[-1], rows

    with open(os.path.join(a.filings, "allrows.json"), encoding="utf-8") as fh:
        accepted = {r[3]: r[1] for r in json.load(fh)}
    prints, relf = facts["prints"], {}
    TAX = r"^(Provision for income taxes|Benefit/\(provision\) for income taxes|Income tax \(provision\)/benefit|Income tax provision) \|"
    for fy, q, acc, pub, acc_t, org, drv, adj in REL:
        quarter = f"Q{q} FY{fy % 100}"
        period, nxt = f"{P[q]} {fy}", N[q].format((fy + (q == 4)) % 100)
        f = relf[quarter] = F(acc, X)
        h_, m_ = map(int, accepted[acc][11:16].split(":"))                    # EDGAR's index is in UTC: 4 or 5 hours ahead of ET
        assert accepted[acc][:10] == acc_t[:10] and int(acc_t[11:13]) in (h_ - 4, h_ - 5) and int(acc_t[14:]) == m_ and acc_t[11:] > "16:00", (quarter, accepted[acc])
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
        if (fy, q) < (2026, 2):
            s = f.index(r"^(Average|Weighted-average) shares outstanding:", i)
            rows["shares"], v["shares"] = f.row(r"^Diluted \| ", s, end=s + 3)
        else:                                             # from Q2 FY26 the statement has no share counts: the earnings reconciliation's, one line a period
            x = [f.row(r"^Diluted Average Shares Outstanding \|", nth=n) for n in range(4)]
            rows["shares"], v["shares"] = x[0][0], [y[1][0] for y in x]
        assert len({len(x) for x in v.values()}) == 1 and len(v["sales"]) == (2 if q == 1 else 4), (quarter, v)
        org_row = next(ln for ln in f.lines if ln.startswith("Mondelēz International | "))      # the first table's company row is the quarter's
        pc, pp = cells(re.sub(r"(\d\)?) pp", r"\1pp", re.sub(r"\| [-—–] ?pp", "| 0.0pp", org_row)))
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
        now, r1 = items_of(f, r["sales_m"], r["gm_m"], r["oi_m"])
        ago, r0 = items_of(f, r["sales_prior_m"], r["gm_prior_m"], r["oi_prior_m"])
        oneoff = (f", with {now} in it" if now else "") + (f", against a year-ago quarter with {ago}" if ago else "")
        if r1 or r0:
            p["rows"]["one_off"] = " / ".join(r1 + r0)
        p["margin_note"] = (f"gross margin {gm:.2f}% ({p['gm_bp']:+.0f}bp), operating income {usm(r['oi_m'])}{oneoff}, a {om:.2f}% operating margin "
                            f"({p['opm_bp']:+.0f}bp)")
        if (fy, q) < (2026, 2):
            ln = f.row(rf"^Adjusted EPS \(Non-GAAP\) \| {adj:.2f} \|")[0]
        else:                                             # from Q2 FY26 the EPS is the last column of the earnings reconciliation
            ln = f.row(rf"^Adjusted \(Non-GAAP\) \| .* \| {adj:.2f}$", f.index(r"^Schedule 6a$"))[0]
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
                "tax_note": f"{lab} income taxes ${tax:,.0f}M / earnings before income taxes ${y['ebt'][0]:,.0f}M ({quarter} release)",
                "sales_growth": g1(y["sales"][1], y["sales"][0]), "rows": rows,
                "note": f"the {quarter} release's fiscal year: diluted EPS ${y['eps'][0]:.2f}, net revenues ${y['sales'][0]:,.0f}M, "
                        f"{y['shares'][0]:,.0f}M diluted shares (the 10-K replaces them)"}
        prints.append(p)

    # ── the 10-Ks: three statement years each (Item 6 is reserved) ──
    DAY = "during the session"
    TENK = {2021: ("0001103982-22-000003", "2022-02-04", f"accepted 2022-02-04 13:40 ET, {DAY}"),
            2022: ("0001103982-23-000006", "2023-02-03", f"accepted 2023-02-03 12:06 ET, {DAY}"),
            2023: ("0001103982-24-000019", "2024-02-02", f"accepted 2024-02-02 15:50 ET, {DAY}"),
            2024: ("0001103982-25-000030", "2025-02-05", f"accepted 2025-02-05 14:52 ET, {DAY}"),
            2025: ("0001628280-26-005345", "2026-02-04", f"accepted 2026-02-04 12:39 ET, {DAY}")}
    CORE = ("Our core business is making and selling chocolate, biscuits and baked snacks, with additional businesses in adjacent, locally relevant categories "
            "including gum & candy, cheese & grocery and powdered beverages around the world.")
    SN = "chocolate, biscuits and baked snacks, gum and candy, cheese and grocery products and powdered beverages"
    COMP = ("We operate in a highly competitive industry and we face risks related to the execution of our strategy and our timely response to channel shifts and "
            "pricing and other competitive pressures.")
    COMP2 = ("We operate in a highly competitive industry where we face risks related to the execution of our strategy as well as our ability or willingness to "
             "respond, timely or otherwise, to channel shifts, pricing and other competitive pressures.")
    EC = "The rapid growth of some channels, such as discounters as well as digital commerce"
    EC2 = "The rapid growth of some channels, such as discounters and digital commerce"
    CLOUD = "Our use of new and emerging technologies such as cloud-based services and mobile applications continues to evolve"
    AG = "Decreased agricultural productivity caused by climate change might limit the availability of the commodities we purchase and use"
    AI = "the rapid evolution and increased adoption of artificial intelligence technologies may intensify our cybersecurity risks"
    # business line; the business sentence; the competition risk's heading; the e-commerce sentence's start; the interests' quotation; cloud words and count;
    # the climate words; the buyback (quotation, words); the reading of GENAI
    TEXT = {
        2021: ("snacks (biscuits, chocolate, gum and candy), powdered beverages, cheese and grocery products; interests at the FY2021 10-K of 22.8% in JDE Peet's and 5.3% "
               "in Keurig Dr Pepper (coffee and drinks)",
               "We make and sell primarily snacks, including biscuits (cookies, crackers and salted snacks), chocolate, gum & candy, as well as various cheese & grocery "
               "and powdered beverage products.", COMP, EC, "As of December 31, 2021, we owned 22.8%, 5.3%, 50.0% and 49.0%, respectively", CLOUD, 1, AG,
               ("Our Board of Directors has authorized the repurchase of $23.7 billion of our Common Stock through December 31, 2023.", "23.7", 2023), None),
        2022: (SN + "; interests at the FY2022 10-K of 19.7% in JDE Peet's and 5.3% in Keurig Dr Pepper (coffee and drinks)", CORE, COMP, EC,
               "As of December 31, 2022, we owned 19.7%, 5.3%, 50.0% and 49.0%, respectively", CLOUD, 1, AG,
               ("authorized a new program for the repurchase of up to $6.0 billion of our Common Stock through December 31, 2025.", "6.0", 2025), None),
        2023: (SN + "; an interest at the FY2023 10-K of 17.7% in JDE Peet's (coffee)", CORE, COMP2, "There may be further shifts in the relative size of shopping channels in addition to the increasing role of digital commerce",
               "As of December 31, 2023, we owned 17.7%, 50.0% and 49.0%, respectively", CLOUD, 1,
               "Decreased agricultural productivity caused by climate change has and in the future may continue to limit the availability of the commodities we purchase and use",
               ("authorized a program for the repurchase of up to $6.0 billion of our Common Stock through December 31, 2025, excluding excise tax.", "6.0", 2025),
               ("as a risk to its data security and its intellectual property", AI)),
        2024: (SN, CORE, COMP2, EC2, "in 2024 we sold our remaining equity investment in JDE Peet’s N.V.", CLOUD, 4,
               "Decreased agricultural productivity caused by climate change has limited and in the future may continue to limit the availability of the commodities we "
               "purchase and use",
               ("authorized a new program for the repurchase of up to $9.0 billion of our Common Stock through December 31, 2027, excluding excise tax.", "9.0", 2027),
               ("as a tool, and as a risk to its brands, its data security and its intellectual property", AI)),
        2025: (SN, CORE, COMP2, EC2, None, "Our use of technologies such as cloud-based services and applications continues to evolve", 4,
               "Decreased agricultural productivity caused by such physical risks has limited and in the future may continue to limit the availability of the commodities we "
               "purchase and use",
               ("authorized a program for the repurchase of up to $9.0 billion of our Common Stock through December 31, 2027, excluding excise taxes.", "9.0", 2027),
               ("as a tool, and as a risk to its brands, its data security and its compliance costs",
                "the rapid evolution and increased adoption of artificial intelligence may intensify our cybersecurity risks")),
    }
    GLP_HEAD = "We must correctly predict, identify, interpret and meet changes in consumer preferences and demand and offer new and improved products that meet those changes."
    WL = r"GLP-?1|weight.loss|obesity|semaglutide"
    vint = facts["history_vintages"]
    pv = vint[-1]
    assert (pv["doc"], pv["published"]) == ("FY2020 10-K", "2021-02-05")
    table = {}
    for d, s, k in (("eps_normalized", "eps_sources", "eps"), ("revenue_usd_b", "revenue_sources", "rev"), ("diluted_shares_m", "shares_sources", "sh")):
        for y, x in pv[d].items():
            table.setdefault(k, {})[y] = (x, pv[s][y])
    excluded = {y: dict(x) for y, x in pv["eps_excluded"].items()}
    margins, net = dict(pv["op_margins"]), dict(pv["eps_gaap"])
    NAMES = {"AMEA": "Asia, Middle East & Africa"}
    for fy, (acc, pub, filed) in TENK.items():
        f = F(acc, "10-K__*.rows.txt")
        bl, q1, q2, ecs, own_q, cl_q, cl_n, ag, (bq, amt, yr), ai = TEXT[fy]
        src = add_source(("10-K", fy), pub, filed, f"{CO} FY{fy} 10-K", acc, "the statements of its three fiscal years; history vintage")
        assert re.search(r"^Item 6\. (\| )?Reserved", f.text, re.M), (fy, "Item 6")
        years = [fy - k for k in range(3)]
        i = next(n for n, x in enumerate(f.lines) if re.match(r"^Net revenues \| [\d,]+ \| [\d,]+ \| [\d,]+$", x) and f.lines[n + 1].startswith("Cost of sales |"))
        assert re.match("^" + r" \| ".join(map(str, years)), f.lines[i - 1]), (fy, f.lines[i - 1])
        rows, st = {}, {}
        for k, rx in {"sales": r"^Net revenues \|", "gm": r"^Gross profit \|", "oi": r"^Operating income \|", "ebt": r"^Earnings before income taxes \|", "tax": TAX,
                      "eps": r"^Diluted earnings per share attributable to Mondelēz International \|"}.items():
            rows[k], st[k] = f.row(rx, i, end=i + 26)
        rows["shares"], sh = f.row(r"^Weighted-average shares for diluted EPS \| \d,\d{3} \| \d,\d{3} \| \d,\d{3}$")
        ol, ov = f.row(r"^Net cash provided by operating activities \| [\d,]+ \| [\d,]+ \| [\d,]+$")
        cl, cv = f.row(r"^Capital expenditures \| \([\d,]+\) \| ")
        assert all(len(x) == 3 for x in (*st.values(), sh, ov, cv)), (fy, st)
        sv, ev = st["sales"], st["eps"]
        for n, y in enumerate(map(str, years)):
            assert y not in table["eps"] or table["eps"][y][0] == ev[n], (fy, y, "a restated year needs its note")
            table["rev"][y], table["eps"][y], table["sh"][y], net[y] = (round(sv[n] / 1000, 3), src), (ev[n], src), (sh[n], src), ev[n]
            margins[y] = mg(st["oi"][n], sv[n])
        low = f.text.lower()
        for w in ("cyclical", "streaming", "electric vehicle", "electric car", "cryptocurrenc", "bitcoin", "blockchain", "digital currenc", "e-commerce"):
            assert w not in low, (fy, w)
        assert len(re.findall(r"\bcloud\b", low)) == cl_n, (fy, "cloud")
        sent = re.split(r"(?<=[.])\s", f.ntext)
        ec = next(x for x in sent if x.startswith(ecs)).strip()
        for x in [q1, q2, ec, cl_q, ag, bq] + ([own_q] if own_q else []):
            f.quote(x)
        # the PEP tests: does a heading (bold or italic text of the HTML document) name e-commerce? does a risk factor name weight-loss drugs?
        with open(f.files[0].replace(".rows.txt", ".htm"), encoding="utf-8", errors="replace") as fh:
            h = fh.read()
        heads = [re.sub(r"<[^>]+>", "", x) for x in re.findall(r"<(?:b|i)\b[^>]*>(.*?)</(?:b|i)>", h, re.S | re.I)] + \
            re.findall(r"font-(?:weight:(?:bold|700)|style:italic)[^>]*>([^<]*)<", h)
        assert [x for x in heads if "We operate in a highly competitive industry" in x] and not \
            [x for x in heads if re.search(r"e-?commerce|digital commerce|online|internet", x, re.I)], (fy, "a heading names e-commerce")
        wl = [x.strip() for x in sent if re.search(WL, x, re.I)]
        assert len(wl) == (fy >= 2023), (fy, wl)
        has_ai = "artificial intelligence" in low
        assert has_ai == bool(ai), (fy, "artificial intelligence")
        tl = f.quote(bq)
        cash = f"share repurchases of up to ${amt} billion authorized through {yr} (the FY{fy} 10-K)"
        i = next(n for n, x in enumerate(f.lines) if x == "Net revenues:" and re.match(r"^Latin America \| [\d,]+ \| ", f.lines[n + 1])
                 and re.match(rf"^Net revenues \| {sv[0]:,.0f} \| ", f.lines[n + 5]))
        gr, grows = [], []
        for x in f.lines[i + 1:i + 5]:
            record(f.files, x)
            nm = x.split(" | ")[0]
            gr.append([NAMES.get(nm, nm), round(nums(x)[0] / 1000, 3), g1(nums(x)[1], nums(x)[0])])
            grows.append(x)
        assert abs(sum(x[1] for x in gr) - sv[0] / 1000) < 1e-6, gr
        lab = f"FY{fy % 100:02d}"
        sal, oi, ebt, tax = sv[0], st["oi"][0], st["ebt"][0], -st["tax"][0]
        ey = [y for y in table["eps"] if y not in excluded]
        ex = {y: dict(x) for y, x in sorted(excluded.items())}
        ss = lambda k, i_: {y: table[k][y][i_] for y in sorted(table[k])}
        reads = {"ECOMMERCE": f"the company makes packaged food and sells it through retailers, so it is not a business e-commerce displaces, and no heading of the FY{fy} "
                              f"10-K's risk factors names e-commerce (the competition risk's names 'channel shifts'); a sentence there does: '{ec}'",
                 "STREAMING": f"the FY{fy} 10-K does not contain the word streaming",
                 "ENERGY_TRANSITION": f"the FY{fy} 10-K says '{ag}', a risk to its ingredients, and the company holds no fuel reserves",
                 "EV": f"the FY{fy} 10-K does not mention electric vehicles, and the company makes no vehicle, vehicle part or fuel",
                 "CRYPTO": f"the FY{fy} 10-K does not mention cryptocurrencies, blockchain or digital currencies, and the company runs no payment or trading network"}
        if fy <= 2022:
            reads["GENAI"] = f"the FY{fy} 10-K does not mention artificial intelligence, and the company sells food, not software, services or information"
        else:
            reads["GENAI"] = f"the FY{fy} 10-K names artificial intelligence {ai[0]} ('{f.quote(ai[1])}'), not as a substitute for its products"
        if fy == 2022:                                    # in force on 2023-08-08; the later reports to the next 10-K don't name the drugs either
            reads["GLP1"] = (f"in scope, as it names snacks, but the FY{fy} 10-K does not mention GLP-1 or other weight-loss drugs, so it stays off the watch list "
                             "(a theme joins it once a company filing names it)")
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
                             f"(the FY{fy} 10-K's three statement years, earlier years from earlier filings: it has no five-year table); the company's Adjusted EPS is "
                             "not used (it removes costs booked in several years)",
            "shares_note": "diluted weighted average shares, millions, each year from the latest filing that reports it",
            "margin_signal_name": "Operating margin change", "kind": "DURABLE", "kind_text": "A branded snack food and beverage company",
            "why": f"'{q1}' '{q2}' (the FY{fy} 10-K, which does not call the business cyclical, so DURABLE, label only)",
            "cloud_note": f"the FY{fy} 10-K names the cloud only for its own systems ('{cl_q}')", "theme_reads": reads, "groups": gr,
            "groups_basis": f"{lab} segment net revenues (FY{fy} 10-K)", "group_rows": grows,
            "fcf_b": round((ov[0] + cv[0]) / 1000, 2), "fcf_label": lab,
            "fcf_note": f"net cash provided by operating activities ${ov[0]:,.0f}M less capital expenditures ${-cv[0]:,.0f}M (the statement of cash flows)",
            "cash_return_text": cash, "rows": {**rows, "cfo": ol, "capex": cl, "buyback": tl}}
        if fy >= 2023:
            v["glp1_acknowledged"] = {"doc": f"FY{fy} 10-K", "heading": f.quote(GLP_HEAD), "risk_quote": f.quote(wl[0])}
        vint.append(v)
    # no report between the FY2022 and the FY2023 10-K names weight-loss drugs (GLP1 is live from 2023-08-08)
    for sub, acc in (("eightk", "0001103982-23-000041"), ("tenq", "0001103982-23-000043"), ("eightk", "0001103982-23-000055"), ("eightk", "0001103982-23-000073"),
                     ("tenq", "0001103982-23-000075"), ("eightk", "0001103982-24-000010"), ("eightk", "0001103982-24-000011")):
        for path in glob.glob(os.path.join(a.filings, sub, acc, "*.rows.txt")):
            with open(path, encoding="utf-8", errors="replace") as fh:
                assert not re.search(WL, fh.read(), re.I), (path, "names weight-loss drugs")
    # the six 8-Ks that recast results move non-GAAP measures alone: no vintage
    for acc, eps in (("0001193125-22-006740", None), ("0001193125-22-260616", 3.04), ("0001193125-23-097820", 1.96), ("0001103982-23-000055", 1.96),
                     ("0001103982-24-000010", 1.96), ("0001103982-25-000005", 3.62)):
        t = F(acc, "8-K__*.rows.txt").ntext
        assert re.search(r"Our U\.S\. GAAP results, which include .{0,200}?(will|did) not change from", t) and "supplemental non-GAAP financial information" in t, acc
        assert eps is None or re.search(rf"Diluted (EPS|earnings per share) attributable to Mondelēz International \| .{{0,30}}{eps:.2f}", t), (acc, eps)

    # ── guides (every one on the basis 'snacks') ──
    rel = {p["quarter"]: p for p in prints if p["quarter"] in relf}
    BOUND = "a one-sided bound, no figure (the last numeric figure for the year, if any, stands)"
    OPW = "the company's EPS without the costs it lists, not a GAAP figure"
    guides, n0 = facts["guides"], len(facts["guides"])

    def G(kind, at, fy, quote, **kw):
        p = rel[at]
        guides.append({"kind": kind, "fy": fy, "published": p["published"], "source": p["source"], "doc": f"{at} release", "quote": relf[at].quote(quote),
                       "basis": "snacks", **kw})

    def outlook(at, fy, s, org=None, bound=None, s2=None):
        """One release's outlook: the organic guide (a range or a one-sided bound), then the Adjusted EPS guide (the same sentence, or its own)."""
        if bound is not None:
            G("org_bound", at, fy, s, why=BOUND, level=bound)
        else:
            G("fy_org", at, fy, s, org_pct=org)
        G("op_eps", at, fy, s2 or s, why=OPW)

    outlook("Q4 FY21", 2022, "For 2022, the company expects performance in line with its long-term growth algorithm of 3+ percent Organic Net Revenue growth, high single-digit "
            "Adjusted EPS growth on a constant currency basis and Free Cash Flow of $3+ billion.", bound=3)
    outlook("Q1 FY22", 2022, "For 2022, the company now expects 4+ percent Organic Net Revenue growth, which reflects the strength of its first quarter and higher pricing "
            "related to increased input costs.", bound=4,
            s2="The company also now expects mid-to-high single digit Adjusted EPS growth on a constant currency basis due to the current estimates of the loss of earnings "
               "from the war in Ukraine and material commodity cost increases due primarily to increases in energy costs.")
    outlook("Q2 FY22", 2022, "For 2022, the company now expects 8+ percent Organic Net Revenue growth, which reflects the strength of its first half and higher pricing related "
            "to increased input costs.", bound=8,
            s2="The company’s expectation of mid-to-high single digit Adjusted EPS growth on a constant currency basis remains unchanged.")
    outlook("Q3 FY22", 2022, "now expects 10+ percent Organic Net Revenue growth versus the prior outlook of 8+ percent, which reflects the strength of its year-to-date "
            "performance.", bound=10, s2="The company’s expectation for Adjusted EPS growth on a constant currency basis is now 10+ percent versus the prior outlook of "
                                         "mid-to-high single digits.")
    outlook("Q4 FY22", 2023, "For 2023, the company expects Organic Net Revenue growth of 5 to 7 percent, high single-digit Adjusted EPS growth on a constant currency basis and "
            "Free Cash Flow of $3.3+ billion.", org=[5, 7])
    outlook("Q1 FY23", 2023, "now expects 10+ percent Organic Net Revenue growth versus the prior outlook of 5 to 7 percent, which reflects the strength of its year-to-date "
            "performance.", bound=10, s2="The company's expectation for Adjusted EPS growth on a constant currency basis is now 10+ percent versus the prior outlook of high "
                                         "single digits.")
    outlook("Q2 FY23", 2023, "now expects 12+ percent Organic Net Revenue growth versus the prior outlook of 10+ percent, which reflects the strength of its year-to-date "
            "performance.", bound=12, s2="The company's expectation for Adjusted EPS growth on a constant currency basis is now 12+ percent versus the prior outlook of 10+ "
                                         "percent.")
    outlook("Q3 FY23", 2023, "now expects 14 to 15 percent Organic Net Revenue growth versus the prior outlook of 12+ percent, which reflects the strength of its year-to-date "
            "performance.", org=[14, 15], s2="The company's expectation for Adjusted EPS growth on a constant currency basis is now approximately 16 percent versus the prior "
                                             "outlook of 12+ percent.")
    s = ("For 2024, the company expects Organic Net Revenue growth of 3 to 5 percent, high single-digit Adjusted EPS growth on a constant currency basis based on 2023 "
         "Adjusted EPS incl. developed market gum")
    outlook("Q4 FY23", 2024, s, org=[3, 5])
    outlook("Q1 FY24", 2024, s, org=[3, 5])
    e = "to be at the upper end of 3 to 5 percent and high single-digit Adjusted EPS growth on a constant currency basis based on 2023 Adjusted EPS incl. developed market gum"
    outlook("Q2 FY24", 2024, "For 2024, the company expects Organic Net Revenue growth " + e, org=[3, 5])                 # words: the last range stands
    outlook("Q3 FY24", 2024, "For 2024, the company reaffirms Organic Net Revenue growth " + e, org=[3, 5])
    outlook("Q4 FY24", 2025, "For 2025, the company expects Organic Net Revenue growth to be approximately 5 percent.", org=[5, 5],
            s2="The company expects Adjusted EPS to decline approximately 10% on a constant currency basis due to unprecedented cocoa cost inflation.")
    e = " Organic Net Revenue growth to be approximately 5 percent and Adjusted EPS to decline approximately 10% on a constant currency basis due to unprecedented cocoa cost inflation."
    outlook("Q1 FY25", 2025, "For 2025, the company reaffirms" + e, org=[5, 5])
    outlook("Q2 FY25", 2025, "For 2025, the company maintains" + e, org=[5, 5])
    outlook("Q3 FY25", 2025, "For 2025, the company now expects Organic Net Revenue growth of 4%+ and Adjusted EPS to decline approximately 15% on a constant currency basis.",
            bound=4)
    e = " Organic Net Revenue growth in the range of flat to 2 percent and Adjusted EPS growth in the range of flat to 5 percent on a constant currency basis."
    outlook("Q4 FY25", 2026, "For 2026, the company expects" + e, org=[0, 2])
    outlook("Q1 FY26", 2026, "For 2026, the company reaffirms" + e, org=[0, 2])
    outlook("Q2 FY26", 2026, "For 2026, the company now expects at least 2 percent Organic Net Revenue growth, which reflects the strength of its year-to-date performance.",
            bound=2, s2="The company maintains its Adjusted EPS growth in the range of flat to 5 percent on a constant currency basis.")
    outlook("Q3 FY26", 2026, "For 2026, the company reaffirms Organic Net Revenue growth of at least 2 percent and Adjusted EPS growth in the range of flat to 5 percent on a "
            "constant currency basis.", bound=2)
    assert guides[:n0] == base["guides"] and all(x["published"] <= y["published"] for x, y in zip(guides, guides[1:]))

    # ── dividends: the first filing read that states each rate ──
    for at, rate, rise, txt in (("Q2 FY22", 0.385, 10, "$0.385"), ("Q2 FY23", 0.425, 10, "$0.425"), ("Q2 FY24", 0.47, 11, "$0.470"), ("Q2 FY25", 0.50, 6, "$0.50")):
        facts["dividends"].append({"published": rel[at]["published"], "source": rel[at]["source"], "quarterly": rate, "basis": "snacks",
                                   "quote": relf[at].quote(f"declared a quarterly cash dividend of {txt} per share of Class A common stock, an increase of {rise} percent."),
                                   "note": f"{txt} a quarter ({at} release)"})
    acc = "0001628280-26-050179"                          # the Q2 FY26 release gives the rise alone ("+4%")
    s_ = add_source(("10-Q", "Q2 FY26"), "2026-07-29", late("2026-07-28 16:18", "2026-07-29"), f"{CO} Q2 FY26 10-Q", acc, "the dividend declared on 2026-07-28")
    facts["dividends"].append({"published": "2026-07-29", "source": s_, "quarterly": 0.52, "basis": "snacks",
                               "quote": F(acc, "10-Q__*.rows.txt").quote("declared a quarterly cash dividend of $0.52 per share of Class A Common Stock, an increase of 4%."),
                               "note": "$0.52 a quarter (Q2 FY26 10-Q)"})

    # ── announced and closed deals and other events (text only): each from its first company filing until the next history vintage ──
    deals = facts["deals"]

    def D(topic, acc, pub, filed, title, quote, text, pat="*.rows.txt", at=None):
        s = rel[at]["source"] if at else sid.get(("8-K", pub)) or add_source(("8-K", pub), pub, filed, title, acc, text)
        deals.append({"topic": topic, "published": rel[at]["published"] if at else pub, "source": s,
                      "quote": (relf[at] if at else F(acc, pat)).quote(quote), "text": text})
    R_ = lambda topic, at, quote, text: D(topic, None, None, None, None, quote, text, at=at)
    R_("chipita", "Q4 FY21", "On January 3, 2022, the company acquired 100% of equity of Chipita S.A.", "Chipita (croissants and baked snacks, Central and Eastern Europe) was "
       "acquired on 2022-01-03")
    R_("ukraine", "Q1 FY22", "primarily due to incremental costs incurred due to the war in Ukraine", "the war in Ukraine brought incremental costs, and the outlook counts a loss "
       "of earnings from it")
    R_("ricolino", "Q1 FY22", "Announced agreement to acquire Ricolino, Mexico’s leading confectionery company", "Ricolino (confectionery, Mexico) is agreed to be acquired")
    D("gum", "0001193125-22-145802", "2022-05-10", early("2022-05-10 09:03"), f"{CO} 8-K: the investor update (Item 7.01, Exhibit 99.1)",
      "the Company announced plans to divest its developed market gum business after completing a strategic review over the past year. The Company also disclosed its "
      "intention to divest the global Halls business.", "the developed market gum business and the global Halls business (candy) are to be sold")
    R_("jde", "Q2 FY22", "which reduced our ownership interest by approximately 3% to 19.8%.", "JDE Peet's shares were sold back to JDE Peet's, leaving 19.8%")
    R_("clif", "Q2 FY22", "On June 20, 2022, the company announced an agreement to acquire Clif Bar & Company", "Clif Bar (energy bars, U.S.) is agreed to be acquired")
    R_("clif", "Q3 FY22", "On August 1, 2022, the company acquired 100% of the equity of Clif Bar & Company", "Clif Bar (energy bars, U.S.) was acquired on 2022-08-01")
    R_("ricolino", "Q3 FY22", "On November 1, 2022, the company acquired Grupo Bimbo’s confectionery business, Ricolino, located primarily in Mexico.",
       "Ricolino (confectionery, Mexico) was acquired on 2022-11-01")
    R_("gum", "Q4 FY22", "Announced agreement with Perfetti Van Melle to acquire our developed markets gum business in the U.S., Canada and Europe.",
       "the developed market gum business is agreed to be sold to Perfetti Van Melle, pending")
    R_("buyback", "Q4 FY22", "approved a new program authorizing the repurchase of up to $6.0 billion of our Class A common stock through December 31, 2025.",
       "share repurchases of up to $6.0 billion are authorized through 2025")
    R_("ec", "Q4 FY22", "the company recorded an accrual in accordance with U.S. GAAP of €300 million ($318 million) as an estimate of the possible cost to resolve this matter.",
       "$318 million is accrued for the European Commission's competition case")
    D("kdp", "0001193125-23-097820", "2023-04-12", late("2023-04-11 16:14", "2023-04-12"), f"{CO} 8-K: the sale of Keurig Dr Pepper shares and the non-GAAP measures (Item 7.01)",
      "which reduced our ownership interest by approximately 2.1%, from 5.3% to 3.2% of the total outstanding shares.",
      "Keurig Dr Pepper shares were sold, leaving 3.2%, now held as marketable securities", "8-K__*.rows.txt")
    R_("kdp", "Q2 FY23", "which reduced our ownership by 1.6%, from 3.2% to 1.6% of the total outstanding shares.", "more Keurig Dr Pepper shares were sold, leaving 1.6% at the "
       "end of June 2023")
    R_("jde", "Q2 FY23", "which reduced the company's ownership interest by 1.6%, from 19.7% to 18.1% of the total outstanding shares.", "more JDE Peet's shares were sold, "
       "leaving 18.1%")
    R_("gum", "Q3 FY23", "The company completed the sale of the Portugal business to Perfetti Van Melle Group on October 23, 2023.",
       "the developed market gum business was sold to Perfetti Van Melle in October 2023")
    R_("kdp", "Q3 FY23", "On July 13, 2023, the company sold 23 million shares, the remainder of its shares of KDP.", "the last Keurig Dr Pepper shares were sold on 2023-07-13")
    R_("jde", "Q3 FY23", "which reduced the company's ownership by 0.4%, from 18.1% to 17.7% of the total outstanding shares.", "more JDE Peet's shares were sold, leaving 17.7%")
    R_("jde", "Q1 FY24", "resulting in an impairment charge of €612 million ($665 million).", "the interest in JDE Peet's was written down by $665 million")
    R_("erp", "Q2 FY24", "In July 2024, the company's Board of Directors approved funding of $1.2 billion for a multi-year systems transformation program to upgrade its global ERP "
       "and supply chain systems", "a $1.2 billion program to replace the ERP and supply chain systems was approved")
    R_("evirth", "Q3 FY24", "the company announced that it had signed an agreement to acquire a majority of Evirth (Shanghai) Industrial Co., Ltd",
       "a majority of Evirth (cakes and pastries, China) is agreed to be acquired")
    acc = "0001103982-24-000104"
    s_ = add_source(("10-Q", "Q3 FY24"), "2024-10-30", late("2024-10-29 16:14", "2024-10-30"), f"{CO} Q3 FY24 10-Q", acc, "the agreed sale of the last JDE Peet's shares")
    deals.append({"topic": "jde", "published": "2024-10-30", "source": s_, "quote": F(acc, "10-Q__*.rows.txt").quote(
        "On October 21, 2024, we announced the sale of our remaining 85.9 million shares in JDEP to JAB Holdings Company for approximately €2.2 billion ($2.4 billion)"),
        "text": "the last JDE Peet's shares are agreed to be sold to JAB Holdings for about $2.4 billion"})
    D("jde", "0001103982-25-000005", "2025-01-16", late("2025-01-15 16:07", "2025-01-16"), f"{CO} 8-K: the sale of the last JDE Peet's shares and the non-GAAP measures (Item 7.01)",
      "The sale transaction was completed on November 29, 2024.", "the last JDE Peet's shares were sold to JAB Holdings on 2024-11-29", "8-K__*.rows.txt")
    R_("tariffs", "Q1 FY25", "This outlook does not reflect any potential tariff changes to United States-Mexico-Canada Agreement (USMCA) compliant trade.",
       "the outlook leaves out any tariff changes to trade that complies with the USMCA")
    R_("tariffs", "Q1 FY26", "This outlook does not reflect any potential tariff changes to United States-Mexico-Canada Agreement (USMCA) compliant trade.",
       "the outlook leaves out any tariff changes to trade that complies with the USMCA")
    R_("undercover", "Q3 FY26", "we are delighted to announce our recent agreement to acquire Undercover Snacks", "Undercover Snacks (quinoa crisps with chocolate) is agreed to be "
       "acquired")
    assert all(x["published"] <= y["published"] for x, y in zip(deals[len(base["deals"]):], deals[len(base["deals"]) + 1:]))

    # ── the one-off tests, per share after tax, each on its own Q4 release (under half, or over double, the EPS without the items: distorted) ──
    t = facts["one_off_tests"]
    t["rows_2022"], t["tests_2022"] = [], {}
    for fy, eps, adj in ((2021, 3.04, 2.87), (2022, 1.96, 2.95), (2023, 3.62, 3.19), (2024, 3.42, 3.36), (2025, 1.89, 2.92)):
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
        t["tests_2022"][f"{fy} snacks"] = x
        t["rows_2022"] += [f.lines[i], f.lines[j]]
        record(f.files, f.lines[i])

    # ── every earlier fact unchanged ──
    for k, x in base.items():
        if k == "_doc":
            continue
        y = facts[k]
        assert (y[:len(x)] == x) if isinstance(x, list) else all(y[z] == x[z] for z in x) if isinstance(x, dict) else x == y, (k, "an earlier fact changed")
    facts["_doc"] = ("Dated facts for the MDLZ retrospective series (Kraft Foods Inc., KFT, to 2012-10-01; Mondelēz International, Inc., MDLZ, from 2012-10-02), "
                     "2008-2026, generated by retro/generators/mdlz/gen_mdlz.py, gen_mdlz_2010.py, gen_mdlz_2014.py, gen_mdlz_2018.py and gen_mdlz_2022.py from the "
                     "filings; do not edit by hand. Every value has a source and the date it became public.")
    with open(a.out, "w", encoding="utf-8") as fh:
        json.dump(facts, fh, ensure_ascii=False, indent=1)
        fh.write("\n")
    with open(os.path.join(a.filings, "checklist_mdlz_2022.json"), "w", encoding="utf-8") as fh:
        json.dump(CHECK, fh, ensure_ascii=False, indent=1)
    print(json.dumps(t["tests_2022"]))
    print(f"{a.out}: {len(sources)} sources, {len(prints)} prints, {len(vint)} vintages, {len(facts['restatements'])} restatements, {len(guides)} guides, "
          f"{len(deals)} deals; {sum(map(len, CHECK.values()))} strings to check")


if __name__ == "__main__":
    main()
