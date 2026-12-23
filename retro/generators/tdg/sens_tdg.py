#!/usr/bin/env python3
"""How far each TDG 2008-2009 judgement call moves the classes: rebuild the 105 dates with one encoding changed (in memory, into a
scratch folder) and classify offline with retro_tool's own classifier. No outcome is read.

    python3 retro/generators/hon/sens_tdg.py <scratch-out>
"""
import contextlib, copy, io, json, os, runpy, shutil, sys, types
REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
OUT = sys.argv[1]
sys.path.insert(0, os.path.join(REPO, "retro"))
import build_tdg as B  # noqa: E402
import retro_tool as T  # noqa: E402
from build_acn import load_series, weekly_dates  # noqa: E402
facts0 = json.load(open(B.FACTS, encoding="utf-8"))
engine0 = open(B.ENGINE, encoding="utf-8").read()
raw, spx = load_series("TDG"), load_series("^GSPC")
dates = weekly_dates("2008-01-01", "2009-12-31", sorted(raw), facts0["prints"])
assert len(dates) == 105
tax = T.load_taxonomy()


def variant_module(old, new):
    """A copy of build_tdg with one line of its source replaced (the module on disk is untouched)."""
    src = open(B.__file__, encoding="utf-8").read()
    assert src.count(old) == 1, old
    m = types.ModuleType("build_tdg_variant")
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
json.dump(base, open(os.path.join(OUT, "main_tdg.json"), "w"), indent=0)
V = {}
vs = lambda f: f["history_vintages"]
FY06 = dict(rev=0.435164, sh=47.181)
# 1.-3. FY2006 kept: at GAAP $0.53, at $1.15 (GAAP plus the release's $0.62 a share of refinancing costs, a derived figure), the window from the listing
def with_2006(eps):
    f = copy.deepcopy(facts0)
    for v in vs(f):
        v["eps_normalized"], v["pe_window_start"] = {"2006": eps, **v["eps_normalized"]}, "2006-03-15"
        v["revenue_usd_b"], v["diluted_shares_m"] = {"2006": FY06["rev"], **v["revenue_usd_b"]}, {"2006": FY06["sh"], **v["diluted_shares_m"]}
        v["fiscal_year_ends"] = {"2006": "2006-09-30", **v["fiscal_year_ends"]}
    return f
V["FY2006 at GAAP $0.53, history from FY2006 and window from the listing"] = (with_2006(0.53), engine0, B)
V["FY2006 at $1.15, without the refinancing costs (derived)"] = (with_2006(1.15), engine0, B)
f = with_2006(0.53)                                        # FY2004-FY2005 too, before the listing, FY2006 at GAAP
for v in vs(f):
    v["eps_normalized"] = {"2004": 0.29, "2005": 0.75, **v["eps_normalized"]}
    v["revenue_usd_b"] = {"2004": 0.300703, "2005": 0.374253, **v["revenue_usd_b"]}
    v["diluted_shares_m"] = {"2004": 46.3, "2005": 46.544, **v["diluted_shares_m"]}
V["every year since the 2003 formation at GAAP (FY2004 $0.29, FY2005 $0.75, FY2006 $0.53)"] = (f, engine0, B)
# 4. the company's adjusted EPS for every year and guide, FY2006 ($1.31) in, the window from the listing
f = with_2006(1.31)
ADJ = {2007: 2.10, 2008: 2.79, 2009: 3.42}
for v in vs(f):
    v["eps_normalized"] = {y: (ADJ[int(y)] if int(y) in ADJ else e) for y, e in v["eps_normalized"].items()}
for p in f["prints"]:
    if p.get("fy_actual"):
        p["fy_actual"]["eps_normalized"] = ADJ[p["fy"]]
for g in f["guides"]:
    g["eps_guide"] = g["adj_eps_guide"]
V["the company's adjusted EPS throughout, FY2006 at $1.31, window from the listing"] = (f, engine0, B)
f = copy.deepcopy(f)
for v in vs(f):
    for k in ("eps_normalized", "revenue_usd_b", "diluted_shares_m"):
        v[k] = {y: x for y, x in v[k].items() if y != "2006"}
    v["pe_window_start"] = "2006-10-01"
V["the company's adjusted EPS throughout, history and window from FY2007"] = (f, engine0, B)
# 5. the FY2010 guide alone at the adjusted midpoint
f = copy.deepcopy(facts0)
f["guides"][-1]["eps_guide"] = f["guides"][-1]["adj_eps_guide"]
V["the FY2010 guide alone at the company's adjusted range"] = (f, engine0, B)
f = copy.deepcopy(facts0)
for g in f["guides"]:
    g["eps_guide"] = None
V["no EPS guide used: the last full year's EPS"] = (f, engine0, B)
f = copy.deepcopy(facts0)
for g in f["guides"]:
    g["rev_guide_usd_b"] = None
V["BASE on the latest quarter's net sales growth, not the fiscal-year guide"] = (f, engine0, B)
f = copy.deepcopy(facts0)
for g in f["guides"]:
    g["rev_guide_usd_b"] = None
V["BASE on the latest quarter's organic growth"] = (f, engine0, variant_module('fwd = [latest["sales_pct"]] * 2', 'fwd = [latest["organic_pct"]] * 2'))
# the EBITDA As Defined margin the two guides imply, as a guided step
MG = {}
for g in facts0["guides"]:
    m = [float(x) for x in g["display"].split("EBITDA As Defined $")[1].split("M")[0].split("-")]
    MG[g["published"]] = round(sum(m) / sum(g["rev_guide_usd_b"]) / 10, 3)
src = open(B.__file__, encoding="utf-8").read()
src = src.replace('fy_margin_base = h["prev_fy_op_margin"]', f'fy_margin_base = {MG!r}[gr["published"]]').replace("MARGIN_GUIDED   = False", "MARGIN_GUIDED   = True")
m1 = types.ModuleType("build_tdg_margin"); m1.__file__ = B.__file__
exec(compile(src, B.__file__, "exec"), m1.__dict__)
V["a margin step derived from the two dollar guides"] = (facts0, engine0, m1)
e = engine0.replace("BUYBACK           = _cagr(SHARES_HIST[_SY[-1]], SHARES_HIST[_SY[0]], _SY[-1] - _SY[0]) if len(_SY) > 1 else 0.0", "BUYBACK           = 0.0")
assert e != engine0
V["no net share change in BASE"] = (facts0, e, B)
V["the $7.65 special dividend added back to closes from its ex-date"] = (facts0, engine0, variant_module(
    "    px = raw  ", '    px = {d: (tuple(v + 7.65 for v in x) if d >= "2009-10-14" else x) for d, x in raw.items()}  '))
for shift in (-0.03, 0.03):
    e = engine0.replace('"BASE":  FWD_MID + MARGIN_CONTRIB + BUYBACK,', f'"BASE":  FWD_MID + MARGIN_CONTRIB + BUYBACK + ({shift}),')
    assert e != engine0
    V[f"BASE growth {shift * 100:+.0f} points"] = (facts0, e, B)
for lab, vals in (("BEAR", ("-15.0", "-720.0", "-16.0", "-760.0", "2240.0")), ("XBULL", ("14.0", "380.0", "36.0", "490.0", "-380.0"))):
    e = engine0
    i0, i1 = e.index("SIGNALS = ["), e.index('(THEME_SIGNAL_NAME, "/4"')
    blk = e[i0:i1]
    for key, val in zip(('_f(LATEST["organic_pct"])', '_f(LATEST["ebitda_bp"])', '_f(LATEST["sales_pct"])', '_f(LATEST["gm_bp"])', '_f(LATEST["int_bp"])'), vals):
        assert key in blk
        blk = blk.replace(key, val)
    V[f"every data signal at its {lab} value"] = (facts0, e[:i0] + blk + e[i1:], B)
for name, (f, e, m) in V.items():
    r = classify_all(f, e, "v", m)
    c, t, mv, span = diff(base, r)
    print(f"{name}: {c} classes, {t} tiers {mv} {span or ''}", flush=True)
