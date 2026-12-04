#!/usr/bin/env python3
"""Extend retro/facts/VMC.json with 2018-2021 (filings accepted 2017-12-01 to 2021-12-31), asserting that every earlier fact is
unchanged. Same discipline as gen_vmc.py, gen_vmc_1013.py and gen_vmc_1417.py (whose row readers it imports): each raw figure is read
from its own labelled row (the row text is kept in the fact and written to the verbatim checklist), every rate, margin and change is
computed, and every quote is asserted present in its own filing word for word. Only filings accepted on or before 2021-12-31 are read.
The downloads (keep them outside the repo, e.g. the session scratchpad), all from Vulcan Materials Company (CIK 1396009):

    python3 retro/tools/edgar.py index 1396009 <dir>
    python3 retro/tools/edgar.py fetch 1396009 <dir> --from 2017-12-01 --to 2021-12-31 --forms 8-K 8-K/A 10-K 10-K/A 10-Q

    python3 -I retro/generators/vmc/gen_vmc_1821.py --filings <dir> [--facts-in <2008-2017 sheet>] [--out retro/facts/VMC.json]
    python3 -I retro/tools/verbatim.py <dir>/checklist_vmc_1821.json

--facts-in is the 2008-2017 sheet gen_vmc_1417.py writes (default: retro/facts/VMC.json, which must then hold 2008-2017 only). What
the batch reads and decides is in retro/README.md, "VMC 2018-2021". A later batch appends to the sheet this script writes the same way
(read the old sheet, assert it unchanged, add sources from the next VM number).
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
import gen_vmc as G  # noqa: E402  (the row readers and the checklist)
import retro_tool  # noqa: E402

_ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
_ap.add_argument("--filings", required=True)
_ap.add_argument("--facts-in")
_ap.add_argument("--out")
A = _ap.parse_args()
R = os.path.abspath(A.filings)
ET = ZoneInfo("America/New_York")
START, CUT = "2018-01-01", "2021-12-31"
CIK = G.NEW
ROWS = {r[3]: r for r in json.load(open(os.path.join(R, "allrows.json")))}
chart = retro_tool.chart("VMC")
off = chart["meta"]["gmtoffset"]
TDAYS = sorted({dt.datetime.fromtimestamp(t + off, dt.timezone.utc).date().isoformat()
                for t, c in zip(chart["timestamp"], chart["indicators"]["quote"][0]["close"]) if c is not None})
IN = A.facts_in or os.path.join(REPO, "retro", "facts", "VMC.json")
old = json.load(open(IN, encoding="utf-8"))
old_copy = copy.deepcopy(old)
assert all(s["published"] <= "2017-12-31" for s in old["sources"].values()), "--facts-in must be the 2008-2017 sheet"
assert len(old["sources"]) == 69 and len(old["history_vintages"]) == 11 and len(old["prints"]) == 42, "the 2008-2017 sheet"
F = lambda acc, pat="*": G.Filing(R, acc, pat)
g1 = G.g1
mg = lambda x, r: round(x / r * 100 + 0.0, 2)
usd = lambda x: f"${x:,.1f}M" if x >= 0 else f"$({-x:,.1f})M"
eps_txt = lambda e: f"${e:.2f}" if e >= 0 else f"$({-e:.2f})"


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
        when = f"accepted {t:%Y-%m-%d %H:%M} ET, during the session: public before that day's close"
    assert START <= day <= CUT, (acc, day)
    return day, when


sources, sid = {}, {}


def add_source(key, acc, title, supports):
    n = f"VM{len(old['sources']) + len(sources) + 1}"
    day, when = pub(acc)
    sources[n] = {"published": day, "filed": when, "title": title,
                  "url": G.URL.format(cik=CIK, nodash=acc.replace("-", ""), acc=acc), "supports": supports}
    sid[key] = n
    return n


def row_after(f, regex, start, ncols=None):
    ln, v = f.row(regex, start)
    assert ncols is None or len(v) == ncols, (f.acc, regex, ln, v)
    return ln, v


# ── the 10-Ks: four more history vintages ──────────────────────────────────────────────────────────────────────────────────────
TENK = {2017: "0001396009-18-000011", 2018: "0001396009-19-000021", 2019: "0001396009-20-000006", 2020: "0001396009-21-000009"}
for fy, acc in TENK.items():
    add_source(("10-K", fy), acc, f"Vulcan FY{fy} 10-K, Vulcan Materials Company (CIK 1396009)",
               ("the selected financial data, " if fy < 2020 else "")
               + "the statements of earnings and cash flows, the segment note, the business and risk-factor words; history vintage"
               + ("; the quarterly dividend rate for 2018" if fy == 2017 else ""))
K = {fy: F(acc, "10-K__*") for fy, acc in TENK.items()}

old_v = old["history_vintages"]
v16 = old_v[-1]
assert v16["fy_label"] == "FY16" and v16["eps_normalized"]["2008"] == 2.08 and sorted(v16["eps_excluded"]) == ["2010", "2011", "2012"]


def item6(fy):
    """{year: (diluted EPS from continuing operations, total revenues $M)} and the rows, from the FY10-K's Item 6 (five years); the
    FY2020 10-K has no selected financial data (None)."""
    f = K[fy]
    if fy == 2020:
        assert not [ln for ln in f.lines if ln.strip().upper() == "SELECTED FINANCIAL DATA"], fy
        return None, []
    i = [k for k, ln in enumerate(f.lines) if ln.strip() == "SELECTED FINANCIAL DATA"][0]
    hl, _ = f.row(rf"^(.*\| )?\$?{fy} \| \$?{fy - 1} \| \$?{fy - 2} \| \$?{fy - 3} \| \$?{fy - 4}$", i)
    j = f.index(hl, i)
    nl, nv = row_after(f, r"^Total revenues \| \$?\s?[\d,]+\.\d", j, 5)
    d = f.index("Diluted earnings (loss) per share", j)
    el, ev = row_after(f, r"^Continuing operations \|", d, 5)
    years = [fy - k for k in range(5)]
    return {y: (ev[k], nv[k]) for k, y in enumerate(years)}, [hl, nl, el]


def statement(fy):
    """The statement of earnings (three years), the cash flow rows and the diluted share counts, from the FY10-K's Item 8."""
    f = K[fy]
    i = next(k for k, ln in enumerate(f.lines) if re.match(r"^Total revenues \| \$?\s?\d,\d{3},\d{3} \|", ln))
    hdr = next(ln for ln in reversed(f.lines[i - 6:i]) if re.search(rf"(^|\| ){fy} \| {fy - 1} \| {fy - 2}$", ln))
    G.record(f.files, hdr)
    st = {"ns": row_after(f, r"^Total revenues \| \$?\s?[\d,]{7,}", i, 3)}
    for k, r_ in {"gp": r"^Gross profit \| \$?\s?[\d,]{6,}",
                  "pt": r"^Earnings from continuing operations before income taxes \|",
                  "tax": r"^Total income tax expense( \(benefit\))? \|"}.items():
        st[k] = row_after(f, r_, i, 3)
    d = f.index("Diluted earnings (loss) per share", i)
    st["eps"] = row_after(f, r"^Continuing operations \|", d, 3)
    j = f.index("Weighted-average common shares outstanding", i)
    st["sh"] = row_after(f, r"^Assuming dilution \| [\d,]+", j, 3)
    c = next(k for k, ln in enumerate(f.lines) if k > i and re.match(r"^Net cash provided by operating activities \| \$?\s?[\d,]{6,}", ln))
    st["cfo"] = row_after(f, r"^Net cash provided by operating activities \| \$?\s?[\d,]{6,}", c - 1, 3)
    st["capex"] = row_after(f, r"^Purchases of property, plant (and|&) equipment \| \([\d,]{6,}\)", c, 3)
    st["div"] = row_after(f, r"^Dividends paid \| \([\d,]{4,}\)", c, 3)
    buy = [ln for ln in f.lines[c:c + 60] if ln.startswith("Purchases of common stock")]
    st["buy"] = (buy[0], G.nums(buy[0])) if buy else (None, None)
    if buy:
        G.record(f.files, buy[0])
    st["hdr"] = (hdr, None)
    return st


I6 = {fy: item6(fy) for fy in TENK}
ST = {fy: statement(fy) for fy in TENK}

# the overlapping years equal the earlier filings' (asserted): the FY2017 10-K's 2013-2016 equal the FY2016 vintage's (EPS and total
# revenues); each later 10-K's Item 6 years equal the earlier 10-K's; the FY2020 10-K's statement years (2018-2020) equal the FY2019
# 10-K's (EPS, total revenues and diluted shares)
for y in (2013, 2014, 2015, 2016):
    assert I6[2017][0][y][0] == v16["eps_gaap"][str(y)], (y, I6[2017][0][y])
    assert round(I6[2017][0][y][1] / 1000, 4) == v16["revenue_usd_b"][str(y)], (y, I6[2017][0][y], v16["revenue_usd_b"][str(y)])
for fy in (2018, 2019):
    for y, (e, n) in I6[fy][0].items():
        if y in I6[fy - 1][0]:
            assert (e, n) == I6[fy - 1][0][y], (fy, y, (e, n), I6[fy - 1][0][y])
for k, y in enumerate((2020, 2019, 2018)):
    if y <= 2019:
        assert ST[2020]["eps"][1][k] == I6[2019][0][y][0] and round(ST[2020]["ns"][1][k] / 1000, 1) == I6[2019][0][y][1], y
        assert ST[2020]["sh"][1][k] == ST[2019]["sh"][1][k - 1], y
CYC = r"Furthermore, our sales and earnings are sensitive to national, regional and local economic conditions(, demographic and " \
      r"population fluctuations,)? and particularly to cyclical swings in construction spending, primarily in the private sector\."
SEGS = r"We have four operating segments organized around our principal product lines: [A-Za-z ,]+\."
# what the vintages' notes quote, asserted in each 10-K (the FY2020 10-K drops the 'principal sources of energy' sentence: its risk
# factor heading on energy use stands in)
ENERGY = r"Our principal sources of energy are electricity, diesel fuel(,)? (and )?natural gas( and coal)?\."   # coal leaves from FY2017
ENERGY20 = (r"We use large amounts of electricity, diesel fuel, liquid asphalt and other petroleum-based resources that are subject to "
            r"potential supply constraints and significant price fluctuation, which could affect our operating results and profitability")
CLIMATE_H = r"Climate change and climate change legislation or regulations may adversely impact our business"
CLIMATE_C = r"There is also a potential for climate change legislation and regulation to adversely impact the cost of purchased energy and electricity\."
FOOT17 = (r"Earnings from continuing operations for 2017 include pretax interest (changes|charges) of \$1[45]\d\.\d million referable to debt purchases "
          r"and \$297\.0 million of discrete net tax benefits\.")

all_v = list(old_v)
vintages = []
for fy in sorted(TENK):
    f, (i6, i6rows), st = K[fy], I6[fy], ST[fy]
    prev = all_v[-1]
    eps, gaap, esrc, rev, rsrc, sh, ssrc, excl = {}, {}, {}, {}, {}, {}, {}, {}
    s10k = sid[("10-K", fy)]
    shares3 = {fy - k: st["sh"][1][k] / 1000 for k in range(3)}
    stmt3 = {fy - k: (st["eps"][1][k], st["ns"][1][k]) for k in range(3)}
    for k in range(3):                               # the statement's three years equal Item 6's (where it has one)
        if i6:
            assert stmt3[fy - k][0] == i6[fy - k][0] and round(stmt3[fy - k][1] / 1000, 1) == i6[fy - k][1], (fy, k)
    for y in range(fy - 9, fy + 1):
        ys = str(y)
        if i6 and y in i6:
            e, n = i6[y]
            eps[ys], gaap[ys], esrc[ys] = e, e, s10k
            rev[ys], rsrc[ys] = round(n / 1000, 4), s10k
        elif not i6 and y in stmt3:                  # (FY2020) no selected financial data: the statement's three years
            e, n = stmt3[y]
            eps[ys], gaap[ys], esrc[ys] = e, e, s10k
            rev[ys], rsrc[ys] = round(n / 1e6, 4), s10k
        else:
            eps[ys], gaap[ys], esrc[ys] = prev["eps_normalized"][ys], prev["eps_gaap"][ys], prev["eps_sources"][ys]
            rev[ys], rsrc[ys] = prev["revenue_usd_b"][ys], prev["revenue_sources"][ys]
        if y in shares3:
            sh[ys], ssrc[ys] = round(shares3[y], 3), s10k
        else:
            sh[ys], ssrc[ys] = prev["diluted_shares_m"][ys], prev["shares_sources"][ys]
        if eps[ys] < 0:
            assert 2010 <= y <= 2012, (fy, y)
            excl[ys] = prev["eps_excluded"][ys]               # FY2010-FY2012, as the earlier vintages exclude them, while in the ten years
    assert all(eps[y] > 0 for y in eps if int(y) >= 2013), (fy, eps)
    for y in sh:                                     # the shares the earlier vintage holds for its overlapping years are unchanged
        if y in prev["diluted_shares_m"]:
            assert sh[y] == prev["diluted_shares_m"][y], (fy, y, sh[y], prev["diluted_shares_m"][y])
    for y in eps:                                    # every year this 10-K reports equals the earlier vintage's (no restatement)
        if y in prev["eps_normalized"] and y != "2008":
            assert eps[y] == prev["eps_normalized"][y], (fy, y, eps[y], prev["eps_normalized"][y])
            assert abs(rev[y] - prev["revenue_usd_b"][y]) < 0.00051, (fy, y, rev[y], prev["revenue_usd_b"][y])
    ns_, gp_, pt_, tx_ = st["ns"][1], st["gp"][1], st["pt"][1], st["tax"][1]
    why = (f"'{f.find(SEGS)}' '{f.find(CYC)}' (the FY{fy} 10-K's own words: CYCLICAL, the CAT, TMO and UPS rule; label only)")
    # segment revenues (the segment note): total revenues by segment, the Aggregates intersegment sales deducted (Aggregates, Asphalt,
    # Concrete and Calcium; no Calcium intersegment row from the FY2017 10-K)
    k0 = f.index("SEGMENT FINANCIAL DISCLOSURE")
    seg = {}
    for key, r_ in {"Aggregates": r"^Aggregates( \d)? \| \$", "Asphalt": r"^Asphalt( \d)? \| ", "Concrete": r"^Concrete( \d)? \| ",
                    "Calcium": r"^Calcium( \d)? \| ", "agg_ix": r"^Aggregates intersegment sales \| "}.items():
        seg[key] = row_after(f, r_, k0, 3)
    assert f.lines[k0 + 1:k0 + 8].count("Total Revenues") == 1 or "Total Revenues" in f.lines[k0:k0 + 8], fy
    net = {"Aggregates": [a + b for a, b in zip(seg["Aggregates"][1], seg["agg_ix"][1])], "Asphalt": seg["Asphalt"][1],
           "Concrete": seg["Concrete"][1], "Calcium": seg["Calcium"][1]}
    groups = [[nm, round(net[nm][0] / 1e6, 4), g1(net[nm][1], net[nm][0])] for nm in ("Aggregates", "Asphalt", "Concrete", "Calcium")]
    groups_rows = [v_[0] for v_ in seg.values()]
    gbasis = (f"FY{fy % 100:02d} segment total revenues less the Aggregates intersegment sales (the FY{fy} 10-K's segment note)")
    assert abs(sum(g[1] for g in groups) - round(ns_[0] / 1e6, 4)) < 0.0006, (fy, groups, ns_[0])
    carried = sorted(int(y) for y in eps if esrc[y] != s10k and y != "2008")
    first_own = min(int(y) for y in eps if esrc[y] == s10k)
    note = ("GAAP diluted EPS from continuing operations before the cumulative effects of accounting changes, each year from the latest "
            + (f"filing that reports it ({first_own}-{fy} the FY{fy} 10-K's selected financial data" if i6 else
               f"filing that reports it ({first_own}-{fy} the FY{fy} 10-K's statement of earnings, as it has no selected financial data")
            + (f"; {carried[0]}-{carried[-1]} as the earlier vintages carry them" if carried else "")
            + "; per-share figures on the basis after the 1999 three-for-one split)"
            + ("; FY08 $2.08, the Q4 2008 release's figure for the year without only the cement goodwill impairment (the ACN rule, as the "
               "earlier vintages hold it)" if "2008" in eps else "")
            + "; no year meets the AAPL FY2002 test or its mirror on the items the filings list"
            + ("; FY09 $0.16 and FY13 $0.16 kept at GAAP: their gains on sale are a line of every year's statement (the 2010-2013 reading)"
               if "2009" in eps else "; FY13 $0.16 kept at GAAP: its gains on sale are a line of every year's statement (the 2010-2013 reading)")
            + "".join(f"; FY{int(y) % 100:02d} {eps_txt(eps[y])} excluded, a loss with no figure excluding only one-offs" for y in sorted(excl))
            + "; FY14 $1.56 at GAAP with the Florida cement and concrete sale's gain in (its listed items net under the year's EPS "
              "without them, so the mirror test is not met)"
            + ("; FY17 $4.40 at GAAP with the 2017 tax legislation's discrete benefits and the debt purchase charges in ("
               + (f"the FY{fy} 10-K's footnote: '{f.find(FOOT17)}'; " if fy <= 2019 else "")
               + "the Q4 2017 release lists $1.99 of tax reform savings and $0.21 of a valuation allowance release against $0.73 of debt "
                 "purchase charges and $0.11 of other items: a net $1.36 under the $3.04 without them, so the mirror test is not met; "
                 "no filing prints the year's EPS excluding only the tax items)")
            + "; revenue: total revenues (net sales plus delivery revenues) from 2010 as the 10-Ks report them, net sales for the earlier "
              "years as the earlier vintages carry them: a seam, as published")
    cfo, capex = st["cfo"][1][0], st["capex"][1][0]
    buy_txt = (f"purchases of common stock ${-st['buy'][1][0] / 1000:,.1f}M in {fy}" if st["buy"][0] and st["buy"][1][0] else
               f"no purchases of common stock in {fy} (the statement of cash flows lists none)")
    tx_rate = round(tx_[0] / pt_[0], 4)
    # live themes, read on this 10-K's own words (text and exhibits): CLOUD (from 2012-10-30), ECOMMERCE (2015-01-01), STREAMING
    # (2015-08-04), ENERGY_TRANSITION (2015-12-12), EV (2020-01-01) and CRYPTO (2020-10-21)
    txt = (f.text + "\n" + "\n".join(open(p, encoding="utf-8", errors="replace").read() for p in F(TENK[fy]).files
                                     if "/XML__" not in p)).lower()
    for w in ("cloud", "e-commerce", "ecommerce", "streaming", "electric vehicle", "electric-vehicle", "battery", "crypto", "blockchain",
              "bitcoin", "digital currenc", "digital asset"):
        assert w not in txt, (fy, w)
    energy_q = f.find(ENERGY) if fy < 2020 else f.find(ENERGY20)
    climate_h, climate_c = f.find(CLIMATE_H), f.find(CLIMATE_C)
    vint = {
        "published": sources[s10k]["published"], "sources": [s10k], "company": "Vulcan Materials Company", "exchange": "NYSE",
        "symbol": "VMC",
        "business_line": "construction aggregates (crushed stone, sand and gravel), asphalt mix, ready-mixed concrete and calcium products",
        "fy_label": f"FY{fy % 100:02d}", "fiscal_year_ends": {y: f"{y}-12-31" for y in eps},
        "eps_normalized": eps, "eps_gaap": gaap, "eps_sources": esrc, "eps_excluded": excl, "eps_first_excluded": {},
        "revenue_usd_b": rev, "revenue_sources": rsrc, "diluted_shares_m": sh, "shares_sources": ssrc,
        "pe_window_start": "1997-01-01",
        "prev_fy_op_margin": mg(pt_[0], ns_[0]),
        "prev_fy_op_margin_note": f"FY{fy % 100:02d} earnings from continuing operations before income taxes {usd(pt_[0] / 1000)} / "
                                  f"total revenues {usd(ns_[0] / 1000)} (FY{fy} 10-K), the pre-tax margin",
        "check_pretax_margin": mg(pt_[0], ns_[0]),
        "check_pretax_note": f"FY{fy % 100:02d} earnings from continuing operations before income taxes / total revenues",
        "tax_rate": tx_rate,
        "tax_note": f"FY{fy % 100:02d} income tax expense (benefit) {usd(tx_[0] / 1000)} / pre-tax earnings {usd(pt_[0] / 1000)} "
                    f"(FY{fy} 10-K, as published)",
        "prev_fy_sales_growth": g1(ns_[1], ns_[0]), "gross_margin": mg(gp_[0], ns_[0]),
        "normalization": note,
        "shares_note": "diluted weighted-average shares, millions (each year from the latest statement of earnings that reports it)",
        "margin_signal_name": "Pre-tax margin change", "kind": "CYCLICAL",
        "kind_text": "A construction aggregates producer", "why": why,
        "groups": groups, "groups_basis": gbasis, "group_rows": groups_rows,
        "fcf_b": round((cfo + capex) / 1e6, 3), "fcf_label": f"FY{fy % 100:02d}",
        "fcf_note": f"net cash provided by operating activities ${cfo / 1000:,.1f}M less purchases of property, plant and equipment "
                    f"${-capex / 1000:,.1f}M (the statement of cash flows)",
        "cash_return_text": f"{buy_txt}; dividends paid ${-st['div'][1][0] / 1000:,.1f}M (the statement of cash flows)",
        "rows": {k_: v_[0] for k_, v_ in st.items() if v_[0]} | {"item6": " ; ".join(i6rows) if i6rows else "(no selected financial data)"},
        "cloud_note": (f"the FY{fy} 10-K contains no 'cloud' (its text and exhibits searched): cloud computing is no part of Vulcan's "
                       "business or its stated risks"),
        "theme_notes": {
            "ECOMMERCE": (f"the FY{fy} 10-K contains no 'e-commerce' (its text and exhibits searched): Vulcan sells aggregates, asphalt "
                          "mix and concrete to construction customers, no retail or distribution business"),
            "STREAMING": f"the FY{fy} 10-K contains no 'streaming' (its text and exhibits searched): no media business",
            "ENERGY_TRANSITION": (f"Vulcan holds no oil, gas or coal reserves and no refining; it buys its energy ('{energy_q}'), and the "
                                  f"FY{fy} 10-K's climate words are a regulatory and energy-cost risk to an energy user: '{climate_h}' "
                                  f"'{climate_c}'"),
            # (VMC 2018-2021) the themes live from 2020, each read on this 10-K's own words (text only)
            "EV": (f"the FY{fy} 10-K contains no 'electric vehicle' or 'battery' (its text and exhibits searched): Vulcan makes no "
                   "vehicles, powertrains or auto parts and sells no fuel; its diesel use is an energy cost, as the ENERGY_TRANSITION "
                   "reading quotes"),
            "CRYPTO": (f"the FY{fy} 10-K contains no 'crypto', 'blockchain', 'bitcoin', 'digital currency' or 'digital asset' (its text "
                       "and exhibits searched): no payments, banking or exchange business"),
        },
        "rev_basis": "total revenues",
    }
    vintages.append(vint)
    all_v.append(vint)

# ── the quarterly prints: the earnings releases (8-K Item 2.02, Exhibit 99.1) and, for Q1 2018 (no release filed), the 10-Q ──────────
REL = [  # quarter, fy, q, acc, kind, next print
    ("Q4 2017", 2017, 4, "0001193125-18-048755", "rel", "Q1 print (early May)"),
    ("Q1 2018", 2018, 1, "0001396009-18-000020", "10q", "Q2 print (early August)"),
    ("Q2 2018", 2018, 2, "0001144204-18-041102", "rel", "Q3 print (early November)"),
    ("Q3 2018", 2018, 3, "0001144204-18-056194", "rel", "Q4 print (February)"),
    ("Q4 2018", 2018, 4, "0001144204-19-007543", "rel", "Q1 print (early May)"),
    ("Q1 2019", 2019, 1, "0001144204-19-023149", "rel", "Q2 print (early August)"),
    ("Q2 2019", 2019, 2, "0001144204-19-035868", "rel", "Q3 print (early November)"),
    ("Q3 2019", 2019, 3, "0001104659-19-060271", "rel", "Q4 print (February)"),
    ("Q4 2019", 2019, 4, "0001104659-20-022261", "rel", "Q1 print (early May)"),
    ("Q1 2020", 2020, 1, "0001104659-20-057193", "rel", "Q2 print (early August)"),
    ("Q2 2020", 2020, 2, "0001104659-20-089950", "rel", "Q3 print (early November)"),
    ("Q3 2020", 2020, 3, "0001104659-20-121585", "rel", "Q4 print (February)"),
    ("Q4 2020", 2020, 4, "0001104659-21-022897", "rel", "Q1 print (early May)"),
    ("Q1 2021", 2021, 1, "0001104659-21-060488", "rel", "Q2 print (early August)"),
    ("Q2 2021", 2021, 2, "0001104659-21-099792", "rel", "Q3 print (early November)"),
    ("Q3 2021", 2021, 3, "0001104659-21-134041", "rel", "Q4 print (February)"),
]


def pretax(f, i):
    """Earnings (loss) from continuing operations before income taxes: one row, or a label row followed by 'before income taxes | ...'."""
    for k, ln in enumerate(f.lines[i:], i):
        if re.match(r"^(Earnings \(loss\) |Loss |Earnings )from continuing operations before income taxes \| \$?\s?\(?[\d,]+", ln):
            G.record(f.files, ln)
            return ln, G.nums(ln)
        if re.match(r"^(Earnings \(loss\) |Loss |Earnings )from continuing operations$", ln) and f.lines[k + 1].startswith("before income taxes |"):
            G.record(f.files, ln)
            G.record(f.files, f.lines[k + 1])
            return f"{ln} {f.lines[k + 1]}", G.nums(f.lines[k + 1])
        if ln.startswith("before income taxes | ") and k > i:
            G.record(f.files, ln)
            return ln, G.nums(ln)
    raise AssertionError((f.acc, "no pre-tax row"))


prints = []
for quarter, fy, q, acc, kind, nxt in REL:
    f = F(acc, "EX-99*" if kind == "rel" else "10-Q__*")
    day, when = pub(acc)
    if kind == "rel":
        src = add_source(("rel", quarter), acc, f"Vulcan {quarter} results (8-K Item 2.02, Exhibit 99.1)",
                         f"{quarter}: total revenues, gross profit, earnings from continuing operations before income taxes, diluted EPS and "
                         "shares, aggregates shipments and the freight-adjusted aggregates price" + (", the full year" if q == 4 else "")
                         + ", the year's outlook")
    else:
        src = add_source(("10-Q", quarter), acc, f"Vulcan {quarter} 10-Q, Vulcan Materials Company (CIK 1396009)",
                         f"{quarter} (no earnings release was filed for the quarter: the 10-Q is the print): total revenues, gross profit, "
                         "earnings from continuing operations before income taxes, diluted EPS and shares, aggregates unit shipments and the "
                         "freight-adjusted aggregates price, the year's outlook")
    if kind == "rel":
        i0 = next(k for k, ln in enumerate(f.lines) if ln.startswith("Consolidated Statements of Earnings"))
    else:
        i0 = next(k for k, ln in enumerate(f.lines) if re.match(r"^Total revenues \| \$?\s?[\d,]{6,}", ln))
    rows, v = {}, {}
    rows["ns"], v["ns"] = f.row(r"^Total revenues \| \$?\s?[\d,]{6,}", i0)
    rows["gp"], v["gp"] = f.row(r"^Gross profit \| \$?\s?\(?[\d,]{3,}", i0)
    rows["pt"], v["pt"] = pretax(f, i0)
    d = next(k for k, ln in enumerate(f.lines) if k > i0 and re.match(r"^Diluted (net )?earnings( \(loss\))? per (common )?share( attributable to Vulcan)?$", ln))
    rows["eps"], v["eps"] = f.row(r"^Continuing operations \| \$?\s?\(?\s?\d+\.\d\d", d)
    rows["sh"], v["sh"] = f.row(r"^Assuming dilution \| [\d,]+", i0)
    if kind == "rel":
        rows["tons"], v["tons"] = f.row(r"^Aggregates - tons( \([a-z]\)| \d)? \| [\d,]+")
        rows["price"], v["price"] = f.row(r"^Freight-adjusted sales price( \([a-z]\)| \d)? \| ")
    else:
        rows["tons"], v["tons"] = f.row(r"^Unit shipments - tons \| \d+\.\d \| \d+\.\d$")
        rows["price"], v["price"] = f.row(r"^Freight-adjusted sales price \| \$ \d+\.\d\d \| \$ \d+\.\d\d$")
    n = 4 if (kind == "rel" and q in (2, 3, 4)) else 2
    for k in v:
        assert len(v[k]) == n, (quarter, k, rows[k], v[k])
    tons_k = [x * 1000 for x in v["tons"]] if kind == "10q" else v["tons"]
    raw = {"ns_m": v["ns"][0] / 1000, "ns_prior_m": v["ns"][1] / 1000, "gp_m": v["gp"][0] / 1000, "gp_prior_m": v["gp"][1] / 1000,
           "pti_m": v["pt"][0] / 1000, "pti_prior_m": v["pt"][1] / 1000, "eps_q": v["eps"][0], "eps_q_prior": v["eps"][1],
           "dil_sh_m": v["sh"][0] / 1000, "tons_k": tons_k[0], "tons_prior_k": tons_k[1],
           "price": v["price"][0], "price_prior": v["price"][1], "price_pct_stated": None}
    timing = (f"8-K {when}" if kind == "rel" else f"10-Q {when} (no earnings release was filed for {quarter})")
    p = {"quarter": quarter, "fy": fy, "q": q, "published": day, "source": src, "release": day, "release_time": timing,
         "raw": raw, "rows": rows,
         "sales_b": round(raw["ns_m"] / 1000, 4), "sales_pct": g1(raw["ns_prior_m"], raw["ns_m"]),
         "vol_pct": g1(raw["tons_prior_k"], raw["tons_k"]), "price_pct": g1(raw["price_prior"], raw["price"]),
         "gm": mg(raw["gp_m"], raw["ns_m"]),
         "gm_bp": round((mg(raw["gp_m"], raw["ns_m"]) - mg(raw["gp_prior_m"], raw["ns_prior_m"])) * 100, 1),
         "ptm": mg(raw["pti_m"], raw["ns_m"]),
         "ptm_bp": round((mg(raw["pti_m"], raw["ns_m"]) - mg(raw["pti_prior_m"], raw["ns_prior_m"])) * 100, 1),
         "eps_q": raw["eps_q"], "eps_q_prior": raw["eps_q_prior"], "diluted_shares_m": round(raw["dil_sh_m"], 3), "next_print": nxt,
         "rev_label": "total revenues"}
    p["sales_note"] = f"total revenues ${raw['ns_m']:,.1f}M vs ${raw['ns_prior_m']:,.1f}M a year earlier ({p['sales_pct']:+.1f}%)"
    p["seg_note"] = (f"aggregates shipments {tons_k[0] / 1000:,.1f}M tons vs {tons_k[1] / 1000:,.1f}M ({p['vol_pct']:+.1f}%), "
                     f"freight-adjusted aggregates price ${raw['price']:.2f} vs ${raw['price_prior']:.2f} ({p['price_pct']:+.1f}%)")
    p["margin_note"] = (f"gross margin {p['gm']:.2f}% of total revenues ({p['gm_bp']:+.0f}bp), earnings (loss) from continuing operations "
                        f"before income taxes {usd(raw['pti_m'])}, a {p['ptm']:.2f}% pre-tax margin ({p['ptm_bp']:+.0f}bp)")
    p["eps_note"] = f"diluted from continuing operations {eps_txt(raw['eps_q'])} vs {eps_txt(raw['eps_q_prior'])}"
    if q == 4:
        yr = {"ns": v["ns"][2], "gp": v["gp"][2], "pt": v["pt"][2], "eps": v["eps"][2], "sh": v["sh"][2]}
        tl, tv = f.row(r"^Income tax expense( \(benefit\))? \| ", i0)
        assert len(tv) == 4, (quarter, tl)
        vt = next(x for x in old_v + vintages if x["fy_label"] == f"FY{fy % 100:02d}")
        # the release's full year equals the 10-K's (asserted)
        assert yr["eps"] == vt["eps_gaap"][str(fy)] and round(yr["ns"] / 1e6, 4) == vt["revenue_usd_b"][str(fy)], (quarter, yr)
        assert round(yr["sh"] / 1000, 3) == vt["diluted_shares_m"][str(fy)], (quarter, yr["sh"])
        a = {"fy": fy, "fy_label": f"FY{fy % 100:02d}", "eps": yr["eps"], "revenue_usd_b": round(yr["ns"] / 1e6, 4),
             "diluted_shares_m": yr["sh"] / 1000, "margin": mg(yr["pt"], yr["ns"]),
             "margin_note": f"FY{fy % 100:02d} earnings from continuing operations before income taxes {usd(yr['pt'] / 1000)} / "
                            f"total revenues {usd(yr['ns'] / 1000)} ({quarter} release), the pre-tax margin",
             "gross_margin": mg(yr["gp"], yr["ns"]), "tax_rate": round(tv[2] / yr["pt"], 4),
             "tax_note": f"FY{fy % 100:02d} income tax expense (benefit) {usd(tv[2] / 1000)} / pre-tax earnings "
                         f"{usd(yr['pt'] / 1000)} ({quarter} release, as published)",
             "sales_growth": g1(v["ns"][3], yr["ns"]),
             "note": f"the {quarter} release's full year: diluted EPS from continuing operations {eps_txt(yr['eps'])}, total revenues "
                     f"${yr['ns'] / 1000:,.1f}M, {yr['sh'] / 1000:,.3f}M diluted shares (GAAP; the 10-K replaces them)"}
        assert yr["eps"] > 0
        p["fy_actual"] = a
        p["rows"]["tax"] = tl
    prints.append(p)

# each print's year-ago columns against the year-ago print (asserted, the same basis): total revenues, diluted EPS and shipments equal
# the year-ago print's own figures; gross profit and pre-tax earnings too, except where a later filing recasts the year-ago quarter: the
# 2018 prints' 2017 columns are on ASU 2017-07 (the non-service pension cost leaves cost of revenues for other nonoperating income, so
# gross profit moves and pre-tax earnings do not), each print against its own year-ago column as published
allp = {p["quarter"]: p for p in old["prints"] + prints}
regp = []
for p in prints:
    yq = f"{p['quarter'][:3]}{p['fy'] - 1}"
    b_ = allp[yq]
    a_ = p
    assert a_["raw"]["ns_prior_m"] == b_["raw"]["ns_m"] or b_.get("rev_label") is None, (a_["quarter"], yq)
    assert round(a_["raw"]["tons_prior_k"] / 100) == round(b_["raw"]["tons_k"] / 100), (a_["quarter"], yq, a_["raw"]["tons_prior_k"], b_["raw"]["tons_k"])
    for k in ("gp", "pti"):
        if abs(a_["raw"][f"{k}_prior_m"] - b_["raw"][f"{k}_m"]) > 0.0005:
            regp.append((a_["quarter"], k, b_["raw"][f"{k}_m"], a_["raw"][f"{k}_prior_m"]))
    if a_["eps_q_prior"] != b_["eps_q"]:
        regp.append((a_["quarter"], "eps", b_["eps_q"], a_["eps_q_prior"]))
RECAST = {(q_, "gp") for q_ in ("Q4 2017", "Q1 2018", "Q2 2018", "Q3 2018", "Q4 2018")}
assert all((r_[0], r_[1]) in RECAST or (r_[0], r_[1]) == ("Q1 2018", "eps") for r_ in regp), regp

# components the releases guide: aggregates shipments and price, Adjusted EBITDA: display only (the XOM production and MSFT segment
# rules, as in 2008-2017); one to three quotations per print that carries them
relmap = {x[0]: x for x in REL}
COMP = {
    "Q4 2017": [r"Same-store aggregates shipments growth of 4 to 6 percent",
                r"Same-store aggregates freight-adjusted price increase of 3 to 5 percent",
                r"Adjusted EBITDA of \$1\.150 to \$1\.250 billion, including \$50 million from Aggregates USA"],
    "Q2 2018": [r"We now project full year same-store shipment growth of between 7 and 9 percent, albeit at a lower-priced geographic mix\."],
    # (Q3 2018: its one component sentence is a preliminary outlook for the next year, which names it: left out, as the 2014-2017 batch
    # cut a quotation naming a later year)
    "Q4 2019": [r"For the full year, we expect earnings from continuing operations between \$5\.20 and \$5\.80 per diluted share with "
                r"Adjusted EBITDA between \$1\.385 and \$1\.485 billion\."],
    "Q3 2020": [r"We expect full-year 2020 Adjusted EBITDA of \$1\.285 billion to \$1\.315 billion\."],
    "Q4 2020": [r"Aggregates shipments down 2 percent to up 2 percent versus 2020",
                r"Year-over-year aggregates freight-adjusted price increase of 2 to 4 percent",
                r"Adjusted EBITDA of \$1\.340 to \$1\.440 billion"],
    "Q1 2021": [r"Aggregates shipments to increase between 1 percent and 4 percent compared to 2020",
                r"Adjusted EBITDA of between \$1\.380 and \$1\.460 billion, excluding land sale gain"],
    "Q2 2021": [r"We reiterate our full-year Adjusted EBITDA range of \$1\.380 to \$1\.460 billion\."],
    "Q3 2021": [r"As a result, we expect full-year Adjusted EBITDA to be between \$1\.430 to \$1\.460 billion in 2021 \(excluding the \$115 "
                r"million gain from a land sale completed in the first quarter and including the U\.S\. Concrete acquisition\)\."],
}
for p in prints:
    if p["quarter"] in COMP:
        f = F(relmap[p["quarter"]][3], "EX-99*" if relmap[p["quarter"]][4] == "rel" else "10-Q__*")
        p["components"] = [f.find(r_).strip() for r_ in COMP[p["quarter"]]]

# ── EPS guides: every filing that states the year's earnings from continuing operations per diluted share as a range (a release, or the
# Q1 2018 10-Q, which is the quarter's print); a reiteration with the same figures is a guide of its own date ──────────────────────────
EG = [  # fy, quarter of the filing, regex, (lo, hi)
    (2018, "Q4 2017", r"Earnings from continuing operations of \$4\.00 to \$4\.65 per diluted share", (4.00, 4.65)),
    (2018, "Q1 2018", r"As such, we reiterate our full-year expectations for 2018 earnings from continuing operations of between \$4\.00 "
                      r"and \$4\.65 per diluted share and Adjusted EBITDA of between \$1\.150 and \$1\.250 billion\.", (4.00, 4.65)),
    (2018, "Q2 2018", r"We reiterate our full-year expectations for 2018 earnings from continuing operations of between \$4\.00 and "
                      r"\$4\.65 per diluted share and Adjusted EBITDA of between \$1\.15 and \$1\.25 billion\.", (4.00, 4.65)),
    (2018, "Q3 2018", r"We now expect full year 2018 Adjusted EBITDA between \$1\.125 and \$1\.135 billion and earnings from continuing "
                      r"operations of between \$3\.85 and \$3\.95 per diluted share\.", (3.85, 3.95)),
    (2019, "Q4 2018", r"For 2019, we expect reported earnings from continuing operations of between \$4\.55 and \$5\.05 per diluted share "
                      r"and Adjusted EBITDA of between \$1\.250 and \$1\.330 billion\.", (4.55, 5.05)),
    (2019, "Q1 2019", r"As a result, we reiterate our full-year expectations for 2019 earnings from continuing operations of between "
                      r"\$4\.55 and \$5\.05 per diluted share and Adjusted EBITDA of between \$1\.250 and \$1\.330 billion\.", (4.55, 5.05)),
    (2019, "Q2 2019", r"As a result, we reiterate our full-year expectations for 2019 earnings from continuing operations of between "
                      r"\$4\.55 and \$5\.05 per diluted share and Adjusted EBITDA of between \$1\.250 and \$1\.330 billion\.", (4.55, 5.05)),
    (2019, "Q3 2019", r"We expect earnings from continuing operations between \$4\.55 and \$5\.05 per diluted share with Adjusted EBITDA "
                      r"between \$1\.250 and \$1\.330 billion\.", (4.55, 5.05)),
    (2020, "Q4 2019", r"For the full year, we expect earnings from continuing operations between \$5\.20 and \$5\.80 per diluted share "
                      r"with Adjusted EBITDA between \$1\.385 and \$1\.485 billion\.", (5.20, 5.80)),
    (2021, "Q4 2020", r"Earnings from continuing operations of \$4\.80 to \$5\.40 per diluted share", (4.80, 5.40)),
    (2021, "Q1 2021", r"Earnings from continuing operations of between \$4\.85 and \$5\.30 per diluted share, excluding land sale gain",
     (4.85, 5.30)),
]
eps_guides = []
for fy_, qq, r_, (lo, hi) in EG:
    p = next(x for x in prints if x["quarter"] == qq)
    f = F(relmap[qq][3], "EX-99*" if relmap[qq][4] == "rel" else "10-Q__*")
    doc = f"{qq} release" if relmap[qq][4] == "rel" else f"{qq} 10-Q"
    eps_guides.append({"fy": fy_, "published": p["published"], "source": p["source"], "doc": doc, "kind": "range",
                       "eps_guide": [lo, hi], "quote": f.find(r_)})
# a release that guides the year gives one per-share range at most (asserted on each release's text before its forward-looking
# statement disclaimer: every 'per diluted share' figure tied to an expectation is the range above)
for p in prints:
    quarter, fy, q, acc, kind, _ = relmap[p["quarter"]]
    f = F(acc, "EX-99*" if kind == "rel" else "10-Q__*")
    out = f.flat.split("FORWARD-LOOKING STATEMENT")[0]
    hits = re.findall(r"(?:expect|reiterate|guidance)[^.]{0,200}?\$(\d\.\d\d)[^.]{0,30}per diluted share", out)
    gq = {x for g in eps_guides if g["published"] == p["published"] for x in g["eps_guide"]}
    assert all(float(h) in gq for h in hits), (p["quarter"], hits, gq)

# ── the 2020 withdrawal and words ───────────────────────────────────────────────────────────────────────────────────────────────
withdrawals = []
p = next(x for x in prints if x["quarter"] == "Q1 2020")
withdrawals.append({"fy": 2020, "published": p["published"], "source": p["source"], "doc": "Q1 2020 release",
                    "quote": F(relmap["Q1 2020"][3], "EX-99*").find(r"Because of this uncertainty in aggregates demand, we are "
                                                                     r"withdrawing our previous financial guidance for 2020\.")})
guide_words = []
p = next(x for x in prints if x["quarter"] == "Q2 2020")
guide_words.append({"fy": 2020, "published": p["published"], "source": p["source"],
                    "quote": F(relmap["Q2 2020"][3], "EX-99*").find(r"As a result, we are not reinstating earnings guidance at this time\.")})

# ── net earnings at the Projected EBITDA midpoint over the release's diluted shares (a point; the KMI and TRGP rule, as for 2017), read
# only where the release states no per-share range for the year (the per-share figure where stated, else net earnings over shares) ──
ni_guides = []
NI = {"Q3 2020": (2020, 607), "Q2 2021": (2021, 670), "Q3 2021": (2021, 640)}
NI_SENT = (r"The following reconciliation to the mid-point of the range of 20\d\d Projected EBITDA excludes adjustments \(as noted in "
           r"Adjusted EBITDA above\) as they are difficult to forecast \(timing or amount\)\.")
for quarter, (fy_, ni) in NI.items():
    p = next(x for x in prints if x["quarter"] == quarter)
    assert not [g for g in eps_guides if g["published"] == p["published"]], (quarter, "a per-share range is stated: it wins")
    f = F(relmap[quarter][3], "EX-99*")
    k = next(k for k, ln in enumerate(f.lines) if ln.startswith(f"The following reconciliation to the mid-point of the range of {fy_}"))
    nl, nv = f.row(r"^Net earnings( attributable to Vulcan)? \| \d+$", k)
    dl, dv = f.row(r"^Discontinued operations, net of tax \| 0$", k)
    el, ev = f.row(r"^Projected EBITDA \| [\d,]+$", k)
    assert nv == [ni] and dv == [0], (quarter, nv, dv)
    shares = p["raw"]["dil_sh_m"]
    ni_guides.append({"fy": fy_, "published": p["published"], "source": p["source"], "doc": f"{quarter} release",
                      "kind": "ni_point", "ni_m": float(ni), "shares_m": shares,
                      "shares_note": f"the {quarter} release's diluted shares for the quarter, {shares:,.3f}M ('{p['rows']['sh']}')",
                      "quote": f"'{f.find(NI_SENT)}' '{nl}' '{dl}' '{el}'"})
# the releases with a per-share range also reconcile a net earnings midpoint (the per-share range is read: asserted present)
for quarter, ni in {"Q4 2017": 585, "Q2 2018": 585, "Q3 2018": 530, "Q4 2018": 640, "Q1 2019": 640, "Q2 2019": 640, "Q3 2019": 640,
                    "Q4 2019": 735, "Q4 2020": 680, "Q1 2021": 680}.items():
    f = F(relmap[quarter][3], "EX-99*")
    assert f"Net earnings | {ni}" in f.lines, quarter

# ── dividends: the quarterly rate from the first filing that states it ──────────────────────────────────────────────────────────────
dividends = []
d18 = K[2017].quote("On February 9, 2018, our Board declared a dividend of 28 cents per share for the first quarter of 2018.")
dividends.append({"published": sources[sid[("10-K", 2017)]]["published"], "quarterly": 0.28, "source": sid[("10-K", 2017)],
                  "note": f"$0.28 a quarter, $1.12 a year: '{d18}' (the FY2017 10-K, the first filing that states it)"})
for acc, rate, q_ in (("0001396009-19-000033", 0.31, "Q1 2019"), ("0001396009-20-000015", 0.34, "Q1 2020"),
                      ("0001396009-21-000019", 0.37, "Q1 2021")):
    s = add_source(("10-Q", q_), acc, f"Vulcan {q_} 10-Q, Vulcan Materials Company (CIK 1396009)",
                   f"the quarterly dividend of ${rate:.2f} a share (the first filing that states the rate)")
    t = F(acc, "10-Q__*").find(rf"Returned capital to shareholders via dividends \(\$[\d.]+ million @ \${rate:.2f} per share versus "
                               rf"\$[\d.]+ million @ \${rate - 0.03:.2f} per share\)")
    dividends.append({"published": sources[s]["published"], "quarterly": rate, "source": s,
                      "note": f"${rate:.2f} a quarter, ${rate * 4:.2f} a year: '{t}' (the {q_} 10-Q, the first filing that states it)"})
# no earlier filing states each new rate (asserted on every release, 10-K and 10-Q of the range before it)
for d in dividends[1:]:
    pat = re.compile(rf"(\${d['quarterly']:.2f}\b|{int(round(d['quarterly'] * 100))} cents)")
    for acc, r_ in ROWS.items():
        if r_[0] in ("8-K", "10-K", "10-Q") and "2017-12-01" <= r_[1][:10] and pub(acc)[0] < d["published"] and r_[1][:10] >= "2018-01-01":
            for sub in ("eightk", "tenk", "tenq"):
                p_ = os.path.join(R, sub, acc)
                if os.path.isdir(p_):
                    for fn in os.listdir(p_):
                        if fn.endswith(".rows.txt") and not fn.startswith("XML__") and (fn.startswith(("EX-99", "10-K", "10-Q", "8-K"))):
                            tx = open(os.path.join(p_, fn), encoding="utf-8", errors="replace").read()
                            assert not re.search(rf"dividend[^.]{{0,80}}{pat.pattern}|{pat.pattern}[^.]{{0,40}}per share[^.]{{0,40}}dividend", tx,
                                                 re.I), (d["published"], acc, fn)
# each release's 'Cash dividends per share of common stock' row (where printed) agrees with the rate in force on its date (asserted)
for p in prints:
    quarter, fy, q, acc, kind, _ = relmap[p["quarter"]]
    f = F(acc, "EX-99*" if kind == "rel" else "10-Q__*")
    dl = [ln for ln in f.lines if ln.startswith("Cash dividends per share of common stock |")]
    if dl:
        dq = G.nums(dl[0])[0]
        rate = [d["quarterly"] for d in old["dividends"] + dividends if d["published"] <= p["published"]][-1]
        assert dq == rate, (p["quarter"], dq, rate)

# ── assemble: the old sheet, unchanged, plus the new facts ───────────────────────────────────────────────────────────────────────
new = copy.deepcopy(old)
new["_doc"] = ("Point-in-time fact sheet for VMC retrospectives (retro/build_vmc.py): Vulcan Materials Company (NYSE: VMC). Generated by "
               "retro/generators/vmc/gen_vmc.py (2008-2009) from the filings of Legacy Vulcan Corp. (CIK 103973) and of its successor "
               "issuer Vulcan Materials Company (CIK 1396009), extended by gen_vmc_1013.py (2010-2013), gen_vmc_1417.py (2014-2017) and "
               "gen_vmc_1821.py (2018-2021); do not edit by hand.")
new["sources"].update(sources)
new["history_vintages"] += vintages
new["prints"] += prints
new["dividends"] += dividends
new["eps_guides"] += eps_guides
new["withdrawals"] += withdrawals
new["guide_words"] += guide_words
new["ni_guides"] += ni_guides
for k in old:
    if k not in ("_doc", "sources", "history_vintages", "prints", "dividends", "eps_guides", "withdrawals", "guide_words", "ni_guides"):
        assert new[k] == old_copy[k], k
for k in ("sources", "history_vintages", "prints", "dividends", "eps_guides", "withdrawals", "guide_words", "ni_guides"):
    n0 = len(old_copy[k])
    assert (list(new[k].items())[:n0] if isinstance(new[k], dict) else new[k][:n0]) == \
           (list(old_copy[k].items()) if isinstance(old_copy[k], dict) else old_copy[k]), k
for s_ in sources.values():
    assert START <= s_["published"] <= CUT
out = A.out or os.path.join(REPO, "retro", "facts", "VMC.json")
with open(out, "w", encoding="utf-8") as fh:
    json.dump(new, fh, ensure_ascii=False, indent=1)
    fh.write("\n")
with open(os.path.join(R, "checklist_vmc_1821.json"), "w", encoding="utf-8") as fh:
    json.dump(G.CHECK, fh, ensure_ascii=False, indent=1)
print(f"{out}: +{len(prints)} prints, +{len(vintages)} vintages, +{len(sources)} sources; "
      f"{sum(map(len, G.CHECK.values()))} strings for verbatim.py")
print("year-ago recasts:", regp)
for v in vintages:
    print(v["published"], v["fy_label"], {y: v["eps_normalized"][y] for y in sorted(v["eps_normalized"])}, sorted(v["eps_excluded"]),
          v["prev_fy_op_margin"], v["tax_rate"], v["groups"])
for p in prints:
    print(p["quarter"], p["published"], p["sales_pct"], p["vol_pct"], p["price_pct"], p["gm_bp"], p["ptm_bp"], p["eps_q"],
          p["eps_q_prior"], p.get("fy_actual", {}).get("eps"), p["release_time"])
for g in eps_guides:
    print(g["published"], g["fy"], g["doc"], g["eps_guide"])
for g in ni_guides:
    print(g["published"], g["ni_m"], g["shares_m"], round(g["ni_m"] / g["shares_m"], 3))
for d in dividends:
    print(d["published"], d["quarterly"])
