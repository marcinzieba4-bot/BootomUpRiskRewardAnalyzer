#!/usr/bin/env python3
"""How far each KO 2018-2021 judgement call moves the classes: rebuild the 209 dates with one encoding changed (in memory, into a
scratch folder) and classify offline with retro_tool's own classifier. No outcome is read. Variants run in parallel processes.

    python3 retro/generators/ko/sens_ko_2018.py <scratch-out>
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
dates = weekly_dates("2018-01-01", "2021-12-31", sorted(raw), facts0["prints"])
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


def company_eps(f, years):
    """the company's EPS after items impacting comparability for `years`, in the vintages and the Q4 prints"""
    for v in f["history_vintages"]:
        for y in years:
            if y in v["eps_normalized"] and y in v.get("eps_company", {}):
                v["eps_normalized"][y], v["eps_sources"][y] = v["eps_company"][y], v["eps_company_sources"][y]
    for p in f["prints"]:
        a = p.get("fy_actual")
        if a and str(a["fy"]) in years:
            a["eps"] = a["eps_company"]
    return f


def fy17(f, eps=None):
    """2017 back in the history: GAAP as each filing reports it, or the figure(s) given"""
    for v in f["history_vintages"]:
        if "2017" in v["eps_excluded"]:
            g = v["eps_gaap"]["2017"]
            v["eps_normalized"]["2017"] = eps or g
            v["eps_sources"]["2017"] = v["eps_gaap_sources"]["2017"]
            v["eps_normalized"] = dict(sorted(v["eps_normalized"].items()))
            v["eps_basis"]["2017"], v["eps_excluded"] = "GAAP", {}
    for p in f["prints"]:
        a = p.get("fy_actual")
        if a and a.pop("excluded", None) and eps:
            a["eps"] = eps
    return f


def total_eps(f):
    """2018 with the discontinued operation: $1.50 from the Q4 2018 release"""
    for v in f["history_vintages"]:
        if v["eps_normalized"].get("2018") == 1.57:
            v["eps_normalized"]["2018"] = v["eps_gaap"]["2018"] = 1.50
    for p in f["prints"]:
        if p["quarter"] == "Q4 2018":
            p["fy_actual"]["eps"] = p["fy_actual"]["eps_gaap"] = 1.50
    return f


def no_guide(f):
    for g in f["guides"]:
        g.pop("revenue_guide", None), g.pop("revenue_fx", None)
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


def exfx(f, alt):
    for p in f["prints"]:
        if p["quarter"] in alt:
            p["sales_exfx_pct"] = p["raw"]["stated_exfx"] = alt[p["quarter"]]
    return f


def drop(f, days):
    f["history_vintages"] = [v for v in f["history_vintages"] if v["published"] not in days]
    return f


# organic revenue growth (acquisitions, divestitures, structural items, currency and, in 2018, accounting changes out), each release's own row
ORGANIC = {"Q3 2017": 4, "Q4 2017": 6, "Q1 2018": 5, "Q2 2018": 5, "Q3 2018": 6, "Q4 2018": 5, "Q1 2019": 6, "Q2 2019": 6, "Q3 2019": 5, "Q4 2019": 7, "Q1 2020": 0,
           "Q2 2020": -26, "Q3 2020": -6, "Q4 2020": -3, "Q1 2021": 6, "Q2 2021": 37, "Q3 2021": 14}
for p_ in facts0["prints"]:                        # each value is the last cell but one of the release's own row
    if p_["fy"] >= 2018 or p_["quarter"] == "Q4 2017":
        r_ = next(x for x in p_["rows"] if x.startswith("Consolidated |"))
        assert [c.strip().strip("()") for c in r_.split("|")][-2] == str(abs(ORGANIC[p_["quarter"]])), (p_["quarter"], r_)
# the outlooks' own figures by release date: organic revenue (midpoint; 'high single digits' has none), comparable EPS (midpoint, from its dollar base)
OUTLOOK = {"2018-02-16": (4, 1.91 * 1.09), "2018-04-24": (4, 1.91 * 1.09), "2018-07-25": (4, 1.91 * 1.09), "2018-10-30": (4, 1.91 * 1.09), "2019-02-14": (4, 2.08),
           "2019-04-23": (4, 2.08), "2019-07-23": (5, 2.08), "2019-10-18": (5, 2.08), "2020-01-30": (5, 2.25), "2021-07-21": (13, 1.95 * 1.14), "2021-10-27": (13.5, 1.95 * 1.16)}
GONE = 'as_of >= "2020-03-20"'                     # the 8-K that withdraws the outlook of 2020-01-30
QS = f"""    fwd = [{ {k: v[0] for k, v in OUTLOOK.items()} }.get(latest["published"] if not (latest["published"] == "2020-01-30" and {GONE}) else "", latest["sales_exfx_pct"])] * 2\n"""
Q18 = """    fwd = [{"2018-02-16": -11.5, "2018-04-24": -11.5, "2018-07-25": -11.5, "2018-10-30": -10}.get(latest["published"], latest["sales_exfx_pct"])] * 2\n"""
EPSG = '    gaap = h["eps_gaap"][str(last_fy)]\n'
EPSV = f'    eps_now = { {k: round(v[1], 4) for k, v in OUTLOOK.items()} }.get(latest["published"] if not (latest["published"] == "2020-01-30" and {GONE}) else "", eps_now)\n'
F = lambda: copy.deepcopy(facts0)   # noqa: E731
ALL = tuple(str(y) for y in range(2010, 2021))
CO = lambda: company_eps(fy17(F(), 1.91), ALL)     # noqa: E731
V["2017 in the history at GAAP ($0.27, then $0.29)"] = (fy17(F()), engine0, None)
V["2017 at $1.10, GAAP without the tax law's charge (derived)"] = (fy17(F(), 1.10), engine0, None)
V["2017 at the company's $1.91"] = (fy17(F(), 1.91), engine0, None)
V["the company's EPS after items for 2010-2020 instead of GAAP"] = (CO(), engine0, None)
V["2018 at $1.50, the discontinued operation in, from its first release"] = (total_eps(F()), engine0, None)
V["the quarters' operating margin after items"] = (margin_after_items(F()), engine0, None)
V["the 2019 revenue guide not used: the latest quarter's growth throughout"] = (no_guide(F()), engine0, None)
V["organic growth for every print, no revenue guide"] = (exfx(no_guide(F()), ORGANIC), engine0, None)
V["the numeric organic outlooks as revenue guides"] = (no_guide(F()), engine0, (FWD, QS))
V["2018's outlook components added up (-11.5%, then -10%) as revenue guides"] = (facts0, engine0, (FWD, Q18))
V["the comparable EPS outlooks as the current EPS"] = (facts0, engine0, (EPSG, EPSV + EPSG))
V["the company's EPS after items, its EPS outlooks and organic growth together"] = (exfx(no_guide(CO()), ORGANIC), engine0, (EPSG, EPSV + EPSG))
V["BASE on net revenue growth as reported, currency in, no revenue guide"] = (no_guide(F()), engine0, (FWD, '    fwd = [latest["sales_pct"]] * 2\n'))
V["BASE on unit case volume growth, no revenue guide"] = (no_guide(F()), engine0, (FWD, '    fwd = [latest["volume_pct"]] * 2\n'))
V["the four recasts not taken as vintages"] = (drop(F(), ("2018-04-04", "2019-04-01", "2019-06-28", "2019-09-20")), engine0, None)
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
