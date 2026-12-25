#!/usr/bin/env python3
"""Extend retro/facts/TJX.json (The TJX Companies, Inc., NYSE: TJX, CIK 109198) with 2018-2021 from the company's own filings.

The committed 2008-2017 sheet is the base: every fact published by 2017-12-31 is taken from the sheet on disk and must hash to OLD_SHA, the
sheet gen_tjx_2014.py writes, so no earlier fact can change. The new facts are only appended, with gen_tjx.py's readers (its helper part is run in
memory): each figure from its own labelled row, every rate computed, every quoted sentence asserted in its own filing word for word and
written to <dir>/checklist_tjx_2018.json. No filing accepted after 2021-12-31 is read. The downloads (keep them outside the repository):

    python3 retro/tools/edgar.py index 109198 <dir>
    python3 retro/tools/edgar.py fetch 109198 <dir> --from 2018-01-01 --to 2021-12-31 --forms 10-K 10-Q 8-K
    python3 retro/tools/edgar.py fetch 109198 <dir> --from 2018-09-01 --to 2018-10-10 --forms "PRE 14A"

    python3 -I retro/generators/tjx/gen_tjx_2018.py --filings <dir> [--out retro/facts/TJX.json] [--check]
    python3 -I retro/tools/verbatim.py <dir>/checklist_tjx_2018.json
"""
import copy
import datetime as dt
import hashlib
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
OLD_SHA = "c5ca8b14e136466bd60e5a1edc2e51844e8c9007a39f18042f74f693c9a298d9"
START, END = "2018-01-01", "2021-12-31"
with open(os.path.join(HERE, "gen_tjx.py"), encoding="utf-8") as _fh:
    _head = _fh.read().split("# ── the annual reports: fiscal 1998 (filed 1998)")[0]
g = {"__file__": os.path.join(HERE, "gen_tjx.py"), "__name__": "gen_tjx", "__doc__": __doc__}
exec(compile(_head, g["__file__"], "exec"), g)
g["CUT"] = END                                   # pub() refuses a filing that counts from a later day
A, SP, path, text, note, quote, num, cells, row, src, SOURCES, CHECK, LAST, PX, chart, off, pct1, usdm, NAME = (g[k] for k in (
    "A", "SP", "path", "text", "note", "quote", "num", "cells", "row", "src", "SOURCES", "CHECK", "LAST", "PX", "chart", "off", "pct1", "usdm", "NAME"))
dump = lambda o: json.dumps(o, ensure_ascii=False, indent=1) + "\n"
DOC = " 2018-2021 (gen_tjx_2018.py) only appends."
with open(os.path.join(os.path.dirname(os.path.dirname(HERE)), "facts", "TJX.json"), encoding="utf-8") as fh:
    F = json.load(fh)


def cut_back(f):
    """the sheet as it stood before this range: every fact published by 2017-12-31"""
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
assert hashlib.sha256(dump(OLD).encode()).hexdigest() == OLD_SHA, "the 2008-2017 facts differ from the committed 2008-2017 sheet"
F = copy.deepcopy(OLD)

_ys = {dt.datetime.fromtimestamp(v["date"] + off, dt.timezone.utc).date().isoformat(): v["numerator"] / v["denominator"] for v in chart["events"]["splits"].values()}

# ── the two-for-one split of November 2018: the first filing that names it is the preliminary proxy statement for the special meeting ──
SPLIT_ACC, SPLIT_DAY = "0001193125-18-275205", "2018-11-07"
src("TJX68", SPLIT_ACC, f"{NAME} preliminary proxy statement (PRE 14A)", "the plan for a two-for-one stock split")
_p = path(SPLIT_ACC, "PRE 14A__*.rows.txt")
SPLITS = [{"published": SOURCES["TJX68"]["published"], "source": "TJX68", "effective": SPLIT_DAY, "ratio": 2, "label": "two-for-one",
           "note": f"a stock dividend planned for November 6, 2018, subject to a vote; first trading day on the new basis {SPLIT_DAY} (Yahoo's split date)",
           "quote": quote(_p, "The Board of Directors approved a 2-for-1 stock split by means of a stock dividend contingent upon approval by shareholders of the Amendment.")}]
note(_p, "The new shares would be payable on [November 6, 2018] to each holder of record at the close of business on [October 30, 2018].")
assert _ys[SPLIT_DAY] == 2 and [d for d in _ys if START <= d <= END] == [SPLIT_DAY]
SPL = lambda day: 2 if day < SPLIT_DAY else 1                                         # shares after the split for each share of the filing's day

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

EBT = r"(?:Income before provision for income taxes|Income before income taxes|Income \(loss\) before income taxes|\(Loss\) income before income taxes)"
TAXL = r"(?:Provision for income taxes|Benefit \(provision\) for income taxes|\(Provision\)(?: benefit)? for income taxes)"
INT = r"Interest (?:expense|\(income\) expense|expense \(income\)), net"
DIL = r"Diluted (?:earnings|\(loss\) earnings|earnings \(loss\)) per share"


def taxes(p, G):
    """the provision as a positive figure: from the first quarter of fiscal 2021 the statements print it as a negative one"""
    if G["tax"][0] and re.search(r"\n\s*(?:Benefit \(provision\)|\(Provision\)(?: benefit)?) for income taxes", "\n".join(text(p)[1])):
        G["tax"] = [-x + 0.0 for x in G["tax"]]

ONE = {"debt": "Loss on early extinguishment of debt", "pension": "Pension settlement charge",           # one-off charges with a line of their own
       "imp": r"Impairment of goodwill and other long[- ]lived assets(?:, related to Sierra(?: Trading Post \(“STP”\))?)?"}
WHAT = {"debt": "loss on early extinguishment of debt", "pension": "pension settlement charge", "imp": "goodwill impairment"}


def prt(sid, acc, q, fy, end, comps, capital, eps=None, margin_quotes=(), year=None, extra=()):
    """comps: (figure, the release's words, a note). eps: (this quarter's, the year-ago quarter's company EPS without the one-offs, note, quotes).
    margin_quotes: the release's own margin without the one-offs, for the quarters that set one apart. year: the full year of a Q4 release."""
    p = path(acc, "EX-99.1__*.rows.txt")
    f2, quarter = f"{fy % 100:02d}", f"Q{q} FY{fy % 100:02d}"
    src(sid, acc, f"{NAME} {quarter} results (8-K exhibit 99.1)", f"{quarter}: net sales, cost of sales, pre-tax income, comparable store sales, divisional sales, inventories, diluted EPS, the outlook" + (", the full year" if q == 4 else ""))
    ACCS[sid] = acc
    day, when = SOURCES[sid]["published"], SOURCES[sid]["filed"]
    k0 = len(LAST)
    n = (2,) if q == 1 else (3,) if fy == 2022 else (4,)     # the first quarter has no year to date; fiscal 2022 adds the quarter of fiscal 2020
    G = {"rev": lead(p, "Net sales", n), "cogs": lead(p, "Cost of sales, including buying and occupancy costs", n), "sga": lead(p, "Selling, general and administrative expenses", n),
         "int": lead(p, INT, n), "ebt": lead(p, EBT, n), "tax": lead(p, TAXL, n)}
    taxes(p, G)
    assert len({len(v) for v in G.values()}) == 1, quarter
    lines = text(p)[1]
    assert "Computer Intrusion" not in text(p)[0], quarter
    i = next(k for k, x in enumerate(lines) if re.match(r"Net sales \|", x) and len(cells(x[9:]) or []) == len(G["rev"]))
    stmt = lines[i:i + 10]                     # the quarter's own statement: a nine-month one may follow it
    for k, lab in ONE.items():                 # a line exists in the statement or it does not: nothing is assumed
        G[k] = lead(p, lab, (len(G["rev"]),)) if any(re.match(lab + r"\s*\|", x) for x in stmt) else [0.0] * len(G["rev"])
    G["one"] = [sum(z) for z in zip(*(G[k] for k in ONE))]
    G["eps"] = lead(p, DIL, n)
    G["sh"] = lead(p, r"Weighted average common shares [–-] diluted", n)
    for k in range(len(G["rev"])):
        assert abs(G["rev"][k] - G["cogs"][k] - G["sga"][k] - G["int"][k] - G["one"][k] - G["ebt"][k]) < 1.5, (quarter, k)
    nb = (3,) if fy == 2022 and q > 1 else (2,)
    iv, ca, dv = lead(p, "Merchandise inventories", nb), lead(p, "Cash and cash equivalents", nb), lead(p, "Cash dividends declared per share", n)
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
         "comps_note": (f"comparable store sales {comps[0]:+d}% (constant currency" + (f", {comps[2]}" if len(comps) > 2 else "") + ")" if comps[0] is not None
                        else f"comparable store sales not reported ({comps[2]})"),
         "volumes": ", ".join(vol), "eps_q": e[0], "eps_q_prior": e[1], "eps_reported": G["eps"][:2], "diluted_shares_m": raw["diluted_shares_m"],
         "cash_b": round(ca[0] / 1000, 3), "dividend_q": dv[0], "cash_return_text": capital[0], "next_print": NEXT[q].format(f=f2, g=f"{(fy + 1) % 100:02d}")}
    if comps[0] is not None:
        quote(p, "omparable store sales outside the U.S. calculated on a constant currency basis")
    if raw.get("one_offs_k"):
        assert margin_quotes, quarter
        what = " and ".join(w for k, w in WHAT.items() if any(G[k][:2]))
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
                          "normalization_note": (f"{fl} is the company's ${year['eps'] or 0:.2f} excluding {year['what']} (${Y['eps']:.2f} reported), from the {quarter} release" if year["eps"] != Y["eps"] else
                                                 f"{fl} is ${Y['eps']:.2f} as reported, from the {quarter} release") + (f"; {year['note']}" if year.get("note") else ""),
                          "op_margin": round(oy / mrev * 100, 2), "op_margin_note": f"{lab} {usdm(oy)} / net sales {usdm(mrev)} ({quarter} release)",
                          "gross_margin": round((mrev - mcogs) / mrev * 100, 2), "sales_growth": pct1(Y0["rev"], Y["rev"]), "comps_pct": year["comps"], "stores": f"{year['n']} stores",
                          "tax_rate": round(Y["tax"] / Y["ebt"], 4), "tax_note": f"{fl} effective rate: provision {usdm(Y['tax'])} / pre-tax income {usdm(Y['ebt'])}", "net_interest_b": round(Y["int"] / 1e6, 3)}
        assert bool(Y["one"]) == bool(year.get("line")), quarter
        if year.get("excluded"):                                  # a distorted year with no published figure without the one-off (method r2)
            assert year["eps"] is None
            d["fy_actual"].update(eps_normalized=None, excluded_note=year["excluded"], normalization_note=f"{fl} is excluded: {year['excluded']} ({quarter} release)")
        # the release restates no figure of the year before (but for the split)
        prev = next((x["fy_actual"] for x in PR if x.get("fy_actual") and x["fy"] == fy - 1), None) or {"revenue_usd_b": OLD["history_vintages"][-1]["revenue_usd_b"][str(fy - 1)],
                                                                                                          "eps_reported": OLD["history_vintages"][-1]["eps_gaap"][str(fy - 1)]}
        k = 2 if fy == 2019 else 1                                # fiscal 2018's release is the last before the split
        assert round(Y0["rev"] / 1e6, 3) == prev["revenue_usd_b"] and abs(Y0["eps"] * k - prev["eps_reported"]) < 0.011 * (k - 1) + 1e-9, (quarter, Y0["rev"], Y0["eps"], prev)
    PR.append(d)

IMP = "goodwill impairment"
prt("TJX64", "0001157523-18-000444", 4, 2018, "2018-02-03", (4, "Q4 consolidated comparable store sales on a 13-week basis increased 4% over last year’s 3% increase", "13 weeks, without 37 stores hit by hurricanes"),
    ("$1.7 billion of shares repurchased in fiscal 2018, approximately $2.5 to $3.0 billion planned in fiscal 2019", "In Fiscal 2018, the Company spent a total of $1.7 billion to repurchase TJX stock",
     "its plan to repurchase approximately $2.5 to $3.0 billion of TJX stock during the fiscal year ending February 2, 2019"),
    eps=(1.37, 1.03, "as reported, 14 weeks against 13; the company's adjusted $1.19 also leaves out the extra week's $0.11, no one-off, and is not used",
         ["Q4 adjusted diluted EPS of $1.19, which excludes a $.17 net benefit due to items related to the 2017 Tax Act (described below), a benefit of approximately $.11 from the extra week in the Company’s Fiscal 2018 fourth quarter, and a $.10 impairment charge related to Sierra Trading Post"]),
    margin_quotes=["which excludes a 0.9 percentage point negative impact from the Sierra Trading Post impairment charge"],
    year={"n": "4,070", "quote": "to a total of 4,070 stores", "comps": 2, "eps": 4.04, "what": None, "line": "the goodwill impairment",
          "note": "the company's adjusted $3.85 leaves out a tax-law benefit and an impairment but also the 53rd week, which is no one-off, so it is not used",
          "eps_quotes": ["FY18 adjusted diluted EPS of $3.85, which excludes the same Q4 items mentioned above", "FY18 consolidated comparable store sales on a 52-week basis increased 2% over last year’s 5% increase"]},
    extra=["Net sales for the 14-week fourth quarter of Fiscal 2018 increased 16% to $11.0 billion."])
Y19 = "approximately $2.5 to $3.0 billion expected in fiscal 2019"
C19 = "to expect to repurchase approximately $2.5 to $3.0 billion of TJX stock in Fiscal 2019"
NOTAX = "as reported; the company's adjusted {} leaves out the lower tax rate too, no one-off, and is not used"
prt("TJX66", "0001157523-18-001165", 1, 2019, "2018-05-05", (3, "Consolidated comparable store sales increased 3% over the comparable period last year ending May 6, 2017."),
    (f"$400 million of shares repurchased in the quarter, {Y19}", "The Company repurchased a total of $400 million of TJX stock", C19),
    eps=(1.13, 0.82, NOTAX.format("$0.96"), ["Adjusted diluted EPS of $.96, which excludes a $.17 benefit due to items related to the 2017 Tax Cuts and Jobs Act (primarily the lower U.S. corporate income tax rate)"]))
prt("TJX67", "0001157523-18-001845", 2, 2019, "2018-08-04", (6, "Consolidated comparable store sales increased 6% over the comparable period last year ending August 5, 2017."),
    (f"$600 million of shares repurchased in the quarter, {Y19}", "The Company repurchased a total of $600 million of TJX stock", C19),
    eps=(1.17, 0.85, NOTAX.format("$0.99"), ["Excluding an $.18 benefit due to items related to the 2017 Tax Cuts and Jobs Act, adjusted diluted earnings per share were $.99."]))
prt("TJX69", "0001157523-18-002465", 3, 2019, "2018-11-03", (7, "Consolidated comparable store sales increased 7% over the comparable period last year ending November 4, 2017."),
    ("$600 million of shares repurchased in the quarter, approximately $2.5 billion expected in fiscal 2019", "The Company repurchased a total of $600 million of TJX stock", "The Company now expects to repurchase approximately $2.5 billion of TJX stock in Fiscal 2019."),
    eps=(0.61, 0.50, "as reported, with a $0.02 pension settlement charge; the company's adjusted $0.54 leaves out the lower tax rate too and is not used",
         ["Excluding a $.09 benefit due to items related to the 2017 Tax Cuts and Jobs Act (“2017 Tax Act”), and a $.02 negative impact from a pension settlement charge (described below), adjusted diluted earnings per share for the third quarter were $.54."]),
    margin_quotes=["Excluding the pension settlement charge (described above), adjusted pretax profit margin was 11.0%"],
    extra=["Completed 2-for-1 common stock split; all per share amounts in this press release reflect the split"])
prt("TJX70", "0001157523-19-000465", 4, 2019, "2019-02-02", (6, "Q4 above-plan consolidated comp store sales increase of 6%, over last year’s 4% increase", "13 weeks"),
    ("$2.5 billion of shares repurchased in fiscal 2019, approximately $1.75 to $2.25 billion planned in fiscal 2020", "In Fiscal 2019, the Company spent a total of $2.5 billion to repurchase TJX stock",
     "its plan to repurchase approximately $1.75 to $2.25 billion of TJX stock during the fiscal year ending February 1, 2020"),
    eps=(0.68, 0.69, "as reported, 13 weeks against 14; the year-ago quarter with a tax-law benefit, an extra week and an impairment", ["versus $.69 in the prior year’s 14-week fourth quarter"]),
    margin_quotes=["Sierra Impairment Charge | - | 0.9% | - | 0.3%"],
    year={"n": "4,306", "quote": "to a total of 4,306 stores", "comps": 6, "eps": 2.45, "what": "a pension settlement charge", "line": "the pension settlement charge",
          "note": "the company's adjusted $2.11 leaves out the lower tax rate too and is not used",
          "eps_quotes": ["over the prior year’s adjusted $2.45, which excluded the pension settlement charge", "Consolidated comparable store sales for Fiscal 2019 increased 6% over a 2% increase last year.",
                         "Adjusted Fiscal 2019 diluted earnings per share increased 9% to $2.11"]},
    extra=["Net sales for the 13-week fourth quarter of Fiscal 2019 increased 2% to $11.1 billion, over the 14-week period last year."])
prt("TJX72", "0001157523-19-001267", 1, 2020, "2019-05-04", (5, "Consolidated comparable store sales increased 5% over last year’s 3% increase."),
    ("$350 million of shares repurchased in the quarter, approximately $1.75 to $2.25 billion expected in fiscal 2020", "The Company repurchased a total of $350 million of TJX stock",
     "The Company continues to expect to repurchase approximately $1.75 to $2.25 billion of TJX stock in Fiscal 2020."))
prt("TJX73", "0001157523-19-001893", 2, 2020, "2019-08-03", (2, "Consolidated comparable store sales increased 2%, over last year’s 6% increase."),
    ("$300 million of shares repurchased in the quarter, approximately $1.75 billion expected in fiscal 2020", "The Company repurchased a total of $300 million of TJX stock", "The Company expects to repurchase approximately $1.75 billion of TJX stock in Fiscal 2020."))
prt("TJX74", "0001157523-19-002284", 3, 2020, "2019-11-02", (4, "Consolidated comparable store sales increased 4%, over last year’s 7% increase."),
    ("$500 million of shares repurchased in the quarter, $1.5 to $1.75 billion expected in fiscal 2020", "The Company repurchased a total of $500 million of TJX stock", "The Company expects to repurchase $1.5 to $1.75 billion of TJX stock in Fiscal 2020."),
    eps=(0.68, 0.63, "the year-ago quarter without a pension settlement charge; $0.61 reported", ["This was an 8% increase versus the prior year’s adjusted $.63, which excluded a $.02 pension settlement charge."]),
    margin_quotes=["the prior year’s adjusted 11.0%, which excluded a negative 0.3 percentage point impact from a pension settlement charge"])
prt("TJX75", "0001157523-20-000267", 4, 2020, "2020-02-01", (6, "Consolidated comparable store sales increased 6% over a 6% increase last year."),
    ("$1.5 billion of shares repurchased in fiscal 2020, approximately $1.75 to $2.25 billion planned in fiscal 2021", "The Company repurchased a total of $1.5 billion of TJX stock, retiring 27.1 million shares",
     "its plan to repurchase approximately $1.75 to $2.25 billion of TJX stock during the fiscal year ending January 30, 2021"),
    year={"n": "4,529", "quote": "to a total of 4,529 stores", "comps": 4, "eps": 2.67, "what": None, "eps_quotes": ["Net income was $3.3 billion, and diluted earnings per share were $2.67", "Consolidated comparable store sales increased 4% over a 6% increase last year."]})
# fiscal 2021 and 2022: the stores were closed for part of the time and the company states no comparable store sales; its open-only measure is words here
prt("TJX79", "0001157523-20-000793", 1, 2021, "2020-05-02",
    (None, "The Company’s first quarter results were negatively impacted by the temporary closure of its stores for approximately half of the quarter due to the COVID-19 pandemic.", "stores closed for about half of the quarter"),
    ("share repurchases suspended", "Suspended its share buyback program."),
    eps=(-0.74, 0.57, "with an inventory write-down of about $500 million, for which the company gives no figure without it", ["the Company wrote down inventory by approximately $500 million as a result of the Company’s store closures due to the COVID-19 pandemic"]))
OPEN = "open-only comparable store sales {}"
prt("TJX80", "0001157523-20-001195", 2, 2021, "2020-08-01",
    (None, "the Company’s definition of comp store sales is not applicable this quarter", "stores closed for nearly a third of the quarter; " + OPEN.format("-3%, on the days open")),
    ("share repurchases suspended", "has suspended its share buyback program"),
    extra=["Overall open-only comp store sales (defined below) were down 3% versus last year.", "the temporary closure of its stores for nearly one third of the quarter due to the impact of the COVID-19 global pandemic"])
prt("TJX81", "0001157523-20-001518", 3, 2021, "2020-10-31",
    (None, "the Company’s historical definition of comp store sales is not applicable this quarter", OPEN.format("-5%, on the days open")),
    ("no shares repurchased in the quarter, a dividend of $0.26 a quarter planned for the fourth quarter", "The Company expects a quarterly dividend on its common stock of $.26 per share to be declared in December 2020 and payable in March 2021."),
    eps=(0.71, 0.68, "including about $0.09 from a lower tax rate", ["The Company’s lower tax rate in the third quarter of Fiscal 2021 resulted in an increase in earnings per share of approximately $.09 compared to the prior year."]),
    extra=["Overall open-only comp store sales (defined below) were down 5% versus last year."])
NOFIG = "its debt extinguishment charge of $0.19 a share is larger than the $0.07 it reported, and the company publishes no figure without the charge"
prt("TJX82", "0001157523-21-000245", 4, 2021, "2021-01-30",
    (None, "the Company’s historical definition of comp store sales is not applicable this quarter and for Fiscal 2021", "stores closed for about 13% of the quarter; " + OPEN.format("-3%, on the days open")),
    ("no shares repurchased in the quarter, a dividend of $0.26 declared", "The Company declared a quarterly dividend in the fourth quarter of Fiscal 2021 at an increased rate of $.26 per share."),
    eps=(0.27, 0.81, "as reported, with a debt extinguishment charge of $0.18; the company gives no figure without it", ["Diluted earnings per share were $.27, which includes a debt extinguishment charge (described below) of $.18 per share."]),
    margin_quotes=["which includes a 2.9 percentage point negative impact due to a debt extinguishment charge (described below) of $312 million"],
    year={"n": "4,572", "quote": "to a total of 4,572 stores", "comps": None, "eps": None, "what": None, "line": "the loss on early extinguishment of debt", "excluded": NOFIG,
          "eps_quotes": ["Diluted earnings per share were $.07, which includes a debt extinguishment charge (described below) of $.19 per share."]},
    extra=["Overall open-only comp store sales (defined below) were down 3% versus last year.", "In total, the Company had stores closed for approximately 13% of the fourth quarter due to the COVID-19 global pandemic (see table below)."])
prt("TJX84", "0001157523-21-000690", 1, 2022, "2021-05-01",
    (None, "the Company’s historical definition of comp store sales is not applicable for the first quarter of Fiscal 2022", "stores closed for about 14% of the quarter; " + OPEN.format("+16% and net sales +9% against the first quarter of fiscal 2020")),
    ("no shares repurchased in the quarter, a dividend of $0.26 declared", "The Company declared a quarterly dividend of $.26 in the first quarter of Fiscal 2022"),
    extra=["Q1 FY22 overall open-only comp store sales increased 16% compared to Q1 FY20", "an increase of 129% compared to Q1 FY21 and an increase of 9% compared to Q1 FY20", "In total, the Company had stores closed for approximately 14% of the first quarter due to the COVID-19 global pandemic (see table below)."])
prt("TJX85", "0001157523-21-001073", 2, 2022, "2021-07-31",
    (None, "the Company’s historical definition of comp store sales is not applicable for the second quarter and first half of Fiscal 2022", "stores closed for about 3% of the quarter; " + OPEN.format("+20% and net sales +23% against the second quarter of fiscal 2020")),
    ("$300 million of shares repurchased in the quarter, approximately $1.25 billion to $1.50 billion expected in fiscal 2022", "The Company repurchased a total of $300 million of TJX stock", "The Company now expects to repurchase approximately $1.25 billion to $1.50 billion of TJX stock in Fiscal 2022"),
    eps=(0.64, -0.18, "as reported, with a debt extinguishment charge of $0.15; the company gives no figure without it", ["Second quarter diluted earnings per share were $.64, which includes a debt extinguishment charge (described below) of $.15 per share"]),
    margin_quotes=["which includes a 2.0 percentage point negative impact due to a debt extinguishment charge (described below) of $242 million"],
    extra=["Overall open-only comp store sales (defined below) increased 20% compared to the second quarter of Fiscal 2020.", "Net sales for the second quarter of Fiscal 2022 increased 23% versus the second quarter of Fiscal 2020.",
           "In total, the Company had stores closed for approximately 3% of the second quarter due to the COVID-19 global pandemic (see table below)."])
prt("TJX86", "0001157523-21-001427", 3, 2022, "2021-10-30",
    (None, "the Company’s historical definition of comp store sales is not applicable for the third quarter and first nine months of Fiscal 2022", OPEN.format("+14% and net sales +20% against the third quarter of fiscal 2020")),
    ("$800 million of shares repurchased in the quarter, approximately $1.75 billion to $2.0 billion expected in fiscal 2022", "The Company repurchased a total of $800 million of TJX stock", "The Company now expects to repurchase approximately $1.75 billion to $2.0 billion of TJX stock in Fiscal 2022"),
    extra=["Overall open-only comp store sales (defined below) increased 14% over a 4% increase in the third quarter of Fiscal 2020.", "Net sales for the third quarter of Fiscal 2022 increased 20% versus the third quarter of Fiscal 2020."])
PRS = {p["source"]: p for p in PR}

# ── history vintages: the FY2018 to FY2021 10-Ks. Each year from the latest 10-K public at the vintage that reports it ──
K, P = {}, {}
for y, sid, acc, sup in ((2018, "TJX65", "0001193125-18-107423", "history vintage fiscal 2018 (2014-2018); the 'why'; competition through e-commerce; the dividend"),
                         (2019, "TJX71", "0001628280-19-003834", "history vintage fiscal 2019 (2015-2019); the 'why'; competition through e-commerce; the dividend"),
                         (2020, "TJX77", "0000109198-20-000004", "history vintage fiscal 2020 (2016-2020); the 'why'; competition through e-commerce; no dividend for the first quarter"),
                         (2021, "TJX83", "0000109198-21-000006", "history vintage fiscal 2021 (2019-2021); the 'why'; competition through e-commerce; the dividend")):
    K[y] = src(sid, acc, f"{NAME} FY{y} 10-K", sup)
    P[y] = path(acc, "10-K__*.rows.txt")
    for w in ("Amazon", "streaming", "Streaming", "electric vehicle", "Electric vehicle", "cryptocurrenc", "bitcoin"):   # the theme readings (retro/README.md, "TJX 2018-2021")
        assert w not in text(P[y])[0], (y, w)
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
# the company's figure without the one-offs, the reported one, each on the shares of its own filing (from 2019 after the split of 2018)
ADJ = {"2009": ("$2.01", "$2.08", "in 2009 the computer intrusion provision's reduction and tax-related adjustments"),
       "2011": ("$1.75", "$1.65", f"in 2011 {AJW} and the computer intrusion provision's reduction"), "2012": ("$1.99", "$1.93", f"in 2012 {AJW}"),
       "2014": ("$2.83", "$2.94", "in 2014 a tax benefit"), "2015": ("$3.16", "$3.15", "in 2015 a loss on early extinguishment of debt"),
       "2017": ("$3.53", "$3.46", "in 2017 a debt extinguishment charge and a pension settlement charge"), "2019": ("$2.45", "$2.43", "in 2019 a pension settlement charge")}
join = lambda x: " and ".join(filter(None, (", ".join(x[:-1]), x[-1])))
dol = lambda x: f"{x:.2f}" if round(x, 2) == round(x, 6) else f"{x:.4f}".rstrip("0")
SHL = r"Weighted average common shares for diluted earnings per share calculation \(in thousands\)( ?\(\d\))?"


def vint(last, whyq, capital, repo, comps, ends, divq):
    p, sid, day = P[last], K[last], SOURCES[K[last]]["published"]
    y, fl, k10, prev = str(last), f"FY{last % 100:02d}", f"FY{last} 10-K", V[-1]
    a0 = next(i for i, x in enumerate(text(p)[1]) if (c := re.match(r"\s*Net sales[\s|]", x)) and (v := cells(x[c.end():])) and len(v) == 3 and min(v) > 1e6)
    q = {"rev": near(p, a0, "Net sales"), "cogs": near(p, a0, "Cost of sales, including buying and occupancy costs"), "sga": near(p, a0, "Selling, general and administrative expenses"),
         "int": near(p, a0, INT), "ebt": near(p, a0, EBT), "tax": near(p, a0, TAXL)}
    if last == 2021:                                                                  # a negative figure from this 10-K on
        q["tax"] = [-x + 0.0 for x in q["tax"]]
    stmt = text(p)[1][a0:a0 + 12]
    for k, lab in ONE.items():
        q[k] = near(p, a0, lab) if any(re.match(lab + r"\s*\|", x) for x in stmt) else [0.0] * 3
    q["one"] = [sum(z) for z in zip(*(q[k] for k in ONE))]
    for k in range(3):
        assert abs(q["rev"][k] - q["cogs"][k] - q["sga"][k] - q["int"][k] - q["one"][k] - q["ebt"][k]) < 1.5, (last, k)
    ys = [str(k) for k in range(last - 9, last + 1)]
    if last < 2021:
        cols = FIVE(last)
        rev5 = [v * 1000 for v in row(p, "Net sales", 5)]                             # the selected data are in millions
        ep5 = row(p, r"Diluted earnings per share( from continuing operations)?(\(\d\))?", 5)
        sh5 = row(p, SHL, 5)
    else:                                                                             # no five-year table: the statements of income's three years
        cols = FIVE(last)[:3]
        assert "Selected Financial Data" not in " ".join(x for x in text(p)[1] if re.search(r"Diluted earnings per share \|", x))
        rev5, ep5, sh5 = q["rev"], near(p, a0, "Diluted earnings per share"), near(p, a0, "Weighted average common shares – diluted")
    g5, r5, s5 = dict(zip(cols, ep5)), dict(zip(cols, rev5)), dict(zip(cols, sh5))
    r5.update(zip((y, str(last - 1), str(last - 2)), q["rev"]))
    # no restatement: each of the years as the vintage before it had it, but for the split between the FY2018 and the FY2019 10-K
    f = 2 if last == 2019 else 1
    for k in cols[1:]:
        tol = 0.0011 if int(k) >= last - 2 else 0.51e-3 + 1e-6
        assert abs(round(r5[k] / 1e6, 3) - prev["revenue_usd_b"][k]) < tol and abs(g5[k] * f - prev["eps_gaap"][k]) < 0.0101 * (f - 1) + 1e-9 and abs(s5[k] / 1000 / f - prev["diluted_shares_m"][k]) < 0.0011, (last, k, r5[k], g5[k], s5[k])
    take = lambda key, new: {k: new[k] if k in new else prev[key][k] for k in ys}
    gaap, revs, shs = take("eps_gaap", g5), take("revenue_usd_b", {k: round(v / 1e6, 3) for k, v in r5.items()}), take("diluted_shares_m", {k: round(v / 1000, 3) for k, v in s5.items()})
    shp = take("shares_published", {k: day for k in g5})
    gp = {k: day if k in g5 else prev.get("eps_gaap_published", prev["shares_published"])[k] for k in ys}   # the share basis of the reported figures
    srcs, nrm, epp = take("eps_sources", {k: sid for k in g5}), take("eps_normalized", g5), take("eps_published", {k: day for k in g5})
    # the company's figures without the one-offs: from the Q4 release, or the filing the vintage before took them from
    q4 = PRSY[last]
    given = {k: (prev["eps_normalized"][k], prev["eps_sources"][k], prev["eps_published"][k]) for k in ADJ if k in ys and k != y}
    if y in ADJ:
        given[y] = (q4["fy_actual"]["eps_normalized"], q4["source"], q4["published"])
    for k, x in given.items():
        nrm[k], srcs[k], epp[k] = x
        r_ = gaap[k] * (2 if x[2] < SPLIT_DAY <= gp[k] else 1)                       # the reported figure on the shares of the adjusted one's filing
        assert f"${nrm[k]:.2f}" == ADJ[k][0] and (k == "2009" or abs(r_ - float(ADJ[k][1][1:])) < 0.0101), (last, k, nrm[k], gaap[k])
    gone = {}
    if q4["fy_actual"].get("excluded_note"):                                          # the distorted year: reported, but out of the EPS history
        gone = {y: q4["fy_actual"]["excluded_note"]}
        assert q["debt"][0] == q4["raw"]["one_offs_k"][0] and gaap[y] == q4["fy_actual"]["eps_reported"]
        for x in (nrm, srcs, epp):
            x.pop(y)
    assert all(nrm[k] == gaap[k] for k in nrm if k not in given)
    note(p, "the Saturday nearest to the last day of January of each year")
    for d in ends.values():
        assert f"{dt.date.fromisoformat(d):%B} {int(d[8:])}, {d[:4]}" in text(p)[0], (sid, d)
    v1 = {k: x[0] for k, x in q.items()}
    op = v1["ebt"] + v1["int"] + v1["one"]
    what = " and ".join("the " + w for k, w in WHAT.items() if v1[k])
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
    st = row(p, "Stores in operation:?", 5)[0] if last < 2021 else row(p, r"TJX Total\(b\)", 3)[1]
    assert f"{st:,.0f}" == q4["fy_actual"]["stores"].split()[0], (last, st)
    quote(p, divq[2])
    dq = divq[0]
    others = sorted({s for s in srcs.values() if s != sid} | ({"TJX40"} if "2009" in ys else set()), key=lambda s: -int(s[3:]))   # fiscal 2009's shares after the split of 2012: the FY2013 10-K
    base = ["diluted EPS from continuing operations, each year from the latest 10-K that reports it"]
    A_ = [k for k in ADJ if k in ys]
    old = [k for k in A_ if epp[k] < SPLIT_DAY]
    base.append(f"{join(A_)} are the company's {join([ADJ[k][0] for k in A_])} without one-offs ({join([ADJ[k][1] for k in A_])} reported): " + ", ".join(ADJ[k][2] for k in A_)
                + ("; 2009 in the shares before the split of 2012" if "2009" in ys else "") + (f"; {join(old)} in the shares before the split of 2018" if last >= 2019 else ""))
    if "2018" in ys:
        base.append("2018 is as reported: the company's adjusted $3.85" + (" (before the split of 2018)" if last >= 2019 else "") + " also leaves out the 53rd week, which is no one-off")
    if gone:
        base.append(f"{y} is excluded: {gone[y]}")
    base.append(join([k for k in ("2009", "2013", "2018") if k in ys]) + " had 53 weeks")
    assert all(base)
    r = {"published": day, "sources": [sid] + others, "company": NAME, "exchange": "NYSE", "fy_label": fl,
         "why": "TJX: " + "; ".join(f"'{quote(p, s)}'" for s in whyq) + f" (the {k10}'s own words): an off-price retailer of apparel and home fashions whose demand follows consumer spending by its own account",
         "why_theme_tail": True, "fiscal_year_ends": ends, "eps_gaap": gaap, "eps_normalized": nrm, **({"eps_excluded": gone} if gone else {}), "eps_sources": srcs, "revenue_usd_b": revs, "diluted_shares_m": shs, "normalization": "; ".join(base),
         "pe_window_start": None, "margin_signal_name": "Operating margin change", "prev_fy_op_margin": round(op / v1["rev"] * 100, 2),
         "prev_fy_op_margin_note": f"{fl} pre-tax income plus net interest{', without ' + what + ',' if what else ''} {usdm(op)} / net sales {usdm(v1['rev'])} ({k10})",
         "prev_fy_gross_margin": round((v1["rev"] - v1["cogs"]) / v1["rev"] * 100, 2), "prev_fy_sales_growth": pct1(q["rev"][1], v1["rev"]), "prev_fy_comps": comps[0], "prev_fy_stores": f"{st:,.0f} stores",
         "tax_rate": round(v1["tax"] / v1["ebt"], 4), "tax_note": f"{fl} effective rate: provision {usdm(v1['tax'])} / pre-tax income {usdm(v1['ebt'])} ({k10})",
         "net_interest_b": round(v1["int"] / 1e6, 3), "net_interest_note": f"{fl} net interest ({k10})", "fcf_b": round((cf - cx) / 1e6, 3), "fcf_label": fl,
         "fcf_note": f"net cash provided by operating activities {usdm(cf)} less property additions {usdm(cx)}", "cash_return_text": capital, "capital_quote": quote(p, repo),
         "business_line": "off-price apparel and home fashions stores", "groups": [[n, round(a / 1e6, 3), pct1(b, a)] for n, a, b in grp], "groups_basis": f"{fl} divisions ({k10})",
         "dividend_annual": round(dq * 4, 4), "dividend_note": f"${dol(dq * 4)} a year: ${dol(dq)} declared {divq[1]} of {fl} ({k10})", "eps_published": epp, "shares_published": shp, "eps_gaap_published": gp}
    V.append(r)
    return r
PRSY = {p["fy"]: p for p in PR if "fy_actual" in p}
W0 = "the leading off-price apparel and home fashions retailer in the United States and worldwide."
W1 = "The retail apparel and home fashion business is highly competitive."
W3 = "These conditions and factors could adversely affect discretionary consumer spending"
W4 = "may adversely affect consumer confidence and discretionary spending, which could affect our financial performance"
WHY = [W0, W1, W3]
EACH = "each quarter"
vint(2018, WHY, "$1.7 billion of shares repurchased in fiscal 2018", "During fiscal 2018, we repurchased 22.3 million shares of our common stock for $1.7 billion",
     (2, "Comp sales on a 52-week basis increased 2% in fiscal 2018 over an increase of 5% in fiscal 2017 and an increase of 5% in fiscal 2016."), {"2016": "2016-01-30", "2017": "2017-01-28", "2018": "2018-02-03"},
     (0.3125, EACH, "Our Board of Directors declared four quarterly dividends of $0.3125 per share for fiscal 2018"))
vint(2019, WHY, "$2.5 billion of shares repurchased in fiscal 2019", "During fiscal 2019, we repurchased 51.8 million shares of our common stock for $2.5 billion",
     (6, "Comp sales increased 6% in fiscal 2019 over an increase of 2% in fiscal 2018 and an increase of 5% in fiscal 2017."), {"2017": "2017-01-28", "2018": "2018-02-03", "2019": "2019-02-02"},
     (0.195, EACH, "We declared quarterly dividends on our common stock which totaled $0.78 per share in fiscal 2019"))
vint(2020, WHY, "$1.5 billion of shares repurchased in fiscal 2020", "During fiscal 2020, we repurchased 27.1 million shares of our common stock for $1.5 billion",
     (4, "Comp sales increased 4% in fiscal 2020 over an increase of 6% in fiscal 2019."), {"2018": "2018-02-03", "2019": "2019-02-02", "2020": "2020-02-01"},
     (0.23, EACH, "We declared quarterly dividends on our common stock which totaled $0.92 per share in fiscal 2020"))
vint(2021, [W0, W1, W4], "$0.2 billion of shares repurchased in fiscal 2021 before the program was suspended", "In March 2020, as a result of the COVID-19 pandemic, TJX suspended its share repurchase program.",
     (None, "we had no stores classified as comp stores at the end of fiscal 2021"), {"2019": "2019-02-02", "2020": "2020-02-01", "2021": "2021-01-30"},
     (0.26, "in the fourth quarter", "In the fourth quarter of fiscal 2021, our Board of Directors declared a quarterly dividend of $0.26 per share, paid in March 2021."))
note(P[2021], "The loss on early extinguishment of debt reduced net income by $229 million, or $0.19 per share, for the twelve months ended January 30, 2021.")
note(P[2021], "during the first quarter of fiscal 2021, TJX paid $0.2 billion to repurchase and subsequently retired 3.4 million shares of our stock")
V = V[1:]
# ── ECOMMERCE: each 10-K's risk factor on competition, and its own words on its online sales (the WMT and TGT encoding) ──
EVENTS = []
EVENTS = []
NET = "We compete with local, regional, national and international retailers that sell apparel, home fashions and other merchandise {}"
S19 = "rivals operate 'through stores, e-commerce, catalogues and/or other media or channels'"
N19 = NET.format("that we sell, including retailers that operate through stores, e-commerce, catalogues and/or other media or channels.")
for y, rq, rs, off_q, off_s in (
        (2018, NET.format("we sell, including in stores, through e-commerce, catalogues or other media or channels."), "rivals sell 'in stores, through e-commerce, catalogues or other media or channels'",
         "Net sales from our e-commerce businesses amounted to approximately 2% of total sales", "about 2% of fiscal 2018 net sales"),
        (2019, N19, S19, "Net sales from our e-commerce businesses combined amounted to approximately 2% of total sales", "about 2% of fiscal 2019 net sales"),
        (2020, N19, S19, "Net sales from our e-commerce businesses combined amounted to approximately 2% of total sales", "about 2% of fiscal 2020 net sales"),
        (2021, "Consumer spending online, which has been increasing, also appears to have accelerated as a result of the COVID-19 pandemic. E-commerce may continue to increase, while our business is primarily in brick and mortar stores.",
         "'E-commerce may continue to increase, while our business is primarily in brick and mortar stores'", "Net sales from our e-commerce businesses combined amounted to approximately 3% of total sales.", "about 3% of fiscal 2021 net sales")):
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
CC = "comparable store sales growth of {} on a consolidated basis"
TAXB = "including the lower tax rate"
guide("TJX64", 2019, (4.73, 4.83), f"the Company expects {RG} $4.73 to $4.83", "1% to 2%", f"This EPS outlook is based upon estimated {CS} of 1% to 2%.",
      (1.00, 1.02), f"For the first quarter of Fiscal 2019, the Company expects {RG} $1.00 to $1.02", f"{TAXB}, worth about $0.73 to $0.75",
      ["The Company’s full-year guidance includes an expected benefit of approximately $.73 to $.75 per share due to items related to the 2017 Tax Act (primarily the lower U.S. corporate income tax rate)."])
guide("TJX66", 2019, (4.75, 4.83), f"the Company now expects {RG} $4.75 to $4.83", "1% to 2%", f"This EPS outlook continues to be based upon estimated {CS} of 1% to 2%.",
      (1.02, 1.04), f"For the second quarter of Fiscal 2019, the Company expects {RG} $1.02 to $1.04", f"narrowed, {TAXB}, worth about $0.72 to $0.73",
      ["includes an expected benefit of approximately $.72 to $.73 per share due to items related to the 2017 Tax Cuts and Jobs Act (primarily the lower U.S. corporate income tax rate)"])
guide("TJX67", 2019, (4.83, 4.88), f"the Company now expects {RG} $4.83 to $4.88", "3% to 4%", "This EPS outlook is now based upon estimated comparable store sales growth of 3% to 4% on both a consolidated basis and at Marmaxx.",
      (1.18, 1.20), f"For the third quarter of Fiscal 2019, the Company expects {RG} $1.18 to $1.20", f"raised, {TAXB}, worth about $0.73 to $0.74",
      ["The Company’s full-year guidance includes an expected benefit of approximately $.73 to $.74 per share due to items related to the 2017 Tax Cuts and Jobs Act."])
guide("TJX69", 2019, (2.41, 2.43), f"the Company expects {RG} $2.41 to $2.43", "5%", "This EPS outlook is now based upon estimated " + CC.format("5%"),
      (0.66, 0.67), f"For the fourth quarter of Fiscal 2019, the Company expects {RG} $.66 to $.67", f"{TAXB}, worth about $0.36, and a $0.02 pension settlement charge; no range without the charge alone",
      ["The Company’s full-year guidance includes an expected benefit of approximately $.36 per share due to items related to the 2017 Tax Act and a $.02 negative impact from the third quarter pension settlement charge (described above)."])
guide("TJX70", 2020, (2.55, 2.60), f"the Company expects {RG} $2.55 to $2.60", "2% to 3%", "This EPS outlook is based upon estimated " + CC.format("2% to 3%"),
      (0.53, 0.54), f"For the first quarter of Fiscal 2020, the Company expects {RG} $.53 to $.54", "after freight and wage costs the company sizes")
guide("TJX72", 2020, (2.56, 2.61), f"the Company is raising its guidance for {RG} $2.56 to $2.61", "2% to 3%", "This EPS outlook is based upon estimated " + CC.format("2% to 3%"),
      (0.61, 0.62), f"For the second quarter of Fiscal 2020, the Company expects {RG} $.61 to $.62", "raised")
guide("TJX73", 2020, (2.56, 2.61), f"the Company continues to expect {RG} $2.56 to $2.61", "2% to 3%", "This EPS outlook is based upon estimated " + CC.format("2% to 3%"),
      (0.63, 0.65), f"For the third quarter of Fiscal 2020, the Company expects {RG} $.63 to $.65", "maintained")
guide("TJX74", 2020, (2.61, 2.63), f"the Company now expects {RG} $2.61 to $2.63", "3%", "This EPS outlook is based upon estimated " + CC.format("3%"),
      (0.74, 0.76), f"For the fourth quarter of Fiscal 2020, the Company expects {RG} $.74 to $.76", "raised")
guide("TJX75", 2021, (2.77, 2.83), f"the Company expects {RG} $2.77 to $2.83", "2% to 3%", "This EPS outlook is based upon estimated comparable store sales growth of 2% to 3% on both a consolidated basis and at Marmaxx.",
      (0.59, 0.60), f"For the first quarter of Fiscal 2021, the Company expects {RG} $.59 to $.60", "52 weeks")
# the guide of fiscal 2021 withdrawn in an 8-K after the close of 2020-03-19
WD = "0001157523-20-000399"
src("TJX76", WD, f"{NAME} 8-K, Item 7.01 (press release, exhibit 99.1)", "stores closed for two weeks; the guides for the first quarter and fiscal 2021 withdrawn; share repurchases suspended")
_w = path(WD, "EX-99.1__*.rows.txt")
quote(_w, "Effective today the Company is closing all of its stores in the United States, Canada, Europe, and Australia for two weeks.")
wq = quote(_w, "it is withdrawing its first quarter and full year Fiscal 2021 financial guidance given on its February 26, 2020 earnings conference call")
GUIDES.append({"fy": 2021, "published": SOURCES["TJX76"]["published"], "source": "TJX76", "doc": "8-K of March 19, 2020", "quotes": [wq, quote(_w, "The Company is not providing an updated outlook at this time.")],
               "withdrawn": ["eps_guide", "rev_words", "q_eps_guide"], "withdrawn_quote": wq, "fy_words": "all stores closed for two weeks from March 19, 2020; share repurchases suspended, the dividend under review",
               "cash_return_text": quote(_w, "Suspending its share repurchase program.").replace("Suspending its share repurchase program.", "share repurchases suspended")})
WE = "0001193125-20-100237"
src("TJX78", WE, f"{NAME} 8-K, Item 7.01", "the closing of the stores extended; temporary furloughs from April 12, 2020")
_e = path(WE, "8-K__*.rows.txt")
GUIDES.append({"fy": 2021, "published": SOURCES["TJX78"]["published"], "source": "TJX78", "doc": "8-K of April 7, 2020",
               "quotes": [quote(_e, "The Company continues to monitor developments, including government requirements and recommendations at the federal, state and local level, and has extended such closures."),
                          quote(_e, "implementing temporary furloughs after that date for the majority of store and distribution center Associates in the U.S.")],
               "fy_words": "the closing of all stores extended, no date of reopening given; most U.S. store and distribution staff furloughed from April 12, 2020", "cash_return_text": "share repurchases suspended"})


def words(sid, fy, w, *qs):
    p = path(ACCS[sid], "EX-99.1__*.rows.txt")
    GUIDES.append({"fy": fy, "published": SOURCES[sid]["published"], "source": sid, "doc": f"{PRS[sid]['quarter']} release", "quotes": [quote(p, s) for s in qs], "fy_words": w})

words("TJX79", 2021, "'the Company is not providing a Fiscal 2021 financial outlook at this time'", "the Company is not providing a Fiscal 2021 financial outlook at this time")
words("TJX80", 2021, "'is not providing a financial outlook for Fiscal 2021 at this time'; open-only comparable store sales planned down 10% to 20% in the third quarter", "is not providing a financial outlook for Fiscal 2021 at this time",
      "For the third quarter, the Company is planning overall open-only comp store sales to decrease in the range of 10% to 20%.")
NG = "the Company is not providing financial guidance at this time"
words("TJX81", 2021, "'the Company is not providing guidance at this time'; open-only comparable store sales -7% in the first two weeks of the fourth quarter", "the Company is not providing guidance at this time",
      "For the first two weeks of the fourth quarter, overall open-only comp store sales were down 7%")
words("TJX82", 2022, f"'{NG}'; stores expected closed for about 11% of the first quarter", NG, "the Company expects its stores to be closed for approximately 11% of the first quarter of Fiscal 2022")
words("TJX84", 2022, f"'{NG}'; stores expected closed for about 3% of the second quarter", NG, "the Company expects its stores to be closed for approximately 3% of the second quarter of Fiscal 2022")
words("TJX85", 2022, f"'{NG}'; open-only comparable store sales 'up mid-teens' against fiscal 2020 at the start of the third quarter", NG, "with overall open-only comp store sales up mid-teens over the third quarter of Fiscal 2020")
words("TJX86", 2022, f"'{NG}'; open-only comparable store sales 'up mid-teens' against fiscal 2020 at the start of the fourth quarter", NG, "overall open-only comp store sales growth is up mid-teens over the fourth quarter of Fiscal 2020")
GUIDES.sort(key=lambda x: x["published"])

# ── dividends: the first release that states the new rate as declared; none from the 10-K that says so ──
DIV, last_q = [], OLD["dividends"][-1]["quarterly"]
NODIV = quote(P[2020], "we do not intend to declare a dividend for the first quarter of fiscal 2021")
seen, basis = False, "2017-12-31"
for p in PR:
    if basis < SPLIT_DAY <= p["published"]:
        last_q /= 2                                                                   # the same rate on the shares after the split
    basis = p["published"]
    if not seen and p["published"] > SOURCES[K[2020]]["published"]:
        seen, last_q = True, 0.0
        DIV.append({"published": SOURCES[K[2020]]["published"], "source": K[2020], "quarterly": 0.0, "note": f"no dividend: '{NODIV}' (FY2020 10-K); $0.23 a quarter before"})
    if abs(p["dividend_q"] - last_q) > 1e-9:
        last_q = p["dividend_q"]
        DIV.append({"published": p["published"], "source": p["source"], "quarterly": last_q, "note": f"${dol(last_q * 4)} a year: ${dol(last_q)} declared in the quarter ({p['quarter']} release)"})
# ── Yahoo against the 10-Ks' tables of quarterly high and low prices, fiscal 2017 and 2018, the last such table (the FY2019 to FY2021 10-Ks print none) ──
FYE = {2016: "2016-01-30", 2017: "2017-01-28", 2018: "2018-02-03"}
off_, n_ok = [], 0
for y, p in [(2018, P[2018])]:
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
print(f"Yahoo's quarterly highs and lows against the 10-Ks': {n_ok} of 8 readings within two cents;", off_)
assert n_ok >= 7

F["_doc"] += DOC
F["sources"].update(sorted(SOURCES.items(), key=lambda x: int(x[0][3:])))
F["history_vintages"] += V
F["prints"] += PR
F["guides"] += GUIDES
F["dividends"] += DIV
F["events"] += EVENTS
F["splits"] += SPLITS
assert dump(cut_back(F)) == dump(OLD), "an earlier fact changed"
js = dump(F)
json.dump(CHECK, open(os.path.join(SP, "checklist_tjx_2018.json"), "w"), ensure_ascii=False, indent=1)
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
