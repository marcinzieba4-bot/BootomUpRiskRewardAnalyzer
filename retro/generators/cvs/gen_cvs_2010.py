#!/usr/bin/env python3
"""Extend retro/facts/CVS.json (CVS Caremark Corporation, NYSE: CVS, CIK 64803) with 2010-2013 from the company's own filings.

The committed 2008-2009 sheet is the base: every fact published by 2009-12-31 is taken from the sheet on disk and must hash to OLD_SHA, the
sheet gen_cvs.py writes, so no earlier fact can change. The new facts are only appended, with gen_cvs.py's readers (its helper part is run in
memory): each figure from its own labelled row, every rate computed, every quoted sentence asserted in its own filing word for word and
written to <dir>/checklist_cvs_2010.json. No filing accepted after 2013-12-31 is read. The downloads (keep them outside the repository):

    python3 retro/tools/edgar.py index 64803 <dir>
    python3 retro/tools/edgar.py fetch 64803 <dir> --from 2010-01-01 --to 2013-12-31 --forms 8-K 8-K/A 10-Q 10-K 10-K/A
    python3 retro/tools/edgar.py fetch 64803 <dir> --from 2003-01-01 --to 2006-12-31 --forms 10-K

    python3 -I retro/generators/cvs/gen_cvs_2010.py --filings <dir> [--out retro/facts/CVS.json] [--check]
    python3 -I retro/tools/verbatim.py <dir>/checklist_cvs_2010.json
"""
import copy
import datetime as dt
import hashlib
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
OLD_SHA = "316eed4d0ff20e787983b4061630814103f73f08bb719c47b245c12e0be0cc66"
START, END = "2010-01-01", "2013-12-31"
with open(os.path.join(HERE, "gen_cvs.py"), encoding="utf-8") as _fh:
    _head = _fh.read().split("# ── sources: the annual reports")[0]
g = {"__file__": os.path.join(HERE, "gen_cvs.py"), "__name__": "gen_cvs", "__doc__": __doc__}
exec(compile(_head, g["__file__"], "exec"), g)
g["CUT"] = END                                   # pub() refuses a filing that counts from a later day
A, SP, path, text, quote, row, src, SOURCES, CHECK, LAST_ROW, pct1, chart, off, _q = (g[k] for k in (
    "A", "SP", "path", "text", "quote", "row", "src", "SOURCES", "CHECK", "LAST_ROW", "pct1", "chart", "off", "_q"))
NAME = "CVS Caremark Corporation"
DASH = ("¾", "—", "–", "-")                      # the 2011 and 2012 releases print the dash as a symbol-font character
num = lambda t: 0.0 if t.strip() in DASH else g["num"](t)  # noqa: E731
isnum = lambda t: t.strip() in DASH or bool(g["NUM"].match(t.strip()))  # noqa: E731
dump = lambda o: json.dumps(o, ensure_ascii=False, indent=1) + "\n"  # noqa: E731
r1 = lambda s: re.sub(r"\s+", " ", s).strip()  # noqa: E731
DOC = " 2010-2013 (gen_cvs_2010.py) only appends."
with open(os.path.join(os.path.dirname(os.path.dirname(HERE)), "facts", "CVS.json"), encoding="utf-8") as fh:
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
            x = {i: v for i, v in x.items() if int(i) <= 2008}
        o[k] = x
    return o


OLD = cut_back(F)
assert hashlib.sha256(dump(OLD).encode()).hexdigest() == OLD_SHA, "the 2008-2009 facts differ from the committed 2008-2009 sheet"
F = copy.deepcopy(OLD)

# ── the vintages: the FY2009 to FY2012 10-Ks ────────────────────────────────────────────────────────────────────────────────
K = {}                                           # K: the 10-K's own document (selected data, prices); P: exhibit 13 (statements, discussion)
P = {}
for y, sid, acc, sup in ((2009, "CV32", "0001193125-10-043086", "history vintage FY2009 (2005-2009); the dividend of January 2010; the 'why'"),
                         (2010, "CV33", "0001193125-11-040351", "history vintage FY2010 (2006-2010); the 'why'"),
                         (2011, "CV34", "0001104659-12-010850", "history vintage FY2011 (2007-2011, the TheraCom business out of continuing operations); the 'why'"),
                         (2012, "CV35", "0001104659-13-011354", "history vintage FY2012 (2008-2012); the 'why'")):
    src(sid, acc, f"{NAME} FY{y} 10-K, with Exhibit 13 (annual report)", sup)
    K[y], P[y] = (sid, path(acc, "10-K__*.rows.txt")), path(acc, "EX-13__*.rows.txt")
# the first year's diluted shares: the latest 10-K that reports the year (its three-year statement of operations)
FIRST = {}
for sid, acc, y in (("CV6", "0001104659-03-004471", 2000), ("CV7", "0001193125-04-040575", 2001), ("CV8", "0001193125-05-052880", 2002), ("CV9", "0001193125-06-053756", 2003)):
    assert OLD["sources"][sid]["url"].endswith(acc + ".txt")
    FIRST[y] = (row(path(acc, "EX-13__*.rows.txt"), "Weighted average common shares, diluted", 3)[2], sid)
DATA = r"^Statement of operations data:"
SEL = {}
for y, (sid, p) in K.items():
    ys = [str(y - k) for k in range(5)]
    v5 = lambda lab, after: dict(zip(ys, row(p, lab, 5, after=after)))  # noqa: E731
    SEL[y] = {"rev": v5("Net revenues", DATA), "gp": v5("Gross profit", DATA), "op": v5(r"Operating profit(\(\d\))?", DATA),
              "eps": v5(r"Income from continuing operations( attributable to CVS Caremark)?", r"^Diluted earnings per common share")}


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
ONE07 = "2007 as reported: the company estimates merger and integration costs at about $0.05 but publishes no EPS without them alone"
TAX = "with previously unrecognized tax benefits of $0.12 a share in 2009{}, which the company publishes no GAAP EPS without"
quote(P[2009], "During 2009, the decrease in the effective income tax rate was due to the recognition of approximately $167 million of previously unrecognized tax benefits")
quote(P[2010], "In 2010 we recognized")


def norm(y):
    t = "diluted EPS from continuing operations, each year from the latest 10-K that reports it, at the company's own comparable figure where it publishes one: "
    if y - 9 <= 2000:
        t += "$1.80 for 2000 (reported $1.83), "
    if y - 9 <= 2001:
        t += "$1.56 for 2001 (reported $1.00), before the 2005 split; "
    t += "$1.08 for 2004 (reported $1.10), $1.39 for 2005 (reported $1.45), $1.56 for 2006 (reported $1.60); " + ONE07
    t += f"; {'2009' if y == 2009 else '2009 and 2010'} as reported, " + TAX.format("" if y == 2009 else " and $0.03 in 2010")
    if y >= 2011:
        t += f"; {'2007' if y == 2011 else '2008'} to 2010 as the {'10-K restates' if y == 2011 else '10-Ks restate'} them for the sale of TheraCom"
    if y == 2012:
        t += "; 2012 as reported, with a loss of $0.17 a share on early extinguishment of debt: the company's $3.43 without it also adds back amortization"
    return t + "; no year is excluded"


def vint(y, desc, stores, capital, repo, line, tail="", seasonal="are generally not seasonal in nature"):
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
    dil = row(p, "Weighted average common shares, diluted", 3)[0]
    o["diluted_shares_m"], o["shares_sources"] = {str(y - 9): sh, ys: dil}, {str(y - 9): s0, ys: sid}
    o["shares_published"][str(y - 9)] = OLD["sources"][s0]["published"]
    rv, gp, op, ni, ebt, tax = (row(p, lab, 3)[0] for lab in ("Net revenues", "Gross profit", "Operating profit", "Interest expense, net", "Income before income tax provision", "Income tax provision"))
    loss = row(p, "Loss on early extinguishment of debt", 3)[0] if y == 2012 else 0.0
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
    hd = next(x for x in reversed(lines[:lines.index(sa)]) if re.search(r"Pharmacy ?Services", x) and re.search(r"Retail ?Pharmacy", x) and "|" in x)
    assert re.search(r"Pharmacy ?Services", hd).start() < re.search(r"Retail ?Pharmacy", hd).start(), hd
    CHECK[p] += [sa, sb]
    a, b = val(sa), val(sb)
    c = total(p, SAME, 3)[0]
    qs = [desc, "The retail drugstore business is highly competitive."]
    quote(k, seasonal)
    comp3 = lambda v: round(v / 1000, 4)  # noqa: E731
    used = {*o["eps_sources"].values(), *o["revenue_sources"].values(), *o["shares_sources"].values()} - {sid}
    div = [d for d in DIVS if d[0] <= SOURCES[sid]["published"]][-1]
    F["history_vintages"].append({
        "published": SOURCES[sid]["published"], "sources": [sid] + sorted(used, key=lambda s: -int(s[2:])), "company": NAME, "exchange": "NYSE", "fy_label": fl,
        "why": "CVS: " + "; ".join(f"'{quote(k, s)}'" for s in qs) + f" (the {k10}'s own words): drugstores and a pharmacy benefit manager{tail}, whose sales are mostly prescriptions paid by third "
               "parties and, by its own account, 'generally not seasonal in nature'; the pressure is on reimbursement; no disruption theme is live for it",
        "fiscal_year_ends": {"1999": "2000-01-01", ys: f"{y}-12-31"}, **o, "normalization": norm(y), "pe_window_start": None, "margin_signal_name": "Operating margin change",
        "prev_fy_op_margin": round(op / rv * 100, 2), "prev_fy_op_margin_note": f"{fl} operating profit ${op:,.0f}M / net revenues ${rv:,.0f}M ({k10})",
        "prev_fy_gross_margin": round(gp / rv * 100, 2), "prev_fy_sales_growth": pct1(t["rev"][y0], rv), "prev_fy_comps": c, "prev_fy_stores": stores[0],
        "tax_rate": round(tax / ebt, 4), "tax_note": f"{fl} effective rate: provision ${tax:,.0f}M / pre-tax income ${ebt:,.0f}M ({k10})",
        "net_interest_b": comp3(ni), "net_interest_note": f"{fl} interest expense, net ({k10})", "fcf_b": round((cf - cx) / 1000, 3), "fcf_label": fl,
        "fcf_note": f"net cash provided by operating activities ${cf:,.0f}M less purchases of property and equipment ${cx:,.0f}M, before sale-leaseback proceeds",
        "cash_b": round(ca / 1000, 3), "cash_return_text": capital, "capital_quote": quote(p, repo), "business_line": line,
        "groups": [["Retail pharmacy", comp3(a[1]), pct1(b[1], a[1])], ["Pharmacy services", comp3(a[0]), pct1(b[0], a[0])]],
        "groups_basis": f"{fl} segment net revenues before intersegment eliminations ({k10})",
        "dividend_annual": round(div[1] * 4, 4), "dividend_note": f"${div[1] * 4:g} a year: ${div[1]:g} a quarter {div[2]} ({k10})"})


# ── dividends, each from the first filing read that states the rate ──
E99 = "EX-99*.rows.txt"
ACC = {}


def new(sid, acc, title, sup):
    src(sid, acc, title, sup)
    ACC[sid] = acc


new("CV36", "0001193125-11-022517", f"{NAME} Q4 FY10 results (8-K exhibit 99.1)", "Q4 FY10 and fiscal 2010: net revenues, gross profit, operating profit, same-store sales, inventories, diluted EPS from continuing "
    "operations; the fiscal 2011 EPS guide; the dividend of January 2011")
new("CV37", "0001104659-11-070217", f"{NAME} analyst day release of December 20, 2011 (8-K exhibit 99.1)", "the fiscal 2012 EPS guide; the dividend from 2012")
new("CV38", "0001104659-12-083760", f"{NAME} analyst day release of December 13, 2012 (8-K exhibit 99.1)", "the fiscal 2013 EPS guide; the dividend from 2013")
new("CV39", "0000064803-13-000033", f"{NAME} analyst day release of December 18, 2013 (8-K exhibit 99.1)", "the fiscal 2014 EPS guide; the dividend from 2014")
DIVS = []
for sid, p, r, note, q in (
        ("CV32", P[2009], 0.0875, "from January 2010", "On January 12, 2010, the Company’s Board of Directors approved a 15% increase in the quarterly dividend on the common stock of the Company to $0.0875 per share."),
        ("CV36", path(ACC["CV36"], E99), 0.125, "from January 2011", "approved an increase in its quarterly dividend of approximately 43%, to $0.125 (12.5 cents) per share"),
        ("CV37", path(ACC["CV37"], E99), 0.1625, "from the first quarter of 2012", "approved an increase in its quarterly dividend of approximately 30%, to $0.1625 (16.25 cents) per share on the common stock of the corporation, payable February 2, 2012"),
        ("CV38", path(ACC["CV38"], E99), 0.225, "from the first quarter of 2013", "approved an increase in its quarterly dividend of approximately 38%, to $0.225 per share on the common stock of the company, payable February 4, 2013"),
        ("CV39", path(ACC["CV39"], E99), 0.275, "from the first quarter of 2014", "approved an increase in its quarterly dividend of approximately 22%, to $0.275 per share on the common stock of the Company, payable February 3, 2014")):
    DIVS.append((SOURCES[sid]["published"], r, note))
    F["dividends"].append({"published": SOURCES[sid]["published"], "source": sid, "quarterly": r, "note": f"${r * 4:g} a year: ${r:g} a quarter {note} ({SOURCES[sid]['title'][len(NAME) + 1:].split(' (8-K')[0].split(', with')[0]})",
                           "quote": quote(p, q)})

LARGEST = "is the largest pharmacy health care provider in the United States"
BL = "CVS/pharmacy drugstores and the Caremark pharmacy benefit management business"
SEG = "the Retail Pharmacy segment included {} retail drugstores"
vint(2009, LARGEST, ("7,025 drugstores", SEG.format("7,025")), "$2.5 billion of shares repurchased in 2009 under the $2.0 billion programs of May 2008 and November 2009",
     "On November 4, 2009, our Board of Directors authorized, effective immediately, a share repurchase program for up to $2.0 billion", "CVS/pharmacy and Longs drugstores and the Caremark pharmacy benefit management business")
vint(2010, LARGEST, ("7,182 drugstores", SEG.format("7,182")), "$1.5 billion of shares repurchased in 2010; a new $2.0 billion program authorized in June 2010",
     "On June 14, 2010, our Board of Directors authorized a new share repurchase program for up to $2.0 billion of our outstanding common stock", BL)
quote(P[2011], "TheraCom")
vint(2011, LARGEST, ("7,327 drugstores", SEG.format("7,327")), "$3.0 billion of shares repurchased in 2011; a $4.0 billion program authorized in August 2011",
     "On August 23, 2011, our Board of Directors authorized a share repurchase program for up to $4.0 billion of outstanding common stock", BL)
vint(2012, "is the largest integrated pharmacy health care provider in the United States", ("7,458 drugstores", "the Retail Pharmacy Segment included 7,458 retail drugstores"),
     "$4.3 billion of shares repurchased in 2012; a $6.0 billion program authorized in September 2012",
     "On September 19, 2012, the Company’s Board of Directors authorized a new share repurchase program for up to $6.0 billion of outstanding common stock", BL)

# ── the quarterly prints (the 2008-2009 encoding) ───────────────────────────────────────────────────────────────────────────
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


def prt(sid, acc, q, fy, growth=None, eps=None, fynote="", stores=None, loss=0.0, more=""):
    p = path(acc, E99)
    f2, end = f"{fy % 100:02d}", f"{fy}-{('03-31', '06-30', '09-30', '12-31')[q - 1]}"
    quarter = f"Q{q} FY{f2}"
    if sid not in SOURCES:
        new(sid, acc, f"{NAME} {quarter} results (8-K exhibit 99.1)", f"{quarter}: net revenues, gross profit, operating profit, same-store sales, inventories, diluted EPS from continuing operations"
            + (", the full year" if q == 4 else "") + more)
    day, when = SOURCES[sid]["published"], SOURCES[sid]["filed"]
    assert "before the open" in when, sid
    k0 = len(LAST_ROW)
    rv, cg, gp, op = (first(p, x, after=OPS) for x in ("Net revenues", "Cost of revenues", "Gross profit", "Operating profit"))
    assert all(abs(rv[i] - cg[i] - gp[i]) < 1.5 for i in (0, 1)) and len(rv) == (2 if q == 1 else 4), quarter
    dil = r"^Diluted earnings per common share"
    e = first(p, r"Income from continuing operations( attributable to CVS Caremark)?", after=dil)
    sh, dv = first(p, "Weighted average diluted common shares outstanding", after=dil), first(p, "Dividends declared per common share", after=dil)
    iv, ca = first(p, "Inventories"), first(p, "Cash and cash equivalents")
    ip0, isrc = (iv[1], sid) if q == 4 else REL[f"Q{q} FY{(fy - 1) % 100:02d}"]
    REL[quarter] = (iv[0], sid)
    comps = total(p, SAME, 2 if q == 1 else 4)
    lines = [r1(x) for x in text(p)[2]]
    seg = [x for x in lines if re.fullmatch(r"Net revenues( \| [^|]+){5}", x) and all(isnum(c) for c in x.split("|")[1:])]
    val = lambda x: [num(c) for c in x.split("|")[1:]]  # noqa: E731
    a, b = val(seg[0]), val(seg[1])
    assert a[4] == rv[0] and b[4] == rv[1] and abs(sum(a[:4]) - a[4]) < 1.5 and abs(sum(b[:4]) - b[4]) < 1.5, (quarter, seg[:2])
    hd = next(x for x in reversed(lines[:lines.index(seg[0])]) if re.search(r"Pharmacy ?Services", x) and re.search(r"Retail ?Pharmacy", x) and "|" in x)
    assert re.search(r"Pharmacy ?Services", hd).start() < re.search(r"Retail ?Pharmacy", hd).start(), hd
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
         "segments": [["retail pharmacy", round(a[1] / 1000, 3), pct1(b[1], a[1])], ["pharmacy services", round(a[0] / 1000, 3), pct1(b[0], a[0])]],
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
                          "sales_growth": pct1(rv[3], rv[2]), "comps_pct": comps[2], "stores": f"{stores[0]} drugstores", "tax_rate": round(tax[2] / ebt[2], 4),
                          "tax_note": f"{fl} effective rate: provision ${tax[2]:,.0f}M / pre-tax ${ebt[2]:,.0f}M", "net_interest_b": round(ni[2] / 1000, 4),
                          "fcf_b": round((cf - cx) / 1000, 3), "fcf_note": f"net cash provided by operating activities ${cf:,.0f}M less purchases of property and equipment ${cx:,.0f}M, before "
                                                                           "sale-leaseback proceeds"}
    F["prints"].append(d)


G = ", the fiscal-year EPS guide"
PDP = "Universal American's Medicare Part D business in from April 29, 2011"
prt("CV40", "0001193125-10-023853", 4, 2009, growth=("92 days against 95 in the year-ago quarter", "the fourth quarter of 2009 and 2008 include 92 days and 95 days, respectively"),
    eps=("with $0.01 of tax benefits", "were $0.74 (including the $0.01 per diluted share income tax benefit)"), fynote=", with $0.12 of previously unrecognized tax benefits",
    stores=("7,025", "the Company operated 7,025 retail pharmacy stores"))
prt("CV41", "0001193125-10-105423", 1, 2010, more=G)
prt("CV42", "0001193125-10-168129", 2, 2010, eps=("with $0.03 of accruals for legal settlements", "were $0.60, including $0.03 per diluted share of accruals for legal settlements"), more="; the cut of the adjusted EPS guide")
prt("CV43", "0001193125-10-245310", 3, 2010, eps=("the year-ago quarter had $0.11 of tax benefits", "were $0.60, compared to $0.71 (including the $0.11 per diluted share income tax benefit) in the prior year period"), more=G)
prt("CV36", "0001193125-11-022517", 4, 2010, eps=("with $0.03 of tax benefits", "or $0.03 and $0.01 on a per diluted share basis, of previously unrecognized tax benefits that were recognized in the three months ended "
    "December 31, 2010 and 2009, respectively"), fynote=", with $0.03 of previously unrecognized tax benefits", stores=("7,182", "the Company operated 7,182 retail drugstores"))
prt("CV44", "0001104659-11-025989", 1, 2011, more=G)
prt("CV45", "0001104659-11-043366", 2, 2011, growth=(PDP, "On April 29, 2011, the Company acquired the UAM Medicare Part D Business"), more=G)
prt("CV46", "0001104659-11-060303", 3, 2011, growth=(PDP, "The increase in pharmacy network claims was primarily due to the Company’s recent acquisition of the UAM Medicare Part D Business"),
    eps=("from continuing operations, the TheraCom business out of both quarters", "the reclassification of the TheraCom business as discontinued operations for the full year"), more=G)
prt("CV47", "0001104659-12-007577", 4, 2011, growth=(PDP, "acquisition of the Medicare prescription drug business of Universal American Corp. (“UAM Medicare Part D Business”) in the second quarter of 2011"),
    stores=("7,327", "included in which were 7,327 retail drugstores"), more=G)
prt("CV48", "0001104659-12-031649", 1, 2012, growth=(PDP + "; one day more for the leap year", "the extra day due to leap year"),
    eps=("with about one cent from new accounting for prescription drug inventories", "which resulted in an after tax benefit of approximately $19 million, or approximately one cent per share"), more=G)
prt("CV49", "0001104659-12-054870", 2, 2012, more=G)
prt("CV50", "0001104659-12-074426", 3, 2012, more=G)
prt("CV51", "0001104659-13-007755", 4, 2012, eps=("with a loss of $0.17 on early extinguishment of debt", "GAAP diluted EPS from continuing operations of $0.90, both of which include a $0.17 per share loss on early extinguishment of debt"),
    fynote=", with a loss of $0.17 on early extinguishment of debt", stores=("7,458", "These locations included 7,458 retail drugstores"), loss=348.0, more=G)
prt("CV52", "0000064803-13-000004", 1, 2013, more=G)
prt("CV53", "0000064803-13-000019", 2, 2013, more=G)
prt("CV54", "0000064803-13-000025", 3, 2013, eps=("with a gain of $0.04 from a legal settlement, also in the margins", "Includes a $72 million gain on a legal settlement (approximately $0.04 per diluted share) during the three and nine months ended "
    "September 30, 2013."), more=G)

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


guide("CV41", 2010, "Q1 FY10 release", ["GAAP EPS from continuing operations to be in the range of $2.58 - $2.65"], (2.58, 2.65))
guide("CV42", 2010, "Q2 FY10 release", ["The Company is also lowering its guidance for adjusted earnings per share for 2010 to a range of $2.68 to $2.73 from a range of $2.77 to $2.84.",
      "lowering its retail same store sales guidance for the year to a range of 2.0% to 3.5% from a range of 3.5% to 5.5%"],
      words="adjusted EPS lowered 'to a range of $2.68 to $2.73 from a range of $2.77 to $2.84', no GAAP range")
guide("CV43", 2010, "Q3 FY10 release", ["Full-year GAAP EPS Guidance Range Narrowed to $2.49 - $2.51"], (2.49, 2.51))
guide("CV36", 2011, "Q4 FY10 release", ["GAAP diluted earnings per share from continuing operations of $2.52 to $2.62 per share in 2011"], (2.52, 2.62))
guide("CV44", 2011, "Q1 FY11 release", ["Full-year GAAP diluted EPS from continuing operations reaffirmed at $2.52 — $2.62"], (2.52, 2.62), "reaffirmed")
guide("CV45", 2011, "Q2 FY11 release", ["Full-year GAAP diluted EPS from continuing operations revised to $2.55 — $2.61"], (2.55, 2.61))
guide("CV46", 2011, "Q3 FY11 release", ["Full-year GAAP diluted EPS from continuing operations revised to $2.57 - $2.61"], (2.57, 2.61))
guide("CV37", 2012, "release of December 20, 2011", ["GAAP diluted earnings per share from continuing operations of $2.93 to $3.03 per share in 2012"], (2.93, 3.03))
guide("CV47", 2012, "Q4 FY11 release", ["GAAP diluted earnings per share from continuing operations of $2.96 to $3.06 per share in 2012"], (2.96, 3.06))
guide("CV48", 2012, "Q1 FY12 release", ["GAAP diluted earnings per share from continuing operations of $3.01 to $3.11 per share in 2012"], (3.01, 3.11))
guide("CV49", 2012, "Q2 FY12 release", ["Full-year GAAP diluted EPS from continuing operations raised and narrowed to $3.09 to $3.15"], (3.09, 3.15))
guide("CV50", 2012, "Q3 FY12 release", ["Full-year GAAP diluted EPS from continuing operations raised and narrowed to $3.15 to $3.18"], (3.15, 3.18))
guide("CV38", 2013, "release of December 13, 2012", ["GAAP diluted earnings per share from continuing operations of $3.59 to $3.73 per share"], (3.59, 3.73))
guide("CV51", 2013, "Q4 FY12 release", ["GAAP diluted earnings per share from continuing operations of $3.61 to $3.75 per share in 2013"], (3.61, 3.75))
guide("CV52", 2013, "Q1 FY13 release", ["GAAP diluted earnings per share from continuing operations of $3.64 to $3.75 per share in 2013"], (3.64, 3.75))
guide("CV53", 2013, "Q2 FY13 release", ["GAAP diluted EPS from continuing operations range to $3.65 to $3.71"], (3.65, 3.71))
guide("CV54", 2013, "Q3 FY13 release", ["GAAP diluted earnings per share from continuing operations of $3.73 to $3.76 in 2013, both including the gain from the legal settlement in the third quarter"], (3.73, 3.76),
      "with the $0.04 gain from a legal settlement")
guide("CV39", 2014, "release of December 18, 2013", ["GAAP diluted earnings per share from continuing operations of $4.09 to $4.23 per share"], (4.09, 4.23))
F["guides"] += sorted(GUIDES, key=lambda x: x["published"])

# ── Yahoo's prices against the 10-Ks' tables of quarterly high and low prices (the day's extremes, calendar quarters) ──
_h = {dt.datetime.fromtimestamp(t + off, dt.timezone.utc).date().isoformat(): (h, l) for t, h, l in zip(chart["timestamp"], _q["high"], _q["low"]) if h is not None}
for y, (sid, p) in K.items():
    lines = [r1(x) for x in text(p)[2]]
    i = next(i for i, x in enumerate(lines) if re.match(rf"{y}:? \| High \|", x))
    CHECK[p] += [lines[i], lines[i + 1]]
    hi, lo = ([num(c) for c in lines[i + j].split(w)[1].split("|")[1:5]] for j, w in ((0, "High"), (1, "Low")))
    gap = 0.0
    for k, (a, b) in enumerate((("01-01", "03-31"), ("04-01", "06-30"), ("07-01", "09-30"), ("10-01", "12-31"))):
        d = [x for x in _h if f"{y}-{a}" <= x <= f"{y}-{b}"]
        gap = max(gap, abs(max(_h[x][0] for x in d) - hi[k]), abs(min(_h[x][1] for x in d) - lo[k]))
    F["price_check_usd"][str(y)] = {"basis": "the day's high and low", "largest_gap_usd": round(gap, 3), "source": sid}
print("Yahoo against the 10-Ks' quarterly high and low prices:", {y: v["largest_gap_usd"] for y, v in F["price_check_usd"].items() if int(y) >= 2009})

F["_doc"] += DOC
F["sources"] = dict(sorted({**F["sources"], **SOURCES}.items(), key=lambda x: int(x[0][2:])))
assert dump(cut_back(F)) == dump(OLD), "an earlier fact changed"
used = json.dumps({k: v for k, v in F.items() if k != "sources"})
assert all(f'"{i}"' in used for i in SOURCES), [i for i in SOURCES if f'"{i}"' not in used]
js = dump(F)
json.dump(CHECK, open(os.path.join(SP, "checklist_cvs_2010.json"), "w"), ensure_ascii=False, indent=1)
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
