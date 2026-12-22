#!/usr/bin/env python3
"""
Extend retro/facts/GILD.json (Gilead Sciences, Inc., Nasdaq: GILD, CIK 882095) with 2018-2021: the facts public from 2018-01-01 to
2021-12-31, from Gilead's own filings.

    python3 -I retro/generators/gild/gen_gild.py GILD_DIR; python3 -I retro/generators/gild/gen_gild_2010.py GILD_DIR
    python3 -I retro/generators/gild/gen_gild_2014.py GILD_DIR            # the 2008-2017 sheet: the base (byte for byte)
    python3 -I retro/generators/gild/gen_gild_2018.py GILD_DIR [--check]
    python3 -I retro/tools/verbatim.py GILD_DIR/checklist_gild_2018.json

GILD_DIR is gen_gild.py's edgar.py download directory (session scratchpad, never committed), which also needs
    python3 retro/tools/edgar.py fetch 882095 GILD_DIR --from 2018-01-06 --to 2021-12-31 --forms 8-K 8-K/A 10-Q 10-K 10-K/A
The base is retro/facts/GILD.json as gen_gild_2014.py writes it: every earlier fact is asserted unchanged and this script only appends.
The reading helpers are gen_gild.py's own, executed from its text. Only filings accepted on or before 2021-12-31 enter the sheet.
--check compares the output with the committed sheet, cut back to the base first. Every figure is carried in thousands, as in the base
(the filings print whole millions). Later ranges append to this sheet: keep it byte-stable.
"""
import copy
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
_src = open(os.path.join(HERE, "gen_gild.py"), encoding="utf-8").read()
_cut = _src.index("# ══════════════════════════════════════════════════════════════════\n# 1. The 10-Ks")
exec(compile(_src[:_cut], os.path.join(HERE, "gen_gild.py"), "exec"))      # dated, row, quote, sentence, source, cells, pct, M, BN ...

LAST_BASE = 66                                      # GD1-GD66 are the 2008-2017 sheet's sources
START, CUTOFF = "2018-01-01", "2021-12-31"
LISTS = ("history_vintages", "prints", "guides", "dividends", "events", "company_names")
NEW_READINGS = ("EV", "CRYPTO")
with open(OUT, encoding="utf-8") as fh:
    BASE = json.load(fh)
if CHECK:                                          # cut the committed sheet back to the 2008-2017 base
    BASE = {**BASE, "sources": {k: v for k, v in BASE["sources"].items() if int(k[2:]) <= LAST_BASE},
            **{k: [x for x in BASE[k] if x["published"] < START] for k in LISTS},
            "splits": [s for s in BASE["splits"] if s["effective"] < START],
            "theme_readings": {k: v for k, v in BASE["theme_readings"].items() if k not in NEW_READINGS}}
    BASE.pop("_doc_2018_2021", None)
assert all(x["published"] < START for k in LISTS for x in BASE[k]) and len(BASE["splits"]) == 5, "start from gen_gild_2014.py's sheet"
assert max(int(k[2:]) for k in BASE["sources"]) == LAST_BASE
assert (len(BASE["prints"]), len(BASE["history_vintages"]), len(BASE["guides"]), len(BASE["dividends"])) == (42, 11, 19, 3)
BASE0 = copy.deepcopy(BASE)

# ══════════════════════════════════════════════════════════════════
# 1. Sources
# ══════════════════════════════════════════════════════════════════
TENK = {2017: ("0000882095-18-000008", "GD67"), 2018: ("0000882095-19-000006", "GD68"), 2019: ("0000882095-20-000006", "GD69"),
        2020: ("0000882095-21-000008", "GD70")}
TENK_ID = {fy: sid for fy, (_, sid) in TENK.items()}
P10K = {fy: source(sid, acc, "tenk", "10-K__*.rows.txt", f"Gilead Sciences, Inc. FY{fy} 10-K",
                   "statements of income, revenues by product and region, selected financial data, cash flows, risk factors, the dividend program")
        for fy, (acc, sid) in TENK.items()}
REL = [("Q4 2017", "0000882095-18-000005", "GD71"), ("Q1 2018", "0000882095-18-000012", "GD72"), ("Q2 2018", "0000882095-18-000019", "GD73"),
       ("Q3 2018", "0000882095-18-000026", "GD74"), ("Q4 2018", "0000882095-19-000003", "GD75"), ("Q1 2019", "0000882095-19-000011", "GD76"),
       ("Q2 2019", "0000882095-19-000017", "GD77"), ("Q3 2019", "0000882095-19-000024", "GD78"), ("Q4 2019", "0000882095-20-000003", "GD79"),
       ("Q1 2020", "0000882095-20-000009", "GD80"), ("Q2 2020", "0000882095-20-000016", "GD81"), ("Q3 2020", "0000882095-20-000023", "GD82"),
       ("Q4 2020", "0000882095-21-000005", "GD84"), ("Q1 2021", "0000882095-21-000010", "GD85"), ("Q2 2021", "0000882095-21-000018", "GD86"),
       ("Q3 2021", "0000882095-21-000024", "GD87")]
PREL = {q: source(sid, acc, "eightk", "EX-99*__*.rows.txt", f"Gilead Sciences, Inc. {q} earnings release (8-K Item 2.02, exhibit 99.1)",
                  "statement of income, non-GAAP reconciliation, product sales by region" + ("" if q == "Q1 2020" else ", the full-year guidance"))
        for q, acc, sid in REL}
JAN = ("0000882095-21-000002", "GD83")
PJAN = source(JAN[1], JAN[0], "eightk", "EX-99*__*.rows.txt", "Gilead Sciences, Inc. updated 2020 guidance, 8-K of 2021-01-11 (exhibit 99.1)",
              "the full-year 2020 guidance as revised before the Q4 2020 release")
assert dated(JAN[0]) == ("2021-01-11", "2021-01-11 06:04 ET, before the open")

QEND = {1: "03-31", 2: "06-30", 3: "09-30", 4: "12-31"}
usd = lambda x: f"${x:.2f}" if x >= 0 else f"$({-x:.2f})"
near = lambda a, b: abs(a - b) <= 2000              # rounded millions may miss their total by 1 or 2
K = 1000                                            # millions -> the thousands every figure is carried in

# ══════════════════════════════════════════════════════════════════
# 2. The earnings releases, all accepted after the close
# ══════════════════════════════════════════════════════════════════
PRETAX = r"Income (\(loss\) )?before (provision (\(benefit\) )?for )?income taxes"
TAX = r"(Provision (\(benefit\) )?for income taxes|Income tax expense( \(benefit\))?)"
EPS_D = r"Net income (\(loss\) )?per share attributable to Gilead common stockholders - diluted"
ANTIVIRAL = {"Q1 2018": None}                       # Q4 2017 and Q1 2018 print the antiviral totals; later releases only their parts


def antivirals(p, n, j, q):
    """U.S. and international antiviral product sales. The releases to Q1 2018 print 'Total antiviral products' by region; later ones do
    not, so the named antiviral products are added up from the same table (the Q1 2008 encoding of the base): total HIV, hepatitis C
    (its printed total, or Epclusa, Harvoni and Vosevi), hepatitis B and D (its total, or Vemlidy and Viread) and Veklury. The 'Other'
    line mixes Cayston with Sovaldi and Hepsera and stays out until the release prints a hepatitis C total."""
    lines = text(p).split("\n")[j:]
    get = lambda lab: [(k, l) for k, l in enumerate(lines) if re.match(lab + r"( ?\(\d\))? ?[–-] ?(U\.S\.?|Europe|Other International) ?(\(\d\))? ?\|", l)]
    region = lambda l: "us" if re.search(r"[–-] ?U\.S\.? ?(\(\d\))? ?\|", l) else "intl"
    if get("Total antiviral products"):
        parts, how = ["Total antiviral products"], "the release's product sales summary"
    else:
        hcv = ["Total HCV"] if get("Total HCV") else (["Epclusa", "Harvoni", "Vosevi"] if get("Epclusa") else
                                                     ["Ledipasvir/Sofosbuvir", "Sofosbuvir/Velpatasvir", "Vosevi"])
        hbv = ["Total HBV/HDV"] if get("Total HBV/HDV") else ["Vemlidy", "Viread"]
        parts = ["Total HIV"] + hcv + hbv + (["Veklury"] if get("Veklury") else [])
        how = "HIV, hepatitis C, hepatitis B" + (" and COVID-19" if "Veklury" in parts else "") + " products of the release's product sales summary, added up"
    out = {"us": [0.0] * n, "intl": [0.0] * n}
    for part in parts:
        hits = get(re.escape(part))
        assert 3 >= len(hits) >= 2 and {region(l) for _, l in hits} == {"us", "intl"}, (q, part, hits)
        for _, l in hits:
            c = cells(quote(p, l))
            assert len(c) == n, (q, l)
            out[region(l)] = [a + b * K for a, b in zip(out[region(l)], c)]
    assert (get("Veklury") != []) == (q in ("Q4 2020", "Q1 2021", "Q2 2021", "Q3 2021", "Q3 2020")), q
    return out["us"], out["intl"], how


def release(q):
    """The release's figures (thousands; columns: quarter, year-ago quarter[, year to date, year-ago])."""
    p = PREL[q]
    i = line_index(p, r"^(GAAP )?CONDENSED CONSOLIDATED STATEMENTS OF (INCOME|OPERATIONS)")
    assert re.search(r"\(in millions", "\n".join(text(p).split("\n")[i:i + 6])), q
    out = {}
    for k, rx in (("product", r"Product sales"), ("other", r"Royalty, contract and other revenues"), ("total", r"Total revenues"),
                  ("cos", r"Cost of goods sold"), ("pretax", PRETAX), ("taxes", TAX), ("eps", EPS_D),
                  ("shares", r"Shares used in per share calculation - diluted")):
        v, i = row(p, rx, 0, i)
        out[k] = v if k == "eps" else [x * K for x in v]
    if q in ("Q2 2021", "Q3 2021"):                       # the 2021 releases show the expense as a deduction
        out["taxes"] = [-x for x in out["taxes"]]
    n = len(out["product"])
    assert n == (2 if q[1] == "1" else 4) and all(len(v) == n for v in out.values()), (q, out)
    assert all(near(a + b, c) for a, b, c in zip(out["product"], out["other"], out["total"])), q
    out["dps"] = row(p, r"Cash dividends declared per share", 0, i, i + 4)[0][0]
    out["nongaap"] = row(p, r"Non-GAAP diluted (EPS|earnings per share) ?(\(\d\))*\*?", 0, i)[0]
    j = line_index(p, r"^PRODUCT SALES SUMMARY", 0, i)
    regs = [(l, k) for k, l in rows_in(p, j, 10 ** 9, r"Total product sales( – .*)?")]
    if len(regs) > 1:                                     # by region: the regions add to product sales
        assert len(regs) == 3 and all(near(sum(cells(quote(p, l))[k] * K for l, _ in regs), out["product"][k]) for k in range(n)), (q, regs)
    else:
        assert [x * K for x in cells(quote(p, regs[0][0]))] == out["product"], q
    out["us"], out["intl"], out["how"] = antivirals(p, n, j, q)
    return out


R = {q: release(q) for q, *_ in REL}
PUB = {**{p["quarter"]: p["published"] for p in BASE["prints"]}, **{q: SOURCES[sid]["published"] for q, _, sid in REL}}


def next_print(q):
    """the next release, timed by the same quarter's release a year earlier"""
    fy, n = int(q[3:]), int(q[1])
    nq, prior = (f"Q{n + 1} {fy}", f"Q{n + 1} {fy - 1}") if n < 4 else (f"Q1 {fy + 1}", f"Q1 {fy}")
    d = dt.date.fromisoformat(PUB[prior])
    assert PUB[prior] < PUB[q], (q, prior)
    return f"{nq} print ({'early' if d.day <= 10 else 'mid' if d.day <= 20 else 'late'}-{d:%B})".replace("early-", "early ").replace("late-", "late ")


# ── the one-off tests (the AAPL FY2002 test and its AVGO FY2018 mirror) on each Q4 release's own after-tax lines. Amortization of purchased
#    intangibles and stock compensation recur and stay out of them; acquired research, its impairments and up-front collaboration payments
#    are listed one-offs, as the base read the acquired research of 2003 and 2006
ONE_OFFS = {
    2017: (("Tax Reform impact(5)", "the Tax Reform charge"), ("Acquisition-related expenses – acquired IPR&D", "acquired research"),
           ("Acquisition-related – transaction costs", "transaction costs"), ("Acquisition-related – other costs", "other acquisition costs")),
    2018: (("Up-front collaboration expenses", "up-front collaboration payments"), ("Acquisition-related – IPR&D impairment", "research impairments"),
           ("Acquisition-related – other costs", "other acquisition costs"), ("Discrete tax charge(4)", "a discrete tax charge"),
           ("Tax Reform impact(5)", "Tax Reform adjustments"), ("Unrealized (gains) losses from marketable equity securities(6)", "equity gains")),
    2019: (("Up-front collaboration and licensing expenses", "up-front collaboration payments"), ("Acquisition-related – IPR&D impairment", "research impairments"),
           ("(Gains) losses from equity securities, net", "equity gains"), ("Discrete tax (benefit) charge(4)", "a discrete tax benefit")),
    2020: (("Acquired IPR&D expenses(2)", "acquired research and its impairments"), ("Acquisition-related – other costs(4)", "other acquisition costs"),
           ("Losses (gains) from equity securities, net", "equity losses"))}


def one_off_test(fy):
    p = PREL[f"Q4 {fy}"]
    net, i = row(p, r"GAAP net income (\(loss\) )?attributable to Gilead")
    net = net[2]
    items = []
    for lab, words in ONE_OFFS[fy]:
        v, _ = row(p, re.escape(lab), 0, i, i + 16)
        assert len(v) == 4, (fy, lab, v)
        items.append((words, v[2]))
    ch, be = sum(v for _, v in items if v > 0), -sum(v for _, v in items if v < 0)
    s = ch - be
    fails = s > net or -s > net + s or ch > net or be > net - be        # net of each other, and each side alone
    say = ", ".join(f"{w} ${v:,.0f}M" if v >= 0 else f"{w} $({-v:,.0f}M)" for w, v in items)
    return {"net_income_m": net, "items_m": [[w, v] for w, v in items], "charges_m": ch, "benefits_m": be, "net_m": s, "distorted": fails,
            "eps_ratio": round(net / (net + s), 3), "words": say}


TEST = {fy: one_off_test(fy) for fy in ONE_OFFS}
assert {fy: t["distorted"] for fy, t in TEST.items()} == {2017: True, 2018: False, 2019: False, 2020: True}, TEST
assert (TEST[2017]["charges_m"], TEST[2019]["charges_m"], TEST[2019]["benefits_m"], TEST[2020]["charges_m"]) == (5796.0, 3917.0, 2481.0, 7835.0)
_pre = [row(PREL["Q4 2019"], rx)[0][2] for rx in (r"Up-front collaboration and licensing expenses", r"Acquisition-related – IPR&D impairment")]
TEST[2019]["charges_pretax_m"] = -sum(_pre)
assert TEST[2019]["charges_pretax_m"] == 5051.0 < TEST[2019]["net_income_m"], _pre      # the closest reading: still under the year's net income


def excluded_note(fy):
    t, y = TEST[fy], f"FY{fy % 100:02d}"
    return (f"GAAP ${R[f'Q4 {fy}']['eps'][2]:.2f}; the Q4 {fy} release lists one-off items after tax of ${t['charges_m']:,.0f}M ({t['words']}) against "
            f"${t['net_income_m']:,.0f}M of net income, and its non-GAAP ${R[f'Q4 {fy}']['nongaap'][2]:.2f} also removes recurring "
            + ("stock compensation and amortization" if fy < 2020 else "amortization") +
            ", so no published figure excludes only them: a distorted year, excluded with its own days (method r2)")


def money_range(l, scale=1.0):
    """the last '$a - $b' range of a guidance row (a loss in parentheses)"""
    r = re.findall(r"\$ ?(\(?[\d,.]+\)?)\s*[–-]\s*\$ ?(\(?[\d,.]+\)?)", l)
    assert r, l
    return [num(x) for x in r[-1]]


def guide_of(p, q, pub, sid, doc, gfy):
    """The full-year guide of a release: net product sales, and from the Q4 2019 release a GAAP diluted EPS range."""
    find = lambda rx: next((l for l in text(p).split("\n") if re.match(rx, l)), None)
    eps = find(r"GAAP (projected diluted EPS( \(loss per share\))?) \|")
    sales = find(r"GAAP projected product sales \|") or find(r"(Net )?Product Sales \| \$")
    gm = find(r"Non-GAAP projected product gross margin ?(\(\d\))? \|") if eps else find(r"Product Gross Margin \|")
    for l in (sales, gm):
        quote(p, l)
    g = {"fy": gfy, "published": pub, "source": sid, "doc": doc, "product_sales_guide_m": money_range(sales),
         "product_sales_quote": sales.replace(" | ", " "), "gross_margin_words": gm.split("|")[-1].strip(), "prior_fy": gfy - 1}
    if eps:
        lines = text(p).split("\n")
        adj = quote(p, lines[lines.index(eps) + 1])
        assert adj.startswith("Acquisition-related"), adj
        adj_ps = cells(adj)[-1]
        g.update(eps_guide=money_range(quote(p, eps)), eps_quote=eps.replace(" | ", " "), eps_adj=money_range(quote(p, lines[lines.index(eps) + 2])),
                 eps_impact=f"${adj_ps:.2f}", excluded_per_share=adj_ps)
        mid = sum(g["eps_guide"]) / 2
        assert abs(mid + adj_ps - sum(g["eps_adj"]) / 2) < 0.026, (q, g)
        # the one-off test on the guide: what the non-GAAP range leaves out, less the recurring part (all of what the first 2020 guide left
        # out, before any acquisition charge), against the GAAP midpoint; a loss midpoint has no P/E whatever it holds
        g["one_offs_per_share_min"] = round(max(0.0, adj_ps - RECUR), 2)
        if mid > 0 and g["one_offs_per_share_min"] > mid:
            g["distorted"] = (f"the range leaves in at least ${g['one_offs_per_share_min']:.2f} a share of one-off charges (${adj_ps:.2f} left out of the "
                              f"non-GAAP range, less the ${RECUR:.2f} the February 2020 guide left out before any acquisition), more than its ${mid:.2f} midpoint")
        else:
            assert mid <= 0 or adj_ps < mid, (q, "the whole exclusion is under the midpoint: passes whatever it holds")
    else:
        g["eps_impact"] = quote(p, find(r"Diluted EPS Impact")).split("|")[-1].strip()
    return g


RECUR = 0.90
PRINTS, GUIDES = [], []
for q, acc, sid in REL:
    fy, qn = int(q[3:]), int(q[1])
    pub, filed = dated(acc)
    assert "after the close" in filed and START <= pub <= CUTOFF, (q, filed)
    r, p = R[q], PREL[q]
    t, t0 = r["total"][:2]
    assert not re.search(r"net foreign currency exchange impact", text(p), re.I), (q, "the releases of 2018-2021 state no currency effect")
    rep = pct(t, t0)
    gm, gm0 = [(r["product"][k] - r["cos"][k]) / r["product"][k] * 100 for k in (0, 1)]
    tm, tm0 = [r["pretax"][k] / r["total"][k] * 100 for k in (0, 1)]
    cash = [s.strip().lstrip("•") for s in re.findall(r"[^.\n]*(?:\.\d[^.\n]*)*\.", text(p)) if re.search(r"repurchase", s) and "cash dividends of" in s]
    cash = [quote(p, s) for s in cash if len(s) < 620][:1]
    assert cash, q
    why = "stock-based compensation, which recurs" if fy < 2020 else "the amortization of purchased intangibles, which recurs"
    note = (f"royalty, contract and other revenues ${r['other'][0] / K:,.1f}M against ${r['other'][1] / K:,.1f}M a year earlier, in total revenues as published; "
            "the release prints whole millions")
    if q == "Q1 2020":                                     # no full-year figure: February's range, which excludes later acquisitions, stands
        w = sentence(p, r"Approximately \$4\.6 to \$4\.8 billion of acquired in-process R&D and other expenses, or \$3\.70 to \$3\.80 per diluted share, are "
                        r"expected to be recognized in earnings in the second quarter 2020 and will be excluded from the non-GAAP financial results\.")
        x = sentence(PREL["Q4 2019"], r"Excludes the impact of any potential future acquisition-related, up-front collaboration and licensing and other expenses")
        assert "Full Year 2020 Guidance" not in text(p)
        note += (f"; the release gives no full-year guidance in numbers; it says '{w}', and the February guide, which '{x[0].lower() + x[1:]}', stands")
    rec = {"quarter": q, "fy": fy, "q": qn, "published": pub, "source": sid, "release": f"{dt.date.fromisoformat(pub):%b %-d}",
           "release_time": f"8-K accepted {filed}; public before the open of {pub}", "period_end": f"{fy}-{QEND[qn]}",
           "raw": {"rev_m": M(t), "rev_prior_m": M(t0), "product_m": M(r["product"][0]), "product_prior_m": M(r["product"][1]),
                   "cos_m": M(r["cos"][0]), "cos_prior_m": M(r["cos"][1]), "pretax_m": M(r["pretax"][0]), "pretax_prior_m": M(r["pretax"][1]),
                   "us_m": M(r["us"][0]), "us_prior_m": M(r["us"][1]), "intl_m": M(r["intl"][0]), "intl_prior_m": M(r["intl"][1]),
                   "fx_m": None, "fx_on": None, "diluted_shares_m": M(r["shares"][0])},
           "sales_b": round(t / 1e6, 3), "sales_pct": rep, "us_pct": pct(*r["us"][:2]), "intl_pct": pct(*r["intl"][:2]),
           "geo_note": (f"U.S. antiviral product sales ${r['us'][0] / K:,.1f}M {pct(*r['us'][:2]):+.1f}%, Europe and other international"
                        f" ${r['intl'][0] / K:,.1f}M {pct(*r['intl'][:2]):+.1f}% ({r['how']})"),
           "gross_margin": round(gm, 2), "gross_margin_bp": round((gm - gm0) * 100, 1), "pretax_margin": round(tm, 2),
           "pretax_margin_bp": round((tm - tm0) * 100, 1), "eps_q": r["eps"][0], "eps_q_prior": r["eps"][1],
           "diluted_shares_m": M(r["shares"][0]), "lc_pct": rep, "lc_stated": False,
           "lc_note": f"total revenues {rep:+.1f}% as reported (the release states no currency effect)",
           "cash_return_text": f"cash dividends declared ${r['dps']:.2f} a share in the quarter; '{cash[0]}'",
           "next_print": next_print(q),
           "eps_note": (f"GAAP diluted EPS {usd(r['eps'][0])} against {usd(r['eps'][1])}; the company's non-GAAP ${r['nongaap'][0]:.2f} is shown only "
                        f"(it removes {why})"),
           "note": note}
    if qn == 4:
        c = {k: r[k][2:] for k in ("product", "other", "total", "cos", "pretax", "taxes", "eps", "shares", "us", "intl", "nongaap")}
        y = f"FY{fy % 100:02d}"
        prior = {**{p["fy"]: p["fy_actual"]["eps_gaap"] for p in BASE["prints"] + PRINTS if p.get("fy_actual")}}[fy - 1]
        assert c["eps"][1] == prior, (q, "the Q4 release restates no earlier year")
        rec["fy_actual"] = {
            "fy": fy, "fy_label": y, "eps_gaap": c["eps"][0], "eps_normalized": c["eps"][0], "revenue_usd_b": BN(c["total"][0]),
            "diluted_shares_m": M(c["shares"][0]), "pretax_margin": round(c["pretax"][0] / c["total"][0] * 100, 2),
            "pretax_margin_note": f"{y} income before taxes ${c['pretax'][0] / K:,.1f}M / total revenues ${c['total'][0] / K:,.1f}M ({q} release)",
            "gross_margin": round((c["product"][0] - c["cos"][0]) / c["product"][0] * 100, 2), "sales_growth": pct(*c["total"]),
            "us_pct": pct(*c["us"]), "intl_pct": pct(*c["intl"]), "geo_basis": "antiviral product sales",
            "tax_rate": round(c["taxes"][0] / c["pretax"][0], 4),
            "tax_note": f"{y} provision {'$' if c['taxes'][0] >= 0 else '-$'}{abs(c['taxes'][0]) / K:,.1f}M / pre-tax ${c['pretax'][0] / K:,.1f}M",
            "one_off_test": TEST[fy],
            "normalization_note": (f"{y} is excluded" if TEST[fy]["distorted"] else
                                   f"{y} ${c['eps'][0]:.2f} GAAP diluted EPS from the {q} release (the company's non-GAAP ${c['nongaap'][0]:.2f} "
                                   f"also removes stock-based compensation, which recurs: shown only)")}
        if TEST[fy]["distorted"]:
            rec["fy_actual"]["excluded"] = excluded_note(fy)
    PRINTS.append(rec)
    if q == "Q1 2020":
        continue
    gfy = fy + 1 if qn == 4 else fy
    g = guide_of(p, q, pub, sid, f"{q} release", gfy)
    if qn == 4:                                           # the 10-K is not public yet: the release's own full year is the base
        g.update(prior_source=sid, prior_product_sales_m=M(r["product"][2]))
    else:
        g.update(prior_source=TENK_ID[gfy - 1])
    if q == "Q1 2021":
        quote(p, "total product sales for 2021 between $23.7 billion and $25.1 billion")
    GUIDES.append(g)
    if q == "Q3 2020":
        GUIDES.append({**guide_of(PJAN, "Jan 2021", *(dated(JAN[0])[0], JAN[1]), "8-K of 2021-01-11", 2020), "prior_source": TENK_ID[2019]})
SAY = [(g["doc"], g["fy"], *(int(x) for x in g["product_sales_guide_m"]), *(g.get("eps_guide") or ()), bool(g.get("distorted"))) for g in GUIDES]
assert SAY == [("Q4 2017 release", 2018, 20000, 21000, False), ("Q1 2018 release", 2018, 20000, 21000, False), ("Q2 2018 release", 2018, 20000, 21000, False),
               ("Q3 2018 release", 2018, 20800, 21300, False), ("Q4 2018 release", 2019, 21300, 21800, False), ("Q1 2019 release", 2019, 21300, 21800, False),
               ("Q2 2019 release", 2019, 21600, 22100, False), ("Q3 2019 release", 2019, 21800, 22100, False),
               ("Q4 2019 release", 2020, 21800, 22200, 5.15, 5.55, False), ("Q2 2020 release", 2020, 23000, 25000, 0.83, 2.23, True),
               ("Q3 2020 release", 2020, 23000, 23500, -0.25, 0.10, False), ("8-K of 2021-01-11", 2020, 24300, 24350, -0.08, 0.02, False),
               ("Q4 2020 release", 2021, 23700, 25100, 5.25, 5.95, False), ("Q1 2021 release", 2021, 23700, 25100, 4.75, 5.45, False),
               ("Q2 2021 release", 2021, 24400, 25000, 4.70, 5.05, False), ("Q3 2021 release", 2021, 26000, 26300, 5.50, 5.70, False)], SAY
assert GUIDES[8]["excluded_per_share"] == RECUR

# ══════════════════════════════════════════════════════════════════
# 3. The history vintages (FY2017-FY2020 10-Ks): the ten fiscal years to the latest one, each year from the latest filing that reports it
# ══════════════════════════════════════════════════════════════════
def statement(fy):
    p, years = P10K[fy], (fy, fy - 1, fy - 2)
    i0 = next(i for i in (line_index(p, r"^Consolidated Statements of Income$", n) for n in range(4)) if rows_in(p, i, i + 12, r"Product sales"))
    assert re.search(r"\(in millions", "\n".join(text(p).split("\n")[i0:i0 + 5]), re.I), fy
    out, i = {}, i0
    for k, rx in (("product", r"Product sales"), ("total", r"Total revenues"), ("cos", r"Cost of goods sold"), ("pretax", PRETAX), ("taxes", TAX)):
        v, i = row(p, rx, 0, i)
        assert len(v) == 3, (fy, k, v)
        out[k] = [x * K for x in v]
    return {y: {k: v[n] for k, v in out.items()} for n, y in enumerate(years)}


def geography(fy):
    """{year: (U.S. revenues, total revenues)}; from the FY2018 10-K one table by product and region, four columns a year"""
    p = P10K[fy]
    if fy == 2017:
        i = line_index(p, r"by geographic region \(in millions\)")
        us, i = row(p, r"United States", 0, i)
        tot, _ = row(p, r"Total revenues", 0, i)
    else:
        c = next(cells(quote(p, l)) for _, l in rows_in(p, 0, 10 ** 9, r"Total revenues") if len(cells(l)) == 12)
        assert all(near((c[k] + c[k + 1] + c[k + 2]) * K, c[k + 3] * K) for k in (0, 4, 8)), (fy, c)
        us, tot = c[0::4], c[3::4]
    assert len(us) == len(tot) == 3 and all(tot[k] * K == ST[fy][fy - k]["total"] for k in range(3)), (fy, us, tot)
    return {fy - k: (us[k] * K, tot[k] * K) for k in range(3)}


def selected(fy):
    p = P10K[fy]
    i = line_index(p, r"^SELECTED CONSOLIDATED FINANCIAL DATA")
    get = lambda rx, u=K: dict(zip(range(fy, fy - 5, -1), [x * u for x in row(p, rx, 0, i, i + 26)[0]]))
    out = {"total": get(r"Total revenues ?(\(\d\))*"), "eps": get(r"Net income per share attributable to Gilead common stockholders - diluted(\(\d\))*", 1),
           "shares": get(r"Shares used in per share calculation - diluted"), "cash": get(r"Cash, cash equivalents and marketable (debt )?securities ?(\(\d\))*")}
    assert all(len(v) == 5 for v in out.values()), (fy, out)
    return out


ST = {fy: statement(fy) for fy in TENK}
GEO = {fy: geography(fy) for fy in TENK}
SEL = {fy: selected(fy) for fy in TENK}
B16 = BASE["history_vintages"][-1]                       # the FY2016 10-K's vintage: 2008-2012 are carried from it
ITEM = {y: re.search(rf"FY{y % 100}'s (listed item|largest one-off) stays in: '.*?'(?=; FY|$)", B16["normalization"]).group(0) for y in (2010, 2011, 2012, 2016)}
RATE = {2017: 0.57, 2018: 0.63, 2019: 0.68, 2020: 0.71}
DIVIDENDS = []


def product_table(fy):
    """[(product, year, prior year)] of the 10-K's product sales table, thousands; its 'Other' lines go into the rest"""
    p = P10K[fy]
    lines = text(p).split("\n")
    if fy == 2017:
        i, n, cols = line_index(p, r"^Our product sales consist of the following \(in millions\):"), 3, (0, 1)
    else:
        i, n, cols = line_index(p, r"^Atripla \|", 0, line_index(p, r"^Disaggregation of Revenues")), 12, (3, 7)
    j = next(k for k in range(i, len(lines)) if lines[k].startswith("Total product sales |"))
    tot = cells(quote(p, lines[j]))
    named, seen = [], 0.0
    for l in lines[i:j]:
        name = re.sub(r" ?\(\d\)$", "", l.split("|")[0].strip())
        c = cells(l)
        if "|" not in l or len(c) != n or name.startswith("Total") or re.match(r"20\d\d", name):
            continue
        quote(p, l)
        seen += c[cols[0]] * K
        if not name.startswith("Other"):
            named.append((re.sub(r"^Revenue share [-–] Symtuza", "Symtuza revenue share", name), c[cols[0]] * K, c[cols[1]] * K))
    assert near(seen, tot[cols[0]] * K) and [tot[k] * K for k in cols] == [ST[fy][fy]["product"], ST[fy][fy - 1]["product"]], (fy, seen, tot)
    return named


def vintage(fy):
    p, s = P10K[fy], ST[fy]
    pub, sid = SOURCES[TENK_ID[fy]]["published"], TENK_ID[fy]
    src_of = {**BASE["sources"], **SOURCES}
    eps, epub, esrc, gaap, rev, rsrc, sh, spub, ssrc = ({} for _ in range(9))
    out_years = [y for y, t in TEST.items() if t["distorted"] and fy - 9 <= y <= fy]
    for y in range(fy - 9, fy + 1):
        k = str(y)
        f = max((x for x in SEL if x <= fy and y in SEL[x]["total"]), default=None)
        if f:
            rev[k], gaap[k], sh[k] = BN(SEL[f]["total"][y]), SEL[f]["eps"][y], M(SEL[f]["shares"][y])
            rsrc[k] = ssrc[k] = src = TENK_ID[f]
        else:                                             # carried from the base's last vintage
            rev[k], rsrc[k], gaap[k] = B16["revenue_usd_b"][k], B16["revenue_sources"][k], B16["eps_gaap"][k]
            src, sh[k], ssrc[k] = B16["eps_sources"][k], B16["diluted_shares_m"][k], B16["shares_sources"][k]
        spub[k] = src_of[ssrc[k]]["published"]
        if y not in out_years:
            eps[k], esrc[k], epub[k] = gaap[k], src, src_of[src]["published"]
    c, c0 = s[fy], s[fy - 1]
    i = next(k for k, l in enumerate(text(p).split("\n")) if l.startswith("Net cash provided by operating activities |") and
             any(x.startswith("Capital expenditures |") for x in text(p).split("\n")[k:k + 12]))
    ocf, capex, buy, paid = [row(p, rx, 0, i, i + 26)[0][0] * K for rx in (r"Net cash provided by operating activities", r"Capital expenditures",
                                                                          r"Repurchases of common stock", r"Payment of dividends")]
    y = f"FY{fy % 100:02d}"
    named = product_table(fy)
    grp = [[n, BN(a), pct(a, b) if b else None] for n, a, b in named]
    rest, rest0 = c["product"] - sum(a for _, a, _ in named), c0["product"] - sum(b for _, _, b in named)
    grp.append(["Other products", BN(rest), pct(rest, rest0)])
    grp.append(["Royalty, contract and other", BN(c["total"] - c["product"]), pct(c["total"] - c["product"], c0["total"] - c0["product"])])
    grp.sort(key=lambda g: -g[1])
    assert abs(sum(g[1] for g in grp) - c["total"] / 1e6) < 1e-6 and all(g[1] > 0 for g in grp) and len(grp) >= 11, (fy, grp)
    g = GEO[fy]
    opening = sentence(p, r"Gilead Sciences, Inc\. \(Gilead, we, our or us\), incorporated in Delaware on June 22, 1987, is a research-based biopharmaceutical "
                          r"company that discovers, develops and commercializes innovative medicines in areas of unmet medical need\." if fy < 2020 else
                          r"Gilead Sciences, Inc\. \(“Gilead”, “we”, “our” or “us”\) is a biopharmaceutical company that has pursued and achieved breakthroughs "
                          r"in medicine for more than three decades, with the goal of creating a healthier world for all people\.")
    r1 = sentence(p, {2017: r"A substantial portion of our revenues is derived from sales of products to treat HIV and HCV\.",
                      2018: r"A substantial portion of our revenues is derived from sales of products to treat HIV and HCV\.",
                      2019: r"A substantial portion of our revenues is derived from sales of our HIV products\.",
                      2020: r"We receive a substantial portion of our revenue from sales of our products for the treatment and prevention of HIV infection\."}[fy])
    r2 = sentence(p, r"As new branded or generic products are introduced into major markets, our ability to maintain pricing and market share may be affected\."
                  if fy < 2020 else r"New branded or generic products entering major markets affects our ability to maintain pricing and market share\.")
    low = text(p).lower()
    assert not [w for w in ("cyclical", "cloud", "e-commerce", "ecommerce", "streaming", "decarboni", "fossil", "electric vehicle", "crypto", "bitcoin",
                            "blockchain") if w in low], fy
    rate = RATE[fy]
    dq = sentence(p, (r"Our Board of Directors authorized a dividend program under which we intend to pay quarterly dividends of \$" + f"{rate:.2f}".replace(".", r"\.") +
                      r" per share, subject to quarterly declarations by our Board of Directors\.") if fy < 2020 else
                  r"On February 4, 2021, we announced that our Board of Directors declared a quarterly cash dividend increase of 4\.4% from \$0\.68 to \$0\.71 "
                  r"per share of our common stock")
    dnote = f"${rate:.2f} a quarter, annualized: '{dq}' (FY{fy} 10-K, the first filing that states the rate)"
    assert not re.search(r"dividend[^.\n]{0,80}\$" + re.escape(f"{rate:.2f}"), text(PREL[f"Q4 {fy}"])), (fy, "the Q4 release already states the rate")
    DIVIDENDS.append({"published": pub, "source": sid, "quarterly": rate, "note": dnote})
    norm_ = ("diluted EPS, each figure as its filing prints it and put on the AS_OF share basis; the company's non-GAAP EPS also removes "
             + ("amortization of purchased intangibles and stock-based compensation, which recur" if fy < 2019 else        # said on 2020-02-04
                "amortization of purchased intangibles, which recurs, and to 2019 stock-based compensation") + ", so it is shown only, and GAAP stands: ")
    norm_ += "; ".join(f"FY{int(k) % 100:02d} ${v:.2f}" for k, v in eps.items())
    norm_ += "".join("; " + ITEM[k] for k in ITEM if str(k) in eps)
    norm_ += "".join(f"; FY{k % 100:02d}'s listed one-offs stay in ({TEST[k]['words']} after tax, against ${TEST[k]['net_income_m']:,.0f}M of net income)"
                     for k in (2018, 2019) if str(k) in eps)
    qsrc = [f"GD{71 + 4 * n}" if n < 3 else "GD84" for n, k in enumerate((2017, 2018, 2019, 2020)) if fy - 9 <= k <= fy]       # the Q4 releases the tests read
    ids = sorted({*rsrc.values(), *esrc.values(), *ssrc.values(), *(("GD27", "GD28", "GD29"))}, key=lambda x: int(x[2:])) + qsrc
    two = "HIV and hepatitis C" if fy <= 2018 else None
    out = {"published": pub, "sources": ids, "company": "Gilead Sciences, Inc.", "exchange": "Nasdaq", "fy_label": y,
           "business_line": ("biopharmaceuticals (antivirals for HIV, hepatitis C and hepatitis B, cell therapy, cardiovascular, respiratory and oncology "
                             "products, AmBisome, royalties on partners' products)" if fy < 2020 else
                             "biopharmaceuticals (antivirals for HIV, hepatitis C, hepatitis B and COVID-19, cell therapy, oncology and cardiovascular "
                             "products, AmBisome, royalties on partners' products)"),
           "eps_gaap": gaap, "eps_normalized": eps, "eps_published": epub, "eps_sources": esrc,
           "eps_excluded": {str(k): excluded_note(k) for k in out_years}, "revenue_usd_b": rev, "revenue_sources": rsrc,
           "revenue_label": "total revenues", "diluted_shares_m": sh, "shares_published": spub, "shares_sources": ssrc,
           "shares_note": "diluted shares used in the per-share calculation, millions",
           "margin_signal_name": "Pre-tax margin change", "prev_fy_pretax_margin": round(c["pretax"] / c["total"] * 100, 2),
           "prev_fy_pretax_margin_note": f"{y} income before taxes ${c['pretax'] / K:,.1f}M / total revenues ${c['total'] / K:,.1f}M (FY{fy} 10-K)",
           "prev_fy_gross_margin": round((c["product"] - c["cos"]) / c["product"] * 100, 2), "prev_fy_sales_growth": pct(c["total"], c0["total"]),
           "prev_fy_us_pct": pct(g[fy][0], g[fy - 1][0]), "prev_fy_intl_pct": pct(g[fy][1] - g[fy][0], g[fy - 1][1] - g[fy - 1][0]),
           "geo_basis": "revenues by geography", "product_sales_m": M(c["product"]), "tax_rate": round(c["taxes"] / c["pretax"], 4),
           "tax_note": f"{y} provision {'$' if c['taxes'] >= 0 else '-$'}{abs(c['taxes']) / K:,.1f}M / pre-tax ${c['pretax'] / K:,.1f}M (FY{fy} 10-K)",
           "fcf_label": y, "fcf_b": round((ocf + capex) / 1e6, 2),
           "fcf_note": f"net cash provided by operating activities ${ocf / K:,.1f}M less capital expenditures ${-capex / K:,.1f}M",
           "cash_b": round(SEL[fy]["cash"][fy] / 1e6, 2),
           "cash_note": f"cash, cash equivalents and marketable {'debt ' if fy > 2017 else ''}securities ${SEL[fy]['cash'][fy] / K:,.1f}M at year-end",
           "dividend_annual": round(rate * 4, 2), "dividend_note": dnote,
           "cash_return_text": f"dividends paid ${-paid / K:,.1f}M and repurchases of common stock ${-buy / K:,.1f}M in {fy} (FY{fy} 10-K, statement of cash flows)",
           "groups": grp, "groups_basis": f"{y} product sales by product and other revenues (FY{fy} 10-K)",
           "why": f"'{opening}' (FY{fy} 10-K, Item 1); its risk factors: '{r1}' and '{r2}'; the 10-K nowhere calls the business cyclical",
           "pe_window_start": f"{fy - 9}-01-01", "eps_first_excluded": {}, "normalization": norm_,
           "key_tail": (f"Its revenues rest on products for {two}, by the company's own risk\n  factors; the bear needs a lost place in HIV treatment, or "
                        "lower hepatitis C prices and fewer patients." if two else
                        "Its revenues rest on its HIV products, by the company's own risk\n  factors; the bear needs a lost place in HIV treatment or "
                        "prevention, or lower prices there.")}
    return out


VINTAGES = [vintage(fy) for fy in TENK]
assert [v["published"] for v in VINTAGES] == ["2018-02-27", "2019-02-26", "2020-02-25", "2021-02-26"], [v["published"] for v in VINTAGES]
for v in VINTAGES:                                    # each Q4 release's year equals the 10-K that follows
    k = max(v["eps_gaap"], key=int)
    a = next(p["fy_actual"] for p in PRINTS if p.get("fy_actual") and str(p["fy"]) == k)
    assert (a["eps_gaap"], a["revenue_usd_b"], a["diluted_shares_m"]) == (v["eps_gaap"][k], v["revenue_usd_b"][k], v["diluted_shares_m"][k]), k
    assert (k in v["eps_excluded"]) == bool(a.get("excluded")) and len(v["eps_normalized"]) + len(v["eps_excluded"]) == 10, k
for gd in GUIDES:                                     # the guide's base year: the same product sales in the release and in the 10-K
    v = next(v for v in VINTAGES if v["fy_label"] == f"FY{gd['prior_fy'] % 100:02d}")
    if "prior_product_sales_m" in gd:
        assert v["product_sales_m"] == gd["prior_product_sales_m"]
    else:
        assert v["published"] <= gd["published"]
        gd["prior_product_sales_m"] = v["product_sales_m"]

# the 10-Ks of FY2009-FY2016, read by the base, hold none of the new themes' words either (each model cites those public when the theme went live)
for acc in ("0001193125-10-044753", "0001193125-11-050041", "0001193125-12-075335", "0000882095-13-000015", "0000882095-14-000013",
            "0000882095-15-000008", "0000882095-16-000039", "0000882095-17-000006"):
    low = text(path("tenk", acc, "10-K__*.rows.txt")).lower()
    assert not [w for w in ("electric vehicle", "crypto", "bitcoin", "blockchain") if w in low], acc
READINGS = {**BASE["theme_readings"],
            "EV": "names no biopharmaceutical business in its scope, and no Gilead 10-K of FY2009-FY2018 contains the words 'electric vehicle'",
            "CRYPTO": "names no biopharmaceutical business in its scope, and no Gilead 10-K of FY2009-FY2019 contains 'crypto', 'bitcoin' or 'blockchain'"}

# ══════════════════════════════════════════════════════════════════
# 4. Append to the base
# ══════════════════════════════════════════════════════════════════
FACTS = {**BASE}
FACTS["_doc_2018_2021"] = (
    "Gilead Sciences, Inc. 2018-2021, appended by retro/generators/gild/gen_gild_2018.py (retro/README.md, 'GILD 2018-2021'). Vintages: the FY2017-FY2020 "
    "10-Ks. FY2017 (the Tax Reform charge) and FY2020 (acquired research) fail the one-off test and are excluded with their own days. GAAP EPS ranges exist from "
    "the Q4 2019 release. Antiviral sales by region are added up from the product lines once the releases drop their total (from Q2 2018).")
FACTS["sources"] = dict(sorted({**BASE["sources"], **SOURCES}.items(), key=lambda kv: int(kv[0][2:])))
FACTS["history_vintages"] = BASE["history_vintages"] + VINTAGES
FACTS["prints"] = BASE["prints"] + PRINTS
FACTS["guides"] = BASE["guides"] + GUIDES
FACTS["dividends"] = BASE["dividends"] + DIVIDENDS
FACTS["theme_readings"] = READINGS
order = ["_doc_2008_2009", "_doc_2010_2013", "_doc_2014_2017", "_doc_2018_2021", "ticker", "sources", "history_vintages", "prints", "guides", "dividends",
         "events", "company_names", "splits", "theme_readings", "rule_t", "price_basis"]
assert set(order) == set(FACTS), set(FACTS) ^ set(order)
FACTS = {k: FACTS[k] for k in order}
for k in BASE0:                                       # every earlier fact unchanged
    if isinstance(BASE0[k], list):
        assert FACTS[k][:len(BASE0[k])] == BASE0[k], k
    elif k in ("sources", "theme_readings"):
        assert all(FACTS[k][s] == v for s, v in BASE0[k].items()), k
    else:
        assert FACTS[k] == BASE0[k], k
assert all(s["published"] <= CUTOFF for s in FACTS["sources"].values())
out = json.dumps(FACTS, indent=1, ensure_ascii=False) + "\n"
if CHECK:
    with open(OUT, encoding="utf-8") as fh:
        assert fh.read() == out, "the generated fact sheet differs from the committed one"
    print("GILD.json matches")
else:
    with open(OUT, "w", encoding="utf-8") as fh:
        fh.write(out)
    print(f"wrote {OUT}: +{len(PRINTS)} prints, +{len(VINTAGES)} vintages, +{len(GUIDES)} guides, +{len(DIVIDENDS)} dividends, {len(FACTS['sources'])} sources")
for fy, t in TEST.items():
    print(fy, {k: t[k] for k in ("net_income_m", "charges_m", "benefits_m", "net_m", "eps_ratio", "distorted")})
ck = {p: sorted(set(v)) for p, v in CHECKLIST.items() if v}
with open(os.path.join(D, "checklist_gild_2018.json"), "w", encoding="utf-8") as fh:
    json.dump(ck, fh, indent=1, ensure_ascii=False)
print(f"checklist: {sum(len(v) for v in ck.values())} strings in {len(ck)} files")
