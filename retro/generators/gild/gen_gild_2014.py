#!/usr/bin/env python3
"""
Extend retro/facts/GILD.json (Gilead Sciences, Inc., Nasdaq: GILD, CIK 882095) with 2014-2017: the facts public from 2014-01-01 to
2017-12-31, from Gilead's own filings.

    python3 -I retro/generators/gild/gen_gild.py GILD_DIR                 # the 2008-2009 sheet
    python3 -I retro/generators/gild/gen_gild_2010.py GILD_DIR            # appends 2010-2013: the base (byte for byte)
    python3 -I retro/generators/gild/gen_gild_2014.py GILD_DIR [--check]
    python3 -I retro/tools/verbatim.py GILD_DIR/checklist_gild_2014.json

GILD_DIR is gen_gild.py's edgar.py download directory (session scratchpad, never committed), which also needs
    python3 retro/tools/edgar.py fetch 882095 GILD_DIR --from 2014-01-01 --to 2018-01-05 --forms 8-K 8-K/A 10-Q 10-K 10-K/A
The base is retro/facts/GILD.json as gen_gild_2010.py writes it: every earlier source, vintage, print, guide and record is asserted
unchanged and this script only appends. The reading helpers are gen_gild.py's own, executed from its text. Only filings accepted on or
before 2017-12-31 enter the sheet. --check compares the output with the committed sheet, cut back to the base first.
From the Q4 2014 release on Gilead prints whole millions (thousands before): every figure is carried in thousands here, and a sum of
rounded rows may differ from its printed total by 1 or 2 million. Later ranges append to this sheet: keep it byte-stable.
"""
import copy
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
_src = open(os.path.join(HERE, "gen_gild.py"), encoding="utf-8").read()
_cut = _src.index("# ══════════════════════════════════════════════════════════════════\n# 1. The 10-Ks")
exec(compile(_src[:_cut], os.path.join(HERE, "gen_gild.py"), "exec"))      # dated, row, quote, sentence, source, cells, pct, M, BN ...

LAST_BASE = 46                                      # GD1-GD46 are the 2008-2013 sheet's sources
START, CUTOFF = "2014-01-01", "2017-12-31"
LISTS = ("history_vintages", "prints", "guides", "dividends", "events", "company_names")
NEW_READINGS = ("ECOMMERCE", "STREAMING", "ENERGY_TRANSITION")
with open(OUT, encoding="utf-8") as fh:
    BASE = json.load(fh)
if CHECK:                                          # cut the committed sheet back to the 2008-2013 base
    BASE = {**BASE, "sources": {k: v for k, v in BASE["sources"].items() if int(k[2:]) <= LAST_BASE},
            **{k: [x for x in BASE[k] if x["published"] < START] for k in LISTS},
            "splits": [s for s in BASE["splits"] if s["effective"] < START],
            "theme_readings": {k: v for k, v in BASE["theme_readings"].items() if k not in NEW_READINGS}}
    BASE.pop("_doc_2014_2017", None)
assert all(x["published"] < START for k in LISTS for x in BASE[k]) and len(BASE["splits"]) == 5, "start from gen_gild_2010.py's sheet"
assert max(int(k[2:]) for k in BASE["sources"]) == LAST_BASE
assert (len(BASE["prints"]), len(BASE["history_vintages"]), len(BASE["guides"]), list(BASE["theme_readings"])) == (26, 7, 3, ["CLOUD"])
BASE0 = copy.deepcopy(BASE)

# ══════════════════════════════════════════════════════════════════
# 1. Sources
# ══════════════════════════════════════════════════════════════════
TENK = {2013: ("0000882095-14-000013", "GD47"), 2014: ("0000882095-15-000008", "GD48"), 2015: ("0000882095-16-000039", "GD49"),
        2016: ("0000882095-17-000006", "GD50")}
TENK_ID = {fy: sid for fy, (_, sid) in TENK.items()}
P10K = {fy: source(sid, acc, "tenk", "10-K__*.rows.txt", f"Gilead Sciences, Inc. FY{fy} 10-K",
                   "statements of income, revenues by geographic region, selected financial data, cash flows, product sales, risk factors"
                   + (", the dividend program" if fy >= 2014 else ""))
        for fy, (acc, sid) in TENK.items()}
REL = [("Q4 2013", "0000882095-14-000007", "GD51"), ("Q1 2014", "0000882095-14-000018", "GD52"), ("Q2 2014", "0000882095-14-000035", "GD53"),
       ("Q3 2014", "0000882095-14-000047", "GD54"), ("Q4 2014", "0000882095-15-000003", "GD55"), ("Q1 2015", "0000882095-15-000012", "GD56"),
       ("Q2 2015", "0000882095-15-000022", "GD57"), ("Q3 2015", "0000882095-15-000031", "GD58"), ("Q4 2015", "0000882095-16-000036", "GD59"),
       ("Q1 2016", "0000882095-16-000043", "GD60"), ("Q2 2016", "0000882095-16-000049", "GD61"), ("Q3 2016", "0000882095-16-000057", "GD62"),
       ("Q4 2016", "0000882095-17-000003", "GD63"), ("Q1 2017", "0000882095-17-000009", "GD64"), ("Q2 2017", "0000882095-17-000016", "GD65"),
       ("Q3 2017", "0000882095-17-000023", "GD66")]
PREL = {q: source(sid, acc, "eightk", "EX-99.1__*.rows.txt", f"Gilead Sciences, Inc. {q} earnings release (8-K Item 2.02, exhibit 99.1)",
                  "statement of income, non-GAAP reconciliation, product sales by region, the full-year product sales guide")
        for q, acc, sid in REL}

QEND = {1: "03-31", 2: "06-30", 3: "09-30", 4: "12-31"}
ORD = {1: "first", 2: "second", 3: "third", 4: "fourth"}
usd = lambda x: f"${x:.2f}" if x >= 0 else f"$({-x:.2f})"
near = lambda a, b, unit: abs(a - b) <= (0 if unit == 1 else 2000)      # rounded millions may miss their total by 1 or 2


def unit_of(p, i, back=10):
    """1000 when the table above line i is in millions, 1 when in thousands (every figure is carried in thousands)"""
    for l in reversed(text(p).split("\n")[max(0, i - back):i + 1]):
        m = re.search(r"\(in (thousands|millions)", l, re.I)
        if m:
            return 1 if m.group(1).lower() == "thousands" else 1000
    raise AssertionError((p, i, "no unit line"))


# ══════════════════════════════════════════════════════════════════
# 2. The earnings releases, all accepted after the close
# ══════════════════════════════════════════════════════════════════
def release(q):
    """The release's figures (thousands; columns: quarter, year-ago quarter[, year to date, year-ago])."""
    p = PREL[q]
    i = line_index(p, r"^(CONDENSED )?CONSOLIDATED STATEMENTS OF INCOME")
    u, out = unit_of(p, i + 3), {}
    for k, rx in (("product", r"Product sales"), ("other", r"Royalty, contract and other revenues"), ("total", r"Total revenues"),
                  ("cos", r"Cost of goods sold"), ("pretax", r"Income before provision for income taxes"), ("taxes", r"Provision for income taxes"),
                  ("eps", r"Net income per share attributable to Gilead common stockholders - diluted"),
                  ("shares", r"Shares used in per share calculation - diluted")):
        v, i = row(p, rx, 0, i)
        out[k] = v if k == "eps" else [x * u for x in v]
    n = len(out["product"])
    assert n == (2 if q[1] == "1" else 4) and all(len(v) == n for v in out.values()), (q, out)
    assert all(near(a + b, c, u) for a, b, c in zip(out["product"], out["other"], out["total"])), (q, "product sales plus royalties are the total")
    div = rows_in(p, i, i + 4, r"Cash dividends declared per share")
    assert bool(div) == (q[3:] + q[1] >= "20152"), (q, div)
    out["dps"] = row(p, r"Cash dividends declared per share", 0, i, i + 4)[0][0] if div else 0.0
    out["nongaap"] = row(p, r"Non-GAAP diluted earnings per share ?(\(\d\))?", 0, i)[0]
    j = line_index(p, r"^PRODUCT SALES SUMMARY", 0, i)
    assert unit_of(p, j + 3) == u, q
    tot = [x * u for x in row(p, r"Total product sales", 0, j)[0]]
    assert tot == out["product"], (q, tot)
    regs = [(l.split("|")[0].strip().split(" – ")[1], k) for k, l in rows_in(p, j, 10 ** 9, r"Total antiviral products – .*")]
    assert [r for r, _ in regs] in (["U.S.", "Europe", "Other International"], ["U.S.", "Europe", "Japan", "Other International"]), (q, regs)
    reg = {r: [x * u for x in row(p, rf"Total antiviral products – {re.escape(r)}", 0, j)[0]] for r, _ in regs}
    assert all(len(v) == n for v in reg.values()), (q, reg)
    out["us"], out["intl"] = reg["U.S."], [sum(v) for v in zip(*(x for r, x in reg.items() if r != "U.S."))]
    anti = [x * u for x in row(p, r"Total antiviral products?( sales)?", 0, j)[0]] if rows_in(p, j, 10 ** 9, r"Total antiviral products?( sales)?") else None
    assert anti is None or all(near(a + b, c, u) for a, b, c in zip(out["us"], out["intl"], anti)), (q, "the regions add to antiviral sales")
    out["regions"], out["unit"] = [r for r, _ in regs], u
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


PRINTS, GUIDES = [], []
for q, acc, sid in REL:
    fy, qn = int(q[3:]), int(q[1])
    pub, filed = dated(acc)
    assert "after the close" in filed and START <= pub <= CUTOFF, (q, filed)
    r, p = R[q], PREL[q]
    m = re.search(rf"[Tt]he net foreign currency exchange impact on {ORD[qn]} quarter {fy} product sales and pre-tax earnings"
                  r" was an (favorable|unfavorable) \$([\d.]+) million", norm(text(p)))
    assert bool(m) == (q == "Q4 2013"), (q, "the releases of 2014-2017 state no currency effect")
    fx = float(m.group(2)) * (1 if m.group(1) == "favorable" else -1) if m else None
    t, t0 = r["total"][:2]
    rep = pct(t, t0)
    lc = round(((t / 1000 - (fx or 0.0)) / (t0 / 1000) - 1) * 100, 1) + 0.0
    gm, gm0 = [(r["product"][k] - r["cos"][k]) / r["product"][k] * 100 for k in (0, 1)]
    tm, tm0 = [r["pretax"][k] / r["total"][k] * 100 for k in (0, 1)]
    cash = [s.strip() for s in re.findall(r"[^.]*(?:\.\d[^.]*)*\.", norm(text(p))) if re.search(r"repurchase", s) and re.search(r"utilized|spent|used", s)
            and "$" in s and len(s) < 420]
    cash = [quote(p, s) for s in cash if s.startswith(("During", "Gilead utilized", "For"))][:1]
    divt = f"cash dividends declared ${r['dps']:.2f} a share in the quarter" if r["dps"] else \
        ("no cash dividend declared in the quarter" if pub > "2015-02-26" else "no cash dividend")
    note = f"royalty, contract and other revenues ${r['other'][0] / 1000:,.1f}M against ${r['other'][1] / 1000:,.1f}M a year earlier, in total revenues as published"
    if r["unit"] == 1000:
        note += "; the release prints whole millions"
    rec = {"quarter": q, "fy": fy, "q": qn, "published": pub, "source": sid, "release": f"{dt.date.fromisoformat(pub):%b %-d}",
           "release_time": f"8-K accepted {filed}; public before the open of {pub}", "period_end": f"{fy}-{QEND[qn]}",
           "raw": {"rev_m": M(t), "rev_prior_m": M(t0), "product_m": M(r["product"][0]), "product_prior_m": M(r["product"][1]),
                   "cos_m": M(r["cos"][0]), "cos_prior_m": M(r["cos"][1]), "pretax_m": M(r["pretax"][0]), "pretax_prior_m": M(r["pretax"][1]),
                   "us_m": M(r["us"][0]), "us_prior_m": M(r["us"][1]), "intl_m": M(r["intl"][0]), "intl_prior_m": M(r["intl"][1]),
                   "fx_m": fx, "fx_on": "product sales" if fx is not None else None, "diluted_shares_m": M(r["shares"][0])},
           "sales_b": round(t / 1e6, 3), "sales_pct": rep, "us_pct": pct(*r["us"][:2]), "intl_pct": pct(*r["intl"][:2]),
           "geo_note": (f"U.S. antiviral product sales ${r['us'][0] / 1000:,.1f}M {pct(*r['us'][:2]):+.1f}%, "
                        + ("Europe, Japan and other international" if "Japan" in r["regions"] else "Europe and other international")
                        + f" ${r['intl'][0] / 1000:,.1f}M {pct(*r['intl'][:2]):+.1f}% (the release's product sales summary)"),
           "gross_margin": round(gm, 2), "gross_margin_bp": round((gm - gm0) * 100, 1), "pretax_margin": round(tm, 2),
           "pretax_margin_bp": round((tm - tm0) * 100, 1), "eps_q": r["eps"][0], "eps_q_prior": r["eps"][1],
           "diluted_shares_m": M(r["shares"][0]), "lc_pct": lc, "lc_stated": fx is not None,
           "lc_note": (f"total revenues {rep:+.1f}% as reported; '{quote(p, m.group(0))}' against the year-ago quarter, so {lc:+.1f}% excluding it "
                       "(stated on product sales only: royalties as reported)") if m else
                      f"total revenues {rep:+.1f}% as reported (the release states no currency effect)",
           "cash_return_text": divt + ("; '" + cash[0] + "'" if cash else "; the release states no repurchase amount in one sentence"),
           "next_print": next_print(q),
           "eps_note": (f"GAAP diluted EPS {usd(r['eps'][0])} against {usd(r['eps'][1])}; the company's non-GAAP ${r['nongaap'][0]:.2f} is shown only "
                        "(it removes stock-based compensation, which recurs)"),
           "note": note}
    if qn == 4:
        c = {k: r[k][2:] for k in ("product", "other", "total", "cos", "pretax", "taxes", "eps", "shares", "us", "intl", "nongaap")}
        y = f"FY{fy % 100:02d}"
        prior = {**{p["fy"]: p["fy_actual"]["eps_gaap"] for p in BASE["prints"] + PRINTS if p.get("fy_actual")}}[fy - 1]
        assert c["eps"][1] == prior, (q, "the Q4 release restates no earlier year")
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
    PRINTS.append(rec)
    # the full-year net product sales guide: every release of the range prints one; the last column is the range in force
    k = line_index(p, r"^\(In millions, except percentages and per share amounts\) \|")
    part = text(p).split("\n")[k:k + 12]
    line = next(l for l in part if l.startswith("Net Product Sales |"))
    imp = next(l for l in part if l.startswith("Diluted EPS Impact"))
    gml = next(l for l in part if l.startswith("Product Gross Margin |"))
    for l in (line, imp, gml):
        quote(p, l)
    lo, hi = (float(x.replace(",", "")) for x in re.findall(r"\$ ?([\d,]+)\s*[–-]\s*\$ ?([\d,]+)", line)[-1])
    gfy = fy + 1 if qn == 4 else fy
    g = {"fy": gfy, "published": pub, "source": sid, "doc": f"{q} release", "product_sales_guide_m": [lo, hi],
         "product_sales_quote": line.replace(" | ", " "), "gross_margin_words": gml.split("|")[-1].strip(),
         "eps_impact": imp.split("|")[-1].strip(), "prior_fy": gfy - 1}
    if qn == 4:                                           # the 10-K is not public yet: the release's own full year is the base
        g.update(prior_source=sid, prior_product_sales_m=M(r["product"][2]))
    else:
        g.update(prior_source=TENK_ID[gfy - 1])
    if q in ("Q4 2013", "Q1 2014"):                       # "which excludes the impact of Sovaldi product sales": like for like
        words = quote(p, "which excludes the impact of Sovaldi product sales")
        s13 = row(PREL["Q4 2013"], r"Sovaldi")[0]
        assert s13 == [139435.0, 0.0, 0.0] * 2, s13       # the quarter, a year earlier, % change; the same for the year
        g["excludes"] = {"product": "Sovaldi", "quote": words, "prior_m": M(s13[3])}
    elif q == "Q2 2014":
        g["scope_note"] = "'" + quote(p, "to include the impact of Sovaldi product sales") + "'"
    GUIDES.append(g)
assert [g["product_sales_guide_m"] for g in GUIDES] == [[float(a), float(b)] for a, b in (
    (11300, 11500), (11300, 11500), (21000, 23000), (22000, 23000), (26000, 27000), (28000, 29000), (29000, 30000), (30000, 31000), (30000, 31000),
    (30000, 31000), (29500, 30500), (29500, 30500), (22500, 24500), (22500, 24500), (24000, 25500), (24500, 25500))]

# ══════════════════════════════════════════════════════════════════
# 3. The history vintages (FY2013-FY2016 10-Ks): the ten fiscal years to the latest one, each year from the latest filing that
#    reports it; what is left of 2004-2006 stays on the company's own full-year figures, carried from the base
# ══════════════════════════════════════════════════════════════════
def statement(fy):
    p, years = P10K[fy], (fy, fy - 1, fy - 2)
    i0 = line_index(p, r"^Consolidated Statements of Income$", 0)
    i0 = next(i for i in (line_index(p, r"^Consolidated Statements of Income$", n) for n in range(3)) if rows_in(p, i, i + 12, r"Product sales"))
    u = unit_of(p, i0 + 4)
    out, i = {}, i0
    for k, rx in (("product", r"Product sales"), ("total", r"Total revenues"), ("cos", r"Cost of goods sold"),
                  ("pretax", r"Income before provision for income taxes"), ("taxes", r"Provision for income taxes")):
        v, i = row(p, rx, 0, i)
        assert len(v) == 3, (fy, k, v)
        out[k] = [x * u for x in v]
    return {y: {k: v[n] for k, v in out.items()} for n, y in enumerate(years)}


def geography(fy):
    p = P10K[fy]
    i = line_index(p, r"by geographic region \(in (thousands|millions)\)")
    u = unit_of(p, i, 0)
    us, i = row(p, r"United States", 0, i)
    tot, j = row(p, r"Total revenues", 0, i)
    us, tot = [x * u for x in us], [x * u for x in tot]
    assert j - i < 14 and len(us) == len(tot) == 3 and all(tot[k] == ST[fy][fy - k]["total"] for k in range(3)), (fy, us, tot)
    return {fy - k: (us[k], tot[k]) for k in range(3)}


def selected(fy):
    p = P10K[fy]
    i = line_index(p, r"^SELECTED CONSOLIDATED FINANCIAL DATA")
    u = unit_of(p, i + 3, 4)
    get = lambda rx, u=u: dict(zip(range(fy, fy - 5, -1), [x * u for x in row(p, rx, 0, i, i + 26)[0]]))
    out = {"total": get(r"Total revenues( \(\d\))?"), "eps": get(r"Net income per share attributable to Gilead common stockholders ?- ?diluted", 1),
           "shares": get(r"Shares used in per share calculation ?- ?diluted"), "cash": get(r"Cash, cash equivalents and marketable securities( \(\d\))?")}
    assert all(len(v) == 5 for v in out.values()), (fy, out)
    return out


ST = {fy: statement(fy) for fy in TENK}
GEO = {fy: geography(fy) for fy in TENK}
SEL = {fy: selected(fy) for fy in TENK}
B12 = BASE["history_vintages"][-1]                       # the FY2012 10-K's vintage: 2003-2006 on the company's figures
_n = B12["normalization"]
_later = _n.index("; from 2007 the company's non-GAAP EPS")
HEAD, LATER = _n[:_later], _n[_later:_n.index("and GAAP stands: ") + len("and GAAP stands: ")]
ITEM = {y: re.search(rf"FY{y % 100}'s listed item stays in: '.*?'(?=; FY|$)", _n).group(0) for y in (2010, 2011, 2012)}
ITEM16 = "FY16's largest one-off stays in: '" + sentence(P10K[2016], r"In 2016, the estimated fair value of our IPR&D related to momelotinib and "
         r"simtuzumab was written down to zero due to termination of clinical developments of such programs, and as a result, we recorded "
         r"impairment charges of \$432 million within Research and development expenses on our Consolidated Statements of Income(?= included)") + "'"
assert HEAD.count("2003-2006 the company's own full-year figures") == 1 and all(f"FY0{k} " in HEAD for k in (3, 4, 5, 6))
RATE = {2014: (0.43, r"On February 3, 2015, we announced the initiation of a quarterly dividend of \$0\.43 per share that will begin in the second quarter "
                     r"of 2015 subject to a declaration by the Board of Directors\."),
        2015: (0.47, r"In February 2016, we announced that our Board of Directors authorized an increase to our dividend program under which we intend to pay "
                     r"quarterly dividends of \$0\.47 per share, beginning in the second quarter of 2016"),
        2016: (0.52, r"Our Board of Directors authorized a dividend program under which we intend to pay quarterly dividends of \$0\.52 per share, subject to "
                     r"quarterly declarations by our Board of Directors\.")}
DIVIDENDS = []


def product_table(fy):
    """[(product, year, prior year)] of the 10-K's product sales table, thousands, and what its unnamed rows add up to"""
    p = P10K[fy]
    i = line_index(p, r"^(Our p|P)roduct sales consist of the following \(in (thousands|millions)\):")
    u = unit_of(p, i, 0)
    tot, j = row(p, r"Total product sales", 0, i)
    named, seen = [], 0.0
    for k, l in enumerate(text(p).split("\n")[i:j], i):
        n = l.split("|")[0].strip()
        c = cells(l)
        if "|" not in l or len(c) != 3 or n.startswith("Total") or re.match(r"20\d\d", n):
            continue
        quote(p, l)
        seen += c[0] * u
        if not re.match(r"Other|Emtriva", n):
            named.append((n, c[0] * u, c[1] * u))
    assert near(seen, tot[0] * u, u) and [x * u for x in tot[:2]] == [ST[fy][fy]["product"], ST[fy][fy - 1]["product"]], (fy, seen, tot)
    return named


def vintage(fy):
    p, s = P10K[fy], ST[fy]
    pub, sid = SOURCES[TENK_ID[fy]]["published"], TENK_ID[fy]
    src_of = {**BASE["sources"], **SOURCES}
    eps, epub, esrc, gaap, rev, rsrc, sh, spub, ssrc = ({} for _ in range(9))
    for y in range(fy - 9, fy + 1):
        k = str(y)
        f = max((x for x in SEL if x <= fy and y in SEL[x]["total"]), default=None)
        if f:
            rev[k], gaap[k], sh[k] = BN(SEL[f]["total"][y]), SEL[f]["eps"][y], M(SEL[f]["shares"][y])
            eps[k] = gaap[k]
            rsrc[k] = esrc[k] = ssrc[k] = TENK_ID[f]
        else:                                             # carried from the base: 2004-2006 the company's figures, 2007-2008 GAAP
            rev[k], rsrc[k], gaap[k] = B12["revenue_usd_b"][k], B12["revenue_sources"][k], B12["eps_gaap"][k]
            eps[k], esrc[k], sh[k], ssrc[k] = B12["eps_normalized"][k], B12["eps_sources"][k], B12["diluted_shares_m"][k], B12["shares_sources"][k]
        epub[k], spub[k] = src_of[esrc[k]]["published"], src_of[ssrc[k]]["published"]
        assert f or (epub[k], spub[k]) == (B12["eps_published"][k], B12["shares_published"][k]), (fy, k)
    c, c0 = s[fy], s[fy - 1]
    i = next(k for k, l in enumerate(text(p).split("\n")) if l.startswith("Net cash provided by operating activities |") and
             any(x.startswith("Capital expenditures |") for x in text(p).split("\n")[k:k + 12]))
    u = 1 if fy == 2013 else 1000
    ocf, capex, buy = [row(p, rx, 0, i, i + 26)[0][0] * u for rx in (r"Net cash provided by operating activities", r"Capital expenditures",
                                                                    r"Repurchases of common stock")]
    paid = row(p, r"Payment of dividends", 0, i, i + 26)[0][0] * u if fy >= 2015 else 0.0
    y = f"FY{fy % 100:02d}"
    named = product_table(fy)
    grp = [[n, BN(a), pct(a, b) if b else None] for n, a, b in named]
    rest, rest0 = c["product"] - sum(a for _, a, _ in named), c0["product"] - sum(b for _, _, b in named)
    grp.append(["Emtriva and other products" if fy == 2013 else "Other antiviral and other products", BN(rest), pct(rest, rest0)])
    grp.append(["Royalty, contract and other", BN(c["total"] - c["product"]), pct(c["total"] - c["product"], c0["total"] - c0["product"])])
    grp.sort(key=lambda g: -g[1])
    assert abs(sum(g[1] for g in grp) - c["total"] / 1e6) < 1e-6 and all(g[1] > 0 for g in grp) and len(grp) >= 11, (fy, grp)
    g = GEO[fy]
    opening = sentence(p, r"Gilead Sciences, Inc\. \(Gilead, we or us\), incorporated in Delaware on June 22, 1987, is a research-based biopharmaceutical "
                       r"company that discovers, develops and commercializes innovative medicines in areas of unmet medical need\.")
    r1 = sentence(p, r"A substantial portion of our revenues is derived from sales of our HIV products, particularly Atripla, Truvada, Stribild and "
                  r"Complera/Eviplera\." if fy == 2013 else r"A substantial portion of our revenues is derived from sales of products to treat HCV and HIV\.")
    r2 = sentence(p, {2013: r"As generic HIV products", 2014: r"As generic HIV products", 2015: r"As new HCV or new or generic HIV products",
                      2016: r"As new branded or generic products"}[fy] + r" are introduced into major markets, our ability to maintain pricing and market share may be affected\.")
    low = text(p).lower()
    assert not [w for w in ("cyclical", "cloud", "e-commerce", "ecommerce", "streaming", "decarboni", "fossil") if w in low], fy
    if fy >= 2014:
        rate, rx = RATE[fy]
        dq = sentence(p, rx)
        dnote = f"${rate:.2f} a quarter, annualized: '{dq}' (FY{fy} 10-K, the first filing that states the rate)"
        DIVIDENDS.append({"published": pub, "source": sid, "quarterly": rate, "note": dnote})
    else:
        rate, dnote = 0.0, "no cash dividend has been declared or paid (each 10-K)"
        sentence(p, r"We have not paid cash dividends on our common stock since our inception\.")
    if fy == 2014:
        sentence(p, r"The quarterly dividend is equivalent to \$1\.72 per share on an annual basis\.")
    # the EPS history in words: the years that have left the ten are dropped from the base's text
    if fy <= 2015:
        head = HEAD
        for gone in range(2003, fy - 9):
            head = re.sub(rf"FY{gone % 100:02d} .*?; (?=FY{(gone + 1) % 100:02d} )", "", head, count=1)
        span = f"{fy - 9}-2006" if fy < 2015 else "2006"
        head = head.replace("2003-2006 the company's own full-year figures", f"{span} the company's own full-year figures" if fy < 2015 else
                            "2006 the company's own full-year figure")
        if fy == 2015:
            assert head.count("which exclude only") == 1 and head.count(", each from the latest Q4 release that states it") == 1
            head = head.replace("which exclude only", "which excludes only").replace(", each from the latest Q4 release that states it", ", from the Q4 2006 release")
        assert "FY06 " in head and not [k for k in range(2003, fy - 9) if f"FY{k % 100:02d} " in head], fy
        later = LATER
    else:                                                 # FY2016: the ten years start with 2007, all GAAP
        head = "diluted EPS, each figure as its filing prints it and put on the AS_OF share basis"
        later = "; the company's non-GAAP EPS also removes stock-based compensation, which recurs, so it is shown only, and GAAP stands: "
    later += "; ".join(f"FY{k % 100:02d} ${gaap[str(k)]:.2f}" for k in range(2007, fy + 1))
    later += " (FY07 as the FY2011 10-K prints it, before the two-for-one split of January 2013; the later years after it)"
    for iy in (2010, 2011, 2012):
        later += "; " + ITEM[iy]
    if fy == 2016:
        later += "; " + ITEM16
    ids = sorted({*rsrc.values(), *esrc.values(), *ssrc.values(), *(("GD27", "GD28", "GD29"))}, key=lambda x: int(x[2:]))
    out = {"published": pub, "sources": ids, "company": "Gilead Sciences, Inc.", "exchange": "Nasdaq", "fy_label": y,
           "business_line": ("biopharmaceuticals (antivirals for HIV, hepatitis B and hepatitis C, cardiovascular and respiratory products, AmBisome, royalties on "
                             "partners' products)" if fy == 2013 else "biopharmaceuticals (antivirals for hepatitis C, HIV and hepatitis B, cardiovascular, "
                             "respiratory and oncology products, AmBisome, royalties on partners' products)"),
           "eps_gaap": gaap, "eps_normalized": eps, "eps_published": epub, "eps_sources": esrc, "revenue_usd_b": rev, "revenue_sources": rsrc,
           "revenue_label": "total revenues", "diluted_shares_m": sh, "shares_published": spub, "shares_sources": ssrc,
           "shares_note": "diluted shares used in the per-share calculation, millions" + ("; 2006 (a GAAP loss) the count of the company's reconciliation" if fy <= 2015 else ""),
           "margin_signal_name": "Pre-tax margin change", "prev_fy_pretax_margin": round(c["pretax"] / c["total"] * 100, 2),
           "prev_fy_pretax_margin_note": f"{y} income before taxes ${c['pretax'] / 1000:,.1f}M / total revenues ${c['total'] / 1000:,.1f}M (FY{fy} 10-K)",
           "prev_fy_gross_margin": round((c["product"] - c["cos"]) / c["product"] * 100, 2), "prev_fy_sales_growth": pct(c["total"], c0["total"]),
           "prev_fy_us_pct": pct(g[fy][0], g[fy - 1][0]), "prev_fy_intl_pct": pct(g[fy][1] - g[fy][0], g[fy - 1][1] - g[fy - 1][0]),
           "geo_basis": "revenues by geography", "product_sales_m": M(c["product"]), "tax_rate": round(c["taxes"] / c["pretax"], 4),
           "tax_note": f"{y} provision ${c['taxes'] / 1000:,.1f}M / pre-tax ${c['pretax'] / 1000:,.1f}M (FY{fy} 10-K)", "fcf_label": y,
           "fcf_b": round((ocf + capex) / 1e6, 2),
           "fcf_note": f"net cash provided by operating activities ${ocf / 1000:,.1f}M less capital expenditures ${-capex / 1000:,.1f}M",
           "cash_b": round(SEL[fy]["cash"][fy] / 1e6, 2), "cash_note": f"cash, cash equivalents and marketable securities ${SEL[fy]['cash'][fy] / 1000:,.1f}M at year-end",
           "dividend_annual": round(rate * 4, 2), "dividend_note": dnote,
           "cash_return_text": (f"dividends paid ${-paid / 1000:,.1f}M and " if paid else "no cash dividend paid; ") +
                               f"repurchases of common stock ${-buy / 1000:,.1f}M in {fy} (FY{fy} 10-K, statement of cash flows)",
           "groups": grp, "groups_basis": f"{y} product sales by product and other revenues (FY{fy} 10-K)",
           "why": f"'{opening}' (FY{fy} 10-K, Item 1); its risk factors: '{r1}' and '{r2}'; the 10-K nowhere calls the business cyclical",
           "pe_window_start": f"{fy - 9}-01-01", "eps_first_excluded": {}, "normalization": head + later}
    if fy >= 2014:
        out["key_tail"] = ("Its revenues rest on products for hepatitis C and HIV, by the company's own risk\n"
                           "  factors; the bear needs lower hepatitis C prices or fewer patients, or a lost place in HIV.")
    return out


VINTAGES = [vintage(fy) for fy in TENK]
for v in VINTAGES:                                    # each Q4 release's year equals the 10-K that follows
    k = max(v["eps_normalized"], key=int)
    a = next(p["fy_actual"] for p in PRINTS if p.get("fy_actual") and str(p["fy"]) == k)
    assert (a["eps_normalized"], a["revenue_usd_b"], a["diluted_shares_m"]) == (v["eps_normalized"][k], v["revenue_usd_b"][k], v["diluted_shares_m"][k]), k
    assert START <= v["published"] <= CUTOFF and len(v["eps_normalized"]) == 10
for gd in GUIDES:                                     # the guide's base year: the same product sales in the release and in the 10-K
    v = next(v for v in VINTAGES if v["fy_label"] == f"FY{gd['prior_fy'] % 100:02d}")
    if "prior_product_sales_m" in gd:
        assert v["product_sales_m"] == gd["prior_product_sales_m"]
    else:
        assert v["published"] <= gd["published"]
        gd["prior_product_sales_m"] = v["product_sales_m"]
    if "excludes" in gd:
        gd["prior_product_sales_m"] = round(gd["prior_product_sales_m"] - gd["excludes"]["prior_m"], 3)

CLIMATE = sentence(P10K[2014], r"we believe that our primary risk related to climate change is increased energy costs\.")
READINGS = {**BASE["theme_readings"],
            "ECOMMERCE": "names no biopharmaceutical business in its scope, and no Gilead 10-K of FY2009-FY2013 contains the word 'e-commerce'",
            "STREAMING": "names no biopharmaceutical business in its scope, and no Gilead 10-K of FY2009-FY2014 contains the word 'streaming'",
            "ENERGY_TRANSITION": ("names no biopharmaceutical business in its scope, and the FY2014 10-K puts climate change down as a cost: '" + CLIMATE + "'")}
for acc in ("0001193125-10-044753", "0001193125-11-050041", "0001193125-12-075335", "0000882095-13-000015"):      # FY2009-FY2012, read by the base
    low = text(path("tenk", acc, "10-K__*.rows.txt")).lower()
    assert "e-commerce" not in low and "ecommerce" not in low and "streaming" not in low, acc

# ══════════════════════════════════════════════════════════════════
# 4. Append to the base
# ══════════════════════════════════════════════════════════════════
FACTS = {**BASE}
FACTS["_doc_2014_2017"] = (
    "Gilead Sciences, Inc. 2014-2017, appended by retro/generators/gild/gen_gild_2014.py (retro/README.md, 'GILD 2014-2017'). GAAP diluted EPS from 2007. "
    "Vintages: the FY2013-FY2016 10-Ks, each year from the latest filing that reports it. Every release prints a full-year product sales guide; the first two of "
    "2014 exclude Sovaldi, so their base year does too. Dividend rates enter with the first filing that states them, the FY2014-FY2016 10-Ks.")
FACTS["sources"] = dict(sorted({**BASE["sources"], **SOURCES}.items(), key=lambda kv: int(kv[0][2:])))
FACTS["history_vintages"] = BASE["history_vintages"] + VINTAGES
FACTS["prints"] = BASE["prints"] + PRINTS
FACTS["guides"] = BASE["guides"] + GUIDES
FACTS["dividends"] = BASE["dividends"] + DIVIDENDS
FACTS["theme_readings"] = READINGS
order = ["_doc_2008_2009", "_doc_2010_2013", "_doc_2014_2017", "ticker", "sources", "history_vintages", "prints", "guides", "dividends", "events",
         "company_names", "splits", "theme_readings", "rule_t", "price_basis"]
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
ck = {p: sorted(set(v)) for p, v in CHECKLIST.items() if v}
with open(os.path.join(D, "checklist_gild_2014.json"), "w", encoding="utf-8") as fh:
    json.dump(ck, fh, indent=1, ensure_ascii=False)
print(f"checklist: {sum(len(v) for v in ck.values())} strings in {len(ck)} files")
