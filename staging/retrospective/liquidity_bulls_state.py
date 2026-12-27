#!/usr/bin/env python3
"""
LIQUIDITYBULLS: the live state of the strategy chosen from NET_LIQUIDITY_GATE.md (HINDSIGHT; see LIQUIDITY_BULLS.md).

The strategy is the gate study's "both" book, fixed in net_liquidity_gate.py's docstring before its first run
(116ed17d2f) and picked after it as the version with the shallowest drawdown since 2017:
- the stocks our models label Bull or Extreme Bull (fundamental composite at least 2.375), equal weight, the last
  three monthly sets held together, a 10% stop on every position, 0.10% costs;
- held only on days when, at the previous close, (1) the smoothed net-liquidity regime (BAND25) read UP and (2) SPY's
  total-return index was above its 200-day average; otherwise cash at the effective federal funds rate.

Version 2.0 (2026-12-27, BULL_SELECTION_182.md section 7; the live version from 2026-12-28): the same holding rules
and filters on all 182 US-dollar series, but each month only ten bulls: the highest latest-quarter EPS growth, at most
three per sector, from the models dated by the 7th of the month.

Two stages:
    python3 staging/retrospective/liquidity_bulls_state.py compute OUT_DIR [--v1]   # the engine (minutes): OUT_DIR/raw.json
    python3 staging/retrospective/liquidity_bulls_state.py assemble OUT_DIR         # raw.json -> state.json and the CSVs

Nothing here is an input to any model, fact sheet, builder or method rule (retro/README.md, "The one rule"). Reads only.
"""
import bisect
import contextlib
import csv
import datetime
import io
import json
import math
import os
import statistics
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

SID, NAME = "liquiditybulls", "LiquidityBulls"
LIVE_FROM = "2026-12-07"            # v1: the first trading day after the rules were fixed (2026-12-06)
LIVE_FROM_V2 = "2026-12-28"         # v2: the first trading day after its rules were fixed (2026-12-27)
V2_N, V2_CAP, V2_HALF_N = 10, 3, 5
GOLIVE_MONTHS = ("2026-11", "2026-12")  # formed at go-live as if on time (purchase after their newest model)
MAX_MODEL_AGE = 45                         # days: an older newest model leaves the company out of a live formation
JOURNAL = os.environ.get("LB_JOURNAL_DIR") or os.path.join(HERE, "live", "liquiditybulls")
PICK_COLS = ["month", "formed_on", "basis", "companies", "models_in_month", "newest_model", "oldest_model", "bulls",
             "picks (ticker:sector:eps_growth:composite:model_date)"]
NAV_COLS = ["date", "invested", "liquidity", "trend_up", "month", "book_return", "strategy_return", "nav", "cash_rate",
            "stops", "recorded_at"]
REV_COLS = ["date", "recorded", "recomputed", "found_at"]
BAND = 0.0025
COST = 0.001


def r6(x):
    return None if x is None else round(x, 7)


# ---------------------------------------------------------------- stage 1: the engine
def compute(out):
    with contextlib.redirect_stdout(io.StringIO()):
        import net_liquidity_gate as G
    SM, NLS = G.SM, G.NLS
    DG, RS, B, P, X = G.DG, G.RS, G.B, G.P, G.X
    DAYS, NDAYS, MONTHS = G.DAYS, G.NDAYS, G.MONTHS
    u68 = RS.ALL68
    W = G.bull_book(u68)
    rb = RS.daily(W, "FIX10")
    books = {"strategy": G.gate(rb, "trend"), "liquidity_only": G.gate(rb, "daily"),
             "trend_only": G.gate(rb, "trendonly"), "bulls_always": rb,
             "equal": RS.daily({m: RS.equal(m, u68) for m in MONTHS}, "FIX10"), "spy": P.SPY}
    sets = {}
    for un, u in G.UNIVERSES:
        if un == "All 68":
            continue
        r0 = RS.daily(G.bull_book(u), "FIX10")
        sets[un] = {"strategy": G.gate(r0, "trend"), "bulls_always": r0}

    # the SPY trend, on the total-return index the backtest used, and SPY's printed close for display
    sd, sv = G.SPY_LV
    closes, _ = B.rt.fetch_prices("SPY")
    tr = {}
    for i in range(max(199, len(sd) - 560), len(sd)):
        tr[sd[i]] = {"tr": sv[i], "ma200": statistics.fmean(sv[i - 199:i + 1]), "close": closes.get(sd[i])}

    # net liquidity on SPY's days
    SPYD = NLS.SPYD
    i0 = max(SM.FIRST, len(SPYD) - 560)
    liq = [{"date": SPYD[i], "level": NLS.NLD[i], "ma": SM.MA[i], "c20": SM.chg(i, 20), "state": SM.CANDS["BAND25"][i]}
           for i in range(i0, len(SPYD))]
    i = len(SPYD) - 1
    leave = statistics.fmean(NLS.NLD[i - 99:i - 79])
    weeks = [{"wed": d, "usable": u, "ta": NLS.TA[d], "tga": NLS.TGA[d], "rrp": NLS.RRP[d], "net": n}
             for d, u, n in zip(NLS.NL_DATES[-14:], NLS.NL_USE[-14:], NLS.NL[-14:])]
    reg_spells = [[s, SPYD[a], SPYD[b]] for s, a, b in SM.spells(SM.CANDS["BAND25"], bisect.bisect_left(SPYD, "2008-01-01"))]

    # the monthly bullish sets (the models' own label, read from each month's first model)
    monthly = []
    for m in MONTHS:
        rows = NLS.MEAS[m]
        p = NLS.bull_pick(rows, DG.listed(m, u68), "LABEL") or {}
        monthly.append({"month": m, "decision": DG.DEC[m], "entry": B.ENTRY[m], "listed": len(DG.listed(m, u68)),
                        "names": sorted(p), "fund": {t: rows[t]["FUND"] for t in p if t in rows},
                        "as_of": {t: rows[t]["as_of"] for t in p if t in rows}})
    # the formations after the engine's last month (its cutoff is 2026-10): live only, never in the backtest
    live_sets = []
    for m in sorted(NLS.MEAS):
        if m <= MONTHS[-1]:
            continue
        rows = NLS.MEAS[m]
        names = sorted(t for t in u68 if t in rows)
        p = NLS.bull_pick(rows, names, "LABEL") or {}
        live_sets.append({"month": m, "decision": None, "entry": None, "listed": len(names), "names": sorted(p),
                          "fund": {t: rows[t]["FUND"] for t in p}, "as_of": {t: rows[t]["as_of"] for t in p}, "live": True})
    last3 = (monthly + live_sets)[-3:]
    wts = {}
    for x in last3:
        for t in x["names"]:
            wts[t] = wts.get(t, 0) + 1 / len(x["names"]) / len(last3)
    book_now = {"months": [x["month"] for x in last3], "weights": wts}

    # today's label, from each stock's latest model
    last = DAYS[-1]
    d_now = next(x for x in (G.RG.plus(last, k) for k in range(1, 8)) if datetime.date.fromisoformat(x).weekday() < 5)
    hist = {}
    for r_ in sorted(X.R, key=lambda r_: r_["as_of"]):
        hist.setdefault(r_["ticker"], []).append(r_["as_of"])
    rows_now = {}
    for t in u68:
        if not DG.level_before(t, d_now):
            continue
        ds_ = [x for x in hist.get(t, []) if x < d_now]
        if ds_:
            mt = NLS.load_metrics(t, ds_[-1])
            rows_now[t] = {"fund": mt["FUND"], "adj": mt["ADJ"], "fev": mt["FEV"], "as_of": ds_[-1]}

    raw = {"days": DAYS, "books": {k: [r6(x) for x in v] for k, v in books.items()},
           "sets": {un: {k: [r6(x) for x in v] for k, v in d.items()} for un, d in sets.items()},
           "frac": {k: G.FRAC[k] for k in ("trend", "daily", "trendonly")},
           "liq_state": G.STATE_D, "trend_up": G.TREND, "cash": [r6(x) for x in G.CASH],
           "spy_trend": tr, "liq": liq, "leave": leave, "need": leave + 5 * BAND * SM.MA[i], "weeks": weeks,
           "reg_spells": reg_spells, "ff_last": [G.FF_D[-1], G.FF_V[-1]], "monthly": monthly, "live_sets": live_sets, "book_now": book_now,
           "rows_now": rows_now, "d_now": d_now, "label_cut": NLS.LABEL_CUT, "universe": sorted(u68)}
    os.makedirs(out, exist_ok=True)
    with open(os.path.join(out, "raw.json"), "w") as fh:
        json.dump(raw, fh)
    print("raw.json written:", DAYS[0], "to", DAYS[-1], "| months", MONTHS[0], "to", MONTHS[-1])


# ---------------------------------------------------------------- the live journal (v2): files
def read_csv(path):
    if not os.path.exists(path):
        return []
    with open(path, newline="") as fh:
        return list(csv.DictReader(l for l in fh if not l.startswith("#")))


def append_csv(path, cols, rows, note=None):
    """Append rows (dicts) to a CSV, writing the header (and a note) when the file is new. Never rewrites a line."""
    if not rows and os.path.exists(path):
        return
    new = not os.path.exists(path)
    with open(path, "a", newline="") as fh:
        if new and note:
            fh.write("".join(f"# {x}\n" for x in note))
        w = csv.DictWriter(fh, fieldnames=cols)
        if new:
            w.writeheader()
        for r_ in rows:
            w.writerow({k: r_.get(k, "") for k in cols})


def read_picks(jdir):
    """{month: frozen set} from picks.csv."""
    out = {}
    for r_ in read_csv(os.path.join(jdir, "picks.csv")):
        names, sec, eps, fund, asof = [], {}, {}, {}, {}
        for x in r_[PICK_COLS[-1]].split():
            t, sc, g, f, a = x.split(":")
            names.append(t)
            sec[t], eps[t], fund[t], asof[t] = sc, (None if g == "" else float(g)), float(f), a
        out[r_["month"]] = {"month": r_["month"], "formed_on": r_["formed_on"], "basis": r_["basis"],
                            "listed": int(r_["companies"]), "in_month": int(r_["models_in_month"]), "newest": r_["newest_model"],
                            "oldest": r_["oldest_model"], "bulls": int(r_["bulls"]), "names": names, "sector": sec,
                            "eps": eps, "fund": fund, "as_of": asof}
    return out


PICKS_NOTE = ["LiquidityBulls v2: each month's ten picks, frozen when formed (append-only; never edit a line).",
              "formed_on: the market date of the run that formed the set (the go-live sets 2026-11 and 2026-12 were formed on",
              "2026-12-27 as if on time). basis: the book buys at the close of the first trading day after this date.",
              "eps_growth: latest-quarter EPS growth as a fraction (capped at 3 = +300%); composite: the model's fundamental composite."]
NAV_NOTE = ["LiquidityBulls v2 live journal from 2026-12-28 (append-only; a recorded day is never changed: a later",
            "recomputation that differs goes to revisions.csv). Returns are fractions after costs; nav starts at 100 at the",
            "close before the first live day. invested: 1 if both filters were UP at the previous close."]


# ---------------------------------------------------------------- stage 1, version 2.0
def compute_v2(out):
    os.environ["RETRO_UNIVERSE"] = "wide182"
    os.environ["RETRO_FORM"] = "first7"
    with contextlib.redirect_stdout(io.StringIO()):
        import net_liquidity_gate as G
        import pattern_search_24 as PS
    SM, NLS = G.SM, G.NLS
    DG, RS, B, P, X, RG = G.DG, G.RS, G.B, G.P, G.X, G.RG
    DAYS, NDAYS, MONTHS = G.DAYS, G.NDAYS, G.MONTHS
    ALL = tuple(sorted(B.TICKERS))
    MORE = tuple(sorted(X.MORE))
    OLD = tuple(t for t in ALL if t not in MORE)
    assert len(ALL) == 182 and len(MORE) == 114 and B.FIRST7
    SECTOR = RG.SECTOR_OF
    meas = NLS.MEAS
    cache = {}

    def eps(m, t, as_of=None):
        """Latest-quarter EPS growth on the model's as-of date (pattern_search_24's reading)."""
        if as_of is None and (m, t) in PS.ROWS:
            return PS.ROWS[(m, t)].get("eps_q_g")
        k = (t, as_of or meas[m][t]["as_of"])
        if k not in cache:
            try:
                cache[k] = PS.features(t, {"as_of": k[1]}).get("eps_q_g")
            except Exception:                                   # no reading: ranks last
                cache[k] = None
        return cache[k]

    def rank_pick(rows, names, score, n=V2_N, cap=V2_CAP):
        """The v2 pick from {ticker: metrics} rows: bulls by EPS growth, at most `cap` per sector, up to n names."""
        names = [t for t in names if t in rows]
        bulls = [t for t in names if rows[t]["FUND"] >= NLS.LABEL_CUT]
        if len(bulls) < 3:
            return NLS.bull_pick(rows, names, "LABEL") or {}
        ranked = sorted(bulls, key=lambda t: (score[t] is None, -(score[t] or 0), -rows[t]["FUND"], t))
        chosen, cnt = [], {}
        for t in ranked:
            if cap and cnt.get(SECTOR[t], 0) >= cap:
                continue
            chosen.append(t)
            cnt[SECTOR[t]] = cnt.get(SECTOR[t], 0) + 1
            if len(chosen) == n:
                break
        return {t: 1 / len(chosen) for t in chosen}

    def pick(m, u, n=V2_N, cap=V2_CAP):
        names = DG.listed(m, u)
        return rank_pick(meas[m], names, {t: eps(m, t) for t in names if t in meas[m]}, n, cap)

    def book(u, n=V2_N, cap=V2_CAP):
        return DG.cohorts({m: pick(m, u, n, cap) for m in MONTHS}, u, 3)

    rb = RS.daily(book(ALL), "FIX10")
    ab = RS.daily(G.bull_book(ALL), "FIX10")
    books = {"strategy": G.gate(rb, "trend"), "liquidity_only": G.gate(rb, "daily"), "trend_only": G.gate(rb, "trendonly"),
             "bulls_always": rb, "all_bulls": G.gate(ab, "trend"),
             "equal": RS.daily({m: RS.equal(m, ALL) for m in MONTHS}, "FIX10"), "spy": P.SPY}
    sets = {}
    for un, u, n in (("A", ALL[0::2], V2_HALF_N), ("B", ALL[1::2], V2_HALF_N), ("NEW114", MORE, V2_N), ("OLD68", OLD, V2_N)):
        r0 = RS.daily(book(u, n), "FIX10")
        sets[un] = {"strategy": G.gate(r0, "trend"), "bulls_always": r0}
    print("books", flush=True)

    # the cap test (BULL_SELECTION_182.md 7.2)
    unc = RS.daily(book(ALL, V2_N, None), "FIX10")
    captest = {"W182|CAP3|ungated": rb, "W182|CAP3|both": books["strategy"], "W182|EPSG|ungated": unc,
               "W182|EPSG|both": G.gate(unc, "trend"), "W182|ALL|ungated": ab, "W182|ALL|both": books["all_bulls"]}
    for un in ("A", "B"):
        u = ALL[0::2] if un == "A" else ALL[1::2]
        captest[f"{un}|CAP3|both"] = sets[un]["strategy"]
        captest[f"{un}|ALL|both"] = G.gate(RS.daily(G.bull_book(u), "FIX10"), "trend")
    top_sector = {}
    for m in MONTHS:
        for lab, cap in (("cap3", V2_CAP), ("uncapped", None)):
            p = pick(m, ALL, V2_N, cap)
            cnt = {}
            for t in p:
                cnt[SECTOR[t]] = cnt.get(SECTOR[t], 0) + 1
            top_sector.setdefault(lab, {})[m] = max(cnt.values()) / len(p) if p else 0

    # the SPY trend, on the total-return index the backtest used, and SPY's printed close for display
    sd, sv = G.SPY_LV
    closes, _ = B.rt.fetch_prices("SPY")
    tr = {}
    for i in range(max(199, len(sd) - 560), len(sd)):
        tr[sd[i]] = {"tr": sv[i], "ma200": statistics.fmean(sv[i - 199:i + 1]), "close": closes.get(sd[i])}
    SPYD = NLS.SPYD
    i0 = max(SM.FIRST, len(SPYD) - 560)
    liq = [{"date": SPYD[i], "level": NLS.NLD[i], "ma": SM.MA[i], "c20": SM.chg(i, 20), "state": SM.CANDS["BAND25"][i]}
           for i in range(i0, len(SPYD))]
    i = len(SPYD) - 1
    leave = statistics.fmean(NLS.NLD[i - 99:i - 79])
    weeks = [{"wed": d, "usable": u, "ta": NLS.TA[d], "tga": NLS.TGA[d], "rrp": NLS.RRP[d], "net": n}
             for d, u, n in zip(NLS.NL_DATES[-14:], NLS.NL_USE[-14:], NLS.NL[-14:])]
    reg_spells = [[s_, SPYD[a], SPYD[b]] for s_, a, b in SM.spells(SM.CANDS["BAND25"], bisect.bisect_left(SPYD, "2008-01-01"))]

    def set_row(m, p, live=False):
        rows = meas[m]
        return {"month": m, "decision": None if live else DG.DEC[m], "entry": None if live else B.ENTRY[m],
                "listed": len(DG.listed(m, ALL)), "bulls": sum(rows[t]["FUND"] >= NLS.LABEL_CUT for t in DG.listed(m, ALL) if t in rows),
                "names": sorted(p, key=lambda t: (eps(m, t) is None, -(eps(m, t) or 0), t)), "fund": {t: rows[t]["FUND"] for t in p},
                "eps": {t: r6(eps(m, t)) for t in p}, "sector": {t: SECTOR[t] for t in p},
                "as_of": {t: rows[t]["as_of"] for t in p}, **({"live": True} if live else {})}
    monthly = [set_row(m, pick(m, ALL)) for m in MONTHS]
    live_sets = [set_row(m, pick(m, ALL), True) for m in sorted(meas) if m > MONTHS[-1]]
    last3 = (monthly + live_sets)[-3:]
    wts = {}
    for x in last3:
        for t in x["names"]:
            wts[t] = wts.get(t, 0) + 1 / len(x["names"]) / len(last3)
    book_now = {"months": [x["month"] for x in last3], "weights": wts}

    # today: each series' latest model, and the pick it would make
    last = DAYS[-1]
    d_now = next(x for x in (G.RG.plus(last, k) for k in range(1, 8)) if datetime.date.fromisoformat(x).weekday() < 5)
    hist = {}
    for r_ in sorted(X.R, key=lambda r_: r_["as_of"]):
        hist.setdefault(r_["ticker"], []).append(r_["as_of"])
    rows_now, sc_now = {}, {}
    for t in ALL:
        if not DG.level_before(t, d_now):
            continue
        ds_ = [x for x in hist.get(t, []) if x < d_now]
        if ds_:
            mt = NLS.load_metrics(t, ds_[-1])
            sc_now[t] = eps(None, t, ds_[-1])
            rows_now[t] = {"fund": mt["FUND"], "adj": mt["ADJ"], "fev": mt["FEV"], "as_of": ds_[-1], "eps": r6(sc_now[t]),
                           "sector": SECTOR[t]}
    picks_today = sorted(rank_pick({t: {"FUND": v_["fund"], "ADJ": v_["adj"]} for t, v_ in rows_now.items()},
                                   list(rows_now), sc_now), key=lambda t: (sc_now[t] is None, -(sc_now[t] or 0), t))

    # ---- the live journal: frozen monthly picks and the live book from the first live day ----
    os.makedirs(JOURNAL, exist_ok=True)
    frozen = read_picks(JOURNAL)
    D8 = lambda d: datetime.date.fromisoformat(d)  # noqa: E731

    def form(m, formed_on, golive):
        """A live formation: each company's latest model dated by the 7th (at most MAX_MODEL_AGE days old), v2's rule."""
        cutoff = f"{m}-07"
        rows, sc, asofs = {}, {}, {}
        for t in ALL:
            ds_ = [x for x in hist.get(t, []) if x <= cutoff]
            if not ds_ or (D8(cutoff) - D8(ds_[-1])).days > MAX_MODEL_AGE or not DG.level_before(t, RG.plus(cutoff, 1)):
                continue
            mt = NLS.load_metrics(t, ds_[-1])
            rows[t], sc[t], asofs[t] = {"FUND": mt["FUND"], "ADJ": mt["ADJ"]}, eps(None, t, ds_[-1]), ds_[-1]
        if len(rows) < 3:
            return None
        p = rank_pick(rows, list(rows), sc)
        names = sorted(p, key=lambda t: (sc[t] is None, -(sc[t] or 0), t))
        amax = max(asofs.values())
        return {"month": m, "formed_on": formed_on, "basis": amax if golive else max(amax, formed_on), "listed": len(rows),
                "in_month": sum(a[:7] == m for a in asofs.values()), "newest": amax, "oldest": min(asofs.values()),
                "bulls": sum(rows[t]["FUND"] >= NLS.LABEL_CUT for t in rows), "names": names,
                "sector": {t: SECTOR[t] for t in names}, "eps": {t: sc[t] for t in names},
                "fund": {t: rows[t]["FUND"] for t in names}, "as_of": {t: asofs[t] for t in names}}

    added = []
    mm = GOLIVE_MONTHS[0]
    while mm <= last[:7]:
        if mm not in frozen and (mm in GOLIVE_MONTHS or last >= f"{mm}-08"):
            x = form(mm, "2026-12-27" if mm in GOLIVE_MONTHS else last, mm in GOLIVE_MONTHS)
            if x:
                frozen[mm] = x
                added.append(x)
        y_, m_ = divmod(int(mm[:4]) * 12 + int(mm[5:]), 12)
        mm = f"{y_:04d}-{m_ + 1:02d}"
    fmt_g = lambda g: "" if g is None else f"{g:.6g}"  # noqa: E731
    append_csv(os.path.join(JOURNAL, "picks.csv"), PICK_COLS,
               [{"month": x["month"], "formed_on": x["formed_on"], "basis": x["basis"], "companies": x["listed"],
                 "models_in_month": x["in_month"], "newest_model": x["newest"], "oldest_model": x["oldest"], "bulls": x["bulls"],
                 PICK_COLS[-1]: " ".join(f"{t}:{x['sector'][t]}:{fmt_g(x['eps'][t])}:{x['fund'][t]:.4g}:{x['as_of'][t]}"
                                         for t in x["names"])} for x in added], PICKS_NOTE)

    # the month sequence: the engine's last two formations, then the frozen live ones (each bought after its basis date)
    seq = [(m, {t: 1 / len(pk) for t in pk}, B.ENTRY[m]) for m, pk in ((m, pick(m, ALL)) for m in MONTHS[-2:])]
    for m in sorted(frozen):
        x = frozen[m]
        k = bisect.bisect_right(DAYS, x["basis"])
        seq.append((m, {t: 1 / len(x["names"]) for t in x["names"]}, DAYS[k] if k < NDAYS else None))
    W = []
    for wi in range(2, len(seq)):
        m, _, entry = seq[wi]
        if entry is None:
            break
        w = {}
        for _, p, _ in seq[wi - 2:wi + 1]:
            for t, x in p.items():
                if DG.level_before(t, RG.plus(entry, 1)):
                    w[t] = w.get(t, 0) + x / 3
        tot = sum(w.values())
        W.append((m, entry, {t: x / tot for t, x in w.items()}))
    LV, CL = RS.CR.LEVEL, {}
    jl = bisect.bisect_left(DAYS, LIVE_FROM_V2)
    first_live = DAYS[jl] if jl < NDAYS else DAYS[-1]
    s0 = max([wi for wi, (_, e, _) in enumerate(W) if e < first_live] or [0])
    book, stops, month_of, holdings = [0.0] * NDAYS, [[] for _ in range(NDAYS)], [None] * NDAYS, []
    prev = {}
    for wi in range(s0, len(W)):
        m, entry, w = W[wi]
        e = DAYS.index(entry)
        end = DAYS.index(W[wi + 1][1]) if wi + 1 < len(W) else NDAYS - 1
        total, cost = [0.0] * (end - e + 1), [0.0] * (end - e + 1)
        snap = []
        for t, x in w.items():
            L = LV[t]
            held, val, order, out_day = True, x, False, None
            total[0] += val
            for k, j in enumerate(range(e + 1, end + 1), start=1):
                if held:
                    val *= L[j] / L[j - 1]
                if order:
                    held, order, out_day = False, False, DAYS[j]
                    cost[k] += COST * 2 / len(w)
                    stops[j].append(t)
                elif held:
                    order = L[j] / L[e] - 1 <= -0.10
                total[k] += val
            if wi == len(W) - 1:
                if t not in CL:
                    CL[t] = B.rt.fetch_prices(t)[0]
                c0 = CL[t].get(entry)
                snap.append({"ticker": t, "weight": x, "entry": entry, "entry_close": c0, "stop_price": c0 * 0.9 if c0 else None,
                             "move": val / x - 1, "sector": SECTOR[t],
                             "status": "held" if held and not order else
                             ("stop hit; sells at the next close" if held else f"stopped {out_day}")})
        turn = sum(abs(w.get(t, 0) - prev.get(t, 0)) for t in set(w) | set(prev)) if prev else 1.0
        for k in range(1, len(total)):
            book[e + k] = total[k] / total[k - 1] - 1 - cost[k] - (COST * turn if k == 1 else 0.0)
            month_of[e + k] = m
        prev = w
        if wi == len(W) - 1:
            holdings = sorted(snap, key=lambda z: (-z["weight"], z["ticker"]))
    f, cash = G.FRAC["trend"], G.CASH
    live = {"jdir": JOURNAL, "from": LIVE_FROM_V2, "days": DAYS[jl:], "book": book[jl:],
            "strategy": [f[j] * book[j] + (1 - f[j]) * cash[j] - COST * abs(f[j] - f[j - 1]) for j in range(jl, NDAYS)],
            "f": f[jl:], "cash": cash[jl:], "liq": [G.STATE_D[j - 1] for j in range(jl, NDAYS)],
            "trend": [bool(G.TREND[j - 1]) for j in range(jl, NDAYS)], "month": month_of[jl:], "stops": stops[jl:],
            "ff": [G.FF_V[bisect.bisect_right(G.FF_D, DAYS[j - 1]) - 1] for j in range(jl, NDAYS)],
            "holdings": holdings, "book_month": W[-1][0], "book_entry": W[-1][1], "added": [x["month"] for x in added]}
    lm = sorted(hist[t][-1] for t in ALL if hist.get(t))
    models = {"newest": lm[-1], "oldest": lm[0], "fresh14": sum(1 for a in lm if (D8(last) - D8(a)).days <= 14), "n": len(lm)}
    ent = {m: e_ for m, _, e_ in seq}
    live_sets = []
    for m in sorted(frozen):
        x = dict(frozen[m], live=True, decision=None, entry=ent.get(m))
        x["eps"] = {t: r6(g) for t, g in x["eps"].items()}
        live_sets.append(x)
    last3 = (monthly + live_sets)[-3:]
    wts = {}
    for x in last3:
        for t in x["names"]:
            wts[t] = wts.get(t, 0) + 1 / len(x["names"]) / len(last3)
    book_now = {"months": [x["month"] for x in last3], "weights": wts}

    rr = lambda d: {k: [r6(x) for x in v] for k, v in d.items()}
    raw = {"version": "v2", "live_from": LIVE_FROM_V2, "days": DAYS, "books": rr(books), "sets": {un: rr(d) for un, d in sets.items()},
           "captest": rr(captest), "top_sector": top_sector,
           "frac": {k: G.FRAC[k] for k in ("trend", "daily", "trendonly")},
           "liq_state": G.STATE_D, "trend_up": G.TREND, "cash": [r6(x) for x in G.CASH],
           "spy_trend": tr, "liq": liq, "leave": leave, "need": leave + 5 * BAND * SM.MA[i], "weeks": weeks,
           "reg_spells": reg_spells, "ff_last": [G.FF_D[-1], G.FF_V[-1]], "monthly": monthly, "live_sets": live_sets,
           "book_now": book_now, "rows_now": rows_now, "picks_today": picks_today, "d_now": d_now,
           "live": {k: ([r6(x) for x in v] if k in ("book", "strategy", "cash") else v) for k, v in live.items()},
           "models": models,
           "label_cut": NLS.LABEL_CUT, "universe": list(ALL), "sector_of": {t: SECTOR[t] for t in ALL}}
    os.makedirs(out, exist_ok=True)
    with open(os.path.join(out, "raw.json"), "w") as fh:
        json.dump(raw, fh)
    print("raw.json written (v2):", DAYS[0], "to", DAYS[-1], "| months", MONTHS[0], "to", MONTHS[-1])


def journal(R):
    """Append the run's new live days to nav.csv (append-only) and log differences on recorded days in revisions.csv.
    A day is recorded only once its close is final (after 16:30 New York time on that day)."""
    import zoneinfo
    L = R["live"]
    path, rpath = os.path.join(L["jdir"], "nav.csv"), os.path.join(L["jdir"], "revisions.csv")
    rows = read_csv(path)
    rec = {r_["date"]: r_ for r_ in rows}
    ny = datetime.datetime.now(zoneinfo.ZoneInfo("America/New_York"))
    final = lambda d: d < ny.date().isoformat() or (d == ny.date().isoformat() and ny.hour * 60 + ny.minute >= 990)  # noqa: E731
    stamp = datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%MZ")
    nav = float(rows[-1]["nav"]) if rows else 100.0
    last_rec = rows[-1]["date"] if rows else ""
    new, revs = [], []
    for i, d in enumerate(L["days"]):
        x = L["strategy"][i]
        if d in rec:
            if abs(float(rec[d]["strategy_return"]) - x) > 5e-5:
                revs.append({"date": d, "recorded": rec[d]["strategy_return"], "recomputed": f"{x:.7f}", "found_at": stamp})
            continue
        if d <= last_rec or not final(d):
            continue
        nav *= 1 + x
        new.append({"date": d, "invested": int(L["f"][i]), "liquidity": L["liq"][i], "trend_up": int(L["trend"][i]),
                    "month": L["month"][i] or "", "book_return": f"{L['book'][i]:.7f}", "strategy_return": f"{x:.7f}",
                    "nav": f"{nav:.4f}", "cash_rate": L["ff"][i], "stops": " ".join(L["stops"][i]), "recorded_at": stamp})
    append_csv(path, NAV_COLS, new, NAV_NOTE)
    append_csv(rpath, REV_COLS, revs, ["Recorded live days whose recomputation differs by more than 0.5 bp. The record keeps",
                                        "the recorded value; these lines only document the difference."])
    rows = read_csv(path)
    return {"rows": rows, "ret": {r_["date"]: float(r_["strategy_return"]) for r_ in rows}, "new": len(new), "revisions": len(revs)}


# ---------------------------------------------------------------- stage 2: the state
def assemble(out):
    R = json.load(open(os.path.join(out, "raw.json")))
    D = R["days"]
    N = len(D)
    BK = R["books"]
    F = R["frac"]["trend"]
    S = BK["strategy"]
    LJ = journal(R) if R.get("live") else None
    if LJ:                                   # the recorded live days replace the backtest's from the first live day
        pos = {d: j for j, d in enumerate(D)}
        for d, x in LJ["ret"].items():
            if d in pos:
                S[pos[d]] = x

    def seg(r, lo=None, hi=None):
        """Daily returns of days in (lo, hi]: lo and hi are dates; lo is the close the period starts from."""
        return [x for d, x in zip(D[1:], r[1:]) if (lo is None or d > lo) and (hi is None or d <= hi)]

    def cum(xs):
        return math.prod(1 + x for x in xs) - 1

    def stats(r, lo=None, hi=None, f=None):
        xs = seg(r, lo, hi)
        ds = [d for d in D[1:] if (lo is None or d > lo) and (hi is None or d <= hi)]
        v, pk, mdd, ulc, run, longest = 1.0, 1.0, 0.0, 0.0, 0, 0
        for x in xs:
            v *= 1 + x
            pk = max(pk, v)
            dd = v / pk - 1
            mdd = min(mdd, dd)
            ulc += dd * dd
            run = run + 1 if dd < 0 else 0
            longest = max(longest, run)
        yrs = len(xs) / 252
        ann = v ** (1 / yrs) - 1
        mu, sd = statistics.fmean(xs), statistics.pstdev(xs)
        down = math.sqrt(statistics.fmean(min(x, 0) ** 2 for x in xs))
        years, months = {}, {}
        for d, x in zip(ds, xs):
            years[d[:4]] = years.get(d[:4], 1.0) * (1 + x)
            months[d[:7]] = months.get(d[:7], 1.0) * (1 + x)
        full_years = {y: g - 1 for y, g in years.items() if y < D[-1][:4]}
        wm = min(months, key=months.get)
        out_ = {"ann": ann * 100, "vol": sd * math.sqrt(252) * 100, "sharpe": mu / sd * math.sqrt(252),
                "sortino": mu / down * math.sqrt(252), "maxdd": mdd * 100, "calmar": ann / -mdd if mdd < 0 else None,
                "ulcer": math.sqrt(ulc / len(xs)) * 100, "under_days": longest,
                "worst_month": [wm, (months[wm] - 1) * 100],
                "pos_years": [sum(1 for g in full_years.values() if g > 0), len(full_years)],
                "worst_year": min(([y, g * 100] for y, g in full_years.items()), key=lambda z: z[1]) if full_years else None,
                "total": (v - 1) * 100, "from": ds[0], "to": ds[-1]}
        if f is not None:
            js = [j for j in range(1, N) if (lo is None or D[j] > lo) and (hi is None or D[j] <= hi)]
            out_["invested"] = statistics.fmean(f[j] for j in js) * 100
        return out_

    last = D[-1]
    y0 = f"{int(last[:4]) - 1}-12-31"
    q_start = {1: "01", 2: "04", 3: "07", 4: "10"}[(int(last[5:7]) - 1) // 3 + 1]
    m_prev = (datetime.date.fromisoformat(last[:8] + "01") - datetime.timedelta(days=1)).isoformat()
    q_prev = (datetime.date.fromisoformat(f"{last[:4]}-{q_start}-01") - datetime.timedelta(days=1)).isoformat()
    l12 = f"{int(last[:4]) - 1}{last[4:]}"
    live_from = R.get("live_from", LIVE_FROM)
    live_lo = max(d for d in D if d < live_from)
    periods = [("MTD", m_prev, f"since {last[:8]}01"), ("QTD", q_prev, f"since {last[:4]}-{q_start}-01"),
               ("YTD", y0, f"since {last[:4]}-01-01"), ("Last 12 months", l12, f"since {l12}"),
               ("Since live signals", live_lo, f"first live day {live_from}"), ("Since inception", None, f"since {D[0]}")]
    perf = []
    for lab, lo, note in periods:
        row = {"label": lab, "start": lo, "note": note}
        for k in ("strategy", "spy", "bulls_always", "liquidity_only", "trend_only", "equal", "all_bulls"):
            if k in BK:
                row[k] = cum(seg(BK[k], lo)) * 100
        inv_ = [F[j] for j in range(1, N) if lo and D[j] > lo]
        if inv_:
            row["invested"] = statistics.fmean(inv_) * 100
        perf.append(row)
    v, pk = 1.0, 1.0
    for x in S[1:]:
        v *= 1 + x
        pk = max(pk, v)
    dd_now = (v / pk - 1) * 100

    ERAS = (("2008-2026", None, None), ("2017-2026", "2016-12-31", None), ("2008-2016", None, "2016-12-31"),
            ("2017-2021", "2016-12-31", "2021-12-31"), ("2022-2026", "2021-12-31", None), ("2019-2026", "2018-12-31", None),
            ("2008-2018", None, "2018-12-31"))
    fk = {"strategy": "trend", "liquidity_only": "daily", "trend_only": "trendonly"}
    st = {era: {k: stats(BK[k], lo, hi, R["frac"][fk[k]] if k in fk else None) for k in BK} for era, lo, hi in ERAS}
    sets = {un: {era: {k: stats(v_[k], lo, hi) for k in v_} for era, lo, hi in ERAS} for un, v_ in R["sets"].items()}

    years = {}
    for k in BK:
        g = {}
        for d, x in zip(D[1:], BK[k][1:]):
            g[d[:4]] = g.get(d[:4], 1.0) * (1 + x)
        years[k] = {y: (v_ - 1) * 100 for y, v_ in g.items()}
    inv_y = {}
    for j in range(1, N):
        inv_y.setdefault(D[j][:4], []).append(F[j])
    inv_y = {y: statistics.fmean(v_) * 100 for y, v_ in inv_y.items()}
    monthly_ret = {}
    for d, x in zip(D[1:], S[1:]):
        monthly_ret[d[:7]] = monthly_ret.get(d[:7], 1.0) * (1 + x)
    monthly_ret = {k: (v_ - 1) * 100 for k, v_ in monthly_ret.items()}

    # curves: weekly from 2008, daily for the last 12 months
    def path(r):
        v_, pk_, o = 1.0, 1.0, []
        for j, x in enumerate(r):
            v_ *= 1 + (x if j else 0.0)
            pk_ = max(pk_, v_)
            o.append((v_, v_ / pk_ - 1))
        return o
    PTH = {k: path(BK[k]) for k in ("strategy", "spy", "bulls_always", "liquidity_only", "trend_only", "all_bulls") if k in BK}
    wk = [datetime.date.fromisoformat(x).isocalendar()[:2] for x in D]
    keep = [j for j in range(N) if j == N - 1 or wk[j] != wk[j + 1]]
    curve = {"dates": [D[j] for j in keep], "inv": [F[j + 1] if j + 1 < N else F[j] for j in keep]}
    for k, p in PTH.items():
        curve[k] = [round((p[j][0] - 1) * 100, 2) for j in keep]
        curve[k + "_dd"] = [round(p[j][1] * 100, 2) for j in keep]
    j12 = next(j for j in range(N) if D[j] >= l12)
    d1y = {"dates": D[j12:], "inv": [F[j + 1] if j + 1 < N else F[j] for j in range(j12, N)]}
    for k in ("strategy", "spy", "bulls_always"):
        base = PTH[k][j12][0]
        d1y[k] = [round((PTH[k][j][0] / base - 1) * 100, 3) for j in range(j12, N)]

    # trades: each spell in the market
    LQ, TU = R["liq_state"], R["trend_up"]
    trades = []
    j = 1
    mon = R["monthly"]
    ent = [m["entry"] for m in mon]
    while j < N:
        if F[j] == 1 and F[j - 1] == 0:
            j0 = j
            while j < N and F[j] == 1:
                j += 1
            j1 = j                                       # first day out (or N)
            a, b = D[j0 - 1], (D[j1 - 1] if j1 < N else None)
            xs = S[j0:j1]
            g = math.prod(1 + x for x in xs) * ((1 - COST) if j1 < N else 1.0) - 1
            v_, pk_, mdd_ = 1.0, 1.0, 0.0
            for x in xs:
                v_ *= 1 + x
                pk_ = max(pk_, v_)
                mdd_ = min(mdd_, v_ / pk_ - 1)
            sp = math.prod(1 + x for x in BK["spy"][j0:j1]) - 1
            prev_l, prev_t = (LQ[j0 - 2], TU[j0 - 2]) if j0 >= 2 else (None, None)
            why_in = ("Both turned on" if prev_l != "UP" and not prev_t else
                      "Liquidity regime turned UP" if prev_l != "UP" else "SPY back above its 200-day average")
            if j1 < N:
                lq, tu = LQ[j1 - 1], TU[j1 - 1]
                why_out = ("Both turned off" if lq != "UP" and not tu else
                           "Liquidity regime turned DOWN" if lq != "UP" else "SPY fell below its 200-day average")
            else:
                why_out = "Open"
            mi = bisect.bisect_right(ent, D[j0 - 1]) - 1
            m = mon[mi] if mi >= 0 else None
            trades.append({"entry": a, "exit": b, "days": j1 - j0, "ret": g * 100, "spy": sp * 100, "maxdd": mdd_ * 100,
                           "why_in": why_in, "why_out": why_out, "month": m["month"] if m else None,
                           "names": m["names"] if m else []})
        else:
            j += 1

    # SPY's worst drawdowns and the strategy over each
    def episodes(r, n):
        p = path(r)
        o, i, pk_i = [], 1, 1
        while i < N:
            if p[i][1] == 0:
                pk_i = i
                i += 1
                continue
            tr_i = i
            while i < N and p[i][1] < 0:
                if p[i][1] < p[tr_i][1]:
                    tr_i = i
                i += 1
            o.append((pk_i, tr_i, i if i < N else None, p[tr_i][1]))
        return sorted(o, key=lambda e: e[3])[:n]
    crashes = []
    for a, b, rec, depth in episodes(BK["spy"], 8):
        row = {"peak": D[a], "trough": D[b], "spy": depth * 100,
               "invested": statistics.fmean(F[j] for j in range(a + 1, b + 1)) * 100}
        for k in ("strategy", "bulls_always", "liquidity_only", "trend_only"):
            row[k] = cum(BK[k][a + 1:b + 1]) * 100
        crashes.append(row)
    own = [{"peak": D[a], "trough": D[b], "recovered": D[rec] if rec else None, "depth": d_ * 100,
            "spy": cum(BK["spy"][a + 1:b + 1]) * 100} for a, b, rec, d_ in episodes(S, 6)]

    # signals now
    liq = R["liq"]
    ln = liq[-1]
    since = next(s for s in reversed(R["reg_spells"]))[1]
    tr = R["spy_trend"]
    tdays = sorted(tr)
    tn = tr[tdays[-1]]
    t_state = tn["tr"] > tn["ma200"]
    t_since = tdays[-1]
    for d in reversed(tdays):
        if (tr[d]["tr"] > tr[d]["ma200"]) != t_state:
            break
        t_since = d
    on = F[-1] == 1                      # held on the last day (decided at the close before)
    on_next = ln["state"] == "UP" and t_state       # the decision at the last close, for the next day
    last_trade = trades[-1] if trades else None
    bulls_now = sorted(([t, v_["fund"], v_["as_of"]] for t, v_ in R["rows_now"].items() if v_["fund"] >= R["label_cut"]),
                       key=lambda z: (-z[1], z[0]))
    model_asof = max(v_["as_of"] for v_ in R["rows_now"].values())
    book = sorted(R["book_now"]["weights"].items(), key=lambda z: (-z[1], z[0]))
    ff_d, ff_v = R["ff_last"]

    state = {
        "strategy": {"id": SID, "name": NAME, "live_from": live_from, "band": BAND * 100, "cost": COST * 100,
                     "version": R.get("version", "v1")},
        "asof": {"market": last, "next_day": R["d_now"], "h41_week": R["weeks"][-1]["wed"],
                 "h41_usable": R["weeks"][-1]["usable"], "models": model_asof, "ff": [ff_d, ff_v]},
        "signals": {
            "position": "IN" if on_next else "OUT", "held_today": on,
            "liquidity": {"state": ln["state"], "since": since, "c20": ln["c20"] * 100, "band": BAND * 100,
                          "level": ln["level"] / 1e6, "ma": ln["ma"] / 1e6, "need": R["need"] / 1e6,
                          "leave": R["leave"] / 1e6},
            "trend": {"state": "UP" if t_state else "DOWN", "since": t_since, "dist": (tn["tr"] / tn["ma200"] - 1) * 100,
                      "close": tn["close"]},
            "cash_rate": ff_v},
        "performance": {"periods": perf, "dd_now": dd_now},
        "stats": st, "sets": sets, "years": years, "invested_years": inv_y, "monthly": monthly_ret,
        "curve": curve, "d1y": d1y, "trades": trades, "last_trade": last_trade, "crashes": crashes, "own_dd": own,
        "indicators": {"weeks": R["weeks"],
                       "liq": [{"date": x["date"], "level": round(x["level"] / 1e6, 4), "ma": round(x["ma"] / 1e6, 4),
                                "c20": round(x["c20"] * 100, 3), "state": x["state"]} for x in liq[-505:]],
                       "trend": [{"date": d, "close": tr[d]["close"], "dist": round((tr[d]["tr"] / tr[d]["ma200"] - 1) * 100, 2)}
                                 for d in tdays[-505:]],
                       "reg_spells": [s for s in R["reg_spells"] if s[2] >= "2017-01-01"]},
        "universe": R["universe"], "label_cut": R["label_cut"], "sector_of": R.get("sector_of", {}),
        "picks_today": [[t, R["rows_now"][t].get("eps"), R["rows_now"][t]["fund"], R["rows_now"][t].get("sector")]
                        for t in R.get("picks_today", [])],
        "captest": {era: {k: stats(v_, lo, hi) for k, v_ in R.get("captest", {}).items()} for era, lo, hi in ERAS},
        "top_sector": {k: statistics.fmean(v_.values()) * 100 for k, v_ in R.get("top_sector", {}).items()},
        "bulls_now": bulls_now, "book_now": {"months": R["book_now"]["months"], "weights": book},
        "live": None if not LJ else {
            "from": R["live"]["from"], "jdir": R["live"]["jdir"], "days": len(LJ["rows"]),
            "invested_days": sum(int(r_["invested"]) for r_ in LJ["rows"]),
            "since": (float(LJ["rows"][-1]["nav"]) / 100 - 1) * 100 if LJ["rows"] else 0.0,
            "through": LJ["rows"][-1]["date"] if LJ["rows"] else None, "new": LJ["new"], "revisions": LJ["revisions"],
            "rows": LJ["rows"][-60:], "holdings": R["live"]["holdings"], "book_month": R["live"]["book_month"],
            "book_entry": R["live"]["book_entry"], "added": R["live"]["added"]},
        "models": R.get("models"),
        "monthly_sets": [{"month": m["month"], "entry": m["entry"], "n": len(m["names"]), "listed": m["listed"],
                          "bulls": m.get("bulls"), "names": m["names"], "eps": m.get("eps", {}), "sector": m.get("sector", {}),
                          "live": m.get("live", False), "formed_on": m.get("formed_on"), "in_month": m.get("in_month"),
                          "newest": m.get("newest"), "oldest": m.get("oldest")} for m in R["monthly"] + R.get("live_sets", [])],
    }
    with open(os.path.join(out, "state.json"), "w") as fh:
        json.dump(state, fh, separators=(",", ":"))

    with open(os.path.join(out, "trades.csv"), "w", newline="") as fh:
        w = csv.writer(fh)
        w.writerow(["entry_close", "exit_close", "days_held", "return_pct_after_costs", "spy_pct", "max_drawdown_pct",
                    "entry_reason", "exit_reason", "bull_set_month", "bull_set"])
        for t in trades:
            w.writerow([t["entry"], t["exit"] or "open", t["days"], f"{t['ret']:.2f}", f"{t['spy']:.2f}",
                        f"{t['maxdd']:.2f}", t["why_in"], t["why_out"], t["month"], " ".join(t["names"])])
    with open(os.path.join(out, "bull_sets.csv"), "w", newline="") as fh:
        w = csv.writer(fh)
        if R.get("version") == "v2":
            w.writerow(["month", "purchase_day", "listed", "bullish", "picked", "picks (ticker:sector:eps_growth_pct)"])
            for m in R["monthly"] + R.get("live_sets", []):
                w.writerow([m["month"], m["entry"] or "live", m["listed"], m["bulls"], len(m["names"]),
                            " ".join(f"{t}:{m['sector'][t]}:{'' if m['eps'][t] is None else round(m['eps'][t] * 100)}" for t in m["names"])])
        else:
            w.writerow(["month", "purchase_day", "listed", "bullish", "names"])
            for m in R["monthly"]:
                w.writerow([m["month"], m["entry"], m["listed"], len(m["names"]), " ".join(m["names"])])
    with open(os.path.join(out, "daily.csv"), "w", newline="") as fh:
        w = csv.writer(fh)
        w.writerow(["date", "invested", "liquidity_regime", "spy_above_200d", "strategy_return_pct", "strategy_index",
                    "spy_return_pct"])
        v_ = 100.0
        for j in range(1, N):
            v_ *= 1 + S[j]
            w.writerow([D[j], int(F[j]), LQ[j - 1], int(bool(TU[j - 1])), f"{S[j] * 100:.4f}", f"{v_:.3f}",
                        f"{BK['spy'][j] * 100:.4f}"])
    if LJ:
        print("journal:", len(LJ["rows"]), "live days, +%d new, %d revisions" % (LJ["new"], LJ["revisions"]),
              "| picks added:", ", ".join(R["live"]["added"]) or "none")
    print("state.json:", last, "| position", state["signals"]["position"], "| trades", len(trades),
          "| YTD", f"{perf[2]['strategy']:+.2f}%", "| full", f"{st['2008-2026']['strategy']['ann']:+.1f}%",
          f"{st['2008-2026']['strategy']['maxdd']:.1f}%")


if __name__ == "__main__":
    cmd, out = sys.argv[1], sys.argv[2]
    if cmd == "compute":
        compute(out) if "--v1" in sys.argv[3:] else compute_v2(out)
    else:
        assemble(out)
