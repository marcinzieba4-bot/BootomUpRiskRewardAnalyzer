#!/usr/bin/env python3
"""How far each PEG 2018-2021 judgement call moves the classes: rebuild the 209 dates with one encoding changed (in memory, into a
scratch folder) and classify offline with retro_tool's own classifier. No outcome is read.

    python3 retro/generators/peg/sens_peg_1821.py <scratch-out>
"""
import contextlib, copy, io, json, os, runpy, shutil, sys, types
REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
OUT = sys.argv[1]
sys.path.insert(0, os.path.join(REPO, "retro"))
import build_peg as B  # noqa: E402
import retro_tool as T  # noqa: E402
from build_acn import load_series, weekly_dates  # noqa: E402
facts0 = json.load(open(B.FACTS, encoding="utf-8"))
engine0 = open(B.ENGINE, encoding="utf-8").read()
raw, spx = load_series("PEG"), load_series("^GSPC")
dates = weekly_dates("2018-01-01", "2021-12-31", sorted(raw), facts0["prints"])
assert len(dates) == 209
tax = T.load_taxonomy()


def variant_module(old, new):
    """A copy of build_peg with one line of its source replaced (the module on disk is untouched)."""
    src = open(B.__file__, encoding="utf-8").read()
    assert src.count(old) == 1, old
    m = types.ModuleType("build_peg_variant")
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
json.dump(base, open(os.path.join(OUT, "main_peg_1821.json"), "w"), indent=0)
V = {}
# the company's operating EPS for 2009-2020 on its later basis (without the NDT fund's and MTM results), each from the latest Q4 release
# that prints it (2009-2016 as the 2014-2017 batch typed them; the Q4 2017-Q4 2020 releases' headlines: 2017 $2.93, 2018 $3.12, 2019
# $3.28, 2020 $3.43): a sensitivity only, typed here from those releases
OPS = {"2009": 3.09, "2010": 3.12, "2011": 2.74, "2012": 2.44, "2013": 2.58, "2014": 2.76, "2015": 2.91, "2016": 2.90,
       "2017": 2.93, "2018": 3.12, "2019": 3.28, "2020": 3.43}
OPS_FY = {2017: 2.93, 2018: 3.12, 2019: 3.28, 2020: 3.43}      # the Q4 release's own figure for its year
# 1. operating EPS throughout: the 2009-2016 history at the company's operating EPS and every operating guide a field
f = copy.deepcopy(facts0)
for v in f["history_vintages"]:
    for y, e in OPS.items():
        if y in v["eps_normalized"]:
            v["eps_normalized"][y] = e
for p in f["prints"]:
    if p.get("fy_actual", {}).get("fy") in OPS_FY:
        p["fy_actual"]["eps_normalized"] = OPS_FY[p["fy_actual"]["fy"]]
for g in f["eps_guides"]:
    g.pop("basis_recurring", None)
V["operating EPS throughout (2009-2020 history and every guide)"] = (f, engine0, B)
# 2. the operating guides used as fields on their basis (the recurring-basis rule not applied), the history GAAP
f = copy.deepcopy(facts0)
for g in f["eps_guides"]:
    g.pop("basis_recurring", None)
V["the operating guides used as fields"] = (f, engine0, B)
# 3. GAAP from continuing operations throughout (2003-2008 too: the seam removed)
f = copy.deepcopy(facts0)
for v in f["history_vintages"]:
    v["eps_normalized"] = {y: v["eps_gaap"][y] for y in v["eps_normalized"]}
    v["eps_published"] = {y: v["eps_gaap_published"][y] for y in v["eps_normalized"]}
for p in f["prints"]:
    if "fy_actual" in p:
        p["fy_actual"]["eps_normalized"] = p["fy_actual"]["eps_gaap"]
V["GAAP EPS from continuing operations throughout (no 2003-2008 seam)"] = (f, engine0, B)
# 4. 2008 at GAAP (the lease transaction reserves read as recurring), as each vintage reports it
f = copy.deepcopy(facts0)
for v in f["history_vintages"]:
    if "2008" in v["eps_normalized"]:
        v["eps_normalized"]["2008"] = v["eps_gaap"]["2008"]
        v["eps_published"]["2008"] = v["eps_gaap_published"]["2008"]
V["2008 at GAAP (the lease reserves as recurring)"] = (f, engine0, B)
# 5. 2017 without its listed one-offs: the FY2017-FY2019 10-Ks' after-tax $745M Tax Act benefit, $577M Hudson and Mercer expenses and $45M
# lease charges, a net $123M benefit, over 507M diluted shares: -$0.24, a derived $2.86 (no filing prints the figure)
def derived(f, y, d):
    for v in f["history_vintages"]:
        if y in v["eps_normalized"]:
            v["eps_normalized"][y] = round(v["eps_normalized"][y] + d, 2)
    for p in f["prints"]:
        if p.get("fy_actual", {}).get("fy") == int(y):
            p["fy_actual"]["eps_normalized"] = round(p["fy_actual"]["eps_normalized"] + d, 2)
f = copy.deepcopy(facts0)
derived(f, "2017", -123 / 507)
V["2017 without its listed Tax Act benefit, Hudson/Mercer and lease charges (derived $2.86)"] = (f, engine0, B)
# 5b. 2019 without its listed charges: the FY2019 10-K's after-tax $286M Keystone and Conemaugh loss and $32M lease charges and the Q4
# release's $16M goodwill impairment (pre-tax, untaxed), over 507M shares: +$0.66, a derived $3.99
f = copy.deepcopy(facts0)
derived(f, "2019", 334 / 507)
V["2019 without its listed Keystone/Conemaugh, lease and goodwill charges (derived $3.99)"] = (f, engine0, B)
# 6. the prints' EPS signal on operating EPS
f = copy.deepcopy(facts0)
for p in f["prints"]:
    if p["eps_basis"] == "reported":
        r = p["raw"]
        p.update(eps_basis="operating", eps_q=r["eps_op_q"], eps_q_prior=r["eps_op_q_prior"], eps_pct=B.g1(r["eps_op_q_prior"], r["eps_op_q"]))
V["the prints' EPS signal on operating EPS"] = (f, engine0, B)
# 8./9. every data signal at its BEAR or XBULL value
for lab, vals in (("BEAR", ("-78.0", "-60.0", "-10.0", "-1740.0", "-105.0")), ("XBULL", ("22.0", "41.0", "35.0", "320.0", "92.0"))):
    e = engine0
    i0, i1 = e.index("SIGNALS = ["), e.index("THEME_SIGNAL_NAME, \"/4\"")
    blk = e[i0:i1]
    for key, val in zip(('_f(LATEST["power_pct"])', '_f(LATEST["pseg_pct"])', '_f(LATEST["sales_pct"])', '_f(LATEST["opm_bp"])',
                         '_f(LATEST["eps_pct"])'), vals):
        assert key in blk
        blk = blk.replace(key, val)
    V[f"every data signal at its {lab} value"] = (facts0, e[:i0] + blk + e[i1:], B)
# 10. a five-year P/E window
mod = variant_module('    window = [d for d in days if d > minus_years(as_of, 10) and d >= h["pe_window_start"]]\n',
                     '    window = [d for d in days if d > minus_years(as_of, 5) and d >= h["pe_window_start"]]\n')
V["a five-year P/E window"] = (facts0, engine0, mod)
for name, (f, e, m) in V.items():
    r = classify_all(f, e, "v", m)
    c, t, mv, span = diff(base, r)
    print(f"{name}: {c} classes, {t} tiers {mv} {span or ''}", flush=True)
