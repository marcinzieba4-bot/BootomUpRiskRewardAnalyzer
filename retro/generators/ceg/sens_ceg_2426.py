#!/usr/bin/env python3
"""How far each CEG 2024-2026 judgement call moves the classes: rebuild the built dates (2024-02-28 to 2026-12-11) with one encoding
changed (in memory, into a scratch folder) and classify offline with retro_tool's own classifier. No outcome is read.

    python3 retro/generators/ceg/sens_ceg_2426.py <scratch-out>
"""
import contextlib, copy, io, json, math, os, runpy, shutil, sys, types
REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
OUT = sys.argv[1]
sys.path.insert(0, os.path.join(REPO, "retro"))
import build_ceg as B  # noqa: E402
import retro_tool as T  # noqa: E402
from build_acn import load_series, weekly_dates  # noqa: E402
facts0 = json.load(open(B.FACTS, encoding="utf-8"))
engine0 = open(B.ENGINE, encoding="utf-8").read()
raw, spx = load_series("CEG"), load_series("^GSPC")
cegp = B.trading_days("CEG")
dates = [d for d in weekly_dates(B.MODEL_FROM, "2026-12-11", sorted(spx), facts0["prints"])
         if not B.gate(d, facts0, {k: c for k, c in cegp.items() if k <= d})]
assert len(dates) == 146, len(dates)
tax = T.load_taxonomy()


def classify_all(facts, engine, tag, build=B.build):
    out = os.path.join(OUT, tag)
    shutil.rmtree(out, ignore_errors=True)
    res = {}
    for d in dates:
        with contextlib.redirect_stdout(io.StringIO()):
            build(d, facts, raw, spx, engine, out)
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            g = runpy.run_path(os.path.join(out, d, "model.py"), run_name="__retro__")
        q = T.retro_classify(dict(g["RESULT"], report=buf.getvalue()), g["PIT_PROFILE"], tax)
        res[d] = (q["price_state"], g["RESULT"]["signal_short"])
    shutil.rmtree(out, ignore_errors=True)
    return res


def diff(a, b):
    mv = {}
    ch = [d for d in dates if a[d][0] != b[d][0]]
    for d in ch:
        k = f"{a[d][0]}->{b[d][0]}"
        mv[k] = mv.get(k, 0) + 1
    return len(ch), sum(a[d][1] != b[d][1] for d in dates), mv, (ch[0], ch[-1]) if ch else None


SIG = {"gen_pct": (-0.3, 0.4), "sales_pct": (-21.0, 24.0), "om_pct": (27.0, -12.0), "margin_bp": (-1140.0, 440.0),
       "pretax_margin_bp": (-730.0, 1200.0)}


def signals_at(engine, col):
    e = engine
    for k, (bear, xbull) in SIG.items():
        old = f'_f(LATEST["{k}"])'
        assert e.count(old) == 1, k
        e = e.replace(old, repr(bear if col == 2 else xbull))
    return e


def thresholds(engine, row_name, new):
    """Replace one signal's four thresholds in the engine text (a rule-T sensitivity)."""
    lines = engine.split("\n")
    k = [i for i, x in enumerate(lines) if x.strip().startswith(f'("{row_name}"')]
    assert len(k) == 1, row_name
    parts = lines[k[0]].split(", ")
    parts[2:6] = [repr(float(x)) for x in new]
    lines[k[0]] = ", ".join(parts)
    return "\n".join(lines)


base = classify_all(facts0, engine0, "main")
cnt, tiers, by_year = {}, {}, {}
for d in dates:
    cnt[base[d][0]] = cnt.get(base[d][0], 0) + 1
    tiers[base[d][1]] = tiers.get(base[d][1], 0) + 1
    by_year.setdefault(d[:4], {}).setdefault(base[d][0], 0)
    by_year[d[:4]][base[d][0]] += 1
print("main:", cnt, tiers)
print("by year:", by_year)
json.dump(base, open(os.path.join(OUT, "main_ceg_2426.json"), "w"), indent=0)
V = {}
V["every signal at its BEAR value"] = (facts0, signals_at(engine0, 2), B.build)
V["every signal at its XBULL value"] = (facts0, signals_at(engine0, 5), B.build)
old = "BUYBACK           = _cagr(SHARES_HIST[_SY[-1]], SHARES_HIST[_SY[0]], _SY[-1] - _SY[0]) if len(_SY) > 1 else 0.0"
assert engine0.count(old) == 1
V["no net share change in BASE"] = (facts0, engine0.replace(old, "BUYBACK = 0.0"), B.build)
# nuclear output at a whole-percent rounding (rule T's default unit): all four thresholds 0
V["nuclear output thresholds at a whole percent (0/0/0/0)"] = (facts0, thresholds(engine0, "Nuclear generation (GWh)", (0, 0, 0, 0)), B.build)


# rule T without the 2020 change (the 2019 base is only in the FY2021 10-K's Generation statement): 2021-2023 only
def rt3(k, unit, lower):
    v = sorted(x for y, x in facts0["rule_t"][k]["values"].items() if int(y) >= 2021)
    n = len(v)
    med = v[n // 2] if n % 2 else (v[n // 2 - 1] + v[n // 2]) / 2
    worst, best = (v[-1], v[0]) if lower else (v[0], v[-1])
    r = lambda x: math.floor(x / unit + 0.5) * unit
    return (r(worst + (worst - med)), r(worst), r(med), r(best))


e = engine0
for name, k, unit, lower in (("Revenue growth", "revenue", 1, False), ("O&M expense growth", "om", 1, True),
                             ("MARGIN_SIGNAL_NAME", "opmargin", 10, False), ("Pre-tax margin change", "ptmargin", 10, False)):
    if name == "MARGIN_SIGNAL_NAME":
        lines = e.split("\n")
        i = [j for j, x in enumerate(lines) if x.strip().startswith("(MARGIN_SIGNAL_NAME,")][0]
        parts = lines[i].split(", ")
        tail = "," if lines[i].rstrip().endswith(",") else ""
        parts[2:6] = [repr(float(x)) for x in rt3(k, unit, lower)]
        lines[i] = ", ".join(parts) + tail
        e = "\n".join(lines)
    else:
        e = thresholds(e, name, rt3(k, unit, lower))
print("rule T on 2021-2023:", {k: rt3(k, u, l) for k, u, l in (("revenue", 1, False), ("om", 1, True), ("opmargin", 10, False), ("ptmargin", 10, False))})
V["rule T on 2021-2023 only (no 2019 base)"] = (facts0, e, B.build)

# the company's adjusted operating earnings: the history at the adjusted EPS from the first filing that prints each year (FY2023 $6.28 and
# FY2024 $8.67 from the Q4 2024 release, FY2025 $9.39 from the Q4 2025 release), and the guides' midpoints as the current year's EPS
src = open(B.__file__, encoding="utf-8").read()
old_g = '    assert all("unused" in g for g in allg), (as_of, "a usable EPS guide needs its encoding first")\n    eps_now = eps_hist[last_fy]\n'
assert src.count(old_g) == 1
src = src.replace(old_g, '    eps_now = round((allg[-1]["eps_lo"] + allg[-1]["eps_hi"]) / 2, 2) if allg else eps_hist[last_fy]\n')
mod = types.ModuleType("build_ceg_adj")
mod.__file__ = B.__file__
exec(compile(src, B.__file__, "exec"), mod.__dict__)
f = copy.deepcopy(facts0)
ADJ = {"FY24": {"2023": 6.28, "2024": 8.67}, "FY25": {"2023": 6.28, "2024": 8.67, "2025": 9.39}}
for v in f["history_vintages"]:
    if v.get("fy_label") in ADJ:
        v["eps_normalized"] = dict(ADJ[v["fy_label"]])
V["adjusted operating EPS as history, the guides' midpoints as the current year"] = (f, engine0, mod.build)
V["the guides' midpoints as the current year (GAAP history)"] = (facts0, engine0, mod.build)
for name, (f, e, bld) in V.items():
    n, nt, mv, span = diff(base, classify_all(f, e, "v", bld))
    print(f"{name}: {n} classes {mv}{f' ({span[0]} .. {span[1]})' if span else ''}, {nt} tiers", flush=True)
