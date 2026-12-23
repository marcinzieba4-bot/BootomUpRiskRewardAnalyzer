#!/usr/bin/env python3
"""Extend retro/facts/TGT.json (Target Corporation, NYSE: TGT, CIK 27419) with 2014-2017 from the company's own filings.

The committed 2008-2013 sheet is the base: every fact published by 2013-12-31 is taken from the sheet on disk and must hash to OLD_SHA, the
sheet gen_tgt_2010.py writes, so no earlier fact can change. The new facts are only appended, with gen_tgt.py's readers (its helper part is
run in memory): each figure from its own labelled row, every rate computed, every quoted sentence asserted in its own filing word for word
and written to <dir>/checklist_tgt_2014.json. No filing accepted after 2017-12-31 is read. The downloads (keep them outside the repository):

    python3 retro/tools/edgar.py index 27419 <dir>
    python3 retro/tools/edgar.py fetch 27419 <dir> --from 2014-01-01 --to 2017-12-31 --forms 8-K 8-K/A 10-Q 10-Q/A 10-K 10-K/A
    python3 retro/tools/edgar.py fetch 27419 <dir> --from 2007-01-01 --to 2013-12-31 --forms 10-K

    python3 -I retro/generators/tgt/gen_tgt_2014.py --filings <dir> [--out retro/facts/TGT.json] [--check]
    python3 -I retro/tools/verbatim.py <dir>/checklist_tgt_2014.json
"""
import copy
import datetime as dt
import hashlib
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
OLD_SHA = "5b01e398d6915de9e95e9c1cf7972f9697c94c7ad23b1a8967830c727060ec49"
START, END = "2014-01-01", "2017-12-31"
with open(os.path.join(HERE, "gen_tgt.py"), encoding="utf-8") as _fh:
    _head = _fh.read().split("# ── sources: the annual reports")[0]
g = {"__file__": os.path.join(HERE, "gen_tgt.py"), "__name__": "gen_tgt", "__doc__": __doc__}
exec(compile(_head, g["__file__"], "exec"), g)
g["CUT"] = END                                   # pub() refuses a filing that counts from a later day
A, SP, path, text, quote, num, NUM, src, SOURCES, CHECK, pct1, chart, off, _q = (g[k] for k in (
    "A", "SP", "path", "text", "quote", "num", "NUM", "src", "SOURCES", "CHECK", "pct1", "chart", "off", "_q"))
NAME = "Target Corporation"
dump = lambda o: json.dumps(o, ensure_ascii=False, indent=1) + "\n"
DOC = (" 2014-2017 (gen_tgt_2014.py) only appends; from the FY2013 vintage 'why_theme_tail' leaves the theme clause of the 'why' to the builder, and an "
       "'ecommerce_company_acknowledged' event holds each 10-K's own words on online retailing.")
with open(os.path.join(os.path.dirname(os.path.dirname(HERE)), "facts", "TGT.json"), encoding="utf-8") as fh:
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
        elif k == "price_check_usd":
            x = {i: v for i, v in x.items() if int(i[2:6]) <= 2012}
        o[k] = x
    return o


OLD = cut_back(F)
assert hashlib.sha256(dump(OLD).encode()).hexdigest() == OLD_SHA, "the 2008-2013 facts differ from the committed 2008-2013 sheet"
F = copy.deepcopy(OLD)
r1 = lambda s: re.sub(r"\s+", " ", s).strip()
OPS, POS = r"^Consolidated Statements? of Operations", r"^Consolidated Statements? of Financial Position"
FN = r"( \(\w\))?"                               # a footnote mark after a label
CONT = r"( from continuing operations)?"
EBIT, EBT = f"Earnings{CONT} before interest expense and income taxes", f"Earnings{CONT} before income taxes"
CASH = r"Cash and cash equivalents(, including .*)?"
LAST = []


def cells(p, label, after=None, nth=0):
    """the row's cells after its label, a split '(3.8 | )%' joined; the row goes to the checklist"""
    lines = text(p)[2]
    i0 = next(i for i, x in enumerate(lines) if re.search(after, x)) + 1 if after else 0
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


# ── the vintages: the FY2013 to FY2016 10-Ks ────────────────────────────────────────────────────────────────────────────────
K = {}
for y, sid, acc, sup in ((2013, "TG76", "0000027419-14-000014", "history vintage FY2013 (2008-2013); the dividend; the 'why'; its words on online retailing"),
                         (2014, "TG77", "0000027419-15-000012", "history vintage FY2014 (2009-2014, continuing operations); the dividend; the 'why'; its words on online retailing"),
                         (2015, "TG78", "0000027419-16-000043", "history vintage FY2015 (2010-2015); the dividend; the 'why'; its words on online retailing"),
                         (2016, "TG79", "0000027419-17-000008", "history vintage FY2016 (2012-2016); the dividend; the 'why'; its words on online retailing")):
    src(sid, acc, f"{NAME} FY{y} 10-K", sup)
    K[y] = (sid, path(acc, "10-K__*.rows.txt"))
FIRST = {}                                       # the first year's diluted shares: the last 10-K that reports the year in its three-year statement of operations
for sid, y in (("TG10", 2004), ("TG11", 2005), ("TG12", 2006), ("TG40", 2007)):
    p = path(OLD["sources"][sid]["url"].split("/")[-1][:-4], "10-K__*.rows.txt")
    hits = [r1(x) for x in text(p)[2] if re.fullmatch(r"Diluted \| \d{3}\.\d \| \d{3}\.\d \| \d{3}\.\d", r1(x))]
    assert len(set(hits)) == 1, (sid, hits)
    CHECK.setdefault(p, []).append(hits[0])
    FIRST[y] = (float(hits[0].split("|")[3]), sid)
SEL = {}
for y, (sid, p) in K.items():                    # the selected financial data: six years to FY2015, five in the FY2016 10-K
    n = 6 if y < 2016 else 5
    ys = [str(y - k) for k in range(n)]
    rv = figs(p, r"(Total revenues|Sales) \(b\)", n)
    e = figs(p, "Diluted earnings per share", n) if y == 2013 else figs(p, "Continuing operations", n, nth=2)
    SEL[y] = (dict(zip(ys, rv)), dict(zip(ys, e)))
# the company's adjusted EPS, each year from the latest 10-K that publishes it (used from the FY2014 10-K, when Canada is a discontinued operation)
ADJ = {}
OLDP = {i: path(OLD["sources"][i]["url"].split("/")[-1][:-4], "10-K__*.rows.txt") for i in ("TG42", "TG43")}
for sid, p, y, want in (("TG42", OLDP["TG42"], 2011, (4.41, 3.86, 3.26)), ("TG43", OLDP["TG43"], 2012, (4.76, 4.41, 3.86)), ("TG76", K[2013][1], 2013, (4.38, 4.76, 4.41)),
                        ("TG77", K[2014][1], 2014, (4.27, 4.38, 4.76)), ("TG78", K[2015][1], 2015, (4.69, 4.22, 4.29)), ("TG79", K[2016][1], 2016, (5.01, 4.69, 4.22))):
    assert tuple(num(c) for c in cells(p, "Adjusted diluted earnings per share")[:3]) == want, sid
    ADJ[sid] = (y, {str(y - k): w for k, w in enumerate(want)})
ST = r"^Sales \| [\d,]+ \| [\d,]+ \| [\d,]+$"     # the statement of operations' sales row: three figures, no change columns


def vint(y, whyq, tail, capital, repo, line, groups, norm, ends, stores_tail=""):
    sid, p = K[y]
    prev = F["history_vintages"][-1]
    fl, k10 = f"FY{y % 100:02d}", f"FY{y} 10-K"
    o = {k: {} for k in ("eps_gaap", "eps_normalized", "eps_sources", "revenue_usd_b", "revenue_sources", "diluted_shares_m", "shares_sources")}
    for yy in map(str, range(y - 9, y + 1)):
        if yy in SEL[y][1]:
            e, r = SEL[y][1][yy], round(SEL[y][0][yy] / 1000, 3)
            if yy in prev["eps_gaap"] and int(yy) < 2011:       # years without a Canadian Segment: no 10-K of this range restates them
                assert (e, r) == (prev["eps_gaap"][yy], prev["revenue_usd_b"][yy]), (y, yy)
            o["eps_gaap"][yy] = o["eps_normalized"][yy] = e
            o["eps_sources"][yy], o["revenue_usd_b"][yy], o["revenue_sources"][yy] = sid, r, sid
        else:
            for k in ("eps_gaap", "revenue_usd_b", "revenue_sources", "eps_sources"):
                o[k][yy] = prev[k][yy]
            o["eps_normalized"][yy] = prev["eps_gaap"][yy]
        if y >= 2014:                            # Canada is a discontinued operation: the company's figure without one-offs, from the latest 10-K that publishes it
            for s, (fy, d) in ADJ.items():
                if yy in d and fy <= y:
                    o["eps_normalized"][yy], o["eps_sources"][yy] = d[yy], s
    sh, s0 = FIRST[y - 9]
    lines = [r1(x) for x in text(p)[2]]
    i0 = next(i for i, x in enumerate(lines) if re.match(ST, x)) - 1
    st = "^" + re.escape(lines[i0]) + "$"        # the line above the statement's sales row
    sa = figs(p, "Sales", 3, after=st)
    cg, ebit, ni, ebt, tax = (figs(p, lab, 3, after=st) for lab in ("Cost of sales", EBIT, "Net interest expense", EBT, "Provision for income taxes"))
    rv = figs(p, "Total revenues", 3, after=st) if y < 2015 else sa
    dil = figs(p, "Diluted", 3, after=st)
    assert rv[0] == SEL[y][0][str(y)] and abs(ebit[0] - ni[0] - ebt[0]) < 1.5, y
    o["diluted_shares_m"] = {str(y - 9): sh, str(y): dil[0]}
    o["shares_sources"] = {str(y - 9): s0, str(y): sid}
    cl = r"Cash (flow )?provided by operations" if y == 2013 else "Cash provided by operating activities—continuing operations"
    cf, cx = figs(p, cl, 3)[0], -figs(p, "Expenditures for property and equipment", 3)[0]
    ca = figs(p, r"Cash and cash equivalents, including .*", 2)[0]
    t = next(x for x in lines if re.fullmatch(r"Total \| 1,\d{3} \| \d{3},\d{3}", x))
    CHECK[p].append(t)
    comps = pct(cells(p, "Comparable sales change")[0])
    quote(p, "Our fiscal year ends on the Saturday nearest January 31.")
    for q in ends:
        quote(p, q[1])
    dv = next(x for x in lines if re.match(r"Dividends declared per share \| ", x) and x.count("|") == 10)
    CHECK[p].append(dv)
    rate = num(dv.split("|")[7])                 # the fourth quarter's, this year's column
    srcs = [sid] + [s for s in sorted({*o["eps_sources"].values(), *o["revenue_sources"].values(), *o["shares_sources"].values()} - {sid}, key=lambda s: -int(s[2:]))]
    F["history_vintages"].append({"published": SOURCES[sid]["published"], "sources": srcs, "company": NAME, "exchange": "NYSE", "fy_label": fl,
         "why": "Target: " + "; ".join(f"'{quote(p, s)}'" for s in whyq) + f" (the {k10}'s own words): {tail}, whose demand follows consumer spending by its own account",
         "why_theme_tail": True, "fiscal_year_ends": {a: b for a, _, b in ends}, **o, "normalization": norm, "pe_window_start": None, "margin_signal_name": "Operating margin change",
         "prev_fy_op_margin": round(ebit[0] / rv[0] * 100, 2), "prev_fy_op_margin_note": f"{fl} earnings before interest and taxes ${ebit[0]:,.0f}M / total revenues ${rv[0]:,.0f}M ({k10})",
         "prev_fy_gross_margin": round((sa[0] - cg[0]) / sa[0] * 100, 2), "prev_fy_sales_growth": pct1(rv[1], rv[0]), "prev_fy_comps": comps,
         "prev_fy_stores": f"{int(num(t.split('|')[1])):,} stores{stores_tail}", "tax_rate": round(tax[0] / ebt[0], 4),
         "tax_note": f"{fl} effective rate: provision ${tax[0]:,.0f}M / pre-tax earnings ${ebt[0]:,.0f}M ({k10})",
         "net_interest_b": round(ni[0] / 1000, 3), "net_interest_note": f"{fl} net interest expense ({k10})", "fcf_b": round((cf - cx) / 1000, 3), "fcf_label": fl,
         "fcf_note": f"cash provided by operations{' (continuing)' if y > 2013 else ''} ${cf:,.0f}M less expenditures for property and equipment ${cx:,.0f}M", "cash_b": round(ca / 1000, 3),
         "cash_return_text": capital, "capital_quote": quote(p, repo), "business_line": line, "groups": groups(p, rv, y),
         "groups_basis": f"{fl} {'segment sales' if y == 2013 else 'sales, one line'} ({k10})", "dividend_annual": round(rate * 4, 2),
         "dividend_note": f"${rate * 4:.2f} a year: ${rate:.2f} declared in the last quarter of {fl} ({k10})", "card_business": False})


def two_segments(p, rv, y):
    us, ca = cells(p, "Sales", after=r"^U\.S\. Segment Results"), cells(p, "Sales", after=r"^Canadian Segment Results")
    assert num(us[0]) + num(ca[0]) == rv[0]
    return [["U.S. Segment sales", round(num(us[0]) / 1000, 3), pct1(num(us[1]), num(us[0]))], ["Canadian Segment sales", round(num(ca[0]) / 1000, 3), None]]


one_line = lambda p, rv, y: [["Sales", round(rv[0] / 1000, 3), pct1(rv[1], rv[0])]]
OFFER = 'We offer our customers, referred to as "guests," {}everyday essentials and fashionable, differentiated merchandise at discounted prices.'
COMP = "The retail business is highly competitive."
RIVALS = ("We compete with traditional and internet retailers, including off-price general merchandise retailers, apparel retailers, wholesale clubs, category specific retailers, drug stores, "
          "supermarkets, and other forms of retail commerce.")
MACRO = "Our earnings are highly susceptible to the state of macroeconomic conditions and consumer confidence in the United States."
NOX = "no year's one-offs come near half its income, so no year is excluded"
GA = "diluted EPS as reported (from continuing operations where the 10-K reports the line)"
E = {2012: ("2012", "Fiscal 2012 ended February 2, 2013", "2013-02-02"), 2013: ("2013", "Fiscal 2013 ended February 1, 2014", "2014-02-01"),
     2014: ("2014", "Fiscal 2014 ended January 31, 2015", "2015-01-31"), 2015: ("2015", "Fiscal 2015 ended January 30, 2016", "2016-01-30"),
     2016: ("2016", "Fiscal 2016 ended January 28, 2017", "2017-01-28")}
W = lambda y, s, d: (str(y), f"Fiscal {y} will end {s}", d)
vint(2013, [OFFER.format("both "), COMP, MACRO], "a discount-store chain in the United States and, since 2013, Canada",
     "$1.5 billion of shares repurchased in 2013, none in its second half", "During 2013, we repurchased 21.9 million shares of our common stock for a total investment of $1,474 million ($67.41 per share).",
     "Target stores in the United States and Canada, and Target.com", two_segments,
     GA + ", each year from the latest 10-K that reports it, Target alone; the company's adjusted figures (2013 $4.38, 2012 $4.76, 2011 $4.41) also leave out the Canadian Segment, an "
     "operation and not a one-off, so the reported figures stand; " + NOX,
     (("2011", "Fiscal 2011 ended January 28, 2012", "2012-01-28"), E[2012], E[2013], W(2014, "January 31, 2015", "2015-01-31")), " in the United States and 124 in Canada")
quote(K[2013][1], "including 124 stores opened during 2013")
vint(2014, [OFFER.format(""), COMP, MACRO], "a discount-store chain in the United States that announced its exit from Canada in January 2015",
     "no open-market share repurchases in 2014", "No shares were repurchased through open market transactions since the first half of 2013.",
     "Target stores in the United States, and Target.com", one_line,
     "2009-2014: the company's adjusted EPS from continuing operations, each year from the latest 10-K that publishes it; Canada is a discontinued operation from this 10-K, so what the adjusted figures leave out "
     "besides it is one-offs (2014: $4.27 against $3.83 as reported; 2013: $4.38 against $4.20; 2012: $4.76 against $5.00); 2005-2008: " + GA + ", no adjusted figure published; the fiscal 2014 net loss "
     "of $(2.56) a share is the discontinued operation's; " + NOX, (E[2012], E[2013], E[2014], W(2015, "January 30, 2016", "2016-01-30")))
quote(K[2014][1], "Following the Filing, we no longer consolidate our Canadian retail operation.")
vint(2015, [OFFER.format(""), COMP, MACRO], "a discount-store chain in the United States that sold its pharmacy and clinic businesses to CVS in December 2015",
     "$3.4 billion of shares repurchased in 2015; the program of January 2012 raised to $10 billion in June 2015",
     "In June 2015, our Board of Directors authorized a $5 billion expansion of our existing share repurchase program to $10 billion.", "Target stores in the United States, and Target.com", one_line,
     "2009-2015: the company's adjusted EPS from continuing operations, each year from the latest 10-K that publishes it (2015: $4.69 against $5.25 as reported, which holds the gain on the pharmacy and clinic "
     "sale; 2014: $4.22 and 2013: $4.29, both revised, because the beneficial interest asset's reduction is no longer left out); 2006-2008: " + GA + ", no adjusted figure published; " + NOX,
     (E[2013], E[2014], E[2015], W(2016, "January 28, 2017", "2017-01-28")))
vint(2016, [OFFER.format(""), RIVALS, MACRO], "a discount-store chain in the United States with small-format stores and digital channels",
     "$3.7 billion of shares repurchased in 2016; a new $5 billion program authorized in September 2016", "On September 20, 2016, our Board of Directors authorized a new $5 billion share repurchase program.", "Target stores in the United States, and Target.com", one_line,
     "2009-2016: the company's adjusted EPS from continuing operations, each year from the latest 10-K that publishes it (2016: $5.01 against $4.58 as reported, which holds the losses on early retirement of "
     "debt; 2015: $4.69 against $5.25, which holds the gain on the pharmacy and clinic sale); 2007-2008: " + GA + ", no adjusted figure published; " + NOX,
     (E[2014], E[2015], E[2016], W(2017, "February 3, 2018, and will consist of 53 weeks", "2018-02-03")))

quote(K[2016][1], "During 2016, 2015, and 2014 we returned $3,686 million, $3,441 million, and $41 million, respectively, to shareholders through share repurchase.")

# ── e-commerce: each 10-K's own risk factor (the WMT encoding; the theme is live from 2015-01-01, the builder's gate) ──
MOVE = "The continuing migration and evolution of retailing to {} channels has increased our challenges in differentiating ourselves from other retailers."
for y, ch, off_q, off_t, short in (
        (2013, "online and mobile", "designed to enable guests to purchase products seamlessly in stores, online or through mobile devices",
         "it sells online itself: its U.S. retail operations 'are designed to enable guests to purchase products seamlessly in stores, online or through mobile devices'",
         "U.S. guests buy in stores, online or through mobile devices"),
        (2014, "online and mobile", "Digital channel sales growth of more than 30 percent contributed 0.7 percentage points to 2014 comparable sales growth.",
         "it sells online itself: 'Digital channel sales growth of more than 30 percent contributed 0.7 percentage points to 2014 comparable sales growth'", "digital sales added 0.7 points to fiscal 2014 comparable sales"),
        (2015, "online and mobile", "Digital channel sales growth of more than 30 percent contributed 0.8 percentage points to 2015 comparable sales growth.",
         "it sells online itself: 'Digital channel sales growth of more than 30 percent contributed 0.8 percentage points to 2015 comparable sales growth'", "digital sales added 0.8 points to fiscal 2015 comparable sales"),
        (2016, "digital", "Comparable digital channel sales growth of 27 percent contributed 1.0 percentage points of comparable sales growth.",
         "it sells online itself: 'Comparable digital channel sales growth of 27 percent contributed 1.0 percentage points of comparable sales growth' in fiscal 2016", "digital sales added 1.0 points to fiscal 2016 comparable sales")):
    sid, p = K[y]
    quote(p, off_q)
    F["events"].append({"id": sid, "published": SOURCES[sid]["published"], "theme": "ECOMMERCE", "kind": "ecommerce_company_acknowledged", "doc": f"FY{y} 10-K",
                        "risk_quote": quote(p, MOVE.format(ch)), "risk_short": f"the 'migration and evolution of retailing to {ch} channels'", "offering": off_t, "offering_short": short})

# ── the quarterly prints (the 2008-2013 encoding) ───────────────────────────────────────────────────────────────────────────
NEXT = {1: "Q2 FY{f} print (mid-to-late August)", 2: "Q3 FY{f} print (mid-to-late November)", 3: "Q4 FY{f} print (late February)", 4: "Q1 FY{g} print (late May)"}
MON = "January February March April May June July August September October November December".split()
AE = r"Adjusted diluted earnings per share( from continuing operations)?"


def prt(sid, acc, q, fy, end, capital, capital_quotes, basis="adjusted", leaves="", om=None, extra=(), canada=None):
    p = path(acc, "EX-99*.rows.txt")
    f2 = f"{fy % 100:02d}"
    quarter = f"Q{q} FY{f2}"
    src(sid, acc, f"{NAME} {quarter} results (8-K exhibit 99)", f"{quarter}: sales, cost of sales, earnings before interest and taxes, comparable sales, inventory, diluted EPS"
        + (", the full year" if q == 4 else "") + (", the EPS guide" if sid in GUIDED else ""))
    day, when = SOURCES[sid]["published"], SOURCES[sid]["filed"]
    assert "before the open" in when, sid
    k0 = len(LAST)
    cont = (fy, q) >= (2014, 4)                  # Canada discontinued: the statement's diluted EPS from continuing operations
    C = {k: cells(p, lab, after=OPS) for k, lab in (("sales", "Sales" + FN), ("cogs", "Cost of sales" + FN), ("ebit", EBIT), ("sh", "Diluted"))}
    C["eps"] = cells(p, "Continuing operations", after=r"^Diluted earnings.* per share") if cont else cells(p, "Diluted earnings per share", after=OPS)
    if (fy, q) == (2013, 4):                     # the year-ago quarter still had credit card revenues
        C["card"], C["rev"] = cells(p, "Credit card revenues", after=OPS), cells(p, "Total revenues", after=OPS)
    else:
        C["card"], C["rev"] = ["—"] * len(C["sales"]), C["sales"]
    C["adj"] = cells(p, AE)
    two = lambda k: (num(C[k][0]), num(C[k][1]))  # noqa: E731
    sa, rv, cg, cd, eb, e, sh, ad = (two(k) for k in ("sales", "rev", "cogs", "card", "ebit", "eps", "sh", "adj"))
    iv = [num(c) for c in cells(p, "Inventory" + FN, after=POS)]
    ca = [num(c) for c in cells(p, CASH, after=POS)]
    assert len(iv) == (2 if q == 4 else 3), (quarter, iv)
    assert abs(sa[0] + cd[0] - rv[0]) < 1.5 and abs(sa[1] + cd[1] - rv[1]) < 1.5, quarter
    cc = cells(p, "Comparable sales change")
    comps = pct(cc[0])
    raw = {"rev_m": rv[0], "rev_prior_m": rv[1], "sales_m": sa[0], "sales_prior_m": sa[1], "card_m": cd[0], "card_prior_m": cd[1], "cogs_m": cg[0], "cogs_prior_m": cg[1],
           "ebit_m": eb[0], "ebit_prior_m": eb[1], "inv_m": iv[0], "inv_prior_m": iv[-1], "diluted_shares_m": sh[0]}
    gr = pct1(rv[1], rv[0])
    m, m0 = (sa[0] - cg[0]) / sa[0] * 100, (sa[1] - cg[1]) / sa[1] * 100
    o, o0 = eb[0] / rv[0] * 100, eb[1] / rv[1] * 100
    ip = pct1(iv[-1], iv[0])
    quotes = [quote(p, s) for s in capital_quotes]
    cn = f"comparable sales {comps:+.1f}%"
    if canada:
        quotes.append(quote(p, canada[1]))
        cn += f" (U.S. Segment); Canadian Segment earnings before interest and taxes -${canada[0]}M"
    for a, b in extra:
        quotes.append(quote(p, b))
        cn += f"; {a}"
    if (fy, q) == (2013, 4):
        seg = [["retail sales", round(sa[0] / 1000, 3), pct1(sa[1], sa[0])], ["credit card revenues", 0.0, -100.0]]
    elif not cont:                               # the two segments' own sales rows
        us, cn_s = cells(p, "Sales", after=r"^U\.S\. Segment Results ?\(millions\)"), cells(p, "Sales", after=r"^Canadian Segment Results ?\(millions\)")
        assert num(us[0]) + num(cn_s[0]) == sa[0] or abs(num(us[0]) + num(cn_s[0]) - sa[0]) < 1.5, quarter
        seg = [[n, round(num(x[0]) / 1000, 3), pct1(num(x[1]), num(x[0]))] for n, x in (("U.S. Segment sales", us), ("Canadian Segment sales", cn_s))]
    else:
        seg = [["sales", round(sa[0] / 1000, 3), pct1(sa[1], sa[0])]]
    used = ad if basis == "adjusted" else e
    rep = f"${e[0]:.2f} as reported{' from continuing operations' if cont else ''}"
    note = (f"the company's adjusted figure, {rep}" + (f"; it leaves out {leaves}" if leaves else "") if basis == "adjusted"
            else f"as reported; the company's adjusted ${ad[0]:.2f} leaves out {leaves}")
    d = {"quarter": quarter, "fy": fy, "q": q, "published": day, "source": sid, "release": f"{MON[int(day[5:7]) - 1]} {int(day[8:])}", "release_time": when, "period_end": end,
         "raw": raw, "sales_b": round(rv[0] / 1000, 3), "sales_pct": gr, "gross_margin": round(m, 2), "gross_margin_bp": round((m - m0) * 100, 1) + 0.0,
         "op_margin": round(o, 2), "op_margin_bp": round((o - o0) * 100, 1) + 0.0, "inventory_pct": ip, "inventory_gap_pp": round(ip - gr, 1) + 0.0, "comps_pct": comps, "comps_note": cn,
         "segments": seg, "eps_q": used[0], "eps_q_prior": used[1], "eps_q_gaap": e[0], "diluted_shares_m": sh[0], "cash_b": round(ca[0] / 1000, 3), "cash_return_text": capital,
         "next_print": NEXT[q].format(f=f2, g=f"{(fy + 1) % 100:02d}"), "eps_note": note, "quotes": quotes}
    if om:
        d["op_margin_note"] = om[0]
        d["quotes"].append(quote(p, om[1]))
    if q == 4:
        for k, lab in (("ebt", EBT), ("tax", "Provision for income taxes"), ("ni", "Net interest expense")):
            C[k] = cells(p, lab, after=OPS)

        if len(C["adj"]) == 3:                   # a table for the quarter and one for the year (the Q4 FY16 release)
            C["adj"] = C["adj"] + cells(p, AE, nth=1)

        def full(k):                             # quarter, year-ago quarter, change, year, prior year, change
            assert len(C[k]) in (4, 6), (quarter, k, C[k])
            i = len(C[k]) // 2
            return num(C[k][i]), num(C[k][i + 1])

        Y = {k: full(k) for k in ("sales", "rev", "cogs", "ebit", "eps", "sh", "adj", "ebt", "tax", "ni")}
        assert abs(Y["ebit"][0] - Y["ni"][0] - Y["ebt"][0]) < 1.5, quarter
        ocf = "Cash provided by operating activities—continuing operations" if cont else r"Cash (flow )?provided by operations"
        cf, cx = num(cells(p, ocf)[0]), -num(cells(p, "Expenditures for property and equipment")[0])
        t = next(r1(x) for x in text(p)[2] if re.fullmatch(r"Total \| 1,\d{3} \| 1,\d{3} \| \d{3},\d{3} \| \d{3},\d{3}", r1(x)))
        CHECK[p].append(t)
        fl = f"FY{f2}"
        yr = Y["adj" if basis == "adjusted" else "eps"][0]
        d["fy_actual"] = {"fy": fy, "fy_label": fl, "eps_normalized": yr, "revenue_usd_b": round(Y["rev"][0] / 1000, 3), "diluted_shares_m": Y["sh"][0],
                          "normalization_note": (f"{fl} diluted EPS ${yr:.2f} from the {quarter} release" + (f", the company's adjusted figure from continuing operations (${Y['eps'][0]:.2f} as reported)"
                                                 if basis == "adjusted" else "") + ("; Canada became a discontinued operation with this release, and the earlier years keep the FY2013 10-K's basis" if (fy, q) == (2014, 4) else "")),
                          "op_margin": round(Y["ebit"][0] / Y["rev"][0] * 100, 2),
                          "op_margin_note": f"{fl} earnings before interest and taxes ${Y['ebit'][0]:,.0f}M / total revenues ${Y['rev'][0]:,.0f}M ({quarter} release)",
                          "gross_margin": round((Y["sales"][0] - Y["cogs"][0]) / Y["sales"][0] * 100, 2), "sales_growth": pct1(Y["rev"][1], Y["rev"][0]),
                          "comps_pct": pct(cc[2]), "stores": f"{int(num(t.split('|')[1])):,} stores" + (" in the United States and 124 in Canada" if fy == 2013 else ""),
                          "tax_rate": round(Y["tax"][0] / Y["ebt"][0], 4), "tax_note": f"{fl} effective rate: provision ${Y['tax'][0]:,.0f}M / pre-tax ${Y['ebt'][0]:,.0f}M",
                          "net_interest_b": round(Y["ni"][0] / 1000, 3), "fcf_b": round((cf - cx) / 1000, 3),
                          "fcf_note": f"cash provided by operations{' (continuing)' if cont else ''} ${cf:,.0f}M less expenditures for property and equipment ${cx:,.0f}M"}
    d["rows"] = LAST[k0:]
    F["prints"].append(d)


GUIDED = {f"TG{i}" for i in range(80, 96)} - {"TG84"}
BR, BIA, TX, DEBT = "the data breach costs", "the reduction of the beneficial interest asset", "tax items", "the loss on early retirement of debt"
NOREP = "Target did not repurchase any shares of its common stock during the quarter"
prt("TG80", "0000027419-14-000006", 4, 2013, "2014-02-01", "no shares repurchased in the quarter, $1.47 billion in the year", [NOREP], "reported", f"the Canadian Segment, {BR}, {BIA} and {TX}",
    om=("includes $17M of net data breach expense", "The Company incurred $17 million of net expense in the fourth quarter"),
    extra=(("the quarter has 13 weeks against 14", "The three- and twelve-month periods ended February 1, 2014 were 13- and 52-week periods, respectively, compared with 14- and 53- week periods ended February 2, 2013."),),
    canada=(329, "the Canadian Segment generated sales of $623 million and EBIT of $(329) million"))
prt("TG81", "0000027419-14-000018", 1, 2014, "2014-05-03", "no shares repurchased in the quarter", [NOREP], leaves=f"{BR}, {BIA} and card conversion costs, and no longer the Canadian Segment",
    om=("compares with a year-ago quarter that included the $391M gain on the receivables", "Gain on receivables transaction | — | (391) | (100.0)"),
    canada=(211, "Segment EBIT was $(211) million in the first quarter 2014"))
prt("TG82", "0000027419-14-000025", 2, 2014, "2014-08-02", "no open-market share repurchases in the quarter", ["Beyond this settlement, Target did not repurchase additional shares of its common stock."],
    leaves=f"{BR}, {DEBT}, {BIA} and impairments", om=("includes $111M of net data breach expense", "Net pre-tax data breach expenses of $111 million, or (11) cents per share"),
    canada=(204, "Segment EBIT was $(204) million in second quarter"))
prt("TG83", "0000027419-14-000033", 3, 2014, "2014-11-01", "no shares repurchased in the quarter", ["Target did not repurchase any shares of its common stock during the third quarter."],
    leaves=f"{BR}, {BIA}, an impairment and {TX}", canada=(211, "Segment EBIT was $(211) million in the third quarter"))
prt("TG84", "0000027419-15-000008", 4, 2014, "2015-01-31", "no open-market share repurchases in the quarter or the year",
    ["Target did not repurchase any shares of its common stock through open market transactions during fourth quarter or full-year 2014."], leaves=f"{BR}, {BIA} and {TX}",
    extra=(("Canada is a discontinued operation, out of every line", "After-tax losses from discontinued operations were $(3,600) million in fourth quarter, or $(5.59) per share"),))
prt("TG85", "0000027419-15-000015", 1, 2015, "2015-05-02", "$562 million of shares repurchased in the quarter, the first since the second quarter of 2013",
    ["Target returned cash through share repurchase for the first time since the second quarter of 2013, with purchases in the first quarter of $562 million in shares of common stock"],
    leaves=f"restructuring costs and {BR}", om=("includes $103M of restructuring costs", "First quarter 2015 GAAP EPS from continuing operations reflect $103 million of restructuring costs that are excluded from Adjusted EPS."))
prt("TG86", "0000027419-15-000025", 2, 2015, "2015-08-01", "$675 million of shares repurchased in the quarter",
    ["the Company repurchased 8.2 million shares of common stock at an average price of $81.94, for a total investment of $675 million"], leaves=f"restructuring costs, {BR} and {TX}")
prt("TG87", "0000027419-15-000032", 3, 2015, "2015-10-31", "$942 million of shares repurchased in the quarter",
    ["the Company repurchased 12.1 million shares of common stock at an average price of $77.87, for a total investment of $942 million"], leaves=f"impairments, {BR} and restructuring costs",
    om=("includes $86M of impairments, data breach and restructuring costs", "reflecting asset-impairment, data breach and restructuring expenses that were excluded from Adjusted EPS"))
PH = "the pharmacy and clinic businesses, sold in December 2015, are in the year-ago sales and not in this quarter's"
prt("TG88", "0000027419-16-000039", 4, 2015, "2016-01-30", "$1,259 million of shares repurchased in the quarter, $3.4 billion in the year",
    ["The Company repurchased 17.3 million shares of common stock in the fourth quarter, at an average price of $72.70, for a total investment of $1,259 million."],
    leaves="the gain on the sale of the pharmacy and clinic businesses, data breach and restructuring costs", om=("includes the $620M gain on the sale of the pharmacy and clinic businesses", "Gain on sale | (620) | — | (620) | —"),
    extra=(("the sale of the pharmacy and clinic businesses took about $550M off the quarter's sales", "reduced sales for the three and twelve months ended January 30, 2016 by approximately $550 million"),))
prt("TG89", "0000027419-16-000048", 1, 2016, "2016-04-30", "$893 million of shares repurchased in the quarter",
    ["the Company repurchased 11.4 million shares of common stock at an average price of $78.37, for a total investment of $893 million"], leaves=f"{DEBT}, costs of the pharmacy sale and {TX}",
    extra=((PH, "as a 1.2 percent increase in comparable sales was more than offset by the impact of the sale of the pharmacy and clinic businesses"),))
prt("TG90", "0000027419-16-000056", 2, 2016, "2016-07-30", "$1,350 million of shares repurchased in the quarter",
    ["Repurchasing 19.0 million shares of common stock at an average price of $70.91, for a total investment of $1,350 million."], leaves=f"{DEBT} and items of the pharmacy sale",
    extra=((PH, "reflecting a 1.1 percent decrease in comparable sales combined with the removal of pharmacy and clinic revenues from this year’s results"),))
prt("TG91", "0000027419-16-000063", 3, 2016, "2016-10-29", "$878 million of shares repurchased in the quarter; a new $5 billion program authorized in September 2016",
    ["Share repurchases totaling $878 million", "In September 2016, Target’s Board of Directors authorized a new $5 billion share repurchase program."], leaves=f"{TX} and items of the pharmacy sale",
    extra=((PH, "reflecting a 0.2 percent decline in comparable sales combined with the removal of pharmacy and clinic sales from this year’s results"),))
prt("TG92", "0000027419-17-000004", 4, 2016, "2017-01-28", "$565 million of shares repurchased in the quarter", ["Share repurchases totaling $565 million"], leaves="items of the pharmacy sale",
    om=("compares with a year-ago quarter that included the $620M gain on the pharmacy and clinic sale", "Gain on sale | — | (620) | (100.0)"),
    extra=((PH, "reflecting a 1.5 percent decline in comparable sales combined with the removal of pharmacy and clinic sales from this year’s results"),))
prt("TG93", "0000027419-17-000011", 1, 2017, "2017-04-29", "$305 million of shares repurchased in the quarter",
    ["the Company repurchased 4.9 million shares of common stock at an average price of $61.68, for a total investment of $305 million"], leaves=TX)
prt("TG94", "0000027419-17-000024", 2, 2017, "2017-07-29", "$296 million of shares repurchased in the quarter",
    ["Repurchases of 5.6 million shares of common stock at an average price of $52.45, for a total investment of $296 million."], leaves=TX)
prt("TG95", "0000027419-17-000031", 3, 2017, "2017-10-28", "$171 million of shares repurchased in the quarter", ["Share repurchases totaling $171 million"], leaves=f"{DEBT} and {TX}")

# ── guides: a fiscal-year EPS figure or range is a field; words and a single quarter's range are shown. From fiscal 2014 the company's adjusted EPS leaves out one-offs only,
#    the Canadian Segment included in it, so its range is the one read (a guide given without an announced item) ──
GUIDES = []
E99 = "EX-99*.rows.txt"
ACC = lambda sid: SOURCES[sid]["url"].split("/")[-1][:-4]  # noqa: E731


def guide(sid, fy, doc, quotes, new=None, pat=E99, **kw):
    if new:
        src(sid, new[0], new[1], new[2])
    p = path(ACC(sid), pat)
    GUIDES.append({"fy": fy, "published": SOURCES[sid]["published"], "source": sid, "doc": doc, "quotes": [quote(p, s) for s in quotes], **kw})


S99, K8 = "(8-K exhibit 99)", "8-K__*.rows.txt"
A14 = "the company's adjusted figure, the Canadian Segment included; it leaves out {}"
ACO = "the company's adjusted figure from continuing operations{}"
guide("TG80", 2014, "Q4 FY13 release", ["For full-year 2014, Target expects Adjusted EPS of $3.85 to $4.15, reflecting operating results in our U.S. and Canadian Segments.",
      "beginning with first quarter 2014, the company will no longer exclude Canadian Segment results from Adjusted EPS",
      "This measure excludes approximately (7) cents related to the expected reduction of the beneficial interest asset"], eps_guide=[3.85, 4.15],
      eps_guide_note=A14.format("about 7 cents for the beneficial interest asset and any data breach costs, not estimated"))
guide("TG81", 2014, "Q1 FY14 release", ["Target now expects Adjusted EPS, reflecting operating results in its U.S. and Canadian Segments, of $3.60 to $3.90, compared with prior guidance of $3.85 to $4.15."],
      eps_guide=[3.60, 3.90], eps_guide_note=A14.format("about 7 cents for the beneficial interest asset and any data breach costs, not estimated"))
guide("TG96", 2014, "release of August 5, 2014 on the data breach", ["the Company’s second quarter financial results are expected to include gross expenses of $148 million, partially offset by a $38 million insurance receivable, "
      "related to the December 2013 data breach", "will be within a range around $0.78, compared with prior guidance of $0.85 to $1.00 per share"],
      new=("0001104659-14-056760", f"{NAME} release on second-quarter data breach expenses {S99}", "the accrual for the data breach claims; second-quarter adjusted EPS around $0.78"),
      fy_words="second-quarter adjusted EPS 'within a range around $0.78, compared with prior guidance of $0.85 to $1.00', and $148 million of gross data breach expenses")
guide("TG82", 2014, "Q2 FY14 release", ["Target now expects full-year 2014 Adjusted EPS of $3.10 to $3.30, compared with prior guidance of $3.60 to $3.90. Full-year 2014 GAAP EPS is expected to be (48) cents below Adjusted EPS"],
      eps_guide=[3.10, 3.30], eps_guide_note=A14.format("48 cents of data breach costs, debt retirement losses and other items"))
guide("TG83", 2014, "Q3 FY14 release", ["Target expects full-year 2014 Adjusted EPS of $3.15 to $3.25. Full-year 2014 GAAP EPS is expected to be (45) cents below Adjusted EPS"],
      eps_guide=[3.15, 3.25], eps_guide_note=A14.format("45 cents of data breach costs, debt retirement losses and other items"))
guide("TG97", 2014, "release of January 15, 2015 on Canada", ["it plans to discontinue operating stores in Canada through its indirect wholly-owned subsidiary",
      "Target Corporation expects to report approximately $5.4 billion of pre-tax losses on discontinued operations in the fourth quarter of 2014",
      "The Company expects to report fourth quarter adjusted EPS, reflecting results from continuing operations, of $1.43 to $1.47"],
      new=("0000027419-15-000005", f"{NAME} release on the exit from Canada {S99}", "the plan to discontinue the Canadian stores; the expected loss; fourth-quarter adjusted EPS from continuing operations"), pat="EX-99.A*.rows.txt",
      fy_words="the Canadian stores to be discontinued, with 'approximately $5.4 billion of pre-tax losses on discontinued operations in the fourth quarter of 2014'; fourth-quarter adjusted EPS from continuing "
      "operations of $1.43 to $1.47, no full-year figure on that basis")
Q115 = "first-quarter adjusted EPS of $0.95 to $1.05, the full-year guidance to follow at a meeting on March 3, 2015"
guide("TG84", 2015, "Q4 FY14 release", ["In first quarter 2015, Target expects Adjusted EPS, reflecting results of operations in its single-segment business, of $0.95 to $1.05",
      "The Company will provide full-year 2015 guidance at its meeting with the financial community on March 3, 2015"], fy_words=Q115)
guide("TG103", 2015, "8-K of March 10, 2015 on severance", ["Target expects to incur severance costs of approximately $100 million"],
      new=("0001104659-15-018413", f"{NAME} 8-K of March 10, 2015", "severance costs of about $100 million in the first quarter of fiscal 2015"), pat=K8,
      fy_words="first-quarter adjusted EPS of $0.95 to $1.05 (Q4 FY14 release); severance costs 'of approximately $100 million' in the first quarter")
guide("TG85", 2015, "Q1 FY15 release", ["The Company now expects full-year 2015 Adjusted EPS of $4.50 to $4.65, compared with prior guidance of $4.45 to $4.65."], eps_guide=[4.50, 4.65],
      eps_guide_note=ACO.format(""))
guide("TG98", 2015, "8-K of June 15, 2015 on the pharmacy sale", ["pursuant to which Target agreed to sell its pharmacy and clinic businesses to CVS for a cash purchase price of $1.887 billion"],
      new=("0001104659-15-045263", f"{NAME} 8-K of June 15, 2015", "the agreement to sell the pharmacy and clinic businesses to CVS"), pat=K8,
      fy_words="the pharmacy and clinic businesses to be sold to CVS 'for a cash purchase price of $1.887 billion'")
guide("TG86", 2015, "Q2 FY15 release", ["The Company now expects full-year 2015 Adjusted EPS of $4.60 to $4.75, compared with prior guidance of $4.50 to $4.65."], eps_guide=[4.60, 4.75], eps_guide_note=ACO.format(""))
guide("TG87", 2015, "Q3 FY15 release", ["The Company now expects full-year 2015 Adjusted EPS of $4.65 to $4.75, compared with prior guidance of $4.60 to $4.75.",
      "or any impact from the potential close of the pharmacy sale transaction with CVS"], eps_guide=[4.65, 4.75], eps_guide_note=ACO.format("; the pharmacy sale's effect is in neither figure"))
guide("TG99", 2015, "8-K of December 16, 2015 on the pharmacy sale", ["pursuant to which Target sold its pharmacy and clinic businesses to CVS"],
      new=("0001104659-15-085029", f"{NAME} 8-K of December 16, 2015", "the closing of the pharmacy and clinic sale to CVS"), pat=K8, fy_words="the pharmacy and clinic businesses sold to CVS on December 16, 2015")
guide("TG88", 2016, "Q4 FY15 release", ["For full-year 2016, Target expects GAAP EPS from continuing operations and Adjusted EPS of $5.20 to $5.40"], eps_guide=[5.20, 5.40],
      eps_guide_note="from continuing operations, reported and adjusted alike")
guide("TG89", 2016, "Q1 FY16 release", ["Target currently believes full-year adjusted EPS within its prior guidance range is achievable"], fy_words="adjusted EPS 'within its prior guidance range is achievable'")
guide("TG90", 2016, "Q2 FY16 release", ["The Company expects full-year 2016 Adjusted EPS of $4.80 to $5.20, compared with prior guidance of $5.20 to $5.40.",
      "Target now expects GAAP EPS from continuing operations of $4.36 to $4.76"], eps_guide=[4.80, 5.20], eps_guide_note=ACO.format("; $4.36-4.76 as reported, with the debt retirement losses"))
guide("TG91", 2016, "Q3 FY16 release", ["The Company expects full-year 2016 Adjusted EPS of $5.10 to $5.30, compared with prior guidance of $4.80 to $5.20.",
      "Target now expects GAAP EPS from continuing operations of $4.67 to $4.87"], eps_guide=[5.10, 5.30], eps_guide_note=ACO.format("; $4.67-4.87 as reported, with the debt retirement losses"))
guide("TG92", 2017, "Q4 FY16 release", ["For full-year 2017, Target expects a low-single digit decline in comparable sales, and both GAAP EPS from continuing operations and Adjusted EPS of $3.80 to $4.20."],
      eps_guide=[3.80, 4.20], eps_guide_note="from continuing operations, reported and adjusted alike; comparable sales to decline by a low-single digit")
guide("TG93", 2017, "Q1 FY17 release", ["better-than-expected first quarter performance increases the probability that the Company will finish the year above the midpoint of its prior guidance"],
      fy_words="the first quarter 'increases the probability that the Company will finish the year above the midpoint of its prior guidance'")
guide("TG94", 2017, "Q2 FY17 release", ["the Company now expects GAAP EPS from continuing operations of $4.35 to $4.55, and Adjusted EPS of $4.34 to $4.54, compared with prior guidance of $3.80 to $4.20"],
      eps_guide=[4.34, 4.54], eps_guide_note=ACO.format("; $4.35-4.55 as reported"))
guide("TG95", 2017, "Q3 FY17 release", ["the Company now expects GAAP EPS from continuing operations of $4.38 to $4.58 and Adjusted EPS of $4.40 to $4.60"],
      eps_guide=[4.40, 4.60], eps_guide_note=ACO.format("; $4.38-4.58 as reported"))
GUIDES.sort(key=lambda x: x["published"])
F["guides"] += GUIDES

# ── dividends, each change from the first filing that states the rate ──
Q = "10-Q__*.rows.txt"
src("TG100", "0000027419-15-000029", f"{NAME} Q2 FY15 10-Q", "the dividend of $0.56 a quarter")
src("TG101", "0000027419-16-000058", f"{NAME} Q2 FY16 10-Q", "the dividend of $0.60 a quarter")
src("TG102", "0000027419-17-000027", f"{NAME} Q2 FY17 10-Q", "the dividend of $0.62 a quarter")
for sid, r, s, pat in (("TG82", 0.52, "the Board of Directors increased the quarterly dividend 21 percent from 43 cents to 52 cents per share, beginning with the dividend payable on September 10, 2014", E99),
                       ("TG100", 0.56, "We declared dividends totaling $356 million ($0.56 per share) in second quarter 2015", Q),
                       ("TG101", 0.60, "We declared dividends totaling $346 million ($0.60 per share) in second quarter 2016", Q),
                       ("TG102", 0.62, "We declared dividends totaling $343 million ($0.62 per share) in second quarter 2017", Q)):
    F["dividends"].append({"published": SOURCES[sid]["published"], "source": sid, "quarterly": r,
                           "note": f"${r * 4:.2f} a year: ${r:.2f} {'a quarter' if sid == 'TG82' else 'declared for the quarter'} ({SOURCES[sid]['title'][len(NAME) + 1:]})", "quote": quote(path(ACC(sid), pat), s)})

# ── Yahoo's closes against the 10-Ks' tables of quarterly high and low closing prices ──
CL = {dt.datetime.fromtimestamp(t + off, dt.timezone.utc).date().isoformat(): c for t, c in zip(chart["timestamp"], _q["close"]) if c is not None}
D91 = lambda e, k: (dt.date.fromisoformat(e) + dt.timedelta(days=1 + 91 * k)).isoformat()  # noqa: E731
YE = {2011: "2012-01-28", 2012: "2013-02-02", 2013: "2014-02-01", 2014: "2015-01-31", 2015: "2016-01-30", 2016: "2017-01-28"}
for y, (sid, p) in K.items():
    hi, lo = figs(p, "High", 10), figs(p, "Low", 10)
    w = 0
    for k in range(4):
        for j, yy in ((0, y), (1, y - 1)):
            a, b = D91(YE[yy - 1], k), D91(YE[yy - 1], k + 1) if k < 3 else D91(YE[yy], 0)
            c = [CL[d] for d in CL if a <= d < b]
            w = max(w, abs(max(c) - hi[2 * k + j]), abs(min(c) - lo[2 * k + j]))
    F["price_check_usd"][f"FY{y} 10-K, FY{y - 1}-FY{y}"] = round(w, 3)
print("largest gap between Yahoo's quarterly high and low closes and the 10-Ks', $:", F["price_check_usd"])
assert max(F["price_check_usd"].values()) < 0.011

F["_doc"] += DOC
F["sources"] = dict(sorted({**F["sources"], **SOURCES}.items(), key=lambda x: int(x[0][2:])))
assert dump(cut_back(F)) == dump(OLD), "an earlier fact changed"
used = json.dumps({k: v for k, v in F.items() if k != "sources"})
assert all(f'"{i}"' in used for i in SOURCES), [i for i in SOURCES if f'"{i}"' not in used]
js = dump(F)
json.dump(CHECK, open(os.path.join(SP, "checklist_tgt_2014.json"), "w"), ensure_ascii=False, indent=1)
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
