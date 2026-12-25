#!/usr/bin/env python3
"""How far each PRU 2022-2026 judgement call moves the classes: rebuild the range's 259 dates with one encoding changed (into a scratch
folder) and classify offline with retro_tool's own classifier. No outcome is read.

    python3 retro/generators/pru/sens_pru_2022.py <scratch-out> [--part 1/2]
"""
import contextlib
import copy
import io
import json
import multiprocessing
import os
import re
import runpy
import shutil
import sys
import types
from collections import Counter

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
import build_pru as B  # noqa: E402
import retro_tool as T  # noqa: E402

argv = sys.argv[1:]
opt = lambda k, x: (argv.pop(argv.index(k) + 1), argv.remove(k))[0] if k in argv else x
PART, PARTS = map(int, opt("--part", "1/1").split("/"))
OUT = argv[0]
facts0 = json.load(open(B.FACTS, encoding="utf-8"))
engine0 = open(B.ENGINE, encoding="utf-8").read()
raw, spx = B.load_series(B.SYMBOL), B.load_series("^GSPC")
dates = B.weekly_dates("2022-01-03", "2026-12-18", sorted(raw), facts0["prints"])
assert len(dates) == 259
tax = T.load_taxonomy()


def variant(*pairs):
    """A copy of build_pru with lines of its source replaced (the module on disk is untouched)."""
    src = open(B.__file__, encoding="utf-8").read()
    for old, new in pairs:
        assert src.count(old) == 1, old
        src = src.replace(old, new)
    m = types.ModuleType("build_pru_variant")
    m.__file__ = B.__file__
    exec(compile(src, B.__file__, "exec"), m.__dict__)
    return m


def facts_with(fn):
    f = copy.deepcopy(facts0)
    fn(f)
    return f




def drop12(f):
    """FY2012 out, its long-term care charge counted as a one-off."""
    for v in f["history_vintages"]:
        if v["eps_normalized"].pop("2012", None):
            v["eps_excluded"]["2012"] = "test"


def set_eps(year, eps):
    """One year's EPS replaced in every vintage that holds it, a year left out put back."""
    def fn(f):
        for v in f["history_vintages"]:
            if year in v["eps_normalized"] or year in v["eps_excluded"]:
                v["eps_excluded"].pop(year, None)
                v["eps_normalized"][year] = eps
                v["eps_normalized"] = dict(sorted(v["eps_normalized"].items()))
    return fn


def scale21(f):
    """FY2021 without its goodwill charge ($837M after tax) and the joint venture gain ($378M, taxed at 21%), over 390.1M shares."""
    for v in f["history_vintages"][16:]:
        if "2021" in v["eps_normalized"]:
            v["eps_normalized"]["2021"] = round(v["eps_normalized"]["2021"] + (837 - 378 * 0.79) / 390.1, 2)


def aoi(f):
    """The company's adjusted operating income per share, the loss years back in, each year as the latest release gives it."""
    val = {"2011": 5.83, "2012": 6.40, "2013": 9.67, "2014": 9.21, "2015": 10.04, "2016": 9.13, "2017": 10.58, "2018": 11.69, "2019": 11.24, "2020": 9.72, "2021": 14.40, "2022": 10.31, "2023": 11.88, "2024": 12.62, "2025": 14.43}
    first = {(15, "2020"): 10.21, (16, "2021"): 14.58, (17, "2021"): 14.58, (17, "2022"): 9.46, (19, "2023"): 11.62}
    for i, v in enumerate(f["history_vintages"]):
        if i >= 15:
            v["eps_normalized"] = {y: first.get((i, y), val[y]) for y in sorted([*v["eps_normalized"], *v["eps_excluded"]])}
            v["eps_excluded"] = {}


def no_supplement(f):
    """The supplement of 2023-04-13 no vintage: 2021 and 2022 on the old accounting until the FY2023 10-K."""
    old, new = [v for v in f["history_vintages"] if v["fy_label"] == "FY22"]
    old["theme_notes"] = new["theme_notes"]            # the same 10-K's readings, with that of the theme live from 2023-08-08
    f["history_vintages"].remove(new)


def benefits_alone(f):
    """From 2023 policyholders' benefits without the change in estimates of the liability for future policy benefits."""
    for p in f["prints"]:
        x = [[float(c.replace(",", "").replace("(", "-").replace(")", "")) for c in w.split(" | ")[1:]] for w in p["rows"] if w.startswith("Change in estimates of liability")]
        if p["fy"] < 2023:
            assert not x
            continue
        est = [x[0][k] - x[1][k + 2] for k in (0, 1)] if p["q"] == 4 else x[0][:2]
        p["raw"]["benefits_m"] -= est[0]
        p["raw"]["benefits_prior_m"] -= est[1]
        p.update(B.derived(p["raw"]))


def early(f):
    """Every quarter and the 10-K's year at the day of the results release (not all their lines were public then: a test only)."""
    rel = {s["quarter"]: s["published"] for s in f["releases"]}
    for p in f["prints"]:
        p["published"] = rel.get(p["quarter"], p["published"])
        s = f["sources"][p["source"]]
        s["published"] = min(s["published"], p["published"])
    for v in f["history_vintages"][1:]:
        if v["sources"][0] not in ("PR71", "PR202"):
            v["published"] = f["sources"][v["sources"][0]]["published"]
    f["dividends"].sort(key=lambda d: d["published"])


def flat(f):
    for v in f["history_vintages"]:
        v["diluted_shares_m"] = {y: 480.0 for y in v["diluted_shares_m"]}


def ex_aoci(f):
    for p in f["prints"]:
        a, b = [float(x) for x in re.findall(r"\d+\.\d\d", p["rows"][-1])][:2]
        p["raw"]["bvps"], p["raw"]["bvps_prior"] = a, b
        p["bvps_pct"] = B.derived(p["raw"])["bvps_pct"]


def keep_days(f):
    """The days of the years left out stay in the P/E window, at the EPS of the last usable year before them (BULL, XBULL and BEAR then see it too)."""
    for v in f["history_vintages"][15:]:
        for y in sorted(v["eps_excluded"]):
            before = [k for k in v["eps_normalized"] if k < y]
            if before:
                v["eps_normalized"][y] = v["eps_normalized"][max(before)]
                v["eps_excluded"].pop(y)
        v["eps_normalized"] = dict(sorted(v["eps_normalized"].items()))


FWD = '    fwd = [latest["sales_pct"]] * 2\n'
WIN = '    window = [d for d in days if d > minus_years(as_of, 10) and'
KEYS = ("pf_pct", "ben_bp", "nii_pct", "bvps_pct", "pretax_margin_bp")


def signals(vals):
    e = engine0
    for k, v in zip(KEYS, vals):
        if v is not None:
            assert e.count(f'_val("{k}")') == 1, k
            e = e.replace(f'_val("{k}")', v)
    return e


V = {
    "main": (facts0, engine0, B),
    "EPS at the company's adjusted operating income, the loss years back in": (facts_with(aoi), engine0, B),
    "FY2017 without the tax benefit ($11.25)": (facts_with(set_eps("2017", 11.25)), engine0, B),
    "FY2018 without the long-term care charge, taxed at 21% ($12.20)": (facts_with(set_eps("2018", 12.20)), engine0, B),
    "FY2020 kept, without the loss on the Korean sale (about $1.07)": (facts_with(set_eps("2020", 1.07)), engine0, B),
    "FY2021 without its goodwill charge and the joint venture gain": (facts_with(scale21), engine0, B),
    "the supplement of 2023-04-13 no vintage": (facts_with(no_supplement), engine0, B),
    "policyholders' benefits without the change in estimates": (facts_with(benefits_alone), engine0, B),
    "FY2012 out, the long-term care charge counted as a one-off": (facts_with(drop12), engine0, B),
    "every quarter and year dated from its release": (facts_with(early), engine0, B),
    "the days of the years left out kept in the P/E window": (facts_with(keep_days), engine0, B),
    "BASE on premiums and policy charges": (facts0, engine0, variant((FWD, '    fwd = [latest["pf_pct"]] * 2\n'))),
    "BASE at no growth": (facts0, engine0, variant((FWD, '    fwd = [0.0] * 2\n'))),
    "a five-year P/E window": (facts0, engine0, variant((WIN, WIN.replace("10)", "5)")))),
    "a flat share history": (facts_with(flat), engine0, B),
    "book value without other comprehensive income": (facts_with(ex_aoci), engine0, B),
    "the benefit signal at BASE": (facts0, signals((None, "240.0", None, None, None)), B),
    "every data signal at its BEAR value": (facts0, signals(("-10.0", "620.0", "-13.0", "1.0", "-350.0")), B),
    "every data signal at its XBULL value": (facts0, signals(("14.0", "-260.0", "19.0", "9.0", "450.0")), B),
}
NAMES = ["main"] + list(V)[1:][PART - 1::PARTS]


def job(name):
    try:
        return run(name)
    except SystemExit as e:                            # the builder refuses with sys.exit, which a pool never returns
        raise RuntimeError(f"{name}: {e}")


def run(name):
    f, e, mod = V[name]
    out, res = os.path.join(OUT, f"v{list(V).index(name)}_{PART}"), {}
    for d in dates:
        with contextlib.redirect_stdout(io.StringIO()) as buf:
            mod.build(d, f, raw, spx, e, out)
            buf.seek(0), buf.truncate()
            g = runpy.run_path(os.path.join(out, d, "model.py"), run_name="__retro__")
        q = T.retro_classify(dict(g["RESULT"], report=buf.getvalue()), g["PIT_PROFILE"], tax)
        res[d] = (q["price_state"], g["RESULT"]["signal_short"])
    shutil.rmtree(out)
    return res


if __name__ == "__main__":
    with multiprocessing.get_context("fork").Pool(4) as pool:
        base, *rest = pool.map(job, NAMES, chunksize=1)
    print("main:", dict(Counter(x[0] for x in base.values())), dict(Counter(x[1] for x in base.values())))
    for name, r in zip(NAMES[1:], rest):
        ch = [d for d in dates if r[d][0] != base[d][0]]
        print(f"{name}: {len(ch)} classes, {sum(r[d][1] != base[d][1] for d in dates)} tiers {dict(Counter(f'{base[d][0]}->{r[d][0]}' for d in ch))} {(ch[0], ch[-1]) if ch else ''}")
