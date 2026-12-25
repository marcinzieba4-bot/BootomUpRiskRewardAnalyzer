#!/usr/bin/env python3
"""Extend retro/facts/TJX.json (The TJX Companies, Inc., NYSE: TJX, CIK 109198) with 2010-2013 from the company's own filings.

The committed 2008-2009 sheet is the base: every fact published by 2009-12-31 is taken from the sheet on disk and must hash to OLD_SHA, the
sheet gen_tjx.py writes, so no earlier fact can change. The new facts are only appended, with gen_tjx.py's readers (its helper part is run in
memory): each figure from its own labelled row, every rate computed, every quoted sentence asserted in its own filing word for word and
written to <dir>/checklist_tjx_2010.json. No filing accepted after 2013-12-31 is read. The downloads (keep them outside the repository):

    python3 retro/tools/edgar.py index 109198 <dir>
    python3 retro/tools/edgar.py fetch 109198 <dir> --from 2010-01-01 --to 2013-12-31 --forms 10-K 10-Q 8-K

    python3 -I retro/generators/tjx/gen_tjx_2010.py --filings <dir> [--out retro/facts/TJX.json] [--check]
    python3 -I retro/tools/verbatim.py <dir>/checklist_tjx_2010.json
"""
import copy
import datetime as dt
import hashlib
import json
import math
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
OLD_SHA = "85e6ff2bc5cfff04c3001bab905e2f5412af7fbed0fa969bcc1abf0679657382"
START, END = "2010-01-01", "2013-12-31"
with open(os.path.join(HERE, "gen_tjx.py"), encoding="utf-8") as _fh:
    _head = _fh.read().split("# ── the annual reports: fiscal 1998 (filed 1998)")[0]
g = {"__file__": os.path.join(HERE, "gen_tjx.py"), "__name__": "gen_tjx", "__doc__": __doc__}
exec(compile(_head, g["__file__"], "exec"), g)
g["CUT"] = END                                   # pub() refuses a filing that counts from a later day
A, SP, path, text, note, quote, num, cells, row, src, SOURCES, CHECK, LAST, PX, chart, off, pct1, usdm, NAME = (g[k] for k in (
    "A", "SP", "path", "text", "note", "quote", "num", "cells", "row", "src", "SOURCES", "CHECK", "LAST", "PX", "chart", "off", "pct1", "usdm", "NAME"))
dump = lambda o: json.dumps(o, ensure_ascii=False, indent=1) + "\n"
DOC = " 2010-2013 (gen_tjx_2010.py) only appends."
with open(os.path.join(os.path.dirname(os.path.dirname(HERE)), "facts", "TJX.json"), encoding="utf-8") as fh:
    F = json.load(fh)


def cut_back(f):
    """the sheet as it stood before this range: every fact published by 2009-12-31"""
    o = {}
    for k, x in f.items():
        if k == "splits":                         # the first split record is this range's
            continue
        if isinstance(x, list):
            x = [y for y in x if y["published"] < START]
        elif k == "sources":
            x = {i: s for i, s in x.items() if s["published"] < START}
        elif k == "_doc":
            x = x.replace(DOC, "")
        o[k] = x
    return o


OLD = cut_back(F)
assert hashlib.sha256(dump(OLD).encode()).hexdigest() == OLD_SHA, "the 2008-2009 facts differ from the committed 2008-2009 sheet"
F = copy.deepcopy(OLD)


def col(p, s, i):
    """the figure in cell i of a row given word for word (the release's or 10-K's own table without the one-offs)"""
    note(p, s)
    LAST.append(s)
    return num(re.sub(r"[$\s]", "", s.split("|")[i]))


# ── the split: declared 2012-01-05, first traded on the new basis 2012-02-03 ──
SPLIT_ACC, SPLIT_DAY = "0001193125-12-003734", "2012-02-03"
src("TJX35", SPLIT_ACC, f"{NAME} 8-K, Item 8.01", "the two-for-one stock split")
_p = path(SPLIT_ACC, "8-K__*.rows.txt")
SPLITS = [{"published": SOURCES["TJX35"]["published"], "source": "TJX35", "effective": SPLIT_DAY, "ratio": 2, "label": "two-for-one",
           "note": f"a stock dividend payable February 2, 2012; first trading day on the new basis {SPLIT_DAY} (Yahoo's split date)",
           "quote": quote(_p, "On January 5, 2012, The TJX Companies, Inc. announced that its Board of Directors approved a two-for-one stock split of its common stock in the form of a stock dividend, "
                              "payable February 2, 2012 to holders of record as of January 17, 2012.")}]
quote(_p, "will be proportionately adjusted from $0.19 to $0.095 per share to reflect the split")
_ys = {dt.datetime.fromtimestamp(v["date"] + off, dt.timezone.utc).date().isoformat(): v["numerator"] / v["denominator"] for v in chart["events"]["splits"].values()}
assert _ys[SPLIT_DAY] == 2 and [d for d in _ys if START <= d <= END] == [SPLIT_DAY]

# ── the quarterly prints: the earnings releases (8-K exhibit 99.1), each figure against the year-ago quarter as the same release shows it ──
PR = []
NEXT = {1: "Q2 FY{f} print (mid-August)", 2: "Q3 FY{f} print (mid-November)", 3: "Q4 FY{f} print (late February)", 4: "Q1 FY{g} print (mid-May)"}
MON = "January February March April May June July August September October November December".split()
ACCS = {}


def lead(p, label, sizes):
    """the figures of the first row with this label (this quarter, the year-ago quarter, the year or the year to date, ...)"""
    for n in sizes:
        try:
            return row(p, label, n)
        except AssertionError:
            continue
    raise AssertionError((os.path.basename(p), label))


EBT = r"Income (from continuing operations |from )?before provision for income taxes"        # one release prints 'Income from before provision'


def prt(sid, acc, q, fy, end, comps, capital, eps=None, adjusted=None, adj_note=None, year=None, extra=()):
    """comps: (figure, the release's words, a note). eps: (this quarter's, the year-ago quarter's company EPS without the one-offs, note, quotes).
    adjusted: {'now' or 'prior': four rows of the release's own table without the one-offs with the cell to take} (net sales, cost of sales,
    interest, pre-tax income, in millions). year: the full year of a Q4 release."""
    p = path(acc, "EX-99.1__*.rows.txt")
    f2, quarter = f"{fy % 100:02d}", f"Q{q} FY{fy % 100:02d}"
    src(sid, acc, f"{NAME} {quarter} results (8-K exhibit 99.1)", f"{quarter}: net sales, cost of sales, pre-tax income, comparable store sales, divisional sales, inventories, diluted EPS, the outlook" + (", the full year" if q == 4 else ""))
    ACCS[sid] = acc
    day, when = SOURCES[sid]["published"], SOURCES[sid]["filed"]
    k0 = len(LAST)
    n = (2,) if q == 1 else (4,)               # the first quarter has no year to date
    G = {"rev": lead(p, "Net sales", n), "cogs": lead(p, "Cost of sales, including buying and occupancy costs", n), "sga": lead(p, "Selling, general and administrative expenses", n),
         "int": lead(p, "Interest expense, net", n), "ebt": lead(p, EBT, n), "tax": lead(p, "Provision for income taxes", n)}
    assert len({len(v) for v in G.values()}) == 1, quarter
    lines = text(p)[1]
    has = any(re.match(r"Provision \(credit\) for Computer Intrusion related costs", x) for x in lines)
    try:
        G["prov"] = lead(p, r"Provision \(credit\) for Computer Intrusion related costs", (len(G["rev"]),))
    except AssertionError:
        assert not has, quarter
        G["prov"] = [0.0] * len(G["rev"])
    i = next(k for k, x in enumerate(lines) if re.match(r"\s*Diluted earnings per share[:\s|]", x))
    x = lines[i] if "|" in lines[i] else next(z for z in lines[i + 1:i + 4] if "continuing operations" in z)
    LAST.append(note(p, x))
    G["eps"] = cells(re.sub(r"^\s*(Diluted earnings per share:?|Income from continuing operations)", "", x))
    G["sh"] = lead(p, r"Weighted average common shares – diluted( \(in thousands\))?", n)
    for k in range(len(G["rev"])):
        assert abs(G["rev"][k] - G["cogs"][k] - G["sga"][k] - G["int"][k] - G["prov"][k] - G["ebt"][k]) < 1.5, (quarter, k)
    iv, ca, dv = lead(p, "Merchandise inventories", (2,)), lead(p, "Cash and cash equivalents", (2,)), lead(p, "Cash dividends declared per share", n)
    op = [G["ebt"][k] + G["int"][k] + G["prov"][k] for k in (0, 1)]
    raw = {"rev_k": G["rev"][0], "rev_prior_k": G["rev"][1], "cogs_k": G["cogs"][0], "cogs_prior_k": G["cogs"][1], "pretax_k": G["ebt"][:2], "interest_k": G["int"][:2], "intrusion_k": G["prov"][:2],
           "impairment_k": [0.0, 0.0], "op_k": op[0], "op_prior_k": op[1], "inv_m": iv[0], "inv_prior_m": iv[1], "diluted_shares_m": round(G["sh"][0] / 1000, 3)}
    # margins: as reported, or on the release's own table without the one-offs
    b = [{"rev": raw["rev_k"], "cogs": raw["cogs_k"], "op": op[0]}, {"rev": raw["rev_prior_k"], "cogs": raw["cogs_prior_k"], "op": op[1]}]
    for k, when_ in enumerate(("now", "prior")):
        if adjusted and when_ in adjusted:
            v = [col(p, s, c) for s, c in adjusted[when_]]
            raw["adjusted_m" + ("_prior" if k else "")] = {"net_sales": v[0], "cost_of_sales": v[1], "interest": v[2], "pretax": v[3]}
            assert abs(v[2] - G["int"][k] / 1000) < 0.51, quarter
            b[k] = {"rev": v[0], "cogs": v[1], "op": v[2] + v[3]}
    m, m0 = ((z["rev"] - z["cogs"]) / z["rev"] * 100 for z in b)
    o, o0 = (z["op"] / z["rev"] * 100 for z in b)
    # the divisions' net sales, to the total line
    i = next(k for k, x in enumerate(lines) if re.match(r"\s*Net sales:", x))
    div = []
    for x in lines[i + 1:i + 12]:
        if x.startswith("Segment profit"):
            break
        mm = re.match(r"\s*(Marmaxx|HomeGoods|A\.J\. Wright|TJX Canada|TJX Europe)[\s|]", x)
        if mm:
            v = cells(x[mm.end():])
            LAST.append(note(p, x))
            div.append((mm.group(1), v[0], v[1]))
    assert abs(sum(d[1] for d in div) - G["rev"][0]) < 1.5 and abs(sum(d[2] for d in div) - G["rev"][1]) < 1.5, (quarter, div)
    vol = []
    for n, a, c in div:
        if n == "A.J. Wright" and a < 10000:      # the chain closed by 2011-02-13: no growth rate
            if c:
                vol.append(f"{n} (closed) ${a / 1e6:.2f}B against ${c / 1e6:.2f}B")
        else:
            vol.append(f"{n} ${a / 1e6:.2f}B {pct1(c, a):+.1f}%")
    gr, ip = pct1(raw["rev_prior_k"], raw["rev_k"]), pct1(iv[1], iv[0])
    quote(p, comps[1])
    e = eps or (G["eps"][0], G["eps"][1], None, [])
    d = {"quarter": quarter, "fy": fy, "q": q, "published": day, "source": sid, "release": f"{MON[int(day[5:7]) - 1]} {int(day[8:])}", "release_time": when, "period_end": end, "raw": raw,
         "sales_b": round(raw["rev_k"] / 1e6, 3), "sales_pct": gr, "gross_margin": round(m, 2), "gross_margin_bp": round((m - m0) * 100, 1) + 0.0, "op_margin": round(o, 2),
         "op_margin_bp": round((o - o0) * 100, 1) + 0.0, "inventory_pct": ip, "inventory_gap_pp": round(ip - gr, 1) + 0.0, "comps_pct": comps[0],
         "comps_note": f"comparable store sales {comps[0]:+d}% (constant currency" + (f", {comps[2]}" if len(comps) > 2 else "") + ")",
         "volumes": ", ".join(vol), "eps_q": e[0], "eps_q_prior": e[1], "eps_reported": G["eps"][:2], "diluted_shares_m": raw["diluted_shares_m"],
         "cash_b": round(ca[0] / 1000, 3), "dividend_q": dv[0], "cash_return_text": capital[0], "next_print": NEXT[q].format(f=f2, g=f"{(fy + 1) % 100:02d}")}
    quote(p, "comparable store sales outside the U.S. calculated on a constant currency basis" if "comparable store sales outside the U.S. calculated on a constant currency basis" in text(p)[0]
          else "Comparable store sales outside the U.S. calculated on a constant currency basis")
    mn = ["the operating margin leaves out the computer intrusion provision, a line of its own"] if any(G["prov"][:2]) else []
    if adj_note:
        mn.append(adj_note)
    if mn:
        d["margin_note"] = "; ".join(mn)
    if e[2]:
        d["eps_note"] = e[2]
    d["rows"], d["quotes"] = LAST[k0:], [quote(p, s) for s in [*capital[1:], *e[3], *extra]]
    if q == 4:
        Y, Y0 = ({k: v[j] for k, v in G.items()} for j in (2, 3))
        fl = f"FY{f2}"
        mrev, mcogs, oy = Y["rev"], Y["cogs"], Y["ebt"] + Y["int"] + Y["prov"]
        k1 = len(LAST)
        if year.get("adjusted"):
            v = [col(p, s, c) * 1000 for s, c in year["adjusted"]]
            mrev, mcogs, oy = v[0], v[1], v[2] + v[3]
        d["rows"] += LAST[k1:]
        quote(p, year["quote"])
        for s in year["eps_quotes"]:
            quote(p, s)
        lab = f"{fl} pre-tax income plus net interest" + (f", without {year['what']}," if year.get("adjusted") else "")
        d["fy_actual"] = {"fy": fy, "fy_label": fl, "eps_reported": Y["eps"], "eps_normalized": year["eps"], "revenue_usd_b": round(Y["rev"] / 1e6, 3), "diluted_shares_m": round(Y["sh"] / 1000, 3),
                          "normalization_note": (f"{fl} is the company's ${year['eps']:.2f} excluding {year['what']} (${Y['eps']:.2f} reported), from the {quarter} release" if year["eps"] != Y["eps"] else
                                                 f"{fl} is ${Y['eps']:.2f} as reported, from the {quarter} release") + (f"; {year['note']}" if year.get("note") else ""),
                          "op_margin": round(oy / mrev * 100, 2), "op_margin_note": f"{lab} {usdm(oy)} / net sales {usdm(mrev)} ({quarter} release)",
                          "gross_margin": round((mrev - mcogs) / mrev * 100, 2), "sales_growth": pct1(Y0["rev"], Y["rev"]), "comps_pct": year["comps"], "stores": f"{year['n']} stores",
                          "tax_rate": round(Y["tax"] / Y["ebt"], 4), "tax_note": f"{fl} effective rate: provision {usdm(Y['tax'])} / pre-tax income {usdm(Y['ebt'])}", "net_interest_b": round(Y["int"] / 1e6, 3)}
        # the release restates no figure of the year before (after the split: half the earlier one)
        prev = next((x["fy_actual"] for x in PR if x.get("fy_actual") and x["fy"] == fy - 1), None) or {"revenue_usd_b": OLD["history_vintages"][-1]["revenue_usd_b"][str(fy - 1)],
                                                                                                          "eps_reported": OLD["history_vintages"][-1]["eps_gaap"][str(fy - 1)]}
        assert round(Y0["rev"] / 1e6, 3) == prev["revenue_usd_b"] and Y0["eps"] == prev["eps_reported"] / (2 if fy == 2012 else 1), (quarter, Y0["rev"], Y0["eps"], prev)
    PR.append(d)


AJ = "the A.J. Wright segment"
AJW = "the closing of the A.J. Wright chain and the conversion of its stores"
prt("TJX22", "0001157523-10-001158", 4, 2010, "2010-01-30", (12, "Consolidated comparable store sales increased 12% over the prior year on a 13-week comparable basis.", "13 weeks"),
    ("$950 million of shares repurchased in fiscal 2010, $900 million to $1 billion expected in fiscal 2011", "In Fiscal 2010, the Company spent a total of $950 million to repurchase TJX stock",
     "for Fiscal 2011, the Company expects to repurchase $900 million to $1 billion of TJX stock"),
    eps=(0.94, 0.55, "the year-ago quarter without a reduction of the computer intrusion provision; $0.58 reported; 13 weeks against 14", ["EPS from continuing operations (reported basis) | $.94 | $.58",
         "Computer Intrusion Provision | - | (.03)", "Impact of extra week in fiscal calendar | - | (.09)"]),
    year={"n": "2,743", "quote": "to end the year with 2,743 stores", "comps": 6, "eps": 2.84, "what": None, "eps_quotes": ["Adjusted EPS from continuing operations | $2.84 | $1.92", "FIN 48 Tax Adjustment | - | (.03)",
          "Computer Intrusion Provision | - | (.04)", "Consolidated comparable store sales increased 6% on a 52-week comparable basis."]})
Y11 = "$900 million to $1 billion expected in fiscal 2011"
prt("TJX24", "0001157523-10-003247", 1, 2011, "2010-05-01", (9, "consolidated comparable store sales increased 9% over last year"),
    (f"$234 million of shares repurchased in the quarter, {Y11}", "During the first quarter, the Company spent a total of $234 million in repurchases of TJX stock", "continues to expect to repurchase $900 million to $1 billion of TJX stock in Fiscal 2011"))
prt("TJX25", "0001157523-10-005124", 2, 2011, "2010-07-31", (3, "consolidated comparable store sales increased 3% over last year"),
    (f"$356 million of shares repurchased in the quarter, {Y11}", "During the second quarter, the Company spent a total of $356 million in repurchases of TJX stock", "continues to expect to repurchase $900 million to $1 billion of TJX stock in Fiscal 2011"),
    eps=(0.73, 0.61, "excluding a reduction of the computer intrusion provision; $0.74 reported", ["Excluding this item, adjusted diluted earnings per share for the second quarter were $.73, a 20% increase over prior year."]))
prt("TJX26", "0001157523-10-006942", 3, 2011, "2010-10-30", (1, "consolidated comparable store sales increased 1% over last year"),
    ("$256 million of shares repurchased in the quarter, $1.0 billion to $1.2 billion expected in fiscal 2011", "During the third quarter, the Company spent a total of $256 million in repurchases of TJX stock",
     "The Company now expects to repurchase $1.0 billion to $1.2 billion of TJX stock in Fiscal 2011"))
prt("TJX28", "0001157523-11-001078", 4, 2011, "2011-01-29", (2, "Consolidated comparable store sales for the quarter increased 2% over the prior year’s very strong 12% increase."),
    ("$1.2 billion of shares repurchased in fiscal 2011, approximately $1.2 billion planned in fiscal 2012", "In fiscal 2011, the Company spent a total of $1.2 billion to repurchase TJX stock",
     "its plans to repurchase approximately $1.2 billion of TJX stock during the Fiscal Year ending January 28, 2012"),
    eps=(1.05, 0.94, f"excluding {AJ}, closed after the quarter; $0.83 reported", ["adjusted diluted earnings per share from continuing operations for the fourth quarter were $1.05, a 12% increase over $.94 in the prior year"]),
    adjusted={"now": [("Net Sales | $6,332 | $279 | $6,053 | $5,942", 3), ("Cost of sales including buying and occupancy costs | 4,666 | 73.7% | 243 | 4,423 | 73.1% | 4,359 | 73.4%", 4),
                      ("Interest expense, net | 9 | 0 | 9 | 11", 3), ("Income from continuing operations before income taxes | $534 | 8.4% | ($141) | $675 | 11.2% | $633 | 10.7%", 4)]},
    adj_note=f"both margins are on the release's adjusted table, without {AJ} (8.4% pre-tax margin with it, 11.2% without)",
    year={"n": "2,859", "quote": "to end the year with 2,859 stores", "comps": 4, "eps": 3.49, "what": f"{AJ} in the fourth quarter and the computer intrusion provision's reduction",
          "adjusted": [("Net Sales | $21,942 | $279 | $21,663 | $20,288", 3), ("Cost of sales including buying and occupancy costs | 16,040 | 73.1% | 243 | 15,798 | 72.9% | 14,968 | 73.8%", 4),
                       ("Interest expense, net | 39 | 0 | 39 | 40", 3), ("Income from continuing operations before income taxes | $2,164 | 9.9% | ($129) | $2,293 | 10.6% | $1,952 | 9.6%", 4)],
          "eps_quotes": ["Adjusted EPS from continuing operations | $3.49 | $2.84", "Impact of Intrusion(s) Reserve Adjustment | ($.02) | -", "Impact of A.J. Wright Store Closings* | $.21 | -",
                         "The non-recurring costs associated with closing all A.J. Wright stores", "Consolidated comparable store sales for the year increased 4% over the prior year’s 6% increase."]})
Y12 = "approximately $1.2 billion expected in fiscal 2012"
C12 = "continues to expect to repurchase approximately $1.2 billion of TJX stock in Fiscal 2012"
T12 = [("Net Sales | $5,220 | ($9) | $5,211 | $5,017", 3), ("Cost of sales including buying and occupancy costs | 3,827 | 73.3% | (16) | 3,811 | 73.1% | 3,649 | 72.7%", 4),
       ("Interest expense, net | 9 | 0.2% | 0 | 9 | 0.2% | 10 | 0.2%", 4), ("Income before taxes | $430 | 8.2% | $69 | $499 | 9.6% | $536 | 10.7%", 4)]
prt("TJX30", "0001157523-11-003208", 1, 2012, "2011-04-30", (2, "consolidated comparable store sales increased 2% over last year’s strong 9% increase"),
    (f"$361 million of shares repurchased in the quarter, {Y12}", "During the first quarter, the Company spent a total of $361 million in repurchases of TJX stock", C12),
    eps=(0.78, 0.80, f"excluding {AJW}; $0.67 reported", ["Excluding these items, adjusted diluted earnings per share for the first quarter were $.78, versus $.80 in the prior year."]),
    adjusted={"now": T12}, adj_note=f"this quarter's margins are on the release's adjusted table, without {AJW}")
prt("TJX31", "0001157523-11-005077", 2, 2012, "2011-07-30", (4, "consolidated comparable store sales increased 4%"),
    (f"$311 million of shares repurchased in the quarter, {Y12}", "During the second quarter, the Company spent a total of $311 million in repurchases of TJX stock", C12),
    eps=(0.90, 0.73, "the year-ago quarter without a reduction of the computer intrusion provision; $0.74 reported", ["diluted earnings per share for the second quarter increased 23% over the prior year’s $.73 adjusted diluted earnings per share"]))
prt("TJX32", "0001157523-11-006818", 3, 2012, "2011-10-29", (3, "consolidated comparable store sales increased 3%"),
    (f"$295 million of shares repurchased in the quarter, {Y12}", "During the third quarter, the Company spent a total of $295 million in repurchases of TJX stock", C12))
prt("TJX33", "0001157523-12-000941", 4, 2012, "2012-01-28", (7, "Consolidated comparable store sales for the quarter increased 7% over the prior year."),
    ("$1.4 billion of shares repurchased in fiscal 2012, approximately $1.2 billion to $1.3 billion planned in fiscal 2013", "In Fiscal 2012, the Company spent a total of $1.4 billion to repurchase TJX stock",
     "its plans to repurchase approximately $1.2 billion to $1.3 billion of TJX stock during the Fiscal Year ending February 2, 2013", "All earnings per share figures reflect the Company’s recent two-for-one stock split."),
    eps=(0.62, 0.53, f"the year-ago quarter without {AJ}; $0.42 reported", ["the $.62 in diluted earnings per share for the fourth quarter represents a 17% increase over the adjusted $.53 in the prior year"]),
    adjusted={"prior": [("Net Sales | $6,332 | ($279) | $6,053", 3), ("Cost of sales including buying and occupancy costs | 4,666 | 73.7% | ($243) | 4,423 | 73.1%", 4), ("Interest expense, net | 9 | 9", 2),
                        ("Income before taxes | $534 | 8.4% | $141 | $675 | 11.2%", 4)]}, adj_note=f"the year-ago margins are on the release's adjusted table, without {AJ}",
    year={"n": "2,905", "quote": "to end the year with 2,905 stores", "comps": 4, "eps": 1.99, "what": AJW,
          "adjusted": [("Net Sales | $23,191 | ($9) | $23,182", 3), ("Cost of sales including buying and occupancy costs | 16,854 | 72.7% | (16) | 16,838 | 72.6%", 4), ("Interest expense, net | 36 | 36", 2),
                       ("Income before taxes | $2,411 | 10.4% | $69 | $2,481 | 10.7%", 4)],
          "eps_quotes": ["Adjusted EPS from continuing operations | $1.99 | $1.75", "Impact of A.J. Wright Closing | $.04 | $.11", "Store Conversion/Grand Re-Openings Costs | $.02 | -",
                         "Consolidated comparable store sales for the year increased 4% over the prior year’s 4% increase."]})
Y13 = "approximately $1.2 billion to $1.3 billion expected in fiscal 2013"
C13 = "to expect to repurchase approximately $1.2 billion to $1.3 billion of TJX stock in Fiscal 2013"
prt("TJX36", "0001157523-12-002879", 1, 2013, "2012-04-28", (8, "consolidated comparable store sales increased 8%"),
    (f"$250 million of shares repurchased in the quarter, {Y13}", "During the first quarter, the Company spent a total of $250 million in repurchases of TJX stock", C13),
    eps=(0.55, 0.39, f"the year-ago quarter without {AJW}; $0.34 reported", ["Excluding these items, diluted earnings per share for the first quarter increased 41% over the adjusted $.39 last year."]),
    adjusted={"prior": [("Net Sales | $5,798 | $5,211 | $(9) | $5,220", 2), ("Cost of sales including buying and occupancy costs | 4,166 | 71.8% | 3,811 | 73.1% | (16) | 3,827 | 73.3%", 3), ("Interest expense, net | 9 | 9 | 0 | 9", 2),
                        ("Income before taxes | $681 | 11.8% | $499 | 9.6% | $69 | $430 | 8.2%", 3)]}, adj_note=f"the year-ago margins are on the release's adjusted table, without {AJW}")
prt("TJX37", "0001157523-12-004510", 2, 2013, "2012-07-28", (7, "consolidated comparable store sales increased 7%"),
    (f"$300 million of shares repurchased in the quarter, {Y13}", "During the second quarter, the Company spent a total of $300 million in repurchases of TJX stock", C13))
prt("TJX38", "0001157523-12-005994", 3, 2013, "2012-10-27", (7, "consolidated comparable store sales increased 7%"),
    (f"$400 million of shares repurchased in the quarter, {Y13}", "During the third quarter, the Company spent a total of $400 million in repurchases of TJX stock", C13),
    eps=(0.62, 0.53, "after $0.03 of charges the company names but gives no figure without", ["the Company recorded a $.02 per share non-cash charge for the cumulative impact of a correction to its pension accrual for prior fiscal years",
         "the Company recorded a $.01 per share non-operating charge due to an adjustment in the Company’s reserve for former operations"]))
prt("TJX39", "0001157523-13-001070", 4, 2013, "2013-02-02", (4, "Consolidated comparable store sales for the quarter on a 13-week basis increased 4% over the prior year’s 7% increase.", "13 weeks"),
    ("$1.3 billion of shares repurchased in fiscal 2013, approximately $1.3 billion to $1.4 billion planned in fiscal 2014", "In Fiscal 2013, the Company spent a total of $1.3 billion to repurchase TJX stock",
     "its plan to repurchase approximately $1.3 billion to $1.4 billion of TJX stock during the fiscal year ending February 1, 2014"),
    eps=(0.82, 0.62, "14 weeks against 13; the extra week added about $0.08", ["Excluding the approximately $.08 benefit from the extra week, adjusted earnings per share on a 13-week basis were $.74, a 19% increase over last year."]),
    year={"n": "3,050", "quote": "to end the year with 3,050 stores", "comps": 7, "eps": 2.55, "what": None, "note": "its 53rd week added about $0.08",
          "eps_quotes": ["Adjusted EPS from continuing operations | $2.55 | $1.99", "adjusted earnings per share on a 52-week basis were $2.47, a 24% increase over the prior year’s adjusted $1.99",
                         "Consolidated comparable store sales for the year on a 52-week basis increased 7% over the prior year’s 4% increase."]})
Y14 = "approximately $1.3 billion to $1.4 billion expected in fiscal 2014"
C14 = "to expect to repurchase approximately $1.3 billion to $1.4 billion of TJX stock in Fiscal 2014"
prt("TJX41", "0001157523-13-002798", 1, 2014, "2013-05-04", (2, "Consolidated comparable store sales for the quarter increased 2% over last year’s reported 8% increase."),
    (f"$300 million of shares repurchased in the quarter, {Y14}", "During the first quarter, the Company repurchased a total of $300 million of TJX stock", C14))
prt("TJX42", "0001157523-13-004181", 2, 2014, "2013-08-03", (4, "Consolidated comparable store sales for the quarter increased 4% over last year’s reported 7% increase."),
    (f"$325 million of shares repurchased in the quarter, {Y14}", "During the second quarter, the Company repurchased a total of $325 million of TJX stock", C14))
prt("TJX43", "0001157523-13-005545", 3, 2014, "2013-11-02", (5, "consolidated comparable store sales increased 5% over last year’s reported 7% increase"),
    (f"$375 million of shares repurchased in the quarter, {Y14}", "During the third quarter, the Company repurchased a total of $375 million of TJX stock", C14),
    eps=(0.75, 0.62, "excluding a tax benefit; $0.86 reported", ["Excluding a previously announced third quarter tax benefit of $.11 per share due to reversals of state, federal, and foreign tax reserves and allowances, adjusted diluted earnings per share were $.75, a 21% increase over the prior year."]))
PRS = {p["source"]: p for p in PR}

# ── history vintages: the FY2010 to FY2013 10-Ks. Each year from the latest 10-K public at the vintage that reports it ──
K, P = {}, {}
for y, sid, acc, sup in ((2010, "TJX23", "0000950123-10-029845", "history vintage fiscal 2010 (2006-2010); the change of the fiscal year's end; the 'why'; the dividend"),
                         (2011, "TJX29", "0000950123-11-030274", "history vintage fiscal 2011 (2007-2011); the 'why'; the dividend"),
                         (2012, "TJX34", "0001193125-12-134536", "history vintage fiscal 2012 (2008-2012, on the shares after the split; 2011 and 2012 as adjusted); the 'why'; the dividend"),
                         (2013, "TJX40", "0001193125-13-138497", "history vintage fiscal 2013 (2009-2013; 2011 and 2012 as adjusted); the 'why'; the dividend")):
    K[y] = src(sid, acc, f"{NAME} FY{y} 10-K", sup)
    P[y] = path(acc, "10-K__*.rows.txt")
quote(P[2010], "During fiscal 2010, TJX amended its bylaws to provide that its fiscal year will end on the Saturday nearest to the last day of January of each year. Prior to this TJX’s fiscal year ended on the last Saturday of January.")
note(P[2013], "The fiscal year ended February 2, 2013 (fiscal 2013) included 53 weeks.")
note(P[2012], "Diluted earnings per share-continuing operations | 1.93 | 0.06 | (4) | 1.99")
note(P[2012], "Diluted earnings per share-continuing operations | 1.65 | 0.10 | (9) | 1.75")
note(P[2013], "Diluted earnings per share-continuing operations | 1.93 | 0.06 | (4) | 1.99")
note(P[2013], "Diluted earnings per share-continuing operations | 1.65 | 0.10 | (9) | 1.75")
FIVE = lambda last: [str(last - k) for k in range(5)]


def near(p, i0, label):
    """the first three-figure row with this label in the statement that starts on line i0"""
    for x in text(p)[1][i0:i0 + 32]:
        x = re.sub(r"\s+", " ", x).strip()
        m = re.match(rf"(?:{label})(?=[\s|$(]|$)", x)
        v = cells(x[m.end():]) if m else None
        if v is not None and len(v) == 3:
            note(p, x)
            return v
    raise AssertionError((os.path.basename(p), label))


V = [copy.deepcopy(OLD["history_vintages"][-1])]                                      # each new vintage starts from the one before it
V[0]["eps_published"] = {k: V[0]["published"] for k in V[0]["eps_normalized"]}
V[0]["shares_published"] = dict(V[0]["eps_published"])
SPL = lambda day: 2 if day < SPLIT_DAY else 1                                         # shares after the split for each share of the filing's day
OLDADJ = ("2008 and 2009 are the company's $1.93 and $2.01 excluding the computer intrusion provision and, in 2009, tax-related adjustments ($1.68 and $2.08 reported)")
FB = "2005 and 2006 as reported without Bob's Stores, because the company's adjusted figures for them include it"
N11 = {2011: f"2011 is the company's $3.49 excluding {AJ} in its fourth quarter and the computer intrusion provision's reduction ($3.30 reported)",
       2012: f"2011 and 2012 are the company's $1.75 and $1.99 excluding {AJW} and, in 2011, the computer intrusion provision's reduction ($1.65 and $1.93 reported)"}


def vint(last, whyq, capital, repo, comps, ends, norm, adj=None):
    """norm: {year: the company's figure without the one-offs, in this 10-K's shares}; adj: the 10-K's or the Q4 release's adjusted year (net sales,
    cost of sales, interest, pre-tax income) with its label"""
    p, sid, day = P[last], K[last], SOURCES[K[last]]["published"]
    y, y0, fl, k10, prev = str(last), str(last - 1), f"FY{last % 100:02d}", f"FY{last} 10-K", V[-1]
    a0 = next(i for i, x in enumerate(text(p)[1]) if (c := re.match(r"\s*Net sales[\s|]", x)) and (v := cells(x[c.end():])) and len(v) == 3 and min(v) > 1e6)
    q = {"rev": near(p, a0, "Net sales"), "cogs": near(p, a0, "Cost of sales, including buying and occupancy costs"), "sga": near(p, a0, "Selling, general and administrative expenses"),
         "int": near(p, a0, r"Interest expense( \(income\))?, net"), "prov": near(p, a0, r"Provision \(credit\) for Computer Intrusion related costs"),
         "ebt": near(p, a0, "Income from continuing operations before provision for income taxes"), "tax": near(p, a0, "Provision for income taxes")}
    for k in range(3):
        assert abs(q["rev"][k] - q["cogs"][k] - q["sga"][k] - q["int"][k] - q["prov"][k] - q["ebt"][k]) < 1.5, (last, k)
    mill = 1000 if last == 2013 else 1            # the FY2013 10-K's selected data are in millions
    rev5 = [v * mill for v in row(p, "Net sales", 5)]
    ep5 = row(p, r"Diluted earnings per share from continuing operations(\(2 ?\)|\(1\))?", 5)
    sh5 = row(p, r"Weighted average common shares for diluted earnings per share calculation( \(in thousands\))?(\(2 ?\)|\(1\))?", 5)
    ys = [str(k) for k in range(last - 9, last + 1)]
    g5, r5, s5 = dict(zip(FIVE(last), ep5)), dict(zip(FIVE(last), rev5)), dict(zip(FIVE(last), sh5))
    r5.update(zip((y, y0, str(last - 2)), q["rev"]))
    # no restatement: each of the five years as the vintage before it had it, on one share basis (half a cent of rounding after the split)
    for k in FIVE(last)[1:]:
        f = SPL(prev["eps_published"].get(k, prev["published"])) / SPL(day)
        fg = SPL(prev["shares_published"].get(k, prev["published"])) / SPL(day)
        if k in prev["eps_gaap"]:
            assert abs(round(r5[k] / 1e6, 3) - prev["revenue_usd_b"][k]) < 0.0011 and abs(g5[k] - prev["eps_gaap"][k] / fg) < 0.0051 and abs(s5[k] / 1000 - prev["diluted_shares_m"][k] * fg) < 0.002, (last, k, g5[k], prev["eps_gaap"][k])
    take = lambda key, new: {k: new[k] if k in new else prev[key][k] for k in ys}
    gaap, revs, shs, srcs = take("eps_gaap", g5), take("revenue_usd_b", {k: round(v / 1e6, 3) for k, v in r5.items()}), take("diluted_shares_m", {k: round(v / 1000, 3) for k, v in s5.items()}), take("eps_sources", {k: sid for k in g5})
    shp = take("shares_published", {k: day for k in g5})
    nrm, epp = take("eps_normalized", g5), take("eps_published", {k: day for k in g5})
    for k in ("2008", "2009"):                    # the company's figures without the one-offs, printed before 2010 only
        if k in ys:
            nrm[k], epp[k], srcs[k] = prev["eps_normalized"][k], prev["eps_published"][k], prev["eps_sources"][k]
    for k, x in norm.items():
        nrm[k] = x[0]
        srcs[k] = x[1]
    note(p, "the Saturday nearest to the last day of January of each year")
    for d in ends.values():
        assert f"{dt.date.fromisoformat(d):%B} {int(d[8:])}, {d[:4]}" in text(p)[0], (sid, d)
    v1 = {k: x[0] for k, x in q.items()}
    mrev, mcogs, op, what = v1["rev"], v1["cogs"], v1["ebt"] + v1["int"] + v1["prov"], ""
    if adj:
        mrev, mcogs, op, what = adj[0] * 1000, adj[1] * 1000, (adj[2] + adj[3]) * 1000, f", without {adj[4]},"
    cf, cx = row(p, "Net cash provided by operating activities", 3)[0], -row(p, "Property additions", 3)[0]
    lines = text(p)[1]
    i = [k for k, x in enumerate(lines) if re.match(r"Net sales:", x)][-1]
    grp = []
    for x in lines[i + 1:i + 10]:
        if x.startswith("Segment profit"):
            break
        m = re.match(r"(Marmaxx|HomeGoods|A\.J\. Wright|TJX Canada|TJX Europe)[\s|(]", x)
        if m:
            c = cells(re.sub(r"^\(1\)", "", x[m.end() - 1:]))
            note(p, x)
            grp.append((m.group(1), c[0], c[1]))
    assert abs(sum(z[1] for z in grp) - v1["rev"]) < 1.5 and abs(sum(z[2] for z in grp) - q["rev"][1]) < 1.5, (sid, grp)
    quote(p, comps[1])
    st = row(p, "Total", 5)
    assert st[0] > 2000 and f"{st[0]:,.0f}" == PRSY[last]["stores"].split()[0], (last, st)
    dv = row(p, r"Cash dividends declared per share(\(2 ?\)|\(1\))?", 5)[0]
    rt = f"{dv / 4:.2f}" if round(dv / 4, 2) == round(dv / 4, 6) else f"{dv / 4:.3f}"
    note(p, f"declared four quarterly dividends of ${rt} per share for fiscal {last}")
    others = sorted({s for s in srcs.values() if s != sid} | ({K[2012]} if last == 2013 else set()), key=lambda s: -int(s[3:]))         # fiscal 2008's shares after the split: the FY2012 10-K
    base = ["diluted EPS from continuing operations, each year from the latest 10-K that reports it"]
    if last == 2010:
        base.append("from 2002 the figures include stock option expense, 2001 does not")
    base.append((OLDADJ if "2008" in ys else OLDADJ.replace("2008 and 2009 are the company's $1.93 and $2.01", "2009 is the company's $2.01").replace(" and, in 2009, tax-related", " and tax-related").replace("($1.68 and $2.08", "($2.08"))
                + (", in the shares before the split" if day > SPLIT_DAY else ""))
    if last >= 2011:
        base.append(N11[min(last, 2012)])
    base.append(FB)
    weeks = [k for k in ("2004", "2009", "2013") if k in ys]
    base.append(" and ".join(filter(None, (", ".join(weeks[:-1]), weeks[-1]))) + " had 53 weeks")
    r = {"published": day, "sources": [sid] + others, "company": NAME, "exchange": "NYSE", "fy_label": fl,
         "why": "TJX: " + "; ".join(f"'{quote(p, s)}'" for s in whyq) + f" (the {k10}'s own words): an off-price retailer of apparel and home fashions whose demand follows consumer spending by its own account; "
                "no disruption theme is live for it",
         "fiscal_year_ends": ends, "eps_gaap": gaap, "eps_normalized": nrm, "eps_sources": srcs, "revenue_usd_b": revs, "diluted_shares_m": shs, "normalization": "; ".join(base), "pe_window_start": None,
         "margin_signal_name": "Operating margin change", "prev_fy_op_margin": round(op / mrev * 100, 2),
         "prev_fy_op_margin_note": f"{fl} pre-tax income plus net interest{what} {usdm(op)} / net sales {usdm(mrev)} (" + (adj[5] if adj else k10) + ")",
         "prev_fy_gross_margin": round((mrev - mcogs) / mrev * 100, 2), "prev_fy_sales_growth": pct1(q["rev"][1], v1["rev"]), "prev_fy_comps": comps[0], "prev_fy_stores": f"{st[0]:,.0f} stores",
         "tax_rate": round(v1["tax"] / v1["ebt"], 4), "tax_note": f"{fl} effective rate: provision {usdm(v1['tax'])} / pre-tax income {usdm(v1['ebt'])} ({k10})",
         "net_interest_b": round(v1["int"] / 1e6, 3), "net_interest_note": f"{fl} net interest ({k10})", "fcf_b": round((cf - cx) / 1e6, 3), "fcf_label": fl,
         "fcf_note": f"net cash provided by operating activities {usdm(cf)} less property additions {usdm(cx)}", "cash_return_text": capital, "capital_quote": quote(p, repo),
         "business_line": "off-price apparel and home fashions stores", "groups": [[n, round(a / 1e6, 3), pct1(b, a)] for n, a, b in grp if a], "groups_basis": f"{fl} divisions ({k10})",
         "dividend_annual": round(dv, 3), "dividend_note": f"${dv:.2f} a year: ${rt} declared each quarter of {fl} ({k10})"}
    r["eps_published"], r["shares_published"] = epp, shp
    V.append(r)
    return r


PRSY = {p["fy"]: p["fy_actual"] for p in PR if "fy_actual" in p}
W0 = "the leading off-price apparel and home fashions retailer in the United States and worldwide."
W1 = "The retail apparel and home fashion business is highly competitive."
W2 = "General economic and other factors may adversely affect consumer spending, which could adversely affect our sales and operating results."
W3 = "These conditions and factors could adversely affect discretionary consumer spending"
vint(2010, [W0, W1, W2], "$950 million of shares repurchased in fiscal 2010", "During fiscal 2010, we repurchased 27.0 million shares of our common stock for $950 million.",
     (6, "The 6% same store sales increase in fiscal 2010"), {"2008": "2008-01-26", "2009": "2009-01-31", "2010": "2010-01-30"}, {})
q4 = PRS["TJX28"]
A11 = [21663.0, 15798.0, 39.0, 2293.0]
vint(2011, [W0, W1, W2], "$1.2 billion of shares repurchased in fiscal 2011", "During fiscal 2011, we repurchased 27.6 million shares of our common stock for $1.2 billion.",
     (4, "The 4% same store sales increase in fiscal 2011"), {"2009": "2009-01-31", "2010": "2010-01-30", "2011": "2011-01-29"}, {"2011": (3.49, "TJX28")},
     A11 + [f"{AJ} in the fourth quarter", "the Q4 FY11 release's adjusted table"])
for s in ("Net sales | 23,191 | (9 | )(1) | 23,182", "Cost of sales, including buying and occupancy costs | 16,854 | 72.7% | (16 | )(2) | 16,838 | 72.6%",
          "Income from continuing operations before provision for income taxes | 2,411 | 10.4% | 69 | 2,481 | 10.7%", "Net sales | 21,942 | (279 | )(5) | 21,663"):
    note(P[2012], s)
vint(2012, [W0, W1, W3], "$1.4 billion of shares repurchased in fiscal 2012", "During fiscal 2012, we repurchased 49.7 million shares of our common stock for $1.4 billion.",
     (4, "Same store sales increased 4% in fiscal 2012 over increases of 4% and 6% in the previous two years."), {"2010": "2010-01-30", "2011": "2011-01-29", "2012": "2012-01-28"},
     {"2011": (1.75, "TJX34"), "2012": (1.99, "TJX34")}, [23182.0, 16838.0, 35.648, 2481.0, AJW, "the FY2012 10-K's adjusted table"])
vint(2013, [W0, W1, W3], "$1.3 billion of shares repurchased in fiscal 2013", "During fiscal 2013, we repurchased 30.6 million shares of our common stock for $1.3 billion.",
     (7, "Same store sales, on a 52-week basis, increased 7% in fiscal 2013 over increases of 4% in each of the previous two years."), {"2011": "2011-01-29", "2012": "2012-01-28", "2013": "2013-02-02"},
     {"2011": (1.75, "TJX40"), "2012": (1.99, "TJX40")})
V = V[1:]
for v in V:                                       # publication dates per year only where a year predates the split its vintage follows
    if v["published"] < SPLIT_DAY:
        v.pop("eps_published"), v.pop("shares_published")

# ── guides: one per release. The year's EPS as a range, without one-offs where the release gives the range that way ──
GUIDES = []


def guide(sid, fy, doc, quotes, acc=None, pats=("EX-99.1__*.rows.txt",), **kw):
    p = path(acc or ACCS[sid], *pats)
    GUIDES.append({"fy": fy, "published": SOURCES[sid]["published"], "source": sid, "doc": doc, "quotes": [quote(p, s) for s in quotes], **kw})


CS = "consolidated comparable store sales growth"
CW = "comparable store sales growth of"
guide("TJX22", 2011, "Q4 FY10 release", ["the Company expects diluted earnings per share from continuing operations to be in the range of $3.06 to $3.20", f"This range is based upon estimated {CS} of 1% to 2%.",
      "For the first quarter of Fiscal 2011, the Company expects diluted earnings per share from continuing operations in the range of $.60 to $.65"], eps_guide=[3.06, 3.20], eps_guide_note="from continuing operations",
      rev_words=f"{CW} 1% to 2%", q_eps_guide={"quarter": "Q1 FY11", "range": [0.60, 0.65]})
guide("TJX24", 2011, "Q1 FY11 release", ["For the full year Fiscal 2011, the Company now expects earnings per share in the range of $3.21 to $3.32", f"This range is based upon estimated {CS} of approximately 2% to 3%.",
      "For the second quarter of Fiscal 2011, the Company expects earnings per share in the range of $.67 to $.72"], eps_guide=[3.21, 3.32], eps_guide_note="raised", rev_words=f"{CW} approximately 2% to 3%",
      q_eps_guide={"quarter": "Q2 FY11", "range": [0.67, 0.72]})
guide("TJX25", 2011, "Q2 FY11 release", ["in the range of $3.28 to $3.38 on a reported basis, or $3.27 to $3.37 on an adjusted basis, excluding the non-operating item described above", f"This range is based upon estimated {CS} of approximately 2% to 3%.",
      "For the third quarter of Fiscal 2011, the Company expects earnings per share in the range of $.86 to $.91"], eps_guide=[3.27, 3.37], eps_guide_note="excluding the computer intrusion provision's reduction; $3.28-3.38 with it",
      rev_words=f"{CW} approximately 2% to 3%", q_eps_guide={"quarter": "Q3 FY11", "range": [0.86, 0.91]})
guide("TJX26", 2011, "Q3 FY11 release", ["in the range of $3.35 to $3.40 on a reported basis, or $3.33 to $3.38 on an adjusted basis, excluding the non-operating item described above", f"This range is based upon estimated {CS} of approximately 2% to 3%.",
      "For the fourth quarter of Fiscal 2011, the Company expects diluted earnings per share in the range of $.89 to $.94"], eps_guide=[3.33, 3.38], eps_guide_note="excluding the computer intrusion provision's reduction; $3.35-3.40 with it",
      rev_words=f"{CW} approximately 2% to 3%", q_eps_guide={"quarter": "Q4 FY11", "range": [0.89, 0.94]})
src("TJX27", "0000950123-10-113467", f"{NAME} 8-K, Item 2.05, with exhibit 99.1", "the closing of the A.J. Wright chain: its estimated cost, and the fiscal 2011 EPS range without it")
guide("TJX27", 2011, "8-K of December 14, 2010", ["Impact of A.J. Wright Closing | ($.27 - $.30) | ($.27 - $.30)", "EPS (Proforma) — Adjusted* | $.89 - $.94 | $3.33 - $3.38",
      "it is only showing the impact of this closing on its previous guidance", "Represents most recent guidance provided on 12-2-2010 which is not updated or confirmed."], acc="0000950123-10-113467",
      pats=("EX-99*.rows.txt",), fy_words="closing the A.J. Wright chain takes $0.27-0.30 a share, left out of the company's range without one-offs", q_eps_guide={"quarter": "Q4 FY11", "range": [0.89, 0.94]})
quote(path("0000950123-10-113467", "8-K__*.rows.txt"), "TJX expects to incur estimated pre-tax charges related to closing the A.J. Wright business of approximately $200 to $220 million.")
XJ = f"excluding {AJW}"
guide("TJX28", 2012, "Q4 FY11 release", ["on a reported basis, to be in the range of $3.63 to $3.78", "diluted earnings per share on an adjusted basis for the full year are expected to be in the range of $3.78 to $3.93", f"This range is based upon estimated {CS} of 1% to 2%.",
      "diluted earnings per share on an adjusted basis are expected to be in the range of $.75 to $.82"], eps_guide=[3.78, 3.93], eps_guide_note=f"{XJ}; $3.63-3.78 with them", rev_words=f"{CW} 1% to 2%",
      q_eps_guide={"quarter": "Q1 FY12", "range": [0.75, 0.82]})
guide("TJX30", 2012, "Q1 FY12 release", ["on a GAAP basis, in the range of $3.70 to $3.82", "diluted earnings per share on an adjusted basis for the full year are expected to be in the range of $3.81 to $3.93", f"This outlook is based upon consolidated comparable store sales growth in the range of 1% to 2%.",
      "the Company expects diluted earnings per share on a GAAP basis to be in the range of $.81 to $.86"], eps_guide=[3.81, 3.93], eps_guide_note=f"{XJ}; $3.70-3.82 with them", rev_words=f"{CW} 1% to 2%",
      q_eps_guide={"quarter": "Q2 FY12", "range": [0.81, 0.86]})
guide("TJX31", 2012, "Q2 FY12 release", ["on a GAAP basis, to be in the range of $3.78 to $3.86", "adjusted diluted earnings per share for the full year are expected to be in the range of $3.89 to $3.97", "This outlook is based upon consolidated comparable store sales growth in the range of 2% to 3%.",
      "the Company expects diluted earnings per share on a GAAP basis to be in the range of $1.03 to $1.07"], eps_guide=[3.89, 3.97], eps_guide_note=f"{XJ}; $3.78-3.86 with them", rev_words=f"{CW} 2% to 3%",
      q_eps_guide={"quarter": "Q3 FY12", "range": [1.03, 1.07]})
guide("TJX32", 2012, "Q3 FY12 release", ["the Company now expects earnings per share to be in the range of $3.82 to $3.86", "diluted earnings per share for the full year are expected to be in the range of $3.93 to $3.97", "This outlook is now based upon consolidated comparable store sales growth of approximately 3%.",
      "the Company continues to expect earnings per share to be in the range of $1.19 to $1.23"], eps_guide=[3.93, 3.97], eps_guide_note=f"{XJ}; $3.82-3.86 with them", rev_words=f"{CW} approximately 3%",
      q_eps_guide={"quarter": "Q4 FY12", "range": [1.19, 1.23]})
WK = "including about $0.07 from the 53rd week"
WQ = "guidance includes an expected $.07 per share benefit from the 53rd week"
guide("TJX33", 2013, "Q4 FY12 release", ["the Company expects fully diluted earnings per share to be in the range of $2.21 to $2.31", WQ, f"This outlook is based upon estimated {CS} of 1% to 2%.",
      "the Company expects fully diluted earnings per share to be in the range of $.45 to $.47"], eps_guide=[2.21, 2.31], eps_guide_note=WK, rev_words=f"{CW} 1% to 2%", q_eps_guide={"quarter": "Q1 FY13", "range": [0.45, 0.47]})
guide("TJX36", 2013, "Q1 FY13 release", ["raising its guidance for diluted earnings per share to be in the range of $2.27 to $2.37", WQ, f"now based upon estimated {CS} of 2% to 3%",
      "For the second quarter of Fiscal 2013, the Company expects diluted earnings per share to be in the range of $.47 to $.50"], eps_guide=[2.27, 2.37], eps_guide_note=f"raised, {WK}", rev_words=f"{CW} 2% to 3%",
      q_eps_guide={"quarter": "Q2 FY13", "range": [0.47, 0.50]})
guide("TJX37", 2013, "Q2 FY13 release", ["The Company now expects diluted earnings per share for the full year, on a GAAP basis, to be in the range of $2.39 to $2.45", WQ, f"based upon estimated {CS} of 4% to 5%",
      "For the third quarter of Fiscal 2013, the Company expects diluted earnings per share to be in the range of $.56 to $.59"], eps_guide=[2.39, 2.45], eps_guide_note=f"raised, {WK}", rev_words=f"{CW} 4% to 5%",
      q_eps_guide={"quarter": "Q3 FY13", "range": [0.56, 0.59]})
guide("TJX38", 2013, "Q3 FY13 release", ["The Company now expects diluted earnings per share for the full year to be in the range of $2.45 to $2.48", WQ, f"now based upon estimated {CS} of 5% to 6%",
      "For the fourth quarter of Fiscal 2013, the Company expects diluted earnings per share to be in the range of $.72 to $.75"], eps_guide=[2.45, 2.48], eps_guide_note=f"raised, {WK}", rev_words=f"{CW} 5% to 6%",
      q_eps_guide={"quarter": "Q4 FY13", "range": [0.72, 0.75]})
guide("TJX39", 2014, "Q4 FY13 release", ["the Company expects diluted earnings per share to be in the range of $2.66 to $2.78", f"This outlook is based upon estimated {CS} of 1% to 2%.",
      "For the first quarter of Fiscal 2014, the Company expects diluted earnings per share to be in the range of $.59 to $.62"], eps_guide=[2.66, 2.78], eps_guide_note="52 weeks against 53", rev_words=f"{CW} 1% to 2%",
      q_eps_guide={"quarter": "Q1 FY14", "range": [0.59, 0.62]})
guide("TJX41", 2014, "Q1 FY14 release", ["the Company is narrowing its expected range for diluted earnings per share to $2.70 to $2.78", f"This outlook is based upon estimated {CS} of 1% to 2%.",
      "For the second quarter of Fiscal 2014, the Company expects diluted earnings per share to be in the range of $.61 to $.63"], eps_guide=[2.70, 2.78], eps_guide_note="narrowed, 52 weeks against 53", rev_words=f"{CW} 1% to 2%",
      q_eps_guide={"quarter": "Q2 FY14", "range": [0.61, 0.63]})
guide("TJX42", 2014, "Q2 FY14 release", ["the Company is raising its guidance for diluted earnings per share to $2.74 to $2.80", f"this outlook is now based upon estimated {CS} of 2% to 3%",
      "For the third quarter of Fiscal 2014, the Company expects diluted earnings per share to be in the range of $.69 to $.72"], eps_guide=[2.74, 2.80], eps_guide_note="raised, 52 weeks against 53", rev_words=f"{CW} 2% to 3%",
      q_eps_guide={"quarter": "Q3 FY14", "range": [0.69, 0.72]})
guide("TJX43", 2014, "Q3 FY14 release", ["in the range of $2.91 to $2.94 versus $2.55 in Fiscal 2013", "excluding the $.11 per share tax benefit in the third quarter (referred to above), this guidance would be $2.80 to $2.83",
      f"this outlook is now based upon estimated {CS} of 3%", "in the range of $.77 to $.80, compared to $.82 per share last year"], eps_guide=[2.80, 2.83], eps_guide_note="excluding a tax benefit, 52 weeks against 53; $2.91-2.94 with it",
      rev_words=f"{CW} 3%", q_eps_guide={"quarter": "Q4 FY14", "range": [0.77, 0.80]})
GUIDES.sort(key=lambda x: x["published"])

# ── dividends: the first release that states the new rate as declared ──
DIV, last_q = [], OLD["dividends"][-1]["quarterly"]
for p in PR:
    if p["dividend_q"] != last_q:
        last_q = p["dividend_q"]
        t = f"{last_q:.2f}" if round(last_q, 2) == last_q else f"{last_q:.3f}"
        DIV.append({"published": p["published"], "source": p["source"], "quarterly": last_q, "note": f"${last_q * 4:.2f} a year: ${t} declared in the quarter ({p['quarter']} release)"})

# ── Yahoo against the 10-Ks' tables of quarterly high and low prices, fiscal 2009-2013, each table on its own share basis ──
FYE = {2008: "2008-01-26", 2009: "2009-01-31", 2010: "2010-01-30", 2011: "2011-01-29", 2012: "2012-01-28", 2013: "2013-02-02"}
off_ = []
n_ok = 0
for y, p in P.items():
    f = math.prod(r for d, r in _ys.items() if d > SOURCES[K[y]]["published"])
    lines = text(p)[1]
    i = [k for k, x in enumerate(lines) if re.match(r"First \| \d+\.\d\d \|", x)][0]
    for k, qn in enumerate(("First", "Second", "Third", "Fourth")):
        x = note(p, lines[i + k])
        hl = cells(x[len(qn):])
        for j, fy in enumerate((y, y - 1)):
            a = dt.date.fromisoformat(FYE[fy - 1])
            lo, hi = (a + dt.timedelta(weeks=13 * k)).isoformat(), (a + dt.timedelta(weeks=13 * (k + 1))).isoformat() if k < 3 else FYE[fy]
            d = [PX[t] for t in PX if lo < t <= hi]
            e = (round(max(v[0] for v in d) * f - hl[2 * j], 2) + 0.0, round(min(v[1] for v in d) * f - hl[2 * j + 1], 2) + 0.0)
            if max(map(abs, e)) <= 0.02:
                n_ok += 1
            else:
                off_.append(f"FY{y} 10-K, FY{fy} Q{k + 1}: high {e[0]:+.2f}, low {e[1]:+.2f}")
print(f"Yahoo's quarterly highs and lows against the 10-Ks': {n_ok} of 32 readings within two cents;", off_)
assert n_ok >= 28

F["_doc"] += DOC
F["sources"].update(sorted(SOURCES.items(), key=lambda x: int(x[0][3:])))
F["history_vintages"] += V
F["prints"] += PR
F["guides"] += GUIDES
F["dividends"] += DIV
F["splits"] = SPLITS
assert dump(cut_back(F)) == dump(OLD), "an earlier fact changed"
js = dump(F)
json.dump(CHECK, open(os.path.join(SP, "checklist_tjx_2010.json"), "w"), ensure_ascii=False, indent=1)
if A.check:
    same = open(A.out, encoding="utf-8").read() == js
    print("identical" if same else "DIFFERS")
    sys.exit(0 if same else 1)
with open(A.out, "w", encoding="utf-8") as fh:
    fh.write(js)
for p in PR:
    print(p["quarter"], p["published"], p["release_time"], p["sales_b"], p["sales_pct"], "comp", p["comps_pct"], "gm", p["gross_margin"], p["gross_margin_bp"], "om", p["op_margin"], p["op_margin_bp"],
          "inv", p["inventory_pct"], p["inventory_gap_pp"], "eps", p["eps_q"], p["eps_q_prior"], p["eps_reported"], p["diluted_shares_m"], p["cash_b"], p["dividend_q"], p["volumes"])
    if "fy_actual" in p:
        print("   ", p["fy_actual"])
for x in GUIDES:
    print(x["fy"], x["published"], x["doc"], {k: z for k, z in x.items() if k.endswith("guide") or k.endswith("words")})
for v in V:
    print({k: x for k, x in v.items() if k not in ("why", "eps_sources")})
print(DIV)
