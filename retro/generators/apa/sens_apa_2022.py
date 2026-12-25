#!/usr/bin/env python3
"""How far each APA 2022-2026 judgement call moves the classes: rebuild the 259 dates with one encoding changed (in memory, into a
scratch folder) and classify offline with retro_tool's own classifier. No outcome is read. Variants run in parallel processes.

    python3 retro/generators/apa/sens_apa_2022.py <scratch-out>
"""
import contextlib, copy, io, json, multiprocessing, os, re, runpy, shutil, sys, types
REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
OUT = sys.argv[1]
sys.path.insert(0, os.path.join(REPO, "retro"))
import build_apa as B  # noqa: E402
import retro_tool as T  # noqa: E402
from build_acn import load_series, weekly_dates  # noqa: E402
facts0 = json.load(open(B.FACTS, encoding="utf-8"))
engine0 = open(B.ENGINE, encoding="utf-8").read()
raw, spx = load_series("APA"), load_series("^GSPC")
dates = weekly_dates("2022-01-03", "2026-12-18", sorted(raw), facts0["prints"])
assert len(dates) == 259
tax = T.load_taxonomy()


def variant_module(old, new):
    """A copy of build_apa with one line of its source replaced (the module on disk is untouched)."""
    src = open(B.__file__, encoding="utf-8").read()
    assert src.count(old) == 1, old
    m = types.ModuleType("build_apa_variant")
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
json.dump(base, open(os.path.join(OUT, "main_apa_2022.json"), "w"), indent=0)
V = {}
P = lambda f, q: next(p for p in f["prints"] if p["quarter"] == q)["fy_actual"]  # noqa: E731
def eps_as(vals):
    """Each (year, EPS or None for excluded, first vintage date, last vintage date) set in the vintages between the two dates and in the year's own Q4 print"""
    f = copy.deepcopy(facts0)
    for y, v, a_, b_ in vals:
        q = [p for p in f["prints"] if p["quarter"] == f"Q4 {y}" and p.get("fy_actual")]
        if q and a_ <= q[0]["published"] <= b_:
            a = q[0]["fy_actual"]
            a.pop("eps_excluded", None)
            a.update({"eps_excluded": "variant"} if v is None else {"eps": v})
        for h in f["history_vintages"]:
            if a_ <= h["published"] <= b_ and (str(y) in h["eps_normalized"] or str(y) in h["eps_excluded"]):
                h["eps_normalized"].pop(str(y), None)
                h["eps_excluded"].pop(str(y), None)
                (h["eps_excluded"] if v is None else h["eps_normalized"])[str(y)] = "variant" if v is None else v
    return f


BETW = ("    assert set(between) <= set(excluded) & set(reason), (as_of, \"an excluded year needs its reason in the label\")\n",
        "    reason = {y: 'variant' for y in range(2006, 2027)}\n")
A0, Z = "2009-01-01", "2026-12-31"
ADJ, BARE = {2021: 3.90, 2022: 7.68, 2023: 4.53, 2024: 3.77, 2025: 3.77}, {2021: 3.83, 2022: 7.72, 2023: 4.65, 2024: 3.75, 2025: 3.60}      # BARE: income without the one-offs over the shares
V["FY2023 excluded as distorted by benefits, so FY22's $11.02 stands to the FY2024 print"] = (eps_as([(2023, None, A0, Z)]), engine0, BETW)
V["FY2023 at the company's $4.53"] = (eps_as([(2023, 4.53, A0, Z)]), engine0, BETW)
V["FY2021 to FY2025 at the company's $3.90, $7.68, $4.53, $3.77 and $3.77"] = (eps_as([(y, v, A0, Z) for y, v in ADJ.items()]), engine0, BETW)
V["FY2021 to FY2025 without the listed one-offs only, derived ($3.83, $7.72, $4.65, $3.75, $3.60)"] = (eps_as([(y, v, A0, Z) for y, v in BARE.items()]), engine0, BETW)
V["FY2012 excluded (FY11's $4.48 stands on the first 7 dates)"] = (eps_as([(2012, None, A0, Z)]), engine0, BETW)
V["FY2012 at $1.24, its restated income over its shares"] = (eps_as([(2012, 1.24, "2016-08-01", Z)]), engine0, BETW)
V["FY2017 and FY2018 kept at GAAP $3.41 and $0.11"] = (eps_as([(2017, 3.41, A0, Z), (2018, 0.11, A0, Z)]), engine0, BETW)
V["FY2017 and FY2018 kept at the company's $0.24 and $1.77"] = (eps_as([(2017, 0.24, A0, Z), (2018, 1.77, A0, Z)]), engine0, BETW)
f = copy.deepcopy(facts0)                         # revenue a diluted share: each quarter's revenue and pre-tax income scaled by the year-ago count over its own
SH = {(p["fy"], p["q"]): p["diluted_shares_m"] for p in f["prints"]}
for p in f["prints"]:
    if p["fy"] >= 2021:
        r, k = p["raw"], SH[(p["fy"] - 1, p["q"])] / p["diluted_shares_m"]
        r.update(rev_m=r["rev_m"] * k, pretax_m=r["pretax_m"] * k)
        p.update(sales_b=round(r["rev_m"] / 1000, 3), sales_pct=round((r["rev_m"] / r["rev_prior_m"] - 1) * 100, 1) + 0.0)
V["BASE and the revenue signal on revenue a diluted share"] = (f, engine0, None)
FWD = '    fwd = [latest["sales_pct"]] * 2\n'
V["BASE on the latest quarter's production growth"] = (facts0, engine0, (FWD, '    fwd = [latest["boe_pct"]] * 2\n'))
for lab, keys in (("revenue and margin without gains or losses on divestitures", ["divest"]), ("revenue and margin without the derivative line", ["deriv"]),
                  ("revenue and margin without sales of purchased oil and gas", ["purch"]),
                  ("revenue and margin on production and other revenues only", ["divest", "deriv", "purch", "gom"])):
    f = copy.deepcopy(facts0)
    for p in f["prints"]:
        r = p["raw"]
        for k in keys:
            if f"{k}_m" in r:
                c, c0 = r[f"{k}_m"], r[f"{k}_prior_m"]
                r.update(rev_m=r["rev_m"] - c, rev_prior_m=r["rev_prior_m"] - c0)
                if k != "purch":                  # purchased volumes are resold at about their cost: the pre-tax line keeps them
                    r.update(pretax_m=r["pretax_m"] - c, pretax_prior_m=r["pretax_prior_m"] - c0)
                m, m0 = r["pretax_m"] / r["rev_m"] * 100, r["pretax_prior_m"] / r["rev_prior_m"] * 100
                p.update(sales_b=round(r["rev_m"] / 1000, 3), sales_pct=round((r["rev_m"] / r["rev_prior_m"] - 1) * 100, 1) + 0.0, pretax_margin=round(m, 2) + 0.0,
                         pretax_margin_prior=round(m0, 2) + 0.0, margin_bp=round((m - m0) * 100, 1) + 0.0)
    V[lab] = (f, engine0, None)
for a, b, lab in (("[0.20, 0.20,", "[0.40, 0.00,", "the cost signal out, its weight on production"), ("[0.20, 0.20,", "[0.00, 0.40,", "production out, its weight on the cost signal")):
    assert engine0.count(a) == 1
    V[lab] = (facts0, engine0.replace(a, b), None)
BB = 'BUYBACK           = _cagr(SHARES_HIST[_SY[-1]], SHARES_HIST[_SY[0]], _SY[-1] - _SY[0]) if len(_SY) > 1 else 0.0'
assert engine0.count(BB) == 1
V["no net buyback or dilution in BASE"] = (facts0, engine0.replace(BB, "BUYBACK           = 0.0"), None)
V["a five-year P/E window"] = (facts0, engine0, ("if d > minus_years(as_of, 10) and", "if d > minus_years(as_of, 5) and"))
# every data signal at its BEAR or XBULL value
for lab, vals in (("BEAR", ("-14.0", "35.0", "-70.0", "-99.0", "-8960.0")), ("XBULL", ("32.0", "-11.0", "98.0", "236.0", "5470.0"))):
    e = engine0
    i0, i1 = e.index("SIGNALS = ["), e.index("THEME_SIGNAL_NAME, \"/4\"")
    blk = e[i0:i1]
    keys = ['float(LATEST["boe_pct"])', 'float(LATEST["loe_pct"])', 'float(LATEST["sales_pct"])', 'float(LATEST["eps_pct"])',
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
    with multiprocessing.get_context("fork").Pool(4) as pool:
        for line in pool.imap(one, range(len(V))):
            print(line)
