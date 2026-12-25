#!/usr/bin/env python3
"""How far each BIIB 2018-2021 judgement call moves the classes: rebuild the 209 dates with one encoding changed (in memory, into a scratch
folder) and classify offline with retro_tool's own classifier. No outcome is read.

    python3 retro/generators/biib/sens_biib_2018.py <scratch-out> [--part K/N]     # every N-th variant from the K-th beside the main case
"""
import contextlib, copy, io, json, os, re, runpy, shutil, sys, types
from concurrent.futures import ProcessPoolExecutor
REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
OUT = sys.argv[1]
sys.path.insert(0, os.path.join(REPO, "retro"))
import build_biib as B  # noqa: E402
import retro_tool as T  # noqa: E402
from build_acn import load_series, weekly_dates  # noqa: E402
facts0 = json.load(open(B.FACTS, encoding="utf-8"))
for _k in ("history_vintages", "prints", "guides", "company_actions", "company_names", "distributions"):         # the sheet may also hold later ranges
    facts0[_k] = [x for x in facts0[_k] if x["published"] < "2022-01-01"]
engine0 = open(B.ENGINE, encoding="utf-8").read()
raw, spx = load_series("BIIB"), load_series("^GSPC")
alldates = weekly_dates("2018-01-01", "2021-12-31", sorted(raw), facts0["prints"])
assert len(alldates) == 209
tax = T.load_taxonomy()
GAAP, SH = {}, {}
for _v in facts0["history_vintages"]:
    GAAP.update(_v["eps_normalized"])
    SH.update(_v["diluted_shares_m"])
NONGAAP = {"2007": 2.74, "2008": 3.66, "2009": 4.12, "2010": 5.15, "2011": 5.90, "2012": 6.53, "2013": 8.96, "2014": 13.83, "2015": 17.01, "2016": 20.22, "2017": 21.81, "2018": 26.20, "2019": 33.57,
          "2020": 33.70}         # as each Q4 release first printed it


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


def history(eps):
    """the same years with other EPS figures"""
    f = copy.deepcopy(facts0)
    for v in f["history_vintages"]:
        v["eps_normalized"] = {y: eps.get(y, x) for y, x in v["eps_normalized"].items()}
    for p in f["prints"]:
        if "fy_actual" in p:
            p["fy_actual"]["eps_normalized"] = eps.get(str(p["fy"]), p["fy_actual"]["eps_normalized"])
    return f


def without_2017():
    """FY2017 read as distorted: it leaves the history with its own days (the NKE FY2018 rule)"""
    f = copy.deepcopy(facts0)
    for v in f["history_vintages"]:
        if "2017" in v["eps_normalized"]:
            v["eps_normalized"].pop("2017"), v["eps_published"].pop("2017")
            v["eps_excluded"] = {"2017": "variant"}
    for p in f["prints"]:
        if p["quarter"] == "Q4 2017":
            p["fy_actual"]["excluded"] = "variant"
    return f


def guides(fn, base=None):
    f = copy.deepcopy(base or facts0)
    for g in f["guides"]:
        fn(g)
    return f


def ranges(g):
    if g["fy"] < 2017:                                    # no date of the range reads an earlier guide
        return
    v = [float(x) for x in re.findall(r"\$(\d+\.\d\d)", g["nongaap_quote"])]
    assert len(v) in (2, 4), g                            # an updated range repeats the earlier one after its own
    g["eps_guide"] = v[:2]
    g.pop("eps_nongaap_only", None)


def only_2021(g):
    """2021's non-GAAP range as the year's EPS on the GAAP history (two bases in one series)"""
    if "eps_nongaap_only" in g:
        g["eps_guide"] = g.pop("eps_nongaap_only")


def trailing(f):
    """2021 on the last four reported quarters' GAAP EPS at each release"""
    q = {p["quarter"]: p["eps_q"] for p in f["prints"]}
    order = [p["quarter"] for p in f["prints"]]
    for g in f["guides"]:
        if g.pop("eps_nongaap_only", None):
            k = order.index(g["doc"].replace(" release", ""))
            g["eps_guide"] = [round(sum(q[x] for x in order[k - 3:k + 1]), 2)] * 2
    return f


def without_one_offs():
    t = facts0["one_off_tests"]
    return history({y: round(t[y]["one_offs_after_tax_m"] / SH[y] + GAAP[y], 2) for y in map(str, range(2007, 2021))})


PX = "    px = {d: tuple(v * fx for v in hlc) for d, hlc in raw.items()}"
SPUN = PX + "\n    px = {d: tuple(v * (264.23 / 281.69 if d < '2017-02-02' <= as_of else 1) for v in hlc) for d, hlc in px.items()}      # the closes of 2017-02-01 and 02\n    _ = None"
TRIM = "    eps_hist = {int(k): v for k, v in h[\"eps_normalized\"].items()}\n"
TEN = "    for part in ('eps_normalized', 'revenue_usd_b', 'diluted_shares_m'):\n        h[part] = {k: v for k, v in h[part].items() if int(k) > max(reported(h)) - 10}\n" + TRIM
V = [("main", facts0, engine0, []),
     ("the company's non-GAAP EPS and ranges, 2021's included (from 2007)", guides(ranges, history(NONGAAP)), engine0, []),
     ("2021's non-GAAP range as that year's EPS, on the GAAP history", guides(only_2021), engine0, []),
     ("2021 on the last four quarters' GAAP EPS ($24.45, $19.06, $12.46, $10.22)", trailing(copy.deepcopy(facts0)), engine0, []),
     ("FY2017 out as distorted, with its own days", without_2017(), engine0, []),
     ("FY2017 without the tax reform charge ($11.92 + $5.51)", history({"2017": 17.43}), engine0, []),
     ("each year's GAAP EPS without its listed one-offs, after tax", without_one_offs(), engine0, []),
     ("no revenue guide used (the latest quarter's growth throughout)", guides(lambda g: (g.pop("rev_growth_guide", None), g.pop("rev_guide_usd_b", None))), engine0, []),
     ("ten years, not eleven, between a Q4 release and its 10-K", facts0, engine0, [(TRIM, TEN)]),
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
