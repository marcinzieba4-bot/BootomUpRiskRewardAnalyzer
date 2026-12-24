#!/usr/bin/env python3
"""Generate retro/facts/UBER.json (Uber Technologies, Inc., CIK 1543151, NYSE: UBER) for the whole history, 2019-05-10 to 2026-12-18, from the filings.

The discipline of the other generators (retro/README.md, "UBER"): each figure from its own row by label, each quoted sentence asserted present in
its own filing, every derived figure (growth rate, margin, one-off test, rule-T value) computed here, never typed, and a verbatim checklist
written. The sheet holds: the two offering documents, the seven 10-Ks and the seven Q4 releases, whose full years decide the gate (losses,
then two profits distorted by one-off benefits, then 2025); the four releases from Q4 2025 on, each quarter asserted against its 10-Q; the
release of the quarter before them; the text notes; the 10-Ks' own words for the durability and theme calls; and the rule-T values of the filings
public on the first buildable date. Run:

    python3 retro/tools/edgar.py index 1543151 <dir>
    python3 retro/tools/edgar.py fetch 1543151 <dir> --from 2019-04-01 --to 2026-12-20 --forms 8-K 10-K 10-Q S-1 S-1/A 424B4 8-A12B
    python3 -I retro/generators/uber/gen_uber.py --filings <dir> [--out retro/facts/UBER.json]
    python3 -I retro/tools/verbatim.py <dir>/checklist_uber.json

A later range appends with its own gen_uber_<range>.py, asserting this sheet's facts unchanged.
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
_ap.add_argument("--out", help="fact sheet to write (default retro/facts/UBER.json)")
_ap.add_argument("--checklist", help="verbatim checklist to write (default <filings>/checklist_uber.json)")
A = _ap.parse_args()
SP = os.path.abspath(A.filings)
sys.path.insert(0, os.path.join(REPO, "retro"))
import retro_tool  # noqa: E402

ET = ZoneInfo("America/New_York")
CUT = "2026-12-18"
CIK = 1543151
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


def row(p, label, n, nth=0, after=None):
    """The nth row of that label holding exactly n figures (10-K and 10-Q tables), after a heading where one is given."""
    ls = lines(p)
    i0 = next(i for i, x in enumerate(ls) if x.startswith(after)) if after else 0
    hits = [x for x in ls[i0:] if re.sub(r"\s*\(\d\)$", "", x.split("|")[0].strip()) == label and len(values(x)) == n]
    assert len(hits) > nth, (p, label, n, len(hits))
    CHECK.setdefault(p, []).append(hits[nth])
    return values(hits[nth])


def published(acc):
    """The acceptance-time rule: accepted at or after 16:00 ET, the next trading day; otherwise that day."""
    t = dt.datetime.fromisoformat(FILINGS[acc][1].replace("Z", "+00:00")).astimezone(ET)
    day = t.date().isoformat()
    if t.hour >= 16 or day not in TDAYS:
        day = next(d for d in TDAYS if d > day)
    assert FILINGS[acc][0] <= CUT, acc
    when = "after the close" if t.hour >= 16 else ("before the open" if (t.hour, t.minute) < (9, 30) else "during the session")
    return day, f"{t:%Y-%m-%d %H:%M} ET ({when})"


pct = lambda a, b: round((b / a - 1) * 100, 1)
SOURCES, ACCS = {}, set()


def source(sid, acc, pattern, title):
    p = path(acc, pattern + ".rows.txt")
    day, filed = published(acc)
    name = os.path.basename(p).split("__")[1].replace(".rows.txt", "")
    SOURCES[sid] = {"published": day, "filed": filed, "title": title,
                    "url": f"https://www.sec.gov/Archives/edgar/data/{CIK}/{acc.replace('-', '')}/{name}.htm"}
    ACCS.add(acc)
    return p, day


# ── the filings ──────────────────────────────────────────────────────────────
R = "EX-99.1__*"
LIST = [  # (key, accession, file pattern, title), in the order they became public
    ("S1", "0001193125-19-103850", "S-1__*", "Uber Technologies, Inc. S-1, registration statement of the initial public offering"),
    ("PROS", "0001193125-19-144716", "424B4__*", "Uber Technologies, Inc. 424B4, prospectus of the initial public offering"),
    ("Q419", "0001543151-20-000005", R, "Uber Q4 2019 earnings release (8-K, exhibit 99.1)"),
    ("K19", "0001543151-20-000010", "10-K__*", "Uber Technologies, Inc. FY2019 10-K"),
    ("Q420", "0001543151-21-000008", R, "Uber Q4 2020 earnings release (8-K, exhibit 99.1)"),
    ("K20", "0001543151-21-000014", "10-K__*", "Uber Technologies, Inc. FY2020 10-K"),
    ("Q421", "0001543151-22-000004", R, "Uber Q4 2021 earnings release (8-K, exhibit 99.1)"),
    ("K21", "0001543151-22-000008", "10-K__*", "Uber Technologies, Inc. FY2021 10-K"),
    ("Q422", "0001543151-23-000004", R, "Uber Q4 2022 earnings release (8-K, exhibit 99.1)"),
    ("K22", "0001543151-23-000010", "10-K__*", "Uber Technologies, Inc. FY2022 10-K"),
    ("Q423", "0001543151-24-000008", R, "Uber Q4 2023 earnings release (8-K, exhibit 99.1)"),
    ("K23", "0001543151-24-000012", "10-K__*", "Uber Technologies, Inc. FY2023 10-K"),
    ("Q424", "0001543151-25-000004", R, "Uber Q4 2024 earnings release (8-K, exhibit 99.1)"),
    ("K24", "0001543151-25-000008", "10-K__*", "Uber Technologies, Inc. FY2024 10-K"),
    ("Q225", "0001543151-25-000020", R, "Uber Q2 2025 earnings release (8-K, exhibit 99.1)"),
    ("Q325", "0001543151-25-000030", R, "Uber Q3 2025 earnings release (8-K, exhibit 99.1)"),
    ("Q425", "0001543151-26-000011", R, "Uber Q4 2025 earnings release (8-K, exhibit 99.1)"),
    ("GETIR", "0001552781-26-000043", R, "Uber press release of 2026-02-09 on Getir (8-K, exhibit 99.1)"),
    ("K25", "0001543151-26-000015", "10-K__*", "Uber Technologies, Inc. FY2025 10-K"),
    ("Q126", "0001543151-26-000019", R, "Uber Q1 2026 earnings release (8-K, exhibit 99.1)"),
    ("T126", "0001543151-26-000022", "10-Q__*", "Uber Technologies, Inc. Q1 2026 10-Q"),
    ("DH", "0001552781-26-000382", R, "Uber press release of 2026-07-16 on Delivery Hero (8-K, exhibit 99.1)"),
    ("Q226", "0001543151-26-000027", R, "Uber Q2 2026 earnings release (8-K, exhibit 99.1)"),
    ("NOTES", "0001552781-26-000486", "8-K__*", "Uber 8-K of 2026-09-15: euro senior notes"),
    ("Q326", "0001543151-26-000039", R, "Uber Q3 2026 earnings release (8-K, exhibit 99.1)")]
P, D, SID = {}, {}, {}
for i, (k, acc, pat, title) in enumerate(LIST):
    SID[k] = f"UB{i + 1}"
    P[k], D[k] = source(SID[k], acc, pat, title)
assert [s["published"] for s in SOURCES.values()] == sorted(s["published"] for s in SOURCES.values())


def shares(p, n):
    """The diluted share row that holds n counts in thousands, in millions."""
    x = [z for z in lines(p) if re.match(r"Diluted \|", z) and len(values(z)) == n and values(z)[-1] > 1000][0]
    CHECK.setdefault(p, []).append(x)
    return [round(v / 1000, 3) for v in values(x)]


def eps(p, n):
    x = [z for z in lines(p) if re.match(r"Diluted \|", z) and len(values(z)) == n and max(abs(v) for v in values(z)) < 100][0]
    CHECK.setdefault(p, []).append(x)
    return values(x)


def first(p, labels, n):
    for lab in labels:
        try:
            return row(p, lab, n)
        except AssertionError:
            continue
    raise AssertionError((p, labels, n))


COR = "Cost of revenue, exclusive of depreciation and amortization shown separately below"
OI = ("Income from operations", "Income (loss) from operations", "Loss from operations")
PTI = ("Income before income taxes and loss from equity method investments", "Income before income taxes and income (loss) from equity method investments",
       "Income (loss) before income taxes and income (loss) from equity method investments", "Income (loss) before income taxes and income from equity method investments",
       "Income (loss) before income taxes and loss from equity method investments", "Income before income taxes and income/loss from equity method investments")
NI = ("Net income attributable to Uber Technologies, Inc.", "Net income (loss) attributable to Uber Technologies, Inc.", "Net loss attributable to Uber Technologies, Inc.")
TAX = ("Provision for (benefit from) income taxes",)

# ── each full year's per-share result, from every filing that decides the gate ─
S1E = row(P["S1"], "Basic and diluted net income (loss) per common share", 5)                    # 2014-2018, 2018 a dash: $0.00
assert row(P["PROS"], "Basic and diluted net income (loss) per common share", 5) == S1E and S1E == [-1.68, -6.57, -0.90, -9.46, 0.0]
KE = {y: eps(P["K" + y[2:]], 3) for y in ("2019", "2020", "2021", "2022", "2023", "2024", "2025")}
QE = {y: eps(P["Q4" + y[2:]], 4)[3] for y in KE}
ALL = {**{str(2014 + i): e for i, e in enumerate(S1E)}, **QE}
for y, v in KE.items():
    assert v == [ALL[str(int(y) - 2 + i)] for i in range(3)], (y, v)       # no 10-K restates an earlier year's EPS
assert [y for y in ALL if ALL[y] > 0] == ["2023", "2024", "2025"]


# ── the one-off tests: items the filing lists as one-off, in USD millions ─────
def bn(k, s):
    quote(P[k], s)
    return round(float(re.search(r"\$([\d.]+) billion", s).group(1)) * 1000, 1)


def full(k, y):
    p = P[k]
    f = lambda labs: first(p, labs, 4)[3] if k.startswith("Q4") else first(p, labs, 3)[2]
    n = 4 if k.startswith("Q4") else 3
    return {"rev": f(("Revenue",)), "cor": f((COR,)), "oi": f(OI), "pti": f(PTI), "tax": f(TAX), "ni": f(NI), "eps": eps(p, n)[-1], "sh": shares(p, n)[-1]}


FULL = {y: full("Q4" + y[2:], y) for y in ("2023", "2024", "2025")}
KF = {y: full("K" + y[2:], y) for y in FULL}
assert FULL == KF, (FULL, KF)                                               # each 10-K repeats its release's year
eq23 = bn("Q423", "Net income for the year ended December 31, 2023 includes a $1.6 billion net benefit (pre-tax) from revaluations of Uber’s equity investments.")
s24 = "Net income for the year ended December 31, 2024 includes a $6.4 billion benefit from a tax valuation release and a $1.8 billion net benefit (pre-tax) from revaluations"
va24, eq24 = bn("Q424", s24), round(float(re.findall(r"\$([\d.]+) billion", s24)[1]) * 1000, 1)
s25 = ("Net income for the year ended December 31, 2025 includes a $5.0 billion benefit from a tax valuation release and a $97 million net headwind (pre-tax) from "
       "revaluations of Uber’s equity investments.")
va25 = bn("Q425", s25)
va25k = -[v for v in (values(x) for x in lines(P["K25"]) if x.startswith("Changes in valuation allowances(2) |")) if v][0][0]
CHECK[P["K25"]].append(next(x for x in lines(P["K25"]) if x.startswith("Changes in valuation allowances(2) |")))
stock25 = -[v for v in (values(x) for x in lines(P["K25"]) if x.startswith("Loss on subsidiary stock |")) if v][0][0]
CHECK[P["K25"]].append(next(x for x in lines(P["K25"]) if x.startswith("Loss on subsidiary stock |")))
quote(P["K25"], "Net income attributable to Uber Technologies, Inc. was $10.1 billion, which includes: (i) a $5.0 billion benefit from the release of our Netherlands’ deferred tax "
      "assets valuation allowance and (ii) the unfavorable impact of a pre-tax unrealized loss on debt and equity securities, net, of $97 million")
quote(P["Q425"], "tax effects from a stock loss in Q1 2025, and a release of our valuation allowance on the Netherlands deferred tax assets in Q3 2025.")
assert (va25k, stock25) == (5011.0, 620.0)
legal = {k: row(P["Q4" + k[2:]], "Legal, tax, and regulatory reserve changes and settlements" if k != "2025" else
                "Legal, non-income tax, and regulatory reserve changes and settlements", 4)[3] for k in FULL}


def one_off(y, ch, be, src):
    ni = FULL[y]["ni"]
    c, b = sum(ch.values()), sum(be.values())
    benefits_out = b > 0 and b > ni - b              # the mirror: listed one-off benefits larger than the year's income without them
    charges_out = c > 0 and ni < (ni + c) / 2        # the AAPL FY2002 test: reported income under half the income without the listed charges
    return {"fy": int(y), "eps_gaap": FULL[y]["eps"], "net_income_m": ni, "listed_charges_m": ch, "listed_benefits_m": be,
            "income_without_benefits_m": round(ni - b, 1), "income_without_items_m": round(ni + c - b, 1), "ratio_net": round(ni / (ni + c - b), 2),
            "distorted": benefits_out or charges_out, "kept": not (benefits_out or charges_out), "source": src}


RES, REV_ = "legal, tax and regulatory reserve changes and settlements", "net revaluation of equity investments (pre-tax)"
VAL = "release of the tax valuation allowance"
T23 = one_off("2023", {RES: legal["2023"]}, {REV_: eq23}, SID["Q423"])
T24 = one_off("2024", {RES: legal["2024"]}, {VAL: va24, REV_: eq24}, SID["Q424"])
T25 = one_off("2025", {RES: legal["2025"], REV_: 97.0}, {VAL: va25}, SID["Q425"])
T25K = one_off("2025", {RES: legal["2025"], REV_: 97.0}, {VAL: va25k}, SID["K25"])
assert [t["kept"] for t in (T23, T24, T25, T25K)] == [False, False, True, True], (T23, T24, T25, T25K)
assert T25K["net_income_m"] - va25k == 5042.0 and va25k + stock25 > FULL["2025"]["ni"] - va25k - stock25        # the close call the README discloses
assert (FULL["2024"]["ni"] - 8200) < 8200 and T23["ratio_net"] > 2 and T24["ratio_net"] > 2                  # out on either reading of the test
why = {"2023": f"$1.6 billion of the year's $1.9 billion of net income is a net gain on the revaluation of equity investments, more than the ${(FULL['2023']['ni'] - eq23) / 1000:.1f} billion "
               "without it (the mirror test)",
       "2024": f"a $6.4 billion release of a tax valuation allowance and $1.8 billion of net gains on equity investments are more than the "
               f"${(FULL['2024']['ni'] - va24 - eq24) / 1000:.1f} billion of net income without them (the mirror test)"}
q4_years = []
for y in KE:
    t = {"2023": T23, "2024": T24, "2025": T25}.get(y)
    q4_years.append({"fy": int(y), "eps": QE[y], "published": D["Q4" + y[2:]], "source": SID["Q4" + y[2:]], "kept": bool(t and t["kept"]), **({"why_out": why[y]} if y in why else {})})

# ── the prints: Q4 2025 to Q3 2026 ───────────────────────────────────────────
TQ = {"Q126": "0001543151-26-000022", "Q226": "0001543151-26-000032", "Q326": "0001543151-26-000041"}
SEG = ("Mobility", "Delivery", "Freight")
GUIDES = {  # the outlook lines: gross bookings, then non-GAAP earnings per share; display only (the README says why)
    "Q425": ("Gross Bookings of $52.0 billion to $53.5 billion, representing growth of 17% to 21% YoY on a constant currency basis.", "Non-GAAP EPS of $0.65 to $0.72, representing growth of 37% YoY at the midpoint."),
    "Q126": ("Gross Bookings of $56.25 billion to $57.75 billion, representing growth of 18% to 22% YoY on a constant-currency basis.", "Non-GAAP EPS of $0.78 to $0.82, representing growth of 31% to 38% YoY."),
    "Q226": ("Gross Bookings of $58.25 billion to $60.25 billion, representing growth of 18% to 22% YoY on a constant-currency basis.", "Non-GAAP EPS of $0.84 to $0.88, representing growth of 28% to 35% YoY."),
    "Q326": ("Gross Bookings of $63.25 billion to $65.25 billion, representing growth of 18% to 22% YoY on a constant-currency basis.", "Non-GAAP EPS of $0.95 to $0.99, representing growth of 34% to 39% YoY.")}
MODEL = {  # the words on business model changes, and the constant-currency points they state
    "Q425": (None, 0.0),
    "Q126": ("Business model changes negatively impacted total revenue YoY growth by 9 percentage points, or 8 percentage points on a constant currency basis.", 8.0),
    "Q226": ("Business model changes negatively impacted total revenue YoY growth by 8 percentage points on a reported and constant currency basis.", 8.0),
    "Q326": ("Business model changes negatively impacted total revenue YoY growth by 8 percentage points on a reported and constant currency basis.", 8.0)}


def pcts(p, label, need):
    """The highlights row 'label | prior | current | x% | y%' at its first place: the figures, then the stated percentages."""
    x = next(z for z in lines(p) if re.sub(r"\s*\(\d\)$", "", z.split("|")[0].strip()) == label and z.count("%") == need)
    CHECK.setdefault(p, []).append(x)
    return values(x)[:2], [float(v) for v in re.findall(r"\(?(-?\d+)\)?%", x)]


def derived(r):
    m = lambda a, b: a / b * 100
    gm = lambda s: 100 - m(r["cor" + s + "_m"], r["rev" + s + "_m"])
    om = lambda s: m(r["oi" + s + "_m"], r["rev" + s + "_m"])
    return {"revenue_b": round(r["rev_m"] / 1000, 4), "revenue_pct": pct(r["rev_prior_m"], r["rev_m"]), "trips_pct": pct(r["trips_prior_m"], r["trips_m"]),
            "bookings_pct": pct(r["bookings_prior_m"], r["bookings_m"]), "gross_margin": round(gm(""), 2), "gross_margin_bp": round((gm("") - gm("_prior")) * 100, 1),
            "op_margin": round(om(""), 2), "op_margin_bp": round((om("") - om("_prior")) * 100, 1)}


prints = []
FCF = [x for x in lines(P["Q425"]) if x.startswith("Free cash flow (1) |")][1]
CHECK[P["Q425"]].append(FCF)
ttm = values(FCF)[1]
assert ttm == 9763.0, FCF
for k in ("Q425", "Q126", "Q226", "Q326"):
    p, qn, y = P[k], int(k[1]), 2000 + int(k[2:])
    q, n = f"Q{qn} {y}", 2 if qn == 1 else 4
    g = lambda labs: first(p, labs, n)[:2]
    s = {"rev": g(("Revenue",)), "cor": g((COR,)), "oi": g(OI), "ni": g(NI), "eps": eps(p, n)[:2], "sh": shares(p, n)[:2]}
    if k in TQ:                    # the quarter against its 10-Q
        t = path(TQ[k], "10-Q__*.rows.txt")
        ACCS.add(TQ[k])
        assert (first(t, ("Revenue",), n)[:2], first(t, (COR,), n)[:2], first(t, OI, n)[:2], first(t, NI, n)[:2], eps(t, n)[:2], shares(t, n)[:2]) == tuple(s.values()), q
    trips, tp = pcts(p, "Trips", 1)
    gb, gp = pcts(p, "Gross Bookings", 2)
    rv, rp = pcts(p, "Revenue", 2)
    maps, mp = pcts(p, "Monthly Active Platform Consumers (“MAPCs”)", 1)
    fc = [x for x in lines(p) if x.startswith("Free cash flow (1) |")][0]
    CHECK[p].append(fc)
    if qn < 4:
        ttm = ttm + values(fc)[1] - values(fc)[0]
    assert rv == s["rev"], (q, rv)
    cash = float(re.search(r"Unrestricted cash, cash equivalents, and short-term investments were \$([\d.]+) billion", quote(
        p, re.search(r"Unrestricted cash, cash equivalents, and short-term investments were \$[\d.]+ billion", flat(p)).group(0))).group(1))
    r = {"rev_m": s["rev"][1], "rev_prior_m": s["rev"][0], "cor_m": s["cor"][1], "cor_prior_m": s["cor"][0], "oi_m": s["oi"][1], "oi_prior_m": s["oi"][0],
         "ni_m": s["ni"][1], "eps_q": s["eps"][1], "eps_q_prior": s["eps"][0], "dil_sh_m": s["sh"][1], "trips_m": trips[1], "trips_prior_m": trips[0],
         "bookings_m": gb[1], "bookings_prior_m": gb[0], "mapc_m": maps[1], "mapc_pct": mp[0], "bookings_cc": gp[1], "revenue_cc": rp[1], "cash_b": cash, "ttm_fcf_m": ttm}
    d = derived(r)
    assert abs(d["trips_pct"] - tp[0]) <= 0.51 and abs(d["bookings_pct"] - gp[0]) <= 0.51 and abs(d["revenue_pct"] - rp[0]) <= 0.51, (q, d, tp, gp, rp)
    bq, eq = GUIDES[k]
    quote(p, bq), quote(p, eq)
    nq = f"Q{qn % 4 + 1} {y + (qn == 4)}"
    quote(p, f"For {nq}, we anticipate:")
    mw, mpts = MODEL[k]
    if mw:
        quote(p, mw)
    else:
        assert "usiness model changes" not in " ".join(x for x in lines(p) if x.startswith("•Revenue")), k
    item = re.search(r"which includes a (\$[\d.]+ (?:billion|million) net (?:headwind|benefit|loss|tailwind)) \(pre-tax\) from revaluations of Uber’s equity investments", flat(p))
    quote(p, item.group(0))
    prints.append({"quarter": q, "fy": y, "q": qn, "published": D[k], "source": SID[k], "release": D[k], "release_time": SOURCES[SID[k]]["filed"], "raw": r, **d,
                   "eps_item": f"net income includes a {item.group(1)} (pre-tax) from revaluations of equity investments",
                   "shares_note": "the quarter's average diluted shares, as the release prints them", "next_print": f"{nq} results (the release date was not yet public)",
                   "guide": {"fy": y + (qn == 4), "eps": None, "none_given": "no release, 10-Q or 10-K guides revenue, a GAAP margin or a GAAP EPS in numbers",
                             "period": nq, "bookings_usd_b": [float(x) for x in re.findall(r"\$([\d.]+) billion", bq)], "bookings_cc": [int(x) for x in re.findall(r"(\d+)%", bq)],
                             "bookings_quote": bq, "adj_eps": [float(x) for x in re.findall(r"\$([\d.]+\d)", eq)][:2], "adj_eps_quote": eq},
                   "model_change_quote": mw, "model_change_points": mpts})
t25, _ = pcts(P["Q325"], "Trips", 1)
prints[0]["prior_quarter"] = {"quarter": "Q3 2025", "source": SID["Q325"], "trips_pct": pct(*t25)}

# ── the first kept year ──────────────────────────────────────────────────────
f = FULL["2025"]
NORM = ("GAAP diluted EPS; the company's non-GAAP EPS also removes the amortization of acquired intangible assets, which recurs, so it is not used; the history starts with 2025, after the "
        "years without positive earnings per share to 2022 and the distorted years 2023 and 2024")
SEGR = [(s, [v for v in (values(x) for x in lines(P["Q425"]) if x.startswith(s + " |") and x.count("%") == 2) if v]) for s in SEG]
HOLDS = "with a $5.0 billion release of a tax valuation allowance in it"
prints[0]["fy_actual"] = {
    "fy": 2025, "eps": f["eps"], "eps_gaap": f["eps"], "revenue_m": f["rev"], "net_income_m": f["ni"], "diluted_shares_m": f["sh"], "pretax_margin": round(f["pti"] / f["rev"] * 100, 2),
    "tax_rate": round(f["tax"] / f["pti"], 4), "eps_holds": HOLDS, "one_off_test": T25, "excluded": False, "revenue_growth": pct(FULL["2024"]["rev"], f["rev"]),
    "revenue_note": "revenue from 2025: the history starts after the distorted year 2024", "shares_note": "average diluted shares from 2025: one count, no net buyback",
    "normalization": NORM, "note": f"GAAP diluted EPS ${f['eps']:.2f}, the first full year to pass the one-off test, narrowly: its $5.0 billion release of a tax valuation allowance is "
                                  f"less than the ${(f['ni'] - va25) / 1000:.2f} billion of net income without it"}

# ── the vintages ─────────────────────────────────────────────────────────────
Q_BUS = "is a technology platform that uses a massive network, leading technology, operational excellence and product expertise to power movement from point A to point B."
Q_COMP = ("The mobility, delivery, and logistics industries are highly competitive, with well-established and low-cost alternatives that have been available for decades, low barriers to entry, "
          "low switching costs, and well-capitalized competitors in nearly every major geographic region.")
Q_DRV = "Our business would be adversely affected if Drivers were classified as employees, workers or quasi-employees"
Q_SEAS = "We typically expect to experience seasonal impacts to our operating results"
per = lambda y: {"issuer": "Uber Technologies, Inc.", "start": f"{y}-01-01", "end": f"{y}-12-31", "months": 12, "eps_diluted": ALL[str(y)]}
out_note = lambda y: (f"GAAP ${ALL[str(y)]:.2f}; " + why[str(y)]) if str(y) in why else f"GAAP $({-ALL[str(y)]:.2f}), a loss per share" if ALL[str(y)] < 0 else "GAAP $0.00 a share"


def segments(p, y):
    """The year's revenue by segment and its growth on the year before, from the 10-K's MD&A table."""
    out = []
    for s in SEG:
        x = [z for z in lines(p) if re.sub(r"\s*\(\d\)$", "", z.split("|")[0].strip()) == s and len(values(z)) == 2 and values(z)[1] > 1000]
        out.append((s, x))
    tot = FULL[y]["rev"]
    import itertools
    for combo in itertools.product(*(x for _, x in out)):
        if abs(sum(values(z)[1] for z in combo) - tot) < 1.1:
            CHECK.setdefault(p, []).extend(combo)
            return [[s, values(z)[1], pct(*values(z))] for s, z in zip(SEG, combo)]
    raise AssertionError((p, y))


vint = []
for k, kind, ys in (("S1", "S-1", range(2014, 2019)), ("PROS", "prospectus", range(2014, 2019)), ("K19", "FY2019 10-K", range(2017, 2020)), ("K20", "FY2020 10-K", range(2018, 2021)),
                    ("K21", "FY2021 10-K", range(2019, 2022)), ("K22", "FY2022 10-K", range(2020, 2023)), ("K23", "FY2023 10-K", range(2021, 2024)),
                    ("K24", "FY2024 10-K", range(2022, 2025)), ("K25", "FY2025 10-K", range(2023, 2026))):
    last = max(ys)
    kept = [y for y in ys if y == 2025]
    v = {"published": D[k], "source": SID[k], "kind": kind, "fy_label": f"FY{last % 100:02d}", "periods": {str(y): per(y) for y in ys},
         "eps_normalized": {str(y): ALL[str(y)] for y in kept}, "eps_gaap": {str(y): ALL[str(y)] for y in ys},
         "eps_excluded": {str(y): out_note(y) for y in ys if y not in kept}, "one_off_tests": {}, "revenue_usd_b": {}, "diluted_shares_m": {}, "revenue_note": "", "shares_note": "",
         "normalization": ""}
    v["why_out"] = {str(y): why[str(y)] for y in ys if str(y) in why}
    if k in ("K24", "K25"):
        v.update(groups=segments(P[k], str(last)), groups_basis=f"{last} revenue by segment (FY{last} 10-K)", words_from=f"FY{last} 10-K ({SID[k]})",
                 why_quotes=[quote(P[k], x) for x in (Q_BUS, Q_COMP, Q_DRV, Q_SEAS)])
    if k == "K25":
        a = prints[0]["fy_actual"]
        v.update(eps_holds=HOLDS, one_off_tests={"2025": T25K}, revenue_usd_b={"2025": round(f["rev"] / 1000, 4)}, diluted_shares_m={"2025": f["sh"]}, prev_fy_pretax_margin=a["pretax_margin"],
                 check_year=2025, tax_rate=a["tax_rate"], prev_fy_revenue_growth=a["revenue_growth"], revenue_note=a["revenue_note"], shares_note=a["shares_note"],
                 normalization=NORM + f"; 2025's GAAP ${f['eps']:.2f} passes the one-off test narrowly: the $5,011M release of a tax valuation allowance against $5,042M of net income without it; "
                 "the 10-K's tax table also shows a $620M benefit from a loss on subsidiary stock, which is not among the items it says net income includes")
        # the other reading of 2025, a switch in the builder: the subsidiary stock loss as a listed one-off benefit from the filing that first gives its amount
        v["other_reading"] = {"item": "tax benefit on a loss on subsidiary stock", "amount_m": stock25, "benefits_m": va25k + stock25,
                              "income_without_benefits_m": f["ni"] - va25k - stock25, "listed_charges_m": T25K["listed_charges_m"],
                              "release_words": quote(P["Q425"], "tax effects from a stock loss in Q1 2025"), "release_source": SID["Q425"],
                              "tenk_row": next(x for x in lines(P["K25"]) if x.startswith("Loss on subsidiary stock |"))}
    vint.append(v)

# ── no dividend, repurchases, text notes ─────────────────────────────────────
no_dividend = [{"published": D[k], "source": SID[k], "quote": quote(P[k], "We have never declared or paid cash dividends on our capital stock.")} for k in ("K24", "K25")]
buyback_programs = [
    {"published": D["K24"], "source": SID["K24"], "text": "repurchases authorized in February 2024, up to $7.0 billion",
     "quote": quote(P["K24"], "In February 2024, our board of directors authorized the repurchase of up to $7.0 billion")},
    {"published": D["Q225"], "source": SID["Q225"], "text": "a new authorization of up to an additional $20 billion of repurchases",
     "quote": quote(P["Q225"], "New share repurchase program authorized up to an additional $20 billion of common stock")},
    {"published": D["K25"], "source": SID["K25"], "text": "repurchase authorizations of $27.0 billion in total ($7.0 billion of February 2024 and $20.0 billion of July 2025)",
     "quote": quote(P["K25"], "In July 2025, our board of directors authorized an additional $20.0 billion for the repurchase of common stock.")}]
note = lambda k, kind, text, s, **kw: {"published": D[k], "source": SID[k], "kind": kind, "text": text, "quote": quote(P[k], s), **kw}
notes = [
    note("GETIR", "acquisition", "an agreement to acquire Getir's delivery portfolio in Türkiye", "today announced an agreement for Uber to acquire Getir’s delivery portfolio in Türkiye"),
    note("K25", "acquisition", "an agreement to acquire Getir's delivery portfolio in Türkiye, $435 million in cash at the outset", "for $435 million in cash, on a cash and debt free basis"),
    note("T126", "acquisition", "SpotHero, a parking aggregator, bought for about $600 million in cash", "on April 16, 2026, we completed the acquisition of SpotHero, Inc., a leading digital parking aggregator, for total cash consideration of approximately $600 million."),
    note("DH", "offer", "a takeover offer for Delivery Hero at €41.50 a share in cash, an equity value of $14.8 billion, to be funded with cash and new debt",
         "Uber will offer Delivery Hero shareholders cash consideration of €41.50 per share (the “Offer Price”), representing an Equity Value1 of $14.8 billion"),
    note("NOTES", "debt", "€4.5 billion of senior notes sold in September 2026", "completed a registered public offering of €750,000,000 aggregate principal amount")]
m = [int(x.replace(",", "")) for x in re.findall(r"€([\d,]+) aggregate principal amount of the Company’s", flat(P["NOTES"]))][:5]
assert sum(m) == 4_500_000_000, m

# ── the live themes, read on the two 10-Ks that a model quotes ───────────────
Q_AV = "Waymo has introduced a commercialized ridehailing fleet of autonomous vehicles on its own platform"
Q_AV2 = ("use of autonomous vehicles could substantially reduce the cost of providing ridesharing, delivery, or logistics services, which could allow competitors to offer such services at a "
         "substantially lower price as compared to the price available to consumers on our platform.")
theme_reads = []
for k in ("K24", "K25"):
    p, doc = P[k], f"FY{2000 + int(k[1:])} 10-K"
    low = flat(p).lower()
    assert not re.search(r"cyclical|streaming|glp-1|obesity|e-commerce|ecommerce|online retail|cryptocurrenc|blockchain", low), (k, "a theme or durability word to read first")
    add = lambda theme, reading, **kw: theme_reads.append({"theme": theme, "published": D[k], "source": SID[k], "doc": doc, "reading": reading, **kw})
    quote(p, "We use a combination of third-party cloud computing services and co-located data centers in the United States and abroad.")
    quote(p, "this includes market shifts toward electric vehicles (“EVs”)")
    add("CLOUD", f"out of scope: a platform for rides, deliveries and freight, and the {doc} names cloud computing as a service that it buys")
    add("ECOMMERCE", f"out of scope: the {doc} contains no word 'e-commerce'")
    add("STREAMING", f"out of scope: the {doc} contains no word 'streaming'")
    add("ENERGY_TRANSITION", f"out of scope: the company holds no reserves and no refinery, and the {doc} names climate only among its operating and reporting risks")
    add("EV", f"out of scope: the company builds no vehicles or parts and sells no fuel, and the {doc} names electric vehicles as a shift that it has to keep up with")
    add("CRYPTO", f"out of scope: not a payments network, and the {doc} contains no word 'cryptocurrency'")
    add("GENAI", "on the watch list: the theme's scope names mobility, and the 10-K describes driverless fleets as rivals", risk_quote=quote(p, Q_AV), effect_quote=quote(p, Q_AV2))
    add("GLP1", f"out of scope: the {doc} contains no word on weight-loss drugs")

# ── rule T: each annual change from the latest filing public on the first buildable date that reports both years on one basis ─
def rt(vals, unit, unit_name, src):
    v = sorted(vals.values())
    n = len(v)
    med = v[n // 2] if n % 2 else (v[n // 2 - 1] + v[n // 2]) / 2
    r = lambda x: math.floor(x / unit + 0.5) * unit
    return {"unit": unit, "unit_name": unit_name, "lower_is_better": False, "values": vals, "source": src,
            "thresholds": {"BEAR": r(v[0] + (v[0] - med)), "BASE": r(v[0]), "BULL": r(med), "XBULL": r(v[-1])}}


PAIR = {}     # year -> ((revenue, cost, operating income) of the year before, of the year)
s5 = [row(P["S1"], lab, 5, nth=1) for lab in ("Revenue", COR, "Loss from operations")]      # the first five-figure rows are the pro forma table
assert [x[3:] for x in s5] == [first(P["K19"], (lab,), 3)[:2] for lab in ("Revenue", COR, "Loss from operations")], s5
for i in range(1, 3):
    PAIR[2014 + i] = tuple(tuple(x[j] for x in s5) for j in (i - 1, i))
PAIR[2017] = tuple(tuple(x[j] for x in s5) for j in (2, 3))
for k, y in (("K19", 2018), ("K20", 2019), ("K21", 2020), ("K22", 2021), ("K23", 2022), ("K24", 2023), ("K24", 2024)):
    t3 = [first(P[k], ("Revenue",), 3), first(P[k], (COR,), 3), first(P[k], OI, 3)]
    last = 2000 + int(k[1:])
    j = y - (last - 2)
    PAIR[y] = tuple(tuple(x[c] for x in t3) for c in (j - 1, j))
q4 = [first(P["Q425"], ("Revenue",), 4), first(P["Q425"], (COR,), 4), first(P["Q425"], OI, 4)]
PAIR[2025] = tuple(tuple(x[c] for x in q4) for c in (2, 3))
KPI = {}      # trips and gross bookings: the year before, the year
s3 = {lab: row(P["S1"], lab, 3) for lab in ("Trips", "Gross Bookings")}
KPI[2017] = tuple(tuple(s3[x][j] for x in s3) for j in (0, 1))
for k, y in (("K19", 2018), ("K20", 2019), ("K20", 2020), ("K21", 2021), ("K22", 2022), ("K23", 2023), ("K24", 2024), ("Q425", 2025)):
    got = []
    for lab in ("Trips", "Gross Bookings"):
        x = [z for z in lines(P[k]) if re.sub(r"(\s*\(\d\))+$", "", z.split("|")[0].strip()) == lab and "%" in z]
        x = x[1] if k == "Q425" else x[0]                # the release's second table is the year's
        CHECK[P[k]].append(x)
        got.append([v for v in values(x)])
    last = 2000 + int(k[1:]) if k != "Q425" else 2025
    j = 1 if len(got[0]) == 2 or last != y else 2       # three-year tables: the last pair is the filing's own year
    if k in ("K19", "K20") and y != last:
        j = 1
    KPI[y] = tuple(tuple(g[c] for g in got) for c in (j - 1, j))
for a, b in zip(sorted(KPI), sorted(KPI)[1:]):
    assert KPI[a][1] == KPI[b][0], (a, KPI[a], KPI[b])
assert KPI[2025] == ((11273.0, 162773.0), (13567.0, 193454.0)) and KPI[2018][1] == (5220.0, 49799.0)
yr = [str(y) for y in sorted(PAIR)]
gmar, omar = (lambda x: 1 - x[1] / x[0]), (lambda x: x[2] / x[0])
SRC = "UB1 (2015-2017), UB4 (2018), UB6 (2019), UB8 (2020), UB10 (2021), UB12 (2022), UB14 (2023-2024), UB17 (2025)"
SRC2 = "UB1 (2017), UB4 (2018), UB6 (2019-2020), UB8 (2021), UB10 (2022), UB12 (2023), UB14 (2024), UB17 (2025)"
assert [SID[k] for k in ("S1", "K19", "K20", "K21", "K22", "K23", "K24", "Q425")] == ["UB1", "UB4", "UB6", "UB8", "UB10", "UB12", "UB14", "UB17"]
rule_t = {
    "trips": rt({str(y): pct(KPI[y][0][0], KPI[y][1][0]) for y in sorted(KPI)}, 1, "%", SRC2),
    "bookings": rt({str(y): pct(KPI[y][0][1], KPI[y][1][1]) for y in sorted(KPI)}, 1, "%", SRC2),
    "revenue": rt({y: pct(PAIR[int(y)][0][0], PAIR[int(y)][1][0]) for y in yr}, 1, "%", SRC),
    "gross_margin": rt({y: round((gmar(PAIR[int(y)][1]) - gmar(PAIR[int(y)][0])) * 10000, 1) for y in yr}, 10, "bp", SRC),
    "op_margin": rt({y: round((omar(PAIR[int(y)][1]) - omar(PAIR[int(y)][0])) * 10000, 1) for y in yr}, 10, "bp", SRC)}

listing = {"first_trading_day": "2019-05-10", "exchange": "NYSE", "symbol": "UBER", "source": SID["K19"], "published": D["K19"],
           "quote": quote(P["K19"], "Our common stock has been listed on the New York Stock Exchange (“NYSE”) under the symbol “UBER” since May 10, 2019.")}
adds_nothing = [
    "S-1/A of 2019-04-26 and the 8-A12B (superseded by the prospectus); the prospectus's pro forma 2018 earnings per share of $1.26 (pro forma figures are never used)",
    "the quarterly releases and 10-Qs of Q1 2019 to Q3 2025: quarters only, before the first usable year (Q3 2025's trips are the first print's comparison)",
    "8-K of 2026-01-12 (non-GAAP operating income, net income and EPS by quarter, 2024 to Q3 2025: no GAAP figure changes, no guide)",
    "8-Ks on directors, officers and votes (2026-05-08, 2026-05-11; Item 5.02 of the releases of 2026-02-04 and 2026-11-04)",
    "8-K of 2026-08-07 (term loan and revolving credit agreements for the Delivery Hero offer, which the note of 2026-07-16 already says is funded with new debt)",
    "every other 8-K of 2019-2025: before the first buildable date, and none prints a full year"]
sheet = {
    "_doc": "Dated fact sheet for UBER (Uber Technologies, Inc.), generated by retro/generators/uber/gen_uber.py from the filings; every value carries its source and "
            "publication date. Rules and calls: retro/README.md, \"UBER\". Never edit by hand; a later batch appends with its own generator.",
    "ticker": "UBER", "company": "Uber Technologies, Inc.", "price_basis": "Yahoo's close as traded (no split or distribution of shares recorded)",
    "series_start": "2019-05-10", "listing": listing, "sources": SOURCES, "q4_years": q4_years, "distorted": {"2023": T23, "2024": T24}, "history_vintages": vint, "restatements": [],
    "prints": prints, "guide_words": [], "guides": [], "dividends": [], "no_dividend": no_dividend, "buyback_programs": buyback_programs, "events": [], "splits": [],
    "distributions": [], "company_names": [], "theme_reads": theme_reads, "notes": notes, "adds_nothing": adds_nothing, "rule_t": rule_t}
out = A.out or os.path.join(REPO, "retro", "facts", "UBER.json")
with open(out, "w", encoding="utf-8") as fh:
    json.dump(sheet, fh, ensure_ascii=False, indent=1)
    fh.write("\n")
ck = A.checklist or os.path.join(SP, "checklist_uber.json")
with open(ck, "w", encoding="utf-8") as fh:
    json.dump({p: sorted(set(v)) for p, v in CHECK.items()}, fh, ensure_ascii=False, indent=1)
print(f"{out}: {len(SOURCES)} sources, {len(vint)} vintages, {len(prints)} prints; {ck}: {sum(len(set(v)) for v in CHECK.values())} strings")
