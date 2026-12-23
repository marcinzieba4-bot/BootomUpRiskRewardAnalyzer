#!/usr/bin/env python3
"""Controls for FER 2022-2026 (retro/README.md, "FER 2022-2026"). In memory and in a scratch folder; nothing on disk changes.

    python3 retro/generators/fer/controls_fer_2022.py --gate              # dating, the gate, the prices and the flexible dividend
    python3 retro/generators/fer/controls_fer_2022.py --part 1/4          # ... 4/4: one control per dated fact on the models

--gate: every document is dated by its registration (after the 17:30 end of the session: the next FER.MC trading day); each full year made
ordinary, or removed, changes the gate from its own publication on and never before; Cintra's closes change nothing; Yahoo's dividends of
the range are the company's own amounts on its own ex-dates, but for one that Yahoo lists net of the Dutch withholding tax.
Models: one value of each dated fact altered; no model dated before the fact's publication may change, and the first weekly date on or after
it must. A later fact can stand in front of a changed one, or a fact can fall where no weekly date reads it (reported as inert).
"""
import argparse
import contextlib
import copy
import datetime as dt
import io
import json
import os
import re
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.abspath(os.path.join(HERE, "..", "..")))
import build_fer as B  # noqa: E402

ap = argparse.ArgumentParser()
ap.add_argument("--gate", action="store_true")
ap.add_argument("--part", default="1/1")
ap.add_argument("--after", type=int, default=6, help="dates rebuilt from the fact's publication on (every date before it always is)")
a = ap.parse_args()
with open(B.FACTS, encoding="utf-8") as fh:
    F = json.load(fh)
DAYS, PX = B.market()
WEEKS = B.weeks(*B.GATE_RANGES[3], DAYS, F)
upto = lambda d, px=PX: {k: c for k, c in px.items() if k <= d}
verdicts = lambda f, px=PX, w=WEEKS: {d: B.gate(d, f, upto(d, px)) for d in w}
ok = n = inert = 0


def check(name, good):
    global ok, n
    n += 1
    ok += bool(good)
    print(("ok    " if good else "FAIL  ") + name)


if a.gate:
    BASE = verdicts(F)
    built = [d for d in WEEKS if not BASE[d]]
    check(f"{len(WEEKS)} weekly dates, {len(built)} pass, {built[0]} to {built[-1]}", (len(WEEKS), len(built), built[0]) == (259, 259, "2022-01-07"))
    bad = []
    for k, s in F["sources"].items():
        if int(k[2:]) < 104:
            continue
        m = re.search(r"registered with the CNMV (\d{4}-\d\d-\d\d) (\d\d:\d\d)", s["release_time"])
        if m:
            late = m[2] > "17:30" or m[1] not in DAYS
            want = min(d for d in DAYS if (d > m[1] if late else d >= m[1]))
        else:
            want = min(d for d in DAYS if d > max(re.findall(r"\d{4}-\d\d-\d\d", s["release_time"])))
        if want != s["published"]:
            bad.append((k, s["release_time"], s["published"], want))
    check(f"each of the {len(F['sources']) - 103} new documents counts from the first close after its registration {bad or ''}", not bad)
    for i, p in enumerate(F["prints"]):
        if not p.get("fy_actual") or p["fy"] < 2021:
            continue
        g = copy.deepcopy(F)
        x = g["prints"][i]["fy_actual"]
        clean = dict(benefits_m=0, charges_m=0, income_without_benefits_m=x["net_income_m"], kept=True)
        x.update(one_off_test=clean, release_test=clean)
        v = verdicts(g)
        check(f"FY{p['fy']} made ordinary: no verdict before {p['published']} moves", all(v[d] == BASE[d] for d in WEEKS if d < p["published"]))
        g = copy.deepcopy(F)
        x = g["prints"][i]["fy_actual"]
        fail = dict(benefits_m=9.0, charges_m=0, income_without_benefits_m=1.0, kept=False)
        x.update(one_off_test=fail, release_test=fail)
        v = verdicts(g)
        check(f"FY{p['fy']} made to fail: no verdict before {p['published']} moves; " + (f"{sum(1 for d in WEEKS if v[d])} dates refused"),
              all(v[d] == BASE[d] for d in WEEKS if d < p["published"]))
    real = B.retro_tool.chart
    poisoned = copy.deepcopy(real(B.SYMBOL))
    off, q = poisoned["meta"]["gmtoffset"], poisoned["indicators"]["quote"][0]
    for i, t in enumerate(poisoned["timestamp"]):
        if dt.datetime.fromtimestamp(t + off, dt.timezone.utc).date().isoformat() < B.LISTING:
            for f in ("close", "high", "low"):
                q[f][i] = q[f][i] and q[f][i] * 1000
    s0 = B.series()
    B.retro_tool.chart = lambda s: poisoned
    import build_acn
    keep, build_acn.retro_tool.chart = build_acn.retro_tool.chart, lambda s: poisoned
    same = B.series() == s0 and B.market()[1] == PX
    B.retro_tool.chart = build_acn.retro_tool.chart = real
    check("Cintra's prices times 1000: the same series is read", same)
    y = {dt.datetime.fromtimestamp(v["date"] + off, dt.timezone.utc).date().isoformat(): v["amount"] for v in real(B.SYMBOL)["events"]["dividends"].values()}
    y = {d: v for d, v in y.items() if B.GATE_RANGES[3][0] <= d <= B.GATE_RANGES[3][1]}
    own = {d["ex_date"]: d["amount"] for d in F["dividends"] if d["ex_date"] >= B.GATE_RANGES[3][0]}
    off_by = {d: (v, own.get(d)) for d, v in y.items() if v != own.get(d)}
    check(f"Yahoo's {len(y)} dividends of 2022-2026 are the company's own amounts on its own ex-dates, but for {off_by}: 85% of the gross amount",
          set(y) == set(own) and set(off_by) == {"2023-07-05"} and abs(0.85 * own["2023-07-05"] - y["2023-07-05"]) < 0.0005)
    print(f"{ok}/{n} gate controls")
    sys.exit(0 if ok == n else 1)

part, parts = (int(x) for x in a.part.split("/"))
with open(B.ENGINE, encoding="utf-8") as fh:
    ENGINE = fh.read()
RAW, SPX = B.series(), B.load_series("^GSPC")
DATES = [d for d in WEEKS if not B.gate(d, F, upto(d))]


def models(facts, dates):
    out = {}
    with tempfile.TemporaryDirectory() as tmp:
        for x in dates:
            try:
                with contextlib.redirect_stdout(io.StringIO()):
                    B.build(x, facts, RAW, SPX, ENGINE, tmp)
                with open(os.path.join(tmp, x, "model.py"), encoding="utf-8") as fh:
                    out[x] = fh.read()
            except (AssertionError, SystemExit) as e:      # an altered fact may trip a builder check: a change from that date on
                out[x] = f"refused: {e}"
    return out


BASE = models(F, DATES)
ctl = []


def control(name, published, change):
    ctl.append((name, published, change))


for i, p in enumerate(F["prints"]):
    if "raw" not in p:
        continue
    for f, new in (("sales_ytd", [1.1, 1]), ("rbe_ytd", [1.1, 1]), ("re_ytd", [1.1, 1]), ("np_ytd", [1.5, 1])):
        if p["raw"][f] is None:
            control(f"{p['quarter']} {f}, where the report prints none", p["published"], lambda x, i=i, f=f: (x["prints"][i]["raw"].update({f: [7.0, 7.0]}), x["prints"][i]["raw"].get("before", {}).update(np_ytd=[1.0, 1.0])))
            continue
        control(f"{p['quarter']} {f}", p["published"], lambda x, i=i, f=f: x["prints"][i]["raw"][f].__setitem__(0, x["prints"][i]["raw"][f][0] * 1.1))
    control(f"{p['quarter']} order_book", p["published"], lambda x, i=i: x["prints"][i]["raw"].update(order_book=1.0))
    for f in ("traffic_pct", "comparable_pct"):
        if p["raw"][f] is not None:
            control(f"{p['quarter']} {f}", p["published"], lambda x, i=i, f=f: x["prints"][i]["raw"].update({f: -55.5}))
    if p.get("accounts_later"):
        control(f"{p['quarter']} like-for-like in the accounts", p["accounts_later"]["published"], lambda x, i=i: x["prints"][i]["accounts_later"].update(comparable_pct=-55.5))
    if p.get("also_sources"):
        control(f"{p['quarter']} the day's other documents", p["published"], lambda x, i=i: x["prints"][i].update(also_sources=["FR1"]))
    if p.get("fy_actual", {}).get("restates_revenue"):
        control(f"{p['quarter']} the year before restated", p["published"], lambda x, i=i: x["prints"][i]["fy_actual"].update(restates_revenue={"2017": 1.0}))
        control(f"{p['quarter']} segments", p["published"], lambda x, i=i: x["prints"][i]["fy_actual"].update(groups=[["ALTERED", 1, 1]]))
    if p.get("fy_actual"):
        control(f"{p['quarter']} full-year sales", p["published"], lambda x, i=i: x["prints"][i]["fy_actual"].update(revenue_m=1.0))
        control(f"{p['quarter']} full year's words", p["published"], lambda x, i=i: x["prints"][i]["fy_actual"].update(excluded_note="ALTERED", excluded_note_release="ALTERED"))
for i, v in enumerate(F["history_vintages"]):
    if v["eps_normalized"]:
        for f, new in (("eps_normalized", {"2017": 0.66}), ("net_cash_b", 99.0), ("why_quotes", ["ALTERED"]), ("groups", [["ALTERED", 1, 1]]), ("business", "ALTERED")):
            control(f"{v['kind']} {f}", v["published"], lambda x, i=i, f=f, new=new: x["history_vintages"][i].update({f: new}))
        control(f"{v['kind']} shares", v["published"], lambda x, i=i, v=v: x["history_vintages"][i]["shares_m"].update({max(v["shares_m"]): 600.0}))
for k, f, new in (("dividends", "annual", 9.99), ("buyback_programs", "text", "ALTERED"), ("notes", "text", "ALTERED"), ("theme_reads", "reading", "ALTERED"), ("company_names", "name", "ALTERED"),
                  ("company_names", "isin", "ALTERED"), ("stakes", "text", "ALTERED"), ("dividends", "amount", 9.99)):
    live = {t: v["live_from"] for t, v in B.retro_tool.load_taxonomy()["themes"].items()}
    for i, e in enumerate(F[k]):
        if e[f] is not None:
            control(f"{k} {e['source']} {e.get('theme', '')}", max(e["published"], live.get(e.get("theme"), "")), lambda x, k=k, i=i, f=f, new=new: x[k][i].update({f: new}))
ctl = [c for c in ctl if c[1] >= B.GATE_RANGES[3][0]]           # the facts of this range
for name, published, change in ctl[part - 1::parts]:
    g = copy.deepcopy(F)
    change(g)
    dates = [d for d in DATES if d < published] + [d for d in DATES if d >= published][:a.after]
    m = models(g, dates)
    early = [d for d in dates if d < published and m[d] != BASE[d]]
    first = next((d for d in DATES if d >= published), None)
    hit = first and m[first] != BASE[first]
    if not hit and not early:
        inert += 1
        print(f"inert {name} ({published})")
        continue
    check(f"{name} ({published}): {len(early)} earlier dates change, first date {first} changes", not early)
print(f"part {a.part}: {ok}/{n} controls change only dates on or after their publication, {inert} inert")
sys.exit(0 if ok == n else 1)
