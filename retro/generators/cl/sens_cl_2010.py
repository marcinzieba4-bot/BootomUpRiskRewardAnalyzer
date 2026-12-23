#!/usr/bin/env python3
"""How far each CL 2010-2013 judgement call moves the classes: rebuild the 209 dates with one encoding changed (in memory, into a
scratch folder) and classify offline with retro_tool's own classifier. No outcome is read.

    python3 retro/generators/cl/sens_cl_2010.py <scratch-out>
"""
from multiprocessing import Pool
import contextlib, copy, functools, io, json, os, runpy, shutil, sys, types
REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
OUT = sys.argv[1]
sys.path.insert(0, os.path.join(REPO, "retro"))
import build_cl as B  # noqa: E402
import retro_tool as T  # noqa: E402
from build_acn import load_series, weekly_dates  # noqa: E402
T.chart, T.load_taxonomy = functools.lru_cache(None)(T.chart), functools.lru_cache(None)(T.load_taxonomy)      # read once per process
facts0 = json.load(open(B.FACTS, encoding="utf-8"))
engine0 = open(B.ENGINE, encoding="utf-8").read()
raw, spx = load_series("CL"), load_series("^GSPC")
dates = weekly_dates("2010-01-04", "2013-12-31", sorted(raw), facts0["prints"])
assert len(dates) == 209
tax = T.load_taxonomy()


BASECHECK = next(ln for ln in open(B.__file__, encoding="utf-8").read().splitlines(True) if "the growth range must sit on" in ln)
FREE = True


def variant_module(old, new):
    """A copy of build_cl with one line of its source replaced (the module on disk is untouched)."""
    src = open(B.__file__, encoding="utf-8").read()
    src = src.replace(BASECHECK, "        pass\n") if FREE else src      # a year's EPS moved away from the range's own base
    assert src.count(old) == 1, old
    m = types.ModuleType("build_cl_variant")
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
json.dump(base, open(os.path.join(OUT, "main_cl_2010.json"), "w"), indent=0)
V = {}
GAAP = {"2004": 2.33, "2005": 2.43, "2006": 2.46, "2007": 3.20, "2008": 3.66, "2010": 4.31, "2011": 4.94, "2012": 5.15}


def swap(table):
    """The fact sheet with some years' EPS replaced in every vintage and Q4 print (all published before the 2013 split)."""
    f = copy.deepcopy(facts0)
    for v in f["history_vintages"]:
        for y, e in table.items():
            if y in v["eps_normalized"]:
                v["eps_normalized"][y] = e
    for p in f["prints"]:
        a = p.get("fy_actual")
        if a:
            a["eps_normalized"] = table.get(str(a["fy"]), a["eps_normalized"])
            if "prior_eps" in a:
                a["prior_eps"].update(was=f["history_vintages"][0]["eps_normalized"]["2006"], eps=table.get("2006", a["prior_eps"]["eps"]))
    return f


NOP = ("SYMBOL = \"CL\"\n", "SYMBOL = \"CL\"\n")
V["GAAP EPS for 2004-2012 (the 2013 range still on $5.36)"] = (swap(GAAP), engine0, NOP)
V["2010 without the Venezuelan gain the company leaves in ($4.84 less $0.11)"] = (swap({"2010": 4.73}), engine0, NOP)
V["the 2013 growth ranges ignored (2012's EPS stands)"] = (facts0, engine0, ('    ge = gw if gw and "eps_guide" in gw else None\n', '    ge = None\n'))
V["the volume signal on organic volume (without Sanex)"] = (facts0, engine0.replace('_f(LATEST["volume_pct"])', '_f(round(LATEST["organic_pct"] - LATEST["price_pct"], 1))'), None)
OLD = '    fwd = [latest["organic_pct"]] * 2\n'
V["BASE on the latest quarter's net sales growth as reported"] = (facts0, engine0, (OLD, '    fwd = [latest["sales_pct"]] * 2\n'))
V["BASE on the latest quarter's volume growth"] = (facts0, engine0, (OLD, '    fwd = [latest["volume_pct"]] * 2\n'))
# double-digit 10% (2010; 2013 to the Q4 2012 release), mid-single digit 5% (2011), 2012's double-digit currency-neutral rate less the 4%, then the
# 6-7% the release gives for currency
V["the EPS words read as numbers (10% for 2010, 5% for 2011, 6% then 3.5% for 2012, 10% for early 2013)"] = (facts0, engine0, (
    '    eps_label = f"{fy_e}: no EPS',
    '    if gw and not ge:\n        eps_now = round(eps_now * {2010: 1.10, 2011: 1.05, 2012: 1.06 if as_of < "2012-07-26" else 1.035, 2013: 1.10}.get(cur_fy, 1.0), 4)\n'
    '    eps_label = f"{fy_e}: no EPS'))
# the gross margin words with a number as a margin step: -90bp (80 to 100) and -160bp (150 to 170) in 2011, +100bp (75 to 125) in 2012
V["the gross margin ranges read as a guided margin step"] = (facts0, engine0, (
    '    margin_guided, fy_margin_base = False, h["prev_fy_op_margin"]\n',
    '    margin_guided, fy_margin_base = True, round(h["prev_fy_op_margin"] + ({"Q2 2011": -0.9, "Q3 2011": -1.6, "Q3 2012": 1.0}.get(gw["doc"][:7], 0.0) '
    'if gw else 0.0), 3)\n'))
W = '    window = [d for d in days if d > minus_years(as_of, 10) and (not h["pe_window_start"] or d >= h["pe_window_start"])]\n'
V["a five-year P/E window"] = (facts0, engine0, (W, W.replace("as_of, 10", "as_of, 5")))
V["a seven-year P/E window"] = (facts0, engine0, (W, W.replace("as_of, 10", "as_of, 7")))
for lab, vals in (("BEAR", ("2.0", "2.0", "-6.0", "-340.0", "-60.0")), ("XBULL", ("9.0", "7.0", "8.0", "170.0", "160.0"))):
    e = engine0
    i0, i1 = e.index("SIGNALS = ["), e.index("(THEME_SIGNAL_NAME, \"/4\"")
    blk = e[i0:i1]
    for key, val in zip(('_f(LATEST["organic_pct"])', '_f(LATEST["volume_pct"])', '_f(LATEST["sales_pct"])',
                         'round((FY_MARGIN_BASE - PREV_FY_MARGIN) * 100, 1) if MARGIN_GUIDED else _f(LATEST["op_margin_bp"])',
                         '_f(LATEST["gross_margin_bp"])'), vals):
        assert blk.count(key) == 1, key
        blk = blk.replace(key, val)
    V[f"every data signal at its {lab} value"] = (facts0, e[:i0] + blk + e[i1:], None)


def run(name):
    f, e, edit = V[name]
    r = classify_all(f, e, "v" + str(list(V).index(name)), variant_module(*edit) if edit else B)
    return diff(base, r)


with Pool(4) as pool:
    for name, (c, t, mv, span) in zip(V, pool.imap(run, V)):
        print(f"{name}: {c} classes, {t} tiers {mv} {span or ''}", flush=True)
