#!/usr/bin/env python3
"""Extend retro/facts/CVS.json (CVS Caremark Corporation, CVS Health Corporation from September 2014, NYSE: CVS, CIK 64803) with 2014-2017 from
the company's own filings.

The committed 2008-2013 sheet is the base: every fact published by 2013-12-31 is taken from the sheet on disk and must hash to OLD_SHA, the
sheet gen_cvs_2010.py writes, so no earlier fact can change. The new facts are only appended, with gen_cvs.py's readers (its helper part is run
in memory): each figure from its own labelled row, every rate computed, every quoted sentence asserted in its own filing word for word and
written to <dir>/checklist_cvs_2014.json. No filing accepted after 2017-12-31 is read. The downloads (keep them outside the repository):

    python3 retro/tools/edgar.py index 64803 <dir>
    python3 retro/tools/edgar.py fetch 64803 <dir> --from 2014-01-01 --to 2017-12-31 --forms 8-K 8-K/A 10-Q 10-K 10-K/A
    python3 retro/tools/edgar.py fetch 64803 <dir> --from 2006-01-01 --to 2010-12-31 --forms 10-K

    python3 -I retro/generators/cvs/gen_cvs_2014.py --filings <dir> [--out retro/facts/CVS.json] [--check]
    python3 -I retro/tools/verbatim.py <dir>/checklist_cvs_2014.json
"""
import copy
import datetime as dt
import hashlib
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
OLD_SHA = "bbaf17822b0cf552e0ee72c1a66d71437caf1a3cadc20e6bb8f32f1dcd8295a3"
START, END = "2014-01-01", "2017-12-31"
with open(os.path.join(HERE, "gen_cvs.py"), encoding="utf-8") as _fh:
    _head = _fh.read().split("# ── sources: the annual reports")[0]
g = {"__file__": os.path.join(HERE, "gen_cvs.py"), "__name__": "gen_cvs", "__doc__": __doc__}
exec(compile(_head, g["__file__"], "exec"), g)
g["CUT"] = END                                   # pub() refuses a filing that counts from a later day
A, SP, path, text, quote, row, src, SOURCES, CHECK, LAST_ROW, pct1, chart, off, _q = (g[k] for k in (
    "A", "SP", "path", "text", "quote", "row", "src", "SOURCES", "CHECK", "LAST_ROW", "pct1", "chart", "off", "_q"))
CMK, NAME = "CVS Caremark Corporation", "CVS Health Corporation"
DASH = ("—", "–", "-")
num = lambda t: 0.0 if t.strip() in DASH else g["num"](t)  # noqa: E731
isnum = lambda t: t.strip() in DASH or bool(g["NUM"].match(t.strip()))  # noqa: E731
dump = lambda o: json.dumps(o, ensure_ascii=False, indent=1) + "\n"  # noqa: E731
r1 = lambda s: re.sub(r"\s+", " ", s).strip()  # noqa: E731
DOC = " 2014-2017 (gen_cvs_2014.py) only appends."
with open(os.path.join(os.path.dirname(os.path.dirname(HERE)), "facts", "CVS.json"), encoding="utf-8") as fh:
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
            x = {i: v for i, v in x.items() if int(i) <= 2012}
        o[k] = x
    return o


OLD = cut_back(F)
assert hashlib.sha256(dump(OLD).encode()).hexdigest() == OLD_SHA, "the 2008-2013 facts differ from the committed 2008-2013 sheet"
F = copy.deepcopy(OLD)

# ── the vintages: the FY2013 to FY2016 10-Ks ────────────────────────────────────────────────────────────────────────────────
K = {}                                           # K: the 10-K's own document (selected data, prices); P: exhibit 13 (statements, discussion)
P = {}
for y, sid, acc, name, sup in (
        (2013, "CV55", "0000064803-14-000008", CMK, "history vintage FY2013 (2009-2013, prescription revenue counted when picked up); the 'why'; its competition risk factor"),
        (2014, "CV56", "0000064803-15-000008", NAME, "history vintage FY2014 (2010-2014); the 'why'; its competition risk factor"),
        (2015, "CV57", "0000064803-16-000074", NAME, "history vintage FY2015 (2011-2015); the 'why'; its competition risk factor"),
        (2016, "CV58", "0000064803-17-000006", NAME, "history vintage FY2016 (2012-2016); the 'why'; its competition risk factor")):
    src(sid, acc, f"{name} FY{y} 10-K, with Exhibit 13 (annual report)", sup)
    K[y], P[y] = (sid, path(acc, "10-K__*.rows.txt")), path(acc, "EX-13__*.rows.txt")
# the first year's diluted shares: the latest 10-K that reports the year (its three-year statement of operations)
FIRST = {}
for sid, acc, y in (("CV10", "0001104659-07-014431", 2004), ("CV11", "0001193125-08-040019", 2005), ("CV12", "0001193125-09-041089", 2006), ("CV32", "0001193125-10-043086", 2007)):
    assert OLD["sources"][sid]["url"].endswith(acc + ".txt")
    FIRST[y] = (row(path(acc, "EX-13__*.rows.txt"), "Weighted average common shares, diluted", 3)[2], sid)
DATA = r"^Statement of operations data:"
SEL = {}
for y, (sid, p) in K.items():
    ys = [str(y - k) for k in range(5)]
    v5 = lambda lab, after: dict(zip(ys, row(p, lab, 5, after=after)))  # noqa: E731
    SEL[y] = {"rev": v5("Net revenues", DATA), "gp": v5("Gross profit", DATA), "op": v5(r"Operating profit(\(\d\))?", DATA),
              "eps": v5(r"Income from continuing operations attributable to CVS (Caremark|Health)", r"^Diluted earnings per common share")}

def header(lines, x):
    """the segment table names pharmacy services before retail, above the row x (in 2017 'Pharmacy' and 'Services | Retail/LTC' are two lines)"""
    j = lines.index(x)
    joined = lambda i: lines[i - 1] + " " + lines[i] if lines[i].startswith("Services |") else lines[i]  # noqa: E731
    h = next(t for t in map(joined, range(j - 1, max(0, j - 60), -1)) if "|" in t and re.search(r"Pharmacy ?Services", t) and re.search(r"Retail ?(Pharmacy|/ ?LTC)", t))
    assert re.search(r"Pharmacy ?Services", h).start() < re.search(r"Retail ?(Pharmacy|/ ?LTC)", h).start(), h


def total(p, header, n):
    """same-store sales: the total row under its header, the cells joined ('(1.2 | )%' is one figure)"""
    lines = [r1(x) for x in text(p)[2]]
    i = next(i for i, x in enumerate(lines) if re.match(header, x))
    x = lines[i + 1]
    assert re.match(r"Total( sales)? \|", x), x
    t = re.sub(r"\s*\|\s*\)", ")", x)
    v = [float(c.strip("()%")) * (-1 if c.startswith("(") else 1) for c in (z.strip() for z in t.split("|")[1:])]
    assert len(v) == n, (p, x)
    CHECK.setdefault(p, []).append(x)
    LAST_ROW.append("Same store sales: " + x)
    return v


SAME = r"Same store (sales )?increase"


SAME = r"Same store (sales )?increase"
ONE07 = "2007 as reported: the company estimates merger and integration costs at about $0.05 but publishes no EPS without them alone"
quote(P[2013], "recognizing revenue from the sale of prescription drugs when the prescription is picked up by the customer")


def norm(y):
    """what each year of the vintage's window holds, in words public by its 10-K"""
    t = "diluted EPS from continuing operations, each year from the latest 10-K that reports it"
    old = [x for yy, x in ((2004, "$1.08 for 2004 (reported $1.10)"), (2005, "$1.39 for 2005 (reported $1.45)"), (2006, "$1.56 for 2006 (reported $1.60)")) if yy >= y - 9]
    if old:
        t += ", at the company's own comparable figure where it publishes one: " + ", ".join(old)
    t += "; " + ONE07 + "; 2009 and 2010 as reported, with previously unrecognized tax benefits of $0.12 a share in 2009 and $0.03 in 2010, which the company publishes no GAAP EPS without"
    t += "; as reported too, one-offs in: 2012 with a loss of $0.17 a share on early extinguishment of debt, 2013 with a gain of $0.04 from a legal settlement"
    if y >= 2014:
        t += ", 2014 with a loss of $0.27 on early extinguishment of debt"
    if y >= 2015:
        t += ", 2015 with $272 million of acquisition-related costs and a $90 million legal charge before tax"
    if y >= 2016:
        t += ", 2016 with a $643 million loss on early extinguishment of debt and $281 million of integration costs in the retail segment before tax"
    return t + "; the company's own figures without them also add back amortization; no year is excluded"


quote(P[2016], "The Retail/LTC Segment operating profit for the 2016 and 2015 include $281 million and $64 million, respectively, of acquisition-related integration costs.")
DIVS = [(d["published"], d["quarterly"], d["note"].split(" a quarter ")[1].split(" (")[0]) for d in F["dividends"][-1:]]    # December 2013


def vint(y, desc, stores, capital, repo, line, name=NAME, retail="Retail pharmacy", tail="", seasonal="are generally not seasonal in nature"):
    """one 10-K's vintage: the ten fiscal years, each from the latest 10-K that reports it (the 2010-2013 encoding)"""
    (sid, k), p = K[y], P[y]
    prev = F["history_vintages"][-1]
    fl, k10, ys, y0 = f"FY{y % 100:02d}", f"FY{y} 10-K", str(y), str(y - 1)
    t = SEL[y]
    keys = ("eps_gaap", "eps_normalized", "eps_sources", "revenue_usd_b", "revenue_sources")
    o = {x: {} for x in (*keys, "eps_published", "diluted_shares_m", "shares_sources", "shares_published")}
    for yy in map(str, range(y - 9, y + 1)):
        if yy in t["rev"]:
            o["revenue_usd_b"][yy], o["revenue_sources"][yy], o["eps_gaap"][yy] = round(t["rev"][yy] / 1000, 4), sid, t["eps"][yy]
            if int(yy) <= 2006:                  # the comparable figures of earlier 10-Ks stay; the reported ones must not have moved
                assert t["eps"][yy] == prev["eps_gaap"][yy], (y, yy)
                o["eps_normalized"][yy], o["eps_sources"][yy] = prev["eps_normalized"][yy], prev["eps_sources"][yy]
            else:
                o["eps_normalized"][yy], o["eps_sources"][yy] = t["eps"][yy], sid
        else:
            for x in keys:
                o[x][yy] = prev[x][yy]
        if yy in prev["eps_published"]:
            o["eps_published"][yy] = prev["eps_published"][yy]
    sh, s0 = FIRST[y - 9]
    dil = row(p, r"Weighted average (common )?shares, diluted", 3)[0]
    o["diluted_shares_m"], o["shares_sources"] = {str(y - 9): sh, ys: dil}, {str(y - 9): s0, ys: sid}
    o["shares_published"][str(y - 9)] = OLD["sources"][s0]["published"]
    rv, gp, op, ni, ebt, tax = (row(p, lab, 3)[0] for lab in ("Net revenues", "Gross profit", "Operating profit", "Interest expense, net", "Income before income tax provision", "Income tax provision"))
    loss = row(p, "Loss on early extinguishment of debt", 3)[0] if y in (2014, 2016) else 0.0
    assert rv == t["rev"][ys] and gp == t["gp"][ys] and op == t["op"][ys] and abs(op - ni - loss - ebt) < 1.5, y
    cf, cx = row(p, "Net cash provided by operating activities", 3)[0], -row(p, r"(Additions to|Purchases of) property and equipment", 3)[0]
    ca = row(p, "Cash and cash equivalents", 2)[0]
    lines = [r1(x) for x in text(p)[2]]
    quote(k, stores[1])
    # the segment table: retail and pharmacy services, corporate, eliminations, the total; the table names pharmacy services first
    seg = [x for x in lines if re.fullmatch(r"Net revenues( \| [^|]+){5}", x) and all(isnum(c) for c in x.split("|")[1:])]
    val = lambda x: [num(c) for c in x.split("|")[1:]]  # noqa: E731
    pick = lambda yy: next(x for x in seg if val(x)[4] == t["rev"][yy] and abs(sum(val(x)[:4]) - val(x)[4]) < 1.5)  # noqa: E731
    sa, sb = pick(ys), pick(y0)
    header(lines, sa)
    CHECK[p] += [sa, sb]
    a, b = val(sa), val(sb)
    c = total(p, SAME, 3)[0]
    qs = [desc, "The retail drugstore business is highly competitive."]
    quote(k, seasonal)
    comp3 = lambda v: round(v / 1000, 4)  # noqa: E731
    used = {*o["eps_sources"].values(), *o["revenue_sources"].values(), *o["shares_sources"].values()} - {sid}
    div = [d for d in DIVS if d[0] <= SOURCES[sid]["published"]][-1]
    F["history_vintages"].append({
        "published": SOURCES[sid]["published"], "sources": [sid] + sorted(used, key=lambda s: -int(s[2:])), "company": name, "exchange": "NYSE", "fy_label": fl,
        "why": "CVS: " + "; ".join(f"'{quote(k, s)}'" for s in qs) + f" (the {k10}'s own words): drugstores and a pharmacy benefit manager{tail}, whose sales are mostly prescriptions paid by third "
               "parties and, by its own account, 'generally not seasonal in nature'; the pressure is on reimbursement", "why_theme_tail": True,
        "fiscal_year_ends": {"1999": "2000-01-01", ys: f"{y}-12-31"}, **o, "normalization": norm(y), "pe_window_start": None, "margin_signal_name": "Operating margin change",
        "prev_fy_op_margin": round(op / rv * 100, 2), "prev_fy_op_margin_note": f"{fl} operating profit ${op:,.0f}M / net revenues ${rv:,.0f}M ({k10})",
        "prev_fy_gross_margin": round(gp / rv * 100, 2), "prev_fy_sales_growth": pct1(t["rev"][y0], rv), "prev_fy_comps": c, "prev_fy_stores": stores[0],
        "tax_rate": round(tax / ebt, 4), "tax_note": f"{fl} effective rate: provision ${tax:,.0f}M / pre-tax income ${ebt:,.0f}M ({k10})",
        "net_interest_b": comp3(ni), "net_interest_note": f"{fl} interest expense, net ({k10})", "fcf_b": round((cf - cx) / 1000, 3), "fcf_label": fl,
        "fcf_note": f"net cash provided by operating activities ${cf:,.0f}M less purchases of property and equipment ${cx:,.0f}M, before sale-leaseback proceeds",
        "cash_b": round(ca / 1000, 3), "cash_return_text": capital, "capital_quote": (LAST_ROW[-1] if row(p, repo[0], repo[1]) else None) if isinstance(repo, tuple) else quote(p, repo), "business_line": line,
        "groups": [[retail, comp3(a[1]), pct1(b[1], a[1])], ["Pharmacy services", comp3(a[0]), pct1(b[0], a[0])]],
        "groups_basis": f"{fl} segment net revenues before intersegment eliminations ({k10})",
        "dividend_annual": round(div[1] * 4, 4), "dividend_note": f"${div[1] * 4:g} a year: ${div[1]:g} a quarter {div[2]} ({k10})"})


# ── dividends, each from the first filing read that states the rate ──
E99 = "EX-99*.rows.txt"
ACC = {}


def new(sid, acc, title, sup):
    src(sid, acc, title, sup)
    ACC[sid] = acc


new("CV59", "0000064803-14-000040", f"{NAME} analyst day release of December 16, 2014 (8-K exhibit 99.1)", "the fiscal 2015 EPS guide; the dividend from 2015")
new("CV60", "0000064803-15-000066", f"{NAME} analyst day release of December 16, 2015 (8-K exhibit 99.1)", "the fiscal 2016 EPS guide; the dividend from 2016")
new("CV61", "0000064803-16-000104", f"{NAME} analyst day release of December 15, 2016 (8-K exhibit 99.1)", "the fiscal 2016 and 2017 EPS guides; the dividend from 2017")
for sid, r, note, q in (
        ("CV59", 0.35, "from the first quarter of 2015", "approved a 27% increase in its quarterly cash dividend, to $0.35 per share on the common stock of the company"),
        ("CV60", 0.425, "from the first quarter of 2016", "approved a 21% increase in its quarterly cash dividend, to $0.425 per share on the common stock of the Company"),
        ("CV61", 0.5, "from the first quarter of 2017", "approved an 18 percent increase in the annual dividend in 2017, an increase that translates to $2.00 per share, up 30 cents per share over 2016")):
    DIVS.append((SOURCES[sid]["published"], r, note))
    F["dividends"].append({"published": SOURCES[sid]["published"], "source": sid, "quarterly": r, "note": f"${r * 4:g} a year: ${r:g} a quarter {note} ({SOURCES[sid]['title'][len(NAME) + 1:].split(' (8-K')[0]})",
                           "quote": quote(path(ACC[sid], E99), q)})

# ── the company's name: the certificate of amendment took effect on September 3, 2014; its 8-K came after that day's close ──
NAMED = "0000064803-14-000031"
src("CV62", NAMED, f"{CMK} 8-K on the change of its name", "the name CVS Health Corporation")
F["company_names"].append({"published": SOURCES["CV62"]["published"], "name": NAME, "source": "CV62"})
quote(path(NAMED, "8-K__*.rows.txt"), "The change in the Corporation’s name was effected by the filing of a Certificate of Amendment, pursuant to Section 242 of the Delaware General Corporation Law, on September 3, 2014.")

INNO = "is a pharmacy innovation company helping people on their path to better health"
vint(2013, "is the largest integrated pharmacy health care provider in the United States", ("7,660 drugstores", "the Retail Pharmacy Segment included 7,660 retail drugstores"),
     "$4.0 billion of shares repurchased in 2013; a $6.0 billion program authorized in December 2013",
     "On December 17, 2013, the Company's Board of Directors authorized a new share repurchase program for up to $6.0 billion of outstanding common stock",
     "CVS/pharmacy drugstores and the Caremark pharmacy benefit management business", name=CMK)
vint(2014, INNO, ("7,822 drugstores", "the Retail Pharmacy Segment included 7,822 retail drugstores"), "$4.0 billion of shares repurchased in 2014; a $10.0 billion program authorized in December 2014",
     ("December 15, 2014 .*", 1), "CVS/pharmacy drugstores and the CVS/caremark pharmacy benefit management business")
vint(2015, INNO, ("9,655 stores, including pharmacies in Target stores", "the Retail/LTC Segment included 9,655 retail stores"),
     "$5.0 billion of shares repurchased in 2015 under the $10.0 billion program of December 2014", ("December 15, 2014 .*", 2),
     "CVS Pharmacy drugstores, the CVS Caremark pharmacy benefit management business and long-term care pharmacies", retail="Retail/LTC", tail=", with long-term care pharmacies since 2015")
vint(2016, INNO, ("9,709 stores, including pharmacies in Target stores", "the Retail/LTC Segment included 9,709 retail locations"),
     "$4.5 billion of shares repurchased in 2016; a $15.0 billion program authorized in November 2016", ("November 2, 2016 .*", 2),
     "CVS Pharmacy drugstores, the CVS Caremark pharmacy benefit management business and long-term care pharmacies", retail="Retail/LTC", tail=", with long-term care pharmacies since 2015")

# ── ECOMMERCE (live from 2015-01-01, scoped to physical retail): each 10-K's competition risk factor, the WMT, HD and TGT encoding ──
for y, risk, short, site in (
        (2013, "As a pharmacy retailer, we compete with other drugstore chains, supermarkets, discount retailers, independent pharmacies, membership clubs, Internet companies and retail health clinics, as well as other mail "
               "order pharmacies and PBMs.", "Internet companies among the competitors", "our online retail pharmacy websites, CVS.com and Onofre.com.br"),
        (2014, "As a pharmacy retailer, we compete with other drugstore chains, supermarkets, discount retailers, independent pharmacies, membership clubs, Internet companies, convenience stores and mass merchants, many of "
               "which are expanding into markets we serve.", "Internet companies among the competitors, 'many of which are expanding into markets we serve'", "our online retail pharmacy websites, CVS.com"),
        (2015, "As a pharmacy retail business, we compete with other drugstore chains, supermarkets, on-line and other discount retailers, independent pharmacies, membership clubs, Internet companies, convenience stores and "
               "mass merchants, many of which are expanding into markets we serve.", "'on-line and other discount retailers' and Internet companies, 'many of which are expanding into markets we serve'",
         "our online retail pharmacy websites, CVS.com"),
        (2016, "As a pharmacy retail business, we compete with other drugstore chains, supermarkets, on-line and other discount retailers, independent pharmacies, membership clubs, convenience stores and mass merchants, some "
               "of which are aggressively expanding into markets we serve.", "'on-line and other discount retailers', some rivals 'aggressively expanding into markets we serve'",
         "our online retail pharmacy websites, CVS.com")):
    sid, p = K[y]
    quote(p, site)
    F["events"].append({"id": sid, "published": SOURCES[sid]["published"], "theme": "ECOMMERCE", "kind": "ecommerce_company_acknowledged", "doc": f"FY{y} 10-K", "risk_quote": quote(p, risk),
                        "risk_short": short, "offering": f"the {'retail pharmacy' if y <= 2014 else 'retail and long-term care'} segment runs its own 'online retail pharmacy websites', CVS.com among them",
                        "offering_short": "CVS.com beside the stores"})

# ── the quarterly prints  (the 2010-2013 encoding) ───────────────────────────────────────────────────────────────────────────
NEXT = {1: "Q2 FY{f} print (around the start of August)", 2: "Q3 FY{f} print (around the start of November)", 3: "Q4 FY{f} print (late January to February)", 4: "Q1 FY{g} print (around the start of May)"}
MON = "January February March April May June July August September October November December".split()
OPS = r"^(Condensed )?Consolidated Statements? of (Operations|Income)"
REL = {p["quarter"]: (p["raw"]["inv_m"], p["source"]) for p in F["prints"]}
SPAN = {1: "in the quarter", 2: "in the first half", 3: "in the first nine months"}


def first(p, label, after=None, nth=0):
    """the figures of the row (this quarter, the year-ago quarter first); the row goes to the checklist"""
    lines = text(p)[2]
    i0 = next(i for i, x in enumerate(lines) if re.search(after, x)) + 1 if after else 0
    x = [r1(z) for z in lines[i0:] if "|" in z and re.fullmatch(label, z.split("|")[0].strip())][nth]
    CHECK.setdefault(p, []).append(x)
    LAST_ROW.append(x)
    return [num(c) for c in x.split("|")[1:] if isnum(c)]


def prt(sid, acc, q, fy, growth=None, eps=None, fynote="", stores=None, loss=0.0, more="", name=NAME, retail="retail pharmacy"):
    p = path(acc, E99)
    f2, end = f"{fy % 100:02d}", f"{fy}-{('03-31', '06-30', '09-30', '12-31')[q - 1]}"
    quarter = f"Q{q} FY{f2}"
    if sid not in SOURCES:
        new(sid, acc, f"{name} {quarter} results (8-K exhibit 99.1)", f"{quarter}: net revenues, gross profit, operating profit, same-store sales, inventories, diluted EPS from continuing operations"
            + (", the full year" if q == 4 else "") + more)
    day, when = SOURCES[sid]["published"], SOURCES[sid]["filed"]
    assert "before the open" in when, sid
    k0 = len(LAST_ROW)
    rv, cg, gp, op = (first(p, x, after=OPS) for x in ("Net revenues", "Cost of revenues", "Gross profit", "Operating profit"))
    assert all(abs(rv[i] - cg[i] - gp[i]) < 1.5 for i in (0, 1)) and len(rv) == (2 if q == 1 else 4), quarter
    if any(re.match(r"Diluted earnings per (common )?share:$", r1(x)) for x in text(p)[2]):    # discontinued operations in the statement
        dil = r"^Diluted earnings per (common )?share:"
        e = first(p, r"Income from continuing operations( attributable to CVS (Caremark|Health))?", after=dil)
        sh = first(p, "Weighted average diluted (common )?shares outstanding", after=dil)
    else:                                        # none: one line of net income per share
        dil = r"^Net income per share( attributable to CVS Health)?:$"
        e, sh = first(p, "Diluted", after=dil), first(p, "Diluted", after=r"^Weighted average shares outstanding:")
    dv = first(p, "Dividends declared per (common )?share", after=dil)
    iv, ca = first(p, "Inventories"), first(p, "Cash and cash equivalents")
    ip0, isrc = (iv[1], sid) if q == 4 else REL[f"Q{q} FY{(fy - 1) % 100:02d}"]
    REL[quarter] = (iv[0], sid)
    comps = total(p, SAME, 2 if q == 1 else 4)
    lines = [r1(x) for x in text(p)[2]]
    seg = [x for x in lines if re.fullmatch(r"Net revenues( \| [^|]+){5}", x) and all(isnum(c) for c in x.split("|")[1:])]
    val = lambda x: [num(c) for c in x.split("|")[1:]]  # noqa: E731
    a, b = val(seg[0]), val(seg[1])
    assert a[4] == rv[0] and b[4] == rv[1] and abs(sum(a[:4]) - a[4]) < 1.5 and abs(sum(b[:4]) - b[4]) < 1.5, (quarter, seg[:2])
    header(lines, seg[0])
    CHECK[p] += [seg[0], seg[1]]
    raw = {"rev_m": rv[0], "rev_prior_m": rv[1], "gp_m": gp[0], "gp_prior_m": gp[1], "op_m": op[0], "op_prior_m": op[1], "inv_m": iv[0], "inv_prior_m": ip0, "diluted_shares_m": sh[0]}
    gr = pct1(rv[1], rv[0])
    m, m0, o, o0 = (100 * x / y for x, y in ((gp[0], rv[0]), (gp[1], rv[1]), (op[0], rv[0]), (op[1], rv[1])))
    ip = pct1(ip0, iv[0])
    bb = -first(p, r"Repurchases? of common stock")[0]
    capital = f"${bb / 1000:.1f} billion" if bb >= 1000 else f"${bb:.0f} million"
    d = {"quarter": quarter, "fy": fy, "q": q, "published": day, "source": sid, "inv_prior_source": isrc, "release": f"{MON[int(day[5:7]) - 1]} {int(day[8:])}", "release_time": when,
         "period_end": end, "raw": raw, "sales_b": round(rv[0] / 1000, 3), "sales_pct": gr, "gross_margin": round(m, 2), "gross_margin_bp": round((m - m0) * 100, 1) + 0.0,
         "op_margin": round(o, 2), "op_margin_bp": round((o - o0) * 100, 1) + 0.0, "inventory_pct": ip, "inventory_gap_pp": round(ip - gr, 1) + 0.0, "comps_pct": comps[0],
         "segments": [[retail, round(a[1] / 1000, 3), pct1(b[1], a[1])], ["pharmacy services", round(a[0] / 1000, 3), pct1(b[0], a[0])]],
         "eps_q": e[0], "eps_q_prior": e[1], "dividend_q": dv[0], "diluted_shares_m": sh[0], "cash_b": round(ca[0] / 1000, 3),
         "cash_return_text": f"{capital} of shares repurchased {SPAN.get(q, f'in {fy}')}", "next_print": NEXT[q].format(f=f2, g=f"{(fy + 1) % 100:02d}"), "rows": LAST_ROW[k0:], "quotes": []}
    for k, x in (("growth_note", growth), ("eps_note", eps)):
        if x:
            d[k] = x[0]
            d["quotes"].append(quote(p, x[1]))
    if q == 4:
        ebt, tax, ni = (first(p, z, after=OPS) for z in (r"Income (from continuing operations )?before income tax provision", "Income tax provision", "Interest expense, net"))
        cf, cx = first(p, "Net cash provided by operating activities")[0], -first(p, r"(Additions to|Purchases of) property and equipment")[0]
        d["quotes"].append(quote(p, stores[1]))
        fl = f"FY{f2}"
        assert abs(op[2] - ni[2] - loss - ebt[2]) < 1.5, quarter
        d["fy_actual"] = {"fy": fy, "fy_label": fl, "eps_normalized": e[2], "revenue_usd_b": round(rv[2] / 1000, 4), "diluted_shares_m": sh[2],
                          "normalization_note": f"{fl} diluted EPS from continuing operations ${e[2]:.2f} from the {quarter} release{fynote}", "op_margin": round(op[2] / rv[2] * 100, 2),
                          "op_margin_note": f"{fl} operating profit ${op[2]:,.0f}M / net revenues ${rv[2]:,.0f}M ({quarter} release)", "gross_margin": round(gp[2] / rv[2] * 100, 2),
                          "sales_growth": pct1(rv[3], rv[2]), "comps_pct": comps[2], "stores": stores[0], "tax_rate": round(tax[2] / ebt[2], 4),
                          "tax_note": f"{fl} effective rate: provision ${tax[2]:,.0f}M / pre-tax ${ebt[2]:,.0f}M", "net_interest_b": round(ni[2] / 1000, 4),
                          "fcf_b": round((cf - cx) / 1000, 3), "fcf_note": f"net cash provided by operating activities ${cf:,.0f}M less purchases of property and equipment ${cx:,.0f}M, before "
                                                                           "sale-leaseback proceeds"}
    F["prints"].append(d)


G = ", the fiscal-year EPS guide"
CORAM = "the acquired Coram infusion business in from January 2014"
SMOKE, SMOKE2 = "tobacco sales ended", "no tobacco sales, which the year-ago quarter had"
OCR = "the acquired Omnicare in from August 18, 2015"
TGTS = OCR + ", Target's pharmacies from December 16, 2015"
NET = "restricted networks that exclude CVS Pharmacy cut prescriptions"
K13, X15 = P[2013], P[2015]
quote(K13, "On January 16, 2014, the Company acquired Coram LLC")
quote(X15, "On August 18, 2015, the Company acquired 100% of the outstanding common shares and voting interests of Omnicare, Inc.")
quote(X15, "On December 16, 2015, we completed our acquisition of the pharmacy and clinic businesses of Target Corporation")
prt("CV63", "0000064803-14-000007", 4, 2013, growth=("prescriptions counted when picked up, in both years", "the Company began recognizing revenue from the sale of prescription drugs within the Retail Pharmacy Segment "
    "when the prescription is picked up by the customer"), eps=("the year-ago quarter had a loss of $0.17 on early extinguishment of debt", "the approximate $0.17 per share, loss on early extinguishment of debt recognized in the "
    "fourth quarter of 2012"), fynote=", with a gain of $0.04 from a legal settlement", stores=("7,660 drugstores", "These locations included 7,660 retail drugstores"), more=G, name=CMK)
prt("CV64", "0000064803-14-000015", 1, 2014, growth=(CORAM, "including the acquisition of Coram"), more=G, name=CMK)
prt("CV65", "0000064803-14-000026", 2, 2014, growth=(CORAM, "including the acquisition of Coram"), more=G, name=CMK)
prt("CV66", "0000064803-14-000034", 3, 2014, growth=(CORAM + "; " + SMOKE, "Front store same store sales would have been approximately 480 basis points higher if tobacco and the estimated associated basket sales were excluded"),
    eps=("with a loss of $0.27 on early extinguishment of debt; the year-ago quarter had a gain of $0.04 from a legal settlement", "a $521 million pre-tax loss ($0.27 per share) on the early extinguishment of debt"), more=G)
prt("CV67", "0000064803-15-000004", 4, 2014, growth=(CORAM + "; " + SMOKE, "Front store same store sales would have been approximately 800 basis points higher if tobacco and the estimated associated basket sales were excluded"),
    fynote=", with a loss of $0.27 on early extinguishment of debt", stores=("7,822 drugstores", "These locations included 7,822 retail drugstores"), loss=521.0, more=G)
prt("CV68", "0000064803-15-000021", 1, 2015, growth=(SMOKE2, "if tobacco and the estimated associated basket sales were excluded from the three months ended March 31, 2014"), more=G)
prt("CV69", "0000064803-15-000051", 2, 2015, growth=(SMOKE2, "if tobacco and the estimated associated basket sales were excluded from the three months ended June 30, 2014"),
    eps=("with $0.03 of acquisition-related transaction and financing costs", "(combined impact of approximately $0.03 per diluted share)"), more=G)
LTC = "retail and long-term care"
prt("CV70", "0000064803-15-000062", 3, 2015, growth=(OCR, "Approximately half of the increase was driven by the addition of LTC operations acquired as part of the Omnicare acquisition in August 2015."),
    eps=("with $0.10 of acquisition-related costs; the year-ago quarter had a loss of $0.27 on early extinguishment of debt", "(an aggregate of $0.10 per diluted share)"), more=G, retail=LTC)
prt("CV71", "0000064803-16-000072", 4, 2015, growth=(TGTS, "acquired 1,672 pharmacies"), eps=("with $72 million of acquisition-related costs and a $90 million legal charge before tax",
    "Adjusted EPS also excludes $72 million of acquisition-related transaction and integration costs and the $90 million legal charge."),
    fynote=", with $272 million of acquisition-related costs and a $90 million legal charge before tax", stores=("9,655 stores, including pharmacies in Target stores", "the Company operated 9,655 retail stores, including "
    "pharmacies in Target stores"), more=G, retail=LTC)
quote(path(ACC["CV71"], E99), "Adjusted EPS in 2015 also excludes $272 million of acquisition-related bridge financing, transaction and integration costs and the $90 million legal charge")
prt("CV72", "0000064803-16-000076", 1, 2016, growth=(TGTS, "the pharmacies and clinics of Target"), eps=("with $61 million of integration costs before tax", "also excludes $61 million of acquisition-related integration costs"),
    more=G, retail=LTC)
prt("CV73", "0000064803-16-000088", 2, 2016, growth=(TGTS, "the pharmacies and clinics of Target"), eps=("with a $542 million loss on early extinguishment of debt and $81 million of integration costs before tax",
    "also excludes $81 million of acquisition-related integration costs and the loss on early extinguishment of debt of $542 million"), more=G, retail=LTC)
prt("CV74", "0000064803-16-000096", 3, 2016, growth=(TGTS, "the addition of the pharmacies and clinics of Target Corporation"), eps=("with a $101 million loss on early extinguishment of debt and $65 million of integration costs before tax",
    "also excludes $65 million of acquisition-related integration costs and the loss on early extinguishment of debt of $101 million"), more="; the fiscal-year EPS guides for 2016 and 2017", retail=LTC)
prt("CV75", "0000064803-17-000004", 4, 2016, growth=("Target's pharmacies in from December 16, 2015", "the addition of the pharmacies of Target Corporation"),
    eps=("with $87 million of integration costs and a $34 million store impairment, less an $88 million reversal of a legal accrual, before tax", "an $88 million reversal of an accrual in connection with a legal settlement in the "
    "fourth quarter of 2016"), fynote=", with a $643 million loss on early extinguishment of debt and integration costs", stores=("9,709 stores, including pharmacies in Target stores", "the Company operated 9,709 retail "
    "stores, including pharmacies in Target stores"), loss=643.0, more=G, retail=LTC)
prt("CV76", "0001558370-17-003216", 1, 2017, growth=(NET + "; no leap day", "The previously-discussed marketplace changes that restrict CVS Pharmacy from participating in certain networks"),
    eps=("with a $199 million charge for closing 60 stores, before tax", "a charge of $199 million associated with the closure of 60 retail stores"), more=G, retail=LTC)
prt("CV77", "0001558370-17-006194", 2, 2017, growth=(NET, "The previously-announced restricted networks that exclude CVS Pharmacy had a negative impact"), eps=("with a $135 million goodwill impairment; the year-ago quarter had a "
    "$542 million loss on early extinguishment of debt before tax", "a goodwill impairment charge of $135 million related to the RxCrossroads reporting unit"), more=G, retail=LTC)
prt("CV78", "0000064803-17-000032", 3, 2017, growth=(NET, "The previously-announced restricted networks that exclude CVS Pharmacy had a negative impact"), eps=("with $187 million of losses on pension settlements and $55 million of hurricane "
    "costs before tax", "$187 million of losses on pension settlements included in other expense"), more=G, retail=LTC)

# ── guides: the fiscal-year GAAP range of diluted EPS from continuing operations; 'adjusted EPS' adds back amortization and is not used ──
GUIDES = []


def guide(sid, fy, doc, quotes, lohi=None, note=None, words=None):
    p = path(ACC[sid], E99)
    d = {"fy": fy, "published": SOURCES[sid]["published"], "source": sid, "doc": doc, "quotes": [quote(p, s) for s in quotes]}
    if lohi:
        assert all(f"{x:.2f}" in " ".join(quotes) for x in lohi), sid
        d.update(eps_guide=list(lohi), eps_guide_note="GAAP, continuing operations" + (f"; {note}" if note else ""))
    if words:
        d["fy_words"] = words
    GUIDES.append(d)


guide("CV63", 2014, "Q4 FY13 release", ["GAAP diluted earnings per share from continuing operations of $4.09 to $4.23 in 2014"], (4.09, 4.23), "confirmed")
guide("CV64", 2014, "Q1 FY14 release", ["GAAP diluted EPS from continuing operations of $4.09 to $4.23 in 2014"], (4.09, 4.23), "confirmed")
guide("CV65", 2014, "Q2 FY14 release", ["GAAP diluted EPS from continuing operations was raised to $4.16 to $4.24, up from $4.09 to $4.23."], (4.16, 4.24))
guide("CV66", 2014, "Q3 FY14 release", ["GAAP diluted EPS from continuing operations is expected to be $3.93 to $3.96, including the loss on the early extinguishment of debt."], (3.93, 3.96),
      "with the $0.27 loss on early extinguishment of debt")
guide("CV59", 2015, "release of December 16, 2014", ["GAAP diluted earnings per share from continuing operations of $4.77 to $4.91 per share"], (4.77, 4.91))
guide("CV67", 2015, "Q4 FY14 release", ["GAAP diluted earnings per share from continuing operations of $4.77 to $4.91 in 2015"], (4.77, 4.91), "confirmed")
guide("CV68", 2015, "Q1 FY15 release", ["GAAP diluted EPS from continuing operations of $4.80 to $4.91, up from $4.77 to $4.91 in 2015"], (4.80, 4.91))
guide("CV69", 2015, "Q2 FY15 release", ["GAAP diluted EPS of $4.64 to $4.71, from $4.80 to $4.91"], (4.64, 4.71))
guide("CV70", 2015, "Q3 FY15 release", ["GAAP diluted EPS of $4.69 to $4.73, up from $4.64 to $4.71"], (4.69, 4.73))
guide("CV60", 2016, "release of December 16, 2015", ["GAAP diluted EPS from continuing operations expected to be in the range of $5.28 to $5.43"], (5.28, 5.43))
guide("CV71", 2016, "Q4 FY15 release", ["GAAP diluted earnings per share from continuing operations of $5.28 to $5.43 in 2016",
      "guidance also excludes the affect of acquisition-related integration costs that are expected to occur during 2016"], (5.28, 5.43), "without the integration costs expected in 2016")
guide("CV72", 2016, "Q1 FY16 release", ["The Company revised the GAAP diluted EPS to $5.24 to $5.39 from $5.28 to $5.43", "which are not currently included in guidance"], (5.24, 5.39), "integration costs only as booked to date")
guide("CV73", 2016, "Q2 FY16 release", ["The Company revised full year GAAP diluted EPS to $4.92 to $5.00 from $5.24 to $5.39 to reflect the impact of the loss on early extinguishment of debt and second quarter acquisition-related "
      "integration costs."], (4.92, 5.00), "with the loss on early extinguishment of debt, integration costs only as booked to date")
guide("CV74", 2016, "Q3 FY16 release", ["The Company lowered and narrowed full year GAAP diluted EPS to $4.84 to $4.90 from $4.92 to $5.00"], (4.84, 4.90), "with the losses on early extinguishment of debt, integration costs only as "
      "booked to date")
guide("CV74", 2017, "Q3 FY16 release", ["GAAP diluted EPS is expected to be in the range of $5.16 to $5.33"], (5.16, 5.33), "preliminary outlook")
A16 = "GAAP diluted EPS is now expected to be in the range of $4.82 to $4.88 in 2016 and $5.02 to $5.18 in 2017."
guide("CV61", 2016, "release of December 15, 2016", [A16], (4.82, 4.88), "with an estimated $35 million asset impairment charge")
guide("CV61", 2017, "release of December 15, 2016", [A16], (5.02, 5.18), "with an estimated $230 million lease charge for store closures")
guide("CV75", 2017, "Q4 FY16 release", ["GAAP diluted EPS of $5.02 to $5.18 and Adjusted EPS of $5.77 to $5.93 for the full year 2017"], (5.02, 5.18), "confirmed")
guide("CV76", 2017, "Q1 FY17 release", ["GAAP diluted EPS of $5.02 to $5.18 and Adjusted EPS of $5.77 to $5.93 for the full year 2017"], (5.02, 5.18), "confirmed")
guide("CV77", 2017, "Q2 FY17 release", ["The Company narrowed and revised full year GAAP diluted EPS guidance to $4.92 to $5.02, including the goodwill impairment charge, from $5.02 to $5.18."], (4.92, 5.02),
      "with the $135 million goodwill impairment")
guide("CV78", 2017, "Q3 FY17 release", ["full year GAAP diluted EPS from continuing operations to $4.98 to $5.02 from $4.92 to $5.02"], (4.98, 5.02))
F["guides"] += sorted(GUIDES, key=lambda x: x["published"])

# ── Yahoo's prices against the 10-Ks' tables of quarterly high and low prices (calendar quarters; the day's extremes to 2014, closing prices from the FY2015 10-K) ──
_d = lambda t: dt.datetime.fromtimestamp(t + off, dt.timezone.utc).date().isoformat()  # noqa: E731
_x = {_d(t): (h, l) for t, h, l in zip(chart["timestamp"], _q["high"], _q["low"]) if h is not None}
_c = {_d(t): (c, c) for t, c in zip(chart["timestamp"], _q["close"]) if c is not None}
for y, (sid, p) in K.items():
    lines = [r1(x) for x in text(p)[2]]
    i = next(i for i, x in enumerate(lines) if re.match(rf"{y}:? \| High \|", x))
    CHECK[p] += [lines[i], lines[i + 1]]
    hi, lo = ([num(c) for c in lines[i + j].split(w)[1].split("|")[1:5]] for j, w in ((0, "High"), (1, "Low")))
    gap, _h = 0.0, _x if y <= 2014 else _c
    for k, (a, b) in enumerate((("01-01", "03-31"), ("04-01", "06-30"), ("07-01", "09-30"), ("10-01", "12-31"))):
        d = [x for x in _h if f"{y}-{a}" <= x <= f"{y}-{b}"]
        gap = max(gap, abs(max(_h[x][0] for x in d) - hi[k]), abs(min(_h[x][1] for x in d) - lo[k]))
    F["price_check_usd"][str(y)] = {"basis": "the day's high and low" if y <= 2014 else "closing prices", "largest_gap_usd": round(gap, 3), "source": sid}
print("Yahoo against the 10-Ks' quarterly high and low prices:", {y: v["largest_gap_usd"] for y, v in F["price_check_usd"].items() if int(y) >= 2013})

F["_doc"] += DOC
F["sources"] = dict(sorted({**F["sources"], **SOURCES}.items(), key=lambda x: int(x[0][2:])))
assert dump(cut_back(F)) == dump(OLD), "an earlier fact changed"
used = json.dumps({k: v for k, v in F.items() if k != "sources"})
assert all(f'"{i}"' in used for i in SOURCES), [i for i in SOURCES if f'"{i}"' not in used]
js = dump(F)
json.dump(CHECK, open(os.path.join(SP, "checklist_cvs_2014.json"), "w"), ensure_ascii=False, indent=1)
if A.check:
    same = open(A.out, encoding="utf-8").read() == js
    print("identical" if same else "DIFFERS")
    sys.exit(0 if same else 1)
with open(A.out, "w", encoding="utf-8") as fh:
    fh.write(js)
for p in F["prints"][len(OLD["prints"]):]:
    print(p["quarter"], p["published"], p["sales_b"], p["sales_pct"], "comp", p["comps_pct"], "gm", p["gross_margin"], p["gross_margin_bp"], "om", p["op_margin"], p["op_margin_bp"],
          "inv", p["inventory_pct"], p["inventory_gap_pp"], "eps", p["eps_q"], p["eps_q_prior"], p["diluted_shares_m"], p["cash_b"], p["segments"], p["cash_return_text"])
    if "fy_actual" in p:
        print("   ", {k: v for k, v in p["fy_actual"].items() if "note" not in k})
for v in F["history_vintages"][len(OLD["history_vintages"]):]:
    print({k: x for k, x in v.items() if k not in ("why", "normalization", "eps_sources", "eps_gaap", "revenue_sources")})
