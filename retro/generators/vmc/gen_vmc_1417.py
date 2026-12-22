#!/usr/bin/env python3
"""Extend retro/facts/VMC.json with 2014-2017 (filings accepted 2013-12-01 to 2017-12-31), asserting that every earlier fact is
unchanged. Same discipline as gen_vmc.py and gen_vmc_1013.py (whose row readers it imports): each raw figure is read from its own
labelled row (the row text is kept in the fact and written to the verbatim checklist), every rate, margin and change is computed, and
every quote is asserted present in its own filing word for word. Only filings accepted on or before 2017-12-31 are read. The
downloads (keep them outside the repo, e.g. the session scratchpad), all from Vulcan Materials Company (CIK 1396009):

    python3 retro/tools/edgar.py index 1396009 <dir>
    python3 retro/tools/edgar.py fetch 1396009 <dir> --from 2013-12-01 --to 2017-12-31 --forms 8-K 8-K/A 10-K 10-K/A 10-Q

    python3 -I retro/generators/vmc/gen_vmc_1417.py --filings <dir> [--facts-in <2008-2013 sheet>] [--out retro/facts/VMC.json]
    python3 -I retro/tools/verbatim.py <dir>/checklist_vmc_1417.json

--facts-in is the 2008-2013 sheet gen_vmc_1013.py writes (default: retro/facts/VMC.json, which must then hold 2008-2013 only). What
the batch reads and decides is in retro/README.md, "VMC 2014-2017". A later batch appends to the sheet this script writes the same way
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
START, CUT = "2014-01-01", "2017-12-31"
CIK = G.NEW
ROWS = {r[3]: r for r in json.load(open(os.path.join(R, "allrows.json")))}
chart = retro_tool.chart("VMC")
off = chart["meta"]["gmtoffset"]
TDAYS = sorted({dt.datetime.fromtimestamp(t + off, dt.timezone.utc).date().isoformat()
                for t, c in zip(chart["timestamp"], chart["indicators"]["quote"][0]["close"]) if c is not None})
IN = A.facts_in or os.path.join(REPO, "retro", "facts", "VMC.json")
old = json.load(open(IN, encoding="utf-8"))
old_copy = copy.deepcopy(old)
assert all(s["published"] <= "2013-12-31" for s in old["sources"].values()), "--facts-in must be the 2008-2013 sheet"
assert len(old["sources"]) == 46 and len(old["history_vintages"]) == 7 and len(old["prints"]) == 26, "the 2008-2013 sheet"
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
TENK = {2013: "0001396009-14-000006", 2014: "0001396009-15-000005", 2015: "0001396009-16-000044", 2016: "0001396009-17-000005"}
for fy, acc in TENK.items():
    add_source(("10-K", fy), acc, f"Vulcan FY{fy} 10-K, Vulcan Materials Company (CIK 1396009)",
               "the selected financial data, the statements of earnings and cash flows, the segment note, the business and risk-factor "
               "words; history vintage" + ("; the quarterly dividend rate for 2014" if fy == 2013 else
                                           "; the quarterly dividend rate for 2016" if fy == 2015 else ""))
K = {fy: F(acc, "10-K__*") for fy, acc in TENK.items()}
# the revenue line: net sales in the FY2013 10-K, total revenues (net sales plus delivery revenues) from the FY2014 10-K, which restates
# 2010-2014 on that basis (2009 and earlier stay net sales as the earlier vintages carry them: a seam, as published)
REVL = {2013: "Net sales", 2014: "Total revenues", 2015: "Total revenues", 2016: "Total revenues"}

old_v = old["history_vintages"]
v12 = old_v[-1]
assert v12["fy_label"] == "FY12" and v12["eps_normalized"]["2008"] == 2.08 and sorted(v12["eps_excluded"]) == ["2010", "2011", "2012"]


def item6(fy):
    """{year: (diluted EPS from continuing operations, revenue $M)} and the rows, from the FY10-K's Item 6 (five years)."""
    f = K[fy]
    i = f.index("SELECTED FINANCIAL DATA")
    hl, _ = f.row(rf"^(.*\| )?\$?{fy} \| \$?{fy - 1} \| \$?{fy - 2} \| \$?{fy - 3} \| \$?{fy - 4}$", i)
    j = f.index(hl, i)
    nl, nv = row_after(f, rf"^{REVL[fy]} \| \$?[\d,]+\.\d", j, 5)
    d = f.index("Diluted earnings (loss) per share", j)
    el, ev = row_after(f, r"^Continuing operations \|", d, 5)
    years = [fy - k for k in range(5)]
    return {y: (ev[k], nv[k]) for k, y in enumerate(years)}, [hl, nl, el]


def statement(fy):
    """The statement of earnings (three years), the cash flow rows and the diluted share counts, from the FY10-K's Item 8."""
    f = K[fy]
    i = next(k for k, ln in enumerate(f.lines) if re.match(rf"^{REVL[fy]} \| \$?\s?\d,\d{{3}},\d{{3}} \|", ln))
    st = {"ns": row_after(f, rf"^{REVL[fy]} \| \$?\s?[\d,]{{7,}}", i, 3)}
    for k, r_ in {"gp": r"^Gross profit \| \$?\s?[\d,]{6,}",
                  "pt": r"^(Earnings \(loss\) |Loss |Earnings )from continuing operations before income taxes \|",
                  "tax": r"^Total (provision for \(benefit from\) income taxes|income tax expense|benefit from income taxes) \|",
                  "eps": r"^Continuing operations \|"}.items():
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
    return st


I6 = {fy: item6(fy) for fy in TENK}
ST = {fy: statement(fy) for fy in TENK}
# the FY2013 10-K's total revenues (statement of earnings, 2011-2013): the basis the FY2014 10-K restates to (asserted below)
TR13 = row_after(K[2013], r"^Total revenues \| [\d,]{7,}", next(k for k, ln in enumerate(K[2013].lines)
                                                                    if re.match(r"^Net sales \| \$?\s?\d,\d{3},\d{3} \|", ln)), 3)

# the overlapping years equal the earlier filings' (asserted): the FY2013 10-K's 2009-2012 equal the FY2012 vintage's (EPS and net
# sales); the FY2014 10-K's 2011-2013 total revenues equal the FY2013 10-K's statement; each later 10-K's overlapping years equal the
# earlier 10-K's
for y in (2009, 2010, 2011, 2012):
    assert I6[2013][0][y][0] == v12["eps_gaap"][str(y)], (y, I6[2013][0][y])
    assert round(I6[2013][0][y][1] / 1000, 4) == v12["revenue_usd_b"][str(y)], (y, I6[2013][0][y])
for k, y in enumerate((2013, 2012, 2011)):
    assert round(TR13[1][k] / 1000, 1) == I6[2014][0][y][1], (y, TR13[1][k], I6[2014][0][y])
    assert I6[2014][0][y][0] == I6[2013][0][y][0], y
for fy in (2015, 2016):
    for y, (e, n) in I6[fy][0].items():
        if y in I6[fy - 1][0]:
            assert (e, n) == I6[fy - 1][0][y], (fy, y, (e, n), I6[fy - 1][0][y])
CYC = r"Furthermore, our sales and earnings are sensitive to national, regional and local economic conditions(, demographic and " \
      r"population fluctuations,)? and particularly to cyclical swings in construction spending, primarily in the private sector\."
SEGS = r"We have four operating segments organized around our principal product lines: [A-Za-z ,]+( \(formerly Cement\))?\."
LOSS_WHY = ("a loss per diluted share from continuing operations, and no filing prints the year's EPS excluding its one-offs, so it has "
            "no P/E: excluded as the latest year (its own days leave the P/E window) and then a gap (the MU, NEM and WMB rule)")
# what the vintages' notes quote, asserted in each 10-K
GAINS13 = r"[^.]*gains? on (the )?sale[^.]*2013[^.]*\."
ENERGY = r"Our principal sources of energy are electricity, diesel fuel, natural gas and coal\."
CLIMATE_H = r"Climate change and climate change legislation or regulations may adversely impact our business"
CLIMATE_C = r"There is also a potential for climate change legislation and regulation to adversely impact the cost of purchased energy and electricity\."
# the adjusted EPS of the Q4 2015 and Q4 2016 releases (display only; see the releases below)

all_v = list(old_v)
vintages = []
for fy in sorted(TENK):
    f, (i6, i6rows), st = K[fy], I6[fy], ST[fy]
    prev = all_v[-1]
    eps, gaap, esrc, rev, rsrc, sh, ssrc, excl = {}, {}, {}, {}, {}, {}, {}, {}
    s10k = sid[("10-K", fy)]
    shares3 = {fy - k: st["sh"][1][k] / 1000 for k in range(3)}
    for y in range(fy - 9, fy + 1):
        ys = str(y)
        if y in i6:
            e, n = i6[y]
            gaap[ys], esrc[ys] = e, s10k
            eps[ys] = e
            rev[ys], rsrc[ys] = round(n / 1000, 4), s10k
        else:
            eps[ys], gaap[ys], esrc[ys] = prev["eps_normalized"][ys], prev["eps_gaap"][ys], prev["eps_sources"][ys]
            rev[ys], rsrc[ys] = prev["revenue_usd_b"][ys], prev["revenue_sources"][ys]
        if y in shares3:
            sh[ys], ssrc[ys] = round(shares3[y], 3), s10k
        else:
            sh[ys], ssrc[ys] = prev["diluted_shares_m"][ys], prev["shares_sources"][ys]
        if eps[ys] < 0:
            assert 2010 <= y <= 2012, (fy, y)
            excl[ys] = prev["eps_excluded"][ys]               # FY2010-FY2012, as the 2010-2013 vintages exclude them
    assert eps["2013"] == 0.16 and all(eps[y] > 0 for y in eps if int(y) >= 2013), (fy, eps)
    # the shares the earlier vintage holds for its overlapping years are unchanged (asserted)
    for y in sh:
        if y in prev["diluted_shares_m"]:
            assert sh[y] == prev["diluted_shares_m"][y], (fy, y, sh[y], prev["diluted_shares_m"][y])
    for y in eps:
        if y in prev["eps_normalized"] and int(y) < fy - 4:
            assert eps[y] == prev["eps_normalized"][y] and rev[y] == prev["revenue_usd_b"][y], (fy, y)
    ns_, gp_, pt_, tx_ = st["ns"][1], st["gp"][1], st["pt"][1], st["tax"][1]
    assert round(ns_[0] / 1000, 1) == round(i6[fy][1], 1), (fy, ns_, i6[fy])
    assert st["eps"][1][0] == i6[fy][0], (fy, st["eps"], i6[fy])
    why = (f"'{f.find(SEGS)}' '{f.find(CYC)}' (the FY{fy} 10-K's own words: CYCLICAL, the CAT, TMO and UPS rule; label only)")
    # segment revenues (the segment note): FY2013 net sales after intersegment eliminations (four segments, Cement among them); from the
    # FY2014 10-K total revenues by segment, the Aggregates and Calcium intersegment sales deducted (Aggregates, Asphalt Mix, Concrete
    # and Calcium, formerly Cement)
    k0 = f.index("SEGMENT FINANCIAL DISCLOSURE")
    groups, groups_rows = [], []
    if fy == 2013:
        pos = k0
        for nm in ["Aggregates", "Concrete", "Asphalt Mix", "Cement"]:
            pos = f.index(nm, pos)
            assert f.lines[pos] == nm, (fy, nm, f.lines[pos])
            ln, gv = row_after(f, r"^Net sales \| \$?\s?[\d,]+\.\d", pos, 3)
            pos = f.index(ln, pos) + 1
            groups_rows.append(f"{nm}: {ln}")
            groups.append([nm, round(gv[0] / 1000, 4), g1(gv[1], gv[0])])
        gbasis = f"FY{fy % 100:02d} segment net sales after intersegment eliminations (the FY{fy} 10-K's segment note)"
        tot = ns_[0] / 1e6
    else:
        ul = next(ln for ln in f.lines[k0 + 1:k0 + 8] if ln.startswith(("in millions", "in thousands")))
        unit = 1000 if ul.startswith("in millions") else 1e6
        seg = {}
        for key, r_ in {"Aggregates": r"^Aggregates( \d)? \| \$", "Asphalt Mix": r"^Asphalt Mix( \d)? \| ",
                        "Concrete": r"^Concrete( [\d, ]+)? \| ", "Calcium": r"^Calcium( \d)? \| ",
                        "agg_ix": r"^Aggregates intersegment sales \| ", "cal_ix": r"^Calcium intersegment sales \| "}.items():
            seg[key] = row_after(f, r_, k0, 3)
        net = {"Aggregates": [a + b for a, b in zip(seg["Aggregates"][1], seg["agg_ix"][1])],
               "Asphalt Mix": seg["Asphalt Mix"][1], "Concrete": seg["Concrete"][1],
               "Calcium": [a + b for a, b in zip(seg["Calcium"][1], seg["cal_ix"][1])]}
        for nm in ("Aggregates", "Asphalt Mix", "Concrete", "Calcium"):
            groups.append([nm, round(net[nm][0] / unit, 4), g1(net[nm][1], net[nm][0])])
        groups_rows = [v_[0] for v_ in seg.values()]
        gbasis = (f"FY{fy % 100:02d} segment total revenues less the Aggregates and Calcium intersegment sales (the FY{fy} 10-K's segment "
                  "note; Calcium is the former Cement segment)")
        tot = ns_[0] / 1e6
    assert abs(sum(g[1] for g in groups) - round(tot, 4)) < 0.0006, (fy, groups, tot)
    carried = sorted(int(y) for y in eps if esrc[y] != s10k and y != "2008")
    sales13 = ""
    note = ("GAAP diluted EPS from continuing operations before the cumulative effects of accounting changes, each year from the latest "
            f"filing that reports it ({fy - 4}-{fy} the FY{fy} 10-K's selected financial data"
            + (f"; {carried[0]}-{carried[-1]} as the earlier vintages carry them" if carried else "")
            + "; to 2000 net earnings per diluted share with the Chemicals business, from 2001 continuing operations without it: seams as "
              "published; per-share figures on the basis after the 1999 three-for-one split)"
            + ("; FY08 $2.08, the Q4 2008 release's figure for the year without only the cement goodwill impairment (the ACN rule, as the "
               "earlier vintages hold it)" if "2008" in eps else "")
            + "; no year meets the AAPL FY2002 test or its mirror on the items the filings list"
            + "; FY09 $0.16 and FY13 $0.16 kept at GAAP: their gains on sale are a line of every year's statement (the 2010-2013 reading)"
            + "".join(f"; FY{int(y) % 100:02d} {eps_txt(eps[y])} excluded, a loss with no figure excluding only one-offs" for y in sorted(excl))
            + (f"; FY14 $1.56 at GAAP with the Florida cement and concrete sale's gain in (the FY{fy} 10-K's footnote: '"
               + f.find(r"Earnings from continuing operations for 2014 include a pretax gain of \$211\.4 million \(net of \$16\.5 million of "
                        r"disposition related charges\) referable to the sale of our cement and concrete businesses in the Florida area")
               + "'; its listed items net under the year's EPS without them, so the mirror test is not met)" if fy >= 2014 else "")
            + ("; revenue: net sales to 2013 (this 10-K's five years and the earlier vintages')" if fy == 2013 else
               f"; revenue: total revenues (net sales plus delivery revenues) for {fy - 4}-{fy} as the FY{fy} 10-K reports them, net sales "
               "for the earlier years as the earlier vintages carry them: a seam, as published"))
    cfo, capex = st["cfo"][1][0], st["capex"][1][0]
    buy_txt = (f"purchases of common stock ${-st['buy'][1][0] / 1000:,.1f}M in {fy}" if st["buy"][0] and st["buy"][1][0] else
               f"no purchases of common stock in {fy} (the statement of cash flows lists none)")
    tx_rate = round(tx_[0] / pt_[0], 4)
    rl = REVL[fy].lower()
    # live themes, read on this 10-K's own words (text and exhibits): CLOUD (from 2012-10-30), ECOMMERCE (2015-01-01), STREAMING
    # (2015-08-04) and ENERGY_TRANSITION (2015-12-12)
    txt = (f.text + "\n" + "\n".join(open(p, encoding="utf-8", errors="replace").read() for p in F(TENK[fy]).files)).lower()
    assert "cloud" not in txt and "e-commerce" not in txt and "ecommerce" not in txt and "streaming" not in txt, fy
    energy_q, climate_h, climate_c = f.find(ENERGY), f.find(CLIMATE_H), f.find(CLIMATE_C)
    vint = {
        "published": sources[s10k]["published"], "sources": [s10k], "company": "Vulcan Materials Company", "exchange": "NYSE",
        "symbol": "VMC",
        "business_line": ("construction aggregates (crushed stone, sand and gravel), asphalt mix and ready-mixed concrete, and cement in Florida"
                          if fy == 2013 else "construction aggregates (crushed stone, sand and gravel), asphalt mix, ready-mixed concrete "
                          "and calcium products"),
        "fy_label": f"FY{fy % 100:02d}", "fiscal_year_ends": {y: f"{y}-12-31" for y in eps},
        "eps_normalized": eps, "eps_gaap": gaap, "eps_sources": esrc, "eps_excluded": excl, "eps_first_excluded": {},
        "revenue_usd_b": rev, "revenue_sources": rsrc, "diluted_shares_m": sh, "shares_sources": ssrc,
        "pe_window_start": "1997-01-01",
        "prev_fy_op_margin": mg(pt_[0], ns_[0]),
        "prev_fy_op_margin_note": f"FY{fy % 100:02d} earnings (loss) from continuing operations before income taxes {usd(pt_[0] / 1000)} / "
                                  f"{rl} {usd(ns_[0] / 1000)} (FY{fy} 10-K), the pre-tax margin",
        "check_pretax_margin": mg(pt_[0], ns_[0]),
        "check_pretax_note": f"FY{fy % 100:02d} earnings (loss) from continuing operations before income taxes / {rl}",
        "tax_rate": tx_rate,
        "tax_note": f"FY{fy % 100:02d} provision (benefit) for income taxes {usd(tx_[0] / 1000)} / pre-tax earnings (loss) {usd(pt_[0] / 1000)} "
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
        "rows": {k_: v_[0] for k_, v_ in st.items() if v_[0]} | {"item6": " ; ".join(i6rows)},
        "cloud_note": (f"the FY{fy} 10-K contains no 'cloud' (its text and exhibits searched): cloud computing is no part of Vulcan's "
                       "business or its stated risks"),
        # (VMC 2014-2017) the themes live from 2015, each read on this 10-K's own words (text only)
        "theme_notes": {
            "ECOMMERCE": (f"the FY{fy} 10-K contains no 'e-commerce' (its text and exhibits searched): Vulcan sells aggregates, asphalt "
                          "mix and concrete to construction customers, no retail or distribution business"),
            "STREAMING": f"the FY{fy} 10-K contains no 'streaming' (its text and exhibits searched): no media business",
            "ENERGY_TRANSITION": (f"Vulcan holds no oil, gas or coal reserves and no refining; it buys its energy ('{energy_q}'), and the "
                                  f"FY{fy} 10-K's climate words are a regulatory and energy-cost risk to an energy user: '{climate_h}' "
                                  f"'{climate_c}'"),
        },
    }
    if fy >= 2014:
        vint["rev_basis"] = "total revenues"
    vintages.append(vint)
    all_v.append(vint)

# ── the quarterly prints: the earnings releases (8-K Item 2.02, Exhibit 99.1) and, for Q1 2015 and Q1 2017 (no release filed), the 10-Q ──
REL = [  # quarter, fy, q, acc, kind, next print
    ("Q4 2013", 2013, 4, "0001144204-14-006484", "rel", "Q1 print (early May)"),
    ("Q1 2014", 2014, 1, "0001144204-14-027867", "rel", "Q2 print (early August)"),
    ("Q2 2014", 2014, 2, "0001144204-14-046955", "rel", "Q3 print (early November)"),
    ("Q3 2014", 2014, 3, "0001144204-14-064912", "rel", "Q4 print (February)"),
    ("Q4 2014", 2014, 4, "0001144204-15-006128", "rel", "Q1 print (early May)"),
    ("Q1 2015", 2015, 1, "0001396009-15-000014", "10q", "Q2 print (early August)"),
    ("Q2 2015", 2015, 2, "0001144204-15-046164", "rel", "Q3 print (early November)"),
    ("Q3 2015", 2015, 3, "0001144204-15-062361", "rel", "Q4 print (February)"),
    ("Q4 2015", 2015, 4, "0001144204-16-078932", "rel", "Q1 print (early May)"),
    ("Q1 2016", 2016, 1, "0001144204-16-098571", "rel", "Q2 print (early August)"),
    ("Q2 2016", 2016, 2, "0001144204-16-115638", "rel", "Q3 print (early November)"),
    ("Q3 2016", 2016, 3, "0001144204-16-131110", "rel", "Q4 print (February)"),
    ("Q4 2016", 2016, 4, "0001144204-17-006524", "rel", "Q1 print (early May)"),
    ("Q1 2017", 2017, 1, "0001396009-17-000011", "10q", "Q2 print (early August)"),
    ("Q2 2017", 2017, 2, "0001144204-17-040004", "rel", "Q3 print (early November)"),
    ("Q3 2017", 2017, 3, "0001144204-17-055616", "rel", "Q4 print (February)"),
]
# the 10-Qs' price sentences (no table of the freight-adjusted price: the stated change, the encoding of the Q2 2007 print)
PRICE10Q = {"Q1 2015": (r"Average freight-adjusted sales price increased 4% despite negative product mix", 4.0),
            "Q1 2017": (r"Freight-adjusted sales price increased 5%, or \$0\.57 per ton", 5.0)}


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
                         f"{quarter}: revenues, gross profit, earnings from continuing operations before income taxes, diluted EPS and shares, "
                         "aggregates shipments and the freight-adjusted aggregates price" + (", the full year" if q == 4 else "")
                         + (", the 2017 projected net earnings" if quarter in ("Q4 2016", "Q2 2017", "Q3 2017") else ""))
    else:
        src = add_source(("10-Q", quarter), acc, f"Vulcan {quarter} 10-Q, Vulcan Materials Company (CIK 1396009)",
                         f"{quarter} (no earnings release was filed for the quarter: the 10-Q is the print): total revenues, gross profit, "
                         "earnings from continuing operations before income taxes, diluted EPS and shares, aggregates unit shipments and the "
                         "stated change in the freight-adjusted aggregates price")
    i0 = next(k for k, ln in enumerate(f.lines) if re.match(r"^(Net sales|Total revenues) \| \$?\s?[\d,]{6,}", ln))
    rows, v = {}, {}
    rows["ns"], v["ns"] = f.row(r"^(Net sales|Total revenues) \| \$?\s?[\d,]{6,}", i0)
    rev_label = "net sales" if rows["ns"].startswith("Net sales") else "total revenues"
    rows["gp"], v["gp"] = f.row(r"^Gross profit \| \$?\s?\(?[\d,]{3,}", i0)
    rows["pt"], v["pt"] = pretax(f, i0)
    d = next(k for k, ln in enumerate(f.lines) if k > i0 and re.match(r"^Diluted (net )?earnings( \(loss\))? per (common )?share$", ln))
    rows["eps"], v["eps"] = f.row(r"^Continuing operations \| \$?\s?\(?\s?\d+\.\d\d", d)
    rows["sh"], v["sh"] = f.row(r"^Assuming dilution \| [\d,]+", i0)
    if kind == "rel":
        rows["tons"], v["tons"] = f.row(r"^Aggregates - tons( \([a-z]\)| \d)? \| [\d,]+")
        rows["price"], v["price"] = f.row(r"^(Aggregates \(freight-adjusted\) \([a-z]\)|Freight-adjusted sales price( \([a-z]\)| \d)?) \| ")
    else:
        rows["tons"], v["tons"] = f.row(r"^Unit shipments - tons \| \d+\.\d \| \d+\.\d$")
    n = 4 if (kind == "rel" and q in (2, 3, 4)) else 2
    for k in v:
        assert len(v[k]) == (2 if k == "tons" and kind == "10q" else n), (quarter, k, rows[k], v[k])
    tons_k = [x * 1000 for x in v["tons"]] if kind == "10q" else v["tons"]
    if kind == "10q":
        pq, ppct = PRICE10Q[quarter]
        rows["price"] = f.find(pq)
        price, price_prior, price_stated = None, None, ppct
    else:
        price, price_prior, price_stated = v["price"][0], v["price"][1], None
    raw = {"ns_m": v["ns"][0] / 1000, "ns_prior_m": v["ns"][1] / 1000, "gp_m": v["gp"][0] / 1000, "gp_prior_m": v["gp"][1] / 1000,
           "pti_m": v["pt"][0] / 1000, "pti_prior_m": v["pt"][1] / 1000, "eps_q": v["eps"][0], "eps_q_prior": v["eps"][1],
           "dil_sh_m": v["sh"][0] / 1000, "tons_k": tons_k[0], "tons_prior_k": tons_k[1],
           "price": price, "price_prior": price_prior, "price_pct_stated": price_stated}
    timing = (f"8-K {when}" if kind == "rel" else f"10-Q {when} (no earnings release was filed for {quarter})")
    p = {"quarter": quarter, "fy": fy, "q": q, "published": day, "source": src, "release": day, "release_time": timing,
         "raw": raw, "rows": rows,
         "sales_b": round(raw["ns_m"] / 1000, 4), "sales_pct": g1(raw["ns_prior_m"], raw["ns_m"]),
         "vol_pct": g1(raw["tons_prior_k"], raw["tons_k"]),
         "price_pct": price_stated if price is None else g1(price_prior, price),
         "gm": mg(raw["gp_m"], raw["ns_m"]),
         "gm_bp": round((mg(raw["gp_m"], raw["ns_m"]) - mg(raw["gp_prior_m"], raw["ns_prior_m"])) * 100, 1),
         "ptm": mg(raw["pti_m"], raw["ns_m"]),
         "ptm_bp": round((mg(raw["pti_m"], raw["ns_m"]) - mg(raw["pti_prior_m"], raw["ns_prior_m"])) * 100, 1),
         "eps_q": raw["eps_q"], "eps_q_prior": raw["eps_q_prior"], "diluted_shares_m": round(raw["dil_sh_m"], 3), "next_print": nxt}
    if rev_label != "net sales":
        p["rev_label"] = rev_label           # (VMC 2014-2017) from the Q3 2014 release the statements print total revenues only
    p["sales_note"] = f"{rev_label} ${raw['ns_m']:,.1f}M vs ${raw['ns_prior_m']:,.1f}M a year earlier ({p['sales_pct']:+.1f}%)"
    if price is None:
        p["seg_note"] = (f"aggregates shipments {tons_k[0] / 1000:,.1f}M tons vs {tons_k[1] / 1000:,.1f}M ({p['vol_pct']:+.1f}%), "
                         f"freight-adjusted aggregates price {price_stated:+.1f}% (stated: '{rows['price']}')")
    else:
        p["seg_note"] = (f"aggregates shipments {raw['tons_k'] / 1000:,.1f}M tons vs {raw['tons_prior_k'] / 1000:,.1f}M ({p['vol_pct']:+.1f}%), "
                         f"freight-adjusted aggregates price ${raw['price']:.2f} vs ${raw['price_prior']:.2f} ({p['price_pct']:+.1f}%)")
    p["margin_note"] = (f"gross margin {p['gm']:.2f}% of {rev_label} ({p['gm_bp']:+.0f}bp), earnings (loss) from continuing operations "
                        f"before income taxes {usd(raw['pti_m'])}, a {p['ptm']:.2f}% pre-tax margin ({p['ptm_bp']:+.0f}bp)")
    p["eps_note"] = f"diluted from continuing operations {eps_txt(raw['eps_q'])} vs {eps_txt(raw['eps_q_prior'])}"
    if q == 4:
        yr = {"ns": v["ns"][2], "gp": v["gp"][2], "pt": v["pt"][2], "eps": v["eps"][2], "sh": v["sh"][2]}
        tl, tv = f.row(r"^(Provision for (\(benefit from\) )?income taxes|Income tax expense) \| ", i0)
        assert len(tv) == 4, (quarter, tl)
        vt = next(x for x in vintages if x["fy_label"] == f"FY{fy % 100:02d}")
        # the release's full year equals the 10-K's (asserted)
        assert yr["eps"] == vt["eps_gaap"][str(fy)] and round(yr["ns"] / 1e6, 4) == vt["revenue_usd_b"][str(fy)], (quarter, yr)
        assert round(yr["sh"] / 1000, 3) == vt["diluted_shares_m"][str(fy)], (quarter, yr["sh"])
        a = {"fy": fy, "fy_label": f"FY{fy % 100:02d}", "eps": yr["eps"], "revenue_usd_b": round(yr["ns"] / 1e6, 4),
             "diluted_shares_m": yr["sh"] / 1000, "margin": mg(yr["pt"], yr["ns"]),
             "margin_note": f"FY{fy % 100:02d} earnings (loss) from continuing operations before income taxes {usd(yr['pt'] / 1000)} / "
                            f"{rev_label} {usd(yr['ns'] / 1000)} ({quarter} release), the pre-tax margin",
             "gross_margin": mg(yr["gp"], yr["ns"]), "tax_rate": round(tv[2] / yr["pt"], 4),
             "tax_note": f"FY{fy % 100:02d} provision (benefit) for income taxes {usd(tv[2] / 1000)} / pre-tax earnings (loss) "
                         f"{usd(yr['pt'] / 1000)} ({quarter} release, as published)",
             "sales_growth": g1(v["ns"][3], yr["ns"]),
             "note": f"the {quarter} release's full year: diluted EPS from continuing operations {eps_txt(yr['eps'])}, {rev_label} "
                     f"${yr['ns'] / 1000:,.1f}M, {yr['sh'] / 1000:,.3f}M diluted shares (GAAP; the 10-K replaces them)"}
        assert yr["eps"] > 0
        p["fy_actual"] = a
        p["rows"]["tax"] = tl
    prints.append(p)

# the 10-Q prints' year-ago columns equal the year-ago releases' (asserted: the same basis)
for qq, yq in (("Q1 2015", "Q1 2014"), ("Q1 2017", "Q1 2016")):
    a_, b_ = next(p for p in prints if p["quarter"] == qq), next(p for p in prints if p["quarter"] == yq)
    # the gross profit and pre-tax earnings are the year-ago release's; Q1 2016's EPS is revised by the Q1 2017 10-Q for ASU 2016-09,
    # adopted in the fourth quarter of 2016 (excess tax benefits in income tax expense: $0.15 to $0.31), each print against its own
    # year-ago column as published
    assert a_["raw"]["gp_prior_m"] == b_["raw"]["gp_m"] and a_["raw"]["pti_prior_m"] == b_["raw"]["pti_m"], (qq, yq)
    assert a_["eps_q_prior"] == b_["eps_q"] or (qq, a_["eps_q_prior"], b_["eps_q"]) == ("Q1 2017", 0.31, 0.15), (qq, yq)
    assert round(a_["raw"]["tons_prior_k"] / 1000, 1) == round(b_["raw"]["tons_k"] / 1000, 1), (qq, yq)
    if b_.get("rev_label"):
        assert a_["raw"]["ns_prior_m"] == b_["raw"]["ns_m"], (qq, yq)

# components the releases (and the two 10-Qs) guide: aggregates shipments and price, Adjusted EBITDA: display only (the XOM production and
# MSFT segment rules, as in 2008-2013); one to three quotations per print that carries them
relmap = {x[0]: x for x in REL}
COMP = {
    "Q4 2013": [r"As a result, we expect aggregates shipments in 2014 to increase 4 to 7 percent from the prior year\.",
                r"Overall, we expect the average freight-adjusted selling price to increase 3 to 5 percent, with the timing and rate of price "
                r"increases varying across our markets\."],
    "Q1 2014": [r"Sales momentum over the last twelve months supports our confidence in the full year aggregates volume and price growth "
                r"projections we provided in February\."],
    "Q2 2014": [r"We now expect our full year 2014 aggregates shipments to be 7 to 9 percent higher than the prior year, as compared to our "
                r"prior estimate of a 4 to 7 percent increase\.",
                r"We are maintaining our outlook for full year freight-adjusted aggregates pricing to improve 3 to 5 percent from the prior year\."],
    "Q3 2014": [r"Strong full year aggregates volume growth near the top end of guidance range of between 7 and 9 percent, assuming normal "
                r"weather patterns in the fourth quarter",
                r"Full year pricing growth at the low end of guidance range of between 3 and 5 percent"],
    "Q4 2014": [r"Based on these market trends, the Company expects to generate Adjusted EBITDA of \$775 to \$825 million in 2015\.",
                r"Full year aggregates shipments of approximately 180 million tons, up 11 percent from the prior year\.",
                r"Full year increase in average freight-adjusted aggregates pricing of 6 percent, with unit margins continuing to grow faster "
                r"than pricing\."],
    "Q1 2015": [r"Our full year expectations for 2015 include Adjusted EBITDA of \$775 to \$825 million[^.]*\."],
    "Q2 2015": [r"As a result, we are reaffirming our expectation for Adjusted EBITDA of \$775 to \$825 million[^.]*\."],
    "Q3 2015": [r"We are reaffirming our expectation for full year Adjusted EBITDA of \$775 to \$825 million, assuming normal weather patterns "
                r"in the fourth quarter\."],
    "Q4 2015": [r"Our expectation for full year Adjusted EBITDA of \$1\.0 to \$1\.1 billion is driven by[^.]*\.",
                r"Aggregates shipments of approximately 191 million tons, up 7 percent from 2015",
                r"Increase in average freight-adjusted aggregates pricing of 7 percent, with unit margins continuing to grow faster than pricing"],
    "Q1 2016": [r"Our fast start through the first quarter has put us ahead of our original plans and tracking towards the high end of our "
                r"full year Adjusted EBITDA guidance of \$1\.0 to \$1\.1 billion\.",
                r"In addition, we now project full year 2016 aggregates shipments to be 8 to 9 percent higher than 2015 \(vs\. our prior 7 "
                r"percent growth estimate\)\."],
    "Q2 2016": [r"Although we still expect full year aggregates shipments to exceed 190 million tons, two key factors will be important to "
                r"realizing full year shipment growth of 8 to 9 percent[^.]*\."],
    "Q3 2016": [r"Consistent with communications during our late September investor event in Atlanta, we expect full year 2016 Adjusted "
                r"EBITDA of \$1 billion, a 20 percent increase over the prior year\."],
    "Q4 2016": [r"Our expectation for full year Adjusted EBITDA of \$1\.125 to \$1\.225 billion is driven by[^.]*\.",
                r"Aggregates shipments growth of 5 to 8 percent from 2016, with growth weighted more toward the second half of the year",
                r"Freight-adjusted aggregates price increase of 5 to 7 percent, with unit margins continuing to grow faster than pricing"],
    "Q1 2017": [r"Our first quarter results were in line with our full year plans, and we reaffirm our expectation for full year Adjusted "
                r"EBITDA of between \$1\.125 and \$1\.225 billion\."],
    "Q2 2017": [r"Given these factors and the significant shortfall to plan experienced in the second quarter, we have revised our outlook "
                r"for shipments to between 182 and 187 million tons\.",
                r"Primarily due to this lower expectation for 2017 aggregates shipments, we now project full year Adjusted EBITDA of between "
                r"\$1\.05 and \$1\.13 billion\."],
    "Q3 2017": [r"[^.]*we now expect full year aggregates shipments to approximate the prior year, with full year Adjusted EBITDA of "
                r"approximately \$1 billion\.”?"],
}
for p in prints:
    if p["quarter"] in COMP:
        f = F(relmap[p["quarter"]][3], "EX-99*" if relmap[p["quarter"]][4] == "rel" else "10-Q__*")
        p["components"] = [f.find(r_).strip() for r_ in COMP[p["quarter"]]]

# no release or 10-Q of the range gives an EPS figure for a year ahead: the outlooks are Adjusted EBITDA with shipments, price, segment
# gross profit, SAG, interest, DDA&A and tax-rate assumptions (asserted on the releases' outlook paragraphs: none pairs an expectation
# with a per-share figure). The one earnings figure for a year ahead is the 2017 net earnings in the reconciliation of the Projected
# EBITDA midpoint (the Q4 2016, Q2 2017 and Q3 2017 releases), read below as a GAAP earnings guide (the KMI and TRGP rule).
for p in prints:
    quarter, fy, q, acc, kind, _ = relmap[p["quarter"]]
    if kind != "rel":
        continue
    f = F(acc, "EX-99*")
    out = f.flat.split("FORWARD-LOOKING STATEMENT")[0]
    hits = re.findall(r"(?:expect|anticipat|project|guidance)[^.]{0,200}per (?:diluted )?share", out)
    assert not [h for h in hits if not re.search(r"(were|was|include[sd]?|included|related)", h)], (p["quarter"], hits)

# ── the 2017 earnings guide: net earnings at the Projected EBITDA midpoint over the release's diluted shares (a point) ──────────────
ni_guides = []
NI = {"Q4 2016": (r"The following reconciliation to the mid-point of the range of 2017 Projected EBITDA excludes adjustments for the "
                  r"future outcome of legal proceedings, charges associated with divested operations, asset impairment and other unusual "
                  r"gains and losses due to the uncertainty in predicting these items\.", 530),
      "Q2 2017": (r"The following reconciliation to the mid-point of the range of 2017 Projected EBITDA excludes adjustments for the "
                  r"future outcome of legal proceedings, charges associated with divested operations, asset impairment and other unusual "
                  r"gains and losses\.", 430),
      "Q3 2017": (r"The following reconciliation to the mid-point of the range of 2017 Projected EBITDA excludes adjustments for charges "
                  r"associated with divested operations, asset impairment and other unusual gains and losses\.", 380)}
for quarter, (sent, ni) in NI.items():
    p = next(x for x in prints if x["quarter"] == quarter)
    f = F(relmap[quarter][3], "EX-99*")
    k = next(k for k, ln in enumerate(f.lines) if ln.startswith("The following reconciliation to the mid-point of the range of 2017"))
    nl, nv = f.row(r"^Net earnings \| \d+$", k)
    dl, dv = f.row(r"^(Loss on discontinued operations|Discontinued operations), net of tax \| 0$", k)
    el, ev = f.row(r"^Projected EBITDA \| [\d,]+$", k)
    assert nv == [ni] and dv == [0], (quarter, nv, dv)
    shares = p["raw"]["dil_sh_m"]
    ni_guides.append({"fy": 2017, "published": p["published"], "source": p["source"], "doc": f"{quarter} release",
                      "kind": "ni_point", "ni_m": float(ni), "shares_m": shares,
                      "shares_note": f"the {quarter} release's diluted shares for the quarter, {shares:,.3f}M ('{p['rows']['sh']}')",
                      "quote": f"'{f.find(sent)}' '{nl}' '{dl}' '{el}'"})

# ── dividends: the quarterly rate from the first filing that states it ──────────────────────────────────────────────────────────────
dividends = []
d13 = K[2013].quote("On February 14, 2014, our Board declared a dividend of five cents per share for the first quarter of 2014.")
dividends.append({"published": sources[sid[("10-K", 2013)]]["published"], "quarterly": 0.05, "source": sid[("10-K", 2013)],
                  "note": f"$0.05 a quarter, $0.20 a year: '{d13}' (the FY2013 10-K, the first filing that states it)"})
q214 = "0001396009-14-000031"
s = add_source(("10-Q", "Q2 2014"), q214, "Vulcan Q2 2014 10-Q, Vulcan Materials Company (CIK 1396009)",
               "the quarterly dividend raised to six cents a share")
t = F(q214, "10-Q__*").quote("On July 11, 2014, our Board of Directors declared a quarterly dividend of six cents per share effective with "
                             "the third quarter 2014 payment.")
dividends.append({"published": sources[s]["published"], "quarterly": 0.06, "source": s,
                  "note": f"$0.06 a quarter, $0.24 a year: '{t}' (the Q2 2014 10-Q, the first filing that states it)"})
d15 = "0001144204-15-009525"
s = add_source(("8-K", "2015-02-17"), d15, "Vulcan 8-K of 2015-02-17 (Items 5.02, 5.03, 7.01), Vulcan Materials Company (CIK 1396009)",
               "the quarterly dividend raised to ten cents a share")
t = F(d15, "8-K__*").quote("On February 13, 2015, the Board declared a quarterly dividend of ten cents per share on its common stock payable "
                           "March 10, 2015 to shareholders of record on February 24, 2015.")
dividends.append({"published": sources[s]["published"], "quarterly": 0.10, "source": s,
                  "note": f"$0.10 a quarter, $0.40 a year: '{t}' (the 8-K of 2015-02-17, the first filing that states it; the 8-K/A of the "
                          "same evening corrects only the record date)"})
d16 = K[2015].quote("On February 12, 2016, our Board declared a dividend of twenty cents per share for the first quarter of 2016.")
dividends.append({"published": sources[sid[("10-K", 2015)]]["published"], "quarterly": 0.20, "source": sid[("10-K", 2015)],
                  "note": f"$0.20 a quarter, $0.80 a year: '{d16}' (the FY2015 10-K, the first filing that states it)"})
d17 = "0001144204-17-007501"
s = add_source(("8-K", "2017-02-10"), d17, "Vulcan 8-K of 2017-02-10 (Items 5.02, 8.01), Vulcan Materials Company (CIK 1396009)",
               "the quarterly dividend raised to twenty-five cents a share")
t = F(d17, "8-K__*").quote("On February 10, 2017, the Board declared a quarterly cash dividend of twenty-five cents per share on its common "
                           "stock, representing a 25% (five cents per share) increase over quarterly dividends paid in 2016.")
dividends.append({"published": sources[s]["published"], "quarterly": 0.25, "source": s,
                  "note": f"$0.25 a quarter, $1.00 a year: '{t}' (the 8-K of 2017-02-10, the first filing that states it)"})
# each release's dividends-declared row (where printed) agrees with the rate in force on its date (asserted)
for p in prints:
    quarter, fy, q, acc, kind, _ = relmap[p["quarter"]]
    f = F(acc, "EX-99*" if kind == "rel" else "10-Q__*")
    dl = [ln for ln in f.lines if ln.startswith("Dividends declared per share |")]
    if dl:
        dq = G.nums(dl[0])[0]
        rate = [d["quarterly"] for d in old["dividends"] + dividends if d["published"] <= p["published"]][-1]
        assert dq == rate or (p["quarter"] == "Q4 2013" and dq == 0.01), (p["quarter"], dq, rate)

# ── assemble: the old sheet, unchanged, plus the new facts ───────────────────────────────────────────────────────────────────────
new = copy.deepcopy(old)
new["_doc"] = ("Point-in-time fact sheet for VMC retrospectives (retro/build_vmc.py): Vulcan Materials Company (NYSE: VMC). Generated by "
               "retro/generators/vmc/gen_vmc.py (2008-2009) from the filings of Legacy Vulcan Corp. (CIK 103973) and of its successor "
               "issuer Vulcan Materials Company (CIK 1396009), extended by gen_vmc_1013.py (2010-2013) and gen_vmc_1417.py (2014-2017); "
               "do not edit by hand.")
new["sources"].update(sources)
new["history_vintages"] += vintages
new["prints"] += prints
new["dividends"] += dividends
new["ni_guides"] = ni_guides            # (VMC 2014-2017) a GAAP net earnings guide over the release's diluted shares
for k in old:
    if k not in ("_doc", "sources", "history_vintages", "prints", "dividends"):
        assert new[k] == old_copy[k], k
for k in ("sources", "history_vintages", "prints", "dividends"):
    n0 = len(old_copy[k])
    assert (list(new[k].items())[:n0] if isinstance(new[k], dict) else new[k][:n0]) == \
           (list(old_copy[k].items()) if isinstance(old_copy[k], dict) else old_copy[k]), k
for s_ in sources.values():
    assert s_["published"] <= CUT
out = A.out or os.path.join(REPO, "retro", "facts", "VMC.json")
with open(out, "w", encoding="utf-8") as fh:
    json.dump(new, fh, ensure_ascii=False, indent=1)
    fh.write("\n")
with open(os.path.join(R, "checklist_vmc_1417.json"), "w", encoding="utf-8") as fh:
    json.dump(G.CHECK, fh, ensure_ascii=False, indent=1)
print(f"{out}: +{len(prints)} prints, +{len(vintages)} vintages, +{len(sources)} sources; "
      f"{sum(map(len, G.CHECK.values()))} strings for verbatim.py")
for v in vintages:
    print(v["published"], v["fy_label"], {y: v["eps_normalized"][y] for y in sorted(v["eps_normalized"])[-5:]}, sorted(v["eps_excluded"]),
          v["prev_fy_op_margin"], v["tax_rate"], v["groups"])
for p in prints:
    print(p["quarter"], p["published"], p.get("rev_label", "net sales"), p["sales_pct"], p["vol_pct"], p["price_pct"], p["gm_bp"],
          p["ptm_bp"], p["eps_q"], p.get("fy_actual", {}).get("eps"))
for g in ni_guides:
    print(g["published"], g["ni_m"], g["shares_m"], round(g["ni_m"] / g["shares_m"], 3))
for d in dividends:
    print(d["published"], d["quarterly"])
