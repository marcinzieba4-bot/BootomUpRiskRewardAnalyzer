#!/usr/bin/env python3
"""Extend retro/facts/CVS.json (CVS Health Corporation, NYSE: CVS, CIK 64803) with 2018-2021 from the company's own filings.

The committed 2008-2017 sheet is the base: every fact published by 2017-12-31 is taken from the sheet on disk and must hash to OLD_SHA, the
sheet gen_cvs_2014.py writes, so no earlier fact can change. The new facts are only appended, with gen_cvs.py's readers (its helper part is run
in memory): each figure from its own labelled row, every rate computed, every quoted sentence asserted in its own filing word for word and
written to <dir>/checklist_cvs_2018.json. No filing accepted after 2021-12-31 is read. The downloads (keep them outside the repository):

    python3 retro/tools/edgar.py index 64803 <dir>
    python3 retro/tools/edgar.py fetch 64803 <dir> --from 2018-01-01 --to 2021-12-31 --forms 8-K 8-K/A 10-Q 10-K 10-K/A
    python3 retro/tools/edgar.py fetch 64803 <dir> --from 2011-01-01 --to 2014-12-31 --forms 10-K

    python3 -I retro/generators/cvs/gen_cvs_2018.py --filings <dir> [--out retro/facts/CVS.json] [--check]
    python3 -I retro/tools/verbatim.py <dir>/checklist_cvs_2018.json

New in this range (retro/README.md, "CVS 2018-2021"): from the Q4 FY18 release the statement of operations shows total revenues, cost of products
sold and benefit costs and no gross profit, so gross profit is total revenues less those two lines (the release itself splits the old cost of
revenues into them); fiscal 2018 is a loss with no figure that leaves out only one-offs, so it leaves the EPS history ('eps_excluded'); revenue
guides in dollars; a notice of the insurer's purchase between its closing and the next vintage.
"""
import copy
import datetime as dt
import hashlib
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
OLD_SHA = "4236536621c53b20beda18400a3cc62dd1b79c043560055ce3eb752aab6504ea"
START, END = "2018-01-01", "2021-12-31"
with open(os.path.join(HERE, "gen_cvs.py"), encoding="utf-8") as _fh:
    _head = _fh.read().split("# ── sources: the annual reports")[0]
g = {"__file__": os.path.join(HERE, "gen_cvs.py"), "__name__": "gen_cvs", "__doc__": __doc__}
exec(compile(_head, g["__file__"], "exec"), g)
g["CUT"] = END                                   # pub() refuses a filing that counts from a later day
A, SP, path, text, quote, row, src, SOURCES, CHECK, LAST_ROW, pct1, chart, off, _q = (g[k] for k in (
    "A", "SP", "path", "text", "quote", "row", "src", "SOURCES", "CHECK", "LAST_ROW", "pct1", "chart", "off", "_q"))
NAME = "CVS Health Corporation"
DASH = ("—", "–", "-")
num = lambda t: 0.0 if t.strip() in DASH else g["num"](t)  # noqa: E731
isnum = lambda t: t.strip() in DASH or bool(g["NUM"].match(t.strip()))  # noqa: E731
dump = lambda o: json.dumps(o, ensure_ascii=False, indent=1) + "\n"  # noqa: E731
r1 = lambda s: re.sub(r"\s+", " ", s).strip()  # noqa: E731
DOC = " 2018-2021 (gen_cvs_2018.py) only appends."
with open(os.path.join(os.path.dirname(os.path.dirname(HERE)), "facts", "CVS.json"), encoding="utf-8") as fh:
    F = json.load(fh)


def cut_back(f):
    """the sheet as it stood before this range: every fact published by 2017-12-31"""
    o = {}
    for k, x in f.items():
        if k == "notices":                       # a list this range starts
            continue
        if isinstance(x, list):
            x = [y for y in x if y["published"] < START]
        elif k == "sources":
            x = {i: s for i, s in x.items() if s["published"] < START}
        elif k == "_doc":
            x = x.replace(DOC, "")
        elif k == "price_check_usd":
            x = {i: v for i, v in x.items() if int(i) <= 2016}
        o[k] = x
    return o


OLD = cut_back(F)
assert hashlib.sha256(dump(OLD).encode()).hexdigest() == OLD_SHA, "the 2008-2017 facts differ from the committed 2008-2017 sheet"
F = copy.deepcopy(OLD)
F["notices"] = []
E99 = "EX-99*.rows.txt"
ACC = {}


def new(sid, acc, title, sup):
    src(sid, acc, title, sup)
    ACC[sid] = acc


# the audited statement of operations (not the discussion's summary table)
STM = {2017: r"^Consolidated Statements of Income$", 2018: r"^Consolidated Statements of Operations$", 2019: r"^Consolidated Statements of Operations$", 2020: r"^Consolidated Statements of Operations$"}


def after(p, label, n, anchors):
    """the n figures of the first row with this label after the anchors, each found after the one before"""
    lines, i = [r1(x) for x in text(p)[2]], 0
    for a in anchors:
        i = next(j for j in range(i, len(lines)) if re.search(a, lines[j])) + 1
    x = next(x for x in lines[i:] if "|" in x and re.fullmatch(label, x.split("|")[0].strip()))
    v = [num(c) for c in x.split("|")[1:] if isnum(c)]
    assert len(v) == n, (os.path.basename(p), x, n)
    CHECK.setdefault(p, []).append(x)
    LAST_ROW.append(x)
    return v


# ── the vintages: the FY2017 to FY2020 10-Ks and the recast of 2019-08-08 ─────────────────────────────────────────────────────
K, P, KD, SEL = {}, {}, {}, {}                   # K: the 10-K's own document (selected data to FY2017); P: the document with the statements and discussion
for y, sid, acc, doc, sup in (
        (2017, "CV81", "0001558370-18-000707", "EX-13__*.rows.txt", "history vintage FY2017 (2013-2017); the 'why'; its competition risk factor; the quarterly closing prices of 2017"),
        (2018, "CV86", "0000064803-19-000013", "EX-13.1__*.rows.txt", "history vintage FY2018 (2014-2018, interest income moved into revenues, a loss for 2018); the 'why'; its competition risk factor"),
        (2019, "CV93", "0000064803-20-000007", "10-K__*.rows.txt", "history vintage FY2019 (2015-2019); the 'why'; its section on retail competition"),
        (2020, "CV99", "0000064803-21-000011", "10-K__*.rows.txt", "history vintage FY2020 (2018-2020); the 'why'; its section on retail competition")):
    src(sid, acc, f"{NAME} FY{y} 10-K" + (", with Exhibit 13 (annual report)" if y <= 2018 else ""), sup)
    K[y], P[y], KD[y] = (sid, path(acc, "10-K__*.rows.txt")), path(acc, doc), f"FY{y} 10-K"
    n = 5 if y <= 2019 else 3                    # the FY2020 10-K has no five-year table: its statement of operations gives three years
    p5 = K[2017][1] if y == 2017 else P[y]
    ys = [str(y - k) for k in range(n)]
    v5 = lambda lab, *anchors: dict(zip(ys, after(p5, lab, n, anchors)))  # noqa: E731
    top = r"^Statement of operations data:" if n == 5 else STM[y]
    SEL[y] = {"rev": v5(r"(Net|Total) revenues( \(\d\))?", top), "op": v5(r"Operating (profit|income)( \(\d\))?", top),
              "eps": v5(r"Income (\(loss\) )?from continuing operations attributable to CVS Health", top, r"^Diluted earnings( \(loss\))? per (common )?share:")}
# the first year's diluted shares: the latest 10-K that reports the year (its three-year statement of operations)
FIRST = {}
for sid, acc, y in (("CV33", "0001193125-11-040351", 2008), ("CV34", "0001104659-12-010850", 2009), ("CV35", "0001104659-13-011354", 2010), ("CV55", "0000064803-14-000008", 2011)):
    assert OLD["sources"][sid]["url"].endswith(acc + ".txt")
    FIRST[y] = (row(path(acc, "EX-13__*.rows.txt"), r"Weighted average (common )?shares, diluted", 3)[2], sid)
SAME = r"Same store sales increase( \(decrease\))?:?( \(\d+\):?)?$"
MED = "(e.g., Amazon)"
OUT18 = ("a loss of $0.57 a share after $6,149 million of goodwill impairments; the company's figure without them, adjusted EPS, also adds back amortization, so no "
         "figure excludes only the one-offs")
quote(P[2017], "recorded a provisional noncash income tax benefit of approximately $1.5 billion for year ended December 31, 2017")


def norm(y):
    """what each year of the vintage's window holds, in words public by its 10-K"""
    x = [(2009, "2009 and 2010 with previously unrecognized tax benefits of $0.12 and $0.03 a share"), (2010, "2010 with a previously unrecognized tax benefit of $0.03 a share"),
         (2012, "2012 with a loss of $0.17 a share on early extinguishment of debt"), (2013, "2013 with a gain of $0.04 from a legal settlement"),
         (2014, "2014 with a loss of $0.27 on early extinguishment of debt"), (2015, "2015 with $272 million of acquisition-related costs and a $90 million legal charge before tax"),
         (2016, "2016 with a $643 million loss on early extinguishment of debt and $281 million of integration costs in the retail segment before tax"),
         (2017, "2017 with a provisional income tax benefit of approximately $1.5 billion from the tax law of December 2017"),
         (2019, "2019 with $231 million of store rationalization charges, a $205 million loss on the sale of a subsidiary and a $79 million loss on early extinguishment of debt before tax"),
         (2020, "2020 with a $1,440 million loss on early extinguishment of debt, a $269 million gain on the sale of a subsidiary and $307 million of an old health insurance receivable before tax")]
    lo = y - 9
    keep = [s for yy, s in x if lo <= yy <= y and not (yy == 2010 and lo <= 2009)]
    t = "diluted EPS from continuing operations as reported, each year from the latest 10-K that reports it, one-offs in: " + ", ".join(keep)
    t += "; the company's own figures without them also add back amortization; "
    return t + ("no year to 2017 is excluded" if y == 2017 else f"2018 is excluded: {OUT18}")


DIVS = [(d["published"], d["quarterly"], d["note"].split(" a quarter ")[1].split(" (")[0]) for d in F["dividends"][-1:]]    # December 2016


def seg_rows(p, total_rev, nth=0, months=None):
    """the segment table's revenue rows: this year (or quarter) and the one before, as {segment: figure}; the columns by the table's header,
    checked by the total and by the sum"""
    lines = [r1(x) for x in text(p)[2]]
    out = []
    for t in total_rev:
        hits = [(i, x) for i, x in enumerate(lines) if re.match(r"((Net|Total) r|R)evenues( \(\d\))*( \| |\(\d\) \| )", x) and len(x.split("|")) in (6, 7)
                and all(isnum(c) for c in x.split("|")[1:]) and num(x.split("|")[-1]) == t and abs(sum(num(c) for c in x.split("|")[1:-1]) - t) < 1.5]
        i, x = hits[nth]
        v = [num(c) for c in x.split("|")[1:]]
        j = next(j for j in range(i, 0, -1) if re.search(r"Retail ?/ ?(LTC)?", lines[j]) and "|" in lines[j] and re.search(r"Pharmacy|Services", lines[j]))
        h = lines[j]
        if len(v) == 5:                          # pharmacy services, retail, corporate, eliminations
            names = ["ps", "retail", "corp", "elim"]
            assert "Health" not in h, h
        elif re.match(r"In millions \| Health ?Care", h):
            names = ["hcb", "ps", "retail", "corp", "elim"]
        else:
            names = ["ps", "retail", "hcb", "corp", "elim"]
            assert re.search(r"Pharmacy.*Retail.*Health", h), h
        CHECK.setdefault(p, []).append(x)
        out.append(dict(zip(names, v)))
    return out


def comps(p, n):
    """same-store sales: the total row under its header, the cells joined ('(2.6 | )%' is one figure)"""
    lines = [r1(x) for x in text(p)[2]]
    i = next(i for i, x in enumerate(lines) if re.match(SAME, x))
    x = lines[i + 1]
    assert re.match(r"Total( sales)? \|", x), x
    v = [float(c.strip("()%")) * (-1 if c.startswith("(") else 1) for c in (z.strip() for z in re.sub(r"\s*\|\s*\)", ")", x).split("|")[1:])]
    assert len(v) == n, (p, x)
    CHECK.setdefault(p, []).append(x)
    LAST_ROW.append("Same store sales: " + x)
    return v


comp3 = lambda v: round(v / 1000, 4)  # noqa: E731


def vint(y, desc, compete, stores, capital, repo, line, seasonal, tail):
    """one 10-K's vintage: the ten fiscal years, each from the latest 10-K that reports it (the 2014-2017 encoding; fiscal 2018 excluded)"""
    (sid, k), p = K[y], P[y]
    prev = F["history_vintages"][-1]
    fl, k10, ys, y0, tot = f"FY{y % 100:02d}", KD[y], str(y), str(y - 1), y >= 2018
    noun = "total revenues" if tot else "net revenues"
    t = SEL[y]
    keys = ("eps_gaap", "eps_normalized", "eps_sources", "revenue_usd_b", "revenue_sources")
    o = {x: {} for x in (*keys, "eps_published", "diluted_shares_m", "shares_sources", "shares_published")}
    out = {}
    for yy in map(str, range(y - 9, y + 1)):
        if yy in t["rev"]:
            o["revenue_usd_b"][yy], o["revenue_sources"][yy], o["eps_gaap"][yy] = round(t["rev"][yy] / 1000, 4), sid, t["eps"][yy]
            if t["eps"][yy] > 0:
                o["eps_normalized"][yy], o["eps_sources"][yy] = t["eps"][yy], sid
        else:
            for x in keys:
                if yy in prev[x]:
                    o[x][yy] = prev[x][yy]
        if yy not in o["eps_normalized"]:
            assert yy == "2018" and o["eps_gaap"][yy] == -0.57
            out[yy] = OUT18
    if out:
        o["eps_excluded"] = out
    sh, s0 = FIRST[y - 9]
    dil = first(p, r"Weighted average (diluted )?shares outstanding", after=r"^Diluted earnings( \(loss\))? per share:")[0]
    o["diluted_shares_m"], o["shares_sources"] = {str(y - 9): sh, ys: dil}, {str(y - 9): s0, ys: sid}
    o["shares_published"][str(y - 9)] = OLD["sources"][s0]["published"]
    f3 = lambda lab: first(p, lab, after=STM[y])[:3]  # noqa: E731
    rv, op, ebt, tax = (f3(lab)[0] for lab in (r"(Net|Total) revenues", r"Operating (profit|income)", "Income before income tax provision", "Income tax provision"))
    gp = rv - f3("Cost of products sold")[0] - f3("Benefit costs")[0] if tot else f3("Gross profit")[0]
    ni = f3("Interest expense" if tot else "Interest expense, net")[0]
    other = f3(r"Other (expense|income)( \((income|expense)\))?")
    loss = f3("Loss on early extinguishment of debt")[0]
    assert rv == t["rev"][ys] and op == t["op"][ys] and abs(op - ni - loss - other[0] - ebt) < 1.5, (y, op, ni, loss, other, ebt)
    cf, cx = first(p, "Net cash provided by operating activities")[0], -first(p, "Purchases of property and equipment")[0]
    ca = first(p, "Cash and cash equivalents")[0]
    quote(k, stores[1])
    quote(k, seasonal)
    quote(p, repo)
    a, b = seg_rows(p, (t["rev"][ys], t["rev"][y0]))
    used = {*o["eps_sources"].values(), *o["revenue_sources"].values(), *o["shares_sources"].values()} - {sid}
    div = [d for d in DIVS if d[0] <= SOURCES[sid]["published"]][-1]
    groups = [["Retail/LTC", comp3(a["retail"]), pct1(b["retail"], a["retail"])], ["Pharmacy services", comp3(a["ps"]), pct1(b["ps"], a["ps"])]]
    if "hcb" in a:
        groups.append(["Health care benefits", comp3(a["hcb"]), pct1(b["hcb"], a["hcb"]) if b.get("hcb") else None])
    F["history_vintages"].append({
        "published": SOURCES[sid]["published"], "sources": [sid] + sorted(used, key=lambda s: -int(s[2:])), "company": NAME, "exchange": "NYSE", "fy_label": fl,
        "why": "CVS: " + "; ".join(f"'{quote(k, s)}'" for s in (desc, compete)) + f" (the {k10}'s own words): drugstores, a pharmacy benefit manager and long-term care pharmacies{tail}; "
               f"most retail revenues, by its own account, '{seasonal}'; the pressure is on reimbursement", "why_theme_tail": True,
        "fiscal_year_ends": {"1999": "2000-01-01", ys: f"{y}-12-31"}, **o, "normalization": norm(y), "pe_window_start": None, "margin_signal_name": "Operating margin change",
        "prev_fy_op_margin": round(op / rv * 100, 2), "prev_fy_op_margin_note": f"{fl} operating {'income' if tot else 'profit'} ${op:,.0f}M / {noun} ${rv:,.0f}M ({k10})"
        + (", after $6,149M of goodwill impairments" if y == 2018 else ""),
        "prev_fy_gross_margin": round(gp / rv * 100, 2), "prev_fy_sales_growth": pct1(t["rev"][y0], rv), "prev_fy_comps": comps(p, 3)[0], "prev_fy_stores": stores[0],
        "tax_rate": round(tax / ebt, 4), "tax_note": f"{fl} effective rate: provision ${tax:,.0f}M / pre-tax income ${ebt:,.0f}M ({k10})"
        + ("; the goodwill impairments cut the income and hardly the tax, so the display-only EPS check means little" if y == 2018 else ""),
        "net_interest_b": comp3(ni), "net_interest_note": f"{fl} interest expense{'' if tot else ', net'} ({k10})", "fcf_b": round((cf - cx) / 1000, 3), "fcf_label": fl,
        "fcf_note": f"net cash provided by operating activities ${cf:,.0f}M less purchases of property and equipment ${cx:,.0f}M, before sale-leaseback proceeds",
        "cash_b": round(ca / 1000, 3), "cash_return_text": capital, "capital_quote": repo, "business_line": line, "groups": groups,
        "groups_basis": f"{fl} segment {'total' if tot else 'net'} revenues before intersegment eliminations ({k10})",
        "dividend_annual": round(div[1] * 4, 4), "dividend_note": f"${div[1] * 4:g} a year: ${div[1]:g} a quarter {div[2]} ({k10})"})


def first(p, label, after=None, nth=0):
    """the figures of the row (this period, the year-ago one first; percent changes dropped); the row goes to the checklist"""
    lines = text(p)[2]
    i0 = next(i for i, x in enumerate(lines) if re.search(after, x.strip())) + 1 if after else 0
    x = [r1(z) for z in lines[i0:] if "|" in z and re.fullmatch(label, z.split("|")[0].strip())][nth]
    CHECK.setdefault(p, []).append(x)
    LAST_ROW.append(x)
    return [num(c) for c in x.split("|")[1:] if isnum(c)]


INNO, NATION = "is a pharmacy innovation company helping people on their path to better health", "is the nation’s premier health innovation company helping people on their path to better health"
vint(2017, INNO, "The retail drugstore business is highly competitive.", ("9,803 retail locations, including pharmacies in Target stores", "the Retail/LTC Segment included 9,803 retail locations"),
     "$4.4 billion of shares repurchased in 2017, suspended in its fourth quarter for the pending purchase of Aetna", "During the year ended December 31, 2017, the Company repurchased an aggregate of 55.4 million shares of common stock for approximately "
     "$4.4 billion", "CVS Pharmacy drugstores, the CVS Caremark pharmacy benefit management business and long-term care pharmacies", "are generally not seasonal in nature", "")
INS = ", and since November 28, 2018 the health insurer Aetna"
LINE = "CVS Pharmacy drugstores, the CVS Caremark pharmacy benefit management business, long-term care pharmacies and the health insurer Aetna"
vint(2018, NATION, "The retail drugstore business is highly competitive.", ("more than 9,900 retail locations", "the Retail/LTC segment operated more than 9,900 retail locations"), "no shares repurchased in 2018",
     "During the year ended December 31, 2018, the Company did not repurchase any shares of common stock", LINE, "generally are not seasonal in nature", INS)

# the recast of the FY2018 10-K for the segments of 2019 (8-K of August 8, 2019): SilverScript moves to Health Care Benefits; nothing consolidated moves
RC = "0000064803-19-000042"
src("CV90", RC, f"{NAME} 8-K of August 8, 2019 recasting the FY2018 10-K for its new segments", "the FY2018 segment revenues after the realignment")
rp = path(RC, "EX-99.2__*.rows.txt")
quote(path(RC, "8-K__*.rows.txt"), "SilverScript® Medicare Part D prescription drug plan moved from the Pharmacy Services segment to the Health Care Benefits segment")
quote(path(RC, "8-K__*.rows.txt"), "does not reflect any event or development occurring after February 28, 2019")
v = copy.deepcopy(F["history_vintages"][-1])
ra, rb = seg_rows(rp, (194579.0, 184786.0))
v.update(published=SOURCES["CV90"]["published"], base_published=v["published"], sources=["CV90"] + v["sources"],
         groups=[["Retail/LTC", comp3(ra["retail"]), pct1(rb["retail"], ra["retail"])], ["Pharmacy services", comp3(ra["ps"]), pct1(rb["ps"], ra["ps"])],
                 ["Health care benefits", comp3(ra["hcb"]), pct1(rb["hcb"], ra["hcb"])]],
         groups_basis="FY18 segment total revenues before intersegment eliminations (8-K of August 8, 2019, the segments of 2019)")
F["history_vintages"].append(v)

vint(2019, NATION, "The retail pharmacy business is highly competitive.", ("approximately 9,900 retail locations", "the Retail/LTC segment operated approximately 9,900 retail locations"), "no shares repurchased in 2019",
     "During the years ended December 31, 2019 and 2018, the Company did not repurchase any shares of common stock", LINE, "generally are not seasonal in nature", INS)
vint(2020, "is a diversified health services company united around a common purpose of helping people on their path to better health", "The retail pharmacy business is highly competitive.",
     ("more than 9,900 retail locations", "the Retail/LTC segment operated more than 9,900 retail locations"), "no shares repurchased in 2020",
     "During the years ended December 31, 2020, 2019 and 2018, the Company did not repurchase any shares of common stock", LINE, "generally are not seasonal in nature", INS)

# ── the insurer's purchase: a notice from its closing 8-K until the next vintage speaks for it ──
CLOSE = "0001193125-18-336591"
src("CV105", CLOSE, f"{NAME} 8-K of November 28, 2018 on the completion of the Aetna acquisition", "the closing of the purchase")
F["notices"].append({"published": SOURCES["CV105"]["published"], "source": "CV105", "text": "on November 28, 2018 the company 'completed its acquisition of Aetna Inc.', a health insurer (8-K of that day)", "line_tail": " and, since November 28, 2018, "
                     "the health insurer Aetna", "quote": quote(path(CLOSE, "8-K__*.rows.txt"), "completed its acquisition of Aetna Inc.")})

# ── ECOMMERCE: each 10-K's words on online rivals; the risk factor to the FY2018 10-K, the section on retail competition after it ──
RF = ("As a pharmacy retail business, we compete with other drugstore chains, supermarkets, {} and other discount retailers, independent pharmacies, membership clubs, convenience stores and mass merchants, some "
      "of which are aggressively expanding into markets we serve.")
RS = "'{} and other discount retailers', some rivals 'aggressively expanding into markets we serve'"
CS = ("In the areas it serves, the Company competes with other drugstore chains (e.g., Walgreens and Rite Aid), supermarkets, discount retailers (e.g., {}), independent pharmacies, restrictive pharmacy networks, "
      "membership clubs, internet companies{}, and retail health clinics (including urgent care centers), as well as mail order dispensing pharmacies.")
for y, q, short, where in ((2017, RF.format("on-line"), RS.format("on-line"), None), (2018, RF.format("online"), RS.format("online"), None),
                           (2019, CS.format("Wal-Mart", ""), "'internet companies' among the competitors", "section on retail competition"),
                           (2020, CS.format("Walmart", " (e.g., Amazon)"), "'internet companies (e.g., Amazon)' among the competitors", "section on retail competition")):
    sid, p = K[y]
    quote(p, "online retail pharmacy websites")
    F["events"].append({"id": sid, "published": SOURCES[sid]["published"], "theme": "ECOMMERCE", "kind": "ecommerce_company_acknowledged", "doc": KD[y], "risk_quote": quote(p, q),
                        "risk_short": short, "offering": "the retail and long-term care segment runs its own 'online retail pharmacy websites'" + (", CVS.com among them" if y == 2017 else ""),
                        "offering_short": "CVS.com beside the stores" if y == 2017 else "online pharmacy beside the stores", **({"where": where} if where else {})})
quote(K[2017][1], "our online retail pharmacy websites, CVS.com")

# ── the quarterly prints ──────────────────────────────────────────────────────────────────────────────────────────────────────
NEXT = {1: "Q2 FY{f} print (around the start of August)", 2: "Q3 FY{f} print (around the start of November)", 3: "Q4 FY{f} print (February)", 4: "Q1 FY{g} print (around the start of May)"}
MON = "January February March April May June July August September October November December".split()
OPS = r"^(Unaudited )?(Condensed )?Consolidated Statements? of (Operations|Income)"
REL = {p["quarter"]: (p["raw"]["inv_m"], p["source"]) for p in F["prints"]}
SPAN = {1: "in the quarter", 2: "in the first half", 3: "in the first nine months"}


def prt(sid, acc, q, fy, growth=None, eps=None, fynote="", stores=None, more="", excluded=None, mbr=None):
    p = path(acc, E99)
    f2, end = f"{fy % 100:02d}", f"{fy}-{('03-31', '06-30', '09-30', '12-31')[q - 1]}"
    quarter, tot = f"Q{q} FY{f2}", (fy, q) >= (2018, 4)
    if sid not in SOURCES:
        new(sid, acc, f"{NAME} {quarter} results (8-K exhibit 99.1)", f"{quarter}: {'total revenues, cost of products sold, benefit costs, operating income' if tot else 'net revenues, gross profit, operating profit'}, "
            "same-store sales, inventories, diluted EPS from continuing operations" + (", the full year" if q == 4 else "") + more)
    day, when = SOURCES[sid]["published"], SOURCES[sid]["filed"]
    assert "before the open" in when, sid
    k0, n = len(LAST_ROW), 2 if q == 1 else 4
    st = lambda lab: first(p, lab, after=OPS)  # noqa: E731
    rv = st(r"(Net|Total) revenues")
    if tot:                                      # no gross profit in the statement: total revenues less cost of products sold and benefit costs
        cg, bc = st("Cost of products sold"), st("Benefit costs")
        gp = [r - c - b for r, c, b in zip(rv, cg, bc)]
    else:
        cg, gp = st("Cost of revenues"), st("Gross profit")
        assert all(abs(rv[i] - cg[i] - gp[i]) < 1.5 for i in (0, 1)), quarter
    op = st(r"Operating (profit|income)( \(loss\))?")
    assert len(rv) == len(op) == len(gp) == n, (quarter, rv, op)
    if any(re.match(r"Diluted earnings( \(loss\))? per share:$", r1(x)) for x in text(p)[2]):
        dil = r"^Diluted earnings( \(loss\))? per share:"
        e = first(p, r"Income (\(loss\) )?from continuing operations attributable to CVS Health", after=dil)
        sh = first(p, r"Weighted average (diluted )?shares outstanding", after=dil)
    else:                                        # one line of net income per share
        dil = r"^Net income per share attributable to CVS Health:$"
        e, sh = first(p, "Diluted", after=dil), first(p, "Diluted", after=r"^Weighted average shares outstanding:")
    dv = first(p, "Dividends declared per share", after=dil)
    iv, ca = first(p, "Inventories"), first(p, "Cash and cash equivalents")
    ip0, isrc = (iv[1], sid) if q == 4 else REL[f"Q{q} FY{(fy - 1) % 100:02d}"]
    REL[quarter] = (iv[0], sid)
    cs = comps(p, n)
    a, b = seg_rows(p, (rv[0], rv[1]))
    raw = {"rev_m": rv[0], "rev_prior_m": rv[1], "gp_m": gp[0], "gp_prior_m": gp[1], "op_m": op[0], "op_prior_m": op[1], "inv_m": iv[0], "inv_prior_m": ip0, "diluted_shares_m": sh[0]}
    gr = pct1(rv[1], rv[0])
    m, m0, o, o0 = (100 * x / y for x, y in ((gp[0], rv[0]), (gp[1], rv[1]), (op[0], rv[0]), (op[1], rv[1])))
    ip = pct1(ip0, iv[0])
    bbr = [z for z in text(p)[2] if re.match(r"Repurchases? of common stock\s*\|", z.strip())]
    bb = -first(p, r"Repurchases? of common stock")[0] if bbr else 0.0
    assert bool(bb) == (quarter == "Q4 FY17"), (quarter, bb)
    segs = [["retail and long-term care", round(a["retail"] / 1000, 3), pct1(b["retail"], a["retail"])], ["pharmacy services", round(a["ps"] / 1000, 3), pct1(b["ps"], a["ps"])]]
    if a.get("hcb"):
        segs.append(["health care benefits", round(a["hcb"] / 1000, 3), pct1(b["hcb"], a["hcb"]) if b.get("hcb") else None])
    d = {"quarter": quarter, "fy": fy, "q": q, "published": day, "source": sid, "inv_prior_source": isrc, "release": f"{MON[int(day[5:7]) - 1]} {int(day[8:])}", "release_time": when,
         "period_end": end, "raw": raw, "sales_b": round(rv[0] / 1000, 3), "sales_pct": gr, "gross_margin": round(m, 2), "gross_margin_bp": round((m - m0) * 100, 1) + 0.0,
         "op_margin": round(o, 2), "op_margin_bp": round((o - o0) * 100, 1) + 0.0, "inventory_pct": ip, "inventory_gap_pp": round(ip - gr, 1) + 0.0, "comps_pct": cs[0],
         "segments": segs, "eps_q": e[0], "eps_q_prior": e[1], "dividend_q": dv[0], "diluted_shares_m": sh[0], "cash_b": round(ca[0] / 1000, 3),
         "cash_return_text": f"${bb / 1000:.1f} billion of shares repurchased in {fy}" if bb else f"no shares repurchased {SPAN.get(q, f'in {fy}')}",
         "next_print": NEXT[q].format(f=f2, g=f"{(fy + 1) % 100:02d}"), "rows": LAST_ROW[k0:], "quotes": []}
    if tot:
        d["revenue_line"] = "total revenues"
    if mbr:                                      # the insurer's medical benefit ratio (benefit costs to premiums): shown, not a signal
        r = [c.strip() for c in next(r1(x) for x in text(p)[2] if re.match(r"Medical benefit ratio", x.strip())).split("|")[1:]]
        assert r[0] == f"{mbr[0]:.1f}%" and r[1] == (f"{mbr[1]:.1f}%" if mbr[1] else "NM"), (quarter, r)
        d["mbr"] = f"medical benefit ratio {mbr[0]:.1f}%" + (f" vs {mbr[1]:.1f}%" if mbr[1] else "")
    for k, x in (("growth_note", growth), ("eps_note", eps)):
        if x:
            d[k] = x[0]
            d["quotes"].append(quote(p, x[1]))
    if q == 4:
        ebt, tax = st("Income before income tax provision"), first(p, r"Income tax provision( \(benefit\))?", after=OPS)
        ni = st("Interest expense" if tot else "Interest expense, net")
        cf, cx = first(p, "Net cash provided by operating activities")[0], -first(p, "Purchases of property and equipment")[0]
        if stores[1]:
            d["quotes"].append(quote(p, stores[1]))
        fl, noun, onoun = f"FY{f2}", "total revenues" if tot else "net revenues", "income" if tot else "profit"
        d["fy_actual"] = {"fy": fy, "fy_label": fl, "eps_normalized": None if excluded else e[2], "revenue_usd_b": round(rv[2] / 1000, 4), "diluted_shares_m": sh[2],
                          "normalization_note": f"FY18 excluded: {excluded}" if excluded else f"{fl} diluted EPS from continuing operations ${e[2]:.2f} from the {quarter} release{fynote}",
                          "op_margin": round(op[2] / rv[2] * 100, 2), "op_margin_note": f"{fl} operating {onoun} ${op[2]:,.0f}M / {noun} ${rv[2]:,.0f}M ({quarter} release)",
                          "gross_margin": round(gp[2] / rv[2] * 100, 2), "sales_growth": pct1(rv[3], rv[2]), "comps_pct": cs[2], "stores": stores[0], "tax_rate": round(tax[2] / ebt[2], 4),
                          "tax_note": f"{fl} effective rate: provision ${tax[2]:,.0f}M / pre-tax ${ebt[2]:,.0f}M", "net_interest_b": round(ni[2] / 1000, 4),
                          "fcf_b": round((cf - cx) / 1000, 3), "fcf_note": f"net cash provided by operating activities ${cf:,.0f}M less purchases of property and equipment ${cx:,.0f}M, before "
                                                                           "sale-leaseback proceeds"}
        if excluded:
            assert e[2] < 0
            d["fy_actual"]["excluded_note"] = excluded
    F["prints"].append(d)


G = ", the fiscal-year EPS guide"
AET = "the insurer Aetna in from November 28, 2018"
AQ = "acquired on November 28, 2018"
new("CV79", "0001193125-18-002185", f"{NAME} outlook release of January 4, 2018 (8-K exhibit 99.1)", "the fiscal 2018 revenue growth guide")
quote(path(ACC["CV79"], E99), "the company suspended share repurchases during the fourth quarter of 2017 due to its pending acquisition of Aetna Inc.")
prt("CV80", "0000064803-18-000012", 4, 2017, eps=("with a $1.5 billion income tax benefit from tax reform", "excluding $1.5 billion income tax benefit resulting from tax reform"),
    fynote=", with a $1.5 billion income tax benefit from tax reform", stores=("9,803 retail locations, including pharmacies in Target stores", "the Company operated 9,803 retail locations, including pharmacies in Target Corporation"))
prt("CV82", "0000064803-18-000016", 1, 2018, eps=("with the interest on the debt raised for the pending purchase of Aetna", "primarily due to the net interest expense on the financing associated with the proposed acquisition of Aetna Inc."), more=G)
prt("CV83", "0000064803-18-000023", 2, 2018, eps=("a loss after a $3.9 billion goodwill impairment in the long-term care business, $3.85 a share", "$3.9 billion, or $(3.85) per share, goodwill impairment charge related to the "
    "Long-term Care (“LTC”) business"), more=G)
prt("CV84", "0000064803-18-000026", 3, 2018, eps=("at an effective tax rate of 26.8% against 37.7%", "Our effective income tax rate was 26.8% for the three months ended September 30, 2018, compared to 37.7% for the three months ended "
    "September 30, 2017."), more=G)
prt("CV85", "0000064803-19-000006", 4, 2018, growth=(AET, "On November 28, 2018, CVS Health completed the acquisition of Aetna"), eps=("a loss after $2.2 billion of goodwill impairments in the long-term care business",
    "the goodwill impairments relate to the LTC reporting unit within the Retail/LTC segment"), stores=("more than 9,900 retail locations", "The Company has more than 9,900 retail locations"), more=G, excluded=OUT18)
prt("CV87", "0000064803-19-000018", 1, 2019, growth=(AET, AQ), eps=("with a $135 million store rationalization charge before tax", "a $135 million store rationalization charge recorded during the first quarter of 2019"), more=G, mbr=(84.0, None))
new("CV88", "0000064803-19-000024", f"{NAME} investor day release of June 4, 2019 (8-K exhibit 99.1)", "the fiscal 2019 revenue and EPS guides")
prt("CV89", "0000064803-19-000036", 2, 2019, growth=(AET, AQ), eps=("against a year-ago loss after a $3.9 billion goodwill impairment", "goodwill impairment"), more=G, mbr=(84.0, None))
prt("CV91", "0000064803-19-000047", 3, 2019, growth=(AET, AQ), eps=("with a $205 million loss on the sale of a Brazilian subsidiary, a $96 million store rationalization charge and a $79 million loss on early extinguishment of debt before tax",
    "the loss on early extinguishment of debt of $79 million"), more=G, mbr=(83.3, None))
quote(path(ACC["CV91"], E99), "the $205 million pre-tax loss on the sale of Onofre and the $96 million store rationalization charge")
prt("CV92", "0000064803-20-000004", 4, 2019, growth=(AET, AQ), eps=("against a year-ago loss after $2.2 billion of goodwill impairments", "goodwill impairment"),
    fynote=", with $231 million of store rationalization charges and a $205 million loss on the sale of a subsidiary before tax", stores=("more than 9,900 retail locations at the end of 2018 (the latest count published)", None), more=G, mbr=(85.7, None))
quote(path(ACC["CV92"], E99), "the $231 million of store rationalization charges and the $205 million pre-tax loss on the sale of")
prt("CV94", "0000064803-20-000014", 1, 2020, growth=("the pandemic brought early refills and more 90-day prescriptions", "resulted in greater use of 90-day prescriptions and early refills of maintenance medications"),
    eps=("against a year-ago quarter with a $135 million store rationalization charge before tax", "the absence of the $135 million store rationalization charge recorded in the three months ended March 31, 2019"), more=G, mbr=(82.4, 84.0))
prt("CV95", "0000064803-20-000029", 2, 2020, growth=("the pandemic cut new prescriptions and front store sales", "adversely affected revenues in the Retail/LTC and Pharmacy Services segments primarily as a result of reduced new therapy prescriptions"),
    eps=("with lower benefit costs as members put off care in the pandemic", "resulted in reduced benefit costs due to the deferral of elective procedures and other discretionary utilization in the Health Care Benefits segment"), more=G, mbr=(70.3, 84.0))
new("CV96", "0000064803-20-000033", f"{NAME} 8-K of September 15, 2020 on its guidance", "the fiscal 2020 EPS guide after a loss on early extinguishment of debt")
prt("CV97", "0000064803-20-000040", 3, 2020, eps=("with a $766 million loss on early extinguishment of debt and a $271 million gain on the sale of a business before tax", "an increase in the loss on early extinguishment of debt to $766 million in the "
    "three months ended September 30, 2020"), more=G, mbr=(84.0, 83.3))
quote(path(ACC["CV97"], E99), "a $271 million pre-tax gain on the sale of the Company’s Coventry Health Care Workers’ Compensation business")
prt("CV98", "0000064803-21-000010", 4, 2020, eps=("with a $674 million loss on early extinguishment of debt before tax", "a loss on early extinguishment of debt of $674 million in the three months ended December 31, 2020"),
    fynote=", with a $1,440 million loss on early extinguishment of debt before tax", stores=("approximately 9,900 retail locations at the end of 2019 (the latest count published)", None), more=G, mbr=(86.7, 85.7))
prt("CV100", "0000064803-21-000016", 1, 2021, eps=None, more=G, mbr=(83.2, 82.4))
prt("CV101", "0000064803-21-000027", 2, 2021, growth=("against a quarter that the pandemic had cut", "driven by growth across all segments"), eps=("against a year-ago quarter with unusually low use of care in the pandemic", "following a significant decrease "
    "in utilization during the three months ended June 30, 2020 due to the COVID-19 pandemic"), more=G, mbr=(84.1, 70.3))
prt("CV102", "0000064803-21-000033", 3, 2021, eps=("with a $431 million goodwill impairment in the long-term care business before tax; the year-ago quarter had a $766 million loss on early extinguishment of debt",
    "a $431 million goodwill impairment charge associated with the long-term care (“LTC”) business"), more=G, mbr=(85.8, 84.0))
new("CV103", "0000947871-21-001217", f"{NAME} release of November 18, 2021 on store closures (8-K exhibit 99.1)", "the fiscal 2021 EPS guide with the store impairments")
new("CV104", "0000064803-21-000036", f"{NAME} investor day release of December 9, 2021 (8-K exhibit 99.1)", "the fiscal 2021 and 2022 EPS and revenue guides; the dividend from 2022")

# ── dividends ──
F["dividends"].append({"published": SOURCES["CV104"]["published"], "source": "CV104", "quarterly": 0.55, "note": "$2.2 a year: $0.55 a quarter from the first quarter of 2022 (investor day release of December 9, 2021)",
                       "quote": quote(path(ACC["CV104"], E99), "the company will increase its yearly dividend by 10%, from $2.00 to $2.20, effective with the next dividend distribution on February 1, 2022")})

# ── guides: the fiscal-year GAAP range of diluted EPS from continuing operations; 'adjusted EPS' adds back amortization and is not used ──
GUIDES = []


def guide(sid, fy, doc, quotes, lohi=None, note=None, words=None, **kw):
    p = path(ACC[sid], kw.pop("file", E99))
    d = {"fy": fy, "published": SOURCES[sid]["published"], "source": sid, "doc": doc, "quotes": [quote(p, s) for s in quotes]}
    if lohi:
        assert all(f"{x:.2f}" in " ".join(quotes) for x in lohi), sid
        d.update(eps_guide=list(lohi), eps_guide_note="GAAP, continuing operations" + (f"; {note}" if note else ""))
    if words:
        d["fy_words"] = words
    d.update(kw)
    GUIDES.append(d)


guide("CV79", 2018, "release of January 4, 2018", ["the company expects to deliver consolidated net revenue growth of 0.75% to 2.5%", "for guidance purposes only, the acquisition is assumed to close after year-end 2018"],
      rev_guide=[0.75, 2.5], rev_guide_note="consolidated net revenues, without the pending purchase of Aetna")
guide("CV82", 2018, "Q1 FY18 release", ["The Company also expects to deliver GAAP diluted EPS of $5.11 to $5.32 and Adjusted EPS of $6.87 to $7.08 for the full year 2018."], (5.11, 5.32))
guide("CV83", 2018, "Q2 FY18 release", ["The Company also revised full year GAAP diluted EPS from continuing operations to $1.40 to $1.50, including the goodwill impairment charge, from $5.11 to $5.32."], (1.40, 1.50),
      "with the $3.9 billion goodwill impairment")
guide("CV84", 2018, "Q3 FY18 release", ["The Company continues to expect to deliver GAAP diluted EPS of $1.40 to $1.50 and Adjusted EPS of $6.98 to $7.08."], (1.40, 1.50), "with the $3.9 billion goodwill impairment, confirmed")
guide("CV85", 2019, "Q4 FY18 release", ["GAAP diluted EPS from continuing operations is projected to be in the range of $4.88 to $5.08"], (4.88, 5.08))
guide("CV87", 2019, "Q1 FY19 release", ["The Company also narrowed the GAAP diluted EPS guidance range to $4.90 to $5.05 from $4.88 to $5.08"], (4.90, 5.05))
guide("CV88", 2019, "release of June 4, 2019", ["Reaffirming 2019 Full Year Guidance; Consolidated Revenues $251.2 to $254.4 Billion", "GAAP diluted EPS: $4.90 to $5.05"], (4.90, 5.05), "reaffirmed",
      rev_guide_usd_b=[251.2, 254.4], rev_guide_note="consolidated revenues")
guide("CV89", 2019, "Q2 FY19 release", ["raised and narrowed the GAAP diluted EPS from continuing operations guidance range to $4.93 to $5.04 from $4.90 to $5.05"], (4.93, 5.04))
guide("CV91", 2019, "Q3 FY19 release", ["GAAP diluted EPS from continuing operations guidance range to $4.90 to $4.98 from $4.93 to $5.04"], (4.90, 4.98))
guide("CV92", 2020, "Q4 FY19 release", ["Full year 2020 GAAP diluted EPS from continuing operations is projected to be in the range of $5.47 to $5.60"], (5.47, 5.60))
guide("CV94", 2020, "Q1 FY20 release", ["GAAP diluted EPS guidance range of $5.47 to $5.60 and Adjusted EPS (2) guidance range of $7.04 to $7.17 remain unchanged"], (5.47, 5.60), "unchanged")
guide("CV95", 2020, "Q2 FY20 release", ["the Company raised its full year 2020 GAAP diluted EPS guidance range to $5.59 to $5.72 from $5.47 to $5.60"], (5.59, 5.72))
guide("CV96", 2020, "8-K of September 15, 2020", ["guidance range to $5.16 to $5.29 from $5.59 to $5.72, reflecting the estimated loss on early extinguishment of debt"], (5.16, 5.29), "with the loss on early extinguishment of debt",
      file="8-K__*.rows.txt")
guide("CV97", 2020, "Q3 FY20 release", ["The Company raised its full year 2020 GAAP diluted EPS guidance range to $5.60 to $5.70 from $5.16 to $5.29"], (5.60, 5.70))
guide("CV98", 2021, "Q4 FY20 release", ["The Company’s full year 2021 GAAP diluted EPS from continuing operations is projected to be in the range of $6.06 to $6.22"], (6.06, 6.22))
guide("CV100", 2021, "Q1 FY21 release", ["The Company raised its full year 2021 GAAP diluted EPS guidance range to $6.24 to $6.36 from $6.06 to $6.22"], (6.24, 6.36))
guide("CV101", 2021, "Q2 FY21 release", ["The Company raised its full year 2021 GAAP diluted EPS guidance range to $6.35 to $6.45 from $6.24 to $6.36"], (6.35, 6.45))
guide("CV102", 2021, "Q3 FY21 release", ["The Company revised its full year 2021 GAAP diluted EPS guidance range to $6.13 to $6.23 from $6.35 to $6.45"], (6.13, 6.23), "with the $431 million goodwill impairment")
guide("CV103", 2021, "release of November 18, 2021", ["the company has revised its full year 2021 GAAP EPS guidance range to $5.46 to $5.67 from $6.13 to $6.23"], (5.46, 5.67), "with $1.0 to $1.2 billion of store impairments")
guide("CV104", 2021, "release of December 9, 2021", ["GAAP EPS: $5.50 to $5.61 from a prior range of $5.46 to $5.67", "Total Revenues: at least $290.3 billion from a prior range of $286.5 to $290.3 billion"], (5.50, 5.61),
      "with the store impairments", rev_words="at least $290.3 billion in total")
guide("CV104", 2022, "release of December 9, 2021", ["GAAP EPS: $7.04 to $7.24", "Total Revenues: $304.0 to $309.0 billion"], (7.04, 7.24), rev_guide_usd_b=[304.0, 309.0], rev_guide_note="total revenues")
F["guides"] += sorted(GUIDES, key=lambda x: x["published"])

# ── Yahoo's prices: the FY2017 10-K's quarterly table of closing prices; the later 10-Ks print only the close of December 31 ──
_d = lambda t: dt.datetime.fromtimestamp(t + off, dt.timezone.utc).date().isoformat()  # noqa: E731
_c = {_d(t): c for t, c in zip(chart["timestamp"], _q["close"]) if c is not None}
sid, p = K[2017]
lines = [r1(x) for x in text(p)[2]]
i = next(i for i, x in enumerate(lines) if x.startswith("2017 High |"))
CHECK[p] += [lines[i], lines[i + 1]]
hi, lo = ([num(c) for c in lines[i + j].split("|")[1:5]] for j in (0, 1))
gap = 0.0
for k, (a, b) in enumerate((("01-01", "03-31"), ("04-01", "06-30"), ("07-01", "09-30"), ("10-01", "12-31"))):
    c = [x for d, x in _c.items() if f"2017-{a}" <= d <= f"2017-{b}"]
    gap = max(gap, abs(max(c) - hi[k]), abs(min(c) - lo[k]))
F["price_check_usd"]["2017"] = {"basis": "closing prices", "largest_gap_usd": round(gap, 3), "source": sid}
for y, usd_ in ((2018, "65.52"), (2019, "74.29"), (2020, "68.30")):
    quote(K[y][1], f"as reported on the NYSE, which was ${usd_}")
    F["price_check_usd"][str(y)] = {"basis": "the close of December 31", "largest_gap_usd": round(abs(_c[f"{y}-12-31"] - float(usd_)), 3), "source": K[y][0]}
print("Yahoo against the 10-Ks' prices:", {y: v["largest_gap_usd"] for y, v in F["price_check_usd"].items() if int(y) >= 2017})

F["_doc"] += DOC
F["sources"] = dict(sorted({**F["sources"], **SOURCES}.items(), key=lambda x: int(x[0][2:])))
assert dump(cut_back(F)) == dump(OLD), "an earlier fact changed"
used = json.dumps({k: v for k, v in F.items() if k != "sources"})
assert all(f'"{i}"' in used for i in SOURCES), [i for i in SOURCES if f'"{i}"' not in used]
js = dump(F)
json.dump(CHECK, open(os.path.join(SP, "checklist_cvs_2018.json"), "w"), ensure_ascii=False, indent=1)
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
