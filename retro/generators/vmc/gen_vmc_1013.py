#!/usr/bin/env python3
"""Extend retro/facts/VMC.json with 2010-2013 (filings accepted 2009-12-01 to 2013-12-31), asserting that every earlier fact is
unchanged. Same discipline as gen_vmc.py (whose row readers it imports): each raw figure is read from its own labelled row (the row
text is kept in the fact and written to the verbatim checklist), every rate, margin and change is computed, and every quote is asserted
present in its own filing word for word. Only filings accepted on or before 2013-12-31 are read. The downloads (keep them outside the
repo, e.g. the session scratchpad), all from Vulcan Materials Company (CIK 1396009):

    python3 retro/tools/edgar.py index 1396009 <dir>
    python3 retro/tools/edgar.py fetch 1396009 <dir> --from 2009-12-01 --to 2013-12-31 --forms 8-K 8-K/A 10-K 10-K/A 10-Q

    python3 -I retro/generators/vmc/gen_vmc_1013.py --filings <dir> [--facts-in <2008-2009 sheet>] [--out retro/facts/VMC.json]
    python3 -I retro/tools/verbatim.py <dir>/checklist_vmc_1013.json

--facts-in is the 2008-2009 sheet gen_vmc.py writes (default: retro/facts/VMC.json, which must then hold 2008-2009 only). What the
batch reads and decides is in retro/README.md, "VMC 2010-2013". A later batch appends to the sheet this script writes the same way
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
START, CUT = "2010-01-01", "2013-12-31"
CIK = G.NEW
ROWS = {r[3]: r for r in json.load(open(os.path.join(R, "allrows.json")))}
chart = retro_tool.chart("VMC")
off = chart["meta"]["gmtoffset"]
TDAYS = sorted({dt.datetime.fromtimestamp(t + off, dt.timezone.utc).date().isoformat()
                for t, c in zip(chart["timestamp"], chart["indicators"]["quote"][0]["close"]) if c is not None})
IN = A.facts_in or os.path.join(REPO, "retro", "facts", "VMC.json")
old = json.load(open(IN, encoding="utf-8"))
old_copy = copy.deepcopy(old)
assert all(s["published"] <= "2009-12-31" for s in old["sources"].values()), "--facts-in must be the 2008-2009 sheet"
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
TENK = {2009: "0000950123-10-018400", 2010: "0000950123-11-019699", 2011: "0001193125-12-089430", 2012: "0001193125-13-084128"}
for fy, acc in TENK.items():
    add_source(("10-K", fy), acc, f"Vulcan FY{fy} 10-K, Vulcan Materials Company (CIK 1396009)",
               "the selected financial data, the statements of earnings and cash flows, the segment note, the business and risk-factor "
               "words; history vintage")
K = {fy: F(acc, "10-K__*") for fy, acc in TENK.items()}

old_v = old["history_vintages"]
v08 = old_v[-1]
assert v08["fy_label"] == "FY08" and v08["eps_normalized"]["2008"] == 2.08


def item6(fy):
    """{year: (diluted EPS from continuing operations, net sales $M)} and the rows, from the FY10-K's Item 6 (five years)."""
    f = K[fy]
    i = f.index("SELECTED FINANCIAL DATA")
    hl, _ = f.row(rf"^(.*\| )?\$?{fy} \| \$?{fy - 1} \| \$?{fy - 2} \| \$?{fy - 3} \| \$?{fy - 4}$", i)
    j = f.index(hl, i)
    nl, nv = row_after(f, r"^Net sales \| \$?[\d,]+\.\d", j, 5)
    d = f.index("Diluted earnings (loss) per share", j)
    el, ev = row_after(f, r"^Earnings (\(loss\) )?from continuing operations \|", d, 5)
    years = [fy - k for k in range(5)]
    return {y: (ev[k], nv[k]) for k, y in enumerate(years)}, [hl, nl, el]


def statement(fy):
    """The statement of earnings (three years), the cash flow rows and the diluted share counts, from the FY10-K's Item 8."""
    f = K[fy]
    i = next(k for k, ln in enumerate(f.lines) if re.match(r"^Net sales \| \$?\d,\d{3},\d{3} \|", ln))
    st = {}
    for k, r_ in {"ns": r"^Net sales \| \$?[\d,]{7,}", "gp": r"^Gross profit \| \$?[\d,]{6,}",
                  "pt": r"^(Earnings \(loss\) |Loss |Earnings )from continuing operations before income taxes \|",
                  "tax": r"^Total (provision|provision \(benefit\)|benefit) (for|from) income taxes \|",
                  "eps": r"^Continuing operations \|"}.items():
        st[k] = row_after(f, r_, i, 3)
    j = f.index("Weighted-average common shares outstanding", i)
    st["sh"] = row_after(f, r"^(Weighted-average common shares outstanding, assuming dilution|Assuming dilution) \| [\d,]+", j, 3)
    c = next(k for k, ln in enumerate(f.lines) if k > i and re.match(r"^Net cash provided by operating activities \| [\d,]{6,}", ln))
    st["cfo"] = row_after(f, r"^Net cash provided by operating activities \| [\d,]{6,}", c - 1, 3)
    st["capex"] = row_after(f, r"^Purchases of property, plant (and|&) equipment \| \([\d,]{6,}\)", c, 3)
    st["div"] = row_after(f, r"^Dividends paid \| \([\d,]{4,}\)", c, 3)
    buy = [ln for ln in f.lines[c:c + 60] if ln.startswith("Purchases of common stock")]
    st["buy"] = (buy[0], G.nums(buy[0])) if buy else (None, None)
    if buy:
        G.record(f.files, buy[0])
    return st


I6 = {fy: item6(fy) for fy in TENK}
ST = {fy: statement(fy) for fy in TENK}
# the overlapping years equal the earlier filings' (asserted): the FY2009 10-K's 2005-2007 equal the FY2008 vintage's, and each later
# 10-K's overlapping years equal the earlier 10-K's
for y in (2005, 2006, 2007):
    assert I6[2009][0][y][0] == v08["eps_normalized"][str(y)], (y, I6[2009][0][y])
    assert round(I6[2009][0][y][1] / 1000, 4) == v08["revenue_usd_b"][str(y)], (y, I6[2009][0][y])
for fy in (2010, 2011, 2012):
    for y, (e, n) in I6[fy][0].items():
        if y in I6[fy - 1][0]:
            assert (e, n) == I6[fy - 1][0][y], (fy, y, (e, n), I6[fy - 1][0][y])
# 2008: each 10-K's continuing EPS is the FY2009 10-K's restated $0.03 (the deferred tax correction, Note 20), and its footnote states the
# goodwill impairment's after-tax effect at $2.05 a diluted share, so the year without only that one-off is $2.08, the Q4 2008 release's
# figure the 2008-2009 sheet already carries (asserted); 2008 keeps $2.08 in every vintage that holds it (the ACN rule)
FN08 = {}
for fy in TENK:
    if fy - 4 <= 2008:
        q = K[fy].find(r"Earnings from continuing operations during 2008 includes? an after tax goodwill impairment charge of \$227\.6 "
                       r"million, or \$2\.05 per diluted share, (for|related to) our Cement segment( in Florida)?\.")
        FN08[fy] = q
        assert I6[fy][0][2008][0] == 0.03 and round(0.03 + 2.05, 2) == 2.08
CORR = K[2009].find(r"and a \$5,033,000 increase to the deferred income tax benefit and net earnings, improving earnings per diluted share "
                    r"by \$0\.05 for the year ended December 31, 2008\.")
GAINS09 = K[2009].find(r"The 2009 gains were primarily related to sales and donations of real estate, mostly in California\.")
TAX09 = K[2009].find(r"The change in our 2009 tax provision resulted from the relatively greater effect of certain items such as statutory "
                     r"depletion, undistributed earnings from foreign operations, loss on the sale of the stock of a subsidiary, and charitable "
                     r"contributions of property, coupled with the significantly lower level of earnings\.")
CYC = r"Further(more)?, our sales and earnings are sensitive to national, regional and local economic conditions and particularly to " \
      r"cyclical swings in construction spending, primarily in the private sector\."
SEGS = r"We have (three|four) (reporting|operating) segments organized around our principal product lines: aggregates, [a-z ,]+\."
LOSS_WHY = ("a loss per diluted share from continuing operations, and no filing prints the year's EPS excluding its one-offs, so it has "
            "no P/E: excluded as the latest year (its own days leave the P/E window) and then a gap (the MU, NEM and WMB rule)")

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
            eps[ys] = 2.08 if y == 2008 else e
            if y == 2008:
                esrc[ys] = prev["eps_sources"]["2008"]        # the Q4 2008 release's $2.08, as every earlier vintage holds it
            rev[ys], rsrc[ys] = round(n / 1000, 4), s10k
        else:
            eps[ys], gaap[ys], esrc[ys] = prev["eps_normalized"][ys], prev["eps_gaap"][ys], prev["eps_sources"][ys]
            rev[ys], rsrc[ys] = prev["revenue_usd_b"][ys], prev["revenue_sources"][ys]
        if y in shares3:
            sh[ys], ssrc[ys] = round(shares3[y], 3), s10k
        else:
            sh[ys], ssrc[ys] = prev["diluted_shares_m"][ys], prev["shares_sources"][ys]
        if y >= 2010:
            assert eps[ys] < 0
            excl[ys] = f"FY{y % 100:02d} {eps_txt(eps[ys])}: " + LOSS_WHY
    # the shares the earlier vintage holds for its overlapping years are unchanged but 2008's (the restated statement), asserted
    for y in sh:
        if y in prev["diluted_shares_m"] and int(y) not in shares3:
            assert sh[y] == prev["diluted_shares_m"][y]
    for y in eps:
        if y in prev["eps_normalized"] and int(y) < fy - 4:
            assert eps[y] == prev["eps_normalized"][y] and rev[y] == prev["revenue_usd_b"][y], (fy, y)
    ns_, gp_, pt_, tx_ = st["ns"][1], st["gp"][1], st["pt"][1], st["tax"][1]
    assert round(ns_[0] / 1000, 1) == round(i6[fy][1], 1), (fy, ns_, i6[fy])
    assert st["eps"][1][0] == i6[fy][0], (fy, st["eps"], i6[fy])
    why = (f"'{f.find(SEGS)}' '{f.find(CYC)}' (the FY{fy} 10-K's own words: CYCLICAL, the CAT, TMO and UPS rule; label only)")
    # segment net sales (the segment note: after intersegment eliminations; three segments in the FY2009 10-K, four from the FY2010 10-K)
    k0 = f.index("SEGMENT FINANCIAL DISCLOSURE") if fy >= 2010 else f.index("Segment Financial Disclosure")
    names = (["Aggregates", "Asphalt mix and Concrete", "Cement"] if fy == 2009 else
             ["Aggregates", "Concrete", "Asphalt Mix" if fy >= 2011 else "Asphalt mix", "Cement"])
    groups, groups_rows, pos = [], [], k0
    for nm in names:
        pos = f.index(nm, pos)
        assert f.lines[pos] == nm, (fy, nm, f.lines[pos])
        ln, gv = row_after(f, r"^Net sales \| \$?[\d,]+\.\d", pos, 3)
        pos = f.index(ln, pos) + 1
        groups_rows.append(f"{nm}: {ln}")
        groups.append([nm, round(gv[0] / 1000, 4), g1(gv[1], gv[0]) if gv[1] else None])
    assert round(sum(g[1] for g in groups), 3) == round(ns_[0] / 1e6, 3) or abs(sum(g[1] for g in groups) - ns_[0] / 1e6) < 0.0006, (fy, groups)
    carried = sorted(int(y) for y in eps if esrc[y] != s10k and y != "2008")
    note = ("GAAP diluted EPS from continuing operations before the cumulative effects of accounting changes, each year from the latest "
            f"filing that reports it ({fy - 4}-{fy} the FY{fy} 10-K's selected financial data"
            + (f"; {carried[0]}-{carried[-1]} as the earlier vintages carry them" if carried else "")
            + "; to 2000 net earnings per diluted share with the Chemicals business, from 2001 continuing operations without it: seams as "
              "published; per-share figures on the basis after the 1999 three-for-one split); FY08 $2.08, the Q4 2008 release's figure for "
              "the year without only the cement goodwill impairment (the ACN rule): the FY2009 10-K restates 2008 to $0.03 ('"
            + CORR + "') and its selected data state the impairment's effect: '" + FN08[fy] + "', so $0.03 plus $2.05 is the release's "
              "$2.08 (asserted); no year meets the AAPL FY2002 test or its mirror on the items the filings list"
            + (f"; FY09 $0.16 kept at GAAP: no 2009 item is listed as a one-off (its gains on sale, a line in every year's statement: '"
               f"{GAINS09}'; its tax benefit: '{TAX09}')" if fy >= 2009 else "")
            + "".join(f"; FY{int(y) % 100:02d} {eps_txt(eps[y])} excluded, a loss with no figure excluding only one-offs" for y in sorted(excl)))
    cfo, capex = st["cfo"][1][0], st["capex"][1][0]
    buy_txt = (f"purchases of common stock ${-st['buy'][1][0] / 1000:,.1f}M in {fy}" if st["buy"][0] else
               f"no purchases of common stock in {fy} (the statement of cash flows lists none)")
    tx_rate = round(tx_[0] / pt_[0], 4)
    vint = {
        "published": sources[s10k]["published"], "sources": [s10k], "company": "Vulcan Materials Company", "exchange": "NYSE",
        "symbol": "VMC",
        "business_line": "construction aggregates (crushed stone, sand and gravel), asphalt mix and ready-mixed concrete, and cement in Florida",
        "fy_label": f"FY{fy % 100:02d}", "fiscal_year_ends": {y: f"{y}-12-31" for y in eps},
        "eps_normalized": eps, "eps_gaap": gaap, "eps_sources": esrc, "eps_excluded": excl, "eps_first_excluded": {},
        "revenue_usd_b": rev, "revenue_sources": rsrc, "diluted_shares_m": sh, "shares_sources": ssrc,
        "pe_window_start": "1997-01-01",
        "prev_fy_op_margin": mg(pt_[0], ns_[0]),
        "prev_fy_op_margin_note": f"FY{fy % 100:02d} earnings (loss) from continuing operations before income taxes {usd(pt_[0] / 1000)} / net "
                                  f"sales {usd(ns_[0] / 1000)} (FY{fy} 10-K), the pre-tax margin",
        "check_pretax_margin": mg(pt_[0], ns_[0]),
        "check_pretax_note": f"FY{fy % 100:02d} earnings (loss) from continuing operations before income taxes / net sales",
        "tax_rate": tx_rate,
        "tax_note": f"FY{fy % 100:02d} provision (benefit) for income taxes {usd(tx_[0] / 1000)} / pre-tax earnings (loss) {usd(pt_[0] / 1000)} "
                    f"(FY{fy} 10-K, as published)",
        "prev_fy_sales_growth": g1(ns_[1], ns_[0]), "gross_margin": mg(gp_[0], ns_[0]),
        "normalization": note,
        "shares_note": "diluted weighted-average shares, millions (each year from the latest statement of earnings that reports it)",
        "margin_signal_name": "Pre-tax margin change", "kind": "CYCLICAL",
        "kind_text": "A construction aggregates producer", "why": why,
        "groups": groups,
        "groups_basis": f"FY{fy % 100:02d} segment net sales after intersegment eliminations (the FY{fy} 10-K's segment note)",
        "group_rows": groups_rows,
        "fcf_b": round((cfo + capex) / 1e6, 3), "fcf_label": f"FY{fy % 100:02d}",
        "fcf_note": f"net cash provided by operating activities ${cfo / 1000:,.1f}M less purchases of property, plant and equipment "
                    f"${-capex / 1000:,.1f}M (the statement of cash flows)",
        "cash_return_text": f"{buy_txt}; dividends paid ${-st['div'][1][0] / 1000:,.1f}M (the statement of cash flows)",
        "rows": {k_: v_[0] for k_, v_ in st.items() if v_[0]} | {"item6": " ; ".join(i6rows)},
    }
    if fy >= 2011:
        # CLOUD is live from 2012-10-30; each 10-K is read for its own words (none of the FY2009-FY2012 10-Ks contains 'cloud')
        assert "cloud" not in f.text.lower() and all("cloud" not in open(p, encoding="utf-8", errors="replace").read().lower()
                                                     for p in F(TENK[fy]).files)
        vint["cloud_note"] = (f"the FY{fy} 10-K contains no 'cloud' (its text and exhibits searched): cloud computing is no part of "
                              "Vulcan's business or its stated risks")
    vintages.append(vint)
    all_v.append(vint)

# ── the quarterly releases (8-K Item 2.02, Exhibit 99.1) ───────────────────────────────────────────────────────────────────────────
REL = [  # quarter, fy, q, acc, next print
    ("Q4 2009", 2009, 4, "0001144204-10-006049", "Q1 print (early May)"),
    ("Q1 2010", 2010, 1, "0001144204-10-024089", "Q2 print (early August)"),
    ("Q2 2010", 2010, 2, "0001144204-10-040739", "Q3 print (early November)"),
    ("Q3 2010", 2010, 3, "0001144204-10-056755", "Q4 print (February)"),
    ("Q4 2010", 2010, 4, "0001144204-11-005577", "Q1 print (early May)"),
    ("Q1 2011", 2011, 1, "0001144204-11-026225", "Q2 print (early August)"),
    ("Q2 2011", 2011, 2, "0001144204-11-043490", "Q3 print (early November)"),
    ("Q3 2011", 2011, 3, "0001144204-11-060927", "Q4 print (February)"),
    ("Q4 2011", 2011, 4, "0001144204-12-009520", "Q1 print (late April or early May)"),
    ("Q1 2012", 2012, 1, "0001144204-12-023890", "Q2 print (late July or early August)"),
    ("Q2 2012", 2012, 2, "0001144204-12-041235", "Q3 print (late October or early November)"),
    ("Q3 2012", 2012, 3, "0001144204-12-060375", "Q4 print (February)"),
    ("Q4 2012", 2012, 4, "0001144204-13-008762", "Q1 print (late April or early May)"),
    ("Q1 2013", 2013, 1, "0001144204-13-025846", "Q2 print (late July or early August)"),
    ("Q2 2013", 2013, 2, "0001144204-13-042361", "Q3 print (late October or early November)"),
    ("Q3 2013", 2013, 3, "0001144204-13-058420", "Q4 print (February)"),
]


def pretax_row(f):
    """Earnings (loss) from continuing operations before income taxes: one row, or a label row followed by 'before income taxes | ...'."""
    for i, ln in enumerate(f.lines):
        if re.match(r"^(Earnings \(loss\) |Loss |Earnings )from continuing operations before income taxes \| \(?[\d,]+", ln):
            G.record(f.files, ln)
            return ln, G.nums(ln)
        if re.match(r"^(Earnings \(loss\) |Loss |Earnings )from continuing operations$", ln) and f.lines[i + 1].startswith("before income taxes |"):
            G.record(f.files, ln)
            G.record(f.files, f.lines[i + 1])
            return f"{ln} {f.lines[i + 1]}", G.nums(f.lines[i + 1])
    raise AssertionError((f.acc, "no pre-tax row"))


prints = []
for quarter, fy, q, acc, nxt in REL:
    f = F(acc, "EX-99*")
    day, when = pub(acc)
    src = add_source(("rel", quarter), acc, f"Vulcan {quarter} results (8-K Item 2.02, Exhibit 99.1)",
                     f"{quarter}: net sales, gross profit, earnings from continuing operations before income taxes, diluted EPS and shares, "
                     "aggregates shipments and the freight-adjusted aggregates price" + (", the full year" if q == 4 else ""))
    rows, v = {}, {}
    for k, r_ in {"ns": r"^Net sales \| \$?\s?[\d,]{6,}", "gp": r"^Gross profit \| \$?\s?\(?[\d,]{3,}",
                  "sh": r"^Assuming dilution \| [\d,]+", "tons": r"^Aggregates - tons \| [\d,]+"}.items():
        rows[k], v[k] = f.row(r_)
    d = f.index("Diluted earnings (loss) per share")
    rows["eps"], v["eps"] = f.row(r"^Continuing operations \| \$?\s?\(?\d+\.\d\d", d)
    rows["pt"], v["pt"] = pretax_row(f)
    rows["price"], v["price"] = f.row(r"^Aggregates \(freight-adjusted\) \([a-z]\) \| ")
    n = 4 if q in (2, 3, 4) else 2
    for k in v:
        assert len(v[k]) == n, (quarter, k, rows[k], v[k])
    raw = {"ns_m": v["ns"][0] / 1000, "ns_prior_m": v["ns"][1] / 1000, "gp_m": v["gp"][0] / 1000, "gp_prior_m": v["gp"][1] / 1000,
           "pti_m": v["pt"][0] / 1000, "pti_prior_m": v["pt"][1] / 1000, "eps_q": v["eps"][0], "eps_q_prior": v["eps"][1],
           "dil_sh_m": v["sh"][0] / 1000, "tons_k": v["tons"][0], "tons_prior_k": v["tons"][1],
           "price": v["price"][0], "price_prior": v["price"][1], "price_pct_stated": None}
    timing = f"8-K {when}"
    p = {"quarter": quarter, "fy": fy, "q": q, "published": day, "source": src, "release": day, "release_time": timing,
         "raw": raw, "rows": rows,
         "sales_b": round(raw["ns_m"] / 1000, 4), "sales_pct": g1(raw["ns_prior_m"], raw["ns_m"]),
         "vol_pct": g1(raw["tons_prior_k"], raw["tons_k"]), "price_pct": g1(raw["price_prior"], raw["price"]),
         "gm": mg(raw["gp_m"], raw["ns_m"]),
         "gm_bp": round((mg(raw["gp_m"], raw["ns_m"]) - mg(raw["gp_prior_m"], raw["ns_prior_m"])) * 100, 1),
         "ptm": mg(raw["pti_m"], raw["ns_m"]),
         "ptm_bp": round((mg(raw["pti_m"], raw["ns_m"]) - mg(raw["pti_prior_m"], raw["ns_prior_m"])) * 100, 1),
         "eps_q": raw["eps_q"], "eps_q_prior": raw["eps_q_prior"], "diluted_shares_m": round(raw["dil_sh_m"], 3), "next_print": nxt}
    p["sales_note"] = f"net sales ${raw['ns_m']:,.1f}M vs ${raw['ns_prior_m']:,.1f}M a year earlier ({p['sales_pct']:+.1f}%)"
    p["seg_note"] = (f"aggregates shipments {raw['tons_k'] / 1000:,.1f}M tons vs {raw['tons_prior_k'] / 1000:,.1f}M ({p['vol_pct']:+.1f}%), "
                     f"freight-adjusted aggregates price ${raw['price']:.2f} vs ${raw['price_prior']:.2f} ({p['price_pct']:+.1f}%)")
    p["margin_note"] = (f"gross margin {p['gm']:.2f}% of net sales ({p['gm_bp']:+.0f}bp), earnings (loss) from continuing operations "
                        f"before income taxes {usd(raw['pti_m'])}, a {p['ptm']:.2f}% pre-tax margin ({p['ptm_bp']:+.0f}bp)")
    p["eps_note"] = f"diluted from continuing operations {eps_txt(raw['eps_q'])} vs {eps_txt(raw['eps_q_prior'])}"
    if q == 4:
        yr = {"ns": v["ns"][2], "gp": v["gp"][2], "pt": v["pt"][2], "eps": v["eps"][2], "sh": v["sh"][2]}
        tl, tv = f.row(r"^(Provision (\(benefit\) )?for (\(benefit from\) )?|Benefit from )income taxes \| ")
        assert len(tv) == 4, (quarter, tl)
        vt = next(x for x in vintages if x["fy_label"] == f"FY{fy % 100:02d}")
        # the release's full year equals the 10-K's (asserted)
        assert yr["eps"] == vt["eps_gaap"][str(fy)] and round(yr["ns"] / 1e6, 4) == vt["revenue_usd_b"][str(fy)], (quarter, yr)
        assert round(yr["sh"] / 1000, 3) == vt["diluted_shares_m"][str(fy)], (quarter, yr["sh"])
        a = {"fy": fy, "fy_label": f"FY{fy % 100:02d}", "eps": yr["eps"], "revenue_usd_b": round(yr["ns"] / 1e6, 4),
             "diluted_shares_m": yr["sh"] / 1000, "margin": mg(yr["pt"], yr["ns"]),
             "margin_note": f"FY{fy % 100:02d} earnings (loss) from continuing operations before income taxes {usd(yr['pt'] / 1000)} / net sales "
                            f"{usd(yr['ns'] / 1000)} ({quarter} release), the pre-tax margin",
             "gross_margin": mg(yr["gp"], yr["ns"]), "tax_rate": round(tv[2] / yr["pt"], 4),
             "tax_note": f"FY{fy % 100:02d} provision (benefit) for income taxes {usd(tv[2] / 1000)} / pre-tax earnings (loss) "
                         f"{usd(yr['pt'] / 1000)} ({quarter} release, as published)",
             "sales_growth": g1(v["ns"][3], yr["ns"]),
             "note": f"the {quarter} release's full year: diluted EPS from continuing operations {eps_txt(yr['eps'])}, net sales "
                     f"${yr['ns'] / 1000:,.1f}M, {yr['sh'] / 1000:,.3f}M diluted shares (GAAP; the 10-K replaces them)"}
        if yr["eps"] <= 0:
            a["excluded"] = f"FY{fy % 100:02d} {eps_txt(yr['eps'])} ({quarter} release): " + LOSS_WHY
        p["fy_actual"] = a
        p["rows"]["tax"] = tl
    prints.append(p)

# components the releases guide (aggregates shipments and price, EBITDA): display only (the XOM production and MSFT segment rules, as
# in 2008-2009); one or two quotations per print that carries them
relmap = {x[0]: x for x in REL}
COMP = {
    "Q4 2009": [r"As a result, aggregates volumes are expected to be flat to up 5 percent from 2009 levels\.",
                r"For the full year 2010, we expect aggregates pricing to improve 2 to 3 percent\."],
    "Q1 2010": [r"As a result, full year aggregates volumes are expected to be flat to up 5 percent from 2009 levels on a same store basis\.",
                r"For the full year 2010, we expect aggregates pricing to be flat to up 2 percent from the prior year\."],
    "Q2 2010": [r"In the second half of 2010 we expect aggregates volumes to be flat to up 5 percent from the prior year.s levels\.",
                r"As a result, we expect aggregates pricing in the second half of 2010 to approximate the prior year.s levels\."],
    "Q3 2010": [r"Assuming typical weather patterns, we expect fourth quarter aggregates shipments to be up slightly from last year.s level\.",
                r"As a result, we expect pricing in the fourth quarter to approximate the prior year.s level\."],
    "Q4 2010": [r"The mid-point of our estimated growth range in aggregates shipments is 2 percent above the prior year level, [^.]*\.",
                r"Assuming comparable geographic and product mix, we expect aggregates pricing in 2011 to increase 1 to 3 percent from the prior year.s level\."],
    "Q1 2011": [r"The mid-point of our estimated range in aggregates shipments continues to be 2 percent above the prior year.s level\.",
                r"As a result, we continue to expect aggregates pricing in 2011 to increase 1 to 3 percent from the prior year.s level\."],
    "Q2 2011": [r"While we are maintaining our aggregates volume growth expectations of 2 to 6 percent for the second half of 2011, we are "
                r"reducing our full year volume forecast to flat to down 2 percent\."],
    "Q4 2011": [r"Total aggregates shipments are expected to increase approximately 1 to 2 percent, while same-store aggregates volume is "
                r"expected to increase by 2 to 3 percent\.",
                r"Aggregates freight-adjusted pricing is expected to increase by 2 to 4 percent\.",
                r"Vulcan anticipates 2012 EBITDA of approximately \$500 million, including \$25 million due to the Profit Enhancement Plan, and "
                r"excluding impacts from Planned Asset Sales and costs associated with the unsolicited exchange offer\."],
    "Q1 2012": [r"Total aggregates shipments are now expected to increase approximately 2 to 4 percent\.",
                r"Aggregates freight-adjusted pricing is now expected to increase by 1 to 3 percent\.",
                r"Overall, Vulcan anticipates 2012 EBITDA of approximately \$500 million\."],
    "Q2 2012": [r"Total aggregates shipments for the full year are expected to be flat to 2 percent higher as a result of the sale of Indiana "
                r"operations in 2011\.",
                r"Aggregates freight-adjusted pricing is expected to increase 1 to 3 percent in 2012\.",
                r"Based on these assumptions, Vulcan expects 2012 adjusted EBITDA of approximately \$500 million\."],
    "Q3 2012": [r"We now expect full year same-store shipments in 2012 to approximate 2011 and total aggregates shipments to decrease "
                r"approximately 1 percent\.",
                r"Vulcan now expects 2012 Adjusted EBITDA of \$435 to \$455 million, an improvement of 23 to 29 percent from the prior year\."],
    "Q4 2012": [r"As a result, our full year shipments in 2013 are expected to increase 1 to 5 percent with most of the expected "
                r"year-over-year growth to occur in the second half of the year, due in part to favorable weather in the first quarter of 2012\.",
                r"We expect full year freight-adjusted price growth of approximately 4 percent in 2013\."],
    "Q1 2013": [r"We continue to expect aggregates shipments in 2013 to increase 1 to 5 percent versus 2012 with the variability due primarily "
                r"to the timing of the start of several large projects later this year\.",
                r"We expect full year freight-adjusted price growth of approximately 4 percent in 2013\."],
    "Q2 2013": [r"As we look to the remainder of 2013, we expect second half aggregates shipments to increase 2 to 4 percent versus the prior year\.",
                r"Over each of the past four quarters, our year-over-year quarterly pricing gains of at least 4 percent and the geographic breadth of "
                r"the pricing improvement help reinforce our expectations for price growth of 4 percent in 2013\."],
}
for p in prints:
    if p["quarter"] in COMP:
        f = F(relmap[p["quarter"]][3], "EX-99*")
        p["components"] = [f.find(r_) for r_ in COMP[p["quarter"]]]
# no release, 10-K or 8-K of the range gives a numeric EPS, revenue or margin guide (each release's outlook and every 7.01 and 8.01 8-K
# read): asserted on the releases, none of which pairs an outlook verb with a per-share figure for a year
for p in prints:
    f = F(relmap[p["quarter"]][3], "EX-99*")
    out = f.flat.split("Table A")[0]
    assert not re.search(r"(expect|anticipat|estimate|guidance)[^.]{0,200}per (diluted )?share", out), p["quarter"]
# words with no number: the FY2011 earnings outlook of the Q4 2010 release (the ACN words rule: no field)
guide_words = []
f = F(relmap["Q4 2010"][3], "EX-99*")
guide_words.append({"fy": 2011, "published": prints[4]["published"], "source": prints[4]["source"],
                    "quote": f.find(r"[Ww]hile economic improvement and growth in construction activity across our footprint have not "
                                    r"materialized equally, we expect aggregates shipments and pricing to increase from the prior year, "
                                    r"leading to earnings growth in 2011\.")})
assert prints[4]["quarter"] == "Q4 2010"

# ── the dividend: $0.01 a quarter from the first filing that states it (the Q3 2011 10-Q; the Q3 2011 release's declared row is the
# quarter's $0.25) ──
dq = "0000950123-11-095159"
s = add_source(("10-Q", "Q3 2011"), dq, "Vulcan Q3 2011 10-Q, Vulcan Materials Company (CIK 1396009)",
               "the quarterly dividend reduced to one cent a share (subsequent event)")
t = F(dq, "10-Q__*")
dividends = [{"published": sources[s]["published"], "quarterly": 0.01, "source": s,
              "note": "$0.01 a quarter, $0.04 a year: '" + t.quote("On October 14, 2011, our Board of Directors declared a quarterly dividend "
                                                                  "of one cent per share effective with the fourth quarter 2011 payment.")
                      + "' (the Q3 2011 10-Q, the first filing that states it)"}]

# ── assemble: the old sheet, unchanged, plus the new facts ───────────────────────────────────────────────────────────────────────
new = copy.deepcopy(old)
new["_doc"] = ("Point-in-time fact sheet for VMC retrospectives (retro/build_vmc.py): Vulcan Materials Company (NYSE: VMC). Generated by "
               "retro/generators/vmc/gen_vmc.py (2008-2009) from the filings of Legacy Vulcan Corp. (CIK 103973) and of its successor "
               "issuer Vulcan Materials Company (CIK 1396009), extended by gen_vmc_1013.py (2010-2013); do not edit by hand.")
new["sources"].update(sources)
new["history_vintages"] += vintages
new["prints"] += prints
new["guide_words"] += guide_words
new["dividends"] += dividends
for k in old:
    if k not in ("_doc", "sources", "history_vintages", "prints", "guide_words", "dividends"):
        assert new[k] == old_copy[k], k
for k in ("sources", "history_vintages", "prints", "guide_words", "dividends"):
    n0 = len(old_copy[k])
    assert (list(new[k].items())[:n0] if isinstance(new[k], dict) else new[k][:n0]) == \
           (list(old_copy[k].items()) if isinstance(old_copy[k], dict) else old_copy[k]), k
for s_ in sources.values():
    assert s_["published"] <= CUT
out = A.out or os.path.join(REPO, "retro", "facts", "VMC.json")
with open(out, "w", encoding="utf-8") as fh:
    json.dump(new, fh, ensure_ascii=False, indent=1)
    fh.write("\n")
with open(os.path.join(R, "checklist_vmc_1013.json"), "w", encoding="utf-8") as fh:
    json.dump(G.CHECK, fh, ensure_ascii=False, indent=1)
print(f"{out}: +{len(prints)} prints, +{len(vintages)} vintages, +{len(sources)} sources; "
      f"{sum(map(len, G.CHECK.values()))} strings for verbatim.py")
for v in vintages:
    print(v["published"], v["fy_label"], {y: v["eps_normalized"][y] for y in sorted(v["eps_normalized"])[-5:]}, sorted(v["eps_excluded"]),
          v["prev_fy_op_margin"], v["tax_rate"], v["groups"])
for p in prints:
    print(p["quarter"], p["published"], p["sales_pct"], p["vol_pct"], p["price_pct"], p["gm_bp"], p["ptm_bp"], p["eps_q"],
          p.get("fy_actual", {}).get("eps"))
