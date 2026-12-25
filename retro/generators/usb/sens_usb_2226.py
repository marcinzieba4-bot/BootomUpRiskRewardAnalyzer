#!/usr/bin/env python3
"""How far each USB 2022-2026 judgement call moves the classes: rebuild the dates with one encoding changed (in memory,
into a scratch folder) and classify offline with retro_tool's own classifier. No outcome is read.

    python3 retro/generators/usb/sens_usb_2226.py <scratch-out>

The encodings tried are USB's own (retro/README.md, "USB"); copy the pattern, not the cases, for another ticker.
"""
import contextlib
import copy
import io
import json
import multiprocessing
import os
import runpy
import shutil
import sys

REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
OUT = sys.argv[1]
sys.path.insert(0, os.path.join(REPO, "retro"))
import build_usb as B  # noqa: E402
import retro_tool as T  # noqa: E402
from build_acn import load_series, weekly_dates  # noqa: E402

facts0 = json.load(open(B.FACTS, encoding="utf-8"))
engine0 = open(B.ENGINE, encoding="utf-8").read()
raw, spx = load_series("USB"), load_series("^GSPC")
dates = weekly_dates("2022-01-03", "2026-12-18", sorted(raw), facts0["prints"])
assert len(dates) == 259
tax = T.load_taxonomy()
CHECK0 = B.check_print


def classify_all(facts, engine, tag, check=True):
    out = os.path.join(OUT, tag)
    shutil.rmtree(out, ignore_errors=True)
    B.check_print = CHECK0 if check else (lambda p, a: None)
    res = {}
    for d in dates:
        with contextlib.redirect_stdout(io.StringIO()):
            B.build(d, facts, raw, spx, engine, out)
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            g = runpy.run_path(os.path.join(out, d, "model.py"), run_name="__retro__")
        q = T.retro_classify(dict(g["RESULT"], report=buf.getvalue()), g["PIT_PROFILE"], tax)
        res[d] = (q["price_state"], g["RESULT"]["signal_short"])
    B.check_print = CHECK0
    return res


def diff(a, b):
    cls = sum(a[d][0] != b[d][0] for d in dates)
    tier = sum(a[d][1] != b[d][1] for d in dates)
    moves = {}
    for d in dates:
        if a[d][0] != b[d][0]:
            k = f"{a[d][0]}->{b[d][0]}"
            moves[k] = moves.get(k, 0) + 1
    return cls, tier, moves


def since(day, res):
    """A variant's calls from `day` on, the main calls before it (a fact public only from that day)."""
    return {d: (res[d] if d >= day else base[d]) for d in dates}


base = classify_all(facts0, engine0, "main")
cnt, tiers = {}, {}
for d in dates:
    cnt[base[d][0]] = cnt.get(base[d][0], 0) + 1
    tiers[base[d][1]] = tiers.get(base[d][1], 0) + 1
print("main:", cnt, tiers)
json.dump(base, open(os.path.join(OUT, "main.json"), "w"), indent=0)

def with_eps(new):
    """The facts with some years' EPS replaced in every vintage that holds them (None: the year excluded, its days out of the window)."""
    f = copy.deepcopy(facts0)
    for v in f["history_vintages"]:
        for y, e in new.items():
            if y in v["eps_normalized"]:
                if e is None:
                    v["eps_normalized"].pop(y)
                    v["eps_excluded"] = {**v["eps_excluded"], y: "SENS"}
                else:
                    v["eps_normalized"][y] = e
    for p in f["prints"]:
        a = p.get("fy_actual")
        if a and str(a["fy"]) in new:
            a.update(eps_normalized=new[str(a["fy"])], excluded_note="SENS")
    return f


variants = {}          # label -> (facts, engine, check the prints' own arithmetic, first day)
variants["FY2022-FY2024 at GAAP ($3.69, $3.27, $3.79) instead of the company's figures"] = (
    with_eps({"2022": 3.69, "2023": 3.27, "2024": 3.79}), engine0, True, "")
variants["FY2017 at GAAP $3.51 too"] = (with_eps({"2017": 3.51, "2022": 3.69, "2023": 3.27, "2024": 3.79}), engine0, True, "")
variants["FY2020 excluded as a distorted year (the test is not met)"] = (with_eps({"2020": None}), engine0, True, "")
variants["FY2020 and FY2021 excluded: the reserve build and its release"] = (with_eps({"2020": None, "2021": None}), engine0, True, "")


def with_guides(change=None, add=()):
    """The facts with each guide passed through change(guide) (None: dropped; a [lo, hi]: its growth) and guides added."""
    f = copy.deepcopy(facts0)
    out = []
    for g in f["guides"]:
        r = change(g) if change else g["growth"]
        if r is None:
            continue
        if list(r) != g["growth"]:
            g.update(growth=[float(x) for x in r], raw=dict(base_m=100.0, guide_m=[round(100.0 + x, 1) for x in r]))
        out.append(g)
    for day, kind, period, fy, lo, hi in add:
        out.append(dict(published=day, source="USB91", given_with="SENS", kind=kind, period=period, fy=fy, growth=[lo, hi],
                        raw=dict(base_m=100.0, guide_m=[round(100 + lo, 1), round(100 + hi, 1)]), quote="SENS", note="SENS"))
    f["guides"] = sorted(out, key=lambda g: g["published"])
    return f


pc = lambda x, base: round((x / base - 1) * 100, 1)
te = {p["quarter"]: float(p["rows"]["te_revenue"].split("|")[1].replace("$", "").replace(",", "")) for p in facts0["prints"] if p["fy"] >= 2023}
variants["no guide used: the latest quarter's revenue growth throughout"] = (with_guides(lambda g: None), engine0, True, "")
variants["the full-year guide before the next quarter's (2022-2023)"] = (
    with_guides(lambda g: None if g["kind"] == "q_revenue" and g["published"] < "2023-10-01" else g["growth"]), engine0, True, "")
variants["the guides of January to July 2023 at 0%: no growth from the acquisition"] = (
    with_guides(lambda g: [0, 0] if g["fy"] == 2023 and g["published"] < "2023-10-01" else g["growth"]), engine0, True, "")
variants["the Q4 2023 guide over the reported $6,368M"] = (
    with_guides(lambda g: [pc(6800, 6368), pc(6900, 6368)] if g["period"] == "Q4 2023" else g["growth"]), engine0, True, "")
variants["the 2026 guide without BTIG (5% to 7%, then 6% to 7%)"] = (
    with_guides(lambda g: {"2026-07-16": [5, 7], "2026-10-15": [6, 7]}.get(g["published"], g["growth"])), engine0, True, "")
# the components the slides give, summed by hand (net interest income and fee revenue; 'mid-single digit' as 5%, 'relatively stable' as 0%)
f23 = 28144.0 + 140.0                                                       # FY2023, taxable-equivalent, without notable items
Y24 = [("2024-02-22", 16600, 16600), ("2024-04-17", 16100, 16400)]
variants["2024's components summed into a full-year guide"] = (
    with_guides(add=[(d, "fy_revenue", "FY2024", 2024, pc(a + 10800 * 1.05, f23), pc(b + 10800 * 1.05, f23)) for d, a, b in Y24]), engine0, True, "")
QS = [("2025-04-16", "Q2 2025", "Q2 2024", 4100 + 2900, 4200 + 2900), ("2025-07-17", "Q3 2025", "Q3 2024", 4100 + 3000, 4200 + 3000),
      ("2025-10-16", "Q4 2025", "Q4 2024", 4251 + 3000, 4251 + 3000),
      ("2026-01-20", "Q1 2026", "Q1 2025", 4122 * 1.03 + 2836 * 1.05, 4122 * 1.04 + 2836 * 1.06),
      ("2026-04-16", "Q2 2026", "Q2 2025", 4080 * 1.06 + 2981 * 1.06, 4080 * 1.07 + 2981 * 1.07),
      ("2026-07-16", "Q3 2026", "Q3 2025", 4251 * 1.04 + 3085 * 1.12, 4251 * 1.06 + 3085 * 1.14),
      ("2026-10-15", "Q4 2026", "Q4 2025", 4312 * 1.06 + 3050 * 1.13, 4312 * 1.07 + 3050 * 1.14)]
variants["2025-2026's components summed into a next-quarter guide"] = (
    with_guides(add=[(d, "q_revenue", q, int(q[3:]), pc(a, te[y]), pc(b, te[y])) for d, q, y, a, b in QS]), engine0, True, "")


def with_sales(new):
    """The facts with every print's revenue growth from Q3 2021 on replaced."""
    f = with_guides(lambda g: [new, new])
    for p in f["prints"]:
        if p["published"] >= "2021-10-01":
            p["sales_pct"] = new
    return f


variants["every guide and every print's revenue growth at 0%"] = (with_sales(0.0), engine0, False, "")
f = copy.deepcopy(facts0)
for v in f["history_vintages"]:
    v["diluted_shares_m"] = {y: 1000.0 for y in v["diluted_shares_m"]}
for p in f["prints"]:
    if p.get("fy_actual"):
        p["fy_actual"]["diluted_shares_m"] = 1000.0
variants["no share count change in BASE (flat share history)"] = (f, engine0, True, "")
f = copy.deepcopy(facts0)
for day, q in (("2022-09-14", 0.48), ("2023-12-13", 0.49), ("2025-09-10", 0.52)):
    f["dividends"].append(dict(published=day, quarterly=q, source="USB91", note="SENS"))
variants["each dividend from the board approval a later 10-K dates"] = (f, engine0, True, "")
for lab in ("BEAR", "XBULL"):
    e = engine0
    keys = ('float(LATEST["sales_pct"])', 'float(LATEST["credit_cost_bp"])', 'float(LATEST["expense_gap_pp"])',
            'float(LATEST["npa_gap_pp"])')
    s0, s1 = e.index("SIGNALS = ["), e.index("WEIGHTS = [")
    new = e[s0:s1]
    j = {"BEAR": 0, "XBULL": 3}[lab]
    vals = [str(float(B.ENGINE_THRESHOLDS[k][j])) for k in ("revenue", "credit_cost", "expense_gap", "npa_gap", "pretax_margin")]
    m = 'round((FY_MARGIN_BASE - PREV_FY_MARGIN) * 100, 1) if MARGIN_GUIDED else float(LATEST["pretax_margin_bp"])'
    for key, val in zip(keys + (m,), vals):
        assert new.count(key) == 1, key
        new = new.replace(key, val)
    variants[f"every data signal at its {lab} value"] = (facts0, e[:s0] + new + e[s1:], True, "")


def run(kv):
    i, (lab, (f, e, chk, day)) = kv
    return lab, diff(base, since(day, classify_all(f, e, f"v{i}", chk)))


if __name__ == "__main__":
    with multiprocessing.Pool(4) as pool:
        for lab, (c, t, m) in pool.imap(run, enumerate(variants.items())):
            print(f"{lab}: {c} classes {m}, {t} tiers")
