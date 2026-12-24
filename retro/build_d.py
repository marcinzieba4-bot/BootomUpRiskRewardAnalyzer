#!/usr/bin/env python3
"""
Build D retrospective models from the dated fact sheet (retro/facts/D.json).

The D sibling of build_etr.py (the electric utility builder of the ETR series, itself the NEE and SO builder): the same frozen rules (retro
method r2), the same weekly dates and the same market statistics, with Dominion's own signals (retro/templates/d_engine.py.tmpl). For
each as-of date the builder
  1. selects only the history vintage, prints, guides and dividends whose 'published' date is <= AS_OF,
  2. computes every market statistic from daily prices truncated at AS_OF, as traded (every built date follows the 2007-11-20 two-for-one
     split, so Yahoo's split-adjusted close is the close as traded and the window's earlier days are on the AS_OF share basis),
  3. writes <OUT>/<AS_OF>/model.py = those facts + the frozen engine, which derives every scenario input by rule.

The company is Dominion Resources, Inc., NYSE: D, on every date of the range, a holding company of regulated electric and gas utilities
(Dominion Virginia Power; Dominion East Ohio, Peoples and Hope), merchant generation and gas transmission and storage (Dominion Generation,
Dominion Energy). Its 10-K is a combined filing with subsidiary registrants: the parent's consolidated figures and per-share data are used.
Its fiscal year is the calendar year (retro/README.md, "D"):
  - EPS is the company's operating EPS (GAAP earnings 'adjusted for certain items') where every item it excludes is a one-off (the ACN
    rule), and GAAP diluted EPS (before the extraordinary item and cumulative effects, from continuing operations where reported) where no
    filing prints an operating figure (1997-1999) or the operating figure also removes a business's recurring results (2008: Peoples' and
    Hope's earnings; the WM 'Further Adjusted' and ETR 2004 and 2006 rules); each year from the latest filing that reports it. Per-share
    figures published before the 2007-11-20 split are divided by 2 (the shared on_basis helper).
  - Current-FY EPS is the midpoint of the latest operating EPS guidance range for the year while its basis is usable; from the date a
    filing states that the operating measure and guidance leave Peoples' and Hope's earnings out ('unused_from': the Q1 2008 release for
    2008, the Q4 2008 release for 2009), no GAAP range being published, the last full year's EPS stands (the rollover rule, the ETR
    2019-2021 reading). FY2007 has no guide in any filing (the January 2008 dates take FY2006's).
  - No filing guides revenue or a margin in numbers: BASE is the latest quarter's operating revenue growth as reported plus the buyback
    (the UNP, NEE and ETR rule), and the margin signal uses the latest quarter's change in the operating earnings margin.
  - The quarterly EPS signal is the operating EPS where every item excluded in both quarters is a one-off, the reported EPS otherwise.
A Q4 release comes weeks before its 10-K, so a Q4 print carries its year's actuals (fy_actual) until the 10-K, with the earlier years the
release restates ('restates': FY2006's EPS in the Q4 2007 release, FY2007's revenue in the Q4 2008 release), the history kept at the ten
fiscal years to the latest one. No disruption theme in taxonomy_eras.json is live for an electric utility in 2008-2009 (OFFSHORE is scoped
to IT services), so the watch list is empty; the builder refuses events, a change of company name, a split or distribution it has no
record for and any live theme beyond OFFSHORE until Dominion's reading is decided on its own words.

(D 2014-2017) The same rules on the FY2013-FY2016 vintages and the releases of Q4 2013 to Q3 2017: a print's revenue from a later 10-Q is
'rev_later' like a Q4 print's from the 10-K; the segments renamed in 2017 (Power Delivery, Power Generation, Gas Infrastructure) are the
same lines ('gen_label', 'segment_note'); Dominion Energy, Inc. from 2017-05-11 ('company_names', the SPGI and NEE encoding); from
ECOMMERCE's 2015-01-01 every live theme is read on the vintage's own 10-K ('theme_reads', the ETR encoding), and from the FY2016 10-K,
which names Wexpro's gas reserves, ENERGY_TRANSITION is on the watch list (text only; the SO and NEE rule).

(D 2018-2021) The same rules on the FY2017-FY2020 vintages and the releases of Q4 2017 to Q3 2021, each print's revenue from the release's
own statement of income: every year's reconciliation leaves the decommissioning trusts' net gains or losses out (and from 2020 the
mark-to-market impact of economic hedging activities, a recurring mark too), so each year is GAAP (from continuing operations where
reported) and each year's operating guide gives no field from its first such release; FY2019 and FY2020 are excluded as distorted
('eps_excluded' in the vintages, 'excluded' on the Q4 prints); from the December 2019 realignment the signals read the successor segments
('gen_parts', 'infra_parts', 'signal_note'), the prints' EPS from continuing operations where the release prints it; EV and CRYPTO join the
themes read on each vintage's 10-K (out of scope); the 8-K/A of 2018-02-27 revises the Q4 2017 release's reported earnings ('revisions').

(D 2022-2026) The same rules on the FY2021-FY2025 vintages (Item 6 reserved: each statement of income's three years, the earlier years
carried) and the releases of Q4 2021 to Q3 2026: every year's reconciliation still leaves the decommissioning trusts' and the hedging marks
out (and from the Q4 2024 release the pension and OPEB plans' mark-to-market, read as recurring too), so each year is GAAP from continuing
operations and each year's operating guide gives no field from its Q1 release; FY2022 is excluded as distorted; from the Q3 2023 release no
segment succeeds Gas Distribution, so the delivery and energy signal is n/r through d3_engine.py.tmpl (nr3_engine); GENAI and GLP1 join the
themes read on each vintage's 10-K (out of scope); ENERGY_TRANSITION leaves the watch list with the FY2023 10-K (Wexpro under sale, then
sold); the pending NextEra Energy merger is text only ('pending_deals').

Weekly dates (--weekly START END): one per ISO week, the week's last trading day, except in a week with an earnings release, where it
is the first trading day after it. Every release of the range came before the open, but the Q1 2009 release (accepted 09:32 ET, during
the session); the Q3 2009 release came on a Friday (2009-10-30), so that week is dated the release day and the print meets that day's
close.

Output goes to staging/retrospective/D until the series is added to the archive (--out archive/retrospective/D).

Usage
  python3 retro/build_d.py --weekly 2008-01-01 2009-12-31
  python3 retro/build_d.py --weekly 2010-01-04 2013-12-31
  python3 retro/build_d.py --weekly 2014-01-06 2017-12-31
  python3 retro/build_d.py --weekly 2018-01-01 2021-12-31
  python3 retro/build_d.py --weekly 2022-01-03 2026-12-11
  python3 retro/build_d.py 2008-01-31
Then: python3 retro/retro_tool.py --archive staging/retrospective run staging/retrospective/D/<AS_OF>
"""
import argparse
import copy
import datetime as dt
import json
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, ".."))
sys.path.insert(0, HERE)
import retro_tool  # noqa: E402
from build_acn import MONTHS, load_series, minus_years, weekly_dates  # noqa: E402
from build_unp import money, on_basis  # noqa: E402

FACTS = os.path.join(HERE, "facts", "D.json")
ENGINE = os.path.join(HERE, "templates", "d_engine.py.tmpl")
ENGINE_NR = os.path.join(HERE, "templates", "d2_engine.py.tmpl")     # (D 2010-2013) the None-tolerant copy: nr_engine(ENGINE)
ENGINE_NR3 = os.path.join(HERE, "templates", "d3_engine.py.tmpl")    # (D 2022-2026) the delivery and energy line n/r: nr3_engine(ENGINE)
OUT = os.path.join(ROOT, "staging", "retrospective", "D")
SYMBOL = "D"                     # the series key and Yahoo's symbol; the listing of each date comes from 'listings'
# rule T, the engine's signal thresholds over 1997-2006 (the FY2006 10-K, the vintage public on 2008-01-04): (BEAR, BASE, BULL, XBULL);
# the builder re-derives them from the fact sheet's raw figures
ENGINE_THRESHOLDS = {"gen": (-46, -22, 3, 29), "infra": (-52, -18, 16, 19), "revenue": (-47, -16, 14, 68), "eps": (-25, -6, 13, 27),
                     "margin": (-540, -220, 100, 340)}
RULE_T_KEYS = {"gen": (1, False), "infra": (1, False), "revenue": (1, False), "eps": (1, False),
               "margin": (10, False)}           # (rounding unit, lower is better)
FIRST_FACT = "1998-01-01"          # every fact is published after it: a split of the price data before it (1992) restates nothing
GUIDE_KEYS = {"fy", "published", "source", "doc", "eps_lo", "eps_hi", "display", "basis"}
# items the company excludes from operating earnings that are a business's own recurring results (the fact sheet's EPS basis per print)
RECURRING = {"Peoples and Hope operations",
             # (D 2010-2013) a business's own results or a recurring mark (retro/README.md, "D 2010-2013")
             "Peoples operations", "Net gains (losses) in nuclear decommissioning trust funds", "Net gain in nuclear decommissioning trust funds",
             "Kewaunee operations", "Brayton Point, Kincaid, Elwood operations", "Kewaunee", "Kewaunee power station",
             "Fossil fuel-fired merchant power stations",
             # (D 2014-2017) the trusts' gains under their Q1 2017 label (retro/README.md, "D 2014-2017")
             "Net gain on NDT funds",
             # (D 2018-2021) the trusts' gains or losses under their 2018-2021 labels, and the mark-to-market impact of economic hedging
             # activities listed from Q1 2020, a recurring mark (retro/README.md, "D 2018-2021")
             "Net loss on NDT funds", "Net (gain) loss on NDT funds", "Net loss (gain) on NDT funds",
             "Mark-to-market impact of economic hedging activities",
             # (D 2022-2026) the trusts' labels of 2022-2026 and, from the Q4 2024 release, the mark-to-market of the pension and OPEB plans,
             # listed with the other two as a 'net market' item (retro/README.md, "D 2022-2026")
             "Net gain (loss) on NDT funds", "Net loss on Nuclear Decommissioning Trust (NDT) funds", "Mark-to-market of pension and OPEB plans"}
# (D 2014-2017) the live themes whose reading a vintage carries on its own 10-K's words ('theme_reads', from the FY2013 vintage; the ETR
# encoding): from ECOMMERCE's 2015-01-01 every live theme's reading is printed, and ENERGY_TRANSITION goes on the watch list where the
# vintage's 10-K names reserves of Dominion's own ('reserves_quote', 'transition_quote': the FY2016 10-K's Wexpro; the SO and NEE rule)
READ_THEMES = {"OFFSHORE", "CLOUD", "ECOMMERCE", "STREAMING", "ENERGY_TRANSITION",
               "EV", "CRYPTO",         # (D 2018-2021) EV from 2020-01-01 and CRYPTO from 2020-10-21, read on each vintage's 10-K (out of scope)
               "GENAI", "GLP1"}        # (D 2022-2026) GENAI from 2022-11-30 and GLP1 from 2023-08-08, read on each vintage's 10-K (out of scope)
FY_ACTUAL_KEYS = {"fy", "fy_label", "eps_normalized", "eps_basis", "revenue_usd_b", "diluted_shares_m", "normalization_note", "restates",
                  "margin", "margin_note", "sales_growth", "gen_pct", "infra_pct", "gen_m", "infra_m", "carried_note", "raw",
                  "excluded", "test_note"}       # (D 2010-2013) 'excluded' (a distorted year) and 'test_note' (the one-off test passed)
REVISION_KEYS = {"published", "source", "eps_gaap", "gaap_m", "fy_eps_gaap", "fy_gaap_m", "note", "eps_q", "eps_pct", "fy_eps"}
# (D 2010-2013) the n/r edits of the None-tolerant copy, each asserted once (the NEE and ETR nr_engine encoding): from Q3 2011 the releases
# print no revenue, and a Q4 print's revenue comes only with the next 10-K, so until then revenue growth and the margin are None, score
# BASE and print n/r
NR_EDITS = [
    ("# bridge (its operating segments) and the report wording differ.\n",
     "# bridge (its operating segments) and the report wording differ.\n"
     "# This copy is the one used when the latest print's operating revenue is not yet public (a Q4 release from\n"
     "# 2012 prints none, and the quarter's revenue comes with the next 10-K): a figure not public stays None,\n"
     "# scores BASE and prints \"n/r\" (not reported). Rules, thresholds and weights are those of\n"
     "# d_engine.py.tmpl, line for line (the BKR, SPGI, SCHW, NEE and ETR encoding; retro/README.md, \"D 2010-2013\").\n"),
    ("def _now(v, u):", "def _f(v):\n    return None if v is None else float(v)              # a figure not public on AS_OF stays None\n\n"
                        "def _usd_b(v):\n    return \"n/r\" if v is None else f\"${v:.2f}B\"\n\n"
                        "def _pct2(v):\n    return \"n/r\" if v is None else f\"{v:.2f}%\"\n\n"
                        "def _now(v, u):"),
    ('float(LATEST["sales_pct"])', '_f(LATEST["sales_pct"])'),
    ('else float(LATEST["margin_bp"])', 'else _f(LATEST["margin_bp"])'),
    ("total revenues ${L['sales_b']:.2f}B {L['sales_pct']:+.1f}%; ", "total revenues {_usd_b(L['sales_b'])} {_now(L['sales_pct'], '%')}; "),
    ("operating earnings margin {L['margin']:.2f}% ({L['margin_bp']:+.1f}bp); ",
     "operating earnings margin {_pct2(L['margin'])} ({_now(L['margin_bp'], 'bp')}); "),
    ("operating earnings margin ({L['margin_bp']:+.1f}bp now)", "operating earnings margin ({_now(L['margin_bp'], 'bp')} now)"),
    ("Operating earnings margin — {L['margin_bp']:+.1f}bp in {L['quarter']}:", "Operating earnings margin — {_now(L['margin_bp'], 'bp')} in {L['quarter']}:"),
]


# (D 2022-2026) the n/r edits for the delivery and energy signal: from the Q3 2023 release (the September 2023 realignment, the gas
# distribution operations discontinued) no segment succeeds Gas Distribution, so the signal is None, scores BASE and prints n/r (the
# WMB, SYK and NEE encoding); each edit asserted once
NR3_EDITS = [
    ("# bridge (its operating segments) and the report wording differ.\n",
     "# bridge (its operating segments) and the report wording differ.\n"
     "# This copy is the one used when the latest print has no delivery and energy line (from the Q3 2023 release\n"
     "# no segment succeeds Gas Distribution): the signal stays None, scores BASE and prints \"n/r\". Rules,\n"
     "# thresholds and weights are those of d_engine.py.tmpl, line for line (retro/README.md, \"D 2022-2026\").\n"),
    ('float(LATEST["infra_pct"])', '(None if LATEST["infra_pct"] is None else float(LATEST["infra_pct"]))'),
    ("delivery and energy operating earnings {L['infra_pct']:+.1f}%;", "delivery and energy operating earnings {_now(L['infra_pct'], '%')};"),
    ("the delivery and energy segments ({L['infra_pct']:+.1f}% now)", "the delivery and energy segments ({_now(L['infra_pct'], '%')} now)"),
]


def nr3_engine(engine):
    """(D 2022-2026) The engine with the delivery and energy signal None-tolerant."""
    for old, new in NR3_EDITS:
        assert engine.count(old) == 1, ("an n/r edit must match the engine once", old)
        engine = engine.replace(old, new)
    return engine


def nr_engine(engine):
    """The None-tolerant engine: `engine` with the n/r edits (the sensitivity variants of an engine carry over)."""
    for old, new in NR_EDITS:
        assert engine.count(old) == 1, ("an n/r edit must match the engine once", old)
        engine = engine.replace(old, new)
    return engine


def fiscal_year_end(n):
    """Dominion's fiscal year n is the calendar year n."""
    return dt.date(n, 12, 31)


def fiscal_year(day):
    return dt.date.fromisoformat(day).year


def rule_t_value(k, raw):
    if k == "margin":
        (o0, r0), (o1, r1) = raw
        return round((o1 / r1 - o0 / r0) * 10000, 1)
    a, b = raw
    return round((b / a - 1) * 100, 2)


def rule_t(rt):
    """Rule T thresholds from the annual values (re-derived from the raw figures): XBULL best, BULL median, BASE worst, BEAR one
    median-to-worst step beyond the worst; rounded half up to whole percent and to 10 bp."""
    out = {}
    for k, (unit, lower) in RULE_T_KEYS.items():
        assert (rt[k]["unit"], rt[k]["lower_is_better"]) == (unit, lower), (k, "the fact sheet's unit or direction differs")
        for y, r in rt[k]["raw"].items():
            assert rule_t_value(k, r) == rt[k]["values"][y], (k, y, "a rule-T value differs from its raw figures")
        v = sorted(rt[k]["values"].values())
        assert len(v) >= 2, (k, "rule T needs at least two annual values")
        n = len(v)
        med = v[n // 2] if n % 2 else (v[n // 2 - 1] + v[n // 2]) / 2
        worst, best = (v[-1], v[0]) if lower else (v[0], v[-1])
        r = lambda x: math.floor(x / unit + 0.5) * unit
        out[k] = (r(worst + (worst - med)), r(worst), r(med), r(best))
        assert tuple(rt[k]["thresholds"][s] for s in ("BEAR", "BASE", "BULL", "XBULL")) == out[k], (k, "stored thresholds differ")
    return out


def check_print(p):
    """Re-derive a print's growth rates, margins and EPS growth from its raw published figures (they must match the fact sheet), and
    its EPS basis from the recurring items it names."""
    r = p["raw"]
    pct = lambda a, b: round(round((b / a - 1) * 100, 2), 1)
    if r["infra_parts"]:
        assert r["infra_m"] == sum(x[1] for x in r["infra_parts"]) and r["infra_prior_m"] == sum(x[2] for x in r["infra_parts"]), p["quarter"]
    else:                                          # (D 2022-2026) no segment succeeds Gas Distribution from the Q3 2023 release
        assert r["infra_m"] is None and r["infra_prior_m"] is None and p["infra_pct"] is None, p["quarter"]
    if "gen_parts" in r:                           # (D 2018-2021) Generation read on its successor segments from the 2019 realignment
        assert r["gen_m"] == sum(x[1] for x in r["gen_parts"]) and r["gen_prior_m"] == sum(x[2] for x in r["gen_parts"]), p["quarter"]
    want = {"gen_pct": pct(r["gen_prior_m"], r["gen_m"]), "infra_pct": pct(r["infra_prior_m"], r["infra_m"]) if r["infra_parts"] else None,
            "eps_pct": (pct(p["eps_q_prior"], p["eps_q"]) if p["eps_q_prior"] > 0 else      # a year-ago loss: on its absolute value
                        round(round((p["eps_q"] - p["eps_q_prior"]) / abs(p["eps_q_prior"]) * 100, 2), 1))}
    if r["rev_m"] is not None:                     # (D 2010-2013) a Q4 print's revenue comes with the next 10-K ('rev_later')
        m, m0 = r["op_m"] / r["rev_m"] * 100, r["op_prior_m"] / r["rev_prior_m"] * 100
        want.update({"sales_b": round(r["rev_m"] / 1000, 3), "sales_pct": pct(r["rev_prior_m"], r["rev_m"]),
                     "margin": round(m, 2), "margin_prior": round(m0, 2), "margin_bp": round((m - m0) * 100, 1)})
    else:
        assert all(p[k] is None for k in ("sales_b", "sales_pct", "margin", "margin_prior", "margin_bp")), (p["quarter"], "revenue not public")
    for k, v in want.items():
        assert p[k] == v or abs(p[k] - v) < 1e-9, (p["quarter"], k, p[k], v)
    rec = [n for n, a, b in p["recurring_items"] if n in RECURRING and (a or b)]
    assert len(rec) == len(p["recurring_items"]), (p["quarter"], "a recurring item the builder does not know")
    basis = "as-reported" if rec else "operational"
    assert p["eps_basis"] == basis, (p["quarter"], "EPS basis")
    assert (p["eps_q"], p["eps_q_prior"]) == ((p["eps_op"], p["eps_op_prior"]) if basis != "as-reported" else
                                              (p["eps_gaap"], p["eps_gaap_prior"])), (p["quarter"], "EPS figures")


def money_s(x):
    """A signed dollar figure: $(0.01) for a loss."""
    return f"$({abs(x):.2f})" if x < 0 else f"${x:.2f}"


def apply_later(p, as_of):
    """(D 2010-2013) A print as public on AS_OF: the revenue that a later filing gives ('rev_later', a Q4 print's quarter from the next
    10-K) and the latest 8-K revision of its reported earnings ('revisions'), each from its own date; a print without either is returned
    unchanged."""
    if not p.get("rev_later") and not p.get("revisions"):
        return p
    p = copy.deepcopy(p)
    rl = p.pop("rev_later", None)
    if rl and rl["published"] <= as_of:
        p["raw"].update(rev_m=rl["rev_m"], rev_prior_m=rl["rev_prior_m"])
        p.update({k: rl[k] for k in ("sales_b", "sales_pct", "margin", "margin_prior", "margin_bp")})
        p["rev_source"] = rl["source"]
        p["rev_note"] = rl["note"]
    revs = [r for r in p.pop("revisions", []) if r["published"] <= as_of]
    for r in revs:
        assert set(r) <= REVISION_KEYS, (p["quarter"], "a revision field the builder has no encoding for")
    if revs:
        r = revs[-1]
        p["eps_gaap"], p["raw"]["gaap_m"] = r["eps_gaap"], r["gaap_m"]
        if "eps_q" in r:
            assert p["eps_basis"] == "as-reported", p["quarter"]
            p["eps_q"], p["eps_pct"] = r["eps_q"], r["eps_pct"]
        p["eps_note"] = (f"{p['eps_note']}; revised by the {r['source']} filing of {r['published']}: reported EPS {money_s(r['eps_gaap'])}, "
                         f"FY {money_s(r['fy_eps_gaap'])} ({r['note']})")
        if "fy_eps" in r:
            a = p["fy_actual"]
            assert a["eps_basis"] == "as-reported", p["quarter"]
            a["eps_normalized"] = r["fy_eps"]
            a["normalization_note"] = (f"{a['normalization_note']}; the {r['source']} filing of {r['published']} revises the year's reported EPS "
                                       f"to ${r['fy_eps']:.2f}")
        p["revision_source"] = r["source"]
    return p


def build(as_of, facts, raw, spx, engine, out):
    if as_of not in raw:
        sys.exit(f"{as_of} is not a trading day")
    taxonomy = retro_tool.load_taxonomy()["themes"]
    chart = retro_tool.chart(SYMBOL)
    off = chart["meta"]["gmtoffset"]
    ydate = lambda v: dt.datetime.fromtimestamp(v["date"] + off, dt.timezone.utc).date().isoformat()
    yahoo = {ydate(v): v["numerator"] / v["denominator"] for v in chart.get("events", {}).get("splits", {}).values()}
    # a split record must sit on a split date of the price data, and every split of the price data on or before AS_OF needs one
    # from FIRST_FACT (on_basis restates the per-share facts published before it: the 2-for-1 split of 2007-11-20); a split before every
    # fact (1992) restates nothing; the splits after AS_OF would put the window on the AS_OF share basis (none to the last built date)
    assert all(s["effective"] in yahoo for s in facts["splits"]), "a split's effective date must match the price data"
    assert all(yahoo[s["effective"]] == s["ratio"] for s in facts["splits"] if s["effective"] <= as_of), "a split's ratio must match"
    assert {d for d in yahoo if FIRST_FACT <= d <= as_of} <= {s["effective"] for s in facts["splits"]}, (as_of, "an unencoded split")
    assert not [d for d in yahoo if d > as_of], (as_of, "a split after AS_OF: the D builder has not encoded one yet")
    assert not [s for s in facts.get("distributions", []) if s["published"] <= as_of or s["effective"] <= as_of], \
        (as_of, "the D builder has no distribution encoding")
    fx = retro_tool.split_factor(chart, as_of)
    px = {d: tuple(v * fx for v in hlc) for d, hlc in raw.items()}
    for v in facts["history_vintages"]:            # the fiscal calendar the filings state must match the rule above
        for y, end in v.get("fiscal_year_ends", {}).items():
            assert fiscal_year_end(int(y)).isoformat() == end, (y, end)
    assert rule_t(facts["rule_t"]) == ENGINE_THRESHOLDS, "the engine's thresholds must follow rule T on the fact sheet's values"
    for g in [g for g in facts["guides"] if g["published"] <= as_of]:
        assert set(g) - {"words"} == GUIDE_KEYS, (g["doc"], "a guide field the builder has no encoding for", set(g) ^ GUIDE_KEYS)
        assert g["eps_lo"] <= g["eps_hi"] and g["eps_lo"] > 0, (g["doc"], "a guide must be a positive range")
    events = [e for e in facts["events"] if e["published"] <= as_of]
    if events:
        sys.exit(f"{as_of}: the D builder has no encoding for event kinds {sorted({e['kind'] for e in events})}; decide one first")
    # (D 2014-2017) a name changed since the vintage applies from its publication, until a later vintage carries it (the SPGI and NEE
    # encoding): Dominion Energy, Inc. from the 8-K of 2017-05-10 (accepted after the close, so 2017-05-11)
    renames = [n for n in facts["company_names"] if n["published"] <= as_of]
    facts = {**facts, "prints": [apply_later(p, as_of) for p in facts["prints"]]}
    public = [p for p in facts["prints"] if p["published"] <= as_of]
    for p in public:                               # a print public on AS_OF must match its raw figures
        check_print(p)
    later_splits = [s for s in facts["splits"] if s["effective"] <= as_of]
    basis_note = lambda pub: "".join(f" (per-share figures in this text before the {s['ratio']:g}-for-1 split effective {s['effective']})"
                                     for s in later_splits if pub < s["effective"])
    ratio = lambda pub: math.prod(s["ratio"] for s in later_splits if pub < s["effective"])
    facts, split_ids = on_basis(facts, as_of)
    for g in facts["guides"]:                      # the guides' ranges on the AS_OF share basis (on_basis knows 'eps_guide' only)
        r_ = ratio(g["published"])
        if r_ != 1:
            g["eps_lo"], g["eps_hi"] = g["eps_lo"] / r_, g["eps_hi"] / r_
    public = [p for p in facts["prints"] if p["published"] <= as_of]
    vintages = [v for v in facts["history_vintages"] if v["published"] <= as_of]
    if not vintages:
        sys.exit(f"{as_of}: no history vintage in the fact sheet is public yet")
    h = vintages[-1]                                   # latest annual history public on AS_OF
    tenk = h["fy_label"].replace("FY", "FY20")         # the 10-K the vintage's words come from: a Q4 release moves fy_label on before the year's 10-K is public
    reported = lambda h: {int(k) for k in h["eps_normalized"]} | {int(k) for k in h.get("eps_excluded", {})}
    first_fy = max(reported(h)) + 1
    guide_fy = lambda p: p["fy"] + (1 if p["q"] == 4 else 0)
    prints = [p for p in public if guide_fy(p) >= first_fy]
    if not prints:
        sys.exit(f"{as_of}: no quarterly print after FY{first_fy - 1} is public yet")
    # a Q4 print's full-year actuals extend the annual history from its release until the next 10-K vintage; the history keeps the ten
    # fiscal years to the latest one (the HON, UPS and WM rule)
    h = {**h, "extended": ""}
    for p in prints:
        a = p.get("fy_actual")
        if a and a["fy"] not in reported(h):                      # the 10-K vintage, once out, wins
            assert set(a) <= FY_ACTUAL_KEYS, (p["quarter"], "a full-year field the builder has no encoding for", set(a) - FY_ACTUAL_KEYS)
            y = str(a["fy"])
            keep = lambda d: {k: v for k, v in d.items() if int(k) > a["fy"] - 10}
            rs = a.get("restates", {})               # an earlier year the release republishes (its EPS or revenue), until the 10-K
            assert set(rs) <= {"eps", "revenue_usd_b"} and all(int(k) < a["fy"] for d in rs.values() for k in d), (p["quarter"], rs)
            # (D 2010-2013) a year excluded as distorted (its own days leave the window, a gap after it); a release with no revenue
            # (Q4 2011 on) leaves the year's revenue and margin to the 10-K (the last 10-K's margin stays, display only)
            ex = {y: a["excluded"]} if "excluded" in a else {}
            rv = {y: a["revenue_usd_b"]} if a["revenue_usd_b"] is not None else {}
            h.update(fy_label=a["fy_label"], eps_normalized=keep({**h["eps_normalized"], **rs.get("eps", {}), y: a["eps_normalized"]}),
                     eps_excluded=keep({**h.get("eps_excluded", {}), **ex}),
                     revenue_usd_b=keep({**h["revenue_usd_b"], **rs.get("revenue_usd_b", {}), **rv}),
                     diluted_shares_m=keep({**h["diluted_shares_m"], y: a["diluted_shares_m"]}),
                     normalization=f'{h["normalization"]}; {a["normalization_note"]}' + (f'; {a["test_note"]}' if "test_note" in a else ""),
                     prev_fy_margin=a["margin"] if a["margin"] is not None else h["prev_fy_margin"],
                     prev_fy_margin_note=a["margin_note"] if a["margin"] is not None else f'{h["prev_fy_margin_note"]}; {a["margin_note"]}',
                     check_pretax_note=f'{h["check_pretax_note"]}; {a["carried_note"]}',
                     prev_fy_sales_growth=a["sales_growth"], prev_fy_gen_pct=a["gen_pct"], prev_fy_infra_pct=a["infra_pct"],
                     prev_fy_gen_m=a["gen_m"], prev_fy_infra_m=a["infra_m"],
                     sources=h["sources"] + [p["source"]], extended=f'{h["extended"]}, FY{y[2:]} from {p["source"]} ({p["published"]})')
    latest = prints[-1]
    i = public.index(latest)
    assert i > 0, "the previous quarter must be in the fact sheet"
    prev = (public[i - 1]["gen_pct"], public[i - 1]["quarter"])
    excluded = {int(k): v for k, v in h.get("eps_excluded", {}).items()}
    # (D 2010-2013) a year excluded in place (its EPS in the history's years: the latest year, then a gap) leaves the EPS history and its
    # own days leave the P/E window (the MU, NEM and VMC rule); its revenue and shares stay
    gaps = {y for y in excluded if str(y) in h["eps_normalized"]}
    eps_hist = {int(k): v for k, v in h["eps_normalized"].items() if int(k) not in gaps}
    assert all(y < min(eps_hist) for y in excluded if y not in gaps), "an excluded year inside the history needs its encoding first"
    # a leading excluded year: the history (EPS, revenue and shares) and the P/E window start after it
    lead = max(y for y in excluded if y not in gaps) if set(excluded) - gaps else None
    rev = {int(k): v for k, v in h["revenue_usd_b"].items() if lead is None or int(k) > lead}
    shares = {int(k): v for k, v in h["diluted_shares_m"].items() if lead is None or int(k) > lead}
    top = max(int(k) for k in h["eps_normalized"])
    assert min(rev) == min(shares) == min(eps_hist) and max(shares) == top and max(rev) in (top, top - 1), (as_of, "history spans differ")
    assert max(rev) == top or all(p_.get("fy_actual", {}).get("revenue_usd_b", 0) is None for p_ in prints if p_.get("fy_actual", {}).get("fy") == top), \
        (as_of, "a year without revenue must be a Q4 print's whose release prints none")
    pe_start = f"{lead + 1}-01-01" if lead else None
    cur_fy = max(reported(h)) + 1
    last_fy = max(eps_hist)
    fy_e, fy_e_s, fy_h, fy_now = f"FY{cur_fy}E", f"FY{cur_fy % 100:02d}E", f"FY{cur_fy + 2}E", f"FY{cur_fy % 100:02d}"
    nq = latest["q"]
    next_q = f"Q{nq % 4 + 1} {latest['fy'] + (1 if nq == 4 else 0)}"

    # (D 2010-2013) BASE reads the latest print whose operating revenue is public on AS_OF (a Q4 print's comes with the next 10-K)
    rev_print = next(p for p in reversed(public) if p["sales_pct"] is not None)
    rev_q = rev_print["quarter"]

    # ── current-FY EPS: the latest guidance range's midpoint on a usable basis, else the last full year's EPS ──
    allg = [g for g in facts["guides"] if g["published"] <= as_of and g["fy"] == cur_fy]
    # the latest guide for the year decides; it is usable until a filing states that the year's operating measure and guidance leave a
    # business's own results out ('basis_statements': Peoples' and Hope's earnings), then the last full year's EPS stands (the rollover
    # rule; retro/README.md, "D")
    latest_g = allg[-1] if allg else None
    stated = [b for b in facts.get("basis_statements", []) if b["published"] <= as_of and b["fy"] == cur_fy]
    guides = [latest_g] if latest_g is not None and not stated else []
    shown = [dict(latest_g, unused=stated[0]["note"], unused_source=stated[0]["source"],
                  what=stated[0].get("what", "Peoples' and Hope's own earnings"))] if latest_g is not None and stated else []
    if guides:
        g = guides[-1]
        eps_now = round((g["eps_lo"] + g["eps_hi"]) / 2, 2)
        eps_label = (f"{fy_e} guide midpoint ${money(g['eps_lo'])}-{money(g['eps_hi'])} ({g['doc']}, {g['published']}"
                     + (f"; ${money(g['eps_lo'] * ratio(g['published']))}-{money(g['eps_hi'] * ratio(g['published']))} before the split"
                        if ratio(g["published"]) != 1 else "") + ")")
        guide_text = (f"{fy_now}: operating EPS guidance ${money(g['eps_lo'])}-{money(g['eps_hi'])} ({g['doc']}, {g['published']}): "
                      f"{g['display']} — basis: {g['basis']}" + (f"; {g['words']}" if g.get("words") else "") + basis_note(g["published"])
                      + f"; no revenue or margin guide in numbers (BASE takes {rev_q} revenue growth)")
    elif shown:
        g, gs = None, shown[-1]
        eps_now = eps_hist[last_fy]
        eps_label = (f"{fy_e}: no EPS guide on a usable basis (the {gs['doc']}'s operating range leaves {gs['what']} "
                     f"out), FY{last_fy % 100:02d}'s ${money(eps_now)} stands")
        guide_text = (f"{fy_now}: operating EPS guidance ${money(gs['eps_lo'])}-{money(gs['eps_hi'])} ({gs['doc']}, {gs['published']}, "
                      f"display only): {gs['display']} — basis: {gs['basis']}; {gs['unused']}" + (f"; {gs['words']}" if gs.get("words") else "")
                      + basis_note(gs["published"]) + f"; no revenue or margin guide in numbers (BASE takes {rev_q} revenue growth)")
    else:
        g = None
        eps_now = eps_hist[last_fy]
        eps_label = f"{fy_e}: no EPS guide in scope, FY{last_fy % 100:02d}'s ${money(eps_now)} stands"
        guide_text = f"{fy_now}: no EPS, revenue or margin guide in numbers in scope (BASE takes {rev_q} revenue growth)"
    later_ex = sorted(y for y in gaps if y > last_fy)
    if not guides and later_ex:                    # (D 2010-2013) the year after the standing one is excluded as distorted
        eps_label += f"; {', '.join(f'FY{y % 100:02d}' for y in later_ex)} excluded as distorted (the AAPL FY2002 test)"
    fwd = [rev_print["sales_pct"]] * 2
    if rev_print is latest:
        fwd_label, fwd_short, fwd_period = (f"no {next_q} revenue guide, {latest['quarter']} revenue as reported",
                                            f"{latest['quarter'][:2]} revenue", latest["quarter"])
    else:                                          # (D 2010-2013) the latest print's revenue is not yet public
        fwd_label, fwd_short, fwd_period = (f"no {next_q} revenue guide; {latest['quarter']} revenue not yet public (the release prints "
                                            f"none, the next 10-K gives it), {rev_q} revenue as reported", f"{rev_q[:2]} revenue", rev_q)
    margin_guided = False
    fy_margin_base = h["prev_fy_margin"]

    # ── dividend: the latest declared regular rate ──
    divs = [(d["published"], d["quarterly"] * 4, d["note"], d["source"]) for d in facts["dividends"] if d["published"] <= as_of]
    divs.append((h["published"], h["dividend_annual"], h["dividend_note"], None))
    div_pub, dividend, dividend_note, dividend_src = max(divs, key=lambda x: x[0])
    dividend_note += basis_note(div_pub)

    # ── the listing of the date ──
    lst = [x for x in facts["listings"] if x["published"] <= as_of and x["effective"] <= as_of]
    assert lst, (as_of, "no listing in scope")
    exchange, listed = lst[-1]["exchange"], lst[-1]["symbol"]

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
    fy = lambda d: min(fiscal_year(d), cur_fy)     # a day past the last guided year keeps that year's EPS
    window = [d for d in days if d > minus_years(as_of, 10) and (not pe_start or d >= pe_start) and fiscal_year(d) not in gaps]
    assert all(fy(d) in eps for d in window), (as_of, "P/E window needs EPS for every fiscal year")
    years = (dt.date.fromisoformat(as_of) - dt.date.fromisoformat(window[0])).days / 365.25
    window_label = "10-yr" if years > 9.9 else f"{years:.1f}-yr"
    window_label += "".join(f" ex-FY{y % 100:02d}" for y in sorted(gaps) if window[0][:4] <= str(y) <= as_of[:4])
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

    # ── era text: no disruption theme in the registry is live for an electric utility on these dates ──
    stage, watch, factors = "none", [], []
    sig_name, trigger = "Disruption theme: none live for a utility", "No disruption theme is live for an electric utility"
    theme_summary = "no disruption theme is live for an electric utility on this date"
    live = sorted(((t["live_from"], k, t["scope"]) for k, t in taxonomy.items() if t["live_from"] <= as_of))
    if [k for _, k, _ in live] == ["OFFSHORE"]:
        why = h["why"] + ("; no disruption theme in the registry is live for an electric utility on this date (OFFSHORE is scoped to '"
                          + live[0][2] + "'), so the watch list is empty and the 10-K's words on greenhouse gas rules stay here "
                          "(the PEP obesity rule)")
    elif [k for _, k, _ in live] == ["OFFSHORE", "CLOUD"] and not h.get("theme_reads"):
        # (D 2010-2013) from CLOUD's 2012-10-30: every live theme with its registered scope (the NEE and ETR 2010-2013 wording), and the
        # vintage's own reading of its 10-K
        assert h.get("theme_note"), (as_of, "the vintage needs its own reading of the CLOUD theme")
        scopes = ", ".join(f"{k} {'is scoped to' if i_ == 0 else 'to'} '{sc}'" for i_, (_, k, sc) in enumerate(live))
        why = h["why"] + ("; no disruption theme in the registry is live for an electric utility on this date (of the live themes, "
                          f"{scopes}: none names an electric utility, and {h['theme_note']}), so the watch list is empty and the "
                          "10-K's words on greenhouse gas rules stay here (the PEP obesity rule)")
    elif set(k for _, k, _ in live) <= READ_THEMES:
        # (D 2014-2017) every live theme with its registered scope and the vintage's own reading of its 10-K's words for each (the ETR
        # 2014-2017 wording); from the FY2016 10-K, which names Wexpro's gas reserves, ENERGY_TRANSITION is on the watch list,
        # company-acknowledged, with no market read (the SO and NEE rule); no factor pair, so only text changes
        reads = h["theme_reads"]
        assert all(k in reads for _, k, _ in live if k != "OFFSHORE"), (as_of, "the vintage needs its own reading of every live theme")
        et_live = any(k == "ENERGY_TRANSITION" for _, k, _ in live)
        if et_live and h.get("reserves_quote"):
            assert h.get("transition_quote"), (as_of, "the vintage needs its own 10-K words for the watch list")
            val_word = ("a premium" if pe_now_pctl >= 70 else "a discount to its own history" if pe_now_pctl <= 30 else "near its own median")
            stage = "transition"
            watch = [{"theme": "ENERGY_TRANSITION", "status": "live, company-acknowledged; no market read",
                      "reason": (f"Live: Dominion's own {tenk} 10-K says '{h['reserves_quote']}' and, of the greenhouse gas "
                                 f"rules its fossil-fuelled fleet faces, '{h['transition_quote']}' The stock trades at {close / eps_now:.1f}x "
                                 f"{fy_e_s} — {val_word}. Re-file as DISRUPTION_EXPOSED (ENERGY_TRANSITION) only if dated evidence shows the "
                                 "market pricing decarbonisation of Dominion's gas reserves and fossil units specifically.")}]
            sig_name = "Energy transition: GHG rules on gas reserves and fossil units"
            trigger = "Greenhouse gas rules strand Wexpro's gas reserves and Dominion's fossil units faster than rates and contracts recover them"
            theme_summary = "the energy transition is live and company-acknowledged; no dated evidence ties the multiple to it"
            others = [(lf, k, sc) for lf, k, sc in live if k != "ENERGY_TRANSITION"]
            scopes = ", ".join(f"{k} {'is scoped to' if i_ == 0 else 'to'} '{sc}'" for i_, (_, k, sc) in enumerate(others))
            readings = "; ".join(f"{k}: {reads[k]}" for _, k, _ in others if k != "OFFSHORE")
            et = taxonomy["ENERGY_TRANSITION"]
            why = h["why"] + (f"; ENERGY_TRANSITION is live (from {et['live_from']}, scoped to '{et['scope']}'): {reads['ENERGY_TRANSITION']}; "
                              f"of the other live themes, {scopes}; read on the vintage's own 10-K: {readings}")
        else:
            scopes = ", ".join(f"{k} {'is scoped to' if i_ == 0 else 'to'} '{sc}'" for i_, (_, k, sc) in enumerate(live))
            readings = "; ".join(f"{k}: {reads[k]}" for _, k, _ in live if k != "OFFSHORE")
            why = h["why"] + ("; no disruption theme in the registry is live for an electric utility on this date (of the live themes, "
                              f"{scopes}; read on the vintage's own 10-K: {readings}), so the watch list is empty and the 10-K's words on "
                              "greenhouse gas rules stay here (the PEP obesity rule)")
    else:
        sys.exit(f"{as_of}: a theme outside {sorted(READ_THEMES)} is live ({[k for _, k, _ in live]}); decide its reading on Dominion's own words first")
    kind, pit_risk = "DURABLE", 2
    if not g and shown:
        cat3 = (f"(3) The {fy_now} operating EPS guidance (${money(shown[-1]['eps_lo'])}-{money(shown[-1]['eps_hi'])}, {shown[-1]['doc']}) — "
                f"display only: it leaves {shown[-1]['what']} out, so FY{last_fy % 100:02d}'s ${money(eps_now)} anchors the "
                f"multiple")
    elif g:
        cat3 = (f"(3) The {fy_now} operating EPS guidance (${money(g['eps_lo'])}-{money(g['eps_hi'])}, {g['doc']}) — midpoint "
                f"${money(eps_now)} anchors the multiple")
    else:
        cat3 = f"(3) A {fy_now} EPS guidance range — none in any filing; FY{last_fy % 100:02d}'s ${money(eps_now)} anchors the multiple"
    rw = latest["raw"]
    gen_name = latest.get("gen_label", "Dominion Generation")          # (D 2014-2017) Power Generation from the Q2 2017 release
    cat4 = (f"(4) {gen_name}{chr(39) if gen_name.endswith('s') else chr(39) + 's'} operating earnings — {latest['gen_pct']:+.1f}% in {latest['quarter']} (${rw['gen_prior_m']:,.0f}M "
            f"to ${rw['gen_m']:,.0f}M): merchant power prices, outages and the Virginia fuel factor")

    after_print = [p for p in prints if p["published"] < as_of and not any(p["published"] < d < as_of for d in days)]
    tag = f"(day after the {after_print[-1]['quarter']} print)" if after_print else f"(pre-{next_q} print)"
    same_day = [p for p in prints if p["published"] == as_of]
    if same_day:
        rt = same_day[-1].get("release_time", "")
        assert "before the open" in rt or "during the session" in rt, (as_of, same_day[-1]["quarter"], "released on AS_OF, not before the close")
        tag = (f"(day of the {same_day[-1]['quarter']} print, public before the open)" if "before the open" in rt else
               f"(day of the {same_day[-1]['quarter']} print, released during the session)")

    company = renames[-1]["name"] if renames and renames[-1]["published"] > h["published"] else h["company"]
    ids = (list(h["sources"]) + [p["source"] for p in prints] + [public[i - 1]["source"]]
           + [p[k] for p in prints for k in ("rev_source", "revision_source") if p.get(k)] + ([dividend_src] if dividend_src else [])
           + [lst[-1]["source"]] + split_ids + ([g["source"]] if g else []) + ([shown[-1]["source"], shown[-1]["unused_source"]] if shown else [])
           + [n["source"] for n in renames if n["published"] > h["published"]])
    sources = [dict(id=i, **{k: v for k, v in facts["sources"][i].items() if k != "accession"}) for i in dict.fromkeys(ids)]
    sources.append({"id": "W0", "published": as_of, "title": f"Yahoo Finance daily prices, {listed} and S&P 500, truncated at AS_OF",
                    "url": f"https://finance.yahoo.com/quote/{SYMBOL}/history",
                    "supports": f"close ${close:.2f} as traded on AS_OF, 52-week range, realized vol, beta, the {window_label} P/E distribution"})
    for s in sources:
        assert s["published"] <= as_of, (as_of, s["id"])

    latest_keys = ("quarter", "release", "sales_b", "sales_pct", "margin", "margin_bp", "gen_pct", "infra_pct",
                   "eps_q", "eps_q_prior", "eps_pct", "eps_basis")
    renamed = latest["infra_label"].startswith("Power Delivery")     # (D 2014-2017) the segments renamed from the Q2 2017 release
    parts = ", ".join(f"{('Power Delivery' if renamed else 'Dominion Delivery' if latest['infra_label'].startswith('Dominion Delivery') else 'Dominion Virginia Power') if n == 'Delivery' else ('Gas Infrastructure' if renamed else 'Dominion Energy') if n == 'Energy' else n} "
                      f"${b:,.0f}M to ${a:,.0f}M" for n, a, b in rw["infra_parts"])
    if "gen_parts" in rw:                          # (D 2018-2021) the segments by name, as the release prints them
        gparts = "; ".join(f"{n} ${b:,.0f}M to ${a:,.0f}M" for n, a, b in rw["gen_parts"])
        gen_txt = f"{gen_name} {latest['gen_pct']:+.1f}% ({gparts})"
    else:
        gen_txt = f"{gen_name} {latest['gen_pct']:+.1f}% (${rw['gen_prior_m']:,.0f}M to ${rw['gen_m']:,.0f}M)"
    if rw["rev_m"] is None:                        # (D 2010-2013) a Q4 release with no revenue, before the 10-K
        rev_txt = "operating revenue n/r (the release prints none; the next 10-K's quarterly data gives the quarter)"
    else:
        rev_txt = (f"operating revenue {latest['sales_pct']:+.1f}% (${rw['rev_prior_m']:,.0f}M to ${rw['rev_m']:,.0f}M, GAAP based"
                   + (f"; {latest['rev_note']}" if latest.get("rev_note") else
                      f"; the same-day 10-Q's statement of income, {latest['rev_source']}" if latest.get("rev_source") else "") + ")")
    infra_txt = (f"{latest['infra_label']} {latest['infra_pct']:+.1f}% ({parts})" if latest["infra_pct"] is not None else
                 f"{latest['infra_label']} n/r")          # (D 2022-2026) no successor to Gas Distribution from the Q3 2023 release
    volumes = (f"Schedule 1's operating earnings: {gen_txt}, {infra_txt}; {rev_txt}; operating earnings "
               f"${rw['op_prior_m']:,.0f}M to ${rw['op_m']:,.0f}M, GAAP earnings ${rw['gaap_prior_m']:,.0f}M to ${rw['gaap_m']:,.0f}M; "
               f"EPS: {latest['eps_note']}" + basis_note(latest["published"])
               + (f"; '{latest['segment_note']}' ({latest['source']})" if latest.get("segment_note") else "")
               + (f"; {latest['signal_note']}" if latest.get("signal_note") else "")      # (D 2018-2021) the successor segments read
               + "".join(f"; {d['note']}" for d in facts.get("pending_deals", []) if d["published"] <= as_of))   # (D 2022-2026) text only
    fyrev_txt = "revenue n/r (the release prints none)" if h["prev_fy_sales_growth"] is None else f"revenue {h['prev_fy_sales_growth']:+.1f}%"
    marg_txt = ("n/r (revenue not yet public)" if latest["margin"] is None else f"{latest['margin']:.1f}% ({latest['margin_bp']:+.1f}bp)")
    poss = lambda n: n + ("'" if n.endswith("s") else "'s")
    hg = poss(h["gen_label"]) if h.get("gen_label") else "Dominion Generation's"      # (D 2018-2021) the vintage's own segments
    hi = poss(h["infra_label"]) if h.get("infra_label") else "the delivery and energy segments'"
    hinf = (f"{hi} {h['prev_fy_infra_pct']:+.1f}% (${h['prev_fy_infra_m']:,.0f}M)" if h.get("prev_fy_infra_pct") is not None else
            "the delivery and energy line n/r (no successor to Gas Distribution)")     # (D 2022-2026)
    share_gain = (f"Franchise: {h['fy_label']} {fyrev_txt}, {hg} earnings {h['prev_fy_gen_pct']:+.1f}% (${h['prev_fy_gen_m']:,.0f}M), "
                  f"{hinf}; {latest['quarter']} operating "
                  f"earnings margin {marg_txt}" if latest["margin"] is None else
                  f"Franchise: {h['fy_label']} {fyrev_txt}, {hg} earnings {h['prev_fy_gen_pct']:+.1f}% (${h['prev_fy_gen_m']:,.0f}M), "
                  f"{hinf}; {latest['quarter']} operating "
                  f"earnings margin {latest['margin']:.1f}% ({latest['margin_bp']:+.1f}bp)")
    fy_prev_label = h["fy_label"] if max(rev) == top else f"FY{max(rev) % 100:02d}"   # (D 2010-2013) the revenue history's last year
    fy_rev = rev[max(rev)] * (1 + sum(fwd) / 2 / 100)
    fy_rev_label = f"{fwd_label}, applied to the year (no {fy_now} revenue guide)"
    dil_note = f"the release's weighted-average diluted shares ({latest['quarter']}; display only)"
    window_note = (f"; FY{lead} excluded (the AAPL FY2002 test), so the window starts {pe_start}" if lead else "")
    R = repr
    head = f'''#!/usr/bin/env python3
"""
{listed} Signal Model  ·  RETROSPECTIVE as of {as_of}  {tag}  (methodology v2, retro method r2)
──────────────────────────────────────────────────────────────────────
{company} ({exchange}: {listed})  ·  {h["business_line"]}
Generated by retro/build_d.py from retro/facts/D.json: the constants below are the facts public on
AS_OF; the engine underneath derives every scenario input from them by frozen rules. Do not edit by hand.

Format: segment bridge → signal dashboard → bear anatomy → updated EPP →
        conservative growth → volatility context → probability → robustness
"""

# ── RETROSPECTIVE FRAME ───────────────────────────────────────────────────────
TICKER      = "{SYMBOL}"   # series key
LISTED_SYMBOL = "{listed}"   # the listing on AS_OF
COMPANY     = {R(company)}
AS_OF       = "{as_of}"
PRICE_DATE  = "{as_of}"
METHODOLOGY = ("house v2 (EPP-distance adjustment), 6-section format; retro method r2: scenario inputs "
               "derived from dated facts by frozen rules (retro/README.md); utility holding company signals on Dominion's own lines")
SOURCES = {json.dumps(sources, ensure_ascii=False, indent=4)}

# Durability as judged on AS_OF from the dated facts above.
PIT_PROFILE = {{
    "kind": "{kind}",
    "risk": {pit_risk},
    "why": {R(why)},
    "theme_watch": {R(watch)},
    "evidence": [],
}}

# ── FACTS: market (prices truncated at AS_OF, as traded on each day) ──────────
CURRENT_PRICE   = {close:.2f}   # USD, {exchange} close {as_of}
REQUIRED_RETURN = 0.15
HORIZON_YEARS   = 2
PE_PCTL         = {R(pctl)}   # current-FY P/E over the window below
PE_NOW_PCTL     = {pe_now_pctl}    # share of those daily P/Es at or below the AS_OF one
WINDOW_LABEL    = {R(window_label)}   # P/E window: {window[0]} .. AS_OF, on the AS_OF share basis{window_note}
YEARLY_MIN_PE   = {R(yearly)}   # (calendar year, lowest P/E, date)
VOL_ANNUAL_PCT  = {vol:.3f}   # 1-yr realized, daily log returns
VOL_BETA        = {beta:.2f}    # 1-yr beta vs S&P 500
VOL_52W_LOW     = {low52:.2f}
VOL_52W_HIGH    = {high52:.2f}
REF_LOW         = {px[ref][2]:.2f}   # lowest close of the last 52 weeks, {ref}
REF_LOW_LABEL   = {R(MONTHS[int(ref[5:7]) - 1])}

# ── FACTS: company history ({", ".join(dict.fromkeys(h["sources"]))}, vintage {h["published"]}{h["extended"]}) ──
EPS_NORM      = {R({y: round(v, 4) for y, v in eps_hist.items()})}   # {h["normalization"]}{("; " + "; ".join(excluded.values())) if excluded else ""}{("; " + h["split_note"]) if h.get("split_note") else ""}
REVENUE_HIST  = {R(rev)}   # Dominion Resources operating revenue, USD bn
SHARES_HIST   = {R({y: round(v, 1) for y, v in shares.items()})}   # diluted, millions ({h["shares_note"]})
FY_E, FY_E_S, FY_H, FY_PREV = {R(fy_e)}, {R(fy_e_s)}, {R(fy_h)}, {R(fy_prev_label)}
PREV_FY_MARGIN = {h["prev_fy_margin"]}   # {h["prev_fy_margin_note"]}
CHECK_MARGIN_PCT = {h["check_pretax_margin"]}   # pre-tax margin, for the EPS check: {h["check_pretax_note"]}
TAX_RATE      = {h["tax_rate"]}   # {h["tax_note"]}
CONS_DIVIDEND = {dividend:.2f}   # {dividend_note}
VOL_DIVIDEND  = CONS_DIVIDEND
MARGIN_SIGNAL_NAME = {R(h["margin_signal_name"])}

# ── FACTS: latest print ({latest["source"]}, published {latest["published"]}) and {fy_now} guide ──
LATEST          = {R({k: latest.get(k) for k in latest_keys})}
PREV_GEN        = {R(prev)}
EPP_TODAY_EPS   = {eps_now}   # {eps_label}
EPS_LABEL       = {R(eps_label)}
FWD_GUIDE       = {R(tuple(fwd))}   # no revenue guide: the latest quarter's revenue growth, as reported
FWD_GUIDE_LABEL, FWD_PERIOD, FWD_BASIS_SHORT = {R(fwd_label)}, {R(fwd_period)}, {R(fwd_short)}
GUIDE_TEXT      = {R(guide_text)}
MARGIN_GUIDED   = {margin_guided}   # False: no margin guide, so no guided step; the signal uses the latest quarter's change
FY_MARGIN_BASE  = {fy_margin_base}
FY_REVENUE_B    = {fy_rev:.2f}
FY_REVENUE_LABEL = {R(fy_rev_label)}
SHARES_DIL_B    = {latest["diluted_shares_m"] / 1000:.4f}   # {dil_note}
GROUPS          = {R([tuple(g_) for g_ in h["groups"]])}
GROUPS_BASIS    = {R(h["groups_basis"])}
NEXT_PRINT      = {R(latest["next_print"])}
SHARE_GAIN_TEXT = {R(share_gain)}
BALANCE_TEXT    = {R(f"{h['fy_label']} year-end cash ${h['cash_b']:.3f}B, {h['fcf_label']} free cash flow ${h['fcf_b']:.2f}B ({h['fcf_note']}), dividend ${dividend:.2f} a year, {h['cash_return_text']}")}
VOLUMES_TEXT    = {R(volumes)}
CAPITAL_RETURN  = {R(h["cash_return_text"])}
THEME_FACTORS   = {R(factors)}
THEME_SIGNAL_NAME    = {R(sig_name)}
THEME_SIGNAL_TRIGGER = {R(trigger)}
THEME_SUMMARY        = {R(theme_summary)}
CATALYST_3      = {R(cat3)}
CATALYST_4      = {R(cat4)}
'''
    os.makedirs(os.path.join(out, as_of), exist_ok=True)
    with open(os.path.join(out, as_of, "model.py"), "w", encoding="utf-8") as fh:
        assert not (latest["sales_pct"] is None and latest["infra_pct"] is None), (as_of, "no engine copy for both n/r")
        fh.write(head + (nr_engine(engine) if latest["sales_pct"] is None else nr3_engine(engine) if latest["infra_pct"] is None else engine))
    return tag, latest["quarter"], stage


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("dates", nargs="*")
    ap.add_argument("--weekly", nargs=2, metavar=("START", "END"))
    ap.add_argument("--out", default=OUT, help="output folder (default staging/retrospective/D)")
    a = ap.parse_args()
    with open(FACTS, encoding="utf-8") as fh:
        facts = json.load(fh)
    with open(ENGINE, encoding="utf-8") as fh:
        engine = fh.read()
    with open(ENGINE_NR, encoding="utf-8") as fh:      # the committed None-tolerant copy must be nr_engine(ENGINE), line for line
        assert fh.read() == nr_engine(engine), "d2_engine.py.tmpl must equal nr_engine(d_engine.py.tmpl)"
    with open(ENGINE_NR3, encoding="utf-8") as fh:     # (D 2022-2026) the committed copy must be nr3_engine(ENGINE)
        assert fh.read() == nr3_engine(engine), "d3_engine.py.tmpl must equal nr3_engine(d_engine.py.tmpl)"
    raw, spx = load_series(SYMBOL), load_series("^GSPC")
    dates = list(a.dates)
    if a.weekly:
        dates += weekly_dates(a.weekly[0], a.weekly[1], sorted(raw), facts["prints"])
    for d in sorted(set(dates)):
        tag, q, stage = build(d, facts, raw, spx, engine, os.path.abspath(a.out))
        print(f"{d}  {tag:<34}  latest print {q:<8}  theme evidence: {stage}")


if __name__ == "__main__":
    main()
