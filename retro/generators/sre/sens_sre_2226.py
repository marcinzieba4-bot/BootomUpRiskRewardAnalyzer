#!/usr/bin/env python3
"""How far each SRE 2022-2026 judgement call moves the classes: rebuild the 258 dates with one encoding changed (in memory, into a
scratch folder) and classify offline with retro_tool's own classifier. No outcome is read.

    python3 retro/generators/sre/sens_sre_2226.py <scratch-out>
"""
import contextlib, copy, io, json, os, runpy, shutil, sys, types
REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
OUT = sys.argv[1]
sys.path.insert(0, os.path.join(REPO, "retro"))
import build_sre as B  # noqa: E402
import retro_tool as T  # noqa: E402
from build_acn import load_series, weekly_dates  # noqa: E402
facts0 = json.load(open(B.FACTS, encoding="utf-8"))
engine0 = open(B.ENGINE, encoding="utf-8").read()
raw, spx = load_series("SRE"), load_series("^GSPC")
dates = weekly_dates("2022-01-03", "2026-12-11", sorted(raw), facts0["prints"])
assert len(dates) == 258
tax = T.load_taxonomy()


def variant_module(old, new):
    """A copy of build_sre with one line of its source replaced (the module on disk is untouched)."""
    src = open(B.__file__, encoding="utf-8").read()
    assert src.count(old) == 1, old
    m = types.ModuleType("build_sre_variant")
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
json.dump(base, open(os.path.join(OUT, "main_sre_2226.json"), "w"), indent=0)
V = {}


def from_year(f, y0):
    """The history and the P/E window start with y0 (the years before it leave every vintage)."""
    for v in f["history_vintages"]:
        for k in ("eps_normalized", "revenue_usd_b", "diluted_shares_m", "fiscal_year_ends", "eps_sources", "eps_rows",
                  "revenue_sources", "shares_sources"):
            v[k] = {y: x for y, x in v[k].items() if int(y) >= y0}
        v["pe_window_start"] = max(v["pe_window_start"], f"{y0}-01-01")



g1 = lambda a, b: round((b / a - 1) * 100 + 0.0, 1) if a > 0 else round((b - a) / abs(a) * 100 + 0.0, 1)


def set_eps(p, e1, e0):
    p.update(eps_q=e1, eps_q_prior=e0, eps_pct=g1(e0, e1))



def diff_in(a, b, lo, hi):
    ds = [d for d in dates if lo <= d <= hi]
    ch = [d for d in ds if a[d][0] != b[d][0]]
    mv = {}
    for d in ch:
        k = f"{a[d][0]}->{b[d][0]}"
        mv[k] = mv.get(k, 0) + 1
    return len(ch), sum(a[d][1] != b[d][1] for d in ds), mv, (ch[0], ch[-1]) if ch else None


import re  # noqa: E402
NEW = lambda v: v["published"] >= "2022-01-01"
# 1. FY2021 kept at GAAP ($4.01: no exclusion by the one-off test)
f = copy.deepcopy(facts0)
for v in f["history_vintages"]:
    if NEW(v):
        v.pop("eps_excluded")
        v["eps_normalized"]["2021"] = 2.01 if v["published"] >= "2023-08-22" else 4.01
        v["eps_sources"]["2021"] = v["revenue_sources"]["2021"]
V["FY2021 kept at GAAP ($4.01, then $2.01 post-split)"] = (f, engine0, B, None)
# 2. the marks read as one-offs: the company's adjusted EPS for 2021-2025 in the history, the adjusted ranges as the guides, the prints
#    at the releases' adjusted EPS
ADJ_H = {"2021": (8.43, 4.215), "2022": (9.21, 4.605), "2023": (4.61, 4.61), "2024": (4.65, 4.65), "2025": (4.69, 4.69)}
ADJ_G = {"SE88": [8.10, 8.70], "SE89": [8.10, 8.70], "SE90": [8.70, 9.00], "SE93": [8.60, 9.20], "SE95": [8.60, 9.20], "SE96": [4.30, 4.60],
         "SE99": [4.60, 4.90], "SE100": [4.60, 4.90], "SE101": [4.60, 4.90], "SE104": [4.30, 4.70], "SE105": [4.30, 4.70],
         "SE106": [4.30, 4.70], "SE107": [4.30, 4.70], "SE110": [4.80, 5.30], "SE111": [4.80, 5.30], "SE112": [4.80, 5.30]}
f = copy.deepcopy(facts0)
for v in f["history_vintages"]:
    if NEW(v):
        v.pop("eps_excluded")
        post = v["published"] >= "2023-08-22"
        for y, (a, b) in ADJ_H.items():
            if y in v["revenue_usd_b"] and int(y) <= int(v["fy_label"][2:]) + 2000:
                v["eps_normalized"][y] = b if (post and y in ("2021", "2022")) else a
                v["eps_sources"][y] = v["revenue_sources"][y]
f["basis_statements"] = [b for b in f["basis_statements"] if b["fy"] < 2022]
for g in f["eps_guides"]:
    if g["source"] in ADJ_G and g["fy"] >= 2022:
        g["eps_guide"] = ADJ_G[g["source"]]
        g.pop("basis", None)
for p in f["prints"]:
    if NEW(p):
        m = re.search(r"\$(\d+\.\d\d) per diluted share,? compared to[^.]*?\$(\d+\.\d\d),? per diluted share", p["rows"]["eps_adj_unused"])
        e1, e0 = float(m.group(1)), float(m.group(2))
        p["raw"]["eps_adj"], p["raw"]["eps_adj_prior"] = e1, e0
        set_eps(p, e1, e0)
V["the marks read as one-offs (adjusted EPS for 2021-2025, adjusted ranges, adjusted quarters)"] = (f, engine0, B, None)
# 3. each year's range unused from its first filing (a basis statement dated to the year's first guide): no range as published
f = copy.deepcopy(facts0)
for fy in range(2022, 2027):
    g0 = min((g for g in f["eps_guides"] if g["fy"] == fy), key=lambda g: g["published"])
    for b in f["basis_statements"]:
        if b["fy"] == fy and g0["published"] < b["published"]:
            b.update(published=g0["published"], source=g0["source"], doc=g0["doc"])
f["basis_statements"].sort(key=lambda b: b["published"])
V["each year's range display only from its first filing (no range used as published)"] = (f, engine0, B, None)
# 4. 2019-2020 at GAAP from continuing operations ($6.13, $6.58) in the 2021-2025 vintages
f = copy.deepcopy(facts0)
for v in f["history_vintages"]:
    if NEW(v):
        for y, x in (("2019", 6.13), ("2020", 6.58)):
            if y in v["eps_normalized"]:
                v["eps_normalized"][y] = x
V["2019-2020 at GAAP from continuing operations"] = (f, engine0, B, None)
# 5. no EPS guide used: the last full year's EPS
f = copy.deepcopy(facts0)
f["eps_guides"] = [g for g in f["eps_guides"] if g["published"] < "2022-01-01"]
V["no EPS guide used from 2022 (the last full year's EPS)"] = (f, engine0, B, ("2022-02-25", dates[-1]))
# 6./7. every data signal at its BEAR or XBULL value
for lab, vals in (("BEAR", ("-46.0", "-58.0", "-57.0", "-1060.0", "-79.0")), ("XBULL", ("31.0", "28.0", "30.0", "850.0", "34.0"))):
    e = engine0
    i0, i1 = e.index("SIGNALS = ["), e.index("THEME_SIGNAL_NAME, \"/4\"")
    blk = e[i0:i1]
    for key, val in zip(('_f(LATEST["util_pct"])', '_f(LATEST["urev_pct"])', '_f(LATEST["sales_pct"])', '_f(LATEST["ptm_bp"])',
                         '_f(LATEST["eps_pct"])'), vals):
        assert key in blk
        blk = blk.replace(key, val)
    V[f"every data signal at its {lab} value"] = (facts0, e[:i0] + blk + e[i1:], B, None)
# 8. a five-year P/E window
mod = variant_module('    window = [d for d in days if d > minus_years(as_of, 10) and d >= h["pe_window_start"]]\n',
                     '    window = [d for d in days if d > minus_years(as_of, 5) and d >= h["pe_window_start"]]\n')
V["a five-year P/E window"] = (facts0, engine0, mod, None)
for name, (f, e, m, win) in V.items():
    r = classify_all(f, e, "v", m)
    c, t, mv, span = diff_in(base, r, *(win or (dates[0], dates[-1])))
    print(f"{name}: {c} classes, {t} tiers {mv} {span or ''}", flush=True)
