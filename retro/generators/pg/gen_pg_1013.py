#!/usr/bin/env python3
"""Extend retro/facts/PG.json with 2010-2013 (filings accepted 2010-01-01 to 2013-12-31), asserting that every earlier fact is
unchanged. Same discipline as gen_pg.py (whose row readers it imports): each raw figure is read from its own labelled row (the row text
is kept in the fact and written to the verbatim checklist), every rate, margin and change is computed, and every quote is asserted present
in its own filing word for word. Only filings accepted on or before 2013-12-31 are read. The downloads (keep them outside the repo, e.g.
the session scratchpad), beside the ones gen_pg.py lists:

    python3 retro/tools/edgar.py index 80424 <dir>
    python3 retro/tools/edgar.py fetch 80424 <dir> --from 2007-01-01 --to 2014-01-31 --forms 8-K 8-K/A 10-K 10-K/A 10-Q

    python3 -I retro/generators/pg/gen_pg_1013.py --filings <dir> [--facts-in <2008-2009 sheet>] [--out retro/facts/PG.json]
    python3 -I retro/tools/verbatim.py <dir>/checklist_pg_1013.json

--facts-in is the 2008-2009 sheet gen_pg.py writes (default: retro/facts/PG.json, which must then hold 2008-2009 only). What the batch
reads and decides is in retro/README.md, "PG 2010-2013". In short: five history vintages (the 8-K of 2010-01-29 recasting the FY2009
10-K for the pharmaceuticals sale, and the FY2010-FY2013 10-Ks; each 10-K's six-year financial summary, the earlier years carried from
the latest earlier vintage), each year at the company's core EPS where a filing on the vintage's basis prints it (each 10-K's three-year
Core EPS table), three restatements (FY2011 core EPS without Snacks from the Q3 FY12 release, its net sales from the Q4 FY12 release,
FY2009 core EPS without Snacks from the 8-K of 2013-09-04), sixteen prints (Q2 FY10 to Q1 FY14; Q1 FY12's figures from its 10-Q, the
release printing no statements), the EPS, organic sales and net sales guides of the releases and the guidance 8-Ks, and four dividend
increases.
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
START, CUT = "2010-01-01", "2013-12-31"
ROWS = {r[3]: r for r in json.load(open(os.path.join(R, "allrows.json")))}
chart = retro_tool.chart("PG")
off = chart["meta"]["gmtoffset"]
TDAYS = sorted({dt.datetime.fromtimestamp(t + off, dt.timezone.utc).date().isoformat()
                for t, c in zip(chart["timestamp"], chart["indicators"]["quote"][0]["close"]) if c is not None})
old = json.load(open(A.facts_in or os.path.join(REPO, "retro", "facts", "PG.json"), encoding="utf-8"))
assert all(s["published"] <= "2009-12-31" for s in old["sources"].values()), "--facts-in must be the 2008-2009 sheet"
F = lambda acc, pat="*.rows.txt": G.Filing(R, acc, pat)
g1, mg, pct = G.g1, G.mg, G.pct
NUMW = G.NUMW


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
OLD_SID = {v["url"]: k for k, v in old["sources"].items()}
S_8K_0909 = old["restatements"][1]["source"]       # the 8-K of 2009-09-10: FY2009 core EPS without the pharmaceuticals business
assert old["sources"][S_8K_0909]["published"] == "2009-09-10" and old["restatements"][1]["eps"] == {"2009": 3.47}
S_K09 = OLD_SID[G.acc_url("0001193125-09-175986")]  # the FY2009 10-K (its Item 1A words for the recast vintage)

# ── the prints: Q2 FY10 to Q1 FY14 (8-K Item 2.02, Exhibit 99; Q1 FY12's statements from its 10-Q) ──
REL = [  # quarter, fiscal year, quarter number, release accession, period, (row regex, column) of the quarter's organic sales growth
    ("Q2 FY10", 2010, 2, "0000080424-10-000007", "October - December 2009", r"^Total P&G \| 6% \| -2% \| 1% \| 5%$"),
    ("Q3 FY10", 2010, 3, "0000080424-10-000028", "January - March 2010", r"^Total P&G \| 7% \| -3% \| 0% \| 4%$"),
    ("Q4 FY10", 2010, 4, "0000080424-10-000036", "April - June 2010", r"^Total P&G \(Apr – Jun ’10\) \| 5% \| -1% \| 0% \| 4%$"),
    ("Q1 FY11", 2011, 1, "0000735244-10-000006", "July - September 2010", r"^Total P&G \| 2% \| 3% \| -1% \| 4%$"),
    ("Q2 FY11", 2011, 2, "0000735244-11-000007", "October - December 2010", r"^Total P&G \| 2% \| 2% \| -1% \| 3%$"),
    ("Q3 FY11", 2011, 3, "0000735244-11-000020", "January - March 2011", r"^Total P&G \| 5% \| -1% \| 0% \| 4%$"),
    ("Q4 FY11", 2011, 4, "0000735244-11-000030", "April - June 2011", r"^Total P&G \| 10% \| -5% \| 0% \| 5%$"),
    ("Q1 FY12", 2012, 1, "0000080424-11-000036", "July - September 2011", r"^Total P&G \| 9% \| -5% \| 0% \| 4%$"),
    ("Q2 FY12", 2012, 2, "0000080424-12-000009", "October - December 2011", r"^Total P&G \| 4% \| 0% \| 0% \| 4%$"),
    ("Q3 FY12", 2012, 3, "0000080424-12-000036", "January - March 2012", r"^Total P&G \| 2% \| 1% \| 0% \| 3%$"),
    ("Q4 FY12", 2012, 4, "0000080424-12-000057", "April - June 2012", r"^Total P&G \| -1% \| 4% \| 0% \| 3%$"),
    ("Q1 FY13", 2013, 1, "0000080424-12-000088", "July - September 2012", r"^Total P&G \| -4% \| 6% \| 0% \| 2%$"),
    ("Q2 FY13", 2013, 2, "0000080424-13-000006", "October - December 2012", r"^Total P&G \| 2% \| 1% \| 0% \| 3%$"),
    ("Q3 FY13", 2013, 3, "0000080424-13-000026", "January - March 2013", r"^Total P&G \| 2% \| 1% \| 0% \| 3%$"),
    ("Q4 FY13", 2013, 4, "0000080424-13-000054", "April - June 2013", r"^Total P&G \| 2% \| 2% \| 0% \| 4%$"),
    ("Q1 FY14", 2014, 1, "0000080424-13-000082", "July - September 2013", r"^Total P&G \| 2% \| 2% \| 0% \| 4%$"),
]
# the quarter's diluted EPS from continuing operations: (row regex, the header line it follows, or None)
EPS_ROW = {q: (r"^DILUTED NET EARNINGS - CONTINUING OPERATIONS \|", None)
           for q in ("Q2 FY10", "Q3 FY10", "Q4 FY10", "Q1 FY11", "Q2 FY11", "Q3 FY11", "Q4 FY11", "Q2 FY13")}
EPS_ROW.update({q: (r"^EARNINGS FROM CONTINUING OPERATIONS \|", r"^DILUTED NET EARNINGS PER COMMON SHARE( \(1\))?:")
                for q in ("Q3 FY12", "Q4 FY12", "Q1 FY13", "Q3 FY13", "Q4 FY13")})
EPS_ROW.update({"Q1 FY12": (r"^DILUTED NET EARNINGS \|", None), "Q2 FY12": (r"^DILUTED NET EARNINGS \|", None),
                "Q1 FY14": (r"^DILUTED NET EARNINGS PER COMMMON SHARE \|", None)})
NO_DISC = {"Q1 FY12", "Q2 FY12", "Q1 FY14"}     # no discontinued operation in the quarter or its year-ago column (as the statement shows)
NEXT = {1: ("Q2", "late January"), 2: ("Q3", "late April"), 3: ("Q4", "early August"), 4: ("Q1", "late October")}
Q1FY12_10Q = "0000080424-11-000043"
# the core EPS of the fiscal year in each Q4 release (the ACN rule): (row regex, the year's figure)
Q4_CORE = {"Q4 FY10": (r"^Core EPS \| 3\.91 to \$4\.01 \| 3\.67 \| 3\.47$", 3.67),
           "Q4 FY11": (r"^Core EPS \| \$4\.17 to \$4\.33 \| \$3\.95 \| \$3\.67$", 3.95),
           "Q4 FY12": (r"^Core EPS \| \$3\.80 to \$4\.00 \| \$3\.85 \| \$3\.87$", 3.85),
           "Q4 FY13": (r"^Core EPS \| \$4\.05 \| \$3\.85$", 4.05)}

prints, relf, relsrc = [], {}, {}
for quarter, fy, q, acc, period, org_rx in REL:
    rel_day, rel_when = pub(acc)
    f = F(acc, "EX-99*.rows.txt")
    relf[quarter] = f
    src = add_source(("rel", quarter), acc, f"P&G {quarter} results ({period}; 8-K Item 2.02, Exhibit 99)",
                     f"{quarter}: " + ("organic sales growth" if quarter == "Q1 FY12" else
                                       "net sales, organic sales growth and organic volume, gross margin, operating income, diluted EPS and "
                                       "shares" + (", the fiscal year and its core EPS" if q == 4 else "")) + "; the guidance paragraphs")
    relsrc[quarter] = src
    fs = f
    if quarter == "Q1 FY12":     # the release prints no statements: the 10-Q (after the close the same day) has them
        fs = F(Q1FY12_10Q, "10-Q__*.rows.txt")
        f.quote("Diluted net earnings per share was $1.03, an increase of one percent.")
        src10q = add_source(("10-Q", quarter), Q1FY12_10Q, "P&G Q1 FY12 10-Q (July - September 2011)",
                            "Q1 FY12: net sales, gross margin, operating income, diluted EPS and shares, the organic volume (the net sales "
                            "change drivers table); the release of the same morning prints no statements")
    i0 = max(i for i, ln in enumerate(fs.lines) if re.match(r"^NET SALES \| \$?\s?[\d,]{5,} \|", ln))
    rows, v = {}, {}
    for k, rx in {"sales": r"^NET SALES \|", "cogs": r"^COST OF PRODUCTS SOLD \|", "oi": r"^OPERATING INCOME \|",
                  "ebt": r"^EARNINGS (FROM CONTINUING OPERATIONS )?BEFORE INCOME TAXES \| \$?\s?[\d,]{4,}",
                  "tax": r"^INCOME TAXES( ON CONTINUING OPERATIONS)? \|",
                  "shares": r"^(AVERAGE DILUTED SHARES OUTSTANDING|DILUTED WEIGHTED AVERAGE COMMON SHARES OUTSTANDING) \|"}.items():
        rows[k], v[k] = fs.row(rx, i0)
    erx, ehdr = EPS_ROW[quarter]
    j = i0 if ehdr is None else next(i for i, ln in enumerate(fs.lines) if i > i0 and re.match(ehdr, ln))
    rows["eps"], v["eps"] = fs.row(erx, j)
    if quarter not in NO_DISC:
        assert any(re.match(r"^(DILUTED NET EARNINGS - )?(EARNINGS FROM )?DISCONTINUED OPERATIONS \|", ln) for ln in fs.lines[i0:]), quarter
    else:
        assert not any("DISCONTINUED OPERATIONS" in ln for ln in fs.lines[i0:i0 + 40]), quarter
    nper = 2 if q == 1 else 4
    for k in v:
        assert len(v[k]) >= nper, (quarter, k, rows[k])
    gm_rows = [ln for ln in fs.lines[i0:i0 + 6] if re.match(r"^GROSS (MARGIN|PROFIT) \| \$?\s?[\d,]{5,}", ln)]
    gm = [v["sales"][i] - v["cogs"][i] for i in range(nper)]
    if gm_rows:      # where the statement prints gross margin (profit) in dollars, it is net sales less cost of products sold
        assert G.nums(gm_rows[0])[:nper] == gm, (quarter, gm_rows[0], gm)
        G.record(fs.files, gm_rows[0])
    org_row, _ = f.row(org_rx)
    org = G.pcts(org_row)[3]
    assert G.pcts(org_row)[0] == round(v["sales"][0] / v["sales"][1] * 100 - 100), (quarter, "organic table's net sales growth")
    vrows = [ln for ln in fs.lines if re.match(r"^(TOTAL COMPANY|Total Company)( \| [+-]?\d+%){6,7}$", ln)]
    vol_row = vrows[0]
    G.record(fs.files, vol_row)
    vp = G.pcts(vol_row)
    vol, rep = vp[1], vp[-1]
    assert round(v["sales"][0] / v["sales"][1] * 100 - 100) == rep, (quarter, "the table's net sales growth and the statements differ")
    hdr = fs.lines[fs.lines.index(vol_row) - 14: fs.lines.index(vol_row)]
    assert any("Divestitures" in h for h in hdr), (quarter, "the volume columns")
    pday = pub(Q1FY12_10Q)[0] if quarter == "Q1 FY12" else rel_day
    psrc = src10q if quarter == "Q1 FY12" else src
    raw = {"sales_m": v["sales"][0], "sales_prior_m": v["sales"][1], "gm_m": gm[0], "gm_prior_m": gm[1],
           "oi_m": v["oi"][0], "oi_prior_m": v["oi"][1], "eps_q": v["eps"][0], "eps_q_prior": v["eps"][1],
           "dil_sh_m": v["shares"][0], "org_pct": org, "vol_pct": vol, "sales_pct_stated": rep}
    nq, nmonth = NEXT[q]
    p = {"quarter": quarter, "fy": fy, "q": q, "published": pday, "source": psrc, "release": rel_day, "period": period,
         "release_time": (f"8-K {rel_when}: public before that day's open" if quarter != "Q1 FY12" else
                          f"10-Q {pub(Q1FY12_10Q)[1]} (the release of {rel_day}, {rel_when}, prints no statements; its organic sales "
                          f"growth is public from that morning)"),
         "raw": raw, "rows": {**rows, "organic": org_row, "volume": vol_row},
         "sales_b": round(raw["sales_m"] / 1000, 3), "sales_pct": g1(raw["sales_prior_m"], raw["sales_m"]),
         "org_pct": float(org), "vol_pct": float(vol),
         "gm": mg(raw["gm_m"], raw["sales_m"]),
         "gm_bp": round((mg(raw["gm_m"], raw["sales_m"]) - mg(raw["gm_prior_m"], raw["sales_prior_m"])) * 100, 1),
         "opm": mg(raw["oi_m"], raw["sales_m"]),
         "opm_bp": round((mg(raw["oi_m"], raw["sales_m"]) - mg(raw["oi_prior_m"], raw["sales_prior_m"])) * 100, 1),
         "eps_q": raw["eps_q"], "eps_q_prior": raw["eps_q_prior"], "diluted_shares_m": raw["dil_sh_m"],
         "next_print": f"{nq} FY{(fy + (1 if q == 4 else 0)) % 100:02d} print ({nmonth})"}
    if quarter == "Q1 FY12":
        p["figures_source"] = (f"the statements, shares and the net sales change drivers table from the Q1 FY12 10-Q ({src10q}); the "
                               f"organic sales reconciliation from the release ({src}, {rel_day})")
    disc = "" if quarter in NO_DISC else "; continuing operations, the year-ago quarter as the filing restates it"
    p["sales_note"] = f"net sales ${raw['sales_m']:,.0f}M vs ${raw['sales_prior_m']:,.0f}M a year earlier ({rep:+d}% as reported, the " \
                      f"{'10-Q' if quarter == 'Q1 FY12' else 'release'}'s table){disc}"
    p["org_note"] = f"organic sales {org:+d}% and organic volume {vol:+d}% (the release's reconciliation and the sales information table)"
    p["margin_note"] = (f"gross margin {p['gm']:.2f}% ({p['gm_bp']:+.0f}bp), operating income ${raw['oi_m']:,.0f}M, a {p['opm']:.2f}% "
                        f"operating margin ({p['opm_bp']:+.0f}bp; GAAP, as the statement prints it)")
    p["eps_note"] = f"diluted ${raw['eps_q']:.2f} vs ${raw['eps_q_prior']:.2f}" + ("" if quarter in NO_DISC else " from continuing operations")
    if q == 4:
        crx, core = Q4_CORE[quarter]
        core_row = f.row(crx)[0]
        assert f"{core:.2f}" in core_row
        yr = {k: v[k][2] for k in ("sales", "cogs", "oi", "ebt", "tax", "eps", "shares")}
        yrp = {k: v[k][3] for k in ("sales",)}
        p["fy_actual"] = {
            "fy": fy, "fy_label": f"FY{fy % 100:02d}", "eps": core, "eps_gaap": yr["eps"],
            "revenue_usd_b": round(yr["sales"] / 1000, 3), "diluted_shares_m": yr["shares"], "margin": mg(yr["oi"], yr["sales"]),
            "margin_note": f"FY{fy % 100:02d} operating income ${yr['oi']:,.0f}M / net sales ${yr['sales']:,.0f}M ({quarter} release)",
            "pretax_margin": mg(yr["ebt"], yr["sales"]),
            "pretax_note": f"FY{fy % 100:02d} earnings before income taxes ${yr['ebt']:,.0f}M / net sales ${yr['sales']:,.0f}M ({quarter} release)",
            "gross_margin": mg(yr["sales"] - yr["cogs"], yr["sales"]), "tax_rate": round(yr["tax"] / yr["ebt"], 4),
            "tax_note": f"FY{fy % 100:02d} income taxes ${yr['tax']:,.0f}M / earnings before income taxes ${yr['ebt']:,.0f}M ({quarter} release)",
            "sales_growth": g1(yrp["sales"], yr["sales"]),
            "note": (f"the {quarter} release's fiscal year: core EPS ${core:.2f} (the company's figure, the ACN rule; diluted EPS from "
                     f"continuing operations ${yr['eps']:.2f}), net sales ${yr['sales']:,.0f}M, {yr['shares']:,.1f}M diluted shares (the 10-K "
                     f"replaces them)"),
            "core_rows": [core_row]}
    prints.append(p)

# ── restatements: a filing after a vintage that first prints a year on the later basis (core EPS without Snacks) ──
restatements = []
q3f12, q4f12 = relf["Q3 FY12"], relf["Q4 FY12"]
r1 = q3f12.row(r"^Core EPS \| \$3\.82 to \$3\.88 \| \$3\.87$")[0]
restatements.append({"published": S_PUB(relsrc["Q3 FY12"]), "source": relsrc["Q3 FY12"], "eps": {"2011": 3.87}, "rows": [r1],
                     "why": ("FY11 core EPS $3.87 without the Snacks business (discontinued from the Q3 FY12 release), as that release first "
                             "prints it; net sales unchanged, no filing restating the year's sales by that date"),
                     "note": q3f12.quote("Core EPS is expected to be in the range of $3.82 to $3.88, down one percent to in line versus a base "
                                         "period Core EPS of $3.87.")})
p4 = [p for p in prints if p["quarter"] == "Q4 FY12"][0]
r2 = q4f12.row(r"^Core EPS \| \$3\.80 to \$4\.00 \| \$3\.85 \| \$3\.87$")[0]
assert G.nums(p4["rows"]["sales"])[3] == 81104
restatements.append({"published": p4["release"], "source": relsrc["Q4 FY12"], "eps": {"2011": 3.87}, "revenue_usd_b": {"2011": 81.104},
                     "rows": [r2, p4["rows"]["sales"]],
                     "why": ("FY11 core EPS $3.87 and net sales from continuing operations $81,104M without the Snacks business, as the Q4 "
                             "FY12 release first prints the year's sales, until the FY2012 10-K"),
                     "note": "the release's fiscal-year columns"})
fb = F("0000080424-13-000065", "EX-99*.rows.txt")
sb = add_source(("8-K", "2013-09-04"), "0000080424-13-000065",
                "P&G 8-K: Barclays Back to School Conference, the non-GAAP reconciliation (Item 7.01)",
                "FY2009 core EPS without the Snacks business; FY2014 organic sales estimate (as published, unchanged)")
r3 = fb.row(r"^Core EPS \| \$4\.05 \| \$3\.85 \| \$3\.87 \| \$3\.61 \| \$3\.43$")[0]
r3a = fb.row(r"^Diluted Net Earnings Per Share - Continuing Operations \| \$3\.86 \| \$3\.12 \| \$3\.85 \| \$3\.47 \| \$3\.35$")[0]
restatements.append({"published": S_PUB(sb), "source": sb, "eps": {"2009": 3.43}, "rows": [r3a, r3],
                     "why": ("FY09 core EPS $3.43 without the Snacks business, as the 8-K of 2013-09-04 first prints it (the core EPS "
                             "tables of the FY2012 and FY2013 10-K start with 2010); FY2008 keeps its diluted EPS from continuing operations, no filing "
                             "printing its core figure without Snacks"),
                     "note": "the conference reconciliation's fiscal-year columns, FY 2013 to FY 2009"})

# ── history vintages: the recast 8-K of 2010-01-29 and the FY2010-FY2013 10-Ks ──
VINT = [  # key, accession, document pattern, fiscal year, basis label, title
    ("8-K 2010-01-29", "0001193125-10-017029", "EX-99.2__*.rows.txt", 2009, "pharma",
     "P&G 8-K: the FY2009 10-K's MD&A and financial statements revised for the pharmaceuticals business as a discontinued operation "
     "(Item 8.01)"),
    ("10-K 2010", "0001193125-10-188769", "EX-13__*.rows.txt", 2010, "pharma", "P&G FY2010 10-K (Exhibit 13, the annual report)"),
    ("10-K 2011", "0000080424-11-000014", "EX-13__*.rows.txt", 2011, "pharma", "P&G FY2011 10-K (Exhibit 13, the annual report)"),
    ("10-K 2012", "0000080424-12-000063", "10-K__*.rows.txt", 2012, "snacks", "P&G FY2012 10-K"),
    ("10-K 2013", "0000080424-13-000063", "10-K__*.rows.txt", 2013, "snacks", "P&G FY2013 10-K"),
]
# core EPS by basis: year -> (figure, source key, the row) from each filing that prints it; the latest public by the vintage wins
CORE_TABLE = {  # key: (accession, pattern, basis, row regex, {year: figure})
    "10-K 2010": ("0001193125-10-188769", "EX-13__*.rows.txt", "pharma", r"^CORE EPS \| 3\.67 \| 3\.47 \| 3\.26$",
                  {2010: 3.67, 2009: 3.47, 2008: 3.26}),
    "10-K 2011": ("0000080424-11-000014", "EX-13__*.rows.txt", "pharma", r"^CORE EPS \| 3\.95 \| 3\.67 \| 3\.47$",
                  {2011: 3.95, 2010: 3.67, 2009: 3.47}),
    "10-K 2012": ("0000080424-12-000063", "10-K__*.rows.txt", "snacks", r"^CORE EPS \| 3\.85 \| 3\.87 \| 3\.61$",
                  {2012: 3.85, 2011: 3.87, 2010: 3.61}),
    "10-K 2013": ("0000080424-13-000063", "10-K__*.rows.txt", "snacks", r"^CORE EPS \| 4\.05 \| 3\.85 \| 3\.87$",
                  {2013: 4.05, 2012: 3.85, 2011: 3.87}),
}
GAAP_ROW = {"10-K 2010": r"^Diluted Net Earnings Per Share — Continuing Operations \| 3\.53 \| 3\.39 \| 3\.40$",
            "10-K 2011": r"^Diluted Net Earnings Per Share - Continuing Operations \| 3\.93 \| 3\.53 \| 3\.39$",
            "10-K 2012": r"^Diluted Net Earnings Per Share - Continuing Operations \| 3\.12 \| 3\.85 \| 3\.47$",
            "10-K 2013": r"^Diluted net earnings per share - continuing operations \| 3\.86 \| 3\.12 \| 3\.85$"}
BUSINESS = {"pharma": ("consumer products: Beauty, Grooming, Health Care, Snacks and Pet Care, Fabric Care and Home Care, Baby Care and "
                       "Family Care (the coffee business separated in November 2008, the pharmaceuticals business sold in October 2009)"),
            "snacks": ("consumer products: Beauty, Grooming, Health Care, Fabric Care and Home Care (with Pet Care), Baby Care and Family "
                       "Care (the Snacks business sold in May 2012)")}
WHY2 = {"pharma": "The markets in which our products are sold are highly competitive.",
        "snacks": "The consumer products industry is highly competitive."}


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
        m = re.match(r"^([A-Z][A-Z ,]+?)\s?(\(1\))? \| %d \| ([\d,]+) \|" % fy, ln)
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


vintages = []
prev = old["history_vintages"][-1]
assert prev["fy_label"] == "FY09"
core_pub = {}     # basis -> {year: (figure, source, row, published)}
core_pub["pharma"] = {2009: (3.47, S_8K_0909, "Core Earnings Per Share | $3.47 | $3.44 to $3.59", "2009-09-10")}
core_pub["snacks"] = {}
for key, acc, pat, fy, basis, title in VINT:
    f = F(acc, pat)
    day, _ = pub(acc)
    s = add_source(("vint", key), acc, title, "the six-year financial summary, the statements of earnings and cash flows, the EPS note"
                   + (" and the core EPS table" if key in CORE_TABLE else "") + "; history vintage")
    sm, srows = summary(f, fy)
    if key in CORE_TABLE:
        cacc, cpat, cb, crx, cyrs = CORE_TABLE[key]
        assert (cacc, cb) == (acc, basis)
        crow = f.row(crx)[0]
        grow = f.row(GAAP_ROW[key])[0]
        for y, c in cyrs.items():
            core_pub[basis][y] = (c, s, crow, day)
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
    core_used = []
    for y in in_sum:       # the company's core EPS where a filing on the vintage's basis public by its date prints it (the ACN rule)
        c = core_pub[basis].get(y)
        if c and c[3] <= day:
            eps_n[str(y)], esrc[str(y)] = c[0], c[1]
            core_used.append(f"FY{y % 100:02d} ${c[0]:.2f} (GAAP ${sm['eps'][y]:.2f})")
    gap = max(abs(eps_n[str(y)] - eps_g[str(y)]) / eps_g[str(y)] for y in in_sum)
    assert gap < 0.5, (key, gap)       # no year near the AAPL FY2002 test or its mirror
    # diluted shares: each year from the latest EPS note that reports it (three years each), the earlier years carried
    shl, shv = f.row(r"^DILUTED WEIGHTED AVERAGE COMMON SHARES OUTSTANDING \|")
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
    body = F("0001193125-09-175986", "*.rows.txt") if key == "8-K 2010-01-29" else F(acc, "10-K__*.rows.txt")
    why1 = body.quote("We are a consumer products company and rely on continued global demand for our brands and products.")
    why2 = body.quote(WHY2[basis] if key != "8-K 2010-01-29" else "Our market environment is highly competitive, with global, regional "
                      "and local competitors.")
    for word in ("cyclical", "cyclicality"):
        assert word not in (body.text + f.text).lower(), (key, word)
    wsrc = f"the FY{fy} 10-K" if key != "8-K 2010-01-29" else "the FY2009 10-K's Item 1A (the recast 8-K has none)"
    theme_note = None
    if fy >= 2012:          # CLOUD is live from 2012-10-30: what the vintage's 10-K says
        assert "cloud" not in body.text.lower() and "cloud" not in f.text.lower(), key
        theme_note = (f"the FY{fy} 10-K names no cloud computing (no 'cloud' in the filing): P&G's own filings give no reading that a "
                      "registry theme covers its business")
    seam = {"8-K 2010-01-29": ("FY2004-FY2009 from the 8-K's six-year financial summary (continuing operations, the coffee and "
                               "pharmaceuticals businesses discontinued), FY2000-FY2003 from the FY2009 10-K (the coffee business out, the "
                               "pharmaceuticals business in: a seam)"),
            "10-K 2010": ("FY2005-FY2010 from the 10-K's six-year financial summary (continuing operations), FY2004 from the 8-K of "
                          "2010-01-29 and FY2001-FY2003 from the FY2009 10-K (the pharmaceuticals business in: a seam)"),
            "10-K 2011": ("FY2006-FY2011 from the 10-K's six-year financial summary, FY2005 from the FY2010 10-K, FY2004 from the 8-K "
                          "of 2010-01-29 and FY2002-FY2003 from the FY2009 10-K (the pharmaceuticals business in: a seam)"),
            "10-K 2012": ("FY2007-FY2012 from the 10-K's six-year financial summary (continuing operations, the Snacks business "
                          "discontinued), FY2003-FY2006 carried from the earlier vintages (the Snacks business in, and FY2003 the "
                          "pharmaceuticals business too: seams)"),
            "10-K 2013": ("FY2008-FY2013 from the 10-K's six-year financial summary (continuing operations, the Snacks business "
                          "discontinued), FY2004-FY2007 carried from the earlier vintages (FY2007 without Snacks from the FY2012 10-K, "
                          "FY2004-FY2006 with it: a seam)")}[key]
    ccrow = core_pub[basis]
    vint = {
        "published": day, "sources": [s], "company": "The Procter & Gamble Company", "exchange": "NYSE", "symbol": "PG",
        "business_line": BUSINESS[basis], "fy_label": f"FY{fy % 100:02d}", "fiscal_year_ends": {str(y): f"{y}-06-30" for y in yrs},
        "eps_normalized": eps_n, "eps_gaap": eps_g, "eps_sources": esrc, "eps_excluded": {},
        "revenue_usd_b": rev, "revenue_sources": rsrc, "diluted_shares_m": sh, "shares_sources": ssrc,
        "pe_window_start": "1997-07-01", "op_margins": opm,
        "prev_fy_op_margin": mg(ov_[0], sv[0]),
        "prev_fy_op_margin_note": f"FY{fy % 100:02d} operating income ${ov_[0]:,.0f}M / net sales ${sv[0]:,.0f}M ({title.split(' (')[0].replace('P&G ', '')})",
        "check_pretax_margin": mg(ev[0], sv[0]),
        "check_pretax_note": f"FY{fy % 100:02d} earnings from continuing operations before income taxes ${ev[0]:,.0f}M / net sales ${sv[0]:,.0f}M",
        "tax_rate": round(xv[0] / ev[0], 4),
        "tax_note": f"FY{fy % 100:02d} income taxes on continuing operations ${xv[0]:,.0f}M / earnings before income taxes ${ev[0]:,.0f}M",
        "prev_fy_sales_growth": g1(sv[1], sv[0]), "gross_margin": mg(sv[0] - cg[0], sv[0]),
        "normalization": ("diluted EPS from continuing operations, " + seam + "; at the company's core EPS where a filing on the vintage's "
                          "basis public by its date prints it (the ACN rule): " + (", ".join(core_used) if core_used else "none")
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
        "rows": {"summary": srows, "core": [ccrow[y][2] for y in sorted(ccrow) if y in in_sum and ccrow[y][3] <= day],
                 "sales": st["sales"][0], "oi": st["oi"][0], "ebt": st["ebt"][0], "tax": st["tax"][0], "cogs": st["cogs"][0],
                 "cfo": ol, "capex": cl, "buyback": tl, "shares": shl},
    }
    for k_ in ("eps_normalized", "eps_gaap", "eps_sources", "revenue_usd_b", "revenue_sources", "op_margins", "diluted_shares_m",
               "shares_sources"):
        vint[k_] = dict(sorted(vint[k_].items()))
    if theme_note:
        vint["theme_note"] = theme_note
    vintages.append(vint)
    prev = vint

# the Q4 prints' core EPS must be the year's figure the next 10-K prints (asserted), and the restatements the later 10-Ks'
for p in prints:
    if p["q"] == 4:
        assert core_pub["snacks" if p["fy"] >= 2012 else "pharma"][p["fy"]][0] == p["fy_actual"]["eps"], p["quarter"]
assert core_pub["snacks"][2011][0] == 3.87

# ── guides ──
guides = []
E8 = {}
for key, acc, title, sup in [
        ("2010-02-18", "0000080424-10-000014", "P&G 8-K: CAGNY conference, fiscal 2010 outlook (Item 7.01)", "FY2010 EPS guidance confirmed"),
        ("2011-11-03", "0000080424-11-000047", "P&G 8-K: fiscal 2012 guidance update (Item 7.01)", "FY2012 EPS and net sales guidance"),
        ("2012-02-15", "0000080424-12-000022", "P&G 8-K: the Snacks sale to Kellogg, fiscal 2012 EPS guidance (Item 7.01)",
         "FY2012 diluted EPS guidance with and without the Snacks gain"),
        ("2012-02-23", "0000080424-12-000026", "P&G 8-K: CAGNY conference, the non-GAAP reconciliation (Item 7.01)",
         "FY2012 EPS guidance without Snacks; April - June 2012 organic sales estimate"),
        ("2012-06-20", "0000080424-12-000046", "P&G 8-K: Deutsche Bank conference, preliminary fiscal 2013 outlook (Item 7.01)",
         "April - June 2012 organic sales guidance; preliminary FY2013 organic sales guidance and EPS words"),
        ("2012-11-15", "0000080424-12-000094", "P&G 8-K: 2012 analyst meeting (Item 7.01)", "FY2013 EPS guidance confirmed"),
        ("2013-02-14", "0000080424-13-000014", "P&G 8-K: fiscal 2013 EPS guidance after the Venezuela devaluation (Item 7.01)",
         "FY2013 EPS guidance"),
        ("2013-02-21", "0000080424-13-000017", "P&G 8-K: CAGNY conference, the non-GAAP reconciliation (Item 7.01)",
         "FY2013 EPS guidance confirmed"),
        ("2013-05-14", "0000080424-13-000037", "P&G 8-K: Goldman Sachs conference, the non-GAAP reconciliation (Item 7.01)",
         "FY2013 EPS guidance confirmed"),
        ("2013-06-12", "0000080424-13-000045", "P&G 8-K: Deutsche Bank conference, the non-GAAP reconciliation (Item 7.01)",
         "FY2013 EPS guidance confirmed")]:
    s_ = add_source(("8-K", key), acc, title, sup)
    E8[key] = (S_PUB(s_), s_, f"8-K of {key}", F(acc, "EX-99*.rows.txt"))
E8["2013-09-04"] = (S_PUB(sb), sb, "8-K of 2013-09-04", fb)


def G_(kind, src_q, fy, quote, **kw):
    if isinstance(src_q, str):
        p = [x for x in prints if x["quarter"] == src_q][0]
        pb, src, doc, f = p["release"], relsrc[src_q], f"{src_q} release", relf[src_q]
    else:
        pb, src, doc, f = src_q
    g = {"kind": kind, "fy": fy, "published": pb, "source": src, "doc": doc, "quote": f.quote(quote), **kw}
    guides.append(g)
    return g


def gw(n):
    return NUMW.get(abs(n), str(abs(n)))


def eps_g(src_q, fy, quote, lo, hi, basis, gaap=None, gaap_quote=None, **kw):
    g = G_("eps", src_q, fy, quote, eps_guide=[lo, hi], basis=basis, **kw)
    if gaap:
        g["gaap_guide"] = gaap
        if gaap_quote:
            g["gaap_quote"] = (src_q if isinstance(src_q, tuple) else (0, 0, 0, relf[src_q]))[3].quote(gaap_quote)
    return g


# fiscal 2010
eps_g("Q2 FY10", 2010, "Core EPS guidance increased to $3.53 to $3.63, recognizing improvement in the underlying business.", 3.53, 3.63, "core",
      [4.02, 4.12], "The Company maintained its previously communicated diluted net earnings per share guidance of $4.02 to $4.12.")
G_("fy_org", "Q2 FY10", 2010, "The Company increased its expectations for organic sales growth by one percent to three to five percent versus "
   "previous guidance of two to four percent.", org_pct=[3, 5])
G_("fy_sales", "Q2 FY10", 2010, "Net sales growth is estimated to be three to six percent for fiscal year 2010.", sales_pct=[3, 6])
G_("q_org", "Q2 FY10", 2010, "Organic sales are expected to grow four to six percent.", quarter="Q3 FY10", org_pct=[4, 6])
eps_g(E8["2010-02-18"], 2010, "The company confirmed its fiscal year 2010 all-in GAAP EPS guidance range of $4.02 to $4.12 and its Core EPS "
      "range of $3.53 to $3.63.", 3.53, 3.63, "core", [4.02, 4.12])
eps_g("Q3 FY10", 2010, "Core EPS guidance increased to $3.62 to $3.68, up from $3.53 to $3.63, reflecting strengthening top line results and "
      "robust cost and productivity efforts.", 3.62, 3.68, "core", [4.06, 4.12],
      "The Company raised the low end of its guidance range for diluted net earnings per share by $0.04 to a range of $4.06 to $4.12.")
G_("fy_sales", "Q3 FY10", 2010, "Net sales growth is estimated to be three to five percent for fiscal year 2010.", sales_pct=[3, 5])
G_("q_org", "Q3 FY10", 2010, "Organic sales are expected to grow four to five percent.", quarter="Q4 FY10", org_pct=[4, 5])
# fiscal 2011
eps_g("Q4 FY10", 2011, "Diluted net earnings from continuing operations and Core EPS are expected to be in the range of $3.91 to $4.01, up 11 "
      "to 14 percent on a continuing operations basis and up seven to nine percent on a core basis.", 3.91, 4.01, "core",
      note="the same range for diluted EPS from continuing operations and core EPS")
G_("fy_org", "Q4 FY10", 2011, "Organic sales are estimated to grow four to six percent.", org_pct=[4, 6])
G_("fy_sales", "Q4 FY10", 2011, "Net sales are expected to increase two to four percent in fiscal 2011.", sales_pct=[2, 4])
G_("q_org", "Q4 FY10", 2011, "Organic sales are expected to grow three to five percent, reflecting continued, strong volume momentum, partially "
   "offset by mix and pricing.", quarter="Q1 FY11", org_pct=[3, 5])
eps_g("Q1 FY11", 2011, "Diluted net earnings per share from continuing operations and Core EPS are expected to be in the range of $3.91 to $4.01, "
      "up 11 to 14 percent on a continuing operations basis and up seven to nine percent on a core basis.", 3.91, 4.01, "core",
      note="the same range for diluted EPS from continuing operations and core EPS")
G_("fy_org", "Q1 FY11", 2011, "Organic sales are estimated to grow four to six percent.", org_pct=[4, 6])
G_("fy_sales", "Q1 FY11", 2011, "Net sales are expected to increase three to five percent in fiscal 2011.", sales_pct=[3, 5])
G_("q_org", "Q1 FY11", 2011, "Organic sales are expected to grow three to five percent, reflecting continued, strong volume momentum, partially "
   "offset by mix and pricing.", quarter="Q2 FY11", org_pct=[3, 5])
eps_g("Q2 FY11", 2011, "The Company maintained its guidance for Core EPS of $3.91 to $4.01, an increase of seven to nine percent.", 3.91, 4.01,
      "core", [3.89, 3.99], "Diluted net earnings per share from continuing operations are expected to be in the range of $3.89 to $3.99, up "
      "10 to 13 percent.")
G_("fy_org", "Q2 FY11", 2011, "The Company maintained its guidance for organic sales growth of four to six percent.", org_pct=[4, 6])
G_("fy_sales", "Q2 FY11", 2011, "Net sales are expected to increase three to five percent in fiscal 2011.", sales_pct=[3, 5])
G_("q_org", "Q2 FY11", 2011, "Organic sales are expected to grow four to six percent, reflecting solid volume growth and improving pricing "
   "trends.", quarter="Q3 FY11", org_pct=[4, 6])
eps_g("Q3 FY11", 2011, "Diluted net earnings per share from continuing operations are expected to be in the range of $3.89 to $3.94, and guidance "
      "for Core EPS is $3.91 to $3.96, an increase of seven to eight percent.", 3.91, 3.96, "core", [3.89, 3.94])
G_("fy_sales", "Q3 FY11", 2011, "Net sales are expected to increase four to five percent in fiscal 2011.", sales_pct=[4, 5])
G_("q_org", "Q3 FY11", 2011, "Organic sales are expected to grow four to six percent, reflecting solid volume growth and improving pricing "
   "trends.", quarter="Q4 FY11", org_pct=[4, 6])
# fiscal 2012
eps_g("Q4 FY11", 2012, "Diluted net earnings per share from continuing operations and Core EPS are expected to be in the range of $4.17 to $4.33, "
      "up six to 10 percent.", 4.17, 4.33, "core", note="the same range for diluted EPS from continuing operations and core EPS")
G_("fy_org", "Q4 FY11", 2012, "Organic sales are estimated to grow three to six percent.", org_pct=[3, 6])
G_("fy_sales", "Q4 FY11", 2012, "Net sales are expected to increase five to nine percent in fiscal 2012.", sales_pct=[5, 9])
G_("q_org", "Q4 FY11", 2012, "Organic sales are expected to grow two to four percent, reflecting modest volume growth with favorable pricing and "
   "mix.", quarter="Q1 FY12", org_pct=[2, 4])
eps_g("Q1 FY12", 2012, "Diluted net earnings per share from continuing operations and Core EPS are expected to be in the range of $4.17 to $4.33, "
      "up six to 10 percent versus a base period Core EPS of $3.95.", 4.17, 4.33, "core",
      note="the same range for diluted EPS from continuing operations and core EPS")
G_("fy_org", "Q1 FY12", 2012, "Net sales and organic sales are expected to increase three to six percent in fiscal 2012.", org_pct=[3, 6])
G_("fy_sales", "Q1 FY12", 2012, "Net sales and organic sales are expected to increase three to six percent in fiscal 2012.", sales_pct=[3, 6])
G_("q_org", "Q1 FY12", 2012, "Organic sales are expected to grow three to five percent, with continued benefit from pricing of three to four "
   "percent partially offset by unfavorable mix of one to two percent.", quarter="Q2 FY12", org_pct=[3, 5])
eps_g(E8["2011-11-03"], 2012, "The Company now expects Core EPS in the range of $4.15 to $4.33, up five to 10 percent compared to prior year core "
      "earnings per share of $3.95.", 4.15, 4.33, "core", [4.52, 4.83],
      "The Company updated its fiscal year 2012 outlook for all-in GAAP earnings per share to a range of $4.52 to $4.83, an increase of $0.35 "
      "to $0.50 per share from the previous range of $4.17 to $4.33.")
G_("fy_sales", E8["2011-11-03"], 2012, "P&G said it continues to expect sales growth of three percent to six percent for fiscal year 2012.",
   sales_pct=[3, 6])
eps_g("Q2 FY12", 2012, "Diluted net earnings per share is expected to be in the range of $3.85 to $4.08 and Core EPS in the range of $4.00 to "
      "$4.10, up one to four percent versus a base period Core EPS of $3.95.", 4.00, 4.10, "core", [3.85, 4.08])
G_("fy_org", "Q2 FY12", 2012, "Organic sales are expected to increase four to five percent.", org_pct=[4, 5])
G_("fy_sales", "Q2 FY12", 2012, "Net sales are expected to increase three to four percent in fiscal 2012.", sales_pct=[3, 4])
G_("q_org", "Q2 FY12", 2012, "Organic sales are expected to grow three to five percent, with continued benefit from pricing.",
   quarter="Q3 FY12", org_pct=[3, 5])
eps_g(E8["2012-02-15"], 2012, "Excluding the gain from the transaction, diluted net earnings per share is expected to be in the range of $3.30 to "
      "$3.43.", 3.30, 3.43, "ex_gain", [3.77, 3.93],
      "If the Pringles sale is completed within the current fiscal year, diluted net earnings per share is expected to be in the range of "
      "$3.77 to $3.93, including the one time gain of $0.47 to $0.50 per share.",
      note=E8["2012-02-15"][3].quote("The Company added that it plans to update Core EPS guidance for its third quarter and fiscal year as "
                                     "part of its presentation to investors at the Consumer Analyst Group of New York (CAGNY) Conference on "
                                     "Thursday, February 23."))
eps_g(E8["2012-02-23"], 2012, "Core EPS | $3.93 to $4.03 | $3.88", 3.93, 4.03, "core", [3.77, 3.93],
      "Diluted Net Earnings Per Share | $3.77 to $3.93 | $3.93")
G_("q_org", E8["2012-02-23"], 2012, "AMJ 12 (Estimate) | -1% to 2% | 5% to 4% | 0% | 4% to 6%", quarter="Q4 FY12", org_pct=[4, 6])
eps_g("Q3 FY12", 2012, "Core EPS is expected to be in the range of $3.82 to $3.88, down one percent to in line versus a base period Core EPS of "
      "$3.87.", 3.82, 3.88, "core", [3.63, 3.74], "Diluted net earnings per share is expected to be in the range of $3.63 to $3.74, which "
      "includes a gain of $0.47 to $0.50 on the sale of the Snacks business.")
G_("fy_org", "Q3 FY12", 2012, "Organic sales are expected to increase four percent.", org_pct=[4, 4])
G_("fy_sales", "Q3 FY12", 2012, "Net sales are expected to increase four percent in fiscal 2012.", sales_pct=[4, 4])
G_("q_org", "Q3 FY12", 2012, "Organic sales are expected to grow four to five percent, with continued benefit from pricing.",
   quarter="Q4 FY12", org_pct=[4, 5])
G_("q_org", E8["2012-06-20"], 2012, "For the April – June quarter, organic sales growth is now expected to be in the range of two to three percent, "
   "compared to a prior range of four to five percent.", quarter="Q4 FY12", org_pct=[2, 3])
# fiscal 2013
G_("fy_org", E8["2012-06-20"], 2013, "Organic sales are expected to increase in the range of two to four percent.", org_pct=[2, 4])
G_("eps_words", E8["2012-06-20"], 2013, "Core earnings per share are expected to be in-line to up mid-single digits percentage versus fiscal 2012 "
   "results.", why="words, no numeric range: no field (the ACN words rule)")
eps_g("Q4 FY12", 2013, "Core EPS is expected to be in the range of $3.80 to $4.00, consistent with the preliminary outlook provided by the "
      "Company.", 3.80, 4.00, "core", [3.61, 3.85], "Diluted net earnings per share are expected to be in the range of $3.61 to $3.85.")
G_("fy_org", "Q4 FY12", 2013, "Organic sales are expected to increase two to four percent.", org_pct=[2, 4])
G_("fy_sales", "Q4 FY12", 2013, "Net sales for fiscal 2013 are expected to be in line to down two percent versus the prior year, including a "
   "negative four percent impact from foreign exchange.", sales_pct=[-2, 0])
G_("q_org", "Q4 FY12", 2013, "Organic sales are expected to be in-line to up two percent.", quarter="Q1 FY13", org_pct=[0, 2])
eps_g("Q1 FY13", 2013, "The Company also maintained its core earnings per share guidance in the range of $3.80 to $4.00, down one percent to up "
      "four percent versus prior year core EPS of $3.85.", 3.80, 4.00, "core", [3.78, 4.02],
      "P&G raised its all-in GAAP earnings per share guidance by $0.17 per share to a range of $3.78 to $4.02, equating to growth of three "
      "percent to 10% versus prior year GAAP EPS of $3.66.")
G_("fy_org", "Q1 FY13", 2013, "P&G maintained its organic sales growth guidance in the range of two percent to four percent for the fiscal year.",
   org_pct=[2, 4])
G_("fy_sales", "Q1 FY13", 2013, "Foreign exchange is expected to reduce sales growth by two percent to three percent, resulting in guidance for "
   "all-in net sales growth of in-line to up one percent versus the prior year.", sales_pct=[0, 1])
G_("q_org", "Q1 FY13", 2013, "P&G is estimating organic sales growth in the range of one percent to three percent for the October – December "
   "quarter.", quarter="Q2 FY13", org_pct=[1, 3])
eps_g(E8["2012-11-15"], 2013, "Core EPS | $3.80 to $4.00 | $3.85", 3.80, 4.00, "core", [3.78, 4.02],
      "Diluted Net EPS–Continuing Operations | $3.78 to $4.02 | $3.12")
eps_g("Q2 FY13", 2013, "P&G increased its core earnings per share guidance for the year to $3.97 to $4.07, up three percent to up six percent "
      "versus prior year core EPS of $3.85, behind strong productivity improvement and resulting cost savings.", 3.97, 4.07, "core",
      [4.04, 4.14], "P&G also raised its all-in GAAP earnings per share guidance to a range of $4.04 to $4.14, equating to growth of 10 "
      "percent to 13 percent versus prior year GAAP EPS of $3.66.")
G_("fy_org", "Q2 FY13", 2013, "The Company is increasing its organic sales growth guidance to a range of three percent to four percent for the "
   "fiscal year from a previous range of two percent to four percent.", org_pct=[3, 4])
G_("fy_sales", "Q2 FY13", 2013, "Foreign exchange is expected to reduce sales growth by two percent, resulting in guidance for all-in net sales "
   "growth of up one percent to two percent versus the prior year.", sales_pct=[1, 2])
G_("q_org", "Q2 FY13", 2013, "P&G is estimating net and organic sales growth in the range of three percent to four percent for the January – "
   "March quarter.", quarter="Q3 FY13", org_pct=[3, 4])
eps_g(E8["2013-02-14"], 2013, "P&G adjusted its core earnings per share guidance for the year to a range of $3.94 to $4.04 from a prior range of "
      "$3.97 to $4.07 to reflect the $0.03 per share operating impact on core earnings.", 3.94, 4.04, "core", [3.92, 4.04],
      "On an all-in GAAP basis, P&G reduced its earnings per share guidance to a range of $3.92 to $4.04 from its prior outlook of $4.04 to "
      "$4.14 per share, reflecting the $0.03 operating impact and the $0.07 to $0.09 of one-time charges from balance sheet revaluation.")
eps_g(E8["2013-02-21"], 2013, "Core EPS | $3.94 to $4.04 | $3.85", 3.94, 4.04, "core", [3.92, 4.04],
      "Diluted Net Earnings Per Share - Continuing Operations | $3.92 to $4.04 | $3.12")
eps_g("Q3 FY13", 2013, "The Company is increasing the low end of the range of core earnings per share guidance for the year by $0.02 to $3.96 to "
      "$4.04, up three percent to up five percent versus prior year core EPS of $3.85, behind strong productivity improvement and resulting "
      "cost savings.", 3.96, 4.04, "core", [3.90, 3.98], "All-in earnings per share are expected to be in the range of $3.90 to $3.98, "
      "equating to growth of seven percent to nine percent versus prior year EPS of $3.66.")
G_("fy_org", "Q3 FY13", 2013, "P&G is maintaining its organic sales growth guidance of three percent to four percent for the fiscal year.",
   org_pct=[3, 4])
G_("fy_sales", "Q3 FY13", 2013, "Foreign exchange is expected to reduce sales growth by two percent, resulting in guidance for all-in net sales "
   "growth of one percent to two percent versus the prior year.", sales_pct=[1, 2])
G_("q_org", "Q3 FY13", 2013, "P&G is estimating organic sales growth in the range of three percent to four percent for the April – June quarter.",
   quarter="Q4 FY13", org_pct=[3, 4])
for k in ("2013-05-14", "2013-06-12"):
    eps_g(E8[k], 2013, "Core EPS | $3.96 to $4.04 | $3.85", 3.96, 4.04, "core", [3.90, 3.98],
          "Diluted Net Earnings Per Share - Continuing Operations | $3.90 to $3.98 | $3.12")
# fiscal 2014: core EPS growth stated in percent on the last full year's core EPS (the UPS 'eps_growth' rule)
for src_q, q_ in [("Q4 FY13", "Core earnings per share are expected to grow in the range of five percent to seven percent, equal to fiscal 2013 "
                   "growth at the low end of the range and within the Company’s long-term, annual growth objectives at the high end of "
                   "the range."),
                  ("Q1 FY14", "Core earnings per share are expected to grow five percent to seven percent for the fiscal year, and reported "
                   "earnings per share are expected to grow in the range of seven percent to nine percent.")]:
    gq = ("Reported earnings per share are expected to grow in the range of seven percent to nine percent, reflecting somewhat lower "
          "non-core restructuring costs in fiscal year 2014 versus the prior year." if src_q == "Q4 FY13" else None)
    eps_g(src_q, 2014, q_, round(4.05 * 1.05, 4), round(4.05 * 1.07, 4), "core", [round(3.86 * 1.07, 4), round(3.86 * 1.09, 4)], gq,
          eps_growth=[5, 7], growth_base=4.05, gaap_growth=[7, 9], gaap_base=3.86,
          growth_note="FY13 core EPS $4.05 and diluted EPS from continuing operations $3.86 (the Q4 FY13 release)")
G_("fy_org", "Q4 FY13", 2014, "For fiscal year 2014, P&G expects organic sales growth in the range of three percent to four percent compared to "
   "underlying global market growth of about 3.5 percent.", org_pct=[3, 4])
G_("fy_sales", "Q4 FY13", 2014, "All-in sales growth is forecast in the range of one percent to two percent, including a negative foreign "
   "exchange impact of approximately two percent.", sales_pct=[1, 2])
G_("fy_org", E8["2013-09-04"], 2014, "FY 2014 (Estimate) | 1% to 2% | 2% | 0% | 3% to 4%", org_pct=[3, 4])
G_("fy_org", "Q1 FY14", 2014, "The Company continues to expect organic sales growth of three percent to four percent.", org_pct=[3, 4])
G_("fy_sales", "Q1 FY14", 2014, "All-in sales growth is estimated in the range of one percent to two percent, including a negative foreign "
   "exchange impact of approximately two percent.", sales_pct=[1, 2])
guides.sort(key=lambda g: g["published"])
for g in guides:      # each range's figures in its own words
    t = g["quote"].lower()
    for key in ("org_pct", "sales_pct"):
        if key in g:
            lo, hi = g[key]
            ok = lambda n: (gw(n) in t or f"{abs(n)}%" in t or (n == 0 and ("in line" in t or "in-line" in t or "flat" in t)))
            assert ok(lo) and ok(hi), (g["doc"], g["quote"])
    if g["kind"] == "eps" and "eps_growth" not in g:
        assert f"{g['eps_guide'][0]:.2f}" in g["quote"] and f"{g['eps_guide'][1]:.2f}" in g["quote"], (g["doc"], g["quote"])
    if "eps_growth" in g:
        lo, hi = g["eps_growth"]
        assert gw(lo) in t and gw(hi) in t
        assert g["eps_guide"] == [round(g["growth_base"] * (1 + lo / 100), 4), round(g["growth_base"] * (1 + hi / 100), 4)]
    assert S_PUB(g["source"]) <= g["published"], g["doc"]

# ── dividends: the quarterly rate from the first filing that states it ──
dividends = []
for acc, rate, qt in [
        ("0000080424-10-000023", 0.4818, "declared an increase in the quarterly dividend from $0.44 to $0.4818 per share"),
        ("0000080424-11-000006", 0.525, "declared an increase in the quarterly dividend from forty-eight point eighteen cents ($0.4818) to "
                                        "fifty two point five cents ($0.525) per share"),
        ("0000080424-12-000032", 0.562, "declared an increase in the quarterly dividend from $0.525 to $0.562 per share"),
        ("0000080424-13-000023", 0.6015, "declared an increase in the quarterly dividend from $0.562 to $0.6015 per share")]:
    t = F(acc)
    s_ = add_source(("div", acc), acc, "P&G 8-K: quarterly dividend declaration (Item 7.01)", "the quarterly dividend rate")
    dividends.append({"published": S_PUB(s_), "quarterly": rate, "source": s_,
                      "note": f"${rate:g} a quarter, ${rate * 4:.4g} a year: '{t.quote(qt)}'"})

# ── assemble: every earlier fact unchanged (asserted), the new ones appended ──
new = copy.deepcopy(old)
new["_doc"] = ("Point-in-time fact sheet for PG retrospectives (retro/build_pg.py): The Procter & Gamble Company (NYSE: PG). Generated by "
               "retro/generators/pg/gen_pg.py (2008-2009) and gen_pg_1013.py (2010-2013) from the company's SEC filings; do not edit by hand.")
new["sources"].update(sources)
new["history_vintages"] += vintages
new["restatements"] += restatements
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
with open(os.path.join(R, "checklist_pg_1013.json"), "w", encoding="utf-8") as fh:
    json.dump(G.CHECK, fh, ensure_ascii=False, indent=1)
print(f"{out}: +{len(prints)} prints, +{len(vintages)} vintages, +{len(restatements)} restatements, +{len(guides)} guides, "
      f"+{len(dividends)} dividends, +{len(sources)} sources; {sum(map(len, G.CHECK.values()))} strings for verbatim.py")
for p in prints:
    print(p["quarter"], p["published"], p["sales_pct"], p["org_pct"], p["vol_pct"], p["gm_bp"], p["opm_bp"], p["eps_q"], p["eps_q_prior"],
          p.get("fy_actual", {}).get("eps", ""))
for v in vintages:
    print(v["fy_label"], v["published"], v["eps_normalized"], v["diluted_shares_m"])
