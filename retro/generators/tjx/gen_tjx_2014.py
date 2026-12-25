#!/usr/bin/env python3
"""Extend retro/facts/TJX.json (The TJX Companies, Inc., NYSE: TJX, CIK 109198) with 2014-2017 from the company's own filings.

The committed 2008-2013 sheet is the base: every fact published by 2013-12-31 is taken from the sheet on disk and must hash to OLD_SHA, the
sheet gen_tjx_2010.py writes, so no earlier fact can change. The new facts are only appended, with gen_tjx.py's readers (its helper part is run in
memory): each figure from its own labelled row, every rate computed, every quoted sentence asserted in its own filing word for word and
written to <dir>/checklist_tjx_2014.json. No filing accepted after 2017-12-31 is read. The downloads (keep them outside the repository):

    python3 retro/tools/edgar.py index 109198 <dir>
    python3 retro/tools/edgar.py fetch 109198 <dir> --from 2014-01-01 --to 2017-12-31 --forms 10-K 10-Q 8-K

    python3 -I retro/generators/tjx/gen_tjx_2014.py --filings <dir> [--out retro/facts/TJX.json] [--check]
    python3 -I retro/tools/verbatim.py <dir>/checklist_tjx_2014.json
"""
import copy
import datetime as dt
import hashlib
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
OLD_SHA = "391c705dc96b909abed68a0317f4ad31c0af9bee4bb517134876633911e8f538"
START, END = "2014-01-01", "2017-12-31"
with open(os.path.join(HERE, "gen_tjx.py"), encoding="utf-8") as _fh:
    _head = _fh.read().split("# ── the annual reports: fiscal 1998 (filed 1998)")[0]
g = {"__file__": os.path.join(HERE, "gen_tjx.py"), "__name__": "gen_tjx", "__doc__": __doc__}
exec(compile(_head, g["__file__"], "exec"), g)
g["CUT"] = END                                   # pub() refuses a filing that counts from a later day
A, SP, path, text, note, quote, num, cells, row, src, SOURCES, CHECK, LAST, PX, chart, off, pct1, usdm, NAME = (g[k] for k in (
    "A", "SP", "path", "text", "note", "quote", "num", "cells", "row", "src", "SOURCES", "CHECK", "LAST", "PX", "chart", "off", "pct1", "usdm", "NAME"))
dump = lambda o: json.dumps(o, ensure_ascii=False, indent=1) + "\n"
DOC = " 2014-2017 (gen_tjx_2014.py) only appends."
with open(os.path.join(os.path.dirname(os.path.dirname(HERE)), "facts", "TJX.json"), encoding="utf-8") as fh:
    F = json.load(fh)


def cut_back(f):
    """the sheet as it stood before this range: every fact published by 2013-12-31"""
    o = {}
    for k, x in f.items():
        if isinstance(x, list):
            x = [y for y in x if y["published"] < START]
        elif k == "sources":
            x = {i: s for i, s in x.items() if s["published"] < START}
        elif k == "_doc":
            x = x.replace(DOC, "")
        o[k] = x
    return o

OLD = cut_back(F)
assert hashlib.sha256(dump(OLD).encode()).hexdigest() == OLD_SHA, "the 2008-2013 facts differ from the committed 2008-2013 sheet"
F = copy.deepcopy(OLD)

_ys = {dt.datetime.fromtimestamp(v["date"] + off, dt.timezone.utc).date().isoformat(): v["numerator"] / v["denominator"] for v in chart["events"]["splits"].values()}
assert not [d for d in _ys if START <= d <= END], "a split inside the range needs a record"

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

EBT = "Income before provision for income taxes"
ONE = {"debt": "Loss on early extinguishment of debt", "pension": "Pension settlement charge"}         # one-off charges with a line of their own


def prt(sid, acc, q, fy, end, comps, capital, eps=None, margin_quotes=(), year=None, extra=()):
    """comps: (figure, the release's words, a note). eps: (this quarter's, the year-ago quarter's company EPS without the one-offs, note, quotes).
    margin_quotes: the release's own margin without the one-offs, for the quarters that set one apart. year: the full year of a Q4 release."""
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
    assert "Computer Intrusion" not in text(p)[0], quarter
    for k, lab in ONE.items():                 # a line exists in the statement or it does not: nothing is assumed
        G[k] = lead(p, lab, (len(G["rev"]),)) if any(re.match(lab + r"\s*\|", x) for x in lines) else [0.0] * len(G["rev"])
    G["one"] = [x + y for x, y in zip(G["debt"], G["pension"])]
    i = next(k for k, x in enumerate(lines) if re.match(r"\s*Diluted earnings per share[:\s|]", x))
    x = lines[i] if "|" in lines[i] else next(z for z in lines[i + 1:i + 4] if "continuing operations" in z)
    LAST.append(note(p, x))
    G["eps"] = cells(re.sub(r"^\s*(Diluted earnings per share:?|Income from continuing operations)", "", x))
    G["sh"] = lead(p, r"Weighted average common shares – diluted( \(in thousands\))?", n)
    for k in range(len(G["rev"])):
        assert abs(G["rev"][k] - G["cogs"][k] - G["sga"][k] - G["int"][k] - G["one"][k] - G["ebt"][k]) < 1.5, (quarter, k)
    iv, ca, dv = lead(p, "Merchandise inventories", (2,)), lead(p, "Cash and cash equivalents", (2,)), lead(p, "Cash dividends declared per share", n)
    op = [G["ebt"][k] + G["int"][k] + G["one"][k] for k in (0, 1)]
    raw = {"rev_k": G["rev"][0], "rev_prior_k": G["rev"][1], "cogs_k": G["cogs"][0], "cogs_prior_k": G["cogs"][1], "pretax_k": G["ebt"][:2], "interest_k": G["int"][:2], "intrusion_k": [0.0, 0.0],
           "impairment_k": [0.0, 0.0], "op_k": op[0], "op_prior_k": op[1], "inv_m": iv[0], "inv_prior_m": iv[1], "diluted_shares_m": round(G["sh"][0] / 1000, 3)}
    if any(G["one"][:2]):
        raw["one_offs_k"] = G["one"][:2]
    b = [{"rev": raw["rev_k"], "cogs": raw["cogs_k"], "op": op[0]}, {"rev": raw["rev_prior_k"], "cogs": raw["cogs_prior_k"], "op": op[1]}]
    m, m0 = ((z["rev"] - z["cogs"]) / z["rev"] * 100 for z in b)
    o, o0 = (z["op"] / z["rev"] * 100 for z in b)
    # the divisions' net sales, to the total line
    i = next(k for k, x in enumerate(lines) if re.match(r"\s*Net sales:", x))
    div = []
    for x in lines[i + 1:i + 12]:
        if x.startswith("Segment profit"):
            break
        mm = re.match(r"\s*(Marmaxx|HomeGoods|TJX Canada|TJX Europe|TJX International)[\s|]", x)
        if mm:
            v = cells(x[mm.end():])
            LAST.append(note(p, x))
            div.append((mm.group(1), v[0], v[1]))
    assert abs(sum(d[1] for d in div) - G["rev"][0]) < 1.5 and abs(sum(d[2] for d in div) - G["rev"][1]) < 1.5, (quarter, div)
    assert len(div) == 4, quarter
    vol = [f"{n} ${a / 1e6:.2f}B {pct1(c, a):+.1f}%" for n, a, c in div]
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
    if raw.get("one_offs_k"):
        assert margin_quotes, quarter
        what = " and ".join(w for k, w in (("debt", "loss on early extinguishment of debt"), ("pension", "pension settlement charge")) if any(G[k][:2]))
        d["margin_note"] = ("the year-ago" if not G["one"][0] else "the") + f" operating margin leaves out the {what}, " + ("lines of their own" if " and " in what else "a line of its own")
    if e[2]:
        d["eps_note"] = e[2]
    d["rows"], d["quotes"] = LAST[k0:], [quote(p, s) for s in [*capital[1:], *e[3], *margin_quotes, *extra]]
    if q == 4:
        Y, Y0 = ({k: v[j] for k, v in G.items()} for j in (2, 3))
        fl = f"FY{f2}"
        mrev, mcogs, oy = Y["rev"], Y["cogs"], Y["ebt"] + Y["int"] + Y["one"]
        quote(p, year["quote"])
        for s in year["eps_quotes"]:
            quote(p, s)
        lab = f"{fl} pre-tax income plus net interest" + (f", without {year['line']}," if year.get("line") else "")
        d["fy_actual"] = {"fy": fy, "fy_label": fl, "eps_reported": Y["eps"], "eps_normalized": year["eps"], "revenue_usd_b": round(Y["rev"] / 1e6, 3), "diluted_shares_m": round(Y["sh"] / 1000, 3),
                          "normalization_note": (f"{fl} is the company's ${year['eps']:.2f} excluding {year['what']} (${Y['eps']:.2f} reported), from the {quarter} release" if year["eps"] != Y["eps"] else
                                                 f"{fl} is ${Y['eps']:.2f} as reported, from the {quarter} release") + (f"; {year['note']}" if year.get("note") else ""),
                          "op_margin": round(oy / mrev * 100, 2), "op_margin_note": f"{lab} {usdm(oy)} / net sales {usdm(mrev)} ({quarter} release)",
                          "gross_margin": round((mrev - mcogs) / mrev * 100, 2), "sales_growth": pct1(Y0["rev"], Y["rev"]), "comps_pct": year["comps"], "stores": f"{year['n']} stores",
                          "tax_rate": round(Y["tax"] / Y["ebt"], 4), "tax_note": f"{fl} effective rate: provision {usdm(Y['tax'])} / pre-tax income {usdm(Y['ebt'])}", "net_interest_b": round(Y["int"] / 1e6, 3)}
        assert bool(Y["one"]) == bool(year.get("line")), quarter
        # the release restates no figure of the year before
        prev = next((x["fy_actual"] for x in PR if x.get("fy_actual") and x["fy"] == fy - 1), None) or {"revenue_usd_b": OLD["history_vintages"][-1]["revenue_usd_b"][str(fy - 1)],
                                                                                                          "eps_reported": OLD["history_vintages"][-1]["eps_gaap"][str(fy - 1)]}
        assert round(Y0["rev"] / 1e6, 3) == prev["revenue_usd_b"] and Y0["eps"] == prev["eps_reported"], (quarter, Y0["rev"], Y0["eps"], prev)
    PR.append(d)

TAX = "a tax benefit in the third quarter"
DEBT = "a loss on early extinguishment of debt"
BOTH = "a debt extinguishment charge and a pension settlement charge"
prt("TJX44", "0001157523-14-000807", 4, 2014, "2014-02-01", (3, "Consolidated comparable store sales increased 3% over the prior year on a 13-week comparable basis.", "13 weeks"),
    ("$1.5 billion of shares repurchased in fiscal 2014, approximately $1.6 to $1.7 billion planned in fiscal 2015", "In Fiscal 2014, the Company spent a total of $1.5 billion to repurchase TJX stock",
     "its plan to repurchase approximately $1.6 to $1.7 billion of TJX stock during the fiscal year ending January 31, 2015"),
    eps=(0.81, 0.82, "13 weeks against 14; the extra week added about $0.08 to the year-ago quarter", ["Diluted earnings per share increased 9% over last year’s adjusted $.74, which excludes the approximately $.08 benefit from the extra week in the fourth quarter of Fiscal 2013."]),
    year={"n": "3,219", "quote": "to end the year with 3,219 stores", "comps": 3, "eps": 2.83, "what": TAX,
          "eps_quotes": ["Excluding a third quarter tax benefit of $.11 per share, adjusted diluted earnings per share were $2.83", "Consolidated comparable store sales increased 3% on a 52-week comparable basis."]},
    extra=["For the 13-week fourth quarter ended February 1, 2014, net sales were $7.8 billion, a 1% increase over the 14-week prior-year period."])
Y15 = "approximately $1.6 to $1.7 billion expected in fiscal 2015"
C15 = "to expect to repurchase approximately $1.6 to $1.7 billion of TJX stock in Fiscal 2015"
prt("TJX46", "0001157523-14-002227", 1, 2015, "2014-05-03", (1, "consolidated comparable store sales increased 1%"),
    (f"$360 million of shares repurchased in the quarter, {Y15}", "During the first quarter, the Company repurchased a total of $360 million of TJX stock", C15))
prt("TJX47", "0001157523-14-003515", 2, 2015, "2014-08-02", (3, "consolidated comparable store sales increased 3% over last year’s reported 4% increase"),
    (f"$440 million of shares repurchased in the quarter, {Y15}", "During the second quarter, the Company repurchased a total of $440 million of TJX stock", C15),
    eps=(0.75, 0.66, f"excluding {DEBT}; $0.73 reported", ["Excluding a debt extinguishment charge of $.02 per share, adjusted diluted earnings per share were $.75, a 14% increase over the prior year."]),
    margin_quotes=["excluding the approximately 0.3 percentage point debt extinguishment charge (referred to above), consolidated pretax profit margin was 12.3%"])
prt("TJX48", "0001157523-14-004591", 3, 2015, "2014-11-01", (2, "consolidated comparable store sales increased 2% over last year’s 5% increase"),
    (f"$448 million of shares repurchased in the quarter, {Y15}", "During the third quarter, the Company repurchased a total of $448 million of TJX stock", C15),
    eps=(0.85, 0.75, "the year-ago quarter without a tax benefit; $0.86 reported", ["Excluding this benefit, diluted earnings per share increased 13% on an adjusted basis over last year’s adjusted $.75 per share."]))
prt("TJX49", "0001157523-15-000697", 4, 2015, "2015-01-31", (4, "Consolidated comparable store sales increased 4% over last year’s 3% increase."),
    ("$1.7 billion of shares repurchased in fiscal 2015, approximately $1.8 to $1.9 billion planned in fiscal 2016", "In Fiscal 2015, the Company spent a total of $1.7 billion to repurchase TJX stock",
     "its plan to repurchase approximately $1.8 to $1.9 billion of TJX stock during the fiscal year ending January 30, 2016"),
    year={"n": "3,395", "quote": "to end the year with 3,395 stores", "comps": 2, "eps": 3.16, "what": DEBT, "line": "the loss on early extinguishment of debt",
          "eps_quotes": ["Excluding a second quarter debt extinguishment charge of $.01 per share, adjusted diluted earnings per share were $3.16", "Consolidated comparable store sales increased 2% over last year’s 3% increase.",
                         "Excluding the approximately 0.1 percentage point debt extinguishment charge (referred to above), adjusted consolidated pretax profit margin was 12.3%"]})
Y16 = "approximately $1.8 to $1.9 billion expected in fiscal 2016"
C16 = "to expect to repurchase approximately $1.8 to $1.9 billion of TJX stock in Fiscal 2016"
prt("TJX51", "0001157523-15-001835", 1, 2016, "2015-05-02", (5, "consolidated comparable store sales increased 5%"),
    (f"$415 million of shares repurchased in the quarter, {Y16}", "During the first quarter, the Company repurchased a total of $415 million of TJX stock", C16))
prt("TJX52", "0001157523-15-002942", 2, 2016, "2015-08-01", (6, "consolidated comparable store sales increased 6% over last year’s 3% increase"),
    (f"$440 million of shares repurchased in the quarter, {Y16}", "During the second quarter, the Company repurchased a total of $440 million of TJX stock", C16),
    eps=(0.80, 0.75, f"the year-ago quarter without {DEBT}; $0.73 reported", ["a 7% increase over the prior year’s adjusted $.75, which excluded a $.02 per share debt extinguishment charge from reported earnings per share of $.73"]),
    margin_quotes=["the prior year’s adjusted 12.3% margin, which excluded an approximately 0.3 percentage point debt extinguishment charge (referred to above) from the reported margin of 12.0%"])
prt("TJX53", "0001157523-15-003867", 3, 2016, "2015-10-31", (5, "consolidated comparable store sales increased 5% over last year’s 2% increase"),
    (f"$459 million of shares repurchased in the quarter, {Y16}", "During the third quarter, the Company repurchased a total of $459 million of TJX stock", C16))
prt("TJX54", "0001157523-16-004715", 4, 2016, "2016-01-30", (6, "consolidated comparable store sales increased 6% over last year’s 4% increase"),
    ("$1.8 billion of shares repurchased in fiscal 2016, approximately $1.5 to $2.0 billion planned in fiscal 2017", "In Fiscal 2016, the Company spent a total of $1.8 billion to repurchase TJX stock",
     "its plan to repurchase approximately $1.5 to $2.0 billion of TJX stock during the fiscal year ending January 28, 2017"),
    year={"n": "3,614", "quote": "to a total of 3,614 stores", "comps": 5, "eps": 3.33, "what": None,
          "eps_quotes": ["Diluted earnings per share were $3.33, a 5% increase over the prior year’s adjusted $3.16", "Consolidated comparable store sales increased 5% over last year’s 2% increase."]})
Y17 = "approximately $1.5 to $2.0 billion expected in fiscal 2017"
C17 = "to expect to repurchase approximately $1.5 to $2.0 billion of TJX stock in Fiscal 2017"
prt("TJX56", "0001157523-16-005636", 1, 2017, "2016-04-30", (7, "consolidated comparable store sales increased 7% over last year’s 5% increase"),
    (f"$375 million of shares repurchased in the quarter, {Y17}", "During the first quarter, the Company repurchased a total of $375 million of TJX stock", C17))
prt("TJX57", "0001157523-16-006533", 2, 2017, "2016-07-30", (4, "consolidated comparable store sales increased 4% over last year’s 6% increase"),
    (f"$400 million of shares repurchased in the quarter, {Y17}", "During the second quarter, the Company repurchased a total of $400 million of TJX stock", C17))
prt("TJX58", "0001157523-16-007376", 3, 2017, "2016-10-29", (5, "Consolidated comparable store sales increased a strong 5% over last year’s 5% increase."),
    (f"$400 million of shares repurchased in the quarter, {Y17}", "repurchased a total of $400 million of TJX stock", C17),
    eps=(0.91, 0.86, f"excluding {BOTH}; $0.83 reported", ["which combined reduced earnings per share by $.08, adjusted diluted earnings per share were $.91"]),
    margin_quotes=["Excluding these charges, adjusted pretax profit margin was 11.7%, a 0.4 percentage point decrease compared with the prior year."])
prt("TJX59", "0001157523-17-000570", 4, 2017, "2017-01-28", (3, "Consolidated comparable store sales for the fourth quarter increased 3%, over last year’s 6% increase."),
    ("$1.7 billion of shares repurchased in fiscal 2017, approximately $1.3 to $1.8 billion planned in fiscal 2018", "In Fiscal 2017, the Company spent a total of $1.7 billion to repurchase TJX stock",
     "its plan to repurchase approximately $1.3 to $1.8 billion of TJX stock during the fiscal year ending February 3, 2018"),
    year={"n": "3,812", "quote": "TJX | 3,614 | 3,812 | 102.6 | 106.9", "comps": 5, "eps": 3.53, "what": BOTH, "line": "the loss on early extinguishment of debt and the pension settlement charge",
          "eps_quotes": ["which combined reduced earnings per share by $.07 per share, adjusted earnings per share were $3.53, a 6% increase over the prior year’s $3.33", "Consolidated comparable store sales increased a strong 5%, over last year’s 5% increase.",
                         "Excluding these charges, adjusted consolidated pretax profit margin was 11.5%, a 0.3 percentage point decrease compared with the prior year’s 11.8%."]})
prt("TJX61", "0001157523-17-001577", 1, 2018, "2017-04-29", (1, "consolidated comparable store sales increased 1% over last year’s 7% increase"),
    ("$350 million of shares repurchased in the quarter, approximately $1.3 to $1.8 billion expected in fiscal 2018", "During the first quarter, the Company repurchased a total of $350 million of TJX stock",
     "to expect to repurchase approximately $1.3 to $1.8 billion of TJX stock in Fiscal 2018"),
    eps=(0.82, 0.76, "including a benefit from a change in the accounting for share-based compensation, for which the company gives no figure without it",
         ["primarily due to a benefit from an accounting change in share-based compensation as well as a benefit from foreign currency, which were both higher than expected"]))
Y18 = "approximately $1.5 to $1.8 billion expected in fiscal 2018"
C18 = "to repurchase approximately $1.5 to $1.8 billion of TJX stock in Fiscal 2018"
prt("TJX62", "0001157523-17-002371", 2, 2018, "2017-07-29", (3, "consolidated comparable store sales increased 3% over last year’s 4% increase"),
    (f"$550 million of shares repurchased in the quarter, {Y18}", "During the second quarter, the Company repurchased a total of $550 million of TJX stock", C18))
prt("TJX63", "0001157523-17-003098", 3, 2018, "2017-10-28", (0, "consolidated comparable store sales were flat compared to last year’s 5% increase", "without 37 stores hit by hurricanes"),
    (f"$350 million of shares repurchased in the quarter, {Y18}", "During the third quarter, the Company repurchased a total of $350 million of TJX stock", C18),
    eps=(1.00, 0.91, f"the year-ago quarter without {BOTH}; $0.83 reported", ["a 10% increase over the prior year’s adjusted EPS of $.91, which excludes the combined $.08 impact of last year’s debt extinguishment charge and pension settlement charge"]),
    margin_quotes=["the prior year’s adjusted 11.7% margin, which excluded a debt extinguishment charge and pension settlement charge"],
    extra=["FY2018 comparable store sales exclude 37 stores (primarily in Puerto Rico) that were significantly impacted by hurricanes during the quarter."])
PRS = {p["source"]: p for p in PR}
# the release rounds the third quarter's dividend to two decimals; the first two quarters' releases print the rate itself
assert PRS["TJX61"]["dividend_q"] == PRS["TJX62"]["dividend_q"] == 0.3125 and PRS["TJX63"]["dividend_q"] == 0.31
PRS["TJX63"]["dividend_q"] = 0.3125

# ── history vintages: the FY2014 to FY2017 10-Ks. Each year from the latest 10-K public at the vintage that reports it ──
K, P = {}, {}
for y, sid, acc, sup in ((2014, "TJX45", "0001193125-14-125980", "history vintage fiscal 2014 (2010-2014; 2012 as adjusted); the 'why'; competition over the internet; the dividend"),
                         (2015, "TJX50", "0001193125-15-114276", "history vintage fiscal 2015 (2011-2015); the 'why'; competition over the internet; the dividend"),
                         (2016, "TJX55", "0001193125-16-521424", "history vintage fiscal 2016 (2012-2016); the 'why'; competition through e-commerce; the dividend"),
                         (2017, "TJX60", "0001193125-17-099642", "history vintage fiscal 2017 (2013-2017); the 'why'; competition through e-commerce; the dividend")):
    K[y] = src(sid, acc, f"{NAME} FY{y} 10-K", sup)
    P[y] = path(acc, "10-K__*.rows.txt")
    for w in ("Amazon", "streaming", "Streaming", "online retailers"):          # the theme readings (retro/README.md, "TJX 2014-2017")
        assert w not in text(P[y])[0], (y, w)
note(P[2014], "Diluted earnings per share | 1.93 | 0.06 | (4) | 1.99")
note(P[2014], "This year’s earnings were favorably impacted by $0.11 per share from tax benefits in the third quarter")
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
AJW = "the closing of the A.J. Wright chain and the conversion of its stores"
ADJ = {"2008": ("$1.93", "$1.68", "in 2008 the computer intrusion provision"), "2009": ("$2.01", "$2.08", "in 2009 that provision's reduction and tax-related adjustments"),
       "2011": ("$1.75", "$1.65", f"in 2011 {AJW} and the computer intrusion provision's reduction"), "2012": ("$1.99", "$1.93", f"in 2012 {AJW}"),
       "2014": ("$2.83", "$2.94", "in 2014 a tax benefit"), "2015": ("$3.16", "$3.15", "in 2015 a loss on early extinguishment of debt"),
       "2017": ("$3.53", "$3.46", "in 2017 a debt extinguishment charge and a pension settlement charge")}
join = lambda x: " and ".join(filter(None, (", ".join(x[:-1]), x[-1])))


def vint(last, whyq, capital, repo, comps, ends):
    p, sid, day = P[last], K[last], SOURCES[K[last]]["published"]
    y, fl, k10, prev = str(last), f"FY{last % 100:02d}", f"FY{last} 10-K", V[-1]
    a0 = next(i for i, x in enumerate(text(p)[1]) if (c := re.match(r"\s*Net sales[\s|]", x)) and (v := cells(x[c.end():])) and len(v) == 3 and min(v) > 1e6)
    q = {"rev": near(p, a0, "Net sales"), "cogs": near(p, a0, "Cost of sales, including buying and occupancy costs"), "sga": near(p, a0, "Selling, general and administrative expenses"),
         "int": near(p, a0, "Interest expense, net"), "ebt": near(p, a0, EBT), "tax": near(p, a0, "Provision for income taxes")}
    stmt = text(p)[1][a0:a0 + 12]
    for k, lab in ONE.items():
        q[k] = near(p, a0, lab) if any(re.match(lab + r"\s*\|", x) for x in stmt) else [0.0] * 3
    q["one"] = [a + b for a, b in zip(q["debt"], q["pension"])]
    for k in range(3):
        assert abs(q["rev"][k] - q["cogs"][k] - q["sga"][k] - q["int"][k] - q["one"][k] - q["ebt"][k]) < 1.5, (last, k)
    rev5 = [v * 1000 for v in row(p, "Net sales", 5)]                                 # the selected data are in millions
    ep5 = row(p, r"Diluted earnings per share from continuing operations(\(1\))?", 5)
    sh5 = row(p, r"Weighted average common shares for diluted earnings per share calculation \(in thousands\)(\(1\))?", 5)
    ys = [str(k) for k in range(last - 9, last + 1)]
    g5, r5, s5 = dict(zip(FIVE(last), ep5)), dict(zip(FIVE(last), rev5)), dict(zip(FIVE(last), sh5))
    r5.update(zip((y, str(last - 1), str(last - 2)), q["rev"]))
    # no restatement: each of the five years as the vintage before it had it (all on the shares after the split of 2012)
    for k in FIVE(last)[1:]:
        tol = 0.0011 if int(k) >= last - 2 else 0.51e-3 + 1e-6
        assert abs(round(r5[k] / 1e6, 3) - prev["revenue_usd_b"][k]) < tol and g5[k] == prev["eps_gaap"][k] and abs(s5[k] / 1000 - prev["diluted_shares_m"][k]) < 0.0011, (last, k, r5[k], g5[k], s5[k])
    take = lambda key, new: {k: new[k] if k in new else prev[key][k] for k in ys}
    gaap, revs, shs = take("eps_gaap", g5), take("revenue_usd_b", {k: round(v / 1e6, 3) for k, v in r5.items()}), take("diluted_shares_m", {k: round(v / 1000, 3) for k, v in s5.items()})
    srcs, shp = take("eps_sources", {k: sid for k in g5}), take("shares_published", {k: day for k in g5})
    nrm, epp = take("eps_normalized", g5), take("eps_published", {k: day for k in g5})
    # the company's figures without the one-offs: from the Q4 release, or the filing the vintage before took them from
    q4 = PRSY[last]
    given = {k: (prev["eps_normalized"][k], prev["eps_sources"][k], prev["eps_published"][k]) for k in ADJ if k in ys and k != y}
    if last == 2014:
        given["2012"] = (1.99, sid, day)
    if y in ADJ:
        given[y] = (q4["fy_actual"]["eps_normalized"], q4["source"], q4["published"])
    for k, x in given.items():
        nrm[k], srcs[k], epp[k] = x
        # 2008 and 2009 stand in the shares before the split
        assert f"${nrm[k]:.2f}" == ADJ[k][0] and (k in ("2008", "2009") or f"${gaap[k]:.2f}" == ADJ[k][1]), (last, k, nrm[k], gaap[k])
    assert all(nrm[k] == gaap[k] for k in ys if k not in given)
    note(p, "the Saturday nearest to the last day of January of each year")
    for d in ends.values():
        assert f"{dt.date.fromisoformat(d):%B} {int(d[8:])}, {d[:4]}" in text(p)[0], (sid, d)
    v1 = {k: x[0] for k, x in q.items()}
    op = v1["ebt"] + v1["int"] + v1["one"]
    what = " and ".join(w for k, w in (("debt", "the loss on early extinguishment of debt"), ("pension", "the pension settlement charge")) if v1[k])
    cf, cx = row(p, "Net cash provided by operating activities", 3)[0], -row(p, "Property additions", 3)[0]
    lines = text(p)[1]
    i = [k for k, x in enumerate(lines) if re.match(r"Net sales:\s*$", x)][-1]
    grp = []
    for x in lines[i + 1:i + 10]:
        if x.startswith("Segment profit"):
            break
        m = re.match(r"(Marmaxx|HomeGoods|TJX Canada|TJX Europe|TJX International)[\s|(]", x)
        if m:
            c = cells(re.sub(r"^\(1\)", "", x[m.end() - 1:]))
            note(p, x)
            grp.append((m.group(1), c[0], c[1]))
    assert len(grp) == 4 and abs(sum(z[1] for z in grp) - v1["rev"]) < 1.5 and abs(sum(z[2] for z in grp) - q["rev"][1]) < 1.5, (sid, grp)
    quote(p, comps[1])
    st = row(p, "Total", 5)
    assert f"{st[0]:,.0f}" == q4["fy_actual"]["stores"].split()[0], (last, st)
    dv = row(p, r"Cash dividends declared per share(\(1\))?", 5)[0]
    rt = f"{dv / 4:.2f}" if round(dv / 4, 2) == round(dv / 4, 6) else f"{dv / 4:.3f}"
    note(p, f"declared four quarterly dividends of ${rt} per share for fiscal {last}")
    shsrc = {"TJX34"} if "2008" in ys else set()                                      # fiscal 2008's shares after the split: the FY2012 10-K
    shsrc |= {"TJX40"} if "2009" in ys else set()                                     # fiscal 2009's: the FY2013 10-K
    others = sorted({s for s in srcs.values() if s != sid} | shsrc, key=lambda s: -int(s[3:]))
    base = ["diluted EPS from continuing operations, each year from the latest 10-K that reports it"]
    A_ = [k for k in ADJ if k in ys]
    base.append(f"{join(A_)} are the company's {join([ADJ[k][0] for k in A_])} without one-offs ({join([ADJ[k][1] for k in A_])} reported): " + ", ".join(ADJ[k][2] for k in A_)
                + ("; 2008 and 2009 in the shares before the split" if "2008" in ys else ""))
    fb = [k for k in ("2005", "2006") if k in ys]
    if fb:
        base.append(f"{join(fb)} as reported without Bob's Stores, because the company's adjusted figure{'s' if len(fb) > 1 else ''} for {'them' if len(fb) > 1 else 'it'} include{'' if len(fb) > 1 else 's'} it")
    base.append(join([k for k in ("2009", "2013") if k in ys]) + " had 53 weeks")
    assert all(base)
    r = {"published": day, "sources": [sid] + others, "company": NAME, "exchange": "NYSE", "fy_label": fl,
         "why": "TJX: " + "; ".join(f"'{quote(p, s)}'" for s in whyq) + f" (the {k10}'s own words): an off-price retailer of apparel and home fashions whose demand follows consumer spending by its own account",
         "why_theme_tail": True, "fiscal_year_ends": ends, "eps_gaap": gaap, "eps_normalized": nrm, "eps_sources": srcs, "revenue_usd_b": revs, "diluted_shares_m": shs, "normalization": "; ".join(base), "pe_window_start": None,
         "margin_signal_name": "Operating margin change", "prev_fy_op_margin": round(op / v1["rev"] * 100, 2),
         "prev_fy_op_margin_note": f"{fl} pre-tax income plus net interest{', without ' + what + ',' if what else ''} {usdm(op)} / net sales {usdm(v1['rev'])} ({k10})",
         "prev_fy_gross_margin": round((v1["rev"] - v1["cogs"]) / v1["rev"] * 100, 2), "prev_fy_sales_growth": pct1(q["rev"][1], v1["rev"]), "prev_fy_comps": comps[0], "prev_fy_stores": f"{st[0]:,.0f} stores",
         "tax_rate": round(v1["tax"] / v1["ebt"], 4), "tax_note": f"{fl} effective rate: provision {usdm(v1['tax'])} / pre-tax income {usdm(v1['ebt'])} ({k10})",
         "net_interest_b": round(v1["int"] / 1e6, 3), "net_interest_note": f"{fl} net interest ({k10})", "fcf_b": round((cf - cx) / 1e6, 3), "fcf_label": fl,
         "fcf_note": f"net cash provided by operating activities {usdm(cf)} less property additions {usdm(cx)}", "cash_return_text": capital, "capital_quote": quote(p, repo),
         "business_line": "off-price apparel and home fashions stores", "groups": [[n, round(a / 1e6, 3), pct1(b, a)] for n, a, b in grp], "groups_basis": f"{fl} divisions ({k10})",
         "dividend_annual": round(dv, 3), "dividend_note": f"${dv:.2f} a year: ${rt} declared each quarter of {fl} ({k10})", "eps_published": epp, "shares_published": shp}
    V.append(r)
    return r

PRSY = {p["fy"]: p for p in PR if "fy_actual" in p}
W0 = "the leading off-price apparel and home fashions retailer in the United States and worldwide."
W1 = "The retail apparel and home fashion business is highly competitive."
W3 = "These conditions and factors could adversely affect discretionary consumer spending"
WHY = [W0, W1, W3]
vint(2014, WHY, "$1.5 billion of shares repurchased in fiscal 2014", "During fiscal 2014, we repurchased 27.0 million shares of our common stock for $1.5 billion.",
     (3, "Same store sales, on a 52-week basis, increased 3% in fiscal 2014 over an increase of 7% in fiscal 2013 and an increase of 4% in fiscal 2012."), {"2012": "2012-01-28", "2013": "2013-02-02", "2014": "2014-02-01"})
vint(2015, WHY, "$1.7 billion of shares repurchased in fiscal 2015", "During fiscal 2015, we repurchased 27.7 million shares of our common stock for $1.7 billion.",
     (2, "Same store sales increased 2% in fiscal 2015 over an increase of 3% in fiscal 2014 and an increase of 7% in fiscal 2013."), {"2013": "2013-02-02", "2014": "2014-02-01", "2015": "2015-01-31"})
vint(2016, WHY, "$1.8 billion of shares repurchased in fiscal 2016", "During fiscal 2016, we repurchased 26.5 million shares of our common stock for $1.8 billion.",
     (5, "Same store sales increased 5% in fiscal 2016 over an increase of 2% in fiscal 2015 and an increase of 3% in fiscal 2014."), {"2014": "2014-02-01", "2015": "2015-01-31", "2016": "2016-01-30"})
vint(2017, WHY, "$1.7 billion of shares repurchased in fiscal 2017", "During fiscal 2017, we repurchased 22.3 million shares of our common stock for $1.7 billion.",
     (5, "Same store sales increased 5% in fiscal 2017 over an increase of 5% in fiscal 2016 and an increase of 2% in fiscal 2015."), {"2015": "2015-01-31", "2016": "2016-01-30", "2017": "2017-01-28"})
V = V[1:]

# ── ECOMMERCE: each 10-K's risk factor on competition, and its own words on its online sales (the WMT and TGT encoding) ──
EVENTS = []
NET = "We compete with local, regional, national and international retailers that sell apparel, home fashions and other merchandise we sell, including in stores, through catalogues or other media or over the Internet."
for y, rq, rs, off_q, off_s in (
        (2014, NET, "rivals sell 'in stores, through catalogues or other media or over the Internet'", "We increased our e-commerce presence by launching our new e-commerce website", "a new e-commerce website in fiscal 2014"),
        (2015, NET, "rivals sell 'in stores, through catalogues or other media or over the Internet'", "Foreign currency exchange rates and e-commerce sales had an immaterial impact on fiscal 2015 net sales growth.", "an immaterial part of fiscal 2015 net sales growth"),
        (2016, NET.replace("through catalogues or other media or over the Internet", "through e-commerce, catalogues or other media"), "rivals sell 'in stores, through e-commerce, catalogues or other media'",
         "Net sales from our e-commerce businesses amount to approximately 1% of total sales", "about 1% of fiscal 2016 net sales"),
        (2017, NET.replace("through catalogues or other media or over the Internet", "through e-commerce, catalogues or other media or channels"), "rivals sell 'in stores, through e-commerce, catalogues or other media or channels'",
         "Net sales from our e-commerce businesses amount to approximately 1% of total sales", "about 1% of fiscal 2017 net sales")):
    EVENTS.append({"id": K[y], "published": SOURCES[K[y]]["published"], "theme": "ECOMMERCE", "kind": "ecommerce_company_acknowledged", "doc": f"FY{y} 10-K", "risk_quote": quote(P[y], rq),
                   "risk_short": rs, "offering": f"it sells online itself: '{quote(P[y], off_q).rstrip('.')}'", "offering_short": off_s})

# ── guides: one per release. The year's EPS as a range, without one-offs where the release gives the range that way ──
GUIDES = []


def guide(sid, fy, eps, epsq, comp, compq, nq, nqq, note_, extra=(), **kw):
    p = path(ACCS[sid], "EX-99.1__*.rows.txt")
    for q_, v in [(epsq, eps), (nqq, nq)]:         # the range must stand in the quotation
        for z in v:
            assert f"${z:.2f}".replace("$0.", "$.") in q_, (sid, z, q_)
    q0 = PRS[sid]
    nxt = f"Q{q0['q'] % 4 + 1} FY{(q0['fy'] + (q0['q'] == 4)) % 100:02d}"
    GUIDES.append({"fy": fy, "published": SOURCES[sid]["published"], "source": sid, "doc": f"{q0['quarter']} release", "quotes": [quote(p, s) for s in (epsq, compq, nqq, *extra)], "eps_guide": list(eps), "eps_guide_note": note_,
                   "rev_words": f"comparable store sales growth of {comp}", "q_eps_guide": {"quarter": nxt, "range": list(nq)}, **kw})

CS = "consolidated comparable store sales growth"
RG = "diluted earnings per share to be in the range of"
guide("TJX44", 2015, (3.05, 3.19), f"the Company expects {RG} $3.05 to $3.19 versus $2.94 in Fiscal 2014", "1% to 2%", f"This outlook is based upon estimated {CS} of 1% to 2%.",
      (0.65, 0.66), f"For the first quarter of Fiscal 2015, the Company expects {RG} $.65 to $.66", "52 weeks")
guide("TJX46", 2015, (3.05, 3.17), f"the Company now expects {RG} $3.05 to $3.17 versus $2.94 in Fiscal 2014", "1% to 2%", f"This outlook continues to be based upon estimated {CS} of 1% to 2%.",
      (0.70, 0.74), f"For the second quarter of Fiscal 2015, the Company expects {RG} $.70 to $.74", "narrowed")
XD = f"excluding {DEBT}"
guide("TJX47", 2015, (3.10, 3.18), "excluding the second quarter debt extinguishment charge (referred to above) of an estimated $.02 per share, this guidance would be $3.10 to $3.18", "1% to 2%", f"this outlook is based upon estimated {CS} of 1% to 2%",
      (0.81, 0.85), f"For the third quarter of Fiscal 2015, the Company expects {RG} $.81 to $.85", f"raised, {XD}; $3.08-3.16 with it", [f"the Company expects {RG} $3.08 to $3.16 versus $2.94 in Fiscal 2014"])
guide("TJX48", 2015, (3.09, 3.13), "excluding the second quarter debt extinguishment charge (referred to above) of an estimated $.02 per share, this guidance would be $3.09 to $3.13", "1% to 2%", f"this outlook continues to be based upon estimated {CS} of 1% to 2%",
      (0.86, 0.90), "the Company is updating its diluted earnings per share guidance to be in the range of $.86 to $.90", f"{XD}; $3.07-3.11 with it", [f"the Company now expects {RG} $3.07 to $3.11 versus $2.94 in Fiscal 2014"])
guide("TJX49", 2016, (3.17, 3.25), f"the Company expects {RG} $3.17 to $3.25 versus $3.15 in Fiscal 2015", "1% to 2%", f"This EPS outlook is based upon estimated {CS} of 1% to 2%",
      (0.64, 0.66), f"For the first quarter of Fiscal 2016, the Company expects {RG} $.64 to $.66", "after currency, wage and pension costs the company sizes")
guide("TJX51", 2016, (3.21, 3.27), f"the Company now expects {RG} $3.21 to $3.27 versus $3.15 in Fiscal 2015", "2% to 3%", f"This EPS outlook is now based upon a raised estimate of {CS} of 2% to 3%.",
      (0.72, 0.74), f"For the second quarter of Fiscal 2016, the Company expects {RG} $.72 to $.74", "raised")
guide("TJX52", 2016, (3.24, 3.28), f"the Company now expects {RG} $3.24 to $3.28 versus $3.15 in Fiscal 2015", "3% to 4%", f"This EPS outlook is now based upon a raised estimate of {CS} of 3% to 4%.",
      (0.80, 0.82), f"For the third quarter of Fiscal 2016, the Company expects {RG} $.80 to $.82", "raised")
guide("TJX53", 2016, (3.26, 3.28), f"the Company continues to expect {RG} $3.26 to $3.28 versus $3.15 in Fiscal 2015", "4% to 5%", f"This EPS outlook is now based upon a raised estimate of {CS} of 4% to 5%.",
      (0.91, 0.93), f"For the fourth quarter of Fiscal 2016, the Company expects {RG} $.91 to $.93", "after $0.02-0.03 for an acquisition in Australia",
      ["This guidance also now reflects a $.02 to $.03 negative impact to EPS from the acquisition of Trade Secret, which was not contemplated in the Company’s prior guidance."])
guide("TJX54", 2017, (3.29, 3.38), f"the Company expects {RG} $3.29 to $3.38", "1% to 2%", f"This EPS outlook is based upon estimated {CS} of 1% to 2%.",
      (0.68, 0.70), f"For the first quarter of Fiscal 2017, the Company expects {RG} $.68 to $.70", "after currency and wage costs the company sizes")
guide("TJX56", 2017, (3.35, 3.42), f"the Company now expects {RG} $3.35 to $3.42", "2% to 3%", f"This EPS outlook is now based upon a raised estimate of {CS} of 2% to 3%.",
      (0.77, 0.79), f"For the second quarter of Fiscal 2017, the Company expects {RG} $.77 to $.79", "raised")
guide("TJX57", 2017, (3.39, 3.43), f"the Company now expects {RG} $3.39 to $3.43", "3% to 4%", f"This EPS outlook is now based upon a raised estimate of {CS} of 3% to 4%.",
      (0.83, 0.85), f"For the third quarter of Fiscal 2017, the Company expects {RG} $.83 to $.85", "raised, before a pension payout offer that could cost $0.03-0.05",
      ["could negatively impact Fiscal 2017 earnings per share by approximately $.03 to $.05", "The potential impact of this pension payout offer is not included in the Company’s third quarter or Fiscal 2017 outlook below."])
guide("TJX58", 2017, (3.46, 3.48), "The Company now estimates Fiscal 2017 GAAP diluted earnings per share of $3.39 to $3.41 and adjusted earnings per share of $3.46 to $3.48", "4%", f"The EPS outlook is based upon estimated {CS} of 4%.",
      (0.96, 0.98), f"For the fourth quarter of Fiscal 2017, the Company expects {RG} $.96 to $.98", f"excluding {BOTH}; $3.39-3.41 with them",
      ["The adjusted EPS range excludes the impact of the third quarter debt extinguishment and pension settlement charges (described above)."])
W53 = "including about $0.11 from the 53rd week"
WQ = "The Company’s full-year guidance includes an expected benefit of approximately $.11 per share from the 53rd week in the Company’s Fiscal 2018 calendar."
guide("TJX59", 2018, (3.80, 3.89), f"the Company expects {RG} $3.80 to $3.89", "1% to 2%", f"This EPS outlook is based upon estimated {CS} of 1% to 2%.",
      (0.76, 0.78), f"For the first quarter of Fiscal 2018, the Company expects {RG} $.76 to $.78", W53, [WQ])
guide("TJX61", 2018, (3.82, 3.89), "the Company now expects diluted earnings per share in the range of $3.82 to $3.89", "1% to 2%", f"This EPS outlook is based upon estimated {CS} of 1% to 2%.",
      (0.81, 0.83), f"For the second quarter of Fiscal 2018, the Company expects {RG} $.81 to $.83", f"narrowed, {W53}", [WQ])
guide("TJX62", 2018, (3.89, 3.93), "the Company now expects diluted earnings per share in the range of $3.89 to $3.93", "1% to 2%", f"This EPS outlook is based upon estimated {CS} of 1% to 2%.",
      (0.98, 1.00), f"For the third quarter of Fiscal 2018, the Company expects {RG} $.98 to $1.00", f"raised, {W53}", [WQ])
guide("TJX63", 2018, (3.91, 3.93), "The Company expects diluted earnings per share in the range of $3.91 to $3.93.", "1% to 2%", f"This EPS outlook is based upon estimated {CS} of 1% to 2%.",
      (1.25, 1.27), f"For the fourth quarter of Fiscal 2018, the Company expects {RG} $1.25 to $1.27", f"the high end maintained, {W53}", [WQ])
GUIDES.sort(key=lambda x: x["published"])

# ── dividends: the first release that states the new rate as declared ──
DIV, last_q = [], OLD["dividends"][-1]["quarterly"]
for p in PR:
    if p["dividend_q"] != last_q:
        last_q = p["dividend_q"]
        t = f"{last_q:.2f}" if round(last_q, 2) == last_q else f"{last_q:.4f}".rstrip("0")
        DIV.append({"published": p["published"], "source": p["source"], "quarterly": last_q, "note": f"${last_q * 4:.2f} a year: ${t} declared in the quarter ({p['quarter']} release)"})

# ── Yahoo against the 10-Ks' tables of quarterly high and low prices, fiscal 2013-2017, on the shares after the split of 2012 ──
FYE = {2012: "2012-01-28", 2013: "2013-02-02", 2014: "2014-02-01", 2015: "2015-01-31", 2016: "2016-01-30", 2017: "2017-01-28"}
off_, n_ok = [], 0
for y, p in P.items():
    f = 1.0
    for d, r in _ys.items():
        f *= r if d > SOURCES[K[y]]["published"] else 1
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
F["events"] += EVENTS
assert dump(cut_back(F)) == dump(OLD), "an earlier fact changed"
js = dump(F)
json.dump(CHECK, open(os.path.join(SP, "checklist_tjx_2014.json"), "w"), ensure_ascii=False, indent=1)
if A.check:
    same = open(A.out, encoding="utf-8").read() == js
    print("identical" if same else "DIFFERS")
    sys.exit(0 if same else 1)
with open(A.out, "w", encoding="utf-8") as fh:
    fh.write(js)
for p in PR:
    print(p["quarter"], p["published"], p["release_time"], p["sales_b"], p["sales_pct"], "comp", p["comps_pct"], "gm", p["gross_margin"], p["gross_margin_bp"], "om", p["op_margin"], p["op_margin_bp"],
          "inv", p["inventory_pct"], p["inventory_gap_pp"], "eps", p["eps_q"], p["eps_q_prior"], p["eps_reported"], p["diluted_shares_m"], p["cash_b"], p["dividend_q"], p["volumes"], "|", p.get("margin_note"))
    if "fy_actual" in p:
        print("   ", p["fy_actual"])
for v in V:
    print({k: x for k, x in v.items() if k not in ("why", "eps_sources")})
print(DIV)
