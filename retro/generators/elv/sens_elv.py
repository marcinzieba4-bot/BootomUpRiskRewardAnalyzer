#!/usr/bin/env python3
"""How far each ELV 2008-2009 judgement call moves the classes: rebuild the 105 dates with one encoding changed (in memory, into a
scratch folder) and classify offline with retro_tool's own classifier. No outcome is read.

    python3 retro/generators/elv/sens_elv.py <scratch-out>
"""
import contextlib, copy, io, json, multiprocessing, os, runpy, shutil, sys, types
REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
OUT = sys.argv[1]
sys.path.insert(0, os.path.join(REPO, "retro"))
import build_elv as B  # noqa: E402
import retro_tool as T  # noqa: E402
from build_acn import load_series, weekly_dates  # noqa: E402
facts0 = json.load(open(B.FACTS, encoding="utf-8"))
for _k in ("history_vintages", "prints", "guides", "dividends"):     # the 2008-2009 facts only (the sheet now holds later ranges)
    facts0[_k] = [x for x in facts0[_k] if x["published"] < "2010-01-01"]
engine0 = open(B.ENGINE, encoding="utf-8").read()
raw, spx = load_series("ELV"), load_series("^GSPC")
dates = weekly_dates("2008-01-01", "2009-12-31", sorted(raw), facts0["prints"])
assert len(dates) == 105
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
json.dump(base, open(os.path.join(OUT, "main_elv.json"), "w"), indent=0)
V = {}


def edit(fn):
    f = copy.deepcopy(facts0)
    fn(f)
    return f


# 1. FY1999 kept at its reported $0.49 (pre-split), the diluted shares those of 2001 and 2000
def keep99(f):
    for v in f["history_vintages"]:
        for k, x in (("eps_normalized", 0.49), ("revenue_usd_b", 6.0806), ("diluted_shares_m", 103.821838)):
            v[k] = {"1999": x, **v[k]}
        v["eps_published"] = {"1999": "2004-02-27", **v["eps_published"]}
        v["shares_published"] = {"1999": "2003-03-10", **v["shares_published"]}
        v["eps_excluded"] = {}
V["FY1999 kept at $0.49 ($0.245 after the split)"] = (edit(keep99), engine0, B)


# 2. only the listed years: the history from FY2002, the window from 2002-01-02
def from02(f):
    for v in f["history_vintages"]:
        for k in ("eps_normalized", "revenue_usd_b", "diluted_shares_m"):
            v[k] = {y: x for y, x in v[k].items() if y >= "2002"}
        v["pe_window_start"] = "2002-01-02"
V["the history from FY2002 (no year on the demutualization's shares)"] = (edit(from02), engine0, B)
# 3. no net share issuance in BASE (a flat share history; no rule says so: it shows what BASE rests on)
e = engine0
old = "BUYBACK           = _cagr(SHARES_HIST[_SY[-1]], SHARES_HIST[_SY[0]], _SY[-1] - _SY[0]) if len(_SY) > 1 else 0.0"
assert e.count(old) == 1
V["no net share issuance in BASE"] = (facts0, e.replace(old, "BUYBACK           = 0.0"), B)


# 4. FY2008 at the company's adjusted $5.48 (first published 2009-02-24) in the FY2008 vintage's place, from the 10-K on
def adj08(f):
    for v in f["history_vintages"]:
        if v["fy_label"] == "FY08":
            v["eps_normalized"]["2008"] = 5.48
V["FY2008 at the adjusted $5.48 (from the FY2008 10-K)"] = (edit(adj08), engine0, B)


# 5. ... and every 2008-2009 guide without the items it lists (net realized gains and losses, impairments, tax benefits)
ITEMS = {"8-K of 2008-03-10": -0.06, "Q1 2008 release": 0.06, "Q2 2008 release": 0.06, "Q3 2008 release": 0.05, "Q1 2009 release": 0.46,
         "Q2 2009 release": 0.54, "Q3 2009 release": 0.80, "8-K of 2009-12-01": 0.80}
def adjall(f):
    adj08(f)
    for p in f["prints"]:
        if p["quarter"] == "Q4 2008":
            p["fy_actual"]["eps_normalized"] = 5.48
    for g in f["guides"]:
        g["eps_guide"] = [round(x + ITEMS.get(g["doc"], 0.0), 4) for x in g["eps_guide"]]
V["the adjusted basis throughout (FY2008 $5.48, the guides without their listed items)"] = (edit(adjall), engine0, B)


# 6. the 8-K of 2009-12-01's range with the NextRx gain
def nextrx(f):
    for g in f["guides"]:
        if g["doc"] == "8-K of 2009-12-01":
            g["eps_guide"] = [9.40, 9.46]
V["the December 2009 guide with the NextRx gain ($9.40-9.46)"] = (edit(nextrx), engine0, B)


# 7. total revenues (with investment income and realized gains and losses) as the history; the guide's growth still on operating revenue
TOT = {"FY06": {2000: 8.7739, 2001: 10.4557, 2002: 13.2550, 2003: 16.7242, 2004: 20.7079, 2005: 44.5413, 2006: 56.9530},
       "FY07": {2000: 8.7739, 2001: 10.4557, 2002: 13.2550, 2003: 16.7513, 2004: 20.7525, 2005: 44.6141, 2006: 57.0388, 2007: 61.1343},
       "FY08": {2000: 8.7739, 2001: 10.4557, 2002: 13.2550, 2003: 16.7513, 2004: 20.7525, 2005: 44.6172, 2006: 57.0582, 2007: 61.1679, 2008: 61.2511}}
def total(f):
    op = {v["fy_label"]: dict(v["revenue_usd_b"]) for v in f["history_vintages"]}
    for v in f["history_vintages"]:
        v["revenue_usd_b"] = {str(y): x for y, x in TOT[v["fy_label"]].items()}
    for p in f["prints"]:
        if "fy_actual" in p:
            p["fy_actual"]["revenue_usd_b"] = TOT[p["fy_actual"]["fy_label"]][p["fy_actual"]["fy"]]
    base_ = {2007: (op["FY06"]["2006"], TOT["FY06"][2006]), 2008: (op["FY07"]["2007"], TOT["FY07"][2007]), 2009: (op["FY08"]["2008"], TOT["FY08"][2008])}
    for g in f["guides"]:
        if g.get("rev_guide_usd_b"):
            a_, b_ = base_[g["fy"]]
            g["rev_guide_usd_b"] = [round(x / a_ * b_, 4) for x in g["rev_guide_usd_b"]]
V["total revenues instead of operating revenue in the history"] = (edit(total), engine0, B)
# 8. BASE on the latest quarter's operating revenue growth instead of the dollar guides
V["BASE on the quarter's growth instead of the guides"] = (edit(lambda f: [g.pop("rev_guide_usd_b", None) for g in f["guides"]]), engine0, B)
# 9. a five-year P/E window
mod = variant_module(('    window = [d for d in days if d > minus_years(as_of, 10) and (not h["pe_window_start"] or d >= h["pe_window_start"])]\n',
                      '    window = [d for d in days if d > minus_years(as_of, 5) and (not h["pe_window_start"] or d >= h["pe_window_start"])]\n'))
V["a five-year P/E window"] = (facts0, engine0, mod)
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
