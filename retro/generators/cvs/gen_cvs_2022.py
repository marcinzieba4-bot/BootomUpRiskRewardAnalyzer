#!/usr/bin/env python3
"""Extend retro/facts/CVS.json (CVS Health Corporation, NYSE: CVS, CIK 64803) with 2022-2026 from the company's own filings.

The committed 2008-2021 sheet is the base: every fact published by 2021-12-31 is taken from the sheet on disk and must hash to OLD_SHA, the
sheet gen_cvs_2018.py writes, so no earlier fact can change. The new facts are only appended, with gen_cvs.py's readers (its helper part is run
in memory): each figure from its own labelled row, every rate computed, every quoted sentence asserted in its own filing word for word and
written to <dir>/checklist_cvs_2022.json. No filing accepted after 2026-12-18 is read. The downloads (keep them outside the repository):

    python3 retro/tools/edgar.py index 64803 <dir>
    python3 retro/tools/edgar.py fetch 64803 <dir> --from 2022-01-01 --to 2026-12-18 --forms 8-K 8-K/A 10-Q 10-K 10-K/A
    python3 retro/tools/edgar.py fetch 64803 <dir> --from 2015-01-01 --to 2019-12-31 --forms 10-K

    python3 -I retro/generators/cvs/gen_cvs_2022.py --filings <dir> [--out retro/facts/CVS.json] [--check]
    python3 -I retro/tools/verbatim.py <dir>/checklist_cvs_2022.json

New in this range (retro/README.md, "CVS 2022-2026"): fiscal 2022 and fiscal 2025 are distorted years (the AAPL FY2002 test, computed below from the
Q4 releases' own reconciliations) with no figure that leaves out only one-offs, so they leave the EPS history; the 8-K of 2023-05-25 recasts the
FY2022 10-K for new segments and an insurance accounting standard and is a vintage of its own day; one withdrawal; two guided losses.
"""
import copy
import datetime as dt
import hashlib
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
OLD_SHA = "ad0e203dc73f1b7170d6778cafcc1306defbae7a196260c3071f0bd31397d36c"
START, END = "2022-01-01", "2026-12-18"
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
DOC = " 2022-2026 (gen_cvs_2022.py) only appends."
with open(os.path.join(os.path.dirname(os.path.dirname(HERE)), "facts", "CVS.json"), encoding="utf-8") as fh:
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
        elif k == "price_check_usd":
            x = {i: v for i, v in x.items() if int(i) <= 2020}
        o[k] = x
    return o


OLD = cut_back(F)
assert hashlib.sha256(dump(OLD).encode()).hexdigest() == OLD_SHA, "the 2008-2021 facts differ from the committed 2008-2021 sheet"
F = copy.deepcopy(OLD)
E99 = "EX-99*.rows.txt"
ACC = {}


def new(sid, acc, title, sup):
    src(sid, acc, title, sup)
    ACC[sid] = acc


def first(p, label, after=None, nth=0):
    """the figures of the row (this period, the year-ago one first; percent changes dropped); the row goes to the checklist"""
    lines = text(p)[2]
    i0 = next(i for i, x in enumerate(lines) if re.search(after, x.strip())) + 1 if after else 0
    x = [r1(z) for z in lines[i0:] if "|" in z and re.fullmatch(label, z.split("|")[0].strip())][nth]
    CHECK.setdefault(p, []).append(x)
    LAST_ROW.append(x)
    return [num(c) for c in x.split("|")[1:] if isnum(c)]


def has(p, rx):
    return any(re.search(rx, r1(x)) for x in text(p)[2])


def per_share(p, lab_eps=r"Income (\(loss\) )?from continuing operations attributable to CVS Health"):
    """diluted EPS from continuing operations and the diluted shares; from Q1 FY22 (and the FY2023 10-K) there is one line of net income per share"""
    dil = r"^Diluted earnings( \(loss\))? per (common )?share:"
    if has(p, dil):
        return first(p, lab_eps, after=dil), first(p, r"Weighted average (diluted )?shares outstanding", after=dil)
    return first(p, "Diluted", after=r"^Net income( \(loss\))? per share attributable to CVS Health:$"), first(p, "Diluted", after=r"^Weighted average shares outstanding:")


STM = r"^Consolidated Statements of Operations$"
COST = r"(Benefit|Health care) costs"
SAME = r"Same store sales increase( \(decrease\))?:?( \(\d+\):?)?$"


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


def seg_rows(p, total_rev):
    """the segment table's revenue rows, this period and the one before, as {segment: figure}: the columns by the table's header, checked by the total
    and the sum. A year-ago row that a release shows as reported and as revised is taken as revised, the last of the two."""
    lines = [r1(x) for x in text(p)[2]]
    out = []
    for t in total_rev:
        hits = [(i, x) for i, x in enumerate(lines) if re.match(r"(Total r|R)evenues(, as adjusted)?( \(\d\))* \| ", x) and len(x.split("|")) == 7
                and all(isnum(c) for c in x.split("|")[1:]) and num(x.split("|")[-1]) == t and abs(sum(num(c) for c in x.split("|")[1:-1]) - t) < 1.5]
        i, x = hits[-1]
        v = [num(c) for c in x.split("|")[1:]]
        h = next(lines[j] for j in range(i, 0, -1) if lines[j].startswith("In millions |") and "Consolidated" in lines[j])
        assert re.match(r"In millions \| Health ?Care ?Benefits \| (Pharmacy ?Services|Health ?Services)[^|]*\| (Retail/LTC|Pharmacy ?& ?Consumer ?Wellness) \| Corporate/Other \| Intersegment ?Eliminations", h), h
        CHECK.setdefault(p, []).append(x)
        out.append(dict(zip(("hcb", "ps", "retail", "corp", "elim"), v), new="Wellness" in h))
    assert out[0]["new"] == out[1]["new"], (p, "the two periods are on different segments")
    return out


comp3 = lambda v: round(v / 1000, 4)  # noqa: E731
FULL = {True: ("Pharmacy & consumer wellness", "Health services"), False: ("Retail/LTC", "Pharmacy services")}


def groups(a, b):
    r, s = FULL[a["new"]]
    return [[r, comp3(a["retail"]), pct1(b["retail"], a["retail"])], [s, comp3(a["ps"]), pct1(b["ps"], a["ps"])], ["Health care benefits", comp3(a["hcb"]), pct1(b["hcb"], a["hcb"])]]


# ── the distorted-year test (AAPL FY2002), on each Q4 release's own reconciliation of the year ──
TEST = {}


def one_offs(p, y, ni, sh, eps):
    """the year's EPS without the listed one-off items: the reconciliation's items other than amortization, its one tax line allocated pro rata
    (a tax item listed after tax counts in full); no filing publishes this figure"""
    lines = [r1(x) for x in text(p)[2]]
    i = [i for i, x in enumerate(lines) if re.match(r"(Net income|Income from continuing operations) attributable to CVS Health \(GAAP measure\) \|", x)][1]      # the year's table
    assert lines[i].split("|")[1].strip() == f"{ni:,.0f}", (y, lines[i])
    it, tax, am, adj = [], None, None, None
    for x in lines[i + 1:i + 20]:
        c = [z.strip() for z in x.split("|")]
        if c[0].startswith("Tax impact"):
            tax = num(c[1])
        elif c[0].startswith("Amortization"):
            am = num(c[1])
        elif c[0].startswith("Adjusted income"):
            adj = num(c[1])
            break
        elif isnum(c[1]):
            it.append((c[0], num(c[1])))
        CHECK.setdefault(p, []).append(x)
    direct = sum(v for n, v in it if n.startswith("Tax benefit"))
    pre = sum(v for n, v in it if not n.startswith("Tax benefit"))
    assert abs(ni + am + pre + direct + tax - adj) < 2.5, (y, ni, am, pre, direct, tax, adj)
    after = pre + direct + tax * pre / (pre + am)
    without = (ni + after) / sh
    TEST[y] = dict(items=[z for z in it if z[1]], tax=tax, amortization=am, after_tax=round(after), eps=eps, without=round(without, 2), ratio=round(eps / without, 2))
    return eps / without


ADDS = "the company's figure without them, adjusted EPS, also adds back amortization, so no figure excludes only the one-offs"
OUT18 = OLD["history_vintages"][-1]["eps_excluded"]["2018"]
OUT22 = lambda e: (f"a distorted year, ${e:.2f} a share after $5,803 million of opioid litigation charges and a $2,533 million loss on assets held for sale before tax, under half of the "  # noqa: E731
                   f"year's EPS without its one-offs; {ADDS}")
OUT25 = ("a distorted year, $1.39 a share after a $5,725 million goodwill impairment and $1,220 million of legacy litigation charges, with a $1,928 million tax benefit against them, "
         f"under half of the year's EPS without its one-offs; {ADDS}")


def norm(y, gaap, recast=""):
    """what each year of the vintage's window holds, in words public by its filing"""
    x = [(2012, "2012 with a loss of $0.17 a share on early extinguishment of debt"), (2013, "2013 with a gain of $0.04 from a legal settlement"),
         (2014, "2014 with a loss of $0.27 on early extinguishment of debt"), (2015, "2015 with $272 million of acquisition-related costs and a $90 million legal charge before tax"),
         (2016, "2016 with a $643 million loss on early extinguishment of debt and $281 million of integration costs in the retail segment before tax"),
         (2017, "2017 with a provisional income tax benefit of approximately $1.5 billion from the tax law of December 2017"),
         (2019, "2019 with $231 million of store rationalization charges, a $205 million loss on the sale of a subsidiary and a $79 million loss on early extinguishment of debt before tax"),
         (2020, "2020 with a $1,440 million loss on early extinguishment of debt, a $269 million gain on the sale of a subsidiary and $307 million of an old health insurance receivable before tax"),
         (2021, "2021 with $1,358 million of store impairments, a $431 million goodwill impairment and a $452 million loss on early extinguishment of debt before tax"),
         (2023, "2023 with $507 million of restructuring charges, $487 million of acquisition costs and a $349 million loss on assets held for sale before tax"),
         (2024, "2024 with $1,179 million of restructuring charges and a $491 million gain on early extinguishment of debt before tax")]
    t = "diluted EPS from continuing operations as reported, each year from the latest " + (recast or "10-K") + " that reports it, one-offs in: " + ", ".join(s for yy, s in x if y - 9 <= yy <= y)
    t += "; the company's own figures without them also add back amortization"
    for yy, why in ((2018, OUT18), (2022, OUT22(gaap.get("2022", 0))), (2025, OUT25)):
        if y - 9 <= yy <= y:
            t += f"; {yy} is excluded: {why}"
    return t


# ── the vintages: the FY2021 to FY2025 10-Ks and the recast of 2023-05-25 ──────────────────────────────────────────────────────
K, SEL = {}, {}
for y, sid, acc, sup in (
        (2021, "CV108", "0000064803-22-000008", "history vintage FY2021 (2019-2021); the 'why'; its section on retail competition"),
        (2022, "CV115", "0000064803-23-000009", "history vintage FY2022 (2020-2022); the 'why'; its section on retail competition; the dividend from 2023"),
        (2023, "CV126", "0000064803-24-000007", "history vintage FY2023 (2021-2023); the 'why'; its section on retail competition"),
        (2024, "CV132", "0000064803-25-000007", "history vintage FY2024 (2022-2024); the 'why'; its section on retail competition"),
        (2025, "CV139", "0000064803-26-000010", "history vintage FY2025 (2023-2025); the 'why'; its section on retail competition")):
    src(sid, acc, f"{NAME} FY{y} 10-K", sup)
    K[y] = (sid, path(acc, "10-K__*.rows.txt"))
RC = "0000064803-23-000021"
src("CV119", RC, f"{NAME} 8-K of May 25, 2023 recasting the FY2022 10-K", "2020-2022 for the segments of 2023 and the new accounting standard for long-duration insurance contracts")
RP = path(RC, "EX-99.1__*.rows.txt")


def stmt(p, y):
    """the audited statement of operations of three years: {line: {year: figure}}"""
    ys = [str(y - k) for k in range(3)]
    hdr = next(r1(x) for x in text(p)[2] if re.match(r"In millions, except per share amounts \| 20", r1(x)))
    assert [c.strip() for c in hdr.split("|")[1:]] == ys, hdr
    f3 = lambda lab: dict(zip(ys, first(p, lab, after=STM)[:3]))  # noqa: E731
    t = {"rev": f3("Total revenues"), "cogs": f3("Cost of products sold"), "care": f3(COST), "op": f3("Operating income"), "int": f3("Interest expense"),
         "ebt": f3("Income before income tax provision"), "tax": f3("Income tax provision"), "other": f3("Other income")}
    loss = f3("(Loss|Gain) on early extinguishment of debt") if has(p, r"^(Loss|Gain) on early extinguishment of debt \|") else dict.fromkeys(ys, 0.0)
    e, s = per_share(p)
    t["eps"], t["sh"] = dict(zip(ys, e)), dict(zip(ys, s))
    for yy in ys:                                # to the FY2024 10-K costs are positive figures, from the FY2025 one the items under operating income carry their sign
        dec = first(p, "Gain on deconsolidation of subsidiary", after=STM)[ys.index(yy)] if has(p, r"^Gain on deconsolidation of subsidiary \|") else 0.0
        want = t["op"][yy] + t["int"][yy] + loss[yy] + t["other"][yy] + dec if t["int"][yy] < 0 else t["op"][yy] - t["int"][yy] - loss[yy] - t["other"][yy]
        assert abs(want - t["ebt"][yy]) < 1.5, (y, yy, want, t["ebt"][yy])
    return t


for y in K:
    SEL[y] = stmt(K[y][1], y)
SEL["recast"] = stmt(RP, 2022)
# the first year's diluted shares: the latest 10-K that reports the year (its three-year statement)
FIRST = {}
for sid, acc, y in (("CV56", "0000064803-15-000008", 2012), ("CV57", "0000064803-16-000074", 2013), ("CV58", "0000064803-17-000006", 2014), ("CV81", "0001558370-18-000707", 2015),
                    ("CV86", "0000064803-19-000013", 2016)):
    assert OLD["sources"][sid]["url"].endswith(acc + ".txt")
    FIRST[y] = (row(path(acc, "EX-13*.rows.txt"), r"Weighted average shares, diluted", 3)[2], sid)

# ── dividends ──
F["dividends"].append({"published": SOURCES["CV115"]["published"], "source": "CV115", "quarterly": 0.605, "note": "$2.42 a year: $0.605 a quarter from the first quarter of 2023 (FY2022 10-K, authorized in December 2022)",
                       "quote": quote(K[2022][1], "In December 2022, the Board authorized a 10% increase in the quarterly cash dividend to $0.605 per share effective in 2023.")})
new("CV124", "0000064803-23-000049", f"{NAME} investor day release of December 5, 2023 (8-K exhibit 99.1)", "the fiscal 2023 EPS and revenue guides; the 2024 figures; the dividend from 2024")
F["dividends"].append({"published": SOURCES["CV124"]["published"], "source": "CV124", "quarterly": 0.665, "note": "$2.66 a year: $0.665 a quarter from the first quarter of 2024 (investor day release of December 5, 2023)",
                       "quote": quote(path(ACC["CV124"], E99), "its board of directors has approved a quarterly dividend of sixty-six and a half cents ($0.665 cents) per share")})
DIVS = [(d["published"], d["quarterly"], d["note"].split(" a quarter ")[1].split(" (")[0]) for d in F["dividends"][-3:]]


def vint(y, desc, stores, capital, repo, line, seasonal, tail, ltc=True, recast=False):
    """one annual filing's vintage: the ten fiscal years, each from the latest filing that reports it; fiscal 2018, 2022 and 2025 excluded"""
    (sid, k), t = K[y], SEL["recast" if recast else y]
    p = RP if recast else k
    if recast:
        sid = "CV119"
    prev = F["history_vintages"][-1]
    fl, k10, ys, y0 = f"FY{y % 100:02d}", "8-K of May 25, 2023" if recast else f"FY{y} 10-K", str(y), str(y - 1)
    keys = ("eps_gaap", "eps_normalized", "eps_sources", "revenue_usd_b", "revenue_sources")
    o = {x: {} for x in (*keys, "eps_published", "diluted_shares_m", "shares_sources", "shares_published")}
    out = {}
    for yy in map(str, range(y - 9, y + 1)):
        if yy in t["rev"]:
            o["revenue_usd_b"][yy], o["revenue_sources"][yy], o["eps_gaap"][yy] = round(t["rev"][yy] / 1000, 4), sid, t["eps"][yy]
            if yy not in ("2022", "2025"):
                o["eps_normalized"][yy], o["eps_sources"][yy] = t["eps"][yy], sid
        else:
            for x in keys:
                if yy in prev[x]:
                    o[x][yy] = prev[x][yy]
        if yy not in o["eps_normalized"]:
            out[yy] = {"2018": OUT18, "2022": OUT22(o["eps_gaap"][yy]), "2025": OUT25}[yy]
    assert set(out) == {str(x) for x in (2018, 2022, 2025) if x <= y}
    o["eps_excluded"] = out
    sh, s0 = FIRST[y - 9]
    o["diluted_shares_m"], o["shares_sources"] = {str(y - 9): sh, ys: t["sh"][ys]}, {str(y - 9): s0, ys: sid}
    o["shares_published"][str(y - 9)] = OLD["sources"][s0]["published"]
    rv, op, ebt, tax, ni = (t[x][ys] for x in ("rev", "op", "ebt", "tax", "int"))
    ni, gp = abs(ni), rv - t["cogs"][ys] - t["care"][ys]
    cf, cx = first(p, "Net cash provided by operating activities")[0], -first(p, "Purchases of property and equipment")[0]
    ca = first(p, "Cash and cash equivalents")[0]
    quote(k, stores[1])
    quote(k, seasonal[1])
    quote(k, repo)
    a, b = seg_rows(p, (t["rev"][ys], t["rev"][y0]))
    used = {*o["eps_sources"].values(), *o["revenue_sources"].values(), *o["shares_sources"].values()} - {sid}
    if recast:
        used |= {K[y][0]}
    div = [d for d in DIVS if d[0] <= SOURCES[sid]["published"]][-1]
    note = {2022: ", after $5,803M of opioid litigation charges and a $2,533M loss on assets held for sale", 2025: ", after a $5,725M goodwill impairment"}.get(y, "")
    v = {
        "published": SOURCES[sid]["published"], "sources": [sid] + sorted(used, key=lambda s: -int(s[2:])), "company": NAME, "exchange": "NYSE", "fy_label": fl,
        "why": "CVS: " + "; ".join(f"'{quote(k, s)}'" for s in (desc, "The retail pharmacy business is highly competitive.")) + f" (the FY{y} 10-K's own words): drugstores{',' if ltc else ' and'} a pharmacy benefit manager"
               f"{' and long-term care pharmacies' if ltc else ''}{tail}; most {seasonal[0]} revenues, by its own account, '{seasonal[1]}'; the pressure is on reimbursement", "why_theme_tail": True,
        "fiscal_year_ends": {"1999": "2000-01-01", ys: f"{y}-12-31"}, **o, "normalization": norm(y, o["eps_gaap"], "filing" if recast else ""), "pe_window_start": None, "margin_signal_name": "Operating margin change",
        "prev_fy_op_margin": round(op / rv * 100, 2), "prev_fy_op_margin_note": f"{fl} operating income ${op:,.0f}M / total revenues ${rv:,.0f}M ({k10}){note}",
        "prev_fy_gross_margin": round(gp / rv * 100, 2), "prev_fy_sales_growth": pct1(t["rev"][y0], rv), "prev_fy_comps": comps(p, 3)[0], "prev_fy_stores": stores[0],
        "tax_rate": round(tax / ebt, 4), "tax_note": f"{fl} effective rate: provision ${tax:,.0f}M / pre-tax income ${ebt:,.0f}M ({k10})"
        + (", after a goodwill impairment without tax relief and a tax benefit" if y == 2025 else ""),
        "net_interest_b": comp3(ni), "net_interest_note": f"{fl} interest expense ({k10})", "fcf_b": round((cf - cx) / 1000, 3), "fcf_label": fl,
        "fcf_note": f"net cash provided by operating activities ${cf:,.0f}M less purchases of property and equipment ${cx:,.0f}M, before sale-leaseback proceeds",
        "cash_b": round(ca / 1000, 3), "cash_return_text": capital, "capital_quote": repo, "business_line": line, "groups": groups(a, b),
        "groups_basis": f"{fl} segment total revenues before intersegment eliminations ({k10}{', the segments of 2023' if recast else ''})",
        "dividend_annual": round(div[1] * 4, 4), "dividend_note": f"${div[1] * 4:g} a year: ${div[1]:g} a quarter {div[2]} ({k10})"}
    if recast:
        v["base_published"] = prev["published"]
    F["history_vintages"].append(v)


INS = ", and since November 28, 2018 the health insurer Aetna"
CARE = ", since November 28, 2018 the health insurer Aetna, and since 2023 the care-delivery companies Signify Health and Oak Street Health"
LINE = "CVS Pharmacy drugstores, the CVS Caremark pharmacy benefit management business, long-term care pharmacies and the health insurer Aetna"
LINE23 = "CVS Pharmacy drugstores, the CVS Caremark pharmacy benefit management business, long-term care pharmacies, the health insurer Aetna and the care-delivery companies Signify Health and Oak Street Health"
SEAS = "generally are not seasonal in nature"
WORLD = "is a leading health solutions company building a world of health around every consumer it serves and connecting care so that it works for people wherever they are"
vint(2021, "is a leading diversified health solutions company, making healthier happen now", ("more than 9,900 retail locations", "the Retail/LTC segment operated more than 9,900 retail locations"), "no shares repurchased in 2021",
     "During the years ended December 31, 2021, 2020 and 2019, the Company did not repurchase any shares of common stock", LINE, ("retail", SEAS), INS)
V22 = (2022, "is a leading diversified health solutions company reshaping health care to help make healthier happen for more Americans", ("more than 9,000 retail locations", "the Retail/LTC segment operated more than 9,000 retail locations"),
       "$3.5 billion of shares repurchased in 2022", "During the year ended December 31, 2022, the Company repurchased an aggregate of 34.1 million shares of common stock for approximately $3.5 billion", LINE, ("retail", SEAS), INS)
vint(*V22)
quote(RP, "The impact of the adoption of a new accounting standard related to the accounting for long-duration insurance contracts, which the Company adopted on January 1, 2023")
quote(RP, "does not reflect events that may have occurred subsequent to the original filing date")
vint(*V22, recast=True)
vint(2023, WORLD, ("more than 9,000 retail locations", "the Pharmacy & Consumer Wellness segment operated more than 9,000 retail locations"), "$2.0 billion of shares repurchased in 2023",
     "During the years ended December 31, 2023 and 2022, the Company repurchased an aggregate of 22.8 million shares of common stock for approximately $2.0 billion", LINE23, ("pharmacy and consumer wellness", SEAS), CARE)
vint(2024, WORLD, ("more than 9,000 retail locations", "the Pharmacy & Consumer Wellness segment operated more than 9,000 retail locations"), "$3.0 billion of shares repurchased in 2024",
     "During the years ended December 31, 2024, 2023 and 2022, the Company repurchased an aggregate of 39.7 million shares of common stock for approximately $3.0 billion", LINE23, ("pharmacy and consumer wellness", SEAS), CARE)
vint(2025, WORLD, ("approximately 9,000 retail locations", "the Pharmacy & Consumer Wellness segment operated approximately 9,000 retail locations"), "no shares repurchased in 2025",
     "During the year ended December 31, 2025, the Company did not repurchase any shares of its common stock.", LINE23.replace("long-term care pharmacies, ", ""),
     ("Health Services", "are not seasonal in nature"), CARE, ltc=False)

# ── notices: the closing filing of a purchase, the long-term care business in Chapter 11 and the plan to separate, words only, until the next vintage ──
for sid, acc, title, sup, pat, txt, tail, q in (
        ("CV116", "0000947871-23-000398", "8-K of March 30, 2023 on its acquisitions", "the closing of the Signify Health purchase", "8-K__*.rows.txt",
         "on March 29, 2023 the acquisition of Signify Health, a health-evaluation and home-visit business, 'closed' (8-K of March 30, 2023)", " and, since March 29, 2023, Signify Health",
         "the accretive impacts of the acquisition of Signify Health, Inc., which closed on March 29, 2023"),
        ("CV117", "0000947871-23-000511", "8-K of May 2, 2023 on the completion of the Oak Street Health merger", "the closing of the Oak Street Health purchase", "8-K__*.rows.txt",
         "on May 2, 2023 the company bought Oak Street Health, a primary-care company (8-K of that day)", " and, since May 2, 2023, Oak Street Health",
         "with Oak Street Health surviving the Merger as an indirect wholly-owned subsidiary of Parent"),
        ("CV136", "0001193125-25-211349", "8-K of September 22, 2025 on Omnicare", "the Chapter 11 filing of the long-term care business", "8-K__*.rows.txt",
         "on September 22, 2025 its long-term care business, Omnicare, 'voluntarily initiated chapter 11 proceedings' (8-K of that day)", "", "have voluntarily initiated chapter 11 proceedings under the U.S. Bankruptcy Code"),
        ("CV143", "0001193125-26-446150", "release of November 4, 2026 on its separation (8-K exhibit 99.1)", "the intent to separate into two companies", E99,
         "on November 4, 2026 the company said it 'intends to separate into two independent, publicly traded companies', one of them its retail pharmacies, expected in the first half of 2028 (release of that day)", "",
         "it intends to separate into two independent, publicly traded companies")):
    new(sid, acc, f"{NAME} {title}", sup)
    F["notices"].append({"published": SOURCES[sid]["published"], "source": sid, "text": txt, "line_tail": tail, "quote": quote(path(acc, pat), q)})
quote(path(ACC["CV143"], E99), "Expected to be completed in the first half of 2028")
quote(K[2023][1], "Oak Street Health")

# ── ECOMMERCE: each 10-K's section on retail competition ──
CS = "In the areas it serves, the Company competes with other drugstore chains (e.g., {}), supermarkets, discount retailers (e.g., Walmart), independent pharmacies, restrictive pharmacy networks, {} (e.g., Amazon), membership clubs, {}, as well as mail order dispensing pharmacies."
CL, WR = "retail health clinics, urgent care and primary care offices", "Walgreens and Rite Aid"
for y, q, who in ((2021, CS.format(WR, "internet companies", CL), "internet companies"), (2022, CS.format(WR, "internet companies", CL), "internet companies"),
                  (2023, CS.format(WR, "online retailers", "infusion pharmacies"), "online retailers"), (2024, CS.format(WR, "online retailers", "infusion pharmacies"), "online retailers"),
                  (2025, CS.format("Walgreens", "online retailers", "infusion pharmacies"), "online retailers")):
    sid, p = K[y]
    quote(p, "online retail pharmacy websites")
    F["events"].append({"id": sid, "published": SOURCES[sid]["published"], "theme": "ECOMMERCE", "kind": "ecommerce_company_acknowledged", "doc": f"FY{y} 10-K", "risk_quote": quote(p, q),
                        "risk_short": f"'{who} (e.g., Amazon)' among the competitors", "offering": f"the {'retail and long-term care' if y <= 2022 else 'pharmacy and consumer wellness'} segment runs its own 'online retail pharmacy websites'",
                        "offering_short": "online pharmacy beside the stores", "where": "section on retail competition"})

# ── the quarterly prints ──────────────────────────────────────────────────────────────────────────────────────────────────────
NEXT = {1: "Q2 FY{f} print (around the start of August)", 2: "Q3 FY{f} print (around the start of November)", 3: "Q4 FY{f} print (February)", 4: "Q1 FY{g} print (around the start of May)"}
MON = "January February March April May June July August September October November December".split()
OPS = r"^Condensed Consolidated Statements of Operations"
REL = {p["quarter"]: (p["raw"]["inv_m"], p["source"]) for p in F["prints"]}
SPAN = {1: "in the quarter", 2: "in the first half", 3: "in the first nine months"}
LOSS = r"( \(loss\))?"


def prt(sid, acc, q, fy, growth=None, eps=None, fynote="", stores=None, excluded=None, more=", the fiscal-year EPS guide"):
    p = path(acc, E99)
    f2, end = f"{fy % 100:02d}", f"{fy}-{('03-31', '06-30', '09-30', '12-31')[q - 1]}"
    quarter = f"Q{q} FY{f2}"
    care = "benefit costs" if (fy, q) <= (2023, 1) else "health care costs"
    new(sid, acc, f"{NAME} {quarter} results (8-K exhibit 99.1)", f"{quarter}: total revenues, cost of products sold, {care}, operating income, same-store sales, inventories, diluted EPS" + (", the full year" if q == 4 else "") + more)
    day, when = SOURCES[sid]["published"], SOURCES[sid]["filed"]
    assert "before the open" in when, sid
    k0, n = len(LAST_ROW), 2 if q == 1 else 4
    st = lambda lab: first(p, lab, after=OPS)  # noqa: E731
    rv, cg, bc, op = st("Total revenues"), st("Cost of products sold"), st(care.capitalize()), st("Operating income" + LOSS)
    gp = [r - c - b for r, c, b in zip(rv, cg, bc)]          # no gross profit in the statement: total revenues less cost of products sold and benefit (health care) costs
    assert len(rv) == len(op) == len(gp) == n, (quarter, rv, op)
    e, sh = per_share(p)
    iv, ca = first(p, "Inventories"), first(p, "Cash and cash equivalents")
    ip0, isrc = (iv[1], sid) if q == 4 else REL[f"Q{q} FY{(fy - 1) % 100:02d}"]
    REL[quarter] = (iv[0], sid)
    cs = comps(p, n)
    a, b = seg_rows(p, (rv[0], rv[1]))
    for x in ("retail", "ps", "hcb"):            # the segments' own tables show the same two figures
        assert any(re.match(rf"Total revenues \| {a[x]:,.0f} \| {b[x]:,.0f} \|", r1(z)) for z in text(p)[2]), (quarter, x)
    raw = {"rev_m": rv[0], "rev_prior_m": rv[1], "gp_m": gp[0], "gp_prior_m": gp[1], "op_m": op[0], "op_prior_m": op[1], "inv_m": iv[0], "inv_prior_m": ip0, "diluted_shares_m": sh[0]}
    gr = pct1(rv[1], rv[0])
    m, m0, o, o0 = (100 * x / y for x, y in ((gp[0], rv[0]), (gp[1], rv[1]), (op[0], rv[0]), (op[1], rv[1])))
    ip = pct1(ip0, iv[0])
    bb = -first(p, r"Repurchases? of common stock")[0] if has(p, r"^Repurchases? of common stock\s*\|") else 0.0
    nm = ("pharmacy and consumer wellness", "health services") if a["new"] else ("retail and long-term care", "pharmacy services")
    segs = [[nm[0], round(a["retail"] / 1000, 3), pct1(b["retail"], a["retail"])], [nm[1], round(a["ps"] / 1000, 3), pct1(b["ps"], a["ps"])], ["health care benefits", round(a["hcb"] / 1000, 3), pct1(b["hcb"], a["hcb"])]]
    mb = [c.strip() for c in next(r1(x) for x in text(p)[2] if re.match(r"Medical benefit ratio", x.strip())).split("|")[1:3]]
    assert all(re.fullmatch(r"\d\d\.\d%", c) for c in mb), mb
    d = {"quarter": quarter, "fy": fy, "q": q, "published": day, "source": sid, "inv_prior_source": isrc, "release": f"{MON[int(day[5:7]) - 1]} {int(day[8:])}", "release_time": when,
         "period_end": end, "raw": raw, "sales_b": round(rv[0] / 1000, 3), "sales_pct": gr, "gross_margin": round(m, 2), "gross_margin_bp": round((m - m0) * 100, 1) + 0.0,
         "op_margin": round(o, 2), "op_margin_bp": round((o - o0) * 100, 1) + 0.0, "inventory_pct": ip, "inventory_gap_pp": round(ip - gr, 1) + 0.0, "comps_pct": cs[0],
         "segments": segs, "eps_q": e[0], "eps_q_prior": e[1], "diluted_shares_m": sh[0], "cash_b": round(ca[0] / 1000, 3),
         "cash_return_text": f"${bb / 1000:.1f} billion of shares repurchased {SPAN.get(q, f'in {fy}')}" if bb >= 500 else f"{'almost ' if bb else ''}no shares repurchased {SPAN.get(q, f'in {fy}')}",
         "next_print": NEXT[q].format(f=f2, g=f"{(fy + 1) % 100:02d}"), "rows": LAST_ROW[k0:], "quotes": [], "revenue_line": "total revenues",
         "mbr": f"medical benefit ratio {mb[0]} vs {mb[1]}"}
    if care != "benefit costs":
        d["care_line"] = care
    for k, x in (("growth_note", growth), ("eps_note", eps)):
        if x:
            d[k] = x[0]
            d["quotes"] += [quote(p, z) for z in x[1:]]
    if q == 4:
        ebt, tax, ni = st("Income before income tax provision"), st(r"Income tax provision( \(benefit\))?"), st("Interest expense")
        cf, cx = first(p, "Net cash provided by operating activities")[0], -first(p, "Purchases of property and equipment")[0]
        fl = f"FY{f2}"
        inc = st(r"(Net income|Income from continuing operations) attributable to CVS Health") if fy != 2021 else st("Net income attributable to CVS Health")
        r = one_offs(p, fy, inc[2], sh[2], e[2])
        assert (r < 0.5) == bool(excluded), (fy, r)          # the test decides, not the author
        d["fy_actual"] = {"fy": fy, "fy_label": fl, "eps_normalized": None if excluded else e[2], "revenue_usd_b": round(rv[2] / 1000, 4), "diluted_shares_m": sh[2],
                          "normalization_note": f"{fl} excluded: {excluded}" if excluded else f"{fl} diluted EPS from continuing operations ${e[2]:.2f} from the {quarter} release{fynote}",
                          "op_margin": round(op[2] / rv[2] * 100, 2), "op_margin_note": f"{fl} operating income ${op[2]:,.0f}M / total revenues ${rv[2]:,.0f}M ({quarter} release)",
                          "gross_margin": round(gp[2] / rv[2] * 100, 2), "sales_growth": pct1(rv[3], rv[2]), "comps_pct": cs[2], "stores": stores, "tax_rate": round(tax[2] / ebt[2], 4),
                          "tax_note": f"{fl} effective rate: provision ${tax[2]:,.0f}M / pre-tax ${ebt[2]:,.0f}M", "net_interest_b": round(abs(ni[2]) / 1000, 4),
                          "fcf_b": round((cf - cx) / 1000, 3), "fcf_note": f"net cash provided by operating activities ${cf:,.0f}M less purchases of property and equipment ${cx:,.0f}M, before "
                                                                           "sale-leaseback proceeds"}
        if excluded:
            d["fy_actual"]["excluded_note"] = excluded
    F["prints"].append(d)


B2 = "Signify Health in from March 29, 2023 and Oak Street Health from May 2, 2023"
BQ = "the acquisitions of Oak Street Health and Signify Health"
CLIENT = "the loss of a large pharmacy-benefit client"
LAST = "{} retail locations at the end of {} (the latest count published)"
new("CV106", "0000064803-22-000002", f"{NAME} 8-K of January 11, 2022 on its guidance", "the fiscal 2021 EPS guide")
prt("CV107", "0000064803-22-000007", 4, 2021, eps=("with approximately $1.4 billion of store impairments before tax", "a store impairment charge of approximately $1.4 billion recorded in the fourth quarter of 2021"),
    fynote=", with $1,358 million of store impairments and a $431 million goodwill impairment before tax", stores=LAST.format("more than 9,900", 2020))
prt("CV109", "0000064803-22-000015", 1, 2022, eps=("with a $484 million opioid settlement with the State of Florida before tax", "the State of Florida to settle all opioid claims against the Company for $484 million"))
prt("CV110", "0000064803-22-000028", 2, 2022, eps=("with a $225 million gain on the sale of a business before tax", "a $225 million pre-tax gain on the sale of PayFlex Holdings, Inc."))
prt("CV111", "0000064803-22-000037", 3, 2022, eps=("a loss after $5.2 billion of opioid litigation charges and a $2.5 billion loss on assets held for sale in the long-term care business before tax",
    "inclusive of $5.2 billion pre-tax opioid litigation charges and a $2.5 billion pre-tax loss on assets held for sale"))
new("CV113", "0000064803-23-000003", f"{NAME} 8-K of January 9, 2023 on its guidance", "the fiscal 2022 revenue guide")
prt("CV114", "0000064803-23-000008", 4, 2022, eps=("with a $250 million gain on the sale of a business before tax; the year-ago quarter had $1.4 billion of store impairments",
    "a pre-tax gain of $250 million on the sale of the Company’s wholly-owned subsidiary bswift LLC", "the absence of a store impairment charge of approximately $1.4 billion"),
    stores=LAST.format("more than 9,900", 2021), excluded=OUT22(3.14))
prt("CV118", "0000064803-23-000015", 1, 2023, eps=("with a $349 million write-down of the long-term care business before tax; the year-ago quarter had a $484 million opioid litigation charge",
    "the write-down of the Company’s Omnicare® long-term care business", "the absence of a $484 million opioid litigation charge"))
prt("CV120", "0000064803-23-000032", 2, 2023, growth=(B2, BQ), eps=("with a $496 million restructuring charge before tax", "a restructuring charge and acquisition-related transaction and integration costs recorded in the current year"))
prt("CV121", "0000064803-23-000046", 3, 2023, growth=(B2, BQ), eps=("against a year-ago loss after $5.2 billion of opioid litigation charges and a $2.5 billion loss on assets held for sale",
    "the absence of a $5.2 billion opioid litigation charge and a $2.5 billion loss on assets held for sale"))
prt("CV125", "0000064803-24-000006", 4, 2023, growth=(B2, BQ), eps=("with $193 million of acquisition costs before tax; the year-ago quarter had a $250 million gain on the sale of a business",
    "$193 million of acquisition-related transaction and integration costs recorded in the current year", "the absence of a pre-tax gain of $250 million"),
    fynote=", with $507 million of restructuring charges, $487 million of acquisition costs and a $349 million loss on assets held for sale before tax", stores=LAST.format("more than 9,000", 2022))
prt("CV127", "0000064803-24-000015", 1, 2024, growth=(f"after {CLIENT}, with {B2}", "the previously announced loss of a large client", BQ), eps=("on higher medical costs in the Medicare business",
    "reflecting utilization pressure in the Company’s Medicare business"))
prt("CV128", "0000064803-24-000028", 2, 2024, growth=(f"after {CLIENT}", "the previously announced loss of a large client"), eps=("on higher medical costs; the year-ago quarter had a $496 million restructuring charge before tax",
    "which reflect continued utilization pressure", "the absence of a $496 million restructuring charge"))
new("CV129", "0001193125-24-239193", f"{NAME} release of October 18, 2024 (8-K exhibit 99.1)", "the withdrawal of the fiscal 2024 guidance")
prt("CV130", "0000064803-24-000033", 3, 2024, growth=(f"after {CLIENT}", "the previously announced loss of a large client"), eps=("on higher medical costs, with $1.1 billion of premium deficiency reserves and $1.2 billion of restructuring charges before tax",
    "continued utilization pressure and premium deficiency reserves of approximately $1.1 billion", "restructuring charges of approximately $1.2 billion recorded in the current year"), more="")
prt("CV131", "0000064803-25-000006", 4, 2024, growth=(f"after {CLIENT}", "the previously announced loss of a large client"), eps=("on higher medical costs, with a $491 million gain on early extinguishment of debt before tax",
    "driven by increased utilization, the unfavorable impact of the previously disclosed decline"), fynote=", with $1,179 million of restructuring charges and a $491 million gain on early extinguishment of debt before tax",
    stores=LAST.format("more than 9,000", 2023))
prt("CV133", "0000064803-25-000012", 1, 2025, eps=("with a $387 million litigation charge and a $247 million loss on the exit from Accountable Care assets before tax",
    "a $387 million litigation charge related to a jury verdict against Omnicare and a $247 million pre-tax loss on the wind down and sale of Accountable Care assets"))
prt("CV134", "0000064803-25-000023", 2, 2025, eps=("with $833 million of litigation charges before tax", "$833 million in litigation charges recorded during the three months ended June 30, 2025"))
prt("CV137", "0000064803-25-000036", 3, 2025, eps=("a loss after a $5.7 billion goodwill impairment in the Health Care Delivery business, with a $483 million gain on the deconsolidation of Omnicare",
    "a $5.7 billion goodwill impairment charge related to the Health Care Delivery reporting unit, partially offset by a gain of $483 million on the deconsolidation of Omnicare, LLC"))
new("CV138", "0000064803-25-000082", f"{NAME} investor day release of December 9, 2025 (8-K exhibit 99.1)", "the fiscal 2025 and 2026 EPS guides and revenue figures")
prt("CV140", "0000064803-26-000009", 4, 2025, eps=("with a tax benefit of $1.51 a share from a worthless stock deduction", "The change was due to a worthless stock deduction associated with a subsidiary that filed for bankruptcy in 2025."),
    stores=LAST.format("more than 9,000", 2024), excluded=OUT25)
prt("CV141", "0000064803-26-000051", 1, 2026, eps=("against a year-ago quarter with a $387 million litigation charge and a $247 million loss on the exit from Accountable Care assets before tax",
    "the absence of a $387 million legacy litigation charge and a $247 million pre-tax loss on the wind down and sale of Accountable Care assets"))
prt("CV142", "0000064803-26-000097", 2, 2026, eps=("against a year-ago quarter with $833 million of litigation charges before tax", "the absence of $833 million in legacy litigation charges recorded in the prior year"))
prt("CV144", "0000064803-26-000107", 3, 2026, eps=("against a year-ago loss after a $5.7 billion goodwill impairment", "reflecting the absence of a $5.7 billion goodwill impairment charge recorded in the third quarter of 2025"))

# ── guides: the fiscal-year GAAP range of diluted EPS; 'adjusted EPS' adds back amortization and is not used; "at least" figures are words ──
GUIDES = []
E8 = "8-K__*.rows.txt"
usd = lambda x: f"$({-x:.2f})" if x < 0 else f"${x:.2f}"  # noqa: E731


def guide(sid, fy, doc, quotes, lohi=None, note=None, words=None, **kw):
    p = path(ACC[sid], kw.pop("file", E99))
    d = {"fy": fy, "published": SOURCES[sid]["published"], "source": sid, "doc": doc, "quotes": [quote(p, s) for s in quotes]}
    if lohi:
        assert all(usd(x) in " ".join(quotes) for x in lohi), sid
        d.update(eps_guide=list(lohi), eps_guide_note="GAAP" + (f"; {note}" if note else ""))
    if words:
        d["fy_words"] = words
    if "withdrawn_quote" in kw:
        quote(p, kw["withdrawn_quote"])
    d.update(kw)
    GUIDES.append(d)


def fy_guide(sid, fy, q, new_, old=None, note=None):
    """a release's own sentence on its GAAP range"""
    guide(sid, fy, f"Q{q[1]} FY{q[-2:]} release", [f"GAAP diluted EPS guidance range {'to' if old else 'of'} {usd(new_[0])} to {usd(new_[1])}" + (f" from {usd(old[0])} to {usd(old[1])}" if old else "")], new_, note)


OP22 = "with the opioid litigation charges and the loss on assets held for sale"
guide("CV106", 2021, "8-K of January 11, 2022", ["it has raised its full year 2021 GAAP diluted earnings per share (“EPS”) guidance range to $5.87 to $5.92 from $5.50 to $5.61", "affirm its full year 2022 GAAP diluted EPS guidance range of $7.04 to $7.24"],
      (5.87, 5.92), "with the store and goodwill impairments", file=E8)
guide("CV107", 2022, "Q4 FY21 release", ["The Company confirmed its full-year 2022 GAAP diluted EPS from continuing operations guidance range of $7.04 to $7.24"], (7.04, 7.24), "confirmed")
fy_guide("CV109", 2022, "Q1 FY22", (6.93, 7.13), (7.04, 7.24), "with the opioid settlement with the State of Florida")
fy_guide("CV110", 2022, "Q2 FY22", (7.23, 7.43), (6.93, 7.13))
fy_guide("CV111", 2022, "Q3 FY22", (3.12, 3.22), (7.23, 7.43), OP22)
guide("CV113", 2022, "8-K of January 9, 2023", ["the Company expects that it will exceed its full-year 2022 revenue guidance range of $309 billion to $314 billion"], rev_guide_usd_b=[309.0, 314.0], rev_guide_note="total revenues, which the company expects to exceed", file=E8)
fy_guide("CV114", 2023, "Q4 FY22", (7.73, 7.93))
fy_guide("CV118", 2023, "Q1 FY23", (6.90, 7.12), (7.73, 7.93), "with the costs of the two acquisitions and the write-down of the long-term care business")
fy_guide("CV120", 2023, "Q2 FY23", (6.53, 6.75), (6.90, 7.12), "with the restructuring charge")
fy_guide("CV121", 2023, "Q3 FY23", (6.37, 6.61), (6.53, 6.75))
D5 = "release of December 5, 2023"
guide("CV124", 2023, D5, ["Total revenues: $351.5 to $357.3 billion", "GAAP diluted earnings per share (“EPS”): $6.37 to $6.61"], (6.37, 6.61), "reiterated", rev_guide_usd_b=[351.5, 357.3], rev_guide_note="total revenues")
guide("CV124", 2024, D5, ["Total revenues: At least $366.0 billion", "GAAP diluted EPS: At least $7.26"], words="EPS of at least $7.26", rev_words="at least $366.0 billion in total")
guide("CV125", 2024, "Q4 FY23 release", ["The Company revised its full-year 2024 GAAP diluted EPS guidance to at least $7.06 from at least $7.26"], words="EPS of at least $7.06")
guide("CV127", 2024, "Q1 FY24 release", ["The Company revised its full-year 2024 GAAP diluted EPS guidance to at least $5.64 from at least $7.06"], words="EPS of at least $5.64")
guide("CV128", 2024, "Q2 FY24 release", ["The Company revised its full-year 2024 GAAP diluted EPS guidance to a range of $4.95 to $5.20 from at least $5.64"], (4.95, 5.20))
guide("CV129", 2024, "release of October 18, 2024", ["In light of continued elevated medical cost pressures in the Health Care Benefits segment"], withdrawn=["eps_guide", "rev_words"],
      withdrawn_quote="investors should no longer rely on the Company’s previous guidance provided on its second quarter 2024 earnings call on August 7, 2024")
fy_guide("CV131", 2025, "Q4 FY24", (4.58, 4.83))
fy_guide("CV133", 2025, "Q1 FY25", (4.23, 4.43), (4.58, 4.83), "with the litigation charge")
fy_guide("CV134", 2025, "Q2 FY25", (3.84, 3.94), (4.23, 4.43), "with the litigation charges")
guide("CV137", 2025, "Q3 FY25 release", ["Updated GAAP diluted earnings (loss) per share guidance range to $(0.34) to $(0.24) from $3.84 to $3.94"], (-0.34, -0.24), "a loss, with the $5.7 billion goodwill impairment")
D9 = "release of December 9, 2025"
guide("CV138", 2025, D9, ["Raised GAAP diluted earnings (loss) per share guidance range to $(0.32) to $(0.22) from $(0.34) to $(0.24)", "Raised total revenues guidance to at least $400.0 billion from at least $397.3 billion"], (-0.32, -0.22),
      "a loss, with the $5.7 billion goodwill impairment", rev_words="at least $400.0 billion in total")
guide("CV138", 2026, D9, ["GAAP diluted EPS guidance range of $5.94 to $6.14", "Total revenues of at least $400.0 billion"], (5.94, 6.14), rev_words="at least $400.0 billion in total")
fy_guide("CV140", 2026, "Q4 FY25", (5.94, 6.14), note="confirmed")
for sid, q, rng, old, rev in (("CV141", "Q1 FY26", (6.24, 6.44), (5.94, 6.14), "405.0"), ("CV142", "Q2 FY26", (6.84, 7.04), (6.24, 6.44), "414.0")):
    guide(sid, 2026, f"{q} release", [f"GAAP diluted EPS guidance range to {usd(rng[0])} to {usd(rng[1])} from {usd(old[0])} to {usd(old[1])}", f"At least ${rev}"], rng, rev_words=f"at least ${rev} billion in total")
guide("CV144", 2026, "Q3 FY26 release", ["GAAP diluted EPS guidance to at least $6.98 from a range of $6.84 to $7.04", "At least $420.0"], words="EPS of at least $6.98", rev_words="at least $420.0 billion in total")
F["guides"] += sorted(GUIDES, key=lambda x: x["published"])

# ── Yahoo's prices: the 10-Ks print only the close of December 31 ──
_d = lambda t: dt.datetime.fromtimestamp(t + off, dt.timezone.utc).date().isoformat()  # noqa: E731
_c = {_d(t): c for t, c in zip(chart["timestamp"], _q["close"]) if c is not None}
for y in K:
    m = re.search(r"as reported on the NYSE, which was \$(\d+\.\d\d)", text(K[y][1])[0])
    quote(K[y][1], m.group(0))
    last = max(d for d in _c if d <= f"{y}-12-31")
    F["price_check_usd"][str(y)] = {"basis": "the close of December 31", "largest_gap_usd": round(abs(_c[last] - float(m.group(1))), 3), "source": K[y][0]}
print("Yahoo against the 10-Ks' prices:", {y: v["largest_gap_usd"] for y, v in F["price_check_usd"].items() if int(y) >= 2021})
for y, t in TEST.items():
    print("one-off test", y, t)

F["_doc"] += DOC
F["sources"] = dict(sorted({**F["sources"], **SOURCES}.items(), key=lambda x: int(x[0][2:])))
F["notices"].sort(key=lambda x: x["published"])
assert dump(cut_back(F)) == dump(OLD), "an earlier fact changed"
used = json.dumps({k: v for k, v in F.items() if k != "sources"})
assert all(f'"{i}"' in used for i in SOURCES), [i for i in SOURCES if f'"{i}"' not in used]
js = dump(F)
json.dump(CHECK, open(os.path.join(SP, "checklist_cvs_2022.json"), "w"), ensure_ascii=False, indent=1)
if A.check:
    same = open(A.out, encoding="utf-8").read() == js
    print("identical" if same else "DIFFERS")
    sys.exit(0 if same else 1)
with open(A.out, "w", encoding="utf-8") as fh:
    fh.write(js)
for p in F["prints"][len(OLD["prints"]):]:
    print(p["quarter"], p["published"], p["sales_b"], p["sales_pct"], "comp", p["comps_pct"], "gm", p["gross_margin"], p["gross_margin_bp"], "om", p["op_margin"], p["op_margin_bp"],
          "inv", p["inventory_pct"], p["inventory_gap_pp"], "eps", p["eps_q"], p["eps_q_prior"], p["diluted_shares_m"], p["cash_b"], p["mbr"][-14:], p["cash_return_text"])
for v in F["history_vintages"][len(OLD["history_vintages"]):]:
    print({k: x for k, x in v.items() if k in ("published", "eps_normalized", "revenue_usd_b", "diluted_shares_m", "prev_fy_op_margin", "prev_fy_gross_margin", "prev_fy_comps", "tax_rate", "net_interest_b", "fcf_b", "cash_b", "groups", "dividend_note", "sources")})
