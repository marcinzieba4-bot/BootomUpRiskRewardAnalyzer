#!/usr/bin/env python3
"""Extend retro/facts/TGT.json (Target Corporation, NYSE: TGT, CIK 27419) with 2018-2021 from the company's own filings.

The committed 2008-2017 sheet is the base: every fact published by 2017-12-31 is taken from the sheet on disk and must hash to OLD_SHA, the
sheet gen_tgt_2014.py writes, so no earlier fact can change. The new facts are only appended, with gen_tgt.py's readers (its helper part is
run in memory): each figure from its own labelled row, every rate computed, every quoted sentence asserted in its own filing word for word
and written to <dir>/checklist_tgt_2018.json. No filing accepted after 2021-12-31 is read. The downloads (keep them outside the repository):

    python3 retro/tools/edgar.py index 27419 <dir>
    python3 retro/tools/edgar.py fetch 27419 <dir> --from 2018-01-01 --to 2021-12-31 --forms 8-K 8-K/A 10-Q 10-Q/A 10-K 10-K/A 424B2
    python3 retro/tools/edgar.py fetch 27419 <dir> --from 2011-01-01 --to 2014-12-31 --forms 10-K

    python3 -I retro/generators/tgt/gen_tgt_2018.py --filings <dir> [--out retro/facts/TGT.json] [--check]
    python3 -I retro/tools/verbatim.py <dir>/checklist_tgt_2018.json
"""
import copy
import datetime as dt
import hashlib
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
OLD_SHA = "9e3fccabd1a8ecf1a160b189e17d2e21855d9d92985b678a793d546fa5eb096e"
START, END = "2018-01-01", "2021-12-31"
with open(os.path.join(HERE, "gen_tgt.py"), encoding="utf-8") as _fh:
    _head = _fh.read().split("# ── sources: the annual reports")[0]
g = {"__file__": os.path.join(HERE, "gen_tgt.py"), "__name__": "gen_tgt", "__doc__": __doc__}
exec(compile(_head, g["__file__"], "exec"), g)
g["CUT"] = END                                   # pub() refuses a filing that counts from a later day
A, SP, path, text, quote, num, src, SOURCES, CHECK, pct1, chart, off, _q = (g[k] for k in (
    "A", "SP", "path", "text", "quote", "num", "src", "SOURCES", "CHECK", "pct1", "chart", "off", "_q"))
NAME = "Target Corporation"
dump = lambda o: json.dumps(o, ensure_ascii=False, indent=1) + "\n"
DOC = (" 2018-2021 (gen_tgt_2018.py) only appends; a vintage from a recast 8-K keeps the 10-K's words on online retailing ('events_from'), 'card_m' in a print's raw figures is the second "
       "revenue line (other revenue from Q1 FY18), and a guide with 'withdrawn' voids those fields of its year's earlier guides.")
with open(os.path.join(os.path.dirname(os.path.dirname(HERE)), "facts", "TGT.json"), encoding="utf-8") as fh:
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
        elif k == "price_check_usd":
            x = {i: v for i, v in x.items() if int(i[2:6]) <= 2016}
        o[k] = x
    return o


OLD = cut_back(F)
assert hashlib.sha256(dump(OLD).encode()).hexdigest() == OLD_SHA, "the 2008-2017 facts differ from the committed 2008-2017 sheet"
F = copy.deepcopy(OLD)
r1 = lambda s: re.sub(r"\s+", " ", s).strip()
OPS, POS = r"^Consolidated Statements? of Operations", r"^Consolidated Statements? of Financial Position"
FN = r"( \(\w\))?"                               # a footnote mark after a label
CONT = r"( from continuing operations)?"
EBT, OLD_EBIT = f"Earnings{CONT} before income taxes", f"Earnings{CONT} before interest expense and income taxes"
CASH = r"Cash and cash equivalents(, including .*)?"
OCF = "Cash provided by operating activities—continuing operations"
LAST = []


def cells(p, label, after=None, nth=0):
    """the row's cells after its label (`after`: a line's pattern or its number), a split '(3.8 | )%' joined; the row goes to the checklist"""
    lines = text(p)[2]
    i0 = after if isinstance(after, int) else next(i for i, x in enumerate(lines) if re.search(after, x)) + 1 if after else 0
    hits = [r1(z) for z in lines[i0:] if "|" in z and re.fullmatch(label, r1(z.split("|")[0]))]
    assert len(hits) > nth, (os.path.basename(p), label, after)
    x = hits[nth]
    CHECK.setdefault(p, []).append(x)
    LAST.append(x)
    return [c.strip() for c in re.sub(r"\((\d[\d.,]*) \| \)( ?%)", r"(\1)%", x).split("|")[1:]]


def figs(p, label, n, after=None, nth=0):
    """the n figures of a row that holds nothing else"""
    v = [num(c) for c in cells(p, label, after, nth)]
    assert len(v) == n, (os.path.basename(p), label, v)
    return v


def pct(c):
    """a published percentage: '3.8%', '(2.5)%', '—%'"""
    s = c.replace("%", "").strip()
    return 0.0 if s in ("—", "–", "-") else num(s) + 0.0


# ── the vintages: the FY2017 to FY2020 10-Ks, and two 8-Ks that recast earlier years for the new accounting standards ────────
K = {}
for y, sid, acc in ((2017, "TG104", "0000027419-18-000010"), (2018, "TG105", "0000027419-19-000006"), (2019, "TG106", "0000027419-20-000008"), (2020, "TG107", "0000027419-21-000010")):
    src(sid, acc, f"{NAME} FY{y} 10-K", f"history vintage FY{y} ({y - (4 if y < 2020 else 2)}-{y}); " + ("the dividend; " if y < 2020 else "") + "the 'why'; its words on online retailing")
    K[y] = (sid, path(acc, "10-K__*.rows.txt"))
FIRST = {}                                       # the first year's diluted shares: the last 10-K that reports the year in its three-year statement of operations
for sid, y in (("TG41", 2008), ("TG42", 2009), ("TG43", 2010), ("TG76", 2011)):
    p = path(OLD["sources"][sid]["url"].split("/")[-1][:-4], "10-K__*.rows.txt")
    hits = [r1(x) for x in text(p)[2] if re.fullmatch(r"Diluted \| \d{3}\.\d \| \d{3}\.\d \| \d{3}\.\d", r1(x))]
    assert len(set(hits)) == 1, (sid, hits)
    CHECK.setdefault(p, []).append(hits[0])
    FIRST[y] = (float(hits[0].split("|")[3]), sid)
ADJ = {2017: (4.71, 5.01, 4.69), 2018: (5.39, 4.69, 5.00), 2019: (6.39, 5.39, 4.69), 2020: (9.42, 6.39, 5.39)}     # the company's adjusted EPS in each 10-K, asserted below
ST = r"^Sales \| [\d,]+ \| [\d,]+ \| [\d,]+$"     # the statement of operations' sales row: three figures, no change columns


def vint(y, whyq, tail, capital, repo, norm, ends):
    sid, p = K[y]
    prev = F["history_vintages"][-1]
    fl, k10 = f"FY{y % 100:02d}", f"FY{y} 10-K"
    lines = [r1(x) for x in text(p)[2]]
    st = next(i for i, x in enumerate(lines) if re.match(ST, x))        # the statement's first line
    sa, cg, ebt, tax, ni, dil = (figs(p, lab, 3, after=st) for lab in ("Sales", "Cost of sales" + FN, EBT, "Provision for income taxes", "Net interest expense", "Diluted"))
    e3 = figs(p, "Continuing operations", 3, after=st, nth=1)
    if y == 2017:
        rv, ebit = sa, figs(p, OLD_EBIT, 3, after=st)
    else:                                        # earnings before interest and taxes on the new statement: operating income less net other expense, as in the company's own reconciliation
        rv, oi, no = (figs(p, lab, 3, after=st) for lab in ("Total revenue", "Operating income", r"Net other \(income\) / expense"))
        ebit = [a - b for a, b in zip(oi, no)]
        assert num(cells(p, "EBIT")[0]) == ebit[0], y
    assert abs(ebit[0] - ni[0] - ebt[0]) < 1.5, y
    if y < 2020:                                 # the selected financial data: five years; the FY2020 10-K has none, its statement gives three
        n, r = 5, figs(p, "Sales" if y == 2017 else "Total revenue", 5)
        e = figs(p, "Continuing operations", 5, nth=2)
        assert r[:3] == rv and e[:3] == e3, y
    else:
        n, r, e = 3, rv, e3
    a3 = tuple(num(c) for c in cells(p, "Adjusted diluted earnings per share")[:3])
    assert a3 == ADJ[y], (y, a3)
    o = {k: {} for k in ("eps_gaap", "eps_normalized", "eps_sources", "revenue_usd_b", "revenue_sources", "diluted_shares_m", "shares_sources")}
    for yy in range(y - 9, y + 1):               # each year from the latest 10-K that reports it, the adjusted EPS from the latest that publishes it
        s, k = str(yy), y - yy
        if k < n:
            o["eps_gaap"][s], o["revenue_usd_b"][s], o["revenue_sources"][s] = e[k], round(r[k] / 1000, 3), sid
        else:
            for f in ("eps_gaap", "revenue_usd_b", "revenue_sources"):
                o[f][s] = prev[f][s]
        o["eps_normalized"][s], o["eps_sources"][s] = (a3[k], sid) if k < 3 else (prev["eps_normalized"][s], prev["eps_sources"][s])
    sh, s0 = FIRST[y - 9]
    o["diluted_shares_m"] = {str(y - 9): sh, str(y): dil[0]}
    o["shares_sources"] = {str(y - 9): s0, str(y): sid}
    cf, cx = figs(p, OCF, 3)[0], -figs(p, "Expenditures for property and equipment", 3)[0]
    ca = figs(p, CASH, 2)[0]
    t = next(x for x in lines if re.fullmatch(r"Total \| 1,\d{3} \| \d{3},\d{3}", x))
    CHECK[p].append(t)
    comps = pct(cells(p, "Comparable sales change")[0])
    quote(p, "Our fiscal year ends on the Saturday nearest January 31.")
    for q in ends:
        quote(p, q[1])
    if y < 2020:
        dv = next(x for x in lines if re.match(r"Dividends declared per share \| ", x) and x.count("|") == 10)
        CHECK[p].append(dv)
        rate = num(dv.split("|")[7])             # the fourth quarter's, this year's column
        div = {"dividend_annual": round(rate * 4, 2), "dividend_note": f"${rate * 4:.2f} a year: ${rate:.2f} declared in the last quarter of {fl} ({k10})"}
    else:                                        # the FY2020 10-K prints no quarterly rate: the last declared one stands
        d = F["dividends"][-1]
        div = {"dividend_annual": round(d["quarterly"] * 4, 2), "dividend_note": d["note"], "dividend_published": d["published"]}
    srcs = [sid] + [s for s in sorted({*o["eps_sources"].values(), *o["revenue_sources"].values(), *o["shares_sources"].values()} - {sid}, key=lambda s: -int(s[2:]))]
    if y == 2017:
        groups = [["Sales", round(rv[0] / 1000, 3), pct1(rv[1], rv[0])]]
    else:
        ot = figs(p, "Other revenue", 3, after=st)
        assert abs(sa[0] + ot[0] - rv[0]) < 1.5
        groups = [[n_, round(x[0] / 1000, 3), pct1(x[1], x[0])] for n_, x in (("Sales", sa), ("Other revenue", ot))]
    F["history_vintages"].append({"published": SOURCES[sid]["published"], "sources": srcs, "company": NAME, "exchange": "NYSE", "fy_label": fl,
         "why": "Target: " + "; ".join(f"'{quote(p, s)}'" for s in whyq) + f" (the {k10}'s own words): {tail}, whose demand follows consumer spending by its own account",
         "why_theme_tail": True, "fiscal_year_ends": {a: b for a, _, b in ends}, **o, "normalization": norm, "pe_window_start": None, "margin_signal_name": "Operating margin change",
         "prev_fy_op_margin": round(ebit[0] / rv[0] * 100, 2), "prev_fy_op_margin_note": f"{fl} earnings before interest and taxes ${ebit[0]:,.0f}M / total revenues ${rv[0]:,.0f}M ({k10})",
         "prev_fy_gross_margin": round((sa[0] - cg[0]) / sa[0] * 100, 2), "prev_fy_sales_growth": pct1(rv[1], rv[0]), "prev_fy_comps": comps,
         "prev_fy_stores": f"{int(num(t.split('|')[1])):,} stores", "tax_rate": round(tax[0] / ebt[0], 4),
         "tax_note": f"{fl} effective rate: provision ${tax[0]:,.0f}M / pre-tax earnings ${ebt[0]:,.0f}M ({k10})",
         "net_interest_b": round(ni[0] / 1000, 3), "net_interest_note": f"{fl} net interest expense ({k10})", "fcf_b": round((cf - cx) / 1000, 3), "fcf_label": fl,
         "fcf_note": f"cash provided by operations (continuing) ${cf:,.0f}M less expenditures for property and equipment ${cx:,.0f}M", "cash_b": round(ca / 1000, 3),
         "cash_return_text": capital, "capital_quote": quote(p, repo), "business_line": "Target stores in the United States, and Target.com", "groups": groups,
         "groups_basis": f"{fl} {'sales, one line' if y == 2017 else 'total revenue, two lines'} ({k10})", **div, "card_business": False})


OFFER = 'We offer our customers, referred to as "guests," everyday essentials and fashionable, differentiated merchandise at discounted prices.'
OFFER2 = OFFER.replace("offer our", "offer to our")
RIVALS = ("We compete with traditional and internet retailers, including off-price general merchandise retailers, apparel retailers, wholesale clubs, category specific retailers, drug stores, "
          "supermarkets, and other forms of retail commerce.")
RIVALS2 = ("We compete with traditional and internet retailers, including department stores, off-price general merchandise retailers, wholesale clubs, category-specific retailers, drug stores, "
           "supermarkets, and other forms of retail commerce.")
MACRO = "Our earnings depend on the state of macroeconomic conditions and consumer confidence in the {}."
NOX = "no year's one-offs come near half its income, so no year is excluded"
GA = "diluted EPS as reported, no adjusted figure published"
ADJT = "the company's adjusted EPS from continuing operations, each year from the latest 10-K that publishes it"
vint(2017, [OFFER, RIVALS, MACRO.format("United States")], "a discount-store chain in the United States with small-format stores and digital channels", "$1.0 billion of shares repurchased in 2017",
     "During 2017, 2016, and 2015 we returned $1,026 million, $3,686 million, and $3,441 million, respectively, to shareholders through share repurchase.",
     f"2009-2017: {ADJT} (2017: $4.71 against $5.32 as reported, which holds the Tax Act's discrete benefit of $0.64; 2016: $5.01 against $4.58, which holds the losses on early retirement of debt); "
     f"2008: {GA}; {NOX}",
     (("2015", "Fiscal 2015 ended January 30, 2016", "2016-01-30"), ("2016", "Fiscal 2016 ended January 28, 2017", "2017-01-28"), ("2017", "Fiscal 2017 ended February 3, 2018", "2018-02-03"),
      ("2018", "Fiscal 2018 will end February 2, 2019", "2019-02-02")))

# the 8-K of May 11, 2018: fiscal 2015-2017 on the new standards for revenue, leases and pensions; every other field stays the FY2017 10-K's
RC = src("TG108", "0000027419-18-000013", f"{NAME} 8-K of May 11, 2018 on the new accounting standards (exhibit 99)", "fiscal 2015-2017 recast: total revenue, reported EPS, earnings before interest and taxes")
p = path("0000027419-18-000013", "EX-99*.rows.txt")
quote(path("0000027419-18-000013", "8-K__*.rows.txt"), "The Company is filing this Form 8-K to present the Company's previously reported financial information on a basis consistent with the standards.")
R = {k: figs(p, lab, 3, after=OPS) for k, lab in (("sa", "Sales"), ("ot", "Other revenue"), ("rv", "Total revenue"), ("cg", "Cost of sales"), ("oi", "Operating income"), ("ni", "Net interest expense"),
     ("no", r"Net other \(income\) / expense"), ("ebt", EBT), ("tax", "Provision for income taxes"))}
R["e"] = figs(p, "Continuing operations", 3, after=OPS, nth=1)
EB = R["oi"][0] - R["no"][0]
assert abs(EB - R["ni"][0] - R["ebt"][0]) < 1.5
v17 = F["history_vintages"][-1]
v = copy.deepcopy(v17)
for k, yy in enumerate(("2017", "2016", "2015")):
    v["eps_gaap"][yy], v["revenue_usd_b"][yy], v["revenue_sources"][yy] = R["e"][k], round(R["rv"][k] / 1000, 3), RC
v.update(published=SOURCES[RC]["published"], sources=[RC] + v17["sources"], events_from=v17["published"], dividend_published=v17["published"],
         normalization=f"2009-2017: {ADJT} (2017: $4.71 against $5.29 as reported on the new accounting standards, which holds the Tax Act's discrete benefit; 2016: $5.01 against $4.58, which holds the losses "
         f"on early retirement of debt); 2008: {GA}; {NOX}",
         prev_fy_op_margin=round(EB / R["rv"][0] * 100, 2), prev_fy_op_margin_note=f"FY17 earnings before interest and taxes ${EB:,.0f}M / total revenues ${R['rv'][0]:,.0f}M (recast, 8-K of May 11, 2018)",
         prev_fy_gross_margin=round((R["sa"][0] - R["cg"][0]) / R["sa"][0] * 100, 2), prev_fy_sales_growth=pct1(R["rv"][1], R["rv"][0]), tax_rate=round(R["tax"][0] / R["ebt"][0], 4),
         tax_note=f"FY17 effective rate: provision ${R['tax'][0]:,.0f}M / pre-tax earnings ${R['ebt'][0]:,.0f}M (recast, 8-K of May 11, 2018)", net_interest_b=round(R["ni"][0] / 1000, 3),
         net_interest_note="FY17 net interest expense (recast, 8-K of May 11, 2018)", groups=[[n, round(x[0] / 1000, 3), pct1(x[1], x[0])] for n, x in (("Sales", R["sa"]), ("Other revenue", R["ot"]))],
         groups_basis="FY17 total revenue, two lines (recast, 8-K of May 11, 2018)")
F["history_vintages"].append(v)

# the Q1 FY18 release (May 23, 2018) recasts the adjusted EPS of 2015-2017 on the same standards
Q118 = src("TG110", "0000027419-18-000016", f"{NAME} Q1 FY18 results (8-K exhibit 99)", "")
p = path("0000027419-18-000016", "EX-99*.rows.txt")
a = figs(p, "Adjusted diluted earnings per share from continuing operations", 3, nth=2)
assert a == [4.69, 5.00, 4.69] and figs(p, "Adjusted diluted earnings per share from continuing operations", 3, nth=1) == [4.71, 5.01, 4.69]
v = copy.deepcopy(v)
for k, yy in enumerate(("2017", "2016", "2015")):
    v["eps_normalized"][yy], v["eps_sources"][yy] = a[k], Q118
v.update(published=SOURCES[Q118]["published"], sources=[Q118] + v["sources"],
         normalization=f"2009-2017: {ADJT}, 2015-2017 as the Q1 FY18 release recasts them on the new accounting standards (2017: $4.69 against $5.29 as reported, which holds the Tax Act's discrete benefit; "
         f"2016: $5.00 against $4.58, which holds the losses on early retirement of debt); 2008: {GA}; {NOX}")
F["history_vintages"].append(v)

DIV = []


def dividend(sid, acc, rate, q):                 # the first filing that states each rate is the second-quarter release's own row
    p = path(acc, "EX-99*.rows.txt")
    assert num(cells(p, "Dividends declared per share", after=OPS)[0]) == rate
    DIV.append((sid, rate, q, LAST[-1]))


dividend("TG111", "0000027419-18-000024", 0.64, "Q2 FY18")
dividend("TG115", "0000027419-19-000018", 0.66, "Q2 FY19")
dividend("TG119", "0000027419-20-000020", 0.68, "Q2 FY20")
dividend("TG123", "0000027419-21-000023", 0.90, "Q2 FY21")

vint(2018, [OFFER, RIVALS, MACRO.format("U.S")], "a discount-store chain in the United States with small-format stores, digital channels and same-day services", "$2.1 billion of shares repurchased in 2018",
     "During 2018, 2017, and 2016 we returned $2,067 million, $1,026 million, and $3,686 million, respectively, to shareholders through share repurchase.",
     f"2009-2018: {ADJT} (2018: $5.39 against $5.50 as reported, which holds tax benefits; 2017: $4.69 against $5.29, which holds the Tax Act's discrete benefit; 2016: $5.00 against $4.58, which holds the "
     f"losses on early retirement of debt); {NOX}",
     (("2016", "Fiscal 2016 ended January 28, 2017", "2017-01-28"), ("2017", "Fiscal 2017 ended February 3, 2018", "2018-02-03"), ("2018", "Fiscal 2018 ended February 2, 2019", "2019-02-02"),
      ("2019", "Fiscal 2019 will end February 1, 2020", "2020-02-01")))
vint(2019, [OFFER2, RIVALS2, MACRO.format("U.S")], "a discount-store chain in the United States with small-format stores, digital channels and same-day services",
     "$1.5 billion of shares repurchased in 2019; a new $5 billion program authorized in September 2019", "On September 19, 2019, our Board of Directors authorized a new $5 billion share repurchase program",
     f"2010-2019: {ADJT} (2019: $6.39 against $6.34 as reported; 2018: $5.39 against $5.50, which holds tax benefits; 2017: $4.69 against $5.29, which holds the Tax Act's discrete benefit); {NOX}",
     (("2017", "Fiscal 2017 ended February 3, 2018", "2018-02-03"), ("2019", "Fiscal 2019 and 2018 ended February 1, 2020", "2020-02-01"), ("2020", "Fiscal 2020 will end January 30, 2021", "2021-01-30")))
quote(K[2019][1], "During 2019 and 2018 we returned $1,518 million and $2,067 million, respectively, to shareholders through share repurchase.")
_d = [x for x in DIV if x[0] == "TG119"][0]      # the rate standing at the FY2020 10-K, declared since Q2 FY20
src("TG119", "0000027419-20-000020", "", "")
F["dividends"].append({"published": SOURCES["TG119"]["published"], "quarterly": 0.68, "note": "$2.72 a year: $0.68 declared in the quarter (Q2 FY20 release)"})
vint(2020, [OFFER2, RIVALS2, MACRO.format("U.S")], "a discount-store chain in the United States with small-format stores, digital channels and same-day services", "$609 million of shares repurchased in 2020",
     "During 2020 and 2019 we returned $609 million and $1.5 billion, respectively, to shareholders through share repurchase.",
     f"2011-2020: {ADJT} (2020: $9.42 against $8.64 as reported, which holds a $512M loss on the retirement of debt; 2019: $6.39 against $6.34; 2018: $5.39 against $5.50, which holds tax benefits); {NOX}",
     (("2020", "Fiscal 2020, 2019 and 2018 ended January 30, 2021", "2021-01-30"), ("2021", "Fiscal 2021 will end January 29, 2022", "2022-01-29")))
F["dividends"].pop()

# ── e-commerce: each 10-K's own risk factor (the WMT encoding, as from 2015) ──
MOVE = "The retail industry's continuing migration to digital channels has affected the ways we differentiate {}from other retailers."
for y, rq, short, off_q, off_t, off_s in (
        (2017, "The continuing migration of retailing to digital channels has increased our challenges in differentiating ourselves from other retailers.", "the 'continuing migration of retailing to digital channels'",
         "Comparable digital channel sales growth of 27 percent contributed 1.2 percentage points of comparable sales growth.",
         "'Comparable digital channel sales growth of 27 percent contributed 1.2 percentage points of comparable sales growth' in fiscal 2017", "digital sales added 1.2 points to fiscal 2017 comparable sales"),
        (2018, MOVE.format("ourselves "), "the retail industry's 'continuing migration to digital channels'", "Comparable digital channel sales increased 36 percent, contributing 1.8 percentage points to comparable sales growth.",
         "'Comparable digital channel sales increased 36 percent, contributing 1.8 percentage points to comparable sales growth' in fiscal 2018", "digital sales added 1.8 points to fiscal 2018 comparable sales"),
        (2019, MOVE.format("ourselves "), "the retail industry's 'continuing migration to digital channels'", "Digital channel sales increased 29 percent, contributing 1.9 percentage points to comparable sales growth.",
         "'Digital channel sales increased 29 percent, contributing 1.9 percentage points to comparable sales growth' in fiscal 2019", "digital sales added 1.9 points to fiscal 2019 comparable sales"),
        (2020, MOVE.format(""), "the retail industry's 'continuing migration to digital channels'", "Comparable digital originated sales increased 145 percent.",
         "'Comparable digital originated sales increased 145 percent' in fiscal 2020", "comparable digital sales rose 145% in fiscal 2020")):
    sid, p = K[y]
    quote(p, off_q)
    F["events"].append({"id": sid, "published": SOURCES[sid]["published"], "theme": "ECOMMERCE", "kind": "ecommerce_company_acknowledged", "doc": f"FY{y} 10-K",
                        "risk_quote": quote(p, rq), "risk_short": short, "offering": "it sells online itself: " + off_t, "offering_short": off_s})

# ── the quarterly prints (the 2014-2017 encoding; from Q1 FY18 the statement has operating income and other revenue) ─────────
NEXT = {1: "Q2 FY{f} print (mid-to-late August)", 2: "Q3 FY{f} print (mid-to-late November)", 3: "Q4 FY{f} print (early March)", 4: "Q1 FY{g} print (late May)"}
MON = "January February March April May June July August September October November December".split()
AE = r"Adjusted diluted earnings per share( from continuing operations)?"


def prt(sid, acc, q, fy, end, capital, capital_quotes, leaves="", om=None, extra=(), growth=None):
    p = path(acc, "EX-99*.rows.txt")
    f2 = f"{fy % 100:02d}"
    quarter = f"Q{q} FY{f2}"
    src(sid, acc, f"{NAME} {quarter} results (8-K exhibit 99)", f"{quarter}: sales, cost of sales, earnings before interest and taxes, comparable sales, inventory, diluted EPS"
        + (", the full year" if q == 4 else "") + (", the EPS guide" if sid in GUIDED else "") + (", the dividend" if sid in {x[0] for x in DIV} else "") + ("; adjusted EPS of 2015-2017 recast" if sid == Q118 else ""))
    day, when = SOURCES[sid]["published"], SOURCES[sid]["filed"]
    assert "before the open" in when, sid
    k0 = len(LAST)
    new = (fy, q) >= (2018, 1)                   # the statement of operations on the standards adopted on February 4, 2018
    cont = fy < 2021                             # the statement still has a line for continuing operations
    C = {k: cells(p, lab, after=OPS) for k, lab in (("sales", "Sales" + FN), ("cogs", "Cost of sales" + FN), ("sh", "Diluted"), ("ebt", EBT if cont else "Earnings before income taxes"),
                                                   ("tax", "Provision for income taxes"), ("ni", "Net interest expense"))}
    C["eps"] = cells(p, "Continuing operations", after=r"^Diluted earnings.* per share") if cont else cells(p, "Diluted earnings per share", after=OPS)
    if new:
        C["card"], C["rev"], C["oi"], C["no"] = (cells(p, lab, after=OPS) for lab in ("Other revenue", "Total revenue", "Operating income", r"Net other \(income\) / expense"))
    else:
        C["card"], C["rev"], C["ebit"] = ["—"] * len(C["sales"]), C["sales"], cells(p, OLD_EBIT, after=OPS)
    C["adj"] = cells(p, AE)

    def at(k, i):                                # one column of a line; earnings before interest and taxes = operating income less net other expense
        return at("oi", i) - at("no", i) if k == "ebit" and new else num(C[k][i])

    two = lambda k: (at(k, 0), at(k, 1))  # noqa: E731
    sa, rv, cg, cd, eb, e, sh, ad = (two(k) for k in ("sales", "rev", "cogs", "card", "ebit", "eps", "sh", "adj"))
    for i in (0, 1):
        assert abs(sa[i] + cd[i] - rv[i]) < 1.5 and abs(eb[i] - at("ni", i) - at("ebt", i)) < 1.5, quarter
    if (fy, q) >= (2019, 4):                     # the releases' own row
        assert tuple(num(c) for c in cells(p, "EBIT")[:2]) == eb or max(abs(num(c) - x) for c, x in zip(cells(p, "EBIT")[:2], eb)) < 1.5, quarter
    iv = [num(c) for c in cells(p, "Inventory" + FN, after=POS)]
    ca = [num(c) for c in cells(p, CASH, after=POS)]
    assert len(iv) == (2 if q == 4 else 3), (quarter, iv)
    cc = cells(p, "Comparable sales change")
    comps = pct(cc[0])
    raw = {"rev_m": rv[0], "rev_prior_m": rv[1], "sales_m": sa[0], "sales_prior_m": sa[1], "card_m": cd[0], "card_prior_m": cd[1], "cogs_m": cg[0], "cogs_prior_m": cg[1],
           "ebit_m": eb[0], "ebit_prior_m": eb[1], "inv_m": iv[0], "inv_prior_m": iv[-1], "diluted_shares_m": sh[0]}
    gr = pct1(rv[1], rv[0])
    if growth:                                   # the extra week's effect on the growth rate, in the release's own points, taken out (as a stated currency effect is)
        assert gr == growth[0]
        gr = raw["company_growth_pct"] = round(growth[0] - growth[1], 1)
    m, m0 = (sa[0] - cg[0]) / sa[0] * 100, (sa[1] - cg[1]) / sa[1] * 100
    o, o0 = eb[0] / rv[0] * 100, eb[1] / rv[1] * 100
    ip = pct1(iv[-1], iv[0])
    quotes = [quote(p, s) for s in capital_quotes]
    cn = f"comparable sales {comps:+.1f}%"
    for a, b in extra:
        quotes.append(quote(p, b))
        cn += f"; {a}"
    seg = [["sales", round(sa[0] / 1000, 3), pct1(sa[1], sa[0])]] + ([["other revenue", round(cd[0] / 1000, 3), pct1(cd[1], cd[0])]] if new else [])
    note = f"the company's adjusted figure, ${e[0]:.2f} as reported{' from continuing operations' if cont else ''}" + (f"; it leaves out {leaves}" if leaves else "")
    d = {"quarter": quarter, "fy": fy, "q": q, "published": day, "source": sid, "release": f"{MON[int(day[5:7]) - 1]} {int(day[8:])}", "release_time": when, "period_end": end,
         "raw": raw, "sales_b": round(rv[0] / 1000, 3), "sales_pct": gr, "gross_margin": round(m, 2), "gross_margin_bp": round((m - m0) * 100, 1) + 0.0,
         "op_margin": round(o, 2), "op_margin_bp": round((o - o0) * 100, 1) + 0.0, "inventory_pct": ip, "inventory_gap_pp": round(ip - gr, 1) + 0.0, "comps_pct": comps, "comps_note": cn,
         "segments": seg, "eps_q": ad[0], "eps_q_prior": ad[1], "eps_q_gaap": e[0], "diluted_shares_m": sh[0], "cash_b": round(ca[0] / 1000, 3), "cash_return_text": capital,
         "next_print": NEXT[q].format(f=f2, g=f"{(fy + 1) % 100:02d}"), "eps_note": note, "quotes": quotes}
    if growth:
        d["growth_note"], d["growth_quote"] = growth[2], quote(p, growth[3])
    if om:
        d["op_margin_note"] = om[0]
        d["quotes"].append(quote(p, om[1]))
    if q == 4:
        C["adj"] = C["adj"] + cells(p, AE, nth=1)      # a table for the quarter and one for the year

        def full(k):                             # quarter, year-ago quarter, change, year, prior year, change
            if k == "ebit" and new:
                return tuple(a - b for a, b in zip(full("oi"), full("no")))
            assert len(C[k]) in (4, 6), (quarter, k, C[k])
            i = len(C[k]) // 2
            return num(C[k][i]), num(C[k][i + 1])

        Y = {k: full(k) for k in ("sales", "rev", "cogs", "ebit", "eps", "sh", "adj", "ebt", "tax", "ni")}
        assert abs(Y["ebit"][0] - Y["ni"][0] - Y["ebt"][0]) < 1.5, quarter
        cf, cx = num(cells(p, OCF)[0]), -num(cells(p, "Expenditures for property and equipment")[0])
        t = next(r1(x) for x in text(p)[2] if re.fullmatch(r"Total \| 1,\d{3} \| 1,\d{3} \| \d{3},\d{3} \| \d{3},\d{3}", r1(x)))
        CHECK[p].append(t)
        fl = f"FY{f2}"
        d["fy_actual"] = {"fy": fy, "fy_label": fl, "eps_normalized": Y["adj"][0], "revenue_usd_b": round(Y["rev"][0] / 1000, 3), "diluted_shares_m": Y["sh"][0],
                          "normalization_note": f"{fl} diluted EPS ${Y['adj'][0]:.2f} from the {quarter} release, the company's adjusted figure from continuing operations (${Y['eps'][0]:.2f} as reported)",
                          "op_margin": round(Y["ebit"][0] / Y["rev"][0] * 100, 2),
                          "op_margin_note": f"{fl} earnings before interest and taxes ${Y['ebit'][0]:,.0f}M / total revenues ${Y['rev'][0]:,.0f}M ({quarter} release)",
                          "gross_margin": round((Y["sales"][0] - Y["cogs"][0]) / Y["sales"][0] * 100, 2), "sales_growth": pct1(Y["rev"][1], Y["rev"][0]),
                          "comps_pct": pct(cc[2]), "stores": f"{int(num(t.split('|')[1])):,} stores",
                          "tax_rate": round(Y["tax"][0] / Y["ebt"][0], 4), "tax_note": f"{fl} effective rate: provision ${Y['tax'][0]:,.0f}M / pre-tax ${Y['ebt'][0]:,.0f}M",
                          "net_interest_b": round(Y["ni"][0] / 1000, 3), "fcf_b": round((cf - cx) / 1000, 3),
                          "fcf_note": f"cash provided by operations (continuing) ${cf:,.0f}M less expenditures for property and equipment ${cx:,.0f}M"}
    d["rows"] = LAST[k0:]
    F["prints"].append(d)


GUIDED = {f"TG{i}" for i in range(109, 118)}
TX, DEBT, TA = "tax items", "the loss on debt extinguishment", "Tax Act items"
prt("TG109", "0000027419-18-000003", 4, 2017, "2018-02-03", "$254 million of shares repurchased in the quarter, $1.0 billion in the year", ["Share repurchases totaling $254 million"],
    f"the Tax Act's discrete benefit of $0.64, an insurance recovery and {TX}", extra=(("the quarter has 14 weeks against 13", "The fourth quarter and full year 2017 consisted of 14 weeks and 53 weeks, respectively"),),
    growth=(10.0, 5.6, "13 weeks against 13: the reported +10.0% less the 5.6 points the release gives for the extra week",
            "The extra week contributed 5.6 percentage points and 1.7 percentage points of the sales increase for the fourth quarter and full year 2017, respectively."))
CELL = "the quarter and its year-ago figures are on the accounting standards adopted on February 4, 2018"
prt("TG110", "0000027419-18-000016", 1, 2018, "2018-05-05", "$494 million of shares repurchased in the quarter", ["Share repurchases totaling $494 million"], TX,
    extra=((CELL, "Beginning February 4, 2018, the Company adopted the new accounting standard for revenue recognition, leases and pensions."),))
prt("TG111", "0000027419-18-000024", 2, 2018, "2018-08-04", "$431 million of shares repurchased in the quarter", ["Share repurchases totaling $431 million"], TX)
prt("TG112", "0000027419-18-000033", 3, 2018, "2018-11-03", "$526 million of shares repurchased in the quarter", ["Share repurchases totaling $526 million"], TA)
prt("TG113", "0000027419-19-000002", 4, 2018, "2019-02-02", "$617 million of shares repurchased in the quarter, $2.1 billion in the year", ["Share repurchases totaling $617 million"], TA,
    extra=(("the quarter has 13 weeks against 14", "The fourth quarter and full-year 2017 consisted of 14 weeks and 53 weeks, respectively, compared with 13 weeks and 52 weeks in the comparable current-year periods."),))
prt("TG114", "0000027419-19-000009", 1, 2019, "2019-05-04", "$277 million of shares repurchased in the quarter", ["Share repurchases totaling $277 million"])
prt("TG115", "0000027419-19-000018", 2, 2019, "2019-08-03", "$341 million of shares repurchased in the quarter", ["Share repurchases totaling $341 million"])
prt("TG116", "0000027419-19-000024", 3, 2019, "2019-11-02", "$294 million of shares repurchased in the quarter; a new $5 billion program authorized in September 2019",
    ["Share repurchases totaling $294 million", "In September 2019, Target’s Board of Directors authorized a new $5 billion share repurchase program."], "an insurance recovery")
prt("TG117", "0000027419-20-000004", 4, 2019, "2020-02-01", "$606 million of shares repurchased in the quarter, $1.5 billion in the year", ["Share repurchases totaling $606 million"], f"a loss on an investment, {DEBT} and an insurance recovery")
prt("TG118", "0000027419-20-000011", 1, 2020, "2020-05-02", "$609 million of shares repurchased early in the quarter; repurchases suspended on March 25, 2020",
    ["Share repurchases totaling $609 million", "On March 25, 2020, the Company announced that it had suspended share repurchase activity as a result of the current environment"], "a loss on an investment")
prt("TG119", "0000027419-20-000020", 2, 2020, "2020-08-01", "share repurchases suspended since March 25, 2020",
    ["On March 25, 2020, the Company announced that it had suspended share repurchase activity as a result of the high level of uncertainty in the current environment."], "a gain on an investment and other items")
prt("TG120", "0000027419-20-000028", 3, 2020, "2020-10-31", "no shares repurchased; the suspension of March 25, 2020 lifted, repurchases expected to resume in 2021",
    ["the Company announced it has lifted its share repurchase suspension", "The Company expects to resume share repurchases in 2021"], f"{DEBT} ($0.75), a loss on an investment and other items")
prt("TG121", "0000027419-21-000007", 4, 2020, "2021-01-30", "no shares repurchased in the quarter; repurchases resumed in fiscal 2021",
    ["Target did not repurchase any of its shares in the fourth quarter.", "The Company has resumed share repurchases in fiscal 2021"], f"a gain on an investment, other items and {TX}")
prt("TG122", "0000027419-21-000013", 1, 2021, "2021-05-01", "$1.2 billion of shares repurchased in the quarter", ["Share repurchases of $1.2 billion retired 6.1 million shares of common stock at an average price of $190.77."],
    "the $0.53 gain on the sale of Dermstore and other items", om=("includes the $335M gain on the sale of Dermstore", "Gain on Dermstore sale | (335) | (269) | (0.53) | — | — | —"))
prt("TG123", "0000027419-21-000023", 2, 2021, "2021-07-31", "$1.5 billion of shares repurchased in the quarter; a new $15 billion program authorized in August 2021",
    ["The Company repurchased $1.5 billion worth of its shares in second quarter 2021", "Target's Board of Directors has authorized a new, $15 billion share repurchase program"], "other items")
prt("TG124", "0000027419-21-000031", 3, 2021, "2021-10-30", "$2.2 billion of shares repurchased in the quarter", ["The Company repurchased $2.2 billion worth of its shares in third quarter 2021"], "other items")

# ── guides: a fiscal-year adjusted EPS range is a field; words, one-sided bounds and a single quarter's range are shown ──
GUIDES = []
E99 = "EX-99*.rows.txt"
ACC = lambda sid: SOURCES[sid]["url"].split("/")[-1][:-4]  # noqa: E731


def guide(sid, fy, doc, quotes, new=None, pat=E99, **kw):
    if new:
        src(sid, new[0], new[1], new[2])
    p = path(ACC(sid), pat)
    GUIDES.append({"fy": fy, "published": SOURCES[sid]["published"], "source": sid, "doc": doc, "quotes": [quote(p, s) for s in quotes], **kw})


ALIKE = "from continuing operations, reported and adjusted alike{}"
guide("TG109", 2018, "Q4 FY17 release", ["For full-year 2018, Target expects a low-single digit increase in comparable sales, and both GAAP EPS from continuing operations and Adjusted EPS of $5.15 to $5.45."],
      eps_guide=[5.15, 5.45], eps_guide_note=ALIKE.format("; comparable sales to rise by a low-single digit"))
guide("TG110", 2018, "Q1 FY18 release", ["For full-year 2018, Target continues to expect a low-single digit increase in comparable sales, and both GAAP EPS from continuing operations and Adjusted EPS of $5.15 to $5.45."],
      eps_guide=[5.15, 5.45], eps_guide_note=ALIKE.format("; comparable sales to rise by a low-single digit"))
guide("TG111", 2018, "Q2 FY18 release", ["For full-year 2018, Target now expects GAAP EPS from continuing operations and Adjusted EPS of $5.30 to $5.50, compared with the prior range of $5.15 to $5.45.",
      "For both the third quarter and second half of 2018, Target expects comparable sales growth in line with the 4.8 percent comparable sales growth the company delivered in the first half of 2018."],
      eps_guide=[5.30, 5.50], eps_guide_note="the company's adjusted figure from continuing operations; second-half comparable sales in line with the first half's +4.8%")
guide("TG112", 2018, "Q3 FY18 release", ["For the full year, the Company continues to expect Adjusted EPS of $5.30 to $5.50 and GAAP EPS of $5.41 to $5.61."],
      eps_guide=[5.30, 5.50], eps_guide_note="the company's adjusted figure; $5.41-5.61 as reported, with tax items")
guide("TG113", 2019, "Q4 FY18 release", ["For full-year 2019, Target expects a low- to mid-single digit increase in comparable sales and a mid-single digit increase in operating income. The Company expects both GAAP EPS from "
      "continuing operations and Adjusted EPS of $5.75 to $6.05."], eps_guide=[5.75, 6.05], eps_guide_note=ALIKE.format("; operating income to rise by a mid-single digit"))
guide("TG114", 2019, "Q1 FY19 release", ["For full-year 2019, Target continues to expect a low- to mid-single digit increase in comparable sales, a mid-single digit increase in operating income, and both GAAP EPS from "
      "continuing operations and Adjusted EPS of $5.75 to $6.05."], eps_guide=[5.75, 6.05], eps_guide_note=ALIKE.format("; operating income to rise by a mid-single digit"))
guide("TG115", 2019, "Q2 FY19 release", ["For full-year 2019, Target now expects GAAP EPS from continuing operations and Adjusted EPS of $5.90 to $6.20 compared with the prior range of $5.75 to $6.05."],
      eps_guide=[5.90, 6.20], eps_guide_note=ALIKE.format(""))
guide("TG116", 2019, "Q3 FY19 release", ["For the full year, the Company now expects GAAP EPS from continuing operations of $6.27 to $6.47 and Adjusted EPS of $6.25 to $6.45, compared with the prior range of $5.90 to $6.20."],
      eps_guide=[6.25, 6.45], eps_guide_note="the company's adjusted figure from continuing operations; $6.27-6.47 as reported")
guide("TG117", 2020, "Q4 FY19 release", ["For full-year 2020, Target expects a low-single digit increase in comparable sales and a mid-single digit increase in operating income. The Company expects both GAAP EPS from "
      "continuing operations and Adjusted EPS of $6.70 to $7.00."], eps_guide=[6.70, 7.00], eps_guide_note=ALIKE.format("; operating income to rise by a mid-single digit"))
guide("TG125", 2020, "prospectus supplement of March 26, 2020", ["The rapid development and fluidity of this situation precludes any prediction as to the ultimate impact of COVID-19 on our business, financial condition and "
      "financial performance, which could be material.", "From March 1, 2020 until March 21, 2020, comparable sales increased more than 20 percent.",
      "these changes are expected to add more than $300 million of incremental costs for the first quarter of 2020", "we have suspended share repurchase activity in the current environment"],
      new=("0001047469-20-001782", f"{NAME} prospectus supplement of March 26, 2020 (form 424B2)", "the company's words on COVID-19: sales in March 2020, added costs, share repurchases suspended; no word on the EPS guide"),
      pat="424B2__*.rows.txt", fy_words="the situation 'precludes any prediction as to the ultimate impact of COVID-19'; comparable sales up 'more than 20 percent' from March 1 to March 21, 'more than $300 million of "
      "incremental costs for the first quarter', share repurchases suspended")
WD = "On March 25th, the Company withdrew its first quarter and full-year guidance"
guide("TG118", 2020, "Q1 FY20 release", [WD, "As a result of continued uncertainty, the Company did not provide second-quarter or updated full-year guidance."], withdrawn=["eps_guide"], withdrawn_quote=WD)
guide("TG121", 2021, "Q4 FY20 release", ["In the face of continued uncertainty, the company is not providing sales and EPS guidance for Fiscal 2021 and beyond."],
      fy_words="the company 'is not providing sales and EPS guidance for Fiscal 2021 and beyond'")
guide("TG122", 2021, "Q1 FY21 release", ["expects its full-year operating margin rate will be well above the 2020 rate of 7.0 percent, with the potential to reach 8 percent or somewhat higher",
      "The Company expects positive single-digit comparable sales growth in the last two quarters of the year"],
      fy_words="the full-year operating margin 'well above the 2020 rate of 7.0 percent, with the potential to reach 8 percent or somewhat higher'; 'positive single-digit comparable sales growth in the last two quarters'")
guide("TG123", 2021, "Q2 FY21 release", ["The Company now expects its full year operating income margin rate will be 8 percent or higher.", "For the second half of 2021, the Company expects high single digit growth in comparable sales"],
      fy_words="the full-year operating margin 'will be 8 percent or higher'; second-half comparable sales to grow by a 'high single digit'")
guide("TG124", 2021, "Q3 FY21 release", ["For the fourth quarter 2021, the Company expects high-single digit to low-double digit growth in comparable sales"],
      fy_words="fourth-quarter comparable sales to grow by a 'high-single digit to low-double digit'")
GUIDES.sort(key=lambda x: x["published"])
F["guides"] += GUIDES
for sid, rate, q, x in DIV:
    F["dividends"].append({"published": SOURCES[sid]["published"], "source": sid, "quarterly": rate, "note": f"${rate * 4:.2f} a year: ${rate:.2f} declared in the quarter ({q} release)", "quote": x})
v20 = next(v for v in F["history_vintages"] if v["fy_label"] == "FY20")
assert (v20["dividend_published"], v20["dividend_note"]) == next((d["published"], d["note"]) for d in F["dividends"] if d["source"] == "TG119")

# ── Yahoo's closes against the FY2017 10-K's table of quarterly high and low closing prices, the last 10-K that prints one ──
CL = {dt.datetime.fromtimestamp(t + off, dt.timezone.utc).date().isoformat(): c for t, c in zip(chart["timestamp"], _q["close"]) if c is not None}
D91 = lambda e, k: (dt.date.fromisoformat(e) + dt.timedelta(days=1 + 91 * k)).isoformat()  # noqa: E731
YE = {2015: "2016-01-30", 2016: "2017-01-28", 2017: "2018-02-03"}
p = K[2017][1]
hi, lo = figs(p, "High", 10), figs(p, "Low", 10)
w = 0
for k in range(4):
    for j, yy in ((0, 2017), (1, 2016)):
        a, b = D91(YE[yy - 1], k), D91(YE[yy - 1], k + 1) if k < 3 else D91(YE[yy], 0)
        c = [CL[d] for d in CL if a <= d < b]
        w = max(w, abs(max(c) - hi[2 * k + j]), abs(min(c) - lo[2 * k + j]))
F["price_check_usd"]["FY2017 10-K, FY2016-FY2017"] = round(w, 3)
print("largest gap between Yahoo's quarterly high and low closes and the 10-Ks', $:", F["price_check_usd"])
assert max(F["price_check_usd"].values()) < 0.011

F["_doc"] += DOC
F["sources"] = dict(sorted({**F["sources"], **SOURCES}.items(), key=lambda x: int(x[0][2:])))
assert dump(cut_back(F)) == dump(OLD), "an earlier fact changed"
assert all(x["published"] <= y["published"] for k in ("history_vintages", "prints", "guides", "dividends", "events") for x, y in zip(F[k], F[k][1:])), "out of order"
used = json.dumps({k: v for k, v in F.items() if k != "sources"})
assert all(f'"{i}"' in used and s["title"] for i, s in SOURCES.items()), [i for i in SOURCES if f'"{i}"' not in used]
js = dump(F)
json.dump(CHECK, open(os.path.join(SP, "checklist_tgt_2018.json"), "w"), ensure_ascii=False, indent=1)
if A.check:
    same = open(A.out, encoding="utf-8").read() == js
    print("identical" if same else "DIFFERS")
    sys.exit(0 if same else 1)
with open(A.out, "w", encoding="utf-8") as fh:
    fh.write(js)
for p in F["prints"][len(OLD["prints"]):]:
    print(p["quarter"], p["published"], p["sales_b"], p["sales_pct"], "comp", p["comps_pct"], "gm", p["gross_margin"], p["gross_margin_bp"], "om", p["op_margin"], p["op_margin_bp"],
          "inv", p["inventory_pct"], p["inventory_gap_pp"], "eps", p["eps_q"], p["eps_q_prior"], p["eps_q_gaap"], p["diluted_shares_m"], p["cash_b"], p["segments"])
    if "fy_actual" in p:
        print("   ", {k: v for k, v in p["fy_actual"].items() if "note" not in k})
for v in F["history_vintages"][len(OLD["history_vintages"]):]:
    print({k: x for k, x in v.items() if k not in ("why", "normalization", "eps_sources", "eps_gaap")})
    print("   eps sources", v["eps_sources"], "gaap", v["eps_gaap"])
