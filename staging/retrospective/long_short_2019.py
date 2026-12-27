#!/usr/bin/env python3
"""
HINDSIGHT: tech long (bull label), tech short (bear label) and sector-neutral long/short in the other sectors, gated by
the BAND25 liquidity regime and judged on 2019-2026. Pre-declared in LONG_SHORT_2019.md (sections 1-5) before the first
run. Everything printed is a label or a hypothesis: nothing here may enter a model, a fact sheet, a builder or a method
rule (retro/README.md, "The one rule").

    RETRO_FORM=first7 python3 staging/retrospective/long_short_2019.py compute OUT.json   # primary (first Friday)
    python3 staging/retrospective/long_short_2019.py compute OUT_ASRUN.json               # the as-run sensitivity
    python3 staging/retrospective/long_short_2019.py report OUT.json [verdicts books stops variants years regimes now]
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
import liquidity_bulls_wide as LW  # noqa: E402  (stats; the engine loads only in compute)

BULL_CUT, BEAR_CUT = 2.375, 1.625
BORROW = 0.005
STOPS = {"S10": 0.10, "S15": 0.15, "NONE": None}
WINDOWS = (("2019-2026", "2019", None), ("2019-2022", "2019", "2022"), ("2023-2026", "2023", None), ("2008-2018 (ref)", None, "2018"))


def compute(out_path):
    with contextlib.redirect_stdout(io.StringIO()):
        import net_liquidity_gate as G
    RS, NLS, DG, B, X, RG = G.RS, G.NLS, G.DG, G.B, G.B.X, G.DG.RG
    CR = RS.CR
    MONTHS, NDAYS, DAYS, COST = G.MONTHS, G.NDAYS, G.DAYS, G.COST
    assert list(CR.DAYS) == list(DAYS)
    LEVEL, DAY_POS, ENTRY = CR.LEVEL, CR.DAY_POS, B.ENTRY
    assert all(CR.ENTRY[m] == ENTRY[m] for m in MONTHS)
    ALL = tuple(sorted(B.TICKERS))
    MORE = tuple(sorted(X.MORE))
    OLD = tuple(t for t in ALL if t not in MORE)
    SECTOR = RG.SECTOR_OF
    assert len(ALL) == 182 and set(SECTOR) >= set(ALL)
    TECH = tuple(t for t in ALL if SECTOR[t] == "TECH")
    OTHER_SECTORS = sorted(set(SECTOR[t] for t in ALL) - {"TECH"})
    assert len(TECH) == 24 and len(OTHER_SECTORS) == 9
    meas = NLS.MEAS
    ROW = {(r["ticker"], r["as_of"]): r for r in X.R}

    def names_of(m, u):
        return [t for t in DG.listed(m, u) if t in meas[m]]

    key = lambda m: (lambda t: (meas[m][t]["FUND"], meas[m][t]["ADJ"]))

    def bottom(m, ns, k=None):
        k = k or max(1, round(len(ns) / 3))
        return sorted(ns, key=lambda t: (key(m)(t), t))[:k]

    def top(m, ns, k=None):
        k = k or max(1, round(len(ns) / 3))
        return sorted(ns, key=lambda t: (tuple(-v for v in key(m)(t)), t))[:k]

    def eqw(s):
        return {t: 1 / len(s) for t in s} if s else {}

    counts = {}

    def tech_bulls(m):
        ns = names_of(m, TECH)
        s = [t for t in ns if meas[m][t]["FUND"] >= BULL_CUT]
        return eqw(s if len(s) >= 3 else top(m, ns))

    def tech_bears(m):
        ns = names_of(m, TECH)
        s = [t for t in ns if meas[m][t]["FUND"] <= BEAR_CUT]
        counts[m] = {"listed": len(ns), "bulls": sum(meas[m][t]["FUND"] >= BULL_CUT for t in ns), "bears": len(s)}
        return eqw(s if len(s) >= 3 else bottom(m, ns))

    def tech_third_bears(m):
        return eqw(bottom(m, names_of(m, TECH)))

    def tech_rich_bears(m):
        ns = names_of(m, TECH)
        s = [t for t in ns if ROW[(t, meas[m][t]["as_of"])]["class"] == "RICH" and meas[m][t]["FUND"] < BULL_CUT]
        return eqw(s if len(s) >= 3 else bottom(m, ns))

    def sector_neutral(m, pick):
        """Equal weight per sector (nine non-tech buckets with at least three listed names), equal within."""
        legs = []
        for sec in OTHER_SECTORS:
            ns = names_of(m, tuple(t for t in ALL if SECTOR[t] == sec))
            if len(ns) >= 3:
                p = pick(m, ns)
                if p:
                    legs.append(p)
        w = {}
        for p in legs:
            for t in p:
                w[t] = w.get(t, 0) + 1 / len(legs) / len(p)
        return w

    def x_label(m, side):
        """Bulls (side +1) or bears (-1) per sector, only in sectors with at least one of each."""
        legs = []
        for sec in OTHER_SECTORS:
            ns = names_of(m, tuple(t for t in ALL if SECTOR[t] == sec))
            bu = [t for t in ns if meas[m][t]["FUND"] >= BULL_CUT]
            be = [t for t in ns if meas[m][t]["FUND"] <= BEAR_CUT]
            if bu and be:
                legs.append(bu if side > 0 else be)
        w = {}
        for p in legs:
            for t in p:
                w[t] = w.get(t, 0) + 1 / len(legs) / len(p)
        return w

    def mix(sets):
        """The mean of the last three monthly sets on the names listed in m (an empty month adds nothing)."""
        W = {}
        for i, m in enumerate(MONTHS):
            w, listed = {}, set(DG.listed(m, ALL))
            for p in (sets[MONTHS[j]] for j in range(max(0, i - 2), i + 1)):
                for t, x in p.items():
                    if t in listed:
                        w[t] = w.get(t, 0) + x
            tot = sum(w.values())
            W[m] = {t: x / tot for t, x in w.items()} if tot else {}
        return W

    def leg(W, level, side):
        """Long-equivalent daily gross return, cost and activity of a monthly-cohort leg. The stop sells a long after a
        close `level` below its entry and covers a short after a close `level` above it, at the next close."""
        gross, cost, active, prev = [0.0] * NDAYS, [0.0] * NDAYS, [0] * NDAYS, {}
        for ci, m in enumerate(MONTHS):
            w = W[m]
            e = DAY_POS[ENTRY[m]]
            end = DAY_POS[ENTRY[MONTHS[ci + 1]]] if ci + 1 < len(MONTHS) else NDAYS - 1
            turn = sum(abs(w.get(t, 0) - prev.get(t, 0)) for t in set(w) | set(prev))
            if not w:
                if e + 1 < NDAYS and prev:
                    cost[e + 1] += COST * turn
                prev = {}
                continue
            total, exits = [0.0] * (end - e + 1), 0
            for t, x in w.items():
                L = LEVEL[t]
                held, val, order = True, x, False
                total[0] += val
                for k, j in enumerate(range(e + 1, end + 1), start=1):
                    if held:
                        val *= L[j] / L[j - 1]
                    if order:
                        held, order = False, False
                        exits += 1
                    elif held and level is not None:
                        mv = L[j] / L[e] - 1
                        order = mv <= -level if side > 0 else mv >= level
                    total[k] += val
            for k in range(1, len(total)):
                gross[e + k] = total[k] / total[k - 1] - 1
                active[e + k] = 1
            if e + 1 < NDAYS:
                cost[e + 1] += COST * (turn + 2 * exits / len(w))
            prev = w
        return {"gross": gross, "cost": cost, "active": active}

    CASH = G.CASH
    UP = G.FRAC["daily"]
    ONES, ZEROS = [1.0] * NDAYS, [0.0] * NDAYS
    DOWN = [0.0] + [1.0 if G.STATE_D[j - 1] == "DOWN" else 0.0 for j in range(1, NDAYS)]
    assert all(u + d <= 1 for u, d in zip(UP, DOWN))

    def combine(Lg=None, Sg=None, fa=ZEROS, fb=ZEROS):
        r, a0, b0 = [0.0] * NDAYS, 0.0, 0.0
        for j in range(1, NDAYS):
            a = fa[j] * (Lg["active"][j] if Lg else 0)
            b = fb[j] * (Sg["active"][j] if Sg else 0)
            x = (1 - a) * CASH[j]
            if a:
                x += a * (Lg["gross"][j] - Lg["cost"][j])
            if b:
                x += b * (-Sg["gross"][j] - Sg["cost"][j] - BORROW / 252)
            r[j] = x - COST * (abs(a - a0) + abs(b - b0))
            a0, b0 = a, b
        return r

    sets = {
        "tech bulls": {m: tech_bulls(m) for m in MONTHS},
        "tech bears": {m: tech_bears(m) for m in MONTHS},
        "tech eq": {m: eqw(names_of(m, TECH)) for m in MONTHS},
        "tech third bears": {m: tech_third_bears(m) for m in MONTHS},
        "tech rich bears": {m: tech_rich_bears(m) for m in MONTHS},
        "x top": {m: sector_neutral(m, top) for m in MONTHS},
        "x bottom": {m: sector_neutral(m, bottom) for m in MONTHS},
        "x eq": {m: sector_neutral(m, lambda m, ns: list(ns)) for m in MONTHS},
        "x bulls": {m: x_label(m, +1) for m in MONTHS},
        "x bears": {m: x_label(m, -1) for m in MONTHS},
    }
    W = {k: mix(v) for k, v in sets.items()}

    # the leg machinery reproduces robust_search.daily for a long leg with the 10% stop
    chk = leg(W["tech bulls"], 0.10, +1)
    ref = RS.daily(W["tech bulls"], "FIX10")
    j0 = DAY_POS[ENTRY[MONTHS[0]]] + 1
    assert max(abs((chk["gross"][j] - chk["cost"][j]) - ref[j]) for j in range(j0, NDAYS)) < 1e-9

    books = {}
    for sn, lv in STOPS.items():
        lg = {k: leg(W[k], lv, +1) for k in ("tech bulls", "tech eq", "x top", "x eq", "x bulls")}
        sg = {k: leg(W[k], lv, -1) for k in ("tech bears", "tech third bears", "tech rich bears", "x bottom", "x bears")}
        tb, tr, xt, xb = lg["tech bulls"], sg["tech bears"], lg["x top"], sg["x bottom"]
        books[f"T-LONG|{sn}"] = combine(tb, fa=UP)
        books[f"T-SWITCH|{sn}"] = combine(tb, tr, UP, DOWN)
        books[f"T-HEDGE|{sn}"] = combine(tb, tr, ONES, DOWN)
        books[f"T-SHORT|{sn}"] = combine(Sg=tr, fb=DOWN)
        books[f"T-LS|{sn}"] = combine(tb, tr, ONES, ONES)
        books[f"T-EQ|{sn}"] = combine(lg["tech eq"], fa=UP)
        books[f"X-LS|{sn}"] = combine(xt, xb, ONES, ONES)
        books[f"X-HEDGE|{sn}"] = combine(xt, xb, ONES, DOWN)
        books[f"X-DOWN|{sn}"] = combine(xt, xb, DOWN, DOWN)
        books[f"ALL-LS|{sn}"] = [(a + b) / 2 for a, b in zip(books[f"T-LS|{sn}"], books[f"X-LS|{sn}"])]
        books[f"T-SWITCH third|{sn}"] = combine(tb, sg["tech third bears"], UP, DOWN)
        books[f"T-LS third|{sn}"] = combine(tb, sg["tech third bears"], ONES, ONES)
        books[f"T-SWITCH rich|{sn}"] = combine(tb, sg["tech rich bears"], UP, DOWN)
        books[f"T-LS rich|{sn}"] = combine(tb, sg["tech rich bears"], ONES, ONES)
        books[f"X-LS label|{sn}"] = combine(lg["x bulls"], sg["x bears"], ONES, ONES)
        books[f"T-LONG 2F|{sn}"] = combine(tb, fa=G.FRAC["trend"])
        print("stop", sn, flush=True)
    # the baskets held long, no stop, no gate (V2 and the selection checks)
    for k in ("tech bulls", "tech bears", "tech eq", "tech third bears", "tech rich bears", "x top", "x bottom", "x eq"):
        books[f"basket {k}"] = combine(leg(W[k], None, +1), fa=ONES)
    books["LB v1"] = G.gate(RS.daily(G.bull_book(OLD), "FIX10"), "trend")
    books["SPY"] = [0.0] + [B.level("SPY", DAYS[j]) / B.level("SPY", DAYS[j - 1]) - 1 for j in range(1, NDAYS)]

    # regimes since 2018 (BAND25, at each close)
    st = G.STATE_D
    regimes = [(DAYS[j], st[j]) for j in range(1, NDAYS) if st[j] != st[j - 1] and DAYS[j] >= "2018-07"]

    # candidates now: each series' latest model
    latest = {}
    for r in X.R:
        if r["as_of"] > latest.get(r["ticker"], ""):
            latest[r["ticker"]] = r["as_of"]
    now = {t: {"as_of": latest[t], "fund": NLS.load_metrics(t, latest[t])["FUND"], "adj": NLS.load_metrics(t, latest[t])["ADJ"],
               "sector": SECTOR[t], "class": ROW[(t, latest[t])]["class"]} for t in ALL}

    out = {"days": DAYS, "months": MONTHS, "books": books, "counts": counts, "regimes": regimes, "now": now,
           "up": UP, "form": os.environ.get("RETRO_FORM", "as run"),
           "sets_last": {k: sets[k][MONTHS[-1]] for k in sets}, "last_month": MONTHS[-1]}
    with open(out_path, "w") as fh:
        json.dump(out, fh)
    print("wrote", out_path)


def report(path, only=None):
    S = json.load(open(path))
    D, BK = S["days"], S["books"]
    want = lambda k: only is None or k in only
    st = lambda k, lo=None, hi=None: LW.stats(D, BK[k], lo, hi)
    cell = lambda k, lo, hi: (lambda s: f"{s['cagr'] * 100:+.1f}% / {s['mdd'] * 100:.1f}% / {s['calmar']:.2f}")(st(k, lo, hi))
    print(f"HINDSIGHT. Formation: {S['form']}. Days {D[1]} to {D[-1]}; after costs and a {BORROW:.1%} borrow fee. "
          f"Cells: return a year / worst drawdown / return ÷ max DD.\n")
    if want("verdicts"):
        for sn in STOPS:
            r = lambda k, lo="2019", hi=None: st(k, lo, hi)["cagr"]
            c = lambda k, lo="2019", hi=None: st(k, lo, hi)["calmar"]
            v1a, v1b = (r(f"T-LONG|{sn}"), r(f"T-EQ|{sn}")), (c(f"T-LONG|{sn}"), c("LB v1"))
            halves = (("2019-22", "2019", "2022"), ("2023-26", "2023", None))
            v2 = [(h, r("basket tech bears", lo, hi), r("basket tech eq", lo, hi)) for h, lo, hi in halves]
            v3 = (c(f"T-SWITCH|{sn}"), c(f"T-LONG|{sn}"))
            v4 = [(h, r(f"X-LS|{sn}", lo, hi)) for h, lo, hi in halves]
            p1 = v1a[0] > v1a[1] and v1b[0] >= v1b[1]
            print(f"**Stops {sn}**{' (primary)' if sn == 'S10' else ''}")
            print(f"- V1 T-LONG: {'PASS' if p1 else 'FAIL'} (return {v1a[0] * 100:+.1f}% vs T-EQ {v1a[1] * 100:+.1f}%; "
                  f"return / max DD {v1b[0]:.2f} vs LiquidityBulls v1 {v1b[1]:.2f})")
            if sn == "S10":
                print(f"- V2 tech bears underperform (no stop, no gate): {'PASS' if all(a < b for _, a, b in v2) else 'FAIL'} ("
                      + "; ".join(f"{h} {a * 100:+.1f}% vs {b * 100:+.1f}%" for h, a, b in v2) + ")")
            print(f"- V3 T-SWITCH vs T-LONG (return / max DD): {'PASS' if v3[0] >= v3[1] else 'FAIL'} ({v3[0]:.2f} vs {v3[1]:.2f})")
            print(f"- V4 X-LS > 0 in both halves: {'PASS' if all(a > 0 for _, a in v4) else 'FAIL'} ("
                  + "; ".join(f"{h} {a * 100:+.1f}%" for h, a in v4) + ")\n")

    def table(title, keys):
        print(f"### {title}\n\n| Book | " + " | ".join(w for w, _, _ in WINDOWS) + " |\n|---|" + "---|" * len(WINDOWS))
        for k in keys:
            if k in BK:
                print(f"| {k} | " + " | ".join(cell(k, lo, hi) for _, lo, hi in WINDOWS) + " |")
        print()

    if want("books"):
        table("The books, 10% stops", [f"{b}|S10" for b in ("T-LONG", "T-SWITCH", "T-HEDGE", "T-SHORT", "T-LS", "T-EQ",
                                                             "T-LONG 2F", "X-LS", "X-HEDGE", "X-DOWN", "ALL-LS")]
              + ["LB v1", "SPY"])
        table("The baskets held long, no stop, no gate (selection)", [f"basket {k}" for k in (
            "tech bulls", "tech eq", "tech bears", "tech third bears", "tech rich bears", "x top", "x eq", "x bottom")])
    if want("stops"):
        table("By stop", [f"{b}|{sn}" for b in ("T-LONG", "T-SWITCH", "T-LS", "X-LS", "X-HEDGE") for sn in STOPS])
    if want("variants"):
        table("Short-signal and label variants, 10% stops", [f"{b}|S10" for b in (
            "T-SWITCH", "T-SWITCH third", "T-SWITCH rich", "T-LS", "T-LS third", "T-LS rich", "X-LS", "X-LS label")])
    if want("years"):
        ks = ["T-LONG|S10", "T-SWITCH|S10", "T-SHORT|S10", "T-LS|S10", "X-LS|S10", "X-HEDGE|S10", "LB v1", "SPY"]
        print("### Calendar years (2026 to 12-24)\n\n| Year | " + " | ".join(k.replace("|S10", "") for k in ks) + " | Liquidity UP |\n|---|" + "---|" * (len(ks) + 1))
        for y in range(2019, 2027):
            ys = str(y)
            js = [j for j in range(1, len(D)) if D[j][:4] == ys]
            print(f"| {y} | " + " | ".join(f"{st(k, ys, ys)['cagr'] * 100:+.1f}%" for k in ks)
                  + f" | {statistics.fmean(S['up'][j] for j in js):.0%} |")
        print()
    if want("regimes"):
        print("### Liquidity regimes (BAND25 switches at the close) since mid-2018\n")
        print(", ".join(f"{d} {s}" for d, s in S["regimes"]))
        cn = S["counts"]
        ms = [m for m in cn if m >= "2019"]
        print(f"\nTech, 2019-2026 formations: mean {statistics.fmean(cn[m]['listed'] for m in ms):.1f} listed, "
              f"{statistics.fmean(cn[m]['bulls'] for m in ms):.1f} bulls, {statistics.fmean(cn[m]['bears'] for m in ms):.1f} "
              f"bear-labelled; the bear fallback (bottom third) used in {sum(cn[m]['bears'] < 3 for m in ms)} of {len(ms)} months.\n")
    if want("now"):
        now = S["now"]
        tech = [t for t in now if now[t]["sector"] == "TECH"]
        srt = lambda ts, rev: sorted(ts, key=lambda t: ((-1 if rev else 1) * now[t]["fund"], (-1 if rev else 1) * now[t]["adj"], t))
        bulls = [t for t in srt(tech, True) if now[t]["fund"] >= BULL_CUT]
        bears = [t for t in srt(tech, False) if now[t]["fund"] <= BEAR_CUT]
        k = max(1, round(len(tech) / 3))
        print("### Candidates now (each series' latest model)\n")
        print(f"- Tech bulls (long, {len(bulls)}): " + ", ".join(f"{t} {now[t]['fund']:.2f}" for t in bulls))
        print(f"- Tech bear-labelled (short, {len(bears)}): " + (", ".join(f"{t} {now[t]['fund']:.2f}" for t in bears) or "none"))
        if len(bears) < 3:
            print(f"  - fallback, the bottom third of tech: " + ", ".join(f"{t} {now[t]['fund']:.2f}" for t in srt(tech, False)[:k]))
        print("\n| Sector | Long (top third) | Short (bottom third) |\n|---|---|---|")
        for sec in sorted(set(now[t]["sector"] for t in now) - {"TECH"}):
            ns = [t for t in now if now[t]["sector"] == sec]
            k = max(1, round(len(ns) / 3))
            print(f"| {sec} ({len(ns)}) | " + ", ".join(f"{t} {now[t]['fund']:.2f}" for t in srt(ns, True)[:k]) + " | "
                  + ", ".join(f"{t} {now[t]['fund']:.2f}" for t in srt(ns, False)[:k]) + " |")


if __name__ == "__main__":
    cmd = sys.argv[1] if len(sys.argv) > 1 else "report"
    if cmd == "compute":
        compute(sys.argv[2])
    else:
        report(sys.argv[2], set(sys.argv[3:]) or None)
