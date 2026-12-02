#!/usr/bin/env python3
"""How far each IBM 2022-2026 judgement call moves the classes: rebuild the 256 dates with one encoding changed (in memory, into a
scratch folder) and classify offline with retro_tool's own classifier. No outcome is read.

    python3 retro/generators/ibm/sens_ibm_2226.py <scratch-out>
"""
import contextlib, copy, io, json, os, runpy, shutil, sys, types
REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
OUT = sys.argv[1]
sys.path.insert(0, os.path.join(REPO, "retro"))
import build_ibm as B  # noqa: E402
import retro_tool as T  # noqa: E402
from build_acn import load_series, weekly_dates  # noqa: E402
facts0 = json.load(open(B.FACTS, encoding="utf-8"))
engine0 = open(B.ENGINE, encoding="utf-8").read()
raw, spx = load_series("IBM"), load_series("^GSPC")
dates = weekly_dates("2022-01-01", "2026-11-27", sorted(raw), facts0["prints"])
assert len(dates) == 256
tax = T.load_taxonomy()


def variant_module(pairs):
    """A copy of build_ibm with lines of its source replaced (the module on disk is untouched)."""
    src = open(B.__file__, encoding="utf-8").read()
    for old, new in pairs:
        assert src.count(old) == 1, old
        src = src.replace(old, new)
    m = types.ModuleType("build_ibm_variant")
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
print("main:", cnt, tiers)
json.dump(base, open(os.path.join(OUT, "main_ibm.json"), "w"), indent=0)
V = {}
new_guides = lambda f: [g for g in f["guides"] if g["published"] >= "2022-01-01"]


def keep_2022(f, e):
    """FY2022 in the EPS history at e (not excluded), wherever the sheet holds it."""
    for v in f["history_vintages"]:
        if "2022" in v.get("eps_excluded", {}):
            del v["eps_excluded"]["2022"]
            v["eps_normalized"]["2022"] = e
            v["eps_normalized"] = dict(sorted(v["eps_normalized"].items()))
    for p in f["prints"]:
        a = p.get("fy_actual", {})
        if a.get("fy") == 2022:
            a.pop("excluded_note")
            a["eps"] = e


# 1. no guided margin step (the GAAP pre-tax margin changes of the presentations unused)
f = copy.deepcopy(facts0)
f["guides"] = [g for g in f["guides"] if g["kind"] != "margin_step"]
V["no guided margin step"] = (f, engine0, B)
# 2. the step measured from the excluded year's margin (FY2022's 1.91%), not the year whose EPS stands
V["margin step from FY2022's margin"] = (facts0, engine0, variant_module([("            prev_margin = margins[last_fy]\n",
                                                                            "            prev_margin = margins[base_y]\n")]))
# 3. the Q3 2024 '~(5 pts)' (the pension settlement in) unused: the 'Flat' stands
f = copy.deepcopy(facts0)
f["guides"] = [g for g in f["guides"] if not (g["kind"] == "margin_step" and g["step_bp"] == -500)]
V["FY2024's ~(5 pts) unused (Flat stands)"] = (f, engine0, B)
# 4. FY2022 kept at GAAP $1.95
f = copy.deepcopy(facts0)
keep_2022(f, 1.95)
V["FY2022 kept at GAAP $1.95"] = (f, engine0, B)
# 5. FY2022 at $6.79, without the pension settlement's $4.84 a share (no filing prints that figure)
f = copy.deepcopy(facts0)
keep_2022(f, 6.79)
V["FY2022 at $6.79 without the settlement"] = (f, engine0, B)
# 6. no revenue guide read (the FY2023 and FY2026 ranges and the Q2 2025 range unused: BASE the latest quarter)
f = copy.deepcopy(facts0)
f["guides"] = [g for g in f["guides"] if g["kind"] not in ("rev_growth", "q_rev_level")]
V["no revenue range read"] = (f, engine0, B)
# 7. Software n/r from Q4 2021 (not read on the new segment)
f = copy.deepcopy(facts0)
for p in f["prints"]:
    if (p["fy"], p["q"]) >= (2021, 4):
        p["raw"].update(sw_m=None, sw_prior_m=None)
        p["sw_pct"] = None
mod = variant_module([('    assert (r["sw_m"] is None) == (p["fy"] >= 2016 and fq < SW_RETURNS), (p["quarter"], "Software n/r 2016 to Q3 2021")\n',
                       "\n")])
V["Software n/r from Q4 2021 too"] = (f, engine0, mod)
# 8. the Kyndryl factor kept as Yahoo books it (a split: the days before 2021-11-04 scaled down)
V["the Kyndryl distribution read as a split"] = (facts0, engine0, variant_module([(
    '        px = {d: (tuple(v * yahoo[x["effective"]] for v in hlc) if d < x["effective"] else hlc) for d, hlc in px.items()}\n',
    '        pass\n')]))
# 9. a five-year P/E window
V["a five-year P/E window"] = (facts0, engine0, variant_module([(
    '    window = [d for d in days if d > minus_years(as_of, 10) and d >= h["pe_window_start"]]\n',
    '    window = [d for d in days if d > minus_years(as_of, 5) and d >= h["pe_window_start"]]\n')]))
# 10./11. every data signal at its BEAR or XBULL value (the n/r ones too)
for lab, vals in (("BEAR", ("-3.0", "-9.0", "-13.0", "-260.0", "-950.0")), ("XBULL", ("17.0", "9.0", "10.0", "310.0", "290.0"))):
    e = engine0
    i0, i1 = e.index("SIGNALS = ["), e.index("THEME_SIGNAL_NAME, \"/4\"")
    blk = e[i0:i1]
    for key, val in zip(('_f(LATEST["gs_pct"])', '_f(LATEST["sw_pct"])', '_f(LATEST["sales_pct"])', '_f(LATEST["gm_bp"])',
                         'round((FY_MARGIN_BASE - PREV_FY_MARGIN) * 100, 1) if MARGIN_GUIDED else _f(LATEST["ptm_bp"])'), vals):
        assert key in blk, key
        blk = blk.replace(key, val)
    V[f"every data signal at its {lab} value"] = (facts0, e[:i0] + blk + e[i1:], B)
for name, (f, e, m) in V.items():
    r = classify_all(f, e, "v", m)
    c, t, mv, span = diff(base, r)
    print(f"{name}: {c} classes, {t} tiers {mv} {span or ''}", flush=True)
