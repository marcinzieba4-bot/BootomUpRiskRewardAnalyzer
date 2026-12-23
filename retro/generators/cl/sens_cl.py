#!/usr/bin/env python3
"""How far each CL 2008-2009 judgement call moves the classes: rebuild the 105 dates with one encoding changed (in memory, into a
scratch folder) and classify offline with retro_tool's own classifier. No outcome is read.

    python3 retro/generators/cl/sens_cl.py <scratch-out>
"""
from multiprocessing import Pool
import contextlib, copy, io, json, os, runpy, shutil, sys, types
REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
OUT = sys.argv[1]
sys.path.insert(0, os.path.join(REPO, "retro"))
import build_cl as B  # noqa: E402
import retro_tool as T  # noqa: E402
from build_acn import load_series, weekly_dates  # noqa: E402
facts0 = json.load(open(B.FACTS, encoding="utf-8"))
engine0 = open(B.ENGINE, encoding="utf-8").read()
raw, spx = load_series("CL"), load_series("^GSPC")
dates = weekly_dates("2008-01-01", "2009-12-31", sorted(raw), facts0["prints"])
assert len(dates) == 105
tax = T.load_taxonomy()


def variant_module(old, new):
    """A copy of build_cl with one line of its source replaced (the module on disk is untouched)."""
    src = open(B.__file__, encoding="utf-8").read()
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
json.dump(base, open(os.path.join(OUT, "main_cl.json"), "w"), indent=0)
V = {}
GAAP = {"2004": 2.33, "2005": 2.43, "2006": 2.46, "2007": 3.20, "2008": 3.66}


def swap(table, first_only=False):
    """The fact sheet with some years' EPS replaced in every vintage and Q4 print (first_only: in the FY2006 vintage alone)."""
    f = copy.deepcopy(facts0)
    for v in f["history_vintages"][:1 if first_only else None]:
        for y, e in table.items():
            if y in v["eps_normalized"]:
                v["eps_normalized"][y] = e
    for p in f["prints"]:
        a = p.get("fy_actual")
        if a and not first_only:
            a["eps_normalized"] = table.get(str(a["fy"]), a["eps_normalized"])
        if a and "prior_eps" in a:
            a["prior_eps"]["was"] = f["history_vintages"][0]["eps_normalized"]["2006"]
            if not first_only:
                a["prior_eps"]["eps"] = table.get("2006", a["prior_eps"]["eps"])
    return f


V["GAAP EPS for 2004-2008"] = (swap(GAAP), engine0, None)
V["FY2006 at GAAP $2.46 until the Q4 2007 release"] = (swap({"2006": 2.46}, True), engine0, None)
V["FY2006 at $2.91 from the first date (derived then: $3.00 less the $0.09 of SFAS 123R)"] = (swap({"2006": 2.91}, True), engine0, None)
OLD = '    fwd = [latest["organic_pct"]] * 2\n'
V["BASE on the latest quarter's net sales growth as reported"] = (facts0, engine0, (OLD, '    fwd = [latest["sales_pct"]] * 2\n'))
V["BASE on the latest quarter's volume growth"] = (facts0, engine0, (OLD, '    fwd = [latest["volume_pct"]] * 2\n'))
V["the EPS words read as numbers (double-digit 10%, mid-teens 15% for 2008 from July 2008)"] = (facts0, engine0, (
    '    eps_now = eps_hist[last_fy]\n',
    '    eps_now = round(eps_hist[last_fy] * (1.15 if cur_fy == 2008 and as_of >= "2008-07-29" else 1.10), 3)\n'))
# the gross margin words as a margin step: 100bp (75 to 125) for 2007 and 2008 to the Q4 2007 release, 0 then -30bp in 2008, 0 for 2009's
# "up", 125bp from the Q1 2009 release's high end
V["the gross margin words read as a guided margin step"] = (facts0, engine0, (
    '    margin_guided, fy_margin_base = False, h["prev_fy_op_margin"]\n',
    '    margin_guided, fy_margin_base = True, round(h["prev_fy_op_margin"] + {"Q3 2007": 1.0, "Q4 2007": 1.0, "Q1 2008": 0.0, "Q2 2008": -0.3, '
    '"Q3 2008": -0.3, "Q4 2008": 0.0}.get(latest["quarter"], 1.25), 3)\n'))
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
