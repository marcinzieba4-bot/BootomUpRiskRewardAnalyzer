#!/usr/bin/env python3
"""
AWK (American Water Works Company, Inc.) retrospective builder: the buildability gate, then the models of the dates that pass it
(retro/README.md, "AWK").

    python3 retro/build_awk.py --weekly 2008-01-01 2009-12-31        # 2008-01-04 .. 2009-02-20 refused with their reasons, 2009-02-27 .. built
    python3 retro/build_awk.py --weekly 2010-01-01 2013-12-31        # every date built (retro/README.md, "AWK 2010-2013")
    python3 retro/build_awk.py --weekly 2014-01-01 2017-12-31        # every date built (retro/README.md, "AWK 2014-2017")
    python3 retro/build_awk.py --weekly 2018-01-01 2021-12-31        # every date built (retro/README.md, "AWK 2018-2021")
    python3 retro/build_awk.py --weekly 2022-01-01 2026-11-27        # every date built (retro/README.md, "AWK 2022-2026")
    python3 retro/build_awk.py --weekly 2026-11-30 2026-12-27        # 4 dates (retro/README.md, "AWK 2026 (gap fill)")
    python3 retro/build_awk.py --gate-md                             # rewrite staging/retrospective/AWK/GATE.md (every range)
    python3 retro/build_awk.py --check START END --json              # the dates that pass the gate as JSON (firewall.py's AWK gate test)
    python3 retro/build_awk.py 2009-06-26                            # one date
Then: python3 retro/retro_tool.py --archive staging/retrospective run staging/retrospective/AWK/<AS_OF>

The gate. Method r2 needs, on each as-of date, (1) a close of the stock as traded, and (2) the stock's own P/E: at least one full fiscal
year of positive EPS in the history its own filings public on that date publish (the listing rule of AVGO, V, KMI, CTVA, LYB, META, MRNA,
PM and DOW; a former parent's history is never substituted: RWE AG's is not):
  (1) price: Yahoo's AWK series starts on 2008-04-23, American Water's first day of trading on the NYSE after RWE Aqua Holdings GmbH's
      initial public offering (priced 2008-04-22; the company sold no shares). Before it no share of American Water traded (RWE had owned
      all of it since 2003);
  (2) anchor: the latest history vintage public on the date (the IPO prospectus of 2008-04-24, then the FY2008 10-K), extended by the Q4
      release's year until the 10-K, with the company's own per-share figures excluding the goodwill impairment charge where a filing
      prints them (the ACN rule). The prospectus's per-share history counts as American Water's own (2003-2007 on the 160.0 million
      shares the 2007 split created; the PM reading of a company's own pre-listing years): 2005-2007 are losses with the impairment
      charges in, and it prints their effect only on net income, not per share (nothing is derived), so 2006's loss takes the years
      before it and 2007, the latest, is excluded: no year remains. The Q4 2008 release (2009-02-25 after the close, so dated 2009-02-26)
      is the first filing that prints full years excluding the charge: FY2008 $1.10 and FY2007 $0.99.
So 2008-01-04 .. 2009-02-20 are refused and the first weekly date that passes is 2009-02-27 (the first trading day after the release).

The model (method r2, the LYB, MRNA and DOW new-listing code path; retro/README.md, "AWK"). For each date that passes the gate:
  1. the history (above), the prints public on AS_OF that guide a year after it (a Q4 print guides the next year);
  2. every market statistic from Yahoo's daily prices truncated at AS_OF (no split or distribution: the close is the price as traded);
     the P/E window runs from the listing (2008-04-23), up to ten years, and an excluded year's own days leave it;
  3. <OUT>/<AS_OF>/model.py = those facts + the frozen engine (retro/templates/awk_engine.py.tmpl).
No filing of 2008-2009 guides revenue, EPS or a margin, so the last full year's EPS stands (the rollover rule). From the Q4 2009 release
(2010-03-01) every year has an EPS guide in numbers: the current year's EPS is the latest numeric range's midpoint (or point) for it
(words keep the last range; the CRM, LLY and HON rule). No filing guides revenue or a margin in numbers, so BASE is the latest quarter's
operating revenue growth plus the net buyback and there is no guided margin step. The dividend is the latest declared rate.
From 2014 (retro/README.md, "AWK 2014-2017") the company's figures excluding only listed one-offs (`company_eps` with `excluding`: the
debt tender offer charge, the Freedom Industries chemical spill costs and settlement) are the history's EPS where a filing prints them,
the guides are on the same basis, and each 10-K vintage carries its own reading of every live theme (`theme_reads`).
From 2018 (retro/README.md, "AWK 2018-2021") the history holds the ten fiscal years to the latest one (each vintage's own ten, and a Q4
print's year cuts the earliest), EV and CRYPTO are among the themes read, and a statement's impairment line (Keystone, Q3 2018) is the
frozen definition's impairment charge.
From 2022 (retro/README.md, "AWK 2022-2026") the 10-K vintages take their statements' three years (no selected financial data in Item 6)
and carry the rest, GENAI and GLP1 are among the themes read, and an adjusted-only EPS range that also removes a recurring item gives no
field (`eps_adjusted_only`: the last range on a usable basis stands, the later ranges shown).
Weekly dates: one per ISO week, the week's last trading day, except in a week with an earnings release, where it is the first trading
day after its 'published' date.
"""
import argparse
import datetime as dt
import json
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, ".."))
sys.path.insert(0, HERE)
import retro_tool  # noqa: E402
from build_acn import MONTHS, load_series, minus_years, weekly_dates as earnings_weeks  # noqa: E402
from build_unp import money  # noqa: E402

FACTS = os.path.join(HERE, "facts", "AWK.json")
ENGINE = os.path.join(HERE, "templates", "awk_engine.py.tmpl")
OUT = os.path.join(ROOT, "staging", "retrospective", "AWK")
SYMBOL = "AWK"
GATE_RANGES = [("2008-01-01", "2009-12-31"), ("2010-01-01", "2013-12-31"), ("2014-01-01", "2017-12-31"), ("2018-01-01", "2021-12-31"),
               ("2022-01-01", "2026-12-24")]
LAST_BUILT = "2026-12-24"     # every filing was read to 2026-12-29 (AWK's last range, with its gap fill): later dates need its extension first
# rule T, the engine's signal thresholds: (BEAR, BASE, BULL, XBULL); the builder checks the fact sheet against them
ENGINE_THRESHOLDS = {"sales": (-10, -2, 6, 7), "om_gap": (2, 1, 0, -4), "opm": (-420, -200, 20, 180), "int_gap": (11, 8, 5, -28),
                     "ptm": (-630, -260, 120, 610)}
RULE_T_KEYS = {"sales": (1, False), "om_gap": (1, True), "opm": (10, False), "int_gap": (1, True), "ptm": (10, False)}
PRINT_KEYS = {"quarter", "fy", "q", "published", "source", "release", "release_time", "raw", "sales_b", "sales_pct", "om_gap_pp",
              "int_gap_pp", "op_margin_x", "op_margin_x_bp", "pretax_margin_x", "pretax_margin_x_bp", "eps_basis", "next_print",
              "fy_actual"}
LIVE_READ = {"OFFSHORE", "CLOUD", "ECOMMERCE", "STREAMING", "ENERGY_TRANSITION", "EV", "CRYPTO", "GENAI", "GLP1"}   # the live themes
                                       # the filings to 2026-11-27 were read for (CLOUD from 2012-10-30; the 2015 themes on the 10-Ks from
                                       # FY2013, EV and CRYPTO on the 10-Ks from FY2017, GENAI and GLP1 on the 10-Ks from FY2021,
                                       # `theme_reads`)
GUIDE_KINDS = {"eps_range", "eps_point", "eps_words", "eps_adjusted_only"}   # (AWK 2022-2026) an adjusted-only range that also removes
                                       # a recurring item gives no field (`field` False), shown in the guide line


def trading_days(symbol):
    closes, _ = retro_tool.fetch_prices(symbol, as_traded=True)
    return closes


def rule_t(rt, keys=RULE_T_KEYS):
    """Rule T thresholds from the annual values: XBULL best, BULL median, BASE worst, BEAR one median-to-worst step beyond
    the worst; rounded half up to whole percent (points) and to 10 bp."""
    out = {}
    for k, (unit, lower) in keys.items():
        assert (rt[k]["unit"], rt[k]["lower_is_better"]) == (unit, lower), (k, "the fact sheet's unit or direction differs")
        v = sorted(rt[k]["values"].values())
        assert len(v) >= 2, (k, "rule T needs at least two annual values")
        n = len(v)
        med = v[n // 2] if n % 2 else (v[n // 2 - 1] + v[n // 2]) / 2
        worst, best = (v[-1], v[0]) if lower else (v[0], v[-1])
        r = lambda x: math.floor(x / unit + 0.5) * unit
        out[k] = (r(worst + (worst - med)), r(worst), r(med), r(best))
        assert tuple(rt[k]["thresholds"][s] for s in ("BEAR", "BASE", "BULL", "XBULL")) == out[k], (k, "stored thresholds differ")
    return out


def check_rule_t_values(facts):
    """Re-derive rule T's annual changes from the first vintage's periods (the prospectus's selected data)."""
    v = facts["history_vintages"][0]
    assert all(facts["rule_t"][k]["source"] == v["source"] for k in RULE_T_KEYS)
    per = {int(y): p for y, p in v["periods"].items()}
    g = lambda k, y: (per[y][k] / per[y - 1][k] - 1) * 100
    m = lambda k, y: (per[y][k] + per[y]["impairment_m"]) / per[y]["revenue_m"]
    for y in range(min(per) + 1, max(per) + 1):
        want = {"sales": round(g("revenue_m", y), 2), "om_gap": round(g("om_m", y) - g("revenue_m", y), 2),
                "int_gap": round(g("interest_m", y) - g("revenue_m", y), 2),
                "opm": round((m("operating_income_m", y) - m("operating_income_m", y - 1)) * 1e4, 1),
                "ptm": round((m("pretax_m", y) - m("pretax_m", y - 1)) * 1e4, 1)}
        for k, w in want.items():
            assert abs(facts["rule_t"][k]["values"][str(y)] - w) < 1e-9, (k, y)


def check_print(p):
    """Re-derive a print's growth rates and margins from its raw published figures (they must match the fact sheet)."""
    assert set(p) <= PRINT_KEYS, (p["quarter"], sorted(set(p) - PRINT_KEYS), "a print field with no encoding yet; decide one first")
    r = p["raw"]
    g = lambda a, b: (b / a - 1) * 100
    m = lambda x, i, rv: (x + i) / rv * 100
    want = {"sales_pct": round(round(g(r["rev_prior_m"], r["rev_m"]), 2), 1),
            "om_gap_pp": round(g(r["om_prior_m"], r["om_m"]) - g(r["rev_prior_m"], r["rev_m"]), 1),
            "int_gap_pp": round(g(r["int_prior_m"], r["int_m"]) - g(r["rev_prior_m"], r["rev_m"]), 1),
            "op_margin_x": round(m(r["oi_m"], r["imp_m"], r["rev_m"]), 2),
            "op_margin_x_bp": round((m(r["oi_m"], r["imp_m"], r["rev_m"]) - m(r["oi_prior_m"], r["imp_prior_m"], r["rev_prior_m"])) * 100, 1),
            "pretax_margin_x": round(m(r["pti_m"], r["imp_m"], r["rev_m"]), 2),
            "pretax_margin_x_bp": round((m(r["pti_m"], r["imp_m"], r["rev_m"]) - m(r["pti_prior_m"], r["imp_prior_m"], r["rev_prior_m"])) * 100, 1)}
    for k, v in want.items():
        assert abs(p[k] - v) < 0.051 if k.endswith("_pp") or k == "sales_pct" else abs(p[k] - v) < 0.051, (p["quarter"], k, p[k], v)


def compose(as_of, facts):
    """The history on AS_OF: the latest vintage, a Q4 release's year until its 10-K, the company's figures excluding the impairment
    charge where public; loss and distorted years excluded, an excluded year that is not the latest taking the years before it.
    Returns None when no vintage is public."""
    vs = [v for v in facts["history_vintages"] if v["published"] <= as_of]
    if not vs:
        return None
    V = vs[-1]
    per = {int(y): dict(p) for y, p in V["periods"].items()}
    public = [p for p in facts["prints"] if p["published"] <= as_of]
    for p in public:
        check_print(p)
    extended = ""
    for p in public:
        a = p.get("fy_actual")
        if a and a["fy"] > max(per):      # the 10-K vintage, once out, wins; an old Q4 print never re-enters (AWK 2014-2017)
            per[a["fy"]] = {"revenue_m": a["revenue_m"], "pretax_m": a["pretax_m"], "impairment_m": a["impairment_m"],
                            "eps_gaap": a["eps_gaap"], "diluted_shares_m": a["diluted_shares_m"],
                            "one_off_test": {"loss": a["eps_gaap"] <= 0, "distorted": False, "kept": a["eps_gaap"] > 0}}
            extended += f", FY{a['fy'] % 100:02d} from {p['source']} ({p['published']})"
    company = {c["fy"]: c for c in facts["company_eps"] if c["published"] <= as_of}
    status = {}
    for y, q in sorted(per.items()):
        if y in company:
            c = company[y]
            ok = c["eps"] > 0
            status[y] = (c["eps"], ok, None if ok else f"a loss even on the company's figure (${c['eps']:.2f})",
                         f"the company's ${c['eps']:.2f} excluding {c.get('excluding', 'the impairment charge')} ({c['source']}, "
                         f"{c['published']}; GAAP "
                         f"{'$' if c['eps_gaap'] >= 0 else '$('}{abs(c['eps_gaap']):.2f}{')' if c['eps_gaap'] < 0 else ''})")
        else:
            t = q["one_off_test"]
            why = None
            if t["loss"]:
                why = (f"a GAAP loss, $({-q['eps_gaap']:.2f}) diluted from continuing operations ({V['source']}), with the goodwill and "
                       "other impairment charges in and no per-share figure without them in a filing public on " + as_of)
            elif t["distorted"]:
                why = "distorted by its impairment charges (the AAPL FY2002 test), with no per-share figure without them"
            status[y] = (q["eps_gaap"], why is None, why, "GAAP " + (f"${q['eps_gaap']:.2f}" if q["eps_gaap"] >= 0 else f"$({-q['eps_gaap']:.2f})"))
    last = max(per)
    cut = max([y for y, s in status.items() if not s[1] and y < last], default=None)
    years = [y for y in sorted(per) if (cut is None or y > cut) and y > last - 10]   # the ten fiscal years to the latest one (AWK
                                       # 2018-2021: no earlier date's history reaches eleven years, so no earlier model moves)
    kept = {y: status[y][0] for y in years if status[y][1]}
    excluded = {y: status[y][2] for y in years if not status[y][1]}
    cut_note = (f"FY{cut} is excluded ({status[cut][2]}) and is not the latest year, so it takes the years before it (the MU FY2003, "
                f"NEM, AMD and DOW rule)" if cut is not None else "")
    return {"V": V, "per": per, "status": status, "cut": cut, "cut_note": cut_note, "years": years, "kept": kept,
            "excluded": excluded, "extended": extended, "company": company, "public": public}


def gate(as_of, facts, awk):
    """The reasons a date cannot be built (empty: it passes the gate)."""
    why = []
    if as_of not in awk:
        why.append(f"no AWK close on {as_of}: Yahoo's AWK series starts on {facts['series_start']}, American Water's first day of "
                   "trading after RWE's initial public offering (RWE AG's own stock is another issuer's and is not substituted)")
    h = compose(as_of, facts)
    if h is None:
        why.append(f"no history of American Water's own in a filing public on {as_of} (the IPO prospectus is dated "
                   "after it)")
    elif not h["kept"]:
        st, V = h["status"], h["V"]
        usd = lambda v: f"${v:.2f}" if v >= 0 else f"$({-v:.2f})"
        losses = [y for y in sorted(st) if not st[y][1]]
        why.append(f"no full year of positive EPS remains in the history public on {as_of} ({V['source']}, the {V['kind']} of "
                   f"{V['published']}: diluted EPS from continuing operations " + ", ".join(f"{y} {usd(st[y][0])}" for y in sorted(st))
                   + f"): {losses[0]}-{losses[-1]} are losses with the goodwill impairment charges in and no per-share figure without "
                   f"them in a filing public on {as_of}"
                   + (" (the prospectus states their effect on net income in dollars only: nothing is derived)"
                      if facts["impairment_effects"]["published"] <= as_of else "")
                   + f", so FY{h['cut']}'s loss takes the years before it (the MU FY2003, NEM, AMD and DOW rule) and FY{max(st)}, the "
                   "latest, is excluded")
    if as_of > LAST_BUILT:
        why.append(f"after {LAST_BUILT}: the fact sheet holds the filings to {LAST_BUILT} (extend it first)")
    return why


def write_gate_md(secs, path):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8") as fh:
        fh.write("# AWK: the buildability gate\n\nGenerated by `retro/build_awk.py --gate-md` (retro/README.md, \"AWK\"). Each weekly date "
                 "and the reason method r2 cannot build it, or that it passes the gate (its model is in this folder). The dates take "
                 "each ISO week's last trading day, or in a week with an earnings release the first trading day after it.\n\n```\n")
        for sec in secs:
            for d, why in sec:
                fh.write(f"{d}  " + ("passes the gate (built)" if not why else "not built: " + "; ".join(why)) + "\n")
            n_pass = sum(1 for _, w in sec if not w)
            fh.write(f"{len(sec)} dates: {n_pass} pass the gate, {sum(1 for _, w in sec if w)} refused"
                     + ("; nothing written\n" if not n_pass else "\n"))
        fh.write("```\n")


def eps_guide(as_of, facts, cur_fy):
    """The current year's EPS guide: the latest public numeric range or point for CUR_FY (its midpoint), and the words published
    after it that restate it (no field: words keep the last range). Every public guide must be an EPS guide (no revenue or margin
    guide is encoded). Returns (guide or None, [words])."""
    pub = [g for g in facts["guides"] if g["published"] <= as_of]
    assert all(g.get("kind") in GUIDE_KINDS for g in pub), (as_of, "a guide needs its encoding first")
    cur = [g for g in pub if g["fy"] == cur_fy]
    fld = [g for g in cur if g["field"]]
    if not fld:
        assert not [x for x in cur if x["kind"] == "eps_adjusted_only"], (as_of, "an adjusted-only range with no usable range before it")
        return None, []
    g = fld[-1]
    return g, [w for w in cur[cur.index(g) + 1:] if not w["field"]]


def forward(as_of, facts, latest, cur_fy, g=None, words=()):
    """BASE's revenue input: no numeric revenue guide in any filing to 2017-12-31, so the latest quarter's operating revenue growth as
    reported. Returns (lo, hi, label, short, period, guide line)."""
    fy_now = f"FY{cur_fy % 100:02d}"
    lo = hi = latest["sales_pct"]
    if g is None:
        line = (f"{fy_now}: no revenue, EPS or margin guide in numbers (BASE takes {latest['quarter']} operating revenue growth as "
                f"reported): {facts['no_guide_note']}")
    else:
        rng = f"${money(g['lo'])}" if g["kind"] == "eps_point" else f"${money(g['lo'])}-${money(g['hi'])}"
        line = (f"{fy_now}: EPS guide {rng} ({g['source']}, {g['published']}: '{g['quote']}'; {g['why']})"
                + "".join(f"; then words, the range standing: '{w['quote']}' ({w['source']}, {w['published']})"
                          if w["kind"] == "eps_words" else
                          f"; then ${money(w['lo'])}-${money(w['hi'])}, the range standing: '{w['quote']}' ({w['source']}, "
                          f"{w['published']}; {w['why']})" for w in words)
                + f"; no revenue or margin guide in numbers (BASE takes {latest['quarter']} operating revenue growth as reported)")
    return lo, hi, f"no {fy_now} revenue guide in numbers, {latest['quarter']} operating revenues as reported", \
        f"{latest['quarter'][:2]} operating revenues", latest["quarter"], line


def build(as_of, facts, raw, spx, engine, out):
    if as_of not in raw:
        sys.exit(f"{as_of} is not a trading day")
    chart = retro_tool.chart(SYMBOL)
    assert not [e for e in chart.get("events", {}).get("splits", {}).values()
                if dt.datetime.utcfromtimestamp(e["date"]).date().isoformat() <= as_of], "a Yahoo split factor needs its encoding first"
    assert not [x for x in facts["splits"] + facts["distributions"] if x["published"] <= as_of], \
        "a split or distribution needs its encoding first"
    assert min(raw) == facts["series_start"]
    px = raw                                            # no split or distribution: Yahoo's close is the price as traded
    assert rule_t(facts["rule_t"]) == ENGINE_THRESHOLDS, "the engine's thresholds must follow rule T on the fact sheet's values"
    check_rule_t_values(facts)
    h = compose(as_of, facts)
    assert h and h["kept"], (as_of, "the gate passed with no history")
    V, per, public = h["V"], h["per"], h["public"]
    first_fy = max(per) + 1
    guide_fy = lambda p: p["fy"] + (1 if p["q"] == 4 else 0)
    prints = [p for p in public if guide_fy(p) >= first_fy]
    if not prints:
        sys.exit(f"{as_of}: no quarterly print after the FY{max(per)} history is in the fact sheet for this date")
    latest = prints[-1]
    i = public.index(latest)
    prev_p = public[i - 1] if i > 0 else None
    prev_seg = (prev_p["sales_pct"], prev_p["quarter"]) if prev_p else (None, "none")
    eps_hist, excluded = h["kept"], h["excluded"]
    cur_fy = max(per) + 1
    last_fy = max(eps_hist)
    fy_e, fy_e_s, fy_h, fy_now = f"FY{cur_fy}E", f"FY{cur_fy % 100:02d}E", f"FY{cur_fy + 2}E", f"FY{cur_fy % 100:02d}"
    nq = latest["q"]
    next_q = f"Q{nq % 4 + 1} {latest['fy'] + (1 if nq == 4 else 0)}"

    # ── current-FY EPS: the latest numeric EPS guide for the year (its midpoint), else the last full year's EPS stands ──
    excluded_tail = "".join(f" (FY{y % 100:02d} is excluded: {excluded[y]})" for y in range(last_fy + 1, cur_fy) if y in excluded)
    g, g_words = eps_guide(as_of, facts, cur_fy)
    if g is None:
        eps_now = eps_hist[last_fy]
        eps_label = f"{fy_e}: no EPS guide, FY{last_fy % 100:02d}'s ${money(eps_now)} ({h['status'][last_fy][3]}) stands" + excluded_tail
    else:
        eps_now = round((g["lo"] + g["hi"]) / 2, 4)
        eps_label = (f"{fy_e}: the point guide ${money(eps_now)} ({g['source']}, {g['published']})" if g["kind"] == "eps_point" else
                     f"{fy_e}: the guide's midpoint ${money(eps_now)} (${money(g['lo'])}-${money(g['hi'])}, {g['source']}, "
                     f"{g['published']})") + ((" (later words keep the range)" if all(w["kind"] == "eps_words" for w in g_words) else
                        " (later words and adjusted-only ranges with no field keep the range)") if g_words else "")
    lo, hi, fwd_label, fwd_short, fwd_period, guide_text = forward(as_of, facts, latest, cur_fy, g, g_words)
    fwd = [lo, hi]

    # ── market statistics, prices truncated at AS_OF, from the listing (the listing rule) ──
    start = facts["listing_date"]
    days = sorted(d for d in px if start <= d <= as_of)
    close = px[as_of][2]
    yr = [d for d in px if minus_years(as_of, 1) < d <= as_of and d >= facts["listing_date"]]
    low52, high52 = min(px[d][1] for d in yr), max(px[d][0] for d in yr)
    common = sorted(d for d in yr if d in spx)
    ra = [math.log(px[common[k]][2] / px[common[k - 1]][2]) for k in range(1, len(common))]
    rm = [math.log(spx[common[k]][2] / spx[common[k - 1]][2]) for k in range(1, len(common))]
    ma, mm = sum(ra) / len(ra), sum(rm) / len(rm)
    vol = (sum((x - ma) ** 2 for x in ra) / len(ra)) ** 0.5 * 252 ** 0.5
    beta = (sum((x - ma) * (y - mm) for x, y in zip(ra, rm)) / len(ra)) / (sum((y - mm) ** 2 for y in rm) / len(rm))
    eps = {**eps_hist, cur_fy: eps_now}
    fy = lambda d: min(int(d[:4]), cur_fy)
    window = [d for d in days if d > minus_years(as_of, 10) and (h["cut"] is None or fy(d) > h["cut"])]   # a cut year takes its days
    gone = sorted({fy(d) for d in window} & set(excluded))
    window = [d for d in window if fy(d) not in excluded]
    assert window, (as_of, "an empty P/E window")
    assert all(fy(d) in eps for d in window), (as_of, "P/E window needs EPS for every fiscal year")
    years = (dt.date.fromisoformat(as_of) - dt.date.fromisoformat(window[0])).days / 365.25
    window_label = ("10-yr" if years > 9.9 else f"{years:.1f}-yr" if years >= 1 else f"{len(window)}-trading-day") + "".join(
        f" ex-FY{y % 100:02d}" for y in gone)
    pe = {d: px[d][2] / eps[fy(d)] for d in window}
    srt = sorted(pe.values())
    qtl = lambda p: round(srt[int(p * (len(srt) - 1))], 1)
    pctl = {"p5": qtl(.05), "p10": qtl(.10), "p25": qtl(.25), "median": qtl(.5), "p75": qtl(.75), "p90": qtl(.9), "max": round(srt[-1], 1)}
    pe_now_pctl = round(sum(v <= close / eps_now for v in srt) / len(srt) * 100)
    yearly = []
    for y in sorted({d[:4] for d in window}):
        dd = min((d for d in window if d.startswith(y)), key=lambda d: pe[d])
        yearly.append((y, round(pe[dd], 1), dd))
    ref = min(yr, key=lambda d: px[d][2])

    # ── durability and themes, from the vintage's own words ──
    dq = V["durability_quotes"]
    why = (f"FY{max(per) % 100:02d} history ({V['source']}, the {V['kind']}): {V['no_cyclical']}, so the kind is DURABLE (label "
           f"only; the LLY, AMD and DOW rule): a regulated water and wastewater utility, '{dq[2]}' Its revenue rests on usage and rates: "
           f"'{dq[0]}' and weather: '{dq[1]}'")
    live = sorted(((t["live_from"], k, t["scope"]) for k, t in retro_tool.load_taxonomy()["themes"].items() if t["live_from"] <= as_of))
    live_k = [k for _, k, _ in live]
    assert set(live_k) <= LIVE_READ, (as_of, "a live theme the AWK filings were not read for", live_k)
    scopes = ", ".join(f"{k} {'is scoped to' if n == 0 else 'to'} '{sc}'" for n, (_, k, sc) in enumerate(live))
    if "theme_reads" in V:      # from the FY2013 10-K: each live theme read on the vintage's own words (AWK 2014-2017)
        assert set(live_k) <= set(V["theme_reads"]), (as_of, "the vintage was not read for", live_k)
        why += (f"; of the live disruption themes, {scopes}: none names a water utility (the {V['kind']}: "
                + "; ".join(f"{k}: {V['theme_reads'][k]}" for k in live_k) + ")")
    else:
        assert set(live_k) <= {"OFFSHORE", "CLOUD"}, (as_of, "a 2015 theme needs a vintage with `theme_reads`", live_k)
        words = ["offshore", "outsourcing"] + (["cloud"] if "CLOUD" in live_k else [])
        assert set(words) <= set(V.get("absent_words", ["offshore", "outsourcing"])), (as_of, "the vintage was not read for", words)
        why += (f"; of the live disruption themes, {scopes}: none names a water utility (the {V['kind']} does not use the words "
                + ", ".join(f"'{w}'" for w in words[:-1]) + f" or '{words[-1]}', asserted)")
    stage, watch, factors = "none", [], []
    sig_name, trigger = "Disruption theme: none in scope", "No live disruption theme covers a regulated water utility"
    theme_summary = "no theme in the registry is live for a water utility on this date; none has dated evidence"
    key_tail = ("Rate cases set revenue, weather sets usage, and the goodwill\n"
                "  left from RWE's 2003 purchase can be written down again.")
    cat3 = f"(3) The {fy_now} outlook — {fwd_label}"
    cat4 = (f"(4) Rate relief against costs — O&M {latest['om_gap_pp']:+.1f}pp and interest {latest['int_gap_pp']:+.1f}pp against revenue "
            f"growth in {latest['quarter']}: the regulatory lag")

    after_print = [p for p in prints if p["published"] < as_of and not any(p["published"] < d < as_of for d in days)]
    tag = f"(day after the {after_print[-1]['quarter']} print)" if after_print else f"(pre-{next_q} print)"
    same_day = [p for p in prints if p["published"] == as_of]
    if same_day:   # a print dated AS_OF: released before that open, or after the previous close (a Thursday evening's Friday: AVGO)
        rt = same_day[-1]["release_time"]
        assert "(before the open)" in rt or rt[:10] < as_of, (as_of, same_day[-1]["quarter"])
        tag = f"(day of the {same_day[-1]['quarter']} print, public before the close)"

    company = facts["company"]
    divs = [d for d in facts["dividends"] if d["published"] <= as_of]
    div = divs[-1]
    dividend = round(div["per_share_q"] * 4, 2)
    dq_ = f"{div['per_share_q']:.4f}".rstrip("0")         # $0.20, $0.455, $0.6025: the rate as declared, at least two decimals
    dq_ += "0" * max(0, 2 - len(dq_.split(".")[1]))
    div_line = (f"CONS_DIVIDEND = {dividend:.2f}   # ${dq_} a quarter, the latest declared rate: '{div['quote']}' "
                f"({div['source']})")
    ids = [V["source"]] + [c["source"] for c in h["company"].values()] + [p["source"] for p in prints] + \
        ([prev_p["source"]] if prev_p else []) + [div["source"]] + ([g["source"]] + [w["source"] for w in g_words] if g else [])
    sources = [dict(id=x, **facts["sources"][x]) for x in dict.fromkeys(ids)]
    sources.append({"id": "Y0", "published": as_of,
                    "title": "Yahoo Finance daily prices, American Water Works Company, Inc. (NYSE: AWK) and S&P 500, truncated at AS_OF",
                    "url": "https://finance.yahoo.com/quote/AWK/history",
                    "supports": f"close ${close:.2f} as traded on AS_OF, 52-week range, realized vol, beta, the {window_label} P/E "
                                f"distribution from the listing ({window[0]})"})
    for s in sources:
        assert s["published"] <= as_of, (as_of, s["id"])

    latest_keys = ("quarter", "release", "sales_b", "sales_pct", "om_gap_pp", "int_gap_pp", "op_margin_x", "op_margin_x_bp",
                   "pretax_margin_x", "pretax_margin_x_bp")
    LATEST = {k: latest[k] for k in latest_keys}
    LATEST["eps_x"], LATEST["eps_x_prior"] = latest["raw"]["eps_x"], latest["raw"]["eps_x_prior"]
    rev = {y: round(per[y]["revenue_m"] / 1000, 3) for y in h["years"]}
    shares = {y: per[y]["diluted_shares_m"] for y in h["years"]}
    # the last kept year's pre-tax margin and tax rate excluding the impairment charge: its Q4 release's full-year reconciliation
    q4 = next(p["fy_actual"] for p in public if p.get("fy_actual") and p["fy_actual"]["fy"] == last_fy)
    q4m = q4["pretax_margin_x"]
    tax_rate = round(q4["tax_x_m"] / q4["pretax_x_m"], 4)
    r_ = latest["raw"]
    mm = lambda v: f"${v:,.1f}M" if v >= 0 else f"$({-v:,.1f})M"     # a loss in parentheses, as the releases print it
    activity = (f"Activity: operating revenues {mm(r_['rev_m'])} vs {mm(r_['rev_prior_m'])}; operation and maintenance "
                f"{mm(r_['om_m'])} vs {mm(r_['om_prior_m'])}; impairment charge {mm(r_['imp_m'])} vs {mm(r_['imp_prior_m'])}; "
                f"interest, net {mm(r_['int_m'])} vs {mm(r_['int_prior_m'])}; income (loss) before income taxes {mm(r_['pti_m'])} vs "
                f"{mm(r_['pti_prior_m'])}; GAAP diluted EPS {r_['eps_q']:.2f} vs {r_['eps_q_prior']:.2f}")
    fy_rev = rev[max(rev)] * (1 + sum(fwd) / 2 / 100)
    fy_rev_label = f"{fwd_label}, applied to the year"
    ry = sorted(rev)
    g_ = (rev[ry[-1]] / rev[ry[-2]] - 1) * 100 if len(ry) > 1 and ry[-2] == ry[-1] - 1 else None
    franchise = (f"Franchise: FY{max(per) % 100:02d} operating revenues " + (f"{g_:+.1f}%" if g_ is not None else "(no prior year in the history)")
                 + f"; {latest['quarter'].split()[0]} operating revenues {latest['sales_pct']:+.1f}%, operating margin ex impairment "
                 f"{latest['op_margin_x']:.1f}%")
    cash = f"Cash and cash equivalents ${r_['cash_m'] / 1000:.3f}B ({latest['quarter']} release), " if r_["cash_m"] is not None else ""
    R = repr
    norm_note = (V["eps_basis"] + "; " + "; ".join(f"FY{y} {h['status'][y][3]}" for y in h["years"])
                 + (f"; {h['cut_note']}" if h["cut_note"] else "") + (f"; extended{h['extended']}" if h["extended"] else ""))
    head = f'''#!/usr/bin/env python3
"""
AWK Signal Model  ·  RETROSPECTIVE as of {as_of}  {tag}  (methodology v2, retro method r2)
──────────────────────────────────────────────────────────────────────
{company} (NYSE: AWK)  ·  regulated water and wastewater utility
Generated by retro/build_awk.py from retro/facts/AWK.json: the constants below are the facts public on
AS_OF; the engine underneath derives every scenario input from them by frozen rules. Do not edit by hand.

Format: segment bridge → signal dashboard → bear anatomy → updated EPP →
        conservative growth → volatility context → probability → robustness
"""

# ── RETROSPECTIVE FRAME ───────────────────────────────────────────────────────
TICKER      = "{SYMBOL}"
LISTED_SYMBOL = "AWK"
COMPANY     = {R(company)}
AS_OF       = "{as_of}"
PRICE_DATE  = "{as_of}"
METHODOLOGY = ("house v2 (EPP-distance adjustment), 6-section format; retro method r2: scenario inputs "
               "derived from dated facts by frozen rules (retro/README.md); regulated water utility signals")
SOURCES = {json.dumps(sources, ensure_ascii=False, indent=4)}

# Durability as judged on AS_OF from the dated facts above.
PIT_PROFILE = {{
    "kind": "DURABLE",
    "risk": 2,
    "why": {R(why)},
    "theme_watch": {R(watch)},
    "evidence": [],
}}

# ── FACTS: market (prices truncated at AS_OF, as traded on each day) ──────────
CURRENT_PRICE   = {close:.2f}   # USD, NYSE close {as_of}
REQUIRED_RETURN = 0.15
HORIZON_YEARS   = 2
PE_PCTL         = {R(pctl)}   # current-FY P/E over the window below
PE_NOW_PCTL     = {pe_now_pctl}    # share of those daily P/Es at or below the AS_OF one
WINDOW_LABEL    = {R(window_label)}   # P/E window: {window[0]} .. AS_OF
YEARLY_MIN_PE   = {R(yearly)}   # (calendar year, lowest P/E, date)
VOL_ANNUAL_PCT  = {vol:.3f}   # 1-yr realized, daily log returns (from the listing while under a year)
VOL_BETA        = {beta:.2f}    # 1-yr beta vs S&P 500
VOL_52W_LOW     = {low52:.2f}
VOL_52W_HIGH    = {high52:.2f}
REF_LOW         = {px[ref][2]:.2f}   # lowest close of the last 52 weeks, {ref}
REF_LOW_LABEL   = {R(MONTHS[int(ref[5:7]) - 1])}

# ── FACTS: company history ({V["source"]}, vintage {V["published"]}{h["extended"]}) ──
EPS_NORM      = {R({y: round(v, 4) for y, v in eps_hist.items()})}   # {norm_note}
REVENUE_HIST  = {R(rev)}   # operating revenues, USD bn; {V["revenue_note"]}, the years of the history
SHARES_HIST   = {R({y: round(v, 3) for y, v in shares.items()})}   # {V["shares_note"]}, millions
FY_E, FY_E_S, FY_H, FY_PREV = {R(fy_e)}, {R(fy_e_s)}, {R(fy_h)}, {R(f"FY{max(per) % 100:02d}")}
PREV_FY_MARGIN = {q4m}   # pre-tax margin of FY{last_fy % 100:02d} excluding the impairment charge (the {q4["fy"]} release's twelve months)
CHECK_PRETAX_MARGIN = {q4m}   # FY{last_fy % 100:02d}'s pre-tax margin excluding the impairment charge, the last year in the EPS history
TAX_RATE      = {tax_rate}   # the provision plus the impairment charge's tax benefit, on pre-tax income excluding the charge (FY{last_fy % 100:02d})
{div_line}
VOL_DIVIDEND  = CONS_DIVIDEND
MARGIN_SIGNAL_NAME = "Pre-tax margin ex imp. change"
KIND_TEXT     = "A regulated water and wastewater utility"
EPS_Q_BASIS   = {R(latest["eps_basis"])}

# ── FACTS: latest print ({latest["source"]}, published {latest["published"]}) and {fy_now} outlook ──
LATEST          = {R(LATEST)}
PREV_SEG        = {R(prev_seg)}
EPP_TODAY_EPS   = {eps_now}   # {eps_label}
EPS_LABEL       = {R(eps_label)}
FWD_GUIDE       = {R(tuple(fwd))}   # BASE's revenue input (no revenue guide in numbers: the latest quarter's operating revenue growth)
FWD_GUIDE_LABEL, FWD_PERIOD, FWD_BASIS_SHORT = {R(fwd_label)}, {R(fwd_period)}, {R(fwd_short)}
GUIDE_TEXT      = {R(guide_text)}
MARGIN_GUIDED   = False   # no margin guide: no guided step; the signal uses the latest quarter's change
FY_MARGIN_BASE  = {q4m}
FY_REVENUE_B    = {fy_rev:.4f}
FY_REVENUE_LABEL = {R(fy_rev_label)}
SHARES_DIL_B    = {round(r_["dil_sh_m"] / 1000, 6)!r}   # diluted shares, bn ({latest["quarter"]})
GROUPS          = {R([tuple(g) for g in V["groups"]])}
GROUPS_BASIS    = {R(V["groups_basis"])}
NEXT_PRINT      = {R(latest["next_print"])}
SHARE_GAIN_TEXT = {R(franchise)}
BALANCE_TEXT    = {R(cash + f"dividend ${dividend:.2f} a year")}
ACTIVITY_TEXT   = {R(activity)}
CAPITAL_RETURN  = {R(f"a ${dividend:.2f} dividend a year; no share repurchases; new shares reach BASE through the diluted share count")}
THEME_FACTORS   = {R(factors)}
THEME_SIGNAL_NAME    = {R(sig_name)}
THEME_SIGNAL_TRIGGER = {R(trigger)}
THEME_SUMMARY        = {R(theme_summary)}
KEY_TRIGGER_TAIL     = {R(key_tail)}
CATALYST_3      = {R(cat3)}
CATALYST_4      = {R(cat4)}
'''
    os.makedirs(os.path.join(out, as_of), exist_ok=True)
    with open(os.path.join(out, as_of, "model.py"), "w", encoding="utf-8") as fh:
        fh.write(head + engine)
    return tag, latest["quarter"], stage


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("dates", nargs="*")
    ap.add_argument("--weekly", nargs=2, metavar=("START", "END"))
    ap.add_argument("--gate-md", action="store_true")
    ap.add_argument("--check", nargs=2, metavar=("START", "END"))
    ap.add_argument("--json", action="store_true")
    ap.add_argument("--out", default=OUT)
    a = ap.parse_args()
    with open(FACTS, encoding="utf-8") as fh:
        facts = json.load(fh)
    with open(ENGINE, encoding="utf-8") as fh:
        engine = fh.read()
    awk, spx = trading_days(SYMBOL), trading_days("^GSPC")
    assert min(awk) == facts["series_start"], (min(awk), "Yahoo's AWK series no longer starts where the fact sheet says")
    g = lambda d: gate(d, facts, {k: c for k, c in awk.items() if k <= d})
    wk = lambda r0, r1: earnings_weeks(r0, r1, sorted(spx), facts["prints"])
    if a.gate_md:
        secs = [[(d, g(d)) for d in wk(s, e)] for s, e in GATE_RANGES]
        write_gate_md(secs, os.path.join(a.out, "GATE.md"))
        print(f"{os.path.join(a.out, 'GATE.md')}: " + ", ".join(f"{len(s)} dates ({sum(1 for _, w in s if not w)} pass)" for s in secs))
        return
    rng = a.check or a.weekly
    dates = list(a.dates) + (wk(*rng) if rng else [])
    dates = sorted(set(dates))
    for d in dates:
        if d not in spx:
            sys.exit(f"{d} is not a trading day")
    passing, refused = [], {}
    for d in dates:
        why = g(d)
        (refused.__setitem__(d, why) if why else passing.append(d))
    if a.check:
        print(json.dumps(passing) if a.json else "\n".join(passing))
        return
    raw, spx3 = (load_series(SYMBOL), load_series("^GSPC")) if passing else (None, None)
    built = 0
    for d in dates:
        if d in refused:
            print(f"{d}  not built: " + "; ".join(refused[d]))
        else:
            tag, q, stage = build(d, facts, raw, spx3, engine, os.path.abspath(a.out))
            built += 1
            print(f"{d}  {tag:<44}  latest print {q:<8}  theme evidence: {stage}")
    print(f"{len(dates)} dates: {len(passing)} pass the gate, {len(refused)} refused; {built} built")


if __name__ == "__main__":
    main()
