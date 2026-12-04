#!/usr/bin/env python3
"""Extend retro/facts/PG.json with 2022-2026 (filings accepted 2022-01-01 to 2026-11-27), asserting that every earlier fact is
unchanged. Same discipline as gen_pg.py, gen_pg_1013.py, gen_pg_1417.py and gen_pg_1821.py: each raw figure is read from its own labelled
row (the row text is kept in the fact and written to the verbatim checklist), every rate, margin and change is computed, and every quote is
a sentence read from its own filing (asserted word for word). Only filings accepted on or before 2026-11-27 are read. The downloads (keep
them outside the repo, e.g. the session scratchpad), beside the ones the earlier generators list:

    python3 retro/tools/edgar.py index 80424 <dir>
    python3 retro/tools/edgar.py fetch 80424 <dir> --from 2021-07-01 --to 2026-12-03 --forms 8-K 8-K/A 10-K 10-K/A

    python3 -I retro/generators/pg/gen_pg_2226.py --filings <dir> [--facts-in <2008-2021 sheet>] [--out retro/facts/PG.json]
    python3 -I retro/tools/verbatim.py <dir>/checklist_pg_2226.json

--facts-in is the 2008-2021 sheet gen_pg_1821.py writes (default: retro/facts/PG.json, which must then hold 2008-2021 only). What the
batch reads and decides is in retro/README.md, "PG 2022-2026". In short: five history vintages (the FY2022-FY2026 10-Ks, each omitting
Item 6, so three statement years each and the earlier years carried), each year at the company's core EPS (FY2022 and FY2023 have no
reconciling items, so core equals diluted EPS, as the company states); twenty prints (Q2 FY22 to Q1 FY27); the releases' EPS growth ranges
(converted on the base each names; a range stated in dollars used as stated), organic and all-in sales ranges; five dividend increases.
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
START, CUT = "2022-01-01", "2026-11-27"
ROWS = {r[3]: r for r in json.load(open(os.path.join(R, "allrows.json")))}
chart = retro_tool.chart("PG")
off = chart["meta"]["gmtoffset"]
TDAYS = sorted({dt.datetime.fromtimestamp(t + off, dt.timezone.utc).date().isoformat()
                for t, c in zip(chart["timestamp"], chart["indicators"]["quote"][0]["close"]) if c is not None})
old = json.load(open(A.facts_in or os.path.join(REPO, "retro", "facts", "PG.json"), encoding="utf-8"))
assert all(s["published"] <= "2021-12-31" for s in old["sources"].values()), "--facts-in must be the 2008-2021 sheet"
F = lambda acc, pat="*.rows.txt": G.Filing(R, acc, pat)
g1, mg = G.g1, G.mg
# a percent cell: '5%', '+2%', '2.4%', '(3)%', '(0.4)%', '—%', '-%' (the Q1 FY27 release prints one decimal)
PCT = r"(?:[+-]?\d+(?:\.\d)?%|\(\d+(?:\.\d)?\)%|—%|-%)"
WORDN = {**G.NUMW, 11: "eleven", 12: "twelve"}


def num(c):
    """'5' -> 5, '2.4' -> 2.4 (an integer where the cell prints no decimal, so the row text and the value agree)."""
    return float(c) if "." in c else int(c)


def pcts(ln):
    """The percent cells of a row: '5%' 5, '+2%' 2, '-3%' and '(3)%' -3, '2.4%' 2.4, '—%' and '-%' 0."""
    out = []
    for c in re.findall(r"\|\s*(" + PCT + r")", ln):
        if c in ("—%", "-%"):
            out.append(0)
        elif c.startswith("("):
            out.append(-num(c[1:-2]))
        else:
            out.append(num(c[:-1].lstrip("+")))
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


def sent_with(f, needle, nth=0):
    """The whole sentence of filing f that contains needle (its nth occurrence), from the previous sentence end to its own."""
    t = G.norm(f.text)
    i = -1
    for _ in range(nth + 1):
        i = t.find(needle, i + 1)
        assert i >= 0, (f.acc, "needle not found", needle)
    b = max(t.rfind(". ", 0, i), t.rfind("\n", 0, i), t.rfind("| ", 0, i))
    b = 0 if b < 0 else b + 2
    m = re.compile(r"\.(?=\s|$)").search(t, i + len(needle))
    return f.quote(t[b:m.end()].strip())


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

# ── the prints: Q2 FY22 to Q1 FY27 (8-K Item 2.02, Exhibit 99) ──
REL = [  # quarter, fiscal year, quarter number, release accession, period
    ("Q2 FY22", 2022, 2, "0000080424-22-000011", "October - December 2021"),
    ("Q3 FY22", 2022, 3, "0000080424-22-000029", "January - March 2022"),
    ("Q4 FY22", 2022, 4, "0000080424-22-000051", "April - June 2022"),
    ("Q1 FY23", 2023, 1, "0000080424-22-000097", "July - September 2022"),
    ("Q2 FY23", 2023, 2, "0000080424-23-000008", "October - December 2022"),
    ("Q3 FY23", 2023, 3, "0000080424-23-000039", "January - March 2023"),
    ("Q4 FY23", 2023, 4, "0000080424-23-000059", "April - June 2023"),
    ("Q1 FY24", 2024, 1, "0000080424-23-000094", "July - September 2023"),
    ("Q2 FY24", 2024, 2, "0000080424-24-000013", "October - December 2023"),
    ("Q3 FY24", 2024, 3, "0000080424-24-000046", "January - March 2024"),
    ("Q4 FY24", 2024, 4, "0000080424-24-000071", "April - June 2024"),
    ("Q1 FY25", 2025, 1, "0000080424-24-000108", "July - September 2024"),
    ("Q2 FY25", 2025, 2, "0000080424-25-000009", "October - December 2024"),
    ("Q3 FY25", 2025, 3, "0000080424-25-000032", "January - March 2025"),
    ("Q4 FY25", 2025, 4, "0000080424-25-000067", "April - June 2025"),
    ("Q1 FY26", 2026, 1, "0000080424-25-000240", "July - September 2025"),
    ("Q2 FY26", 2026, 2, "0000080424-26-000006", "October - December 2025"),
    ("Q3 FY26", 2026, 3, "0000080424-26-000056", "January - March 2026"),
    ("Q4 FY26", 2026, 4, "0000080424-26-000093", "April - June 2026"),
    ("Q1 FY27", 2027, 1, "0000080424-26-000250", "July - September 2026"),
]
NEXT = {1: ("Q2", "late January"), 2: ("Q3", "late April"), 3: ("Q4", "late July or early August"), 4: ("Q1", "late October")}
# the core EPS of the fiscal year in each Q4 release (the ACN rule): the release's 'Fiscal Year' table, its 'Core EPS' cell
Q4_CORE = {"Q4 FY22": 5.81, "Q4 FY23": 5.90, "Q4 FY24": 6.59, "Q4 FY25": 6.83, "Q4 FY26": 6.89}

prints, relf, relsrc = [], {}, {}
for quarter, fy, q, acc, period in REL:
    rel_day, rel_when = pub(acc)
    assert "before the open" in rel_when, (quarter, rel_when)
    f = F(acc, "EX-99*.rows.txt")
    relf[quarter] = f
    src = add_source(("rel", quarter), acc, f"P&G {quarter} results ({period}; 8-K Item 2.02, Exhibit 99)",
                     f"{quarter}: net sales, organic sales growth and organic volume, gross margin, operating income, diluted EPS and shares"
                     + (", the fiscal year and its core EPS" if q == 4 else "") + "; the guidance paragraphs")
    relsrc[quarter] = src
    i_ce = next(i for i, ln in enumerate(f.lines) if "Consolidated Earnings Information" in ln
                and any(re.match(r"(?i)^NET SALES \|", x) for x in f.lines[i:i + 5]))
    i0 = next(i for i in range(i_ce, i_ce + 6) if re.match(r"(?i)^NET SALES \|", f.lines[i]))
    rows, v = {}, {}
    for k, rx in {"sales": r"(?i)^NET SALES \|", "cogs": r"(?i)^COST OF PRODUCTS SOLD \|", "oi": r"(?i)^OPERATING INCOME(/\(LOSS\))? \|",
                  "ebt": r"(?i)^EARNINGS(/\(LOSS\))? (FROM CONTINUING OPERATIONS )?BEFORE INCOME TAXES \| \$?\s?\(?[\d,]{4,}",
                  "tax": r"(?i)^INCOME TAXES( ON CONTINUING OPERATIONS)? \|",
                  "shares": r"(?i)^DILUTED WEIGHTED AVERAGE COMMON SHARES OUTSTANDING \|"}.items():
        rows[k], v[k] = f.row(rx, i0, end=i0 + 40)
    # diluted EPS: the single 'Diluted' row under the per-share header (no period shown has a discontinued operation; asserted)
    blk = f.lines[i0:i0 + 40]
    j = next(i for i in range(i0, i0 + 40) if re.match(r"(?i)^NET EARNINGS PER (COMMON )?SHARE:?\s?\(\d\)$", f.lines[i]))
    rows["eps"], v["eps"] = f.row(r"(?i)^Diluted \|", j, end=j + 3)
    assert not any("DISCONTINUED" in ln.upper() for ln in blk), quarter
    for k in v:
        assert len(v[k]) == (4 if q == 4 else 2), (quarter, k, rows[k])
    gm = [v["sales"][i] - v["cogs"][i] for i in range(len(v["sales"]))]
    gm_rows = [ln for ln in f.lines[i0:i0 + 4] if re.match(r"(?i)^GROSS PROFIT \|", ln)]
    # the statement's own gross profit row (sales less cost of products sold, within a rounding unit: Q1 FY24's $11,371M against
    # $11,370M computed)
    gp = G.nums(gm_rows[0])[:len(gm)]
    assert all(abs(a - b) <= 1 for a, b in zip(gp, gm)), (quarter, gm_rows[0], gm)
    gm = gp
    G.record(f.files, gm_rows[0])
    # organic sales growth: the reconciliation's total for the quarter (net sales growth, foreign exchange, acquisitions/divestitures,
    # organic sales growth); 'Total P&G' to Q3 FY23, 'Total Company' from Q4 FY23 (the first four-cell total row is the quarter's)
    org_row = next(ln for ln in f.lines if re.match(r"^Total (P&G|Company)( \| " + PCT + r"){4}$", ln))
    G.record(f.files, org_row)
    op = pcts(org_row)
    org = op[3]
    assert round(op[0]) == round(v["sales"][0] / v["sales"][1] * 100 - 100), (quarter, "the reconciliation's net sales growth")
    k_o = f.lines.index(org_row)
    assert re.search(r"(Three Months Ended|October - December|January - March|April - June|July - September)",
                     " ".join(f.lines[k_o - 8:k_o])), (quarter, "the organic reconciliation is the quarter's")
    # the summary drivers table (Volume, Foreign Exchange, Price, Mix, Other, Net Sales, Organic Volume, Organic Sales)
    summ = [ln for ln in f.lines if re.match(r"^Total P&G( \| " + PCT + r"){8}$", ln)]
    assert len(summ) == 1, quarter
    sp = pcts(summ[0])
    G.record(f.files, summ[0])
    hs = " ".join(f.lines[f.lines.index(summ[0]) - 8:f.lines.index(summ[0])])
    assert re.search(r"Net Sales \| Organic Volume \| Organic Sales", hs), (quarter, "the summary drivers table's columns")
    rep = sp[5]
    # organic volume: the net sales change drivers table's 'Organic Volume' column where the release prints it (seven cells), else the
    # summary drivers table's (the Q4 FY24-FY26 releases print only the summary table); the two agree where both are printed
    vrows = [ln for ln in f.lines if re.match(r"^(TOTAL COMPANY|Total Company)( \| " + PCT + r"){7}$", ln)]
    if vrows:
        vol_row = vrows[0]
        G.record(f.files, vol_row)
        vp = pcts(vol_row)
        vol = vp[1]
        k_ = f.lines.index(vol_row)
        hdr = " ".join(f.lines[k_ - 9: k_])
        # its second column: 'Volume Excluding Acquisitions & Divestitures' (Q4 FY22) or 'Organic Volume' (the header asserted)
        assert re.search(r"(^| )Volume \| Organic Volume \| Foreign Exchange \|", hdr) or \
            re.search(r"Volume with Acquisitions & Divestitures \| Volume Excluding Acquisitions & Divestitures \| Foreign Exchange \|", hdr), \
            (quarter, "the volume columns")
        assert vp[-1] == rep, (quarter, "the two drivers tables' net sales growth differ")
    else:
        vol_row, vol = summ[0], sp[6]
    assert (sp[-2], sp[-1]) == (vol, org), (quarter, "the summary drivers table and the reconciliation differ")
    assert round(v["sales"][0] / v["sales"][1] * 100 - 100) == round(rep), (quarter, "the table's net sales growth and the statements differ")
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
    p["sales_note"] = f"net sales ${raw['sales_m']:,.0f}M vs ${raw['sales_prior_m']:,.0f}M a year earlier ({rep:+g}% as reported, the release's table)"
    p["org_note"] = (f"organic sales {org:+g}% and organic volume {vol:+g}% (the release's reconciliation and "
                     + ("the net sales change drivers table)" if vrows else "the summary net sales drivers table)"))
    p["margin_note"] = (f"gross margin {p['gm']:.2f}% ({p['gm_bp']:+.0f}bp), operating income ${raw['oi_m']:,.0f}M, a {p['opm']:.2f}% "
                        f"operating margin ({p['opm_bp']:+.0f}bp; GAAP, as the statement prints it)")
    p["eps_note"] = f"diluted ${raw['eps_q']:.2f} vs ${raw['eps_q_prior']:.2f}"
    if q == 4:
        core = Q4_CORE[quarter]
        k_fy = next(i for i, ln in enumerate(f.lines) if re.match(r"^(\$ billions, except EPS|Fiscal Year)", ln) and i < 20
                    and any(x.startswith("Fiscal Year") for x in f.lines[i:i + 2]))
        core_row = next(ln for ln in f.lines[k_fy:k_fy + 6] if ln.startswith("Diluted EPS |"))
        G.record(f.files, core_row)
        yr = {k: v[k][2] for k in ("sales", "cogs", "oi", "ebt", "tax", "eps", "shares")}
        assert re.match(r"^Diluted EPS \| \$%.2f \| \$[\d.]+ \| [^|]+ \| Core EPS \| \$%.2f \|" % (yr["eps"], core), core_row), \
            (quarter, core_row)
        p["fy_actual"] = {
            "fy": fy, "fy_label": f"FY{fy % 100:02d}", "eps": core, "eps_gaap": yr["eps"],
            "revenue_usd_b": round(yr["sales"] / 1000, 3), "diluted_shares_m": yr["shares"], "margin": mg(yr["oi"], yr["sales"]),
            "margin_note": f"FY{fy % 100:02d} operating income ${yr['oi']:,.0f}M / net sales ${yr['sales']:,.0f}M ({quarter} release)",
            "pretax_margin": mg(yr["ebt"], yr["sales"]),
            "pretax_note": f"FY{fy % 100:02d} earnings before income taxes ${yr['ebt']:,.0f}M / net sales ${yr['sales']:,.0f}M ({quarter} release)",
            "gross_margin": mg(yr["sales"] - yr["cogs"], yr["sales"]), "tax_rate": round(yr["tax"] / yr["ebt"], 4),
            "tax_note": f"FY{fy % 100:02d} income taxes ${yr['tax']:,.0f}M / earnings before income taxes ${yr['ebt']:,.0f}M ({quarter} release)",
            "sales_growth": g1(v["sales"][3], yr["sales"]),
            "note": (f"the {quarter} release's fiscal year: core EPS ${core:.2f} (the company's figure, the ACN rule; diluted EPS "
                     f"${yr['eps']:.2f}" + ("; no reconciling items, so core equals diluted EPS" if core == yr["eps"] else "")
                     + f"), net sales ${yr['sales']:,.0f}M, {yr['shares']:,.1f}M diluted shares (the 10-K replaces them)"),
            "core_rows": [core_row]}
    prints.append(p)

# ── history vintages: the FY2022-FY2026 10-Ks (each omits Item 6: three statement years, the earlier years carried) ──
VINT = [  # key, accession, fiscal year
    ("10-K 2022", "0000080424-22-000064", 2022),
    ("10-K 2023", "0000080424-23-000073", 2023),
    ("10-K 2024", "0000080424-24-000083", 2024),
    ("10-K 2025", "0000080424-25-000076", 2025),
    ("10-K 2026", "0000080424-26-000103", 2026),
]
# each vintage's own core EPS figures: (the row or sentence that states them, {year: (diluted EPS, core EPS)})
CORE_TABLE = {
    "10-K 2022": (r"^DILUTED NET EARNINGS PER COMMON SHARE \(1\) \| 5\.81 \| 5\.50 \| 0\.16 \| 5\.66$", {2022: (5.81, 5.81), 2021: (5.50, 5.66)}),
    "10-K 2023": ("For the fiscal years ended June 30, 2023 and 2022, there were no adjustments to or reconciling items for diluted EPS.",
                  {2023: (5.90, 5.90), 2022: (5.81, 5.81)}),
    "10-K 2024": (r"^Diluted net earnings per common share \(2\) \| 6\.02 \| 0\.15 \| 0\.42 \| 6\.59 \| 5\.90$",
                  {2024: (6.02, 6.59), 2023: (5.90, 5.90)}),
    "10-K 2025": ([r"^Diluted net earnings per common share \(1\) \| 6\.51 \| 0\.33 \| 6\.83$",
                   r"^Diluted net earnings per common share \(1\) \| 6\.02 \| 0\.15 \| 0\.42 \| 6\.59$"],
                  {2025: (6.51, 6.83), 2024: (6.02, 6.59)}),
    "10-K 2026": ([r"^Diluted net earnings per common share \(1\) \| 6\.62 \| 0\.37 \| \(0\.11\) \| 6\.89$",
                   r"^Diluted net earnings per common share \(1\) \| 6\.51 \| 0\.33 \| 6\.83$"],
                  {2026: (6.62, 6.89), 2025: (6.51, 6.83)}),
}
# the statement words that state 'no reconciling items' for the two years where core equals diluted EPS
NO_ADJ = {"10-K 2022": "the FY2022 10-K's core EPS reconciliation shows FY2022 as reported with no reconciling item",
          "10-K 2023": "the FY2023 10-K: 'For the fiscal years ended June 30, 2023 and 2022, there were no adjustments to or reconciling items "
                       "for diluted EPS.'",
          "10-K 2024": "the FY2024 10-K: 'For the fiscal year ended June 30, 2023, there were no adjustments to or reconciling items for Core EPS.'"}
BUSINESS = {k: "consumer products: Beauty, Grooming, Health Care, Fabric & Home Care, Baby, Feminine & Family Care" for k, _, _ in VINT}
BUSINESS["10-K 2026"] += " (the Glad joint venture with Clorox dissolved in fiscal 2026)"
SEAM = {k: (f"FY{fy - 2}-FY{fy} from the 10-K's statements of earnings (the 10-K omits Item 6, so no financial summary), FY{fy - 9}-"
            f"FY{fy - 3} carried from the earlier vintages (every carried year on the vintages' basis: continuing operations without the "
            "Beauty Brands, operating income on ASU 2017-07; no seam)") for k, _, fy in VINT}


def statements(f, fy):
    """The statement of earnings (three years): its rows and values, read by label."""
    i = max(i for i, ln in enumerate(f.lines) if re.match(r"^NET SALES \| \$?\s?[\d,]+ \| \$?\s?[\d,]+ \| \$?\s?[\d,]+$", ln))
    st = {}
    for k, rx in {"sales": r"^NET SALES \|", "oi": r"^OPERATING INCOME \|", "cogs": r"(?i)^Cost of products sold \|",
                  "ebt": r"^EARNINGS BEFORE INCOME TAXES \|", "tax": r"(?i)^Income taxes \|"}.items():
        st[k] = f.row(rx, i, end=i + 12)
        assert len(st[k][1]) == 3, (fy, k, st[k][0])
    hdr = next(f.lines[k] for k in range(i - 1, i - 4, -1) if re.search(r"\| %d \| %d \| %d$" % (fy, fy - 1, fy - 2), f.lines[k]))
    G.record(f.files, hdr)
    j = next(k for k in range(i, i + 30) if re.match(r"^NET EARNINGS PER (COMMON )?SHARE:?\s?\(\d\)$", f.lines[k]))
    st["eps"] = f.row(r"^Diluted \|", j, end=j + 3)
    assert not any("DISCONTINUED" in ln.upper() for ln in f.lines[i:j]), fy
    return st, hdr


def groups(f, fy):
    if not any(ln.startswith("Global Segment Results | Net Sales") for ln in f.lines):
        return groups_by_year(f, fy)
    i = next(i for i, ln in enumerate(f.lines) if ln.startswith("Global Segment Results | Net Sales"))
    out, rws = [], []
    for k, ln in enumerate(f.lines[i:i + 40], i):
        m = re.match(r"^([A-Z][A-Z ,&]+?)\s?(\(1\))? \| %d \| \$?\s?([\d,]+) \|" % fy, ln)
        if m and not m.group(1).startswith(("CORPORATE", "TOTAL")):
            nxt = f.lines[k + 1]
            assert nxt.startswith(f"{fy - 1} | "), (fy, nxt)
            cur, pri = G.nums(ln)[1], G.nums(nxt)[0]
            G.record(f.files, ln)
            G.record(f.files, nxt)
            out.append([m.group(1).title().replace(" And ", " and "), round(cur / 1000, 3), g1(pri, cur)])
            rws += [ln, nxt]
    assert len(out) == 5, (fy, out)
    return out, rws


def groups_by_year(f, fy):
    """The segment note in its later layout (one table per fiscal year, segments as columns: the FY2026 10-K)."""
    def table(y):
        i = next(i for i, ln in enumerate(f.lines) if ln == f"Fiscal Year Ended June 30, {y}"
                 and f.lines[i + 1].startswith("Beauty | Grooming |"))
        hdr = f.lines[i + 1]
        ln, v = f.row(r"^Net sales \|", i + 2, end=i + 3)
        G.record(f.files, f.lines[i])
        G.record(f.files, hdr)
        names = [x.strip() for x in hdr.split("|")]
        assert names[-2:] == ["Corporate", "Total Company"] and len(names) == len(v) == 7, (y, hdr)
        return dict(zip(names[:5], v[:5])), [f.lines[i], hdr, ln]
    cur, r1 = table(fy)
    pri, r2 = table(fy - 1)
    out = [[k, round(cur[k] / 1000, 3), g1(pri[k], cur[k])] for k in cur]
    assert len(out) == 5, (fy, out)
    return out, r1 + r2


def theme_reads(key, body):
    """What each vintage's 10-K says for the registry themes live by 2026-11-27 (CLOUD from 2012-10-30, ECOMMERCE from 2015-01-01,
    STREAMING from 2015-08-04, ENERGY_TRANSITION from 2015-12-12, EV from 2020-01-01, CRYPTO from 2020-10-21, GENAI from 2022-11-30, GLP1
    from 2023-08-08); the builder prints only the themes live on each date."""
    t = body.text.lower()
    fy = int(key[-4:])
    name = f"the FY{fy} 10-K"
    for w in ("cloud", "cyclical", "electric vehicle", "electric-vehicle", "crypto", "blockchain", "digital currenc", "bitcoin", "generative",
              "glp-1", "glp1", "obesity", "weight loss", "weight-loss"):
        assert w not in t, (key, w)
    assert ("streaming" in t) == (fy == 2026), key
    assert ("artificial intelligence" in t) == (fy >= 2024), key
    ecq = (sent_with(body, "particularly e-commerce") if fy < 2026 else sent_with(body, "particularly digital commerce"))
    ghq = sent_with(body, "greenhouse gas")
    clq = body.quote("increasing severity or frequency of extreme weather events due to climate change or otherwise")
    cpq = body.quote("policies related to environmental and climate change matters")
    oq = sent_with(body, "oil-derived materials")
    out = {"CLOUD": f"out of scope: {name} contains no 'cloud' (asserted); P&G's own filings give no reading that the theme covers a "
                    "consumer products company",
           "ECOMMERCE": (f"out of scope: P&G is a manufacturer that sells through retailers, e-commerce and digital commerce among them, not "
                         f"a physical retailer, mall, grocer or distributor; {name}: '{ecq}'"),
           "ENERGY_TRANSITION": (f"out of scope: P&G holds no oil, gas or coal reserves and no refining; {name} names greenhouse gas emissions "
                                 f"only as its own operations' ('{ghq}'), climate change as a cause of supply disruption ('{clq}') and "
                                 f"among the subjects of the laws it must comply with ('{cpq}'), and oil only as an input it buys: '{oq}'"),
           "EV": (f"out of scope: no internal-combustion powertrain, auto parts or fuel retail business, and {name} contains no 'electric "
                  "vehicle' (asserted)"),
           "CRYPTO": (f"out of scope: no payments network, bank, exchange or remittance business, and {name} contains no 'crypto', "
                      "'blockchain', 'bitcoin' or 'digital currency' (asserted)"),
           "GLP1": (f"out of scope: P&G sells no snacks, beverages or sleep-apnea, diabetes or cardio devices (its Health Care segment is oral "
                    f"care and personal health care), and {name} contains no 'GLP-1', 'obesity' or 'weight loss' (asserted)")}
    if fy == 2026:
        sq = sent_with(body, "streaming services")
        out["STREAMING"] = (f"out of scope: no pay-TV or media business; {name} names streaming only as a place consumers meet its brands: "
                            f"'{sq}'")
    else:
        out["STREAMING"] = f"out of scope: no pay-TV or media business, and {name} contains no 'streaming' (asserted)"
    if fy < 2024:
        out["GENAI"] = (f"out of scope: P&G sells physical consumer products, not software seats, IT services or BPO hours, professional "
                        f"information, search or education content, and {name} contains no 'artificial intelligence' or 'generative' "
                        "(asserted)")
    else:
        aq = sent_with(body, "adopt new technologies, including those enabled by machine learning or artificial intelligence") if fy < 2026 \
            else sent_with(body, "adopt new technologies, including but not limited to AI")
        extra = ""
        if fy >= 2025:
            extra = ("; and as a technology to adopt against competitors: '"
                     + sent_with(body, "emerging technologies such as " + ("artificial intelligence" if fy == 2025 else "AI")) + "'")
        if fy == 2026:
            extra += "; and as a consumer search channel (the STREAMING sentence)"
        out["GENAI"] = (f"out of scope: P&G sells physical consumer products, not software seats, IT services or BPO hours, professional "
                        f"information, search or education content; {name} names AI as a technology it and its suppliers use and as a "
                        f"cybersecurity and regulatory risk, never as a substitute for its products, and never 'generative' (asserted): "
                        f"'{aq}'{extra}")
    return out


vintages = []
prev = old["history_vintages"][-1]
assert prev["fy_label"] == "FY21"
for key, acc, fy in VINT:
    f = F(acc, "10-K__*.rows.txt")
    day, _ = pub(acc)
    assert "Item 6. Intentionally Omitted." in f.ntext, key
    s = add_source(("vint", key), acc, f"P&G FY{fy} 10-K",
                   "the statements of earnings and cash flows, the EPS note and the core EPS reconciliation; history vintage")
    st, st_hdr = statements(f, fy)
    yrs3 = list(range(fy, fy - 3, -1))
    sm = {"sales": dict(zip(yrs3, st["sales"][1])), "oi": dict(zip(yrs3, st["oi"][1])), "eps": dict(zip(yrs3, st["eps"][1]))}
    srows = [st_hdr, st["sales"][0], st["oi"][0], st["eps"][0]]
    spec, figs = CORE_TABLE[key]
    if isinstance(spec, str) and not spec.startswith("^"):
        core_rows = [f.quote(spec)]
    else:
        core_rows = [f.row(rx)[0] for rx in ([spec] if isinstance(spec, str) else spec)]
    core_of = {}
    for y, (dil, core) in figs.items():
        if y in sm["eps"]:
            assert sm["eps"][y] == dil, (key, y, "the core table's diluted EPS and the statement differ")
        else:
            assert prev["eps_gaap"][str(y)] == dil and prev["eps_normalized"][str(y)] == core, (key, y, "a carried year's core figure")
        if core != dil:
            assert any(f"{dil:.2f}" in ln and f"{core:.2f}" in ln for ln in core_rows), (key, y)
        core_of[y] = core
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
    for y in in_sum:       # the company's core EPS on the vintage's basis: this 10-K's own figure, else the earlier vintage's
        if y in core_of:
            eps_n[str(y)] = core_of[y]
        else:
            assert prev["eps_gaap"][str(y)] == eps_g[str(y)], (key, y, "a statement year's diluted EPS changed")
            eps_n[str(y)], esrc[str(y)] = prev["eps_normalized"][str(y)], prev["eps_sources"][str(y)]
        core_used.append(f"FY{y % 100:02d} ${eps_n[str(y)]:.2f} (GAAP ${eps_g[str(y)]:.2f}"
                         + ("" if esrc[str(y)] == s else f", core from {esrc[str(y)]}")
                         + ("; no reconciling items" if eps_n[str(y)] == eps_g[str(y)] else "") + ")")
    # no year meets the AAPL FY2002 test or its mirror: core and diluted EPS differ by under half of diluted EPS in every statement year
    gap = {y: abs(eps_n[str(y)] - eps_g[str(y)]) / eps_g[str(y)] for y in in_sum}
    assert all(g < 0.5 for g in gap.values()), (key, gap)
    big = max(gap.values())
    shl, shv = f.row(r"(?i)^DILUTED WEIGHTED AVERAGE COMMON SHARES OUTSTANDING \|")
    assert len(shv) == 3, (key, shl)
    sh = {str(y): prev["diluted_shares_m"][str(y)] for y in yrs if str(y) in prev["diluted_shares_m"]}
    ssrc = {str(y): prev["shares_sources"][str(y)] for y in sh}
    for y, n in zip(range(fy, fy - 3, -1), shv):
        if str(y) in sh:
            assert sh[str(y)] == n, (key, y, "a share count changed")
        sh[str(y)], ssrc[str(y)] = n, s
    assert sorted(sh) == [str(y) for y in yrs], (key, sorted(sh))
    sv, ov_, ev, xv, cg = st["sales"][1], st["oi"][1], st["ebt"][1], st["tax"][1], st["cogs"][1]
    ol, ov = f.row(r"^TOTAL OPERATING ACTIVITIES \|")
    ic = f.index(ol)
    cl, cv = f.row(r"^Capital expenditures \|", ic, end=ic + 4)
    tl, tv = f.row(r"^Treasury stock purchases \| \([\d,]+\) \| \([\d,]+\) \| \([\d,]+\)$", ic, end=ic + 20)
    gr, grows = groups(f, fy)
    why1 = sent_with(f, "We are a consumer products company that relies on continued global demand for our brands and products")
    why2 = f.quote("The consumer products industry is highly competitive.")
    tr = theme_reads(key, f)
    vint = {
        "published": day, "sources": [s], "company": "The Procter & Gamble Company", "exchange": "NYSE", "symbol": "PG",
        "business_line": BUSINESS[key], "fy_label": f"FY{fy % 100:02d}", "fiscal_year_ends": {str(y): f"{y}-06-30" for y in yrs},
        "eps_normalized": eps_n, "eps_gaap": eps_g, "eps_sources": esrc, "eps_excluded": {},
        "revenue_usd_b": rev, "revenue_sources": rsrc, "diluted_shares_m": sh, "shares_sources": ssrc,
        "pe_window_start": "1997-07-01", "op_margins": opm,
        "prev_fy_op_margin": mg(ov_[0], sv[0]),
        "prev_fy_op_margin_note": f"FY{fy % 100:02d} operating income ${ov_[0]:,.0f}M / net sales ${sv[0]:,.0f}M (FY{fy} 10-K)",
        "check_pretax_margin": mg(ev[0], sv[0]),
        "check_pretax_note": f"FY{fy % 100:02d} earnings before income taxes ${ev[0]:,.0f}M / net sales ${sv[0]:,.0f}M",
        "tax_rate": round(xv[0] / ev[0], 4),
        "tax_note": f"FY{fy % 100:02d} income taxes ${xv[0]:,.0f}M / earnings before income taxes ${ev[0]:,.0f}M",
        "prev_fy_sales_growth": g1(sv[1], sv[0]), "gross_margin": mg(sv[0] - cg[0], sv[0]),
        "normalization": ("diluted EPS, " + SEAM[key] + "; at the company's core EPS on the vintage's basis (the ACN rule): "
                          + ", ".join(core_used) + (f" ({NO_ADJ[key]})" if key in NO_ADJ else "")
                          + "; the carried years as the earlier vintages read them; no year meets the AAPL FY2002 test or its mirror "
                          f"(core and diluted EPS differ by at most {big * 100:.0f}% of diluted EPS in the statement years)"),
        "shares_note": ("diluted weighted average common shares, millions (each year from the latest EPS note that reports it; the counts "
                        "of filings before the 2004 two-for-one split doubled)"),
        "margin_signal_name": "Operating margin change", "kind": "DURABLE", "kind_text": "A branded consumer products company",
        "why": (f"'{why1}' '{why2}' (the FY{fy} 10-K; no filing of the vintage calls the business cyclical, so DURABLE, label only)"),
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

# the Q4 prints' core EPS and diluted EPS must be the year's figures the next 10-K prints (asserted)
for p in prints:
    if p["q"] == 4:
        v_ = next(x for x in vintages if x["fy_label"] == p["fy_actual"]["fy_label"])
        assert v_["eps_normalized"][str(p["fy"])] == p["fy_actual"]["eps"], p["quarter"]
        assert v_["eps_gaap"][str(p["fy"])] == p["fy_actual"]["eps_gaap"], p["quarter"]

# ── guides: each release's EPS growth range (converted on the base it names, or in dollars as stated), organic and all-in sales ranges ──
guides = []


def G_(kind, src_q, fy, quote, **kw):
    p = [x for x in prints if x["quarter"] == src_q][0]
    g = {"kind": kind, "fy": fy, "published": p["release"], "source": relsrc[src_q], "doc": f"{src_q} release",
         "quote": sent(relf[src_q], quote), **kw}
    guides.append(g)
    return g


def core_growth(src_q, fy, quote, lo, hi, base, base_note, gaap, gbase, gaap_quote, note=None):
    """A core EPS growth range converted on the base the filing names (the UPS 'eps_growth' rule), with the diluted range beside it."""
    kw = dict(eps_guide=[round(base * (1 + lo / 100), 4), round(base * (1 + hi / 100), 4)], basis="core", eps_growth=[lo, hi],
              growth_base=base, gaap_growth=gaap, gaap_base=gbase,
              gaap_guide=[round(gbase * (1 + gaap[0] / 100), 4), round(gbase * (1 + gaap[1] / 100), 4)],
              growth_note=f"{base_note} and diluted EPS ${gbase:.2f}")
    g = G_("eps", src_q, fy, quote, **kw)
    g["gaap_quote"] = sent(relf[src_q], gaap_quote)
    if note:
        g["note"] = sent(relf[src_q], note)
    return g


def dil_growth(src_q, fy, quote, lo, hi, base, base_note, why, note=None):
    """A diluted EPS growth range alone, the only numeric EPS range in its release, on a base whose core and diluted EPS are equal."""
    g = G_("eps", src_q, fy, quote, eps_guide=[round(base * (1 + lo / 100), 4), round(base * (1 + hi / 100), 4)], basis="GAAP",
           eps_growth=[lo, hi], growth_base=base, growth_note=base_note, basis_why=why)
    if note:
        g["note"] = sent(relf[src_q], note)
    return g


def sales(src_q, fy, org_q, org, sal_q, sal):
    G_("fy_org", src_q, fy, org_q, org_pct=org)
    G_("fy_sales", src_q, fy, sal_q, sales_pct=sal)


# fiscal 2022 (the Q4 FY21 and Q1 FY22 ranges are in the 2018-2021 batch)
B21 = "FY21 core EPS $5.66 (the release)"
for qq in ("Q2 FY22", "Q3 FY22"):
    core_growth(qq, 2022, "The Company continues to expect core earnings per share growth for fiscal 2022 in the range of three to six percent",
                3, 6, 5.66, B21, [6, 9], 5.50,
                "P&G confirmed its outlook for fiscal 2022 GAAP diluted net earnings per share growth in the range of six to nine percent")
sales("Q2 FY22", 2022, "The Company also raised its guidance for organic sales growth from a range of two to four percent to a range of four "
      "to five percent.", [4, 5], "P&G raised its outlook for fiscal 2022 all-in sales growth from a range of two to four percent to a range "
      "of three to four percent versus the prior fiscal year.", [3, 4])
sales("Q3 FY22", 2022, "The Company also raised its guidance for organic sales growth from a range of four to five percent to a range of six "
      "to seven percent.", [6, 7], "P&G raised its outlook for fiscal 2022 all-in sales growth from a range of three to four percent to a "
      "range of four to five percent versus the prior fiscal year.", [4, 5])
# the Q3 FY22 release narrows the range to its low end in numbers ('at three percent'): a point, the latest numeric figure (decided here)
core_growth("Q3 FY22", 2022, "The Company added that given increased cost and foreign exchange challenges, it now expects to be at the low "
            "end of the fiscal year core EPS growth range at three percent", 3, 3, 5.66, B21, [6, 9], 5.50,
            "P&G confirmed its outlook for fiscal 2022 GAAP diluted net earnings per share growth in the range of six to nine percent")
# fiscal 2023: a diluted EPS growth range alone, on FY22's $5.81 (core equals diluted: no reconciling items)
B22 = "FY22 EPS $5.81 (the release; diluted and core alike)"
W22 = ("the only numeric EPS range in that release, on FY22's EPS, whose core and diluted figures are both $5.81 (no reconciling items: "
       "the release's fiscal-year table), so the range is on the base the history holds")
dil_growth("Q4 FY22", 2023, "P&G expects fiscal 2023 diluted net earnings per share growth in the range of in-line to up four percent", 0, 4,
           5.81, B22, W22)
sales("Q4 FY22", 2023, "The Company expects organic sales growth in the range of three to five percent.", [3, 5],
      "P&G expects fiscal year 2023 all-in sales growth in the range of in-line to up two percent versus the prior fiscal year.", [0, 2])
for qq, nt in (("Q1 FY23", "The Company added that given increased foreign exchange impacts, it now expects EPS results to be towards the low "
                           "end of the fiscal year guidance range."),
               ("Q2 FY23", "The Company added that given continued significant cost headwinds from commodity and materials costs and foreign "
                           "exchange impacts, it continues to expect EPS results to be towards the lower end of the fiscal year guidance range."),
               ("Q3 FY23", "The Company added that it expects EPS results towards the lower end of the fiscal year guidance range.")):
    dil_growth(qq, 2023, "P&G maintained its outlook for fiscal 2023 diluted net earnings per share growth in the range of in-line to up four "
               "percent", 0, 4, 5.81, B22, W22, note=nt)
sales("Q1 FY23", 2023, "The Company maintained its outlook for organic sales growth in the range of three to five percent.", [3, 5],
      "P&G reduced its guidance range for fiscal 2023 all-in sales to be down three percent to down one percent versus the prior fiscal year.",
      [-3, -1])
sales("Q2 FY23", 2023, "The Company also raised its outlook for organic sales growth to a range of four to five percent versus the prior fiscal "
      "year from a prior growth range of three to five percent.", [4, 5],
      "P&G raised its guidance for fiscal 2023 all-in sales to a range of down one percent to in-line versus the prior fiscal year from a prior "
      "range of down three percent to down one percent.", [-1, 0])
sales("Q3 FY23", 2023, "The Company also raised its outlook for organic sales growth to approximately six percent versus the prior fiscal year "
      "from a prior growth range of four to five percent.", [6, 6],
      "P&G raised its guidance for fiscal 2023 all-in sales to grow approximately one percent versus the prior fiscal year, from a prior "
      "guidance range of down one percent to in-line.", [1, 1])
# fiscal 2024: a diluted range alone on FY23's $5.90 (core equals diluted), then core ranges beside diluted ones
B23 = "FY23 EPS $5.90 (the release; diluted and core alike)"
W23 = ("the only numeric EPS range in that release, on FY23's EPS, whose core and diluted figures are both $5.90 (no reconciling items: "
       "the release's fiscal-year table), so the range is on the base the history holds")
dil_growth("Q4 FY23", 2024, "P&G expects fiscal 2024 diluted net earnings per share growth in the range of six to nine percent", 6, 9, 5.90,
           B23, W23)
dil_growth("Q1 FY24", 2024, "P&G maintained its fiscal 2024 diluted net earnings per share growth in the range of six to nine percent", 6, 9,
           5.90, B23, W23)
core_growth("Q2 FY24", 2024, "P&G raised its fiscal 2024 core net earnings per share growth from a range of six to nine percent to a range of "
            "eight to nine percent", 8, 9, 5.90, "FY23 core EPS $5.90 (the release: 'versus fiscal 2023 EPS')", [-1, 0], 5.90,
            "P&G adjusted its fiscal 2024 diluted net earnings per share growth from a range of six to nine percent to a range of -1% to "
            "in-line")
core_growth("Q3 FY24", 2024, "P&G also raised its fiscal 2024 core net earnings per share growth from a range of eight to nine percent to a "
            "range of 10% to 11%", 10, 11, 5.90, "FY23 core EPS $5.90 (the release: 'versus fiscal 2023 EPS')", [1, 2], 5.90,
            "P&G raised its fiscal 2024 diluted net earnings per share growth from a range of -1% to inline to a range of one to two percent")
sales("Q4 FY23", 2024, "The Company expects organic sales growth in the range of four to five percent.", [4, 5],
      "P&G expects fiscal year 2024 all-in sales growth in the range of three to four percent versus the prior year.", [3, 4])
sales("Q1 FY24", 2024, "The Company maintained its outlook for organic sales growth in the range of four to five percent.", [4, 5],
      "P&G adjusted its guidance range for fiscal 2024 all-in sales growth to be in the range of two to four percent versus the prior year.",
      [2, 4])
for qq in ("Q2 FY24", "Q3 FY24"):
    sales(qq, 2024, "The Company also maintained its outlook for organic sales growth in the range of four to five percent.", [4, 5],
          "P&G maintained its guidance range for fiscal 2024 all-in sales growth to be in the range of two to four percent versus the prior "
          "year.", [2, 4])
# fiscal 2025
B24 = "FY24 core EPS $6.59 (the release)"
core_growth("Q4 FY24", 2025, "P&G expects its fiscal 2025 core net earnings per share growth in the range of five to seven percent", 5, 7, 6.59,
            B24, [10, 12], 6.02, "P&G expects fiscal 2025 diluted net earnings per share growth in the range of 10% to 12%")
for qq in ("Q1 FY25", "Q2 FY25"):
    core_growth(qq, 2025, "P&G also maintained its fiscal 2025 core earnings per share growth to be in the range of five to seven percent", 5, 7,
                6.59, B24, [10, 12], 6.02,
                "P&G maintained its fiscal 2025 diluted net earnings per share growth to be in the range of 10% to 12%")
# the Q3 FY25 release states its core range in dollars first ('$6.72 to $6.82 per share, which equates to two to four percent'): used as
# stated (the latest numeric range), the diluted growth range beside it converted
g = G_("eps", "Q3 FY25", 2025, "P&G now expects fiscal 2025 core earnings per share growth to be in the range of $6.72 to $6.82 per share",
       eps_guide=[6.72, 6.82], basis="core", gaap_guide=[round(6.02 * 1.06, 4), round(6.02 * 1.08, 4)])
g["gaap_quote"] = sent(relf["Q3 FY25"], "The Company updated fiscal 2025 diluted net earnings per share growth guidance to be in the range of "
                       "6% to 8%")
sales("Q4 FY24", 2025, "The Company expects organic sales growth in the range of three to five percent.", [3, 5],
      "P&G expects fiscal year 2025 all-in sales growth in the range of two to four percent versus the prior year.", [2, 4])
for qq in ("Q1 FY25", "Q2 FY25"):
    sales(qq, 2025, "The Company also maintained its outlook for organic sales growth in the range of three to five percent.", [3, 5],
          "P&G maintained its guidance range for fiscal 2025 all-in sales growth to be in the range of two to four percent versus the prior "
          "year.", [2, 4])
sales("Q3 FY25", 2025, "P&G now expects all-in sales for fiscal 2025 to be approximately in-line with the prior year and organic sales growth "
      "of approximately two percent versus the prior year.", [2, 2],
      "P&G now expects all-in sales for fiscal 2025 to be approximately in-line with the prior year and organic sales growth of approximately "
      "two percent versus the prior year.", [0, 0])
# fiscal 2026
B25 = "FY25 core EPS $6.83 (the release)"
core_growth("Q4 FY25", 2026, "P&G expects its fiscal 2026 core earnings per share growth in the range of flat to up four percent", 0, 4, 6.83,
            B25, [3, 9], 6.51, "P&G expects fiscal 2026 diluted net earnings per share growth in the range of 3% to 9%")
core_growth("Q1 FY26", 2026, "P&G also maintained its fiscal 2026 core earnings per share growth to be in the range of in-line to up four "
            "percent", 0, 4, 6.83, B25, [3, 9], 6.51,
            "P&G maintained its fiscal 2026 diluted net earnings per share growth to be in the range of 3% to 9%")
core_growth("Q2 FY26", 2026, "P&G maintained its fiscal 2026 core earnings per share growth to be in the range of in-line to up four percent",
            0, 4, 6.83, B25, [1, 6], 6.51,
            "P&G adjusted its outlook for fiscal 2026 diluted net earnings per share growth to be in the range of one percent to six "
            "percent")
core_growth("Q3 FY26", 2026, "P&G also maintained its fiscal 2026 core earnings per share growth to be in the range of in-line to up four "
            "percent", 0, 4, 6.83, B25, [1, 6], 6.51,
            "P&G maintained its outlook for fiscal 2026 diluted net earnings per share growth to be in the range of one percent to six percent",
            note="Given these factors, P&G now expects fiscal 2026 EPS results to be toward the lower-end of the guidance range.")
sales("Q4 FY25", 2026, "The Company expects organic sales growth in the range of flat to up four percent versus prior year.", [0, 4],
      "P&G expects fiscal year 2026 all-in sales growth in the range of one to five percent versus the prior year.", [1, 5])
for qq in ("Q1 FY26", "Q2 FY26", "Q3 FY26"):
    sales(qq, 2026, "The Company also maintained its outlook for organic sales growth in the range of in-line to up four percent versus the "
          "prior year.", [0, 4], "P&G maintained its guidance range for fiscal 2026 all-in sales growth to be in the range of one to five "
          "percent versus the prior year.", [1, 5])
# fiscal 2027
B26 = "FY26 core EPS $6.89 (the release)"
core_growth("Q4 FY26", 2027, "P&G expects its fiscal 2027 core earnings per share growth in the range of in-line to three percent", 0, 3, 6.89,
            B26, [1, 5], 6.62, "P&G expects fiscal year 2027 diluted net earnings per share growth in the range of one to five percent")
core_growth("Q1 FY27", 2027, "P&G also maintained its fiscal 2027 core earnings per share growth to be in the range of in-line to three percent",
            0, 3, 6.89, B26, [1, 5], 6.62,
            "P&G maintained its fiscal 2027 diluted net earnings per share growth to be in the range of one to five percent")
sales("Q4 FY26", 2027, "The Company also expects organic sales growth in the range of one to three percent versus prior year.", [1, 3],
      "P&G expects fiscal year 2027 all-in sales growth in the range of one to three percent versus the prior year.", [1, 3])
sales("Q1 FY27", 2027, "The Company maintained its outlook for organic sales growth in the range of one to three percent versus the prior year.",
      [1, 3], "P&G updated its guidance range for fiscal 2027 all-in sales growth to be in the range of two to four percent versus the prior "
      "year, reflecting the acquisition of Thorne as of October 1, 2026.", [2, 4])
guides.sort(key=lambda g: g["published"])
ww = lambda n: WORDN.get(abs(n), str(abs(n)))
ZERO = ("in-line", "in line", "inline", "flat")


def says(t, n):
    """The range end n stated in the sentence t: as a word, a percent, 'in-line'/'flat' for zero, '-1%' for minus one."""
    if n == 0 and any(z in t for z in ZERO):
        return True
    return ww(n) in t or f"{abs(n)}%" in t


for g in guides:      # each range's figures in its own words
    t = g["quote"].lower()
    for key in ("org_pct", "sales_pct"):
        if key in g:
            lo, hi = g[key]
            assert says(t, lo) and says(t, hi), (g["doc"], g["quote"])
            cur_t = t.split("from a prior")[0]          # the sentence's new range, before any prior range it names
            assert (lo < 0) == ("down" in cur_t), (g["doc"], g["quote"])
    if "eps_growth" in g:
        lo, hi = g["eps_growth"]
        assert says(t, lo) and says(t, hi), (g["doc"], g["quote"])
        assert g["eps_guide"] == [round(g["growth_base"] * (1 + lo / 100), 4), round(g["growth_base"] * (1 + hi / 100), 4)]
        assert not ("down" in t or "decrease" in t), (g["doc"], g["quote"])
        if "gaap_growth" in g:
            gl_, gh_ = g["gaap_growth"]
            gq = g["gaap_quote"].lower()
            assert all(says(gq, x) or (x < 0 and f"{x}%" in gq) for x in (gl_, gh_)), g["doc"]
        # the base is named in the release ('versus fiscal 2021 core EPS of $5.66', 'versus fiscal 2023 EPS of $5.90')
        assert f"${g['growth_base']:.2f}" in G.norm(relf[g["doc"].split(" release")[0]].text), g["doc"]
    if g["kind"] == "eps" and "eps_growth" not in g:
        assert all(f"${x:.2f}" in g["quote"] for x in g["eps_guide"]), g["doc"]
    assert S_PUB(g["source"]) <= g["published"], g["doc"]

# ── dividends: the quarterly rate from the first filing that states it ──
dividends = []
for acc, rate in [("0000080424-22-000022", 0.9133), ("0000080424-23-000026", 0.9407), ("0000080424-24-000029", 1.0065),
                  ("0000080424-25-000025", 1.0568), ("0000080424-26-000048", 1.0885)]:
    t = F(acc)
    qt = f"declared an increased quarterly dividend of ${rate:g} per share"
    s_ = add_source(("div", acc), acc, "P&G 8-K: quarterly dividend declaration (Item 7.01)", "the quarterly dividend rate")
    dividends.append({"published": S_PUB(s_), "quarterly": rate, "source": s_,
                      "note": f"${rate:g} a quarter, ${rate * 4:.4g} a year: '{t.quote(qt)}'"})

# ── assemble: every earlier fact unchanged (asserted), the new ones appended ──
new = copy.deepcopy(old)
new["_doc"] = ("Point-in-time fact sheet for PG retrospectives (retro/build_pg.py): The Procter & Gamble Company (NYSE: PG). Generated by "
               "retro/generators/pg/gen_pg.py (2008-2009), gen_pg_1013.py (2010-2013), gen_pg_1417.py (2014-2017), gen_pg_1821.py "
               "(2018-2021) and gen_pg_2226.py (2022-2026) from the company's SEC filings; do not edit by hand.")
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
with open(os.path.join(R, "checklist_pg_2226.json"), "w", encoding="utf-8") as fh:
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
