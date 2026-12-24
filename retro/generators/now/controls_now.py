#!/usr/bin/env python3
"""Controls: alter one value of every dated fact a NOW model reads and rebuild every date (in memory, into a scratch folder). No model dated before
the fact's publication may change, and the first weekly date on or after it must (or the fact is inert, and is listed).

    python3 retro/generators/now/controls_now.py <scratch-out> [--part K/N] [--from 2018-01-01]     # --from: facts published from that day only
"""
import contextlib, copy, functools, glob, io, json, os, shutil, sys
REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
sys.path.insert(0, os.path.join(REPO, "retro"))
import build_now as B  # noqa: E402
B.retro_tool.chart = functools.lru_cache(None)(B.retro_tool.chart)                  # read once: the builder only reads them
B.retro_tool.load_taxonomy = functools.lru_cache(None)(B.retro_tool.load_taxonomy)
OUT = sys.argv[1]
K, N = (int(x) for x in (sys.argv[sys.argv.index("--part") + 1] if "--part" in sys.argv else "1/1").split("/"))
FROM = sys.argv[sys.argv.index("--from") + 1] if "--from" in sys.argv else ""
F0 = json.load(open(B.FACTS, encoding="utf-8"))
ENG = open(B.ENGINE, encoding="utf-8").read()
RAW, SPX = B.load_series("NOW"), B.load_series("^GSPC")
DATES = [d for d in B.dates_of("2008-01-01", B.LAST_BUILT, F0, RAW, SPX) if not B.gate(d, F0, RAW)]


def build_all(f, tag):
    out = os.path.join(OUT, tag)
    shutil.rmtree(out, ignore_errors=True)
    res = {}
    for d in DATES:
        with contextlib.redirect_stdout(io.StringIO()):
            B.build(d, f, RAW, SPX, ENG, out)
        res[d] = open(os.path.join(out, d, "model.py"), encoding="utf-8").read()
    shutil.rmtree(out, ignore_errors=True)
    return res


def rederive(p):
    p.update(B.derived(p["raw"]))


C = []
for i, p in enumerate(F0["prints"]):
    def alter(f, i=i):
        q = f["prints"][i]
        q["raw"].update(sub_k=q["raw"]["sub_k"] * 1.1, sales_k=q["raw"]["sales_k"] * 1.1)
        rederive(q)
    C.append((f"print {p['quarter']} revenue", p["published"], alter))
    if p.get("note"):
        def alter(f, i=i):
            f["prints"][i]["note"] += " ALTERED"
        C.append((f"print {p['quarter']} note", p["published"], alter))
    if p["raw"]["deferred_prior_k"]:
        def alter(f, i=i):
            f["prints"][i]["raw"]["deferred_k"] *= 1.1
            rederive(f["prints"][i])
        C.append((f"print {p['quarter']} deferred revenue", p["published"], alter))
    if p.get("fy_actual"):
        def alter(f, i=i):
            f["prints"][i]["fy_actual"]["revenue_usd_b"] *= 1.1
        C.append((f"print {p['quarter']} full-year revenue", p["published"], alter))
        def alter(f, i=i):
            f["prints"][i]["fy_actual"]["excluded_note"] += " ALTERED"
        if "excluded_note" in p["fy_actual"]:
            C.append((f"print {p['quarter']} full-year loss", p["published"], alter))
        else:
            def alter(f, i=i):
                f["prints"][i]["fy_actual"]["eps_gaap"] = round(f["prints"][i]["fy_actual"]["eps_gaap"] * 1.186, 2)      # 2020: $0.70
            C.append((f"print {p['quarter']} full-year EPS", p["published"], alter))
        if "restates" in p["fy_actual"]:
            def alter(f, i=i):
                f["prints"][i]["fy_actual"]["restates"]["revenue_usd_b"] *= 1.1
            C.append((f"print {p['quarter']} restated year", p["published"], alter))
    if p.get("no_outlook_quote"):
        def alter(f, i=i):
            f["prints"][i]["cc_sales_pct"] += 5
        C.append((f"print {p['quarter']} constant-currency growth", p["published"], alter))
for i, g in enumerate(F0["guides"]):
    if g.get("line"):
        def alter(f, i=i):
            f["guides"][i]["cc_growth_pct"] = [x + 5 for x in f["guides"][i]["cc_growth_pct"]]
        C.append((f"guide {g['quarter']}", g["published"], alter))
        def alter(f, i=i):
            f["guides"][i]["fy_sub_k"] = [x * 1.1 for x in f["guides"][i]["fy_sub_k"]]
        C.append((f"guide {g['quarter']} fiscal-year subscription revenue", g["published"], alter))
        def alter(f, i=i):
            f["guides"][i]["fy_gaap_margin_pct"] = [x + 3 for x in f["guides"][i]["fy_gaap_margin_pct"]]
        C.append((f"guide {g['quarter']} fiscal-year margin", g["published"], alter))
        continue
    def alter(f, i=i):
        f["guides"][i]["rev_k"] = [x * 1.1 for x in f["guides"][i]["rev_k"]]
        if "cc_growth_pct" in f["guides"][i]:
            f["guides"][i]["cc_growth_pct"] = [x + 5 for x in f["guides"][i]["cc_growth_pct"]]
    C.append((f"guide {g['quarter']}", g["published"], alter))
    def alter(f, i=i):
        f["guides"][i]["fy_rev_k"] = [x * 1.1 for x in f["guides"][i]["fy_rev_k"]]
    C.append((f"guide {g['quarter']} fiscal-year revenue", g["published"], alter))
for i, v in enumerate(F0["history_vintages"]):
    def alter(f, i=i):
        f["history_vintages"][i]["eps_normalized"]["2011"] = 0.09
    if "2011" in v["eps_normalized"]:
        C.append((f"vintage {v['fy_label']} fiscal 2011 EPS", v["published"], alter))
    def alter(f, i=i):
        y = max(f["history_vintages"][i]["revenue_usd_b"])
        f["history_vintages"][i]["revenue_usd_b"][y] *= 1.1
    C.append((f"vintage {v['fy_label']} last revenue", v["published"], alter))
    def alter(f, i=i):
        f["history_vintages"][i]["why"] = "ALTERED"
    C.append((f"vintage {v['fy_label']} words", v["published"], alter))
    if "2020" in v["eps_normalized"]:
        def alter(f, i=i):
            f["history_vintages"][i]["eps_normalized"]["2020"] = 0.70
        C.append((f"vintage {v['fy_label']} 2020 EPS", v["published"], alter))
    for y in [y for y in v["eps_normalized"] if y > "2020"]:
        def alter(f, i=i, y=y):
            f["history_vintages"][i]["eps_normalized"][y] *= 1.2
        C.append((f"vintage {v['fy_label']} {y} EPS", v["published"], alter))
    if "2023" in v["eps_excluded"]:
        def alter(f, i=i):
            f["history_vintages"][i]["eps_excluded"]["2023"] += " ALTERED"
        C.append((f"vintage {v['fy_label']} 2023 excluded", v["published"], alter))
    if "shares_sources" in v:
        def alter(f, i=i):
            y = max(f["history_vintages"][i]["diluted_shares_m"])
            f["history_vintages"][i]["diluted_shares_m"][y] *= 1.1
        C.append((f"vintage {v['fy_label']} last share count", v["published"], alter))
for i, e in enumerate(F0["events"]):
    def alter(f, i=i):
        f["events"][i]["risk_quote"] = "ALTERED"
    C.append((f"AI words of the {e['doc']}", e["published"], alter))
for i, b in enumerate(F0.get("buybacks", [])):
    def alter(f, i=i):
        f["buybacks"][i]["text"] += " ALTERED"
    C.append((f"repurchase statement of {b['published']}", b["published"], alter))
for i, x in enumerate(F0["splits"]):          # the approval is not read before the first day of trading on the new basis
    def alter(f, i=i):
        f["splits"][i]["ratio"] = 4
    C.append((f"the {x['label']} split", x["effective"], alter))
C = [c for c in C if c[1] >= FROM]
base = build_all(F0, f"base{K}")
for d, m in base.items():
    assert m == open(os.path.join(B.OUT, d, "model.py"), encoding="utf-8").read(), (d, "the stored model does not rebuild")
bad = inert = n = 0
for j, (name, pub, alter) in enumerate(C):
    if j % N != K - 1:
        continue
    n += 1
    f = copy.deepcopy(F0)
    alter(f)
    new = build_all(f, f"c{K}")
    ch = [d for d in DATES if new[d] != base[d]]
    first = next((d for d in DATES if d >= pub), None)
    early = [d for d in ch if d < pub]
    if early:
        bad += 1
        print("LEAK", name, pub, early[:3])
    if first not in ch:
        inert += 1
        print("first date unmoved:", name, pub, "first changed", ch[:1])
print(f"part {K}/{N}: {n} controls of {len(C)}, {bad} change an earlier date, {inert} do not move the first date on or after publication")
sys.exit(1 if bad else 0)
