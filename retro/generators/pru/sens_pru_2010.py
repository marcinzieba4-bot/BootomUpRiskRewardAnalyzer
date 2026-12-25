#!/usr/bin/env python3
"""How far each PRU 2010-2013 judgement call moves the classes: rebuild the range's 209 dates with one encoding changed (into a scratch
folder) and classify offline with retro_tool's own classifier. No outcome is read.

    python3 retro/generators/pru/sens_pru_2010.py <scratch-out> [--part 1/2]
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
dates = B.weekly_dates("2010-01-04", "2013-12-31", sorted(raw), facts0["prints"])
assert len(dates) == 209
tax = T.load_taxonomy()
V09, V10, V11, V11R, V12 = "2010-03-01", "2011-02-28", "2012-02-27", "2012-04-27", "2013-02-25"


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


vint = lambda f, *pubs: [v for v in f["history_vintages"] if v["published"] in pubs]


def drop(f, year, *pubs):
    for v in vint(f, *pubs):
        v["eps_normalized"].pop(year, None)
        v["eps_excluded"][year] = "test"


def keep09(f):
    """FY2009 kept after the restatement too, at the figure each filing gives."""
    for p, x in ((V11R, 7.19), (V12, 7.27)):
        v = vint(f, p)[0]
        del v["eps_excluded"]["2009"]
        v["eps_normalized"]["2009"] = x


def aoi(f):
    """The company's adjusted operating income per share, 2008 back in, each year as the release or supplement in force gives it (2010 and
    2011 on the new accounting: the sum of the quarters), and every guide on it. 2002-2007 as in sens_pru.py."""
    old = {"2002": 2.00, "2003": 2.51, "2004": 3.59, "2005": 4.81, "2006": 6.06, "2007": 7.21, "2008": 2.69}
    new = {V09: {"2009": 5.58, "2008": 2.62}, V10: {"2009": 5.51, "2010": 6.27}, V11: {"2009": 5.51, "2010": 6.17, "2011": 6.41},
           V11R: {"2008": 2.67, "2009": 5.03, "2010": 5.72, "2011": 5.85}, V12: {"2008": 2.67, "2009": 5.03, "2010": 5.72, "2011": 5.83, "2012": 6.27}}
    for v in f["history_vintages"]:
        ys = [*v["eps_normalized"], *v["eps_excluded"]]
        v["eps_normalized"] = {y: {**old, **new.get(v["published"], {})}[y] for y in sorted(ys)}
        v["eps_excluded"] = {}
    for g in f["guides"]:
        m = re.search(r"range of \$([\d.]+) to \$([\d.]+)", g["text"])
        r = {"PR49": (5.60, 6.00), "PR65": (6.20, 6.60), "PR80": (7.50, 7.90), "PR93": (7.50, 7.90)}.get(g["source"]) or (tuple(map(float, m.groups())) if m else None)
        if r:
            g["eps_lo"], g["eps_hi"] = r


def net(f):
    for p, m in ((V09, {"2009": 7.63}), (V10, {"2009": 7.63, "2010": 5.75}), (V11, {"2009": 7.63, "2010": 5.75, "2011": 7.22}), (V11R, {"2010": 5.31, "2011": 6.93}),
                 (V12, {"2010": 5.32, "2011": 6.99, "2012": 0.94})):
        vint(f, p)[0]["eps_normalized"].update(m)
    for v in f["history_vintages"][3:]:
        v["eps_normalized"].update({y: x for y, x in {"2005": 6.30, "2006": 6.41, "2007": 7.51}.items() if y in v["eps_normalized"]})


def without_prt(f):
    """The $32 billion of pension transfer premiums taken out of the Q4 2012 quarter and of 2012, revenue and benefits alike."""
    p = next(p for p in f["prints"] if p["quarter"] == "Q4 2012")
    for k in ("revenue_m", "premiums_m", "benefits_m"):
        p["raw"][k] -= 32000
    p.update(B.derived(p["raw"]))
    vint(f, V12)[0]["revenue_usd_b"]["2012"] -= 32
    n = next(p for p in f["prints"] if p["quarter"] == "Q1 2013")
    n["raw"]["revenue_prev_q_m"] -= 32000
    n.update(B.derived(n["raw"]))


def early(f):
    """Every quarter and the 10-K's year at the day of the results release (their GAAP lines were not public then: a test only)."""
    rel = {s["quarter"]: s["published"] for s in f["releases"]}
    for p in f["prints"]:
        p["published"] = rel.get(p["quarter"], p["published"])
        s = f["sources"][p["source"]]
        s["published"] = min(s["published"], p["published"])
    for v in f["history_vintages"][1:]:
        if v["published"] != V11R:
            v["published"] = f["sources"][v["sources"][0]]["published"]
    f["dividends"].sort(key=lambda d: d["published"])


def from_2003(f):
    for v in f["history_vintages"]:
        v["pe_window_start"] = "2003-01-01"
        for k in ("eps_normalized", "revenue_usd_b", "diluted_shares_m", "eps_sources", "shares_sources"):
            v[k] = {y: x for y, x in v[k].items() if int(y) >= 2003}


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
    for v in f["history_vintages"]:
        for y in sorted(v["eps_excluded"]):
            v["eps_normalized"][y] = v["eps_normalized"]["2007"]
        v["eps_normalized"] = dict(sorted(v["eps_normalized"].items()))
        v["eps_excluded"] = {}


def consolidated(f):
    """The whole company's statement, the Closed Block Business in."""
    COL = {"revenue": "Total revenues", "premiums": "Premiums", "fees": "Policy charges", "nii": "Net investment income", "benefits": "Policyholders’ benefits", "pretax": "INCOME"}
    cells = lambda r: [0.0 if c.strip() == "—" else float(re.sub(r"[^\d.]", "", c)) * (-1 if "(" in c else 1) for c in r.split("|")[1:]]
    for p in f["prints"]:
        for k, lab in COL.items():
            rows = [cells(r) for r in p["rows"] if (r.startswith(lab) and "per share" not in r and len(r.split("|")) == 7)]
            now, prior = rows[0][2], rows[0][5]
            if p["q"] == 4:
                now, prior = now - rows[1][2], prior - rows[1][5]
            p["raw"][f"{k}_m"], p["raw"][f"{k}_prior_m"] = now, prior
        p["raw"]["revenue_prev_q_m"] = None
        p.update(B.derived(p["raw"]))
    tot = {"2002": 25.707, "2003": 27.298, "2004": 27.813, "2005": 31.330, "2006": 32.041, "2007": 33.793, "2008": 28.721, "2009": 32.335, "2010": 38.217, "2011": 49.030, "2012": 84.815}
    for v in f["history_vintages"]:
        v["revenue_usd_b"] = {y: tot[y] for y in v["revenue_usd_b"]}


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


def no_recast(f):
    vint(f, V11)[0]["cloud_note"] = vint(f, V11R)[0]["cloud_note"]      # the reading of the FY2011 10-K, needed from 2012-10-30
    f["history_vintages"] = [v for v in f["history_vintages"] if v["published"] != V11R]


V = {
    "main": (facts0, engine0, B),
    "FY2012 out, the long-term care charge counted as a one-off (FY11's EPS stands)": (facts_with(lambda f: drop(f, "2012", V12)), engine0, B),
    "FY2009 out from its first 10-K": (facts_with(lambda f: drop(f, "2009", V09, V10, V11)), engine0, B),
    "FY2009 kept after the restatement": (facts_with(keep09), engine0, B),
    "EPS and guides at the company's adjusted operating income": (facts_with(aoi), engine0, B),
    "EPS at net income per share": (facts_with(net), engine0, B),
    "the pension transfer premiums out of Q4 2012": (facts_with(without_prt), engine0, B),
    "every quarter and year dated from its release": (facts_with(early), engine0, B),
    "the restated supplement of April 2012 no vintage": (facts_with(no_recast), engine0, B),
    "history and window from 2003": (facts_with(from_2003), engine0, B),
    "the days of FY2008 and FY2009 kept in the P/E window at FY07's EPS": (facts_with(keep_days), engine0, B),
    "the whole company's statement": (facts_with(consolidated), engine0, B),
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
