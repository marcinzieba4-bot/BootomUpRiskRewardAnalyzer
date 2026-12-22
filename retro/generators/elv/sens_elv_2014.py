#!/usr/bin/env python3
"""How far each ELV 2014-2017 judgement call moves the classes: rebuild the 209 dates with one encoding changed (in memory, into a
scratch folder) and classify offline with retro_tool's own classifier. No outcome is read.

    python3 retro/generators/elv/sens_elv_2014.py <scratch-out>
"""
import contextlib, copy, io, json, multiprocessing, os, runpy, shutil, sys, types
REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
OUT = sys.argv[1]
sys.path.insert(0, os.path.join(REPO, "retro"))
import build_elv as B  # noqa: E402
import retro_tool as T  # noqa: E402
from build_acn import load_series, weekly_dates  # noqa: E402
facts0 = json.load(open(B.FACTS, encoding="utf-8"))
for _k in ("history_vintages", "prints", "guides", "dividends", "company_names", "deals"):
    facts0[_k] = [x for x in facts0[_k] if x["published"] < "2018-01-01"]
engine0 = open(B.ENGINE, encoding="utf-8").read()
raw, spx = load_series("ELV"), load_series("^GSPC")
dates = weekly_dates("2014-01-01", "2017-12-31", sorted(raw), facts0["prints"])
assert len(dates) == 209
tax = T.load_taxonomy()


def variant_module(*pairs):
    """A copy of build_elv with lines of its source replaced (the module on disk is untouched)."""
    src = open(B.__file__, encoding="utf-8").read()
    for old, new in pairs:
        assert src.count(old) == 1, old
        src = src.replace(old, new)
    m = types.ModuleType("build_elv_variant")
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
json.dump(base, open(os.path.join(OUT, "main_elv_2014.json"), "w"), indent=0)
V = {}


def edit(fn):
    f = copy.deepcopy(facts0)
    fn(f)
    return f


def last09(x):
    """FY2009's EPS set to x wherever FY2009 enters: the Q4 2009 print and every vintage that holds it."""
    def fn(f):
        for v in f["history_vintages"]:
            if "2009" in v["eps_normalized"]:
                v["eps_normalized"]["2009"] = x
        for p in f["prints"]:
            if p["quarter"] == "Q4 2009":
                p["fy_actual"]["eps_normalized"] = x
    return fn


# 1./2. FY2009 without the NextRx gain (derived: $9.88 less the listed $4.91) or at the company's adjusted $6.09
V["FY2009 less the NextRx gain ($4.97, derived)"] = (edit(last09(4.97)), engine0, B)
V["FY2009 at the adjusted $6.09"] = (edit(last09(6.09)), engine0, B)


# 3. FY2009 excluded as distorted (the gain is 49.75% of net income, the rule's line 50%): only the year itself leaves
def ex09(f):
    for v in f["history_vintages"]:
        if v["eps_normalized"].pop("2009", None):
            v["eps_excluded"] = {**v["eps_excluded"], "2009": "tested"}
    for p in f["prints"]:
        if p["quarter"] == "Q4 2009":
            p["fy_actual"]["eps_normalized"] = None


mod = variant_module(
    ('            assert a["eps_normalized"] is not None and a["eps_normalized"] > 0, (p["quarter"], "an excluded year needs an encoding first")\n', ""),
    ('eps_normalized={**h["eps_normalized"], y: a["eps_normalized"]},',
     'eps_normalized={**h["eps_normalized"], **({y: a["eps_normalized"]} if a["eps_normalized"] else {})}, '
     'eps_excluded={**h["eps_excluded"], **({} if a["eps_normalized"] else {y: "tested"})},'),
    ('or d >= h["pe_window_start"])]\n', 'or d >= h["pe_window_start"]) and fy(d) in eps]\n'))
V["FY2009 excluded as distorted"] = (edit(ex09), engine0, mod)


# 4. the one-sided bounds read as points
def points(f):
    for g in f["guides"]:
        if g.get("eps_bound"):
            x = float(g["eps_bound"].split("$")[1].split()[0])
            g.update(eps_guide=[x, x], eps_guide_note="tested")
V["the EPS bounds read as points"] = (edit(points), engine0, B)


def points09(f):
    points(f)
    last09(4.97)(f)
V["the bounds as points and FY2009 less the gain"] = (edit(points09), engine0, B)


# 5. the company's adjusted basis from FY2008 (from 2015 it also leaves out the amortization of intangibles)
ADJ = {"2008": 5.48, "2009": 6.09, "2010": 6.74, "2011": 7.00, "2012": 7.56, "2013": 8.52, "2014": 8.85, "2015": 10.16, "2016": 11.00}
GADJ = {"8-K of 2014-01-13": [8.52, 8.52], "Q3 2014 release": [8.75, 8.85], "8-K of 2015-01-13": [8.85, 8.85], "Q3 2015 release": [10.10, 10.20],
        "8-K of 2016-01-12": [10.16, 10.16], "Q3 2016 release": [10.80, 10.80], "8-K of 2017-01-10": [11.00, 11.00], "Q3 2017 release": [11.90, 12.00]}


def adjall(f):
    for v in f["history_vintages"]:
        v["eps_normalized"] = {y: ADJ.get(y, e) for y, e in v["eps_normalized"].items()}
    for p in f["prints"]:
        if "fy_actual" in p:
            p["fy_actual"]["eps_normalized"] = ADJ.get(str(p["fy_actual"]["fy"]), p["fy_actual"]["eps_normalized"])
    for g in f["guides"]:
        if g.get("eps_guide") and g["published"] >= "2014-01-01":
            g["eps_guide"] = GADJ[g["doc"]]
V["the adjusted basis throughout (from FY2008)"] = (edit(adjall), engine0, B)


# 6. net income per share, the discontinued 1-800 CONTACTS business in it, instead of continuing operations
def total(f):
    for v in f["history_vintages"]:
        v["eps_normalized"] = {y: {"2012": 8.18, "2013": 8.20, "2014": 8.99}.get(y, e) for y, e in v["eps_normalized"].items()}
V["net income per share instead of continuing operations"] = (edit(total), engine0, B)


# 6b. continuing operations from the Q4 releases on (the release's income over its shares: a figure no filing had printed yet)
def early(f):
    for p in f["prints"]:
        if p["quarter"] in ("Q4 2013", "Q4 2014"):
            p["fy_actual"]["eps_normalized"] = {"Q4 2013": 8.67, "Q4 2014": 8.96}[p["quarter"]]
V["continuing operations already at the Q4 releases"] = (edit(early), engine0, B)


# 6c. the FY2014 revenue bound ('greater than $73.5 billion') read as a point
def revb(f):
    for g in f["guides"]:
        if g["doc"] in ("Q1 2014 release", "Q2 2014 release"):
            g.update(rev_guide_usd_b=[73.5, 73.5], rev_label="operating revenue")
V["the FY2014 revenue bound read as a point"] = (edit(revb), engine0, B)
# 7. no net share issuance in BASE (no rule says so)
e = engine0
old = "BUYBACK           = _cagr(SHARES_HIST[_SY[-1]], SHARES_HIST[_SY[0]], _SY[-1] - _SY[0]) if len(_SY) > 1 else 0.0"
assert e.count(old) == 1
V["no net share issuance in BASE"] = (facts0, e.replace(old, "BUYBACK           = 0.0"), B)
# 8. BASE on the latest quarter's operating revenue growth instead of the dollar guides
V["BASE on the quarter's growth instead of the guides"] = (edit(lambda f: [g.pop("rev_guide_usd_b", None) for g in f["guides"]]), engine0, B)
# 9. a five-year P/E window
mod5 = variant_module(('minus_years(as_of, 10) and', 'minus_years(as_of, 5) and'))
V["a five-year P/E window"] = (facts0, engine0, mod5)
# 10./11. every data signal at its BEAR or XBULL value
for lab, k in (("BEAR", 0), ("XBULL", 3)):
    e = engine0
    i0, i1 = e.index("SIGNALS = ["), e.index('THEME_SIGNAL_NAME, "/4"')
    blk = e[i0:i1]
    for key, t in (("prem_pct", "prem"), ("ber_bp", "ber"), ("fee_pct", "fee"), ("sgar_bp", "sgar"), ("op_margin_bp", "opm")):
        assert blk.count(f'float(LATEST["{key}"])') == 1, key
        blk = blk.replace(f'float(LATEST["{key}"])', str(float(B.ENGINE_THRESHOLDS[t][k])))
    V[f"every data signal at its {lab} value"] = (facts0, e[:i0] + blk + e[i1:], B)


def one(name):
    f, e, m = V[name]
    return name, diff(base, classify_all(f, e, "v%d" % list(V).index(name), m))


with multiprocessing.get_context("fork").Pool() as pool:        # each variant in its own folder of the scratch output
    for name, (c, t, mv, span) in pool.imap(one, list(V)):
        print(f"{name}: {c} classes, {t} tiers {mv} {span or ''}", flush=True)
