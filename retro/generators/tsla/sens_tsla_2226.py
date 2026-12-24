#!/usr/bin/env python3
"""How far each TSLA 2022-2026 judgement call moves the classes: rebuild the 259 dates with one encoding changed (in memory, into a scratch
folder) and classify offline with retro_tool's own classifier. No outcome is read.

    python3 retro/generators/tsla/sens_tsla_2226.py <scratch-out>          # every variant, in as many processes as there are cores
"""
import contextlib, copy, io, json, multiprocessing, os, runpy, shutil, sys, types
REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
OUT = sys.argv[1]
sys.path.insert(0, os.path.join(REPO, "retro"))
import build_tsla as B  # noqa: E402
import retro_tool as T  # noqa: E402
from build_acn import load_series, weekly_dates  # noqa: E402
import functools
retro_tool = T
for _n in ("load_taxonomy", "chart"):      # read once per process: the files do not change during a run
    setattr(retro_tool, _n, functools.lru_cache(None)(getattr(retro_tool, _n)))
facts0 = json.load(open(B.FACTS, encoding="utf-8"))
engine0 = open(B.ENGINE, encoding="utf-8").read()
raw, spx = load_series("TSLA"), load_series("^GSPC")
dates = weekly_dates("2022-01-03", "2026-12-18", sorted(spx), facts0["prints"])
assert len(dates) == 259, len(dates)
tax = T.load_taxonomy()


def patched(*subs):
    """The builder with some of its source lines changed."""
    src = open(B.__file__, encoding="utf-8").read()
    for a, b in subs:
        assert src.count(a) == 1, a
        src = src.replace(a, b)
    m = types.ModuleType("build_tsla_variant")
    m.__file__ = B.__file__
    exec(compile(src, B.__file__, "exec"), m.__dict__)
    return m


def eps_as(fn):
    """The EPS history with fn(label year, year, value): None takes the year out."""
    f = copy.deepcopy(facts0)
    for v in f["history_vintages"]:
        if v.get("eps_normalized"):
            v["eps_normalized"] = {y: e for y, e in ((y, fn(int(v["fy_label"][2:]), int(y), e)) for y, e in v["eps_normalized"].items()) if e is not None}
    for p in f["prints"]:
        if p.get("fy_actual"):
            a = p["fy_actual"]
            a["eps_gaap"] = fn(a["fy"], a["fy"], a["eps_gaap"])
    return f


def signals_at(col):
    e = engine0
    for k, v in {"deliveries_pct": (20.0, 753.0), "auto_gm_bp": (-3790.0, 1910.0), "sales_pct": (-41.0, 387.0), "opex_gap_pp": (114.0, -365.0),
                 "op_margin_bp": (-2840.0, 9240.0)}.items():
        old = f'_f(LATEST["{k}"])'
        assert e.count(old) == 1, k
        e = e.replace(old, repr(v[col]))
    return e


def fwd(rate, lo="2022-01-01", hi="2026-12-31"):
    def f(d, s):
        if not lo <= d <= hi:
            return s
        i = s.index("FWD_GUIDE       = ")
        return s[:i] + f"FWD_GUIDE       = ({rate}, {rate})" + s[s.index("\n", i):]
    return f


def early_count(d, s):
    e = [x for x in facts0["deliveries"] if x["published"] <= d][-1]
    p = [x for x in facts0["prints"] if x["published"] <= d][-1]
    if (e["fy"], e["q"]) <= (p["fy"], p["q"]):
        return s
    ago = {(x["fy"], x["q"]): x["raw"]["deliveries"] for x in facts0["prints"]}[(e["fy"] - 1, e["q"])]
    old = f"'deliveries_pct': {p['deliveries_pct']}"
    assert s.count(old) == 1
    return s.replace(old, f"'deliveries_pct': {round((e['deliveries'] / ago - 1) * 100, 1)}")


def swap(old, new):
    def f(d, s):
        assert s.count(old) == 1, old
        return s.replace(old, new)
    return f


NG = {x["fy"]: x["period"]["eps_non_gaap"] for x in facts0["q4_actuals"]}                                 # as each Q4 update printed it
POST = {2020: 0.75, 2021: 2.26, 2022: 4.07, 2023: 3.12, 2024: 2.42, 2025: 1.66}                             # after the 2022 split
ng = eps_as(lambda lab, y, e: (NG if lab <= 2021 else POST)[y])
out23 = patched(("    last_fy = cur_fy - 1\n", "    if cur_fy > 2023:\n        eps_hist.pop(2023, None)\n    last_fy = max(eps_hist)\n"),
                ("    window = [d for d in days if d > minus_years(as_of, 10)]\n", "    window = [d for d in days if d > minus_years(as_of, 10) and (d[:4] != '2023' or 2023 in eps)]\n"),
                ("    fy_e, fy_e_s, fy_h", "    pass\n    fy_e, fy_e_s, fy_h"))
V = {
    "main": (B, facts0, engine0, None),
    "every signal at its BEAR value": (B, facts0, signals_at(0), None),
    "every signal at its XBULL value": (B, facts0, signals_at(1), None),
    "FY2023 out as a year distorted by its tax benefit": (out23, facts0, engine0, None),
    "FY2023 at $2.60 (GAAP $4.30 less the release's $1.70 a share)": (B, eps_as(lambda lab, y, e: 2.60 if y == 2023 else e), engine0, None),
    "the company's non-GAAP EPS": (B, ng, engine0, None),
    "FY2020 out of the EPS history (start at FY2021)": (B, eps_as(lambda lab, y, e: None if y == 2020 and lab > 2020 else e), engine0, None),
    "the 1.8 million vehicles of 2023 (+37.0%) as BASE's rate": (B, facts0, engine0, fwd(37.0, "2023-01-27", "2024-01-24")),
    "the 50% multi-year delivery growth as BASE's rate to 2023-01-25": (B, facts0, engine0, fwd(50.0, "2022-01-01", "2023-01-25")),
    "BASE at zero revenue growth": (B, facts0, engine0, fwd(0.0)),
    "the delivery releases' early counts in the signal": (B, facts0, engine0, early_count),
    "no share-count term": (B, facts0, engine0.replace('BUYBACK           = _cagr', 'BUYBACK           = 0.0 * _cagr'), None),
    "GENAI off the watch list": (patched(("    if genai:\n        watch.append(", "    if False:\n        watch.append(")), facts0, engine0, None),
    "EV off the watch list, no factor pair": (B, facts0, engine0.replace("] + [tuple(f) for f in THEME_FACTORS]", "]"), None),
    "CYCLICAL instead of DURABLE": (B, facts0, engine0, swap('"kind": "DURABLE"', '"kind": "CYCLICAL"')),
}


def classify_all(n):
    mod, facts, engine, edit = V[n]
    out, res = os.path.join(OUT, "v" + str(list(V).index(n))), {}
    shutil.rmtree(out, ignore_errors=True)
    for d in dates:
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            mod.build(d, facts, raw, spx, engine, out)
        p = os.path.join(out, d, "model.py")
        if edit:
            with open(p, encoding="utf-8") as fh:
                s = edit(d, fh.read())
            with open(p, "w", encoding="utf-8") as fh:
                fh.write(s)
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            g = runpy.run_path(p, run_name="__retro__")
        q = T.retro_classify(dict(g["RESULT"], report=buf.getvalue()), g["PIT_PROFILE"], tax)
        res[d] = (q["price_state"], g["RESULT"]["signal_short"])
    shutil.rmtree(out, ignore_errors=True)
    return n, res


if __name__ == "__main__":
    main = {}
    for d in dates:
        a = json.load(open(os.path.join(B.OUT, d, "analysis.json"), encoding="utf-8"))
        main[d] = (a["classification"]["price_state"], a["legacy_signal_short"])
    with multiprocessing.get_context("fork").Pool(os.cpu_count()) as pool:
        got = dict(pool.imap_unordered(classify_all, list(V)))
    for n in V:
        r = got[n]
        if n == "main":
            c = lambda i: {k: sum(v[i] == k for v in r.values()) for k in sorted({v[i] for v in r.values()})}
            print(f"main: {c(0)} {c(1)}; reproduces the run: {r == main}", flush=True)
            continue
        ch, mv = [d for d in dates if r[d][0] != main[d][0]], {}
        for d in ch:
            k = f"{main[d][0]}->{r[d][0]}"
            mv[k] = mv.get(k, 0) + 1
        print(f"{n}: {len(ch)} classes {mv}{f' ({ch[0]} .. {ch[-1]})' if ch else ''}, {sum(r[d][1] != main[d][1] for d in dates)} tiers", flush=True)
