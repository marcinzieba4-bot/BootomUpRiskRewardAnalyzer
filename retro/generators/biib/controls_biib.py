#!/usr/bin/env python3
"""Controls for the BIIB series (in memory; nothing on disk changes): alter one value of each dated fact, rebuild every weekly date
of the range, and require that no model dated before the fact's publication changes; report whether the first weekly date on or
after it changes (a fact that changes nothing is 'inert').

    python3 retro/generators/biib/controls_biib.py [--from 2007-01-01] [--to 2009-12-31] [--start 2008-01-01] [--end 2009-12-31]

Each print's total revenues are raised by $10M (with every field derived from them) and its quarter EPS by $0.01; its product revenues and its
joint business revenues by $10M; each Q4 print's full-year EPS by $0.10; each vintage's last year's EPS and revenue; each GAAP EPS range's ends by
$0.10 and each revenue growth guide's by 1 point; each floor turned into a range at the floor, and each guide in words into a 1% growth figure;
each company action's text (from 2010); each revenue guide in dollars by $0.1B, the change of name, the distribution's text, each vintage's
margin words and each print's name for the joint business line (from 2014); a guide with a non-GAAP EPS range only has that text changed (2021 on).
--part K/N runs every N-th control from the K-th (0-based), so that parts can run side by side.
"""
import argparse, contextlib, copy, io, json, os, re, shutil, sys, tempfile
from concurrent.futures import ProcessPoolExecutor
RETRO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, RETRO)
import functools, pickle  # noqa: E402
import build_biib as B  # noqa: E402
import build_unp, retro_tool  # noqa: E402
# (2022-2026) the same results in less time: the price file and the taxonomy are parsed once, and the fact sheet is copied by pickle, not by copy.deepcopy
retro_tool.chart, retro_tool.load_taxonomy = functools.lru_cache(None)(retro_tool.chart), functools.lru_cache(None)(retro_tool.load_taxonomy)


class _Copy:
    deepcopy = staticmethod(lambda x: pickle.loads(pickle.dumps(x, -1)))


B.copy = build_unp.copy = _Copy

ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
ap.add_argument("--from", dest="frm", default="2007-01-01")
ap.add_argument("--to", default="2009-12-31")
ap.add_argument("--start", default="2008-01-01")
ap.add_argument("--end", default="2009-12-31")
ap.add_argument("--part", default="0/1")
ap.add_argument("--only", default="", help="run the controls whose name matches this regular expression")
a = ap.parse_args()
facts0 = json.load(open(B.FACTS, encoding="utf-8"))
engine = open(B.ENGINE, encoding="utf-8").read()
raw, spx = B.load_series("BIIB"), B.load_series("^GSPC")
dates = [d for d in B.weekly_dates(a.start, a.end, sorted(raw), facts0["prints"]) if d >= "2008-02-06"]      # the earlier ones are refused
g = lambda x, y: round((x / y - 1) * 100, 1)


def revenue(p):
    r = p["raw"]
    r["rev_m"] = round(r["rev_m"] + 10, 3)
    m, m0 = r["pretax_m"] / r["rev_m"] * 100, r["pretax_prior_m"] / r["rev_prior_m"] * 100
    p.update(sales_b=round(r["rev_m"] / 1000, 3), sales_pct=g(r["rev_m"], r["rev_prior_m"]), lc_pct=r["cc_pct"] if "cc_pct" in r else g(r["rev_m"] - (r["fx_m"] or 0), r["rev_prior_m"]),
             pretax_margin=round(m, 2), pretax_margin_bp=round((m - m0) * 100, 1), eps_q=round(p["eps_q"] + 0.01, 2))


def product(p):
    r = p["raw"]
    r["product_m"] = round(r["product_m"] + 10, 3)
    m, m0 = (r["product_m"] - r["cos_m"]) / r["product_m"] * 100, (r["product_prior_m"] - r["cos_prior_m"]) / r["product_prior_m"] * 100
    p.update(product_pct=g(r["product_m"], r["product_prior_m"]), gross_margin=round(m, 2), gross_margin_bp=round((m - m0) * 100, 1))


def joint(p):
    p["raw"]["jv_m"] = round(p["raw"]["jv_m"] + 10, 3)
    p["jv_pct"] = g(p["raw"]["jv_m"], p["raw"]["jv_prior_m"])


def bump(d, k, x):
    d[k] = round(d[k] + x, 6)


CS = [("base", "", lambda f: None)]
for i, p in enumerate(facts0["prints"]):
    if a.frm <= p["published"] <= a.to:
        CS.append((f"{p['quarter']} print, revenue +$10M and quarter EPS +$0.01", p["published"], lambda f, i=i: revenue(f["prints"][i])))
        CS.append((f"{p['quarter']} print, product revenues +$10M", p["published"], lambda f, i=i: product(f["prints"][i])))
        CS.append((f"{p['quarter']} print, joint business revenues +$10M", p["published"], lambda f, i=i: joint(f["prints"][i])))
        if "fy_actual" in p:
            CS.append((f"{p['quarter']} print, full-year EPS +$0.10", p["published"],
                       lambda f, i=i: bump(f["prints"][i]["fy_actual"], "eps_normalized", 0.10)))
for i, v in enumerate(facts0["history_vintages"]):
    if a.frm <= v["published"] <= a.to and v["eps_normalized"]:
        y1 = max(v["eps_normalized"], key=int)
        # a year that a dollar guide starts from is asserted equal to the guide's own base: the year before is raised instead
        yr = str(int(y1) - 1) if any(gd.get("prior_fy") == int(y1) for gd in facts0["guides"]) else y1
        for what, k, y, x in ((f"{y1} EPS +$0.01", "eps_normalized", y1, 0.01), (f"{yr} revenue +$0.5B", "revenue_usd_b", yr, 0.5)):
            CS.append((f"{v['fy_label']} vintage, {what}", v["published"], lambda f, i=i, k=k, y=y, x=x: bump(f["history_vintages"][i][k], y, x)))
for i, gd in enumerate(facts0["guides"]):
    if not a.frm <= gd["published"] <= a.to:
        continue
    lab = f"FY{gd['fy'] % 100:02d} guide of the {gd['doc']}"
    if "eps_guide" in gd:
        CS.append((f"{lab}, both EPS ends +$0.10", gd["published"], lambda f, i=i: f["guides"][i].update(eps_guide=[round(x + 0.1, 2) for x in f["guides"][i]["eps_guide"]])))
    elif "eps_nongaap_only" in gd:
        CS.append((f"{lab}, the non-GAAP range's text", gd["published"], lambda f, i=i: f["guides"][i].update(nongaap_quote="CONTROL")))
    else:
        CS.append((f"{lab}, the floor as a range", gd["published"], lambda f, i=i: f["guides"][i].update(eps_guide=[f["guides"][i]["eps_bound"]] * 2)))
    if "rev_guide_usd_b" in gd:
        CS.append((f"{lab}, both revenue ends +$0.1B", gd["published"], lambda f, i=i: f["guides"][i].update(rev_guide_usd_b=[round(x + 0.1, 1) for x in f["guides"][i]["rev_guide_usd_b"]])))
    elif "rev_growth_guide" in gd:
        CS.append((f"{lab}, both growth ends +1pp", gd["published"], lambda f, i=i: f["guides"][i].update(rev_growth_guide=[x + 1 for x in f["guides"][i]["rev_growth_guide"]])))
    else:
        CS.append((f"{lab}, the words as 1% growth", gd["published"], lambda f, i=i: f["guides"][i].update(rev_growth_guide=[1, 1])))
for i, c in enumerate(facts0.get("company_actions", [])):
    if a.frm <= c["published"] <= a.to:
        CS.append((f"company action {c['name']}, its text", c["published"], lambda f, i=i: f["company_actions"][i].update(text="CONTROL")))
for i, c in enumerate(facts0.get("company_names", [])):       # the later vintages carry the new name themselves
    if a.frm <= c["published"] <= a.to:
        CS.append((f"the change of name to {c['company']}", c["published"],
                   lambda f, i=i: (f["company_names"][i].update(company="CONTROL"), [v.update(company="CONTROL") for v in f["history_vintages"] if v["published"] >= f["company_names"][i]["published"]])))
for i, c in enumerate(facts0.get("distributions", [])):
    if a.frm <= c["published"] <= a.to:
        CS.append((f"the distribution of {c['name']}, its text", c["published"], lambda f, i=i: f["distributions"][i].update(quote="CONTROL")))
for i, v in enumerate(facts0["history_vintages"]):
    if a.frm <= v["published"] <= a.to and "margin_tail" in v:
        CS.append((f"{v['fy_label']} vintage, its margin words", v["published"], lambda f, i=i: f["history_vintages"][i].update(margin_tail="CONTROL")))
for i, p in enumerate(facts0["prints"]):
    if a.frm <= p["published"] <= a.to and "jv_name" in p:
        CS.append((f"{p['quarter']} print, the anti-CD20 line's name", p["published"], lambda f, i=i: f["prints"][i].update(jv_name="Anti-CONTROL")))
CS = CS[:1] + [c for c in CS[1:] if re.search(a.only, c[0])]
_k, _n = map(int, a.part.split("/"))
CS = CS[:1] + CS[1:][_k::_n]


def build_all(n):
    f, out = copy.deepcopy(facts0), tempfile.mkdtemp()
    CS[n][2](f)
    try:
        with contextlib.redirect_stdout(io.StringIO()):
            for d in dates:
                B.build(d, f, raw, spx, engine, out)
        return {d: open(os.path.join(out, d, "model.py"), encoding="utf-8").read() for d in dates}
    finally:
        shutil.rmtree(out, ignore_errors=True)


if __name__ == "__main__":
    bad = live = 0
    with ProcessPoolExecutor(min(4, os.cpu_count() or 1)) as ex:
        for n, r in enumerate(ex.map(build_all, range(len(CS)))):
            if n == 0:
                base = r
                continue
            name, pub, _ = CS[n]
            ch = [d for d in dates if r[d] != base[d]]
            early = [d for d in ch if d < pub]
            first = min((d for d in dates if d >= pub), default=None)
            bad += bool(early)
            live += bool(ch)
            print(f"{name} (published {pub}): {len(ch)} dates change, first {ch[0] if ch else '-'}, last {ch[-1] if ch else '-'}; before "
                  f"publication {len(early)}; first weekly date on/after it {first} {'changes' if first in ch else 'unchanged'}", flush=True)
    print(f"BIIB {len(dates)} dates, {len(CS) - 1} controls: {live} change dates on or after their publication, {len(CS) - 1 - live} inert, "
          f"{bad} change an earlier date")
    sys.exit(1 if bad else 0)
