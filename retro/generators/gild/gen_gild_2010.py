#!/usr/bin/env python3
"""
Extend retro/facts/GILD.json (Gilead Sciences, Inc., Nasdaq: GILD, CIK 882095) with 2010-2013: the facts public from 2010-01-01 to
2013-12-31, from Gilead's own filings.

    python3 -I retro/generators/gild/gen_gild.py GILD_DIR                 # the 2008-2009 sheet, the base (byte for byte)
    python3 -I retro/generators/gild/gen_gild_2010.py GILD_DIR [--check]
    python3 -I retro/tools/verbatim.py GILD_DIR/checklist_gild_2010.json

GILD_DIR is gen_gild.py's edgar.py download directory (session scratchpad, never committed), which also needs
    python3 retro/tools/edgar.py fetch 882095 GILD_DIR --from 2010-01-01 --to 2014-03-05 --forms 8-K 8-K/A 10-Q 10-K 10-K/A
The base is retro/facts/GILD.json as gen_gild.py writes it: every earlier source, vintage, print and record is asserted unchanged and
this script only appends. The reading helpers (labelled rows, quotations, the acceptance-time rule) are gen_gild.py's own, executed
from its text so that the two scripts read alike. Only filings accepted on or before 2013-12-31 enter the sheet. --check compares the
output with the committed sheet, cut back to the base first. Later ranges append to this sheet: keep it byte-stable.
"""
import copy
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
_src = open(os.path.join(HERE, "gen_gild.py"), encoding="utf-8").read()
_cut = _src.index("# ══════════════════════════════════════════════════════════════════\n# 1. The 10-Ks")
exec(compile(_src[:_cut], os.path.join(HERE, "gen_gild.py"), "exec"))      # dated, row, quote, sentence, source, cells, pct, M, BN ...

LAST_BASE = 25                                      # GD1-GD25 are the 2008-2009 sheet's sources
LISTS = ("history_vintages", "prints", "guides", "dividends", "events", "company_names")
with open(OUT, encoding="utf-8") as fh:
    BASE = json.load(fh)
if CHECK:                                          # cut the committed sheet back to the 2008-2009 base
    BASE = {**BASE, "sources": {k: v for k, v in BASE["sources"].items() if int(k[2:]) <= LAST_BASE},
            **{k: [x for x in BASE[k] if x["published"] < "2010-01-01"] for k in LISTS},
            "splits": [s for s in BASE["splits"] if s["effective"] < "2010-01-01"]}
    BASE.pop("_doc_2010_2013", None)
    BASE.pop("theme_readings", None)
assert all(x["published"] < "2010-01-01" for k in LISTS for x in BASE[k]) and len(BASE["splits"]) == 4, "start from gen_gild.py's sheet"
assert max(int(k[2:]) for k in BASE["sources"]) == LAST_BASE and (len(BASE["prints"]), len(BASE["history_vintages"])) == (10, 3)
BASE0 = copy.deepcopy(BASE)
CUTOFF = "2013-12-31"

# ══════════════════════════════════════════════════════════════════
# 1. Sources
# ══════════════════════════════════════════════════════════════════
TENK = {2009: ("0001193125-10-044753", "GD26"), 2010: ("0001193125-11-050041", "GD27"), 2011: ("0001193125-12-075335", "GD28"),
        2012: ("0000882095-13-000015", "GD29")}
TENK_ID = {fy: sid for fy, (_, sid) in TENK.items()}
P10K = {fy: source(sid, acc, "tenk", "10-K__*.rows.txt", f"Gilead Sciences, Inc. FY{fy} 10-K",
                   "statements of income, revenues by geographic region, selected financial data, cash flows, product sales, risk factors")
        for fy, (acc, sid) in TENK.items()}
REL = [  # quarter, accession, source id, next print
    ("Q4 2009", "0001193125-10-013009", "GD30", "Q1 2010 print (mid-April)"),
    ("Q1 2010", "0001193125-10-087758", "GD31", "Q2 2010 print (mid-July)"),
    ("Q2 2010", "0001193125-10-161789", "GD32", "Q3 2010 print (mid-October)"),
    ("Q3 2010", "0001193125-10-231716", "GD33", "Q4 2010 print (late January)"),
    ("Q4 2010", "0001193125-11-013913", "GD34", "Q1 2011 print (mid-April)"),
    ("Q1 2011", "0001193125-11-103724", "GD35", "Q2 2011 print (mid-July)"),
    ("Q2 2011", "0001193125-11-197496", "GD36", "Q3 2011 print (mid-October)"),
    ("Q3 2011", "0001193125-11-284200", "GD37", "Q4 2011 print (late January)"),
    ("Q4 2011", "0001193125-12-036780", "GD38", "Q1 2012 print (mid-April)"),
    ("Q1 2012", "0001445305-12-001207", "GD39", "Q2 2012 print (mid-July)"),
    ("Q2 2012", "0000882095-12-000011", "GD40", "Q3 2012 print (mid-October)"),
    ("Q3 2012", "0000882095-12-000022", "GD41", "Q4 2012 print (late January)"),
    ("Q4 2012", "0000882095-13-000005", "GD42", "Q1 2013 print (mid-April)"),
    ("Q1 2013", "0000882095-13-000022", "GD43", "Q2 2013 print (mid-July)"),
    ("Q2 2013", "0000882095-13-000034", "GD44", "Q3 2013 print (mid-October)"),
    ("Q3 2013", "0000882095-13-000043", "GD45", "Q4 2013 print (late January)"),
]
GUIDED = {"Q1 2011": (2011, 2010, "GD27"), "Q1 2013": (2013, 2012, "GD29"), "Q3 2013": (2013, 2012, "GD29")}
PREL = {q: source(sid, acc, "eightk", "EX-99.1__*.rows.txt", f"Gilead Sciences, Inc. {q} earnings release (8-K Item 2.02, exhibit 99.1)",
                  "statement of income, non-GAAP reconciliation, product sales by region, the currency effect"
                  + (", the full-year product sales guide" if q in GUIDED else ""))
        for q, acc, sid, _ in REL}
S8K = source("GD46", "0000882095-12-000034", "eightk", "8-K__*.rows.txt", "Gilead Sciences, Inc. 8-K of 2012-12-10 (Item 8.01: the "
             "two-for-one stock split)", "the 2-for-1 split distributed on or about 2013-01-25")
SPLIT = {"effective": "2013-01-28", "ratio": 2, "source": "GD46", "published": SOURCES["GD46"]["published"],
         "quote": quote(S8K, "The stock dividend will be distributed on or about January 25, 2013."),
         "note": "effective is the price data's first split-adjusted session, the trading day after the distribution"}

# ══════════════════════════════════════════════════════════════════
# 2. The earnings releases, all accepted after the close
# ══════════════════════════════════════════════════════════════════
QEND = {1: "03-31", 2: "06-30", 3: "09-30", 4: "12-31"}
ORD = {1: "first", 2: "second", 3: "third", 4: "fourth"}


def release(q):
    """The release's figures ($ thousands; columns: quarter, year-ago quarter[, year to date, year-ago])."""
    p = PREL[q]
    i = line_index(p, r"^(CONDENSED )?CONSOLIDATED STATEMENTS OF INCOME")
    out = {}
    for k, rx in (("product", r"Product sales"), ("other", r"Royalty, contract and other revenues"), ("total", r"Total revenues"),
                  ("cos", r"Cost of goods sold.*"), ("pretax", r"Income before provision for income taxes"),
                  ("taxes", r"Provision for income taxes.*"),
                  ("eps", r"(Net income per share attributable to Gilead ?)?common stockholders ?[-—–] ?diluted.*"),
                  ("shares", r"Shares used in per share calculation ?[-—–] ?diluted.*")):
        out[k], i = row(p, rx, 0, i)
    n = len(out["product"])
    assert n == (2 if q[1] == "1" else 4) and all(len(v) == n for v in out.values()), (q, out)
    assert all(a + b == c for a, b, c in zip(out["product"], out["other"], out["total"])), (q, "product sales plus royalties are the total")
    out["nongaap"] = row(p, r"Non-GAAP diluted earnings per share.*", 0, i)[0]
    j = line_index(p, r"^PRODUCT SALES SUMMARY", 0, i)
    tot, _ = row(p, r"Total product sales", 0, j)
    assert tot == out["product"], (q, tot)
    reg = {r: row(p, rf"Total Antiviral products – {r}", 0, j)[0] for r in ("U.S.", "Europe", "Other International")}
    out["us"], out["intl"] = reg["U.S."], [a + b for a, b in zip(reg["Europe"], reg["Other International"])]
    return out


R = {q: release(q) for q, *_ in REL}
usd = lambda x: f"${x:.2f}" if x >= 0 else f"$({-x:.2f})"
PRINTS, GUIDES = [], []
for q, acc, sid, nxt in REL:
    fy, qn = int(q[3:]), int(q[1])
    pub, filed = dated(acc)
    assert "after the close" in filed and pub <= CUTOFF, (q, filed)
    r, p = R[q], PREL[q]
    m = re.search(rf"net foreign currency exchange impact on {ORD[qn]} quarter {fy} (revenues|product sales) and pre-tax earnings"
                  r"(?:, which includes revenues and expenses generated from outside the United States,)? was (?:an? )?(favorable|unfavorable) "
                  r"\$([\d.]+) million", norm(text(p)))
    assert m, (q, "every release states the currency effect")
    fx_on, fx = m.group(1), float(m.group(3)) * (1 if m.group(2) == "favorable" else -1)
    assert (fx_on == "product sales") == (pub > "2012-07-01"), (q, fx_on)
    fxq = quote(p, m.group(0))
    t, t0 = r["total"][:2]
    rep, lc = pct(t, t0), round(((t / 1000 - fx) / (t0 / 1000) - 1) * 100, 1) + 0.0          # + 0.0: no negative zero
    gm, gm0 = [(r["product"][k] - r["cos"][k]) / r["product"][k] * 100 for k in (0, 1)]
    tm, tm0 = [r["pretax"][k] / r["total"][k] * 100 for k in (0, 1)]
    cash = [s for s in re.findall(r"[^.]*(?:\.\d[^.]*)*\.", norm(text(p))) if re.search(r"repurchase", s) and "$" in s and "risks" not in s.lower()]
    cash = [quote(p, re.sub(r"^.*?(Share Repurchase (Program|Update)|Corporate Highlights) (?=[A-Z])", "", s).strip()) for s in cash if len(s) < 420][:1]
    note = f"royalty, contract and other revenues ${r['other'][0] / 1000:,.1f}M against ${r['other'][1] / 1000:,.1f}M a year earlier, in total revenues as published"
    if q == "Q4 2009":
        note += ("; the year-ago pre-tax income and EPS are the release's own columns, revised by the company for the 2009 change in accounting "
                 "for its convertible notes")
    if pub > SPLIT["effective"]:
        note += "; the release gives every per-share figure and share count after the two-for-one split of January 2013"
    rec = {"quarter": q, "fy": fy, "q": qn, "published": pub, "source": sid, "release": f"{dt.date.fromisoformat(pub):%b %-d}",
           "release_time": f"8-K accepted {filed}; public before the open of {pub}", "period_end": f"{fy}-{QEND[qn]}",
           "raw": {"rev_m": M(t), "rev_prior_m": M(t0), "product_m": M(r["product"][0]), "product_prior_m": M(r["product"][1]),
                   "cos_m": M(r["cos"][0]), "cos_prior_m": M(r["cos"][1]), "pretax_m": M(r["pretax"][0]), "pretax_prior_m": M(r["pretax"][1]),
                   "us_m": M(r["us"][0]), "us_prior_m": M(r["us"][1]), "intl_m": M(r["intl"][0]), "intl_prior_m": M(r["intl"][1]),
                   "fx_m": fx, "fx_on": fx_on, "diluted_shares_m": M(r["shares"][0])},
           "sales_b": round(t / 1e6, 3), "sales_pct": rep, "us_pct": pct(*r["us"][:2]), "intl_pct": pct(*r["intl"][:2]),
           "geo_note": (f"U.S. antiviral product sales ${r['us'][0] / 1000:,.1f}M {pct(*r['us'][:2]):+.1f}%, Europe and other international "
                        f"${r['intl'][0] / 1000:,.1f}M {pct(*r['intl'][:2]):+.1f}% (the release's product sales summary)"),
           "gross_margin": round(gm, 2), "gross_margin_bp": round((gm - gm0) * 100, 1), "pretax_margin": round(tm, 2),
           "pretax_margin_bp": round((tm - tm0) * 100, 1), "eps_q": r["eps"][0], "eps_q_prior": r["eps"][1],
           "diluted_shares_m": M(r["shares"][0]), "lc_pct": lc, "lc_stated": True,
           "lc_note": (f"total revenues {rep:+.1f}% as reported; '{fxq}' against the year-ago quarter, so {lc:+.1f}% excluding it"
                       + (" (stated on product sales only: royalties as reported)" if fx_on == "product sales" else "")),
           "cash_return_text": ("no cash dividend; '" + cash[0] + "'") if cash else "no cash dividend; the release states no repurchase amount",
           "next_print": nxt,
           "eps_note": (f"GAAP diluted EPS {usd(r['eps'][0])} against {usd(r['eps'][1])}; the company's non-GAAP ${r['nongaap'][0]:.2f} is shown only "
                        "(it removes stock-based compensation, which recurs)"),
           "note": note}
    if qn == 4:
        c = {k: v[2:] for k, v in r.items()}
        y = f"FY{fy % 100:02d}"
        rec["fy_actual"] = {
            "fy": fy, "fy_label": y, "eps_gaap": c["eps"][0], "eps_normalized": c["eps"][0], "revenue_usd_b": BN(c["total"][0]),
            "diluted_shares_m": M(c["shares"][0]), "pretax_margin": round(c["pretax"][0] / c["total"][0] * 100, 2),
            "pretax_margin_note": f"{y} income before taxes ${c['pretax'][0] / 1000:,.1f}M / total revenues ${c['total'][0] / 1000:,.1f}M ({q} release)",
            "gross_margin": round((c["product"][0] - c["cos"][0]) / c["product"][0] * 100, 2), "sales_growth": pct(*c["total"]),
            "us_pct": pct(*c["us"]), "intl_pct": pct(*c["intl"]), "geo_basis": "antiviral product sales",
            "tax_rate": round(c["taxes"][0] / c["pretax"][0], 4),
            "tax_note": f"{y} provision ${c['taxes'][0] / 1000:,.1f}M / pre-tax ${c['pretax'][0] / 1000:,.1f}M",
            "normalization_note": (f"{y} ${c['eps'][0]:.2f} GAAP diluted EPS from the {q} release (the company's non-GAAP ${c['nongaap'][0]:.2f} "
                                   "also removes stock-based compensation, which recurs: shown only)")}
        if q == "Q4 2009":                                 # the release's own 2008 column carries the 2009 accounting change
            assert c["eps"][1] == 2.06 and BASE["history_vintages"][-1]["eps_normalized"]["2008"] == 2.10
            rec["fy_actual"]["restates"] = {"2008": {"eps": 2.06, "note": (
                "FY08 $2.06 from the Q4 2009 release, which restates it from $2.10 for the 2009 change in accounting for convertible notes")}}
    PRINTS.append(rec)
    if q in GUIDED:
        gfy, base_fy, base_sid = GUIDED[q]
        k = line_index(p, r"^Full Year 20\d\d Guidance( Reiterated)?$")
        line = next(l for l in text(p).split("\n")[k:k + 14] if l.startswith("Net Product Sales |"))
        quote(p, line)
        lo, hi = (float(x.replace(",", "")) for x in re.findall(r"\$ ?([\d,]+)\s*[–-]\s*\$ ?([\d,]+)", line)[-1])
        imp = next(l for l in text(p).split("\n")[k:k + 14] if l.startswith("Diluted EPS Impact"))
        quote(p, imp)
        gml = next(l for l in text(p).split("\n")[k:k + 14] if re.match(r"(Non-GAAP )?Product Gross Margin", l))
        quote(p, gml)
        GUIDES.append({"fy": gfy, "published": pub, "source": sid, "doc": f"{q} release", "product_sales_guide_m": [lo, hi],
                       "product_sales_quote": line.replace(" | ", " "), "gross_margin_words": gml.split("|")[-1].strip(),
                       "eps_impact": re.sub(r"\$ ", "$", imp.split("|")[-1].strip()), "prior_fy": base_fy, "prior_source": base_sid})

# ══════════════════════════════════════════════════════════════════
# 3. The history vintages (FY2009-FY2012 10-Ks): the ten fiscal years to the latest one, each year from the latest filing that
#    reports it; 2002-2006 stay on the company's own full-year figures, carried from the base
# ══════════════════════════════════════════════════════════════════
def statement(fy):
    p, years = P10K[fy], (fy, fy - 1, fy - 2)
    ps, i = row(p, r"Product sales", 0, line_index(p, r"^Consolidated Statements of Income$"))
    tot, i = row(p, r"Total revenues", 0, i)
    cos, i = row(p, r"Cost of goods sold", 0, i)
    pre, i = row(p, r"Income before provision for income taxes", 0, i)
    tax, i = row(p, r"Provision for income taxes", 0, i)
    assert all(len(v) == 3 for v in (ps, tot, cos, pre, tax)), fy
    return {y: {"product": ps[k], "total": tot[k], "cos": cos[k], "pretax": pre[k], "taxes": tax[k]} for k, y in enumerate(years)}


def geography(fy):
    p = P10K[fy]
    us, i = row(p, r"United States", 0, line_index(p, r"by geographic region \(in thousands\)"))
    tot, j = row(p, r"Total revenues", 0, i)
    assert j - i < 14 and len(us) == len(tot) == 3 and all(tot[k] == ST[fy][fy - k]["total"] for k in range(3)), (fy, us, tot)
    return {fy - k: (us[k], tot[k]) for k in range(3)}


def selected(fy):
    p = P10K[fy]
    i = line_index(p, r"^SELECTED CONSOLIDATED FINANCIAL DATA")
    get = lambda rx: dict(zip(range(fy, fy - 5, -1), row(p, rx, 0, i, i + 30)[0]))
    out = {"total": get(r"Total revenues.*"), "eps": get(r"Net income (\(loss\) )?per share attributable to (?:Gilead)? ?common stockholders ?[—-] ?diluted.*"),
           "shares": get(r"Shares used in per share calculation ?[—-] ?diluted.*"), "cash": get(r"Cash, cash equivalents and marketable securities")}
    assert all(len(v) == 5 for v in out.values()), (fy, out)
    return out


ST = {fy: statement(fy) for fy in TENK}
GEO = {fy: geography(fy) for fy in TENK}
SEL = {fy: selected(fy) for fy in TENK}
B08 = BASE["history_vintages"][-1]                       # the FY2008 10-K's vintage: 2002-2006 on the company's figures
_later = B08["normalization"].index("; from 2007 the company's non-GAAP EPS")
HEAD, LATER = B08["normalization"][:_later], B08["normalization"][_later:B08["normalization"].index("and GAAP stands: ") + len("and GAAP stands: ")]
assert "FY02 " in HEAD and "FY06 " in HEAD
ITEMS = {2010: r"During 2010, we recorded \$136\.0 million of impairment charges in R&D expense, related to certain in-process research and development \(IPR&D\) assets acquired from CV Therapeutics, Inc\. \(CV Therapeutics\)\.",
         2011: r"During 2011, we recorded \$26\.6 million of impairment charges in research and development \(R&D\) expense related to certain in-process research and development \(IPR&D\) assets acquired from CGI Pharmaceuticals, Inc\.",
         2012: r"During 2012, we recorded \$100\.1 million and \$93\.8 million of stock-based compensation in research and development \(R&D\) expenses and selling, general and administrative expenses, respectively[^.]*\."}
NAMES = ["Atripla", "Truvada", "Viread", "Complera/Eviplera", "Stribild", "Hepsera", "AmBisome", "Letairis", "Ranexa"]


def vintage(fy):
    p, s = P10K[fy], ST[fy]
    pub, sid = SOURCES[TENK_ID[fy]]["published"], TENK_ID[fy]
    src_of = {**BASE["sources"], **SOURCES}
    eps, epub, esrc, gaap, rev, rsrc, sh, spub, ssrc = ({} for _ in range(9))
    for y in range(max(2002, fy - 9), fy + 1):
        k = str(y)
        f = max((x for x in SEL if x <= fy and y in SEL[x]["total"]), default=None)
        if f:
            rev[k], rsrc[k], gaap[k] = BN(SEL[f]["total"][y]), TENK_ID[f], SEL[f]["eps"][y]
        else:
            rev[k], rsrc[k], gaap[k] = B08["revenue_usd_b"][k], B08["revenue_sources"][k], B08["eps_gaap"][k]
        if y <= 2006:                                     # the company's full-year figure without the year's one-offs
            eps[k], esrc[k] = B08["eps_normalized"][k], B08["eps_sources"][k]
        else:
            eps[k], esrc[k] = gaap[k], TENK_ID[f]
        if f and gaap[k] > 0:
            sh[k], ssrc[k] = M(SEL[f]["shares"][y]), TENK_ID[f]
        else:                                             # carried, or a GAAP loss year: the count of the company's reconciliation
            sh[k], ssrc[k] = B08["diluted_shares_m"][k], B08["shares_sources"][k]
        epub[k], spub[k] = src_of[esrc[k]]["published"], src_of[ssrc[k]]["published"]
    c, c0 = s[fy], s[fy - 1]
    i = line_index(p, r"^Net cash provided by operating activities \|")
    ocf = row(p, r"Net cash provided by operating activities", 0, i)[0][0]
    capex = row(p, r"Capital expenditures( and other)?", 0, i)[0][0]
    buy = row(p, r"Repurchases of common stock", 0, i)[0][0]
    y = f"FY{fy % 100:02d}"
    j = line_index(p, r"^The following table summarizes total revenues from external customers and collaboration partners by geographic region") - 24
    grp, a1, a0 = [], 0.0, 0.0
    for n in NAMES:
        if not rows_in(p, j, j + 24, re.escape(n)):
            continue
        cur, prior, _ = row(p, re.escape(n), 0, j, j + 24)[0]
        grp.append([n, BN(cur), pct(cur, prior) if prior else None])
        a1, a0 = a1 + cur, a0 + prior
    grp.append(["Emtriva and other products", BN(c["product"] - a1), pct(c["product"] - a1, c0["product"] - a0)])
    grp.append(["Royalty, contract and other", BN(c["total"] - c["product"]), pct(c["total"] - c["product"], c0["total"] - c0["product"])])
    grp.sort(key=lambda g: -g[1])
    assert abs(sum(g[1] for g in grp) - c["total"] / 1e6) < 1e-6 and all(g[1] > 0 for g in grp) and len(grp) >= 9, (fy, grp)
    g = GEO[fy]
    opening = sentence(p, r"Gilead Sciences, Inc\. \(Gilead, we(, us)? or our\), incorporated in Delaware on June 22, 1987, is a (research-based )?"
                       r"biopharmaceutical company that discovers, develops and commercializes innovative (therapeutics|medicines) in areas of unmet "
                       r"medical need\." if fy == 2009 else r"Gilead Sciences, Inc\. \(Gilead, we or us\), incorporated in Delaware on June 22, 1987, "
                       r"is a (research-based )?biopharmaceutical company that discovers, develops and commercializes innovative (therapeutics|medicines) "
                       r"in areas of unmet medical need\.")
    r1 = sentence(p, r"A substantial portion of our revenues is derived from sales of our HIV products, particularly (Truvada and Atripla|Atripla and Truvada)\.")
    r2 = sentence(p, r"As generic HIV products are introduced into major markets, our ability to maintain pricing and market share may be affected\.")
    assert "cyclical" not in text(p).lower() and "cloud" not in text(p).lower(), fy
    sentence(p, r"We have not paid cash dividends on our common stock since our inception\.")
    head = HEAD if fy < 2012 else re.sub(r"FY02 .*?; (?=FY03 )", "", HEAD).replace("2002-2006 the company's", "2003-2006 the company's")
    later = "; ".join(f"FY{k % 100:02d} ${gaap[str(k)]:.2f}" for k in range(2007, fy + 1))
    later += (" (FY07-FY08 as restated for the 2009 change in accounting for convertible notes: $1.68 and $2.10 as first published)" if fy < 2012 else
              " (FY08-FY12 as the FY2012 10-K prints them, after the two-for-one split of January 2013; FY07 as the FY2011 10-K prints it, before the split)")
    for iy in range(2010, fy + 1):
        q = P10K[iy]                                      # the items the selected data list, none near the one-off test
        later += f"; FY{iy % 100:02d}'s listed item stays in: '" + sentence(q, ITEMS[iy]) + "'"
    ids = sorted({*rsrc.values(), *esrc.values(), *ssrc.values(), *(TENK_ID[iy] for iy in range(2010, fy + 1))}, key=lambda x: int(x[2:]))
    return {"published": pub, "sources": ids, "company": "Gilead Sciences, Inc.", "exchange": "Nasdaq", "fy_label": y,
            "business_line": "biopharmaceuticals (antivirals for HIV and hepatitis B, cardiovascular and respiratory products, AmBisome, royalties on partners' products)",
            "eps_gaap": gaap, "eps_normalized": eps, "eps_published": epub, "eps_sources": esrc, "revenue_usd_b": rev, "revenue_sources": rsrc,
            "revenue_label": "total revenues", "diluted_shares_m": sh, "shares_published": spub, "shares_sources": ssrc,
            "shares_note": B08["shares_note"], "margin_signal_name": "Pre-tax margin change",
            "prev_fy_pretax_margin": round(c["pretax"] / c["total"] * 100, 2),
            "prev_fy_pretax_margin_note": f"{y} income before taxes ${c['pretax'] / 1000:,.1f}M / total revenues ${c['total'] / 1000:,.1f}M (FY{fy} 10-K)",
            "prev_fy_gross_margin": round((c["product"] - c["cos"]) / c["product"] * 100, 2), "prev_fy_sales_growth": pct(c["total"], c0["total"]),
            "prev_fy_us_pct": pct(g[fy][0], g[fy - 1][0]), "prev_fy_intl_pct": pct(g[fy][1] - g[fy][0], g[fy - 1][1] - g[fy - 1][0]),
            "geo_basis": "revenues by geography", "product_sales_m": M(c["product"]), "tax_rate": round(c["taxes"] / c["pretax"], 4),
            "tax_note": f"{y} provision ${c['taxes'] / 1000:,.1f}M / pre-tax ${c['pretax'] / 1000:,.1f}M (FY{fy} 10-K)", "fcf_label": y,
            "fcf_b": round((ocf + capex) / 1e6, 2),
            "fcf_note": f"net cash provided by operating activities ${ocf / 1000:,.1f}M less capital expenditures{' and other' if fy < 2012 else ''} ${-capex / 1000:,.1f}M",
            "cash_b": round(SEL[fy]["cash"][fy] / 1e6, 2), "cash_note": f"cash, cash equivalents and marketable securities ${SEL[fy]['cash'][fy] / 1000:,.1f}M at year-end",
            "dividend_annual": 0.0, "dividend_note": "no cash dividend has been declared or paid (each 10-K)",
            "cash_return_text": f"no cash dividend; repurchases of common stock ${-buy / 1000:,.1f}M in {fy} (FY{fy} 10-K, statement of cash flows)",
            "groups": grp, "groups_basis": f"{y} product sales by product and other revenues (FY{fy} 10-K)",
            "why": f"'{opening}' (FY{fy} 10-K, Item 1); its risk factors: '{r1}' and '{r2}'; the 10-K nowhere calls the business cyclical",
            "pe_window_start": "2002-01-01" if fy < 2012 else "2003-01-01",
            "eps_first_excluded": B08["eps_first_excluded"] if fy <= 2010 else {},     # 2001 has left the ten fiscal years from the FY2011 10-K
            "normalization": head + LATER + later}


VINTAGES = [vintage(fy) for fy in TENK]
for v in VINTAGES:                                    # each Q4 release's year equals the 10-K that follows
    k = max(v["eps_normalized"], key=int)
    a = next(p["fy_actual"] for p in PRINTS if p.get("fy_actual") and str(p["fy"]) == k)
    assert (a["eps_normalized"], a["revenue_usd_b"], a["diluted_shares_m"]) == (v["eps_normalized"][k], v["revenue_usd_b"][k], v["diluted_shares_m"][k]), k
    assert v["published"] <= CUTOFF
for gd in GUIDES:                                     # the guide's base year: product sales in the 10-K public before the guide
    v = next(v for v in VINTAGES if v["fy_label"] == f"FY{gd['prior_fy'] % 100:02d}")
    assert v["published"] <= gd["published"]
    gd["prior_product_sales_m"] = v["product_sales_m"]
assert [gd["product_sales_guide_m"] for gd in GUIDES] == [[7900, 8100], [10000, 10200], [10300, 10400]]

READINGS = {"CLOUD": ("names no biopharmaceutical business in its scope, and no Gilead 10-K of FY2009-FY2011 contains the word 'cloud'")}

# ══════════════════════════════════════════════════════════════════
# 4. Append to the base
# ══════════════════════════════════════════════════════════════════
FACTS = {**BASE}
FACTS["_doc_2010_2013"] = (
    "Gilead Sciences, Inc. 2010-2013, appended by retro/generators/gild/gen_gild_2010.py (retro/README.md, 'GILD 2010-2013'). GAAP diluted EPS from 2007, the "
    "company's one-off-free full-year figures for 2002-2006 as before. Vintages: the FY2009-FY2012 10-Ks, each year from the latest filing that reports it. "
    "The product sales guides enter from the first filing that prints them. Per-share figures as printed; the split effective 2013-01-28 is a splits record.")
FACTS["sources"] = dict(sorted({**BASE["sources"], **SOURCES}.items(), key=lambda kv: int(kv[0][2:])))
FACTS["history_vintages"] = BASE["history_vintages"] + VINTAGES
FACTS["prints"] = BASE["prints"] + PRINTS
FACTS["guides"] = BASE["guides"] + GUIDES
FACTS["splits"] = BASE["splits"] + [SPLIT]
FACTS["theme_readings"] = READINGS
order = ["_doc_2008_2009", "_doc_2010_2013", "ticker", "sources", "history_vintages", "prints", "guides", "dividends", "events", "company_names", "splits",
         "theme_readings", "rule_t", "price_basis"]
assert set(order) == set(FACTS), set(FACTS) ^ set(order)
FACTS = {k: FACTS[k] for k in order}
for k in BASE0:                                       # every earlier fact unchanged
    if isinstance(BASE0[k], list):
        assert FACTS[k][:len(BASE0[k])] == BASE0[k], k
    elif k == "sources":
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
    print(f"wrote {OUT}: +{len(PRINTS)} prints, +{len(VINTAGES)} vintages, +{len(GUIDES)} guides, {len(FACTS['sources'])} sources")
ck = {p: sorted(set(v)) for p, v in CHECKLIST.items() if v}
with open(os.path.join(D, "checklist_gild_2010.json"), "w", encoding="utf-8") as fh:
    json.dump(ck, fh, indent=1, ensure_ascii=False)
print(f"checklist: {sum(len(v) for v in ck.values())} strings in {len(ck)} files")
