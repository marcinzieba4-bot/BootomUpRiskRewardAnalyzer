#!/usr/bin/env python3
"""
HINDSIGHT: the EPP gap, Ratio B and EPS growth together, on 68 US-listed retrospective series. Prints the tables quoted in
staging/retrospective/EPP_RB_EPS.md.

Two earlier studies left hypotheses about these readings, both found on a few stocks and never tested elsewhere.
- RATIO_EPP_FINDINGS.md (the eleven: ACN, UNP, LOW, AAPL, AVGO, MSFT, NKE, PEP, SHW, WMT, XOM) read three zones of
  the engine's own cuts as better or worse entries into the same stock over two years:
  - CUSHION: Ratio B < 0 (the price below BEAR): +16pp against the stock's own base, lost money on 1% of dates;
  - SWEET SPOT: Ratio B 0-0.75 and an EPP gap of 0-40%: +6pp;
  - WARNING: Ratio B inf (at or above BULL) and an EPP gap above 100%: -12pp.
- EPP_SHORT.md found that a small EPP gap alone does not mark a structural loser. It said the reading needs "a filter
  that recognises a business in decline", such as falling EPS. That filter was never tested.
The 57 tickers outside the eleven are out of sample for the zones. The EPS split is new everywhere.

FIXED in this docstring before the first run; every cell is printed.
- Rows: each ticker's first as-of date of each month (pattern_search_24.py's rows, RETRO_UNIVERSE=wide: 68 tickers,
  BMW out). Readings from that date's analysis.json, model.py and the facts prints, all public by then:
  - Ratio B (rb);
  - the EPP gap in percent (epp_gap);
  - EPS growth, reported:
    - eps_q_g: the latest quarter against the same quarter a year earlier;
    - eps_fy_g: the last full year against the year before.
- EPS state, from RATIO_B_EPS_24.md's filter:
  - FALLING: both below a year earlier;
  - RISING: both above;
  - MIXED: anything else with both readings.
- Outcome: the total return (dividends reinvested, Yahoo) from the next close to the entry 24 months later (12 months
  as a check).
  - vs own base: the return minus the median 24-month return of all that ticker's rows, the RATIO_EPP measure ("a
    better entry into the same stock").
  - vs EW: the return minus equal weight of all 68 listed at the entry, held the same 24 months.
  - Lost money: the share of rows with a negative return.
- Sets: the eleven, and the 57 others. The 57 are split by entry date (2008-2016, 2017-2024) and into stock halves A57
  and B57 (alphabetical, alternating).
- Hypotheses and their directions:
  - H1 CUSHION: vs own base > 0, and a lost-money share below the 57's all-row share.
  - H2 SWEET SPOT: vs own base > 0.
  - H3 WARNING: vs own base < 0.
  - H4 THE DECLINE FILTER, near the floor (EPP gap <= 40%, below the floor included): RISING minus FALLING > 0, with
    FALLING < 0 and RISING > 0.
  - H5 THE ZONES WITH EPS: in each of H1-H3, RISING minus FALLING > 0. A second look at H1-H3, not a separate win.
- A hypothesis REPLICATES on the 57 if, in vs own base medians at 24 months:
  - the direction holds on all 57, in both date halves and in both stock halves;
  - more than half of the 57's tickers with 3 or more rows in the group (for H4 and H5, in both groups) agree;
  - a cell under 20 rows has no verdict, which fails the rule.
- Tradable books (the robust_search.py rule): each month, hold every name meeting the condition at equal weight
  (fewer than 3 names: equal weight of all), one month, 0.10% costs on turnover. Each against equal weight of the
  same universe. A book REPLICATES if its excess is positive in all four cells (stock halves A and B of all 68, each in
  2008-2016 and 2017-2026) and t >= 2 on all 68. The books:
  - K1: EPP gap <= 40% and RISING;
  - K2: Ratio B < 0.75 and RISING;
  - K3: RISING alone, a control;
  - K4: EPP gap <= 40% alone, a control;
  - K5: K1 or K2.
- Descriptive, no test: the EPP gap bands (<= 0, 0-40, 40-100, > 100%) by EPS state, all 68, 24 months.

Everything printed is a label or a hypothesis: nothing here may enter a model, a fact sheet, a builder or a method rule
(retro/README.md, "The one rule"). Reads only.

    python3 staging/retrospective/epp_rb_eps.py            # the pre-declared tables
    python3 staging/retrospective/epp_rb_eps.py posthoc    # POST-HOC checks, added after reading the first run

POST-HOC (added after the first run, which found rising EPS near the floor did WORSE, the opposite of H4; labelled
where printed, and none changes a verdict above):
- P1 the mechanism: is it the cyclical trap, a low price against a floor set by peak earnings? K1's rows and the
  near-floor FALLING rows, split by the business kind each analysis.json records (CYCLICAL / DURABLE), at 24 months.
- P2 the contrarian books, by the Part 4 rule:
  - Q1 the cushion alone (Ratio B < 0);
  - Q2 EPP gap <= 40% and EPS not RISING (FALLING or MIXED);
  - Q3 Ratio B < 0 and EPS not RISING;
  - Q4 EPP gap <= 0% (at or below the floor) and EPS not RISING.
  Each comes from reading this data, so it is a lead to test forward, not a finding.
- P3 risk: each book's average 252-day volatility against the universe's, as the robust_search.py vol check.
- P4 the cushion at its own horizon (Part 1 replicated it over 24 months, but a monthly book sells as soon as the price
  climbs back over BEAR): hold every name that was below BEAR at any month start in the last 24 (and 12) months, at
  equal weight, rebalanced monthly; and the same for Ratio B < 0 with EPS not rising.
"""
import contextlib
import io
import math
import os
import statistics
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
with contextlib.redirect_stdout(io.StringIO()):
    import robust_search as RS  # noqa: E402  (sets RETRO_UNIVERSE=wide; the monthly book engine)
B, X, TS = RS.B, RS.X, RS.TS
MONTHS = RS.MONTHS
med = statistics.median_high
L = TS.LEVEL
DAY_POS = RS.CR.DAY_POS

ELEVEN = X.DISCOVERY + X.TEST
OTHERS = tuple(t for t in RS.ALL68 if t not in ELEVEN)
HALF57 = {"A57": OTHERS[0::2], "B57": OTHERS[1::2]}


def fwd(t, i, k):
    """Total return of t from month i's entry to month i+k's entry, or None."""
    if i + k >= len(MONTHS):
        return None
    a, b = DAY_POS[B.ENTRY[MONTHS[i]]], DAY_POS[B.ENTRY[MONTHS[i + k]]]
    return L[t][b] / L[t][a] - 1


def eps_state(m, t):
    q, y = RS.val(m, t, "eps_q_g"), RS.val(m, t, "eps_fy_g")
    if q is None or y is None:
        return None
    return "FALLING" if q < 0 and y < 0 else "RISING" if q > 0 and y > 0 else "MIXED"


ROWS = []
for i, m in enumerate(MONTHS):
    names = list(B.FIRST[m])
    for k in (12, 24):
        rets = [fwd(t, i, k) for t in names]
        ew = statistics.fmean(rets) if all(r is not None for r in rets) and rets else None
        for t, r in zip(names, rets):
            if k == 12:
                ROWS.append({"m": m, "i": i, "t": t, "rb": RS.val(m, t, "rb"), "gap": RS.val(m, t, "epp_gap"),
                             "eps": eps_state(m, t)})
            row = next(x for x in reversed(ROWS) if x["m"] == m and x["t"] == t)
            row[f"r{k}"], row[f"ew{k}"] = r, ew
BASE = {}
for k in (12, 24):
    for t in RS.ALL68:
        xs = [r[f"r{k}"] for r in ROWS if r["t"] == t and r[f"r{k}"] is not None]
        BASE[(t, k)] = med(xs) if xs else None

INF = 1e9
ZONES = {
    "CUSHION (Ratio B < 0)": lambda r: r["rb"] is not None and r["rb"] < 0,
    "SWEET SPOT (Ratio B 0-0.75, EPP gap 0-40%)": lambda r: r["rb"] is not None and r["gap"] is not None and 0 <= r["rb"] < 0.75 and 0 < r["gap"] <= 40,
    "WARNING (above BULL, EPP gap > 100%)": lambda r: r["rb"] is not None and r["gap"] is not None and r["rb"] >= INF and r["gap"] > 100,
    "NEAR FLOOR (EPP gap <= 40%)": lambda r: r["gap"] is not None and r["gap"] <= 40,
}
SIGN = {"CUSHION (Ratio B < 0)": +1, "SWEET SPOT (Ratio B 0-0.75, EPP gap 0-40%)": +1, "WARNING (above BULL, EPP gap > 100%)": -1}


def episodes(rs):
    n, last = 0, {}
    for r in sorted(rs, key=lambda r: (r["t"], r["i"])):
        if last.get(r["t"]) != r["i"] - 1:
            n += 1
        last[r["t"]] = r["i"]
    return n


def measure(rs, k=24):
    s = [r for r in rs if r[f"r{k}"] is not None and r[f"ew{k}"] is not None]
    if not s:
        return None
    vb = [r[f"r{k}"] - BASE[(r["t"], k)] for r in s]
    per_t = {}
    for r, v in zip(s, vb):
        per_t.setdefault(r["t"], []).append(v)
    tk = {t: statistics.fmean(v) for t, v in per_t.items() if len(v) >= 3}
    return {"n": len(s), "ep": episodes(s), "tk": len(per_t), "vb": med(vb),
            "vew": med([r[f"r{k}"] - r[f"ew{k}"] for r in s]),
            "lost": sum(r[f"r{k}"] < 0 for r in s) / len(s), "tk_pos": (sum(v > 0 for v in tk.values()), len(tk)),
            "tk_means": tk}


def cell(mm):
    if mm is None:
        return "-"
    return (f"{mm['vb'] * 100:+.0f}pp / {mm['vew'] * 100:+.0f}pp / {mm['lost'] * 100:.0f}% "
            f"({mm['n']}, {mm['ep']} ep, {mm['tk_pos'][0]} of {mm['tk_pos'][1]} tk up)")


def subsets(rs):
    return {
        "the eleven": [r for r in rs if r["t"] in ELEVEN],
        "57: all": [r for r in rs if r["t"] in OTHERS],
        "57: 2008-16": [r for r in rs if r["t"] in OTHERS and r["m"] <= "2016-12"],
        "57: 2017-24": [r for r in rs if r["t"] in OTHERS and r["m"] >= "2017-01"],
        "A57": [r for r in rs if r["t"] in HALF57["A57"]],
        "B57": [r for r in rs if r["t"] in HALF57["B57"]],
    }


CELLS57 = ("57: all", "57: 2008-16", "57: 2017-24", "A57", "B57")


def verdict_zone(sub, sign):
    ok = True
    for c in CELLS57:
        mm = measure(sub[c])
        if mm is None or mm["n"] < 20 or sign * mm["vb"] <= 0:
            ok = False
    mm = measure(sub["57: all"])
    if mm is None:
        return False
    agree = sum(sign * v > 0 for v in mm["tk_means"].values())
    return ok and agree * 2 > len(mm["tk_means"])


def verdict_split(sub_up, sub_dn, need_signs=False):
    ok = True
    for c in CELLS57:
        u, d = measure(sub_up[c]), measure(sub_dn[c])
        if u is None or d is None or u["n"] < 20 or d["n"] < 20 or u["vb"] <= d["vb"]:
            ok = False
        if need_signs and u is not None and d is not None and not (u["vb"] > 0 > d["vb"]):
            ok = False
    u, d = measure(sub_up["57: all"]), measure(sub_dn["57: all"])
    if u is None or d is None:
        return False
    both = set(u["tk_means"]) & set(d["tk_means"])
    agree = sum(u["tk_means"][t] > d["tk_means"][t] for t in both)
    return ok and agree * 2 > len(both)


def zone_table(title, groups):
    print(f"\n### {title}\n")
    print("Each cell: 24-month median vs own base / median vs EW / share that lost money (rows, episodes, tickers above "
          "their own base of those with 3+ rows)\n")
    print("| Group | " + " | ".join(subsets([]).keys()) + " |")
    print("|---|" + "---|" * 6)
    for name, rs in groups:
        sub = subsets(rs)
        print(f"| {name} | " + " | ".join(cell(measure(sub[c])) for c in sub) + " |")


def main():
    print("HINDSIGHT. 68 tickers; the eleven = " + " ".join(ELEVEN) + f"; the 57 others split A57 = {' '.join(HALF57['A57'])}")
    print(f"B57 = {' '.join(HALF57['B57'])}")
    allm = measure([r for r in ROWS if r["t"] in OTHERS])
    print(f"\nAll rows of the 57 at 24 months: {allm['n']} rows, lost money {allm['lost'] * 100:.0f}%, median vs EW {allm['vew'] * 100:+.0f}pp.")

    print("\n## Part 1. The three zones (RATIO_EPP_FINDINGS.md), out of sample on the 57")
    zone_table("The zones, 24 months", [(z, [r for r in ROWS if ZONES[z](r)]) for z in list(SIGN)] + [("every row", ROWS)])
    print("\n| Hypothesis | Replicates on the 57 |\n|---|---|")
    for z, s in SIGN.items():
        sub = subsets([r for r in ROWS if ZONES[z](r)])
        extra = ""
        if s > 0 and z.startswith("CUSHION"):
            lost = measure(sub["57: all"])
            ok_lost = lost is not None and lost["lost"] < allm["lost"]
            extra = f" (lost money {lost['lost'] * 100:.0f}% against {allm['lost'] * 100:.0f}% for all rows: {'lower' if ok_lost else 'not lower'})"
            v = verdict_zone(sub, s) and ok_lost
        else:
            v = verdict_zone(sub, s)
        print(f"| {z}: {'better' if s > 0 else 'worse'} entry | {'**yes**' if v else 'no'}{extra} |")

    print("\n## Part 2. The EPS split")
    groups = []
    for z in list(ZONES):
        for st in ("RISING", "MIXED", "FALLING"):
            groups.append((f"{z}, EPS {st}", [r for r in ROWS if ZONES[z](r) and r["eps"] == st]))
    zone_table("Each zone by EPS state, 24 months", groups)
    print("\n| Hypothesis | Replicates on the 57 |\n|---|---|")
    for z in ZONES:
        up = subsets([r for r in ROWS if ZONES[z](r) and r["eps"] == "RISING"])
        dn = subsets([r for r in ROWS if ZONES[z](r) and r["eps"] == "FALLING"])
        name = "H4 near the floor: RISING > FALLING, RISING > 0 > FALLING" if z.startswith("NEAR") else f"H5 {z}: RISING > FALLING"
        print(f"| {name} | {'**yes**' if verdict_split(up, dn, need_signs=z.startswith('NEAR')) else 'no'} |")

    print("\n### 12-month check (same groups, all 57 and the eleven; vs own base / vs EW / lost)\n")
    print("| Group | the eleven | 57: all |\n|---|---|---|")
    for name, rs in [(z, [r for r in ROWS if ZONES[z](r)]) for z in ZONES] + groups:
        sub = subsets(rs)
        print(f"| {name} | " + " | ".join(cell(measure(sub[c], 12)) for c in ("the eleven", "57: all")) + " |")

    print("\n## Part 3. Descriptive: EPP gap band by EPS state, all 68, 24 months (vs own base / vs EW / lost)\n")
    bands = (("<= 0%", lambda g: g <= 0), ("0-40%", lambda g: 0 < g <= 40), ("40-100%", lambda g: 40 < g <= 100), ("> 100%", lambda g: g > 100))
    print("| EPP gap \\ EPS | RISING | MIXED | FALLING |\n|---|---|---|---|")
    for bn, f in bands:
        cs = []
        for st in ("RISING", "MIXED", "FALLING"):
            mm = measure([r for r in ROWS if r["gap"] is not None and f(r["gap"]) and r["eps"] == st])
            cs.append("-" if mm is None else f"{mm['vb'] * 100:+.0f}pp / {mm['vew'] * 100:+.0f}pp / {mm['lost'] * 100:.0f}% ({mm['n']})")
        print(f"| {bn} | " + " | ".join(cs) + " |")

    print("\n## Part 4. Tradable books: every name meeting the condition, monthly, against EQUAL (robust_search.py's rule)\n")
    rowmap = {(r["m"], r["t"]): r for r in ROWS}
    conds = {
        "K1 EPP gap <= 40% and RISING": lambda r: r["gap"] is not None and r["gap"] <= 40 and r["eps"] == "RISING",
        "K2 Ratio B < 0.75 and RISING": lambda r: r["rb"] is not None and r["rb"] < 0.75 and r["eps"] == "RISING",
        "K3 RISING alone (control)": lambda r: r["eps"] == "RISING",
        "K4 EPP gap <= 40% alone (control)": lambda r: r["gap"] is not None and r["gap"] <= 40,
        "K5 K1 or K2": lambda r: r["eps"] == "RISING" and ((r["gap"] is not None and r["gap"] <= 40) or (r["rb"] is not None and r["rb"] < 0.75)),
    }
    print("| Book | A 08-16 | A 17-26 | B 08-16 | B 17-26 | All 68: excess, t | Sharpe book / EQUAL | NEW44: excess, t | Names a month | Replicates |")
    print("|---|---|---|---|---|---|---|---|---|---|")
    for name, f in conds.items():
        def chooser(m, u, f=f):
            names = [t for t in RS.listed(m, u) if f(rowmap[(m, t)])]
            return {t: 1 / len(names) for t in names} if len(names) >= 3 else RS.equal(m, u)
        c = RS.judge_signal(chooser)
        size = statistics.fmean(sum(f(rowmap[(m, t)]) for t in B.FIRST[m]) for m in MONTHS)
        cl = lambda k: f"{c[k]['ex'] * 100:+.1f}%"
        print(f"| {name} | {cl('A1')} | {cl('A2')} | {cl('B1')} | {cl('B2')} | {c['all']['ex'] * 100:+.1f}%, {c['all']['t']:+.2f} | "
              f"{c['all']['sh_b']:.2f} / {c['all']['sh_e']:.2f} | {c['new']['ex'] * 100:+.1f}%, {c['new']['t']:+.2f} | {size:.1f} | "
              f"{'**yes**' if c['replicates'] else 'no'} |")

    m = MONTHS[-1]
    print(f"\n## Now ({m}, bought {B.ENTRY[m]})\n")
    for z in ZONES:
        names = sorted(t for t in B.FIRST[m] if ZONES[z](rowmap[(m, t)]))
        print(f"- {z}: " + ", ".join(f"{t} ({(rowmap[(m, t)]['eps'] or 'n/a').lower()})" for t in names))


def book_line(name, f, rowmap, min_names=3):
    def chooser(m, u):
        names = [t for t in RS.listed(m, u) if f(rowmap[(m, t)])]
        return {t: 1 / len(names) for t in names} if len(names) >= min_names else RS.equal(m, u)
    c = RS.judge_signal(chooser)
    size = statistics.fmean(sum(f(rowmap[(m, t)]) for t in B.FIRST[m]) for m in MONTHS)
    vols = [(RS.val(m, t, "vol"), statistics.fmean(v for v in (RS.val(m, x, "vol") for x in B.FIRST[m]) if v is not None))
            for m in MONTHS for t in B.FIRST[m] if f(rowmap[(m, t)]) and RS.val(m, t, "vol") is not None]
    vr = statistics.fmean(a / b for a, b in vols) if vols else float("nan")
    cl = lambda k: f"{c[k]['ex'] * 100:+.1f}%"
    print(f"| {name} | {cl('A1')} | {cl('A2')} | {cl('B1')} | {cl('B2')} | {c['all']['ex'] * 100:+.1f}%, {c['all']['t']:+.2f} | "
          f"{c['all']['sh_b']:.2f} / {c['all']['sh_e']:.2f} | {c['new']['ex'] * 100:+.1f}%, {c['new']['t']:+.2f} | {size:.1f} | "
          f"{vr:.2f} | {'yes' if c['replicates'] else 'no'} |")


def posthoc():
    import json
    print("POST-HOC (added after reading the first run). 68 tickers.\n")
    kind = {}
    for m in MONTHS:
        for t, sr in B.FIRST[m].items():
            a = json.load(open(os.path.join(X.ROOT, X.SERIES[t], sr["as_of"], "analysis.json")))
            kind[(m, t)] = a["classification"]["business_kind"]
    for r in ROWS:
        r["kind"] = kind[(r["m"], r["t"])]
    print("### P1. Near the floor, by EPS state and business kind, all 68, 24 months (vs own base / vs EW / lost)\n")
    print("| Group | CYCLICAL | DURABLE |\n|---|---|---|")
    for st in ("RISING", "MIXED", "FALLING"):
        cs = []
        for k in ("CYCLICAL", "DURABLE"):
            mm = measure([r for r in ROWS if r["gap"] is not None and r["gap"] <= 40 and r["eps"] == st and r["kind"] == k])
            cs.append("-" if mm is None else f"{mm['vb'] * 100:+.0f}pp / {mm['vew'] * 100:+.0f}pp / {mm['lost'] * 100:.0f}% ({mm['n']}, {mm['tk']} tk)")
        print(f"| EPP gap <= 40%, EPS {st} | " + " | ".join(cs) + " |")
    allk = {k: measure([r for r in ROWS if r["kind"] == k]) for k in ("CYCLICAL", "DURABLE")}
    print("| every row | " + " | ".join(f"{allk[k]['vb'] * 100:+.0f}pp / {allk[k]['vew'] * 100:+.0f}pp / {allk[k]['lost'] * 100:.0f}% ({allk[k]['n']}, {allk[k]['tk']} tk)" for k in ("CYCLICAL", "DURABLE")) + " |")

    rowmap = {(r["m"], r["t"]): r for r in ROWS}
    print("\n### P2-P3. Contrarian books (Part 4's rule; vol ratio = the names' average volatility over the universe's)\n")
    print("| Book | A 08-16 | A 17-26 | B 08-16 | B 17-26 | All 68: excess, t | Sharpe book / EQUAL | NEW44: excess, t | Names a month | Vol ratio | Passes the rule |")
    print("|---|---|---|---|---|---|---|---|---|---|---|")
    notup = lambda r: r["eps"] in ("FALLING", "MIXED")
    book_line("K1 EPP gap <= 40% and RISING (Part 4, for reference)", lambda r: r["gap"] is not None and r["gap"] <= 40 and r["eps"] == "RISING", rowmap)
    book_line("Q1 Ratio B < 0 (the cushion)", lambda r: r["rb"] is not None and r["rb"] < 0, rowmap, 1)
    book_line("Q2 EPP gap <= 40% and EPS not rising", lambda r: r["gap"] is not None and r["gap"] <= 40 and notup(r), rowmap)
    book_line("Q3 Ratio B < 0 and EPS not rising", lambda r: r["rb"] is not None and r["rb"] < 0 and notup(r), rowmap, 1)
    book_line("Q4 EPP gap <= 0% and EPS not rising", lambda r: r["gap"] is not None and r["gap"] <= 0 and notup(r), rowmap, 1)
    idx = {m: i for i, m in enumerate(MONTHS)}
    for hold in (24, 12):
        for name, f in (("Q5 below BEAR in the last {h} months", lambda r: r["rb"] is not None and r["rb"] < 0),
                        ("Q6 below BEAR with EPS not rising, last {h} months", lambda r: r["rb"] is not None and r["rb"] < 0 and notup(r))):
            def recent(r, f=f, hold=hold):
                i = idx[r["m"]]
                return any(f(rowmap[(MONTHS[j], r["t"])]) for j in range(max(0, i - hold + 1), i + 1) if (MONTHS[j], r["t"]) in rowmap)
            book_line(name.format(h=hold), recent, rowmap, 3)


if __name__ == "__main__":
    posthoc() if "posthoc" in sys.argv[1:] else main()
