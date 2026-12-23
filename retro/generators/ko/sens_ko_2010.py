#!/usr/bin/env python3
"""How far each KO 2010-2013 judgement call moves the classes: rebuild the 209 dates with one encoding changed (in memory, into a
scratch folder) and classify offline with retro_tool's own classifier. No outcome is read. Variants run in parallel processes.

    python3 retro/generators/ko/sens_ko_2010.py <scratch-out>
"""
import contextlib, copy, io, json, multiprocessing, os, re, runpy, shutil, sys, types
REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
OUT = sys.argv[1]
sys.path.insert(0, os.path.join(REPO, "retro"))
import build_ko as B  # noqa: E402
import retro_tool as T  # noqa: E402
from build_acn import load_series, weekly_dates  # noqa: E402
facts0 = json.load(open(B.FACTS, encoding="utf-8"))
engine0 = open(B.ENGINE, encoding="utf-8").read()
raw, spx = load_series("KO"), load_series("^GSPC")
dates = weekly_dates("2010-01-01", "2013-12-31", sorted(raw), facts0["prints"])
assert len(dates) == 209
tax = T.load_taxonomy()


def variant_module(old, new):
    """A copy of build_ko with one line of its source replaced (the module on disk is untouched)."""
    src = open(B.__file__, encoding="utf-8").read()
    assert src.count(old) == 1, old
    m = types.ModuleType("build_ko_variant")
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
json.dump(base, open(os.path.join(OUT, "main_ko.json"), "w"), indent=0)
V = {}
FWD = '    fwd = [latest["sales_exfx_pct"]] * 2\n'
WIN = "if d > minus_years(as_of, 10) and"


def company_eps(years):
    """the company's EPS after items impacting comparability for `years` (2010-2012), in the vintages and the Q4 prints"""
    f = copy.deepcopy(facts0)
    for v in f["history_vintages"]:
        for y in years:
            if y in v["eps_normalized"] and y in v.get("eps_company", {}):
                v["eps_normalized"][y], v["eps_sources"][y] = v["eps_company"][y], v["eps_company_sources"][y]
    for p in f["prints"]:
        a = p.get("fy_actual")
        if a and str(a["fy"]) in years:
            a["eps"] = a["eps_company"]
    return f


def without(year):
    """a year out of the history: its days leave the P/E window, growth is measured between the others (its own year keeps its EPS as the
    current one until the next is out, so the encoding of a last excluded year is not needed: only vintages and prints after it change)"""
    f = copy.deepcopy(facts0)
    for v in f["history_vintages"]:
        if year in v["eps_normalized"] and max(v["eps_normalized"]) > year:
            del v["eps_normalized"][year]
            v["eps_excluded"][year] = "sensitivity"
    return f


def margin_after_items(f):
    for p in f["prints"]:
        if p.get("basis") == "GAAP":
            m = re.search(r"among them, \$([\d,]+)M vs \$([\d,]+)M", p["margin_note"])
            r = p["raw"]
            r["oi_m"], r["oi_prior_m"] = (float(x.replace(",", "")) for x in m.groups())
            r["oi_gaap_m"], r["oi_gaap_prior_m"] = r["oi_m"], r["oi_prior_m"]      # the builder's own check on the print
            a, b = r["oi_m"] / r["rev_m"] * 100, r["oi_prior_m"] / r["rev_prior_m"] * 100
            p.update(op_margin=round(a, 2), op_margin_prior=round(b, 2), margin_bp=round((a - b) * 100 + 0.0, 1))
    return f


def reported_exfx(f):
    """growth excluding currency on reported revenues: 2010 the stated growth less the currency effect, then the release's own table"""
    alt = {"Q1 2010": -1, "Q2 2010": 3, "Q3 2010": 5, "Q4 2010": 40, "Q1 2011": 37, "Q3 2013": -1}
    for p in f["prints"]:
        if p["quarter"] in alt:
            p["sales_exfx_pct"] = p["raw"]["stated_exfx"] = alt[p["quarter"]]
    return f


def exfx(f, alt):
    for p in f["prints"]:
        if p["quarter"] in alt:
            p["sales_exfx_pct"] = p["raw"]["stated_exfx"] = alt[p["quarter"]]
    return f


def drop(f, days):
    f["history_vintages"] = [v for v in f["history_vintages"] if v["published"] not in days]
    return f


F = lambda: copy.deepcopy(facts0)   # noqa: E731
V["the company's EPS after items for 2010-2012 ($3.49, $3.84 then $1.92, $2.01) instead of GAAP"] = (company_eps(("2010", "2011", "2012")), engine0, None)
V["the company's EPS after items for 2010 only ($3.49)"] = (company_eps(("2010",)), engine0, None)
V["2010 left out of the history once 2011 is in it"] = (without("2010"), engine0, None)
V["the quarters' operating margin after items from Q4 2010"] = (margin_after_items(F()), engine0, None)
V["growth excluding currency on reported revenues"] = (reported_exfx(F()), engine0, None)
V["growth without the Coca-Cola Enterprises business, Q4 2010 to Q3 2011 (8%, the quarter before)"] = (
    exfx(F(), {"Q4 2010": 8, "Q1 2011": 8, "Q2 2011": 8, "Q3 2011": 8}), engine0, None)
V["BASE on net revenue growth as reported, currency in"] = (facts0, engine0, (FWD, '    fwd = [latest["sales_pct"]] * 2\n'))
V["BASE on unit case volume growth"] = (facts0, engine0, (FWD, '    fwd = [latest["volume_pct"]] * 2\n'))
V["the recasts of 2012-08-23 and 2013-03-21 not taken as vintages"] = (drop(F(), ("2012-08-23", "2013-03-21")), engine0, None)
V["a five-year P/E window"] = (facts0, engine0, (WIN, "if d > minus_years(as_of, 5) and"))
# every data signal at its BEAR or XBULL value
for lab, vals in (("BEAR", ("0.0", "-440.0", "-8.0", "7.0", "-1330.0")), ("XBULL", ("9.0", "430.0", "12.0", "-3.0", "920.0"))):
    e = engine0
    i0, i1 = e.index("SIGNALS = ["), e.index("THEME_SIGNAL_NAME, \"/4\"")
    blk = e[i0:i1]
    keys = ['float(LATEST["volume_pct"])', 'float(LATEST["gross_bp"])', 'float(LATEST["sales_pct"])', 'float(LATEST["sga_gap"])',
            'round((FY_MARGIN_BASE - PREV_FY_MARGIN) * 100, 1) if MARGIN_GUIDED else float(LATEST["margin_bp"])']
    for key, val in zip(keys, vals):
        assert blk.count(key) == 1, key
        blk = blk.replace(key, val)
    V[f"every data signal at its {lab} value"] = (facts0, e[:i0] + blk + e[i1:], None)


def one(i):
    name = list(V)[i]
    f, e, sub = V[name]
    c, t, mv, span = diff(base, classify_all(f, e, f"v{i}", variant_module(*sub) if sub else B))
    return f"{name}: {c} classes, {t} tiers {mv} {span or ''}"


if __name__ == "__main__":
    with multiprocessing.get_context("fork").Pool(min(8, os.cpu_count())) as pool:
        for line in pool.imap(one, range(len(V))):
            print(line)
