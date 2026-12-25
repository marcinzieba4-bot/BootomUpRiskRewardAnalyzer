#!/usr/bin/env python3
"""How far each FDX 2022-2026 judgement call moves the classes: rebuild the 259 dates with one encoding changed (in memory, into a scratch folder) and classify
offline with retro_tool's own classifier. No outcome is read. The variants run in four processes.

    python3 retro/generators/fdx/sens_fdx_2022.py <scratch-out> [first variant] [last variant]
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
dates = B.weekly_dates("2022-01-03", "2026-12-18", sorted(raw), facts0["prints"])
assert len(dates) == 259
tax = T.load_taxonomy()
GAAP = {"2012": 6.41, "2013": 4.91, "2014": 7.48, "2015": 3.65, "2016": 6.51, "2017": 11.07, "2018": 16.79, "2019": 2.03, "2020": 4.90, "2021": 19.45, "2022": 14.33, "2023": 15.48, "2024": 17.21,
        "2025": 16.81, "2026": 18.55}
CAL_GAAP = {"2024": 10.74, "2025": 14.62}              # the recast 8-K's calendar years
# the company's figure with its cost programmes left in (business realignment and optimization costs, each release's own row): $0.80, $0.92, $1.77, $2.37, $1.19; calendar $2.52, $1.11
PROG = {"2022": 19.81, "2023": 14.04, "2024": 16.03, "2025": 15.82, "2026": 19.05}
CAL_PROG = {"2024": 9.66, "2025": 13.72}
# each release's range with the listed costs in, before the pension remeasurement only (Q3 2026: the new range less the $579M of restructuring costs after tax, derived)
WITH = {"FX94": [18.60, 19.60], "FX95": [22.45, 24.45], "FX97": [12.50, 13.50], "FX98": [13.80, 14.40], "FX99": [15.00, 17.00], "FX100": [15.10, 16.60], "FX101": [15.35, 16.85], "FX102": [15.65, 16.65],
        "FX103": [18.25, 20.25], "FX104": [17.90, 18.90], "FX105": [16.45, 17.45], "FX106": [15.15, 15.75], "FX108": [14.20, 16.00], "FX109": [14.80, 16.00], "FX110": [16.05, 16.85],
        "FX111": [16.55, 17.75], "FX112": [16.15, 16.75]}
REPORTED = {"Q3 FY22": (1326, 1005), "Q4 FY22": (1924, 1797), "Q1 FY23": (1191, 1398), "Q2 FY23": (1176, 1597), "Q3 FY23": (1042, 1326), "Q4 FY23": (1503, 1924), "Q1 FY24": (1485, 1191),
            "Q2 FY24": (1276, 1176), "Q3 FY24": (1243, 1042), "Q4 FY24": (1555, 1503), "Q1 FY25": (1080, 1485), "Q2 FY25": (1052, 1276), "Q3 FY25": (1292, 1243), "Q4 FY25": (1793, 1555),
            "Q1 FY26": (1186, 1080), "Q2 FY26": (1378, 1052), "Q3 FY26": (1348, 1292), "Q4 FY26": (1551, 1793), "Q3 2026": (1067, 972)}
COMPOSITE = {"Q1 FY25": (13.87, 13.82), "Q2 FY25": (13.73, 13.68), "Q3 FY25": (13.95, 13.90), "Q4 FY25": (14.22, 14.20), "Q1 FY26": (14.25, 13.87), "Q2 FY26": (14.47, 13.73), "Q3 FY26": (14.70, 13.95),
             "Q4 FY26": (15.58, 14.22), "Q3 2026": (15.32, 14.28)}      # the releases' composite over all U.S. packages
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


def years_at(f, table, *years, since="2021-07-01", cal=None):
    """Each listed year's EPS from `table`, in every vintage and Q4 release in force from 2022 on; `cal`: the calendar years of the recast."""
    for v in f["history_vintages"]:
        if v["published"] >= since:
            v["eps_normalized"].update({y: table[y] for y in years if y in v["eps_normalized"] and int(y) < v.get("calendar_from", 9999)})
            if "calendar_from" in v and cal:
                v["eps_normalized"].update(cal)
                v["transition_eps"]["eps"] = table["2024"]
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


def composite(f):
    for q, (a, b) in COMPOSITE.items():
        p = next(x for x in f["prints"] if x["quarter"] == q)
        p["raw"].update(yield_usd=a, yield_prior_usd=b)
        p["yield_pct"] = round((a / b - 1) * 100 + 0.0, 1)


def words_as(f, table):
    """Revenue words read as figures."""
    for g in f["guides"]:
        if g.pop("rev_words", None):
            g["rev_growth"] = next(v for k, v in table if k in g["quote"])


def split_eps(f):
    """Every per-share figure of a year that holds the freight business divided by the factor, from the distribution on (the split reading in full)."""
    for v in f["history_vintages"]:
        if v["published"] >= "2025-07-01":
            v["eps_normalized"] = {y: x if "calendar_from" in v and int(y) >= v["calendar_from"] else round(x / 1.241, 4) for y, x in v["eps_normalized"].items()}
            if "transition_eps" in v:
                v["transition_eps"]["eps"] = round(v["transition_eps"]["eps"] / 1.241, 4)
    for p in f["prints"]:
        if p.get("fy_actual", {}).get("fy") == 2026:
            p["fy_actual"]["eps"] = round(p["fy_actual"]["eps"] / 1.241, 4)
    for g in f["eps_guides"]:
        if g["fy"] == 2026 and not g.get("calendar"):
            g["eps_guide"] = [round(x / 1.241, 4) for x in g["eps_guide"]]


drop_v = lambda f, test: f.update(history_vintages=[v for v in f["history_vintages"] if not test(v)])
SPIN = "2026-06-01"
WIN = "    window = [d for d in days if d > minus_years(as_of, 10)]\n"
FWD = '    fwd = [latest["sales_pct"]] * 2\n'
UNDO = "        px = {d: tuple(v * k for v in hlc) if d < x[\"effective\"] else hlc for d, hlc in px.items()}\n"
win = lambda n: ((WIN, WIN.replace(", 10)", f", {n})")),)
YEARS = [y for y in GAAP if y >= "2022"]
WORDS = (("Flat to low", [0.0, 2.0]), ("percentage decline", [-3.0, -1.0]), ("low-to-mid", [1.0, 5.0]), ("A low single-digit", [1.0, 3.0]), ("slightly down", [-1.0, 0.0]))
V = [
    ("main", None, None, ()),
    ("fiscal 2022-2026 and calendar 2024-2025 at GAAP", lambda f: years_at(f, GAAP, *YEARS, cal=CAL_GAAP), None, ()),
    ("every year at GAAP", lambda f: years_at(f, GAAP, *GAAP, cal=CAL_GAAP), None, ()),
    ("the cost programmes (realignment, optimization) left in the years from fiscal 2022 and all listed costs in the ranges", lambda f: (years_at(f, PROG, *PROG, cal=CAL_PROG), ranges(f, WITH)), None, ()),
    ("the ranges with the listed costs, the history as used", lambda f: ranges(f, WITH), None, ()),
    ("the distribution read as a split, prices before it divided by 1.241, EPS as printed", None, None, ((UNDO, "        pass\n"),)),
    ("the distribution read as a split, prices and the EPS of the years with the freight business divided by 1.241", split_eps, None, ((UNDO, "        pass\n"),)),
    ("no recast vintage: the fiscal years to May 2026, with the freight business, to the end", lambda f: drop_v(f, lambda v: "calendar_from" in v), None, ()),
    ("June to December 2023 left out of the window", None, None, ((WIN, WIN + '    window = [d for d in window if not (recast_cal and "2023-06-01" <= d <= "2023-12-31")]\n'),)),
    ("no guide of calendar 2026: fiscal 2026's $20.24, with the freight business, stands until the recast, calendar 2025's $14.83 after it", lambda f: f.update(eps_guides=[g for g in f["eps_guides"] if not g.get("calendar")]), None, ()),
    ("a P/E window from the distribution on only, for the dates after it", None, None, ((WIN, WIN + '    window = [d for d in window if not dists or d >= dists[-1]["effective"]]\n'),)),
    ("no revenue guide at all: the latest quarter's growth", lambda f: other(f, drop=lambda g: "rev_growth" in g), None, ()),
    ("the two next-quarter revenue guides not used", lambda f: other(f, drop=lambda g: "period" in g), None, ()),
    ("'approximately flat' read as words, not as 0%", lambda f: other(f, drop=lambda g: g.get("rev_growth") == [0.0, 0.0]), None, ()),
    ("revenue words read as figures (low single-digit 1-3%, low-to-mid 1-5%, slightly down -1-0%)", lambda f: words_as(f, WORDS), None, ()),
    ("the withdrawn fiscal 2023 range stands to December 2022", lambda f: other(f, "withdrawn"), None, ()),
    ("the last four quarters' EPS while no range is in force (not an r2 rule)", None, None, (("        eps_now = eps_hist[last_fy]\n",
     '        eps_now = round(sum(p["eps_q"] for p in public[-4:]), 3)\n'),)),
    ("no EPS range: the last full year's EPS", lambda f: f.update(eps_guides=[]), None, ()),
    ("the yield over all U.S. packages from fiscal 2025", composite, None, ()),
    ("every operating margin as reported", lambda f: [set_print(f, q, a, b) for q, (a, b) in REPORTED.items()], None, ()),
    ("BASE on U.S. domestic packages instead of revenue", None, None, ((FWD, FWD.replace("sales_pct", "dom_pct")), ("    if rg:                 # (FDX", "    if False:              # (FDX"))),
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
            early = name.startswith("the distribution") and d < SPIN                    # (a split reading changes nothing before the day)
            (B if early else mod).build(d, facts0 if early else f, raw, spx, engine0 if col is None else signals_at(col), out)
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
    for y in ("2022", "2023", "2024", "2025", "2026"):
        print(y, dict(collections.Counter(v[0] for d, v in base.items() if d[:4] == y)), dict(collections.Counter(v[1] for d, v in base.items() if d[:4] == y)))
    for i, r in zip(pick[1:], R[1:]):
        ch = [d for d in dates if r[d][0] != base[d][0]]
        mv = dict(collections.Counter(f"{base[d][0]}->{r[d][0]}" for d in ch))
        print(f"{V[i][0]}: {len(ch)} classes, {sum(r[d][1] != base[d][1] for d in dates)} tiers {mv} {(ch[0], ch[-1]) if ch else ''}")
