#!/usr/bin/env python3
"""
Build MA retrospective models from the dated fact sheet (retro/facts/MA.json).

The MA sibling of build_v.py: the same frozen rules (retro method r2), the same weekly dates and market statistics and the same
payments-network signal set (retro/templates/ma_engine.py.tmpl: the V engine with MasterCard's own rule-T thresholds). For each date
  1. selects only the history vintage and prints whose 'published' date is <= AS_OF,
  2. computes every market statistic from daily prices truncated at AS_OF (Yahoo's MA series is the class A common stock, NYSE: MA,
     from its 2006-05-25 listing; the ten-for-one split of 2014-01-22 is undone, so every price is the close as traded),
  3. writes <OUT>/<AS_OF>/model.py = those facts + the frozen engine, which derives every scenario input by rule.

MasterCard's fiscal year is the calendar year. The method r2 inputs map as follows (retro/README.md, "MA"; decided before any MA model
was built or scored):
  - revenue: net revenues (operations fees and assessments, net of rebates and incentives), each year from the latest filing that
    reports it;
  - EPS: diluted EPS, on the shares as reclassified at the 2006 IPO, each year from the latest filing that reports it, at the company's
    figure excluding the special items it lists where a filing prints it (the ACN rule: FY2005 $2.35, FY2006 $3.37, FY2007 $7.58,
    FY2008 $9.45), GAAP otherwise (FY2004 $1.76); FY2003, a loss, takes the years before it, so the history starts with FY2004 (the MU
    rule); the P/E window runs from the 2006-05-25 listing (the AVGO and V listing rule);
  - current-FY EPS: no filing guides EPS in numbers, so the last full year in the history stands (the rollover rule);
  - forward revenue growth: no filing guides revenue in numbers (each outlook is words: "slower than 2007, but still double-digit",
    "lower than longer-term objective range"), so the latest quarter's net revenue growth stands in (the UNP rule); no margin guide,
    so no guided margin step and the margin signal uses the latest quarter's change;
  - the operating margin and the expense signal leave out the special items in operating expenses, as each release's reconciliation
    does (litigation settlements, and the year-ago stock donation to the MasterCard Foundation in Q2 2007): the ACN rule;
  - the net-to-gross signal needs gross revenues, which a Q1-Q3 release does not print: they come from the quarter's 10-Q (public by
    every weekly date that uses the print; the builder checks it, 'gross_published'), and for a Q4 print from the release's
    presentation (gross operations fees and gross assessments);
  - dividend: the latest declared quarterly rate, from the first filing that states it ('dividends').
The kind is DURABLE: the 10-Ks tie results to spending but do not call the business cyclical (the LOW, SHW, JPM and V reading). No
disruption theme in taxonomy_eras.json is live for a payments network in 2008-2013 (CLOUD, live from 2012-10-30, is quoted as out of
scope from its live date), so the builder refuses events, guides, listings, company names, splits and 10-Q restatements until their
encodings are decided.
2010-2013 (retro/README.md, "MA 2010-2013"): the same rules; a Q4 release that revises an earlier year's company figure restates it from
its date ('restates' on its full-year actuals: FY2008's $9.41 from the Q4 2009 release), and the presentations' "Thoughts for" slides,
headings only from the Q4 2009 release ('outlook_headings'), give no field.
2014-2017 (retro/README.md, "MA 2014-2017"): the ten-for-one split effective 2014-01-22 ('splits', on Yahoo's split date; per-share
facts published before it divided by 10 and share counts multiplied by 10: on_basis, the V encoding); each vintage and a Q4 print's
extension hold the ten fiscal years to the latest one; the Q1 2015 presentation's revision of prepaid program management fees restates
2013-2014 net revenue from its date ('restates_revenue', the JPM encoding); from Q2 2016 no presentation is filed ('outlook_elsewhere',
no field); the Q4 2016 release prints no gross revenue, so the net-to-gross signal is n/r (BASE) through ma2_engine.py.tmpl, the
None-tolerant copy (nr_engine), until the FY2016 10-K gives the quarter ('gross_later', the MNST encoding); Mastercard Incorporated from
2016-09-30 ('company_names'); the live themes CLOUD, ECOMMERCE, STREAMING and ENERGY_TRANSITION read on each vintage's 10-K words
('theme_words', the AXP encoding).
2018-2021 (retro/README.md, "MA 2018-2021"): the company's figures to FY2018, GAAP from the Q2 2019 release, whose non-GAAP methodology
also removes the recurring equity-investment marks (the prints' 'eps_basis'); each Q4 print's net-to-gross signal n/r until its 10-K
('gross_later'); the next-quarter net revenue guide of the 8-K of 2020-02-24 ('guides' with a 'quarter': 9-10% currency-neutral
excluding acquisitions, BASE's next-quarter input) and its revision in words by the 8-K of 2020-03-24 (no field); EV read on each
vintage's words, out of scope; CRYPTO, whose scope names payments networks, on the watch list from its live date on the 10-K's own
words ('crypto_quote', the V encoding), with a factor pair only for a crypto offering of Mastercard's own ('crypto_own_quote': none).
2022-2026 (retro/README.md, "MA 2022-2026"): GAAP still; from the FY2022 10-K Mastercard reports net revenue by payment network and
value-added services and solutions with no gross revenue or rebates: Q4 2022's quarter comes from the 8-K of 2023-02-14's historical
presentation ('gross_later'), and from the Q1 2023 print the net-to-gross signal is n/r on every date ('gross_note', through
ma3_engine.py.tmpl, nr3_engine); GENAI and GLP1 read on each vintage's words, out of scope; from the FY2021 10-K each 10-K names crypto
programs of Mastercard's own ('crypto_own_quote'), so the CRYPTO factor pair that nets to zero applies.

Weekly dates (--weekly START END): one per ISO week, the week's last trading day, except in a week with an earnings release, where it
is the first trading day after it (a release on the week's last trading day, before the open, dates its own week).

Output goes to staging/retrospective/MA until the series is added to the archive (--out archive/retrospective/MA).

Usage
  python3 retro/build_ma.py --weekly 2008-01-01 2009-12-31
  python3 retro/build_ma.py 2008-01-04
Then: python3 retro/retro_tool.py --archive staging/retrospective run staging/retrospective/MA/<AS_OF>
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
from build_unp import money  # noqa: E402

FACTS = os.path.join(HERE, "facts", "MA.json")
ENGINE = os.path.join(HERE, "templates", "ma_engine.py.tmpl")
ENGINE_NR = os.path.join(HERE, "templates", "ma2_engine.py.tmpl")
ENGINE_NR3 = os.path.join(HERE, "templates", "ma3_engine.py.tmpl")
# (MA 2014-2017) live themes read on each vintage's own 10-K words ('theme_words'), all out of scope; any other needs an encoding
READ_THEMES = {"OFFSHORE", "CLOUD", "ECOMMERCE", "STREAMING", "ENERGY_TRANSITION",
               "EV", "CRYPTO",      # (MA 2018-2021) EV read on the vintage's words; CRYPTO on the watch list from its live date
               "GENAI", "GLP1"}     # (MA 2022-2026) read on the vintage's words, out of scope
OUT = os.path.join(ROOT, "staging", "retrospective", "MA")
GUIDE_KEYS = {"published", "source", "doc", "quarter", "fy", "q_rev_growth", "basis", "quote", "gaap_words", "fy_words", "rows",
              "note", "words", "withdrawn_fy"}
SYMBOL = "MA"
# rule T, the engine's signal thresholds: (BEAR, BASE, BULL, XBULL); the builder checks the fact sheet against them
ENGINE_THRESHOLDS = {"revenue": (8, 11, 15, 19), "net_to_gross": (-660, -540, -410, 50), "opex_gap": (20, 9, -2, -9),
                     "receivables_gap": (28, 17, 5, -7), "op_margin": (-1440, -630, 190, 700)}
RULE_T_KEYS = {"revenue": (1, False), "net_to_gross": (10, False), "opex_gap": (1, True), "receivables_gap": (1, True),
               "op_margin": (10, False)}           # (rounding unit, lower is better)


def fiscal_year(day):
    """MasterCard's fiscal year is the calendar year."""
    return int(day[:4])


def rule_t_value(k, r):
    """One annual rule-T value from its raw figures ($ millions, (prior, current))."""
    pct = lambda a, b: (b / a - 1) * 100
    if k == "revenue":
        return round(pct(*r["revenue_m"]) + 0.0, 2)
    if k == "net_to_gross":
        (g0, g1), (b0, b1) = r["gross_m"], r["rebates_m"]
        return round(((g1 - b1) / g1 - (g0 - b0) / g0) * 10000 + 0.0, 1)
    if k == "op_margin":
        (o0, o1), (s0, s1), (a0, a1) = r["op_income_m"], r["special_m"], r["revenue_m"]
        return round(((o1 + s1) / a1 - (o0 + s0) / a0) * 10000 + 0.0, 1)
    if k == "opex_gap":
        (x0, x1), (s0, s1), (a0, a1) = r["opex_m"], r["special_m"], r["revenue_m"]
        return round(pct(x0 - s0, x1 - s1) - pct(a0, a1) + 0.0, 2)
    (i0, i1), (a0, a1) = r["receivables_m"], r["revenue_m"]
    return round(pct(i0, i1) - pct(a0, a1) + 0.0, 2)


def rule_t(rt):
    """Rule T thresholds from the annual values (re-derived from the raw figures): XBULL best, BULL median, BASE worst, BEAR one
    median-to-worst step beyond the worst; rounded half up to whole percent or points and to 10 bp."""
    out = {}
    for k, (unit, lower) in RULE_T_KEYS.items():
        assert (rt[k]["unit"], rt[k]["lower_is_better"]) == (unit, lower), (k, "the fact sheet's unit or direction differs")
        for y, r in rt[k]["raw"].items():
            assert rule_t_value(k, r) == rt[k]["values"][y], (k, y, "a rule-T value differs from its raw figures")
            assert y <= "2006", (k, y, "rule T covers 1997-2006 only")
        v = sorted(rt[k]["values"].values())
        assert len(v) >= 2, (k, "rule T needs at least two annual values")
        n = len(v)
        med = v[n // 2] if n % 2 else (v[n // 2 - 1] + v[n // 2]) / 2
        worst, best = (v[-1], v[0]) if lower else (v[0], v[-1])
        r = lambda x: math.floor(x / unit + 0.5) * unit
        out[k] = (r(worst + (worst - med)), r(worst), r(med), r(best))
        assert tuple(rt[k]["thresholds"][s] for s in ("BEAR", "BASE", "BULL", "XBULL")) == out[k], (k, "stored thresholds differ")
    return out


def derived(r):
    """A print's growth, net-to-gross share, margins and gaps from its raw published figures ($ millions); the special items in
    operating expenses (litigation settlements; the year-ago stock donation in Q2 2007) leave the margin and the expense signal, as
    each release's reconciliation does (the ACN rule)."""
    pct = lambda a, b: (b / a - 1) * 100
    r1 = lambda x: round(x + 0.0, 1)
    nt, nt0 = r["sales_m"] / r["gross_m"] * 100, r["sales_prior_m"] / r["gross_prior_m"] * 100
    om = (r["op_income_m"] + r["special_m"]) / r["sales_m"] * 100
    om0 = (r["op_income_prior_m"] + r["special_prior_m"]) / r["sales_prior_m"] * 100
    ox, ox0 = r["opex_m"] - r["special_m"], r["opex_prior_m"] - r["special_prior_m"]
    return dict(sales_pct=r1(pct(r["sales_prior_m"], r["sales_m"])), seq_pct=r1(pct(r["sales_prev_q_m"], r["sales_m"])),
                net_to_gross=round(nt + 0.0, 2), net_to_gross_bp=r1((nt - nt0) * 100), op_margin=round(om + 0.0, 2),
                op_margin_bp=r1((om - om0) * 100), opex_pct=r1(pct(ox0, ox)), opex_gap_pp=r1(pct(ox0, ox) - pct(r["sales_prior_m"], r["sales_m"])),
                receivables_pct=r1(pct(r["receivables_prior_m"], r["receivables_m"])),
                receivables_gap_pp=r1(pct(r["receivables_prior_m"], r["receivables_m"]) - pct(r["sales_prior_m"], r["sales_m"])))


def derived_nr(r):
    """(MA 2014-2017) derived(), with the net-to-gross share None where the print reports no gross revenue (Q4 2016 until the 10-K)."""
    if r["gross_m"] is not None:
        return derived(r)
    d = derived({**r, "gross_m": 1.0, "gross_prior_m": 1.0})
    d.update(net_to_gross=None, net_to_gross_bp=None)
    return d


def check_print(p):
    """Re-derive a print's growth, shares, margins and gaps from its raw figures; they must match the fact sheet."""
    for k, v in derived_nr(p["raw"]).items():
        assert p[k] == v, (p["quarter"], k, p[k], v)


# (MA 2014-2017) the None-tolerant engine: the net-to-gross signal of a print that reports no gross revenue stays None, scores BASE and
# prints n/r (the NEE, ETR and MNST encoding); ma2_engine.py.tmpl must equal nr_engine(ma_engine.py.tmpl)
NR_EDITS = [
    ("# history is too short to measure.\n",
     "# history is too short to measure.\n"
     "# ma2: the None-tolerant copy (MA 2014-2017): a print whose release reports no gross revenue (Q4 2016,\n"
     "# until the FY2016 10-K) leaves the net-to-gross signal None: BASE, shown n/r (retro/README.md, \"MA 2014-2017\").\n"),
    ("def _usd(v):", "def _f(v):          # (ma2) a signal the print does not report stays None: BASE, shown n/r\n"
                    "    return None if v is None else float(v)\n\n"
                    "def _fx(v, fmt):    # a reported figure, or n/r\n"
                    "    return \"n/r\" if v is None else format(v, fmt)\n\n"
                    "def _usd(v):"),
    ('float(LATEST["net_to_gross_bp"])', '_f(LATEST["net_to_gross_bp"])'),
    ('CONS_SIGNALS = [(i, s[3], f"BASE floor (vs {s[6]:+.0f} now)") for i, s in enumerate(SIGNALS)]',
     'CONS_SIGNALS = [(i, s[3], f"BASE floor (vs {_fx(s[6], \'+.0f\')} now)") for i, s in enumerate(SIGNALS)]'),
    ("print(f\"  net-to-gross {L['net_to_gross']:.2f}% ({L['net_to_gross_bp']:+.1f}bp);",
     "print(f\"  net-to-gross {_fx(L['net_to_gross'], '.2f')}% ({_fx(L['net_to_gross_bp'], '+.1f')}bp);"),
    ("{_now(bv - cv, u):>6}  {trigger}", "{_now(None if cv is None else bv - cv, u):>6}  {trigger}"),
    ("of gross revenues ({L['net_to_gross_bp']:+.1f}bp now)", "of gross revenues ({_fx(L['net_to_gross_bp'], '+.1f')}bp now)"),
    ("{sval-sig[6]:>+9.1f}   {srat[:34]}", "{_fx(None if sig[6] is None else sval - sig[6], '>+9.1f'):>9}   {srat[:34]}"),
    ("print(f\"  (2) Rebates and incentives — {L['net_to_gross']:.1f}% of gross revenues kept in {L['quarter']} ({L['net_to_gross_bp']:+.1f}bp YoY): pricing, what must hold if volume does not\")",
     "print(f\"  (2) Rebates and incentives — {L['net_to_gross']:.1f}% of gross revenues kept in {L['quarter']} ({L['net_to_gross_bp']:+.1f}bp YoY): pricing, what must hold if volume does not\"\n"
     "      if L['net_to_gross'] is not None else\n"
     "      f\"  (2) Rebates and incentives — n/r in {L['quarter']} (the release reports no gross revenue; the 10-K's figures follow): pricing, what must hold if volume does not\")"),
]


def nr_engine(engine):
    """The None-tolerant engine: `engine` with the n/r edits."""
    for old, new in NR_EDITS:
        assert engine.count(old) == 1, ("an n/r edit must match the engine once", old)
        engine = engine.replace(old, new)
    return engine


# (MA 2022-2026) from the Q1 2023 print no 10-Q or 10-K reports gross revenue or rebates ('gross_note' on the print): the n/r copy
# says so instead of "the 10-K's figures follow"; ma3_engine.py.tmpl must equal nr3_engine(ma_engine.py.tmpl)
NR3_EDITS = [
    ("# until the FY2016 10-K) leaves the net-to-gross signal None: BASE, shown n/r (retro/README.md, \"MA 2014-2017\").\n",
     "# until the FY2016 10-K) leaves the net-to-gross signal None: BASE, shown n/r (retro/README.md, \"MA 2014-2017\").\n"
     "# ma3 (MA 2022-2026): from the Q1 2023 print no 10-Q or 10-K reports gross revenue or rebates, so the signal is n/r\n"
     "# on every date and no later figure follows (retro/README.md, \"MA 2022-2026\").\n"),
    ("(the release reports no gross revenue; the 10-K's figures follow)",
     "(from its FY2022 10-K Mastercard reports no gross revenue or rebates)"),
]


def nr3_engine(engine):
    """The n/r engine for the prints whose gross revenue no filing reports (from Q1 2023)."""
    engine = nr_engine(engine)
    for old, new in NR3_EDITS:
        assert engine.count(old) == 1, ("an n/r3 edit must match the engine once", old)
        engine = engine.replace(old, new)
    return engine


def on_basis(facts, as_of):
    """(MA 2014-2017) The fact sheet with every per-share fact on the AS_OF share basis: a split effective on or before AS_OF divides
    per-share values whose share basis predates it and multiplies share counts by it (the V, NVDA and GOOG helper). A history figure's
    basis is the date of the filing it comes from ('eps_sources', 'shares_sources'); a print's is its own date, a dividend's its
    filing's. MasterCard's one split in scope is the ten-for-one split of 2014-01-22: before it this is the identity."""
    splits = [s for s in facts.get("splits", []) if s["effective"] <= as_of]
    if not splits:
        return facts, []
    f = copy.deepcopy(facts)
    k = lambda basis: math.prod(s["ratio"] for s in splits if basis < s["effective"])
    pub = lambda v, kind, y: (f["sources"][v[kind][y]]["published"] if y in v.get(kind, {}) else v["published"])
    note = lambda r: "; ".join(f"per share ÷{s['ratio']:g} and share counts ×{s['ratio']:g} for the split effective {s['effective']} "
                               f"({s['source']})" for s in splits if r > 1)
    for v in f["history_vintages"]:
        eb = lambda y: pub(v, "eps_sources", y)
        sb = lambda y: pub(v, "shares_sources", y)
        v["eps_normalized"] = {y: e / k(eb(y)) for y, e in v["eps_normalized"].items()}
        v["diluted_shares_m"] = {y: n * k(sb(y)) for y, n in v["diluted_shares_m"].items()}
        notes = []
        for s in splits:
            restated = [y for y in sorted(v["eps_normalized"]) if eb(y) < s["effective"]]
            if restated:
                notes.append(f"per share ÷{s['ratio']:g} for the split effective {s['effective']} ({s['source']}) on "
                             + ", ".join(f"FY{y[2:]}" for y in restated))
        v["split_note"] = "; ".join(notes)
    for p in f["prints"]:
        r = k(p["published"])
        for key in ("eps_q", "eps_q_prior"):
            p[key] = p[key] / r
        p["diluted_shares_m"] = p["diluted_shares_m"] * r
        a = p.get("fy_actual")
        if a:
            a["eps_normalized"] /= r
            a["diluted_shares_m"] *= r
            for y, x in a.get("restates", {}).items():
                x["eps_normalized"] /= r
        if r > 1:
            p["split_note"] = f"the print's own figures, {note(r)}"
    for d in f.get("dividends", []):
        r = k(d["published"])
        d["quarterly"] /= r
        if r > 1:
            d["note"] = f"{d['note']}; ${d['quarterly']:g} a quarter on the split basis ({note(r)})"
    return f, [s["source"] for s in splits]


def _usd_b(x):
    return f"${x:.3f}B" if x >= 0 else f"$({-x:.3f})B"


def build(as_of, facts, raw, spx, engine, out):
    if as_of not in raw:
        sys.exit(f"{as_of} is not a trading day")
    chart = retro_tool.chart(SYMBOL)
    fx = retro_tool.split_factor(chart, as_of)       # Yahoo's series is on today's shares: undo the later split
    px = {d: tuple(v * fx for v in hlc) for d, hlc in raw.items()}
    yahoo_splits = {dt.datetime.fromtimestamp(v["date"] + chart["meta"]["gmtoffset"], dt.timezone.utc).date().isoformat()
                    for v in chart.get("events", {}).get("splits", {}).values()}
    assert all(s["effective"] in yahoo_splits for s in facts.get("splits", [])), "a split's effective date must match the price data"
    # no guide, listing change, change of company name, theme event, split or 10-Q restatement is encoded: the builder refuses any
    # such fact until its encoding is decided (MasterCard gives no numeric guide in 2008-2009, retro/README.md, "MA")
    # (MA 2014-2017) splits: on_basis; company names: the latest name public on AS_OF
    # (MA 2018-2021) a guide is a next-quarter net revenue guide ('quarter', 'q_rev_growth' a range or None for words): any other
    # kind of guide needs an encoding first
    for g in [g for g in facts.get("guides", []) if g["published"] <= as_of]:
        if not ("quarter" in g and "q_rev_growth" in g and set(g) <= GUIDE_KEYS):
            sys.exit(f"{as_of}: the MA builder reads only next-quarter net revenue guides; decide an encoding first")
    for kind in ("listings", "events"):
        if [x for x in facts.get(kind, []) if x.get("published", x.get("effective", "")) <= as_of]:
            sys.exit(f"{as_of}: the MA builder has no encoding for {kind}; decide one first")
    for p in [p for p in facts["prints"] if p["published"] <= as_of]:  # a print public on AS_OF must match its raw figures
        assert "restated" not in p and "guide" not in p and "guides" not in p, (p["quarter"], "an encoding must be decided first")
        check_print(p)
    assert rule_t(facts["rule_t"]) == ENGINE_THRESHOLDS, "the engine's thresholds must follow rule T on the fact sheet's values"
    facts, split_ids = on_basis(facts, as_of)
    # (MA 2014-2017) a print's gross revenue that only a later 10-K gives (Q4 2016) replaces the n/r from the 10-K's date
    gl_ids = []
    for p in facts["prints"]:
        gl = p.get("gross_later")
        if gl and gl["published"] <= as_of:
            if facts is not None and not gl_ids:
                facts = copy.deepcopy(facts)
            p = next(x for x in facts["prints"] if x["quarter"] == p["quarter"])
            p["raw"] = {**p["raw"], "gross_m": gl["gross_m"], "gross_prior_m": gl["gross_prior_m"]}
            p.update(derived(p["raw"]))
            p["sales_note"] = p["sales_note"].split("; gross revenue not reported")[0] + "; " + gl["note"]
            p["extra_sources"] = p["extra_sources"] + [gl["source"]]
            gl_ids.append(gl["source"])
    vintages = [v for v in facts["history_vintages"] if v["published"] <= as_of]
    if not vintages:
        sys.exit(f"{as_of}: no history vintage in the fact sheet is public yet")
    h = vintages[-1]                                   # latest annual history public on AS_OF
    # the years the vintage reports, in the history or out of it (FY2003, a loss, and the years before it are reported and excluded)
    reported = lambda h: ({int(k) for k in h["eps_normalized"]} | {int(k) for k in h.get("eps_excluded", {})}
                          | {int(k) for k in h.get("eps_first_excluded", {})})
    first_fy = max(reported(h)) + 1
    guide_fy = lambda p: p["fy"] + (1 if p["q"] == 4 else 0)
    public = [p for p in facts["prints"] if p["published"] <= as_of]
    prints = [p for p in public if guide_fy(p) >= first_fy]
    if not prints:
        sys.exit(f"{as_of}: no quarterly print after FY{first_fy - 1} is public yet")
    # a Q4 print's full-year actuals extend the annual history from its release until the next 10-K vintage
    h = {**h, "extended": ""}
    # (MA 2014-2017) a print's restatement of earlier years' net revenue (the Q1 2015 presentation's prepaid program management fees
    # revision) applies from its date while the vintage in force predates it (the JPM 'restates_revenue' encoding)
    for p in public:
        rr = p.get("restates_revenue")
        if rr and p["published"] > h["published"]:
            h.update(revenue_usd_b={**h["revenue_usd_b"], **{y: x for y, x in rr.items() if y in h["revenue_usd_b"]}},
                     extended=f'{h["extended"]}, {p["restates_revenue_note"]} from {p["source"]} ({p["published"]})')
    for p in prints:
        a = p.get("fy_actual")
        if a and a["fy"] not in reported(h):          # the 10-K vintage, once out, wins
            y = str(a["fy"])
            assert a["eps_normalized"] is not None, (p["quarter"], "an excluded Q4 year needs its encoding decided first")
            # (MA 2010-2013) a Q4 release that revises an earlier year's company figure restates it from its date (the V and JPM
            # 'restates' encoding: FY2008's $9.41 from the Q4 2009 release, the participating-securities standard)
            rs = {k: v["eps_normalized"] for k, v in a.get("restates", {}).items() if k in h["eps_normalized"]}
            h.update(fy_label=a["fy_label"],
                     eps_normalized={**h["eps_normalized"], **rs, y: a["eps_normalized"]},
                     revenue_usd_b={**h["revenue_usd_b"], y: a["revenue_usd_b"]},
                     diluted_shares_m={**h["diluted_shares_m"], y: a["diluted_shares_m"]},
                     normalization=f'{h["normalization"]}; {a["normalization_note"]}',
                     prev_fy_op_margin=a["op_margin"], prev_fy_op_margin_note=a["op_margin_note"],
                     prev_fy_pretax_margin=a["pretax_margin"], prev_fy_pretax_margin_note=a["pretax_margin_note"],
                     prev_fy_net_to_gross=a["net_to_gross"], prev_fy_sales_growth=a["sales_growth"],
                     tax_rate=a["tax_rate"], tax_note=f'{a["tax_note"]} ({p["source"]})',
                     groups=a["groups"], groups_basis=a["groups_basis"],
                     extended=f'{h["extended"]}, FY{y[2:]} from {p["source"]} ({p["published"]})')
            # (MA 2014-2017) the history holds the ten fiscal years to the latest one (the HON, UPS, WM and TMO rule); a Q4 print's year
            # never reaches an eleventh before 2014
            ten = lambda d: {k: v for k, v in d.items() if int(k) > int(y) - 10}
            h.update(eps_normalized=ten(h["eps_normalized"]), revenue_usd_b=ten(h["revenue_usd_b"]),
                     diluted_shares_m=ten(h["diluted_shares_m"]))
    latest = prints[-1]
    # the gross revenues of the latest print come from its 10-Q (Q1-Q3) or its own presentation (Q4): public by AS_OF
    assert latest["gross_published"] <= as_of, (as_of, latest["quarter"], "the print's gross revenues are not public yet")
    # the previous quarter is the print published just before the latest one (in or out of the history's scope)
    i = public.index(latest)
    assert i > 0, (as_of, "the fact sheet needs the print before the latest one")
    prev = (public[i - 1]["sales_pct"], public[i - 1]["quarter"])
    eps_hist = {int(k): v for k, v in h["eps_normalized"].items()}   # reported history only: the rules use this
    excluded = {int(k): v for k, v in h.get("eps_excluded", {}).items()}
    cur_fy = max(reported(h)) + 1
    last_fy = max(eps_hist)        # the last full year in the history: cur_fy - 1 unless that year is excluded
    fy_e, fy_e_s, fy_h, fy_now = f"FY{cur_fy}E", f"FY{cur_fy % 100:02d}E", f"FY{cur_fy + 2}E", f"FY{cur_fy % 100:02d}"
    nq = latest["q"]
    next_q = f"Q{nq % 4 + 1} {latest['fy'] + (1 if nq == 4 else 0)}"
    # ── no outlook in numbers: MasterCard guides neither revenue, EPS nor a margin in any filing of 2007-2009; the presentations'
    # "thoughts" for the year are words, which give no field (the ACN and LOW words rule) and go in the guide line ──
    ow = [p for p in public if p.get("outlook_words") and p.get("outlook_fy") == cur_fy]
    # (MA 2014-2017) from Q2 2016 no presentation is filed: the release says the slides are on the website (no field)
    oe = [p for p in public if p.get("outlook_elsewhere") and p.get("outlook_fy") == cur_fy]
    # (MA 2010-2013) from the Q4 2009 presentation the "Thoughts for" slide lists headings only, the figures given on the call: no field
    oh = [p for p in public if p.get("outlook_headings") and p.get("outlook_fy") == cur_fy]
    # current-FY EPS: the last full year's (the rollover rule)
    eps_now = eps_hist[last_fy]
    eps_label = f"{fy_e}: no EPS guide in numbers, FY{last_fy % 100:02d}'s ${money(eps_now)} stands"
    eps_label += "".join(f" (FY{y % 100:02d} is excluded: {excluded[y]})" for y in range(last_fy + 1, cur_fy))
    eps_label_short = eps_label
    # forward revenue growth: no next-quarter or fiscal-year revenue guide in numbers, so the latest quarter's net revenue growth
    fwd = [latest["sales_pct"]] * 2
    fwd_label = f"{latest['quarter']} net revenue growth (no {fy_now} revenue guide in numbers)"
    fwd_short, fwd_period = f"{latest['quarter'].split()[0]} revenue YoY", latest["quarter"]
    fy_rev_label = f"the {fwd_label}, YoY, applied to the year"
    # (MA 2018-2021) a next-quarter net revenue guide filed in an 8-K: the latest guide for the quarter after the latest print wins; a
    # range is BASE's next-quarter input, a revision in words gives no field and the earlier range no longer stands
    gq = [g for g in facts.get("guides", []) if g["published"] <= as_of and g["quarter"] == next_q]
    gq_text, guide_ids = None, []
    fwd_comment = "no revenue guide in numbers: the latest quarter's net revenue growth"
    if gq:
        g = gq[-1]
        guide_ids = [x["source"] for x in gq]
        if g["q_rev_growth"]:
            lo, hi = g["q_rev_growth"]
            fwd = [lo, hi]
            fwd_label = f"{next_q} net revenue growth guide, {g['basis']} ({g['doc']})"
            fwd_short, fwd_period = f"{next_q.split()[0]} guide", next_q
            fy_rev_label = f"the {fwd_label}, applied to the year"
            fwd_comment = f"the {next_q} net revenue growth guide ({g['basis']}), {g['source']}"
            gq_text = (f"{fy_now}: {g['doc']} guides {next_q} net revenue growth at {lo:g}-{hi:g}% ('{g['quote']}'), BASE's next-quarter "
                       f"input (the organic-range reading: {g['basis']}); its GAAP growth is words ('{g['gaap_words']}') and the year's "
                       f"words ('{g['fy_words']}') give no field; the last full year's EPS stands (the rollover rule), and there is no "
                       "guided margin step")
        else:
            gq_text = (f"{fy_now}: {g['doc']} revises the {next_q} net revenue guide to words ('{g['quote']}') and says '"
                       f"{g['withdrawn_fy']}': the earlier range ({gq[-2]['q_rev_growth'][0]:g}-{gq[-2]['q_rev_growth'][1]:g}%, "
                       f"{gq[-2]['doc']}) no longer stands and words give no field, so the latest quarter's net revenue growth stands in "
                       "(the UNP rule), the last full year's EPS stands (the rollover rule), and there is no guided margin step")
    if gq_text:
        guide_text = gq_text
    elif oe and (not oh or oe[-1]["published"] > oh[-1]["published"]):
        guide_text = (f"{fy_now}: no outlook in numbers in any filing; the {oe[-1]['quarter']} release files no presentation ('"
                      f"{oe[-1]['outlook_elsewhere']}': the slides were posted, not filed), so it gives no field: the latest quarter's net "
                      "revenue growth stands in (the UNP rule), the last full year's EPS stands (the rollover rule), and there is no guided "
                      "margin step; the investment community meetings' longer-term objectives are multi-year and add nothing")
    elif oh and (not ow or oh[-1]["published"] > ow[-1]["published"]):
        guide_text = (f"{fy_now}: no outlook in numbers in any filing; the {oh[-1]['quarter']} presentation lists '{oh[-1]['outlook_headings']}' "
                      "as headings only (the figures were given on the call, not filed), so it gives no field: the latest quarter's net "
                      "revenue growth stands in (the UNP rule), the last full year's EPS stands (the rollover rule), and there is no guided "
                      "margin step; the investment community meetings' longer-term objectives are multi-year and add nothing")
    elif ow:
        guide_text = (f"{fy_now}: no outlook in numbers in any filing; the {ow[-1]['quarter']} presentation's '{ow[-1]['outlook_words']}' "
                      "is words and gives no field (the ACN words rule): the latest quarter's net revenue growth stands in (the UNP "
                      "rule), the last full year's EPS stands (the rollover rule), and there is no guided margin step")
    else:
        guide_text = (f"{fy_now}: no outlook in any filing: the latest quarter's net revenue growth stands in (the UNP rule), the last "
                      "full year's EPS stands (the rollover rule), and there is no guided margin step")
    cat3 = (f"(3) Gross dollar volume, processed transactions and cross-border volume — the drivers of assessments and operations "
            f"fees, in each release ({latest['quarter']}: see the revenue line)")
    margin_guided = False
    fy_margin_base = h["prev_fy_op_margin"]
    margin_comment = "False: no margin guide in numbers, so no guided step; the signal uses the latest quarter's change"

    # ── dividend: the latest declared quarterly rate, each from the first filing that states it ──
    divs = [(d["published"], d["quarterly"] * 4, d["note"], d["source"]) for d in facts.get("dividends", []) if d["published"] <= as_of]
    _, dividend, dividend_note, dividend_src = max(divs, key=lambda x: x[0])
    exchange = h["exchange"]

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
    eps = {**eps_hist, cur_fy: eps_now}                                # + current-FY EPS, for the P/E series
    fy = lambda d: min(fiscal_year(d), cur_fy)     # a day past the last guided year keeps that year's EPS
    # the window: up to ten years, from the 2006-05-25 listing (the listing rule; the history's first year, FY2004, predates it)
    window = [d for d in days if d > minus_years(as_of, 10) and (not h["pe_window_start"] or d >= h["pe_window_start"])]
    assert window[0] >= h["listing"], "the window never starts before the listing"
    gone = sorted({fy(d) for d in window} & set(excluded))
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

    # ── era-dependent text, from facts only: no disruption theme has dated evidence on AS_OF ──
    stage, watch, factors = "none", [], []
    sig_name, trigger = "Disruption theme: none live", "No live disruption theme"
    key_tail = ("A spending slowdown shows up in gross dollar volume and cross-border volume first;\n"
                "  the bear needs it in processed transactions as well.")
    theme_summary = "no disruption theme has dated evidence"
    cat4 = (f"(4) Receivables — {latest['receivables_pct']:+.1f}% against revenue {latest['sales_pct']:+.1f}% in {latest['quarter']} "
            f"({latest['receivables_gap_pp']:+.1f}pp): customers paying more slowly would show here first")
    why = h["why"]
    # (MA 2010-2013) CLOUD is live from 2012-10-30; its scope names no payments network and no MasterCard 10-K names the cloud, so it is
    # out of scope: its scope is quoted from its live date (the V and other 2010-2013 readings)
    cl = retro_tool.load_taxonomy()["themes"]["CLOUD"]
    if h.get("theme_words"):
        # (MA 2014-2017) each live theme on the vintage's own 10-K words (the AXP encoding); any theme not read here needs an encoding
        tax = retro_tool.load_taxonomy()["themes"]
        live = sorted((t["live_from"], k) for k, t in tax.items() if t["live_from"] <= as_of and k != "OFFSHORE")
        if not {k for _, k in live} <= READ_THEMES:
            sys.exit(f"{as_of}: live themes {live}: the MA builder reads only {sorted(READ_THEMES)}; decide an encoding first")
        # (MA 2018-2021) CRYPTO's scope names payments networks: from its live date the 10-K's own words put it on the watch list,
        # company-acknowledged, with no market read (the V encoding); a factor pair that nets to zero only if the 10-K names a crypto
        # offering of Mastercard's own ('crypto_own_quote'). The theme signal stays at 2/4, so only text changes
        crypto_live = any(k == "CRYPTO" for _, k in live)
        if crypto_live:
            assert h.get("crypto_quote"), (as_of, "CRYPTO is live: the vintage needs its 10-K's crypto words")
        why += "".join(f"; {k} is live (from {d}) but its scope ('{tax[k]['scope']}') names no payments network ({h['theme_words'][k]}): "
                       "out of scope" for d, k in live if k != "CRYPTO")
        if h.get("why_tail_builder"):     # (MA 2018-2021) the watch-list sentence follows the date, not the vintage
            why += ("; OFFSHORE is scoped to IT services" + (", and no other live theme names a payments network, so the watch list is "
                                                             "empty" if not crypto_live else ""))
        if crypto_live:
            val_word = "a premium" if pe_now_pctl >= 70 else "a discount to its own history" if pe_now_pctl <= 30 else "near its own median"
            own = h.get("crypto_own_quote")
            stage = "crypto"
            watch = [{"theme": "CRYPTO", "status": "live, company-acknowledged; no market read",
                      "reason": (f"Live: Mastercard's own {h['fy_label']} 10-K says '{h['crypto_quote']}' ({h['crypto_note']})"
                                 + (f" It names a crypto offering of its own: '{own}'" if own else "")
                                 + f". The stock trades at {close / eps_now:.1f}x {fy_e_s} — {val_word}. Re-file as DISRUPTION_EXPOSED (CRYPTO) only if dated evidence shows the market pricing crypto "
                                   "disintermediation of Mastercard's network specifically.")}]
            if own:
                factors = [(f"Crypto: Mastercard's own crypto offering ({h['fy_label']} 10-K)", 0.2, 0.10),
                           (f"Crypto competition ({h['fy_label']} 10-K): cryptocurrencies among the changes in global payments", -0.2, 0.10)]
            sig_name = "Crypto: disintermediation of card payments"
            trigger = "Payments move to crypto rails that bypass card networks faster than Mastercard links them to its own"
            theme_summary = "crypto is live and company-acknowledged; no dated evidence ties the multiple to it"
            why += (f"; CRYPTO is live (from {tax['CRYPTO']['live_from']}) and its scope ('{tax['CRYPTO']['scope']}') names payments "
                    "networks: the 10-K's words put it on the watch list, company-acknowledged, with no dated evidence that the market "
                    "prices it for Mastercard")
    elif cl["live_from"] <= as_of:
        why += (f"; CLOUD is live (from {cl['live_from']}) but its scope ('{cl['scope']}') names no payments network and no MasterCard "
                "10-K names the cloud: out of scope")

    after_print = [p for p in prints if p["published"] < as_of and not any(p["published"] < d < as_of for d in days)]
    tag = f"(day after the {after_print[-1]['quarter']} print)" if after_print else f"(pre-{next_q} print)"
    # only a print public before the open can meet AS_OF's close: a print dated AS_OF occurs only in a week with no trading day after
    # its release (Q1 2009, released before the open on Friday 2009-05-01)
    same_day = [p for p in prints if p["published"] == as_of]
    if same_day:
        assert "before the open" in same_day[-1].get("release_time", ""), (as_of, same_day[-1]["quarter"], "released on AS_OF, not before the open")
        tag = f"(day of the {same_day[-1]['quarter']} print, public before the open)"

    company = h["company"]
    names = [c for c in facts.get("company_names", []) if c["published"] <= as_of]     # (MA 2014-2017) Mastercard from 2016-09-30
    name_ids = []
    if names:
        company, name_ids = names[-1]["name"], [names[-1]["source"]]
    rr_ids = [p["source"] for p in public if p.get("restates_revenue") and p["published"] > vintages[-1]["published"]]
    ids = (list(h["sources"]) + [x for p in prints for x in [p["source"]] + p.get("extra_sources", [])]
           + [public[i - 1]["source"]] + ([dividend_src] if dividend_src else []) + split_ids + name_ids + rr_ids + guide_ids)
    sources = [dict(id=x, **facts["sources"][x]) for x in dict.fromkeys(ids)]
    sources.append({"id": "Y0", "published": as_of, "title": "Yahoo Finance daily prices, MA and S&P 500, truncated at AS_OF",
                    "url": "https://finance.yahoo.com/quote/MA/history",
                    "supports": f"close ${close:.2f} as traded on AS_OF, 52-week range, realized vol, beta, the {window_label} P/E "
                                f"distribution from {window[0]}"})
    for s in sources:
        assert s["published"] <= as_of, (as_of, s["id"])

    latest_keys = ("quarter", "release", "sales_b", "sales_pct", "seq_pct", "net_to_gross", "net_to_gross_bp", "op_margin",
                   "op_margin_bp", "opex_pct", "opex_gap_pp", "receivables_b", "receivables_pct", "receivables_gap_pp", "eps_q",
                   "eps_q_prior")
    rev = {int(k): v for k, v in h["revenue_usd_b"].items()}
    # FY revenues (the segment bridge, display): the last full year's net revenues grown at the forward rate (no FX guide)
    fy_revenue_b = rev[max(rev)] * (1 + sum(fwd) / 2 / 100)
    shares = {int(k): v for k, v in h["diluted_shares_m"].items()}
    first_excl = "; ".join(f"FY{int(y) % 100:02d} {t}" for y, t in sorted(h.get("eps_first_excluded", {}).items()))
    rev_text = (f"Revenue: {latest['sales_note']}; {latest['special_note']}; {latest['receivables_note']}; {latest['eps_note']}; "
                f"{latest['shares_note']}" + (f"; {latest['note']}" if latest.get("note") else "")
                + (f"; {latest['split_note']}" if latest.get("split_note") else ""))
    cash_return = f"dividend {dividend_note}"
    if h["prev_fy_net_to_gross"] is not None and latest["net_to_gross"] is not None:
        share_gain = (f"Franchise: {h['fy_label']} net revenues {h['prev_fy_sales_growth']:+.1f}%, {h['prev_fy_net_to_gross']:.1f}% of gross "
                      f"revenues kept after rebates and incentives; {latest['quarter'].split()[0]} {latest['net_to_gross']:.2f}% "
                      f"({latest['net_to_gross_bp']:+.0f}bp YoY)")
    elif latest.get("gross_note"):     # (MA 2022-2026) from Q1 2023 no filing reports gross revenue or rebates
        share_gain = (f"Franchise: {h['fy_label']} net revenues {h['prev_fy_sales_growth']:+.1f}%; the share of gross revenues kept after "
                      f"rebates and incentives is n/r ({latest['gross_note']})")
    else:       # (MA 2014-2017) Q4 2016 until the FY2016 10-K: no gross revenue reported
        share_gain = (f"Franchise: {h['fy_label']} net revenues {h['prev_fy_sales_growth']:+.1f}%; the share of gross revenues kept after "
                      f"rebates and incentives is n/r ({latest['quarter']}'s release reports no gross revenue)")
    if latest["net_to_gross_bp"] is None and latest.get("gross_note"):
        engine = nr3_engine(engine)    # (MA 2022-2026) the n/r copy with no later figure (ma3_engine.py.tmpl)
    elif latest["net_to_gross_bp"] is None:
        engine = nr_engine(engine)     # the None-tolerant copy (ma2_engine.py.tmpl; sensitivity variants carry over)
    R = repr
    head = f'''#!/usr/bin/env python3
"""
MA Signal Model  ·  RETROSPECTIVE as of {as_of}  {tag}  (methodology v2, retro method r2)
──────────────────────────────────────────────────────────────────────
{company} ({exchange}: MA)  ·  {h["business_line"]}
Generated by retro/build_ma.py from retro/facts/MA.json: the constants below are the facts public on
AS_OF; the engine underneath derives every scenario input from them by frozen rules. Do not edit by hand.

Format: segment bridge → signal dashboard → bear anatomy → updated EPP →
        conservative growth → volatility context → probability → robustness
"""

# ── RETROSPECTIVE FRAME ───────────────────────────────────────────────────────
TICKER      = "MA"
COMPANY     = {R(company)}
AS_OF       = "{as_of}"
PRICE_DATE  = "{as_of}"
METHODOLOGY = ("house v2 (EPP-distance adjustment), 6-section format; retro method r2: scenario inputs "
               "derived from dated facts by frozen rules (retro/README.md); revenue, net-to-gross, expense, "
               "receivables and operating-margin signals with MasterCard's rule-T thresholds")
SOURCES = {json.dumps(sources, ensure_ascii=False, indent=4)}

# Durability as judged on AS_OF from the dated facts above.
PIT_PROFILE = {{
    "kind": {R(h["kind"])},
    "risk": 2,
    "why": {R(why)},
    "theme_watch": {R(watch)},
    "evidence": [],
}}

# ── FACTS: market (prices truncated at AS_OF, as traded) ─────────────────────
EXCHANGE        = {R(exchange)}   # display only
CURRENT_PRICE   = {close:.2f}   # USD, {exchange} close {as_of}, as traded (listed {h["listing"]})
REQUIRED_RETURN = 0.15
HORIZON_YEARS   = 2
PE_PCTL         = {R(pctl)}   # current-FY P/E over the window below
PE_NOW_PCTL     = {pe_now_pctl}    # share of those daily P/Es at or below the AS_OF one
WINDOW_LABEL    = {R(window_label)}   # P/E window: {window[0]} .. AS_OF ({len(window)} trading days; from the listing)
YEARLY_MIN_PE   = {R(yearly)}   # (calendar year, lowest P/E, date)
VOL_ANNUAL_PCT  = {vol:.3f}   # 1-yr realized, daily log returns
VOL_BETA        = {beta:.2f}    # 1-yr beta vs S&P 500
VOL_52W_LOW     = {low52:.2f}
VOL_52W_HIGH    = {high52:.2f}
REF_LOW         = {px[ref][2]:.2f}   # lowest close of the last 52 weeks, {ref}
REF_LOW_LABEL   = {R(MONTHS[int(ref[5:7]) - 1])}

# ── FACTS: company history ({", ".join(h["sources"])}, vintage {h["published"]}{h["extended"]}) ──
EPS_NORM      = {R({y: round(v, 4) for y, v in eps_hist.items()})}   # {h["normalization"]}{"; " + h["split_note"] if h.get("split_note") else ""}
EPS_FIRST_EXCLUDED = {R(first_excl)}
EPS_EXCLUDED  = {R({y: t for y, t in sorted(excluded.items())})}
REVENUE_HIST  = {R({y: round(v, 6) for y, v in rev.items()})}   # net revenues, USD bn
SHARES_HIST   = {R({y: round(v, 3) for y, v in shares.items()})}   # diluted weighted average shares, millions
FY_E, FY_E_S, FY_H, FY_PREV = {R(fy_e)}, {R(fy_e_s)}, {R(fy_h)}, {R(h["fy_label"])}
PREV_FY_MARGIN = {h["prev_fy_op_margin"]}   # operating margin, {h["prev_fy_op_margin_note"]}
CHECK_PRETAX_MARGIN = {h["prev_fy_pretax_margin"]}   # pre-tax margin for the EPS check (display), {h["prev_fy_pretax_margin_note"]}
TAX_RATE      = {h["tax_rate"]}   # {h["tax_note"]}
CONS_DIVIDEND = {dividend:.2f}   # {dividend_note}
VOL_DIVIDEND  = CONS_DIVIDEND
MARGIN_SIGNAL_NAME = {R(h["margin_signal_name"])}

# ── FACTS: latest print ({latest["source"]}, published {latest["published"]}) and the {fy_now} outlook ──
LATEST          = {R({k: latest.get(k) for k in latest_keys})}
PREV_SALES      = {R(prev)}
EPP_TODAY_EPS   = {round(eps_now, 6)}   # {eps_label_short}
EPS_LABEL       = {R(eps_label_short)}
FWD_GUIDE       = {R(tuple(fwd))}   # {fwd_comment}
FWD_GUIDE_LABEL, FWD_PERIOD, FWD_BASIS_SHORT = {R(fwd_label)}, {R(fwd_period)}, {R(fwd_short)}
GUIDE_TEXT      = {R(guide_text)}
MARGIN_GUIDED   = {margin_guided}   # {margin_comment}
FY_MARGIN_BASE  = {fy_margin_base}
FY_REVENUE_B    = {fy_revenue_b:.4f}
FY_REVENUE_LABEL = {R(fy_rev_label)}
SHARES_DIL_B    = {latest["diluted_shares_m"] / 1000:.4f}
GROUPS          = {R([tuple(g) for g in h["groups"]])}
GROUPS_BASIS    = {R(h["groups_basis"])}
NEXT_PRINT      = {R(latest["next_print"])}
SHARE_GAIN_TEXT = {R(share_gain)}
BALANCE_TEXT    = {R(f"Cash and cash equivalents ${latest['cash_b']:.3f}B, {latest['debt_note']} ({latest['quarter']}), {h['fcf_label']} free cash flow {_usd_b(h['fcf_b'])} ({h['fcf_note']}), " + (f"dividend ${dividend:.2f} a year" if dividend else "no dividend"))}
REVENUE_TEXT    = {R(rev_text)}
CAPITAL_RETURN  = {R(cash_return)}
THEME_FACTORS   = {R(factors)}
THEME_SIGNAL_NAME    = {R(sig_name)}
THEME_SIGNAL_TRIGGER = {R(trigger)}
THEME_SUMMARY        = {R(theme_summary)}
KEY_TRIGGER_TAIL     = {R(key_tail)}
CATALYST_3      = {R(cat3)}
CATALYST_4      = {R(cat4)}
'''
    os.makedirs(os.path.join(out, as_of), exist_ok=True)
    with open(os.path.join(out, as_of, "model.py"), "w", encoding="utf-8") as fh:
        fh.write(head + engine)
    return tag, latest["quarter"], stage


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("dates", nargs="*")
    ap.add_argument("--weekly", nargs=2, metavar=("START", "END"))
    ap.add_argument("--out", default=OUT, help="output folder (default staging/retrospective/V)")
    a = ap.parse_args()
    with open(FACTS, encoding="utf-8") as fh:
        facts = json.load(fh)
    with open(ENGINE, encoding="utf-8") as fh:
        engine = fh.read()
    with open(ENGINE_NR, encoding="utf-8") as fh:
        engine_nr = fh.read()
    assert engine_nr == nr_engine(engine), "ma2_engine.py.tmpl must equal nr_engine(ma_engine.py.tmpl)"
    with open(ENGINE_NR3, encoding="utf-8") as fh:
        assert fh.read() == nr3_engine(engine), "ma3_engine.py.tmpl must equal nr3_engine(ma_engine.py.tmpl)"
    raw, spx = load_series(SYMBOL), load_series("^GSPC")
    dates = list(a.dates)
    if a.weekly:
        dates += weekly_dates(a.weekly[0], a.weekly[1], sorted(raw), facts["prints"])
    for d in sorted(set(dates)):
        tag, q, stage = build(d, facts, raw, spx, engine, os.path.abspath(a.out))
        print(f"{d}  {tag:<45}  latest print {q:<8}  theme evidence: {stage}")


if __name__ == "__main__":
    main()
