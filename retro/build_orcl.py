#!/usr/bin/env python3
"""
Build ORCL retrospective models from the dated fact sheet (retro/facts/ORCL.json).

Oracle Corporation, NASDAQ: ORCL (CIK 1341439; to January 2006 CIK 777676), enterprise software. The HAL sibling (build_hal.py) with Oracle's
fiscal year (to May 31), signals and constant-currency growth: the same frozen rules (retro method r2), weekly dates and market statistics.
For each as-of date the builder
  1. selects only the history vintage, prints and dividends whose 'published' date is <= AS_OF,
  2. computes every market statistic from daily prices truncated at AS_OF. Yahoo's last split is that of 2000-10-13, before every date built
     and before every per-share figure used, so the close is the price as traded and nothing is converted,
  3. writes <OUT>/<AS_OF>/model.py = those facts + the frozen engine, which derives every scenario input by rule.

The method r2 inputs (decided before any ORCL model was built; retro/README.md, "ORCL"):
  - EPS: GAAP diluted EPS, each year from the latest 10-K public on the date that reports it. The releases' non-GAAP EPS also removes stock-based
    compensation and the amortization of intangible assets, which recur, so it is display only (the AVGO, PFE, CRM and ADBE rule),
  - fiscal 2000 ($1.05) is excluded: the gains on its sale of shares, $4.0 billion after tax, are more than what the year earned without them (the
    AVGO mirror of the AAPL FY2002 test), and no filing prints an EPS without them. The history and the P/E window start with fiscal 2001,
  - current-FY EPS: the last full year's (the rollover rule): no filing guides EPS, revenue or a margin in numbers (the guide is given on the
    conference call, which is not filed). The five-year plan for non-GAAP EPS growth is display only,
  - forward revenue growth: the latest quarter's total revenue growth in constant currency, the whole percent the release prints (the IBM, LLY
    and MMM rule: r2's BASE is a local-currency input),
  - guided margin step: none; the margin signal uses the latest quarter's change,
  - dividend: none until the Q3 FY09 release declares the first ($0.05 a quarter, 2009-03-19).
A Q4 release extends the history until the 10-K that follows. The purchases of BEA Systems and Sun Microsystems are 'notes', display only.
The kind is CYCLICAL on the 10-K's own words ("cyclicality and seasonality of our revenues and expenses": the GOOG reading). OFFSHORE, the one theme
live, is scoped to IT services; Oracle's consulting business is under a sixth of revenue, so the watch list is empty and the "why" says so.
Any other live theme ('theme_reads'), any event, guide, change of name or split is refused until its encoding is decided.

2010-2013 (retro/README.md, "ORCL 2010-2013"; no earlier model changes):
  - Sun Microsystems' hardware systems lines are in total revenue as reported from the Q3 FY10 release, so BASE holds the bought growth (the AVGO rule);
    the signals keep their five lines, and hardware systems is a line of the segment bridge from the Q4 FY10 print,
  - the P/E window's start (June 2000) stops binding in June 2010, and fiscal 2000 leaves the ten years with the FY2010 10-K,
  - CLOUD goes live on 2012-10-30 and its scope names legacy databases: the 10-K in force says that rivals offer cloud software as an alternative to
    buying it ('cloud' on the vintage), so CLOUD is on the watch list, company-acknowledged, with no market read (the MSFT rule: text only),
  - the new license line takes the releases' new name from the Q1 FY13 release ('lic_line'),
  - three quarterly dividends paid at once in December 2012 leave the declared rate as it is,
  - 'listings': NYSE from its first trading day there, 2013-07-15.

2014-2017 (retro/README.md, "ORCL 2014-2017"; no earlier model changes):
  - from the Q4 FY14 release the license and cloud line is reported as two, and from the Q4 FY17 release platform services share a line with
    infrastructure services. Signal 1 stays the sum of the lines that hold the old one ('lic_parts', 'lic_scope'; the HON rule for a signal whose line
    is split), against the same lines a year earlier, on the same thresholds; its name and the sentences that quote it say so (LIC_TEXT),
  - each vintage reads ECOMMERCE, STREAMING and ENERGY_TRANSITION on its own words ('theme_reads'): out of scope, in the "why",
  - CLOUD stays on the watch list after its market-pricing date (2015-04-23): no filing shows the market pricing it (the MSFT rule),
  - MICROS Systems and NetSuite are 'notes': the agreement, the shares accepted, the merger.

2018-2021 (retro/README.md, "ORCL 2018-2021"; no earlier model changes):
  - from the Q4 FY18 release cloud services share a line with updates and support, and no filing of the range splits it. Signal 1 follows the license
    line (the old new software licenses to the dollar) and signal 2 the line that holds updates and support ('lic_scope' "licenses"), on the same thresholds,
  - fiscal 2018 is excluded: the tax law's charge is more than the year's net income and no filing prints an EPS without it alone (the r2 rule for a
    distorted latest year, the NKE FY2018 encoding, 'eps_excluded'). Its own days leave the P/E window, and FY2017 is the last full year until FY2019's,
  - the year-ago columns of the FY19 releases are recast for the new revenue standard and are used as printed ('recast_note'); the FY2019 10-K restates
    fiscal 2017 and 2018, and each vintage takes a year from the latest 10-K that reports it,
  - the FY2018 and later 10-Ks no longer call cloud services alternatives to buying software: each vintage's 'adoption_quote' takes that place,
  - a loss per share is printed in parentheses; Cerner is a 'note'.

2022-2026 (retro/README.md, "ORCL 2022-2026"; no earlier model changes):
  - fiscal 2022 ($4.7 billion litigation charge) and fiscal 2026 ($2.7 billion pre-tax gain) pass the one-off test and stay in; the EPS label names each ('eps_item'),
  - from the Q1 FY26 release the statement reports cloud, software, hardware and services; the release's own table splits software into license and support.
    Signal 1 stays the license line and signal 2 becomes the sum of cloud and software support, the old line to the dollar ('sup_parts', 'lic_scope' "software license"),
  - guides in numbers: a print's next-quarter guide of total revenue in constant currency ('q_guide') sets BASE and the growth factor, r2's first rule; without one,
    the last full-year guide of the current year in any release ('fy_guides', read only once its year is current) does; without either, the latest quarter's growth as before.
    A full-year guide sets the segment bridge's revenue. The EPS guides are for non-GAAP EPS: display only ('eps_guide'), like growth rates in words or of a part ('guide_words'),
  - a release that quotes no officer shows its first sentence ('outlook_kind'); remaining performance obligations are display only ('rpo_quote'),
  - GENAI joins CLOUD on the watch list from the first 10-K that names rivals' AI products as a risk ('genai'; the MSFT, CRM and ADBE rule: text only),
  - 'notes' of the topics "financing" (shares and preferred stock sold) and "outlook" (Item 7.01) are display only, the latest of each until the next 10-K.

Weekly dates (--weekly START END): one per ISO week, the week's last trading day, but the trading day after a print in a print's week. Every release
came after the close, so a print counts from the next trading day; one that counts from a Friday meets that Friday's close.

Usage
  python3 retro/build_orcl.py --weekly 2008-01-01 2009-12-31      # 105 dates, 2008-01-04 .. 2009-12-31
  python3 retro/build_orcl.py --weekly 2010-01-01 2013-12-31      # 209 dates, 2010-01-08 .. 2013-12-31
  python3 retro/build_orcl.py --weekly 2014-01-01 2017-12-31      # 209 dates, 2014-01-03 .. 2017-12-29
  python3 retro/build_orcl.py --weekly 2018-01-01 2021-12-31      # 209 dates, 2018-01-05 .. 2021-12-31
  python3 retro/build_orcl.py --weekly 2022-01-01 2026-12-18      # 259 dates, 2022-01-07 .. 2026-12-16
  python3 retro/build_orcl.py 2008-02-01
Then: python3 retro/retro_tool.py --archive staging/retrospective run staging/retrospective/ORCL/20*/ --no-index
"""
import argparse
import datetime as dt
import json
import math
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, ".."))
sys.path.insert(0, HERE)
import retro_tool  # noqa: E402
from build_acn import MONTHS, load_series, minus_years, weekly_dates  # noqa: E402
from build_unp import money  # noqa: E402

FACTS = os.path.join(HERE, "facts", "ORCL.json")
ENGINE = os.path.join(HERE, "templates", "orcl_engine.py.tmpl")
OUT = os.path.join(ROOT, "staging", "retrospective", "ORCL")
SYMBOL = "ORCL"
LAST_SPLIT = "2000-10-13"       # Yahoo's last split; every per-share figure in the fact sheet was printed after it
HISTORY_YEARS = 10
# rule T, the engine's signal thresholds: (BEAR, BASE, BULL, XBULL); the builder re-derives them from the fact sheet's raw figures
ENGINE_THRESHOLDS = {"licenses": (-64, -25, 13, 21), "support": (-8, 7, 22, 36), "revenue": (-39, -12, 15, 26),
                     "deferred": (-4, 5, 14, 53), "op_margin": (-1060, -480, 100, 920)}
RULE_T_UNITS = {"licenses": 1, "support": 1, "revenue": 1, "deferred": 1, "op_margin": 10}
RAW_KEYS = {k + s for k in ("lic", "sup", "rev", "op", "def") for s in ("_m", "_prior_m")}
PRINT_KEYS = {"quarter", "fy", "q", "published", "source", "release", "release_time", "raw", "sales_b", "sales_pct", "sales_cc_pct", "lic_pct", "lic_cc_pct",
              "sup_pct", "sup_cc_pct", "svc_pct", "def_pct", "op_margin", "op_margin_bp", "eps_q", "eps_q_prior", "eps_non_gaap", "eps_non_gaap_prior",
              "items_note", "diluted_shares_m", "net_debt_m", "net_debt_date", "buyback_note", "outlook", "plan_quote", "next_print", "fy_actual",
              "hw_m", "hw_prior_m", "lic_line", "lic_parts", "lic_scope", "cloud_lines", "ia_m", "hw_name", "part_guide", "recast_note",
              "q_guide", "fy_guides", "eps_guide", "guide_words", "outlook_kind", "rpo_quote", "sup_parts"}
FYA_KEYS = {"fy", "fy_label", "eps_normalized", "revenue_usd_b", "diluted_shares_m", "sales_growth", "pretax_margin",
            "pretax_margin_note", "tax_rate", "tax_note", "groups", "groups_basis"}
NOTE_KEYS = {"published", "source", "topic", "text", "quote", "ends"}
# signal 1 once its line is split: the engine's words for it, by what the summed lines hold ('lic_scope')
LIC_TEXT = {k: [('("New software license revenue", ', f'("New licenses and {k}", '),
                ('revenue from new software licenses, from license updates and product support, total revenue,',
                 f'revenue from new software licenses and {k} (the older reports show licenses and\n# cloud software subscriptions as one line), from license updates and product support, total revenue,'),
                ("# new software license revenue in the text (every release states it)", f"# new software license and {k} revenue in the text (every release states its lines)"),
                ('f"new license revenue went from', f'f"new license and {k} revenue went from'), ('in constant currency); new licenses "', f'in constant currency); new licenses and {k} "'),
                ("the bear case needs new license sales to fall", f"the bear case needs new license and {k} sales to fall"),
                ("the next read on new software licenses (", f"the next read on new licenses and {k} ("), ('f"new license revenue {L', f'f"new license and {k} revenue {{L')]
            for k in ("cloud software", "cloud services")}
# from the Q4 FY18 release: licenses on one line, cloud services with updates and support on another
LIC_TEXT["licenses"] = [('("New software license revenue", ', '("Cloud and on-premise licenses", '), ('("License updates and support", ', '("Cloud services and support", '),
    ('revenue from new software licenses, from license updates and product support, total revenue,', 'revenue from cloud licenses and on-premise licenses (new software licenses in the older\n'
     '# reports), from cloud services and license support (updates and product support in the older reports, without cloud services), total revenue,'),
    ("# new software license revenue in the text (every release states it)", "# license revenue in the text (every release states it)"),
    ('f"new license revenue went from', 'f"license revenue went from'), ('in constant currency); new licenses "', 'in constant currency); licenses "'),
    ("""f"{L['lic_pct']:+.1f}%, updates and support {L""", """f"{L['lic_pct']:+.1f}%, cloud services and license support {L"""),
    ("needs new license sales to fall far enough that support revenue (", "needs license sales to fall far enough that cloud and support revenue ("),
    ("the next read on new software licenses (", "the next read on licenses ("),
    ("""f"new license revenue {L['lic_pct']:+.1f}% and updates and support {L""", """f"license revenue {L['lic_pct']:+.1f}% and cloud services and license support {L""")]
# from the Q1 FY26 release: cloud, and software split into license and support in the release's own table
LIC_TEXT["software license"] = [(a, b.replace('"Cloud and on-premise licenses"', '"Software licenses"').replace('"Cloud services and support"', '"Cloud and software support"').replace(
    "cloud licenses and on-premise licenses (new software licenses in the older\n# reports), from cloud services and license support (updates and product support in the older reports, without cloud services)",
    "software licenses (cloud and on-premise licenses, or new software licenses, in the\n# older reports), from cloud and software support together (one line in the older reports; before that, support without cloud services)").replace(
    "cloud services and license support", "cloud and software support")) for a, b in LIC_TEXT["licenses"]]
pct = lambda a, b: round((b / a - 1) * 100 + 0.0, 1)
usd = lambda v: f"${v:.2f}" if v >= 0 else f"$({-v:.2f})"          # a loss per share in parentheses
fiscal_year = lambda d: int(d[:4]) + (d[5:7] >= "06")          # Oracle's fiscal year n ends on May 31 of calendar year n


def num_lit(t, as_of):
    """A number's text, with a digit separator where its decimals read as a calendar year after AS_OF's (0.2076: 0.207_6), so that the year
    scan sees no false one."""
    return t[:-1] + "_" + t[-1] if re.fullmatch(r"\d+\.(19|20)\d\d", t) and t[-4:] > as_of[:4] else t


def rule_t(rt):
    """Rule T thresholds from the raw figures: XBULL best, BULL median, BASE worst, BEAR one median-to-worst step beyond the worst."""
    out = {}
    for k, unit in RULE_T_UNITS.items():
        assert rt[k]["unit"] == unit and not rt[k]["lower_is_better"], k
        for y, r in rt[k]["raw"].items():
            x = r["x"]
            v = round((x[1] / r["s"][1] - x[0] / r["s"][0]) * 1e4 + 0.0, 1) if "s" in r else round((x[1] / x[0] - 1) * 100 + 0.0, 2)
            assert v == rt[k]["values"][y], (k, y, "a rule-T value differs from its raw figures")
        v = sorted(rt[k]["values"].values())
        n = len(v)
        med = v[n // 2] if n % 2 else (v[n // 2 - 1] + v[n // 2]) / 2
        f = lambda x: math.floor(x / unit + 0.5) * unit
        out[k] = (f(2 * v[0] - med), f(v[0]), f(med), f(v[-1]))
        assert tuple(rt[k]["thresholds"][s] for s in ("BEAR", "BASE", "BULL", "XBULL")) == out[k], (k, "stored thresholds differ")
    return out


def check_print(p):
    """Re-derive a print's growth rates and margins from its raw published figures (they must match the fact sheet)."""
    assert set(p) <= PRINT_KEYS, (p["quarter"], sorted(set(p) - PRINT_KEYS), "a print field with no encoding yet; decide one first")
    r = p["raw"]
    assert set(r) == RAW_KEYS, (p["quarter"], sorted(set(r) ^ RAW_KEYS), "a raw field with no encoding yet")
    m, m0 = r["op_m"] / r["rev_m"] * 100, r["op_prior_m"] / r["rev_prior_m"] * 100
    want = {"sales_b": round(r["rev_m"] / 1000, 4), "op_margin": round(m, 2), "op_margin_bp": round((m - m0) * 100 + 0.0, 1),
            **{k: pct(r[f"{x}_prior_m"], r[f"{x}_m"]) for k, x in (("sales_pct", "rev"), ("lic_pct", "lic"), ("sup_pct", "sup"), ("def_pct", "def"))}}
    for k, v in want.items():
        assert abs(p[k] - v) < 1e-9, (p["quarter"], k, p[k], v)
    assert ("lic_parts" in p) == (p.get("lic_scope") in ("cloud software", "cloud services")), (p["quarter"], "lic_scope")
    if "lic_parts" in p:                          # signal 1 is the sum of its lines, in both columns
        assert [sum(x[i] for x in p["lic_parts"]) for i in (1, 2)] == [r["lic_m"], r["lic_prior_m"]] and p["lic_scope"] in LIC_TEXT, (p["quarter"], "lic_parts")
    assert ("sup_parts" in p) == (p.get("lic_scope") == "software license"), (p["quarter"], "sup_parts")
    if "sup_parts" in p:                          # signal 2 is the sum of its lines, in both columns
        assert [sum(x[i] for x in p["sup_parts"]) for i in (1, 2)] == [r["sup_m"], r["sup_prior_m"]], (p["quarter"], "sup_parts")
    for g in p.get("fy_guides", []):
        assert set(g) == {"fy", "pct", "usd_b", "short", "quote"} and (g["pct"] is None) != (g["usd_b"] is None), (p["quarter"], "fy_guides")
    if "fy_actual" in p:
        a = p["fy_actual"]
        assert p["q"] == 4 and set(a) - {"eps_item"} == FYA_KEYS | ({"eps_excluded"} if a["eps_normalized"] is None else set()) and a["fy"] == p["fy"] and (a["eps_normalized"] is None or a["eps_normalized"] > 0), (p["quarter"], "fy_actual")


def build(as_of, facts, raw, spx, engine, out):
    if as_of not in raw:
        sys.exit(f"{as_of} is not a trading day")
    chart = retro_tool.chart(SYMBOL)
    assert as_of >= LAST_SPLIT and retro_tool.split_factor(chart, as_of) == 1.0 and not [x for x in facts["splits"] if x["published"] <= as_of], \
        "a split needs its encoding first"
    px = raw
    assert rule_t(facts["rule_t"]) == ENGINE_THRESHOLDS, "the engine's thresholds must follow rule T on the fact sheet's values"
    public = [p for p in facts["prints"] if p["published"] <= as_of]
    for p in public:
        check_print(p)
    for k in ("events", "company_names", "guides"):
        assert not [x for x in facts[k] if x["published"] <= as_of], (k, "needs its encoding first")
    vintages = [v for v in facts["history_vintages"] if v["published"] <= as_of]
    if not vintages:
        sys.exit(f"{as_of}: no history vintage in the fact sheet is public yet")
    h = vintages[-1]
    assert all(facts["sources"][s]["published"] >= LAST_SPLIT for s in h["year_sources"].values()), "a per-share figure printed before the last split"
    reported = lambda h: {int(k) for k in h["eps_normalized"]} | {int(k) for k in h.get("eps_excluded", {})}      # an excluded year is still reported
    first_fy = max(reported(h)) + 1
    prints = [p for p in public if p["fy"] + (p["q"] == 4) >= first_fy]
    if not prints:
        sys.exit(f"{as_of}: no quarterly print after FY{first_fy - 1} is public yet")
    # a Q4 release's full-year actuals extend the history from its date to the next 10-K; the ten fiscal years to the latest one stay
    h = {**h, "extended": ""}
    for p in prints:
        a = p.get("fy_actual")
        assert p["q"] != 4 or a, (p["quarter"], "a Q4 print needs its full-year actuals")
        if a and a["fy"] > max(reported(h)):       # never a year older than the vintage's ten
            y = str(a["fy"])
            for k in ("eps_normalized", "revenue_usd_b", "diluted_shares_m"):
                d = {**h[k], y: a[k]}
                h[k] = {yy: d[yy] for yy in sorted(d, key=int) if int(yy) > a["fy"] - HISTORY_YEARS and d[yy] is not None}
            if a["eps_normalized"] is None:       # a distorted year: reported, but out of the EPS history
                h["eps_excluded"] = {**h.get("eps_excluded", {}), y: a["eps_excluded"]}
            if "eps_item" in a:                   # a one-off that passes the test and stays in: named in the label
                h["eps_item"] = {**h.get("eps_item", {}), y: a["eps_item"]}
            h.update(fy_label=a["fy_label"], prev_fy_sales_growth=a["sales_growth"], prev_fy_pretax_margin=a["pretax_margin"],
                     prev_fy_pretax_margin_note=a["pretax_margin_note"], tax_rate=a["tax_rate"], tax_note=f'{a["tax_note"]} ({p["source"]})',
                     groups=a["groups"], groups_basis=a["groups_basis"], normalization=f'{h["normalization"]}; {y} ' + (f'${money(a["eps_normalized"])}' if a["eps_normalized"] is not None else f'left out: {a["eps_excluded"]["note"]}'),
                     extended=f'{h["extended"]}, FY{y[2:]} from {p["source"]} ({p["published"]})')
    latest = prints[-1]
    i = public.index(latest)
    assert i > 0, (as_of, "the fact sheet needs the print before the latest one")
    prev = (public[i - 1]["lic_pct"], public[i - 1]["quarter"] + (", infrastructure services not counted" if (latest.get("lic_scope"), public[i - 1].get("lic_scope")) == ("cloud services", "cloud software") else ", cloud services counted in" if (latest.get("lic_scope"), public[i - 1].get("lic_scope")) == ("licenses", "cloud services") else ""))
    for a, b in LIC_TEXT.get(latest.get("lic_scope"), []):
        assert engine.count(a) == 1, (a, "not once in the engine")
        engine = engine.replace(a, b)
    if min(latest["eps_q"], latest["eps_q_prior"]) < 0:
        a, b = "GAAP EPS ${L['eps_q']:.2f} vs ${L['eps_q_prior']:.2f}", f"GAAP EPS {usd(latest['eps_q'])} vs {usd(latest['eps_q_prior'])}"
        assert engine.count(a) == 1, (a, "not once in the engine")
        engine = engine.replace(a, b)
    eps_hist = {int(k): v for k, v in h["eps_normalized"].items()}
    excluded = {int(k): v["note"] for k, v in h.get("eps_excluded", {}).items()}
    last_fy = max(eps_hist)                        # the last full year in the history: the year before the current one unless that one is excluded
    cur_fy = max(reported(h)) + 1
    fy_e, fy_e_s, fy_h, fy_now = f"FY{cur_fy}E", f"FY{cur_fy % 100:02d}E", f"FY{cur_fy + 2}E", f"FY{cur_fy % 100:02d}"
    next_q = f"Q{latest['q'] % 4 + 1} FY{(latest['fy'] + (latest['q'] == 4)) % 100:02d}"

    # ── no guide in numbers: the last full year's EPS stands, and BASE takes the latest quarter's revenue growth in constant currency ──
    eps_now = eps_hist[last_fy]
    eps_label = f"{fy_e}: no EPS guide in numbers in its releases, FY{last_fy % 100:02d}'s ${money(eps_now)} (GAAP{h.get('eps_item', {}).get(str(last_fy), '')}) stands" + "".join(
        f" (FY{y % 100:02d} is excluded: {excluded[y]})" for y in range(last_fy + 1, cur_fy))
    fwd = [latest["sales_cc_pct"]] * 2
    part = "part_guide" in latest                   # a growth rate for cloud software alone, a part of revenue: display only, and the sentences say what is not guided
    total = "total " if part else ""
    if part:
        for a, b in (("no revenue or EPS guide in its releases to read it against", "no guide of total revenue or EPS in its releases to read it against"),):
            assert engine.count(a) == 1, (a, "not once in the engine")
            engine = engine.replace(a, b)
    # 2022-2026: a guide of total revenue in numbers; the next quarter's in constant currency first, then the last one of the current full year (r2's order)
    qg = latest.get("q_guide")
    fg, fg_print = next(((g, p) for p in reversed(public) for g in p.get("fy_guides", []) if g["fy"] == cur_fy), (None, None))
    assert not (part and (qg or fg)) and (not qg or qg["period"] == next_q), "a guide with no encoding yet"
    fwd_label, fwd_short = f"no {next_q} {total}revenue guide, {latest['quarter']} revenue in constant currency", f"{latest['quarter'][:2]} revenue"
    guide_text = (f"{fy_now}: no EPS, {total}revenue or {'operating ' if part else ''}margin guide in numbers in its releases (BASE takes {latest['quarter']} revenue growth in constant currency); the {latest['quarter']} "
                  f"release's first quoted sentence, display only: '{latest['outlook']}'"
                  .replace("first quoted sentence", latest.get("outlook_kind", "first quoted sentence"))
                  + (f"; on its five-year plan, for non-GAAP EPS, display only: '{latest['plan_quote'].strip('“”').rstrip('.')}'" if "plan_quote" in latest else "")
                  + (f"; on cloud SaaS and PaaS alone, a part of revenue, display only: '{latest['part_guide']}'" if part else ""))
    fwd_note = f"no {total}revenue guide: the latest quarter's revenue growth in constant currency, as the release prints it"
    fy_growth, fy_label, cat3 = sum(fwd) / 2, f"{fwd_label}, applied to the year", None
    if fg:
        said = f"the {fg_print['quarter']} release" if fg_print is not latest else "its latest release"
        fy_growth = fg["pct"] if fg["usd_b"] is None else (fg["usd_b"] / h["revenue_usd_b"][str(cur_fy - 1)] - 1) * 100
        fy_label = f"the {fy_now} revenue guide of {said}, {fg['short']}"
    if qg or fg:
        assert qg or fg["pct"] is not None, "a full-year guide in dollars as BASE has no encoding yet"
        fwd = [qg["lo"], qg["hi"]] if qg else [fg["pct"]] * 2
        what = f"{next_q} guide of total revenue in constant currency" if qg else f"{fy_now} guide of total revenue"
        fwd_label = f"{next_q} revenue guide in constant currency" if qg else f"{fy_now} revenue guide of {said}, no currency stated"
        fwd_short, fwd_note = f"{(next_q if qg else fy_now).split()[0]} revenue guide", f"{fwd_label}: '{(qg or fg)['quote']}'"
        rng = f"{fwd[0]:+g}%" if fwd[0] == fwd[1] else f"+{fwd[0]:g}-{fwd[1]:g}%"
        a, b = "no revenue or EPS guide in its releases to read it against", f"the {what} to read it against: {rng}"
        assert engine.count(a) == 1, (a, "not once in the engine")
        engine = engine.replace(a, b)
        guide_text = (f"{what}: '{(qg or fg)['quote']}'" + (f" ({fg_print['quarter']} release, {fg_print['published']}; the last guide of it in numbers)" if not qg else "")
                      + (f"; {fy_now}: '{fg['quote']}'" if qg and fg else "") + (f" ({fg_print['quarter']} release)" if qg and fg and fg_print is not latest else "")
                      + f"; no {'GAAP ' if 'eps_guide' in latest else ''}EPS or operating margin guide in numbers in its releases; the {latest['quarter']} release's {latest.get('outlook_kind', 'first quoted sentence')}, display only: '{latest['outlook']}'")
        cat3 = f"(3) The {fy_now} guide — " + (f"total revenue {fg['short']}" if fg else "none in numbers for the year") + f", no {'GAAP ' if 'eps_guide' in latest else ''}EPS or operating margin in numbers; the {latest['quarter']} print carried GAAP EPS of {usd(latest['eps_q'])}"
    if "eps_guide" in latest:
        guide_text = guide_text.replace(f"{fy_now}: no EPS,", f"{fy_now}: no GAAP EPS,")
        guide_text += f"; its EPS guide is for non-GAAP EPS, which also removes stock-based compensation and amortization, display only: '{latest['eps_guide']}'"
        eps_label = eps_label.replace("no EPS guide in numbers", "no GAAP EPS guide in numbers")
    if "guide_words" in latest:
        guide_text += f"; the release on growth, in words or for a part of the business or a later year, display only: '{latest['guide_words'].rstrip('.')}'"
    # the purchases, display only: the latest note, and a completed purchase until the next 10-K
    notes = [x for x in facts["notes"] if x["published"] <= as_of]
    assert all(set(x) <= NOTE_KEYS and x["topic"] in ("deal", "financing", "outlook") for x in notes), "a note with no encoding yet"
    shown = [x for k in ("deal", "financing", "outlook") for x in [n for n in notes if n["topic"] == k][-1:] if not x.get("ends") or x["published"] > h["published"]]
    guide_text += "".join(f"; {x['text']} ({x['published']}, display only): '{x['quote'].rstrip('.')}'" for x in shown)

    d_ = [d for d in facts["dividends"] if d["published"] <= as_of][-1]
    dividend = round(d_["quarterly"] * 4, 4)

    # ── market statistics, prices truncated at AS_OF ──
    days = sorted(d for d in px if d <= as_of)
    close = px[as_of][2]
    yr = [d for d in days if d > minus_years(as_of, 1)]
    low52, high52 = min(px[d][1] for d in yr), max(px[d][0] for d in yr)
    common = [d for d in yr if d in spx]
    ra = [math.log(px[common[i]][2] / px[common[i - 1]][2]) for i in range(1, len(common))]
    rm = [math.log(spx[common[i]][2] / spx[common[i - 1]][2]) for i in range(1, len(common))]
    ma, mm = sum(ra) / len(ra), sum(rm) / len(rm)
    vol = (sum((x - ma) ** 2 for x in ra) / len(ra)) ** 0.5 * 252 ** 0.5
    beta = (sum((x - ma) * (y - mm) for x, y in zip(ra, rm)) / len(ra)) / (sum((y - mm) ** 2 for y in rm) / len(rm))
    eps = {**eps_hist, cur_fy: eps_now}
    fy = lambda d: min(fiscal_year(d), cur_fy)     # a day after the year's end keeps that year's EPS until the Q4 release
    window = [d for d in days if d > minus_years(as_of, 10) and (not h["pe_window_start"] or d >= h["pe_window_start"])]
    gone = sorted({fy(d) for d in window} & set(excluded))      # an excluded year's own days leave the window
    window = [d for d in window if fy(d) not in excluded]
    assert all(fy(d) in eps for d in window), (as_of, "P/E window needs EPS for every fiscal year")
    years = (dt.date.fromisoformat(as_of) - dt.date.fromisoformat(window[0])).days / 365.25
    window_label = ("10-yr" if years > 9.9 else f"{years:.1f}-yr") + "".join(f" ex-FY{y % 100:02d}" for y in gone)
    pe = {d: px[d][2] / eps[fy(d)] for d in window}
    srt = sorted(pe.values())
    qtl = lambda p: round(srt[int(p * (len(srt) - 1))], 1)
    pctl = {"p5": qtl(.05), "p10": qtl(.10), "p25": qtl(.25), "median": qtl(.5), "p75": qtl(.75), "p90": qtl(.9), "max": round(srt[-1], 1)}
    pe_now_pctl = round(sum(v <= close / eps_now for v in srt) / len(srt) * 100)
    yearly = []
    for y in sorted({d[:4] for d in window}):
        dd = min((d for d in window if d.startswith(y)), key=lambda d: pe[d])
        yearly.append((y, round(pe[dd], 1), dd))
    ref = min(yr, key=lambda d: px[d][2])

    # ── era-dependent text: which live themes the company's own 10-K brings into scope ──
    live = sorted((t["live_from"], k, t["scope"]) for k, t in retro_tool.load_taxonomy()["themes"].items() if t["live_from"] <= as_of)
    reads = h.get("theme_reads", {})               # a later theme's reading on the 10-K's own words, one per vintage
    cloud = h.get("cloud") if any(k == "CLOUD" for _, k, _ in live) else None
    genai = h.get("genai") if any(k == "GENAI" for _, k, _ in live) else None
    assert not genai or cloud, "GENAI without CLOUD has no encoding yet"
    other = [x for x in live[1:] if not (cloud and x[1] == "CLOUD") and not (genai and x[1] == "GENAI")]
    assert live[0][1] == "OFFSHORE" and all(k in reads for _, k, _ in other), (as_of, "a live theme needs its reading of Oracle's own filings first", live)
    share = f"{h.get('consulting_label', 'consulting was')} {h['consulting_share_pct']:.1f}% of revenue in that 10-K"
    if cloud:
        scope = next(sc for _, k, sc in live if k == "CLOUD")
        why = (f"{h['why']}. CLOUD, live and scoped to '{scope}', is on the watch list, company-acknowledged, with no market read; OFFSHORE is scoped to "
               f"'{live[0][2]}' ({share})")
        if genai:
            why += f"; GENAI, live and scoped to '{next(sc for _, k, sc in live if k == 'GENAI')}', is on the watch list too, company-acknowledged, with no market read"
    else:
        why = f"{h['why']}. No disruption theme in the registry covers enterprise software on this date (OFFSHORE is scoped to '{live[0][2]}'; {share})"
    why += "".join(f"; {k}, scoped to '{sc}', {reads[k]}" for _, k, sc in other)
    watch, factors, evidence = [], [], []
    sig_name, trigger = "Disruption theme: none in scope", "No live theme covers software makers"
    theme_summary = "no disruption theme has dated evidence"
    if cloud:       # the MSFT CLOUD rule: the 10-K's competition words put it on the watch list; the factor pair nets to zero and the signal stays at 2/4
        val_word = "a premium" if pe_now_pctl >= 70 else "a discount to its own history" if pe_now_pctl <= 30 else "near its own median"
        watch = [{"theme": "CLOUD", "status": "live, company-acknowledged; no market read",
                  "reason": (f"Live: Oracle's own {cloud['doc']} says '{cloud['risk_quote']}'" + (f" and '{cloud['more_quote']}'" if "more_quote" in cloud else "") +
                             (f", and names '{cloud['adoption_quote']}' among the factors that affect its sales." if "adoption_quote" in cloud else "") +
                             f" It adds that '{cloud['price_quote']}'. It sells such services itself: '{cloud['own_quote']}'{'' if cloud['own_quote'].endswith('.') else '.'} The stock trades at {close / eps_now:.1f}x "
                             f"{fy_e_s}: {val_word}. Re-file as DISRUPTION_EXPOSED (CLOUD) only if dated evidence shows the market pricing cloud "
                             "substitution of Oracle's licensed software specifically.")}]
        factors = [("Cloud services: Oracle sells its applications and database by subscription as well", 0.2, 0.10),
                   (f"Cloud competition ({cloud['doc']}): '{cloud.get('adoption_quote', 'competitive alternatives to buying software and hardware')}'", -0.2, 0.10)]
        evidence = [h["sources"][0]]
        sig_name, trigger = "Cloud: net effect on licenses", "Customers move to rivals' cloud software"
        theme_summary = "cloud is live and company-acknowledged; no dated evidence ties the multiple to it"
        if genai:   # a second theme joins the list; the signal and the factor pair stay with CLOUD (the MSFT rule), so text only
            watch.append({"theme": "GENAI", "status": "live, company-acknowledged; no market read",
                          "reason": (f"Live: Oracle's own {genai['doc']} says '{genai['field_quote']}' and '{genai['risk_quote']}'. It sells enterprise applications, and AI services of its own: "
                                     f"'{genai['own_quote']}'{'' if genai['own_quote'].endswith('.') else '.'} The stock trades at {close / eps_now:.1f}x {fy_e_s}: {val_word}. Re-file as DISRUPTION_EXPOSED (GENAI) "
                                     "only if dated evidence shows the market pricing generative-AI substitution of Oracle's applications or database specifically.")})
    cc = lambda v: f"{v:+.0f}%"
    hardware = "" if "hw_m" not in latest else (f"{latest.get('hw_name', 'hardware systems')} ${latest['hw_m']:,.0f}M " + (f"({pct(latest['hw_prior_m'], latest['hw_m']):+.1f}% in dollars); " if latest["hw_prior_m"] else "(none a year earlier); "))
    hardware += f"the release names the new license line '{latest['lic_line']}'; " if "lic_line" in latest else ""
    licenses = f"new licenses {cc(latest['lic_cc_pct'])}"
    if "lic_parts" in latest:
        (_, new_m, _, _), (cl, cl_m, _, cl_cc) = latest["lic_parts"]
        licenses += f", {cl} {cc(cl_cc)}, " + ", ".join(f"{n} {cc(g)}" for n, _, _, g in latest["cloud_lines"])
        hardware += (f"signal 1 adds new licenses (${new_m:,.0f}M) and {cl} (${cl_m:,.0f}M), " +
                     ("one line in the older reports; " if latest["lic_scope"] == "cloud software" else "because the release reports platform services in one line with infrastructure services; "))
    support = "updates and support"
    if latest.get("lic_scope") == "licenses":
        licenses, support = f"licenses {cc(latest['lic_cc_pct'])}", "cloud services and license support"
        hardware += "the release reports cloud services in one line with license support: signal 1 follows licenses alone, signal 2 that line; "
    support_cc = f"{support} {cc(latest['sup_cc_pct'])}" if latest["sup_cc_pct"] is not None else ""
    if latest.get("lic_scope") == "software license":
        (cl, cl_m, _, cl_cc), (sp, sp_m, _, sp_cc) = latest["sup_parts"]
        licenses, support_cc = f"software licenses {cc(latest['lic_cc_pct'])}", f"{cl} {cc(cl_cc)}, {sp} {cc(sp_cc)}"
        hardware += f"signal 1 follows software licenses alone, signal 2 adds {cl} (${cl_m:,.0f}M) and {sp} (${sp_m:,.0f}M), one line in the older reports; "
    if "recast_note" in latest:
        hardware += latest["recast_note"] + "; "
    activity = (f"In constant currency: {licenses}, {support_cc}, total revenue {cc(latest['sales_cc_pct'])}; services "
                f"{latest['svc_pct']:+.1f}% in dollars; {hardware}{latest['items_note']}; the release's non-GAAP EPS, ${latest['eps_non_gaap']:.2f} vs ${latest['eps_non_gaap_prior']:.2f}, also "
                f"removes stock-based compensation and that amortization: not used" + (f"; remaining performance obligations, display only: '{latest['rpo_quote']}'" if "rpo_quote" in latest else ""))

    after_print = [p for p in prints if p["published"] < as_of and not any(p["published"] < d < as_of for d in days)]
    tag = f"(day after the {after_print[-1]['quarter']} print)" if after_print else f"(pre-{next_q} print)"
    same_day = [p for p in prints if p["published"] == as_of]
    if same_day:
        assert "before the open" in same_day[-1]["release_time"], (as_of, same_day[-1]["quarter"], "released on AS_OF, not before the open")
        tag = f"(day of the {same_day[-1]['quarter']} print, public before the open)"

    company, exchange = h["company"], h["exchange"]
    listing = [x for x in facts.get("listings", []) if x["published"] <= as_of and x["effective"] <= as_of and x["effective"] > h["published"]][-1:]
    if listing:
        exchange = listing[0]["exchange"]
    ids = list(h["sources"]) + [x["note_source"] for x in h["excluded"].values()] + [x["source"] for x in h.get("eps_excluded", {}).values()] + [p["source"] for p in prints] + [public[i - 1]["source"], d_["source"]] + [x["source"] for x in shown + listing]
    sources = [dict(id=x, **facts["sources"][x]) for x in dict.fromkeys(ids)]
    sources.append({"id": "Y0", "published": as_of,
                    "title": f"Yahoo Finance daily prices, {company} common stock ({exchange}: {h['symbol']}) and S&P 500, truncated at AS_OF",
                    "url": f"https://finance.yahoo.com/quote/{SYMBOL}/history",
                    "supports": f"close ${close:.2f} as traded on AS_OF, 52-week range, realized vol, beta, the {window_label} P/E distribution"})
    for s in sources:
        assert s["published"] <= as_of, (as_of, s["id"])

    LATEST = {k: latest[k] for k in ("quarter", "release", "sales_b", "sales_pct", "sales_cc_pct", "lic_pct", "sup_pct", "def_pct", "op_margin", "op_margin_bp",
                                     "eps_q", "eps_q_prior")}
    rev = {int(k): v for k, v in h["revenue_usd_b"].items()}
    shares = {int(k): v for k, v in h["diluted_shares_m"].items()}
    fy_rev = rev[max(rev)] * (1 + fy_growth / 100)
    R = repr
    J = lambda s: json.dumps(s, ensure_ascii=False)
    head = f'''#!/usr/bin/env python3
"""
ORCL Signal Model  ·  RETROSPECTIVE as of {as_of}  {tag}  (methodology v2, retro method r2)
──────────────────────────────────────────────────────────────────────
{company} ({exchange}: {h["symbol"]})  ·  {h["business_line"]}
Generated by retro/build_orcl.py from retro/facts/ORCL.json: the constants below are the facts public on
AS_OF; the engine underneath derives every scenario input from them by frozen rules. Do not edit by hand.

Format: segment bridge → signal dashboard → bear anatomy → updated EPP →
        conservative growth → volatility context → probability → robustness
"""

# ── RETROSPECTIVE FRAME ───────────────────────────────────────────────────────
TICKER      = "{SYMBOL}"
LISTED_SYMBOL = "{h["symbol"]}"   # the listing on AS_OF
COMPANY     = {R(company)}
AS_OF       = "{as_of}"
PRICE_DATE  = "{as_of}"
METHODOLOGY = ("house v2 (EPP-distance adjustment), 6-section format; retro method r2: scenario inputs "
               "derived from dated facts by frozen rules (retro/README.md); enterprise software signals")
SOURCES = {json.dumps(sources, ensure_ascii=False, indent=4)}

# Durability as judged on AS_OF from the dated facts above.
PIT_PROFILE = {{
    "kind": "CYCLICAL",
    "risk": 2,
    "why": {R(why)},
    "theme_watch": {R(watch)},
    "evidence": {R(evidence)},
}}

# ── FACTS: market (prices truncated at AS_OF, as traded on each day) ──────────
CURRENT_PRICE   = {close:.2f}   # USD, {exchange} close {as_of}
REQUIRED_RETURN = 0.15
HORIZON_YEARS   = 2
PE_PCTL         = {R(pctl)}   # current-FY P/E over the window below
PE_NOW_PCTL     = {pe_now_pctl}    # share of those daily P/Es at or below the AS_OF one
WINDOW_LABEL    = {R(window_label)}   # P/E window: {window[0]} .. AS_OF
YEARLY_MIN_PE   = {R(yearly)}   # (calendar year, lowest P/E, date)
VOL_ANNUAL_PCT  = {vol:.3f}   # 1-yr realized, daily log returns
VOL_BETA        = {beta:.2f}    # 1-yr beta vs S&P 500
VOL_52W_LOW     = {low52:.2f}
VOL_52W_HIGH    = {high52:.2f}
REF_LOW         = {px[ref][2]:.2f}   # lowest close of the last 52 weeks, {ref}
REF_LOW_LABEL   = {R(MONTHS[int(ref[5:7]) - 1])}

# ── FACTS: company history ({", ".join(h["sources"])}, vintage {h["published"]}{h["extended"]}) ──
EPS_NORM      = {R(eps_hist)}   # {h["normalization"]}
REVENUE_HIST  = {R(rev)}   # revenue, USD bn
SHARES_HIST   = {R(shares)}   # average diluted shares, millions
FY_E, FY_E_S, FY_H, FY_PREV = {R(fy_e)}, {R(fy_e_s)}, {R(fy_h)}, {R(h["fy_label"])}
PREV_FY_MARGIN = {h["prev_fy_pretax_margin"]}   # pretax margin, {h["prev_fy_pretax_margin_note"]}
CHECK_PRETAX_MARGIN = PREV_FY_MARGIN
TAX_RATE      = {num_lit(str(h["tax_rate"]), as_of)}   # {h["tax_note"]}
CONS_DIVIDEND = {dividend:.2f}   # {d_["note"]} ({d_["source"]})
VOL_DIVIDEND  = CONS_DIVIDEND
MARGIN_SIGNAL_NAME = "Operating margin change"

# ── FACTS: latest print ({latest["source"]}, published {latest["published"]}) and {fy_now} guide ──
LATEST          = {R(LATEST)}
PREV_LIC        = {R(prev)}
EPP_TODAY_EPS   = {eps_now}   # {eps_label}
EPS_LABEL       = {R(eps_label)}
FWD_GUIDE       = {R(tuple(fwd))}   # {fwd_note}
FWD_GUIDE_LABEL, FWD_PERIOD, FWD_BASIS_SHORT = {R(fwd_label)}, {R(latest["quarter"] if not (qg or fg) else next_q if qg else fy_now)}, {R(fwd_short)}
GUIDE_TEXT      = {R(guide_text)}
MARGIN_GUIDED   = False   # no margin guide, so no guided step; the signal uses the latest quarter's change
FY_MARGIN_BASE  = PREV_FY_MARGIN
FY_REVENUE_B    = {fy_rev:.2f}
FY_REVENUE_LABEL = {R(fy_label)}
SHARES_DIL_B    = {num_lit(f"{latest['diluted_shares_m'] / 1000:.4f}", as_of)}
GROUPS          = {R([tuple(g) for g in h["groups"]])}
GROUPS_BASIS    = {R(h["groups_basis"])}
NEXT_PRINT      = {R(latest["next_print"])}
SHARE_GAIN_TEXT = {R(f"Franchise: {h['fy_label']} revenue {h['prev_fy_sales_growth']:+.1f}%, " + ", ".join(f"{n} {g:+.1f}%" if g is not None else f"{n} new" for n, _, g in h["groups"]) + f"; {latest['quarter']} operating margin {latest['op_margin']:.2f}% ({latest['op_margin_bp']:+.0f}bp)")}
BALANCE_TEXT    = {R((f"Net debt ${latest['net_debt_m'] / 1000:.2f}B" if latest["net_debt_m"] > 0 else f"Net cash ${-latest['net_debt_m'] / 1000:.2f}B") + f" at {latest['net_debt_date']} (borrowings against cash and marketable securities in its release), " + (f"dividend ${dividend:.2f} a year" if dividend else "no dividend"))}
ACTIVITY_TEXT   = {R(activity)}
CAPITAL_RETURN  = {R((f"a dividend of ${dividend:.2f} a year; " if dividend else "no dividend; ") + latest["buyback_note"])}
THEME_FACTORS   = {R(factors)}
THEME_SIGNAL_NAME    = {J(sig_name)}
THEME_SIGNAL_TRIGGER = {J(trigger)}
THEME_SUMMARY        = {J(theme_summary)}
KEY_TRIGGER_TAIL     = {J(h.get("trigger_tail", "Weak\n  economic conditions 'have negatively affected' revenues before, by the company's own account."))}
CATALYST_3      = {R(cat3 or f"(3) A {fy_now} guide — none {'of total revenue, EPS or operating margin ' if part else ''}in numbers in its releases; the {latest['quarter']} print carried GAAP EPS of {usd(latest['eps_q'])}")}
CATALYST_4      = {R(f"(4) Deferred revenues — ${latest['raw']['def_m'] / 1000:.2f}B, {latest['def_pct']:+.1f}% on the year: {'cloud services and support' if latest.get('lic_scope') == 'licenses' else 'cloud and software support' if latest.get('lic_scope') == 'software license' else 'support'} billed ahead")}
'''
    os.makedirs(os.path.join(out, as_of), exist_ok=True)
    with open(os.path.join(out, as_of, "model.py"), "w", encoding="utf-8") as fh:
        fh.write(head + engine)
    return tag, latest["quarter"], "CLOUD (watch)" if cloud else "none"


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("dates", nargs="*")
    ap.add_argument("--weekly", nargs=2, metavar=("START", "END"))
    ap.add_argument("--out", default=OUT, help="output folder (default staging/retrospective/ORCL)")
    a = ap.parse_args()
    with open(FACTS, encoding="utf-8") as fh:
        facts = json.load(fh)
    with open(ENGINE, encoding="utf-8") as fh:
        engine = fh.read()
    raw, spx = load_series(SYMBOL), load_series("^GSPC")
    dates = list(a.dates)
    if a.weekly:
        dates += weekly_dates(a.weekly[0], a.weekly[1], sorted(raw), facts["prints"])
    for d in sorted(set(dates)):
        tag, q, stage = build(d, facts, raw, spx, engine, os.path.abspath(a.out))
        print(f"{d}  {tag:<46}  latest print {q:<8}  theme evidence: {stage}")


if __name__ == "__main__":
    main()
