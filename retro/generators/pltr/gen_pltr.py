#!/usr/bin/env python3
"""Generate retro/facts/PLTR.json (Palantir Technologies Inc., CIK 1321655, PLTR) for the whole history, 2020-09-30 to 2026-12-18, from the filings.

The discipline of the other generators (retro/README.md, "PLTR"): each figure from its own row by label, each quoted sentence asserted
present in its own filing, every derived figure (growth rate, margin, one-off test, rule-T value) computed here, never typed, and a verbatim
checklist written. The sheet holds: the prospectus, the FY2020 to FY2022 10-Ks and the Q4 releases that print their losses first (no date can
be built on them); the twelve quarterly releases from Q4 2023, the first of which prints the first full year of positive earnings per share,
and the three before it, for the year-ago quarters; the FY2023 to FY2025 10-Ks; the repurchase program; the move to Nasdaq; the filings' own
words for the durability and theme calls; and the rule-T values of the filings public on the first buildable date. Every quarter's revenue,
gross profit, operating income, earnings per share and deferred revenue are asserted against that quarter's 10-Q. Run:

    python3 retro/tools/edgar.py index 1321655 <dir>
    python3 retro/tools/edgar.py fetch 1321655 <dir> --from 2020-08-01 --to 2026-12-22 --forms 8-K 8-K/A 10-K 10-Q S-1 424B4 25 8-A12B
    python3 -I retro/generators/pltr/gen_pltr.py --filings <dir> [--out retro/facts/PLTR.json]
    python3 -I retro/tools/verbatim.py <dir>/checklist_pltr.json

A later range appends with its own gen_pltr_<range>.py, asserting this sheet's facts unchanged.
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
_ap.add_argument("--out", help="fact sheet to write (default retro/facts/PLTR.json)")
_ap.add_argument("--checklist", help="verbatim checklist to write (default <filings>/checklist_pltr.json)")
A = _ap.parse_args()
SP = os.path.abspath(A.filings)
sys.path.insert(0, os.path.join(REPO, "retro"))
import retro_tool  # noqa: E402

ET = ZoneInfo("America/New_York")
CUT = "2026-12-18"
CIK = 1321655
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


def flat(p):
    return norm(" ".join(lines(p)))


def quote(p, s):
    assert norm(s) in flat(p), (p, s[:120])
    CHECK.setdefault(p, []).append(s)
    return s


def num(c):
    c = c.strip().replace("$", "").replace(",", "")
    if c in ("—", "–", "-"):
        return 0.0
    m = re.fullmatch(r"(\()?\s*(\d+(?:\.\d+)?)\s*(\))?", c)
    return None if not m else -float(m.group(2)) if m.group(1) else float(m.group(2))


def values(x):
    return [v for v in (num(c) for c in re.sub(r"\s*\|\s*\)", ")", x).split("|")[1:]) if v is not None]


def row(p, label, n, nth=0):
    """The nth row whose label matches the pattern whole (footnote marks aside) and that holds exactly n figures."""
    hits = [x for x in lines(p) if re.fullmatch(label, re.sub(r"\s*\(\d\)(\(\d\))*$", "", x.split("|")[0].strip())) and len(values(x)) == n and "%" not in x]
    assert len(hits) > nth, (p, label, n, len(hits))
    CHECK.setdefault(p, []).append(hits[nth])
    return values(hits[nth])


def published(acc):
    """The acceptance-time rule: accepted at or after 16:00 ET, the next trading day; otherwise that day."""
    t = dt.datetime.fromisoformat(FILINGS[acc][1].replace("Z", "+00:00")).astimezone(ET)
    day = t.date().isoformat()
    if t.hour >= 16 or day not in TDAYS:
        day = next(d for d in TDAYS if d > day)
    assert day <= CUT, acc
    when = "after the close" if t.hour >= 16 else ("before the open" if (t.hour, t.minute) < (9, 30) else "during the session")
    return day, f"{t:%Y-%m-%d %H:%M} ET ({when})"


pct = lambda a, b: round((b / a - 1) * 100, 1)
SOURCES, P, D = {}, {}, {}


def source(sid, acc, pattern, title):
    p = path(acc, pattern + ".rows.txt")
    day, filed = published(acc)
    name = os.path.basename(p).split("__")[1].replace(".rows.txt", "")
    SOURCES[sid] = {"published": day, "filed": filed, "title": title,
                    "url": f"https://www.sec.gov/Archives/edgar/data/{CIK}/{acc.replace('-', '')}/{name}.htm"}
    P[sid], D[sid] = p, day


# ── the filings, in order of publication ─────────────────────────────────────
Q4_LOSS = {2020: "0001193125-21-043333", 2021: "0001193125-22-044821", 2022: "0001321655-23-000005"}
TENK = {2020: "0001193125-21-060650", 2021: "0001193125-22-050913", 2022: "0001321655-23-000011", 2023: "0001321655-24-000022", 2024: "0001321655-25-000022",
        2025: "0001321655-26-000011"}
REL = {(2023, 1): "0001321655-23-000042", (2023, 2): "0001321655-23-000086", (2023, 3): "0001321655-23-000115", (2023, 4): "0001321655-24-000010",
       (2024, 1): "0001321655-24-000069", (2024, 2): "0001321655-24-000133", (2024, 3): "0001321655-24-000207", (2024, 4): "0001321655-25-000007",
       (2025, 1): "0001321655-25-000063", (2025, 2): "0001321655-25-000105", (2025, 3): "0001321655-25-000130", (2025, 4): "0001321655-26-000004",
       (2026, 1): "0001321655-26-000026", (2026, 2): "0001321655-26-000039", (2026, 3): "0001321655-26-000045"}
TENQ = {(2023, 1): "0001321655-23-000044", (2023, 2): "0001321655-23-000090", (2023, 3): "0001321655-23-000118", (2024, 1): "0001321655-24-000071",
        (2024, 2): "0001321655-24-000135", (2024, 3): "0001321655-24-000209", (2025, 1): "0001321655-25-000066", (2025, 2): "0001321655-25-000106",
        (2025, 3): "0001321655-25-000131", (2026, 1): "0001321655-26-000028", (2026, 2): "0001321655-26-000041", (2026, 3): "0001321655-26-000048"}
FIRST = (2023, 4)          # the release that prints the first full year of positive earnings per share
lab = lambda k: f"Q{k[1]} {k[0]}"
todo = [("prospectus", "0001193125-20-258493", "424B4__*", "Palantir Technologies Inc. 424B4, prospectus of the direct listing")]
todo += [(f"L{y}", a, "EX-99.1__*", f"Palantir Q4 {y} earnings release (8-K, exhibit 99.1)") for y, a in Q4_LOSS.items()]
todo += [(f"K{y}", a, "10-K__*", f"Palantir Technologies Inc. FY{y} 10-K") for y, a in TENK.items()]
todo += [(lab(k), a, "EX-99.1__*", f"Palantir {lab(k)} earnings release (8-K, exhibit 99.1)") for k, a in REL.items()]
todo += [("nasdaq", "0001321655-24-000219", "8-K__*", "Palantir 8-K, Item 3.01: transfer of the listing to Nasdaq")]
todo.sort(key=lambda x: (published(x[1])[0], FILINGS[x[1]][1]))
SID = {}
for i, (key, acc, pat, title) in enumerate(todo, 1):
    SID[key] = f"PL{i}"
    source(f"PL{i}", acc, pat, title)
p_, d_ = (lambda k: P[SID[k]]), (lambda k: D[SID[k]])
M = lambda v: round(v / 1000, 3)          # thousands, as printed, to USD millions

# ── the years before the first usable one ────────────────────────────────────
EPS_ROW = r"(Net )?([Ll]oss|[Ee]arnings|[Ee]arnings \(loss\)) per share attributable to common stockholders, diluted"
PROS = row(p_("prospectus"), EPS_ROW, 4)
assert PROS[:2] == [-1.17, -1.02], PROS
early_k = {}
for y in (2020, 2021, 2022):
    v = row(p_(f"K{y}"), EPS_ROW, 3)
    early_k[y] = {str(y - i): v[i] for i in range(3)}
q4_losses = []
for y in (2020, 2021, 2022):
    e = row(p_(f"L{y}"), EPS_ROW, 4)[2]
    assert e == early_k[y][str(y)] and e < 0, (y, e)
    q4_losses.append({"fy": y, "eps": e, "published": d_(f"L{y}"), "source": SID[f"L{y}"]})

# ── the releases ─────────────────────────────────────────────────────────────
SH = r"Weighted-average shares of common stock outstanding used in computing (net )?earnings( \(loss\))? per share attributable to common stockholders, diluted"
OI, OX = r"(Income|Loss|Income \(loss\)) from operations", "Total operating expenses"


def statement(p, n):
    g = lambda label, nth=0: row(p, label, n, nth)
    return {"rev": g("Revenue"), "gross": g("Gross profit"), "opex": g(OX), "oi": g(OI), "pti": g(r"Income( \(loss\))? before provision for income taxes"),
            "tax": g("Provision for income taxes"), "ni": g(r"Net income( \(loss\))? attributable to common stockholders"), "eps": g(EPS_ROW), "sh": g(SH)}


deferred = lambda p, i=0: M(row(p, r"Deferred revenue", 2)[i] + row(p, "Deferred revenue, noncurrent", 2)[i])
deposits = lambda p, i=0: M(row(p, r"Customer deposits", 2)[i] + row(p, "Customer deposits, noncurrent", 2)[i])
ST = {k: statement(p_(lab(k)), 2 if k[1] == 1 else 4) for k in REL}
DEF, DEP = {k: deferred(p_(lab(k))) for k in REL}, {k: deposits(p_(lab(k))) for k in REL}
DEF[(2022, 4)], DEP[(2022, 4)] = deferred(p_("Q4 2023"), 1), deposits(p_("Q4 2023"), 1)
for k, s in ST.items():
    if k in TENQ:
        t, n = path(TENQ[k], "10-Q__*.rows.txt"), 2 if k[1] == 1 else 4
        for key, label in (("rev", "Revenue"), ("gross", "Gross profit"), ("opex", OX), ("oi", OI), ("eps", EPS_ROW), ("sh", SH)):
            assert row(t, label, n)[:2] == s[key][:2], (k, key)
        assert deferred(t) == DEF[k] and published(TENQ[k])[0] in (d_(lab(k)), "2023-11-06"), (k, published(TENQ[k]))
    for i in range(len(s["rev"])):
        assert abs(s["gross"][i] - s["opex"][i] - s["oi"][i]) < 1.01, (k, i)
    if (k[0] - 1, k[1]) in ST:             # the year-ago quarter is printed as it was first published
        o = ST[(k[0] - 1, k[1])]
        assert all(o[x][0] == s[x][1] for x in ("rev", "gross", "opex", "oi", "eps", "sh")), k

BUL = "•"


def money_range(t):
    m = re.search(r"\$([\d.]+) [-–] \$([\d.]+) (million|billion)", t)
    f = 1000 if m.group(3) == "billion" else 1
    return [round(float(m.group(1)) * f, 3), round(float(m.group(2)) * f, 3)]


def guide(k):
    """The next quarter's and the year's revenue ranges in dollars (USD millions), and the growth they are on the year-ago period."""
    p, (y, q) = p_(lab(k)), k
    ny, nq = y + (q == 4), q % 4 + 1
    ls = lines(p)
    i = next(j for j, x in enumerate(ls) if re.fullmatch(rf"For Q{nq} {ny}, we expect:", x))
    j = next(n for n, x in enumerate(ls) if n > i and re.fullmatch(rf"For full year {ny}(, we expect)?:", x))
    end = next(n for n, x in enumerate(ls) if n > j and not x.startswith(BUL) and x)
    qb, yb = ls[i + 1:j], ls[j + 1:end]
    assert qb[0].startswith(BUL + "Revenue of between"), qb
    yr = next(x for x in yb if re.match(BUL + r"(Revenue of between|We are raising our revenue guidance to between)", x))
    us = next(x for x in yb if re.search(r"U\.?S\.? commercial revenue", x))
    ai = next(x for x in yb if "djusted income from operations" in x)
    gaap = [x for x in yb if "GAAP" in x]
    for x in (ls[i], ls[j], qb[0], yr, us, ai, *gaap):
        quote(p, x)
    r, a = money_range(qb[0]), money_range(yr)
    base, prev = ST[(ny - 1, nq)]["rev"][0], FY_REV[ny - 1]
    c = lambda x: x.lstrip(BUL).rstrip(".")
    return {"fy": ny, "eps": None, "none_given": "no release, 10-Q or 10-K guides GAAP earnings per share or GAAP net income in numbers",
            "period": lab((ny, nq)), "revenue_usd_m": r, "year_ago_m": M(base), "year_ago_source": SID[lab((ny - 1, nq))], "growth": [pct(base, v * 1000) for v in r],
            "quote": c(qb[0]), "year_revenue_usd_m": a, "year_growth": [pct(prev, v * 1000) for v in a], "year_quote": c(yr), "us_commercial_quote": c(us),
            "non_gaap_quote": c(ai), "gaap_words": "; ".join(c(x) for x in gaap)}


FY_REV = {k[0]: s["rev"][2] for k, s in ST.items() if k[1] == 4}


def derived(r):
    m = lambda a, b: a / b * 100
    gm, om = (lambda s: m(r["gross" + s + "_m"], r["rev" + s + "_m"])), (lambda s: m(r["oi" + s + "_m"], r["rev" + s + "_m"]))
    op, rv = m(r["opex_m"], r["opex_prior_m"]) - 100, m(r["rev_m"], r["rev_prior_m"]) - 100
    return {"revenue_b": round(r["rev_m"] / 1000, 4), "revenue_pct": pct(r["rev_prior_m"], r["rev_m"]),
            "deferred_b": round(r["deferred_m"] / 1000, 4), "deferred_pct": pct(r["deferred_prior_m"], r["deferred_m"]),
            "gross_margin": round(gm(""), 2), "gross_margin_bp": round((gm("") - gm("_prior")) * 100, 1), "opex_pct": round(op, 1), "opex_gap_pp": round(op - rv, 1),
            "op_margin": round(om(""), 2), "op_margin_bp": round((om("") - om("_prior")) * 100, 1)}


# the one-time cost of the Q4 2024 release, by its own name
P44 = p_("Q4 2024")
SAR = [M(row(P44, r"Add: accelerated stock-based compensation expense related to Market-Vesting SARs", 2)[1]),
       M(row(P44, r"Add: employer payroll taxes related to Market-Vesting SARs", 2)[1])]
OI_X = [M(v) for v in row(P44, r"Income from operations when excluding one-time SAR-related expenses", 2)]
quote(P44, "$0.07 EPS when excluding one-time SAR-related expenses")
assert abs(OI_X[1] - M(ST[(2024, 4)]["oi"][2]) - sum(SAR)) < 0.002 and abs(OI_X[0] - M(ST[(2024, 4)]["oi"][0]) - sum(SAR)) < 0.002

prints, FY = [], {}
s3 = ST[(2023, 3)]
prior = {"quarter": "Q3 2023", "source": SID["Q3 2023"], "revenue_pct": pct(s3["rev"][1], s3["rev"][0])}
for k in sorted(REL):
    if k < FIRST:
        continue
    p, (y, q), s = p_(lab(k)), k, ST[k]
    r = {}
    for key in ("rev", "gross", "opex", "oi"):
        r[key + "_m"], r[key + "_prior_m"] = M(s[key][0]), M(s[key][1])
    r.update(deferred_m=DEF[k], deferred_prior_m=DEF[(y - 1, q)], deposits_m=DEP[k], deposits_prior_m=DEP[(y - 1, q)], ni_m=M(s["ni"][0]), eps_q=s["eps"][0],
             eps_q_prior=s["eps"][1], dil_sh_m=M(s["sh"][0]), cash_m=M(row(p, "Cash and cash equivalents", 2)[0] + row(p, "Marketable securities", 2)[0]))
    assert abs(r["ni_m"] / r["dil_sh_m"] - r["eps_q"]) < 0.0051, (k, r["ni_m"] / r["dil_sh_m"], r["eps_q"])
    ny, nq = y + (q == 4), q % 4 + 1
    prints.append({"quarter": lab(k), "fy": y, "q": q, "published": d_(lab(k)), "source": SID[lab(k)], "release": d_(lab(k)),
                   "release_time": SOURCES[SID[lab(k)]]["filed"], "raw": r, **derived(r),
                   "deferred_prior_source": SID["Q4 2023"] if k == FIRST else SID[lab((y - 1, q))],
                   "shares_note": "the quarter's average diluted shares",
                   "quarter_note": (f"; the quarter's costs hold ${sum(SAR):.1f} million that the release calls one-time: accelerated expense and payroll taxes of stock appreciation "
                                    f"rights that vested on market conditions (operating income without them ${OI_X[0]:.1f} million, shown only)") if k == (2024, 4) else "",
                   "next_print": f"Q{nq} {ny} results (the release date was not yet public)", "guide": guide(k)})
    if q == 4:
        FY[y] = {key: v[2] for key, v in s.items()}
        FY[f"{y - 1} prior"] = {key: v[3] for key, v in s.items()}
prints[0]["prior_quarter"] = prior

# ── each full year and its one-off test (the AAPL FY2002 test and its mirror) ─
quote(p_("K2023"), "Other income (expense), net consists primarily of foreign currency exchange gains and losses and realized and unrealized losses from equity securities.")
quote(p_("K2024"), "Market-Vesting SARs")
quote(p_("K2025"), "Due to the weight of objectively verifiable negative evidence")      # the valuation allowance stays: no release of it in any kept year
VA = {2023: "The Company maintains a full valuation allowance", 2024: "subject to a full valuation allowance", 2025: "subject to a full valuation allowance"}
for y, t in VA.items():
    quote(p_(f"K{y}"), t)
ITEMS = {2023: ({}, {}), 2025: ({}, {}),
         2024: ({"accelerated stock-based compensation of the market-vesting stock appreciation rights": SAR[0], "employer payroll taxes on them": SAR[1]}, {})}


def one_off(y, src):
    ch, be = ITEMS[y]
    ni = M(FY[y]["ni"])
    c, b = round(sum(ch.values()), 3), round(sum(be.values()), 3)
    out = (b > 0 and b > ni - b) or (c > 0 and ni < (ni + c) / 2)
    return {"fy": y, "eps_gaap": FY[y]["eps"], "net_income_m": ni, "listed_charges_m": ch, "listed_benefits_m": be, "charges_total_m": c, "benefits_total_m": b,
            "income_without_items_m": round(ni + c - b, 3), "distorted": out, "kept": not out, "source": src}


TESTS = {y: one_off(y, SID[f"Q4 {y}"]) for y in ITEMS}
assert all(t["kept"] for t in TESTS.values()), TESTS
NORM = ("GAAP diluted EPS; the company's adjusted EPS also removes stock-based compensation and the employer payroll taxes on it, which recur, so it is not used")
START = "the history starts with FY2023, the first year of positive earnings per share"
NOTE24 = (f"; FY2024's net income is after ${sum(SAR):.1f} million of costs, before tax, that the Q4 2024 release calls one-time (stock appreciation rights); the release gives no full-year "
          "EPS without them, so they stay in")
for pr in prints:
    if pr["q"] != 4:
        continue
    y = pr["fy"]
    f, g = FY[y], FY[f"{y - 1} prior"]
    pr["fy_actual"] = {
        "fy": y, "eps": f["eps"], "eps_gaap": f["eps"], "revenue_m": M(f["rev"]), "net_income_m": M(f["ni"]), "diluted_shares_m": M(f["sh"]),
        "pretax_margin": round(f["pti"] / f["rev"] * 100, 2), "tax_rate": round(f["tax"] / f["pti"], 4), "one_off_test": TESTS[y], "excluded": False,
        "revenue_growth": pct(g["rev"], f["rev"]),
        "revenue_note": "revenue from FY2023: the history starts after the loss of FY2022",
        "shares_note": "average diluted shares from FY2023" + (": one count, no net buyback" if y == 2023 else ""),
        "normalization": f"{NORM}; {START}" + (NOTE24 if y >= 2024 else ""),
        "note": f"GAAP diluted EPS ${f['eps']:.2f}" + (", the first full year of positive earnings per share" if y == 2023 else "")}

# ── the vintages ─────────────────────────────────────────────────────────────
Q_WORDS = ("We build software that empowers organizations to effectively integrate their data, decisions, and operations at scale.",
           "We are fundamentally competing with the internal software development efforts of our potential customers.",
           "Seasonality may cause fluctuations in our results of operations and financial position.")
for y in range(2022, 2026):
    assert not re.search(r"\bcyclical", flat(p_(f"K{y}")), re.I), y
words = lambda y: dict(words_from=f"FY{y} 10-K ({SID[f'K{y}']})", why_quotes=[quote(p_(f"K{y}"), x) for x in Q_WORDS])


def groups(y):
    p = p_(f"K{y}")
    out = []
    for n in ("Government", "Commercial"):
        x = next(z for z in lines(p) if re.match(rf"{n} \|", z) and z.endswith("%"))        # revenue, the year before's, the change
        CHECK.setdefault(p, []).append(x)
        v = values(x)
        assert v[0] - v[1] == v[2], x
        out.append([n, round(v[0] / 1e6, 4), pct(v[1], v[0])])
    assert abs(sum(o[1] for o in out) - row(p, "Revenue", 3)[0] / 1e6) < 0.0003, (y, out)
    return {"groups": out, "groups_basis": f"FY{y} revenue by customer segment (FY{y} 10-K)"}


per = lambda y, e: {"issuer": "Palantir Technologies Inc.", "start": f"{y}-01-01", "end": f"{y}-12-31", "months": 12, "eps_diluted": e}
said = lambda e: f"a loss per share, $({-e:.2f}) GAAP"
blank = {"eps_normalized": {}, "one_off_tests": {}, "revenue_usd_b": {}, "diluted_shares_m": {}, "revenue_note": "", "shares_note": "", "normalization": ""}
pe = {"2018": PROS[0], "2019": PROS[1]}
vint = [{"published": d_("prospectus"), "source": SID["prospectus"], "kind": "listing prospectus", "fy_label": "FY19", "periods": {y: per(y, e) for y, e in pe.items()},
         "eps_gaap": pe, "eps_excluded": {y: said(e) for y, e in pe.items()}, **blank}]
for y in (2020, 2021, 2022):
    e3 = dict(sorted(early_k[y].items()))
    vint.append({"published": d_(f"K{y}"), "source": SID[f"K{y}"], "kind": f"FY{y} 10-K", "fy_label": f"FY{y % 100}", "periods": {z: per(z, e) for z, e in e3.items()},
                 "eps_gaap": e3, "eps_excluded": {z: said(e) for z, e in e3.items()}, **blank, **({**groups(2022), **words(2022)} if y == 2022 else {})})
for y in (2023, 2024, 2025):
    p, f = p_(f"K{y}"), FY[y]
    k_eps = EPS_ROW if y == 2025 else r"(Net )?[Ee]arnings( \(loss\))? per share attributable to common stockholders, diluted"
    e3, r3, s3_ = row(p, k_eps, 3), row(p, "Revenue", 3), row(p, SH, 3)
    assert (e3[0], r3[0], s3_[0]) == (f["eps"], f["rev"], f["sh"]), (y, e3, r3, s3_)
    hist = list(range(2023, y + 1))
    for i, z in enumerate(reversed(hist)):
        assert (e3[i], r3[i], s3_[i]) == (FY[z]["eps"], FY[z]["rev"], FY[z]["sh"]), (y, z)         # no year restated
    a = next(q["fy_actual"] for q in prints if q["q"] == 4 and q["fy"] == y)
    vint.append({"published": d_(f"K{y}"), "source": SID[f"K{y}"], "kind": f"FY{y} 10-K", "fy_label": f"FY{y % 100}", "periods": {str(y - i): per(y - i, e3[i]) for i in (2, 1, 0)},
                 "eps_normalized": {str(z): FY[z]["eps"] for z in hist}, "eps_gaap": {str(z): FY[z]["eps"] for z in hist}, "eps_excluded": {},
                 "one_off_tests": {str(z): one_off(z, SID[f"K{z}"]) for z in hist},
                 "revenue_usd_b": {str(z): round(FY[z]["rev"] / 1e6, 4) for z in hist}, "diluted_shares_m": {str(z): M(FY[z]["sh"]) for z in hist},
                 "prev_fy_pretax_margin": a["pretax_margin"], "check_year": y, "tax_rate": a["tax_rate"], "prev_fy_revenue_growth": a["revenue_growth"],
                 **groups(y), **{x: a[x] for x in ("revenue_note", "shares_note", "normalization")}, **words(y)})

# ── no dividend, the repurchase program ──────────────────────────────────────
no_dividend = [{"published": d_(f"K{y}"), "source": SID[f"K{y}"], "quote": quote(p_(f"K{y}"), "We have never declared nor paid cash dividends on our capital stock.")}
               for y in range(2022, 2026)]
buyback_programs = [
    {"published": d_("Q2 2023"), "source": SID["Q2 2023"], "text": "a repurchase program of up to $1.0 billion",
     "quote": quote(p_("Q2 2023"), "Our Board of Directors has authorized a stock repurchase program of up to $1.0 billion of our outstanding Class A common stock.")},
    {"published": d_("K2025"), "source": SID["K2025"], "text": "no repurchase program (the one of August 2023 was ended in January 2026)",
     "quote": quote(p_("K2025"), "In January 2026, the Company terminated the Share Repurchase Program.")}]

# ── the live themes, read on each 10-K ───────────────────────────────────────
theme_reads = []
Q_CLOUD = "We depend on computing infrastructure operated by Amazon Web Services (“AWS”), Microsoft, and other third parties to support some of our customers"
Q_RIV = "In addition, our competitors include large enterprise software companies, government contractors, and system integrators."
Q_AIP = {2023: "AIP leverages the power of our existing machine learning technologies alongside large language models (“LLMs”) directly within Gotham and/or Foundry",
         2024: "AIP leverages the power of our existing machine learning technologies alongside generative AI models, including large language models (“LLMs”), directly within Gotham and/or Foundry",
         2025: "AIP is our generative artificial intelligence (“AI”) platform"}
Q_PEER = "we and our peers and competitors are investing more significantly in AI"
for y in range(2022, 2026):
    p, d, s, doc = p_(f"K{y}"), d_(f"K{y}"), SID[f"K{y}"], f"FY{y} 10-K"
    low = flat(p).lower()
    assert not re.search(r"streaming|\bglp|obesity|electric vehicle|cryptocurrenc|e-commerce|blockchain|energy transition", low), (y, "a theme word to read first")
    assert not re.search(r"ai companies|ai labs|frontier model|foundation model compan|model providers", low), (y, "words on AI companies to read first")
    add = lambda theme, reading, **kw: theme_reads.append({"theme": theme, "published": d, "source": s, "doc": doc, "reading": reading, **kw})
    out = "out of scope: a seller of data software to governments and companies, and "
    add("CLOUD", f"the company's software runs in public clouds and elsewhere ('{quote(p, Q_CLOUD)}'); cloud vendors host it and are not named as its replacement, so CLOUD stays off the watch list")
    add("ECOMMERCE", out + "not a retailer or distributor")
    add("STREAMING", out + "no television network or pay-TV business")
    add("ENERGY_TRANSITION", out + "no reserves and no refinery")
    add("EV", out + "no vehicles or fuel")
    add("CRYPTO", out + "no payments network, bank or exchange")
    add("GLP1", out + "no food, beverage or medical device")
    riv = quote(p, Q_RIV)
    if y == 2022:
        assert "generative" not in low and "large language model" not in low
        add("GENAI", f"the scope names software; the {doc} does not mention generative AI, and its rivals are named as '{riv}', so GENAI is live but off the watch list")
    else:
        peer = f" It adds that '{quote(p, Q_PEER)}', which names no AI company as a substitute." if y >= 2024 else ""
        assert (Q_PEER in flat(p)) == (y >= 2024), y
        add("GENAI", f"the scope names software; the {doc} has generative AI as the company's own product ('{quote(p, Q_AIP[y])}'), and its rivals are named as '{riv}'{peer} "
                     "GENAI is live but off the watch list")


# ── rule T over the annual changes public on the first buildable date ────────
def rt(vals, unit, unit_name, lower, src):
    v = sorted(vals.values())
    n = len(v)
    med = v[n // 2] if n % 2 else (v[n // 2 - 1] + v[n // 2]) / 2
    worst, best = (v[-1], v[0]) if lower else (v[0], v[-1])
    r = lambda x: math.floor(x / unit + 0.5) * unit
    return {"unit": unit, "unit_name": unit_name, "lower_is_better": lower, "values": vals, "source": src,
            "thresholds": {"BEAR": r(worst + (worst - med)), "BASE": r(worst), "BULL": r(med), "XBULL": r(best)}}


raw_t, src_t = {}, {}
for y in range(2019, 2023):                 # the latest 10-K before the first buildable date with both years: the statement of three years
    kk = min(y + 1, 2022)
    i = kk - y
    raw_t[y] = {n: tuple(reversed(row(p_(f"K{kk}"), l, 3)[i:i + 2])) for n, l in (("rev", "Revenue"), ("gross", "Gross profit"), ("oi", OI), ("opex", OX))}
    src_t[y] = SID[f"K{kk}"]
dl = row(p_("prospectus"), "Deferred revenue, current and noncurrent", 3)                    # at the ends of 2018 and 2019 and in June 2020
raw_t[2019]["deferred"] = (M(dl[0]), M(dl[1]))
DN = lambda p, i: M(row(p, r"Deferred revenue(\(1\))?", 2)[i] + row(p, r"Deferred revenue, noncurrent(\(1\))?", 2)[i])
for y in (2020, 2021, 2022):
    raw_t[y]["deferred"] = (DN(p_(f"K{y}"), 1), DN(p_(f"K{y}"), 0))
assert raw_t[2020]["deferred"][0] == raw_t[2019]["deferred"][1] and raw_t[2022]["deferred"][1] == DEF[(2022, 4)]
f, g = FY[2023], FY["2022 prior"]
raw_t[2023] = {**{n: (g[n], f[n]) for n in ("rev", "gross", "oi", "opex")}, "deferred": (DEF[(2022, 4)], DEF[(2023, 4)])}
src_t[2023] = SID["Q4 2023"]
RT = {n: {} for n in ("revenue", "deferred", "gross_margin", "opex_gap", "op_margin")}
for y in sorted(raw_t):
    t = raw_t[y]
    RT["revenue"][str(y)], RT["deferred"][str(y)] = pct(*t["rev"]), pct(*t["deferred"])
    RT["gross_margin"][str(y)] = round((t["gross"][1] / t["rev"][1] - t["gross"][0] / t["rev"][0]) * 10000, 1)
    RT["op_margin"][str(y)] = round((t["oi"][1] / t["rev"][1] - t["oi"][0] / t["rev"][0]) * 10000, 1)
    RT["opex_gap"][str(y)] = round((t["opex"][1] / t["opex"][0] - t["rev"][1] / t["rev"][0]) * 100, 1)
SRC = ", ".join(f"{s} ({y})" for y, s in src_t.items()) + f"; deferred revenue from {SID['prospectus']} (2019) and the 10-K of each later year"
rule_t = {"revenue": rt(RT["revenue"], 1, "%", False, SRC), "deferred": rt(RT["deferred"], 1, "%", False, SRC), "gross_margin": rt(RT["gross_margin"], 10, "bp", False, SRC),
          "opex_gap": rt(RT["opex_gap"], 1, "pp", True, SRC), "op_margin": rt(RT["op_margin"], 10, "bp", False, SRC)}

quote(p_("K2024"), "From September 30, 2020 through November 25, 2024, our Class A common stock was listed on the NYSE under the symbol “PLTR”.")
L20 = "Our Class A common stock has been listed on the New York Stock Exchange (the “NYSE”) under the symbol “PLTR” since September 30, 2020."
listing = {"first_trading_day": "2020-09-30", "exchange": "New York Stock Exchange", "symbol": "PLTR", "source": SID["K2020"], "published": d_("K2020"), "quote": quote(p_("K2020"), L20),
           "moved": {"exchange": "Nasdaq", "on": "2024-11-26", "published": d_("nasdaq"), "source": SID["nasdaq"],
                     "quote": quote(p_("nasdaq"), "trading will begin on Nasdaq at market open on November 26, 2024.")}}

# ── the price series against prices the filings print ────────────────────────
pc = retro_tool.chart("PLTR")
assert not pc.get("events"), "a split or dividend needs its encoding first"
po, pq = pc["meta"]["gmtoffset"], pc["indicators"]["quote"][0]
raw_px = {dt.datetime.fromtimestamp(t + po, dt.timezone.utc).date().isoformat(): (pq["high"][i], pq["low"][i], pq["close"][i])
          for i, t in enumerate(pc["timestamp"]) if pq["close"][i] is not None}
MON = "January February March April May June July August September October November December".split()
n_px = 0
for p in [path(a, "10-Q__*.rows.txt") for a in TENQ.values()] + [p_(f"K{y}") for y in (2023, 2024, 2025)]:
    for x in lines(p):                      # the monthly average repurchase prices, inside the month's range
        m = re.match(r"(\w+) 1, (20\d\d) - \w+ \d+, 20\d\d \| [\d,]+ \| ([\d.]+) \|", x)
        if m:
            span = [k for k in raw_px if k.startswith(f"{m.group(2)}-{MON.index(m.group(1)) + 1:02d}")]
            assert min(raw_px[k][1] for k in span) - 0.01 <= float(m.group(3)) <= max(raw_px[k][0] for k in span) + 0.01, x
            CHECK.setdefault(p, []).append(x)
            n_px += 1
assert n_px == 24, n_px

adds_nothing = [
    "S-1 of 2020-08-25 and its amendments (superseded by the prospectus of 2020-09-30), and the 8-Ks of 2020-09-22, 2020-09-25 and 2020-09-29 before the listing",
    "the quarterly releases and 10-Qs of Q3 2020 to Q3 2022: quarters only, before the first positive year",
    f"the 10-Qs beyond their releases: each repeats the quarter (asserted for the {len(TENQ)} quarters from Q1 2023 that have one); government and commercial revenue only there",
    "8-Ks of 2021-04-02, 2022-04-01 and 2022-07-01 (credit agreements), 2021-05-10 and 2021-07-02 (unregistered shares), 2022-12-28 (charter), all before the first buildable date",
    "8-Ks on directors, officers and votes from 2024 (2024-06-07, 2025-02-27, 2025-06-09, 2026-06-09)"]
sheet = {
    "_doc": "Dated fact sheet for PLTR (Palantir Technologies Inc.), generated by retro/generators/pltr/gen_pltr.py from the filings; every value carries its source and "
            "publication date. Rules and calls: retro/README.md, \"PLTR\". Never edit by hand; a later batch appends with its own generator.",
    "ticker": "PLTR", "company": "Palantir Technologies Inc.", "price_basis": "Yahoo's close, the price as traded: no split and no dividend to the end of the range",
    "series_start": "2020-09-30", "listing": listing, "sources": SOURCES, "q4_losses": q4_losses, "history_vintages": vint, "restatements": [],
    "prints": prints, "guide_words": [], "guides": [], "dividends": [], "no_dividend": no_dividend, "buyback_programs": buyback_programs, "events": [], "splits": [],
    "distributions": [], "company_names": [], "theme_reads": theme_reads, "notes": [], "adds_nothing": adds_nothing, "rule_t": rule_t}
out = A.out or os.path.join(REPO, "retro", "facts", "PLTR.json")
with open(out, "w", encoding="utf-8") as fh:
    json.dump(sheet, fh, ensure_ascii=False, indent=1)
    fh.write("\n")
ck = A.checklist or os.path.join(SP, "checklist_pltr.json")
with open(ck, "w", encoding="utf-8") as fh:
    json.dump({p: sorted(set(v)) for p, v in CHECK.items()}, fh, ensure_ascii=False, indent=1)
print(f"{out}: {len(SOURCES)} sources, {len(vint)} vintages, {len(prints)} prints; {ck}: {sum(len(set(v)) for v in CHECK.values())} strings; {n_px} monthly repurchase prices")
