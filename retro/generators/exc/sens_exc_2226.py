#!/usr/bin/env python3
"""How far each EXC 2022-2026 judgement call moves the classes: rebuild the 258 dates of 2022-01-07 to 2026-12-11 with one encoding
changed (in memory, into a scratch folder) and classify offline with retro_tool's own classifier. No outcome is read.

    python3 retro/generators/exc/sens_exc_2226.py <scratch-out>

The alternative figures are the filings' own (each printed beside a value gen_exc_2226.py reads): the adjusted (non-GAAP) operating EPS
of 2021 with Generation (the FY2021 10-K: 2.82), of 2019-2021 from continuing operations (the 8-K of 2022-06-30: 1.60, 1.49, 1.83), of
2022 and 2023 (the FY2022 and FY2023 10-Ks: 2.27, 2.38); GAAP 2024 and 2025 (2.45, 2.73: the FY2024 and FY2025 10-Ks' statements).
"""
import contextlib, copy, io, json, os, runpy, shutil, sys, types
REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
OUT = sys.argv[1]
sys.path.insert(0, os.path.join(REPO, "retro"))
import build_exc as B  # noqa: E402
import retro_tool as T  # noqa: E402
from build_acn import load_series, weekly_dates  # noqa: E402
facts0 = json.load(open(B.FACTS, encoding="utf-8"))
engine0 = open(B.ENGINE, encoding="utf-8").read()
engine2 = open(B.ENGINE2, encoding="utf-8").read()
raw, spx = load_series("EXC"), load_series("^GSPC")
dates = weekly_dates("2022-01-03", "2026-12-11", sorted(raw), facts0["prints"])
assert len(dates) == 258, len(dates)
tax = T.load_taxonomy()


def variant_lines(pairs):
    """A copy of build_exc with several lines of its source replaced (the module on disk is untouched)."""
    src = open(B.__file__, encoding="utf-8").read()
    for old, new in pairs:
        assert src.count(old) == 1, old
        src = src.replace(old, new)
    m = types.ModuleType("build_exc_variant")
    m.__file__ = B.__file__
    exec(compile(src, B.__file__, "exec"), m.__dict__)
    return m


def classify_all(facts, engines, tag, mod=B):
    e0, e2 = engines
    mod._ENGINE2 = e2                         # the post-distribution engine the module swaps in
    out = os.path.join(OUT, tag)
    shutil.rmtree(out, ignore_errors=True)
    res = {}
    for d in dates:
        with contextlib.redirect_stdout(io.StringIO()):
            mod.build(d, facts, raw, spx, e0, out)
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


E = (engine0, engine2)
base = classify_all(facts0, E, "main")
cnt, tiers, by_year = {}, {}, {}
for d in dates:
    cnt[base[d][0]] = cnt.get(base[d][0], 0) + 1
    tiers[base[d][1]] = tiers.get(base[d][1], 0) + 1
    by_year.setdefault(d[:4], {}).setdefault(base[d][0], 0)
    by_year[d[:4]][base[d][0]] += 1
print("main:", cnt, tiers)
print("by year:", by_year)
json.dump(base, open(os.path.join(OUT, "main_exc_2226.json"), "w"), indent=0)
V = {}
WIN_LINE = ('    window = [d for d in days if d > minus_years(as_of, 10) and d >= h["pe_window_start"] and fiscal_year(d) not in gaps]\n')
NEW = lambda v: v["published"] >= "2022-01-01"


def set_years(f, vals, kinds=None):
    for v in f["history_vintages"]:
        if NEW(v):
            for y, x in vals.items():
                if y in v["eps_normalized"] and (kinds is None or kinds(v, y)):
                    v["eps_normalized"][y] = v["eps_gaap"][y] = x


# 1. GAAP throughout: FY2024 and FY2025 at GAAP and the 2024-2026 ranges display only (the last full year's GAAP EPS stands)
f = copy.deepcopy(facts0)
set_years(f, {"2024": 2.45, "2025": 2.73})
for g in f["eps_guides"]:
    if g["basis"] == "adjusted_oneoff":
        g["basis"] = "adjusted"
        g.pop("gaap_quote", None)
for p in f["prints"]:
    p.pop("eps_basis", None)
    if NEW(p):
        r = p["raw"]
        p.update(eps_q=r["eps_q"], eps_q_prior=r["eps_q_prior"], eps_pct=B.g1(r["eps_q_prior"], r["eps_q"]))
V["GAAP throughout (2024-2025 GAAP, the 2024-2026 ranges display only, the prints GAAP)"] = (f, E, B)
# 2. only the 2024-2026 ranges display only (the history as decided)
f = copy.deepcopy(facts0)
for g in f["eps_guides"]:
    if g["basis"] == "adjusted_oneoff":
        g["basis"] = "adjusted"
        g.pop("gaap_quote", None)
V["the 2024-2026 adjusted ranges display only"] = (f, E, B)
# 3. the company's adjusted (non-GAAP) operating EPS throughout: 2019-2023 and every 2022-2023 range as the field
f = copy.deepcopy(facts0)
for v in f["history_vintages"]:
    if NEW(v):
        adj = ({"2021": 2.82} if v["published"] == "2022-02-25" else {"2019": 1.60, "2020": 1.49, "2021": 1.83})
        adj.update({"2022": 2.27, "2023": 2.38})
        for y, x in adj.items():
            if y in v["eps_normalized"] and not (v["published"] == "2022-02-25" and y in ("2019", "2020")):
                v["eps_normalized"][y] = v["eps_gaap"][y] = x
for g in f["eps_guides"]:
    if g["basis"] == "adjusted" and g["published"] >= "2022-01-01":
        g["basis"] = "adjusted_oneoff"
V["adjusted (non-GAAP) operating EPS throughout (2019-2023 and the 2022-2023 ranges)"] = (f, E, B)
# 4. the 2022-2023 adjusted ranges as the field on the GAAP history (a mixed basis)
f = copy.deepcopy(facts0)
for g in f["eps_guides"]:
    if g["basis"] == "adjusted" and g["published"] >= "2022-01-01":
        g["basis"] = "adjusted_oneoff"
V["the 2022-2023 adjusted ranges as the field"] = (f, E, B)
# 5. FY2021 with Generation excluded as distorted (the closest test: $1.74 against $3.37 without its listed one-offs, 52%)
f = copy.deepcopy(facts0)
for v in f["history_vintages"]:
    if v["published"] == "2022-02-25":
        v["eps_excluded"]["2021"] = "PLANTED for the sensitivity: excluded"
V["FY2021 with Generation excluded (the FY2021 10-K vintage)"] = (f, E, B)
# 6. the continuing-operations recast in force from the FY2021 10-K's date (as if Generation left the history with the distribution)
f = copy.deepcopy(facts0)
vs = f["history_vintages"]
i10k = next(i for i, v in enumerate(vs) if v["published"] == "2022-02-25")
rec = copy.deepcopy(vs[i10k + 1])
rec["published"] = "2022-02-25"
rec["sources"] = ["EX91"] + rec["sources"][1:]      # dated as the 10-K (the recast's figures, the sensitivity's premise)
vs[i10k] = rec
V["the continuing-operations history from the FY2021 10-K's date"] = (f, E, B)
# 7. the history and the P/E window from 2019 (the continuing-operations years only) from the recast
f = copy.deepcopy(facts0)
for v in f["history_vintages"]:
    if v["published"] >= "2022-07-01":
        for k in ("eps_normalized", "eps_gaap", "revenue_usd_b", "diluted_shares_m"):
            v[k] = {y: x for y, x in v[k].items() if int(y) >= 2019}
        v["eps_excluded"] = {}
        v["pe_window_start"] = "2019-01-01"
V["the history and window from 2019 once Generation leaves it"] = (f, E, B)
# 8. the distribution read as a split (Yahoo's adjusted prices for the window's days before it)
mod8 = variant_lines([('px = {d: (tuple(v * yahoo[x["effective"]] for v in hlc) if d < x["effective"] else hlc) for d, hlc in px.items()}',
                       'px = px')])
V["the distribution read as a split"] = (facts0, E, mod8)
# 9. a five-year P/E window
mod9 = variant_lines([(WIN_LINE, WIN_LINE.replace("minus_years(as_of, 10)", "minus_years(as_of, 5)"))])
V["a five-year P/E window"] = (facts0, E, mod9)


# 10./11. every data signal at its BEAR or XBULL value (nuclear only where reported: n/r stays n/r after the distribution)
def sig_engine(e, vals, nuc=True):
    i0, i1 = e.index("SIGNALS = ["), e.index("THEME_SIGNAL_NAME, \"/4\"")
    blk = e[i0:i1]
    keys = ('_f(LATEST["nuc_pct"])', '_f(LATEST["dlv_pct"])', '_f(LATEST["sales_pct"])', '_f(LATEST["opm_bp"])', '_f(LATEST["eps_pct"])')
    for key, val in list(zip(keys, vals))[0 if nuc else 1:]:
        assert key in blk
        blk = blk.replace(key, val)
    return e[:i0] + blk + e[i1:]


for lab, vals in (("BEAR", ("-3.0", "-5.0", "-15.0", "-1380.0", "-116.0")), ("XBULL", ("16.0", "5.0", "9.0", "890.0", "105.0"))):
    V[f"every data signal at its {lab} value"] = (facts0, (sig_engine(engine0, vals), sig_engine(engine2, vals, nuc=False)), B)
for name, (f, e, m) in V.items():
    r = classify_all(f, e, "v", m)
    c, t, mv, span = diff(base, r)
    print(f"{name}: {c} classes, {t} tiers {mv} {span or ''}", flush=True)
B._ENGINE2 = engine2
