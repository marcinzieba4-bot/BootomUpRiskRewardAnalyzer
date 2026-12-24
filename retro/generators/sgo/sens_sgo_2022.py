#!/usr/bin/env python3
"""How far each SGO 2022-2026 judgement call moves the classes: rebuild the 259 dates with one encoding changed (in memory, into a
scratch folder) and classify offline with retro_tool's own classifier. No outcome is read.

    python3 retro/generators/sgo/sens_sgo_2022.py <scratch-out>      # PART=k/n: every nth variant; ONLY=text: those whose name holds it
"""
import contextlib, copy, io, json, os, runpy, shutil, sys, types
REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
OUT = sys.argv[1]
sys.path.insert(0, os.path.join(REPO, "retro"))
import build_sgo as B  # noqa: E402
import retro_tool as T  # noqa: E402
from build_acn import load_series, weekly_dates  # noqa: E402
facts0 = json.load(open(B.FACTS, encoding="utf-8"))
engine0 = open(B.ENGINE, encoding="utf-8").read()
raw, spx = load_series("SGO.PA"), load_series("^GSPC")
dates = weekly_dates("2022-01-01", "2026-12-18", sorted(raw), facts0["prints"])
assert len(dates) == 259
tax = T.load_taxonomy()


def variant_module(*pairs):
    """A copy of build_sgo with passages of its source replaced (the module on disk is untouched): variant_module(old, new, ...)."""
    src = open(B.__file__, encoding="utf-8").read()
    for old, new in zip(pairs[::2], pairs[1::2]):
        assert src.count(old) == 1, old
        src = src.replace(old, new)
    m = types.ModuleType("build_sgo_variant")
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


base = classify_all(facts0, engine0, "main" + os.environ.get("PART", "0/1")[0])
cnt, tiers = {}, {}
for d in dates:
    cnt[base[d][0]] = cnt.get(base[d][0], 0) + 1
    tiers[base[d][1]] = tiers.get(base[d][1], 0) + 1
print("main:", cnt, tiers)
json.dump(base, open(os.path.join(OUT, "main_sgo_2022.json"), "w"), indent=0)
V = {}
def reported(f):
    """the company's EPS before the one-offs are left out: disposal results, write-downs and the glass fines stay in"""
    for v in f["history_vintages"]:
        v["eps_normalized"] = dict(v["eps_reported"])
    for p in f["prints"]:
        if "fy_actual" in p:
            v = next(v for v in f["history_vintages"] if v["fy_label"] == p["fy_actual"]["fy_label"])
            p["fy_actual"]["eps_normalized"] = v["eps_reported"][str(p["fy_actual"]["fy"])]
    return f



V["the company's EPS as reported (fines, disposals, write-downs in)"] = (reported(copy.deepcopy(facts0)), engine0, B)
V["BASE on reported sales growth throughout"] = (facts0, engine0, variant_module('    g_now = latest["fwd_pct"]\n', '    g_now = latest["sales_pct"]\n'))
e = engine0.replace('"BASE":  FWD_MID + MARGIN_CONTRIB + BUYBACK,', '"BASE":  FWD_MID + MARGIN_CONTRIB,')
assert e != engine0
V["no net share change in BASE"] = (facts0, e, B)
e = engine0.replace('proxy = sum(score_signal(cv, bf, blf, xf, hib) * w', 'proxy = sum(score_signal(None if LATEST["quarter"][1] in "13" and "(half)" in nm else cv, bf, blf, xf, hib) * w')
e = e.replace('for (_, _, _, bf, blf, xf, cv, hib, _), w in zip(SIGNALS, WEIGHTS))\n    sca =', 'for (nm, _, _, bf, blf, xf, cv, hib, _), w in zip(SIGNALS, WEIGHTS))\n    sca =')
assert e.count("nm, _, _") == 1 and '"(half)" in nm' in e
V["half-year results not reported (BASE) on the sales-only prints"] = (facts0, e, B)
V["a three-year P/E window"] = (facts0, engine0, variant_module('if d > minus_years(as_of, 10)', 'if d > minus_years(as_of, 3)'))
f = copy.deepcopy(facts0)                          # the EPS the releases print: on the average shares in circulation
CIRC = {"2012": 2.00, "2013": 1.86, "2014": 1.74, "2015": 2.09, "2016": 2.53, "2017": 2.96, "2018": 3.18, "2019": 3.53, "2020": 2.74, "2021": 5.35, "2022": 6.48, "2023": 6.39, "2024": 6.95, "2025": 6.70}
for p in f["prints"]:
    if "fy_actual" in p and p["fy_actual"]["fy"] >= 2020:
        p["fy_actual"]["eps_normalized"] = CIRC[str(p["fy_actual"]["fy"])]
for v in f["history_vintages"]:
    if v["published"] > "2021-01-01":
        c = {**CIRC, **({"2023": 6.73} if v["fy_label"] in ("FY24", "FY25") else {})}
        v["eps_normalized"].update({y: x for y, x in c.items() if y in v["eps_normalized"]})
V["EPS on the average shares in circulation, as the releases print it"] = (f, engine0, B)
for yy in (2018, 2020, 2021):                            # a year whose reported EPS is under half the recurring one, left out of the growth measures
    e = engine0.replace("for y in _FY[1:] if y - 1 in EPS_NORM]", f"for y in _FY[1:] if y - 1 in EPS_NORM and {yy} not in (y, y - 1)]").replace(
        "for y in _FY[1:] if y - 2 in EPS_NORM]", f"for y in _FY[1:] if y - 2 in EPS_NORM and {yy} not in (y, y - 2)]")
    assert e != engine0
    V[f"{yy} left out of the growth measures (BEAR, XBULL)"] = (facts0, e, B)
f = copy.deepcopy(facts0)
for t in f["theme_reads"]:
    if t["theme"] == "ECOMMERCE":
        t["applies"] = False
V["ECOMMERCE not on the watch list"] = (f, engine0, B)
NM = '    margin_guided = bool(margin) '
V["no guided step from the 2023 margin range (9% to 11%)"] = (facts0, engine0, variant_module(NM, "    margin_guided = False "))
V["the 2023 margin range kept to the year's results (words do not replace a range)"] = (facts0, engine0, variant_module(
    '    margin = ga.get("margin_pct") if ga else None\n', '    margin = next((g["margin_pct"] for g in guides[::-1] if g.get("margin_pct")), None)\n'))
V["the floors as guided margins (10% for 2024 and from July 2023, 11.0% for 2025)"] = (facts0, engine0, variant_module(
    '    margin = ga.get("margin_pct") if ga else None\n', """    margin = ga.get("margin_pct") if ga else None
    if ga and not margin and ("double-digit operating margin" in ga["translation"] or "in double digits" in ga["translation"]):
        margin = [10.0, 10.0]
    if ga and "above 11.0%" in ga["translation"]:
        margin = [11.0, 11.0]
"""))
# recurring net income on the definition used to mid-2024 throughout: 2023, 2024 and the first half of 2025 as the company states the effect;
# for 2025 and the first half of 2026 it states none: 2025's gross items less 24% tax (its own rate), and the same share of the first half of 2025's
f = copy.deepcopy(facts0)
X25 = round((290 + 30) * 0.76)
OLD = {"2023": 6.40, "2024": round((3474 - 227) / 499.050774, 2), "2025": round((3309 - X25) / 494.824319, 2)}
for v in f["history_vintages"]:
    if v["fy_label"] in ("FY24", "FY25"):
        v["eps_normalized"].update({y: x for y, x in OLD.items() if y in v["eps_normalized"]})
REC = {"H1 2025": [1797 - 132, 1706], "H2 2025": [1512 - (X25 - 132), 1541], "H1 2026": [1684 - 132, 1665]}
for p in f["prints"]:
    if "fy_actual" in p and p["fy_actual"]["fy"] >= 2024:
        p["fy_actual"]["eps_normalized"] = OLD[str(p["fy_actual"]["fy"])]
    if p["half"] in REC:
        a, b = REC[p["half"]]
        p["raw"]["half"]["rec"] = [a, b]
        p.update(rec_m=a, rec_prior_m=b, rec_pct=round((a / b - 1) * 100 + 0.0, 1))
V["recurring EPS on the definition used to mid-2024 throughout (2025 estimated)"] = (f, engine0, B)
f = copy.deepcopy(facts0)
for p in f["prints"]:
    if p["half"] == "H2 2024":
        p["raw"]["half"]["rec"] = [3474 - 1706, 3416 - 1821]
        p.update(rec_m=1768, rec_prior_m=1595, rec_pct=round((1768 / 1595 - 1) * 100, 1))
V["H2 2024 as the year (new definition) less the first half (former one)"] = (f, engine0, B)
f = copy.deepcopy(facts0)
for v in f["history_vintages"]:
    if v["fy_label"] in ("FY24", "FY25"):
        v["eps_normalized"]["2023"] = 6.40
V["2023 as first published (before the new definition)"] = (f, engine0, B)
f = copy.deepcopy(facts0)
for v in f["history_vintages"]:
    if v["published"] > "2023-01-01":
        v["kind"] = "DURABLE"
V["DURABLE from the 2022 document, which drops the word cyclical"] = (f, engine0, B)
f = copy.deepcopy(facts0)
late = {"Q1 2023": "2023-04-28", "Q4 2023": "2024-07-10", "Q2 2024": "2024-07-26", "Q2 2025": "2025-08-05", "Q1 2026": "2026-05-06", "Q2 2026": "2026-07-31"}
src = {p["source"]: late[p["quarter"]] for p in f["prints"] if p["quarter"] in late and p["quarter"] != "Q4 2023"}      # the 2023 results were on the register that evening in English
for k in ("prints", "guides", "dividends", "notes"):
    for x in f[k]:
        if x["source"] in src:
            x["published"] = src[x["source"]]
            if k == "prints":
                x["release_time"] = "public by that day's Paris close"
for k, d in src.items():
    f["sources"][k]["published"] = d
V["the releases deposited late counted from the register's day"] = (f, engine0, B)
for lab, vals in (("BEAR", ("-14.0", "-120.0", "-19.0", "-16.0", "-21.0")), ("XBULL", ("29.0", "80.0", "30.0", "33.0", "23.0"))):
    e = engine0
    i0, i1 = e.index("SIGNALS = ["), e.index("(THEME_SIGNAL_NAME, \"/4\"")
    blk = e[i0:i1]
    for key, val in zip(('float(LATEST["sales_pct"])',
                         'round((FY_MARGIN_BASE - PREV_FY_MARGIN) * 100, 1) if MARGIN_GUIDED else float(LATEST["op_margin_bp"])',
                         'float(LATEST["op_pct"])', 'float(LATEST["rec_pct"])', 'float(LATEST["cf_pct"])'), vals):
        assert key in blk, key
        blk = blk.replace(key, val)
    V[f"every data signal at its {lab} value"] = (facts0, e[:i0] + blk + e[i1:], B)
PART = [int(x) for x in os.environ.get("PART", "0/1").split("/")]      # PART=k/n runs every nth variant (independent parts)
for name, (f, e, m) in [x for x in V.items() if os.environ.get("ONLY", "") in x[0]][PART[0]::PART[1]]:
    r = classify_all(f, e, f"v{PART[0]}", m)
    c, t, mv, span = diff(base, r)
    print(f"{name}: {c} classes, {t} tiers {mv} {span or ''}", flush=True)
