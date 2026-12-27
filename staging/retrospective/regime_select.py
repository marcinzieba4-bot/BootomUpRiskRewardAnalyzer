#!/usr/bin/env python3
"""
HINDSIGHT: do some stocks do better in some macro regimes, and can that pick stocks? Five regimes, 68 US-listed
retrospective series, 2008-2026. Prints the tables quoted in staging/retrospective/REGIME_SELECT.md.

FIXED in this docstring before the first run; every cell is printed.

The regimes, two states each (rates three). Each is read on the trading day before the month's entry, from data public
by then.
- LIQUIDITY: the Fed's total assets (H.4.1, less eliminations from consolidation, Wednesday level, series
  RESPPMA_N.WW, federalreserve.gov's data download, data/fed_total_assets_h41.csv) against 26 weeks earlier. EASY if
  higher, else TIGHT. A Wednesday level is used from the Friday after (it is published on Thursday afternoon).
- RATES: the effective federal funds rate (H.15, RIFSPFF_N.B, data/fed_funds_effective_h15.csv) against 182 days
  earlier, used from 3 days after its date:
  - HIKING if it rose by 0.25 points or more;
  - CUTTING if it fell by 0.25 or more;
  - HOLD otherwise.
- GOLD: the gold futures close (Yahoo GC=F) above its 100-day average: UP, else DOWN.
- USD: the dollar index (Yahoo DX-Y.NYB) above its 100-day average: UP, else DOWN.
- ISM: the PMI proxy of style_switch.py (OECD US manufacturing confidence, used from the 5th of the next month)
  against three months earlier: UP if higher, else DOWN.

Universe: the 68 (RETRO_UNIVERSE=wide, BMW out). Monthly returns:
- 2008-01 to 2026-10: robust_search.py's (each ticker's first as-of date of the month, entry at the next close).
- 2003-01 to 2007-12, as TRAINING HISTORY ONLY: first trading day to first trading day, for the tickers with prices.
  These months are never traded or scored; they give the walk-forward a past before 2008.
- Excess: a stock's return minus equal weight of the universe's listed names.

Sectors (one fixed economic grouping, assigned here from each company's business, not from returns):
- TECH: AAPL MSFT AVGO ACN NVDA ADBE AMD CRM IBM INTC MU
- MEDIA: GOOG META NFLX CMCSA CHTR
- ENERGY: XOM BKR KMI FANG OKE TRGP WMB
- MATERIALS: SHW NEM LYB DOW VMC CTVA
- INDUSTRIALS: UNP CAT LMT HON UPS WM MMM
- DISCRETIONARY: LOW NKE MAR RCL F SBUX
- STAPLES: PEP WMT PG PM MNST
- HEALTH: PFE BMY LLY UNH AMGN TMO SYK MRNA
- FINANCIALS: JPM V SPGI CB SCHW WFC PYPL AXP
- UTILITIES: SO NEE AWK ETR EIX

Part 1, THE MAP. For 14 groups, the group's equal-weight monthly excess over equal weight of all 68 (2008-2026), in
one state against the other. The groups:
- the 10 sectors;
- CYCLICAL and DURABLE (each analysis.json's business kind that month);
- the HIGH-VOL and LOW-VOL thirds (252-day volatility at the as-of date).
The pairs compared: EASY-TIGHT, HIKING-CUTTING, GOLD UP-DOWN, USD UP-DOWN, ISM UP-DOWN.
- A cell REPLICATES if the difference has the same sign in 2008-2016 and in 2017-2026, and |t| >= 2 over the full
  period (Welch).
- 70 tests: about two pass by chance.

Part 2, THE SELECTION RULES, walk-forward. Each month, each name gets a score from past months only (training months
and earlier traded months). The score is its mean monthly excess over the past months that were in the same state as
now.
- Per regime: at least 12 such months, else no score.
- Combined: the mean of the per-regime scores available, at least 3 of 5.
- The books, 1-month hold, 0.10% costs on turnover, against EQUAL (robust_search.py's monthly engine):
  - W-LIQ, W-RATES, W-GOLD, W-USD, W-ISM and W-ALL: the top third of names by the score;
  - S-LIQ ... S-ALL: the same at sector level. Each sector's past same-state mean excess; hold the top 3 sectors,
    each a third of the book, equal weight inside;
  - C-STOCK and C-SECTOR, the CONTROLS: the same with the unconditional past mean (every past month; at least 24).
    If regimes matter, a regime book must beat its control. Otherwise it only shows that past winners kept winning.
  - Fewer than 6 names (or 3 sectors) with a score: EQUAL that month.
- A book REPLICATES if:
  - its excess over EQUAL is positive in all four cells (robust_search.py's stock halves A and B, each in 2008-2016
    and 2017-2026);
  - its t on all 68 is >= 2;
  - AND its excess over its control is positive in all four cells.
- 12 regime books: about one false pass is possible by chance.

Everything printed is a label or a hypothesis: nothing here may enter a model, a fact sheet, a builder or a method rule
(retro/README.md, "The one rule"). Reads only.

    python3 staging/retrospective/regime_select.py            # Parts 1-2 and the current states (fixed above)
    python3 staging/retrospective/regime_select.py posthoc    # POST-HOC, labelled: designed after reading Part 1

POST-HOC (added after the first run, which showed the gold and dollar cells lining up on volatility; every test is
labelled where it prints):
- H1: the plateau. HIGH VOL minus LOW VOL in GOLD and USD, with the average at 50, 100 and 200 days.
- H2: fixed rules read from the map, IN SAMPLE. Each picks a volatility third of the universe, equal weight, monthly:
  - GOLD->VOL: GOLD UP holds the high third, DOWN the low third;
  - USD->VOL: USD DOWN holds the high third, UP the low third;
  - BOTH: the third the two agree on, else EQUAL.
  Judged with robust_search.py's cells, then daily with and without a 10% stop against EQUAL and EQUAL FIX10.
- H3: the choice made on 2008-2016 alone. The regime whose HIGH minus LOW split had the largest |t| in 2008-2016 is
  traded in 2017-2026 only.
- H4: a walk-forward volatility switch (decisions use the past only; the design is post-hoc). Each month, score the
  three volatility thirds by their past same-state mean excess: GOLD, USD, or the four GOLD x USD states. At least 12
  months; 2003-2007 count as training.
  - Hold the best third.
  - The control holds the third with the best unconditional past (at least 24 months).
  - Volatility here is 252 days of the total-return index before the decision day, so training and traded months
    share one definition.
- Added after the H2 and H4 output: holding the high third ALWAYS also beats EQUAL, and H4 learns only that, so:
  - H2 also gets MIX controls: each rule's average holdings, held every month. Its share of months in the high third
    goes on the high third, its share in the low third on the low third, and the rest is equal weight. A switch adds
    value only if it beats its own MIX.
  - H5 is a walk-forward switch on the difference, not the level. In state s, hold the high third if HIGH minus LOW
    was larger in past s months than in past months of the other state (at least 12 of each), else the low third.
    BOTH holds a third only when GOLD and USD agree, else EQUAL. It is judged against its own MIX and EQUAL.
- H6, added after H5: is GOLD only the stock market's own trend? The gold regime's spells, SPY above its 100-day
  average (Yahoo SPY closes) as a sixth regime with the same HIGH minus LOW split, and how often the two agree.
"""
import bisect
import contextlib
import csv
import datetime as dt
import io
import json
import math
import os
import statistics
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
with contextlib.redirect_stdout(io.StringIO()):
    import robust_search as RS  # noqa: E402  (RETRO_UNIVERSE=wide; the monthly engine and the cells)
B, X, BS = RS.B, RS.X, RS.BS
SS = BS.SS
rt = B.rt
MONTHS = RS.MONTHS
COST = RS.COST

SECTORS = {
    "TECH": "AAPL MSFT AVGO ACN NVDA ADBE AMD CRM IBM INTC MU", "MEDIA": "GOOG META NFLX CMCSA CHTR",
    "ENERGY": "XOM BKR KMI FANG OKE TRGP WMB", "MATERIALS": "SHW NEM LYB DOW VMC CTVA",
    "INDUSTRIALS": "UNP CAT LMT HON UPS WM MMM", "DISCRETIONARY": "LOW NKE MAR RCL F SBUX",
    "STAPLES": "PEP WMT PG PM MNST", "HEALTH": "PFE BMY LLY UNH AMGN TMO SYK MRNA",
    "FINANCIALS": "JPM V SPGI CB SCHW WFC PYPL AXP", "UTILITIES": "SO NEE AWK ETR EIX"}
# the 114 further series of RETRO_UNIVERSE=wide182 (liquidity_bulls_wide.py), in the same ten buckets; added only there
MORE_SECTORS = {
    "TECH": "AMAT CSCO GLW HPQ INTU LRCX MRVL NOW ORCL PANW PLTR QCOM TXN", "MEDIA": "DIS TTWO T VZ TMUS DTEGY",
    "ENERGY": "APA COP CVX DVN HAL MPC OXY PSX SHEL SLB VLO", "MATERIALS": "ECL FCX LIN PPG",
    "INDUSTRIALS": "BA DE EMR ETN FDX GD GE PH RTX TDG TT UBER",
    "DISCRETIONARY": "ABNB AMZN BKNG CMG EBAY HD HLT MCD ORLY TGT TJX TSLA", "STAPLES": "CL COST KHC KMB KO MDLZ MO",
    "HEALTH": "ABBV ABT AZN BAX BIIB BSX CVS DHR ELV GILD ISRG JNJ MDT MRK NOT VRTX",
    "FINANCIALS": "AIG ALL BAC BLK BNY BRK.B C FISV FNMA GS KKR MA MET MRSH MS PGR PNC PRU STT TRV USB",
    "UTILITIES": "AEP CEG D DTE DUK EXC PCG PEG SRE VST WEC XEL"}
if set(X.MORE) <= set(RS.ALL68):
    SECTORS = {k: (v if k not in MORE_SECTORS else v + " " + MORE_SECTORS[k]) for k, v in SECTORS.items()}
SECTORS = {k: tuple(v.split()) for k, v in SECTORS.items()}
SECTOR_OF = {t: s for s, ts in SECTORS.items() for t in ts}
assert sorted(SECTOR_OF) == sorted(RS.ALL68), set(RS.ALL68) ^ set(SECTOR_OF)

# ---- regime data ----
def load_csv(name):
    with open(os.path.join(HERE, "data", name)) as fh:
        rows = sorted((r["date"], float(r["value"])) for r in csv.DictReader(l for l in fh if not l.startswith("#")))
    assert all(v > -9000 for _, v in rows), name          # the Fed's no-data marker (-9999) must be removed
    return rows


FA = load_csv("fed_total_assets_h41.csv")
FF = load_csv("fed_funds_effective_h15.csv")
GOLD, _ = rt.fetch_prices("GC=F")
DXY, _ = rt.fetch_prices("DX-Y.NYB")
GK, DK = sorted(GOLD), sorted(DXY)
plus = lambda d, n: (dt.date.fromisoformat(d) + dt.timedelta(days=n)).isoformat()
FA_USE = [plus(d, 2) for d, _ in FA]
FF_USE = [plus(d, 3) for d, _ in FF]
FF_DATES = [d for d, _ in FF]


def above_sma(keys, closes, d, n=100):
    i = bisect.bisect_left(keys, d) - 1          # the last close strictly before d
    if i < n:
        return None
    w = [closes[keys[k]] for k in range(i - n + 1, i + 1)]
    return "UP" if closes[keys[i]] > statistics.fmean(w) else "DOWN"


def regimes(d):
    """States on decision day d (data public strictly before d)."""
    out = {}
    i = bisect.bisect_left(FA_USE, d) - 1
    out["LIQ"] = None if i < 26 else ("EASY" if FA[i][1] > FA[i - 26][1] else "TIGHT")
    j = bisect.bisect_left(FF_USE, d) - 1
    if j >= 0:
        k = bisect.bisect_right(FF_DATES, plus(FF[j][0], -182)) - 1
        chg = FF[j][1] - FF[k][1] if k >= 0 else None
        out["RATES"] = None if chg is None else "HIKING" if chg >= 0.25 else "CUTTING" if chg <= -0.25 else "HOLD"
    else:
        out["RATES"] = None
    out["GOLD"] = above_sma(GK, GOLD, d)
    out["USD"] = above_sma(DK, DXY, d)
    pm = SS.pmi_month(plus(d, -1))
    if pm is None or SS.PMI_MONTHS.index(pm) < 3:
        out["ISM"] = None
    else:
        p0, p3 = SS.PMI[pm], SS.PMI[SS.PMI_MONTHS[SS.PMI_MONTHS.index(pm) - 3]]
        out["ISM"] = "UP" if p0 > p3 else "DOWN"
    return out


REGIMES = ("LIQ", "RATES", "GOLD", "USD", "ISM")
PAIRS = {"LIQ": ("EASY", "TIGHT"), "RATES": ("HIKING", "CUTTING"), "GOLD": ("UP", "DOWN"), "USD": ("UP", "DOWN"), "ISM": ("UP", "DOWN")}

# ---- monthly returns: training (2003-2007) and traded (2008-) ----
SPY_DAYS = B.IDX["SPY"][0]
TRAIN = []
for y in range(2003, 2008):
    for mo in range(1, 13):
        TRAIN.append(f"{y}-{mo:02d}")
firsts = {}
for d in SPY_DAYS:
    firsts.setdefault(d[:7], d)


def idx_at(t, d):
    days, v = B.IDX[t]
    i = bisect.bisect_right(days, d) - 1
    return v[i] if i >= 0 and days[i] >= plus(d, -5) else None


PAST = []      # (label, decision day, {ticker: return}, traded?)
for k, m in enumerate(TRAIN):
    a, b = firsts[m], firsts[TRAIN[k + 1]] if k + 1 < len(TRAIN) else firsts["2008-01"]
    rets = {}
    for t in RS.ALL68:
        x, y = idx_at(t, a), idx_at(t, b)
        if x and y and B.IDX[t][0][0] <= plus(a, -30):
            rets[t] = y / x - 1
    PAST.append((m, a, rets, False))
for m in MONTHS:
    PAST.append((m, plus(B.ENTRY[m], -1), {t: B.RET[m][t] for t in B.FIRST[m]}, True))
STATE = {lab: regimes(d) for lab, d, _, _ in PAST}
LIVE_I = {lab: i for i, (lab, _, _, live) in enumerate(PAST) if live}


def excess_table(u):
    """Per month: {ticker: excess over equal weight of the universe u}."""
    out = []
    for lab, d, rets, live in PAST:
        names = [t for t in rets if t in u]
        ew = statistics.fmean(rets[t] for t in names) if names else 0.0
        out.append({t: rets[t] - ew for t in names})
    return out


SCORE_CACHE = {}


def scores(u, level):
    """{(month, key): {name: score}} for the walk-forward books; key is a regime, 'ALL' or 'CTRL'. level: stock|sector."""
    ck = (u, level)
    if ck in SCORE_CACHE:
        return SCORE_CACHE[ck]
    ex = excess_table(u)
    if level == "sector":
        ex = [{s: statistics.fmean(e[t] for t in ts if t in e) for s, ts in SECTORS.items() if any(t in e for t in ts)} for e in ex]
    acc = {}      # (name, regime, state) -> [sum, n]
    tot = {}      # name -> [sum, n]
    out = {}
    for i, (lab, d, rets, live) in enumerate(PAST):
        st = STATE[lab]
        if live:
            names = list(ex[i])
            per = {}
            for r in REGIMES:
                s = st[r]
                per[r] = {n: acc[(n, r, s)][0] / acc[(n, r, s)][1] for n in names
                          if s is not None and (n, r, s) in acc and acc[(n, r, s)][1] >= 12}
                out[(lab, r)] = per[r]
            comb = {}
            for n in names:
                vs = [per[r][n] for r in REGIMES if n in per[r]]
                if len(vs) >= 3:
                    comb[n] = statistics.fmean(vs)
            out[(lab, "ALL")] = comb
            out[(lab, "CTRL")] = {n: tot[n][0] / tot[n][1] for n in names if n in tot and tot[n][1] >= 24}
        for n, x in ex[i].items():          # this month's outcome joins the past only after its own decision
            for r in REGIMES:
                if st[r] is not None:
                    a = acc.setdefault((n, r, st[r]), [0.0, 0])
                    a[0] += x
                    a[1] += 1
            t_ = tot.setdefault(n, [0.0, 0])
            t_[0] += x
            t_[1] += 1
    SCORE_CACHE[ck] = out
    return out


def stock_book(key):
    def chooser(m, u):
        sc = scores(u, "stock")[(m, key)]
        names = [t for t in RS.listed(m, u) if t in sc]
        if len(names) < 6:
            return RS.equal(m, u)
        names.sort(key=lambda t: (-sc[t], t))
        k = max(1, round(len(names) / 3))
        return {t: 1 / k for t in names[:k]}
    return chooser


def sector_book(key):
    def chooser(m, u):
        sc = scores(u, "sector")[(m, key)]
        if len(sc) < 3:
            return RS.equal(m, u)
        top = sorted(sc, key=lambda s: (-sc[s], s))[:3]
        w = {}
        for s in top:
            names = [t for t in RS.listed(m, u) if SECTOR_OF[t] == s]
            for t in names:
                w[t] = w.get(t, 0) + 1 / 3 / len(names)
        return w
    return chooser


def welch(a, b):
    if len(a) < 6 or len(b) < 6:
        return None, None
    d = statistics.fmean(a) - statistics.fmean(b)
    se = math.sqrt(statistics.variance(a) / len(a) + statistics.variance(b) / len(b))
    return d, (d / se if se else None)


def part1():
    print("## Part 1. The map: each group's excess over equal weight, one state minus the other (annualised; t; "
          "2008-16 ; 2017-26)\n")
    ex = excess_table(RS.ALL68)
    kinds = {}
    for m in MONTHS:
        for t, s in B.FIRST[m].items():
            a = json.load(open(os.path.join(X.ROOT, X.SERIES[t], s["as_of"], "analysis.json")))
            kinds[(m, t)] = a["classification"]["business_kind"]
    groups = {s: (lambda m, t, s=s: SECTOR_OF[t] == s) for s in SECTORS}
    groups["CYCLICAL"] = lambda m, t: kinds[(m, t)] == "CYCLICAL"
    groups["DURABLE"] = lambda m, t: kinds[(m, t)] == "DURABLE"

    VT = {}
    for m in MONTHS:
        vs = sorted((RS.val(m, x, "vol"), x) for x in B.FIRST[m] if RS.val(m, x, "vol") is not None)
        k = round(len(vs) / 3)
        VT[(m, True)] = {x for _, x in vs[-k:]}
        VT[(m, False)] = {x for _, x in vs[:k]}
    groups["HIGH VOL"] = lambda m, t: t in VT[(m, True)]
    groups["LOW VOL"] = lambda m, t: t in VT[(m, False)]
    series = {}
    for g, f in groups.items():
        xs = []
        for lab in MONTHS:
            e = ex[LIVE_I[lab]]
            mem = [e[t] for t in e if f(lab, t)]
            xs.append(statistics.fmean(mem) if mem else None)
        series[g] = xs
    print("| Group | " + " | ".join(f"{r}: {a} - {b}" for r, (a, b) in PAIRS.items()) + " |")
    print("|---|" + "---|" * len(PAIRS))
    passes = []
    for g, xs in series.items():
        cells = []
        for r, (a, b) in PAIRS.items():
            def split(lo, hi):
                A = [x for lab, x in zip(MONTHS, xs) if x is not None and STATE[lab][r] == a and lo <= lab <= hi]
                Bv = [x for lab, x in zip(MONTHS, xs) if x is not None and STATE[lab][r] == b and lo <= lab <= hi]
                return welch(A, Bv)
            d, t = split("0000", "9999")
            d1, _ = split("0000", "2016-12")
            d2, _ = split("2017-01", "9999")
            ok = d is not None and t is not None and abs(t) >= 2 and d1 is not None and d2 is not None and (d1 > 0) == (d2 > 0) == (d > 0)
            if ok:
                passes.append((g, r, d * 12, t))
            cells.append("-" if d is None else f"{'**' if ok else ''}{d * 1200:+.1f}%, {t:+.1f}{'**' if ok else ''} ; "
                         f"{'-' if d1 is None else f'{d1 * 1200:+.0f}'} ; {'-' if d2 is None else f'{d2 * 1200:+.0f}'}")
        print(f"| {g} | " + " | ".join(cells) + " |")
    print(f"\nReplicating cells ({len(passes)} of {len(series) * len(PAIRS)}; about 2 expected by chance): "
          + ("; ".join(f"{g} in {r} {d * 100:+.1f}%/yr (t {t:+.1f})" for g, r, d, t in passes) or "none"))
    return passes


def part2():
    print("\n## Part 2. Walk-forward selection books (top third or top 3 sectors, monthly, against EQUAL)\n")
    print("| Book | A 08-16 | A 17-26 | B 08-16 | B 17-26 | All 68: excess, t | Sharpe book / EQUAL | NEW44: excess, t | "
          "vs control: A1, A2, B1, B2 | Replicates |")
    print("|---|---|---|---|---|---|---|---|---|---|")
    res = {}
    for level, maker, ctrl in (("stock", stock_book, "C-STOCK"), ("sector", sector_book, "C-SECTOR")):
        c_ctrl = RS.judge_signal(maker("CTRL"))
        res[ctrl] = c_ctrl
        cell = lambda c, k: f"{c[k]['ex'] * 100:+.1f}%"
        print(f"| {ctrl} (control: unconditional past) | {cell(c_ctrl, 'A1')} | {cell(c_ctrl, 'A2')} | {cell(c_ctrl, 'B1')} | "
              f"{cell(c_ctrl, 'B2')} | {c_ctrl['all']['ex'] * 100:+.1f}%, {c_ctrl['all']['t']:+.2f} | "
              f"{c_ctrl['all']['sh_b']:.2f} / {c_ctrl['all']['sh_e']:.2f} | {c_ctrl['new']['ex'] * 100:+.1f}%, {c_ctrl['new']['t']:+.2f} | | |")
        for key in REGIMES + ("ALL",):
            name = ("W-" if level == "stock" else "S-") + key
            c = RS.judge_signal(maker(key))
            res[name] = c
            vs = [c[k]["ex"] - c_ctrl[k]["ex"] for k in ("A1", "A2", "B1", "B2")]
            ok = c["replicates"] and all(v > 0 for v in vs)
            print(f"| {name} | {cell(c, 'A1')} | {cell(c, 'A2')} | {cell(c, 'B1')} | {cell(c, 'B2')} | "
                  f"{c['all']['ex'] * 100:+.1f}%, {c['all']['t']:+.2f} | {c['all']['sh_b']:.2f} / {c['all']['sh_e']:.2f} | "
                  f"{c['new']['ex'] * 100:+.1f}%, {c['new']['t']:+.2f} | " + ", ".join(f"{v * 100:+.1f}" for v in vs)
                  + f" | {'**yes**' if ok else 'no'} |")
    return res


def part0():
    print("HINDSIGHT. 68 tickers; traded months 2008-01 to 2026-10, training months 2003-01 to 2007-12 (never traded).")
    print(f"PMI proxy to {SS.PMI_MONTHS[-1]} (its last value carries); Fed assets to {FA[-1][0]}; fed funds to {FF[-1][0]}; "
          f"gold to {GK[-1]}; dollar index to {DK[-1]}.\n")
    print("### The regimes: share of traded months in each state, and the newest\n")
    print("| Regime | States (traded months) | Training months | Now |\n|---|---|---|---|")
    for r in REGIMES:
        cnt = {}
        for m in MONTHS:
            cnt[STATE[m][r]] = cnt.get(STATE[m][r], 0) + 1
        tr = {}
        for m in TRAIN:
            tr[STATE[m][r]] = tr.get(STATE[m][r], 0) + 1
        fmt = lambda c: ", ".join(f"{k or 'n/a'} {v}" for k, v in sorted(c.items(), key=lambda kv: -kv[1]))
        print(f"| {r} | {fmt(cnt)} | {fmt(tr)} | {STATE[MONTHS[-1]][r]} |")


def part3():
    m = MONTHS[-1]
    print(f"\n## Now ({m}, bought {B.ENTRY[m]}): states {', '.join(f'{r} {STATE[m][r]}' for r in REGIMES)}\n")
    d_now = plus(max(GK[-1], DK[-1]), 1)
    print(f"- states on {d_now} (the data's last day plus one): " + ", ".join(f"{r} {v}" for r, v in regimes(d_now).items()))
    sc = scores(RS.ALL68, "sector")
    for key in ("ALL", "CTRL"):
        s = sc[(m, key)]
        print(f"- sector scores, {key} (past mean monthly excess, %): " + ", ".join(f"{k} {v * 100:+.2f}" for k, v in sorted(s.items(), key=lambda kv: -kv[1])))
    st = scores(RS.ALL68, "stock")[(m, "ALL")]
    top = sorted(st, key=lambda t: -st[t])
    k = round(len(top) / 3)
    print(f"- W-ALL top third: {', '.join(top[:k])}")


# ---------------- POST-HOC (labelled) ----------------
def vol_of(t, d):
    days, v = B.IDX[t]
    i = bisect.bisect_left(days, d) - 1
    if i < 252:
        return None
    r = [math.log(v[k] / v[k - 1]) for k in range(i - 251, i + 1)]
    return statistics.stdev(r) * math.sqrt(252)


VOLD = {}


def thirds(i, u):
    """(low, mid, high) sets among the names with a return in PAST month i and in u, by 252-day volatility."""
    key = (i, u)
    if key not in VOLD:
        lab, d, rets, live = PAST[i]
        vs = sorted((x, t) for t in rets if t in u for x in [vol_of(t, d)] if x is not None)
        k = round(len(vs) / 3)
        VOLD[key] = ({t for _, t in vs[:k]}, {t for _, t in vs[k:len(vs) - k]}, {t for _, t in vs[len(vs) - k:]})
    return VOLD[key]


def state_n(r, d, n):
    return above_sma(GK, GOLD, d, n) if r == "GOLD" else above_sma(DK, DXY, d, n)


def third_book(pick):
    """pick(m) -> 0 low, 2 high, None equal."""
    def chooser(m, u):
        j = pick(m)
        if j is None:
            return RS.equal(m, u)
        lab_i = LIVE_I[m]
        names = [t for t in thirds(lab_i, u)[j] if t in B.FIRST[m]]
        return {t: 1 / len(names) for t in names} if len(names) >= 3 else RS.equal(m, u)
    return chooser


def spell_lengths(xs):
    out, n = [], 1
    for a, b in zip(xs, xs[1:]):
        if a == b:
            n += 1
        else:
            out.append(n)
            n = 1
    return out + [n]


def mix_weights(pick, u=RS.ALL68):
    """The static control of a switch: its shares of months high, low and equal, held every month."""
    picks = [pick(m) for m in MONTHS]
    ph, pl = picks.count(2) / len(picks), picks.count(0) / len(picks)
    out = {}
    for m in MONTHS:
        w = {t: x * (1 - ph - pl) for t, x in RS.equal(m, u).items()}
        for j, p in ((2, ph), (0, pl)):
            for t, x in third_book(lambda mm, j=j: j)(m, u).items():
                w[t] = w.get(t, 0) + p * x
        out[m] = w
    return out


def posthoc():
    print("# POST-HOC, labelled: designed after reading Part 1 (see the docstring). Hypotheses, never inputs.\n")
    ex = excess_table(RS.ALL68)
    hl = {}
    for lab in MONTHS:
        i = LIVE_I[lab]
        lo, _, hi = thirds(i, RS.ALL68)
        e = ex[i]
        hl[lab] = statistics.fmean(e[t] for t in hi if t in e) - statistics.fmean(e[t] for t in lo if t in e)
    print("## H1. HIGH VOL minus LOW VOL, UP minus DOWN, by the moving average's length (annualised; t; 2008-16 ; 2017-26)\n")
    print("| Regime | 50 days | 100 days | 200 days |\n|---|---|---|---|")
    for r in ("GOLD", "USD"):
        cells = []
        for n in (50, 100, 200):
            stt = {lab: state_n(r, PAST[LIVE_I[lab]][1], n) for lab in MONTHS}
            def sp(lo, hi):
                return welch([hl[l] for l in MONTHS if stt[l] == "UP" and lo <= l <= hi], [hl[l] for l in MONTHS if stt[l] == "DOWN" and lo <= l <= hi])
            d, t = sp("0", "9")
            d1, _ = sp("0", "2016-12")
            d2, _ = sp("2017-01", "9")
            cells.append(f"{d * 1200:+.1f}%, {t:+.1f} ; {d1 * 1200:+.0f} ; {d2 * 1200:+.0f}")
        print(f"| {r} | " + " | ".join(cells) + " |")
    gu = lambda m: (STATE[m]["GOLD"], STATE[m]["USD"])
    rules = {
        "GOLD->VOL": lambda m: {"UP": 2, "DOWN": 0}.get(STATE[m]["GOLD"]),
        "USD->VOL": lambda m: {"DOWN": 2, "UP": 0}.get(STATE[m]["USD"]),
        "BOTH": lambda m: 2 if gu(m) == ("UP", "DOWN") else 0 if gu(m) == ("DOWN", "UP") else None,
        "ALWAYS LOW VOL": lambda m: 0,
        "ALWAYS HIGH VOL": lambda m: 2,
    }
    agree = sum(1 for m in MONTHS if gu(m) in (("UP", "DOWN"), ("DOWN", "UP")))
    print(f"\nGOLD and USD agree (gold up with the dollar down, or the reverse) in {agree} of {len(MONTHS)} months.\n")
    print("## H2. Fixed rules read from the map: IN SAMPLE (the rule was chosen on these months)\n")
    print("| Book | A 08-16 | A 17-26 | B 08-16 | B 17-26 | All 68: excess, t | NEW44: excess, t | Replicates |\n|---|---|---|---|---|---|---|---|")
    W = {}
    for name, f in rules.items():
        c = RS.judge_signal(third_book(f))
        print(f"| {name} | " + " | ".join(f"{c[k]['ex'] * 100:+.1f}%" for k in ("A1", "A2", "B1", "B2"))
              + f" | {c['all']['ex'] * 100:+.1f}%, {c['all']['t']:+.2f} | {c['new']['ex'] * 100:+.1f}%, {c['new']['t']:+.2f} | "
              + ("yes" if c["replicates"] else "no") + " |")
        W[name] = {m: third_book(f)(m, RS.ALL68) for m in MONTHS}
    W["EQUAL"] = {m: RS.equal(m, RS.ALL68) for m in MONTHS}
    order = ("EQUAL",) + tuple(rules)
    for name in ("GOLD->VOL", "USD->VOL", "BOTH"):
        W[name + " MIX"] = mix_weights(rules[name])
    order = ("EQUAL", "GOLD->VOL", "GOLD->VOL MIX", "USD->VOL", "USD->VOL MIX", "BOTH", "BOTH MIX", "ALWAYS LOW VOL", "ALWAYS HIGH VOL")
    print("\nDaily, all 68 (return / Sharpe / worst drawdown; Sharpe 2008-16 ; 2017-26):\n")
    print("| Book | No stop | 10% stop (FIX10) |\n|---|---|---|")
    for name in order:
        row = []
        for stop in ("NONE", "FIX10"):
            r = RS.daily(W[name], stop)
            row.append(f"{RS.fmt(RS.st(r))} ; {RS.st(r, None, '2016')['sharpe']:.2f} ; {RS.st(r, '2017', None)['sharpe']:.2f}")
        print(f"| {name} | " + " | ".join(row) + " |")
    print("\n## H3. The rule chosen on 2008-2016 alone, then traded in 2017-2026\n")
    best = None
    print("| Regime split (HIGH VOL minus LOW VOL) | 2008-16: difference, t |\n|---|---|")
    for r, (a, b) in PAIRS.items():
        A = [hl[l] for l in MONTHS if l <= "2016-12" and STATE[l][r] == a]
        Bv = [hl[l] for l in MONTHS if l <= "2016-12" and STATE[l][r] == b]
        d, t = welch(A, Bv)
        print(f"| {r}: {a} - {b} | " + ("too few months" if d is None else f"{d * 1200:+.1f}%, {t:+.2f}") + " |")
        if t is not None and (best is None or abs(t) > abs(best[2])):
            best = (r, a, t, d)
    r, a, t, d = best
    hi_state = a if d > 0 else PAIRS[r][1]
    pick = lambda m: 2 if STATE[m][r] == hi_state else 0 if STATE[m][r] in PAIRS[r] else None
    print(f"\nChosen on 2008-16: {r}, high vol in {hi_state}, low vol otherwise. Its 2017-26 cells:")
    c = RS.judge_signal(third_book(pick))
    print(f"Excess over EQUAL: A 17-26 {c['A2']['ex'] * 100:+.1f}%/yr, B 17-26 {c['B2']['ex'] * 100:+.1f}%/yr")
    rb, re_ = RS.monthly(RS.ALL68, third_book(pick))
    s2 = RS.excess_stats(rb, re_, RS.HALF_B)
    print(f"All 68, 2017-26 only: excess {s2['ex'] * 100:+.1f}%/yr, t {s2['t']:+.2f}, Sharpe {s2['sh_b']:.2f} against EQUAL {s2['sh_e']:.2f}")
    print("\n## H4. Walk-forward volatility switch (the past only; design post-hoc)\n")
    acc_cache = {}

    def wf(key):
        def chooser(m, u):
            ck = (key, u)
            if ck not in acc_cache:
                exu = excess_table(u)
                out, acc = {}, {}
                for i, (lab, d, rets, live) in enumerate(PAST):
                    sk = "ALL" if key == "CTRL" else (STATE[lab]["GOLD"], STATE[lab]["USD"]) if key == "GU" else STATE[lab][key]
                    need = 24 if key == "CTRL" else 12
                    if live:
                        sc = {j: acc[(j, sk)][0] / acc[(j, sk)][1] for j in range(3) if (j, sk) in acc and acc[(j, sk)][1] >= need}
                        out[lab] = max(sc, key=lambda j: (sc[j], -j)) if len(sc) == 3 and None not in (sk if isinstance(sk, tuple) else (sk,)) else None
                    e = exu[i]
                    for j, grp in enumerate(thirds(i, u)):
                        xs = [e[t] for t in grp if t in e]
                        if xs and None not in (sk if isinstance(sk, tuple) else (sk,)):
                            a = acc.setdefault((j, sk), [0.0, 0])
                            a[0] += statistics.fmean(xs)
                            a[1] += 1
                acc_cache[ck] = out
            return third_book(lambda mm: acc_cache[ck][mm])(m, u)
        return chooser
    print("| Book | A 08-16 | A 17-26 | B 08-16 | B 17-26 | All 68: excess, t | Sharpe book / EQUAL | vs control: A1, A2, B1, B2 | Replicates |\n|---|---|---|---|---|---|---|---|---|")
    cc = RS.judge_signal(wf("CTRL"))
    print(f"| V-CTRL (unconditional past) | " + " | ".join(f"{cc[k]['ex'] * 100:+.1f}%" for k in ("A1", "A2", "B1", "B2"))
          + f" | {cc['all']['ex'] * 100:+.1f}%, {cc['all']['t']:+.2f} | {cc['all']['sh_b']:.2f} / {cc['all']['sh_e']:.2f} | | |")
    for key in ("GOLD", "USD", "GU"):
        c = RS.judge_signal(wf(key))
        vs = [c[k]["ex"] - cc[k]["ex"] for k in ("A1", "A2", "B1", "B2")]
        ok = c["replicates"] and all(v > 0 for v in vs)
        print(f"| V-{key} | " + " | ".join(f"{c[k]['ex'] * 100:+.1f}%" for k in ("A1", "A2", "B1", "B2"))
              + f" | {c['all']['ex'] * 100:+.1f}%, {c['all']['t']:+.2f} | {c['all']['sh_b']:.2f} / {c['all']['sh_e']:.2f} | "
              + ", ".join(f"{v * 100:+.1f}" for v in vs) + f" | {'**yes**' if ok else 'no'} |")
        held = acc_cache[(key, RS.ALL68)]
        cnt = {j: sum(1 for m in MONTHS if held[m] == j) for j in (0, 1, 2, None)}
        print(f"|  (months holding low / mid / high / equal: {cnt[0]} / {cnt[1]} / {cnt[2]} / {cnt[None]}) | | | | | | | | |")
    print("\n## H5. Walk-forward switch on the difference (the past only; design post-hoc)\n")
    hl_cache = {}

    def hl_u(u):
        if u not in hl_cache:
            out = []
            for i, (lab, d, rets, live) in enumerate(PAST):
                lo_, _, hi_ = thirds(i, u)
                a = [rets[t] for t in hi_]
                b = [rets[t] for t in lo_]
                out.append(statistics.fmean(a) - statistics.fmean(b) if a and b else None)
            hl_cache[u] = out
        return hl_cache[u]

    def sign_pick(r, u):
        h = hl_u(u)
        out = {}
        for m in MONTHS:
            i = LIVE_I[m]
            s0 = STATE[m][r]
            a, b = PAIRS[r]
            if s0 not in (a, b):
                out[m] = None
                continue
            other = b if s0 == a else a
            same = [h[k] for k in range(i) if STATE[PAST[k][0]][r] == s0 and h[k] is not None]
            oth = [h[k] for k in range(i) if STATE[PAST[k][0]][r] == other and h[k] is not None]
            out[m] = None if len(same) < 12 or len(oth) < 12 else 2 if statistics.fmean(same) > statistics.fmean(oth) else 0
        return out
    picks = {}

    def sw(key):
        def chooser(m, u):
            ck = (key, u)
            if ck not in picks:
                if key == "BOTH":
                    g, d_ = sign_pick("GOLD", u), sign_pick("USD", u)
                    picks[ck] = {mm: g[mm] if g[mm] == d_[mm] else None for mm in MONTHS}
                else:
                    picks[ck] = sign_pick(key, u)
            return third_book(lambda mm: picks[ck][mm])(m, u)
        return chooser
    print("| Book | A 08-16 | A 17-26 | B 08-16 | B 17-26 | All 68: excess, t | NEW44: excess, t | months low / high / equal (all 68) |\n|---|---|---|---|---|---|---|---|")
    WS = {"EQUAL": W["EQUAL"]}
    for key in ("GOLD", "USD", "BOTH"):
        c = RS.judge_signal(sw(key))
        pk = picks[(key, RS.ALL68)]
        print(f"| SWITCH-{key} | " + " | ".join(f"{c[k]['ex'] * 100:+.1f}%" for k in ("A1", "A2", "B1", "B2"))
              + f" | {c['all']['ex'] * 100:+.1f}%, {c['all']['t']:+.2f} | {c['new']['ex'] * 100:+.1f}%, {c['new']['t']:+.2f} | "
              + f"{sum(1 for m in MONTHS if pk[m] == 0)} / {sum(1 for m in MONTHS if pk[m] == 2)} / {sum(1 for m in MONTHS if pk[m] is None)} |")
        WS["SWITCH-" + key] = {m: sw(key)(m, RS.ALL68) for m in MONTHS}
        WS["SWITCH-" + key + " MIX"] = mix_weights(lambda mm, pk=pk: pk[mm])
        first = next((m for m in MONTHS if pk[m] is not None), None)
        flips = sum(1 for a_, b_ in zip(MONTHS, MONTHS[1:]) if pk[a_] != pk[b_])
        print(f"|  (first decision {first}; {flips} changes of holding) | | | | | | | |")
    print("\nDaily, all 68 (return / Sharpe / worst drawdown; Sharpe 2008-16 ; 2017-26):\n")
    print("| Book | No stop | 10% stop (FIX10) |\n|---|---|---|")
    for name, w in WS.items():
        row = []
        for stop in ("NONE", "FIX10"):
            r = RS.daily(w, stop)
            row.append(f"{RS.fmt(RS.st(r))} ; {RS.st(r, None, '2016')['sharpe']:.2f} ; {RS.st(r, '2017', None)['sharpe']:.2f}")
        print(f"| {name} | " + " | ".join(row) + " |")
    print("\n## H6. Is GOLD the market's own trend?\n")
    spy, _ = rt.fetch_prices("SPY")
    sk = sorted(spy)
    spy_st = {lab: above_sma(sk, spy, PAST[LIVE_I[lab]][1]) for lab in MONTHS}
    gl = spell_lengths([STATE[l]["GOLD"] for l in MONTHS])
    same = sum(1 for lab in MONTHS if spy_st[lab] == STATE[lab]["GOLD"])
    print(f"- GOLD has {len(gl)} spells in {len(MONTHS)} months (median {statistics.median(gl)} months); USD "
          f"{len(spell_lengths([STATE[l]['USD'] for l in MONTHS]))} spells.")
    print(f"- SPY above its 100-day average agrees with GOLD UP/DOWN in {same} of {len(MONTHS)} months.")
    for nm, stt in (("SPY UP - DOWN", spy_st), ("GOLD UP - DOWN, SPY UP months only", {l: STATE[l]["GOLD"] if spy_st[l] == "UP" else None for l in MONTHS}),
                    ("GOLD UP - DOWN, SPY DOWN months only", {l: STATE[l]["GOLD"] if spy_st[l] == "DOWN" else None for l in MONTHS})):
        def sp(lo, hi):
            return welch([hl[l] for l in MONTHS if stt[l] == "UP" and lo <= l <= hi], [hl[l] for l in MONTHS if stt[l] == "DOWN" and lo <= l <= hi])
        d, t = sp("0", "9")
        d1, _ = sp("0", "2016-12")
        d2, _ = sp("2017-01", "9")
        f_ = lambda x: "-" if x is None else f"{x * 1200:+.0f}"
        print(f"- HIGH VOL minus LOW VOL, {nm}: " + ("too few months" if d is None else f"{d * 1200:+.1f}%/yr, t {t:+.2f} ; 2008-16 {f_(d1)} ; 2017-26 {f_(d2)}"))
    m = MONTHS[-1]
    for key in ("GOLD", "USD", "BOTH"):
        print(f"- SWITCH-{key} holds now: {({0: 'the low third', 2: 'the high third', None: 'EQUAL'})[picks[(key, RS.ALL68)][m]]}")
    lo, _, hi = thirds(LIVE_I[m], RS.ALL68)
    print(f"\n## Now ({m}): GOLD {STATE[m]['GOLD']}, USD {STATE[m]['USD']}")
    print(f"- the low-volatility third: {', '.join(sorted(lo))}")
    print(f"- the high-volatility third: {', '.join(sorted(hi))}")


if __name__ == "__main__" and sys.argv[1:] == ["posthoc"]:
    posthoc()
elif __name__ == "__main__":
    part0()
    part1()
    part2()
    part3()
