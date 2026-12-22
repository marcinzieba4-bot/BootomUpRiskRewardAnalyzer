#!/usr/bin/env python3
"""Extend retro/facts/PG.json with 2018-2021 (filings accepted 2018-01-01 to 2021-12-31), asserting that every earlier fact is
unchanged. Same discipline as gen_pg.py, gen_pg_1013.py and gen_pg_1417.py: each raw figure is read from its own labelled row (the row
text is kept in the fact and written to the verbatim checklist), every rate, margin and change is computed, and every quote is a sentence
read from its own filing (asserted word for word). Only filings accepted on or before 2021-12-31 are read. The downloads (keep them
outside the repo, e.g. the session scratchpad), beside the ones gen_pg.py, gen_pg_1013.py and gen_pg_1417.py list:

    python3 retro/tools/edgar.py index 80424 <dir>
    python3 retro/tools/edgar.py fetch 80424 <dir> --from 2007-01-01 --to 2022-01-31 --forms 8-K 8-K/A 10-K 10-K/A 10-Q

    python3 -I retro/generators/pg/gen_pg_1821.py --filings <dir> [--facts-in <2008-2017 sheet>] [--out retro/facts/PG.json]
    python3 -I retro/tools/verbatim.py <dir>/checklist_pg_1821.json

--facts-in is the 2008-2017 sheet gen_pg_1417.py writes (default: retro/facts/PG.json, which must then hold 2008-2017 only). What the
batch reads and decides is in retro/README.md, "PG 2018-2021". In short: five history vintages (the FY2018 10-K, the 8-K of 2018-10-22
recasting it for ASU 2017-07, and the FY2019, FY2020 and FY2021 10-Ks, the last with no selected financial data, so three statement years
and the earlier years carried), each year at the company's core EPS where a filing on the vintage's basis prints it; sixteen prints (Q2
FY18 to Q1 FY22); the releases' core EPS growth ranges (converted on the base each names), organic and all-in sales ranges; four dividend
increases. The structure is kept ready for a 2022-2026 extension (a gen_pg_2226.py reading this sheet with --facts-in).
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
START, CUT = "2018-01-01", "2021-12-31"
ROWS = {r[3]: r for r in json.load(open(os.path.join(R, "allrows.json")))}
chart = retro_tool.chart("PG")
off = chart["meta"]["gmtoffset"]
TDAYS = sorted({dt.datetime.fromtimestamp(t + off, dt.timezone.utc).date().isoformat()
                for t, c in zip(chart["timestamp"], chart["indicators"]["quote"][0]["close"]) if c is not None})
old = json.load(open(A.facts_in or os.path.join(REPO, "retro", "facts", "PG.json"), encoding="utf-8"))
assert all(s["published"] <= "2017-12-31" for s in old["sources"].values()), "--facts-in must be the 2008-2017 sheet"
F = lambda acc, pat="*.rows.txt": G.Filing(R, acc, pat)
g1, mg = G.g1, G.mg
PCT = r"(?:[+-]?\d+%|\(\d+\)%|—%|-%)"
# number words in the guidance sentences (gen_pg's NUMW covers zero to ten)
WORDN = {**G.NUMW, 11: "eleven", 17: "seventeen", 24: "twenty-four"}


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
    prefix = prefix[:-1] if prefix.endswith(".") else prefix     # a prefix given with its period ends there
    i = t.find(prefix)
    assert i >= 0, (f.acc, "sentence not found", prefix)
    m = re.compile(r"\.(?=\s|$)").search(t, i + len(prefix))
    s = t[i:m.end()]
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

# ── the prints: Q2 FY18 to Q1 FY22 (8-K Item 2.02, Exhibit 99) ──
REL = [  # quarter, fiscal year, quarter number, release accession, period
    ("Q2 FY18", 2018, 2, "0000080424-18-000009", "October - December 2017"),
    ("Q3 FY18", 2018, 3, "0000080424-18-000030", "January - March 2018"),
    ("Q4 FY18", 2018, 4, "0000080424-18-000050", "April - June 2018"),
    ("Q1 FY19", 2019, 1, "0000080424-18-000095", "July - September 2018"),
    ("Q2 FY19", 2019, 2, "0000080424-19-000008", "October - December 2018"),
    ("Q3 FY19", 2019, 3, "0000080424-19-000028", "January - March 2019"),
    ("Q4 FY19", 2019, 4, "0000080424-19-000044", "April - June 2019"),
    ("Q1 FY20", 2020, 1, "0000080424-19-000080", "July - September 2019"),
    ("Q2 FY20", 2020, 2, "0000080424-20-000010", "October - December 2019"),
    ("Q3 FY20", 2020, 3, "0000080424-20-000029", "January - March 2020"),
    ("Q4 FY20", 2020, 4, "0000080424-20-000048", "April - June 2020"),
    ("Q1 FY21", 2021, 1, "0000080424-20-000089", "July - September 2020"),
    ("Q2 FY21", 2021, 2, "0000080424-21-000021", "October - December 2020"),
    ("Q3 FY21", 2021, 3, "0000080424-21-000056", "January - March 2021"),
    ("Q4 FY21", 2021, 4, "0000080424-21-000083", "April - June 2021"),
    ("Q1 FY22", 2022, 1, "0000080424-21-000123", "July - September 2021"),
]
NEXT = {1: ("Q2", "late January"), 2: ("Q3", "late April"), 3: ("Q4", "late July or early August"), 4: ("Q1", "late October")}
# the core EPS of the fiscal year in each Q4 release (the ACN rule): (row regex, the year's figure)
Q4_CORE = {"Q4 FY18": (r"^DILUTED NET EARNINGS PER COMMON SHARE\* \| 3\.67 \| 0\.23 \| 0\.23 \| 0\.09 \| — \| 4\.22$", 4.22),
           "Q4 FY19": (r"^DILUTED NET EARNINGS PER COMMON SHARE \| 1\.43 \| 0\.06 \| 0\.13 \| 3\.03 \| \(0\.13\) \| — \| 4\.52$", 4.52),
           "Q4 FY20": (r"^DILUTED NET EARNINGS PER COMMON SHARE \(1\) \| 4\.96 \| 0\.16 \| — \| 5\.12$", 5.12),
           "Q4 FY21": (r"^DILUTED NET EARNINGS PER COMMON SHARE \(1\) \| 5\.50 \| 0\.16 \| 5\.66 \| 4\.96 \| 0\.16 \| — \| 5\.12$", 5.66)}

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
    for k, rx in {"sales": r"^NET SALES \|", "cogs": r"(?i)^COST OF PRODUCTS SOLD \|", "oi": r"^OPERATING INCOME(/\(LOSS\))? \|",
                  "ebt": r"^EARNINGS(/\(LOSS\))? (FROM CONTINUING OPERATIONS )?BEFORE INCOME TAXES \| \$?\s?\(?[\d,]{4,}",
                  "tax": r"(?i)^INCOME TAXES( ON CONTINUING OPERATIONS)? \|",
                  "shares": r"(?i)^DILUTED WEIGHTED AVERAGE COMMON SHARES OUTSTANDING \|"}.items():
        rows[k], v[k] = f.row(rx, i0, end=i0 + 40)
    # diluted EPS: from continuing operations where the statement still splits it (to Q4 FY18, whose year-ago columns hold the Beauty
    # Brands' discontinued operations), else the single 'Diluted' row (from Q1 FY19 no period shown has a discontinued operation)
    blk = f.lines[i0:i0 + 40]
    jc = [i for i in range(i0, i0 + 40) if re.match(r"^DILUTED NET EARNINGS PER COMMON SHARE:?\s?\(1\)$", f.lines[i])]
    if jc:
        rows["eps"], v["eps"] = f.row(r"(?i)^Earnings from continuing operations \|", jc[0], end=jc[0] + 2)
        cont = True
    else:
        j = next(i for i in range(i0, i0 + 40) if re.match(r"^NET EARNINGS PER (COMMON )?SHARE:?\s?\(\d\)$", f.lines[i]))
        rows["eps"], v["eps"] = f.row(r"^Diluted \|", j, end=j + 3)
        assert not any("DISCONTINUED" in ln.upper() for ln in blk), quarter
        cont = False
    nper = 2 if q in (1, 2, 3) and len(v["sales"]) == 2 else 4 if q == 4 else len(v["sales"])
    for k in v:
        assert len(v[k]) >= 2, (quarter, k, rows[k])
    gm = [v["sales"][i] - v["cogs"][i] for i in range(len(v["sales"]))]
    gm_rows = [ln for ln in f.lines[i0:i0 + 4] if re.match(r"^GROSS PROFIT \|", ln)]
    assert G.nums(gm_rows[0])[:len(gm)] == gm, (quarter, gm_rows[0], gm)
    G.record(f.files, gm_rows[0])
    # organic sales growth: the reconciliation's total for the quarter (net sales growth, foreign exchange, acquisitions/divestitures,
    # organic sales growth); 'Total P&G' to Q3 FY21, 'Total Company' from Q4 FY21
    org_row = next(ln for ln in f.lines if re.match(r"^Total (P&G|Company)( \| " + PCT + r"){4}$", ln))
    G.record(f.files, org_row)
    op = pcts(org_row)
    org = op[3]
    assert op[0] == round(v["sales"][0] / v["sales"][1] * 100 - 100), (quarter, "the reconciliation's net sales growth")
    k_o = f.lines.index(org_row)
    assert re.search(r"(October - December|January - March|April - June|July - September) 20\d\d", " ".join(f.lines[k_o - 8:k_o])) \
        or quarter in ("Q2 FY18",), (quarter, "the organic reconciliation is the quarter's")
    # organic volume: the net sales change drivers table's 'Volume excluding Acquisitions & Divestitures'
    vrows = [ln for ln in f.lines if re.match(r"^(TOTAL COMPANY|Total Company)( \| " + PCT + r"){7}$", ln)]
    vol_row = vrows[0]
    G.record(f.files, vol_row)
    vp = pcts(vol_row)
    vol, rep = vp[1], vp[-1]
    assert round(v["sales"][0] / v["sales"][1] * 100 - 100) == rep, (quarter, "the table's net sales growth and the statements differ")
    k_ = f.lines.index(vol_row)
    hdr = " ".join(f.lines[k_ - 9: k_])
    # its second column: 'Volume Excluding Acquisitions & Divestitures' to Q4 FY19, 'Organic Volume' from Q1 FY20 (the header asserted)
    assert re.search(r"Volume (excluding|Excluding) Acquisitions & Divestitures \|", hdr) or \
        re.search(r"(^| )Volume \| Organic Volume \| Foreign Exchange \|", hdr), (quarter, "the volume columns")
    # the summary drivers table (organic volume and organic sales as its last two columns) agrees with both
    summ = [ln for ln in f.lines if re.match(r"^Total P&G( \| " + PCT + r"){8}$", ln)
            and not any(x.startswith("Fiscal") for x in f.lines[f.lines.index(ln) - 7:f.lines.index(ln)])]
    assert summ, quarter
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
    asu = q >= 1 and (fy >= 2019)
    p["sales_note"] = (f"net sales ${raw['sales_m']:,.0f}M vs ${raw['sales_prior_m']:,.0f}M a year earlier ({rep:+d}% as reported, the "
                       f"release's table)" + ("; continuing operations, the year-ago quarter as the release restates it" if cont else ""))
    p["org_note"] = f"organic sales {org:+d}% and organic volume {vol:+d}% (the release's reconciliation and the net sales change drivers table)"
    p["margin_note"] = (f"gross margin {p['gm']:.2f}% ({p['gm_bp']:+.0f}bp), operating income ${raw['oi_m']:,.0f}M, a {p['opm']:.2f}% "
                        f"operating margin ({p['opm_bp']:+.0f}bp; GAAP, as the statement prints it"
                        + (", the year-ago quarter as the release revises it for ASU 2017-07" if asu and fy == 2019 else "") + ")")
    p["eps_note"] = (f"diluted ${raw['eps_q']:.2f} vs ${raw['eps_q_prior']:.2f}" if raw["eps_q"] >= 0 and raw["eps_q_prior"] >= 0 else
                     f"diluted {'$(%.2f)' % -raw['eps_q'] if raw['eps_q'] < 0 else '$%.2f' % raw['eps_q']} vs "
                     f"{'$(%.2f)' % -raw['eps_q_prior'] if raw['eps_q_prior'] < 0 else '$%.2f' % raw['eps_q_prior']}") \
        + (" from continuing operations" if cont else "")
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
            "note": (f"the {quarter} release's fiscal year: core EPS ${core:.2f} (the company's figure, the ACN rule; diluted EPS"
                     + (" from continuing operations" if cont else "") + f" ${yr['eps']:.2f}), net sales ${yr['sales']:,.0f}M, "
                     f"{yr['shares']:,.1f}M diluted shares (the 10-K replaces them)"),
            "core_rows": [core_row]}
    prints.append(p)

# ── history vintages: the FY2018 10-K, the 8-K of 2018-10-22 recasting it for ASU 2017-07, the FY2019, FY2020 and FY2021 10-Ks ──
VINT = [  # key, accession, document pattern (summary, statements), fiscal year, title
    ("10-K 2018", "0000080424-18-000055", "10-K__*.rows.txt", 2018, "P&G FY2018 10-K"),
    ("8-K 2018-10-22", "0000080424-18-000106", "EX-99*.rows.txt", 2018,
     "P&G 8-K: the FY2018 10-K's selected financial data, MD&A and financial statements revised for ASU 2017-07 (Item 8.01)"),
    ("10-K 2019", "0000080424-19-000050", "10-K__*.rows.txt", 2019, "P&G FY2019 10-K"),
    ("10-K 2020", "0000080424-20-000053", "10-K__*.rows.txt", 2020, "P&G FY2020 10-K"),
    ("10-K 2021", "0000080424-21-000100", "10-K__*.rows.txt", 2021, "P&G FY2021 10-K"),
]
SUMMARY_YEARS = {"10-K 2018": 6, "8-K 2018-10-22": 6, "10-K 2019": 6, "10-K 2020": 5, "10-K 2021": 0}   # 0: no Item 6 table
CORE_TABLE = {  # key: (row regexes, {year: figure}) the vintage's own core EPS reconciliation rows (one per year, or one for two years)
    "10-K 2018": ([r"^DILUTED NET EARNINGS PER COMMON SHARE\* \| 3\.67 \| 0\.23 \| 0\.23 \| 0\.09 \| — \| 4\.22$",
                   r"^DILUTED NET EARNINGS PER COMMON SHARE\* \| 5\.59 \| \(1\.90\) \| 0\.10 \| 0\.13 \| — \| 3\.92$",
                   r"^DILUTED NET EARNINGS PER COMMON SHARE\* \| 3\.69 \| \(0\.20\) \| 0\.18 \| — \| — \| 3\.67$"],
                  {2018: 4.22, 2017: 3.92, 2016: 3.67}),
    "8-K 2018-10-22": ([r"^DILUTED NET EARNINGS PER COMMON SHARE\* \| 3\.67 \| 0\.23 \| 0\.23 \| 0\.09 \| — \| 4\.22$",
                        r"^DILUTED NET EARNINGS PER COMMON SHARE\* \| 5\.59 \| \(1\.90\) \| 0\.10 \| 0\.13 \| — \| 3\.92$",
                        r"^DILUTED NET EARNINGS PER COMMON SHARE\* \| 3\.69 \| \(0\.20\) \| 0\.18 \| — \| — \| 3\.67$"],
                       {2018: 4.22, 2017: 3.92, 2016: 3.67}),
    "10-K 2019": ([r"^DILUTED NET EARNINGS PER COMMON SHARE \| 1\.43 \| 0\.06 \| 0\.13 \| 3\.03 \| \(0\.13\) \| — \| 4\.52$",
                   r"^DILUTED NET EARNINGS PER COMMON SHARE\* \| 3\.67 \| 0\.23 \| 0\.23 \| 0\.09 \| — \| 4\.22$"],
                  {2019: 4.52, 2018: 4.22}),
    "10-K 2020": ([r"^DILUTED NET EARNINGS PER COMMON SHARE \(1\) \| 4\.96 \| 0\.16 \| 5\.12$",
                   r"^DILUTED NET EARNINGS PER COMMON SHARE \| 1\.43 \| 0\.06 \| 0\.13 \| 3\.03 \| \(0\.13\) \| — \| 4\.52$"],
                  {2020: 5.12, 2019: 4.52}),
    "10-K 2021": ([r"^DILUTED NET EARNINGS PER COMMON SHARE \(1\) \| 5\.50 \| 0\.16 \| 5\.66 \| 4\.96 \| 0\.16 \| 5\.12$"],
                  {2021: 5.66, 2020: 5.12}),
}
# the diluted share counts of each EPS note: the column indexes that hold one count per year (the FY2018 note prints continuing,
# discontinued and net columns for 2017 and 2016, the FY2019 note for 2017; each such group asserted equal)
SH_COLS = {"10-K 2018": ([0, 1, 4], [(1, 2, 3), (4, 5, 6)]), "8-K 2018-10-22": ([0, 1, 4], [(1, 2, 3), (4, 5, 6)]),
           "10-K 2019": ([0, 1, 2], [(2, 3, 4)]), "10-K 2020": ([0, 1, 2], []), "10-K 2021": ([0, 1, 2], [])}
BUSINESS = {
    "10-K 2018": ("consumer products: Beauty, Grooming, Health Care, Fabric & Home Care, Baby, Feminine & Family Care (the Beauty Brands "
                  "divested to Coty in October 2016)"),
    "8-K 2018-10-22": ("consumer products: Beauty, Grooming, Health Care, Fabric & Home Care, Baby, Feminine & Family Care (the FY2018 10-K "
                       "revised for ASU 2017-07: the non-service components of pension cost moved out of operating income)"),
    "10-K 2019": ("consumer products: Beauty, Grooming, Health Care, Fabric & Home Care, Baby, Feminine & Family Care (the Merck KGaA "
                  "consumer health business acquired in fiscal 2019, the PGT Healthcare partnership dissolved)"),
    "10-K 2020": "consumer products: Beauty, Grooming, Health Care, Fabric & Home Care, Baby, Feminine & Family Care",
    "10-K 2021": "consumer products: Beauty, Grooming, Health Care, Fabric & Home Care, Baby, Feminine & Family Care",
}
SEAM = {
    "10-K 2018": ("FY2013-FY2018 from the 10-K's six-year financial summary (continuing operations, as first reported before ASU 2017-07), "
                  "FY2009-FY2012 carried from the earlier vintages (the Beauty Brands business in, and the Batteries business in FY2009: "
                  "seams)"),
    "8-K 2018-10-22": ("FY2013-FY2018 from the 8-K's revised six-year financial summary (operating income on ASU 2017-07; EPS and net sales "
                       "unchanged), FY2009-FY2012 carried from the earlier vintages (operating income before ASU 2017-07, the Beauty Brands "
                       "business in, and the Batteries business in FY2009: seams)"),
    "10-K 2019": ("FY2014-FY2019 from the 10-K's six-year financial summary (operating income on ASU 2017-07), FY2010-FY2013 carried from "
                  "the earlier vintages (the Beauty Brands business in FY2010-FY2012, and FY2010-FY2012's operating income before ASU "
                  "2017-07: seams)"),
    "10-K 2020": ("FY2016-FY2020 from the 10-K's five-year financial summary, FY2011-FY2015 carried from the earlier vintages (the Beauty "
                  "Brands business in FY2011-FY2012, and FY2011-FY2012's operating income before ASU 2017-07: seams)"),
    "10-K 2021": ("FY2019-FY2021 from the 10-K's statements of earnings (the 10-K omits Item 6, so no financial summary), FY2012-FY2018 "
                  "carried from the earlier vintages (the Beauty Brands business in FY2012, and FY2012's operating income before ASU "
                  "2017-07: seams)"),
}


def summary(f, fy, n):
    """The financial summary: {label: {year: value}} and its rows (n years)."""
    i0 = f.index("Financial Summary (Unaudited)")
    hdr = f.lines[i0 + 1]
    years = [int(x) for x in re.findall(r"\| (\d{4})", hdr)]
    assert years == list(range(fy, fy - n, -1)), (fy, hdr)
    G.record(f.files, hdr)
    out, rws = {}, [hdr]
    for k, rx in {"sales": r"(?i)^Net sales \|", "gm": r"(?i)^Gross (margin|profit) \|", "oi": r"(?i)^Operating income \|",
                  "ni": r"(?i)^Net earnings from continuing operations \|"}.items():
        ln, v = f.row(rx, i0, end=i0 + 8)
        assert len(v) == n, (fy, k, ln)
        out[k] = dict(zip(years, v))
        rws.append(ln)
    j = next(i for i in range(i0, i0 + 20) if re.match(r"(?i)^Diluted net earnings per common share( \(1\))?:", f.lines[i]))
    ln, v = f.row(r"(?i)^Earnings from continuing operations \|", j, end=j + 2)
    out["eps"] = dict(zip(years, v))
    rws.append(ln)
    return out, rws


def statements(f, fy):
    """The statement of earnings (three years): its rows and values, read by label."""
    i = max(i for i, ln in enumerate(f.lines) if re.match(r"^NET SALES \| [\d,]+ \| [\d,]+ \| [\d,]+$", ln))
    st = {}
    for k, rx in {"sales": r"^NET SALES \|", "oi": r"^OPERATING INCOME \|", "cogs": r"^Cost of products sold \|",
                  "ebt": r"^EARNINGS (FROM CONTINUING OPERATIONS )?BEFORE INCOME TAXES \|",
                  "tax": r"^Income taxes( on continuing operations)? \|"}.items():
        st[k] = f.row(rx, i, end=i + 12)
        assert len(st[k][1]) == 3, (fy, k, st[k][0])
    hdr = f.lines[i - 1]
    if fy >= 2020:
        assert re.search(r"\| %d \| %d \| %d$" % (fy, fy - 1, fy - 2), hdr), (fy, hdr)
        G.record(f.files, hdr)
    # diluted EPS: from continuing operations while a discontinued operation is in a column, else the single 'Diluted' row
    j = next((k for k in range(i, i + 30) if re.match(r"^DILUTED NET EARNINGS PER COMMON SHARE:\s?\(1\)$", f.lines[k])), None)
    if j is not None:
        st["eps"] = f.row(r"(?i)^Earnings from continuing operations \|", j, end=j + 2)
    else:
        j = next(k for k in range(i, i + 30) if re.match(r"^NET EARNINGS PER (COMMON )?SHARE:?\s?\(\d\)$", f.lines[k]))
        st["eps"] = f.row(r"^Diluted \|", j, end=j + 3)
        assert not any("DISCONTINUED" in ln.upper() for ln in f.lines[i:j]), fy
    return st, hdr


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
    assert len(out) == 5, fy
    return out, rws


# what each vintage's 10-K says for the registry themes live by 2021-12-31 (CLOUD from 2012-10-30, ECOMMERCE from 2015-01-01, STREAMING from
# 2015-08-04, ENERGY_TRANSITION from 2015-12-12, EV from 2020-01-01, CRYPTO from 2020-10-21); the builder prints only the themes live on each
# date. The FY2018 10-K's words stand for the recast 8-K, which has no Item 1A.
ECOM = {2018: ("Failure to successfully respond to competitive factors and emerging retail trends, and effectively compete in growing sales "
               "channels and business models, particularly e-commerce and mobile commerce applications, could negatively impact our results."),
        2019: ("Failure to successfully respond to competitive factors and emerging retail trends, and effectively compete in growing sales "
               "channels and business models, particularly e-commerce and mobile commerce applications, could negatively impact our results."),
        2020: ("Failure to successfully respond to competitive factors and emerging retail trends, and effectively compete in growing sales "
               "channels and business models, particularly e-commerce and mobile commerce applications, could negatively impact our "
               "results of operations or cash flows."),
        2021: ("Failure to successfully respond to competitive factors and emerging retail trends, and effectively compete in growing sales "
               "channels and business models, particularly e-commerce and mobile or social commerce applications, could negatively impact "
               "our results of operations or cash flows.")}
OILQ = ("We have significant exposures to certain commodities, in particular certain oil-derived materials like resins and paper-based "
        "materials like pulp, and volatility in the market price of these commodity input materials has a direct impact on our costs.")
CLIMQ = "increasing severity or frequency of extreme weather events due to climate change or otherwise"
CLIMR = {2018: "environmental (including climate, water, waste)", 2019: "environmental (including climate, water, waste)",
         2020: ("environmental (including increasing focus on the climate, water, and waste impacts of consumer packaged goods companies' "
                "operations and products)"),
         2021: ("environmental (including increasing focus on the climate, water, and waste impacts of consumer packaged goods companies' "
                "operations and products)")}
CLIMP = "policies related to environmental and climate change matters"     # the FY2021 10-K only


def theme_reads(key, body):
    t = body.text.lower()
    for w in ("cloud", "streaming", "greenhouse", "cyclical", "electric vehicle", "electric-vehicle", "crypto", "blockchain",
              "digital currenc", "bitcoin"):
        assert w not in t, (key, w)
    fy = int(key[-4:]) if key.startswith("10-K") else 2018
    name = f"the FY{fy} 10-K" + ("" if key.startswith("10-K") else " (the recast 8-K has no Item 1A)")
    ecq = body.quote(ECOM[fy])
    clq = body.quote(CLIMQ)
    crq = body.quote(CLIMR[fy])
    cpq = body.quote(CLIMP) if fy == 2021 else None
    assert (CLIMP in G.norm(body.text)) == (fy == 2021), key
    oq = body.quote(OILQ)
    return {"CLOUD": f"out of scope: {name} contains no 'cloud' (asserted); P&G's own filings give no reading that the theme covers a "
                     "consumer products company",
            "ECOMMERCE": (f"out of scope: P&G is a manufacturer that sells through retailers, e-commerce among them, not a physical retailer, "
                          f"mall, grocer or distributor; {name}: '{ecq}'"),
            "STREAMING": f"out of scope: no pay-TV or media business, and {name} contains no 'streaming' (asserted)",
            "ENERGY_TRANSITION": (f"out of scope: P&G holds no oil, gas or coal reserves and no refining; {name} contains no 'greenhouse' "
                                  f"(asserted), names climate change as a cause of supply disruption ('{clq}') and climate among the "
                                  f"subjects of the laws it must comply with ('{crq}'"
                                  + (f"; '{cpq}'" if cpq else "") + f"), and oil only as an input it buys: '{oq}'"),
            "EV": (f"out of scope: no internal-combustion powertrain, auto parts or fuel retail business, and {name} contains no 'electric "
                   "vehicle' (asserted)"),
            "CRYPTO": (f"out of scope: no payments network, bank, exchange or remittance business, and {name} contains no 'crypto', "
                       "'blockchain', 'bitcoin' or 'digital currency' (asserted)")}


vintages = []
prev = old["history_vintages"][-1]
assert prev["fy_label"] == "FY17"
# core EPS published on the vintages' basis before this batch (continuing operations, the Beauty Brands out: the recast 8-K of 2015-10-26
# and the FY2016 and FY2017 10-Ks), as the FY2017 vintage read them: a year of the new summaries keeps that company figure (the ACN rule)
core_pub = {y: (prev["eps_normalized"][str(y)], prev["eps_sources"][str(y)], None, old["sources"][prev["eps_sources"][str(y)]]["published"])
            for y in range(2013, 2018) if prev["eps_normalized"][str(y)] != prev["eps_gaap"][str(y)]}
assert sorted(core_pub) == [2013, 2014, 2015, 2016, 2017], core_pub
for key, acc, pat, fy, title in VINT:
    f = F(acc, pat)
    day, _ = pub(acc)
    n_sum = SUMMARY_YEARS[key]
    s = add_source(("vint", key), acc, title,
                   ("the financial summary, " if n_sum else "") + "the statements of earnings and cash flows, the EPS note and the core EPS "
                   "reconciliation; history vintage")
    st, st_hdr = statements(f, fy)
    if n_sum:
        sm, srows = summary(f, fy, n_sum)
        sv0 = st["sales"][1]
        for i_, y in enumerate(range(fy, fy - 3, -1)):     # the statements and the summary agree
            assert sm["sales"][y] == st["sales"][1][i_] and sm["oi"][y] == st["oi"][1][i_] and sm["eps"][y] == st["eps"][1][i_], (key, y)
    else:   # no financial summary: the statements' three years
        yrs3 = list(range(fy, fy - 3, -1))
        sm = {"sales": dict(zip(yrs3, st["sales"][1])), "oi": dict(zip(yrs3, st["oi"][1])), "eps": dict(zip(yrs3, st["eps"][1]))}
        srows = [st_hdr, st["sales"][0], st["oi"][0], st["eps"][0]]
    crows = [f.row(rx)[0] for rx in CORE_TABLE[key][0]]
    for y, c in CORE_TABLE[key][1].items():
        ln = next((ln for ln in crows if ln.endswith(f"| {c:.2f}")), None) or next(ln for ln in crows if f"| {c:.2f} |" in ln)
        g_first = G.nums(ln)[0] if not ln.startswith("DILUTED NET EARNINGS PER COMMON SHARE (1) | 5.50") else \
            {2021: 5.50, 2020: 4.96}[y]
        # the row's GAAP figure is the summary's (the FY2017 and FY2016 rows start from diluted net EPS, $5.59 and $3.69, with the Beauty
        # Brands' discontinued operations, against $3.69 and $3.49 from continuing operations)
        if y in sm["eps"]:
            assert g_first == sm["eps"][y] or (y, g_first, sm["eps"][y]) in ((2017, 5.59, 3.69), (2016, 3.69, 3.49)), (key, y, g_first)
        core_pub[y] = (c, s, ln, day)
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
        c = core_pub.get(y)
        if c and c[3] <= day:
            eps_n[str(y)], esrc[str(y)] = c[0], c[1]
            core_used.append(f"FY{y % 100:02d} ${c[0]:.2f} (GAAP ${sm['eps'][y]:.2f}" + ("" if c[1] == s else f", core from {c[1]}") + ")")
            if c[2] and c[1] == s and c[2] not in core_rows:
                core_rows.append(c[2])
    # no year at GAAP meets the AAPL FY2002 test or its mirror (no year without a core figure in these summaries); FY2019's core
    # figure stands far above its GAAP EPS (the $8,345M Shave Care impairment), the company's figure excluding the one-offs it lists
    assert all(eps_n[str(y)] != eps_g[str(y)] for y in in_sum), (key, "a summary year without a core figure")
    gap = {y: abs(eps_n[str(y)] - eps_g[str(y)]) / eps_g[str(y)] for y in in_sum}
    assert all(g < 0.5 for y, g in gap.items() if y != 2019), (key, gap)
    big = max((g, y) for y, g in gap.items() if y != 2019)
    # diluted shares: each year from the latest EPS note that reports it (three years each), the earlier years carried
    shl, shv = f.row(r"(?i)^DILUTED WEIGHTED AVERAGE COMMON SHARES OUTSTANDING \|")
    cols, same = SH_COLS[key]
    for grp in same:
        assert len({shv[i] for i in grp}) == 1, (key, shl)
    assert len(shv) == max(cols + [i for g in same for i in g]) + 1, (key, shl)
    shv = [shv[i] for i in cols]
    sh = {str(y): prev["diluted_shares_m"][str(y)] for y in yrs if str(y) in prev["diluted_shares_m"]}
    ssrc = {str(y): prev["shares_sources"][str(y)] for y in sh}
    for y, n in zip(range(fy, fy - 3, -1), shv):
        if str(y) in sh:
            assert sh[str(y)] == n, (key, y, "a share count changed")
        sh[str(y)], ssrc[str(y)] = n, s
    assert sorted(sh) == [str(y) for y in yrs], (key, sorted(sh))
    sv, ov_, ev, xv, cg = st["sales"][1], st["oi"][1], st["ebt"][1], st["tax"][1], st["cogs"][1]
    assert sv[0] == sm["sales"][fy] and ov_[0] == sm["oi"][fy], key
    ol, ov = f.row(r"^TOTAL OPERATING ACTIVITIES \|")
    ic = f.index(ol)
    cl, cv = f.row(r"^Capital expenditures \|", ic, end=ic + 4)
    tl, tv = f.row(r"^Treasury stock purchases \| \([\d,]+\) \| \([\d,]+\) \| \([\d,]+\)$", ic, end=ic + 20)
    gr, grows = groups(f, fy)
    body = F("0000080424-18-000055", "10-K__*.rows.txt") if key == "8-K 2018-10-22" else F(acc, "10-K__*.rows.txt")
    why1 = body.quote("We are a consumer products company that relies on continued global demand for our brands and products.")
    why2 = body.quote("The consumer products industry is highly competitive.")
    wsrc = f"the FY{fy} 10-K" if key != "8-K 2018-10-22" else "the FY2018 10-K's Item 1A (the recast 8-K has none)"
    tr = theme_reads(key, body)
    vint = {
        "published": day, "sources": [s], "company": "The Procter & Gamble Company", "exchange": "NYSE", "symbol": "PG",
        "business_line": BUSINESS[key], "fy_label": f"FY{fy % 100:02d}", "fiscal_year_ends": {str(y): f"{y}-06-30" for y in yrs},
        "eps_normalized": eps_n, "eps_gaap": eps_g, "eps_sources": esrc, "eps_excluded": {},
        "revenue_usd_b": rev, "revenue_sources": rsrc, "diluted_shares_m": sh, "shares_sources": ssrc,
        "pe_window_start": "1997-07-01", "op_margins": opm,
        "prev_fy_op_margin": mg(ov_[0], sv[0]),
        "prev_fy_op_margin_note": f"FY{fy % 100:02d} operating income ${ov_[0]:,.0f}M / net sales ${sv[0]:,.0f}M ({title.split(':')[0].replace('P&G ', '')})",
        "check_pretax_margin": mg(ev[0], sv[0]),
        "check_pretax_note": f"FY{fy % 100:02d} earnings before income taxes ${ev[0]:,.0f}M / net sales ${sv[0]:,.0f}M",
        "tax_rate": round(xv[0] / ev[0], 4),
        "tax_note": f"FY{fy % 100:02d} income taxes ${xv[0]:,.0f}M / earnings before income taxes ${ev[0]:,.0f}M",
        "prev_fy_sales_growth": g1(sv[1], sv[0]), "gross_margin": mg(sv[0] - cg[0], sv[0]),
        "normalization": ("diluted EPS from continuing operations, " + SEAM[key] + "; at the company's core EPS where a filing on the "
                          "vintage's basis public by its date prints it (the ACN rule): " + ", ".join(core_used)
                          + "; the carried years as the earlier vintages read them; no year at GAAP meets the AAPL FY2002 test or its "
                          f"mirror (core and GAAP differ by at most {big[0] * 100:.0f}% of GAAP EPS in the other years"
                          + ("; FY2019's core $4.52 against GAAP $1.43 is the company's figure excluding the listed one-offs, the $8,345M "
                             "Shave Care impairment above all, so the test, which reads a year with no such figure, does not apply)"
                             if 2019 in in_sum else ")")),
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

# the FY2020 10-K/A of 2020-08-07 changes no figure (formatting only: asserted on the rows the vintage reads); no vintage
fa = F("0000080424-20-000059", "10-K_A__*.rows.txt")
assert "solely to address technical issues with the formatting" in fa.ntext
for ln in vintages[3]["rows"]["summary"] + [vintages[3]["rows"][k] for k in ("sales", "oi", "ebt", "tax", "cogs", "cfo", "capex", "shares")]:
    assert G.norm(ln) in fa.ntext, ln[:80]

# the Q4 prints' core EPS must be the year's figure the next 10-K prints (asserted)
for p in prints:
    if p["q"] == 4:
        assert core_pub[p["fy"]][0] == p["fy_actual"]["eps"], p["quarter"]

# ── guides: each release's core EPS growth range (converted on the base it names), organic and all-in sales ranges ──
guides = []


def G_(kind, src_q, fy, quote, **kw):
    p = [x for x in prints if x["quarter"] == src_q][0]
    g = {"kind": kind, "fy": fy, "published": p["release"], "source": relsrc[src_q], "doc": f"{src_q} release",
         "quote": sent(relf[src_q], quote), **kw}
    guides.append(g)
    return g


def core_growth(src_q, fy, quote, lo, hi, base, base_note, gaap, gbase, gaap_quote):
    """A core EPS growth range converted on the base the filing names (the UPS 'eps_growth' rule), with the diluted range beside it."""
    kw = dict(eps_guide=[round(base * (1 + lo / 100), 4), round(base * (1 + hi / 100), 4)], basis="core", eps_growth=[lo, hi],
              growth_base=base, gaap_growth=gaap, gaap_base=gbase,
              gaap_guide=[round(gbase * (1 + gaap[0] / 100), 4), round(gbase * (1 + gaap[1] / 100), 4)],
              growth_note=f"{base_note} and diluted EPS ${gbase:.2f}")
    g = G_("eps", src_q, fy, quote, **kw)
    g["gaap_quote"] = sent(relf[src_q], gaap_quote)
    return g


def sales(src_q, fy, org_q, org, sal_q, sal):
    G_("fy_org", src_q, fy, org_q, org_pct=org)
    G_("fy_sales", src_q, fy, sal_q, sales_pct=sal)


B17 = "FY17 core EPS $3.92"
# fiscal 2018 (the Q4 FY17 and Q1 FY18 ranges are in the 2014-2017 batch)
core_growth("Q2 FY18", 2018, "P&G said it is raising its core earnings per share growth outlook from five to seven percent to five to eight "
            "percent", 5, 8, 3.92, B17 + " (the release)", [-32, -30], 5.59, "GAAP earnings per share are expected to decrease 30% to 32%")
sales("Q2 FY18", 2018, "P&G said it is maintaining its guidance for organic sales growth in the range of two to three percent for fiscal 2018.",
      [2, 3], "The Company estimates all-in sales growth of about three percent for fiscal 2018", [3, 3])
core_growth("Q3 FY18", 2018, "The Company is raising its fiscal year 2018 guidance for Core EPS growth from a range of five to eight percent to "
            "a range of six to eight percent", 6, 8, 3.92, B17 + " (the release)", [-33, -31], 5.59,
            "P&G said GAAP earnings per share are expected to decrease 31% to 33%")
sales("Q3 FY18", 2018, "P&G said it is maintaining its guidance for organic sales growth in the range of two to three percent for fiscal 2018 "
      "and expects to be at the low end of this range.", [2, 3],
      "The Company estimates all-in sales growth of approximately three percent for fiscal 2018", [3, 3])
# fiscal 2019
B18 = "FY18 core EPS $4.22 (the release)"
core_growth("Q4 FY18", 2019, "P&G expects core earnings per share growth of three to eight percent for fiscal 2019", 3, 8, 4.22, B18, [16, 23],
            3.67, "The Company said that GAAP earnings per share are expected to increase 16% to 23%")
sales("Q4 FY18", 2019, "The Company is projecting organic sales growth in the range of two to three percent for fiscal year 2019.", [2, 3],
      "P&G estimates all-in sales growth in the range of in-line to up one percent for fiscal 2019", [0, 1])
for qq in ("Q1 FY19", "Q2 FY19"):
    core_growth(qq, 2019, "The Company also maintained its expectation for core earnings per share growth of three to eight percent", 3, 8,
                4.22, B18, [17, 24], 3.67,
                "On an all-in GAAP basis, diluted net earnings per share are expected to increase seventeen to twenty-four percent")
sales("Q1 FY19", 2019, "P&G said it is maintaining its guidance for organic sales growth in the range of two to three percent for fiscal 2019.",
      [2, 3], "The Company now estimates fiscal 2019 all-in sales growth in the range of down two percent to in-line versus the prior fiscal "
      "year", [-2, 0])
sales("Q2 FY19", 2019, "Organic sales growth is now estimated in the range of two to four percent for fiscal 2019.", [2, 4],
      "The Company now estimates fiscal 2019 all-in sales growth in the range of down one percent to up one percent versus the prior fiscal "
      "year", [-1, 1])
core_growth("Q3 FY19", 2019, "Core earnings per share are expected to increase three to eight percent", 3, 8, 4.22, B18, [17, 24], 3.67,
            "On an all-in GAAP basis, diluted net earnings per share are expected to increase seventeen to twenty-four percent")
sales("Q3 FY19", 2019, "P&G increased its guidance for organic sales growth from a range of two to four percent to a solid four percent for "
      "fiscal 2019.", [4, 4], "The Company now estimates fiscal 2019 all-in sales growth in the range of in-line to up one percent versus the "
      "prior fiscal year", [0, 1])
# fiscal 2020
B19 = "FY19 core EPS $4.52 (the Q4 FY19 release)"
core_growth("Q4 FY19", 2020, "Core earnings per share are expected to increase four to nine percent (mid-to-high single digits)", 4, 9, 4.52,
            B19, [222, 240], 1.43, "The Company is guiding to a GAAP diluted net earnings per share growth in the range of 222% to 240%")
sales("Q4 FY19", 2020, "P&G expects organic sales growth in the range of three to four percent.", [3, 4],
      "The Company said it expects fiscal year 2020 all-in sales growth in the range of three to four percent versus the prior fiscal year.",
      [3, 4])
core_growth("Q1 FY20", 2020, "P&G raised its fiscal 2020 guidance for core earnings per share growth from a range of four to nine percent to a "
            "range of five to ten percent growth", 5, 10, 4.52, B19, [225, 243], 1.43,
            "The Company increased its guidance range for fiscal 2020 all-in GAAP diluted net earnings per share growth to 225% to 243%")
sales("Q1 FY20", 2020, "The Company increased its guidance for organic sales growth from a range of three to four percent to a range of three "
      "to five percent growth.", [3, 5], "The Company raised its outlook for fiscal 2020 all-in sales growth from a range of three to four "
      "percent to a range of three to five percent growth versus the prior fiscal year.", [3, 5])
core_growth("Q2 FY20", 2020, "P&G raised its fiscal 2020 guidance for core earnings per share growth from a range of five to ten percent to a "
            "range of eight to eleven percent", 8, 11, 4.52, B19, [235, 245], 1.43,
            "The Company increased its guidance range for fiscal 2020 all-in GAAP diluted net earnings per share growth to 235% to 245%")
sales("Q2 FY20", 2020, "The Company increased its guidance for organic sales growth from a range of three to five percent to a range of four "
      "to five percent.", [4, 5], "The Company raised its outlook for fiscal 2020 all-in sales growth from a range of three to five percent "
      "to a range of four to five percent growth versus the prior fiscal year.", [4, 5])
core_growth("Q3 FY20", 2020, "P&G also maintained its fiscal 2020 guidance for core earnings per share growth at the range of eight to eleven "
            "percent growth", 8, 11, 4.52, B19, [235, 245], 1.43,
            "The Company maintained its guidance range for fiscal 2020 all-in GAAP diluted net earnings per share growth at 235% to 245%")
sales("Q3 FY20", 2020, "The Company maintained its guidance for organic sales growth in the range of four to five percent.", [4, 5],
      "The Company adjusted its outlook for fiscal 2020 all-in sales growth, from a range of four to five percent growth to a range of three "
      "to four percent growth versus the prior year", [3, 4])
# fiscal 2021
B20 = "FY20 core EPS $5.12 (the release)"
core_growth("Q4 FY20", 2021, "Core earnings per share growth for fiscal 2021 is expected to be in the range of three to seven percent", 3, 7,
            5.12, B20, [6, 10], 4.96, "P&G expects fiscal 2021 GAAP diluted net earnings per share growth in the range of six to ten percent")
sales("Q4 FY20", 2021, "The Company is targeting organic sales growth in the range of two to four percent.", [2, 4],
      "The Company expects fiscal 2021 all-in sales growth in the range of one to three percent versus the prior fiscal year.", [1, 3])
core_growth("Q1 FY21", 2021, "P&G raised guidance for core earnings per share growth from a range of three to seven percent to a range of five "
            "to eight percent", 5, 8, 5.12, B20, [4, 9], 4.96,
            "The Company said it now expects fiscal 2021 GAAP diluted net earnings per share growth in a range of four to nine percent")
sales("Q1 FY21", 2021, "The Company raised its outlook for organic sales growth from a range of two to four percent to a range of four to five "
      "percent.", [4, 5], "P&G raised its outlook for fiscal 2021 all-in sales growth from a range of one to three percent to a range of "
      "three to four percent versus the prior fiscal year.", [3, 4])
core_growth("Q2 FY21", 2021, "P&G raised guidance for core earnings per share growth from a range of five to eight percent to a range of eight "
            "to ten percent", 8, 10, 5.12, B20, [8, 10], 4.96,
            "The Company said it now expects fiscal 2021 GAAP diluted net earnings per share growth in the range of eight to ten percent")
sales("Q2 FY21", 2021, "The Company raised its outlook for organic sales growth from a range of four to five percent to a range of five to six "
      "percent.", [5, 6], "P&G raised its outlook for fiscal 2021 all-in sales growth from a range of three to four percent to a range of "
      "five to six percent versus the prior fiscal year.", [5, 6])
core_growth("Q3 FY21", 2021, "P&G maintained guidance for core earnings per share growth in the range of eight to ten percent", 8, 10, 5.12, B20,
            [8, 10], 4.96,
            "The Company said it continues to expect fiscal 2021 GAAP diluted net earnings per share growth in the range of eight to ten "
            "percent")
sales("Q3 FY21", 2021, "P&G maintained its outlook for fiscal 2021 all-in and organic sales growth in the range of five to six percent", [5, 6],
      "P&G maintained its outlook for fiscal 2021 all-in and organic sales growth in the range of five to six percent", [5, 6])
# fiscal 2022
B21 = "FY21 core EPS $5.66 (the release)"
for qq, oq, sq in (("Q4 FY21", "The Company expects organic sales growth also in the range of two to four percent.",
                    "P&G expects fiscal year 2022 all-in sales growth in the range of two to four percent versus the prior fiscal year."),
                   ("Q1 FY22", "The Company also maintained its outlook for organic sales growth in the range of two to four percent.",
                    "P&G continues to expect fiscal year 2022 all-in sales growth in the range of two to four percent versus the prior fiscal "
                    "year.")):
    core_growth(qq, 2022, "Core earnings per share growth for fiscal 2022 is expected to be in the range of three to six percent", 3, 6, 5.66,
                B21, [6, 9], 5.50, "P&G expects fiscal 2022 GAAP diluted net earnings per share growth in the range of six to nine percent")
    sales(qq, 2022, oq, [2, 4], sq, [2, 4])
guides.sort(key=lambda g: g["published"])
ww = lambda n: WORDN.get(abs(n), str(abs(n)))
for g in guides:      # each range's figures in its own words
    t = g["quote"].lower()
    for key in ("org_pct", "sales_pct"):
        if key in g:
            lo, hi = g[key]
            ok = lambda n: (ww(n) in t or f"{abs(n)}%" in t or (n == 0 and ("in line" in t or "in-line" in t or "flat" in t)))
            assert ok(lo) and ok(hi), (g["doc"], g["quote"])
            assert (lo < 0) == ("down" in t), (g["doc"], g["quote"])
    if "eps_growth" in g:
        lo, hi = g["eps_growth"]
        assert ww(lo) in t and ww(hi) in t, (g["doc"], g["quote"])
        assert g["eps_guide"] == [round(g["growth_base"] * (1 + lo / 100), 4), round(g["growth_base"] * (1 + hi / 100), 4)]
        assert not ("down" in t or "decrease" in t), (g["doc"], g["quote"])
        gl_, gh_ = g["gaap_growth"]
        gq = g["gaap_quote"].lower()
        assert all(f"{abs(x)}%" in gq or ww(x) in gq for x in (gl_, gh_)), g["doc"]
        assert (gl_ < 0) == ("decrease" in gq), g["doc"]
        assert f"${g['growth_base']:.2f}" in g["growth_note"]
        if f"${g['growth_base']:.2f}" in G.norm(relf[g["doc"].split(" release")[0]].text) and "versus" in t:
            assert f"${g['growth_base']:.2f}" in g["quote"] or "fiscal 20" in t, g["doc"]
    assert S_PUB(g["source"]) <= g["published"], g["doc"]
# each core growth range names its base in its own release ('versus fiscal 2017 Core EPS of $3.92' and so on), or the release before it
for g in guides:
    if g["kind"] == "eps":
        txt = G.norm(relf[g["doc"].split(" release")[0]].text)
        assert f"${g['gaap_base']:.2f}" in txt or g["gaap_base"] in (3.67, 1.43), g["doc"]

# ── dividends: the quarterly rate from the first filing that states it ──
dividends = []
for acc, rate in [("0000080424-18-000021", 0.7172), ("0000080424-19-000023", 0.7459), ("0000080424-20-000026", 0.7907),
                  ("0000080424-21-000046", 0.8698)]:
    t = F(acc)
    qt = f"declared an increased quarterly dividend of ${rate:g} per share"
    s_ = add_source(("div", acc), acc, "P&G 8-K: quarterly dividend declaration (Item 7.01)", "the quarterly dividend rate")
    dividends.append({"published": S_PUB(s_), "quarterly": rate, "source": s_,
                      "note": f"${rate:g} a quarter, ${rate * 4:.4g} a year: '{t.quote(qt)}'"})

# ── assemble: every earlier fact unchanged (asserted), the new ones appended ──
new = copy.deepcopy(old)
new["_doc"] = ("Point-in-time fact sheet for PG retrospectives (retro/build_pg.py): The Procter & Gamble Company (NYSE: PG). Generated by "
               "retro/generators/pg/gen_pg.py (2008-2009), gen_pg_1013.py (2010-2013), gen_pg_1417.py (2014-2017) and gen_pg_1821.py "
               "(2018-2021) from the company's SEC filings; do not edit by hand.")
new["sources"].update(sources)
new["history_vintages"] += vintages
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
with open(os.path.join(R, "checklist_pg_1821.json"), "w", encoding="utf-8") as fh:
    json.dump(G.CHECK, fh, ensure_ascii=False, indent=1)
print(f"{out}: +{len(prints)} prints, +{len(vintages)} vintages, +{len(guides)} guides, +{len(dividends)} dividends, +{len(sources)} sources; "
      f"{sum(map(len, G.CHECK.values()))} strings for verbatim.py")
for p in prints:
    print(p["quarter"], p["published"], p["sales_pct"], p["org_pct"], p["vol_pct"], p["gm_bp"], p["opm_bp"], p["eps_q"], p["eps_q_prior"],
          p["diluted_shares_m"], p.get("fy_actual", {}).get("eps", ""))
for v in vintages:
    print(v["fy_label"], v["published"], v["eps_normalized"], v["diluted_shares_m"], v["prev_fy_op_margin"])
for g in guides:
    print(g["published"], g["fy"], g["kind"], g.get("eps_guide") or g.get("org_pct") or g.get("sales_pct") or "", g["doc"])
