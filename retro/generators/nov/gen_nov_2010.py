#!/usr/bin/env python3
"""
Extend retro/facts/NOV.json (Novo Nordisk A/S, B shares, Copenhagen; never NOV Inc.) with 2010-2013, asserting every 2008-2009 fact
unchanged (retro/README.md, "NOV 2010-2013"). The readers (row(), need(), num(), published()) are gen_nov.py's own, taken from its source.

    python3 retro/tools/edgar.py index 353278 DIR             # and gen_nov.py's downloads, if the 2008-2009 sheet is to be rebuilt too
    python3 retro/tools/edgar.py fetch 353278 DIR --from 2010-01-01 --to 2013-12-31 --forms 6-K
    python3 -I retro/generators/nov/gen_nov_2010.py DIR       # -> retro/facts/NOV.json, DIR/checklist_2010.json (--check compares only)
    python3 -I retro/tools/verbatim.py DIR/checklist_2010.json

The sheet is read as it stands and cut at 2009-12-31; the cut sheet must have BASE_SHA, the hash of the one gen_nov.py writes. To rebuild from
nothing, run gen_nov.py, then this file. Every figure is read from its own row by label and the same identities are asserted as in
gen_nov.py: segments add to total sales, printed margins follow from the figures, each year-ago quarter equals that quarter's own
announcement, the four quarters add to the year, and each year agrees between the reports that carry it. Only filings dated to
2013-12-31 are read.

Dates. As in gen_nov.py: an announcement counts from the date it prints, because it calls investors for the same afternoon, before the
17:00 close (13.00 mostly, 14.00 on 2012-02-02, 14.30 on 2013-01-31); an annual report counts from its 6-K's acceptance.
Extending: write the next generator the same way (a new BASE_SHA, a later RANGE_END).
"""
import hashlib
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
_src = open(os.path.join(HERE, "gen_nov.py"), encoding="utf-8").read()
_part = lambda a, b: _src[_src.index(a):_src.index(b)]
exec(compile(_part("import datetime as dt", "# ── sources: accession"), "gen_nov.py (constants)", "exec"))
RANGE_START, RANGE_END = "2010-01-01", "2013-12-31"
BASE_SHA = "499064664a71176e97343d1f0569a40d2e9b635855a79902298eb207b87fa1e7"

SRC = {
    "NN25": ("0001208646-10-000104", "2010-02-02", "Financial statement for 2009", "the Q4 2009 print, the 2009 figures, the 2010 outlook, the proposed dividend of DKK 7.50"),
    "NN26": ("0001208646-10-000074", None, "Annual Report 2009", "the FY2009 history vintage: the summary 2005-2009; the business and competition sentences"),
    "NN27": ("0001208646-10-000134", "2010-04-27", "Interim financial report for the first three months of 2010", "the Q1 2010 print and the 2010 outlook"),
    "NN28": ("0001208646-10-000229", "2010-08-05", "Interim financial report for the first six months of 2010", "the Q2 2010 print and the 2010 outlook"),
    "NN29": ("0001208646-10-000303", "2010-10-27", "Interim financial report for the first nine months of 2010", "the Q3 2010 print and the 2010 outlook"),
    "NN30": ("0001208646-11-000028", "2011-02-02", "Financial statement for 2010", "the Q4 2010 print, the 2010 figures, the 2011 outlook, the proposed dividend of DKK 10.00"),
    "NN31": ("0001208646-11-000054", None, "Annual Report 2010", "the FY2010 history vintage: the summary 2006-2010; the business and competition sentences"),
    "NN32": ("0001208646-11-000205", "2011-04-28", "Interim financial report for the first three months of 2011", "the Q1 2011 print and the 2011 outlook"),
    "NN33": ("0001208646-11-000328", "2011-08-04", "Interim financial report for the first six months of 2011", "the Q2 2011 print and the 2011 outlook"),
    "NN34": ("0001208646-11-000417", "2011-10-27", "Interim financial report for the first nine months of 2011", "the Q3 2011 print and the 2011 outlook"),
    "NN35": ("0001208646-12-000027", "2012-02-02", "Financial statement for 2011", "the Q4 2011 print, the 2011 figures, the 2012 outlook, the proposed dividend of DKK 14.00"),
    "NN36": ("0001208646-12-000035", None, "Annual Report 2011", "the FY2011 history vintage: the summary 2007-2011; the business and competition sentences"),
    "NN37": ("0001208646-12-000113", "2012-04-27", "Financial report for the first three months of 2012", "the Q1 2012 print and the 2012 outlook"),
    "NN38": ("0001208646-12-000211", "2012-08-09", "Financial report for the first six months of 2012", "the Q2 2012 print and the 2012 outlook"),
    "NN39": ("0001208646-12-000327", "2012-10-31", "Financial report for the first nine months of 2012", "the Q3 2012 print and the 2012 outlook"),
    "NN40": ("0001208646-13-000034", "2013-01-31", "Financial statement for 2012", "the Q4 2012 print, the 2012 figures, the 2013 outlook, the proposed dividend of DKK 18.00"),
    "NN41": ("0001208646-13-000045", None, "Annual Report 2012", "the FY2012 history vintage: the summary 2008-2012; the business and competition sentences"),
    "NN42": ("0001208646-13-000144", "2013-05-01", "Financial report for the first three months of 2013", "the Q1 2013 print and the 2013 outlook"),
    "NN43": ("0001208646-13-000219", "2013-08-08", "Financial report for the first six months of 2013", "the Q2 2013 print and the 2013 outlook"),
    "NN44": ("0001208646-13-000309", "2013-10-31", "Financial report for the first nine months of 2013", "the Q3 2013 print and the 2013 outlook"),
}
exec(compile(_part("ROWS_FILE, TXT, ROWS, CHECK", "# ── Yahoo's rows ──"), "gen_nov.py (readers)", "exec"))
exec(compile(_part("def series():", "def bad_rows(s):"), "gen_nov.py (Yahoo's rows)", "exec"))

# ── the 2008-2009 sheet ──
sheet = json.load(open(OUT, encoding="utf-8"))
early = lambda d: d < RANGE_START
sheet["sources"] = {k: v for k, v in sheet["sources"].items() if early(v["published"])}
for k in ("history_vintages", "prints", "guides", "dividends", "buybacks", "splits", "events", "company_names", "listings"):
    sheet[k] = [x for x in sheet[k] if early(x["published"])]
sheet["price_exclusions"] = {d: r for d, r in sheet["price_exclusions"].items() if early(d)}
dump = lambda s: json.dumps(s, ensure_ascii=False, indent=1) + "\n"
base_text = dump(sheet)
assert hashlib.sha256(base_text.encode()).hexdigest() == BASE_SHA, "a 2008-2009 fact differs from gen_nov.py's sheet"

# ── Yahoo's rows: the same data rule as before, no volume ──
S = series()
NEW_BAD = {d: "no volume: the last close carried forward" for d, r in sorted(S.items()) if RANGE_START <= d <= RANGE_END and not r[4]}
sheet["price_exclusions"].update(NEW_BAD)
DAYS = sorted(d for d in S if d not in sheet["price_exclusions"])
_t = [d for d in DAYS if "2009-12-01" <= d <= RANGE_END]
for a, b in zip(_t, _t[1:]):
    assert 0.8 < S[b][3] / S[a][3] < 1.25, (a, b, "a jump left in Yahoo's rows")

for sid, (acc, day, title, supports) in SRC.items():
    load(sid)
    d, how, t = published(sid)
    if day:
        when = dt.date.fromisoformat(day)
        call = re.search(rf"At (?:13\.00|14\.00|1\.00 pm) CET today|On {when.day} {when:%B} {when.year} at (?:13\.00|14\.30) CES?T", TXT[sid])
        assert call, (sid, "no conference call time")
        need(sid, call.group(0))
        how = CALL if "13.00" in call.group(0) or "1.00 pm" in call.group(0) else CALL.replace("13.00 CET", re.search(r"\d\d\.\d\d CES?T", call.group(0)).group(0))
        assert re.search(rf"{when.day} {when:%B} {when.year}", TXT[sid], re.I), (sid, d, "the printed date")
    sheet["sources"][sid] = {"published": d, "release_time": how, "filed": f"6-K accepted {t:%Y-%m-%d %H:%M} Copenhagen time",
                             "title": f"Novo Nordisk A/S, {title} (6-K, accession {acc})",
                             "url": f"https://www.sec.gov/Archives/edgar/data/353278/{acc.replace('-', '')}/{ACC[acc][4]}", "supports": supports}
    assert RANGE_START <= d <= RANGE_END
pub = lambda sid: sheet["sources"][sid]["published"]
assert [pub(s) for s in SRC] == sorted(pub(s) for s in SRC)
r1 = lambda x, d: round(x + 0.0, d)

# ── annual figures: each report's five-year summary; the diluted shares from its earnings-per-share note, the tax from its income statement ──
AR = {"NN26": 2009, "NN31": 2010, "NN36": 2011, "NN41": 2012}
CLOSE = {2009: ("NN26", 332), 2010: ("NN31", 629), 2011: ("NN36", 660)}
A = {}
for sid, last in AR.items():
    years = list(range(last - 4, last + 1))
    start, end = "^DKK million " + " ".join(map(str, years)), r"^(Social performance|Share ratios|NOVO NORDISK ANNUAL REPORT)"
    lab = dict(sales="Total sales by business segment", dc="Diabetes care total", bio="Biopharmaceuticals total", op="Operating profit",
               pbt="Profit before income taxes", np="Net profit( for the year)?")
    a = {k: dict(zip(years, row(sid, x, 5, after=start, before=end))) for k, x in lab.items()}
    a["eps"] = dict(zip(years, row(sid, r"Diluted earnings per share/ADR in DKK\d?", 5)))
    three = [last, last - 1, last - 2]
    a["sh"] = {y: v / 1000 for y, v in zip(three, row(sid, r"Average number of shares outstanding,? including dilutive effect of options ‘in the money’", 3))}
    a["tax"] = dict(zip(three, row(sid, "Income taxes", 4)[1:]))
    for y in years:
        assert abs(a["dc"][y] + a["bio"][y] - a["sales"][y]) <= 1, (sid, y, "the segments and total sales")
    for y in three:
        assert a["pbt"][y] - a["tax"][y] == a["np"][y] and abs(a["np"][y] / a["sh"][y] - a["eps"][y]) < 0.006, (sid, y, "tax, net profit and EPS")
    A[sid] = a
hist0 = sheet["history_vintages"][-1]
for y in ("2005", "2006", "2007", "2008"):          # the reports of FY2008 and FY2009 agree
    assert A["NN26"]["sales"][int(y)] / 1000 == hist0["revenue_dkk_b"][y] and A["NN26"]["np"][int(y)] == hist0["net_profit_m"][y]
    assert abs(A["NN26"]["eps"][int(y)] - hist0["eps_normalized"][y]) < 0.006
for x, z in zip(list(AR), list(AR)[1:]):
    for y in set(A[x]["sales"]) & set(A[z]["sales"]):
        for k in ("sales", "dc", "bio", "op", "pbt", "np", "eps"):
            assert A[x][k][y] == A[z][k][y], (x, z, y, k)
    for y in set(A[x]["sh"]) & set(A[z]["sh"]):
        assert A[x]["sh"][y] == A[z]["sh"][y], (x, z, y)
for y, (sid, q) in CLOSE.items():
    assert row(sid, r"Closing share price \(B shares\)", 1)[0] == q
    c = S[max(d for d in DAYS if d < f"{y + 1}")][3] * 10          # Yahoo's series is on a 1:10 basis of these years' share
    assert abs(c / q - 1) < 0.005, (y, c, q)          # 2009: Yahoo 331.00, the report 332

# ── history vintages ──
WHY = {
    "NN26": ["As a world leader in diabetes care, we have the potential and responsibility to make a difference for people with diabetes",
             "reflecting the non-cyclical nature of the pharmaceutical industry",
             "The introduction of lower-priced, biosimilar products could potentially result in a significant reduction in net sales."],
    "NN31": ["Novo Nordisk is a focused healthcare company specialising in therapeutic proteins, providing life-saving treatments for people with diabetes and rare bleeding disorders.",
             "Novo Nordisk is a world leader in diabetes care and has a leading position in haemophilia treatment.",
             "The market for therapeutic proteins is becoming more attractive to biosimilar producers"],
    "NN36": ["Novo Nordisk is a focused healthcare company specialising in therapeutic proteins, providing life-saving treatments for people with diabetes and rare bleeding disorders.",
             "Novo Nordisk is a world leader in diabetes care and has a leading position in haemophilia treatment.",
             "The market for therapeutic proteins is becoming more accessible to biosimilar producers."],
    "NN41": ["Novo Nordisk is the world leader in diabetes care and now holds a global value market share of 26% compared with 24% at the same time the year before.",
             "In the biopharmaceuticals business, Novo Nordisk faces competition in some markets from producers of biosimilar medicines"],
}
new_ar = []
for sid, last in AR.items():
    new_ar.append(sid)
    assert not re.search(r"(?<!non-)cyclical", TXT[sid], re.I), (sid, "a 'cyclical' business reading")
    assert not re.search(r"\bcloud", TXT[sid], re.I), (sid, "the word cloud needs a reading")
    for w in WHY[sid]:
        need(sid, w)
    v = dict(published=pub(sid), source=sid, sources=None, fy_label=f"FY{last % 100:02d}")
    cols = {k: {} for k in ("eps_normalized", "eps_published", "eps_source", "revenue_dkk_b", "diluted_shares_m", "shares_published", "net_profit_m")}
    ssrc = {}
    for y in range(last - 9, last + 1):
        k = str(y)
        s = [x for x in new_ar if y in A[x]["eps"]]
        if s:
            a, s = A[s[-1]], s[-1]
            new = (a["eps"][y], pub(s), s, a["sales"][y] / 1000, a["np"][y])
        else:
            new = tuple(hist0[c][k] for c in ("eps_normalized", "eps_published", "eps_source", "revenue_dkk_b", "net_profit_m"))
        for c, x in zip(("eps_normalized", "eps_published", "eps_source", "revenue_dkk_b", "net_profit_m"), new):
            cols[c][k] = x
        s = [x for x in new_ar if y in A[x]["sh"]]
        cols["diluted_shares_m"][k], cols["shares_published"][k] = (A[s[-1]]["sh"][y], pub(s[-1])) if s else (hist0["diluted_shares_m"][k], hist0["shares_published"][k])
        ssrc[k] = s[-1] if s else hist0["eps_source"][k]          # the 2008 report gives both in one summary
    a = A[sid]
    g = lambda k: r1((a[k][last] / a[k][last - 1] - 1) * 100, 1)
    v.update(cols)
    v["sources"] = list(dict.fromkeys(list(cols["eps_source"].values()) + list(ssrc.values())))
    v.update(eps_basis=hist0["eps_basis"] if last - 9 < 2000 else "diluted earnings per share as reported, each year from the latest annual report that covers it (all under IFRS)",
             prev_fy_op_margin=r1(a["op"][last] / a["sales"][last] * 100, 2), op_margin_note="as reported",
             check_pretax_margin=r1(a["pbt"][last] / a["sales"][last] * 100, 2), tax_rate=round(a["tax"][last] / a["pbt"][last], 4), prev_fy_sales_growth=g("sales"),
             groups=[["Diabetes care", a["dc"][last] / 1000, g("dc")], ["Biopharmaceuticals", a["bio"][last] / 1000, g("bio")]],
             why=f"the {SRC[sid][2]}: " + "; ".join(f"'{w}'" for w in WHY[sid]) + f"; diabetes care {a['dc'][last] / a['sales'][last] * 100:.0f}% of {last} sales",
             theme_reads={"CLOUD": "is read as out of scope: its registered scope names no health care business, and no Novo Nordisk annual report "
                                   f"of FY2009{'' if last == 2009 else f'-FY{last}'} contains the word cloud"})
    sheet["history_vintages"].append(v)

# ── quarterly prints: column 0 is the quarter, column 4 the year-ago quarter ──
PRINTS = [("Q4 2009", "NN25", 8), ("Q1 2010", "NN27", 5), ("Q2 2010", "NN28", 6), ("Q3 2010", "NN29", 7), ("Q4 2010", "NN30", 8),
          ("Q1 2011", "NN32", 5), ("Q2 2011", "NN33", 6), ("Q3 2011", "NN34", 7), ("Q4 2011", "NN35", 8),
          ("Q1 2012", "NN37", 5), ("Q2 2012", "NN38", 6), ("Q3 2012", "NN39", 7), ("Q4 2012", "NN40", 8),
          ("Q1 2013", "NN42", 5), ("Q2 2013", "NN43", 6), ("Q3 2013", "NN44", 7)]
NEXT = {"Q4 2009": "27 April 2010 | Financial statement for the first three months of 2010", "Q1 2010": "5 August 2010 | Financial results for the first six months of 2010",
        "Q2 2010": "27 October 2010 | Financial results for the first nine months of 2010", "Q3 2010": "2 February 2011 | Financial results for 2010",
        "Q4 2010": "28 April 2011 | Financial statement for the first three months of 2011", "Q1 2011": "4 August 2011 | Financial statement for the first six months of 2011",
        "Q2 2011": "27 October 2011 | Financial statement for the first nine months of 2011", "Q3 2011": "2 February 2012 | Financial statement for 2011",
        "Q4 2011": "27 April 2012 | Financial statement for the first three months of 2012", "Q1 2012": "9 August 2012 | Financial statement for the first six months of 2012",
        "Q2 2012": "31 October 2012 | Financial statement for the first nine months of 2012", "Q3 2012": "31 January 2013 | Financial statement for 2012",
        "Q4 2012": "1 May 2013 | Financial statement for the first three months of 2013", "Q1 2013": "8 August 2013 | Financial statement for the first six months of 2013",
        "Q2 2013": "31 October 2013 | Financial statement for the first nine months of 2013", "Q3 2013": "30 January 2014 | Financial statement for 2013"}
Q_LAB = dict(sales="Sales", gp="Gross profit", gm="Gross margin", op="Operating profit", opm="Operating margin", pbt="Profit before income taxes", np="Net profit",
             dc="Diabetes care total", bio="Biopharmaceuticals total", eps=r"Diluted earnings per share( ?/ ?ADR)? \(in DKK\)")
START, END = r"^((Appendix) 1: )?Quarterly numbers in DKK$", r"^((Appendix) \d: )?Quarterly numbers in (EUR|USD)$"
KEYS = ("sales", "gp", "op", "opx", "pbt", "np", "dc", "bio")
QV = {p["quarter"]: {k: p["raw"][f"{k}_m"] for k in KEYS} | {"eps": p["raw"]["eps_q"]} for p in sheet["prints"]}
yq = lambda s, n: f"{s[:2]} {int(s[3:]) - n}"
for q, sid, ncol in PRINTS:
    v = {k: row(sid, lab, ncol, after=START, before=END) for k, lab in Q_LAB.items()}
    v["opx"] = v["op"]                                # no AERx costs from 2009 on
    for i in range(5):
        assert abs(v["dc"][i] + v["bio"][i] - v["sales"][i]) <= 1, (q, i, "segments")
        for x, m in (("gp", v["gm"]), ("op", v["opm"])):
            assert abs(v[x][i] / v["sales"][i] * 100 - m[i]) < 0.06, (q, i, x)
    for k in KEYS + ("eps",):
        assert QV[yq(q, 1)][k] == v[k][4], (q, k, QV[yq(q, 1)][k], v[k][4], "the year-ago quarter's own announcement")
    QV[q] = {k: v[k][0] for k in KEYS + ("eps",)}
    raw = {f"{k}_m": v[k][0] for k in KEYS}
    raw.update({f"{k}_prior_m": v[k][4] for k in KEYS})
    raw.update(eps_q=v["eps"][0], eps_q_prior=v["eps"][4])
    g = lambda k: r1((v[k][0] / v[k][4] - 1) * 100, 1)
    m = lambda k, i: v[k][i] / v["sales"][i] * 100
    yr, qn = int(q[3:]), int(q[1])
    day, np_ = need(sid, NEXT[q]).split(" | ")
    p = dict(quarter=q, fy=yr, q=qn, published=pub(sid), source=sid, release=pub(sid), release_time=sheet["sources"][sid]["release_time"], raw=raw,
             sales_b=round(v["sales"][0] / 1000, 4), sales_pct=g("sales"), dc_pct=g("dc"), bio_pct=g("bio"),
             gross_margin=r1(m("gp", 0), 2), gross_margin_bp=r1((m("gp", 0) - m("gp", 4)) * 100, 1),
             op_margin=r1(m("opx", 0), 2), op_margin_bp=r1((m("opx", 0) - m("opx", 4)) * 100, 1), op_note="operating profit as reported",
             next_print=f"{'Q%d' % (qn % 4 + 1)} results: {np_}, {day}")
    if qn == 4:
        a = A[{y: s for s, y in AR.items()}[yr]]
        fy5 = {k: row(sid, lab, 5) for k, lab in (("sales", "Sales"), ("np", "Net profit"), ("eps", Q_LAB["eps"]))}
        assert abs(sum(v["sales"][:4]) - fy5["sales"][0]) <= 1 and abs(sum(v["np"][:4]) - fy5["np"][0]) <= 1, (q, "the quarters add to the year")
        sh = round(sum(row(sid, r".*the money['’] \(million\)\**", 4, after=START, before=END)) / 4, 1)
        assert abs(fy5["np"][0] / sh - fy5["eps"][0]) < 0.02, (q, fy5["np"][0] / sh, fy5["eps"][0], sh)
        assert (fy5["sales"][0], fy5["np"][0], fy5["eps"][0]) == (a["sales"][yr], a["np"][yr], a["eps"][yr]), (q, "the annual report that follows")
        p["fy_actual"] = dict(fy=yr, fy_label=f"FY{yr % 100:02d}", eps_normalized=fy5["eps"][0], revenue_dkk_b=fy5["sales"][0] / 1000, diluted_shares_m=sh,
                              sales_growth=r1((fy5["sales"][0] / fy5["sales"][1] - 1) * 100, 1), net_profit_m=fy5["np"][0],
                              normalization_note=f"diluted EPS DKK {fy5['eps'][0]:.2f} as reported; shares: the mean of the four quarters' diluted averages")
    sheet["prints"].append(p)

# ── the outlook: sales growth in local currencies (BASE), as reported (the bridge) and the components (shown only) ──
# (fiscal year, source, LC range, points added to it as reported, the LC row, the shown rows, (operating profit growth as reported, net financials, tax) for sens only)
PP = "Around {} percentage points {}"
GUIDES = [
    (2010, "NN25", (6, 10), 0, "- in local currencies | 6-10%", ["- in local currencies | Around 10%", "Net financial expense | Around DKK 100 million", "Effective tax rate | Approximately 23%"], (10, -100, 23)),
    (2010, "NN27", (7, 10), 3, "- in local currencies | 7-10% | 6–10%", ["- as reported | Around 3 percentage points", "- underlying | More than 10% | Around 10%", "Net financial expense | Around DKK 700 million | Around DKK 100 million",
     "Effective tax rate | Approximately 23% | Approximately 23%"], (16, -700, 23)),
    (2010, "NN28", (9, 10), 6, "- in local currencies | 9–10% | 7–10%", ["- as reported | Around 6 percentage points | Around 3 percentage points", "- underlying | 12–15% | More than 10%",
     "Net financial expense | Around DKK 1,750 million | Around DKK 700 million", "Effective tax rate | Approximately 23% | Approximately 23%"], (24.5, -1750, 23)),
    (2010, "NN29", (11, 12), 5, "- in local currencies | 11-12% | 9–10%", ["- as reported | Around 5 percentage points | Around 6 percentage points", "- underlying | More than 15% | 12–15%",
     "Net financial expense | Around DKK 300 million | Around DKK 1,750 million", "Effective tax rate | Approximately 21.5%* | Approximately 23%"], (25, -300, 21.5)),
    (2011, "NN30", (8, 10), -1.5, "- in local currencies | 8-10%", ["- as reported | Around 1.5 percentage points lower", "- in local currencies | Around 15%", "Net financials | Expense of around DKK 100 million", "Effective tax rate | Around 23%"], (12.5, -100, 23)),
    (2011, "NN32", (8, 10), -4, "- in local currencies | 8–10% | 8–10%", ["- as reported | Around 4 percentage points | Around 1.5 percentage points", "Operating profit growth | Around 15% | Around 15%",
     "Income of around DKK 500 | Expense of around DKK 100", "Effective tax rate | Around 23% | Around 23%"], (7.5, 500, 23)),
    (2011, "NN33", (9, 11), -3, "- in local currencies | 9-11% | 8–10%", ["- as reported | Around 3 percentage points lower | Around 4 percentage points", "- in local currencies | 15-19% Around 5.5 percentage points | Around 15% Around 7.5 percentage points",
     "Net financials | Income of around DKK 150 million | Income of around DKK 500 million", "Effective tax rate | Around 23% | Around 23%"], (11.5, 150, 23)),
    (2011, "NN34", (10, 11), -2.5, "Sales growth – in local currencies – as reported | 10-11% Around 2.5 percentage points lower | 9-11% Around 3 percentage points lower",
     ["Operating profit growth – in local currencies – as reported | 17-19% Around 5 percentage points lower | 15-19% Around 5.5 percentage points lower",
      "Net financials | Loss of around DKK 250 million | Income of around DKK 150 million", "Effective tax rate | Around 23% | Around 23%"], (13, -250, 23)),
    (2012, "NN35", (7, 11), 4, "– in local currencies | 7-11%", ["– as reported | Around 4 percentage points higher", "– in local currencies | Around 10%", "Net financials | Expense of around DKK 1,000 million", "Effective tax rate | 22-23%"], (17, -1000, 22.5)),
    (2012, "NN37", (8, 11), 4, "- in local currencies | 8-11% | 7-11%", ["- as reported | Around 4 percentage points | Around 4 percentage points", "- in local currencies | At least 10% | Around 10%",
     "Net financials | Expense of around DKK 800 | Expense of around DKK 1,000", "Effective tax rate | Around 23% | Around 22-23%"], (16.5, -800, 23)),
    (2012, "NN38", (9, 12), 7, "- in local currencies | 9-12% | 8-11%", ["- as reported | Around 7 percentage points | Around 4 percentage points", "- in local currencies | Around 15% | At least 10%",
     "DKK 1,950 million | million", "Effective tax rate | Around 23% | Around 23%"], (27, -1950, 23)),
    (2012, "NN39", (10, 12), 6, "- in local currencies | 10-12% | 9–12%", ["- as reported | Around 6 percentage | Around 7 percentage", "- in local currencies | 16-18% | Around 15%",
     "DKK 1,700 million | DKK 1,950 million", "Effective tax rate | Around 23% | Around 23%"], (28, -1700, 23)),
    (2013, "NN40", (8, 11), -4.5, "in local currencies | 8-11%", ["as reported | Around 4.5 percentage points lower", "in local currencies | Around 10%", "as reported | Around 7 percentage points lower",
     "Net financials | Income of around DKK 1,400 million", "Effective tax rate | Around 23%"], (3, 1400, 23)),
    (2013, "NN42", (9, 11), -3, "in local currencies | 9-11% | 8–11%", ["as reported | Around 3 percentage points lower | Around 4.5 percentage points lower", "in local currencies | Around 10% | Around 10%",
     "Net financials | Income of around DKK 900 million | Income of around DKK 1,400 million", "Effective tax rate | Around 23% | Around 23%"], (5, 900, 23)),
    (2013, "NN43", (11, 13), -4, "in local currencies | 11-13% | 9-11%", ["as reported | Around 4 percentage points lower | Around 3 percentage points lower", "in local currencies | 12-15% | Around 10%",
     "Net financials | Income of around DKK 900 million | Income of around DKK 900 million", "Effective tax rate | Around 23% | Around 23%"], (7.5, 900, 23)),
    (2013, "NN44", (11, 13), -4.5, "in local currencies | 11-13% | 11-13%", ["as reported | Around 4.5 percentage points lower | Around 4 percentage points lower", "in local currencies | 12-15% | 12-15%",
     "Net financials | Income of around DKK 1,100 million | Income of around DKK 900 million", "Effective tax rate | Around 23% | Around 23%"], (6.5, 1100, 23)),
]
for fy, sid, lc, pts, quote, comp, sens in GUIDES:
    for s in [quote] + comp:
        need(sid, s)
    if pts:
        word = f"{abs(pts):g} percentage"
        assert re.search(rf"as reported (– )?\| ?(\d+-\d+% )?Around {re.escape(word)}", TXT[sid]), (sid, "the points of the reported growth")
        assert ("lower" if pts < 0 else "higher") in TXT[sid]
    else:
        need(sid, "- as reported | At a similar level as local currencies")
    need(sid, re.search(rf"[^.]*sales growth (?:in|for) {fy} [^.]*?{lc[0]}\s?[-–]\s?{lc[1]}%", TXT[sid], re.I).group(0).split(". ")[-1].split(" | ")[-1].strip())
    sheet["guides"].append(dict(fy=fy, published=pub(sid), source=sid, doc=SRC[sid][2], sales_lc=[float(x) for x in lc], sales_dkk=[float(x + pts) for x in lc], kind="range",
                                quote=quote, components="; ".join(comp), note="", sens_components=dict(zip(("op_growth_pct", "net_financials_m", "tax_pct"), sens))))

# ── dividends and buybacks ──
for y, sid, dps, quote in ((2009, "NN25", 7.5, "will propose a 25% increase in dividend to DKK 7.50 per share of DKK 1"), (2010, "NN30", 10.0, "will propose a 33% increase in dividend to DKK 10.00 per share of DKK 1"),
                           (2011, "NN35", 14.0, "will propose a 40% increase in dividend to DKK 14.00 per share of DKK 1"), (2012, "NN40", 18.0, "will propose a 29% increase in dividend to DKK 18.00 per share of DKK 1")):
    need(sid, quote)
    assert row({y: s for s, y in AR.items()}[y], "Dividend per share in DKK", 5)[-1] == dps
    sheet["dividends"].append(dict(year=y, annual=dps, published=pub(sid), source=sid, note=f"the {y} dividend proposed, DKK {dps:.2f} per share of DKK 1"))
for sid, quote, note in (
        ("NN25", "approved a new DKK 7.5 billion share repurchase programme to be executed during 2010", "a new DKK 7.5 billion share repurchase programme for 2010"),
        ("NN28", "approved a DKK 1 billion expansion of the 2010 share repurchase programme to DKK 8.5 billion", "the 2010 share repurchase programme expanded by DKK 1 billion to DKK 8.5 billion"),
        ("NN29", "The 2010 share repurchase programme of DKK 8.5 billion has been expanded by DKK 1.0 billion to DKK 9.5 billion", "the 2010 share repurchase programme expanded by DKK 1.0 billion to DKK 9.5 billion"),
        ("NN30", "approved a new DKK 10 billion share repurchase programme to be executed during 2011", "a new DKK 10 billion share repurchase programme for 2011"),
        ("NN34", "The 2011 DKK 10 billion share repurchase programme has now been expanded by DKK 2 billion to DKK 12 billion", "the 2011 share repurchase programme expanded by DKK 2 billion to DKK 12 billion"),
        ("NN35", "approved a new DKK 12 billion share repurchase programme to be executed during the coming 12 months", "a new DKK 12 billion share repurchase programme for the coming 12 months"),
        ("NN40", "approved a new share repurchase programme of up to DKK 14 billion to be executed during the coming 12 months", "a new share repurchase programme of up to DKK 14 billion for the coming 12 months")):
    need(sid, quote)
    sheet["buybacks"].append(dict(published=pub(sid), source=sid, note=note))

# ── every earlier fact unchanged, then write ──
cut = json.loads(json.dumps(sheet))
cut["sources"] = {k: v for k, v in cut["sources"].items() if early(v["published"])}
for k in ("history_vintages", "prints", "guides", "dividends", "buybacks"):
    cut[k] = [x for x in cut[k] if early(x["published"])]
cut["price_exclusions"] = {d: r for d, r in cut["price_exclusions"].items() if early(d)}
assert dump(cut) == base_text, "an earlier fact changed"
text = dump(sheet)
if "--check" in sys.argv:
    same = open(OUT, encoding="utf-8").read() == text
    print("fact sheet unchanged" if same else "fact sheet DIFFERS")
    sys.exit(0 if same else 1)
with open(OUT, "w", encoding="utf-8") as fh:
    fh.write(text)
with open(os.path.join(DIR, "checklist_2010.json"), "w", encoding="utf-8") as fh:
    json.dump(CHECK, fh, ensure_ascii=False, indent=1)
print(f"{OUT}: {len(sheet['prints'])} prints, {len(sheet['history_vintages'])} vintages, {len(sheet['guides'])} guides; {len(NEW_BAD)} price rows newly excluded "
      f"{list(NEW_BAD)}; {sum(map(len, CHECK.values()))} strings to check")
for p in sheet["prints"][-len(PRINTS):]:
    print(p["quarter"], p["published"], p["sales_pct"], p["dc_pct"], p["bio_pct"], p["gross_margin_bp"], p["op_margin_bp"], p.get("fy_actual", {}).get("eps_normalized", ""))
