#!/usr/bin/env python3
"""How far each FDX 2018-2021 judgement call moves the classes: rebuild the 209 dates with one encoding changed (in memory, into a scratch folder) and classify
offline with retro_tool's own classifier. No outcome is read. The variants run in four processes.

    python3 retro/generators/fdx/sens_fdx_2018.py <scratch-out> [first variant] [last variant]
"""
import collections
import contextlib
import copy
import io
import json
import multiprocessing as mp
import os
import runpy
import shutil
import sys
import types

REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
sys.path.insert(0, os.path.join(REPO, "retro"))
import build_fdx as B  # noqa: E402
import retro_tool as T  # noqa: E402

OUT = os.path.abspath(sys.argv[1])
facts0 = json.load(open(B.FACTS, encoding="utf-8"))
engine0 = open(B.ENGINE, encoding="utf-8").read()
raw, spx = B.load_series("FDX"), B.load_series("^GSPC")
dates = B.weekly_dates("2018-01-01", "2021-12-31", sorted(raw), facts0["prints"])
assert len(dates) == 209
tax = T.load_taxonomy()
GAAP = {"2009": 0.31, "2011": 4.57, "2012": 6.41, "2013": 4.91, "2014": 7.48, "2015": 3.65, "2016": 6.51, "2017": 11.07, "2018": 16.79, "2019": 2.03, "2020": 4.90, "2021": 19.45}
SEAM = {"2011": 5.48, "2012": 7.24, "2013": 7.23}      # the FY2015 10-K's recast EPS less each year's remeasurement and listed items (its own footnotes; no filing prints the sums)
# the company's figure with the TNT Express integration expenses left in (each release's own row): $0.91, $1.36, $1.18, $0.80, $0.60
TNTIN = {"2017": 11.18, "2018": 13.95, "2019": 14.34, "2020": 8.70, "2021": 17.57}
# each release's range with the integration, realignment and other listed costs in (before the year-end remeasurement only)
WITH = {"FX73": [17.90, 18.30], "FX74": [15.65, 16.25], "FX75": [15.85, 16.45], "FX76": [12.65, 13.40], "FX77": [11.95, 13.10], "FX79": [10.00, 12.00], "FX80": [9.10, 10.35],
        "FX85": [16.80, 17.40], "FX86": [18.90, 19.90], "FX87": [18.25, 19.50], "FX88": [18.25, 19.25]}
TAX18 = {"2018": 12.79}                                # $15.31 less the other tax benefits the Q4 FY18 release lists and leaves in ($0.75, $0.94 and $0.83 a share)
REPORTED = {"Q3 FY18": (1001, 1025), "Q4 FY18": (1490, 1581), "Q1 FY19": (1071, 971), "Q2 FY19": (1168, 1115), "Q3 FY19": (911, 858), "Q4 FY19": (1316, 1328), "Q1 FY20": (977, 1071),
            "Q2 FY20": (554, 1168), "Q3 FY20": (411, 911), "Q4 FY20": (475, 1316), "Q1 FY21": (1590, 977), "Q2 FY21": (1465, 554), "Q3 FY21": (1005, 411), "Q4 FY21": (1797, 475),
            "Q1 FY22": (1398, 1590), "Q2 FY22": (1597, 1465)}
mg = lambda x, rev: round(x / rev * 100 + 0.0, 2)


def module(*pairs):
    src = open(B.__file__, encoding="utf-8").read()
    for old, new in pairs:
        assert src.count(old) == 1, old
        src = src.replace(old, new)
    m = types.ModuleType("build_fdx_variant")
    m.__file__ = B.__file__
    exec(compile(src, B.__file__, "exec"), m.__dict__)
    return m


def years_at(f, table, *years, since="2017-07-01"):
    """Each listed year's EPS from `table`, in every vintage and Q4 release in force from 2018 on."""
    for v in f["history_vintages"]:
        if v["published"] >= since:
            v["eps_normalized"].update({y: table[y] for y in years if y in v["eps_normalized"]})
    for p in f["prints"]:
        a = p.get("fy_actual")
        if a and p["published"] >= since:
            if str(a["fy"]) in years:
                a["eps"] = table[str(a["fy"])]
            if "prior_eps" in a:
                y = str(a["prior_eps"]["fy"])
                a["prior_eps"]["was"] = [v for v in f["history_vintages"] if v["published"] < p["published"]][-1]["eps_normalized"][y]
                a["prior_eps"]["eps"] = table[y] if y in years else a["prior_eps"]["eps"]


def ranges(f, table):
    for g in f["eps_guides"]:
        g["eps_guide"] = table.get(g["source"], g["eps_guide"])


def other(f, *statuses, drop=lambda g: False):
    f["guides"] = [g for g in f["guides"] if not (g.get("eps_status") in statuses or drop(g))]


def numeric(f, fy, sid, lo, hi):
    """A range read into words: a fiscal-year range of the release `sid`."""
    s = f["sources"][sid]
    f["eps_guides"].append({"fy": fy, "published": s["published"], "source": sid, "doc": "variant", "quote": "variant", "eps_guide": [lo, hi]})
    f["eps_guides"].sort(key=lambda g: g["published"])


def set_print(f, q, a, b):
    p = next(x for x in f["prints"] if x["quarter"] == q)
    r = p["raw"]
    r.update(oi_m=a, oi_prior_m=b)
    p.update(opm=mg(a, r["rev_m"]), opm_bp=round((mg(a, r["rev_m"]) - mg(b, r["rev_prior_m"])) * 100, 1))


def signals_at(col):
    e = engine0
    for k, t in (('LATEST["dom_pct"]', "dom"), ('LATEST["ip_pct"]', "ip"), ('LATEST["sales_pct"]', "revenue"), ('LATEST["yield_pct"]', "yield")):
        assert e.count(f"_f({k})") == 1, k
        e = e.replace(f"_f({k})", f"{float(B.ENGINE_THRESHOLDS[t][col])}")
    a = 'round((FY_MARGIN_BASE - PREV_FY_MARGIN) * 100, 1) if MARGIN_GUIDED else _f(LATEST["opm_bp"])'
    assert e.count(a) == 1
    return e.replace(a, f"{float(B.ENGINE_THRESHOLDS['op_margin'][col])}")


WIN = "    window = [d for d in days if d > minus_years(as_of, 10)]\n"
FWD = '    fwd = [latest["sales_pct"]] * 2\n'
GFW = 'fwd, margin_guided, fy_margin, prev_margin = list(g["rev_growth"]), True, g["op_margin"], g["op_margin_base"]'
MGS = '"rev_growth" in g and g["published"] > void]\n'
win = lambda n: ((WIN, WIN.replace(", 10)", f", {n})")),)
is_guide = lambda g: "rev_growth" in g
V = [
    ("main", None, None, ()),
    ("fiscal 2017 kept at $11.07", lambda f: [p["fy_actual"].pop("prior_eps", None) for p in f["prints"] if p["quarter"] == "Q4 FY18"] and years_at(f, GAAP, "2017"), None, ()),
    ("fiscal 2018-2021 at GAAP ($16.79, $2.03, $4.90, $19.45)", lambda f: years_at(f, GAAP, "2018", "2019", "2020", "2021"), None, ()),
    ("fiscal 2009-2016 at GAAP", lambda f: years_at(f, GAAP, *[y for y in GAAP if y < "2017"]), None, ()),
    ("every year at GAAP", lambda f: years_at(f, GAAP, *GAAP), None, ()),
    ("TNT Express integration expenses left in fiscal 2017-2021 and the ranges", lambda f: (years_at(f, TNTIN, *TNTIN), ranges(f, WITH)), None, ()),
    ("the ranges with the listed costs, the history as used", lambda f: ranges(f, WITH), None, ()),
    ("fiscal 2018 without its other listed tax benefits ($12.79, derived)", lambda f: years_at(f, TAX18, "2018"), None, ()),
    ("fiscal 2011-2013 on the new pension accounting without the listed items (derived)", lambda f: years_at(f, SEAM, *SEAM), None, ()),
    ("no revenue or margin guide for fiscal 2019", lambda f: other(f, drop=is_guide), None, ()),
    ("fiscal 2019's revenue guide without its margin guide", None, None, ((GFW, 'fwd = list(g["rev_growth"])'),)),
    ("the fiscal 2019 guide ends with the December 2018 release", None, None, ((MGS, MGS.replace("> void]", '> void and as_of < "2018-12-19"]')),)),
    ("the June 2019 words read as -4% to -6% ($14.59-14.90)", lambda f: numeric(f, 2020, "FX78", 14.59, 14.90), None, ()),
    ("the suspended fiscal 2020 range stands to June 2020", lambda f: other(f, "suspended"), None, ()),
    ("no EPS range: the last full year's EPS", lambda f: f.update(eps_guides=[]), None, ()),
    ("the last four quarters' EPS while no range is in force (not an r2 rule)", None, None, (("        eps_now = eps_hist[last_fy]\n",
     '        eps_now = round(sum(p["eps_q"] for p in public[-4:]), 3) if st else eps_hist[last_fy]\n'),)),
    ("every operating margin as reported", lambda f: [set_print(f, q, a, b) for q, (a, b) in REPORTED.items()], None, ()),
    ("BASE on U.S. domestic packages instead of revenue", None, None, ((FWD, FWD.replace("sales_pct", "dom_pct")),)),
    ("a five-year P/E window", None, None, win(5)),
    ("a three-year P/E window", None, None, win(3)),
    ("every data signal at its BEAR value", None, 0, ()),
    ("every data signal at its XBULL value", None, 3, ()),
]


def one(i):
    name, fn, col, pairs = V[i]
    f = copy.deepcopy(facts0)
    if fn:
        fn(f)
    mod = module(*pairs) if pairs else B
    out, res = os.path.join(OUT, f"v{i}"), {}
    shutil.rmtree(out, ignore_errors=True)
    for d in dates:
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            mod.build(d, f, raw, spx, engine0 if col is None else signals_at(col), out)
            buf.truncate(0)
            g = runpy.run_path(os.path.join(out, d, "model.py"), run_name="__retro__")
        q = T.retro_classify(dict(g["RESULT"], report=buf.getvalue()), g["PIT_PROFILE"], tax)
        res[d] = (q["price_state"], g["RESULT"]["signal_short"])
    shutil.rmtree(out)
    return res


if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    lo, hi = (int(x) for x in sys.argv[2:4]) if len(sys.argv) > 3 else (1, len(V) - 1)
    pick = [0] + [i for i in range(max(lo, 1), hi + 1)]
    with mp.Pool(4) as pool:
        R = pool.map(one, pick, chunksize=1)
    base = R[0]
    print("main:", dict(collections.Counter(x[0] for x in base.values())), dict(collections.Counter(x[1] for x in base.values())))
    for y in ("2018", "2019", "2020", "2021"):
        print(y, dict(collections.Counter(v[0] for d, v in base.items() if d[:4] == y)), dict(collections.Counter(v[1] for d, v in base.items() if d[:4] == y)))
    for i, r in zip(pick[1:], R[1:]):
        ch = [d for d in dates if r[d][0] != base[d][0]]
        mv = dict(collections.Counter(f"{base[d][0]}->{r[d][0]}" for d in ch))
        print(f"{V[i][0]}: {len(ch)} classes, {sum(r[d][1] != base[d][1] for d in dates)} tiers {mv} {(ch[0], ch[-1]) if ch else ''}")
