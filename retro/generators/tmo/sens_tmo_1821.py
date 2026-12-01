#!/usr/bin/env python3
"""How far each TMO 2018-2021 judgement call moves the classes: rebuild the 209 dates with one encoding changed (in memory, into a
scratch folder) and classify offline with retro_tool's own classifier. No outcome is read.

    python3 retro/generators/tmo/sens_tmo_1821.py <scratch-out>

The variants change only encodings of facts the sheet carries (retro/README.md, "TMO 2018-2021").
"""
import contextlib, copy, io, json, os, runpy, shutil, sys, types
REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
OUT = sys.argv[1]
sys.path.insert(0, os.path.join(REPO, "retro"))
import build_tmo as B  # noqa: E402
import retro_tool as T  # noqa: E402
from build_acn import load_series, weekly_dates  # noqa: E402
facts0 = json.load(open(B.FACTS, encoding="utf-8"))
engine0 = open(B.ENGINE, encoding="utf-8").read()
raw, spx = load_series("TMO"), load_series("^GSPC")
dates = weekly_dates("2018-01-01", "2021-12-31", sorted(raw), facts0["prints"])
assert len(dates) == 209
tax = T.load_taxonomy()


def variant_module(*pairs, every=()):
    """A copy of build_tmo with lines of its source replaced (the module on disk is untouched); `every` replaces each occurrence."""
    src = open(B.__file__, encoding="utf-8").read()
    for old, new in pairs:
        assert src.count(old) == 1, old
        src = src.replace(old, new)
    for old, new in every:
        assert old in src, old
        src = src.replace(old, new)
    m = types.ModuleType("build_tmo_variant")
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
json.dump(base, open(os.path.join(OUT, "main_tmo_1821.json"), "w"), indent=0)
V = {}
# 1. the adjusted EPS guides' midpoints as current-FY EPS (the non-GAAP guide, which also removes recurring amortization)
mod1 = variant_module(('    eps_now = eps_hist[last_fy]            #', '    eps_now = round(sum(ga["eps_adj"]) / 2, 3) if ga else eps_hist[last_fy]  #'))
V["the adjusted EPS guides' midpoints as current-FY EPS"] = (facts0, engine0, mod1)
# 2. the next-quarter organic guides of 2020 unread (the fiscal-year guide, else the latest quarter's organic growth)
f = copy.deepcopy(facts0)
for g in f["guides"]:
    g.pop("q_rev_guide", None)
V["the 2020 next-quarter organic guides unread"] = (f, engine0, B)
# 3. only the estimates for a quarter just ended unread (8-Ks of 2020-04-06, 2020-07-06, 2021-01-11)
f = copy.deepcopy(facts0)
for g in f["guides"]:
    if "q_rev_guide" in g:
        g["q_rev_guide"] = [q for q in g["q_rev_guide"] if "just ended" not in q["basis"]]
        if not g["q_rev_guide"]:
            g.pop("q_rev_guide")
V["the estimates for a quarter just ended unread"] = (f, engine0, B)
# 4. the fiscal-year 2020 organic growth figures ahead of the quarter guides (where one is given)
mod4 = variant_module(('    if gnq:                                            # (TMO 2018-2021)',
                       '    if gnq and not (gr and "rev_guide_usd_b" not in gr):   # (TMO 2018-2021)'))
V["the FY2020 organic growth figures ahead of the quarter guides"] = (facts0, engine0, mod4)
# 5. FY2020 excluded as distorted by the COVID-19 response revenue (the latest year, then a gap: its days out of the window, FY19's
# EPS standing for FY2021; the NKE FY2018 encoding)
mod5 = variant_module(('    latest = prints[-1]\n',
                       '    if "2020" in h["eps_normalized"]:\n'
                       '        h = {**h, "eps_normalized": {k: v for k, v in h["eps_normalized"].items() if k != "2020"},\n'
                       '             "eps_excluded": {**h.get("eps_excluded", {}), "2020": "COVID"}}\n'
                       '    latest = prints[-1]\n'),
                      ('    window = [d for d in days if d > minus_years(as_of, 10) and (not h["pe_window_start"] or d >= h["pe_window_start"])]\n',
                       '    window = [d for d in days if d > minus_years(as_of, 10) and (not h["pe_window_start"] or d >= h["pe_window_start"])]\n'
                       '    window = [d for d in window if fy(d) in eps]\n'))
V["FY2020 excluded as distorted (COVID-19 response revenue)"] = (facts0, engine0, mod5)
# 5b. the weeks with no filed guide at 0% instead of the latest quarter's organic growth (2018-2021: the call-only opening guides)
mod5b = variant_module(('        fwd = [latest["organic_pct"]] * 2\n', '        fwd = [0, 0]\n'))
V["no filed guide read as 0% (not the latest quarter's organic growth)"] = (facts0, engine0, mod5b)
# 6. no net buyback term
e3 = engine0.replace("BUYBACK           = _cagr(SHARES_HIST[_SY[-1]], SHARES_HIST[_SY[0]], _SY[-1] - _SY[0]) if len(_SY) > 1 else 0.0",
                     "BUYBACK           = 0.0")
assert e3 != engine0
V["no net buyback term"] = (facts0, e3, B)
# 7. a five-year P/E window
mod7 = variant_module(('    window = [d for d in days if d > minus_years(as_of, 10) and (not h["pe_window_start"] or d >= h["pe_window_start"])]\n',
                       '    window = [d for d in days if d > minus_years(as_of, 5) and (not h["pe_window_start"] or d >= h["pe_window_start"])]\n'))
V["a five-year P/E window"] = (facts0, engine0, mod7)
# 8./9. every data signal at its BEAR or XBULL value
for lab, vals in (("BEAR", ("-14.0", "-73.0", "-22.0", "-1630.0", "-940.0")), ("XBULL", ("7.0", "185.0", "44.0", "490.0", "1040.0"))):
    e = engine0
    i0, i1 = e.index("SIGNALS = ["), e.index("(THEME_SIGNAL_NAME, \"/4\"")
    blk = e[i0:i1]
    for key, val in zip(('_f(LATEST["organic_pct"])', '_f(LATEST["eps_pct"])', '_f(LATEST["sales_pct"])',
                         'round((FY_MARGIN_BASE - PREV_FY_MARGIN) * 100, 1) if MARGIN_GUIDED else _f(LATEST["opm_bp"])',
                         '_f(LATEST["ptm_bp"])'), vals):
        assert key in blk, key
        blk = blk.replace(key, val)
    V[f"every data signal at its {lab} value"] = (facts0, e[:i0] + blk + e[i1:], B)
for name, (f, e, m) in V.items():
    r = classify_all(f, e, "v", m)
    c, t, mv, span = diff(base, r)
    print(f"{name}: {c} classes, {t} tiers {mv} {span or ''}", flush=True)
