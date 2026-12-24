#!/usr/bin/env python3
"""How far each VST 2020-2023 judgement call moves the classes: rebuild the built dates (2020-02-28 to 2023-12-29) with one encoding
changed (in memory, into a scratch folder) and classify offline with retro_tool's own classifier. No outcome is read.

    python3 retro/generators/vst/sens_vst_2023.py <scratch-out>
"""
import contextlib, copy, io, json, os, runpy, shutil, sys
REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
OUT = sys.argv[1]
sys.path.insert(0, os.path.join(REPO, "retro"))
import build_vst as B  # noqa: E402
import retro_tool as T  # noqa: E402
from build_acn import load_series, weekly_dates  # noqa: E402
facts0 = json.load(open(B.FACTS, encoding="utf-8"))
engine0 = open(B.ENGINE, encoding="utf-8").read()
raw, spx = load_series("VST"), load_series("^GSPC")
vst = B.trading_days("VST")
dates = [d for d in weekly_dates(B.MODEL_FROM, "2023-12-31", sorted(spx), facts0["prints"])
         if not B.gate(d, facts0, {k: c for k, c in vst.items() if k <= d})]
assert len(dates) == 201, len(dates)
tax = T.load_taxonomy()


def classify_all(facts, engine, tag):
    out = os.path.join(OUT, tag)
    shutil.rmtree(out, ignore_errors=True)
    res = {}
    for d in dates:
        with contextlib.redirect_stdout(io.StringIO()):
            B.build(d, facts, raw, spx, engine, out)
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


def signals_at(engine, col):
    vals = {"retail_pct": (-11.0, 8.0), "gen_pct": (-93.0, 279.0), "sales_pct": (10.0, 68.0), "op_margin_bp": (-320.0, 1150.0),
            "pretax_margin_bp": (-1430.0, 1140.0)}
    e = engine
    for k, (bear, xbull) in vals.items():
        old = f'_f(LATEST["{k}"])'
        assert e.count(old) == 1, k
        e = e.replace(old, repr(bear if col == 2 else xbull))
    return e


base = classify_all(facts0, engine0, "main")
cnt, tiers, by_year = {}, {}, {}
for d in dates:
    cnt[base[d][0]] = cnt.get(base[d][0], 0) + 1
    tiers[base[d][1]] = tiers.get(base[d][1], 0) + 1
    by_year.setdefault(d[:4], {}).setdefault(base[d][0], 0)
    by_year[d[:4]][base[d][0]] += 1
print("main:", cnt, tiers)
print("by year:", by_year)
json.dump(base, open(os.path.join(OUT, "main_vst.json"), "w"), indent=0)
V = {}
V["every signal at its BEAR value"] = (facts0, signals_at(engine0, 2))
V["every signal at its XBULL value"] = (facts0, signals_at(engine0, 5))
old = "BUYBACK           = _cagr(SHARES_HIST[_SY[-1]], SHARES_HIST[_SY[0]], _SY[-1] - _SY[0]) if len(_SY) > 1 else 0.0"
assert engine0.count(old) == 1
V["no net share change in BASE"] = (facts0, engine0.replace(old, "BUYBACK = 0.0"))
f = copy.deepcopy(facts0)
f["ni_guides"] = []
V["no earnings guide read (the last full year's EPS on every date)"] = (f, engine0)
f = copy.deepcopy(facts0)
for g in f["ni_guides"]:
    g["pref_q_m"] = 0.0
    g["loss"] = sum(g["ni_m"]) / 2 <= 0
V["the preferred dividends not deducted from the earnings guides"] = (f, engine0)
f = copy.deepcopy(facts0)
w = f["guide_words"][0]
f["ni_guides"].append({"fy": 2021, "published": w["published"], "source": w["source"], "title": "SENSITIVITY", "kind": "ni_range",
                       "ni_m": [-1.0, -1.0], "row": "the words read as a withdrawal", "shares_print": "Q4 2020", "shares_m": 491.090468,
                       "pref_q_m": 0.0, "shares_note": "", "loss": True})
f["ni_guides"].sort(key=lambda g: g["published"])
V["the Q4 2020 words read as a withdrawal of the 2021 guide"] = (f, engine0)
f = copy.deepcopy(facts0)
for v in f["history_vintages"]:
    if "eps_normalized" in v and "2020" in v["eps_normalized"]:
        del v["eps_normalized"]["2020"]
        v["eps_excluded"]["2020"] = "sensitivity: distorted"
        t = v["one_off_tests"]["2020"]
        t.update(listed_charges_m=t["pretax_m"] + 1.0, distorted=True, kept=False)
V["FY2020 excluded (its listed charges counted as distorting)"] = (f, engine0)
ONLY = sys.argv[2:]     # optional: run only the variants whose names start with these words
for name, (f, e) in V.items():
    if ONLY and not any(name.startswith(o) for o in ONLY):
        continue
    n, nt, mv, span = diff(base, classify_all(f, e, "v"))
    print(f"{name}: {n} classes {mv}{f' ({span[0]} .. {span[1]})' if span else ''}, {nt} tiers", flush=True)
