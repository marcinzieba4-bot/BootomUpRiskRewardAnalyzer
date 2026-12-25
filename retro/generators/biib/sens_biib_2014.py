#!/usr/bin/env python3
"""How far each BIIB 2014-2017 judgement call moves the classes: rebuild the 208 dates with one encoding changed (in memory, into a scratch
folder) and classify offline with retro_tool's own classifier. No outcome is read.

    python3 retro/generators/biib/sens_biib_2014.py <scratch-out> [--part K/N]     # every N-th variant from the K-th beside the main case
"""
import contextlib, copy, io, json, os, runpy, shutil, sys, types
from concurrent.futures import ProcessPoolExecutor
REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
OUT = sys.argv[1]
sys.path.insert(0, os.path.join(REPO, "retro"))
import build_biib as B  # noqa: E402
import retro_tool as T  # noqa: E402
from build_acn import load_series, weekly_dates  # noqa: E402
facts0 = json.load(open(B.FACTS, encoding="utf-8"))
for _k in ("history_vintages", "prints", "guides", "company_actions", "company_names", "distributions"):         # the sheet may also hold later ranges
    facts0[_k] = [x for x in facts0[_k] if x["published"] < "2018-01-01"]
engine0 = open(B.ENGINE, encoding="utf-8").read()
raw, spx = load_series("BIIB"), load_series("^GSPC")
alldates = weekly_dates("2014-01-06", "2017-12-31", sorted(raw), facts0["prints"])
assert len(alldates) == 208
tax = T.load_taxonomy()
V9 = facts0["history_vintages"][-1]
REV = {"2004": 2.211562, "2005": 2.4225, "2006": 2.683049, **V9["revenue_usd_b"]}
SH = {"2004": 343.475, "2005": 346.163, "2006": 345.281, **V9["diluted_shares_m"]}
GAAP = {"2004": 0.07, "2005": 0.47, "2006": 0.63, **V9["eps_normalized"]}
NONGAAP = {"2004": 1.40, "2005": 1.57, "2006": 2.25, "2007": 2.74, "2008": 3.66, "2009": 4.12, "2010": 5.15, "2011": 5.90, "2012": 6.53, "2013": 8.96, "2014": 13.83, "2015": 17.01,
          "2016": 20.22}


def module(pairs):
    """A copy of build_biib with passages of its source replaced (the module on disk is untouched)."""
    src = open(B.__file__, encoding="utf-8").read()
    for old, new in pairs:
        assert src.count(old) == 1, old
        src = src.replace(old, new)
    m = types.ModuleType("build_biib_variant")
    m.__file__ = B.__file__
    exec(compile(src, B.__file__, "exec"), m.__dict__)
    return m


def classify_all(job):
    name, facts, engine, pairs, k = job
    out, mod, res = os.path.join(OUT, f"w{k}"), module(pairs), {}
    shutil.rmtree(out, ignore_errors=True)
    for d in alldates:
        buf = io.StringIO()
        with contextlib.redirect_stdout(io.StringIO()):
            mod.build(d, facts, raw, spx, engine, out)
        with contextlib.redirect_stdout(buf):
            g = runpy.run_path(os.path.join(out, d, "model.py"), run_name="__retro__")
        q = T.retro_classify(dict(g["RESULT"], report=buf.getvalue()), g["PIT_PROFILE"], tax)
        res[d] = (q["price_state"], g["RESULT"]["signal_short"])
    shutil.rmtree(out, ignore_errors=True)
    return name, res


def history(eps, y0, wide=False):
    """The history from y0 with the given EPS; wide: revenue and shares alone go back to y0. Ten years at most."""
    f = copy.deepcopy(facts0)
    for v in f["history_vintages"][1:]:
        last = 2000 + int(v["fy_label"][2:])
        ys = [str(y) for y in range(max(y0, last - 9), last + 1)]
        if ys[0] == "2007":                            # the ten years no longer reach the kept year: the vintage is the main case's, EPS aside
            v.update(eps_normalized={y: eps[y] for y in ys} if not wide else v["eps_normalized"])
            continue
        if not wide:
            v.update(eps_normalized={y: eps[y] for y in ys}, eps_first_excluded={str(int(ys[0]) - 1): "variant"}, pe_window_start=f"{ys[0]}-01-01",
                     eps_published={y: v["published"] for y in ys})
        v.update(revenue_usd_b={y: REV[y] for y in ys}, diluted_shares_m={y: SH[y] for y in ys}, shares_published={y: v["published"] for y in ys})
    for p in f["prints"]:
        if "fy_actual" in p and not wide:
            p["fy_actual"]["eps_normalized"] = eps[str(p["fy"])]
    return f


def guides(fn, base=None):
    f = copy.deepcopy(base or facts0)
    for g in f["guides"]:
        fn(g)
    return f


def adjusted(y0=2004):
    """the company's non-GAAP EPS from 2004 and its non-GAAP ranges, floors as floors"""
    f = history(NONGAAP, y0)
    for g in f["guides"]:
        if "eps_guide" in g and g["fy"] >= 2009:
            v = [float(x) for x in __import__("re").findall(r"\$(\d+\.\d\d)", g["nongaap_quote"])]
            assert len(v) in (2, 4), g                    # the release of July 2017 repeats the earlier range after its own
            g["eps_guide"] = v[:2]
    return f


def like_for_like(g):
    """the 2017 guides on FY16's revenues without eleven of the twelve months of ALPROLIX and ELOCTATE ($846.9M, FY2016 10-K; spread evenly)"""
    if g.get("basis_note"):
        lo, hi = g.pop("rev_guide_usd_b")
        base = g["prior_revenue_m"] - 846.9 * 11 / 12
        g["rev_growth_guide"] = [round((x * 1000 / base - 1) * 100, 1) for x in (lo, hi)]


def without_one_offs():
    f = copy.deepcopy(facts0)
    new = {y: round(facts0["one_off_tests"][y]["one_offs_after_tax_m"] / SH[y] + GAAP[y], 2) for y in map(str, range(2007, 2017))}
    for v in f["history_vintages"]:
        v["eps_normalized"] = {y: new[y] for y in v["eps_normalized"]}
    for p in f["prints"]:
        if "fy_actual" in p:
            p["fy_actual"]["eps_normalized"] = new[str(p["fy"])]
    return f


PX = "    px = {d: tuple(v * fx for v in hlc) for d, hlc in raw.items()}"
SPUN = PX + "\n    px = {d: tuple(v * (264.23 / 281.69 if d < '2017-02-02' <= as_of else 1) for v in hlc) for d, hlc in px.items()}      # the closes of 2017-02-01 and 02\n    _ = None"
V = [("main", facts0, engine0, []),
     ("2006 kept at GAAP $0.63 (while the ten years hold it)", history(GAAP, 2006), engine0, []),
     ("2005 and 2006 kept at GAAP", history(GAAP, 2005), engine0, []),
     ("2004, 2005 and 2006 kept at GAAP", history(GAAP, 2004), engine0, []),
     ("the company's non-GAAP EPS and ranges (from 2004)", adjusted(), engine0, []),
     ("the company's non-GAAP EPS and ranges (from 2007)", adjusted(2007), engine0, []),
     ("each year's GAAP EPS without its listed one-offs, after tax", without_one_offs(), engine0, []),
     ("revenue and share history from 2004, EPS from 2007", history(GAAP, 2004, wide=True), engine0, []),
     ("no revenue guide used (the latest quarter's growth throughout)", guides(lambda g: (g.pop("rev_growth_guide", None), g.pop("rev_guide_usd_b", None))), engine0, []),
     ("the 2017 guides like for like, FY16 without eleven months of hemophilia", guides(like_for_like), engine0, []),
     ("closes before the distribution scaled to the share without Bioverativ", facts0, engine0, [(PX, SPUN)]),
     ("no net buyback term", facts0, engine0.replace("BUYBACK           = _cagr(", "BUYBACK           = 0 * _cagr("), [])]
assert V[-1][2] != engine0
KEYS = ('float(LATEST["product_pct"])', 'float(LATEST["jv_pct"])', 'float(LATEST["sales_pct"])', 'float(LATEST["gross_margin_bp"])',
        'round((FY_MARGIN_BASE - PREV_FY_MARGIN) * 100, 1) if MARGIN_GUIDED else float(LATEST["pretax_margin_bp"])')
for lab, i in (("BEAR", 0), ("BASE", 1), ("BULL", 2), ("XBULL", 3)):
    i0, i1 = engine0.index("SIGNALS = ["), engine0.index('(THEME_SIGNAL_NAME, "/4"')
    blk = engine0[i0:i1]
    for key, val in zip(KEYS, [float(t[i]) for t in B.ENGINE_THRESHOLDS.values()]):
        assert blk.count(key) == 1, key
        blk = blk.replace(key, str(val))
    V.append((f"every data signal at its {lab} value", facts0, engine0[:i0] + blk + engine0[i1:], []))

if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    with ProcessPoolExecutor(min(4, os.cpu_count() or 1)) as ex:
        base = None
        K, N = map(int, sys.argv[3].split("/")) if len(sys.argv) > 3 else (0, 1)
        for name, r in ex.map(classify_all, [(*v, k) for k, v in enumerate(V) if k == 0 or k % N == K]):
            if base is None:
                base, cnt = r, {}
                for s in r.values():
                    cnt[s] = cnt.get(s, 0) + 1
                print("main:", len(r), "dates", cnt, flush=True)
                continue
            mv = {}
            for d in base:
                if base[d][0] != r[d][0]:
                    mv.setdefault(f"{base[d][0]}->{r[d][0]}", []).append(d)
            print(f"{name}: {sum(map(len, mv.values()))} classes, {sum(base[d][1] != r[d][1] for d in base)} tiers "
                  + str({k: (len(x), x[0], x[-1]) for k, x in mv.items()}), flush=True)
