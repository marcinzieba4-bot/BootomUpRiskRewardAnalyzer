#!/usr/bin/env python3
"""Extend retro/facts/PG.json with 2014-2017 (filings accepted 2014-01-01 to 2017-12-31), asserting that every earlier fact is
unchanged. Same discipline as gen_pg.py and gen_pg_1013.py: each raw figure is read from its own labelled row (the row text is kept in the
fact and written to the verbatim checklist), every rate, margin and change is computed, and every quote is a sentence read from its own
filing (asserted word for word). Only filings accepted on or before 2017-12-31 are read. The downloads (keep them outside the repo, e.g.
the session scratchpad), beside the ones gen_pg.py and gen_pg_1013.py list:

    python3 retro/tools/edgar.py index 80424 <dir>
    python3 retro/tools/edgar.py fetch 80424 <dir> --from 2007-01-01 --to 2018-01-31 --forms 8-K 8-K/A 10-K 10-K/A 10-Q

    python3 -I retro/generators/pg/gen_pg_1417.py --filings <dir> [--facts-in <2008-2013 sheet>] [--out retro/facts/PG.json]
    python3 -I retro/tools/verbatim.py <dir>/checklist_pg_1417.json

--facts-in is the 2008-2013 sheet gen_pg_1013.py writes (default: retro/facts/PG.json, which must then hold 2008-2013 only). What the
batch reads and decides is in retro/README.md, "PG 2014-2017". In short: five history vintages (the FY2014 and FY2015 10-Ks, the 8-K of
2015-10-26 recasting the FY2015 10-K for the Beauty Brands as a discontinued operation, and the FY2016 and FY2017 10-Ks), each year at the
company's core EPS where a filing on the vintage's basis prints it; five restatements (the Pet Care, Batteries and Beauty Brands
discontinuations, each from the first filing that prints a year on the new basis); sixteen prints (Q2 FY14 to Q1 FY18); the releases' and
guidance 8-Ks' EPS, organic sales and net sales guides (numeric ranges as fields, words as display); four dividend increases.
"""
import argparse
import copy
import datetime as dt
import json
import os
import re
import sys
from zoneinfo import ZoneInfo

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(os.path.dirname(HERE)))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(REPO, "retro"))
import gen_pg as G  # noqa: E402  (the row readers and the checklist)
import retro_tool  # noqa: E402

_ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
_ap.add_argument("--filings", required=True)
_ap.add_argument("--facts-in")
_ap.add_argument("--out")
A = _ap.parse_args()
R = os.path.abspath(A.filings)
ET = ZoneInfo("America/New_York")
START, CUT = "2014-01-01", "2017-12-31"
ROWS = {r[3]: r for r in json.load(open(os.path.join(R, "allrows.json")))}
chart = retro_tool.chart("PG")
off = chart["meta"]["gmtoffset"]
TDAYS = sorted({dt.datetime.fromtimestamp(t + off, dt.timezone.utc).date().isoformat()
                for t, c in zip(chart["timestamp"], chart["indicators"]["quote"][0]["close"]) if c is not None})
old = json.load(open(A.facts_in or os.path.join(REPO, "retro", "facts", "PG.json"), encoding="utf-8"))
assert all(s["published"] <= "2013-12-31" for s in old["sources"].values()), "--facts-in must be the 2008-2013 sheet"
F = lambda acc, pat="*.rows.txt": G.Filing(R, acc, pat)
g1, mg = G.g1, G.mg
NUMW = G.NUMW
PCT = r"(?:[+-]?\d+%|\(\d+\)%|—%|-%)"


def pcts(ln):
    """The percent cells of a row: '5%' 5, '-3%' and '(3)%' -3, '—%' and '-%' 0."""
    out = []
    for c in re.findall(r"\|\s*(" + PCT + r")", ln):
        if c in ("—%", "-%"):
            out.append(0)
        elif c.startswith("("):
            out.append(-int(c[1:-2]))
        else:
            out.append(int(c[:-1]))
    return out


def sent(f, prefix):
    """The sentence of filing f that starts with prefix, up to its closing period (read from the filing, so verbatim)."""
    t = G.norm(f.text)
    i = t.find(prefix)
    assert i >= 0, (f.acc, "sentence not found", prefix)
    m = re.compile(r"\.(?=\s|$)").search(t, i + len(prefix))
    s = t[i:m.end()]
    assert t.count(s) >= 1
    return f.quote(s)


def pub(acc):
    """The date a filing counts from (the acceptance-time rule): EDGAR's UTC time in ET; at or after 16:00, the next trading day."""
    r = ROWS[acc]
    t = dt.datetime.fromisoformat(r[1].replace("Z", "+00:00")).astimezone(ET)
    day = t.date().isoformat()
    if (t.hour, t.minute) >= (16, 0):
        day = min(d for d in TDAYS if d > day)
        when = f"accepted {t:%Y-%m-%d %H:%M} ET, after the close: counts from {day}"
    elif (t.hour, t.minute) < (9, 30):
        when = f"accepted {t:%Y-%m-%d %H:%M} ET, before the open"
    else:
        when = f"accepted {t:%Y-%m-%d %H:%M} ET, during the session"
    assert START <= day <= CUT, (acc, day)
    assert day in TDAYS, (acc, day)
    return day, when


sources, sid = {}, {}


def add_source(key, acc, title, supports):
    n = f"PG{len(old['sources']) + len(sources) + 1}"
    day, when = pub(acc)
    sources[n] = {"published": day, "filed": when, "title": title, "url": G.acc_url(acc), "supports": supports}
    sid[key] = n
    return n


S_PUB = lambda s: (sources.get(s) or old["sources"][s])["published"]

# ── the prints: Q2 FY14 to Q1 FY18 (8-K Item 2.02, Exhibit 99) ──
REL = [  # quarter, fiscal year, quarter number, release accession, period
    ("Q2 FY14", 2014, 2, "0000080424-14-000006", "October - December 2013"),
    ("Q3 FY14", 2014, 3, "0000080424-14-000033", "January - March 2014"),
    ("Q4 FY14", 2014, 4, "0000080424-14-000050", "April - June 2014"),
    ("Q1 FY15", 2015, 1, "0000862335-14-000003", "July - September 2014"),
    ("Q2 FY15", 2015, 2, "0000080424-15-000010", "October - December 2014"),
    ("Q3 FY15", 2015, 3, "0000080424-15-000032", "January - March 2015"),
    ("Q4 FY15", 2015, 4, "0000080424-15-000063", "April - June 2015"),
    ("Q1 FY16", 2016, 1, "0000080424-15-000095", "July - September 2015"),
    ("Q2 FY16", 2016, 2, "0000080424-16-000161", "October - December 2015"),
    ("Q3 FY16", 2016, 3, "0000080424-16-000180", "January - March 2016"),
    ("Q4 FY16", 2016, 4, "0000080424-16-000202", "April - June 2016"),
    ("Q1 FY17", 2017, 1, "0000080424-16-000238", "July - September 2016"),
    ("Q2 FY17", 2017, 2, "0000080424-17-000008", "October - December 2016"),
    ("Q3 FY17", 2017, 3, "0000080424-17-000023", "January - March 2017"),
    ("Q4 FY17", 2017, 4, "0000080424-17-000039", "April - June 2017"),
    ("Q1 FY18", 2018, 1, "0000080424-17-000064", "July - September 2017"),
]
NO_DISC = {"Q2 FY14", "Q3 FY14"}    # no discontinued operation in the quarter or its year-ago column (the Pet Care business is discontinued
#                                     from the April - June 2014 quarter)
NEXT = {1: ("Q2", "late January"), 2: ("Q3", "late April"), 3: ("Q4", "late July or early August"), 4: ("Q1", "late October")}
# the core EPS of the fiscal year in each Q4 release (the ACN rule): (row regex, the year's figure)
Q4_CORE = {"Q4 FY14": (r"^Core EPS \| 1\.05 \| 1\.04 \| 1\.20 \| 1\.21 \| 1\.02 \| 0\.98 \| 0\.95 \| 0\.79 \| 4\.22 \| 4\.02$", 4.22),
           "Q4 FY15": (r"^Core EPS \| \$1\.00 \| \$0\.93 \| \$4\.02 \| \$4\.09$", 4.02),
           "Q4 FY16": (r"^DILUTED NET EARNINGS PER COMMON SHARE FROM CONTINUING OPERATIONS\* \| 3\.49 \| — \| 0\.18 \| — \| — \| 3\.67$", 3.67),
           "Q4 FY17": (r"^DILUTED NET EARNINGS PER COMMON SHARE\* \| 5\.59 \| \(1\.90\) \| 0\.10 \| 0\.13 \| — \| 3\.92$", 3.92)}

prints, relf, relsrc = [], {}, {}
for quarter, fy, q, acc, period in REL:
    rel_day, rel_when = pub(acc)
    f = F(acc, "EX-99*.rows.txt")
    relf[quarter] = f
    src = add_source(("rel", quarter), acc, f"P&G {quarter} results ({period}; 8-K Item 2.02, Exhibit 99)",
                     f"{quarter}: net sales, organic sales growth and organic volume, gross margin, operating income, diluted EPS and shares"
                     + (", the fiscal year and its core EPS" if q == 4 else "") + "; the guidance paragraphs")
    relsrc[quarter] = src
    i_ce = next(i for i, ln in enumerate(f.lines) if "Consolidated Earnings Information" in ln
                and any(re.match(r"^NET SALES \|", x) for x in f.lines[i:i + 5]))
    i0 = next(i for i in range(i_ce, i_ce + 6) if re.match(r"^NET SALES \|", f.lines[i]))
    rows, v = {}, {}
    for k, rx in {"sales": r"^NET SALES \|", "cogs": r"(?i)^COST OF PRODUCTS SOLD \|", "oi": r"^OPERATING INCOME \|",
                  "ebt": r"^EARNINGS (FROM CONTINUING OPERATIONS )?BEFORE INCOME TAXES \| \$?\s?[\d,]{4,}",
                  "tax": r"(?i)^INCOME TAXES( ON CONTINUING OPERATIONS)? \|",
                  "shares": r"(?i)^DILUTED WEIGHTED AVERAGE COMMON SHARES OUTSTANDING \|"}.items():
        rows[k], v[k] = f.row(rx, i0, end=i0 + 40)
    if quarter in NO_DISC:
        rows["eps"], v["eps"] = f.row(r"^DILUTED NET EARNINGS PER COMMON SHARE \|", i0, end=i0 + 40)
        assert not any("DISCONTINUED OPERATIONS" in ln for ln in f.lines[i0:i0 + 30]), quarter
    else:
        j = next(i for i in range(i0, i0 + 40) if re.match(r"^DILUTED NET EARNINGS PER COMMON SHARE\*?:\*?$", f.lines[i]))
        rows["eps"], v["eps"] = f.row(r"(?i)^EARNINGS FROM CONTINUING OPERATIONS \|", j, end=j + 2)
        assert any(re.match(r"(?i)^NET EARNINGS(/\(LOSS\))? FROM DISCONTINUED OPERATIONS \|", ln) for ln in f.lines[i0:i0 + 20]), quarter
    nper = 2 if q == 1 else 4
    for k in v:
        assert len(v[k]) >= nper, (quarter, k, rows[k])
    gm = [v["sales"][i] - v["cogs"][i] for i in range(nper)]
    gm_rows = [ln for ln in f.lines[i0:i0 + 4] if re.match(r"^GROSS PROFIT \|", ln)]
    assert G.nums(gm_rows[0])[:nper] == gm, (quarter, gm_rows[0], gm)
    G.record(f.files, gm_rows[0])
    # organic sales growth: the reconciliation's total (net sales growth, foreign exchange, acquisitions/divestitures, organic sales growth)
    if quarter == "Q4 FY15":   # the release reconciles the fiscal year only; the quarter's organic sales are stated in words ('unchanged': 0)
        org_row = sent(f, "Organic sales were unchanged for the quarter")
        org = 0
    else:
        org_row = next(ln for ln in f.lines if re.match(r"^Total (P&G|Company)( \| " + PCT + r"){4}$", ln))
        G.record(f.files, org_row)
        op = pcts(org_row)
        org = op[3]
        assert op[0] == round(v["sales"][0] / v["sales"][1] * 100 - 100), (quarter, "the reconciliation's net sales growth")
    # organic volume: the net sales change drivers table's 'Volume excluding Acquisitions & Divestitures'
    vrows = [ln for ln in f.lines if re.match(r"^(TOTAL COMPANY|Total Company)( \| " + PCT + r"){7}$", ln)]
    vol_row = vrows[0]
    G.record(f.files, vol_row)
    vp = pcts(vol_row)
    vol, rep = vp[1], vp[-1]
    assert round(v["sales"][0] / v["sales"][1] * 100 - 100) == rep, (quarter, "the table's net sales growth and the statements differ")
    k_ = f.lines.index(vol_row)
    hdr = " ".join(f.lines[k_ - 9: k_])
    assert re.search(r"Volume (excluding|Excluding) Acquisitions & Divestitures", hdr), (quarter, "the volume columns")
    # where the release also prints the summary drivers table (organic volume and organic sales as its last two columns), they agree
    summ = [ln for ln in f.lines if re.match(r"^Total P&G( \| " + PCT + r"){8}$", ln)
            and not any(x.startswith("Fiscal") for x in f.lines[f.lines.index(ln) - 7:f.lines.index(ln)])]
    if summ:
        sp = pcts(summ[0])
        assert (sp[-2], sp[-1]) == (vol, org), (quarter, "the summary drivers table and the reconciliation differ")
    raw = {"sales_m": v["sales"][0], "sales_prior_m": v["sales"][1], "gm_m": gm[0], "gm_prior_m": gm[1],
           "oi_m": v["oi"][0], "oi_prior_m": v["oi"][1], "eps_q": v["eps"][0], "eps_q_prior": v["eps"][1],
           "dil_sh_m": v["shares"][0], "org_pct": org, "vol_pct": vol, "sales_pct_stated": rep}
    nq, nmonth = NEXT[q]
    p = {"quarter": quarter, "fy": fy, "q": q, "published": rel_day, "source": src, "release": rel_day, "period": period,
         "release_time": f"8-K {rel_when}: public before that day's open",
         "raw": raw, "rows": {**rows, "organic": org_row, "volume": vol_row},
         "sales_b": round(raw["sales_m"] / 1000, 3), "sales_pct": g1(raw["sales_prior_m"], raw["sales_m"]),
         "org_pct": float(org), "vol_pct": float(vol),
         "gm": mg(raw["gm_m"], raw["sales_m"]),
         "gm_bp": round((mg(raw["gm_m"], raw["sales_m"]) - mg(raw["gm_prior_m"], raw["sales_prior_m"])) * 100, 1),
         "opm": mg(raw["oi_m"], raw["sales_m"]),
         "opm_bp": round((mg(raw["oi_m"], raw["sales_m"]) - mg(raw["oi_prior_m"], raw["sales_prior_m"])) * 100, 1),
         "eps_q": raw["eps_q"], "eps_q_prior": raw["eps_q_prior"], "diluted_shares_m": raw["dil_sh_m"],
         "next_print": f"{nq} FY{(fy + (1 if q == 4 else 0)) % 100:02d} print ({nmonth})"}
    disc = "" if quarter in NO_DISC else "; continuing operations, the year-ago quarter as the release restates it"
    p["sales_note"] = f"net sales ${raw['sales_m']:,.0f}M vs ${raw['sales_prior_m']:,.0f}M a year earlier ({rep:+d}% as reported, the " \
                      f"release's table){disc}"
    p["org_note"] = f"organic sales {org:+d}% and organic volume {vol:+d}% (the release's reconciliation and the net sales change drivers table)"
    p["margin_note"] = (f"gross margin {p['gm']:.2f}% ({p['gm_bp']:+.0f}bp), operating income ${raw['oi_m']:,.0f}M, a {p['opm']:.2f}% "
                        f"operating margin ({p['opm_bp']:+.0f}bp; GAAP, as the statement prints it)")
    p["eps_note"] = f"diluted ${raw['eps_q']:.2f} vs ${raw['eps_q_prior']:.2f}" + ("" if quarter in NO_DISC else " from continuing operations")
    if q == 4:
        crx, core = Q4_CORE[quarter]
        core_row = f.row(crx)[0]
        assert f"{core:.2f}" in core_row
        yr = {k: v[k][2] for k in ("sales", "cogs", "oi", "ebt", "tax", "eps", "shares")}
        p["fy_actual"] = {
            "fy": fy, "fy_label": f"FY{fy % 100:02d}", "eps": core, "eps_gaap": yr["eps"],
            "revenue_usd_b": round(yr["sales"] / 1000, 3), "diluted_shares_m": yr["shares"], "margin": mg(yr["oi"], yr["sales"]),
            "margin_note": f"FY{fy % 100:02d} operating income ${yr['oi']:,.0f}M / net sales ${yr['sales']:,.0f}M ({quarter} release)",
            "pretax_margin": mg(yr["ebt"], yr["sales"]),
            "pretax_note": f"FY{fy % 100:02d} earnings before income taxes ${yr['ebt']:,.0f}M / net sales ${yr['sales']:,.0f}M ({quarter} release)",
            "gross_margin": mg(yr["sales"] - yr["cogs"], yr["sales"]), "tax_rate": round(yr["tax"] / yr["ebt"], 4),
            "tax_note": f"FY{fy % 100:02d} income taxes ${yr['tax']:,.0f}M / earnings before income taxes ${yr['ebt']:,.0f}M ({quarter} release)",
            "sales_growth": g1(v["sales"][3], yr["sales"]),
            "note": (f"the {quarter} release's fiscal year: core EPS ${core:.2f} (the company's figure, the ACN rule; diluted EPS from "
                     f"continuing operations ${yr['eps']:.2f}), net sales ${yr['sales']:,.0f}M, {yr['shares']:,.1f}M diluted shares (the 10-K "
                     f"replaces them)"),
            "core_rows": [core_row]}
    prints.append(p)

# ── restatements: a filing after a vintage that first prints a year on a later basis (a business discontinued), until a 10-K ──
restatements = []
CORE_EARLY = {}     # basis -> {year: (core EPS, source, row, published)} printed by restatement filings (used by the vintages, too)
q3f14 = relf["Q3 FY14"]
r = q3f14.row(r"^FY'13 Core EPS Excluding Pet \| \$1\.05 \| \$1\.21 \| \$0\.98 \| \$0\.79 \| \$4\.02$")[0]
restatements.append({"published": S_PUB(relsrc["Q3 FY14"]), "source": relsrc["Q3 FY14"], "eps": {"2013": 4.02}, "rows": [r],
                     "why": ("FY13 core EPS $4.02 without the Pet Care business, as the Q3 FY14 release first prints it (its table of the "
                             "expected impact of reporting Pet Care as discontinued operations from the April - June 2014 quarter); net "
                             "sales unchanged, no filing restating the year's sales by that date"),
                     "note": sent(q3f14, "Historical quarterly and fiscal year results will be restated on the same basis.")})
CORE_EARLY.setdefault("pet", {})[2013] = (4.02, relsrc["Q3 FY14"], r, S_PUB(relsrc["Q3 FY14"]))
f0611 = F("0000080424-14-000040", "8-K__*.rows.txt")
s0611 = add_source(("8-K", "2014-06-11"), "0000080424-14-000040",
                   "P&G 8-K: revised segment and earnings information for the Pet Care business as a discontinued operation (Item 7.01)",
                   "FY2013 net sales without the Pet Care business")
i13 = max(i for i, ln in enumerate(f0611.lines) if ln == "Twelve Months Ended June 30, 2013")
rs = f0611.row(r"^NET SALES \| 84,167 \| 82,581$", i13)[0]
restatements.append({"published": S_PUB(s0611), "source": s0611, "eps": {}, "revenue_usd_b": {"2013": 82.581}, "rows": [rs],
                     "why": ("FY13 net sales $82,581M without the Pet Care business, as the 8-K of 2014-06-11 first prints them (its "
                             "statement of earnings for the twelve months ended June 30, 2013, previously reported beside revised); it prints "
                             "no core EPS"),
                     "note": "the 8-K's 'Previously reported | Revised' columns"})
f1222 = F("0000080424-14-000089", "8-K__*.rows.txt")
s1222 = add_source(("8-K", "2014-12-22"), "0000080424-14-000089",
                   "P&G 8-K: revised earnings information for the Batteries business as a discontinued operation (Item 7.01)",
                   "FY2014 core EPS and net sales without the Batteries business")
r_c = f1222.row(r"^CORE EPS \| 1\.01 \| 1\.15 \| 1\.00 \| 0\.93 \| 4\.09 \| 1\.04$")[0]
i14 = f1222.index("Twelve Months Ended June 30, 2014", f1222.index("Twelve Months Ended June 30, 2014") + 1)
r_s = f1222.row(r"^NET SALES \| 83,062 \| 80,510$", i14)[0]
restatements.append({"published": S_PUB(s1222), "source": s1222, "eps": {"2014": 4.09}, "revenue_usd_b": {"2014": 80.51},
                     "rows": [r_c, r_s],
                     "why": ("FY14 core EPS $4.09 and net sales $80,510M without the Batteries business, as the 8-K of 2014-12-22 first "
                             "prints them (the Batteries business discontinued from the October - December 2014 quarter)"),
                     "note": "the 8-K's supplemental core EPS table and its twelve months ended June 30, 2014, previously reported beside revised"})
CORE_EARLY.setdefault("batteries", {})[2014] = (4.09, s1222, r_c, S_PUB(s1222))
q2f15 = relf["Q2 FY15"]
i_fy = next(i for i, ln in enumerate(q2f15.lines) if re.match(r"^NET SALES \| 80,510 \| 80,116 \|", ln))
r_s2 = q2f15.row(r"^NET SALES \| 80,510 \| 80,116 \|", i_fy)[0]
r_c2 = q2f15.row(r"^DILUTED NET EPS FROM CONTINUING OPERATIONS\*\* \| 3\.86 \| 3\.71 \| 4% \| 4\.09 \| 3\.89 \| 5%$", i_fy)[0]
restatements.append({"published": S_PUB(relsrc["Q2 FY15"]), "source": relsrc["Q2 FY15"], "eps": {"2013": 3.89},
                     "revenue_usd_b": {"2013": 80.116}, "rows": [r_s2, r_c2],
                     "why": ("FY13 core EPS $3.89 and net sales $80,116M without the Pet Care and Batteries businesses, as the Q2 FY15 "
                             "release first prints them (its selected financial information restated for the Batteries discontinued "
                             "operations)"),
                     "note": "the release's fiscal-year table, restated for Batteries discontinued operations"})
CORE_EARLY["batteries"][2013] = (3.89, relsrc["Q2 FY15"], r_c2, S_PUB(relsrc["Q2 FY15"]))
f0908 = F("0000080424-15-000074", "8-K__*.rows.txt")
s0908 = add_source(("8-K", "2015-09-08"), "0000080424-15-000074",
                   "P&G 8-K: selected financial information revised for the Beauty Brands as discontinued operations (Item 7.01)",
                   "FY2015 and FY2014 core EPS and net sales without the Beauty Brands")
j15 = f0908.index("Fiscal Year Ended June 30, 2015", f0908.index("Core EPS and Currency-neutral Core EPS"))
r15s = f0908.row(r"^NET SALES \| 70,749 \|", j15)[0]
r15c = f0908.row(r"^DILUTED NET EARNINGS PER COMMON SHARE FROM CONTINUING OPERATIONS\*\* \| 2\.84 \| .* \| 3\.76$", j15)[0]
j14 = f0908.index("Fiscal Year Ended June 30, 2014", j15)
r14s = f0908.row(r"^NET SALES \| 74,401 \|", j14)[0]
r14c = f0908.row(r"^DILUTED NET EARNINGS PER COMMON SHARE FROM CONTINUING OPERATIONS\*\* \| 3\.63 \| .* \| 3\.85$", j14)[0]
restatements.append({"published": S_PUB(s0908), "source": s0908, "eps": {"2015": 3.76, "2014": 3.85},
                     "revenue_usd_b": {"2015": 70.749, "2014": 74.401}, "rows": [r15s, r15c, r14s, r14c],
                     "why": ("FY15 core EPS $3.76 and net sales $70,749M, FY14 $3.85 and $74,401M, without the Beauty Brands to be divested "
                             "to Coty, as the 8-K of 2015-09-08 first prints them (discontinued operations from fiscal year 2015-2016)"),
                     "note": "the 8-K's non-GAAP reconciliation, revised for the Beauty discontinued operations"})
CORE_EARLY.setdefault("beauty", {}).update({2015: (3.76, s0908, r15c, S_PUB(s0908)), 2014: (3.85, s0908, r14c, S_PUB(s0908))})

# ── history vintages: the FY2014 and FY2015 10-Ks, the recast 8-K of 2015-10-26 and the FY2016 and FY2017 10-Ks ──
VINT = [  # key, accession, document pattern (summary, statements), fiscal year, basis, title
    ("10-K 2014", "0000080424-14-000057", "10-K__*.rows.txt", 2014, "pet", "P&G FY2014 10-K"),
    ("10-K 2015", "0000080424-15-000070", "10-K__*.rows.txt", 2015, "batteries", "P&G FY2015 10-K"),
    ("8-K 2015-10-26", "0000080424-15-000101", "EX-99*.rows.txt", 2015, "beauty",
     "P&G 8-K: the FY2015 10-K's selected financial data, MD&A and financial statements revised for the Beauty Brands as discontinued "
     "operations (Item 8.01)"),
    ("10-K 2016", "0000080424-16-000212", "10-K__*.rows.txt", 2016, "beauty", "P&G FY2016 10-K"),
    ("10-K 2017", "0000080424-17-000047", "10-K__*.rows.txt", 2017, "beauty", "P&G FY2017 10-K"),
]
CORE_TABLE = {  # key: (row regex, {year: figure}) the vintage's own core EPS rows (one table, or one reconciliation per year)
    "10-K 2014": ([r"^CORE EPS \| 4\.22 \| 4\.02 \| 3\.79$"], {2014: 4.22, 2013: 4.02, 2012: 3.79}),
    "10-K 2015": ([r"^CORE EPS \| \$4\.02 \| \$4\.09 \| \$3\.89$"], {2015: 4.02, 2014: 4.09, 2013: 3.89}),
    "8-K 2015-10-26": ([r"^CORE EPS \| \$3\.76 \| \$3\.85 \| \$3\.65$"], {2015: 3.76, 2014: 3.85, 2013: 3.65}),
    "10-K 2016": ([r"^CORE EPS \| \$3\.67 \| \$3\.76 \| \$3\.85$"], {2016: 3.67, 2015: 3.76, 2014: 3.85}),
    "10-K 2017": ([r"^DILUTED NET EARNINGS PER COMMON SHARE\* \| 5\.59 \| \(1\.90\) \| 0\.10 \| 0\.13 \| — \| 3\.92$",
                   r"^DILUTED NET EARNINGS PER COMMON SHARE\* \| 3\.69 \| \(0\.20\) \| 0\.18 \| — \| — \| 3\.67$",
                   r"^DILUTED NET EARNINGS PER COMMON SHARE\* \| 2\.44 \| 0\.40 \| 0\.17 \| 0\.04 \| 0\.71 \| 0\.01 \| \(0\.01\) \| 3\.76$"],
                  {2017: 3.92, 2016: 3.67, 2015: 3.76}),
}
GAAP_ROW = {"10-K 2014": r"^Diluted net earnings per share - continuing operations \| 3\.98 \| 3\.83 \| 3\.06$",
            "10-K 2015": r"^Diluted net earnings per share - continuing operations \| \$3\.06 \| \$3\.86 \| \$3\.71$",
            "8-K 2015-10-26": r"^Diluted net earnings per share - continuing operations \| \$2\.84 \| \$3\.63 \| \$3\.50$",
            "10-K 2016": r"^Diluted net earnings per share - continuing operations \| \$3\.49 \| \$2\.84 \| \$3\.63$",
            "10-K 2017": None}
BUSINESS = {
    "10-K 2014": ("consumer products: Beauty, Grooming, Health Care, Fabric Care and Home Care, Baby, Feminine and Family Care (the Snacks "
                  "business sold in May 2012, the Pet Care business discontinued in fiscal 2014)"),
    "10-K 2015": ("consumer products: Beauty, Hair and Personal Care, Grooming, Health Care, Fabric Care and Home Care, Baby, Feminine and "
                  "Family Care (the Pet Care business divested, the Batteries business discontinued in fiscal 2015)"),
    "8-K 2015-10-26": ("consumer products: Beauty, Hair and Personal Care, Grooming, Health Care, Fabric Care and Home Care, Baby, Feminine "
                       "and Family Care (the Batteries business discontinued in fiscal 2015, the Beauty Brands to be divested to Coty "
                       "discontinued)"),
    "10-K 2016": ("consumer products: Beauty, Grooming, Health Care, Fabric & Home Care, Baby, Feminine & Family Care (the Batteries "
                  "business divested in fiscal 2016, the Beauty Brands to be divested to Coty discontinued)"),
    "10-K 2017": ("consumer products: Beauty, Grooming, Health Care, Fabric & Home Care, Baby, Feminine & Family Care (the Batteries "
                  "business divested in fiscal 2016, the Beauty Brands divested to Coty in October 2016)"),
}
SEAM = {
    "10-K 2014": ("FY2009-FY2014 from the 10-K's six-year financial summary (continuing operations, the Pet Care business discontinued), "
                  "FY2005-FY2008 carried from the earlier vintages (the Pet Care business in, and the Snacks business in FY2005-FY2006: "
                  "seams)"),
    "10-K 2015": ("FY2010-FY2015 from the 10-K's six-year financial summary (continuing operations, the Pet Care and Batteries businesses "
                  "discontinued), FY2006-FY2009 carried from the earlier vintages (the Batteries business in: a seam)"),
    "8-K 2015-10-26": ("FY2010-FY2015 from the 8-K's revised six-year financial summary (continuing operations, the Pet Care, Batteries and "
                       "Beauty Brands businesses discontinued), FY2006-FY2009 carried from the earlier vintages (the Batteries and Beauty "
                       "Brands businesses in: a seam)"),
    "10-K 2016": ("FY2011-FY2016 from the 10-K's six-year financial summary (continuing operations, the Batteries and Beauty Brands businesses "
                  "discontinued), FY2007-FY2010 carried from the earlier vintages (the Beauty Brands business in, and the Batteries business "
                  "in FY2007-FY2009: seams)"),
    "10-K 2017": ("FY2012-FY2017 from the 10-K's six-year financial summary (continuing operations), FY2008-FY2011 carried from the earlier "
                  "vintages (the Beauty Brands business in, and the Batteries business in FY2008-FY2009: seams)"),
}


def summary(f, fy):
    """The six-year financial summary: {label: {year: value}} and its rows."""
    i0 = f.index("Financial Summary (Unaudited)")
    hdr = f.lines[i0 + 1]
    years = [int(x) for x in re.findall(r"\| (\d{4})", hdr)]
    assert years == list(range(fy, fy - 6, -1)), (fy, hdr)
    G.record(f.files, hdr)
    out, rws = {}, [hdr]
    for k, rx in {"sales": r"(?i)^Net sales \|", "gm": r"(?i)^Gross (margin|profit) \|", "oi": r"(?i)^Operating income \|",
                  "ni": r"(?i)^Net earnings from continuing operations \|"}.items():
        ln, v = f.row(rx, i0, end=i0 + 8)
        assert len(v) == 6, (fy, k, ln)
        out[k] = dict(zip(years, v))
        rws.append(ln)
    j = next(i for i in range(i0, i0 + 20) if re.match(r"(?i)^Diluted net earnings per common share( \(1\))?:", f.lines[i]))
    ln, v = f.row(r"(?i)^Earnings from continuing operations \|", j, end=j + 2)
    out["eps"] = dict(zip(years, v))
    rws.append(ln)
    return out, rws


def groups(f, fy):
    i = next(i for i, ln in enumerate(f.lines) if ln.startswith("Global Segment Results | Net Sales"))
    out, rws = [], []
    for k, ln in enumerate(f.lines[i:i + 40], i):
        m = re.match(r"^([A-Z][A-Z ,&]+?)\s?(\(1\))? \| %d \| ([\d,]+) \|" % fy, ln)
        if m and not m.group(1).startswith(("CORPORATE", "TOTAL")):
            nxt = f.lines[k + 1]
            assert nxt.startswith(f"{fy - 1} | "), (fy, nxt)
            cur, pri = G.nums(ln)[1], G.nums(nxt)[0]
            G.record(f.files, ln)
            G.record(f.files, nxt)
            out.append([m.group(1).title().replace(" And ", " and "), round(cur / 1000, 3), g1(pri, cur)])
            rws += [ln, nxt]
    assert out, fy
    return out, rws


# what each vintage's 10-K says for the registry themes that become live on these dates (CLOUD from 2012-10-30, ECOMMERCE from
# 2015-01-01, STREAMING from 2015-08-04, ENERGY_TRANSITION from 2015-12-12); the builder prints only the themes live on each date
ECOM = {"10-K 2014": "We sell most of our products via retail customers, which consist of mass merchandisers, grocery stores, membership "
                     "club stores, drug stores, department stores, salons, distributors, e-commerce and high-frequency stores.",
        "10-K 2015": "We sell most of our products via retail customers, which include mass merchandisers, grocery stores, membership club "
                     "stores, drug stores, department stores, salons, distributors, e-commerce and high-frequency stores.",
        "10-K 2016": "Failure to successfully respond to competitive factors and effectively compete in growing sales channels and business "
                     "models, particularly e-commerce, could negatively impact our results.",
        "10-K 2017": "Failure to successfully respond to competitive factors and effectively compete in growing sales channels and business "
                     "models, particularly e-commerce, could negatively impact our results."}
OILQ = ("We have significant exposures to certain commodities, in particular certain oil-derived materials like resins, and volatility in "
        "the market price of these commodity input materials has a direct impact on our costs.")


def theme_reads(key, body, docs):
    t = (body.text + " ".join(d.text for d in docs)).lower()
    for w in ("cloud", "streaming", "climate", "greenhouse", "cyclical"):
        assert w not in t, (key, w)
    k10 = key if key.startswith("10-K") else "10-K 2015"
    name = f"the FY{k10[-4:]} 10-K" + ("" if key.startswith("10-K") else " (the recast 8-K has no Item 1A)")
    ecq = body.quote(ECOM[k10])
    out = {"CLOUD": f"out of scope: {name} contains no 'cloud' (asserted); P&G's own filings give no reading that the theme covers a "
                    "consumer products company",
           "ECOMMERCE": (f"out of scope: P&G is a manufacturer that sells through retailers, e-commerce among them, not a physical retailer, "
                         f"mall, grocer or distributor; {name}: '{ecq}'"),
           "STREAMING": f"out of scope: no pay-TV or media business, and {name} contains no 'streaming' (asserted)",
           "ENERGY_TRANSITION": f"out of scope: P&G holds no oil, gas or coal reserves and no refining; {name} contains no 'climate' or "
                                "'greenhouse' (asserted)"}
    if OILQ in G.norm(body.text):
        out["ENERGY_TRANSITION"] += f", and names oil only as an input it buys: '{body.quote(OILQ)}'"
    return out


vintages = []
prev = old["history_vintages"][-1]
assert prev["fy_label"] == "FY13"
core_pub = {b: dict(v) for b, v in CORE_EARLY.items()}
for key, acc, pat, fy, basis, title in VINT:
    f = F(acc, pat)
    day, _ = pub(acc)
    s = add_source(("vint", key), acc, title, "the six-year financial summary, the statements of earnings and cash flows, the EPS note "
                   "and the core EPS reconciliation; history vintage")
    sm, srows = summary(f, fy)
    crows = []
    rxs, cyrs = CORE_TABLE[key]
    for rx in rxs:
        crows.append(f.row(rx)[0])
    for y, c in cyrs.items():
        assert any(f"{c:.2f}" in ln for ln in crows), (key, y)
        core_pub.setdefault(basis, {})[y] = (c, s, crows[0] if len(crows) == 1 else next(ln for ln in crows if f"{c:.2f}" in ln), day)
    if GAAP_ROW[key]:
        grow = f.row(GAAP_ROW[key])[0]
        for y, gv in zip(range(fy, fy - 3, -1), G.nums(grow)):
            assert sm["eps"][y] == gv, (key, y, "the core table's GAAP row and the summary differ")
    yrs = list(range(fy - 9, fy + 1))
    in_sum = [y for y in yrs if y in sm["sales"]]
    carried = [y for y in yrs if y not in sm["sales"]]
    eps_g = {str(y): sm["eps"][y] for y in in_sum}
    rev = {str(y): round(sm["sales"][y] / 1000, 3) for y in in_sum}
    opm = {str(y): mg(sm["oi"][y], sm["sales"][y]) for y in in_sum}
    esrc = {str(y): s for y in in_sum}
    rsrc = {str(y): s for y in in_sum}
    eps_n = dict(eps_g)
    for y in carried:      # the earlier years from the latest earlier vintage that reports them (its own reading, as published)
        assert str(y) in prev["eps_normalized"], (key, y)
        eps_g[str(y)], eps_n[str(y)] = prev["eps_gaap"][str(y)], prev["eps_normalized"][str(y)]
        rev[str(y)], opm[str(y)] = prev["revenue_usd_b"][str(y)], prev["op_margins"][str(y)]
        esrc[str(y)], rsrc[str(y)] = prev["eps_sources"][str(y)], prev["revenue_sources"][str(y)]
    core_used, core_rows = [], []
    for y in in_sum:       # the company's core EPS where a filing on the vintage's basis public by its date prints it (the ACN rule)
        c = core_pub[basis].get(y)
        if c and c[3] <= day:
            eps_n[str(y)], esrc[str(y)] = c[0], c[1]
            core_used.append(f"FY{y % 100:02d} ${c[0]:.2f} (GAAP ${sm['eps'][y]:.2f})")
            if c[2] not in core_rows:
                core_rows.append(c[2])
    gap = max(abs(eps_n[str(y)] - eps_g[str(y)]) / eps_g[str(y)] for y in in_sum)
    assert gap < 0.5, (key, gap)       # no year near the AAPL FY2002 test or its mirror
    # diluted shares: each year from the latest EPS note that reports it (three years each), the earlier years carried
    shl, shv = f.row(r"(?i)^DILUTED WEIGHTED AVERAGE COMMON SHARES OUTSTANDING \|")
    if len(shv) == 9:     # from FY2015 the EPS note prints continuing, discontinued and net columns for each year
        assert shv[0] == shv[1] == shv[2] and shv[3] == shv[4] == shv[5] and shv[6] == shv[7] == shv[8], (key, shl)
        shv = [shv[0], shv[3], shv[6]]
    sh = {str(y): prev["diluted_shares_m"][str(y)] for y in yrs if str(y) in prev["diluted_shares_m"]}
    ssrc = {str(y): prev["shares_sources"][str(y)] for y in sh}
    for y, n in zip(range(fy, fy - 3, -1), shv):
        if str(y) in sh:
            assert sh[str(y)] == n, (key, y, "a share count changed")
        sh[str(y)], ssrc[str(y)] = n, s
    assert sorted(sh) == [str(y) for y in yrs], (key, sorted(sh))
    st = {}
    i = max(i for i, ln in enumerate(f.lines) if re.match(r"^NET SALES \| [\d,]+ \| [\d,]+ \| [\d,]+$", ln))
    for k, rx in {"sales": r"^NET SALES \|", "oi": r"^OPERATING INCOME \|", "cogs": r"^Cost of products sold \|",
                  "ebt": r"^EARNINGS FROM CONTINUING OPERATIONS BEFORE INCOME TAXES \|",
                  "tax": r"^Income taxes on continuing operations \|"}.items():
        st[k] = f.row(rx, i, end=i + 12)
    sv, ov_, ev, xv, cg = st["sales"][1], st["oi"][1], st["ebt"][1], st["tax"][1], st["cogs"][1]
    assert sv[0] == sm["sales"][fy] and ov_[0] == sm["oi"][fy], key
    ol, ov = f.row(r"^TOTAL OPERATING ACTIVITIES \|")
    ic = f.index(ol)
    cl, cv = f.row(r"^Capital expenditures \|", ic, end=ic + 4)
    tl, tv = f.row(r"^Treasury stock purchases \| \([\d,]+\) \| \([\d,]+\) \| \([\d,]+\)$", ic, end=ic + 20)
    gr, grows = groups(f, fy)
    body = F("0000080424-15-000070", "10-K__*.rows.txt") if key == "8-K 2015-10-26" else F(acc, "10-K__*.rows.txt")
    w1 = ("We are a consumer products company and rely on continued global demand for our brands and products." if fy == 2014 else
          "We are a consumer products company that relies on continued global demand for our brands and products.")
    why1 = body.quote(w1)
    why2 = body.quote("The consumer products industry is highly competitive.")
    wsrc = f"the FY{fy} 10-K" if key != "8-K 2015-10-26" else "the FY2015 10-K's Item 1A (the recast 8-K has none)"
    tr = theme_reads(key, body, [f])
    ccrow = core_pub[basis]
    vint = {
        "published": day, "sources": [s], "company": "The Procter & Gamble Company", "exchange": "NYSE", "symbol": "PG",
        "business_line": BUSINESS[key], "fy_label": f"FY{fy % 100:02d}", "fiscal_year_ends": {str(y): f"{y}-06-30" for y in yrs},
        "eps_normalized": eps_n, "eps_gaap": eps_g, "eps_sources": esrc, "eps_excluded": {},
        "revenue_usd_b": rev, "revenue_sources": rsrc, "diluted_shares_m": sh, "shares_sources": ssrc,
        "pe_window_start": "1997-07-01", "op_margins": opm,
        "prev_fy_op_margin": mg(ov_[0], sv[0]),
        "prev_fy_op_margin_note": f"FY{fy % 100:02d} operating income ${ov_[0]:,.0f}M / net sales ${sv[0]:,.0f}M ({title.split(' (')[0].replace('P&G ', '').split(':')[0]})",
        "check_pretax_margin": mg(ev[0], sv[0]),
        "check_pretax_note": f"FY{fy % 100:02d} earnings from continuing operations before income taxes ${ev[0]:,.0f}M / net sales ${sv[0]:,.0f}M",
        "tax_rate": round(xv[0] / ev[0], 4),
        "tax_note": f"FY{fy % 100:02d} income taxes on continuing operations ${xv[0]:,.0f}M / earnings before income taxes ${ev[0]:,.0f}M",
        "prev_fy_sales_growth": g1(sv[1], sv[0]), "gross_margin": mg(sv[0] - cg[0], sv[0]),
        "normalization": ("diluted EPS from continuing operations, " + SEAM[key] + "; at the company's core EPS where a filing on the "
                          "vintage's basis public by its date prints it (the ACN rule): " + (", ".join(core_used) if core_used else "none")
                          + "; the other years at diluted EPS from continuing operations (no core figure on that basis); no year meets "
                          f"the AAPL FY2002 test or its mirror (core and GAAP differ by at most {gap * 100:.0f}% of GAAP EPS in the "
                          "summary's years; the earlier years as the earlier vintages read them)"),
        "shares_note": ("diluted weighted average common shares, millions (each year from the latest EPS note that reports it; the counts "
                        "of filings before the 2004 two-for-one split doubled)"),
        "margin_signal_name": "Operating margin change", "kind": "DURABLE", "kind_text": "A branded consumer products company",
        "why": (f"'{why1}' '{why2}' ({wsrc}; no filing of the vintage calls the business cyclical, so DURABLE, label only)"),
        "groups": gr, "groups_basis": f"FY{fy % 100:02d} segment net sales (the segment results note)", "group_rows": grows,
        "fcf_b": round((ov[0] + cv[0]) / 1000, 2), "fcf_label": f"FY{fy % 100:02d}",
        "fcf_note": f"total operating activities ${ov[0]:,.0f}M less capital expenditures ${-cv[0]:,.0f}M (the statement of cash flows)",
        "cash_return_text": f"treasury purchases ${-tv[0]:,.0f}M in FY{fy % 100:02d} (the statement of cash flows)",
        "rows": {"summary": srows, "core": core_rows,
                 "sales": st["sales"][0], "oi": st["oi"][0], "ebt": st["ebt"][0], "tax": st["tax"][0], "cogs": st["cogs"][0],
                 "cfo": ol, "capex": cl, "buyback": tl, "shares": shl},
        "theme_reads": tr,
    }
    for k_ in ("eps_normalized", "eps_gaap", "eps_sources", "revenue_usd_b", "revenue_sources", "op_margins", "diluted_shares_m",
               "shares_sources"):
        vint[k_] = dict(sorted(vint[k_].items()))
    vintages.append(vint)
    prev = vint

# the Q4 prints' core EPS must be the year's figure the next 10-K prints (asserted)
BASIS_Q4 = {2014: "pet", 2015: "batteries", 2016: "beauty", 2017: "beauty"}
for p in prints:
    if p["q"] == 4:
        assert core_pub[BASIS_Q4[p["fy"]]][p["fy"]][0] == p["fy_actual"]["eps"], p["quarter"]

# ── guides ──
guides = []
E8 = {}
for key, acc, pat, title, sup in [
        ("2014-02-11", "0000080424-14-000016", "EX-99*.rows.txt",
         "P&G 8-K: fiscal 2014 earnings projections updated for currency exchange rate movements (Item 7.01)",
         "FY2014 core and diluted EPS growth, organic and net sales growth guidance"),
        ("2014-11-13", "0000080424-14-000082", "EX-99*.rows.txt",
         "P&G 8-K: 2014 analyst meeting, the Duracell agreement and the fiscal 2015 outlook (Item 7.01)",
         "FY2015 diluted EPS growth guidance; core EPS and organic sales outlook in words"),
        ("2015-02-19", "0000080424-15-000019", "EX-99*.rows.txt", "P&G 8-K: CAGNY conference slides (Item 7.01)",
         "FY2015 net sales growth guidance; core EPS and organic sales outlook in words")]:
    s_ = add_source(("8-K", key), acc, title, sup)
    E8[key] = (S_PUB(s_), s_, f"8-K of {key}", F(acc, pat))


def G_(kind, src_q, fy, quote, **kw):
    if isinstance(src_q, str):
        p = [x for x in prints if x["quarter"] == src_q][0]
        pb, src, doc, f = p["release"], relsrc[src_q], f"{src_q} release", relf[src_q]
    else:
        pb, src, doc, f = src_q
    g = {"kind": kind, "fy": fy, "published": pb, "source": src, "doc": doc, "quote": sent(f, quote), **kw}
    guides.append(g)
    return g


def fil(src_q):
    return relf[src_q] if isinstance(src_q, str) else src_q[3]


def gw(n):
    return NUMW.get(abs(n), str(abs(n)))


def core_growth(src_q, fy, quote, lo, hi, base, base_note, gaap=None, gbase=None, gaap_quote=None):
    """A core EPS growth range converted on the base the filing names (the UPS 'eps_growth' rule), with the diluted range beside it."""
    kw = dict(eps_guide=[round(base * (1 + lo / 100), 4), round(base * (1 + hi / 100), 4)], basis="core", eps_growth=[lo, hi],
              growth_base=base)
    if gaap:
        kw.update(gaap_growth=gaap, gaap_base=gbase,
                  gaap_guide=[round(gbase * (1 + gaap[0] / 100), 4), round(gbase * (1 + gaap[1] / 100), 4)])
        kw["growth_note"] = f"{base_note} and diluted EPS ${gbase:.2f}"
    else:
        kw["growth_note"] = base_note
    g = G_("eps", src_q, fy, quote, **kw)
    if gaap_quote:
        g["gaap_quote"] = sent(fil(src_q), gaap_quote)
    return g


def gaap_growth(src_q, fy, quote, lo, hi, base, base_note, words=None):
    """A diluted (all-in GAAP) EPS growth range, the only numeric EPS figure in its filing: converted on the base it names, as published
    (the 2008 rule: else the range as published, one-offs and discontinued operations in), the core outlook's words beside it."""
    kw = dict(eps_guide=[round(base * (1 + lo / 100), 4), round(base * (1 + hi / 100), 4)], basis="GAAP", eps_growth=[lo, hi],
              growth_base=base, growth_note=base_note)
    if words:
        kw["note"] = sent(fil(src_q), words)
    return G_("eps", src_q, fy, quote, **kw)


WHY_W = "words, no numeric range: no field (the ACN words rule)"
# fiscal 2014: core EPS growth on FY13's core EPS (the UPS 'eps_growth' rule), the diluted range beside it
core_growth("Q2 FY14", 2014, "Core earnings per share are expected to grow five percent to seven percent for the fiscal year", 5, 7, 4.05,
            "FY13 core EPS $4.05 (the Q4 FY13 release)", [7, 9], 3.86)
G_("fy_org", "Q2 FY14", 2014, "The Company continues to expect organic sales growth of three percent to four percent.", org_pct=[3, 4])
G_("fy_sales", "Q2 FY14", 2014, "All-in sales growth is estimated in the range of one percent to two percent", sales_pct=[1, 2])
core_growth(E8["2014-02-11"], 2014, "P&G adjusted its guidance range for core earnings per share growth to three percent to five percent", 3, 5,
            4.05, "FY13 core EPS $4.05 (the Q4 FY13 release)", [2, 5], 3.86,
            "On an all-in GAAP basis, diluted earnings per share are now expected to increase two percent to five percent")
G_("fy_org", E8["2014-02-11"], 2014, "P&G confirmed its outlook for organic sales growth of three to four percent for fiscal year 2014.",
   org_pct=[3, 4])
G_("fy_sales", E8["2014-02-11"], 2014, "The Company now expects foreign exchange to reduce sales growth by two percent to three percent",
   sales_pct=[0, 2])
core_growth("Q3 FY14", 2014, "Core earnings per share are expected to grow three percent to five percent for the fiscal year", 3, 5, 4.02,
            "FY13 core EPS excluding Pet Care $4.02 (the release's table)", [1, 4], 3.86)
G_("fy_org", "Q3 FY14", 2014, "The Company continues to expect organic sales growth of three percent to four percent.", org_pct=[3, 4])
G_("fy_sales", "Q3 FY14", 2014, "All-in sales growth is expected to be approximately one percent", sales_pct=[1, 1])
# fiscal 2015: core EPS and organic sales in words; the diluted EPS ranges are the numbers
G_("eps_words", "Q4 FY14", 2015, "Core earnings per share are forecast to grow in the range of mid-single digits for the fiscal year.",
   why=WHY_W + "; the all-in diluted EPS outlook is words too")
G_("fy_org_words", "Q4 FY14", 2015, "P&G expects organic sales growth in the low-to-mid single digit range in fiscal year 2015.", why=WHY_W)
gaap_growth("Q1 FY15", 2015, "All-in GAAP diluted net earnings per share are now expected to be down two percent to down five percent", -5,
            -2, 4.01, "FY14 diluted EPS $4.01 (the Q4 FY14 release)",
            "P&G maintained its outlook for core earnings per share growth in the range of mid-single digits.")
G_("fy_org_words", "Q1 FY15", 2015, "The Company continues to expect organic sales growth in the low-to-mid single digit range.", why=WHY_W)
gaap_growth(E8["2014-11-13"], 2015, "All-in GAAP diluted net earnings per share are now expected to be down 12% percent to down 15%", -15, -12,
            4.01, "FY14 diluted EPS $4.01 (the 8-K's reconciliation)",
            "P&G maintained its core earnings per share growth guidance range of mid-single digits")
G_("fy_org_words", E8["2014-11-13"], 2015, "P&G continues to expect organic sales growth in the low-to-mid single digit range.", why=WHY_W)
G_("eps_words", "Q2 FY15", 2015, "Including currency impacts, Core EPS is now expected to be in the range of in-line to down low-single digits",
   why=WHY_W, gaap_words=sent(relf["Q2 FY15"], "All-in GAAP diluted net earnings per share are now expected to be down in the mid-teens range"))
G_("fy_org_words", "Q2 FY15", 2015, "The Company maintained its guidance for organic sales growth in the low-to-mid single digit range.",
   why=WHY_W)
G_("fy_sales", "Q2 FY15", 2015, "Net sales growth is now expected to be lower versus the prior fiscal year in the range of -3% to -4%",
   sales_pct=[-4, -3])
G_("eps_words", E8["2015-02-19"], 2015, "Core Earning Per Share Growth In-line to Down Low Single Digits", why=WHY_W)
G_("fy_sales", E8["2015-02-19"], 2015, "All-In Sales Growth -3% to -4%", sales_pct=[-4, -3])
gaap_growth("Q3 FY15", 2015, "All-in GAAP diluted net earnings per share are now expected to be down approximately 21 percent to 22 percent",
            -22, -21, 4.01, "FY14 diluted EPS $4.01 (the Q4 FY14 release)",
            "The Company also maintained guidance for Core EPS to be in-line to down low single digits")
G_("fy_org_words", "Q3 FY15", 2015, "P&G said it now expects organic sales growth of low single digits for the fiscal year.", why=WHY_W)
G_("fy_sales", "Q3 FY15", 2015, "Net sales growth is expected to be down five to six percent", sales_pct=[-6, -5])
# fiscal 2016
gaap_growth("Q4 FY15", 2016, "Including the impacts of non-core restructuring costs and discontinued operations, P&G said it expects all-in "
            "GAAP EPS to be up 53% to 63%", 53, 63, 2.44, "FY15 diluted EPS $2.44 (the Q4 FY15 release)",
            "The Company said it expects core earnings per share to be slightly below to up mid-single digits")
G_("fy_org_words", "Q4 FY15", 2016, "P&G said it is projecting organic sales to be in-line to up low-single digits versus fiscal 2015.", why=WHY_W)
gaap_growth("Q1 FY16", 2016, "Including the impacts of non-Core restructuring costs and discontinued operations, P&G continues to expect all-in "
            "GAAP EPS to be up 53% to 63%", 53, 63, 2.44, "FY15 diluted EPS $2.44 (the release)",
            "P&G maintained its guidance for Core earnings per share of slightly below to up mid-single digits")
G_("fy_org_words", "Q1 FY16", 2016, "P&G maintained its outlook for organic sales of in-line to up low single digits versus fiscal 2015.",
   why=WHY_W)
core_growth("Q2 FY16", 2016, "The Company said Core EPS, including foreign exchange impacts, is now projected to be down three percent to eight "
            "percent", -8, -3, 3.76, "FY15 core EPS $3.76 (restated, the release)", [38, 46], 2.44,
            "All-in GAAP earnings per share are expected to increase in the range of 38% to 46%")
G_("fy_org_words", "Q2 FY16", 2016, "P&G said it is maintaining its outlook for organic sales growth of in-line to up low-single digits", why=WHY_W)
core_growth("Q3 FY16", 2016, "With one quarter remaining in its fiscal year, the Company said it is tightening its outlook for Core EPS to a "
            "range of down three percent to six percent", -6, -3, 3.76, "FY15 core EPS $3.76 (restated, the release)", [46, 51], 2.44,
            "All-in GAAP earnings per share are expected to be up in the range of 46% to 51%")
G_("fy_org_words", "Q3 FY16", 2016, "P&G said it is maintaining its outlook for organic sales growth of in-line to up low-single digits", why=WHY_W)
# fiscal 2017
gaap_growth("Q4 FY16", 2017, "All-in GAAP earnings per share are expected to increase 45% to 55%", 45, 55, 3.69,
            "FY16 diluted EPS $3.69 (the Q4 FY16 release)",
            "The Company said it expects core earnings per share growth of mid-single digits")
G_("fy_org", "Q4 FY16", 2017, "P&G said it is projecting organic sales growth of approximately 2% for fiscal 2017.", org_pct=[2, 2])
G_("fy_sales", "Q4 FY16", 2017, "As a result, P&G estimates all-in sales growth of about 1% for fiscal 2017.", sales_pct=[1, 1])
gaap_growth("Q1 FY17", 2017, "All-in GAAP earnings per share are expected to increase 45% to 50%", 45, 50, 3.69,
            "FY16 diluted EPS $3.69 (the release)",
            "The Company also maintains its expectation for core earnings per share growth of mid-single digits")
G_("fy_org", "Q1 FY17", 2017, "P&G said it is maintaining its projection for organic sales growth of approximately two percent for fiscal 2017.",
   org_pct=[2, 2])
G_("fy_sales", "Q1 FY17", 2017, "As a result, P&G continues to estimate all-in sales growth of about one percent for fiscal 2017.",
   sales_pct=[1, 1])
for qq, sw in (("Q2 FY17", "As a result, P&G estimates all-in sales to be in line with the prior fiscal year."),
               ("Q3 FY17", "As a result, P&G estimates all-in sales to be down one percent to in-line with the prior fiscal year.")):
    gaap_growth(qq, 2017, "All-in GAAP earnings per share are expected to increase 48% to 50%", 48, 50, 3.69,
                "FY16 diluted EPS $3.69 (the release)",
                "The Company " + ("maintained" if qq == "Q2 FY17" else "also maintained") + " its expectation for core earnings per share "
                "growth of mid-single digits")
    G_("fy_org", qq, 2017, ("P&G said it is raising its guidance for organic sales growth from approximately two percent to a range of two to "
                            "three percent for fiscal 2017." if qq == "Q2 FY17" else
                            "P&G said it is maintaining its guidance for organic sales growth in the range of two to three percent for fiscal "
                            "2017."), org_pct=[2, 3])
    G_("fy_sales", qq, 2017, sw, sales_pct=[0, 0] if qq == "Q2 FY17" else [-1, 0])
# fiscal 2018
for qq, cq, oq in (("Q4 FY17", "The Company said it expects core earnings per share growth of five to seven percent for fiscal 2018",
                    "P&G said it is projecting organic sales growth in the range of two to three percent for fiscal year 2018."),
                   ("Q1 FY18", "The Company also maintains its expectation for core earnings per share growth of five to seven percent",
                    "P&G said it is maintaining its guidance for organic sales growth in the range of two to three percent for fiscal 2018.")):
    core_growth(qq, 2018, cq, 5, 7, 3.92, "FY17 core EPS $3.92 (the " + ("Q4 FY17 " if qq == "Q4 FY17" else "") + "release)", [-28, -26],
                5.59, "All-in GAAP earnings per share are expected to decrease 26% to 28%")
    G_("fy_org", qq, 2018, oq, org_pct=[2, 3])
    G_("fy_sales", qq, 2018, ("P&G estimates all-in sales growth of about three percent for fiscal 2018" if qq == "Q4 FY17" else
                              "The Company estimates all-in sales growth of about three percent for fiscal 2018"), sales_pct=[3, 3])
guides.sort(key=lambda g: g["published"])
for g in guides:      # each range's figures in its own words
    t = g["quote"].lower()
    for key in ("org_pct", "sales_pct"):
        if key in g and g["doc"] != "8-K of 2014-02-11":
            lo, hi = g[key]
            ok = lambda n: (gw(n) in t or f"{abs(n)}%" in t or (n == 0 and ("in line" in t or "in-line" in t or "flat" in t)))
            assert ok(lo) and ok(hi), (g["doc"], g["quote"])
    if "eps_growth" in g:
        lo, hi = g["eps_growth"]
        assert (gw(lo) in t or f"{abs(lo)}%" in t) and (gw(hi) in t or f"{abs(hi)}%" in t), (g["doc"], g["quote"])
        assert g["eps_guide"] == [round(g["growth_base"] * (1 + lo / 100), 4), round(g["growth_base"] * (1 + hi / 100), 4)]
        assert (lo < 0) == ("down" in t or "decrease" in t), (g["doc"], g["quote"])
        if "gaap_quote" in g:
            gl_, gh_ = g["gaap_growth"]
            assert f"{abs(gl_)}%" in g["gaap_quote"] or gw(gl_) in g["gaap_quote"], g["doc"]
        assert f"${g['growth_base']:.2f}" in g["growth_note"]
    assert S_PUB(g["source"]) <= g["published"], g["doc"]
# the 8-K of 2014-02-11's all-in net sales range: 'in-line to up two percent' follows the quoted words in the same sentence
_s = [g for g in guides if g["doc"] == "8-K of 2014-02-11" and g["kind"] == "fy_sales"][0]
_full = sent(E8["2014-02-11"][3], "The Company now expects foreign exchange to reduce sales growth")
assert "all-in sales growth of in-line to up two percent versus the prior year" in _full
_s["quote"] = _full

# ── dividends: the quarterly rate from the first filing that states it ──
dividends = []
for acc, rate, qt in [
        ("0000080424-14-000026", 0.6436, "declared an increase in the quarterly dividend from $0.6015 to $0.6436 per share"),
        ("0000080424-15-000024", 0.6629, "declared an increase in the quarterly dividend from $0.6436 to $0.6629 per share"),
        ("0000080424-16-000174", 0.6695, "declared an increased quarterly dividend of $0.6695 per share"),
        ("0000918866-17-000004", 0.6896, "declared an increased quarterly dividend of $0.6896 per share")]:
    t = F(acc)
    s_ = add_source(("div", acc), acc, "P&G 8-K: quarterly dividend declaration (Item 7.01)", "the quarterly dividend rate")
    dividends.append({"published": S_PUB(s_), "quarterly": rate, "source": s_,
                      "note": f"${rate:g} a quarter, ${rate * 4:.4g} a year: '{t.quote(qt)}'"})

# ── assemble: every earlier fact unchanged (asserted), the new ones appended ──
new = copy.deepcopy(old)
new["_doc"] = ("Point-in-time fact sheet for PG retrospectives (retro/build_pg.py): The Procter & Gamble Company (NYSE: PG). Generated by "
               "retro/generators/pg/gen_pg.py (2008-2009), gen_pg_1013.py (2010-2013) and gen_pg_1417.py (2014-2017) from the company's "
               "SEC filings; do not edit by hand.")
new["sources"].update(sources)
new["history_vintages"] += vintages
new["restatements"] += sorted(restatements, key=lambda r: r["published"])
new["prints"] += prints
new["guides"] += guides
new["dividends"] += dividends
for k, v in old.items():
    if k == "_doc":
        continue
    if isinstance(v, list):
        assert new[k][:len(v)] == v, (k, "an earlier fact changed")
    elif k == "sources":
        assert all(new[k][i] == x for i, x in v.items()), k
    else:
        assert new[k] == v, k
for k in ("history_vintages", "restatements", "prints", "guides", "dividends"):
    assert all(a["published"] <= b["published"] for a, b in zip(new[k], new[k][1:])), (k, "not in date order")
out = A.out or os.path.join(REPO, "retro", "facts", "PG.json")
with open(out, "w", encoding="utf-8") as fh:
    json.dump(new, fh, ensure_ascii=False, indent=1)
    fh.write("\n")
with open(os.path.join(R, "checklist_pg_1417.json"), "w", encoding="utf-8") as fh:
    json.dump(G.CHECK, fh, ensure_ascii=False, indent=1)
print(f"{out}: +{len(prints)} prints, +{len(vintages)} vintages, +{len(restatements)} restatements, +{len(guides)} guides, "
      f"+{len(dividends)} dividends, +{len(sources)} sources; {sum(map(len, G.CHECK.values()))} strings for verbatim.py")
for p in prints:
    print(p["quarter"], p["published"], p["sales_pct"], p["org_pct"], p["vol_pct"], p["gm_bp"], p["opm_bp"], p["eps_q"], p["eps_q_prior"],
          p.get("fy_actual", {}).get("eps", ""))
for v in vintages:
    print(v["fy_label"], v["published"], v["eps_normalized"], v["diluted_shares_m"])
for g in guides:
    print(g["published"], g["fy"], g["kind"], g.get("eps_guide") or g.get("org_pct") or g.get("sales_pct") or "", g["doc"])
