#!/usr/bin/env python3
"""How far each INTC 2022-2026 judgement call moves the classes: rebuild the 256 dates of 2022-2026 with one encoding changed (in memory, into a
scratch folder) and classify offline with retro_tool's own classifier. No outcome is read.

    python3 retro/generators/intc/sens_intc_2226.py <scratch-out>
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
dates = weekly_dates("2022-01-01", "2026-11-27", sorted(raw), facts0["prints"])
assert len(dates) == 256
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
json.dump(base, open(os.path.join(OUT, "main_intc_2226.json"), "w"), indent=0)
V = {}
NEW = lambda g: g["published"] >= "2022-01-01"
src_b = open(B.__file__, encoding="utf-8").read()


def variant(old, new, name):
    assert src_b.count(old) == 1, old
    m = types.ModuleType(name)
    m.__file__ = B.__file__
    exec(compile(src_b.replace(old, new), B.__file__, "exec"), m.__dict__)
    return m


# 1. no fiscal-year guide read in 2022 (the last full year's EPS rolls over)
f = copy.deepcopy(facts0)
f["fy_guides"] = [g for g in f["fy_guides"] if not NEW(g)]
V["the 2022 fiscal-year outlooks unused (rollover EPS)"] = (f, engine0, B)
# 2. the non-GAAP EPS guides (each row's second cell) in place of the GAAP ones
f = copy.deepcopy(facts0)
for g in f["fy_guides"]:
    if NEW(g):
        c = float(g["eps_row"].split("|")[2].strip().lstrip("$"))
        g["eps_center"], g["eps_range"] = c, [c, c]
V["the non-GAAP 2022 EPS guides"] = (f, engine0, B)
# 3. no revenue guide used in 2022-2026: the latest quarter's revenue growth on every date
f = copy.deepcopy(facts0)
f["guides"] = [g for g in f["guides"] if not NEW(g)]
V["no revenue guide: the latest quarter's revenue growth throughout"] = (f, engine0, B)
# 4. FY2022 distorted by the mirror test with the McAfee sale gain counted as a one-off ($4.6 billion, inside 'gains on equity
# investments'): excluded as the latest year and then a gap
f = copy.deepcopy(facts0)
for v in f["history_vintages"]:
    if v["published"] >= "2023-01-27" and "2022" in v["eps_normalized"]:
        del v["eps_normalized"]["2022"]
        v["eps_excluded"]["2022"] = "distorted (the mirror test with the McAfee gain): sensitivity"
a = pr(f, "Q4 2022")["fy_actual"]
a["eps_normalized"] = None
a["excluded_note"] = "distorted (the mirror test with the McAfee gain): sensitivity"
V["FY2022 excluded (the McAfee gain counted as a one-off)"] = (f, engine0, B)
# 5. the reduced dividend from the Q2 2023 release (the first filing that states the rate), not derived from the Q1 2023 10-Q
f = copy.deepcopy(facts0)
for d in f["dividends"]:
    if d["source"] == "IC118":
        d["published"] = "2023-07-28"
V["the $0.125 dividend from the Q2 2023 release (not derived)"] = (f, engine0, B)
# 6. the dividend suspension unread until the FY2024 10-K (the $0.125 rate stands from the Q2 2024 release)
f = copy.deepcopy(facts0)
for d in f["dividends"]:
    if d["source"] == "IC125":
        d["published"] = "2025-02-03"
V["the dividend suspension from the FY2024 10-K"] = (f, engine0, B)
# 7. DURABLE (the 10-Ks' cyclical words read as the industry's, the INTC FY2007 reading)
f = copy.deepcopy(facts0)
for v in f["history_vintages"]:
    if v["published"] >= "2022-01-01":
        v["kind"] = "DURABLE"
V["DURABLE in place of CYCLICAL (label)"] = (f, engine0, B)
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
