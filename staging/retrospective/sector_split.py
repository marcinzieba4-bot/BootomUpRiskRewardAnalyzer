#!/usr/bin/env python3
"""
HINDSIGHT: stock selection by sector. The bull label (composite >= 2.375) for the growth sectors (TECH; G2 adds HEALTH),
the CHEAP label (classification.price_state) for the rest, on the 182 US-dollar series, ungated, under LiquidityBulls'
two filters and under the trend filter alone. Pre-declared in SECTOR_SPLIT.md (sections 1-5) before the first run.
Everything printed is a label or a hypothesis: nothing here may enter a model, a fact sheet, a builder or a method rule
(retro/README.md, "The one rule").

    RETRO_FORM=first7 python3 staging/retrospective/sector_split.py compute OUT.json   # primary (first-Friday formation)
    python3 staging/retrospective/sector_split.py compute OUT_ASRUN.json               # the as-run sensitivity
    python3 staging/retrospective/sector_split.py report OUT.json [verdicts books sleeves variants mix now]
"""
import contextlib
import io
import json
import os
import statistics
import sys

os.environ["RETRO_UNIVERSE"] = "wide182"
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import liquidity_bulls_wide as LW  # noqa: E402  (stats, daily_cash_aware; the engine loads only in compute)

LABEL_CUT = 2.375
G1 = ("TECH",)
G2 = ("TECH", "HEALTH")
ERAS = (("2008-2026", None, None), ("2008-2016", None, "2016"), ("2017-2026", "2017", None))
GATES = ("ungated", "both", "trend")


def compute(out_path):
    with contextlib.redirect_stdout(io.StringIO()):
        import net_liquidity_gate as G
    RS, NLS, DG, B, X, RG = G.RS, G.NLS, G.DG, G.B, G.B.X, G.DG.RG
    MONTHS, NDAYS = G.MONTHS, G.NDAYS
    ALL = tuple(sorted(B.TICKERS))
    MORE = tuple(sorted(X.MORE))
    OLD = tuple(t for t in ALL if t not in MORE)
    assert len(ALL) == 182 and len(MORE) == 114
    U = {"W182": ALL, "OLD68": OLD, "MORE114": MORE}
    SECTOR = RG.SECTOR_OF
    assert set(SECTOR) >= set(ALL) and sum(SECTOR[t] == "TECH" for t in ALL) == 24
    meas = NLS.MEAS
    ROW = {(r["ticker"], r["as_of"]): r for r in X.R}

    def names_of(m, u):
        return [t for t in DG.listed(m, u) if t in meas[m]]

    bull = lambda m, t: meas[m][t]["FUND"] >= LABEL_CUT
    row = lambda m, t: ROW[(t, meas[m][t]["as_of"])]

    def third(m, names, score, top):
        xs = sorted((s, t) for t in names for s in [score(m, t)] if s is not None)
        k = round(len(xs) / 3)
        return [t for _, t in (xs[-k:] if top else xs[:k])] if k >= 1 else []

    VALUE = {"CHEAP": lambda m, ns: [t for t in ns if row(m, t)["class"] == "CHEAP"],
             "PE": lambda m, ns: third(m, ns, lambda m, t: row(m, t)["pe_pctl"], False),
             "GAP": lambda m, ns: third(m, ns, lambda m, t: meas[m][t]["GAP"], True),
             "DY": lambda m, ns: third(m, ns, lambda m, t: RS.val(m, t, "dy"), True)}

    def eqw(s):
        return {t: 1 / len(s) for t in s} if s else {}

    def split_picks(u, g, v):
        out, share = {}, {}
        for m in MONTHS:
            ns = names_of(m, u)
            gr = [t for t in ns if SECTOR[t] in g and bull(m, t)]
            va = VALUE[v](m, [t for t in ns if SECTOR[t] not in g])
            s = sorted(set(gr) | set(va))
            out[m] = eqw(s) if len(s) >= 3 else NLS.bull_pick(meas[m], ns, "LABEL")
            share[m] = {"growth": len(gr), "value": len(va), "listed": len(ns)}
        return out, share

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

    def gates(r):
        return {"ungated": r, "both": G.gate(r, "trend"), "trend": G.gate(r, "trendonly")}

    books, mix = {}, {}

    def add(name, r):
        for k, x in gates(r).items():
            books[f"{name}|{k}"] = x

    for un, u in U.items():
        p, sh = split_picks(u, G1, "CHEAP")
        add(f"{un}|SPLIT", RS.daily(DG.cohorts(p, u, 3), "FIX10"))
        if un == "W182":
            mix["SPLIT"] = sh
        add(f"{un}|LB", RS.daily(G.bull_book(u), "FIX10"))
        add(f"{un}|EQUAL", RS.daily({m: RS.equal(m, u) for m in MONTHS}, "FIX10"))
        add(f"{un}|ALL CHEAP", LW.daily_cash_aware(RS, sleeve_W(
            {m: eqw(VALUE["CHEAP"](m, names_of(m, u))) for m in MONTHS}, u), NDAYS))
        # the sleeves and their benchmarks
        for gname, g in (("tech", G1),) + ((("tech+health", G2),) if un == "W182" else ()):
            add(f"{un}|{gname} bulls", LW.daily_cash_aware(RS, sleeve_W(
                {m: eqw([t for t in names_of(m, u) if SECTOR[t] in g and bull(m, t)]) for m in MONTHS}, u), NDAYS))
            add(f"{un}|{gname} equal", LW.daily_cash_aware(RS, sleeve_W(
                {m: eqw([t for t in names_of(m, u) if SECTOR[t] in g]) for m in MONTHS}, u), NDAYS))
            add(f"{un}|non-{gname} CHEAP", LW.daily_cash_aware(RS, sleeve_W(
                {m: eqw(VALUE["CHEAP"](m, [t for t in names_of(m, u) if SECTOR[t] not in g])) for m in MONTHS}, u), NDAYS))
            add(f"{un}|non-{gname} equal", LW.daily_cash_aware(RS, sleeve_W(
                {m: eqw([t for t in names_of(m, u) if SECTOR[t] not in g]) for m in MONTHS}, u), NDAYS))
        print("universe", un, flush=True)

    # explorations on W182: the value variants, G2, and each variant's value sleeve against its benchmark
    u = ALL
    for v in ("PE", "GAP", "DY"):
        p, sh = split_picks(u, G1, v)
        add(f"W182|SPLIT-{v}", RS.daily(DG.cohorts(p, u, 3), "FIX10"))
        mix[f"SPLIT-{v}"] = sh
        add(f"W182|non-tech {v}", LW.daily_cash_aware(RS, sleeve_W(
            {m: eqw(VALUE[v](m, [t for t in names_of(m, u) if SECTOR[t] not in G1])) for m in MONTHS}, u), NDAYS))
    p, sh = split_picks(u, G2, "CHEAP")
    add("W182|SPLIT-G2", RS.daily(DG.cohorts(p, u, 3), "FIX10"))
    mix["SPLIT-G2"] = sh
    print("variants", flush=True)

    # the split picks now (each series' latest model)
    latest = {}
    for r in X.R:
        if r["as_of"] > latest.get(r["ticker"], ""):
            latest[r["ticker"]] = r["as_of"]
    now = {}
    for t in ALL:
        me = NLS.load_metrics(t, latest[t])
        now[t] = {"as_of": latest[t], "fund": me["FUND"], "class": ROW[(t, latest[t])]["class"], "sector": SECTOR[t],
                  "pe_pctl": ROW[(t, latest[t])]["pe_pctl"]}

    out = {"days": G.DAYS, "months": MONTHS, "books": books, "mix": mix, "now": now,
           "frac_trend": G.FRAC["trend"], "frac_trendonly": G.FRAC["trendonly"],
           "form": os.environ.get("RETRO_FORM", "as run")}
    with open(out_path, "w") as fh:
        json.dump(out, fh)
    print("wrote", out_path)


def report(path, only=None):
    S = json.load(open(path))
    D, BK = S["days"], S["books"]
    want = lambda k: only is None or k in only
    st = lambda k, lo, hi: LW.stats(D, BK[k], lo, hi)
    print(f"HINDSIGHT. Formation: {S['form']}. Days {D[1]} to {D[-1]}; after costs.\n")
    cell = lambda k, lo, hi: (lambda s: f"{s['cagr'] * 100:+.1f}% / {s['mdd'] * 100:.1f}% / {s['calmar']:.2f}")(st(k, lo, hi))

    if want("verdicts"):
        r = lambda k, lo, hi: st(k, lo, hi)["cagr"]
        c = lambda k, lo, hi: st(k, lo, hi)["calmar"]
        eras = (("2008-2016", None, "2016"), ("2017-2026", "2017", None))
        t1 = [(e, r("W182|tech bulls|ungated", lo, hi), r("W182|tech equal|ungated", lo, hi)) for e, lo, hi in eras]
        t2 = [(e, r("W182|non-tech CHEAP|ungated", lo, hi), r("W182|non-tech equal|ungated", lo, hi)) for e, lo, hi in eras]
        t3a = [(e, r("W182|SPLIT|ungated", lo, hi), r("W182|EQUAL|ungated", lo, hi)) for e, lo, hi in eras]
        t3b = [(e, c("W182|SPLIT|both", lo, hi), c("W182|LB|both", lo, hi)) for e, lo, hi in eras]
        t4 = [(un, r(f"{un}|SPLIT|ungated", None, None), r(f"{un}|EQUAL|ungated", None, None)) for un in ("MORE114", "OLD68")]
        fmt = lambda xs, pct=True: "; ".join(f"{e} {a * 100:+.1f}% vs {b * 100:+.1f}%" if pct else f"{e} {a:.2f} vs {b:.2f}"
                                             for e, a, b in xs)
        ok = lambda xs: all(a > b for _, a, b in xs)
        print(f"T1 tech bulls vs tech equal (ungated): {'PASS' if ok(t1) else 'FAIL'} ({fmt(t1)})")
        print(f"T2 non-tech CHEAP vs non-tech equal (ungated): {'PASS' if ok(t2) else 'FAIL'} ({fmt(t2)})")
        t3 = ok(t3a) and all(a >= b for _, a, b in t3b)
        print(f"T3 SPLIT vs equal (ungated) and vs LiquidityBulls (both filters, return / max DD): {'PASS' if t3 else 'FAIL'} "
              f"({fmt(t3a)} | {fmt(t3b, False)})")
        print(f"T4 SPLIT vs equal, 2008-2026, ungated, MORE114 and OLD68: {'PASS' if ok(t4) else 'FAIL'} ({fmt(t4)})\n")

    def table(title, rows):
        print(f"### {title}\n\n| Book | Gate | 2008-2026 | 2008-2016 | 2017-2026 |\n|---|---|---|---|---|")
        for name in rows:
            for g in GATES:
                k = f"{name}|{g}"
                if k in BK:
                    print(f"| {name} | {g} | " + " | ".join(cell(k, lo, hi) for _, lo, hi in ERAS) + " |")
        print()

    if want("books"):
        for un in ("W182", "OLD68", "MORE114"):
            table(f"{un}: the books (return a year / worst drawdown / return ÷ max DD)",
                  [f"{un}|{b}" for b in ("SPLIT", "LB", "ALL CHEAP", "EQUAL")])
    if want("sleeves"):
        for un in ("W182", "OLD68", "MORE114"):
            rows = [f"{un}|{b}" for b in ("tech bulls", "tech equal", "non-tech CHEAP", "non-tech equal")]
            if un == "W182":
                rows += [f"{un}|{b}" for b in ("tech+health bulls", "tech+health equal", "non-tech+health CHEAP", "non-tech+health equal")]
            table(f"{un}: the sleeves and their benchmarks", rows)
    if want("variants"):
        table("W182: the value variants and G2 (post-hoc)",
              ["W182|SPLIT"] + [f"W182|SPLIT-{v}" for v in ("PE", "GAP", "DY", "G2")]
              + [f"W182|non-tech {v}" for v in ("PE", "GAP", "DY")])
    if want("mix"):
        mx = S["mix"]["SPLIT"]
        print("### SPLIT: names per sleeve by year (mean of months)\n\n| Year | Tech bulls | Non-tech CHEAP | Listed | Growth share of names |\n|---|---|---|---|---|")
        for y in sorted(set(m[:4] for m in mx)):
            g = [mx[m] for m in mx if m[:4] == y]
            a, b, n = (statistics.fmean(x[k] for x in g) for k in ("growth", "value", "listed"))
            print(f"| {y} | {a:.1f} | {b:.1f} | {n:.0f} | {a / (a + b) if a + b else 0:.0%} |")
        print()
    if want("now"):
        now = S["now"]
        gr = sorted((t for t in now if now[t]["sector"] in G1 and now[t]["fund"] >= LABEL_CUT), key=lambda t: -now[t]["fund"])
        va = sorted((t for t in now if now[t]["sector"] not in G1 and now[t]["class"] == "CHEAP"), key=lambda t: (now[t]["sector"], t))
        print(f"### The split picks on each series' latest model: {len(gr)} tech bulls, {len(va)} non-tech CHEAP\n")
        print("- Tech bulls: " + ", ".join(f"{t} {now[t]['fund']:.2f}" for t in gr))
        by = {}
        for t in va:
            by.setdefault(now[t]["sector"], []).append(t)
        for s in sorted(by, key=lambda s: -len(by[s])):
            print(f"- {s} CHEAP ({len(by[s])}): " + ", ".join(f"{t}{'+' if now[t]['fund'] >= LABEL_CUT else ''}" for t in by[s]))
        print("\n(+ = also rated bullish)")


if __name__ == "__main__":
    cmd = sys.argv[1] if len(sys.argv) > 1 else "report"
    if cmd == "compute":
        compute(sys.argv[2])
    else:
        report(sys.argv[2], set(sys.argv[3:]) or None)
