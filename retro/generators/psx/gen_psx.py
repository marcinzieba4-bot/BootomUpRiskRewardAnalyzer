#!/usr/bin/env python3
"""Generate retro/facts/PSX.json (Phillips 66, CIK 1534701, NYSE: PSX) for 2012-2013 from the filings.

The discipline of the other generators (retro/README.md, "PSX"): each figure from its own row by label under an anchored heading, each
quoted sentence asserted present in its own filing, every derived figure (growth rate, margin, one-off test, rule-T value) computed here,
never typed, and a verbatim checklist written. Phillips 66 became an independent company when ConocoPhillips distributed its shares after
the close on 2012-04-30; regular-way trading began on 2012-05-01. The sheet holds: the Form 10's last amendment (No. 3: combined
statements without historical earnings per share, a pro forma 2011 figure only, unused); the six earnings releases of August 2012 to
October 2013 with their supplemental data (the first, of 2012-08-01, prints the diluted EPS of the whole year 2011 on the shares
distributed); the FY2012 10-K; the dividends and repurchase programs the releases state; the PSPI exchange agreement; the filings' own
words for the durability call; and the rule-T values of the filings public on the first buildable date (2012-08-02). Run:

    python3 retro/tools/edgar.py index 1534701 <dir>
    python3 retro/tools/edgar.py fetch 1534701 <dir> --from 2011-11-01 --to 2013-12-31 --forms 10-12B 10-12B/A 8-K 8-K/A 10-K 10-K/A 10-Q S-4 424B3 S-3ASR
    python3 -I retro/generators/psx/gen_psx.py --filings <dir> [--out retro/facts/PSX.json]
    python3 -I retro/tools/verbatim.py <dir>/checklist_psx.json

Later ranges (2014-2017 on) append with their own gen_psx_<range>.py, asserting this sheet's facts unchanged: the lists are ordered by
date and every key the builder reads is already present (empty where unused).
"""
import argparse
import datetime as dt
import glob
import json
import math
import os
import re
import sys
from zoneinfo import ZoneInfo

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(os.path.dirname(HERE)))
_ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
_ap.add_argument("--filings", required=True, help="folder edgar.py wrote (allrows.json, tenk/, tenq/, eightk/, other/); outside the repo")
_ap.add_argument("--out", help="fact sheet to write (default retro/facts/PSX.json)")
_ap.add_argument("--checklist", help="verbatim checklist to write (default <filings>/checklist_psx.json)")
A = _ap.parse_args()
SP = os.path.abspath(A.filings)
sys.path.insert(0, os.path.join(REPO, "retro"))
import retro_tool  # noqa: E402

ET = ZoneInfo("America/New_York")
CUT = "2013-12-31"
CIK = 1534701
FILINGS = {r[3]: r for r in json.load(open(os.path.join(SP, "allrows.json")))}
chart = retro_tool.chart("^GSPC")
off = chart["meta"]["gmtoffset"]
TDAYS = sorted({dt.datetime.fromtimestamp(t + off, dt.timezone.utc).date().isoformat()
                for t, c in zip(chart["timestamp"], chart["indicators"]["quote"][0]["close"]) if c is not None})
CHECK, TEXT = {}, {}


def norm(s):
    return re.sub(r"\s+", " ", s).strip()


def path(acc, pattern):
    hits = [p for sub in ("tenk", "eightk", "tenq", "other") for p in glob.glob(os.path.join(SP, sub, acc, pattern))]
    assert len(hits) == 1, (acc, pattern, hits)
    return hits[0]


def lines(p):
    if p not in TEXT:
        with open(p, encoding="utf-8", errors="replace") as fh:
            TEXT[p] = [norm(x) for x in fh.read().split("\n")]
    return TEXT[p]


def quote(p, s):
    assert norm(s) in norm(" ".join(lines(p))), (p, s[:120])
    CHECK.setdefault(p, []).append(s)
    return s


def num(c):
    c = c.strip().replace(",", "").replace("$", "").replace(" ", "")
    if c in ("--", "—", "-", "―", "–"):
        return 0.0
    neg = c.startswith("(") and c.endswith(")")
    return -float(c.strip("()")) if neg else float(c.strip("()"))


def cells(x):
    """The numeric cells of a row (the label left out); percentages and the ')%' tails of split negatives are not numbers here."""
    out = []
    parts = x.split("|")[1:]
    for k, c in enumerate(parts):
        c = c.strip()
        nxt = parts[k + 1].strip() if k + 1 < len(parts) else ""
        if not c or c.endswith("%") or c.startswith(")") or nxt.startswith(")"):
            continue
        try:
            out.append(num(c))
        except ValueError:
            continue
    return out


def pcells(x):
    """The percentage cells of a row, as numbers ('(0.4%)' is -0.4; '--' is 0)."""
    out = []
    for c in x.split("|")[1:]:
        c = c.strip()
        m = re.fullmatch(r"(\()?(-?[\d.]+)%(\))?", c)
        if m:
            out.append(-float(m.group(2)) if m.group(1) else float(m.group(2)))
        elif c == "--":
            out.append(0.0)
    return out


def anchor(ls, after):
    if not after:
        return 0
    exact = [i for i, x in enumerate(ls) if x == after]      # a heading that is a whole line first, else the first line holding it
    return exact[0] if exact else next(i for i, x in enumerate(ls) if after.lower() in x.lower())


def rowline(p, labels, after=None, start=None):
    labels = (labels,) if isinstance(labels, str) else labels
    ls = lines(p)
    i0 = start if start is not None else anchor(ls, after)
    for i in range(i0, len(ls)):
        if ls[i].split("|")[0].strip() in labels:
            CHECK.setdefault(p, []).append(ls[i])
            return ls[i]
    raise AssertionError((p, labels, after))


def row(p, labels, after=None, n=None, start=None):
    v = cells(rowline(p, labels, after, start))
    assert n is None or len(v) >= n, (p, labels, v)
    return v


def published(acc):
    """The acceptance-time rule: accepted at or after 16:00 ET, the next trading day; otherwise that day."""
    r = FILINGS[acc]
    t = dt.datetime.fromisoformat(r[1].replace("Z", "+00:00")).astimezone(ET)
    day = t.date().isoformat()
    if t.hour >= 16 or day not in TDAYS:
        day = next(d for d in TDAYS if d > day)
    assert r[0] <= CUT, acc
    when = "after the close" if t.hour >= 16 else ("before the open" if (t.hour, t.minute) < (9, 30) else "during the session")
    return day, f"{t:%Y-%m-%d %H:%M} ET ({when})"


pct = lambda a, b: round(round((b / a - 1) * 100, 2), 1)


def total_row(p, heading, last_label):
    """The total under a small table: the row after its last labelled line ('Total | ...' or the bare figures)."""
    ls = lines(p)
    i = anchor(ls, heading)
    j = next(k for k in range(i, i + 8) if ls[k].split("|")[0].strip().startswith(last_label))
    CHECK.setdefault(p, []).append(ls[j + 1])
    return [num(c) for c in ls[j + 1].split("|") if c.strip() != "Total"]


# ── the filings ──────────────────────────────────────────────────────────────
F10, SPIN, TENK, PSPI = "0001193125-12-151117", "0001193125-12-200916", "0001534701-13-000006", "0001181431-13-064805"
RELS = [("Q2 2012", 2012, 2, "0001157523-12-004097"), ("Q3 2012", 2012, 3, "0001157523-12-005550"),
        ("Q4 2012", 2012, 4, "0001157523-13-000332"), ("Q1 2013", 2013, 1, "0001157523-13-002199"),
        ("Q2 2013", 2013, 2, "0001157523-13-003719"), ("Q3 2013", 2013, 3, "0001534701-13-000019")]
SOURCES = {}


def source(sid, acc, pattern, title):
    p = path(acc, pattern + ".rows.txt")
    day, filed = published(acc)
    name = os.path.basename(p).split("__")[1].replace(".rows.txt", "")
    SOURCES[sid] = {"published": day, "filed": filed, "title": title,
                    "url": f"https://www.sec.gov/Archives/edgar/data/{CIK}/{acc.replace('-', '')}/{name}.htm"}
    return p, day


f10, d_f10 = source("PSX1", F10, "EX-99.1__*", "Phillips 66 Form 10, Amendment No. 3, exhibit 99.1 (information statement)")
spin, d_spin = source("PSX2", SPIN, "EX-99.1__*", "Phillips 66 8-K, exhibit 99.1: press release of 2012-05-01 on the completed spin-off")
rel = {}
for i, (q, _, _, acc) in enumerate(RELS):
    sid = {0: "PSX3", 1: "PSX4", 2: "PSX5", 3: "PSX7", 4: "PSX8", 5: "PSX9"}[i]
    p2, day = source(sid, acc, "EX-99.2__*", f"Phillips 66 {q} earnings release and supplemental data (8-K, exhibits 99.1 and 99.2)")
    rel[q] = dict(sid=sid, p1=path(acc, "EX-99.1__*.rows.txt"), p2=p2, day=day)
tenk, d_tenk = source("PSX6", TENK, "10-K__*", "Phillips 66 FY2012 10-K")
pspi, d_pspi = source("PSX10", PSPI, "8-K__*", "Phillips 66 8-K of 2013-12-30: agreement to exchange Phillips Specialty Products Inc.")
SOURCES = dict(sorted(SOURCES.items(), key=lambda kv: int(kv[0][3:])))

# ── the Form 10's statements (2007-2011) ─────────────────────────────────────
Y5 = ("2011", "2010", "2009", "2008", "2007")
ser = lambda v, ys: dict(zip(ys, v))
f_rev = ser(row(f10, "Sales and other operating revenues", "SELECTED COMBINED FINANCIAL DATA OF PHILLIPS 66", 5), Y5)
f_ni = ser(row(f10, "Net income attributable to Phillips 66", "SELECTED COMBINED FINANCIAL DATA OF PHILLIPS 66", 5), Y5)
Y3 = Y5[:3]
STM = "Combined Statement of Income | Phillips 66"
f_pti = ser(row(f10, "Income before income taxes", STM, 3), Y3)
f_tax = ser(row(f10, "Provision for income taxes", STM, 3), Y3)
f_rev3 = ser(row(f10, "Sales and other operating revenues*", STM, 3), Y3)
assert all(f_rev[y] == f_rev3[y] for y in Y3)
f_prod = ser(row(f10, "Refinery production", start=next(i for i in range(anchor(lines(f10), "Operating Statistics"), 10**6)
                                                        if lines(f10)[i] == "Worldwide")), Y3)
f_sales = ser(total_row(f10, "Petroleum products sales volumes", "International"), Y3)
i_ = next(i for i, x in enumerate(lines(f10)) if x.startswith("International |") and "Petroleum products sales volumes" in
          " ".join(lines(f10)[i - 8:i]))
assert f_sales == ser([num(c) for c in lines(f10)[i_ + 1].split("|")], Y3)
f_chem = ser(total_row(f10, "CPChem Externally Marketed Sales Volumes", "Specialties"), Y3)
f_ocf = ser(row(f10, "Net Cash Provided by Operating Activities", STM, 3), Y3)
f_capex = ser(row(f10, "Capital expenditures and investments", STM, 3), Y3)
pro_forma_eps = row(f10, "Diluted", "Net Income Attributable to Phillips 66 Per Share of Common Stock (dollars)")[0]
SEG = "Analysis of Results by Operating Segment"


def groups(p, anchor_text, y1, y0):
    out = []
    for lab in ("R&M", "Midstream", "Chemicals", "Corporate and Other"):
        ls = lines(p)
        i0 = anchor(ls, anchor_text)
        r = cells(next(x for x in ls[i0:i0 + 24] if x.startswith(lab + " |")))
        CHECK[p].append(next(x for x in ls[i0:i0 + 24] if x.startswith(lab + " |")))
        out.append([lab, r[0], pct(r[1], r[0])])
    return out


g_f10 = groups(f10, SEG, 2011, 2010)
assert sum(x[1] for x in g_f10) == f_rev["2011"]

# ── the releases ─────────────────────────────────────────────────────────────
KEEP = "no release, 10-Q or 10-K guides revenue, earnings or a margin in numbers"
WORDS = {   # numbers a release states about the period ahead that are not a guide of revenue, EPS or a margin: shown only
    "Q2 2012": ("The company expects Corporate and Other costs to be approximately $250 million for the second half of 2012, excluding any "
                 "remaining repositioning costs."),
    "Q4 2012": ("Phillips 66 expects to process more than 200,000 barrels per day of domestic shale crude in 2013, an increase from the 2012 "
                 "average of 112,000 barrels per day."),
    "Q1 2013": ("Over the next twelve months, the company expects to process an additional 150,000 barrels per day of low-cost North American "
                 "crude oil as a result of these efforts.")}


def derived(r):
    m = lambda a, b: a / b * 100
    return {"sales_b": round(r["ns_m"] / 1000, 4), "sales_pct": pct(r["ns_prior_m"], r["ns_m"]),
            "prod_pct": pct(r["prod_prior"], r["prod"]), "products_pct": pct(r["products_prior"], r["products"]),
            "chem_pct": pct(r["chem_prior"], r["chem"]), "pretax_margin": round(m(r["pti_m"], r["ns_m"]), 2),
            "pretax_margin_bp": round((m(r["pti_m"], r["ns_m"]) - m(r["pti_prior_m"], r["ns_prior_m"])) * 100, 1)}


def quarter_raw(q, fy, qn, p2):
    """A quarter and its year-ago quarter from the release's own supplemental data (last year's four quarters and total, then this
    year's quarters to date and total)."""
    c, y = 5 + qn - 1, qn - 1
    ls = lines(p2)
    assert ls[anchor(ls, "CONSOLIDATED INCOME STATEMENT") + 2] == f"{fy - 1} | {fy}", (q, ls[anchor(ls, "CONSOLIDATED INCOME STATEMENT") + 2])
    get = lambda lab, after=None: row(p2, lab, after, c + 1)
    # worldwide refined products production: the total under the last "Worldwide ... Equity Affiliates" heading
    k = [i for i, x in enumerate(ls) if x.startswith("Worldwide") and "Equity Affiliates" in x][-1]
    prod = row(p2, "Total", start=k, n=c + 1)
    old = any(x == "Petroleum Products Sales (MB/D)" for x in ls)
    head = "Petroleum Products Sales (MB/D)" if old else "Marketing Petroleum Products Sales (MB/D)"
    k = ls.index(head)
    k = next(i for i in range(k, k + 20) if ls[i] == ("Worldwide" if old else "Worldwide Marketing"))
    products = row(p2, "Total", start=k, n=c + 1)
    chem = total_row(p2, "Externally Marketed Sales Volumes (MM Lbs)", "Specialties")
    ns, pti = get("Sales and other operating revenues*"), get("Income before income taxes")
    ni = get("Net Income Attributable to Phillips 66")
    eps, sh = get("Diluted", "Per Share of Common Stock"), get("Diluted", "Average Common Shares Outstanding")
    r = {"ns_m": ns[c], "ns_prior_m": ns[y], "pti_m": pti[c], "pti_prior_m": pti[y], "ni_m": ni[c], "eps_q": eps[c], "eps_q_prior": eps[y],
         "dil_sh_m": round(sh[c] / 1000, 3), "prod": prod[c], "prod_prior": prod[y], "products": products[c], "products_prior": products[y],
         "chem": chem[c], "chem_prior": chem[y]}
    assert abs(r["ni_m"] / r["dil_sh_m"] - r["eps_q"]) < 0.02, (q, r)
    label = "petroleum products sales" if old else "marketing petroleum products sales"
    return r, label


prints = []
for q, fy, qn, _ in RELS:
    x = rel[q]
    r, label = quarter_raw(q, fy, qn, x["p2"])
    adj = row(x["p1"], ("Adjusted earnings per share of common stock (dollars)", "Adjusted earnings per share of common stock (dollars)*"))
    gaap = row(x["p1"], ("Earnings per share of common stock (dollars)", "Earnings per share of common stock (dollars)*"))
    assert gaap[0] == r["eps_q"], (q, gaap, r["eps_q"])
    nq = f"Q{qn % 4 + 1} {fy + (qn == 4)}"
    guide = {"fy": fy + (qn == 4), "eps": None, "none_given": KEEP}
    if q in WORDS:
        guide["shown_only"] = quote(x["p1"], WORDS[q])
    p = {"quarter": q, "fy": fy, "q": qn, "published": x["day"], "source": x["sid"], "release": x["day"],
         "release_time": SOURCES[x["sid"]]["filed"] + "; the webcast at 11 a.m. EDT or EST that day", "raw": r, "products_label": label,
         "eps_adjusted": adj[0], **derived(r), "shares_note": "the quarter's average diluted shares, as the release prints them",
         "next_print": f"{nq} results (the release date was not yet public)", "guide": guide}
    prints.append(p)

# the quarter before the first release, from that release's own supplemental data: display only (the first print's "went from")
r1, _ = quarter_raw("Q2 2012", 2012, 1, rel["Q2 2012"]["p2"])
prints[0]["prior_quarter"] = {"quarter": "Q1 2012", "prod_pct": derived(r1)["prod_pct"]}

# full year 2011 in the first release, and full year 2012 in the Q4 release
s2 = rel["Q2 2012"]["p2"]
eps11 = row(s2, "Diluted", "Per Share of Common Stock")[4]
ni11 = row(s2, "Net Income Attributable to Phillips 66")[4]
sh11 = row(s2, "Diluted", "Average Common Shares Outstanding")[4] / 1000
assert ni11 == f_ni["2011"] and abs(ni11 / sh11 - eps11) < 0.01 and row(s2, "Sales and other operating revenues*")[4] == f_rev["2011"]
items11 = row(s2, "Total Phillips 66", "SPECIAL ITEMS INCLUDED IN INCOME FROM CONTINUING OPERATIONS")[4]
gain11 = row(s2, "Gain (loss) on asset sales", "SPECIAL ITEMS INCLUDED")[4]


def one_off(y, ni, charges, benefits, eps, src, items):
    """The AAPL FY2002 test (listed one-offs that depress a year) and its AVGO mirror (benefits), on net amounts after tax."""
    core = ni + charges - benefits           # the year's income without the listed items
    distorted = (charges > benefits and ni < core / 2) or (benefits > charges and ni > 2 * core)
    return {"fy": int(y), "net_income_m": ni, "listed_charges_m": charges, "listed_benefits_m": benefits, "items_m": items, "eps_gaap": eps,
            "core_m": round(core, 1), "distorted": distorted, "kept": not distorted, "source": src}


p5 = rel["Q4 2012"]
ls5 = lines(p5["p1"])
ae = row(p5["p1"], "Adjusted earnings per share of common stock (dollars)*", "Consolidated")
ge = row(p5["p1"], "Earnings per share of common stock (dollars)*", "Consolidated")
adj12, adj11, gaap12, gaap11 = ae[1], ae[3], ge[1], ge[3]
assert gaap11 == eps11
en = row(p5["p1"], "Earnings (loss)", "Consolidated")
an = row(p5["p1"], "Adjusted earnings", "Consolidated")
c12 = lambda lab: row(p5["p2"], lab, None, 10)[9]
c11 = lambda lab: row(p5["p2"], lab, None, 10)[4]
ns12, pti12, ni12 = c12("Sales and other operating revenues*"), c12("Income before income taxes"), c12("Net Income Attributable to Phillips 66")
tax12 = c12("Provision for income taxes")
sh12 = row(p5["p2"], "Diluted", "Average Common Shares Outstanding")[9] / 1000
assert en[1] == ni12 and ns12 == row(tenk, "Sales and other operating revenues*", "Consolidated Statement of Income | Phillips 66")[0]
SPECIAL = ("each release's table lists the special items it removes by name (gains and losses on asset sales, impairments, canceled projects, "
           "severance, claims and settlements, early debt retirement, repositioning costs and taxes, hurricane costs): one-off events, "
           "no amortization, inventory or mark-to-market line")
prints[2]["fy_actual"] = {
    "fy": 2012, "eps": adj12, "eps_gaap": gaap12, "revenue_m": ns12, "revenue_prior_m": c11("Sales and other operating revenues*"),
    "net_income_m": ni12, "diluted_shares_m": round(sh12, 3), "pretax_margin": round(pti12 / ns12 * 100, 2), "tax_rate": round(tax12 / pti12, 4),
    "sales_growth": pct(c11("Sales and other operating revenues*"), ns12),
    "one_off_test": one_off("2012", ni12, an[1] - ni12, 0, gaap12, p5["sid"], "the release's special items, net after tax"),
    "excluded": False, "restates_eps": {"2011": adj11},
    "note": (f"the company's full-year adjusted EPS, ${adj12:.2f} for 2012 (GAAP ${gaap12:.2f}) and ${adj11:.2f} for 2011 (GAAP ${gaap11:.2f}), "
             f"the first per-share figures without the special items for whole years; {SPECIAL}")}

# ── the FY2012 10-K ──────────────────────────────────────────────────────────
K5 = ("2012", "2011", "2010", "2009", "2008")
IT6 = "Item 6. SELECTED FINANCIAL DATA"
k_rev = ser(row(tenk, "Sales and other operating revenues", IT6, 5), K5)
k_ni = ser(row(tenk, "Net income attributable to Phillips 66", IT6, 5), K5)
k_eps = ser(row(tenk, "Diluted", IT6, 5), K5)
assert k_eps["2012"] == gaap12 and k_eps["2011"] == gaap11 and all(k_rev[y] == f_rev[y] and k_ni[y] == f_ni[y] for y in K5[1:])
KS = "Consolidated Statement of Income | Phillips 66"
k_pti = row(tenk, "Income before income taxes", KS)[0]
k_tax = row(tenk, "Provision for income taxes", KS)[0]
k_sh = row(tenk, "Diluted", "Average Common Shares Outstanding (in thousands)**")[0] / 1000
assert (k_pti, k_tax, round(k_sh, 3)) == (pti12, tax12, round(sh12, 3))
k_ocf, k_capex = row(tenk, "Net Cash Provided by Operating Activities", KS)[0], row(tenk, "Capital expenditures and investments", KS)[0]
g_k = groups(tenk, SEG, 2012, 2011)
assert sum(x[1] for x in g_k) == k_rev["2012"]
q10 = quote(tenk, "2010 earnings included a $1,174 million after-tax impairment of our formerly owned Wilhelmshaven Refinery (WRG) in Germany")
q10g = quote(tenk, "compared with 2010 gains of $118 million after tax")
q10f = quote(f10, "a $29 million after-tax impairment resulting from our decision to end participation in the Yanbu Refinery Project")
q09 = quote(f10, "the 2009 recognition of an $88 million after-tax benefit, which resulted from a DCP Midstream subsidiary converting "
                 "subordinated units to common units")
tests_k = {
    "2008": one_off("2008", k_ni["2008"], 0, 0, k_eps["2008"], "PSX6", "none listed: no filing's discussion covers 2008"),
    "2009": one_off("2009", k_ni["2009"], 0, 88, k_eps["2009"], "PSX1", q09),
    "2010": one_off("2010", k_ni["2010"], 1174 + 29, 118, k_eps["2010"], "PSX6", f"{q10}; {q10g}; {q10f} (Form 10)"),
    "2011": one_off("2011", ni11, 0, items11, eps11, "PSX3", "special items after tax, net, a benefit"),
    "2012": prints[2]["fy_actual"]["one_off_test"]}
assert [y for y, t in tests_k.items() if not t["kept"]] == ["2010"], tests_k
x10 = tests_k["2010"]

per = lambda y, rev, ni, eps, pf=None, who="Phillips 66 (to 2012-04-30 the combined downstream businesses of ConocoPhillips)": {"issuer": who,
                                        "start": f"{y}-01-01", "end": f"{y}-12-31", "months": 12, "revenue_m": rev, "net_income_m": ni,
                                        "eps_diluted": eps, "eps_pro_forma": pf}
b = lambda d, ys: {y: round(d[y] / 1000, 4) for y in ys}
Q_COMM = ("Our operating results and our future rate of growth are exposed to the effects of changing commodity prices and refining and "
           "petrochemical margins.")
Q_COMP = ("The refining and marketing industry is highly competitive with respect to both feedstock supply and refined product markets.")
common = dict(share_basis=quote(tenk, "625.3 million shares of our common stock were distributed to ConocoPhillips stockholders"))
base11 = {
    "revenue_usd_b": b(f_rev, sorted(Y5)), "prev_fy_pretax_margin": round(f_pti["2011"] / f_rev["2011"] * 100, 2), "check_year": 2011,
    "tax_rate": round(f_tax["2011"] / f_pti["2011"], 4), "prev_fy_sales_growth": pct(f_rev["2010"], f_rev["2011"]),
    "fcf_b": round((f_ocf["2011"] + f_capex["2011"]) / 1000, 3), "fcf_label": "FY11", "groups": g_f10,
    "groups_basis": "2011 sales and other operating revenues by segment (the Form 10's segment note)", "diluted_shares_m": {},
    "revenue_note": "sales and other operating revenues, excise taxes in, the Form 10's selected data (2007-2011)",
    "shares_note": "every year to 2011 carries the shares distributed on 2012-04-30, assumed outstanding: not a count, so no net buyback "
                   "(the PM, PYPL and ABBV reading)",
    "words_from": "Form 10, Amendment No. 3 (PSX1)",
    "why_quotes": [quote(f10, Q_COMM), quote(f10, Q_COMP), quote(f10, "The chemicals and plastics industry is mainly a commodity-based "
                                             "industry where the margins for key products are based on market factors over which CPChem "
                                             "has little or no control.")],
    "energy_quote": quote(f10, "Renewable fuels and alternative energy mandates could reduce demand for refined products.")}
vint = [
    {"published": d_f10, "source": "PSX1", "kind": "Form 10", "fy_label": "FY11",
     "periods": {y: per(y, f_rev[y], f_ni[y], None, pro_forma_eps if y == "2011" else None,
                         "the combined downstream businesses of ConocoPhillips, to be Phillips 66") for y in sorted(Y5)},
     "eps_normalized": {}, "eps_gaap": {}, "eps_excluded": {}, "one_off_tests": {},
     "normalization": "no historical earnings per share: a pro forma 2011 figure only, on ConocoPhillips' share count adjusted for the "
                      "distribution ratio (unused)", **{**base11, "shares_note": "no share count of its own"}},
    {"published": rel["Q2 2012"]["day"], "source": "PSX3", "kind": "Form 10 statements with the first release's 2011 EPS", "fy_label": "FY11",
     "also_sources": ["PSX1"], "periods": {**{y: per(y, f_rev[y], f_ni[y], None) for y in sorted(Y5)[:-1]}, "2011": per("2011", f_rev["2011"], ni11, eps11)},
     "eps_normalized": {"2011": eps11}, "eps_gaap": {"2011": eps11}, "eps_excluded": {}, "one_off_tests": {"2011": tests_k["2011"]},
     "normalization": f"GAAP diluted EPS of 2011 on the shares distributed, as the Q2 2012 release's supplemental data prints it; the company "
                      f"lists that year's special items in dollars only (a net benefit of ${items11:,.0f}M after tax, ${gain11:,.0f}M of it asset "
                      f"sales), no per-share figure without them for the whole year, so GAAP stands", **base11}]
rev_k = {**{"2007": f_rev["2007"]}, **k_rev}
vint.append(
    {"published": d_tenk, "source": "PSX6", "kind": "10-K", "fy_label": "FY12", "also_sources": ["PSX5", "PSX1"],
     "periods": {y: per(y, k_rev[y], k_ni[y], k_eps[y]) for y in sorted(K5)},
     "eps_normalized": {"2008": k_eps["2008"], "2009": k_eps["2009"], "2011": adj11, "2012": adj12},
     "eps_gaap": {y: k_eps[y] for y in sorted(K5)},
     "eps_excluded": {"2010": f"GAAP ${k_eps['2010']:.2f}: listed one-off items of ${x10['listed_charges_m'] - x10['listed_benefits_m']:,.0f}M after tax, net (the "
                              f"Wilhelmshaven Refinery impairment first), exceed the year's ${k_ni['2010']:,.0f}M of net income, and no "
                              f"figure without them is published"},
     "one_off_tests": tests_k, "revenue_usd_b": b(rev_k, sorted(rev_k)), "prev_fy_pretax_margin": round(k_pti / k_rev["2012"] * 100, 2),
     "check_year": 2012, "tax_rate": round(k_tax / k_pti, 4), "prev_fy_sales_growth": pct(k_rev["2011"], k_rev["2012"]),
     "fcf_b": round((k_ocf + k_capex) / 1000, 3), "fcf_label": "FY12", "groups": g_k,
     "groups_basis": "2012 sales and other operating revenues by segment (the FY2012 10-K's segment note)",
     "diluted_shares_m": {"2012": round(k_sh, 3)},
     "revenue_note": "sales and other operating revenues, excise taxes in: the FY2012 10-K's selected data (2008-2012), the Form 10's (2007)",
     "shares_note": "2012 is the first year with a share count of the company's own; the years before carry the shares distributed (one "
                    "count: no net buyback yet)",
     "normalization": f"diluted EPS: the company's adjusted figures for 2011 (${adj11:.2f}; GAAP ${gaap11:.2f}) and 2012 (${adj12:.2f}; GAAP "
                      f"${gaap12:.2f}), which leave out named special items (Q4 2012 release); GAAP for 2008 and 2009, on the shares "
                      f"distributed, as the 10-K prints them",
     "words_from": "FY2012 10-K (PSX6)",
     "why_quotes": [quote(tenk, Q_COMM), quote(tenk, Q_COMP), quote(tenk, "The chemicals and plastics industry is mainly a commodity-based "
                                               "industry where the margins for key products are based on market factors.")],
     "energy_quote": quote(tenk, "Renewable fuels, alternative energy mandates and energy conservation efforts could reduce demand for "
                                 "refined products."), **common})

# ── dividends, repurchase programs, the PSPI agreement ───────────────────────
dq = lambda q, s: quote(rel[q]["p1"], s)
dividends = [
    {"published": rel["Q2 2012"]["day"], "source": "PSX3", "quarterly": 0.20, "annual": 0.80, "note": "the first dividend",
     "quote": dq("Q2 2012", "Phillips 66’s Board of Directors has declared a $0.20 per share dividend, which is payable in the third quarter.")},
    {"published": rel["Q3 2012"]["day"], "source": "PSX4", "quarterly": 0.25, "annual": 1.00, "note": "up 25 percent",
     "quote": dq("Q3 2012", "Phillips 66’s Board of Directors declared a $0.25 per share dividend payable in the fourth quarter")},
    {"published": rel["Q4 2012"]["day"], "source": "PSX5", "quarterly": 0.3125, "annual": 1.25, "note": "the 2013 rate the board approved",
     "quote": dq("Q4 2012", "Phillips 66’s board of directors approved a 25 percent increase in the company’s annual dividend rate, raising it "
                            "to $1.25 per share for 2013.")},
    {"published": rel["Q3 2013"]["day"], "source": "PSX9", "quarterly": 0.39, "annual": 1.56, "note": "up 25 percent",
     "quote": dq("Q3 2013", "in October declared a $0.39 per share dividend payable in the fourth quarter")}]
quote(path("0001534701-13-000003", "8-K__*.rows.txt"), "a regular quarterly dividend of 31.25 cents per share payable on March 1, 2013")
programs = [
    {"published": rel["Q2 2012"]["day"], "source": "PSX3", "text": "a repurchase plan of up to $1.0 billion approved with the Q2 2012 results",
     "quote": dq("Q2 2012", "Phillips 66’s Board of Directors has approved the repurchase of up to $1.0 billion of its outstanding common shares.")},
    {"published": rel["Q4 2012"]["day"], "source": "PSX5", "text": "a repurchase program raised to $2.0 billion ($356 million used in 2012)",
     "quote": dq("Q4 2012", "The board of directors also approved an additional $1.0 billion of share repurchases, increasing the total "
                            "repurchase program to $2.0 billion.")},
    {"published": rel["Q2 2013"]["day"], "source": "PSX8", "text": "another $1.0 billion of repurchases authorized beside the $2.0 billion program",
     "quote": dq("Q2 2013", "Phillips 66’s board of directors has authorized $1.0 billion of additional share repurchases.")}]
quote(rel["Q4 2012"]["p1"], "repurchased 7.6 million shares of common stock totaling $356 million")
deals = [{"published": d_pspi, "source": "PSX10", "deal": "Phillips Specialty Products Inc. (PSPI)", "status": "agreed",
          "quote": quote(pspi, "Phillips 66 will exchange all of its common stock in Phillips Specialty Products Inc. (\"PSPI\") for "
                               "approximately 19 million shares of Phillips 66 common stock owned by Berkshire Hathaway.")}]

for p in (f10, tenk):
    assert not re.search(r"\bcloud\b", " ".join(lines(p)), re.I) and not re.search(r"\bcyclical", " ".join(lines(p)), re.I), p
CLOUD = "out of scope: its scope names on-premise hardware, storage, databases and data-center outsourcing, and the {} contains no word 'cloud'"
theme_reads = [{"theme": "CLOUD", "published": d_f10, "source": "PSX1", "reading": CLOUD.format("Form 10")},
               {"theme": "CLOUD", "published": d_tenk, "source": "PSX6", "reading": CLOUD.format("FY2012 10-K")}]

# ── rule T over the years the filings public on the first buildable date report (the Form 10; its 2011 is the release's 2011) ──
def rt(vals, unit, unit_name):
    v = sorted(vals.values())
    n = len(v)
    med = v[n // 2] if n % 2 else (v[n // 2 - 1] + v[n // 2]) / 2
    r = lambda x: math.floor(x / unit + 0.5) * unit
    return {"unit": unit, "unit_name": unit_name, "lower_is_better": False, "values": vals, "source": "PSX1",
            "thresholds": {"BEAR": r(v[0] + (v[0] - med)), "BASE": r(v[0]), "BULL": r(med), "XBULL": r(v[-1])}}


g_ = lambda d, ys: {y: round((d[y] / d[str(int(y) - 1)] - 1) * 100, 2) for y in ys}
mg = {y: f_pti[y] / f_rev[y] * 100 for y in Y3}
rule_t = {"prod": rt(g_(f_prod, ("2010", "2011")), 1, "%"), "products": rt(g_(f_sales, ("2010", "2011")), 1, "%"),
          "revenue": rt(g_(f_rev, ("2008", "2009", "2010", "2011")), 1, "%"), "chem": rt(g_(f_chem, ("2010", "2011")), 1, "%"),
          "pretax_margin": rt({y: round((mg[y] - mg[str(int(y) - 1)]) * 100, 1) for y in ("2010", "2011")}, 10, "bp")}

listing = {"first_trading_day": "2012-05-01", "exchange": "NYSE", "symbol": "PSX", "source": "PSX2", "published": d_spin,
           "quote": quote(spin, "Phillips 66 begins regular trading on the New York Stock Exchange this morning under the ticker symbol PSX."),
           "distribution_quote": quote(spin, "After the market closed yesterday, shareholders of ConocoPhillips received one share of Phillips 66 "
                                             "common stock for every two shares of ConocoPhillips common stock held as of the April 16 record date."),
           "when_issued_from": "2012-04-12"}
quote(tenk, "May 1, 2012, the date on which our stock began trading \"regular-way\" on the NYSE")
adds_nothing = [
    "the Form 10 as filed on 2011-11-14 and its amendments No. 1 and 2 (superseded by No. 3)",
    "8-K 2012-04-17 (directors), 8-K 2012-05-02 beyond its press release (the separation agreements, the receivables facility), 8-K 2012-05-10 (a director)",
    "10-Q for Q1 2012 (2012-05-16): combined statements without earnings per share, a dividend expected but not declared",
    "8-K 2012-11-02: the Form 10's audited statements with a guarantor note added, no other change and no earnings per share",
    "S-3ASR 2012-05-01 and 2012-11-05, S-4 2012-11-05 and its prospectus (the exchange of the notes)",
    "8-K 2013-02-12 (the record date of the dividend; the rate is the one the Q4 2012 release states)",
    "8-K 2013-05-09 (votes), 8-K 2013-11-11 (the severance plan)",
    "the five other 10-Qs of 2012-2013: filed after their releases, the same figures; read for guides and dividends"]
sheet = {
    "_doc": "Dated fact sheet for PSX (Phillips 66), generated by retro/generators/psx/gen_psx.py from the filings; every value carries its "
            "source and publication date. Rules and calls: retro/README.md, \"PSX\". Never edit by hand; a later batch appends with its own generator.",
    "ticker": "PSX", "company": "Phillips 66",
    "price_basis": "Yahoo's close as traded (no split or distribution of shares recorded); the when-issued days before the listing are not read",
    "series_start": "2012-04-12", "listing": listing, "sources": SOURCES, "history_vintages": vint, "restatements": [], "prints": prints,
    "guide_words": [], "guides": [], "dividends": dividends, "buyback_programs": programs, "events": [], "splits": [], "distributions": [],
    "company_names": [], "theme_reads": theme_reads, "deals": deals, "adds_nothing": adds_nothing, "rule_t": rule_t}
out = A.out or os.path.join(REPO, "retro", "facts", "PSX.json")
with open(out, "w", encoding="utf-8") as fh:
    json.dump(sheet, fh, ensure_ascii=False, indent=1)
    fh.write("\n")
ck = A.checklist or os.path.join(SP, "checklist_psx.json")
with open(ck, "w", encoding="utf-8") as fh:
    json.dump({p: sorted(set(v)) for p, v in CHECK.items()}, fh, ensure_ascii=False, indent=1)
print(f"{out}: {len(SOURCES)} sources, {len(vint)} vintages, {len(prints)} prints; {ck}: {sum(len(set(v)) for v in CHECK.values())} strings")
