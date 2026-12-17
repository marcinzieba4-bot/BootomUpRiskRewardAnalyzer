#!/usr/bin/env python3
"""How far each IBE 2018-2021 judgement call moves the classes: rebuild the 209 dates with one encoding changed (in memory, into a
scratch folder) and classify offline with retro_tool's own classifier. No outcome is read.

    python3 retro/generators/ibe/sens_ibe_1821.py <scratch-out>
"""
import contextlib, copy, io, json, os, runpy, shutil, sys, types
REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
OUT = sys.argv[1]
sys.path.insert(0, os.path.join(REPO, "retro"))
import build_ibe as B  # noqa: E402
import retro_tool as T  # noqa: E402
facts0 = json.load(open(B.FACTS, encoding="utf-8"))
engine0 = open(B.ENGINE, encoding="utf-8").read()
raw, spx = B.load_series(B.SYMBOL), B.load_series("^GSPC")
dates = B.weekly_dates("2018-01-01", "2021-12-31", sorted(B.trading_days(B.SYMBOL)), facts0["prints"])
assert len(dates) == 209
tax = T.load_taxonomy()


def variant_module(pairs):
    """A copy of build_ibe with lines of its source replaced (the module on disk is untouched)."""
    src = open(B.__file__, encoding="utf-8").read()
    for old, new in pairs:
        assert src.count(old) == 1, old
        src = src.replace(old, new)
    m = types.ModuleType("build_ibe_variant")
    m.__file__ = B.__file__
    exec(compile(src, B.__file__, "exec"), m.__dict__)
    return m


def classify_all(facts, engine, tag, mod=B):
    out = os.path.join(OUT, tag)
    shutil.rmtree(out, ignore_errors=True)
    res = {}
    for d in dates:
        with contextlib.redirect_stdout(io.StringIO()):
            mod.build(d, facts, raw, spx, engine, out)
        mp = os.path.join(out, d, "model.py")
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            g = runpy.run_path(mp, run_name="__retro__")
        q = T.retro_classify(dict(g["RESULT"], report=buf.getvalue()), g["PIT_PROFILE"], tax)
        res[d] = (q["price_state"], g["RESULT"]["signal_short"])
    return res


def diff(a, b):
    mv = {}
    for d in dates:
        if a[d][0] != b[d][0]:
            k = f"{a[d][0]}->{b[d][0]}"
            mv[k] = mv.get(k, 0) + 1
    ch = [d for d in dates if a[d][0] != b[d][0]]
    return len(ch), sum(a[d][1] != b[d][1] for d in dates), mv, (ch[0], ch[-1]) if ch else None


base = classify_all(facts0, engine0, "main")
cnt, tiers = {}, {}
for d in dates:
    cnt[base[d][0]] = cnt.get(base[d][0], 0) + 1
    tiers[base[d][1]] = tiers.get(base[d][1], 0) + 1
print("main:", cnt, tiers, flush=True)
V = []
# (1) EPS on the attributable total (continuing plus discontinued), net profit attributable over the accounts' average shares, for the
#     years the FY2017-FY2020 accounts present apart (the Q4 reports' total EPS unchanged)
TOT = {"IB94": {"2016": 2704.983 / 6625.942701, "2017": 2803.994 / 6399.797609},
       "IB103": {"2017": 2803.994 / 6680.254609, "2018": 3014.052 / 6457.566964},
       "IB110": {"2018": 3014.052 / 6739.846883, "2019": 3406.311 / 6496.010261},
       "IB116": {"2019": 3466.0 / 6674.166261, "2020": 3611.0 / 6437.104371}}
f = copy.deepcopy(facts0)
carry = {}
for v in f["history_vintages"]:
    if v["source"] in TOT:
        carry.update({y: round(x, 4) for y, x in TOT[v["source"]].items()})
        for y in list(v["eps_normalized"]):
            if y in carry and int(y) >= 2016:
                v["eps_normalized"][y] = carry[y]
V.append(("EPS on the attributable total (discontinued in)", f, engine0, B))
# (2) FY2017 excluded by the mirror test read on the gross positive items (1.544 against the year without the net items), as the
#     latest year and then a gap, its days out of the window (the 2013 call)
V.append(("FY2017 excluded (the mirror test on the gross benefits)", facts0, engine0, variant_module([
    ('    eps_hist = {int(k): v for k, v in h["eps_normalized"].items()}',
     '    eps_hist = {int(k): v for k, v in h["eps_normalized"].items() if k != "2017"}'),
    ("    window = [d for d in days if d > minus_years(as_of, 10) and d >= first_day]",
     "    window = [d for d in days if d > minus_years(as_of, 10) and d >= first_day and not d.startswith('2017')]")])))
f = copy.deepcopy(facts0)                       # (3) the Q1 2018 net profit point unused
f["eps_guides"] = [g for g in f["eps_guides"] if not (g["kind"] == "np_point" and g["fy"] == 2018)]
V.append(("the 2018 net profit point (cerca de 3.000) unused", f, engine0, B))
f = copy.deepcopy(facts0)                       # (4) the 2021 range unused
f["eps_guides"] = [g for g in f["eps_guides"] if g["kind"] != "np_range"]
V.append(("the 2021 net profit range unused", f, engine0, B))
f = copy.deepcopy(facts0)                       # (5) the Q4 reports' full years unused (the year waits for the accounts)
for p in f["prints"]:
    if p["fy"] >= 2017 and p.get("fy_actual"):
        del p["fy_actual"]
        p["fy_eps_later"] = "control: the year waits for the accounts"
V.append(("the Q4 reports' years unused until the accounts", f, engine0, B))
f = copy.deepcopy(facts0)                       # (6) the 2019 and 2020 words read as growth points on the last full year's net
WORDS = [(2019, "IB100", 5.0), (2020, "IB108", 8.0)]   # 'mid single-digit' as 5%, 'high single-digit' as 8%
for fy, sid, pct in WORDS:
    pr = [p for p in f["prints"] if p.get("fy_actual") and p["fy_actual"]["fy"] == fy - 1][0]
    f["eps_guides"].append({"fy": fy, "published": f["sources"][sid]["published"], "source": sid, "doc": "control", "kind": "np_growth_point",
                            "growth_pct": pct, "base_np_m": pr["fy_actual"]["net_profit_m"], "base_source": pr["source"],
                            "shares_m": pr["fy_actual"]["diluted_shares_m"], "shares_source": pr["source"], "quote": "control", "note": "control"})
f["eps_guides"].sort(key=lambda g: g["published"])
V.append(("the 2019 and 2020 words as growth points (5%, 8%)", f, engine0, B))
eng = engine0.replace("BUYBACK           = _cagr(SHARES_HIST[_SY[-1]], SHARES_HIST[_SY[0]], _SY[-1] - _SY[0]) if len(_SY) > 1 else 0.0",
                      "BUYBACK           = 0.0")
assert eng != engine0
V.append(("no net share change in BASE", facts0, eng, B))
V.append(("a five-year P/E window", facts0, engine0,
          variant_module([("window = [d for d in days if d > minus_years(as_of, 10) and d >= first_day]",
                           "window = [d for d in days if d > minus_years(as_of, 5) and d >= first_day]")])))
for lab, vals in (("BEAR", ("-26.0", "7.0", "-770.0", "-720.0", "13.0")), ("XBULL", ("35.0", "17.0", "480.0", "500.0", "20.0"))):
    e = engine0                                  # every data signal at its BEAR or XBULL value
    i0, i1 = e.index("SIGNALS = ["), e.index("(THEME_SIGNAL_NAME, \"/4\"")
    blk = e[i0:i1]
    for key, val in zip(('_f(LATEST["sales_pct"])', '_f(LATEST["gm_pct"])', '_f(LATEST["opm_bp"])', '_f(LATEST["ptm_bp"])',
                         '_f(LATEST["np_pct"])'), vals):
        assert key in blk
        blk = blk.replace(key, val)
    V.append((f"every data signal at its {lab} value", facts0, e[:i0] + blk + e[i1:], B))
for name, f, eng, mod in V:
    n, t, mv, span = diff(base, classify_all(f, eng, name[:20].replace(" ", "_").replace("'", "").replace("(", ""), mod))
    print(f"{name}: {n} classes, {t} tiers move {mv} {span or ''}", flush=True)
