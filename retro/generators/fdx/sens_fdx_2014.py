#!/usr/bin/env python3
"""How far each FDX 2014-2017 judgement call moves the classes: rebuild the 208 dates with one encoding changed (in memory, into a scratch folder) and classify
offline with retro_tool's own classifier. No outcome is read. The variants run in four processes.

    python3 retro/generators/fdx/sens_fdx_2014.py <scratch-out>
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
dates = B.weekly_dates("2014-01-06", "2017-12-31", sorted(raw), facts0["prints"])
assert len(dates) == 208
tax = T.load_taxonomy()
GAAP = {"2004": 2.76, "2006": 5.83, "2007": 6.48, "2008": 3.60, "2009": 0.31, "2011": 4.57, "2012": 6.41, "2013": 4.91, "2014": 7.48, "2015": 3.65, "2016": 6.51}
SEAM = {"2011": 5.48, "2012": 7.24, "2013": 7.23}     # the FY2015 10-K's recast EPS less each year's remeasurement and listed items (its own footnotes; no filing prints the sums)
CREDIT = {"2014": 7.51, "2015": 9.53}                 # the company's figures with the credit of the segment reporting change left in ($0.46, $0.58)
FY17X = {"FX62": [11.85, 12.35], "FX63": [11.85, 12.35], "FX64": [11.85, 12.35]}      # each release's range without integration costs and amortization
FY18G = {"FX65": [12.45, 13.25], "FX66": [11.05, 11.85], "FX67": [11.45, 12.05]}      # each release's range with the integration costs
REPORTED = {"Q4 FY14": (1183, 502), "Q4 FY15": (-1321, 1264), "Q1 FY16": (1144, 1062), "Q2 FY16": (1137, 1088), "Q3 FY16": (864, 1038), "Q4 FY16": (-68, -1321), "Q2 FY17": (1167, 1137),
            "Q3 FY17": (1025, 864), "Q4 FY17": (1581, -68), "Q1 FY18": (1117, 1264), "Q2 FY18": (1262, 1167)}
OWN17 = {"Q1 FY17": 1360, "Q2 FY17": 1234, "Q3 FY17": 1119, "Q4 FY17": 1762}
SMART = {"Q3 FY14": (2529, 2477), "Q4 FY14": (1920, 2078), "Q1 FY15": (1880, 2092), "Q2 FY15": (2122, 2218), "Q3 FY15": (2360, 2529), "Q4 FY15": (1899, 1920)}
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


def years_at(f, table, *years, since="2000"):
    """Each listed year's EPS from `table`, in every vintage and Q4 release published from `since` on; a growth guide keeps its dollar range."""
    for v in f["history_vintages"]:
        if v["published"] >= since:
            v["eps_normalized"].update({y: table[y] for y in years if y in v["eps_normalized"] and not (y == "2014" and v["published"] < "2015-06-12")})
    for p in f["prints"]:
        a = p.get("fy_actual")
        if a and p["published"] >= since:
            if str(a["fy"]) in years and str(a["fy"]) != "2014":
                a["eps"] = table[str(a["fy"])]
            if "prior_eps" in a:
                y = str(a["prior_eps"]["fy"])
                a["prior_eps"]["was"] = [v for v in f["history_vintages"] if v["published"] < p["published"]][-1]["eps_normalized"][y]
                a["prior_eps"]["eps"] = table[y] if y in years else a["prior_eps"]["eps"]
    for g in f["eps_guides"]:
        g.pop("eps_growth", None), g.pop("eps_growth_base", None)


def ranges(f, table):
    for g in f["eps_guides"]:
        g["eps_guide"] = table.get(g["source"], g["eps_guide"])


def fy17_own(f):
    years_at(f, {"2017": 12.30}, "2017")


def set_print(f, q, **kw):
    p = next(x for x in f["prints"] if x["quarter"] == q)
    r = p["raw"]
    r.update(kw)
    pct = lambda a, b: round((b / a - 1) * 100 + 0.0, 1)
    p.update(opm=mg(r["oi_m"], r["rev_m"]), opm_bp=round((mg(r["oi_m"], r["rev_m"]) - mg(r["oi_prior_m"], r["rev_prior_m"])) * 100, 1), sales_b=round(r["rev_m"] / 1000, 3),
             sales_pct=pct(r["rev_prior_m"], r["rev_m"]), dom_pct=pct(r["express_prior_k"] + r["ground_prior_k"], r["express_k"] + r["ground_k"]))


def margins(f, table):
    for q, (a, b) in table.items():
        set_print(f, q, oi_m=a, oi_prior_m=b)


def fy17_margins(f):
    for q, a in OWN17.items():
        set_print(f, q, oi_m=a)


def no_tnt(f):
    for p in [p for p in f["prints"] if "tnt_revenue" in p["rows"]]:       # the segment's own revenue row in fiscal 2017's four releases
        set_print(f, p["quarter"], rev_m=p["raw"]["rev_m"] - float(p["rows"]["tnt_revenue"].split("|")[1].replace(",", "")))


def smartpost(f):
    for q, (a, b) in SMART.items():
        r = next(x for x in f["prints"] if x["quarter"] == q)["raw"]
        set_print(f, q, ground_k=r["ground_k"] + a, ground_prior_k=r["ground_prior_k"] + b)


def no_recast(f):
    f["history_vintages"] = [v for v in f["history_vintages"] if v["published"] != "2015-06-12"]
    for p in f["prints"]:
        if "prior_eps" in p.get("fy_actual", {}) and p["quarter"] == "Q4 FY15":
            p["fy_actual"]["prior_eps"]["was"] = 6.75


def signals_at(col):
    e = engine0
    for k, t in (('LATEST["dom_pct"]', "dom"), ('LATEST["ip_pct"]', "ip"), ('LATEST["sales_pct"]', "revenue"), ('LATEST["yield_pct"]', "yield"), ('LATEST["opm_bp"]', "op_margin")):
        assert e.count(f"_f({k})") == 1, k
        e = e.replace(f"_f({k})", f"{float(B.ENGINE_THRESHOLDS[t][col])}")
    return e


WIN = "    window = [d for d in days if d > minus_years(as_of, 10)]\n"
FWD = '    fwd = [latest["sales_pct"]] * 2\n'
win = lambda n: ((WIN, WIN.replace(", 10)", f", {n})")),)
V = [
    ("main", None, None, ()),
    ("fiscal 2017 at the release's $12.30, its ranges as used", fy17_own, None, ()),
    ("fiscal 2017's ranges without integration costs and amortization ($11.85-12.35)", lambda f: ranges(f, FY17X), None, ()),
    ("both: fiscal 2017 on the release's adjusted basis", lambda f: (fy17_own(f), ranges(f, FY17X)), None, ()),
    ("fiscal 2018's ranges with the integration costs", lambda f: ranges(f, FY18G), None, ()),
    ("fiscal 2014-2016 at GAAP ($7.48, $3.65, $6.51)", lambda f: years_at(f, GAAP, "2014", "2015", "2016"), None, ()),
    ("fiscal 2008-2009 at GAAP ($3.60, $0.31)", lambda f: years_at(f, GAAP, "2008", "2009"), None, ()),
    ("every year at GAAP (2011-2013 before the recast)", lambda f: years_at(f, GAAP, *GAAP), None, ()),
    ("fiscal 2011-2013 on the new pension accounting without the listed items (derived), from the FY2015 10-K", lambda f: years_at(f, SEAM, *SEAM, since="2015-07-01"), None, ()),
    ("the segment reporting credit left in fiscal 2014-2015", lambda f: years_at(f, CREDIT, *CREDIT, since="2015-06-15"), None, ()),
    ("the recast 8-K of June 2015 no vintage", no_recast, None, ()),
    ("no EPS range: the last full year's EPS", lambda f: f.update(eps_guides=[]), None, ()),
    ("every operating margin as reported", lambda f: margins(f, REPORTED), None, ()),
    ("fiscal 2017's operating margins at the releases' adjusted figures", fy17_margins, None, ()),
    ("fiscal 2017's revenue growth without the TNT Express segment", no_tnt, None, ()),
    ("FedEx SmartPost in the U.S. packages line from the start", smartpost, None, ()),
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
    with mp.Pool(4) as pool:
        R = pool.map(one, range(len(V)), chunksize=1)
    base = R[0]
    print("main:", dict(collections.Counter(x[0] for x in base.values())), dict(collections.Counter(x[1] for x in base.values())))
    for y in ("2014", "2015", "2016", "2017"):
        print(y, dict(collections.Counter(v[0] for d, v in base.items() if d[:4] == y)), dict(collections.Counter(v[1] for d, v in base.items() if d[:4] == y)))
    for (name, *_), r in zip(V[1:], R[1:]):
        ch = [d for d in dates if r[d][0] != base[d][0]]
        mv = dict(collections.Counter(f"{base[d][0]}->{r[d][0]}" for d in ch))
        print(f"{name}: {len(ch)} classes, {sum(r[d][1] != base[d][1] for d in dates)} tiers {mv} {(ch[0], ch[-1]) if ch else ''}")
