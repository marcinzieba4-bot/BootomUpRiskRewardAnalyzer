#!/usr/bin/env python3
"""How far each GILD 2008-2009 judgement call moves the classes: rebuild the 105 dates with one encoding changed (in memory, into a
scratch folder) and classify offline with retro_tool's own classifier. No outcome is read.

    python3 retro/generators/gild/sens_gild.py <scratch-out>
"""
import contextlib, copy, io, json, os, runpy, shutil, sys, types
from concurrent.futures import ProcessPoolExecutor
REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
OUT = sys.argv[1]
sys.path.insert(0, os.path.join(REPO, "retro"))
import build_gild as B  # noqa: E402
import retro_tool as T  # noqa: E402
from build_acn import load_series, weekly_dates  # noqa: E402
facts0 = json.load(open(B.FACTS, encoding="utf-8"))
for _k in ("history_vintages", "prints", "guides"):         # the sheet also holds later ranges: this script reads its own two years
    facts0[_k] = [x for x in facts0[_k] if x["published"] < "2010-01-01"]
engine0 = open(B.ENGINE, encoding="utf-8").read()
raw, spx = load_series("GILD"), load_series("^GSPC")
dates = weekly_dates("2008-01-01", "2009-12-31", sorted(raw), facts0["prints"])
assert len(dates) == 105
tax = T.load_taxonomy()


def module(pairs):
    """A copy of build_gild with passages of its source replaced (the module on disk is untouched)."""
    src = open(B.__file__, encoding="utf-8").read()
    for old, new in pairs:
        assert src.count(old) == 1, old
        src = src.replace(old, new)
    m = types.ModuleType("build_gild_variant")
    m.__file__ = B.__file__
    exec(compile(src, B.__file__, "exec"), m.__dict__)
    return m


def classify_all(job):
    name, facts, engine, pairs, k = job
    out, mod, res = os.path.join(OUT, f"v{k}"), module(pairs), {}
    shutil.rmtree(out, ignore_errors=True)
    for d in dates:
        buf = io.StringIO()
        with contextlib.redirect_stdout(io.StringIO()):
            mod.build(d, facts, raw, spx, engine, out)
        with contextlib.redirect_stdout(buf):
            g = runpy.run_path(os.path.join(out, d, "model.py"), run_name="__retro__")
        q = T.retro_classify(dict(g["RESULT"], report=buf.getvalue()), g["PIT_PROFILE"], tax)
        res[d] = (q["price_state"], g["RESULT"]["signal_short"])
    shutil.rmtree(out)
    return name, res


def history(edit):
    """edit(eps, vintage) on every vintage's EPS dictionary; the years it drops leave revenue and shares too"""
    f = copy.deepcopy(facts0)
    for v in f["history_vintages"]:
        edit(v["eps_normalized"], v)
        for k in ("revenue_usd_b", "diluted_shares_m", "shares_published", "eps_published"):
            v[k] = {y: x for y, x in v[k].items() if y in v["eps_normalized"] or y in v.get("eps_excluded", {})}
        v["pe_window_start"] = f"{min(map(int, v['eps_normalized']))}-01-01"
        v["eps_published"] = {y: x for y, x in v["eps_published"].items() if y in v["eps_normalized"]}
    return f


def q4_eps(f, e):
    for p in f["prints"]:
        if "fy_actual" in p:
            p["fy_actual"]["eps_normalized"] = e[p["fy"]]
    return f


def gaap(eps, v):
    """GAAP throughout: the last loss year takes the years before it; 2006, while it is the latest year, leaves alone"""
    if v["fy_label"] == "FY06":
        eps.update({"2004": 0.99, "2005": 1.72})
        v["eps_published"].update({"2004": v["published"], "2005": v["published"]})
        for y in ("2002", "2003", "2006"):
            eps.pop(y)
        v["eps_excluded"] = {"2006": "variant"}
    else:
        for y in [y for y in eps if int(y) < 2007]:
            eps.pop(y)


def sbc_out(eps, v):
    eps["2006"] = 1.36 * (2 if v["fy_label"] == "FY06" else 1)
    if v["fy_label"] != "FY06":
        v["eps_published"]["2006"] = v["published"]
    for y, e in (("2007", 1.81), ("2008", 2.22)):
        if y in eps:
            eps[y] = e


def with_2001(eps, v):
    f = v["history_2001"] = True
    eps["2001"] = 0.26
    v["eps_published"]["2001"] = "2002-03-27"
    v["revenue_usd_b"]["2001"] = 0.233769
    v["diluted_shares_m"]["2001"], v["shares_published"]["2001"] = 202.321, "2002-03-27"


def drop_before(y0):
    def edit(eps, v):
        for y in [y for y in eps if int(y) < y0]:
            eps.pop(y)
    return edit


CUT = [('    latest = prints[-1]\n', '    latest = prints[-1]\n'       # (re-anchored by GILD 2018-2021: the builder now holds the gap encoding itself)
        '    for y in sorted(int(k) for k in h.get("eps_excluded", {})):\n        if y < max(reported(h)):\n'
        '            h.pop("eps_excluded")\n            h.update({k: {a: b for a, b in h[k].items() if int(a) > y} for k in '
        '("eps_normalized", "revenue_usd_b", "diluted_shares_m")}, pe_window_start=f"{y + 1}-01-01")\n'),
       ('    assert all(fy(d) in eps for d in window)', '    window = [d for d in window if str(fy(d)) not in h.get("eps_excluded", {})]\n'
        '    assert all(fy(d) in eps for d in window)')]
V = [("main", facts0, engine0, []),
     ("GAAP EPS throughout (2003 and 2006 losses excluded: the history from 2004 without 2006, then from 2007)", history(gaap), engine0, CUT),
     ("the company's later non-GAAP basis (stock compensation out: 2006 $1.36, 2007 $1.81, 2008 $2.22)",
      q4_eps(history(sbc_out), {2007: 1.81, 2008: 2.22}), engine0, []),
     ("2001 kept at GAAP $0.26 (the history and the window from 2001)", history(with_2001), engine0, []),
     ("2002-2003 out (taxed at little: the history and the window from 2004)", history(drop_before(2004)), engine0, []),
     ("the history and the window from 2005", history(drop_before(2005)), engine0, []),
     ("BASE on reported revenue growth", facts0, engine0, [('    g_now = latest["lc_pct"]\n', '    g_now = latest["sales_pct"]\n')]),
     ("BASE growth 0% (no revenue carried forward)", facts0, engine0, [('    g_now = latest["lc_pct"]\n', '    g_now = 0.0\n')]),
     ("a five-year P/E window", facts0, engine0, [("d > minus_years(as_of, 10)", "d > minus_years(as_of, 5)")]),
     ("no net buyback term", facts0, engine0.replace("BUYBACK           = _cagr(", "BUYBACK           = 0 * _cagr("), [])]
KEYS = ('_f(LATEST["us_pct"])', '_f(LATEST["intl_pct"])', 'float(LATEST["sales_pct"])', 'float(LATEST["gross_margin_bp"])',
        'round((FY_MARGIN_BASE - PREV_FY_MARGIN) * 100, 1) if MARGIN_GUIDED else float(LATEST["pretax_margin_bp"])')
for lab, i in (("BEAR", 0), ("XBULL", 3)):
    i0, i1 = engine0.index("SIGNALS = ["), engine0.index('(THEME_SIGNAL_NAME, "/4"')
    blk = engine0[i0:i1]
    for key, val in zip(KEYS, [float(t[i]) for t in B.ENGINE_THRESHOLDS.values()]):
        assert blk.count(key) == 1, key
        blk = blk.replace(key, str(val))
    V.append((f"every data signal at its {lab} value", facts0, engine0[:i0] + blk + engine0[i1:], []))
assert V[9][2] != engine0

if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    with ProcessPoolExecutor(min(4, os.cpu_count() or 1)) as ex:
        base = None
        for name, r in ex.map(classify_all, [(*v, k) for k, v in enumerate(V)]):
            if base is None:
                base = r
                cnt = {}
                for s in r.values():
                    cnt[s] = cnt.get(s, 0) + 1
                print("main:", cnt, flush=True)
                continue
            mv = {}
            for d in dates:
                if base[d][0] != r[d][0]:
                    mv.setdefault(f"{base[d][0]}->{r[d][0]}", []).append(d)
            print(f"{name}: {sum(map(len, mv.values()))} classes, {sum(base[d][1] != r[d][1] for d in dates)} tiers "
                  + str({k: (len(x), x[0], x[-1]) for k, x in mv.items()}), flush=True)
