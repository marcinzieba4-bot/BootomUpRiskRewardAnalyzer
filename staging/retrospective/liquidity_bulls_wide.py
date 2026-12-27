#!/usr/bin/env python3
"""
HINDSIGHT: LiquidityBulls v1.0 (LIQUIDITY_BULLS.md) re-run on the 182 US-dollar series built to 2026-12-25, with the 114
series built after the strategy was frozen tested on their own. Pre-declared in LIQUIDITY_BULLS_WIDE.md (sections 1-5)
before the first run; the explorations (section 5) are named there in advance and labelled post-hoc, and the follow-ups
(followup(), section 6.5) and the first-Friday formation (RETRO_FORM=first7, section 6.3) were added after it. Everything printed
is a label or a hypothesis: nothing here may enter a model, a fact sheet, a builder or a method rule (retro/README.md,
"The one rule"), and no rule found here changes LiquidityBulls without a new version, pre-declared, and a full re-run.

The rules are LiquidityBulls v1.0's, unchanged: each month the stocks whose first model of the month has a fundamental
composite (metrics.proxy_composite) of at least 2.375, equal weight (the top third by composite if fewer than three); the
last three monthly sets held together; a 10% stop from each monthly purchase; 0.10% costs; invested only while the BAND25
net-liquidity regime is UP and SPY's total-return index is above its 200-day average, otherwise cash at the effective
federal funds rate, with 0.10% per switch (net_liquidity_gate.py, the "trend" gate).

    RETRO_UNIVERSE is set to wide182 below (cross_ticker_oos.py: the 68 + MORE).
    python3 staging/retrospective/liquidity_bulls_wide.py compute OUT.json [pre|followup|both]   # about 10 minutes
    RETRO_FORM=first7 python3 staging/retrospective/liquidity_bulls_wide.py compute OUT.json both # the formation check
    python3 staging/retrospective/liquidity_bulls_wide.py report OUT.json [main verdicts halves years explore breadth
                                                                            followup now]        # tables from OUT.json
"""
import bisect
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

LABEL_CUT = 2.375
ERAS = (("2008-2026", None, None), ("2017-2026", "2017", None), ("2008-2016", None, "2016"),
        ("2017-2021", "2017", "2021"), ("2022-2026", "2022", None))
DEFENSIVE = ("STAPLES", "UTILITIES", "HEALTH")


# =====================================================================================================================
# compute: the engine run
# =====================================================================================================================
def compute(out_path, mode="pre"):
    with contextlib.redirect_stdout(io.StringIO()):
        import net_liquidity_gate as G
    RS, NLS, DG, B, X, RG = G.RS, G.NLS, G.DG, G.B, G.B.X, G.DG.RG
    MONTHS, DAYS, NDAYS = G.MONTHS, G.DAYS, G.NDAYS
    ALL = tuple(sorted(B.TICKERS))
    MORE = tuple(sorted(X.MORE))
    OLD = tuple(t for t in ALL if t not in MORE)
    assert len(ALL) == 182 and len(MORE) == 114 and len(OLD) == 68
    U = {"W182": ALL, "MORE114": MORE, "OLD68": OLD, "W182-A": ALL[0::2], "W182-B": ALL[1::2]}
    SECTOR = RG.SECTOR_OF
    assert set(SECTOR) >= set(ALL)

    def daily(W, stop="FIX10"):
        return RS.daily(W, stop)

    def equal_W(u):
        return {m: RS.equal(m, u) for m in MONTHS}

    books, sets = {}, {}
    if mode == "followup":
        books = followup(G, U, SECTOR)
        with open(out_path, "w") as fh:
            json.dump({"days": DAYS, "months": MONTHS, "books": books, "frac_trend": G.FRAC["trend"],
                       "frac_trendonly": G.FRAC["trendonly"], "form": os.environ.get("RETRO_FORM", "as run")}, fh)
        print("wrote", out_path)
        return

    # ---- sections 2-3: the pre-declared books on each universe ----
    for name, u in U.items():
        rb = daily(G.bull_book(u))
        eq = daily(equal_W(u))
        books[f"{name}|LB"] = G.gate(rb, "trend")
        if name in ("W182", "MORE114", "OLD68"):
            books[f"{name}|LIQ"] = G.gate(rb, "daily")
            books[f"{name}|TRD"] = G.gate(rb, "trendonly")
            books[f"{name}|BULLS"] = rb
            books[f"{name}|EQUAL"] = eq
            books[f"{name}|EQF"] = G.gate(eq, "trend")
        print("books", name, flush=True)
    books["SPY"] = [0.0] + [G.SPY_LV[1][bisect.bisect_right(G.SPY_LV[0], DAYS[j]) - 1]
                            / G.SPY_LV[1][bisect.bisect_right(G.SPY_LV[0], DAYS[j - 1]) - 1] - 1 for j in range(1, NDAYS)]

    # ---- section 5: the explorations named in advance (post-hoc) ----
    u = ALL
    meas = NLS.MEAS

    def label_set(m, cut, names=None):
        names = DG.listed(m, u) if names is None else names
        rows = meas[m]
        s = [t for t in names if t in rows and rows[t]["FUND"] >= cut]
        return s

    def pick_cut(cut):
        out = {}
        for m in MONTHS:
            names = DG.listed(m, u)
            s = label_set(m, cut, names)
            out[m] = {t: 1 / len(s) for t in s} if len(s) >= 3 else NLS.bull_pick(meas[m], names, "FUND")
        return out

    base_picks = pick_cut(LABEL_CUT)
    for m in MONTHS:
        sets[m] = sorted(base_picks[m] or {})

    def gated(picks, H=3, stop="FIX10", cash=None):
        return G.gate(daily(DG.cohorts(picks, u, H), stop), "trend", cash)

    # E1 the label cut
    for cut in (2.25, 2.5, 2.75):
        books[f"E1|cut {cut:.3f}"] = gated(pick_cut(cut))
    # E9 the top N by composite
    for n in (15, 30):
        p = {}
        for m in MONTHS:
            names = [t for t in DG.listed(m, u) if t in meas[m]]
            top = sorted(names, key=lambda t: (-meas[m][t]["FUND"], -meas[m][t]["ADJ"], t))[:n]
            p[m] = {t: 1 / len(top) for t in top}
        books[f"E9|top {n}"] = gated(p)
    print("E1 E9", flush=True)

    # E3 a sector cap of 25% on each monthly set
    def cap(w, c=0.25):
        sec = {}
        for t, x in w.items():
            sec.setdefault(SECTOR[t], []).append(t)
        if len(sec) * c < 1:                                   # too few sectors: equal by sector
            return {t: 1 / len(sec) / len(ts) for ts in sec.values() for t in ts}
        sw = {s: sum(w[t] for t in ts) for s, ts in sec.items()}
        capped = {}
        while True:
            over = [s for s in sw if s not in capped and sw[s] > c + 1e-12]
            if not over:
                break
            for s in over:
                capped[s] = c
            free = [s for s in sw if s not in capped]
            left = 1 - c * len(capped)
            tot = sum(sw[s] for s in free)
            sw = {**{s: c for s in capped}, **{s: sw[s] / tot * left for s in free}}
        return {t: sw[s] * w[t] / sum(w[x] for x in sec[s]) for s, ts in sec.items() for t in ts}

    books["E3|sector cap 25%"] = gated({m: cap(base_picks[m]) if base_picks[m] else None for m in MONTHS})

    # E4 leave one sector out, and each sector's bulls alone (ungated and gated, equal weight, H=3, FIX10)
    secs = sorted(set(SECTOR[t] for t in ALL))
    for s in secs:
        p = {}
        for m in MONTHS:
            keep = [t for t in (base_picks[m] or {}) if SECTOR[t] != s]
            p[m] = {t: 1 / len(keep) for t in keep} if keep else None
        books[f"E4|without {s}"] = gated(p)
        q = {}
        for m in MONTHS:
            keep = [t for t in (base_picks[m] or {}) if SECTOR[t] == s]
            q[m] = {t: 1 / len(keep) for t in keep} if keep else {}
        W = {}
        for i, m in enumerate(MONTHS):                            # the mean of the last three sector sets; cash if none
            last = [q[MONTHS[j]] for j in range(max(0, i - 2), i + 1)]
            eq = RS.equal(m, u)
            w = {}
            for pp in last:
                for t, x in pp.items():
                    if t in eq:
                        w[t] = w.get(t, 0) + x / len(last)
            W[m] = w
        r = daily_cash_aware(RS, W, NDAYS)
        books[f"E4|{s} bulls"] = r
        books[f"E4|{s} bulls gated"] = G.gate(r, "trend")
    print("E3 E4", flush=True)

    # E5 persistence: only the names in all three latest sets, held one month
    core = {}
    for i, m in enumerate(MONTHS):
        if i < 2:
            core[m] = base_picks[m]
            continue
        s = set(base_picks[m] or {}) & set(base_picks[MONTHS[i - 1]] or {}) & set(base_picks[MONTHS[i - 2]] or {})
        core[m] = {t: 1 / len(s) for t in s} if len(s) >= 3 else base_picks[m]
    books["E5|core (in all three sets), H=1"] = gated(core, H=1)

    # E6 the holding: H = 1 and 6
    for H in (1, 6):
        books[f"E6|H={H}"] = gated(base_picks, H=H)
    # E7 the stop
    for stop in ("NONE", "FIX15", "TRAIL15", "VOL2"):
        books[f"E7|stop {stop}"] = gated(base_picks, stop=stop)
    print("E5 E6 E7", flush=True)

    # E8 the off-gate sleeve: instead of cash, the calm third of all names, or the defensive sectors' bulls
    calm = daily(DG.cohorts({m: NLS.calm_pick(DG.listed(m, u), DG.DEC[m]) for m in MONTHS}, u, 3))
    books["E8|off-gate: calm third"] = G.gate(daily(DG.cohorts(base_picks, u, 3)), "trend", calm)
    dp = {}
    for m in MONTHS:
        keep = [t for t in (base_picks[m] or {}) if SECTOR[t] in DEFENSIVE]
        dp[m] = {t: 1 / len(keep) for t in keep} if len(keep) >= 3 else None
    deff = daily(DG.cohorts(dp, u, 3))
    books["E8|off-gate: defensive bulls"] = G.gate(daily(DG.cohorts(base_picks, u, 3)), "trend", deff)

    # E10 composite momentum: among the bulls, those whose composite rose over three months, and those whose fell
    for side in ("rising", "falling"):
        p = {}
        for i, m in enumerate(MONTHS):
            prev = meas[MONTHS[i - 3]] if i >= 3 else {}
            keep = [t for t in (base_picks[m] or {}) if t in prev and
                    ((meas[m][t]["FUND"] > prev[t]["FUND"]) if side == "rising" else (meas[m][t]["FUND"] <= prev[t]["FUND"]))]
            p[m] = {t: 1 / len(keep) for t in keep} if len(keep) >= 3 else None
        books[f"E10|composite {side}"] = gated(p)
    print("E8 E10", flush=True)

    # E2 bull breadth: the share of listed names in the month's set (point in time), and month returns
    breadth = {}
    for m in MONTHS:
        names = DG.listed(m, u)
        s = label_set(m, LABEL_CUT, names)
        bset = base_picks[m] or {}
        breadth[m] = {"n": len(names), "bulls": len(s), "share": len(s) / len(names),
                      "spy": B.RET[m]["SPY"], "set": statistics.fmean(B.RET[m][t] for t in bset) if bset else None,
                      "eq": statistics.fmean(B.RET[m][t] for t in names), "state": G.MSTATE[m]}
    # a breadth gate variant: the filters and the month's breadth at or above its trailing 36-month median
    bshare = [breadth[m]["share"] for m in MONTHS]
    okm = {}
    for i, m in enumerate(MONTHS):
        past = bshare[max(0, i - 36):i]
        okm[m] = len(past) >= 12 and bshare[i] >= statistics.median_high(past)
    rb = daily(DG.cohorts(base_picks, u, 3))
    assert rb == books["W182|BULLS"], "pick_cut(2.375) must reproduce NLS.bull_pick"
    f = G.FRAC["trend"]
    rB = [0.0] * NDAYS
    fB = [0.0] * NDAYS
    for j in range(1, NDAYS):
        m = G.MONTH_J[j]
        fB[j] = f[j] if (m and okm[m]) else 0.0
        rB[j] = fB[j] * rb[j] + (1 - fB[j]) * G.CASH[j] - G.COST * abs(fB[j] - fB[j - 1])
    books["E2|filters + breadth >= 36m median"] = rB

    # the state now: the latest model of each series
    latest = {}
    for r in X.R:
        if r["as_of"] > latest.get(r["ticker"], ""):
            latest[r["ticker"]] = r["as_of"]
    now = {}
    for t in ALL:
        me = NLS.load_metrics(t, latest[t])
        now[t] = {"as_of": latest[t], "fund": me["FUND"], "sector": SECTOR[t], "new": t in MORE}

    if mode == "both":
        books.update(followup(G, U, SECTOR))
    out = {"days": DAYS, "months": MONTHS, "books": books, "sets": sets, "breadth": breadth,
           "frac_trendonly": G.FRAC["trendonly"], "form": os.environ.get("RETRO_FORM", "as run"),
           "frac_trend": G.FRAC["trend"], "frac_liq": G.FRAC["daily"], "sector": {t: SECTOR[t] for t in ALL},
           "more": MORE, "old": OLD, "now": now, "last": B.LAST,
           "fund_hist": {m: {t: meas[m][t]["FUND"] for t in meas[m] if t in ALL} for m in MONTHS}}
    with open(out_path, "w") as fh:
        json.dump(out, fh)
    print("wrote", out_path)


def followup(G, U, SECTOR):
    """POST-HOC, written after section 6's first results (E9 top 15, E4 tech): does concentration by composite hold on
    each stock subset, without tech, ungated and under the trend filter alone? Labels only."""
    RS, NLS, DG = G.RS, G.NLS, G.DG
    MONTHS, meas = G.MONTHS, NLS.MEAS
    out = {}

    def topn(u, n, drop=()):
        p = {}
        for m in MONTHS:
            names = [t for t in DG.listed(m, u) if t in meas[m] and SECTOR[t] not in drop]
            top = sorted(names, key=lambda t: (-meas[m][t]["FUND"], -meas[m][t]["ADJ"], t))[:n]
            p[m] = {t: 1 / len(top) for t in top} if top else None
        return RS.daily(DG.cohorts(p, u, 3), "FIX10")

    for name in ("W182", "OLD68", "MORE114", "W182-A", "W182-B"):
        u = U[name]
        for n in (10, 15, 20):
            r = topn(u, n)
            out[f"F1|{name}|top {n}"] = G.gate(r, "trend")
            if n == 15 and name in ("W182", "OLD68", "MORE114"):
                out[f"F2|{name}|top 15 ungated"] = r
                out[f"F3|{name}|top 15 trend only"] = G.gate(r, "trendonly")
        print("followup", name, flush=True)
    out["F4|W182|top 15 without tech"] = G.gate(topn(U["W182"], 15, ("TECH",)), "trend")
    eq = RS.daily({m: RS.equal(m, U["W182"]) for m in MONTHS}, "FIX10")
    out["F5|W182|equal weight, trend only"] = G.gate(eq, "trendonly")
    for name in ("OLD68", "MORE114"):
        rb = RS.daily(G.bull_book(U[name]), "FIX10")
        out[f"F6|{name}|LB"] = G.gate(rb, "trend")
    return out


def daily_cash_aware(RS, W, NDAYS):
    """RS.daily on weights that may be empty (no stock that month): those months earn nothing, as cash before the gate."""
    full = {m: (w if w else None) for m, w in W.items()}
    some = next(w for w in full.values() if w)
    tmp = {m: (w if w else some) for m, w in full.items()}
    r = RS.daily(tmp, "FIX10")
    # zero the days covered by an empty month's cohort
    days = RS.DAYS
    entries = [RS.B.ENTRY[m] for m in RS.MONTHS]
    for j in range(1, NDAYS):
        i = bisect.bisect_right(entries, days[j - 1]) - 1
        if i >= 0 and full[RS.MONTHS[i]] is None:
            r[j] = 0.0
    return r


# =====================================================================================================================
# report: tables from OUT.json
# =====================================================================================================================
def stats(days, r, lo=None, hi=None, f=None):
    js = [j for j in range(1, len(days)) if (lo is None or days[j][:4] >= lo) and (hi is None or days[j][:4] <= hi)]
    xs = [r[j] for j in js]
    yrs = (len(xs)) / 252
    v, pk, mdd, sq = 1.0, 1.0, 0.0, []
    for x in xs:
        v *= 1 + x
        pk = max(pk, v)
        mdd = min(mdd, v / pk - 1)
        sq.append((v / pk - 1) ** 2)
    cagr = v ** (1 / yrs) - 1
    vol = statistics.pstdev(xs) * math.sqrt(252)
    mu = statistics.fmean(xs) * 252
    return {"cagr": cagr, "vol": vol, "sharpe": mu / vol if vol else 0, "mdd": mdd, "calmar": cagr / -mdd if mdd < 0 else float("inf"),
            "ulcer": math.sqrt(statistics.fmean(sq)), "total": v - 1,
            "inv": statistics.fmean(f[j] for j in js) if f else None}


def report(path, only=None):
    S = json.load(open(path))
    D, BK = S["days"], S["books"]
    want = lambda k: only is None or k in only

    def line(name, key, lo, hi, f=None, inv_text=None):
        s = stats(D, BK[key], lo, hi, f)
        inv = inv_text or (f"{s['inv'] * 100:.0f}%" if s["inv"] is not None else "100%")
        return (f"| {name} | {s['cagr'] * 100:+.1f}% | {s['vol'] * 100:.1f}% | {s['sharpe']:.2f} | {s['mdd'] * 100:.1f}% | "
                f"{s['calmar']:.2f} | {s['ulcer'] * 100:.1f}% | {inv} |")

    head = "| Book | Return a year | Volatility | Sharpe | Worst drawdown | Return / max DD | Ulcer | Invested |\n|---|---|---|---|---|---|---|---|"
    ft, fl = S["frac_trend"], S.get("frac_liq")
    fto = S.get("frac_trendonly")
    if fto is None and "SPY" in BK:                           # rebuild it from SPY's total-return series (engine days)
        lv, v = [1.0], 1.0
        for x in BK["SPY"][1:]:
            v *= 1 + x
            lv.append(v)
        up = [i >= 199 and lv[i] > statistics.fmean(lv[i - 199:i + 1]) for i in range(len(lv))]
        fto = [0.0] + [1.0 if up[j - 1] else 0.0 for j in range(1, len(lv))]
    fr = {"LB": ft, "LIQ": fl, "EQF": ft, "TRD": fto}
    print(f"Formation: {S.get('form', 'as run')}.")
    print(f"HINDSIGHT. Days {D[1]} to {D[-1]}; formations {S['months'][0]} to {S['months'][-1]}; after costs.\n")

    if want("main"):
        for era, lo, hi in ERAS:
            print(f"### {era}\n\n{head}")
            for u in ("W182", "MORE114", "OLD68"):
                for b, nm in (("LB", "LiquidityBulls"), ("LIQ", "liquidity only"), ("TRD", "trend only"),
                              ("BULLS", "bulls always"), ("EQUAL", "equal weight, all listed"), ("EQF", "equal weight + both filters")):
                    print(line(f"{u}: {nm}", f"{u}|{b}", lo, hi, fr.get(b)))
            print(line("SPY", "SPY", lo, hi))
            print()

    if want("verdicts"):
        g = lambda k, lo, hi: stats(D, BK[k], lo, hi)
        a, b = g("MORE114|LB", "2017", None), g("MORE114|BULLS", "2017", None)
        v1 = a["mdd"] > b["mdd"] and a["calmar"] >= b["calmar"]
        print(f"V1 (MORE114 2017-2026, LB drawdown shallower and Calmar at least bulls always's): {'PASS' if v1 else 'FAIL'} "
              f"(LB {a['mdd'] * 100:.1f}% / {a['calmar']:.2f}; bulls {b['mdd'] * 100:.1f}% / {b['calmar']:.2f})")
        a, b, c = g("MORE114|BULLS", None, None), g("MORE114|EQUAL", None, None), g("MORE114|EQF", None, None)
        l = g("MORE114|LB", None, None)
        v2 = a["cagr"] > b["cagr"] and l["calmar"] > c["calmar"]
        print(f"V2 (MORE114 2008-2026, bulls beat equal weight and LB's Calmar beats equal weight + filters): {'PASS' if v2 else 'FAIL'} "
              f"(bulls {a['cagr'] * 100:+.1f}% vs equal {b['cagr'] * 100:+.1f}%; LB {l['calmar']:.2f} vs EQF {c['calmar']:.2f})")
        ok = []
        for lo in ("2017", None):
            w, o = g("W182|LB", lo, None), g("OLD68|LB", lo, None)
            ok.append((w["calmar"] >= 0.9 * o["calmar"] and w["mdd"] >= o["mdd"] - 0.02, w["calmar"] >= o["calmar"], w, o))
        v3 = all(x[0] for x in ok)
        better = all(x[1] for x in ok)
        print(f"V3 (W182 no worse than OLD68 in 2017-2026 and 2008-2026): {'PASS' if v3 else 'FAIL'}"
              f"{' and better in both' if better else ''} "
              + "; ".join(f"{'2017' if i == 0 else '2008'}: W182 {x[2]['calmar']:.2f} / {x[2]['mdd'] * 100:.1f}% vs OLD68 "
                          f"{x[3]['calmar']:.2f} / {x[3]['mdd'] * 100:.1f}%" for i, x in enumerate(ok)))
        print()

    if want("halves"):
        print(f"### The alphabetical halves of W182 (LiquidityBulls)\n\n{head}")
        for era, lo, hi in ERAS[:3]:
            for h in ("W182-A", "W182-B"):
                print(line(f"{h}, {era}", f"{h}|LB", lo, hi, ft))
        print()

    if want("years"):
        print("| Year | W182 LB | MORE114 LB | OLD68 LB | W182 bulls always | SPY | W182 invested |\n|---|---|---|---|---|---|---|")
        for y in sorted(set(d[:4] for d in D[1:])):
            cells = [stats(D, BK[k], y, y)["total"] for k in ("W182|LB", "MORE114|LB", "OLD68|LB", "W182|BULLS", "SPY")]
            inv = stats(D, BK["W182|LB"], y, y, ft)["inv"]
            print(f"| {y} | " + " | ".join(f"{c * 100:+.1f}%" for c in cells) + f" | {inv * 100:.0f}% |")
        print()

    if want("explore"):
        print(f"### Explorations on W182 (post-hoc)\n")
        for era, lo, hi in (ERAS[0], ERAS[1], ERAS[2]):
            print(f"#### {era}\n\n{head}")
            print(line("LiquidityBulls (reference)", "W182|LB", lo, hi, ft))
            for k in BK:
                if k[:1] == "E" and not k.startswith("E4|"):
                    if k.startswith("E8|"):
                        print(line(k, k, lo, hi, inv_text="100% (sleeve off-gate)"))
                    elif k.startswith("E2|"):
                        print(line(k, k, lo, hi, inv_text="under 48%"))
                    else:
                        print(line(k, k, lo, hi, ft))
            print()
        print(f"#### Sectors (2008-2026 and 2017-2026)\n\n| Sector | Bulls alone, ungated | Bulls alone, gated | LB without it (2008-2026) | LB without it (2017-2026) |\n|---|---|---|---|---|")
        for s in sorted(set(S["sector"].values())):
            a = stats(D, BK[f"E4|{s} bulls"], None, None)
            b = stats(D, BK[f"E4|{s} bulls gated"], None, None)
            c = stats(D, BK[f"E4|without {s}"], None, None)
            d = stats(D, BK[f"E4|without {s}"], "2017", None)
            print(f"| {s} | {a['cagr'] * 100:+.1f}% / {a['mdd'] * 100:.0f}% | {b['cagr'] * 100:+.1f}% / {b['mdd'] * 100:.0f}% | "
                  f"{c['cagr'] * 100:+.1f}% / {c['mdd'] * 100:.0f}% / {c['calmar']:.2f} | {d['cagr'] * 100:+.1f}% / {d['mdd'] * 100:.0f}% / {d['calmar']:.2f} |")
        print()

    if want("breadth"):
        br = S["breadth"]
        ms = [m for m in S["months"] if br[m]["set"] is not None]
        sh = sorted(br[m]["share"] for m in ms)
        t1, t2 = sh[len(sh) // 3], sh[2 * len(sh) // 3]
        print(f"### Bull breadth (post-hoc). Terciles of the share bullish: <{t1:.0%}, {t1:.0%}-{t2:.0%}, >={t2:.0%}\n")
        print("| Breadth tercile | Months | Bull set, mean month | All listed, mean month | SPY, mean month | Bull set minus all listed | Share of months liquidity UP |\n|---|---|---|---|---|---|---|")
        for nm, f in (("low", lambda x: x < t1), ("middle", lambda x: t1 <= x < t2), ("high", lambda x: x >= t2)):
            g = [m for m in ms if f(br[m]["share"])]
            mu = lambda k: statistics.fmean(br[m][k] for m in g)
            print(f"| {nm} | {len(g)} | {mu('set') * 100:+.2f}% | {mu('eq') * 100:+.2f}% | {mu('spy') * 100:+.2f}% | "
                  f"{(mu('set') - mu('eq')) * 100:+.2f}pp | {sum(br[m]['state'] == 'UP' for m in g) / len(g):.0%} |")
        print()
        print("| Year | Mean share bullish | Mean names listed |\n|---|---|---|")
        for y in sorted(set(m[:4] for m in ms)):
            g = [m for m in ms if m[:4] == y]
            print(f"| {y} | {statistics.fmean(br[m]['share'] for m in g):.0%} | {statistics.fmean(br[m]['n'] for m in g):.0f} |")
        print()

    if want("followup") and any(k.startswith("F") for k in BK):
        print("### Follow-ups (post-hoc, written after the first results)\n")
        for era, lo, hi in ERAS[:3]:
            print(f"#### {era}\n\n{head}")
            for k in BK:
                if k[:1] == "F":
                    f = fto if "trend only" in k else (None if "ungated" in k else ft)
                    print(line(k, k, lo, hi, f))
            print()

    if want("now"):
        now = S["now"]
        bulls = sorted((t for t in now if now[t]["fund"] >= LABEL_CUT), key=lambda t: -now[t]["fund"])
        print(f"### Now: {len(bulls)} of {len(now)} rated bullish on their latest model\n")
        by = {}
        for t in bulls:
            by.setdefault(now[t]["sector"], []).append(t)
        for s in sorted(by, key=lambda s: -len(by[s])):
            print(f"- {s} ({len(by[s])}): " + ", ".join(f"{t} {now[t]['fund']:.2f}{'*' if now[t]['new'] else ''}" for t in by[s]))
        print(f"\n(* = one of the 114 new series; latest models {min(now[t]['as_of'] for t in now)} to {max(now[t]['as_of'] for t in now)})")


if __name__ == "__main__":
    cmd = sys.argv[1] if len(sys.argv) > 1 else "report"
    if cmd == "compute":
        compute(sys.argv[2], sys.argv[3] if len(sys.argv) > 3 else "pre")
    else:
        report(sys.argv[2], set(sys.argv[3:]) or None)
