#!/usr/bin/env python3
"""
HINDSIGHT: tech and health bulls above their 50-day average, invested only while net liquidity is UP, with 10-15% stops.
Pre-declared in TECH_HEALTH_MA50.md (sections 1-5) before the first run. Everything printed is a label or a hypothesis:
nothing here may enter a model, a fact sheet, a builder or a method rule (retro/README.md, "The one rule").

    RETRO_FORM=first7 python3 staging/retrospective/tech_health_ma50.py compute OUT.json   # primary (first Friday)
    python3 staging/retrospective/tech_health_ma50.py compute OUT_ASRUN.json               # the as-run sensitivity
    python3 staging/retrospective/tech_health_ma50.py report OUT.json [verdicts books stops explore mix now]
"""
import bisect
import contextlib
import io
import json
import os
import statistics
import sys

os.environ["RETRO_UNIVERSE"] = "wide182"
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import liquidity_bulls_wide as LW  # noqa: E402  (stats; the engine loads only in compute)

LABEL_CUT = 2.375
GROWTH = ("TECH", "HEALTH")
STOPS = ("FIX10", "FIX12", "FIX15")
GATES = ("liq", "both", "trend", "ungated")
ERAS = (("2008-2026", None, None), ("2008-2016", None, "2016"), ("2017-2026", "2017", None))


def compute(out_path):
    with contextlib.redirect_stdout(io.StringIO()):
        import net_liquidity_gate as G
    RS, NLS, DG, B, X, RG = G.RS, G.NLS, G.DG, G.B, G.B.X, G.DG.RG
    CR = RS.CR
    CR.STOPS.append(("FIX12", 0.125, "fixed", False))
    CR.STOPS.append(("FIX10+MA50", 0.10, "fixed", True))
    MONTHS, NDAYS, DAYS = G.MONTHS, G.NDAYS, G.DAYS
    assert list(CR.DAYS) == list(DAYS)
    LEVEL, MA50, DAY_POS, ENTRY = CR.LEVEL, CR.MA50, CR.DAY_POS, B.ENTRY
    assert all(CR.ENTRY[m] == ENTRY[m] for m in MONTHS)
    ALL = tuple(sorted(B.TICKERS))
    MORE = tuple(sorted(X.MORE))
    OLD = tuple(t for t in ALL if t not in MORE)
    assert len(ALL) == 182 and len(MORE) == 114
    SECTOR = RG.SECTOR_OF
    assert set(SECTOR) >= set(ALL)
    TH = {un: tuple(t for t in u if SECTOR[t] in GROWTH) for un, u in (("W182", ALL), ("OLD68", OLD), ("MORE114", MORE))}
    assert (len(TH["W182"]), len(TH["OLD68"]), len(TH["MORE114"])) == (48, 19, 29), {k: len(v) for k, v in TH.items()}
    meas = NLS.MEAS
    START = {t: B.IDX[t][0][0] for t in ALL}

    def above(t, j):
        """The total-return level above its 50-day average at the close of engine day j (60 days of prices first)."""
        if j < 60 or START[t] > DAYS[j - 60]:
            return False
        L, M = LEVEL[t][j], MA50[t][j]
        return L is not None and M is not None and L > M

    dec = {m: DAY_POS[ENTRY[m]] - 1 for m in MONTHS}            # the close before the entry
    bull = lambda m, t: meas[m][t]["FUND"] >= LABEL_CUT

    def names_of(m, u):
        return [t for t in DG.listed(m, u) if t in meas[m]]

    def eqw(s):
        return {t: 1 / len(s) for t in s} if s else {}

    SETS = {
        "MAIN": lambda m, ns: [t for t in ns if bull(m, t) and above(t, dec[m])],
        "NO-MA": lambda m, ns: [t for t in ns if bull(m, t)],
        "EQ-MA": lambda m, ns: [t for t in ns if above(t, dec[m])],
        "EQ": lambda m, ns: list(ns),
    }

    def sleeve_W(sets, u):
        """The mean of the last three monthly sets on the names listed in m (an empty month adds nothing)."""
        W = {}
        for i, m in enumerate(MONTHS):
            listed = set(DG.listed(m, u))
            w = {}
            for p in (sets[MONTHS[j]] for j in range(max(0, i - 2), i + 1)):
                for t, x in p.items():
                    if t in listed:
                        w[t] = w.get(t, 0) + x
            tot = sum(w.values())
            W[m] = {t: x / tot for t, x in w.items()} if tot else {}
        return W

    entries = [ENTRY[m] for m in MONTHS]

    def cash_aware(W, stop):
        """RS.daily on weights that may be empty: those months' days earn nothing before the gate (cash after it)."""
        some = next(w for w in W.values() if w)
        r = RS.daily({m: (w if w else some) for m, w in W.items()}, stop)
        for j in range(1, NDAYS):
            i = bisect.bisect_right(entries, DAYS[j - 1]) - 1
            if i >= 0 and not W[MONTHS[i]]:
                r[j] = 0.0
        return r

    def gates(r):
        return {"liq": G.gate(r, "daily"), "both": G.gate(r, "trend"), "trend": G.gate(r, "trendonly"), "ungated": r}

    books, mix = {}, {}

    def add(name, r):
        for k, x in gates(r).items():
            books[f"{name}|{k}"] = x

    for un, u in TH.items():
        for sname, f in SETS.items():
            sets = {m: eqw(f(m, names_of(m, u))) for m in MONTHS}
            if un == "W182":
                mix[sname] = {m: len(s) for m, s in sets.items()}
            W = sleeve_W(sets, u)
            for stop in STOPS:
                add(f"{un}|{sname}|{stop}", cash_aware(W, stop))
            if un == "W182" and sname == "MAIN":
                for stop in ("FIX10+MA50", "TRAIL10", "TRAIL15", "NONE"):
                    add(f"{un}|{sname}|{stop}", cash_aware(W, stop))
        print("universe", un, flush=True)

    for un, u in (("OLD68", OLD), ("W182", ALL)):               # LiquidityBulls v1 (bull label, all sectors)
        add(f"{un}|LB|FIX10", RS.daily(G.bull_book(u), "FIX10"))
    for sec in GROWTH:                                          # tech alone, health alone
        u = tuple(t for t in ALL if SECTOR[t] == sec)
        sets = {m: eqw(SETS["MAIN"](m, names_of(m, u))) for m in MONTHS}
        add(f"W182|MAIN {sec}|FIX10", cash_aware(sleeve_W(sets, u), "FIX10"))
        sets = {m: eqw(names_of(m, u)) for m in MONTHS}
        add(f"W182|EQ {sec}|FIX10", cash_aware(sleeve_W(sets, u), "FIX10"))
    print("explorations", flush=True)

    # the picks now: each series' latest model, and the 50-day test at the last close
    latest = {}
    for r in X.R:
        if r["ticker"] in TH["W182"] and r["as_of"] > latest.get(r["ticker"], ""):
            latest[r["ticker"]] = r["as_of"]
    j = NDAYS - 1
    now = {t: {"as_of": latest[t], "fund": NLS.load_metrics(t, latest[t])["FUND"], "sector": SECTOR[t],
               "above": above(t, j), "dist": (LEVEL[t][j] / MA50[t][j] - 1) if MA50[t][j] else None}
           for t in TH["W182"]}

    out = {"days": DAYS, "months": MONTHS, "books": books, "mix": mix, "now": now, "now_day": DAYS[j],
           "frac_liq": G.FRAC["daily"], "frac_trend": G.FRAC["trend"], "form": os.environ.get("RETRO_FORM", "as run")}
    with open(out_path, "w") as fh:
        json.dump(out, fh)
    print("wrote", out_path)


def report(path, only=None):
    S = json.load(open(path))
    D, BK = S["days"], S["books"]
    want = lambda k: only is None or k in only
    st = lambda k, lo=None, hi=None: LW.stats(D, BK[k], lo, hi)
    cell = lambda k, lo, hi: (lambda s: f"{s['cagr'] * 100:+.1f}% / {s['mdd'] * 100:.1f}% / {s['calmar']:.2f}")(st(k, lo, hi))
    eras = (("2008-16", None, "2016"), ("2017-26", "2017", None))
    print(f"HINDSIGHT. Formation: {S['form']}. Days {D[1]} to {D[-1]}; after costs. Liquidity UP "
          f"{statistics.fmean(S['frac_liq'][1:]):.0%} of days.\n")

    if want("verdicts"):
        lb = "OLD68|LB|FIX10|both"
        for stop in STOPS:
            m = lambda un, s: f"{un}|{s}|{stop}|liq"
            c = lambda k, lo, hi: st(k, lo, hi)["calmar"]
            r = lambda k, lo, hi: st(k, lo, hi)["cagr"]
            h1 = [(e, c(m("W182", "MAIN"), lo, hi), c(m("W182", "NO-MA"), lo, hi)) for e, lo, hi in eras]
            h2 = [(e, r(m("W182", "MAIN"), lo, hi), r(m("W182", "EQ-MA"), lo, hi)) for e, lo, hi in eras]
            h3 = [(e, c(m("W182", "MAIN"), lo, hi), c(lb, lo, hi)) for e, lo, hi in eras]
            h4 = [("2008-26", r(m("MORE114", "MAIN"), None, None), r(m("MORE114", "EQ"), None, None))]
            ok = lambda xs, ge=False: all((a >= b) if ge else (a > b) for _, a, b in xs)
            fr = lambda xs: "; ".join(f"{e} {a * 100:+.1f}% vs {b * 100:+.1f}%" for e, a, b in xs)
            fc = lambda xs: "; ".join(f"{e} {a:.2f} vs {b:.2f}" for e, a, b in xs)
            print(f"**{stop}**{' (primary)' if stop == 'FIX10' else ''}")
            print(f"- H1 50-day filter (return / max DD, MAIN vs NO-MA): {'PASS' if ok(h1, True) else 'FAIL'} ({fc(h1)})")
            print(f"- H2 label on top (return, MAIN vs EQ-MA): {'PASS' if ok(h2) else 'FAIL'} ({fr(h2)})")
            print(f"- H3 vs LiquidityBulls v1 (return / max DD): {'PASS' if ok(h3, True) else 'FAIL'} ({fc(h3)})")
            print(f"- H4 MORE114 (return, MAIN vs EQ): {'PASS' if ok(h4) else 'FAIL'} ({fr(h4)})\n")

    def table(title, keys):
        print(f"### {title}\n\n| Book | Gate | 2008-2026 | 2008-2016 | 2017-2026 |\n|---|---|---|---|---|")
        for name in keys:
            for g in GATES:
                k = f"{name}|{g}"
                if k in BK:
                    print(f"| {name} | {g} | " + " | ".join(cell(k, lo, hi) for _, lo, hi in ERAS) + " |")
        print()

    if want("books"):
        for un in ("W182", "OLD68", "MORE114"):
            table(f"{un} tech and health, FIX10 (return a year / worst drawdown / return ÷ max DD)",
                  [f"{un}|{s}|FIX10" for s in ("MAIN", "NO-MA", "EQ-MA", "EQ")] + ([f"{un}|LB|FIX10"] if un != "MORE114" else []))
    if want("stops"):
        print("### W182 MAIN by stop, liquidity gate\n\n| Stop | 2008-2026 | 2008-2016 | 2017-2026 |\n|---|---|---|---|")
        for stop in STOPS + ("FIX10+MA50", "TRAIL10", "TRAIL15", "NONE"):
            print(f"| {stop} | " + " | ".join(cell(f"W182|MAIN|{stop}|liq", lo, hi) for _, lo, hi in ERAS) + " |")
        print()
    if want("explore"):
        table("W182 tech alone and health alone, FIX10",
              [f"W182|{b} {s}|FIX10" for s in GROWTH for b in ("MAIN", "EQ")])
        print("### Calendar years, liquidity gate, FIX10: MAIN / NO-MA / LiquidityBulls v1 (both filters, OLD68)\n")
        print("| Year | MAIN | NO-MA | EQ | LiquidityBulls v1 | Liquidity UP |\n|---|---|---|---|---|---|")
        for y in range(2008, 2027):
            ys = str(y)
            f = lambda k: f"{st(k, ys, ys)['cagr'] * 100:+.1f}%"
            js = [j for j in range(1, len(D)) if D[j][:4] == ys]
            up = statistics.fmean(S["frac_liq"][j] for j in js)
            print(f"| {y} | {f('W182|MAIN|FIX10|liq')} | {f('W182|NO-MA|FIX10|liq')} | {f('W182|EQ|FIX10|liq')} | "
                  f"{f('OLD68|LB|FIX10|both')} | {up:.0%} |")
        print()
    if want("mix"):
        mx = S["mix"]
        print("### Names per monthly set (mean by year), W182 tech and health\n\n| Year | MAIN | NO-MA | EQ-MA | EQ | MAIN months with none |\n|---|---|---|---|---|---|")
        for y in sorted(set(m[:4] for m in mx["MAIN"])):
            ms = [m for m in mx["MAIN"] if m[:4] == y]
            print(f"| {y} | " + " | ".join(f"{statistics.fmean(mx[s][m] for m in ms):.1f}" for s in ("MAIN", "NO-MA", "EQ-MA", "EQ"))
                  + f" | {sum(mx['MAIN'][m] == 0 for m in ms)} |")
        print()
    if want("now"):
        now = S["now"]
        bulls = sorted((t for t in now if now[t]["fund"] >= LABEL_CUT), key=lambda t: -now[t]["fund"])
        print(f"### The picks now (latest models; 50-day test at the close of {S['now_day']})\n")
        for t in bulls:
            n = now[t]
            print(f"- {t} ({n['sector']}, model {n['as_of']}, composite {n['fund']:.2f}): "
                  f"{'ABOVE' if n['above'] else 'below'} its 50-day average"
                  + (f" ({n['dist'] * 100:+.1f}%)" if n["dist"] is not None else ""))


if __name__ == "__main__":
    cmd = sys.argv[1] if len(sys.argv) > 1 else "report"
    if cmd == "compute":
        compute(sys.argv[2])
    else:
        report(sys.argv[2], set(sys.argv[3:]) or None)
