#!/usr/bin/env python3
"""How far each SYK 2010-2013 judgement call moves the classes: rebuild the 209 dates with one encoding changed (in memory, into a
scratch folder) and classify offline with retro_tool's own classifier. No outcome is read. The Reconstructive variant reads its
constant-currency growth from the releases' own condensed sales analyses (pass the filings folder of gen_syk_1013.py).

    python3 retro/generators/syk/sens_syk_1013.py <scratch-out> <filings-dir>
"""
import contextlib, copy, glob, io, json, os, re, runpy, shutil, sys, types
REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
OUT, FIL = sys.argv[1], sys.argv[2]
sys.path.insert(0, os.path.join(REPO, "retro"))
import build_syk as B  # noqa: E402
import retro_tool as T  # noqa: E402
from build_acn import load_series, weekly_dates  # noqa: E402
facts0 = json.load(open(B.FACTS, encoding="utf-8"))
engine0 = open(B.ENGINE, encoding="utf-8").read()
raw, spx = load_series("SYK"), load_series("^GSPC")
dates = weekly_dates("2010-01-01", "2013-12-31", sorted(raw), facts0["prints"])
assert len(dates) == 209
tax = T.load_taxonomy()


def variant_module(old, new):
    """A copy of build_syk with one line of its source replaced (the module on disk is untouched)."""
    src = open(B.__file__, encoding="utf-8").read()
    assert src.count(old) == 1, old
    m = types.ModuleType("build_syk_variant")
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


def guides_of(f, src, fy):
    gs = [g for g in f["guides"] if g["source"] == src and g["fy"] == fy]
    assert len(gs) == 1, (src, fy)
    return gs[0]


base = classify_all(facts0, engine0, "main")
cnt, tiers = {}, {}
for d in dates:
    cnt[base[d][0]] = cnt.get(base[d][0], 0) + 1
    tiers[base[d][1]] = tiers.get(base[d][1], 0) + 1
print("main:", cnt, tiers)
json.dump(base, open(os.path.join(OUT, "main_syk_1013.json"), "w"), indent=0)
V = {}
# 1. GAAP EPS in the history: every company figure of 2005-2012 replaced by GAAP from continuing operations (2007-2012 as the
#    FY2009-FY2012 10-Ks' Item 6 prints them), and the Q4 prints' full years at GAAP
GAAP = {"2005": 1.54, "2006": 1.87, "2007": 2.37, "2008": 2.78, "2009": 2.77, "2010": 3.19, "2011": 3.45, "2012": 3.39}
f = copy.deepcopy(facts0)
for v in f["history_vintages"][3:]:
    for y, e in GAAP.items():
        if y in v["eps_normalized"]:
            v["eps_normalized"][y] = e
for p in f["prints"]:
    if "fy_actual" in p and p["fy_actual"]["fy"] >= 2009:
        p["fy_actual"]["eps_normalized"] = GAAP[str(p["fy_actual"]["fy"])]
V["GAAP EPS in the history (2005-2012)"] = (f, engine0, B)
# 2. the FY2012 'double-digit' bound read as a point: the minimum $4.10 (8-K of 2012-01-10) and $4.09 (the releases)
f = copy.deepcopy(facts0)
guides_of(f, "SK51", 2012)["eps_guide"] = [4.10, 4.10]
for s in ("SK40", "SK41", "SK42"):
    g = guides_of(f, s, 2012)
    g["eps_guide"], g["eps_guide_note"] = [4.09, 4.09], "the bound as a point"
guides_of(f, "SK51", 2012)["eps_guide_note"] = "the bound as a point"
V["FY2012's double-digit minimum as a point EPS guide ($4.09-4.10)"] = (f, engine0, B)
# 3. the Q3 2013 organic range left out (the Q2 2013 constant-currency range stands)
f = copy.deepcopy(facts0)
g = guides_of(f, "SK47", 2013)
for k in ("rev_guide_cc", "rev_quote", "rev_basis"):
    g.pop(k)
V["the Q3 2013 organic range left out (Q2 2013's 5.0-6.5% stands)"] = (f, engine0, B)
# 4. Reconstructive constant-currency growth read as the successor of Orthopaedic Implants from Q1 2011
f = copy.deepcopy(facts0)
for p in f["prints"]:
    if p["fy"] >= 2011:
        acc = p["source"]
        url = facts0["sources"][acc]["url"]
        a = url.rsplit("/", 1)[1][:-4]
        fp = glob.glob(os.path.join(FIL, "*", a, "EX-99*.rows.txt"))
        assert len(fp) == 1, a
        ls = open(fp[0], encoding="utf-8").read().splitlines()
        i = next(k for k, l in enumerate(ls) if "CONDENSED SALES ANALYSIS" in l)
        r = next(l for l in ls[i:] if re.match(r"Reconstructive \|", l))
        cs = [c.strip() for c in r.split("|")][1:]
        v = cs[3].replace("(", "-").replace(")", "")
        p["raw"]["ortho_cc_pct"] = p["ortho_cc_pct"] = float(v)
V["Reconstructive constant-currency growth as the Orthopaedic Implants signal from Q1 2011"] = (f, engine0, B)
# 5. the January preliminary-results 8-Ks' guides left out (SK48-SK52)
f = copy.deepcopy(facts0)
f["guides"] = [g for g in f["guides"] if g["source"] not in ("SK48", "SK49", "SK50", "SK51", "SK52")]
V["the preliminary-results and OP-1 8-Ks' guides left out"] = (f, engine0, B)
# 6. BASE on the latest quarter's constant-currency growth (the fiscal-year guide ignored)
f = copy.deepcopy(facts0)
for g in f["guides"]:
    g.pop("rev_guide_cc", None)
V["BASE on the latest quarter's constant-currency growth"] = (f, engine0, B)
# 7. a five-year P/E window
mod = variant_module('    window = [d for d in days if d > minus_years(as_of, 10) and (not h["pe_window_start"] or d >= h["pe_window_start"])]\n',
                     '    window = [d for d in days if d > minus_years(as_of, 5) and (not h["pe_window_start"] or d >= h["pe_window_start"])]\n')
V["a five-year P/E window"] = (facts0, engine0, mod)
# 8./9. every data signal at its BEAR or XBULL value
for lab, vals in (("BEAR", ("7.0", "4.0", "1.0", "-370.0", "3.0")), ("XBULL", ("90.0", "36.0", "91.0", "450.0", "17.0"))):
    e = engine0
    i0, i1 = e.index("SIGNALS = ["), e.index("(THEME_SIGNAL_NAME, \"/4\"")
    blk = e[i0:i1]
    for key, val in zip(('_f(LATEST["cc_pct"])', '_f(LATEST["eps_pct"])', '_f(LATEST["sales_pct"])',
                         'round((FY_MARGIN_BASE - PREV_FY_MARGIN) * 100, 1) if MARGIN_GUIDED else _f(LATEST["gross_margin_bp"])',
                         '_f(LATEST["ortho_cc_pct"])'), vals):
        assert key in blk, key
        blk = blk.replace(key, val)
    V[f"every data signal at its {lab} value"] = (facts0, e[:i0] + blk + e[i1:], B)
for name, (f, e, m) in V.items():
    r = classify_all(f, e, "v", m)
    c, t, mv, span = diff(base, r)
    print(f"{name}: {c} classes, {t} tiers {mv} {span or ''}", flush=True)
