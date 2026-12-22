#!/usr/bin/env python3
"""How far each NFLX 2018-2021 judgement call moves the classes: rebuild the 209 dates with one encoding changed (in memory, into a
scratch folder) and classify offline with retro_tool's own classifier. No outcome is read.

    python3 retro/generators/nflx/sens_nflx_1821.py <scratch-out> --filings <dir>

(--filings: the downloads of gen_nflx_1821.py, for the paid-memberships variant, which reads the 2018 letters' 'Paid Memberships' row.)
"""
import argparse, contextlib, copy, glob, io, json, os, re, runpy, shutil, sys, types
REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
ap = argparse.ArgumentParser()
ap.add_argument("out")
ap.add_argument("--filings", required=True)
a = ap.parse_args()
OUT = a.out
sys.path.insert(0, os.path.join(REPO, "retro"))
import build_nflx as B  # noqa: E402
import retro_tool as T  # noqa: E402
from build_acn import load_series, weekly_dates  # noqa: E402
facts0 = json.load(open(B.FACTS, encoding="utf-8"))
engine0 = open(B.ENGINE, encoding="utf-8").read()
engs0 = {k: open(getattr(B, k), encoding="utf-8").read() for k in ("ENGINE2", "ENGINE3", "ENGINE4")}
raw, spx = load_series("NFLX"), load_series("^GSPC")
dates = weekly_dates("2018-01-01", "2021-12-31", sorted(raw), facts0["prints"])
assert len(dates) == 209
tax = T.load_taxonomy()
os.makedirs(OUT, exist_ok=True)


def variant_module(old=None, new=None, engines=None):
    """A copy of build_nflx with one line of its source replaced and/or other engines (the module on disk is untouched)."""
    src = open(B.__file__, encoding="utf-8").read()
    if old:
        assert src.count(old) == 1, old
        src = src.replace(old, new)
    m = types.ModuleType("build_nflx_variant")
    m.__file__ = B.__file__
    exec(compile(src, B.__file__, "exec"), m.__dict__)
    for k, e in (engines or {}).items():
        p = os.path.join(OUT, f"{k}_variant.tmpl")
        open(p, "w", encoding="utf-8").write(e)
        setattr(m, k, p)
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


def diff(x, y):
    mv = {}
    for d in dates:
        if x[d][0] != y[d][0]:
            k = f"{x[d][0]}->{y[d][0]}"
            mv[k] = mv.get(k, 0) + 1
    ch = [d for d in dates if x[d][0] != y[d][0]]
    return len(ch), sum(x[d][1] != y[d][1] for d in dates), mv, (ch[0], ch[-1]) if ch else None


base = classify_all(facts0, engine0, "main")
cnt, tiers = {}, {}
for d in dates:
    cnt[base[d][0]] = cnt.get(base[d][0], 0) + 1
    tiers[base[d][1]] = tiers.get(base[d][1], 0) + 1
print("main:", cnt, tiers, flush=True)
json.dump(base, open(os.path.join(OUT, "main_nflx_1821.json"), "w"), indent=0)
V = {}
new = lambda x: x["published"] >= "2018-01-01"
# 1. paid memberships from the Q4 2017 letter (the 2018 tables' 'Paid Memberships' row under 'Total Streaming' in place of 'Total
#    Memberships'), so the subscriber signal reads paid memberships throughout
f = copy.deepcopy(facts0)
for p in f["prints"]:
    if new(p) and not p.get("subs_paid"):
        acc = next(s["url"].split("/")[-1][:-4] for k, s in f["sources"].items() if k == p["source"])
        fp = glob.glob(os.path.join(a.filings, "*", acc, "EX-99.1*.rows.txt"))[0]
        lines = open(fp, encoding="utf-8").read().splitlines()
        i = next(j for j, ln in enumerate(lines) if ln.startswith("(in millions except per share data"))
        hdr = [c.replace(" ", "") for c in lines[i].split(" | ")[1:]]
        j0 = next(j for j in range(i, len(lines)) if lines[j] == "Total Streaming:")
        ln = next(lines[j] for j in range(j0, len(lines)) if lines[j].startswith("Paid Memberships |"))
        vals = [float(c) for c in ln.split(" | ")[1:]]
        lab = lambda q: f"Q{q[1]}'{q[-2:]}"
        m1, m0 = vals[hdr.index(lab(p["quarter"]))], vals[hdr.index(lab(f"Q{p['quarter'][1]} {int(p['quarter'][3:]) - 1}"))]
        p["raw"]["subs_k"], p["raw"]["subs_prior_k"] = round(m1 * 1000, 1), round(m0 * 1000, 1)
        p.update(subs_m=round(m1, 3), subs_pct=round((m1 / m0 - 1) * 100 + 0.0, 1))
        print("paid:", p["quarter"], p["subs_m"], p["subs_pct"], flush=True)
V["paid memberships from Q4 2017"] = (f, engine0, B)
# 2. the subscriber signal n/r throughout (no membership count used)
f = copy.deepcopy(facts0)
for p in f["prints"]:
    if new(p):
        p["raw"]["subs_k"] = p["raw"]["subs_prior_k"] = None
        p.update(subs_m=None, subs_pct=None, subs_note="n/r (test only)", subs_paid=False)
V["memberships unused (subscribers n/r)"] = (f, engine0, B)
# 3. no operating margin step (the targets of 2018-2021 unused: the latest quarter's margin change)
f = copy.deepcopy(facts0)
for g in f["guides"]:
    if g["fy"] >= 2018:
        g.pop("op_margin_guide", None)
        g.pop("op_margin_range", None)
V["no operating margin step"] = (f, engine0, B)
# 4. the FY2018 10-11% range at its lower end (10%) from the letters that say 'near the lower end' and 'at the lower end'
f = copy.deepcopy(facts0)
for g in f["guides"]:
    if g["fy"] == 2018 and g.get("op_margin_range") and g["doc"] in ("Q2 2018 letter", "Q3 2018 letter"):
        g["op_margin_guide"] = 10.0
V["FY2018 range at its lower end from Q2 2018"] = (f, engine0, B)
# 5. the next-quarter revenue forecasts unused (the latest quarter's revenue growth)
f = copy.deepcopy(facts0)
f["guides"] = [g for g in f["guides"] if not (g.get("level_stated") and new(g))]
V["revenue forecasts unused"] = (f, engine0, B)
# 6. FY2017 without the Tax Act charge ($79.1M over 446.814M diluted shares: $1.43), in the vintages and the Q4 2017 print
f = copy.deepcopy(facts0)
adj = round(1.25 + 79.1 / 446.814, 2)
for v in f["history_vintages"]:
    if "2017" in v["eps_normalized"]:
        v["eps_normalized"]["2017"] = adj
for p in f["prints"]:
    if p.get("fy_actual") and p["fy_actual"]["fy"] == 2017:
        p["fy_actual"]["eps_normalized"] = adj
V[f"FY2017 at ${adj} without the Tax Act charge"] = (f, engine0, B)
# 7. a five-year P/E window
V["a five-year P/E window"] = (facts0, engine0, variant_module("if d > minus_years(as_of, 10) and", "if d > minus_years(as_of, 5) and"))
# 8./9. every data signal at its BEAR or XBULL value (all four engines)
for lab, vals in (("BEAR", ("29.0", "20.0", "-860.0", "26.0", "-3310.0")), ("XBULL", ("173.0", "-150.0", "2030.0", "-55.0", "43910.0"))):
    es = {}
    for k, e, fl in (("ENGINE", engine0, "float"), ("ENGINE2", engs0["ENGINE2"], "_f"), ("ENGINE3", engs0["ENGINE3"], "_f"),
                     ("ENGINE4", engs0["ENGINE4"], "_f")):
        i0, i1 = e.index("SIGNALS = ["), e.index("THEME_SIGNAL_NAME, \"/4\"")
        blk = e[i0:i1]
        for key, val in zip((f'{fl}(LATEST["subs_pct"])', f'{fl}(LATEST["churn_bp"])', f'{fl}(LATEST["gross_margin_bp"])',
                             f'{fl}(LATEST["sac_pct"])', 'round((FY_MARGIN_BASE - PREV_FY_MARGIN) * 100, 1) if MARGIN_GUIDED else float(LATEST["op_margin_bp"])'),
                            vals):
            assert key in blk, (k, key)
            blk = blk.replace(key, val)
        es[k] = e[:i0] + blk + e[i1:]
    V[f"every data signal at its {lab} value"] = (facts0, es["ENGINE"], variant_module(engines={k: es[k] for k in ("ENGINE2", "ENGINE3", "ENGINE4")}))
for name, (f, e, m) in V.items():
    r = classify_all(f, e, "v", m)
    c, t, mv, span = diff(base, r)
    print(f"{name}: {c} classes, {t} tiers {mv} {span or ''}", flush=True)
