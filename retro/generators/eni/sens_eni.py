#!/usr/bin/env python3
"""How far each ENI 2008-2009 judgement call moves the classes: rebuild the 105 dates with one encoding changed (in memory, into a
scratch folder) and classify offline with retro_tool's own classifier. No outcome is read. Variants run in parallel processes.

    python3 retro/generators/eni/sens_eni.py <scratch-out>
"""
import contextlib, copy, io, json, multiprocessing, os, re, runpy, shutil, sys, types
REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
OUT = sys.argv[1]
sys.path.insert(0, os.path.join(REPO, "retro"))
import build_eni as B  # noqa: E402
import retro_tool as T  # noqa: E402
from build_acn import load_series, weekly_dates  # noqa: E402
facts0 = json.load(open(B.FACTS, encoding="utf-8"))
engine0 = open(B.ENGINE, encoding="utf-8").read()
raw, spx = load_series(B.SYMBOL), load_series("^GSPC")
dates = weekly_dates("2008-01-01", "2009-12-31", sorted(raw), facts0["prints"])
assert len(dates) == 105
tax = T.load_taxonomy()


def variant_module(old, new):
    """A copy of build_eni with one line of its source replaced (the module on disk is untouched)."""
    src = open(B.__file__, encoding="utf-8").read()
    assert src.count(old) == 1, old
    m = types.ModuleType("build_eni_variant")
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
json.dump(base, open(os.path.join(OUT, "main_eni.json"), "w"), indent=0)
V = {}
def vint(fn):
    """the fact sheet with fn applied to every vintage"""
    f = copy.deepcopy(facts0)
    for v in f["history_vintages"]:
        fn(v)
    return f


def put(**kv):
    kv = {y[1:]: e for y, e in kv.items()}
    return lambda v: v["eps_normalized"].update({y: e for y, e in kv.items() if y in v["eps_normalized"]})


def from2004(v):
    for k in ("eps_normalized", "revenue_eur_b", "diluted_shares_m"):
        v[k] = {y: x for y, x in v[k].items() if y >= "2004"}
    v["pe_window_start"] = "2004-01-01"


def adjusted():
    """the company's adjusted net profit per share, for the years its documents give one: per share for 2005-2008, in euro for 2001-2004
    (Fact Book 2006), divided by the average shares"""
    f = vint(put(**ADJ, y2005=2.46, y2006=2.81, y2007=2.58, y2008=2.80))
    for p in f["prints"]:
        if "fy_actual" in p:
            p["fy_actual"]["eps_normalized"] = {2007: 2.58, 2008: 2.80}[p["fy"]]
    return f


def next_day(f=None):
    """the releases used on their own day, moved to the next trading day"""
    f = copy.deepcopy(facts0)
    days = sorted(raw)
    for p in f["prints"]:
        if "public by that day" in p["release_time"]:
            old, p["published"] = p["published"], next(d for d in days if d > p["published"])
            f["sources"][p["source"]]["published"] = p["published"]
            for x in f["guides"] + f["dividends"]:
                if x["source"] == p["source"]:
                    x["published"] = p["published"]
    return f


ADJ = {f"y{y}": round(facts0["adjusted_net_profit_m"][str(y)] / n, 2) for y, n in ((2001, 3911.9), (2002, 3826.9), (2003, 3778.4), (2004, 3771.7))}
IT = dict(y1997=1.10, y1998=0.52, y1999=0.72, y2000=1.44, y2001=1.62, y2002=1.38, y2003=1.67)     # U.S. GAAP, 20-Fs for FY2001-FY2003
V["the company's adjusted EPS for 2001-2008"] = (adjusted(), engine0, None)
V["IFRS years only: history and window from 2004"] = (vint(from2004), engine0, None)
V["U.S. GAAP EPS for the years to 2003"] = (vint(put(**IT)), engine0, None)
V["2001 without its non-recurring items, derived (€1.47)"] = (vint(put(y2001=round((7751 - 1994) / 3912, 2))), engine0, None)
FWD = '    fwd = [latest["sales_pct"]] * 2\n'
V["BASE on the latest quarter's production growth"] = (facts0, engine0, (FWD, '    fwd = [latest["production_pct"]] * 2\n'))
assert engine0.count("+ MARGIN_CONTRIB + BUYBACK,") == 1
V["no net share change in BASE"] = (facts0, engine0.replace("+ MARGIN_CONTRIB + BUYBACK,", "+ MARGIN_CONTRIB,"), None)
V["eleven years kept from a Q4 release to the 20-F"] = (facts0, engine0, ('while len(h["eps_normalized"]) > 10:', 'while len(h["eps_normalized"]) > 11:'))
f = copy.deepcopy(facts0)
f["dividends"].append({"published": "2009-07-31", "source": "EN18", "annual": 1.15, "note": "the last balance €0.65 and the interim €0.50"})
V["the lower interim dividend counted from 2009-07-31 (€1.15 a year)"] = (f, engine0, None)
V["the releases used on their own Friday moved to the next trading day"] = (next_day(), engine0, None)
# a five-year P/E window
V["a five-year P/E window"] = (facts0, engine0, ("if d > minus_years(as_of, 10) and", "if d > minus_years(as_of, 5) and"))
# every data signal at its BEAR or XBULL value
for lab, k in (("BEAR", 0), ("XBULL", 3)):
    e = engine0
    i0, i1 = e.index("SIGNALS = ["), e.index("THEME_SIGNAL_NAME, \"/4\"")
    blk = e[i0:i1]
    keys = {"production": 'float(LATEST["production_pct"])', "gas": 'float(LATEST["gas_pct"])', "revenue": 'float(LATEST["sales_pct"])',
            "refining": 'float(LATEST["refining_pct"])',
            "pretax_margin": 'round((FY_MARGIN_BASE - PREV_FY_MARGIN) * 100, 1) if MARGIN_GUIDED else float(LATEST["pretax_margin_bp"])'}
    for name, key in keys.items():
        assert blk.count(key) == 1, key
        blk = blk.replace(key, f"{B.ENGINE_THRESHOLDS[name][k]}.0")
    V[f"every data signal at its {lab} value"] = (facts0, e[:i0] + blk + e[i1:], None)


def one(i):
    name = list(V)[i]
    f, e, sub = V[name]
    c, t, mv, span = diff(base, classify_all(f, e, f"v{i}", variant_module(*sub) if sub else B))
    return f"{name}: {c} classes, {t} tiers {mv} {span or ''}"


if __name__ == "__main__":
    with multiprocessing.get_context("fork").Pool(4) as pool:
        for line in pool.imap(one, range(len(V))):
            print(line)
