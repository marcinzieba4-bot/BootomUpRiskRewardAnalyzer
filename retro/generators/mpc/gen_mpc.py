#!/usr/bin/env python3
"""Generate retro/facts/MPC.json (Marathon Petroleum Corporation, CIK 1510295, NYSE: MPC) for 2011-2013 from the filings.

The discipline of the other generators (retro/README.md, "MPC"): each figure from its own row by label, each quoted sentence asserted
present in its own filing, every derived figure (growth rate, margin, one-off test, rule-T value) computed here, never typed, and a
verbatim checklist written. Marathon Petroleum became an independent company when Marathon Oil distributed its shares on 2011-06-30;
regular-way trading began on 2011-07-01. The sheet holds: the Form 10's last amendment (No. 5: combined statements without historical
earnings per share, a pro forma 2010 figure only, unused); the S-4 of 2011-09-21, whose selected data is the first filing with full
years of EPS (2006-2010) on the shares distributed; the ten earnings releases of August 2011 to October 2013; the FY2011 and FY2012
10-Ks; the dividends and repurchase programs the filings state; the MPLX offering and the Galveston Bay purchase; the filings' own words
for the durability call; and the rule-T values of the filings public on the first buildable date (2011-09-23). Run:

    python3 retro/tools/edgar.py index 1510295 <dir>
    python3 retro/tools/edgar.py fetch 1510295 <dir> --from 2011-01-01 --to 2013-12-31 --forms 10-12B 10-12B/A 8-K 8-K/A 10-K 10-K/A 10-Q S-4 424B3 S-3ASR
    python3 -I retro/generators/mpc/gen_mpc.py --filings <dir> [--out retro/facts/MPC.json]
    python3 -I retro/tools/verbatim.py <dir>/checklist_mpc.json

Later ranges (2014-2017 on) append with their own gen_mpc_<range>.py, asserting this sheet's facts unchanged: the lists are ordered by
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
_ap.add_argument("--out", help="fact sheet to write (default retro/facts/MPC.json)")
_ap.add_argument("--checklist", help="verbatim checklist to write (default <filings>/checklist_mpc.json)")
A = _ap.parse_args()
SP = os.path.abspath(A.filings)
sys.path.insert(0, os.path.join(REPO, "retro"))
import retro_tool  # noqa: E402

ET = ZoneInfo("America/New_York")
CUT = "2013-12-31"
CIK = 1510295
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


# ── the filings ──────────────────────────────────────────────────────────────
F10, SPIN, S4 = "0001193125-11-151775", "0001193125-11-179960", "0001193125-11-253290"
Q211Q, K11, K12 = "0001193125-11-216086", "0001193125-12-088690", "0001193125-13-084698"
ASR, BP = "0001193125-12-043826", "0001193125-12-417932"
RELS = [("Q2 2011", 2011, 2, "0001193125-11-205577"), ("Q3 2011", 2011, 3, "0001193125-11-289701"),
        ("Q4 2011", 2011, 4, "0001193125-12-033274"), ("Q1 2012", 2012, 1, "0001193125-12-198426"),
        ("Q2 2012", 2012, 2, "0001193125-12-324088"), ("Q3 2012", 2012, 3, "0001193125-12-445175"),
        ("Q4 2012", 2012, 4, "0001193125-13-029049"), ("Q1 2013", 2013, 1, "0001193125-13-184298"),
        ("Q2 2013", 2013, 2, "0001193125-13-313859"), ("Q3 2013", 2013, 3, "0001193125-13-419601")]
R = {q: acc for q, _, _, acc in RELS}
ORDER = [   # the source ids follow the dates of publication
    (F10, "EX-99.1__*", "Marathon Petroleum Form 10, Amendment No. 5, exhibit 99.1 (information statement)"),
    (SPIN, "8-K__*", "Marathon Petroleum 8-K of 2011-07-01: the completed spin-off"),
    (R["Q2 2011"], "EX-99.1__*", None), (Q211Q, "10-Q__*", "Marathon Petroleum 10-Q for Q2 2011"),
    (S4, "S-4__*", "Marathon Petroleum S-4 of 2011-09-21 (exchange of the notes)"), (R["Q3 2011"], "EX-99.1__*", None),
    (R["Q4 2011"], "EX-99.1__*", None), (ASR, "8-K__*", "Marathon Petroleum 8-K of 2012-02-07: accelerated share repurchase agreement"),
    (K11, "10-K__*", "Marathon Petroleum FY2011 10-K"), (R["Q1 2012"], "EX-99.1__*", None), (R["Q2 2012"], "EX-99.1__*", None),
    (BP, "8-K__*", "Marathon Petroleum 8-K of 2012-10-09: agreement to purchase BP's Texas City refinery and related assets"),
    (R["Q3 2012"], "EX-99.1__*", None), (R["Q4 2012"], "EX-99.1__*", None), (K12, "10-K__*", "Marathon Petroleum FY2012 10-K"),
    (R["Q1 2013"], "EX-99.1__*", None), (R["Q2 2013"], "EX-99.1__*", None), (R["Q3 2013"], "EX-99.1__*", None)]
SOURCES, SID, P, DAY = {}, {}, {}, {}
for n, (acc, pattern, title) in enumerate(ORDER, 1):
    p = path(acc, pattern + ".rows.txt")
    day, filed = published(acc)
    name = os.path.basename(p).split("__")[1].replace(".rows.txt", "")
    title = title or f"Marathon Petroleum {next(q for q in R if R[q] == acc)} earnings release (8-K, exhibit 99.1)"
    SOURCES[f"MPC{n}"] = {"published": day, "filed": filed, "title": title,
                          "url": f"https://www.sec.gov/Archives/edgar/data/{CIK}/{acc.replace('-', '')}/{name}.htm"}
    SID[acc], P[acc], DAY[acc] = f"MPC{n}", p, day
assert [s["published"] for s in SOURCES.values()] == sorted(s["published"] for s in SOURCES.values())
f10, s4, k11, k12 = P[F10], P[S4], P[K11], P[K12]
ser = lambda v, ys: dict(zip(ys, v))
yrs = lambda a, b: tuple(str(y) for y in range(a, b - 1, -1))
b_ = lambda d, ys: {y: round(d[y] / 1000, 4) for y in sorted(ys)}


def at(p, start_re, nth=-1, lo=0):
    """The index of the nth line (the last by default) that starts with the pattern."""
    hits = [i for i, x in enumerate(lines(p)) if i >= lo and re.match(start_re, x)]
    assert hits, (p, start_re)
    return hits[nth]


def take(p, i, n):
    """The numeric cells of line i (at least n), the line kept in the checklist."""
    CHECK.setdefault(p, []).append(lines(p)[i])
    v = cells(lines(p)[i])
    assert len(v) >= n, (p, lines(p)[i])
    return v


# ── the Form 10 (2008-2010 statements and statistics) and the S-4's selected data (2006-2010) ──
Y3 = yrs(2010, 2008)
stm = at(f10, r"Sales and other operating revenues \(including consumer excise taxes\) \| 62,387 \| 45,461 \| 62,895", 0)
f_ns, f_rel = take(f10, stm, 3), take(f10, stm + 1, 3)
assert lines(f10)[stm + 1].startswith("Sales to related parties")
f_rev3 = ser([a + b for a, b in zip(f_ns, f_rel)], Y3)
f_pti = ser(row(f10, "Income before income taxes", start=stm, n=3), Y3)
f_tax = ser(row(f10, "Provision for income taxes", start=stm, n=3), Y3)
run = at(f10, r"Refinery Runs \(thousands of barrels per day\)", 0)
f_thru = ser(take(f10, at(f10, r"Total \|", 0, run), 3), Y3)
f_gal = ser(take(f10, at(f10, r"Gasoline & distillates sales \(millions of gallons\)", 0, run), 3), Y3)
f_pipe = ser(take(f10, at(f10, r"Total \|", 0, at(f10, r"Pipeline Barrels Handled \(thousands", 0, run)), 3), Y3)
run1 = at(f10, r"Refinery Runs \(thousands of barrels per day\)")            # the first quarter of 2011 (the Form 10's last table)
assert run1 > run
q1_thru = take(f10, at(f10, r"Total \|", 0, run1), 2)
pro_forma_eps = row(f10, "Diluted", start=at(f10, r"Pro forma earnings per share", -1), n=1)[0]
Y5 = yrs(2010, 2006)
sel = at(s4, r"SELECTED HISTORICAL CONSOLIDATED FINANCIAL DATA", 0)
s5 = lambda lab: ser(row(s4, lab, start=sel, n=7)[2:7], Y5)          # after the two six-month columns
s_rev, s_ni, s_eps = s5("Revenues"), s5("Net income"), s5("Net income per share — diluted (1)")
s_ocf, s_capex = s5("Net cash provided by operating activities"), s5("Additions to property, plant and equipment")
assert all(s_rev[y] == f_rev3[y] for y in Y3)


def segments(p, rx, total, y):
    """Revenues from customers by segment (intersegment left out): this year's and last year's columns of the segment note."""
    i = [k for k, x in enumerate(lines(p)) if re.match(rx, x) and len(cells(x)) == 4][:2]
    a, b = take(p, i[0], 4), take(p, i[1], 4)
    assert sum(a[:3]) == a[3] and sum(b[:3]) == b[3] and abs(a[3] - total) <= 2, (y, a, total)
    return [[n, a[k], pct(b[k], a[k])] for k, n in enumerate(("Refining & Marketing", "Speedway", "Pipeline Transportation"))]


g10 = segments(f10, r"Total revenues \|", s_rev["2010"], 2010)

# ── the releases ─────────────────────────────────────────────────────────────
KEEP = "no release, 10-Q or 10-K guides a year's revenue, earnings or margin in numbers"
WORDS = {   # numbers a release states about the period ahead that are not a guide of revenue, EPS or a margin: shown only
    "Q4 2011": "completion of DHOUP, which represents $370 million of our planned $1.4 billion of capital spending in 2012",
    "Q4 2012": "Capital expenditures of $1.6 billion authorized for 2013, excluding Galveston Bay purchase price"}
GB = ("throughputs and revenues hold the Galveston Bay refinery from its purchase on 2013-02-01, the year-ago quarter does not "
      "(growth as reported)")

MN = ("the year-ago quarter holds the Minnesota refinery and stores sold in December 2010, the quarter does not (growth as reported)")
for q_, s_ in (("Q2 2011", "the 166 convenience stores and 67 franchise convenience stores that were part of the December 2010 sale of our Minnesota refinery and related assets"),
               ("Q4 2011", "166 convenience stores that were part of the Dec. 1, 2010 Minnesota asset disposition")):
    quote(P[R[q_]], s_)


def derived(r):
    m = lambda a, b: a / b * 100
    return {"sales_b": round(r["ns_m"] / 1000, 4), "sales_pct": pct(r["ns_prior_m"], r["ns_m"]),
            "thru_pct": pct(r["thru_prior"], r["thru"]), "gallons_pct": pct(r["gallons_prior"], r["gallons"]),
            "pipe_pct": pct(r["pipe_prior"], r["pipe"]), "pretax_margin": round(m(r["pti_m"], r["ns_m"]), 2),
            "pretax_margin_bp": round((m(r["pti_m"], r["ns_m"]) - m(r["pti_prior_m"], r["ns_prior_m"])) * 100, 1)}


def release(p, off=0):
    """A quarter (off=0) or, in a Q4 release, the full year (off=2), with the year before it, from the release's own tables."""
    g = lambda i: take(p, i, off + 2)[off:off + 2]
    s = at(p, r"Sales and other operating revenues ?\(including consumer excise taxes\) \|")
    assert lines(p)[s + 1].startswith("Sales to related parties |")
    ns, sr = g(s), g(s + 1)
    pti = g(at(p, r"Income (\(loss\) )?before income taxes \|", 0, s))
    tax = g(at(p, r"Provision (\(benefit\) )?for income taxes \|", 0, s))
    top = [x for x in range(s) if re.match(r"(Net income|Earnings) ?(\(loss\) )?(– )?per diluted share \|", lines(p)[x])]
    eps = g(top[0])
    sh = g(at(p, r"Weighted average shares – diluted(\(a\))? \|", 0))
    ni = g(at(p, r"(Net income|Earnings)( \(loss\))?(\(a\))? \|", 0))
    adj = [x for x in range(s) if re.match(r"Adjusted (net income|earnings) ?(\(loss\) )?(– )?per diluted share \|", lines(p)[x], re.I)]
    adj = g(adj[0]) if adj else None
    c = at(p, r"Crude oil refined \|")                                 # the supplemental statistics, the last of each table
    thru = g(at(p, r"Total \|", 0, c))
    gal = g(at(p, r"Gasoline and distillates? sales \(million"))
    pipe = g(at(p, r"Total( pipeline barrels handled)? \|", 0, at(p, r"Crude oil (trunk lines|pipelines) \|")))
    r = {"ns_m": ns[0] + sr[0], "ns_prior_m": ns[1] + sr[1], "pti_m": pti[0], "pti_prior_m": pti[1], "ni_m": ni[0], "eps_q": eps[0],
         "eps_q_prior": eps[1], "dil_sh_m": sh[0], "thru": thru[0], "thru_prior": thru[1], "gallons": gal[0], "gallons_prior": gal[1],
         "pipe": pipe[0], "pipe_prior": pipe[1]}
    assert abs(r["ni_m"] / r["dil_sh_m"] - r["eps_q"]) < 0.03, (p, r)
    return r, adj, tax


prints = []
for q, fy, qn, acc in RELS:
    p = P[acc]
    assert lines(p)[at(p, r"\(In millions, except per.{1,3}diluted.share data\)", 0)].split("|")[1].strip() == str(fy), q
    r, adj, _ = release(p)
    nq = f"Q{qn % 4 + 1} {fy + (qn == 4)}"
    guide = {"fy": fy + (qn == 4), "eps": None, "none_given": KEEP}
    if q in WORDS:
        guide["shown_only"] = quote(p, WORDS[q])
    x = {"quarter": q, "fy": fy, "q": qn, "published": DAY[acc], "source": SID[acc], "release": DAY[acc],
         "release_time": SOURCES[SID[acc]]["filed"], "raw": r, "eps_adjusted": adj[0] if adj else None, **derived(r),
         "shares_note": "the quarter's average diluted shares, as the release prints them",
         "next_print": f"{nq} results (the release date was not yet public)", "guide": guide}
    if fy in (2011, 2013):
        x["production_note"] = GB if fy == 2013 else MN
    prints.append(x)
quote(P[R["Q1 2013"]], "MPC finalized the acquisition of the Galveston Bay refinery and related assets on Feb. 1.")
# the quarter before the first release, from the Form 10: display only (the first print's "went from")
prints[0]["prior_quarter"] = {"quarter": "Q1 2011", "thru_pct": pct(q1_thru[1], q1_thru[0])}


def one_off(y, ni, charges, benefits, eps, src, items):
    """The AAPL FY2002 test (listed one-offs that depress a year) and its AVGO mirror (benefits)."""
    core = ni + charges - benefits           # the year's income without the listed items
    distorted = (charges > benefits and ni < core / 2) or (benefits > charges and ni > 2 * core)
    return {"fy": int(y), "net_income_m": ni, "listed_charges_m": charges, "listed_benefits_m": benefits, "items_m": items, "eps_gaap": eps,
            "core_m": round(core, 1), "distorted": distorted, "kept": not distorted, "source": src}


SPECIAL = lambda items: (f"the release's table names the special items it removes ({items}): one-off events, no amortization, inventory or "
                         "derivative line")


def q4_items(p, labels):
    """The full year's special items after tax, by label: (this year's, last year's)."""
    return {lab: take(p, at(p, re.escape(lab) + r" \|", 0), 4)[2:4] for lab in labels}


p411, p412 = P[R["Q4 2011"]], P[R["Q4 2012"]]
y11, a11, t11 = release(p411, 2)
y12, a12, t12 = release(p412, 2)
i11 = q4_items(p411, ("Impairments", "Pension settlement", "Income tax law changes"))
i12 = q4_items(p412, ("Minn. assets sale settlement gain", "Pension settlement expenses", "Income tax law changes"))
adj10, adj11, adj12 = a11[1], a11[0], a12[0]
assert a12[1] == adj11 and y11["eps_q_prior"] == s_eps["2010"] and y12["eps_q_prior"] == y11["eps_q"] and y11["ns_prior_m"] == s_rev["2010"]
ch10, ch11 = sum(v[1] for v in i11.values()), sum(v[0] for v in i11.values())
ch12, bn12 = i12["Pension settlement expenses"][0], -i12["Minn. assets sale settlement gain"][0]
assert abs((y11["ni_m"] + ch11) / y11["dil_sh_m"] - adj11) < 0.03 and abs((y12["ni_m"] + ch12 - bn12) / y12["dil_sh_m"] - adj12) < 0.03
T11 = one_off("2011", y11["ni_m"], ch11, 0, y11["eps_q"], SID[R["Q4 2011"]], "the release's special items after tax")
T12 = one_off("2012", y12["ni_m"], ch12, bn12, y12["eps_q"], SID[R["Q4 2012"]], "the release's special items after tax")


def actual(fy, y, adj, tax, test, restates, note):
    return {"fy": fy, "eps": adj, "eps_gaap": y["eps_q"], "revenue_m": y["ns_m"], "revenue_prior_m": y["ns_prior_m"], "net_income_m": y["ni_m"],
            "diluted_shares_m": y["dil_sh_m"], "pretax_margin": round(y["pti_m"] / y["ns_m"] * 100, 2), "tax_rate": round(tax / y["pti_m"], 4),
            "sales_growth": pct(y["ns_prior_m"], y["ns_m"]), "one_off_test": test, "excluded": False, "restates_eps": restates, "note": note}


prints[2]["fy_actual"] = actual(2011, y11, adj11, t11[0], T11, {"2010": adj10}, (
    f"the company's full-year adjusted EPS, ${adj11:.2f} for 2011 (GAAP ${y11['eps_q']:.2f}) and ${adj10:.2f} for 2010 (GAAP "
    f"${y11['eps_q_prior']:.2f}), the first per-share figures without the special items for whole years; "
    + SPECIAL("impairments, a pension settlement, income tax law changes")))
prints[6]["fy_actual"] = actual(2012, y12, adj12, t12[0], T12, {}, (
    f"the company's full-year adjusted EPS, ${adj12:.2f} for 2012 (GAAP ${y12['eps_q']:.2f}); " + SPECIAL("the Minnesota assets sale settlement gain, "
    "pension settlement expenses, income tax law changes")))

# ── the 10-Ks ────────────────────────────────────────────────────────────────


def tenk(p, fy, eps_label, ni_label):
    ys = yrs(fy, fy - 4)
    i0 = at(p, r"Item 6. Selected Financial Data", 0)
    s = lambda lab, after=0: ser(row(p, lab, start=i0 + after, n=5), ys)
    dil = at(p, r"Diluted:", 0, i0) - i0
    st = at(p, r"Sales and other operating revenues \(including consumer excise taxes\) \|", 0)
    return dict(rev=s("Revenues"), ni=s(ni_label), eps=s(eps_label, dil), ocf=s("Net cash provided by operating activities"),
                capex=s("Additions to property, plant and equipment"), pti=row(p, "Income before income taxes", start=st)[0],
                tax=row(p, "Provision for income taxes", start=st)[0])


a = tenk(k11, 2011, "Net income", "Net income")
c = tenk(k12, 2012, "Net income attributable to MPC per share", "Net income attributable to MPC")
assert all(a[k][y] == d[y] for k, d in (("rev", s_rev), ("ni", s_ni), ("eps", s_eps)) for y in yrs(2010, 2007))
assert all(c[k][y] == a[k][y] for k in ("rev", "ni", "eps") for y in yrs(2011, 2008))
assert (a["rev"]["2011"], a["eps"]["2011"], a["pti"], a["tax"]) == (y11["ns_m"], y11["eps_q"], y11["pti_m"], t11[0])
assert (c["rev"]["2012"], c["eps"]["2012"], c["pti"], c["tax"]) == (y12["ns_m"], y12["eps_q"], y12["pti_m"], t12[0])
g11, g12 = segments(k11, r"Total revenues \|", a["rev"]["2011"], 2011), segments(k12, r"Total revenues \|", c["rev"]["2012"], 2012)

# the one-off tests: items listed in the filings public on each vintage's date
q08 = quote(f10, "Net gain on disposal of assets of $152 million in 2008 included the sale of our interest in PTC.")
q08i = quote(f10, "the absence of the $40 million impairment in 2008 of equity method investments in two ethanol production facilities")
q09 = quote(f10, "a $10 million impairment in 2009 of our equity method investment in Southcap Pipe Line Company")
q10 = quote(f10, "An impairment of $29 million was recorded in 2010 for our plant that manufactured maleic anhydride.")
q10t = quote(f10, "a $26 million expense for legislative changes")
NONE = "none listed: no filing's discussion covers {}"
tests_s4 = {"2006": one_off("2006", s_ni["2006"], 0, 0, s_eps["2006"], SID[S4], NONE.format(2006)),
            "2007": one_off("2007", s_ni["2007"], 0, 0, s_eps["2007"], SID[S4], NONE.format(2007)),
            "2008": one_off("2008", s_ni["2008"], 40, 152, s_eps["2008"], SID[F10], f"{q08}; {q08i} (before tax)"),
            "2009": one_off("2009", s_ni["2009"], 10, 0, s_eps["2009"], SID[F10], f"{q09} (before tax)"),
            "2010": one_off("2010", s_ni["2010"], 29 + 26, 0, s_eps["2010"], SID[F10], f"{q10} (before tax); {q10t}")}
T10 = one_off("2010", s_ni["2010"], ch10, 0, s_eps["2010"], SID[R["Q4 2011"]], "the Q4 2011 release's special items after tax")
tests_11 = {**tests_s4, "2010": T10, "2011": T11}
tests_12 = {**tests_11, "2012": T12}
assert all(t["kept"] for t in tests_12.values()) and all(t["kept"] for t in tests_s4.values())

COMB = "the combined refining, marketing and transportation business of Marathon Oil"
per = lambda y, rev, ni, eps, pf=None: {
    "issuer": f"Marathon Petroleum (to 2011-06-30 {COMB})", "start": f"{y}-01-01", "end": f"{y}-12-31", "months": 12, "revenue_m": rev,
    "net_income_m": ni, "eps_diluted": eps, "eps_pro_forma": pf}
Q_CYC = "Market conditions in the oil and gas industry are cyclical and subject to global economic and political events and new and changing governmental regulations."
Q_COMP = "The downstream petroleum business is highly competitive, particularly with regard to accessing crude oil and other feedstock supply and "
common = lambda rev, tax, pti, y, ocf, capex, g, gb: {
    "prev_fy_pretax_margin": round(pti / rev[y] * 100, 2), "check_year": int(y), "tax_rate": round(tax / pti, 4),
    "prev_fy_sales_growth": pct(rev[str(int(y) - 1)], rev[y]), "fcf_b": round((ocf[y] + capex[y]) / 1000, 3), "fcf_label": f"FY{y[2:]}",
    "groups": g, "groups_basis": gb}
SH0 = ("every year to 2010 carries the 358 million diluted shares of the spin-off date, assumed outstanding: not a count, so no net buyback")
quote(s4, "we have assumed these 358 million shares to be outstanding as of the beginning of each period presented")
base10 = common(s_rev, f_tax["2010"], f_pti["2010"], "2010", s_ocf, s_capex, g10, "2010 revenues from customers by segment (the Form 10's segment note)")
words_f10 = {"words_from": f"Form 10, Amendment No. 5 ({SID[F10]})",
             "why_quotes": [quote(f10, Q_CYC), quote(f10, Q_COMP + "marketing refined products."),
                            quote(f10, "Price differentials between sweet and sour crude oil also affect our operating results.")],
             "energy_quote": quote(f10, "Renewable fuels mandates have reduced and likely will further reduce demand for refined products.")}
REVN = "revenues are sales and other operating revenues plus sales to related parties, consumer excise taxes in"
vint = [
    {"published": DAY[F10], "source": SID[F10], "kind": "Form 10", "fy_label": "FY10",
     "periods": {y: {**per(y, s_rev[y], s_ni[y], None, pro_forma_eps if y == "2010" else None), "issuer": COMB} for y in sorted(Y3)},
     "eps_normalized": {}, "eps_gaap": {}, "eps_excluded": {}, "one_off_tests": {},
     "normalization": "no historical earnings per share: a pro forma 2010 figure only, on Marathon Oil's share count adjusted for the "
                      "distribution ratio (unused)",
     "revenue_usd_b": b_(f_rev3, Y3), "diluted_shares_m": {}, "revenue_note": REVN, "shares_note": "no share count of its own", **base10, **words_f10},
    {"published": DAY[S4], "source": SID[S4], "kind": "S-4", "fy_label": "FY10", "also_sources": [SID[F10]],
     "periods": {y: per(y, s_rev[y], s_ni[y], s_eps[y]) for y in sorted(Y5)},
     "eps_normalized": {y: s_eps[y] for y in sorted(Y5)}, "eps_gaap": {y: s_eps[y] for y in sorted(Y5)}, "eps_excluded": {},
     "one_off_tests": tests_s4,
     "normalization": "GAAP diluted EPS on the 358 million diluted shares of the spin-off date, as the S-4's selected data prints it; no "
                      "filing gives a whole year's figure without special items, so GAAP stands",
     "revenue_usd_b": b_(s_rev, Y5), "diluted_shares_m": {}, "revenue_note": f"{REVN}: the S-4's selected data (2006-2010)",
     "shares_note": SH0, **base10, **words_f10}]
SH11 = ("2011 is the first year with share counts of the company's own (its first half still assumed); the years before carry the shares "
        "of the spin-off date")
rev11 = {**{"2006": s_rev["2006"]}, **a["rev"]}
eps11 = {**{"2006": s_eps["2006"]}, **a["eps"]}
vint.append(
    {"published": DAY[K11], "source": SID[K11], "kind": "10-K", "fy_label": "FY11", "also_sources": [SID[R["Q4 2011"]], SID[S4]],
     "periods": {y: per(y, a["rev"][y], a["ni"][y], a["eps"][y]) for y in yrs(2011, 2007)[::-1]},
     "eps_normalized": {**{y: eps11[y] for y in sorted(eps11)}, "2010": adj10, "2011": adj11}, "eps_gaap": {y: eps11[y] for y in sorted(eps11)},
     "eps_excluded": {}, "one_off_tests": tests_11,
     "normalization": f"diluted EPS: the company's adjusted figures for 2010 (${adj10:.2f}; GAAP ${eps11['2010']:.2f}) and 2011 (${adj11:.2f}; GAAP "
                      f"${eps11['2011']:.2f}), which leave out named special items (Q4 2011 release); GAAP for 2006 (the S-4) and 2007-2009 "
                      f"(the 10-K), on the shares of the spin-off date",
     "revenue_usd_b": b_(rev11, rev11), "diluted_shares_m": {"2011": y11["dil_sh_m"]},
     "revenue_note": f"{REVN}: the FY2011 10-K's selected data (2007-2011), the S-4's (2006)", "shares_note": SH11 + " (one count: no net buyback yet)",
     **common(rev11, a["tax"], a["pti"], "2011", a["ocf"], a["capex"], g11, "2011 revenues from customers by segment (the FY2011 10-K's segment note)"),
     "words_from": f"FY2011 10-K ({SID[K11]})",
     "why_quotes": [quote(k11, Q_CYC), quote(k11, Q_COMP + "the marketing of refined products."),
                    quote(k11, "Price differentials between sweet and sour crude oil also affect our operating results.")],
     "energy_quote": quote(k11, "Increases in fuel mileage standards and renewable fuels mandates may reduce demand for refined products."),
     "share_basis": quote(k11, "we assumed the 356 million shares distributed to Marathon Oil stockholders in conjunction with the Spinoff were outstanding")})
rev12 = {**{y: rev11[y] for y in ("2006", "2007")}, **c["rev"]}
eps12 = {**{y: eps11[y] for y in ("2006", "2007")}, **c["eps"]}
vint.append(
    {"published": DAY[K12], "source": SID[K12], "kind": "10-K", "fy_label": "FY12", "also_sources": [SID[R["Q4 2012"]], SID[K11], SID[S4]],
     "periods": {y: per(y, c["rev"][y], c["ni"][y], c["eps"][y]) for y in yrs(2012, 2008)[::-1]},
     "eps_normalized": {**{y: eps12[y] for y in sorted(eps12)}, "2010": adj10, "2011": adj11, "2012": adj12},
     "eps_gaap": {y: eps12[y] for y in sorted(eps12)}, "eps_excluded": {}, "one_off_tests": tests_12,
     "normalization": f"diluted EPS: the company's adjusted figures for 2010 (${adj10:.2f}; GAAP ${eps12['2010']:.2f}), 2011 (${adj11:.2f}; GAAP "
                      f"${eps12['2011']:.2f}) and 2012 (${adj12:.2f}; GAAP ${eps12['2012']:.2f}), which leave out named special items (the Q4 "
                      f"releases); GAAP for 2006 (the S-4), 2007 (the FY2011 10-K) and 2008-2009 (the FY2012 10-K), on the shares of the "
                      f"spin-off date",
     "revenue_usd_b": b_(rev12, rev12), "diluted_shares_m": {"2011": y11["dil_sh_m"], "2012": y12["dil_sh_m"]},
     "revenue_note": f"{REVN}: the FY2012 10-K's selected data (2008-2012), the FY2011 10-K's (2007), the S-4's (2006)",
     "shares_note": SH11 + "; 2011 and 2012 give the net buyback",
     **common(rev12, c["tax"], c["pti"], "2012", c["ocf"], c["capex"], g12, "2012 revenues from customers by segment (the FY2012 10-K's segment note)"),
     "words_from": f"FY2012 10-K ({SID[K12]})",
     "why_quotes": [quote(k12, Q_CYC), quote(k12, Q_COMP + "the marketing of refined products."),
                    quote(k12, "Price differentials between sweet and sour crude oil also affect our operating results.")],
     "energy_quote": quote(k12, "Increases in fuel mileage standards and the increased use of renewable fuels (including ethanol and advanced "
                                "biofuels) may reduce demand for refined products.")})
prints[2]["fy_actual"]["revenue_note"] = f"{REVN}: the S-4's selected data (2006-2010), the Q4 2011 release (2011)"
prints[6]["fy_actual"]["revenue_note"] = f"{REVN}: the S-4's (2006), the FY2011 10-K's selected data (2007-2011), the Q4 2012 release (2012)"
prints[2]["fy_actual"]["shares_note"] = SH11 + " (one count: no net buyback yet)"
prints[6]["fy_actual"]["shares_note"] = SH11 + "; 2011 and 2012 give the net buyback"

# ── dividends, repurchase programs, deals ────────────────────────────────────
rq = lambda q, s: quote(P[R[q]], s)
D = lambda acc, quarterly, note, qt: {"published": DAY[acc], "source": SID[acc], "quarterly": quarterly, "annual": round(quarterly * 4, 2),
                                      "note": note, "quote": qt}
dividends = [
    D(Q211Q, 0.20, "the first dividend", quote(P[Q211Q], "On July 27, 2011, our Board of Directors approved a 20 cents per share dividend")),
    D(R["Q3 2011"], round(0.20 * 1.25, 4), "the $0.20 rate raised 25 percent", rq("Q3 2011", "25 percent increase in quarterly dividend")),
    D(R["Q2 2012"], round(0.25 * 1.40, 4), "the $0.25 rate raised 40 percent", rq("Q2 2012", "Dividend increased 40 percent")),
    D(R["Q2 2013"], 0.42, "up 20 percent", rq("Q2 2013", "Increased dividend 20 percent to $0.42 per share"))]
quote(path("0001193125-11-304146", "10-Q__*.rows.txt"), "our Board of Directors approved a 25 cents per share dividend")
quote(path("0001193125-12-344150", "10-Q__*.rows.txt"), "our board of directors approved a 35 cents per share dividend")
B_ = lambda acc, text, qt: {"published": DAY[acc], "source": SID[acc], "text": text, "quote": qt}
programs = [
    B_(ASR, "a repurchase plan of up to $2 billion over two years, $850 million of it in an accelerated repurchase",
       quote(P[ASR], "the Company’s Board of Directors authorized the Company to repurchase up to $2 billion of its common stock over a two-year period.")),
    B_(R["Q4 2012"], "repurchase authorizations of $2.65 billion through December 2014",
       rq("Q4 2012", "MPC’s board of directors today approved an additional $2 billion share repurchase authorization.")),
    B_(R["Q3 2013"], "another $2 billion of repurchases authorized through September 2015 ($2.3 billion left under all authorizations)",
       rq("Q3 2013", "the MPC board of directors approved an additional $2 billion share repurchase authorization through September 2015"))]
rq("Q4 2012", "for a total outstanding authorization of $2.65 billion through December 2014")
BPN, MPLXN = "BP Texas City refinery purchase", "MPLX LP common unit offering"
deals = [
    {"published": DAY[BP], "source": SID[BP], "deal": BPN, "status": "agreed",
     "quote": quote(P[BP], "The base purchase price is $598 million plus the value of inventories at the time of closing")},
    {"published": DAY[R["Q3 2012"]], "source": SID[R["Q3 2012"]], "deal": MPLXN, "status": "closed",
     "quote": rq("Q3 2012", "The IPO was priced on Oct. 25, and units are currently trading on the New York Stock Exchange under the ticker symbol “MPLX.”")},
    {"published": DAY[K12], "source": SID[K12], "deal": BPN, "status": "closed",
     "quote": quote(k12, "On February 1, 2013, we acquired the Galveston Bay Refinery and Related Assets for approximately $598 million plus "
                         "approximately $900 million for inventory.")}]

for p in (f10, k11, k12):
    assert not re.search(r"\bcloud\b", " ".join(lines(p)), re.I), p
CLOUD = "out of scope: its scope names on-premise hardware, storage, databases and data-center outsourcing, and the {} contains no word 'cloud'"
theme_reads = [{"theme": "CLOUD", "published": DAY[x], "source": SID[x], "reading": CLOUD.format(n)}
               for x, n in ((K11, "FY2011 10-K"), (K12, "FY2012 10-K"))]


# ── rule T over the years the filings public on the first buildable date report (the Form 10 and the S-4) ──
def rt(vals, unit, unit_name, src):
    v = sorted(vals.values())
    n = len(v)
    med = v[n // 2] if n % 2 else (v[n // 2 - 1] + v[n // 2]) / 2
    r = lambda x: math.floor(x / unit + 0.5) * unit
    return {"unit": unit, "unit_name": unit_name, "lower_is_better": False, "values": vals, "source": src,
            "thresholds": {"BEAR": r(v[0] + (v[0] - med)), "BASE": r(v[0]), "BULL": r(med), "XBULL": r(v[-1])}}


g_ = lambda d, ys: {y: round((d[y] / d[str(int(y) - 1)] - 1) * 100, 2) for y in ys}
mg = {y: f_pti[y] / f_rev3[y] * 100 for y in Y3}
T2 = ("2009", "2010")
rule_t = {"throughput": rt(g_(f_thru, T2), 1, "%", SID[F10]), "gallons": rt(g_(f_gal, T2), 1, "%", SID[F10]),
          "revenue": rt(g_(s_rev, ("2007", "2008", "2009", "2010")), 1, "%", SID[S4]), "pipeline": rt(g_(f_pipe, T2), 1, "%", SID[F10]),
          "pretax_margin": rt({y: round((mg[y] - mg[str(int(y) - 1)]) * 100, 1) for y in T2}, 10, "bp", SID[F10])}

listing = {"first_trading_day": "2011-07-01", "exchange": "NYSE", "symbol": "MPC", "source": SID[SPIN], "published": DAY[SPIN],
           "quote": quote(P[SPIN], "We are now an independent public company and our common stock trades under the symbol “MPC” on the New York Stock Exchange."),
           "distribution_quote": quote(P[SPIN], "On June 30, 2011, MRO completed its spin-off (the “Spin-off”) of MPC through the distribution of "
                                               "shares of our common stock to holders of outstanding shares of MRO’s common stock."),
           "regular_way_quote": quote(f10, "“regular way” trading of MPC common stock will begin the first day of trading following the spin-off"),
           "when_issued_from": "2011-06-24"}
quote(k11, "July 1, 2011, the date on which our stock began trading “regular-way” on the NYSE")
adds_nothing = [
    "the Form 10 as filed on 2011-01-25 and its amendments No. 1 to 4 (superseded by No. 5)",
    "8-K 2011-06-22 (two: other events, the certificate of incorporation), 8-K 2011-07-01 on Regulation FD, 8-K 2011-07-07 and 8-K/A 2011-07-25",
    "S-3ASR 2011-07-01 (three) and the 424B3 of 2011-10-07 (the S-4's prospectus, the same selected data)",
    "8-Ks 2011-09-06, 2011-11-14 and 2012-02-03 (presentations and market data on the company's website, no figure in the filing)",
    "8-K 2012-01-11 (press release of 2012-01-10): 'expects to report a small loss for the fourth quarter of 2011', words about one quarter",
    "8-K 2012-07-03: second-quarter 2012 throughput and cost per barrel estimates, one quarter's, no revenue, EPS or margin guide",
    "8-K 2012-11-06: the closing of the MPLX offering (text already from the Q3 2012 release)",
    "8-K 2013-07-15: an estimate of the second quarter's EPS, $1.75 to $1.85, a quarter's figure and not a year's",
    "8-K 2013-12-04: investor day slides; outlooks for Speedway's and MPLX's EBITDA and the 2014 capital budget, no company revenue, EPS or margin",
    "8-Ks on directors, by-laws, votes, credit and receivables facilities (2011-10-06, 2011-10-31, 2011-12-07, 2012-01-18, 2012-04-30, "
    "2012-06-05, 2012-09-20, 2012-12-21, 2013-04-30, 2013-08-02, 2013-11-21, 2013-12-23)",
    "the 10-Qs beyond the first: filed after their releases, the same figures; read for guides and dividends"]
sheet = {
    "_doc": "Dated fact sheet for MPC (Marathon Petroleum Corporation), generated by retro/generators/mpc/gen_mpc.py from the filings; every value "
            "carries its source and publication date. Rules and calls: retro/README.md, \"MPC\". Never edit by hand; a later batch appends with "
            "its own generator.",
    "ticker": "MPC", "company": "Marathon Petroleum Corporation",
    "price_basis": "the close as traded on the day; the when-issued days before the listing are not read",
    "series_start": "2011-06-24", "listing": listing, "sources": SOURCES, "history_vintages": vint, "restatements": [], "prints": prints,
    "guide_words": [], "guides": [], "dividends": dividends, "buyback_programs": programs, "events": [], "splits": [], "distributions": [],
    "company_names": [], "theme_reads": theme_reads, "deals": deals, "adds_nothing": adds_nothing, "rule_t": rule_t,
    "rule_t_sources": [SID[F10], SID[S4]]}
out = A.out or os.path.join(REPO, "retro", "facts", "MPC.json")
with open(out, "w", encoding="utf-8") as fh:
    json.dump(sheet, fh, ensure_ascii=False, indent=1)
    fh.write("\n")
ck = A.checklist or os.path.join(SP, "checklist_mpc.json")
with open(ck, "w", encoding="utf-8") as fh:
    json.dump({p: sorted(set(v)) for p, v in CHECK.items()}, fh, ensure_ascii=False, indent=1)
print(f"{out}: {len(SOURCES)} sources, {len(vint)} vintages, {len(prints)} prints; {ck}: {sum(len(set(v)) for v in CHECK.values())} strings")
