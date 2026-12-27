#!/usr/bin/env python3
"""
HINDSIGHT: nine rules for choosing 10 names within the bull set on all 182 US-dollar series, under LiquidityBulls'
machinery (three monthly sets, 10% stop, both filters). Pre-declared in BULL_SELECTION_182.md (sections 1-5) before the
first run. Everything printed is a label or a hypothesis: nothing here may enter a model, a fact sheet, a builder or a
method rule (retro/README.md, "The one rule").

    RETRO_FORM=first7 python3 staging/retrospective/bull_selection_182.py compute OUT.json   # primary (first Friday)
    python3 staging/retrospective/bull_selection_182.py compute OUT_ASRUN.json               # the as-run sensitivity
    python3 staging/retrospective/bull_selection_182.py report OUT.json [test sizes gates risk years now]
"""
import contextlib
import io
import json
import math
import os
import statistics
import sys

os.environ["RETRO_UNIVERSE"] = "wide182"
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import liquidity_bulls_wide as LW  # noqa: E402  (stats; the engine loads only in compute)

LABEL_CUT = 2.375
RULES = ("MOM", "MOM12", "HIGH", "FUND", "LOWVOL", "EPSG", "CHEAP", "GAP", "QM")
# reading, higher is better (sign applied)
SIG = {"MOM": ("mom_12_1", +1), "MOM12": ("chg_12m", +1), "HIGH": ("dd_52w", +1), "LOWVOL": ("vol", -1),
       "EPSG": ("eps_q_g", +1), "CHEAP": ("pe_pctl", -1)}
E1, E2 = (None, "2018"), ("2019", None)


def compute(out_path):
    with contextlib.redirect_stdout(io.StringIO()):
        import net_liquidity_gate as G
        import pattern_search_24 as PS
    RS, NLS, DG, B, X = G.RS, G.NLS, G.DG, G.B, G.B.X
    MONTHS = G.MONTHS
    ALL = tuple(sorted(B.TICKERS))
    assert len(ALL) == 182
    U = {"W182": ALL, "W182-A": ALL[0::2], "W182-B": ALL[1::2]}
    meas = NLS.MEAS

    def reading(rule, m, t, feats=None):
        if rule == "FUND":
            return meas[m][t]["FUND"] + meas[m][t]["ADJ"] / 1000
        if rule == "GAP":
            return meas[m][t]["GAP"]
        sig, sign = SIG[rule]
        v = (feats or {}).get(sig) if feats is not None else RS.val(m, t, sig)
        return None if v is None else sign * v

    def pct_rank(xs):
        """{ticker: percentile rank in [0, 1]} for the readings present (ties averaged)."""
        have = sorted((v, t) for t, v in xs.items() if v is not None)
        out, i = {}, 0
        while i < len(have):
            j = i
            while j + 1 < len(have) and have[j + 1][0] == have[i][0]:
                j += 1
            for k in range(i, j + 1):
                out[have[k][1]] = ((i + j) / 2) / max(1, len(have) - 1)
            i = j + 1
        return out

    def choose(bulls, score, fund, n):
        """The top n bulls by score (None ranks last; ties by composite, then ticker)."""
        ranked = sorted(bulls, key=lambda t: (score[t] is None, -(score[t] or 0), -fund[t], t))
        return ranked[:n]

    def pick(rule, m, u, n):
        ns = [t for t in DG.listed(m, u) if t in meas[m]]
        bulls = [t for t in ns if meas[m][t]["FUND"] >= LABEL_CUT]
        if len(bulls) < 3:
            return NLS.bull_pick(meas[m], ns, "LABEL")
        if len(bulls) <= n:
            return {t: 1 / len(bulls) for t in bulls}
        fund = {t: meas[m][t]["FUND"] for t in bulls}
        if rule == "QM":
            a = pct_rank({t: reading("FUND", m, t) for t in bulls})
            b = pct_rank({t: reading("MOM", m, t) for t in bulls})
            score = {t: (a[t] + b[t]) / 2 if t in a and t in b else None for t in bulls}
        else:
            score = {t: reading(rule, m, t) for t in bulls}
        s = choose(bulls, score, fund, n)
        return {t: 1 / len(s) for t in s}

    books = {}

    def add(name, W, gates=("ungated", "both")):
        r = RS.daily(W, "FIX10")
        for g in gates:
            books[f"{name}|{g}"] = {"ungated": r, "both": G.gate(r, "trend"), "liq": G.gate(r, "daily"),
                                    "trend": G.gate(r, "trendonly")}[g]

    for un, u in U.items():
        add(f"{un}|ALL BULLS", G.bull_book(u), ("ungated", "both", "liq", "trend") if un == "W182" else ("ungated", "both"))
        n = 10 if un == "W182" else 5
        for rule in RULES:
            W = DG.cohorts({m: pick(rule, m, u, n) for m in MONTHS}, u, 3)
            add(f"{un}|{rule}", W, ("ungated", "both", "liq", "trend") if un == "W182" else ("ungated", "both"))
        print("universe", un, flush=True)
    add("W182|EQUAL", {m: RS.equal(m, ALL) for m in MONTHS})
    for n in (5, 15, 20):
        for rule in RULES:
            add(f"W182|{rule}{n}", DG.cohorts({m: pick(rule, m, ALL, n) for m in MONTHS}, ALL, 3))
    print("sizes", flush=True)

    # names per month: bulls, and how often the top-10 bind
    nb = {m: sum(meas[m][t]["FUND"] >= LABEL_CUT for t in DG.listed(m, ALL) if t in meas[m]) for m in MONTHS}

    # the picks now: each series' latest model, readings from pattern_search_24.features on that date
    latest = {}
    for r in X.R:
        if r["as_of"] > latest.get(r["ticker"], ""):
            latest[r["ticker"]] = r["as_of"]
    now = {}
    for t in ALL:
        me = NLS.load_metrics(t, latest[t])
        if me["FUND"] < LABEL_CUT:
            continue
        try:
            f = PS.features(t, {"as_of": latest[t]})
        except Exception:                                       # a reading that cannot be built ranks last
            f = {}
        now[t] = {"as_of": latest[t], "FUND": me["FUND"], "ADJ": me["ADJ"], "GAP": me["GAP"],
                  **{k: f.get(k) for k in ("mom_12_1", "chg_12m", "dd_52w", "vol", "eps_q_g", "pe_pctl")}}

    out = {"days": G.DAYS, "months": MONTHS, "books": books, "nbulls": nb, "now": now,
           "frac_trend": G.FRAC["trend"], "form": os.environ.get("RETRO_FORM", "as run")}
    with open(out_path, "w") as fh:
        json.dump(out, fh)
    print("wrote", out_path)


def risk(days, r, lo="2019"):
    js = [j for j in range(1, len(days)) if days[j][:4] >= lo]
    xs = [r[j] for j in js]
    v, pk, mdd, pkd, trd, start = 1.0, 1.0, 0.0, None, None, days[js[0]]
    months, years = {}, {}
    for j, x in zip(js, xs):
        v *= 1 + x
        if v > pk:
            pk, start = v, days[j]
        if v / pk - 1 < mdd:
            mdd, pkd, trd = v / pk - 1, start, days[j]
        months[days[j][:7]] = months.get(days[j][:7], 1.0) * (1 + x)
        years[days[j][:4]] = years.get(days[j][:4], 1.0) * (1 + x)
    cagr = v ** (252 / len(xs)) - 1
    vol = statistics.pstdev(xs) * math.sqrt(252)
    mr = [g - 1 for g in months.values()]
    return {"cagr": cagr, "total": v - 1, "vol": vol, "sharpe": statistics.fmean(xs) * 252 / vol, "mdd": mdd,
            "pkd": pkd, "trd": trd, "calmar": cagr / -mdd, "worst_m": min(mr), "pos_m": sum(x > 0 for x in mr) / len(mr),
            "years": {y: g - 1 for y, g in years.items()}}


def report(path, only=None):
    S = json.load(open(path))
    D, BK = S["days"], S["books"]
    want = lambda k: only is None or k in only
    st = lambda k, lo, hi: LW.stats(D, BK[k], lo, hi)
    r = lambda k, e: st(k, *e)["cagr"]
    c = lambda k, e: st(k, *e)["calmar"]
    print(f"HINDSIGHT. Formation: {S['form']}. Days {D[1]} to {D[-1]}; after costs.\n")
    robust = []
    if want("test"):
        base = "W182|ALL BULLS"
        print("### The test (top 10 on W182, top 5 in each half; 10% stop)\n")
        print("| Rule | R1 ungated 2008-18 | R2 ungated 2019-26 | R3 both filters 2019-26: return / max DD (return) | "
              "R4 both filters 2019-26: A, B | Robust |\n|---|---|---|---|---|---|")
        b1, b2 = r(f"{base}|ungated", E1), r(f"{base}|ungated", E2)
        b3, b3r = c(f"{base}|both", E2), r(f"{base}|both", E2)
        bA, bB = r("W182-A|ALL BULLS|both", E2), r("W182-B|ALL BULLS|both", E2)
        print(f"| ALL BULLS (baseline) | {b1 * 100:+.1f}% | {b2 * 100:+.1f}% | {b3:.2f} ({b3r * 100:+.1f}%) | "
              f"{bA * 100:+.1f}%, {bB * 100:+.1f}% | |")
        for rule in RULES:
            x1, x2 = r(f"W182|{rule}|ungated", E1), r(f"W182|{rule}|ungated", E2)
            x3, x3r = c(f"W182|{rule}|both", E2), r(f"W182|{rule}|both", E2)
            xA, xB = r(f"W182-A|{rule}|both", E2), r(f"W182-B|{rule}|both", E2)
            ok = [x1 > b1, x2 > b2, x3 >= b3 and x3r >= b3r, xA > bA and xB > bB]
            mk = lambda p: "✓" if p else "✗"
            if all(ok):
                robust.append((x3, rule))
            print(f"| {rule} | {x1 * 100:+.1f}% {mk(ok[0])} | {x2 * 100:+.1f}% {mk(ok[1])} | {x3:.2f} ({x3r * 100:+.1f}%) {mk(ok[2])} | "
                  f"{xA * 100:+.1f}%, {xB * 100:+.1f}% {mk(ok[3])} | {'**YES**' if all(ok) else 'no'} |")
        best = max(RULES, key=lambda q: c(f"W182|{q}|both", E2))
        chosen = max(robust)[1] if robust else None
        print(f"\nRobust rules: {', '.join(q for _, q in sorted(robust, reverse=True)) or 'none'}. "
              f"Proposed: {chosen or 'none (the v1 rules on 182 stay)'}. Best 2019-26 under both filters: {best}.\n")
    if want("sizes"):
        print("### Size (W182, both filters, 2019-26, return / max DD; ungated 2008-18 return in brackets)\n")
        print("| Rule | 5 | 10 | 15 | 20 |\n|---|---|---|---|---|")
        for rule in RULES:
            cells = []
            for n in (5, 10, 15, 20):
                k = f"W182|{rule}" + ("" if n == 10 else str(n))
                cells.append(f"{c(k + '|both', E2):.2f} ({r(k + '|ungated', E1) * 100:+.1f}%)")
            print(f"| {rule} | " + " | ".join(cells) + " |")
        print(f"| ALL BULLS | {c('W182|ALL BULLS|both', E2):.2f} ({r('W182|ALL BULLS|ungated', E1) * 100:+.1f}%) | | | |\n")
    if want("gates"):
        print("### W182 top 10 by gate, 2019-26 (return a year / worst drawdown / return ÷ max DD)\n")
        print("| Rule | both | liquidity alone | trend alone | ungated |\n|---|---|---|---|---|")
        for rule in ("ALL BULLS",) + RULES:
            print(f"| {rule} | " + " | ".join((lambda s: f"{s['cagr'] * 100:+.1f}% / {s['mdd'] * 100:.1f}% / {s['calmar']:.2f}")(
                st(f"W182|{rule}|{g}", *E2)) for g in ("both", "liq", "trend", "ungated")) + " |")
        print()
    if want("risk"):
        print("### Risk from 2019-01-02, both filters\n")
        print("| Book | Return a year | Total | Volatility | Sharpe | Worst drawdown (peak → trough) | Return ÷ max DD | Worst month | Months up |\n|---|---|---|---|---|---|---|---|---|")
        for rule in ("ALL BULLS",) + RULES:
            s = risk(D, BK[f"W182|{rule}|both"])
            print(f"| {rule} | {s['cagr'] * 100:+.1f}% | {s['total'] * 100:+.0f}% | {s['vol'] * 100:.1f}% | {s['sharpe']:.2f} | "
                  f"{s['mdd'] * 100:.1f}% ({s['pkd']} → {s['trd']}) | {s['calmar']:.2f} | {s['worst_m'] * 100:+.1f}% | {s['pos_m']:.0%} |")
        print()
    if want("years"):
        print("### Calendar years, both filters\n\n| Year | ALL BULLS | " + " | ".join(RULES) + " |\n|---|" + "---|" * (len(RULES) + 1))
        R = {q: risk(D, BK[f"W182|{q}|both"], "2008")["years"] for q in ("ALL BULLS",) + RULES}
        for y in range(2008, 2027):
            print(f"| {y} | " + " | ".join(f"{R[q][str(y)] * 100:+.1f}%" for q in ("ALL BULLS",) + RULES) + " |")
        nb = S["nbulls"]
        print(f"\nBulls per month on W182: mean {statistics.fmean(nb.values()):.0f}, fewest {min(nb.values())}, "
              f"2019-26 mean {statistics.fmean(v for m, v in nb.items() if m >= '2019'):.0f}.\n")
    if want("now"):
        now = S["now"]
        print(f"### The top 10 now by each rule ({len(now)} bulls on the latest models)\n")
        keyf = {"MOM": lambda t: now[t]["mom_12_1"], "MOM12": lambda t: now[t]["chg_12m"], "HIGH": lambda t: now[t]["dd_52w"],
                "FUND": lambda t: now[t]["FUND"] + now[t]["ADJ"] / 1000, "LOWVOL": lambda t: None if now[t]["vol"] is None else -now[t]["vol"],
                "EPSG": lambda t: now[t]["eps_q_g"], "CHEAP": lambda t: None if now[t]["pe_pctl"] is None else -now[t]["pe_pctl"],
                "GAP": lambda t: now[t]["GAP"]}
        for rule in RULES:
            if rule == "QM":
                def pr(f):
                    xs = sorted((f(t), t) for t in now if f(t) is not None)
                    return {t: i / max(1, len(xs) - 1) for i, (_, t) in enumerate(xs)}
                a, b = pr(keyf["FUND"]), pr(keyf["MOM"])
                sc = lambda t: (a[t] + b[t]) / 2 if t in a and t in b else None
            else:
                sc = keyf[rule]
            top = sorted(now, key=lambda t: (sc(t) is None, -(sc(t) or 0), -now[t]["FUND"], t))[:10]
            extra = {"MOM": "mom_12_1", "MOM12": "chg_12m", "HIGH": "dd_52w"}.get(rule)
            print(f"- {rule}: " + ", ".join(t + (f" {now[t][extra] * 100:+.0f}%" if extra and now[t][extra] is not None else "") for t in top))


if __name__ == "__main__":
    cmd = sys.argv[1] if len(sys.argv) > 1 else "report"
    if cmd == "compute":
        compute(sys.argv[2])
    else:
        report(sys.argv[2], set(sys.argv[3:]) or None)
