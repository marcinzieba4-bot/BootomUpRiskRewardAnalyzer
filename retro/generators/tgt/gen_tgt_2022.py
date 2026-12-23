#!/usr/bin/env python3
"""Extend retro/facts/TGT.json (Target Corporation, NYSE: TGT, CIK 27419) with 2022-2026 from the company's own filings.

The committed 2008-2021 sheet is the base: every fact published by 2021-12-31 is taken from the sheet on disk and must hash to OLD_SHA, the
sheet gen_tgt_2018.py writes, so no earlier fact can change. The new facts are only appended, with gen_tgt.py's readers (its helper part is
run in memory): each figure from its own labelled row, every rate computed, every quoted sentence asserted in its own filing word for word
and written to <dir>/checklist_tgt_2022.json. No filing accepted after 2026-12-18 is read. The downloads (keep them outside the repository):

    python3 retro/tools/edgar.py index 27419 <dir>
    python3 retro/tools/edgar.py fetch 27419 <dir> --from 2022-01-01 --to 2026-12-18 --forms 8-K 8-K/A 10-Q 10-Q/A 10-K 10-K/A 424B2
    python3 retro/tools/edgar.py fetch 27419 <dir> --from 2013-01-01 --to 2021-12-31 --forms 10-K

    python3 -I retro/generators/tgt/gen_tgt_2022.py --filings <dir> [--out retro/facts/TGT.json] [--check]
    python3 -I retro/tools/verbatim.py <dir>/checklist_tgt_2022.json
"""
import copy
import datetime as dt
import hashlib
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
OLD_SHA = "1a747d1ef120e4473ff4bba58413c278c48ea7fb29d56c77829ed2d4e1564519"
START, END = "2022-01-01", "2026-12-18"
with open(os.path.join(HERE, "gen_tgt.py"), encoding="utf-8") as _fh:
    _head = _fh.read().split("# ── sources: the annual reports")[0]
g = {"__file__": os.path.join(HERE, "gen_tgt.py"), "__name__": "gen_tgt", "__doc__": __doc__}
exec(compile(_head, g["__file__"], "exec"), g)
g["CUT"] = END                                   # pub() refuses a filing that counts from a later day
A, SP, path, text, quote, num, src, SOURCES, CHECK, pct1, chart, off, _q = (g[k] for k in (
    "A", "SP", "path", "text", "quote", "num", "src", "SOURCES", "CHECK", "pct1", "chart", "off", "_q"))
NAME = "Target Corporation"
dump = lambda o: json.dumps(o, ensure_ascii=False, indent=1) + "\n"
DOC = (" 2022-2026 (gen_tgt_2022.py) only appends; from the Q4 FY24 release the statement has one revenue line, net sales: 'sales_m' is all of it, 'card_m' is zero and 'gross_margin_on' names the "
       "new base; an operating margin guide in numbers is a level ('op_margin_guide_pct') or a step in basis points ('op_margin_guide_bp') from the base it is measured against ('fy_margin_guide_base').")
with open(os.path.join(os.path.dirname(os.path.dirname(HERE)), "facts", "TGT.json"), encoding="utf-8") as fh:
    F = json.load(fh)


def cut_back(f):
    """the sheet as it stood before this range: every fact published by 2021-12-31"""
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
assert hashlib.sha256(dump(OLD).encode()).hexdigest() == OLD_SHA, "the 2008-2021 facts differ from the committed 2008-2021 sheet"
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


# ── the vintages: the FY2021 to FY2025 10-Ks ──────────────────────────────────────────────────────────────────────────────────
K = {}
for y, sid, acc in ((2021, "TG126", "0000027419-22-000007"), (2022, "TG127", "0000027419-23-000015"), (2023, "TG128", "0000027419-24-000032"), (2024, "TG129", "0000027419-25-000018"),
                    (2025, "TG130", "0000027419-26-000016")):
    src(sid, acc, f"{NAME} FY{y} 10-K", f"history vintage FY{y} ({y - 2}-{y}); the 'why'; its words on online retailing")
    K[y] = (sid, path(acc, "10-K__*.rows.txt"))
FIRST = {}                                       # the first year's diluted shares: the last 10-K that reports the year in its three-year statement of operations
for sid, y in (("TG77", 2012), ("TG78", 2013), ("TG79", 2014), ("TG104", 2015), ("TG105", 2016)):
    p = path(OLD["sources"][sid]["url"].split("/")[-1][:-4], "10-K__*.rows.txt")
    hits = [r1(x) for x in text(p)[2] if re.fullmatch(r"Diluted \| \d{3}\.\d \| \d{3}\.\d \| \d{3}\.\d", r1(x))]
    assert len(set(hits)) == 1, (sid, hits)
    CHECK.setdefault(p, []).append(hits[0])
    FIRST[y] = (float(hits[0].split("|")[3]), sid)
ADJ = {2021: (13.56, 9.42, 6.39), 2022: (6.02, 13.56, 9.42), 2023: (8.94, 6.02, 13.56), 2024: (8.86, 8.94, 6.02), 2025: (7.57, 8.86, 8.94)}     # the company's adjusted EPS in each 10-K, asserted below
NO = r"Net other (\(income\) / expense|income|expense / \(income\))"
OCF = "Cash provided by operating activities(—continuing operations)?"


def dividend_now(day):                           # the 10-Ks print no quarterly rate: the last declared one stands
    return [d for d in F["dividends"] + DIVS if d["published"] <= day][-1]


def vint(y, whyq, tail, capital, repo, norm, ends):
    sid, p = K[y]
    prev = F["history_vintages"][-1]
    fl, k10 = f"FY{y % 100:02d}", f"FY{y} 10-K"
    lines = [r1(x) for x in text(p)[2]]
    one = y >= 2024                              # one revenue line, net sales
    st = next(i for i, x in enumerate(lines) if re.match(r"^(Net sales|Sales) \| [\d,]+ \| [\d,]+ \| [\d,]+$", x))        # the statement of operations' first line
    sa, cg, ebt, tax, ni, dil, oi, no = (figs(p, lab, 3, after=st) for lab in ("Net sales" if one else "Sales", "Cost of sales", EBT, "Provision for income taxes", "Net interest expense", "Diluted",
                                                                                "Operating income", NO))
    rv = sa if one else figs(p, "Total revenue", 3, after=st)
    e = figs(p, "Continuing operations", 3, after=st, nth=1) if y == 2021 else figs(p, "Diluted earnings per share", 3, after=st)
    ebit = [a - b for a, b in zip(oi, no)]
    assert max(abs(ebit[k] - ni[k] - ebt[k]) for k in range(3)) < 1.5, y
    if y != 2025:                                # the FY2025 10-K's reconciliation is of adjusted operating income; its EBIT is in the return on invested capital
        assert num(cells(p, "EBIT")[0]) == ebit[0], y
    else:
        assert figs(p, "EBIT", 2)[0] == ebit[0], y
    a3 = tuple(num(c) for c in cells(p, r"Adjusted diluted earnings per share( 1)?")[:3])
    assert a3 == ADJ[y], (y, a3)
    o = {k: {} for k in ("eps_gaap", "eps_normalized", "eps_sources", "revenue_usd_b", "revenue_sources", "diluted_shares_m", "shares_sources")}
    for yy in range(y - 9, y + 1):               # each year from the latest 10-K that reports it, the adjusted EPS from the latest that publishes it
        s, k = str(yy), y - yy
        if k < 3:
            o["eps_gaap"][s], o["revenue_usd_b"][s], o["revenue_sources"][s] = e[k], round(rv[k] / 1000, 3), sid
        else:
            for f in ("eps_gaap", "revenue_usd_b", "revenue_sources"):
                o[f][s] = prev[f][s]
        o["eps_normalized"][s], o["eps_sources"][s] = (a3[k], sid) if k < 3 else (prev["eps_normalized"][s], prev["eps_sources"][s])
    for s, x in o["eps_normalized"].items():     # one-offs: no year's reported and company figures are far apart
        assert 0.5 < o["eps_gaap"][s] / x < 2, (y, s)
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
    d = dividend_now(SOURCES[sid]["published"])
    div = {"dividend_annual": round(d["quarterly"] * 4, 2), "dividend_note": d["note"], "dividend_published": d["published"]}
    srcs = [sid] + [s for s in sorted({*o["eps_sources"].values(), *o["revenue_sources"].values(), *o["shares_sources"].values()} - {sid}, key=lambda s: -int(s[2:]))]
    if one:
        rt = next(i for i, x in enumerate(lines) if re.match(r"^Merchandise sales \| ", x)) - 1        # the net sales table
        ls = [(n_, figs(p, n_, 3, after=rt)) for n_ in ("Merchandise sales", "Advertising revenue", "Credit card profit sharing", "Other")]
    else:
        ls = [("Sales", sa), ("Other revenue", figs(p, "Other revenue", 3, after=st))]
    assert abs(sum(x[0] for _, x in ls) - rv[0]) < 1.5
    groups = [[n_, round(x[0] / 1000, 3), pct1(x[1], x[0])] for n_, x in ls]
    quote(p, "New York Stock Exchange")
    F["history_vintages"].append({"published": SOURCES[sid]["published"], "sources": srcs, "company": NAME, "exchange": "NYSE", "fy_label": fl,
         "why": "Target: " + "; ".join(f"'{quote(p, s)}'" for s in whyq) + f" (the {k10}'s own words): {tail}, whose demand follows consumer spending by its own account",
         "why_theme_tail": True, "fiscal_year_ends": {a: b for a, _, b in ends}, **o, "normalization": norm, "pe_window_start": None, "margin_signal_name": "Operating margin change",
         "prev_fy_op_margin": round(ebit[0] / rv[0] * 100, 2), "prev_fy_op_margin_note": f"{fl} earnings before interest and taxes ${ebit[0]:,.0f}M / total revenues ${rv[0]:,.0f}M ({k10})",
         "prev_fy_gross_margin": round((sa[0] - cg[0]) / sa[0] * 100, 2), "prev_fy_sales_growth": pct1(rv[1], rv[0]), "prev_fy_comps": comps,
         "prev_fy_stores": f"{int(num(t.split('|')[1])):,} stores", "tax_rate": round(tax[0] / ebt[0], 4),
         "tax_note": f"{fl} effective rate: provision ${tax[0]:,.0f}M / pre-tax earnings ${ebt[0]:,.0f}M ({k10})",
         "net_interest_b": round(ni[0] / 1000, 3), "net_interest_note": f"{fl} net interest expense ({k10})", "fcf_b": round((cf - cx) / 1000, 3), "fcf_label": fl,
         "fcf_note": f"cash provided by operations ${cf:,.0f}M less expenditures for property and equipment ${cx:,.0f}M", "cash_b": round(ca / 1000, 3),
         "cash_return_text": capital, "capital_quote": quote(p, repo), "business_line": "Target stores in the United States, and Target.com", "groups": groups,
         "groups_basis": f"{fl} " + ("net sales, four lines" if one else "total revenue, two lines") + f" ({k10})", **div, "card_business": False})


# ── dividends: the first filing that states each rate is the second-quarter release's own row ──
DIV, DIVS = [], []


def dividend(sid, acc, rate, q):
    p = path(acc, "EX-99*.rows.txt")
    assert num(cells(p, "Dividends declared per share", after=OPS)[0]) == rate
    day = pub_day(acc)
    DIV.append((sid, rate, q, LAST[-1]))
    DIVS.append({"published": day, "source": sid, "quarterly": rate, "note": f"${rate * 4:.2f} a year: ${rate:.2f} declared in the quarter ({q} release)", "quote": LAST[-1]})


pub_day = lambda acc: g["pub"](acc)[0]
dividend("TG133", "0000027419-22-000023", 1.08, "Q2 FY22")
dividend("TG137", "0000027419-23-000032", 1.10, "Q2 FY23")
dividend("TG141", "0000027419-24-000142", 1.12, "Q2 FY24")
dividend("TG145", "0000027419-25-000115", 1.14, "Q2 FY25")
dividend("TG149", "0000027419-26-000034", 1.16, "Q2 FY26")

OFFER = 'We offer to our customers, referred to as "guests," everyday essentials and fashionable, differentiated merchandise at discounted prices.'
OFFER2 = 'We offer our customers, referred to as "guests," fashionable, differentiated merchandise and everyday essentials at discounted prices.'
RIVALS = ("We compete with traditional and internet retailers, including department stores, off-price general merchandise retailers, wholesale clubs, category-specific retailers, drug stores, "
          "supermarkets, direct-to-consumer brands, and other forms of retail commerce.")
RIVALS2 = ("We compete with omnichannel retailers, including department stores, off-price general merchandise retailers, wholesale clubs, category-specific retailers, drug stores, "
           "supermarkets, direct-to-consumer brands, online marketplaces, and other forms of retail commerce.")
MACRO = "Our earnings depend on the state of macroeconomic conditions and consumer confidence in the U.S"
MACRO2 = "Our earnings depend on the state of macroeconomic conditions and consumer confidence and spending in the U.S"
NOX = "no year's one-offs come near half its income, so no year is excluded"
ADJT = "the company's adjusted EPS (from continuing operations to 2020), each year from the latest 10-K that publishes it"
CHAIN = "a discount-store chain in the United States with small-format stores, digital channels and same-day services"
vint(2021, [OFFER, RIVALS, MACRO], CHAIN, "$7.2 billion of shares repurchased in 2021; a $15 billion program authorized in August 2021",
     "During 2021 and 2020 we returned $7.2 billion and $609 million, respectively, to shareholders through share repurchase.",
     f"2012-2021: {ADJT} (2021: $13.56 against $14.10 as reported, which holds the gain on the sale of Dermstore; 2020: $9.42 against $8.64, which holds a $512M loss on the retirement of debt; 2019: $6.39 "
     f"against $6.34); {NOX}",
     (("2021", "Fiscal 2021, 2020, and 2019 ended January 29, 2022, January 30, 2021, and February 1, 2020, respectively, and consisted of 52 weeks.", "2022-01-29"),
      ("2022", "Fiscal 2022 will end January 28, 2023, and will consist of 52 weeks.", "2023-01-28")))
vint(2022, [OFFER, RIVALS, MACRO2], CHAIN, "$2.6 billion of shares repurchased in 2022", "During 2022 and 2021 we returned $2.6 billion and $7.2 billion, respectively, to shareholders through share repurchase.",
     f"2013-2022: {ADJT} (2022: $6.02 against $5.98 as reported; 2021: $13.56 against $14.10, which holds the gain on the sale of Dermstore; 2020: $9.42 against $8.64, which holds a $512M loss on the "
     f"retirement of debt); {NOX}",
     (("2022", "Fiscal 2022, 2021, and 2020 ended January 28, 2023, January 29, 2022, and January 30, 2021, respectively, and consisted of 52 weeks.", "2023-01-28"),
      ("2023", "Fiscal 2023 will end February 3, 2024, and will consist of 53 weeks.", "2024-02-03")))
vint(2023, [OFFER, RIVALS, MACRO2], CHAIN, "no shares repurchased in 2023", "We did not repurchase any shares during 2023.",
     f"2014-2023: {ADJT} (2023: $8.94, 53 weeks, the same as reported; 2022: $6.02 against $5.98; 2021: $13.56 against $14.10, which holds the gain on the sale of Dermstore); {NOX}",
     (("2023", "Fiscal 2023 ended February 3, 2024, and consisted of 53 weeks.", "2024-02-03"), ("2024", "Fiscal 2024 will end February 1, 2025, and will consist of 52 weeks.", "2025-02-01")))
vint(2024, [OFFER2, RIVALS, MACRO2], CHAIN, "$1.0 billion of shares repurchased in 2024", "During 2024, we deployed $1.0 billion to repurchase shares.",
     f"2015-2024: {ADJT} (2024: $8.86 and 2023: $8.94, the same as reported; 2022: $6.02 against $5.98); {NOX}",
     (("2024", "Fiscal 2024 ended February 1, 2025, and consisted of 52 weeks.", "2025-02-01"), ("2025", "Fiscal 2025 will end January 31, 2026, and will consist of 52 weeks.", "2026-01-31")))
vint(2025, [OFFER2, RIVALS2, MACRO2], CHAIN, "$0.4 billion of shares repurchased in 2025", "During 2025 and 2024, we deployed $0.4 billion and $1.0 billion to repurchase shares.",
     f"2016-2025: {ADJT} (2025: $7.57 against $8.13 as reported, which holds gains on interchange fee settlements and business transformation costs; 2024: $8.86 and 2023: $8.94, the same as reported); {NOX}",
     (("2025", "Fiscal 2025 ended January 31, 2026, and consisted of 52 weeks.", "2026-01-31"), ("2026", "Fiscal 2026 will end January 30, 2027", "2027-01-30")))

# ── e-commerce: each 10-K's own risk factor (the WMT encoding, as from 2015); its words on artificial intelligence stay in the quotation ──
MOVE = "The retail industry's continuing migration to digital channels {}has affected the ways we differentiate from other retailers."
MOVE2 = "Consumers continue to migrate to digital channels and seek out multiple fulfillment options, which has affected the ways we attempt to differentiate ourselves."
AI23 = ("Consumers may also use third-party channels, devices, technologies, and capabilities (including artificial intelligence) to initiate shopping searches and place orders, which could make us dependent on the "
        "capabilities and search algorithms of those third parties to reach those consumers.")
AI24 = ("For example, we may be unable to match or surpass the advances in technologies and capabilities (including artificial intelligence) that our competitors implement for consumer-facing platforms or for "
        "internal operations, which could adversely affect our competitive position.")
MIG = "the retail industry's 'continuing migration to digital channels'"
MIG2 = "consumers 'continue to migrate to digital channels'"
FUL = "and multiple fulfillment options for consumers "
for y, rq, short, off_q, off_t, off_s in (
        (2021, [MOVE.format("")], MIG, "Comparable digitally originated sales increased 20.8 percent.", "'Comparable digitally originated sales increased 20.8 percent' in fiscal 2021", "comparable digital sales rose 20.8% in fiscal 2021"),
        (2022, [MOVE.format(FUL)], MIG, "Comparable digitally originated sales increased 1.5 percent.", "'Comparable digitally originated sales increased 1.5 percent' in fiscal 2022", "comparable digital sales rose 1.5% in fiscal 2022"),
        (2023, [MOVE.format(FUL), AI23], MIG, "Comparable digitally originated sales decreased 4.8 percent.", "'Comparable digitally originated sales decreased 4.8 percent' in fiscal 2023", "comparable digital sales fell 4.8% in fiscal 2023"),
        (2024, [MOVE2, AI24], MIG2, "Digitally originated comparable sales change | 7.5 | (4.8) | 1.5", "digitally originated comparable sales rose 7.5% in fiscal 2024", "comparable digital sales rose 7.5% in fiscal 2024"),
        (2025, [MOVE2, AI24], MIG2, "Digitally originated comparable sales change | 3.1 | 7.5 | (4.8)", "digitally originated comparable sales rose 3.1% in fiscal 2025", "comparable digital sales rose 3.1% in fiscal 2025")):
    sid, p = K[y]
    quote(p, off_q)
    F["events"].append({"id": sid, "published": SOURCES[sid]["published"], "theme": "ECOMMERCE", "kind": "ecommerce_company_acknowledged", "doc": f"FY{y} 10-K",
                        "risk_quote": "' and '".join(quote(p, s) for s in rq), "risk_short": short, "offering": "it sells online itself: " + off_t, "offering_short": off_s})

# ── the quarterly prints (the 2018-2021 encoding; from the Q4 FY24 release one revenue line, net sales) ─────────────────────
NEXT = {1: "Q2 FY{f} print (mid-to-late August)", 2: "Q3 FY{f} print (mid-to-late November)", 3: "Q4 FY{f} print (early March)", 4: "Q1 FY{g} print (late May)"}
MON = "January February March April May June July August September October November December".split()
AE = r"Adjusted (diluted earnings per share|EPS)|GAAP and [Aa]djusted (diluted earnings per share|EPS)"


def prt(sid, acc, q, fy, end, capital, capital_quotes, leaves="", om=None, extra=()):
    p = path(acc, "EX-99*.rows.txt")
    f2 = f"{fy % 100:02d}"
    quarter = f"Q{q} FY{f2}"
    src(sid, acc, f"{NAME} {quarter} results (8-K exhibit 99)", f"{quarter}: sales, cost of sales, earnings before interest and taxes, comparable sales, inventory, diluted EPS"
        + (", the full year" if q == 4 else "") + (", the guides" if sid in GUIDED else "") + (", the dividend" if sid in {x[0] for x in DIV} else ""))
    day, when = SOURCES[sid]["published"], SOURCES[sid]["filed"]
    assert "before the open" in when, sid
    k0 = len(LAST)
    one = (fy, q) >= (2024, 4)
    MK = r"( \(\w\))*"
    C = {k: cells(p, lab, after=OPS) for k, lab in (("sales", ("Net sales" if one else "Sales") + MK), ("cogs", "Cost of sales" + MK), ("sh", "Diluted"), ("ebt", "Earnings before income taxes"),
                                                   ("tax", "Provision for income taxes"), ("ni", "Net interest expense"), ("oi", "Operating income"), ("no", NO), ("eps", "Diluted earnings per share"))}
    if one:
        C["rev"], C["card"], C["mer"] = C["sales"], ["—"] * len(C["sales"]), cells(p, "Merchandise sales")
    else:
        C["rev"], C["card"] = cells(p, "Total revenue", after=OPS), cells(p, "Other revenue", after=OPS)

    def at(k, i):                                # one column of a line; earnings before interest and taxes = operating income less net other expense
        return at("oi", i) - at("no", i) if k == "ebit" else num(C[k][i])

    C["adj"] = cells(p, AE)
    two = lambda k: (at(k, 0), at(k, 1))  # noqa: E731
    sa, rv, cg, cd, eb, e, sh, ad = (two(k) for k in ("sales", "rev", "cogs", "card", "ebit", "eps", "sh", "adj"))
    for i in (0, 1):
        assert abs(sa[i] + cd[i] - rv[i]) < 1.5 and abs(eb[i] - at("ni", i) - at("ebt", i)) < 1.5, quarter
    if fy < 2026 and (fy, q) != (2025, 4):       # the releases' own row
        assert max(abs(num(c) - x) for c, x in zip(cells(p, "EBIT")[:2], eb)) < 1.5, quarter
    iv = [num(c) for c in cells(p, "Inventory" + FN, after=POS)]
    ca = [num(c) for c in cells(p, CASH, after=POS)]
    assert len(iv) == (2 if q == 4 else 3), (quarter, iv)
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
    for a, b in extra:
        quotes.append(quote(p, b))
        cn += f"; {a}"
    if one:
        me = two("mer")
        seg = [["merchandise sales", round(me[0] / 1000, 3), pct1(me[1], me[0])], ["other net sales", round((rv[0] - me[0]) / 1000, 3), pct1(rv[1] - me[1], rv[0] - me[0])]]
    else:
        seg = [["sales", round(sa[0] / 1000, 3), pct1(sa[1], sa[0])], ["other revenue", round(cd[0] / 1000, 3), pct1(cd[1], cd[0])]]
    note = f"the company's adjusted figure, ${e[0]:.2f} as reported" + (f"; it leaves out {leaves}" if leaves else "")
    d = {"quarter": quarter, "fy": fy, "q": q, "published": day, "source": sid, "release": f"{MON[int(day[5:7]) - 1]} {int(day[8:])}", "release_time": when, "period_end": end,
         "raw": raw, "sales_b": round(rv[0] / 1000, 3), "sales_pct": gr, "gross_margin": round(m, 2), "gross_margin_bp": round((m - m0) * 100, 1) + 0.0,
         "op_margin": round(o, 2), "op_margin_bp": round((o - o0) * 100, 1) + 0.0, "inventory_pct": ip, "inventory_gap_pp": round(ip - gr, 1) + 0.0, "comps_pct": comps, "comps_note": cn,
         "segments": seg, "eps_q": ad[0], "eps_q_prior": ad[1], "eps_q_gaap": e[0], "diluted_shares_m": sh[0], "cash_b": round(ca[0] / 1000, 3), "cash_return_text": capital,
         "next_print": NEXT[q].format(f=f2, g=f"{(fy + 1) % 100:02d}"), "eps_note": note, "quotes": quotes}
    if one:
        d["gross_margin_on"] = "net sales"
    if om:
        d["op_margin_note"] = om[0]
        d["quotes"] += [quote(p, s) for s in om[1:]]
    if q == 4:
        if len(C["adj"]) < 6:                    # a table for the quarter and one for the year (one table for both in the Q4 FY24 release)
            C["adj"] = C["adj"] + cells(p, AE, nth=1)

        def full(k):                             # quarter, year-ago quarter, change, year, prior year, change
            if k == "ebit":
                return tuple(a - b for a, b in zip(full("oi"), full("no")))
            assert len(C[k]) in (4, 6), (quarter, k, C[k])
            i = len(C[k]) // 2
            return num(C[k][i]), num(C[k][i + 1])

        Y = {k: full(k) for k in ("sales", "rev", "cogs", "oi", "ebit", "eps", "sh", "adj", "ebt", "tax", "ni")}
        assert abs(Y["ebit"][0] - Y["ni"][0] - Y["ebt"][0]) < 1.5, quarter
        assert Y["adj"][0] == ADJ[fy][0], quarter
        cf, cx = num(cells(p, OCF)[0]), -num(cells(p, "Expenditures for property and equipment")[0])
        t = next(r1(x) for x in text(p)[2] if re.fullmatch(r"Total \| 1,\d{3} \| 1,\d{3} \| \d{3},\d{3} \| \d{3},\d{3}", r1(x)))
        CHECK[p].append(t)
        fl = f"FY{f2}"
        d["fy_actual"] = {"fy": fy, "fy_label": fl, "eps_normalized": Y["adj"][0], "revenue_usd_b": round(Y["rev"][0] / 1000, 3), "diluted_shares_m": Y["sh"][0],
                          "normalization_note": f"{fl} diluted EPS ${Y['adj'][0]:.2f} from the {quarter} release, the company's adjusted figure (${Y['eps'][0]:.2f} as reported)",
                          "op_margin": round(Y["ebit"][0] / Y["rev"][0] * 100, 2),
                          "op_margin_note": f"{fl} earnings before interest and taxes ${Y['ebit'][0]:,.0f}M / total revenues ${Y['rev'][0]:,.0f}M ({quarter} release)",
                          "gross_margin": round((Y["sales"][0] - Y["cogs"][0]) / Y["sales"][0] * 100, 2), "sales_growth": pct1(Y["rev"][1], Y["rev"][0]),
                          "comps_pct": pct(cc[2]), "stores": f"{int(num(t.split('|')[1])):,} stores",
                          "tax_rate": round(Y["tax"][0] / Y["ebt"][0], 4), "tax_note": f"{fl} effective rate: provision ${Y['tax'][0]:,.0f}M / pre-tax ${Y['ebt'][0]:,.0f}M",
                          "net_interest_b": round(Y["ni"][0] / 1000, 3), "fcf_b": round((cf - cx) / 1000, 3),
                          "fcf_note": f"cash provided by operations ${cf:,.0f}M less expenditures for property and equipment ${cx:,.0f}M"}
        FULL[fy] = Y
    d["rows"] = LAST[k0:]
    F["prints"].append(d)


FULL = {}
GUIDED = {f"TG{i}" for i in range(131, 151)}
NONE1, NONE2, NONE3 = ("The Company did not repurchase any stock in the first quarter.", "The Company did not repurchase any stock in the second quarter.", "The Company did not repurchase any stock in the third quarter.")
NOB = "no shares repurchased in the quarter"
prt("TG131", "0000027419-22-000002", 4, 2021, "2022-01-29", "$2.3 billion of shares repurchased in the quarter, $7.2 billion in the year", ["The Company repurchased $2.3 billion worth of its shares in fourth quarter 2021"], "other items")
prt("TG132", "0000027419-22-000011", 1, 2022, "2022-04-30", "$10 million of shares repurchased in the quarter, besides an accelerated repurchase of up to $2.75 billion",
    ["the Company entered into an Accelerated Share Repurchase (ASR) arrangement for up to $2.75 billion of common stock", "the Company repurchased $10.0 million worth of its shares in first quarter 2022"], "other items",
    om=("the year-ago quarter includes the $335M gain on the sale of Dermstore", "Gain on Dermstore sale | — | — | — | (335) | (269) | (0.53)"))
prt("TG133", "0000027419-22-000023", 2, 2022, "2022-07-30", "no shares repurchased in the quarter beyond the $2.6 billion accelerated repurchase settled in June 2022",
    ["Final settlement of an Accelerated Share Repurchase (ASR) arrangement, which the Company initiated during the first quarter of 2022 occurred in early June.", "the Company recorded the repurchase of $2.6 billion worth of its shares through the ASR"], "other items")
prt("TG134", "0000027419-22-000032", 3, 2022, "2022-10-29", NOB, ["The Company did not repurchase stock in the third quarter."], "other items")
prt("TG135", "0000027419-23-000010", 4, 2022, "2023-01-28", NOB, ["The Company did not repurchase any shares in fourth quarter 2022."], "other items")
prt("TG136", "0000027419-23-000023", 1, 2023, "2023-04-29", NOB, [NONE1])
prt("TG137", "0000027419-23-000032", 2, 2023, "2023-07-29", NOB, [NONE2])
prt("TG138", "0000027419-23-000048", 3, 2023, "2023-10-28", NOB, [NONE3])
W14 = "The fourth quarter and full year 2023 consisted of 14 weeks and 53 weeks, respectively, compared with 13 weeks and 52 weeks in the comparable "
prt("TG139", "0000027419-24-000008", 4, 2023, "2024-02-03", NOB, ["The Company did not repurchase any shares in fourth quarter 2023."],
    # the week stays in the growth, as published (the PEP Q4 2016 and Q4 2022 precedent): the release prints its dollars, not a growth rate on equal weeks
    extra=(("the quarter has 14 weeks against 13", W14 + "prior-year periods."), ("the extra week added $1.7 billion of sales", "The extra week contributed $1,715 million of sales for the fourth quarter and full year 2023.")))
prt("TG140", "0000027419-24-000126", 1, 2024, "2024-05-04", NOB, [NONE1])
prt("TG141", "0000027419-24-000142", 2, 2024, "2024-08-03", "$155 million of shares repurchased in the quarter", ["The Company repurchased $155 million of its shares in the second quarter"])
prt("TG142", "0000027419-24-000177", 3, 2024, "2024-11-02", "$354 million of shares repurchased in the quarter", ["The Company repurchased $354 million of its shares in the third quarter"])
prt("TG143", "0000027419-25-000008", 4, 2024, "2025-02-01", "$506 million of shares repurchased in the quarter, $1.0 billion in the year", ["The Company repurchased $506 million of its shares in the fourth quarter"],
    extra=(("the quarter has 13 weeks against 14", W14 + "2024 periods."),
           ("gross margin is on net sales from this release, the year-ago quarter restated", "Previously gross margin rate was calculated based only on Merchandise Sales.")))
prt("TG144", "0000027419-25-000096", 1, 2025, "2025-05-03", "$251 million of shares repurchased in the quarter", ["The Company repurchased $251 million of its shares in the first quarter"], "the $0.97 of gains on interchange fee settlements",
    om=("includes the $593M of gains on interchange fee settlements; the operating income margin without them, by the company's figure, was 3.7%",
        "First quarter SG&A Expense and Operating Income included $593 million in pre-tax gains from the settlement of credit card interchange fee litigation.",
        "Excluding the litigation settlement gains, operating income margin rate was 3.7 percent in 2025."))
prt("TG145", "0000027419-25-000115", 2, 2025, "2025-08-02", NOB, [NONE2])
prt("TG146", "0000027419-25-000123", 3, 2025, "2025-11-01", "$152 million of shares repurchased in the quarter", ["The Company repurchased $152 million of its shares in the third quarter"], "$0.26 of business transformation costs",
    om=("includes $161M of business transformation costs; the operating margin without them, by the company's figure, was 4.4%", "Business transformation costs (a) | 161 | 120 | 0.26 | — | — | —",
        "Excluding those non-recurring items, operating margin rate was 4.4 percent in 2025."))
prt("TG147", "0000027419-26-000012", 4, 2025, "2026-01-31", NOB, ["The Company did not repurchase any shares in the fourth quarter."], "$0.15 of business transformation costs",
    om=("includes $89M of business transformation costs; the adjusted operating income margin, the company's figure, was 4.8%", "Business transformation costs (a) | 89 | 66 | 0.15 | — | — | —",
        "Excluding those non-recurring items, Adjusted operating income margin rate was 4.8 percent in 2025."))
prt("TG148", "0000027419-26-000020", 1, 2026, "2026-05-02", NOB, [NONE1], om=("the year-ago quarter includes $593M of gains on interchange fee settlements; without them it was 3.7% by the company's figure",
    "an Adjusted operating income rate of 3.7 percent"))
prt("TG149", "0000027419-26-000034", 2, 2026, "2026-08-01", NOB, [NONE2], extra=(("cost of sales is lower by $994 million of tariff refunds", "we recognized $994 million related to International Emergency Economic Powers Act (IEEPA) tariff refunds"),),
    om=("includes the $994M of tariff refunds, 3.7 points of the margin; the $4.11 of EPS holds $1.65 of them", "These gains contributed $752 million to net earnings and $1.65 to both GAAP and Adjusted EPS.",
        "Operating income margin rate of 9.6 percent, which included 3.7 percentage points of benefit from the tariff refunds"))
prt("TG150", "0000027419-26-000051", 3, 2026, "2026-10-31", "$251 million of shares repurchased in the quarter", ["The Company repurchased $251 million of its shares in the third quarter"],
    extra=(("cost of sales is lower by $301 million of tariff refunds", "we recognized $301 million related to International Emergency Economic Powers Act (IEEPA) tariff refunds"),),
    om=("includes the $301M of tariff refunds, 1.1 points of the margin; the $2.65 of EPS holds $0.50 of them", "These gains contributed $228 million to net earnings and $0.50 to both GAAP and Adjusted EPS.",
        "Operating income margin rate of 6.2 percent, which included 1.1 percentage points of benefit from the tariff refunds"))

# ── guides: a fiscal-year figure is a field (adjusted EPS, total revenue growth, operating margin); words, one-sided bounds and a single quarter's figures are shown ──
GUIDES = []
E99 = "EX-99*.rows.txt"
ACC = lambda sid: SOURCES[sid]["url"].split("/")[-1][:-4]  # noqa: E731


def guide(sid, fy, doc, quotes, **kw):
    p = path(ACC(sid), E99)
    GUIDES.append({"fy": fy, "published": SOURCES[sid]["published"], "source": sid, "doc": doc, "quotes": [quote(p, s) for s in quotes], **kw})


LM = "'low- to mid-single digit revenue growth'"
B21 = round(FULL[2021]["oi"][0] / FULL[2021]["rev"][0] * 100, 2)         # the guide is on operating income, so the base is too (the LOW rule: the definition the guide states)
B21N = f"FY21 operating income ${FULL[2021]['oi'][0]:,.0f}M / total revenue ${FULL[2021]['rev'][0]:,.0f}M, the definition the guide states"
B25 = 4.6
B25N = "FY25's adjusted operating income margin, the base the company names"
assert cells(K[2025][1], r"Adjusted operating income margin rate \(b\)")[0] == "4.6"
SAME = "reported and adjusted alike{}"
guide("TG131", 2022, "Q4 FY21 release", ["For fiscal year 2022, the Company expects low- to mid-single digit revenue growth, an operating margin rate of 8 percent or higher, low-single digit growth in operating margin dollars, "
      "and high-single digit growth in Adjusted Earnings per Share."], fy_words="the operating margin '8 percent or higher', 'high-single digit growth in Adjusted Earnings per Share'", rev_words=LM)
guide("TG132", 2022, "Q1 FY22 release", ["For full-year 2022, the Company continues to expect low- to mid- single digit revenue growth. The Company now expects its full-year operating income margin rate will be in a range "
      "centered around 6 percent.", "For second quarter 2022, the Company expects its operating income margin rate will be in a wide range centered around first quarter's operating margin rate of 5.3 percent."],
      op_margin_guide_pct=[6.0, 6.0], fy_margin_guide_base=B21, fy_margin_guide_note=B21N, margin_note="'in a range centered around 6 percent'",
      fy_words="the second-quarter operating margin 'centered around first quarter's operating margin rate of 5.3 percent'", rev_words="'low- to mid- single digit revenue growth'")
guide("TG133", 2022, "Q2 FY22 release", ["current trends support the company’s prior guidance for full-year revenue growth in the low- to mid-single digit range, and an operating margin rate in a range around 6% in the back half of the year"],
      fy_words="an operating margin 'in a range around 6% in the back half of the year'", rev_words="'in the low- to mid-single digit range'")
guide("TG134", 2022, "Q3 FY22 release", ["the Company believes it is prudent to plan for a wide range of sales outcomes in the fourth quarter, centered around a low-single digit decline in comparable sales",
      "the Company is now planning a wide range for its fourth quarter operating margin rate centered around 3 percent"],
      fy_words="fourth-quarter comparable sales 'centered around a low-single digit decline', the fourth-quarter operating margin 'centered around 3 percent'")
MD = "a wide range around a mid-single digit decline"
guide("TG135", 2023, "Q4 FY22 release", ["For the full year, the Company expects comparable sales in a wide range from a low-single digit decline to a low-single digit increase. Operating income is expected to grow more than "
      "$1 billion, and GAAP EPS and adjusted EPS are both expected to range from $7.75 to $8.75.", "First quarter GAAP EPS and adjusted EPS are both expected to range from $1.50 to $1.90."],
      eps_guide=[7.75, 8.75], eps_guide_note=SAME.format("; the first quarter $1.50-1.90; comparable sales from a low-single digit decline to a low-single digit increase, operating income to grow 'more than $1 billion'"))
guide("TG136", 2023, "Q1 FY23 release", ["For the full year, the Company is maintaining its prior guidance, which includes expected comparable sales in a wide range from a low-single digit decline to a low-single digit increase, "
      "operating income growth of more than $1 billion, and both GAAP EPS and Adjusted EPS of $7.75 to $8.75.", "GAAP EPS and Adjusted EPS are both expected to range from $1.30 to $1.70."],
      eps_guide=[7.75, 8.75], eps_guide_note=SAME.format("; the second quarter $1.30-1.70; operating income to grow 'more than $1 billion'"))
guide("TG137", 2023, "Q2 FY23 release", ["The Company now expects full-year GAAP and Adjusted EPS of $7.00 to $8.00, compared with the prior range of $7.75 to $8.75.",
      "For the third quarter, the Company expects comparable sales in a wide range around a mid-single digit decline, and GAAP and Adjusted EPS of $1.20 to $1.60."],
      eps_guide=[7.00, 8.00], eps_guide_note=SAME.format(f"; the third quarter $1.20-1.60; comparable sales in '{MD}' for the rest of the year"))
guide("TG138", 2023, "Q3 FY23 release", ["For the fourth quarter, the Company expects comparable sales in a wide range around a mid-single digit decline, and GAAP and Adjusted EPS of $1.90 to $2.60."],
      fy_words=f"fourth-quarter EPS of $1.90 to $2.60 and comparable sales in '{MD}'")
guide("TG139", 2024, "Q4 FY23 release", ["For the full year, the Company expects a modest increase in comparable sales in a range from flat to two percent. GAAP EPS and Adjusted EPS are both expected to range from $8.60 to $9.60.",
      "First quarter GAAP and Adjusted EPS are both expected to range from $1.70 to $2.10."],
      eps_guide=[8.60, 9.60], eps_guide_note=SAME.format("; the first quarter $1.70-2.10; comparable sales flat to +2%"))
guide("TG140", 2024, "Q1 FY24 release", ["For the full year, the Company continues to expect a 0 to 2 percent increase in its comparable sales, and GAAP and Adjusted EPS of $8.60 to $9.60.",
      "For the second quarter, the Company expects a 0 to 2 percent increase in its comparable sales, and GAAP and Adjusted EPS of $1.95 to $2.35."],
      eps_guide=[8.60, 9.60], eps_guide_note=SAME.format("; the second quarter $1.95-2.35; comparable sales flat to +2%"))
guide("TG141", 2024, "Q2 FY24 release", ["the Company now expects full-year GAAP and Adjusted EPS of $9.00 to $9.70, up from the prior range of $8.60 to $9.60.",
      "it now believes the increase will more likely be in the lower half of that range", "For the third quarter, the Company expects a 0 to 2 percent increase in its comparable sales, and GAAP and Adjusted EPS of $2.10 to $2.40."],
      eps_guide=[9.00, 9.70], eps_guide_note=SAME.format("; the third quarter $2.10-2.40; comparable sales in the lower half of flat to +2%"))
guide("TG142", 2024, "Q3 FY24 release", ["For the fourth quarter, the Company expects approximately flat comparable sales and GAAP and Adjusted EPS of $1.85 to $2.45, translating to a full year expected GAAP and Adjusted EPS "
      "range of $8.30 to $8.90."], eps_guide=[8.30, 8.90], eps_guide_note=SAME.format("; the fourth quarter $1.85-2.45, comparable sales about flat"))
guide("TG143", 2025, "Q4 FY24 release", ["Net Sales growth in a range around 1 percent, reflecting comparable sales growth in a range around flat", "A modest increase in the Company’s operating margin rate compared to full-year 2024",
      "GAAP and Adjusted EPS of $8.80 to $9.80"], eps_guide=[8.80, 9.80], eps_guide_note=SAME.format("; 'A modest increase' in the operating margin"),
      rev_guide=[1.0, 1.0], rev_guide_note="net sales 'in a range around 1 percent'")
LSD = "'a low-single digit decline in sales'"
guide("TG144", 2025, "Q1 FY25 release", ["For fiscal 2025, the Company now expects a low-single digit decline in sales, and GAAP EPS of $8.00 to $10.00. Adjusted EPS, which excludes the gains from the litigation settlements in the "
      "first quarter, is expected to be approximately $7.00 to $9.00."], eps_guide=[7.00, 9.00], eps_guide_note="the company's adjusted figure; $8.00-10.00 as reported, with the gains on the settlements", rev_words=LSD)
guide("TG145", 2025, "Q2 FY25 release", ["For fiscal 2025, the Company is maintaining its expectation of a low-single digit decline in sales, and GAAP EPS of $8.00 to $10.00. Adjusted EPS, which excludes the gains from litigation "
      "settlements in the first quarter, is expected to be approximately $7.00 to $9.00."], eps_guide=[7.00, 9.00], eps_guide_note="the company's adjusted figure; $8.00-10.00 as reported, with the gains on the settlements", rev_words=LSD)
guide("TG146", 2025, "Q3 FY25 release", ["For the fourth quarter of 2025, the Company is maintaining its expectation of a low-single digit decline in sales.", "Full-year GAAP EPS is now expected to be approximately $7.70 to $8.70.",
      "Full-year Adjusted EPS, which excludes the gains from the litigation settlements in the first quarter and severance and asset-related charges in the third quarter, is now expected to be approximately $7.00 to $8.00."],
      eps_guide=[7.00, 8.00], eps_guide_note="the company's adjusted figure; $7.70-8.70 as reported", rev_words=LSD + " for the fourth quarter")
guide("TG147", 2026, "Q4 FY25 release", ["Net sales growth in a range around 2 percent compared with 2025.", "Full-year 2026 operating income margin rate approximately 20 basis points higher than the 4.6 percent Adjusted operating income "
      "margin rate in 2025.", "GAAP and Adjusted EPS of $7.50 to $8.50."], eps_guide=[7.50, 8.50], eps_guide_note=SAME.format(""), rev_guide=[2.0, 2.0], rev_guide_note="net sales 'in a range around 2 percent'",
      op_margin_guide_bp=[20, 20], fy_margin_guide_base=B25, fy_margin_guide_note=B25N, margin_note="on the 4.6% adjusted margin of 2025")
guide("TG148", 2026, "Q1 FY26 release", ["Net sales growth in a range around 4 percent compared with 2025 - two percentage points higher than the prior range.", "Full-year 2026 operating income margin rate more than 20 basis points "
      "higher than the 4.6 percent Adjusted operating income margin rate in 2025.", "GAAP and Adjusted EPS near the high end of the prior guidance range of $7.50 to $8.50."],
      eps_guide=[7.50, 8.50], eps_guide_note=SAME.format("; 'near the high end'"), rev_guide=[4.0, 4.0], rev_guide_note="net sales 'in a range around 4 percent'",
      fy_words="the operating margin 'more than 20 basis points higher' than 2025's adjusted 4.6%")
guide("TG149", 2026, "Q2 FY26 release", ["Full-year net sales growth in a range around 5 percent, one percentage point higher than the prior guidance range.", "Full-year 2026 operating income margin rate in a range around 6 percent, "
      "including approximately 90 basis points of benefit from Q2 tariff refunds. Excluding tariff refunds, full-year operating income margin rate is expected to be in a range around 50 basis points higher than last year's "
      "Adjusted operating income margin rate of 4.6 percent.", "An updated GAAP and Adjusted EPS guidance range of $9.90 to $10.90, which includes second quarter tariff refund benefits of approximately $1.65. Excluding tariff "
      "refunds, the midpoint of the guidance range reflects a $0.75 increase versus prior guidance of $7.50 to $8.50."],
      eps_guide=[9.90, 10.90], eps_guide_note=SAME.format("; it includes tariff refunds of about $1.65"), rev_guide=[5.0, 5.0], rev_guide_note="net sales 'in a range around 5 percent'",
      op_margin_guide_bp=[50, 50], fy_margin_guide_base=B25, fy_margin_guide_note=B25N, margin_note="on the 4.6% adjusted margin of 2025, 'Excluding tariff refunds'; 'around 6 percent' with them")
guide("TG150", 2026, "Q3 FY26 release", ["Full-year net sales growth in a range around 6 percent, one percentage point higher than the prior guidance range.", "Full-year 2026 operating income margin rate in a range around 6.2 percent, "
      "including approximately 1.1 percentage points of benefit from tariff refunds recognized to date.", "An updated GAAP and Adjusted EPS guidance range of $10.65 to $11.40, which includes approximately $2.14 in tariff "
      "refund benefits recognized to date."], eps_guide=[10.65, 11.40], eps_guide_note=SAME.format("; it includes tariff refunds of about $2.14"), rev_guide=[6.0, 6.0], rev_guide_note="net sales 'in a range around 6 percent'",
      op_margin_guide_pct=[6.2, 6.2], fy_margin_guide_base=B25, fy_margin_guide_note=B25N, margin_note="'in a range around 6.2 percent', about 1.1 points of it tariff refunds")
GUIDES.sort(key=lambda x: x["published"])
F["guides"] += GUIDES
F["dividends"] += DIVS
F["events"].sort(key=lambda x: x["published"])

F["_doc"] += DOC
F["sources"] = dict(sorted({**F["sources"], **SOURCES}.items(), key=lambda x: int(x[0][2:])))
assert dump(cut_back(F)) == dump(OLD), "an earlier fact changed"
assert all(x["published"] <= y["published"] for k in ("history_vintages", "prints", "guides", "dividends", "events") for x, y in zip(F[k], F[k][1:])), "out of order"
used = json.dumps({k: v for k, v in F.items() if k != "sources"})
assert all(f'"{i}"' in used and s["title"] for i, s in SOURCES.items()), [i for i in SOURCES if f'"{i}"' not in used]
js = dump(F)
json.dump(CHECK, open(os.path.join(SP, "checklist_tgt_2022.json"), "w"), ensure_ascii=False, indent=1)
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
