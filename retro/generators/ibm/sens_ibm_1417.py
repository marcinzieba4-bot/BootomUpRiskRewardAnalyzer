#!/usr/bin/env python3
"""How far each IBM 2014-2017 judgement call moves the classes: rebuild the 209 dates with one encoding changed (in memory, into a
scratch folder) and classify offline with retro_tool's own classifier. No outcome is read. <filings> is the edgar.py download folder
(the successor-segment variant reads the 2016-2017 releases' segment rows from it).

    python3 retro/generators/ibm/sens_ibm_1417.py <scratch-out> <filings>
"""
import contextlib, copy, io, json, os, runpy, shutil, sys, types
REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
OUT, FIL = sys.argv[1], sys.argv[2]
sys.path.insert(0, os.path.join(REPO, "retro"))
import build_ibm as B  # noqa: E402
import retro_tool as T  # noqa: E402
from build_acn import load_series, weekly_dates  # noqa: E402
facts0 = json.load(open(B.FACTS, encoding="utf-8"))
engine0 = open(B.ENGINE, encoding="utf-8").read()
raw, spx = load_series("IBM"), load_series("^GSPC")
dates = weekly_dates("2014-01-01", "2017-12-31", sorted(raw), facts0["prints"])
assert len(dates) == 209
tax = T.load_taxonomy()


def variant_module(old, new):
    """A copy of build_ibm with one line of its source replaced (the module on disk is untouched)."""
    src = open(B.__file__, encoding="utf-8").read()
    assert src.count(old) == 1, old
    m = types.ModuleType("build_ibm_variant")
    m.__file__ = B.__file__
    exec(compile(src.replace(old, new), B.__file__, "exec"), m.__dict__)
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
print("main:", cnt, tiers)
json.dump(base, open(os.path.join(OUT, "main_ibm.json"), "w"), indent=0)
V = {}
# 1. the 'at least' (and '$12.45+') bounds read as point guides (the latest numeric figure of either kind wins)
f = copy.deepcopy(facts0)
pts = [{"fy": g["fy"], "published": g["published"], "source": g["source"], "doc": g["doc"], "kind": "range",
        "eps_guide": [g["bound"], g["bound"]], "quote": g["quote"]} for g in f["bound_guides"]]
f["eps_guides"] = sorted(f["eps_guides"] + pts, key=lambda g: g["published"])
f["bound_guides"] = []
V["the bounds read as point guides"] = (f, engine0, B)
# 2. no EPS guide: the last full year's EPS on every date
f = copy.deepcopy(facts0)
f["eps_guides"] = []
V["no EPS guide used: the last full year's EPS"] = (f, engine0, B)
# 3. the Q3 2014 GAAP growth range unused (FY13's EPS stands for 2014 after the Q3 2014 print)
f = copy.deepcopy(facts0)
f["eps_guides"] = [g for g in f["eps_guides"] if g["fy"] != 2014]
V["the Q3 2014 growth range unused"] = (f, engine0, B)
# 4. BASE on the latest quarter's revenue growth as reported instead of adjusting for currency (and the divested businesses)
mod = variant_module('    fwd = [latest["sales_cc_pct"]] * 2\n', '    fwd = [latest["sales_pct"]] * 2\n')
V["BASE on revenue growth as reported"] = (facts0, engine0, mod)
# 5. FY2013 not restated before the FY2014 10-K ($14.94 with the Microelectronics business until 2015-02-24)
f = copy.deepcopy(facts0)
f["restatements"] = [r for r in f["restatements"] if r["published"] < "2014-01-01"]
V["FY2013 not restated before the FY2014 10-K"] = (f, engine0, B)
# 6. from Q1 2016 the two n/r signals read on the successor segments: Global Services as Global Business Services plus Technology
# Services & Cloud Platforms, Software as Cognitive Solutions (each release's own rows)
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import gen_ibm as G  # noqa: E402
import re  # noqa: E402
f = copy.deepcopy(facts0)
acc = {s: v["url"].rsplit("/", 1)[1][:-4] for s, v in f["sources"].items()}
for p in f["prints"]:
    if p["fy"] < 2016:
        continue
    fl = G.Filing(FIL, acc[p["source"]], "*.rows.txt")
    i0 = fl.index("COMPARATIVE FINANCIAL RESULTS")
    row = lambda rx: G.nums([ln for ln in fl.lines[i0:] if re.match(rx, ln)][0])
    gbs, ts, cs = row(r"^Global Business Services \|"), row(r"^Technology Services & Cloud Platforms \|"), row(r"^Cognitive Solutions \|")
    p["raw"].update(gs_m=gbs[0] + ts[0], gs_prior_m=gbs[1] + ts[1], sw_m=cs[0], sw_prior_m=cs[1])
    p["gs_pct"] = round(((gbs[0] + ts[0]) / (gbs[1] + ts[1]) - 1) * 100 + 0.0, 1)
    p["sw_pct"] = round((cs[0] / cs[1] - 1) * 100 + 0.0, 1)
mod = variant_module('    assert (r["gs_m"] is None) == (r["sw_m"] is None) == (p["fy"] >= 2016), (p["quarter"], "Global Services and Software n/r from 2016")\n',
                     '\n')
V["the n/r signals read on the successor segments from Q1 2016"] = (f, engine0, mod)
# 7. a five-year P/E window
mod = variant_module('    window = [d for d in days if d > minus_years(as_of, 10) and d >= h["pe_window_start"]]\n',
                     '    window = [d for d in days if d > minus_years(as_of, 5) and d >= h["pe_window_start"]]\n')
V["a five-year P/E window"] = (facts0, engine0, mod)
# 8./9. every data signal at its BEAR or XBULL value (the n/r ones too)
for lab, vals in (("BEAR", ("-3.0", "-9.0", "-13.0", "-260.0", "-950.0")), ("XBULL", ("17.0", "9.0", "10.0", "310.0", "290.0"))):
    e = engine0
    i0, i1 = e.index("SIGNALS = ["), e.index("THEME_SIGNAL_NAME, \"/4\"")
    blk = e[i0:i1]
    for key, val in zip(('_f(LATEST["gs_pct"])', '_f(LATEST["sw_pct"])', '_f(LATEST["sales_pct"])', '_f(LATEST["gm_bp"])',
                         '_f(LATEST["ptm_bp"])'), vals):
        assert key in blk
        blk = blk.replace(key, val)
    V[f"every data signal at its {lab} value"] = (facts0, e[:i0] + blk + e[i1:], B)
for name, (f, e, m) in V.items():
    r = classify_all(f, e, "v", m)
    c, t, mv, span = diff(base, r)
    print(f"{name}: {c} classes, {t} tiers {mv} {span or ''}", flush=True)
