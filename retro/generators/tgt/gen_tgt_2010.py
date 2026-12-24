#!/usr/bin/env python3
"""Extend retro/facts/TGT.json (Target Corporation, NYSE: TGT, CIK 27419) with 2010-2013 from the company's own filings.

The committed 2008-2009 sheet is the base: every fact published by 2009-12-31 is taken from the sheet on disk and must hash to OLD_SHA, the
sheet gen_tgt.py writes, so no earlier fact can change. The new facts are only appended, with gen_tgt.py's readers (its helper part is run in
memory): each figure from its own labelled row, every rate computed, every quoted sentence asserted in its own filing word for word and
written to <dir>/checklist_tgt_2010.json. No filing accepted after 2013-12-31 is read. The downloads (keep them outside the repository):

    python3 retro/tools/edgar.py index 27419 <dir>
    python3 retro/tools/edgar.py fetch 27419 <dir> --from 2010-01-01 --to 2013-12-31 --forms 8-K 8-K/A 10-Q 10-Q/A 10-K 10-K/A
    python3 retro/tools/edgar.py fetch 27419 <dir> --from 2003-04-01 --to 2006-04-30 --forms 10-K \\
        --acc 0001047469-03-013199 0001047469-04-010838 0001104659-05-015954 0001104659-06-024036

    python3 -I retro/generators/tgt/gen_tgt_2010.py --filings <dir> [--out retro/facts/TGT.json] [--check]
    python3 -I retro/tools/verbatim.py <dir>/checklist_tgt_2010.json
"""
import copy
import datetime as dt
import hashlib
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
OLD_SHA = "cb4c04484b94234ed89a53f21ae8d7db214a7ade4f6e24c2cdaebac42ed28c82"
START, END = "2010-01-01", "2013-12-31"
with open(os.path.join(HERE, "gen_tgt.py"), encoding="utf-8") as _fh:
    _head = _fh.read().split("# ── sources: the annual reports")[0]
g = {"__file__": os.path.join(HERE, "gen_tgt.py"), "__name__": "gen_tgt", "__doc__": __doc__}
exec(compile(_head, g["__file__"], "exec"), g)
g["CUT"] = END                                   # pub() refuses a filing that counts from a later day
A, SP, path, text, quote, num, NUM, row, src, SOURCES, CHECK, LAST_ROW, pct1, chart, off, _q = (g[k] for k in (
    "A", "SP", "path", "text", "quote", "num", "NUM", "row", "src", "SOURCES", "CHECK", "LAST_ROW", "pct1", "chart", "off", "_q"))
NAME = "Target Corporation"
dump = lambda o: json.dumps(o, ensure_ascii=False, indent=1) + "\n"
DOC = (" 2010-2013 (gen_tgt_2010.py) only appends; a vintage's 'card_business' false drops the credit card losses from the frozen texts after the receivables were sold.")
with open(os.path.join(os.path.dirname(os.path.dirname(HERE)), "facts", "TGT.json"), encoding="utf-8") as fh:
    F = json.load(fh)


def cut_back(f):
    """the sheet as it stood before this range: every fact published by 2009-12-31"""
    o = {}
    for k, x in f.items():
        if isinstance(x, list):
            x = [y for y in x if y["published"] < START]
        elif k == "sources":
            x = {i: s for i, s in x.items() if s["published"] < START}
        elif k == "_doc":
            x = x.replace(DOC, "")
        elif k == "price_check_usd":
            x = {i: v for i, v in x.items() if int(i[2:6]) <= 2008}
        o[k] = x
    return o


OLD = cut_back(F)
assert hashlib.sha256(dump(OLD).encode()).hexdigest() == OLD_SHA, "the 2008-2009 facts differ from the committed 2008-2009 sheet"
F = copy.deepcopy(OLD)
r1 = lambda s: re.sub(r"\s+", " ", s).strip()
OPS, POS = r"^Consolidated Statements? of Operations", r"^Consolidated Statements? of Financial Position"

# ── the vintages: the FY2009 to FY2012 10-Ks ────────────────────────────────────────────────────────────────────────────────
K = {}
for y, sid, acc, sup in ((2009, "TG40", "0001047469-10-002121", "history vintage FY2009 (2004-2009); the fiscal 2010 outlook in words; the dividend; the 'why'"),
                         (2010, "TG41", "0001047469-11-002032", "history vintage FY2010 (2005-2010); the fiscal 2011 outlook in words; the dividend; the 'why'"),
                         (2011, "TG42", "0001047469-12-002714", "history vintage FY2011 (2006-2011); the dividend; the 'why'"),
                         (2012, "TG43", "0001047469-13-003100", "history vintage FY2012 (2007-2012); the dividend; the 'why'")):
    src(sid, acc, f"{NAME} FY{y} 10-K", sup)
    K[y] = (sid, path(acc, "10-K__*.rows.txt"))
OLD10K = {"TG6": ("0001047469-03-013199", 2000, 2), "TG7": ("0001047469-04-010838", 2001, 2), "TG8": ("0001104659-05-015954", 2002, 2), "TG9": ("0001104659-06-024036", 2003, 2)}
FIRST = {}                                       # the first year's diluted shares: the latest 10-K that reports the year (its three-year statement of operations)
for sid, (acc, y, k) in OLD10K.items():
    assert OLD["sources"][sid]["url"].endswith(acc + ".txt")
    hits = [(p, x) for p in g["glob"].glob(os.path.join(SP, "tenk", acc, "EX-13*.rows.txt")) + g["glob"].glob(os.path.join(SP, "tenk", acc, "10-K__*.rows.txt"))
            for x in text(p)[2] if re.fullmatch(r"Diluted \| [\d.]+ \| [\d.]+ \| [\d.]+", r1(x)) and float(r1(x).split("|")[1]) > 100]
    assert len(hits) == 1, (sid, hits)
    CHECK.setdefault(hits[0][0], []).append(r1(hits[0][1]))
    FIRST[y] = (float(r1(hits[0][1]).split("|")[1 + k]), sid)
ADJ = {2011: "the company's adjusted figures (2011 $4.41, 2010 $3.86, 2009 $3.26) also leave out the Canadian Segment, an operation and not a one-off, so the reported figures stand",
       2012: "the company's adjusted figures (2012 $4.76, 2011 $4.41, 2010 $3.86) also leave out the Canadian Segment, an operation and not a one-off, so the reported figures stand"}
for s in ("Diluted earnings per share (c) | 4.41", "Diluted earnings per share (c) | 3.86", "Diluted earnings per share (c) | 3.26"):
    quote(K[2011][1], s)
quote(K[2012][1], "Diluted earnings per share (e) | 4.76")
SEL = {}
for y, (sid, p) in K.items():                    # six years of selected data
    ys = [str(y - k) for k in range(6)]
    SEL[y] = (dict(zip(ys, row(p, "Total revenues", 6))), dict(zip(ys, row(p, "Diluted earnings per share", 6))))


def one(p, label, n=3, nth=0, after=None):
    return row(p, label, n, nth=nth, after=after)


ST = r"^Sales \| [\d,]+ \| [\d,]+ \| [\d,]+$"     # the statement of operations' sales row: three figures, no change columns


def vint(y, whyq, tail, capital, repo, line, basis="", ends=(), card=True):
    sid, p = K[y]
    prev = F["history_vintages"][-1]
    fl, ys = f"FY{y % 100:02d}", [str(y), str(y - 1)]
    k10 = f"FY{y} 10-K"
    o = {k: {} for k in ("eps_gaap", "eps_normalized", "eps_sources", "revenue_usd_b", "revenue_sources", "diluted_shares_m", "shares_sources")}
    for yy in map(str, range(y - 9, y + 1)):
        if yy in SEL[y][1]:
            e, r, s = SEL[y][1][yy], round(SEL[y][0][yy] / 1000, 3), sid
            if yy in prev["eps_gaap"]:           # no 10-K of this range restates a year
                assert (e, r) == (prev["eps_gaap"][yy], prev["revenue_usd_b"][yy]), (y, yy)
            o["eps_gaap"][yy] = o["eps_normalized"][yy] = e
            o["eps_sources"][yy], o["revenue_usd_b"][yy], o["revenue_sources"][yy] = s, r, s
        else:
            for k in ("eps_gaap", "eps_normalized", "eps_sources", "revenue_usd_b", "revenue_sources"):
                o[k][yy] = prev[k][yy]
    sh, s0 = FIRST[y - 9]
    lines = [r1(x) for x in text(p)[2]]
    i0 = next(i for i, x in enumerate(lines) if re.match(ST, x)) - 1
    st = "^" + re.escape(lines[i0 + 1]) + "$"
    CHECK.setdefault(p, []).append(lines[i0 + 1])
    sa = [num(c) for c in lines[i0 + 1].split("|")[1:]]
    rv, cg, ebit, ni, ebt, tax = (one(p, lab, after=st) for lab in ("Total revenues", "Cost of sales", "Earnings before interest expense and income taxes", "Net interest expense",
                                                                    "Earnings before income taxes", "Provision for income taxes"))
    dil = one(p, "Diluted", after=st)
    assert rv[0] == SEL[y][0][str(y)] and abs(ebit[0] - ni[0] - ebt[0]) < 1.5, y
    o["diluted_shares_m"] = {str(y - 9): sh, str(y): dil[0]}
    o["shares_sources"] = {str(y - 9): s0, str(y): sid}
    cf, cx = one(p, "Cash flow provided by operations")[0], -one(p, "Expenditures for property and equipment")[0]
    ca = one(p, r"Cash and cash equivalents, including .*", 2)[0]
    t = next(x for x in lines if re.fullmatch(r"Total \| 1,\d{3} \| \d{3},\d{3}", x))
    cm = next(x for x in lines if re.match(r"Comparable-store sales( change)? \| ", x) and "%" in x)
    CHECK[p] += [t, cm]
    c0 = cm.split("|")[1].strip()
    comps = float(c0.strip("()%")) * (-1 if c0.startswith("(") else 1)
    quote(p, "Our fiscal year ends on the Saturday nearest January 31.")
    for q in ends:
        quote(p, q[1])
    dv = next(x for x in lines if re.match(r"Dividends declared per share \| ", x))
    CHECK[p].append(dv)
    rate = num(dv.split("|")[7])                 # the fourth quarter's, this year's column
    card_m = [rv[k] - sa[k] for k in (0, 1)]
    norm = ("diluted EPS (from continuing operations where the 10-K reports the line), each year from the latest 10-K that reports it, Target alone; "
            + ("2001's company figure before unusual items also includes Marshall Field's and Mervyn's, so the reported figure stands; " if y - 9 <= 2001 else "")
            + (ADJ[y] + "; " if y in ADJ else "") + "no year's one-offs come near half its income, so no year is excluded")
    srcs = [sid] + [s for s in sorted({*o["eps_sources"].values(), *o["revenue_sources"].values(), *o["shares_sources"].values()} - {sid}, key=lambda s: -int(s[2:]))]
    v = {"published": SOURCES[sid]["published"], "sources": srcs, "company": NAME, "exchange": "NYSE", "fy_label": fl,
         "why": "Target: " + "; ".join(f"'{quote(p, s)}'" for s in whyq) + f" (the {k10}'s own words): {tail}, whose demand follows consumer spending by its own account; no disruption theme is live for it",
         "fiscal_year_ends": {a: b for a, _, b in ends}, **o, "normalization": norm, "pe_window_start": None, "margin_signal_name": "Operating margin change",
         "prev_fy_op_margin": round(ebit[0] / rv[0] * 100, 2), "prev_fy_op_margin_note": f"{fl} earnings before interest and taxes ${ebit[0]:,.0f}M / total revenues ${rv[0]:,.0f}M ({k10})",
         "prev_fy_gross_margin": round((sa[0] - cg[0]) / sa[0] * 100, 2), "prev_fy_sales_growth": pct1(rv[1], rv[0]), "prev_fy_comps": comps,
         "prev_fy_stores": f"{int(num(t.split('|')[1])):,} stores", "tax_rate": round(tax[0] / ebt[0], 4),
         "tax_note": f"{fl} effective rate: provision ${tax[0]:,.0f}M / pre-tax earnings ${ebt[0]:,.0f}M ({k10})",
         "net_interest_b": round(ni[0] / 1000, 3), "net_interest_note": f"{fl} net interest expense ({k10})", "fcf_b": round((cf - cx) / 1000, 3), "fcf_label": fl,
         "fcf_note": f"cash flow provided by operations ${cf:,.0f}M less expenditures for property and equipment ${cx:,.0f}M", "cash_b": round(ca / 1000, 3),
         "cash_return_text": capital, "capital_quote": quote(p, repo), "business_line": line,
         "groups": [["Retail sales", round(sa[0] / 1000, 3), pct1(sa[1], sa[0])], ["Credit card revenues", round(card_m[0] / 1000, 3), pct1(card_m[1], card_m[0])]],
         "groups_basis": f"{fl} revenue lines ({k10}){basis}", "dividend_annual": round(rate * 4, 2),
         "dividend_note": f"${rate * 4:.2f} a year: ${rate:.2f} declared in the last quarter of {fl} ({k10})"}
    if not card:
        v["card_business"] = False
    F["history_vintages"].append(v)


OFFER = "We offer both everyday essentials and fashionable, differentiated merchandise at discounted prices."
COMP = "The retail business is highly competitive."
US = "All of our stores are {}located within the United States, making our results highly dependent on U.S. consumer confidence and the health of the U.S. economy."
LINE = "Target and SuperTarget discount stores, Target.com and the Target credit cards"
vint(2009, [OFFER, COMP, US.format("")], "a discount-store chain with a credit card business",
     "$423 million of shares repurchased in January 2010, when the open-market program resumed", "In November 2007, our Board of Directors authorized the repurchase of $10 billion of our common stock.", LINE,
     ends=(("2007", "iscal year 2007 (2007) ended February 2, 2008", "2008-02-02"), ("2008", "iscal year 2008 (2008) ended January 31, 2009", "2009-01-31"),
           ("2009", "iscal year 2009 (2009) ended January 30, 2010", "2010-01-30")))
vint(2010, [OFFER, COMP, US.format("")], "a discount-store chain with a credit card business",
     "$2.5 billion of shares repurchased in 2010 under the $10 billion program of November 2007", "In November 2007, our Board of Directors authorized the repurchase of $10 billion of our common stock.", LINE,
     ends=(("2008", "iscal year 2008 ended January 31, 2009", "2009-01-31"), ("2009", "iscal year 2009 ended January 30, 2010", "2010-01-30"),
           ("2010", "iscal year 2010 ended January 29, 2011", "2011-01-29")))
vint(2011, [OFFER, COMP, US.format("currently ")], "a discount-store chain with a credit card business and stores planned in Canada for 2013",
     "$1.9 billion of shares repurchased in 2011; $279 million left on the $10 billion program at the year's end, a new $5 billion program authorized in January 2012",
     "As of January 28, 2012, we have $279 million remaining capacity on this authorization", LINE,
     ends=(("2009", "Fiscal 2009 ended January 30, 2010", "2010-01-30"), ("2010", "Fiscal 2010 ended January 29, 2011", "2011-01-29"), ("2011", "Fiscal 2011 ended January 28, 2012", "2012-01-28"),
           ("2012", "Fiscal 2012 will end on February 2, 2013, and will consist of 53 weeks", "2013-02-02")))
quote(K[2012][1], "In the first quarter of 2013, we sold our credit card receivables portfolio.")
vint(2012, [OFFER, COMP, "Our earnings are highly susceptible to the state of macroeconomic conditions and consumer confidence in the United States."],
     "a discount-store chain that is opening its first stores in Canada and has sold its credit card receivables",
     "$1.9 billion of shares repurchased in 2012 under the $10 billion program and the $5 billion program of January 2012",
     "During the first quarter of 2012, we completed a $10 billion share repurchase program authorized by our Board of Directors in November 2007, and began repurchasing shares under a new $5 billion "
     "program authorized by our Board of Directors in January 2012.", "Target discount stores in the United States and, from 2013, Canada, and Target.com",
     basis="; the credit card receivables were sold in the first quarter of 2013",
     ends=(("2010", "Fiscal 2010 ended January 29, 2011", "2011-01-29"), ("2011", "Fiscal 2011 ended January 28, 2012", "2012-01-28"), ("2012", "Fiscal 2012 ended on February 2, 2013", "2013-02-02"),
           ("2013", "Fiscal 2013 will end on February 1, 2014", "2014-02-01")), card=False)

# ── the quarterly prints (the 2008-2009 encoding) ───────────────────────────────────────────────────────────────────────────
NEXT = {1: "Q2 FY{f} print (mid-to-late August)", 2: "Q3 FY{f} print (mid-to-late November)", 3: "Q4 FY{f} print (late February)", 4: "Q1 FY{g} print (late May)"}
MON = "January February March April May June July August September October November December".split()


def first2(p, label, after=None, nth=0):
    """the figures of the row (this quarter, the year-ago quarter first); the row goes to the checklist"""
    lines = text(p)[2]
    i0 = next(i for i, x in enumerate(lines) if re.search(after, x)) + 1 if after else 0
    x = [r1(z) for z in lines[i0:] if "|" in z and re.fullmatch(label, z.split("|")[0].strip())][nth]
    CHECK.setdefault(p, []).append(x)
    LAST_ROW.append(x)
    return [num(c.strip()) for c in x.split("|")[1:] if NUM.match(c.strip())]


def prt(sid, acc, q, fy, end, capital, capital_quotes, adj=None, eps=None, om=None, note="", ebit_ca=None, weeks=None):
    p = path(acc, "EX-99*.rows.txt")
    f2 = f"{fy % 100:02d}"
    quarter = f"Q{q} FY{f2}"
    src(sid, acc, f"{NAME} {quarter} results (8-K exhibit 99)", f"{quarter}: total revenues, retail sales, cost of sales, earnings before interest and taxes, comparable-store sales, inventory, "
        "diluted EPS" + (", the full year" if q == 4 else "") + (", the EPS guide" if sid in GUIDED else ""))
    day, when = SOURCES[sid]["published"], SOURCES[sid]["filed"]
    assert "before the open" in when, sid
    k0 = len(LAST_ROW)
    R = {k: first2(p, lab, after=OPS) for k, lab in (("sales", "Sales"), ("rev", "Total revenues"), ("cogs", "Cost of sales"), ("card", "Credit card revenues"),
                                                     ("ebit", "Earnings before interest expense and income taxes"), ("eps", "Diluted earnings per share"), ("sh", "Diluted"))}
    sa, rv, cg, cd, eb, e, sh = (R[k] for k in ("sales", "rev", "cogs", "card", "ebit", "eps", "sh"))
    iv = first2(p, "Inventory", after=POS)
    ca = first2(p, r"Cash and cash equivalents, including .*", after=POS)
    assert abs(sa[0] + cd[0] - rv[0]) < 1.5 and abs(sa[1] + cd[1] - rv[1]) < 1.5, quarter
    cr = next(r1(x) for x in text(p)[2] if re.match(r"Comparable(-store)? sales( change)?( \(\w\))? \| \(?\d", x))
    CHECK[p].append(cr)
    c0 = cr.split("|")[1].strip()
    comps = float(c0.strip("()% ")) * (-1 if c0.startswith("(") else 1)
    raw = {"rev_m": rv[0], "rev_prior_m": rv[1], "sales_m": sa[0], "sales_prior_m": sa[1], "card_m": cd[0], "card_prior_m": cd[1], "cogs_m": cg[0], "cogs_prior_m": cg[1],
           "ebit_m": eb[0], "ebit_prior_m": eb[1], "inv_m": iv[0], "inv_prior_m": iv[-1], "diluted_shares_m": sh[0]}
    gr = pct1(rv[1], rv[0])
    m, m0 = (sa[0] - cg[0]) / sa[0] * 100, (sa[1] - cg[1]) / sa[1] * 100
    o, o0 = eb[0] / rv[0] * 100, eb[1] / rv[1] * 100
    ip = pct1(iv[-1], iv[0])
    name = "comparable-store sales" if cr.startswith("Comparable-store") else "comparable sales"
    cn = f"{name} {comps:+.1f}%" + (note and f" ({note})")
    quotes = [quote(p, s) for s in capital_quotes]
    if ebit_ca:                                  # the Canadian Segment, from the first release that reports it
        quotes.append(quote(p, ebit_ca[1]))
        cn += f"; Canadian Segment earnings before interest and taxes -${ebit_ca[0]}M"
    if weeks:
        quotes.append(quote(p, weeks[1]))
        cn += f"; {weeks[0]}"
    d = {"quarter": quarter, "fy": fy, "q": q, "published": day, "source": sid, "release": f"{MON[int(day[5:7]) - 1]} {int(day[8:])}", "release_time": when, "period_end": end,
         "raw": raw, "sales_b": round(rv[0] / 1000, 3), "sales_pct": gr, "gross_margin": round(m, 2), "gross_margin_bp": round((m - m0) * 100, 1) + 0.0,
         "op_margin": round(o, 2), "op_margin_bp": round((o - o0) * 100, 1) + 0.0, "inventory_pct": ip, "inventory_gap_pp": round(ip - gr, 1) + 0.0, "comps_pct": comps, "comps_note": cn,
         "segments": [["retail sales", round(sa[0] / 1000, 3), pct1(sa[1], sa[0])], ["credit card revenues", round(cd[0] / 1000, 3), pct1(cd[1], cd[0])]],
         "eps_q": e[0], "eps_q_prior": e[1], "diluted_shares_m": sh[0], "cash_b": round(ca[0] / 1000, 3), "cash_return_text": capital,
         "next_print": NEXT[q].format(f=f2, g=f"{(fy + 1) % 100:02d}"), "rows": LAST_ROW[k0:] + [cr], "quotes": quotes}
    if adj:                                      # the company's adjusted EPS: shown, never used (it leaves out the Canadian Segment, an operation)
        d["quotes"].append(quote(p, adj[1]))
        eps = (f"as reported; the company's adjusted ${adj[0]:.2f} leaves out the Canadian Segment{adj[2]}", None)
    if eps:
        d["eps_note"] = eps[0]
        if eps[1]:
            d["quotes"].append(quote(p, eps[1]))
    if om:
        d["op_margin_note"] = om[0]
        d["quotes"].append(quote(p, om[1]))
    if q == 4:
        T4 = {**R, "ebt": first2(p, "Earnings before income taxes", after=OPS), "tax": first2(p, "Provision for income taxes", after=OPS), "ni": first2(p, "Net interest expense", after=OPS)}

        def full(v):                             # quarter, year-ago quarter, (change), year, prior year, (change): unsigned changes parse as figures
            return (v[2], v[3]) if len(v) == 4 else (v[3], v[4])

        Y = {k: full(v) for k, v in T4.items()}
        assert abs(Y["ebit"][0] - Y["ni"][0] - Y["ebt"][0]) < 1.5 and abs(Y["sales"][0] + Y["card"][0] - Y["rev"][0]) < 1.5, quarter
        cf, cx = first2(p, "Cash flow provided by operations")[0], -first2(p, "Expenditures for property and equipment")[0]
        cy = cr.split("|")[3].strip()
        st = int(next(num(r1(x).split("|")[1]) for x in text(p)[2] if re.fullmatch(r"Total \| 1,\d{3} \| 1,\d{3} \| \d{3},\d{3} \| \d{3},\d{3}", r1(x))))
        fl = f"FY{f2}"
        d["fy_actual"] = {"fy": fy, "fy_label": fl, "eps_normalized": Y["eps"][0], "revenue_usd_b": round(Y["rev"][0] / 1000, 3), "diluted_shares_m": Y["sh"][0],
                          "normalization_note": f"{fl} diluted EPS ${Y['eps'][0]:.2f} from the {quarter} release", "op_margin": round(Y["ebit"][0] / Y["rev"][0] * 100, 2),
                          "op_margin_note": f"{fl} earnings before interest and taxes ${Y['ebit'][0]:,.0f}M / total revenues ${Y['rev'][0]:,.0f}M ({quarter} release)",
                          "gross_margin": round((Y["sales"][0] - Y["cogs"][0]) / Y["sales"][0] * 100, 2), "sales_growth": pct1(Y["rev"][1], Y["rev"][0]),
                          "comps_pct": float(cy.strip("()% ")) * (-1 if cy.startswith("(") else 1), "stores": f"{st:,} stores", "tax_rate": round(Y["tax"][0] / Y["ebt"][0], 4),
                          "tax_note": f"{fl} effective rate: provision ${Y['tax'][0]:,.0f}M / pre-tax ${Y['ebt'][0]:,.0f}M", "net_interest_b": round(Y["ni"][0] / 1000, 3),
                          "fcf_b": round((cf - cx) / 1000, 3), "fcf_note": f"cash flow provided by operations ${cf:,.0f}M less expenditures for property and equipment ${cx:,.0f}M"}
    F["prints"].append(d)


GUIDED = {"TG50", "TG52", "TG53", "TG54", "TG56", "TG57", "TG58", "TG59"}
TAX, SALE = " and tax items", ", tax items and the entries for the receivables sale"
prt("TG44", "0001104659-10-008643", 4, 2009, "2010-01-30", "$423 million of shares repurchased in the quarter; the program resumed in January 2010",
    ["the company repurchased approximately 8.3 million shares of its common stock at an average price of $50.74, for a total investment of $423 million"],
    eps=("includes about 7 cents from a lower tax rate", "This lower provision for income taxes increased EPS by an amount equal to approximately 7 cents per share in the quarter and for the year."))
prt("TG45", "0001104659-10-029450", 1, 2010, "2010-05-01", "$394 million of shares repurchased in the quarter",
    ["the company repurchased 7.5 million shares of its common stock at an average price of $52.27, for a total investment of $394 million"])
prt("TG46", "0001104659-10-044918", 2, 2010, "2010-07-31", "$907 million of shares repurchased in the quarter",
    ["the company repurchased 17.5 million shares of its common stock at an average price of $51.72, for a total investment of $907 million"])
prt("TG47", "0001104659-10-058831", 3, 2010, "2010-10-30", "$793 million of shares repurchased in the quarter",
    ["the company repurchased 15.2 million shares of its common stock at an average price of $52.29, for a total investment of $793 million"],
    eps=("includes about 6 cents from state income tax matters", "income tax matters which increased earnings per share by approximately 6 cents in third quarter 2010"))
prt("TG48", "0001104659-11-009523", 4, 2010, "2011-01-29", "$414 million of shares repurchased in the quarter, about $2.5 billion in the year",
    ["the company repurchased approximately 7.6 million shares of its common stock at an average price of $54.60, for a total investment of $414 million"],
    eps=("includes about 7 cents from state tax items", "These tax items increased EPS by an amount equal to approximately 7 cents per share in fourth quarter 2010"))
prt("TG49", "0001104659-11-029779", 1, 2011, "2011-04-30", "$819 million of shares repurchased in the quarter",
    ["the company repurchased approximately 15.4 million shares of its common stock at an average price of $53.32, for a total investment of $819 million"],
    ebit_ca=(11, "First quarter 2011 EBIT was $(11) million due to start-up expenses related to the company’s expected market entry in 2013."))
prt("TG50", "0001104659-11-047316", 2, 2011, "2011-07-30", "$688 million of shares repurchased in the quarter",
    ["the company repurchased approximately 14.3 million shares of its common stock at an average price of $48.11, for a total investment of $688 million"],
    ebit_ca=(36, "second quarter 2011 EBIT was $(36) million due to start-up expenses and depreciation"))
prt("TG51", "0001104659-11-064479", 3, 2011, "2011-10-29", "$226 million of shares repurchased in the quarter",
    ["the company repurchased approximately 4.5 million shares of its common stock at an average price of $50.45, for a total investment of $226 million"],
    adj=(0.87, "EPS increases 10% to 82 cents; Adjusted EPS increases 28% to 87 cents", TAX), ebit_ca=(35, "Third quarter 2011 EBIT was $(35) million due to start-up expenses and depreciation"))
prt("TG52", "0001104659-12-011928", 4, 2011, "2012-01-28", "$161 million of shares repurchased in the quarter, about $1.9 billion in the year",
    ["the company repurchased approximately 3.1 million shares of its common stock at an average price of $52.35, for a total investment of $161 million"],
    adj=(1.49, "were $1.49 in the fourth quarter and $4.41 for the full year", ", tax items and the loss on early retirement of debt"),
    ebit_ca=(40, "Fourth quarter and full-year 2011 EBIT were $(40) million and $(122) million, respectively"))
prt("TG53", "0001104659-12-037689", 1, 2012, "2012-04-28", "$604 million of shares repurchased in the quarter",
    ["the company repurchased approximately 10.5 million shares of its common stock at an average price of $57.31, for a total investment of $604 million"],
    adj=(1.11, "were $1.11 in first quarter 2012", TAX), ebit_ca=(55, "First quarter 2012 EBIT was $(55) million"))
prt("TG54", "0001104659-12-058031", 2, 2012, "2012-07-28", "$549 million of shares repurchased in the quarter",
    ["the company repurchased approximately 9.6 million shares of its common stock at an average price of $57.09, for a total investment of $549 million"],
    adj=(1.12, "were $1.12 in second quarter 2012", TAX), ebit_ca=(69, "Second quarter 2012 EBIT was $(69) million"))
prt("TG55", "0001104659-12-078104", 3, 2012, "2012-10-27", "$104 million of shares repurchased in the quarter; the credit card receivables held for sale to TD Bank Group",
    ["the company repurchased approximately 1.7 million shares of its common stock at an average price of $62.90, for a total investment of $104 million"],
    adj=(0.90, "were $0.90 in third quarter 2012", " and the 15-cent gain on the receivables held for sale"),
    om=("includes the $156M gain on the receivables held for sale", "third quarter 2012 GAAP earnings per share reflect a pre-tax gain of $156 million"),
    ebit_ca=(96, "Third quarter 2012 EBIT was $(96) million"))
prt("TG56", "0001104659-13-014655", 4, 2012, "2013-02-02", "$645 million of shares repurchased in the quarter, $1.90 billion in the year",
    ["the Company repurchased approximately 10.4 million shares of its common stock at an average price of $61.96 for a total investment of $645 million"],
    adj=(1.65, "were $1.65 in fourth quarter 2012", SALE), ebit_ca=(148, "Fourth quarter and full-year 2012 EBIT was $(148) million and $(369) million, respectively"),
    weeks=("the quarter has 14 weeks against 13", "The three- and twelve-month periods ended February 2, 2013 were 14- and 53-week periods, respectively, compared with 13- and 52-week periods in 2011."))
prt("TG57", "0001104659-13-043766", 1, 2013, "2013-05-04", "$547 million of shares repurchased in the quarter; the credit card receivables sold to TD Bank Group",
    ["the Company repurchased approximately 8.5 million shares of its common stock at an average price of $64.04 for a total investment of $547 million"],
    adj=(1.05, "were $1.05 in first quarter 2013", ", the loss on early retirement of debt, tax items and the entries for the receivables sale"),
    om=("includes the $391M gain on the receivables sale", "Target recognized net pre-tax accounting gains of approximately $391 million"), note="U.S. stores",
    ebit_ca=(205, "EBIT for the first quarter was $(205) million"))
prt("TG58", "0001104659-13-065225", 2, 2013, "2013-08-03", "$927 million of shares repurchased in the quarter",
    ["the Company repurchased approximately 13.3 million shares of its common stock at an average price of $69.57 for a total investment of $927 million"],
    adj=(1.19, "were $1.19 in second quarter 2013", SALE), note="U.S.", ebit_ca=(169, "Canadian Segment EBIT for the second quarter was $(169) million"))
prt("TG59", "0000027419-13-000004", 3, 2013, "2013-11-02", "no shares repurchased in the quarter",
    ["Target did not repurchase any shares of its common stock during the quarter"], adj=(0.84, "were $0.84 in third quarter 2013", SALE), note="U.S.",
    om=("compares with a year-ago quarter that included a $156M gain on the receivables", "Gain on receivables transaction | — | (156) | (100.0)"),
    ebit_ca=(238, "Canadian Segment EBIT for the third quarter was $(238) million"))

# ── guides: a fiscal-year EPS figure or range as reported under GAAP is a field; words, a single quarter's range and the adjusted range are shown ──
GUIDES = []
E99 = "EX-99*.rows.txt"
ACC = lambda sid: SOURCES[sid]["url"].split("/")[-1][:-4]  # noqa: E731


def guide(sid, fy, doc, quotes, new=None, pat=E99, **kw):
    if new:
        src(sid, new[0], new[1], new[2])
    p = path(ACC(sid), pat)
    GUIDES.append({"fy": fy, "published": SOURCES[sid]["published"], "source": sid, "doc": doc, "quotes": [quote(p, s) for s in quotes], **kw})


Q, S99 = "10-Q__*.rows.txt", "(8-K exhibit 99)"
guide("TG60", 2009, "December 2009 sales release", ["we believe that our fourth quarter earnings per share will meet or exceed the current median First Call estimate of $1.11"],
      new=("0001104659-10-000661", f"{NAME} December 2009 sales release {S99}", "fourth-quarter EPS at or above $1.11, in words"),
      fy_words="fourth-quarter EPS 'will meet or exceed the current median First Call estimate of $1.11'")
guide("TG40", 2010, "FY2009 10-K", ["we expect to generate increases in comparable-store sales, likely in the range of 2 to 4 percent for the year", "we expect total sales to increase by a mid-single digit percentage",
      "In 2010 we expect to generally preserve our 2009 EBIT margin rate in our Retail Segment"], pat="10-K__*.rows.txt",
      fy_words="comparable-store sales 'likely in the range of 2 to 4 percent for the year', total sales 'to increase by a mid-single digit percentage'")
guide("TG61", 2010, "March 2010 sales release", ["we expect Target’s first quarter EPS to exceed by 10 cents or more the current First Call median estimate of 74 cents"],
      new=("0001104659-10-018899", f"{NAME} March 2010 sales release {S99}", "first-quarter EPS at least 10 cents above 74 cents, in words"),
      fy_words="first-quarter EPS 'to exceed by 10 cents or more the current First Call median estimate of 74 cents'")
guide("TG62", 2010, "April 2010 sales release", ["we now expect Target’s first quarter EPS will meet or exceed the current First Call median estimate of 86 cents"],
      new=("0001104659-10-026094", f"{NAME} April 2010 sales release {S99}", "first-quarter EPS at or above 86 cents, in words"),
      fy_words="first-quarter EPS 'will meet or exceed the current First Call median estimate of 86 cents'")
guide("TG63", 2010, "Q1 FY10 10-Q", ["we continue to expect to generate comparable-store sales increases in the range of 2 to 4 percent for the year", "we expect total sales to increase by a mid-single digit percentage"],
      new=("0001104659-10-031430", f"{NAME} Q1 FY10 10-Q", "the fiscal 2010 outlook in words"), pat=Q,
      fy_words="comparable-store sales up 'in the range of 2 to 4 percent for the year', total sales 'to increase by a mid-single digit percentage'")
guide("TG64", 2010, "Q2 FY10 10-Q", ["comparable-store sales will increase in the 1 percent to 3 percent range in the third quarter and at a slightly faster pace in the fourth quarter"],
      new=("0001104659-10-046222", f"{NAME} Q2 FY10 10-Q", "the second-half outlook in words; the dividend of $0.25 a quarter"), pat=Q,
      fy_words="comparable-store sales up 'in the 1 percent to 3 percent range in the third quarter and at a slightly faster pace in the fourth quarter'")
guide("TG65", 2010, "Q3 FY10 10-Q", ["we expect that comparable-store sales will increase in the 2 percent to 4 percent range"],
      new=("0001104659-10-061015", f"{NAME} Q3 FY10 10-Q", "the fourth-quarter outlook in words"), pat=Q, fy_words="fourth-quarter comparable-store sales up 'in the 2 percent to 4 percent range'")
guide("TG66", 2010, "December 2010 sales release", ["the current median First Call estimate of $1.40 for Target’s fourth quarter earnings per share is a reasonable estimate within a range of possible outcomes"],
      new=("0001104659-11-000625", f"{NAME} December 2010 sales release {S99}", "fourth-quarter EPS of $1.40 'a reasonable estimate', in words"),
      fy_words="fourth-quarter EPS of $1.40 'a reasonable estimate within a range of possible outcomes'")
guide("TG67", 2010, "release of January 13, 2011 on the Zellers leases", ["it has agreed to pay C$1.825 billion to purchase from Zellers Inc., a subsidiary of the Hudson’s Bay Company (HBC), the leasehold "
      "interests in up to 220 sites", "resulting in dilution to earnings prior to store openings followed by accretion to earnings in the first full year of store operations",
      "it intends to actively pursue the sale of its credit card receivables portfolio"],
      new=("0001104659-11-001371", f"{NAME} release on the Zellers leases in Canada {S99}", "C$1.825 billion for up to 220 leasehold interests in Canada; the intended sale of the credit card receivables"),
      fy_words="fourth-quarter EPS of $1.40 'a reasonable estimate' (January 6, 2011); up to 220 store leases in Canada to be bought for C$1.825 billion, 'resulting in dilution to earnings prior to store openings'; a sale of "
      "the credit card receivables to be pursued")
guide("TG41", 2011, "FY2010 10-K", ["we expect that comparable-store sales will increase in the 4 to 5 percent range in 2011", "In 2011 we expect to produce a full-year EBIT margin rate consistent with 2010",
      "Our direct costs associated with entry into Canada may add expenses equating to an earnings per share (EPS) equivalent in the range of $0.10 for 2011"], pat="10-K__*.rows.txt",
      fy_words="comparable-store sales up 'in the 4 to 5 percent range in 2011', a retail EBIT margin rate 'consistent with 2010', Canadian entry costs 'in the range of $0.10' a share")
guide("TG68", 2011, "Q1 FY11 10-Q", ["we expect that comparable-store sales will accelerate as the year progresses"],
      new=("0001104659-11-031717", f"{NAME} Q1 FY11 10-Q", "the fiscal 2011 outlook in words"), pat=Q, fy_words="comparable-store sales 'will accelerate as the year progresses'")
guide("TG50", 2011, "Q2 FY11 release", ["The company currently expects third quarter diluted EPS of 70 to 75 cents, and full-year 2011 diluted EPS of $4.15 to $4.30."],
      eps_guide=[4.15, 4.30], eps_guide_note="third quarter 70 to 75 cents")
guide("TG51", 2011, "Q3 FY11 release", ["The company currently expects fourth quarter 2011 diluted EPS of $1.43 to $1.53, on a GAAP basis."], fy_words="fourth-quarter EPS of $1.43 to $1.53")
guide("TG69", 2011, "December 2011 sales release", ["the company currently expects fourth quarter 2011 diluted EPS of $1.35 to $1.43, compared with prior guidance of $1.43 to $1.53"],
      new=("0001104659-12-000518", f"{NAME} December 2011 sales release {S99}", "fourth-quarter EPS cut to $1.35-1.43"), fy_words="fourth-quarter EPS of $1.35 to $1.43, 'compared with prior guidance of $1.43 to $1.53'")
ADJN = "as reported under GAAP; adjusted ${} leaves out {}"
CAN = "the Canadian entry"
guide("TG52", 2012, "Q4 FY11 release", ["For fiscal 2012, the company expects adjusted EPS of $4.55 to $4.75 and GAAP EPS of $4.05 to $4.25."], eps_guide=[4.05, 4.25], eps_guide_note=ADJN.format("4.55-4.75", CAN))
guide("TG53", 2012, "Q1 FY12 release", ["now expects adjusted EPS of $4.60 to $4.80 and GAAP EPS of $4.10 to $4.30"], eps_guide=[4.10, 4.30], eps_guide_note=ADJN.format("4.60-4.80", CAN))
guide("TG54", 2012, "Q2 FY12 release", ["now expects adjusted EPS of $4.65 to $4.85 and GAAP EPS of $4.20 to $4.40"], eps_guide=[4.20, 4.40], eps_guide_note=ADJN.format("4.65-4.85", CAN + " and tax items"))
guide("TG70", 2012, "release of October 23, 2012 on the card portfolio", ["it has reached an agreement to sell its entire consumer credit card portfolio to TD Bank Group",
      "Target expects its third quarter 2012 GAAP earnings per share will reflect a pre-tax gain of approximately $150 million"],
      new=("0001104659-12-070517", f"{NAME} release on the sale of the credit card portfolio {S99}", "the agreement to sell the credit card receivables to TD Bank Group; the expected gains"),
      fy_words="the credit card portfolio to be sold to TD Bank Group; third-quarter EPS 'will reflect a pre-tax gain of approximately $150 million'")
guide("TG71", 2012, "October 2012 sales release", ["which the company expects to increase GAAP EPS by approximately 15 cents"],
      new=("0001104659-12-073045", f"{NAME} October 2012 sales release {S99}", "third-quarter EPS raised by the expected gain on the receivables"),
      fy_words="third-quarter EPS to include about 15 cents from the agreement to sell the card receivables")
guide("TG55", 2012, "Q3 FY12 release", ["For fourth quarter 2012, the company expects adjusted EPS of $1.64 to $1.74 and GAAP EPS of $1.45 to $1.55."], fy_words="fourth-quarter EPS of $1.45 to $1.55")
guide("TG56", 2013, "Q4 FY12 release", ["the Company expects adjusted EPS of $4.85 to $5.05 and GAAP EPS of $4.70 to $4.90"], eps_guide=[4.70, 4.90],
      eps_guide_note=ADJN.format("4.85-5.05", "the Canadian Segment and the receivables sale"))
guide("TG72", 2013, "release of March 13, 2013 on the card portfolio", ["it has completed the sale of its entire consumer credit card portfolio to TD Bank Group",
      "in first quarter 2013 Target estimates it will recognize an additional pre-tax gain of approximately $393 million on the sale of its portfolio"],
      new=("0001104659-13-020208", f"{NAME} release on the closing of the credit card portfolio sale {S99}", "the credit card receivables sold for $5.7 billion; the expected first-quarter gain"),
      fy_words="the credit card portfolio sold to TD Bank Group, with 'an additional pre-tax gain of approximately $393 million' in the first quarter")
guide("TG57", 2013, "Q1 FY13 release", ["GAAP EPS is expected to be $4.12 to $4.32, approximately 58 cents lower than adjusted EPS", "now expects adjusted EPS of $4.70 to $4.90, compared with prior guidance of $4.85 to $5.05"],
      eps_guide=[4.12, 4.32], eps_guide_note=ADJN.format("4.70-4.90", "the Canadian Segment, the loss on early retirement of debt and the receivables sale"))
quote(path(ACC("TG58"), E99), "GAAP EPS is expected to be approximately 95 cents lower than adjusted EPS")
guide("TG58", 2013, "Q2 FY13 release", ["Target now expects adjusted EPS will be near the low end of its previous guidance of $4.70 to $4.90", "GAAP EPS is expected to be approximately 95 cents lower than adjusted EPS"],
      eps_guide=[round(4.70 - 0.95, 2), round(4.90 - 0.95, 2)], eps_guide_note="as reported under GAAP: 'approximately 95 cents lower than adjusted EPS' of $4.70-4.90, itself expected 'near the low end'")
guide("TG59", 2013, "Q3 FY13 release", ["This performance would lead to full-year 2013 GAAP EPS in a range centered around $3.52.", "Target now expects adjusted EPS of $4.59 to $4.69"],
      eps_guide=[3.52, 3.52], eps_guide_note="as reported under GAAP, 'in a range centered around $3.52'; adjusted $4.59-4.69")
GUIDES.sort(key=lambda x: x["published"])
F["guides"] += GUIDES

# ── dividends, each change from the first filing that states the rate ──
src("TG73", "0001104659-11-048645", f"{NAME} Q2 FY11 10-Q", "the dividend of $0.30 a quarter")
src("TG74", "0001104659-12-059766", f"{NAME} Q2 FY12 10-Q", "the dividend of $0.36 a quarter")
src("TG75", "0001104659-13-066569", f"{NAME} Q2 FY13 10-Q", "the dividend of $0.43 a quarter")
for sid, r, s in (("TG64", 0.25, "Dividends declared per share were $0.25 and $0.17 for the three months ended July 31, 2010, and August 1, 2009, respectively"),
                  ("TG73", 0.30, "Dividends declared per share were $0.30 and $0.25 for the three months ended July 30, 2011 and July 31, 2010, respectively"),
                  ("TG74", 0.36, "Dividends declared per share were $0.36 and $0.30 for the three months ended July 28, 2012 and July 30, 2011, respectively"),
                  ("TG75", 0.43, "Dividends declared per share were $0.43 and $0.36 for the three months ended August 3, 2013 and July 28, 2012, respectively")):
    F["dividends"].append({"published": SOURCES[sid]["published"], "source": sid, "quarterly": r,
                           "note": f"${r * 4:.2f} a year: ${r:.2f} declared for the quarter ({SOURCES[sid]['title'][len(NAME) + 1:]})", "quote": quote(path(ACC(sid), Q), s)})

# ── Yahoo's closes against the 10-Ks' tables of quarterly high and low closing prices ──
CL = {dt.datetime.fromtimestamp(t + off, dt.timezone.utc).date().isoformat(): c for t, c in zip(chart["timestamp"], _q["close"]) if c is not None}
D91 = lambda e, k: (dt.date.fromisoformat(e) + dt.timedelta(days=1 + 91 * k)).isoformat()  # noqa: E731
YE = {2007: "2008-02-02", 2008: "2009-01-31", 2009: "2010-01-30", 2010: "2011-01-29", 2011: "2012-01-28", 2012: "2013-02-02"}
for y, (sid, p) in K.items():
    hi, lo = row(p, "High", 10), row(p, "Low", 10)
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
json.dump(CHECK, open(os.path.join(SP, "checklist_tgt_2010.json"), "w"), ensure_ascii=False, indent=1)
if A.check:
    same = open(A.out, encoding="utf-8").read() == js
    print("identical" if same else "DIFFERS")
    sys.exit(0 if same else 1)
with open(A.out, "w", encoding="utf-8") as fh:
    fh.write(js)
for p in F["prints"][len(OLD["prints"]):]:
    print(p["quarter"], p["published"], p["sales_b"], p["sales_pct"], "comp", p["comps_pct"], "gm", p["gross_margin"], p["gross_margin_bp"], "om", p["op_margin"], p["op_margin_bp"],
          "inv", p["inventory_pct"], p["inventory_gap_pp"], "eps", p["eps_q"], p["eps_q_prior"], p["diluted_shares_m"], p["cash_b"], p["segments"])
    if "fy_actual" in p:
        print("   ", {k: v for k, v in p["fy_actual"].items() if "note" not in k})
for v in F["history_vintages"][len(OLD["history_vintages"]):]:
    print({k: x for k, x in v.items() if k not in ("why", "normalization", "eps_sources", "eps_gaap")})
