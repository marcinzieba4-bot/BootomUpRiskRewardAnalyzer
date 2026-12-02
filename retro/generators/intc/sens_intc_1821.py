#!/usr/bin/env python3
"""How far each INTC 2018-2021 judgement call moves the classes: rebuild the 209 dates of 2018-2021 with one encoding changed (in memory, into a
scratch folder) and classify offline with retro_tool's own classifier. No outcome is read.

    python3 retro/generators/intc/sens_intc_1821.py <scratch-out>
"""
import contextlib, copy, io, json, os, runpy, shutil, sys, types
REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
OUT = sys.argv[1]
sys.path.insert(0, os.path.join(REPO, "retro"))
import build_intc as B  # noqa: E402
import retro_tool as T  # noqa: E402
from build_acn import load_series, weekly_dates  # noqa: E402
facts0 = json.load(open(B.FACTS, encoding="utf-8"))
engine0 = open(B.ENGINE, encoding="utf-8").read()
raw, spx = load_series("INTC"), load_series("^GSPC")
dates = weekly_dates("2018-01-01", "2021-12-31", sorted(raw), facts0["prints"])
assert len(dates) == 209
tax = T.load_taxonomy()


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


def pr(f, q):
    return next(p for p in f["prints"] if p["quarter"] == q)


def set_oi(p, cur=None, ya=None, eps=None, eps_prior=None):
    r = p["raw"]
    if cur is not None:
        r["op_income_m"] = cur
    if ya is not None:
        r["op_income_prior_m"] = ya
    om, om0 = r["op_income_m"] / r["sales_m"] * 100, r["op_income_prior_m"] / r["sales_prior_m"] * 100
    p.update(op_margin=round(om + 0.0, 2), op_margin_bp=round((om - om0) * 100 + 0.0, 1))
    if eps is not None:
        p["eps_q"] = eps
    if eps_prior is not None:
        p["eps_q_prior"] = eps_prior


base = classify_all(facts0, engine0, "main")
cnt, tiers = {}, {}
for d in dates:
    cnt[base[d][0]] = cnt.get(base[d][0], 0) + 1
    tiers[base[d][1]] = tiers.get(base[d][1], 0) + 1
print("main:", cnt, tiers)
json.dump(base, open(os.path.join(OUT, "main_intc_1821.json"), "w"), indent=0)
V = {}
NEW = lambda g: g["published"] >= "2018-01-01"
src_b = open(B.__file__, encoding="utf-8").read()


def variant(old, new, name):
    assert src_b.count(old) == 1, old
    m = types.ModuleType(name)
    m.__file__ = B.__file__
    exec(compile(src_b.replace(old, new), B.__file__, "exec"), m.__dict__)
    return m


# 1. no fiscal-year guide read in 2018-2021 (the last full year's EPS rolls over, no margin step)
f = copy.deepcopy(facts0)
f["fy_guides"] = [g for g in f["fy_guides"] if not NEW(g)]
V["the 2018-2021 fiscal-year outlooks unused (rollover EPS, no margin step)"] = (f, engine0, B)
# 2. the GAAP EPS guides read, no guided margin step (the stated operating margins unused)
m2 = variant('margin_guided, fy_margin_base = True, fg["op_margin"]\n        pend = f"; it includes the then pending deal, as published (\'{fg[\'pending\']}\')" if fg.get("pending") else ""\n        guide_text = guide_text.replace("{FYG}", (\n            f"{fy_now} outlook ({fg[\'doc\']}), the GAAP column: \'{fg[\'eps_row\']}\' ("',
             'margin_guided, fy_margin_base = False, h["prev_fy_op_margin"]\n        pend = f"; it includes the then pending deal, as published (\'{fg[\'pending\']}\')" if fg.get("pending") else ""\n        guide_text = guide_text.replace("{FYG}", (\n            f"{fy_now} outlook ({fg[\'doc\']}), the GAAP column: \'{fg[\'eps_row\']}\' ("',
             "build_intc_nomargin")
V["the EPS guides read, no guided margin step"] = (facts0, engine0, m2)
# 3. the non-GAAP EPS guides (each row's second cell) in place of the GAAP ones
f = copy.deepcopy(facts0)
for g in f["fy_guides"]:
    if NEW(g) and "withdrawn" not in g:
        c = float(g["eps_row"].split("|")[2].strip().lstrip("$"))
        g["eps_center"] = c
        pmp = g.get("eps_pm_pct")
        g["eps_range"] = [c, c] if g.get("eps_point") else [round(c * (1 - pmp / 100), 4), round(c * (1 + pmp / 100), 4)]
V["the non-GAAP EPS guides"] = (f, engine0, B)
# 4. the Q1 2020 release's 'not providing full-year guidance' unread (the January FY2020 guide stands to the Q2 2020 release)
f = copy.deepcopy(facts0)
f["fy_guides"] = [g for g in f["fy_guides"] if "withdrawn" not in g]
V["the Q1 2020 withdrawal unread"] = (f, engine0, B)
# 5. the guide with a then pending deal unused (Q3 2019: the modem divestiture and the IM Flash sale)
f = copy.deepcopy(facts0)
f["fy_guides"] = [g for g in f["fy_guides"] if not (NEW(g) and "pending" in g)]
V["the guide with a pending deal unused"] = (f, engine0, B)
# 6. no revenue guide used in 2018-2021: the latest quarter's revenue growth on every date
f = copy.deepcopy(facts0)
f["guides"] = [g for g in f["guides"] if not NEW(g)]
V["no revenue guide: the latest quarter's revenue growth throughout"] = (f, engine0, B)
# 7. the fiscal-year revenue guides as BASE in place of the next quarter's (growth on the last full year's revenue)
f = copy.deepcopy(facts0)
FYREV = {2017: 62761.0, 2018: 70848.0, 2019: 71965.0, 2020: 77867.0}
byday = {g["published"]: g for g in f["fy_guides"] if NEW(g) and "withdrawn" not in g}
for g in f["guides"]:
    fg = byday.get(g["published"])
    if fg and "words" not in g:
        for k in ("level_center_m", "level_pm_m", "level_point"):
            g.pop(k, None)
        rb = FYREV[fg["fy"] - 1]
        g.update(level_m=[fg["revenue_m"]] * 2, prior_sales_m=rb, yoy_pct=[round((fg["revenue_m"] / rb - 1) * 100 + 0.0, 1)] * 2)
V["the fiscal-year revenue guides as BASE"] = (f, engine0, B)
# 8. FY2017 at $3.12, GAAP $1.99 plus the tax reform's stated $1.13 a share (a derived figure: no filing prints it)
f = copy.deepcopy(facts0)
for v in f["history_vintages"]:
    if "2017" in v["eps_normalized"]:
        v["eps_normalized"]["2017"] = 3.12
pr(f, "Q4 2017")["fy_actual"]["eps_normalized"] = 3.12
V["FY2017 at a derived $3.12 (without the tax reform)"] = (f, engine0, B)
# 9. FY2008 and FY2009 at GAAP ($0.92 and $0.77) while in the ten years
f = copy.deepcopy(facts0)
for v in f["history_vintages"]:
    for y, g_ in (("2008", 0.92), ("2009", 0.77)):
        if y in v["eps_normalized"]:
            v["eps_normalized"][y] = g_
a = pr(f, "Q4 2009")["fy_actual"]
a["eps_normalized"] = 0.77
a.pop("prior_eps")
V["FY2008 and FY2009 at GAAP ($0.92, $0.77)"] = (f, engine0, B)
# 10. the 8-K of 2021-03-23's FY2021 guide unused (the Q1 2021 release's is the first)
f = copy.deepcopy(facts0)
f["fy_guides"] = [g for g in f["fy_guides"] if g["source"] != "IC105"]
V["the 8-K of 2021-03-23's FY2021 guide unused"] = (f, engine0, B)
# 9./10. every data signal at its BEAR or XBULL value
for lab, vals in (("BEAR", ("-55.0", "-2790.0", "35.0", "91.0", "-4610.0")), ("XBULL", ("20.0", "700.0", "-9.0", "-18.0", "860.0"))):
    e = engine0
    i0, i1 = e.index("SIGNALS = ["), e.index("(THEME_SIGNAL_NAME, \"/4\"")
    blk = e[i0:i1]
    for key, val in zip(('float(LATEST["sales_pct"])', 'float(LATEST["gross_margin_bp"])', 'float(LATEST["opex_gap_pp"])',
                         'float(LATEST["inventory_gap_pp"])',
                         'round((FY_MARGIN_BASE - PREV_FY_MARGIN) * 100, 1) if MARGIN_GUIDED else float(LATEST["op_margin_bp"])'), vals):
        assert blk.count(key) == 1, key
        blk = blk.replace(key, val)
    V[f"every data signal at its {lab} value"] = (facts0, e[:i0] + blk + e[i1:], B)
# 11. a five-year P/E window
src = open(B.__file__, encoding="utf-8").read()
old = "window = [d for d in days if d > minus_years(as_of, 10) and"
assert src.count(old) == 1
m = types.ModuleType("build_intc_variant")
m.__file__ = B.__file__
exec(compile(src.replace(old, "window = [d for d in days if d > minus_years(as_of, 5) and"), B.__file__, "exec"), m.__dict__)
V["a five-year P/E window"] = (facts0, engine0, m)
for name, (f, e, mod) in V.items():
    r = classify_all(f, e, "v", mod)
    c, t, mv, span = diff(base, r)
    print(f"{name}: {c} classes, {t} tiers {mv} {span or ''}", flush=True)
