#!/usr/bin/env python3
"""
Extend retro/facts/SIE.json (Siemens Aktiengesellschaft; Xetra: SIE) with 2010-2013, from its forms 20-F and 6-K (SEC CIK 1135644).

    python3 -I retro/generators/sie/gen_sie_2010.py DIR [--check]        (--urls prints the documents this file adds)

DIR is gen_sie.py's edgar.py download directory with one more fetch:
    python3 retro/tools/edgar.py fetch 1135644 DIR --from 2010-02-06 --to 2014-02-05 --forms 6-K 20-F
gen_sie.py runs first, in memory, and its 2008-2009 facts must be byte for byte the committed ones (BASE_SHA); this file only appends to them.
Its helpers (row, quote, sentence, five, history, stmt, groups) do the reading: every figure comes from its own labelled row, every rate is computed
and every quotation is asserted in its own filing. Writes DIR/checklist_sie.json for both parts. Later ranges append to this sheet, so keep it byte-stable.
"""
import contextlib
import copy
import datetime as dt
import hashlib
import io
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
BASE_SHA = "3a3ebc3b14ae4e501f23bb755b46404e8e645e2a2c2ab0b99976c04ad09fcc65"      # sha256 of the sheet gen_sie.py writes
PICTURE = "896b1a42eae1b2b618f1df87a5feac91d5843bf2d4e6d1fd52d20e915c482baa"      # sha256 of the picture as EDGAR holds it
ADD = {     # id: (accession, form, title, main document or None, supports)
    "SI21": ("0000950123-10-005301", "6-K", "Siemens Q1 FY2010 results release"),
    "SI22": ("0000950123-10-040114", "6-K", "Siemens Q2 FY2010 results release"),
    "SI23": ("0000950123-10-069445", "6-K", "Siemens Q3 FY2010 results release"),
    "SI24": ("0000950123-10-104215", "6-K", "Siemens Q4 FY2010 results release"),
    "SI25": ("0000950123-10-110234", "20-F", "Siemens FY2010 20-F"),
    "SI26": ("0000950123-11-005098", "6-K", "Siemens Q1 FY2011 results release"),
    "SI27": ("0000950123-11-044151", "6-K", "Siemens Q2 FY2011 results release"),
    "SI28": ("0000950123-11-069111", "6-K", "Siemens Q3 FY2011 results release"),
    "SI29": ("0001193125-11-305744", "6-K", "Siemens Q4 FY2011 results release"),
    "SI30": ("0001193125-11-325840", "20-F", "Siemens FY2011 20-F"),
    "SI31": ("0001193125-11-328088", "6-K", "Siemens key figures for the new structure with four Sectors"),
    "SI32": ("0001193125-12-021044", "6-K", "Siemens Q1 FY2012 results release"),
    "SI33": ("0001193125-12-180971", "6-K", "Siemens Q2 FY2012 results release"),
    "SI34": ("0001193125-12-315523", "6-K", "Siemens Q3 FY2012 results release"),
    "SI35": ("0001193125-12-332935", "6-K", "Siemens ad-hoc announcement on its share buyback"),
    "SI36": ("0001193125-12-459214", "6-K", "Siemens Q4 FY2012 results release"),
    "SI37": ("0001193125-12-483549", "20-F", "Siemens FY2012 20-F"),
    "SI38": ("0001193125-13-019931", "6-K", "Siemens Q1 FY2013 results release"),
    "SI39": ("0001193125-13-194040", "6-K", "Siemens Q2 FY2013 results release"),
    "SI40": ("0001193125-13-311730", "6-K", "Siemens Q3 FY2013 results release"),
    "SI41": ("0001193125-13-284400", "6-K", "Siemens notice on the allotment of OSRAM Licht shares"),
    "SI42": ("0001193125-13-431627", "6-K", "Siemens Q4 FY2013 results release"),
    "SI43": ("0001193125-13-456190", "20-F", "Siemens FY2013 20-F"),
}
if "--urls" in sys.argv:
    for sid, (acc, form, title) in ADD.items():
        print(f"{sid:<5} {form:<5} https://www.sec.gov/Archives/edgar/data/1135644/{acc.replace('-', '')}/{acc}.txt  {title}")
    sys.exit()
CHECK = "--check" in sys.argv
g = {"__name__": "gen_sie", "__file__": os.path.join(HERE, "gen_sie.py")}
argv, sys.argv = sys.argv, [g["__file__"], sys.argv[1], "--check"]      # --check: the first part writes nothing but the checklist
with contextlib.redirect_stdout(io.StringIO()):
    exec(compile(open(g["__file__"], encoding="utf-8").read(), g["__file__"], "exec"), g)
sys.argv = argv
assert hashlib.sha256(g["out"].encode("utf-8")).hexdigest() == BASE_SHA, "gen_sie.py no longer writes the committed 2008-2009 facts"
FACTS = json.loads(g["out"])
D, OUT, DAYS, AS_TRADED = g["D"], g["OUT"], g["DAYS"], g["AS_TRADED"]
quote, row, cells, text, norm, sentence, line_index, five = (g[k] for k in ("quote", "row", "cells", "text", "norm", "sentence", "line_index", "five"))
pct, yy, dated, accepted, outstanding, path = (g[k] for k in ("pct", "yy", "dated", "accepted", "outstanding", "path"))
FY, SEL, SHARES, ST, DOCS = g["FY"], g["SEL"], g["SHARES"], g["ST"], g["DOCS"]
SOURCES = FACTS["sources"]
for sid, (acc, form, title) in ADD.items():
    DOCS[sid] = (acc, form, title, None)
    name = os.path.basename(path(sid)).split("__", 1)[1].replace(".rows.txt", ".htm")
    pub, filed = dated(acc)
    SOURCES[sid] = {"published": pub, "filed": filed, "title": title, "url": f"https://www.sec.gov/Archives/edgar/data/1135644/{acc.replace('-', '')}/{name}",
                    "supports": ""}

# ══════════════════════════════════════════════════════════════════
# 1. The 20-Fs of FY2010-FY2013: selected data, shares, income statement, history vintages
# ══════════════════════════════════════════════════════════════════
F = {"SI25": 2010, "SI30": 2011, "SI37": 2012, "SI43": 2013}
FY.update(F)
g["RANK"].extend(F)
for sid, fy in F.items():
    ls = text(sid).split("\n")
    lo = next(i for i, l in enumerate(ls) if l.startswith("Revenue |") and len(cells(l)) == 5)
    dil = line_index(sid, r"^Diluted earnings per share", lo=lo)
    SEL[sid] = {"ifrs": {"sales": five(sid, "Revenue", lo), "eps": five(sid, "Income from continuing operations", dil), "net": five(sid, "Net income", dil),
                         "income": five(sid, "Income from continuing operations", lo)}}
    m = sentence(sid, r"The number of shares outstanding at September 30, (20\d\d), .{0,30}(?:and )?\d{4} was ([\d,; and]+\d{3})")
    vals = [int(x.replace(",", "")) for x in re.findall(r"\d{3},\d{3},\d{3}", m.group(2))]
    assert int(m.group(1)) == fy and len(vals) == 5, (sid, vals)
    SHARES[sid] = {str(fy - i): v / 1e6 for i, v in enumerate(vals)}
    ST[sid] = g["stmt"](sid)
    assert all(ST[sid][str(fy - k)]["sales"] == SEL[sid]["ifrs"]["sales"][str(fy - k)] for k in range(3)), (sid, ST[sid])

SFS = r"(Siemens )?Financial Services \(SFS\)"
G10 = [("Industry", "Industry"), ("Energy", "Energy"), ("Healthcare", "Healthcare"), ("IT Solutions and Services", "Siemens IT Solutions and Services"),
       ("Financial Services", SFS)]
G11 = [("Energy", "Energy"), ("Healthcare", "Healthcare"), ("Industry", "Industry"), ("Financial Services", SFS)]
G12 = [("Energy", "Energy"), ("Healthcare", "Healthcare"), ("Industry", "Industry"), ("Infrastructure & Cities", "Infrastructure & Cities"), ("Financial Services", SFS)]
EXCL8 = g["EXCL8"]
IT_GONE = ("the {} 20-F reports Siemens' former IT services business as a discontinued operation, sold in July 2011, so its continuing operations hold none")


def vintage(sid, names, first_cell, orders, dividend, kind, why, buyback, business, more):
    fy = FY[sid]
    eps, e_id, basis, sales, s_id, shs = g["history"](fy)
    st, st0 = ST[sid][str(fy)], ST[sid][str(fy - 1)]
    gr, lo = g["groups"](sid, names, 3, first_cell)
    gr = [[n, x, c + 0.0] for n, x, c in gr]                           # no minus zero
    r0 = [round(sales[str(fy)] - sum(x[1] for x in gr), 3), round(st0["sales"] / 1000 - sum(x[1] / (1 + x[2] / 100) for x in gr), 3)]
    gr.append(["Other", r0[0], pct(r0[0], r0[1])])
    cf = line_index(sid, r"^(Net cash provided by \(used in\)|Cash flows from) operating activities—continuing operations \|")
    cfo = row(sid, r"(Net cash provided by \(used in\)|Cash flows from) operating activities—continuing operations", 0, cf)[0][0]
    capex = row(sid, r"Additions to intangible assets and property, plant and equipment(\(\d\))?", 0, cf)[0][0]
    cash = row(sid, r"Cash and cash equivalents at end of period", 0, cf)[0][0]
    tax = row(sid, r"Income tax(es| expenses)", 0, line_index(sid, r"^Revenue \| .*\|.*\|"))[0][0]
    assert -0.45 < tax / st["pretax"] < -0.15, (sid, tax)
    t = row(sid, "Total Sectors", first=orders)[0]
    t2 = [l for k in (0, 1, -1) for l in text(sid).split("\n") if re.match(rf"{t[3] + t[6] + k:,.0f} \| ", l)]      # its second block (total revenue, rounded)
    assert len(t2) == 1, (sid, t2)
    quote(sid, t2[0])
    t2 = cells("x | " + t2[0])
    op = {"sales_m": [t2[1], t2[0]], "profit_m": [t2[4], t2[3]]}
    o = row(sid, "Siemens", 0, lo, lo + 40)[0]
    m = lambda s, p: round(p / s * 100, 2)
    ids = sorted({*e_id.values(), *s_id.values(), sid}, key=lambda s: int(s[2:]))
    lab = {"ifrs": "IFRS", "us": "U.S. GAAP", "de": "German GAAP"}
    us = sorted(y for y in basis if basis[y] == "us")
    assert us[-1] == "2004" and "de" not in basis.values() and "2008" in eps
    norm_ = ("diluted earnings per share from continuing operations, each year from the latest 20-F that prints it: IFRS from FY05; U.S. GAAP for "
             + (f"FY{yy(us[0])}-FY04" if len(us) > 1 else "FY04")
             + (", continuing operations from FY03 and net income before that year, for which no 20-F prints a separate figure" if us[0] < "2003" else "")
             + "; FY08 is left out (one-off charges)" + ("; FY01 is Siemens' own figure excluding special items (€2.36 as reported)" if "2001" in eps else ""))
    i = line_index(sid, r"^Dividend paid")
    d = next(l for l in text(sid).split("\n")[i:i + 12] if l.startswith(f"{fy} |"))
    assert cells(d)[0] == dividend, (sid, d)
    quote(sid, d)
    v = {"published": SOURCES[sid]["published"], "sources": ids, "company": "Siemens Aktiengesellschaft", "exchange": "Xetra", "listed_symbol": "SIE",
         "fy_label": f"FY{yy(fy)}", "business_line": business, "eps_normalized": {y: x for y, x in eps.items() if y != "2008"}, "eps_sources": e_id,
         "eps_basis": {y: lab[b] for y, b in basis.items()}, "eps_as_published": eps, "excluded_years": {"2008": EXCL8},
         "revenue_eur_b": {y: round(x, 3) for y, x in sales.items()}, "revenue_sources": s_id,
         "revenue_label": "net sales (U.S. GAAP) to FY04, revenue (IFRS) from FY05, continuing operations as the latest 20-F prints them", "shares_m": shs,
         "margin_signal_name": "Pre-tax margin change", "prev_fy_pretax_margin": m(st["sales"], st["pretax"]),
         "prev_fy_pretax_margin_note": f"FY{yy(fy)} income from continuing operations before income taxes €{st['pretax']:,.0f}M / revenue €{st['sales']:,.0f}M ({DOCS[sid][2]})",
         "prev_fy_op_margin": m(op["sales_m"][1], op["profit_m"][1]), "prev_fy_sales_growth": pct(st["sales"], st0["sales"]), "prev_fy_orders_pct": pct(o[0], o[1]),
         "tax_rate": round(-tax / st["pretax"], 4), "tax_note": f"FY{yy(fy)} income taxes €{-tax:,.0f}M / €{st['pretax']:,.0f}M ({DOCS[sid][2]})",
         "fcf_label": f"FY{yy(fy)}", "fcf_b": round((cfo + capex) / 1000, 2),
         "fcf_note": f"net cash from operating activities, continuing operations, €{cfo:,.0f}M less additions to intangible assets and property, plant and equipment €{-capex:,.0f}M",
         "cash_b": round(cash / 1000, 2), "dividend_annual": dividend, "dividend_note": f"the FY{yy(fy)} dividend proposed to the annual meeting ({DOCS[sid][2]})",
         "cash_return_text": buyback, "groups": gr, "groups_basis": f"FY{yy(fy)} external revenue by Sector and business ({DOCS[sid][2]})", "kind": kind, "why": why,
         "theme_reads": {}, "pe_window_start": None, "normalization": norm_}
    v.update(more)
    return v


INV = [quote(s, "A key factor for Siemens, as a plant and infrastructure provider, is the trend in gross fixed investments") for s in ("SI25", "SI30")][0]
CYC = [quote(s, "This trend is heavily influenced by fluctuations in the economic cycle.") for s in ("SI25", "SI30")][0]
W1 = lambda y: f"the FY{y} 20-F says that '{INV}, one of the ways in which gross domestic product is used', and that '{CYC}'"
for s in ("SI25", "SI30"):
    quote(s, f"{INV}, one of the ways in which gross domestic product is used.")
Q12 = quote("SI37", "The timing and extent to which a Division of the Industry Sector is affected by economic cycles depends largely on the kind of business activities it conducts.")
Q13 = quote("SI43", "The Industry Sector can be strongly affected by economic cycles, because markets for some of its business activities tend to react very quickly to changes in the overall "
                    "economic environment.")
for s in F:                                                            # no offshore competition named, in any of the four
    assert not re.search(r"off-?shor[^\n.]{0,60}(outsourc|IT service|software|deliver)|(outsourc|IT service|software|deliver)[^\n.]{0,60}off-?shor", text(s), re.I), s
assert not re.search("cloud", text("SI25") + text("SI30"), re.I)
CL = {s: [quote(s, a), quote(s, "However, we also believe that this trend needs to be monitored closely, because it might bear the potential to change the competitive landscape.")]
      for s, a in (("SI37", "As one of the latest technology trends we carefully estimate the potential and relevance of cloud computing."),
                   ("SI43", "Among recent technology trends, we carefully estimate the potential and relevance of cloud computing."))}
CLOUD = {"SI30": "is read as out of scope: the FY2011 20-F nowhere contains the word cloud",
         **{s: f"is read as out of scope: Siemens sells none of the businesses it names, and the {DOCS[s][2][8:]} only watches the trend ('{a} ... {b}')" for s, (a, b) in CL.items()}}
B10 = "no share buyback in fiscal 2010"
assert row("SI25", "Purchase of common stock", first=27)[0] == [27, 0, 0, -4350]
B11 = "no share buyback in fiscal 2011"
sentence("SI30", r"Under the program, the Company originally expected to conduct share repurchases with a total volume of up to €10 billion by 2010")
_b12 = row("SI37", "Purchase of common stock", first=26)[0]
assert _b12 == [26, -1721, 0, 0]                                       # fiscal 2012, 2011, 2010
sentence("SI37", r"completed this share buyback program in November 2012")
B12 = "€1.72 billion of shares bought back in fiscal 2012, under a programme of up to €3 billion completed in November 2012"
_b13 = sentence("SI43", r"Outlays for Siemens publicly announced share buybacks \(excluding incidental transaction charges\) during fiscal 2013 totaled €(1\.152) billion")
sentence("SI43", r"In November 2013, we announced a new share buyback program\. We intend to repurchase shares of up to €4 billion in volume within the next up to 24 months\.")
B13 = "€1.15 billion of shares bought back in fiscal 2013, and a new programme of up to €4 billion within up to 24 months, announced in November 2013"
BL3 = "electronics and electrical engineering: industry, energy and healthcare"
BL4 = "electronics and electrical engineering: industry, energy, healthcare and infrastructure"
AFF = "ties its business to economic cycles"
V10 = vintage("SI25", G10, r"^Industry \| 34,908", 77902, 2.70, "CYCLICAL", W1(2010), B10, BL3, {})
V11 = vintage("SI30", G11, r"^Industry \| 37,594", 85476, 3.00, "CYCLICAL", W1(2011), B11, BL3, {"theme_reads": {"CLOUD": CLOUD["SI30"]}, "it_services": IT_GONE.format("FY2011")})
V12 = vintage("SI37", G12, r"^Energy \| 26,881", 77822, 3.00, "CYCLICAL", f"the FY2012 20-F says that '{Q12}'", B12, BL4,
              {"theme_reads": {"CLOUD": CLOUD["SI37"]}, "it_services": IT_GONE.format("FY2012"), "cycle_words": AFF})
V13 = vintage("SI43", G12, r"^Energy \| 28,797", 83057, 3.00, "CYCLICAL", f"the FY2013 20-F says that '{Q13}'", B13, BL4,
              {"theme_reads": {"CLOUD": CLOUD["SI43"]}, "it_services": IT_GONE.format("FY2013"), "cycle_words": AFF})
for s in ("SI30", "SI37", "SI43"):
    assert re.search(r"Siemens IT Solutions and Services[^.]{0,200}discontinued operations", norm(text(s))), s
sentence("SI30", r"On July 1, 2011[^.]{0,200}\.")

# the four Sectors of 2011-12-02: a vintage of its own day for the segment lines (total revenue: it prints no external revenue), nothing else moves
V11B = copy.deepcopy(V11)
quote("SI31", "Munich, December 2, 2011")
_g = []
for n in ("Energy", "Healthcare", "Industry", "Infrastructure & Cities"):
    c = row("SI31", n, 0)[0]                                           # orders: four quarters, FY2011, FY2010; revenue likewise
    assert len(c) == 12 and abs(sum(c[6:10]) - c[10]) < 2.5, (n, c)
    _g.append([n, round(c[10] / 1000, 3), pct(c[10], c[11])])
_t, _p = row("SI31", "Total Sectors", 0)[0], row("SI31", "Total Sectors", 1)[0]
assert abs(sum(x[1] for x in _g) - _t[10] / 1000) < 0.002 and len(_p) == 6
V11B.update(published=SOURCES["SI31"]["published"], sources=V11["sources"] + ["SI31"], groups=sorted(_g, key=lambda x: -x[1]), business_line=BL4,
            groups_basis="FY11 total revenue of the four new Sectors, intersegment revenue included (6-K of 2011-12-02)", prev_fy_op_margin=round(_p[4] / _t[10] * 100, 2))
FACTS["history_vintages"] += [V10, V11, V11B, V12, V13]

# the one-off test of each year, on its own reports
sentence("SI24", r"€1\.204 billion")
sentence("SI25", r"pre-tax impairment charges of €1\.204 billion at our diagnostics business and pre-tax charges of €460 million related to the strategic reorientation of Siemens IT "
                 r"Solutions and Services")
sentence("SI25", r"Corporate items included expenses of €310 million related to special remuneration")
sentence("SI30", r"excluding the net positive effect of €1\.0 billion related to Areva that lifted income to €7\.0 billion in fiscal 2011")
sentence("SI37", r"an equity investment loss of €741 million associated with NSN")
sentence("SI42", r"including €1\.276 billion in charges related to “Siemens 2014\.”")
assert 1204 + 460 + 310 < SEL["SI25"]["ifrs"]["income"]["2010"] and 741 < SEL["SI37"]["ifrs"]["income"]["2012"] and 1276 < SEL["SI43"]["ifrs"]["income"]["2013"]
assert 2 * (SEL["SI30"]["ifrs"]["income"]["2011"] - 1000) > SEL["SI30"]["ifrs"]["income"]["2011"]
FACTS["one_off_tests"].update({
    "2010": "impairment charges of €1,204M at Diagnostics, €460M of charges at Siemens IT Solutions and Services and €310M of special remuneration, before tax, against €4,112M: kept",
    "2011": "a net positive effect of €1.0 billion related to Areva, of €7,011M: kept",
    "2012": "an equity investment loss of €741M at Nokia Siemens Networks, against €5,184M: kept",
    "2013": "€1,276M of charges, before tax, of the 'Siemens 2014' programme, against €4,212M: kept"})

# ══════════════════════════════════════════════════════════════════
# 2. The prints
# ══════════════════════════════════════════════════════════════════
PR = {"SI21": (2010, 1, "January 26, 2010"), "SI22": (2010, 2, "April 29, 2010"), "SI23": (2010, 3, "July 29, 2010"), "SI24": (2010, 4, "November 11, 2010"),
      "SI26": (2011, 1, "January 25, 2011"), "SI27": (2011, 2, "May 4, 2011"), "SI28": (2011, 3, "July 28, 2011"), "SI29": (2011, 4, "November 10, 2011"),
      "SI32": (2012, 1, "January 24, 2012"), "SI33": (2012, 2, "April 25, 2012"), "SI34": (2012, 3, "July 26, 2012"), "SI36": (2012, 4, "November 8, 2012"),
      "SI38": (2013, 1, "January 23, 2013"), "SI39": (2013, 2, "May 2, 2013"), "SI40": (2013, 3, "July 31, 2013"), "SI42": (2013, 4, "November 7, 2013")}
HOUR = [(r"(?:Beginning today at|Today beginning at) (0?[79]:\d\d a\.m\. CES?T), the (press|telephone) conference", "{1} conference 'today' at {0}, before the open"),
        (r"Starting today at (9\.00 a\.m\. CET), we will provide a live video webcast of the annual press conference", "annual press conference 'today at {0}', at the open"),
        (r"Siemens will publish its figures for the third quarter of fiscal 2013 (today at around 12:00) and not as originally planned on August 1st of 2013",
         "an announcement of the day: 'today at around 12:00', during the session")]
isoday = lambda s: dt.datetime.strptime(s, "%B %d, %Y").date().isoformat()


def organic(sid, w):
    """The quarter's revenue growth adjusted for portfolio and currency translation effects, as the release prints it."""
    if sid == "SI21":
        return -float(sentence(sid, r"On an organic basis, excluding currency translation and portfolio effects, revenue declined (\d+)% ").group(1))
    quote(sid, "Adjusted for portfolio and currency translation effects")
    if sid == "SI22":                                                  # the figure stands only in the release's picture of its key figures, read by eye:
        with open(os.path.join(D, "other", DOCS[sid][0], "GRAPHIC__f03319f0331901.jpg"), "rb") as fh:
            assert hashlib.sha256(fh.read()).hexdigest() == PICTURE    # "Revenue | 18,227 | 18,955 | (4)% | (4)%"
        DOCS["check"] = ("0000950123-10-042522", "6-K", "Siemens interim report for the first half of FY2010", None)      # a later filing: a check, no source
        quote("check", "On an organic basis, excluding the net effect of currency translation and portfolio transactions, revenue declined 4%")
        return -4.0
    v = row(sid, "Revenue", first=w[2])[0]
    assert v[:2] == w[2:4] and abs(v[2] - pct(*v[:2])) <= 0.51, (sid, v)
    return v[3]


for sid, (fy, q, day) in PR.items():
    d = isoday(day)
    quote(sid, day)
    acc_day = accepted(DOCS[sid][0]).date().isoformat()
    assert acc_day == d or (sid == "SI24" and acc_day == "2010-11-12"), (sid, acc_day)
    SOURCES[sid]["published"] = d
    SOURCES[sid]["filed"] = f"released {d}; 6-K accepted {accepted(DOCS[sid][0]):%Y-%m-%d %H:%M} German time"
    hour = None
    for rx, form in HOUR:
        m = re.search(rx, norm(text(sid)))
        if m:
            quote(sid, m.group(0))
            hour = form.format(*m.groups())
            break
    assert hour, (sid, "no evidence of the hour")
    seg = next(l for l in text(sid).split("\n") if re.match(r"Siemens \| [\d,]+ \| [\d,]+ \| [\d,]+ \| [\d,]+ \| — \| — \|", l))
    quote(sid, seg)
    w = cells(seg)
    assert w[2:4] == w[6:8]
    ts = [l for l in text(sid).split("\n") if re.match(r"Total Sectors \| [\d,]+ \| [\d,]+ \| [\d,]+ \| [\d,]+ \| [\d,]+ \| [\d,]+ \| [\d,]+ \| [\d,]+ \| [\d,]+ \| [\d,]+ \|", l)]
    quote(sid, ts[0])                                                  # the segment table of the quarter; a second one holds the year to date
    t = cells(ts[0])
    assert abs(t[2] + t[4] - t[6]) < 2.5 and abs(t[3] + t[5] - t[7]) < 2.5, (sid, t)
    lab_p = r"Income( \(loss\))? from continuing operations before income taxes"
    gp = row(sid, "Gross profit")[0][:2]
    p, i_p = row(sid, lab_p)
    assert p[:2] == w[8:10], (sid, "pre-tax", p[:2], w[8:10])
    dil = line_index(sid, r"^Diluted earnings per share", lo=i_p)
    e = row(sid, r"Income( \(loss\))? from continuing operations", 0, dil)[0]
    inc = row(sid, r"Income( \(loss\))? from continuing operations", 0, i_p)[0]
    raw = {"orders_m": w[0:2], "sales_m": w[2:4], "op_sales_m": t[6:8], "op_profit_m": t[8:10], "gross_m": gp, "pretax_m": p[:2], "income_m": inc[:2]}
    mg = lambda a, b: [a[0] / b[0] * 100, a[1] / b[1] * 100]
    om, gm, pm = mg(raw["op_profit_m"], raw["op_sales_m"]), mg(gp, raw["sales_m"]), mg(p[:2], raw["sales_m"])
    k = next((l for l in text(sid).split("\n") if l.startswith("in % of revenue (Total Sectors)")), None)      # two releases carry their key figures as a picture
    assert k or sid in ("SI21", "SI22"), sid
    if k:
        quote(sid, k)
        assert all(abs(float(a) - b) < 0.051 for a, b in zip(re.findall(r"([\d.]+)%", k), om)), (sid, k, om)
    org = organic(sid, w)
    m = re.search(r"weighted average shares outstanding \(basic\) \(in thousands\) (?:for the \w+ quarter )?amounted to ([\d,]+)", norm(text(sid)))
    if m:
        quote(sid, m.group(0))
        sh, basis = round(int(m.group(1).replace(",", "")) / 1000, 3), f"basic weighted average of the quarter ({DOCS[sid][2]})"
        assert "quarter" in m.group(0)
    else:
        assert sid == "SI21"
        sh, basis = round(outstanding(sid), 3), f"outstanding at the quarter's end ({DOCS[sid][2]})"
    nq, nfy = (q + 1, fy) if q < 4 else (1, fy + 1)
    pr = {"quarter": f"Q{q} FY{yy(fy)}", "fy": fy, "q": q, "published": d, "source": sid, "release": f"released {d}", "release_time": hour, "raw": raw,
          "sales_b": round(w[2] / 1000, 3), "sales_pct": pct(*w[2:4]), "orders_pct": pct(*w[0:2]), "op_name": "Total Sectors profit",
          "op_margin": round(om[0], 2), "op_margin_bp": round((om[0] - om[1]) * 100, 1), "gross_margin": round(gm[0], 2), "gross_margin_bp": round((gm[0] - gm[1]) * 100, 1),
          "pretax_margin": round(pm[0], 2), "pretax_margin_bp": round((pm[0] - pm[1]) * 100, 1), "eps_q": e[0], "eps_q_prior": e[1], "shares_m": sh, "shares_basis": basis,
          "organic_pct": org, "organic_note": f"revenue {org:+g}% adjusted for portfolio and currency translation effects, as the release prints it ({pct(*w[2:4]):+.1f}% as reported)",
          "factors_note": f"orders €{w[0] / 1000:.2f}B against €{w[1] / 1000:.2f}B, book-to-bill {w[0] / w[2]:.2f}; Total Sectors profit €{t[8]:,.0f}M against €{t[9]:,.0f}M",
          "next_print": f"Q{nq} FY{yy(nfy)} print (the release gives no date)"}
    if q == 4:                                                         # the full year's actuals, until the 20-F
        yp, yi, ye = p[2:4], inc[2:4], e[2:4]
        ys = row(sid, "Revenue", 0, line_index(sid, r"^CONSOLIDATED STATEMENTS OF INCOME"), first=w[2])[0][2:4]
        yt = row(sid, r"Income tax(es| expenses)", 0, i_p)[0][2:4]
        assert abs(yp[0] + yt[0] - yi[0]) < 1.5
        yo = next(cells(l) for l in text(sid).split("\n") if re.match(r"(New orders|Orders) \|", l) and len(cells(l)) == 8 and quote(sid, l))[4:6]
        quote(sid, ts[1])
        yv = cells(ts[1])
        fseg = [cells(l) for l in text(sid).split("\n") if re.match(r"Siemens \| [\d,]+ \| [\d,]+ \| [\d,]+ \| [\d,]+ \| — \| — \|", l)][1]
        assert fseg[0:4] == [*yo, *ys] and abs(yv[2] + yv[4] - yv[6]) < 2.5, (sid, fseg[:4], yo, ys)
        end = outstanding(sid)
        rep = next(s for s in F if F[s] == fy)
        assert abs(end - SHARES[rep][str(fy)]) < 0.01, (sid, end)
        dv = sentence(sid, r"Siemens proposes a dividend of €(\d\.\d\d) per share")
        pr["fy_actual"] = {"fy": fy, "fy_label": f"FY{yy(fy)}", "eps_normalized": ye[0], "excluded": None,
                           "normalization_note": f"FY{yy(fy)} diluted €{ye[0]:.2f} from continuing operations as the release prints it", "revenue_eur_b": round(ys[0] / 1000, 3),
                           "shares_m": round(end, 3), "pretax_margin": round(yp[0] / ys[0] * 100, 2),
                           "pretax_margin_note": f"FY{yy(fy)} income from continuing operations before income taxes €{yp[0]:,.0f}M / revenue €{ys[0]:,.0f}M ({DOCS[sid][2]})",
                           "op_margin": round(yv[8] / yv[6] * 100, 2), "sales_growth": pct(*ys), "orders_pct": pct(*yo), "income_m": yi[0], "tax_rate": round(-yt[0] / yp[0], 4),
                           "tax_note": f"FY{yy(fy)} income taxes €{-yt[0]:,.0f}M / €{yp[0]:,.0f}M", "dividend_annual": float(dv.group(1)),
                           "dividend_note": f"the FY{yy(fy)} dividend Siemens proposes ({DOCS[sid][2]})"}
        assert ye[0] == SEL[rep]["ifrs"]["eps"][str(fy)], (sid, "the 20-F prints another EPS")
    FACTS["prints"].append(pr)

# ══════════════════════════════════════════════════════════════════
# 3. The outlooks. A figure for the income from continuing operations sets EPS; words and one-sided bounds do not (the last figure stands)
# ══════════════════════════════════════════════════════════════════
UP = ("We expect Total Sectors profit for fiscal 2010 above the prior-year level of €7.466 billion. This increase from our earlier guidance of €6.0 to €6.5 billion correspondingly "
      "raises our expectation for after-tax growth in income from continuing operations.")
BOUND = "a one-sided bound, which sets no figure for EPS, and no figure for revenue"
G20 = r"an increase of approximately (20)% in income from continuing operations compared to €(2\.457) billion in the prior year"
R35 = r"We further anticipate income from continuing operations to exceed reported fiscal 2010 results by at least 25% to 35%"
A75 = "We further anticipate income from continuing operations to be at least €7.5 billion."
grow = lambda sid, rx, lo, hi, base: {"income_growth": (lo + hi) / 2, "income_growth_range": [lo, hi], "income_base_m": base, "income_quote": sentence(sid, rx).group(0)}
level = lambda sid, rx, lo, hi: {"income_lo_m": lo, "income_hi_m": hi, "income_quote": sentence(sid, rx).group(0)}
inc10 = next(p["fy_actual"]["income_m"] for p in FACTS["prints"] if p["quarter"] == "Q4 FY10")
g20 = sentence("SI21", G20)
assert (float(g20.group(1)), float(g20.group(2))) == (20.0, 2.457) and inc10 == 4112
O = [(2010, "SI21", "we expect only a mid-single-digit percentage decline in organic revenue in fiscal 2010",
      {"income_growth": 20.0, "income_base_m": 2457.0, "income_quote": g20.group(0)}),
     (2010, "SI22", UP, {"reading": "words: no new figure for the income, and no figure for revenue"}),
     (2010, "SI23", UP, {"reading": "words: no new figure for the income, and no figure for revenue"}),
     (2011, "SI24", "we expect revenue to return to moderate organic growth", grow("SI24", R35, 25.0, 35.0, inc10)),
     (2011, "SI26", "we expect revenue to return to moderate organic growth", grow("SI26", R35, 25.0, 35.0, inc10)),
     (2011, "SI27", A75, {"reading": BOUND}),
     (2011, "SI28", A75, {"reading": BOUND}),
     (2012, "SI29", "We set our goal for fiscal 2012 income from continuing operations based on the high level we achieved in the prior year, excluding the net positive effect of €1.0 billion "
                    "related to Areva that lifted income to €7.0 billion in fiscal 2011.", {}),
     (2012, "SI33", "For fiscal 2012 we confirm our expectations of moderate organic revenue growth compared to fiscal 2011, and orders again exceeding revenues for a book-to-bill above 1.",
      level("SI33", r"Challenges, mostly in our power transmission business, impact the level of income from continuing operations we originally expected to achieve in fiscal 2012, "
                    r"€6\.0 billion, by an estimated €0\.6 to €0\.8 billion", 5200.0, 5400.0)),
     (2012, "SI34", "For fiscal 2012 we expect moderate organic revenue growth compared to fiscal 2011, and a book-to-bill around one.",
      level("SI34", r"it has become clearly more ambitious to reach the range of our mid-year outlook of €5\.2 to €5\.4 billion in income from continuing operations", 5200.0, 5400.0)),
     (2013, "SI36", "we expect moderate order growth and revenue approaching the level of fiscal 2012, both on an organic basis",
      level("SI36", r"We expect income from continuing operations in the range from €4\.5 to €5\.0 billion", 4500.0, 5000.0)),
     (2013, "SI39", "we now anticipate a moderate decline in revenue on an organic basis compared to the prior year",
      level("SI39", r"we expect income from continuing operations in fiscal 2013 to approach the low end of our original expectation, €4\.5 billion, before impacts related to legal and "
                    r"regulatory matters and significant portfolio effects which we expect to burden income by up to €0\.5 billion due primarily to the solar business", 4500.0, 4500.0)),
     (2013, "SI40", "we expect clear order growth and a moderate decline in revenue compared to the prior year, both on an organic basis",
      level("SI40", r"we expect income from continuing operations of €4\.0 billion in fiscal 2013 including the solar business and NSN", 4000.0, 4000.0)),
     (2014, "SI42", "Assuming that revenue on an organic basis remains level year-over-year, we expect basic earnings per share (Net Income) for fiscal 2014 to grow by at least 15% from €5.08 "
                    "in fiscal 2013.", {"reading": BOUND})]
for sid in ("SI32", "SI38"):                                           # the two releases of a January with no outlook at all
    assert not re.search(r"\n\s*Outlook|[Ww]e (still |continue to )?(expect|anticipate)", text(sid)), sid
for fy, sid, words, extra in O:
    quote(sid, words)
    q = next(f"Q{x['q']} FY{yy(x['fy'])} release" for x in FACTS["prints"] if x["source"] == sid)
    FACTS["guides"].append({"fy": fy, "published": SOURCES[sid]["published"], "source": sid, "doc": q, "words": words, **extra})

# ══════════════════════════════════════════════════════════════════
# 4. The share buyback of 2012, the new one of 2013, and the OSRAM spin-off
# ══════════════════════════════════════════════════════════════════
quote("SI35", "Munich, August 2, 2012")
sentence("SI35", r"has adopted today with the approval of the Supervisory Board a share repurchase of up to Euro 3 billion to be executed by December, 30 of 2012 at the latest")
SOURCES["SI35"].update(published="2012-08-02", filed=f"released 2012-08-02; 6-K accepted {accepted(DOCS['SI35'][0]):%Y-%m-%d %H:%M} German time")
sentence("SI42", r"Siemens AG plans to carry out a share buyback of up to €4 billion in volume within the next up to 24 months")
FACTS["events"] += [
    {"published": "2012-08-02", "source": "SI35", "theme": None, "kind": "share buyback", "text": "a share buyback of up to €3 billion by the end of December 2012, announced on 2 August 2012"},
    {"published": SOURCES["SI42"]["published"], "source": "SI42", "kind": "share buyback",
     "theme": None, "text": "a share buyback of up to €4 billion within up to 24 months, announced on 7 November 2013"}]
ratio = sentence("SI41", r"for every ten \(10\) no-par value registered shares of Siemens AG .{0,120}? one \(1\) no-par value registered Share of OSRAM Licht AG")
sentence("SI41", r"on \(the evening of\) July 5, 2013")
FACTS["distributions"].append({
    "published": SOURCES["SI41"]["published"], "effective": "2013-07-08", "yahoo_factor": g["FACTORS"]["2013-07-08"], "source": "SI41", "kind": "spin-off",
    "note": ("the spin-off of 80.5% of OSRAM Licht: one OSRAM Licht share 'for every ten (10)' Siemens shares held on the evening of 5 July 2013, first trading day 8 July 2013; it is not a "
             "split, so the closes before that day stay as traded, OSRAM included, and no per-share fact is restated")})
quote("SI41", "for every ten (10)")

# ══════════════════════════════════════════════════════════════════
# 5. The price basis: the full calendar years 2009-2012 and the 20-Fs' single closes
# ══════════════════════════════════════════════════════════════════
pb = FACTS["price_basis"]
for y, sid in ((2009, "SI25"), (2010, "SI30"), (2011, "SI37"), (2012, "SI43")):
    v = row(sid, str(y), 0, line_index(sid, r"^Annual highs and lows"))[0][:2]
    c = [x for d, x in AS_TRADED.items() if d[:4] == str(y)]
    assert abs(max(c) - v[0]) < 0.011 and abs(min(c) - v[1]) < 0.011, (y, v, max(c), min(c), "the SIE.DE closes are not the traded ones")
    pb["yearly_close_high_low"][str(y)] = {"high": v[0], "low": v[1], "source": sid}
for sid in F:
    m = sentence(sid, r"On (\w+ \d+, \d{4}), the closing sale price per Siemens AG common share on Xetra was €([\d.]+\d)")
    d = isoday(m.group(1))
    assert abs(AS_TRADED[d] - float(m.group(2))) < 0.006, (sid, d, AS_TRADED[d])
    pb["single_closes"][d] = {"close": float(m.group(2)), "source": sid}
assert len(pb["single_closes"]) == 12

SUP = {"SI31": "orders, revenue and profit of FY2011 and FY2010 by the four new Sectors", "SI35": "the share buyback of up to €3 billion",
       "SI41": "the allotment ratio of the OSRAM Licht shares and its record date"}
for sid in ADD:
    SOURCES[sid]["supports"] = SUP.get(sid) or ("selected financial data, income statement, segment totals, shares outstanding, share prices" if sid in F else
                                                "key figures, segment information, income statement of the quarter" + (
                                                    "" if sid in ("SI32", "SI38") else ", outlook"))
FACTS["_doc_2010_2013"] = "2010-2013 appended by retro/generators/sie/gen_sie_2010.py; the facts above it are gen_sie.py's, unchanged."
base = json.loads(g["out"])                                            # every earlier fact unchanged
assert all(FACTS["sources"][k] == v for k, v in base["sources"].items()) and FACTS["rule_t"] == base["rule_t"]
for k in ("history_vintages", "prints", "guides"):
    assert FACTS[k][:len(base[k])] == base[k], k
out = json.dumps(FACTS, ensure_ascii=False, indent=1) + "\n"
with open(os.path.join(D, "checklist_sie.json"), "w", encoding="utf-8") as fh:
    json.dump(g["CHECKLIST"], fh, ensure_ascii=False, indent=1)
if CHECK:
    print("identical" if open(OUT, encoding="utf-8").read() == out else "DIFFERS")
else:
    with open(OUT, "w", encoding="utf-8") as fh:
        fh.write(out)
    print(f"{OUT}: {len(SOURCES)} sources, {len(FACTS['history_vintages'])} vintages, {len(FACTS['prints'])} prints, {len(FACTS['guides'])} outlooks, "
          f"{sum(map(len, g['CHECKLIST'].values()))} quoted lines")
