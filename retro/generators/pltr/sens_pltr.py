#!/usr/bin/env python3
"""How far each PLTR judgement call moves the classes: rebuild the 150 dates with one encoding changed (in memory, into a scratch folder)
and classify offline with retro_tool's own classifier. No outcome is read. Four processes, about a minute.

    python3 retro/generators/panw/sens_pltr.py <scratch-out>
"""
import contextlib
import copy
import io
import json
import math
import multiprocessing as mp
import os
import runpy
import shutil
import sys
from collections import Counter

REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
sys.path.insert(0, os.path.join(REPO, "retro"))
import build_pltr as B  # noqa: E402
import retro_tool as T  # noqa: E402
from build_acn import load_series  # noqa: E402

OUT = sys.argv[1]
with open(B.FACTS, encoding="utf-8") as fh:
    F0 = json.load(fh)
with open(B.ENGINE, encoding="utf-8") as fh:
    E0 = fh.read()
RAW, SPX = load_series("PLTR"), load_series("^GSPC")
DATES = B.earnings_weeks("2024-02-05", B.LAST_BUILT, sorted(B.trading_days("^GSPC")), F0["prints"])
assert len(DATES) == 150
TAX = T.load_taxonomy()


def classify_all(facts, engine, tag):
    out, res = os.path.join(OUT, tag), {}
    shutil.rmtree(out, ignore_errors=True)
    for d in DATES:
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            B.build(d, facts, RAW, SPX, engine, out)
            g = runpy.run_path(os.path.join(out, d, "model.py"), run_name="__retro__")
        q = T.retro_classify(dict(g["RESULT"], report=buf.getvalue()), g["PIT_PROFILE"], TAX)
        res[d] = (q["price_state"], g["RESULT"]["signal_short"], g["RESULT"]["adj_gap"])
    shutil.rmtree(out, ignore_errors=True)
    return res


def years(vals):
    """The EPS history on other figures, in every vintage and Q4 release (the engine's rule needs the GAAP field equal)."""
    def fn(f):
        for v in f["history_vintages"]:
            if v["eps_normalized"]:
                v["eps_normalized"] = {y: vals.get(y, e) for y, e in v["eps_normalized"].items()}
                v["eps_gaap"] = dict(v["eps_normalized"])
        for p in f["prints"]:
            a = p.get("fy_actual")
            if a and str(a["fy"]) in vals:
                a.update(eps=vals[str(a["fy"])], eps_gaap=vals[str(a["fy"])])
    return fn


def unrounded():
    out = {}
    for p in F0["prints"]:
        if p.get("fy_actual"):
            a = p["fy_actual"]
            out[str(a["fy"])] = round(a["net_income_m"] / a["diluted_shares_m"], 4)
    return out


def base_on(fn):
    """BASE and the growth score on another growth figure: the engine's FWD_GUIDE read per latest print."""
    d = {p["quarter"]: fn(p) for p in F0["prints"]}
    e = E0
    old = "FWD_MID           = sum(FWD_GUIDE) / 2 / 100"
    assert e.count(old) == 1
    return e.replace(old, f"FWD_MID           = {d!r}[LATEST['quarter']] / 100")


def one_share_count(f):
    for v in f["history_vintages"]:
        v["diluted_shares_m"] = {y: 2300.0 for y in v["diluted_shares_m"]}
    for p in f["prints"]:
        if p.get("fy_actual"):
            p["fy_actual"]["diluted_shares_m"] = 2300.0


KEYS = (("revenue", "revenue_pct"), ("deferred", "deferred_pct"), ("gross_margin", "gross_margin_bp"), ("opex_gap", "opex_gap_pp"), ("op_margin", "op_margin_bp"))


def signals_at(col):
    e = E0
    for k, key in KEYS:
        old, v = f'float(LATEST["{key}"])', B.ENGINE_THRESHOLDS[k][col]
        assert e.count(old) == 1, key
        e = e.replace(old, repr(float(v)))
    return e


def flat_bull():
    """BULL and XBULL at BASE's rate: no slope from the first profitable years."""
    e = E0
    for old, new in (("if len(_FY) > 1 else None\n_RUNS", "if False else None\n_RUNS"), ("for y in _FY[1:] if y - 2 in EPS_NORM]   # runs", "for y in ()]   # runs")):
        assert e.count(old) == 1, old
        e = e.replace(old, new)
    return e


def thresholds(vals, unit, lower):
    v = sorted(vals, reverse=lower)      # worst first
    n = len(v)
    med = v[n // 2] if n % 2 else (v[n // 2 - 1] + v[n // 2]) / 2
    r = lambda x: float(math.floor(x / unit + 0.5) * unit)
    return r(v[0] + (v[0] - med)), r(v[0]), r(med), r(v[-1])


def put(e, k, new):
    old = ", ".join(repr(float(x)) for x in B.ENGINE_THRESHOLDS[k])
    assert e.count(old) == 1, (k, old)
    return e.replace(old, ", ".join(repr(x) for x in new))


def no_year(y0):
    e = E0
    for k, r in F0["rule_t"].items():
        e = put(e, k, thresholds([x for y, x in r["values"].items() if y != y0], r["unit"], r["lower_is_better"]))
    return e


def signal_values(e, key, by_quarter):
    """A signal's value per latest print: {quarter: (value, public from)}; before that date it is not reported (BASE)."""
    old = f'float(LATEST["{key}"])'
    assert e.count(old) == 1
    return e.replace(old, f"next((v for v, d in [{by_quarter!r}[LATEST['quarter']]] if d <= AS_OF), None)")


# Government and commercial revenue, USD thousands, from the 10-Qs (public with the release) and the 10-Ks (the fourth quarter, two weeks after it)
GOV = {(2022, 4): 293154, (2023, 1): 289070, (2023, 2): 301505, (2023, 3): 307603, (2023, 4): 324037, (2024, 1): 335373, (2024, 2): 370767, (2024, 3): 408341, (2024, 4): 455124,
       (2025, 1): 486963, (2025, 2): 552983, (2025, 3): 632676, (2025, 4): 729665, (2026, 1): 858410, (2026, 2): 990032, (2026, 3): 1145540}
COM = {(2022, 4): 215470, (2023, 1): 236116, (2023, 2): 231812, (2023, 3): 250556, (2023, 4): 284313, (2024, 1): 298965, (2024, 2): 307367, (2024, 3): 317175, (2024, 4): 372395,
       (2025, 1): 396892, (2025, 2): 450714, (2025, 3): 548416, (2025, 4): 677137, (2026, 1): 774173, (2026, 2): 945432, (2026, 3): 1167871}
GOV_Y, COM_Y = (255131, 345521, 610198, 897356, 1071776, 1222215), (340278, 397034, 482475, 644533, 834095, 1002797)
TENK = {2023: "2024-02-20", 2024: "2025-02-18", 2025: "2026-02-17"}
for p_ in F0["prints"]:
    assert abs((GOV[(p_["fy"], p_["q"])] + COM[(p_["fy"], p_["q"])]) / 1000 - p_["raw"]["rev_m"]) < 0.002, p_["quarter"]


def segments():
    g = lambda a, b: round((b / a - 1) * 100, 1)
    val = lambda d: {p["quarter"]: (g(d[(p["fy"] - 1, p["q"])], d[(p["fy"], p["q"])]), TENK[p["fy"]] if p["q"] == 4 else p["published"]) for p in F0["prints"]}
    e = E0
    for k, key, d, y in (("revenue", "revenue_pct", GOV, GOV_Y), ("deferred", "deferred_pct", COM, COM_Y)):
        e = signal_values(put(e, k, thresholds([g(a, b) for a, b in zip(y, y[1:])], 1, False)), key, val(d))
    return e


def liabilities():
    """Deferred revenue plus customer deposits, the contract liabilities; the annual values from the same balance sheets."""
    bal = (657.112, 794.811, 531.878, 463.337, 339.240, 486.253)      # the ends of 2018 to 2023, USD millions
    t = lambda r, s: r["deferred" + s + "_m"] + r["deposits" + s + "_m"]
    val = {p["quarter"]: (round((t(p["raw"], "") / t(p["raw"], "_prior") - 1) * 100, 1), p["published"]) for p in F0["prints"]}
    return signal_values(put(E0, "deferred", thresholds([round((b / a - 1) * 100, 1) for a, b in zip(bal, bal[1:])], 1, False)), "deferred_pct", val)


def without_sar(f):
    """The Q4 2024 quarter on the company's operating income without the one-time stock appreciation rights costs."""
    p = next(x for x in f["prints"] if x["quarter"] == "Q4 2024")
    p["raw"].update(oi_m=142.347, opex_m=p["raw"]["opex_m"] - 131.304)
    p.update(B.derived(p["raw"]))


EPS24X = round((462.190 + 85.705) / 2450.818, 4)       # the quarter's published adjustment (net of the company's tax effect) added to the year
CASES = {
    "base": (None, E0),
    "the company's adjusted EPS in every year ($0.25, $0.41, $0.75)": (years({"2023": 0.25, "2024": 0.41, "2025": 0.75}), E0),
    "FY2024 without the stock appreciation rights costs, derived": (years({"2024": EPS24X}), E0),
    "EPS unrounded (net income over diluted shares)": (years(unrounded()), E0),
    "BULL and XBULL at BASE's rate": (None, flat_bull()),
    "BASE on the full-year revenue guide's growth": (None, base_on(lambda p: sum(p["guide"]["year_growth"]) / 2)),
    "BASE on the latest quarter's growth, no guide": (None, base_on(lambda p: p["revenue_pct"])),
    "no net share change in BASE": (one_share_count, E0),
    "government and commercial revenue as the first two signals": (None, segments()),
    "deferred revenue with customer deposits": (None, liabilities()),
    "Q4 2024 margins without the one-time costs": (without_sar, E0),
    "rule T without 2020 (the listing's stock compensation)": (None, no_year("2020")),
    "every signal at its BEAR value": (None, signals_at(0)),
    "every signal at its XBULL value": (None, signals_at(3)),
}


def run(name):
    fn, e = CASES[name]
    f = copy.deepcopy(F0)
    if fn:
        fn(f)
    return name, classify_all(f, e, "c%02d" % list(CASES).index(name))


if __name__ == "__main__":
    with mp.Pool(4) as pool:
        res = dict(pool.imap_unordered(run, CASES))
    base = res["base"]
    live = {d: json.load(open(os.path.join(B.OUT, d, "analysis.json"))) for d in DATES}
    assert all(base[d][1] == live[d]["legacy_signal_short"] for d in DATES), "the offline run does not reproduce the archive"
    print("base:", dict(Counter(v[0] for v in base.values())), dict(Counter(v[1] for v in base.values())))
    for name in list(CASES)[1:]:
        r = res[name]
        mv = [d for d in DATES if r[d][0] != base[d][0]]
        tr = [d for d in DATES if r[d][1] != base[d][1]]
        print(f"{name}: {len(mv)} classes {dict(Counter(base[d][0] + '>' + r[d][0] for d in mv))} {mv[0] if mv else '-'}..{mv[-1] if mv else '-'}; "
              f"{len(tr)} tiers; last date {r[DATES[-1]]}")
