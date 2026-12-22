#!/usr/bin/env python3
"""
Extend retro/facts/ELV.json (Anthem, Inc., NYSE: ANTM; CIK 1156039) with 2018-2021: the facts public from 2018-01-01 to 2021-12-31, from
the company's own filings.

    python3 -I retro/generators/elv/gen_elv.py <dir>                  # the 2008-2009 sheet, the base (byte for byte)
    python3 -I retro/generators/elv/gen_elv_2010.py <dir>             # 2010-2013
    python3 -I retro/generators/elv/gen_elv_2014.py <dir>             # 2014-2017
    python3 -I retro/generators/elv/gen_elv_2018.py <dir> [--check]
    python3 -I retro/tools/verbatim.py <dir>/checklist_elv_2018.json

<dir> is gen_elv.py's download directory (edgar.py's default generic client name; never the owner's email), which also needs
    python3 retro/tools/edgar.py fetch 1156039 <dir> --from 2018-01-01 --to 2021-12-31 --forms 8-K 8-K/A 10-Q 10-K 10-K/A

Every earlier source, vintage, print, guide, dividend, name, deal state, theme reading and rule-T value is asserted unchanged; this script
only appends. As in gen_elv.py each figure is read from its own labelled row, every identity a statement carries is asserted, every rate is
computed, and every quotation is asserted word for word in its own filing. Only filings accepted by 2021-12-31 are read. --check compares
the output with the committed sheet (first cut back to the base). Later ranges append to this sheet, so keep it byte-stable.

Rules (retro/README.md, "ELV 2018-2021"; decided before any 2018-2021 model was built or scored):
  - FY2017 stays at GAAP: the one-time tax-law benefit ($1,108.3M) is under the year's income without it ($2,734.5M), so the frozen test for
    a year distorted by one-off benefits is not met, and no filing prints an EPS excluding only the benefit;
  - every EPS guide of the range is 'greater than $X': a one-sided bound, no field ('eps_bound');
  - the Q1 2020 release withdraws every FY2020 metric but the EPS bound: 'withdrawn' voids the revenue guide (the LOW, SHW and WMT rule);
  - fees are operating revenue other than premiums, the rule-T definition, so product revenue (from 2019) is in them as other revenue was;
  - the cost of products sold is in 'drugs_m', as in 2012-2013; the company subtracts it in operating gain;
  - deals and litigation are text ('deals'), each state from the filing that reports it; a closed one has no note and drops out.
"""
import copy
import datetime as dt
import json
import os
import re
import sys
from zoneinfo import ZoneInfo

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import gen_elv as G0  # noqa: E402

OUT = os.path.abspath(os.path.join(HERE, "..", "..", "facts", "ELV.json"))
D = next(a for a in sys.argv[1:] if not a.startswith("--"))
CHECK = "--check" in sys.argv
START, CUT, NBASE = "2018-01-01", "2021-12-31", 90
LISTS = ("history_vintages", "prints", "guides", "dividends", "deals")
Doc, pct, MON = G0.Doc, lambda x, y, n=1: round((y / x - 1) * 100 + 0.0, n), G0.MON
dec = lambda v: f"{v:,.0f}" if v == int(v) else f"{v:,.1f}"
m_ = lambda v: f"${dec(v)}M" if v >= 0 else f"$({dec(-v)})M"

text0 = open(OUT, encoding="utf-8").read()
B = json.loads(text0)
B["sources"] = {k: v for k, v in B["sources"].items() if int(k[2:]) <= NBASE}
for k in LISTS:
    B[k] = [x for x in B[k] if x["published"] < START]
B["theme_readings"] = B["theme_readings"][:5]
B.pop("_doc_2018_2021", None)
assert len(B["sources"]) == NBASE and [len(B[k]) for k in LISTS] == [11, 43, 63, 5, 13] and len(B["theme_readings"]) == 5, [len(B[k]) for k in LISTS]
BASE = copy.deepcopy(B)
ROWS = {r[3]: r for r in json.load(open(os.path.join(D, "allrows.json"), encoding="utf-8"))}
SRC, sid = B["sources"], {}


def dated(acc):
    t = dt.datetime.fromisoformat(ROWS[acc][1].replace("Z", "+00:00")).astimezone(ZoneInfo("America/New_York"))
    d, hm = t.date(), t.strftime("%H:%M")
    assert START <= d.isoformat() <= CUT, acc
    if hm < "09:30":
        return d.isoformat(), f"accepted {d} {hm} ET, before the open"
    if hm < "16:00":
        return d.isoformat(), f"accepted {d} {hm} ET, during the session"
    n = d + dt.timedelta(days=1)            # two filings (the Q3 2020 10-Q and the FY2020 10-K): the next day is a trading day
    assert acc in ("0001156039-20-000089", "0001156039-21-000012") and n.isoformat() in ("2020-10-29", "2021-02-19"), acc
    return n.isoformat(), f"accepted {d} {hm} ET, after the close: counts from {n}"


def source(key, acc, title, supports):
    pub_, filed = dated(acc)
    n = f"EL{len(SRC) + 1}"
    SRC[n] = dict(published=pub_, filed=filed, title=f"Anthem, Inc. {title}", url=G0.URL.format(nodash=acc.replace("-", ""), acc=acc),
                  supports=supports)
    sid[key] = n


pub = lambda key: SRC[sid[key]]["published"]

# ── the 10-Ks of FY2017-FY2020 ──
TENK = {2017: "0001156039-18-000003", 2018: "0001156039-19-000004", 2019: "0001156039-20-000003", 2020: "0001156039-21-000012"}
K = {y: Doc(D, acc, "10-K__") for y, acc in TENK.items()}
for y, acc in TENK.items():
    source(("10-K", y), acc, f"FY{y} 10-K", "statements of income, selected financial data, segments, Items 1, 1A and 5; history vintage")
PTI, TAX = r"Income before income tax (?:\(benefit\) )?expense \|", r"Income tax (?:\(benefit\) )?expense \|"
LAB = {"prem": r"Premiums \|", "adm": r"Administrative fees \|", "oth": r"Other revenue \|", "prod": r"Product revenue \|",
       "comb": r"Administrative fees and other revenue \|", "rev": r"Total operating revenue \|", "inv": r"Net investment income \|",
       "ben": r"Benefit expense \|", "cost": r"Cost of products sold \|", "sga": r"(?:Total s|S)elling, general and administrative expense \|",
       "pti": PTI, "tax": TAX, "ni": r"Net income \|", "nci": r"Net (?:income|loss) attributable to noncontrolling interests \|",
       "shni": r"Shareholders’ net income \|"}
OPTIONAL = {"adm", "oth", "prod", "comb", "cost", "nci", "shni"}
OG = lambda s, k: round(s["rev"][k] - s["ben"][k] - s["cost"][k] - s["sga"][k], 1)


def lines(d, i, j, n):
    """Every labelled line of one statement, n periods; a line the statement does not carry is zero; its identities are asserted."""
    s = {}
    for k, rx in LAB.items():
        rows = [ln for ln in d.lines[i:j] if re.match(rx, ln.strip())]
        assert rows or k in OPTIONAL, (d.acc, k)
        s[k] = d.row(rx, i, j)[:n] if rows else [0.0] * n
        assert len(s[k]) == n and None not in s[k], (d.acc, k, s[k])
    assert any(s["comb"]) != any(s["adm"]), d.acc                  # one presentation or the other
    u = 1.01 if all(v == int(v) for k in ("prem", "rev", "ben") for v in s[k]) else 0.11       # whole or tenths of millions
    s["fee"] = [round(sum(s[c][k] for c in ("adm", "oth", "prod", "comb")), 1) for k in range(n)]
    s["og"] = [OG(s, k) for k in range(n)]
    for k in range(n):
        assert abs(s["prem"][k] + s["fee"][k] - s["rev"][k]) < 0.11 and abs(s["pti"][k] - s["tax"][k] - s["ni"][k]) < u, (d.acc, k)
        assert s["shni"][k] == 0 or abs(s["ni"][k] + s["nci"][k] - s["shni"][k]) < u, (d.acc, k)
    s["whole"] = u > 1
    return s


ST, SEL, SH = {}, {}, {}
CLOUD1 = "Customer’s Accounting for Fees Paid in a Cloud Computing Arrangement"
CLOUD2 = "Customer’s Accounting for Implementation Costs Incurred in a Cloud Computing Arrangement that is a Service Contract"
VENDOR = "cloud infrastructure and multi-cloud management services"
for y, d in K.items():
    i = [i for i, ln in enumerate(d.lines) if ln.strip().lower() == "consolidated statements of income"
         and any(x.strip().startswith("Premiums |") for x in d.lines[i:i + 12])][-1]
    j = next(k for k in range(i, i + 50) if d.lines[k].strip().startswith("Dividends per share"))
    assert re.search(rf"\b{y} \| {y - 1} \| {y - 2}\b", "\n".join(d.lines[i:i + 5])), y
    s = lines(d, i, j, 3)
    s["eps"] = d.row(r"Diluted \|", i, j, 3)
    ST[y] = s
    i = next(i for i, ln in enumerate(d.lines) if re.match(r"\s*Total operating revenue\s*[23] \|", ln))
    hdr = next(ln for ln in reversed(d.lines[:i]) if len(re.findall(r"\b20\d\d", ln)) == 5)
    yrs = [int(c) for c in re.findall(r"\b(20\d\d)", hdr)]
    assert yrs == list(range(y, y - 5, -1)), (y, yrs)
    rev = d.row(r"Total operating revenue\s*[23] \|", i, i + 1, 5)
    eps = d.row(r"Diluted net income per share(?: - continuing operations)? \|", i, i + 20, 5)
    SEL[y] = {yy: (r, e) for yy, r, e in zip(yrs, rev, eps)}
    assert rev[:3] == s["rev"] and eps[:3] == s["eps"], y
    v = d.row(r"Denominator for diluted earnings per share \|", n=3)
    SH.update({(y, y - k): v[k] for k in range(3)})
    low = d.flat.lower()
    assert not any(w in low for w in ("cyclical", "offshore", "off-shore", "e-commerce", "ecommerce", "amazon", "streaming", "electric vehicle",
                                      "crypto", "bitcoin", "blockchain", "digital currenc", "national economy")), y
    assert ("climate change" in low) == (y >= 2019), y
    ctx = {low[m.start():m.start() + 27] for m in re.finditer("cloud", low)}
    assert ("cloud computing arrangement" in ctx) and (len(ctx) == 1) == (y < 2020), (y, ctx)
for y, w in ((2017, CLOUD1), (2018, CLOUD1), (2018, CLOUD2), (2019, CLOUD2), (2020, CLOUD2), (2020, VENDOR)):
    K[y].quote(w)
CLIMATE = "global climate change could result in certain types of natural disasters occurring more frequently or with more intense effects"
for y in (2019, 2020):
    K[y].quote(CLIMATE)
E_OF = {int(yy): e for yy, e in BASE["history_vintages"][-1]["eps_normalized"].items()}
R_OF = {int(yy): e for yy, e in BASE["history_vintages"][-1]["revenue_usd_b"].items()}
for y in SEL:                           # nothing is restated: EPS equal, revenue equal to the rounding of whole millions, shares equal
    for yy, (r, e) in SEL[y].items():
        assert E_OF.setdefault(yy, e) == e and abs(R_OF.setdefault(yy, r / 1000) - r / 1000) < 0.00051, (y, yy)
for (y, yy), v in SH.items():
    assert all(SH.get((z, yy), v) == v for z in TENK) and BASE["history_vintages"][-1]["diluted_shares_m"].get(str(yy), v) == v, (y, yy)
# the frozen test for a year distorted by one-off benefits: the benefit against the year's income without it
BENEFIT = 1108.3
K[2017].quote("For the year ended December 31, 2017, we recognized a non-recurring income tax benefit of $1,108.3 related to the remeasurement of our "
              "deferred tax balance pursuant to the Tax Cuts and Jobs Act.")
assert ST[2017]["ni"][0] == 3842.8 and BENEFIT < ST[2017]["ni"][0] - BENEFIT, "FY2017 is distorted: decide its encoding"

# ── the releases, Q4 2017 to Q3 2021, and the 10-Qs that follow ──
REL = [("Q4 2017", "0001193125-18-026073", None), ("Q1 2018", "0001193125-18-129800", "0001156039-18-000005"),
       ("Q2 2018", "0001193125-18-225146", "0001156039-18-000010"), ("Q3 2018", "0001193125-18-312851", "0001156039-18-000013"),
       ("Q4 2018", "0001193125-19-021591", None), ("Q1 2019", "0001193125-19-115614", "0001156039-19-000007"),
       ("Q2 2019", "0001193125-19-200472", "0001156039-19-000013"), ("Q3 2019", "0001193125-19-272013", "0001156039-19-000016"),
       ("Q4 2019", "0001193125-20-017551", None), ("Q1 2020", "0001193125-20-124220", "0001156039-20-000028"),
       ("Q2 2020", "0001193125-20-201725", "0001156039-20-000070"), ("Q3 2020", "0001193125-20-279045", "0001156039-20-000089"),
       ("Q4 2020", "0001193125-21-018334", None), ("Q1 2021", "0001193125-21-123532", "0001156039-21-000041"),
       ("Q2 2021", "0001193125-21-220025", "0001156039-21-000075"), ("Q3 2021", "0001193125-21-302489", "0001156039-21-000091")]
E = {q: Doc(D, acc, "EX-99.1") for q, acc, _ in REL}
T = {q: Doc(D, acc, "10-Q__") for q, _, acc in REL if acc}
for q, acc, _ in REL:
    source(q, acc, f"{q} earnings release (8-K Item 2.02, exhibit 99.1)", "the quarter's statement of income, the outlook")
    assert "before the open" in SRC[sid[q]]["filed"], q
NEXT = {1: "Q2 {y} print (the quarter ends in Jun)", 2: "Q3 {y} print (the quarter ends in Sep)", 3: "Q4 {y} print (the quarter ends in Dec)",
        4: "Q1 {n} print (the quarter ends in Mar)"}
END = {1: "03-31", 2: "06-30", 3: "09-30", 4: "12-31"}
EPSQ, DILQ = r"(?:Shareholders’ n|N)et income per diluted share \|", r"Diluted shares \|"


def statement(q, period):
    d, y = E[q], int(q[3:])
    heads = [i for i, ln in enumerate(d.lines) if ln.strip() == "Consolidated Statements of Income"]
    i = next(i for i in heads if re.search(period, " ".join(d.lines[i:i + 6])))
    assert re.search(rf"{y} \| {y - 1}\b", "\n".join(d.lines[i:i + 6])), (q, "columns")
    j = next(k for k in range(i, i + 50) if d.lines[k].strip().startswith("Diluted shares |")) + 4
    s = lines(d, i, j, 2)
    s["eps"], s["sh"] = d.row(EPSQ, i, j)[:2], d.row(DILQ, i, j)[:2]
    seen = 0
    for ln in d.lines[i:j]:
        for rx, n_, b_ in ((r"Benefit expense as a percentage of premiums", "ben", "prem"),
                           (r"Selling, general and administrative expense as a perc", "sga", "rev")):
            if re.match(rx, ln.strip()):
                shown = [float(x) for x in re.findall(r"([\d.]+)%", ln)[:2]]
                for k in range(2):
                    assert abs(s[n_][k] / s[b_][k] * 100 - shown[k]) < 0.0562, (q, ln, s[n_][k] / s[b_][k] * 100)
                G0.record(d.file, ln.strip())
                seen += 1
    assert seen == 2, (q, "published ratios", seen)
    return s


BULLETS = [r"{o} quarter (?:GAAP )?net income was \$\d+\.\d\d per share, including net (?:negative|positive) adjustment items of \$\d+\.\d\d per share",
           r"GAAP net income was \$\d+\.\d\d per share in the (?:{l} )?quarter, including net (?:negative|positive) adjustment items of \$\d+\.\d\d per share",
           r"{o} quarter net income increased \d+% to \$[\d.]+ billion",
           r"{o} quarter net income was \$[\d.]+ (?:b|m)illion, growth of \d+% over the prior year quarter"]
STQ, prev_rev = {}, BASE["prints"][-1]["raw"]["rev_m"]
ORD = {1: "First", 2: "Second", 3: "Third", 4: "Fourth"}
RAW_OF = {p["quarter"]: p["raw"] for p in BASE["prints"]}
for q, acc, tenq in REL:
    n, y = int(q[1]), int(q[3:])
    d, s = E[q], statement(q, "Three Months")
    STQ[q] = s
    RAW_OF[q] = None
    ago = f"Q{n} {y - 1}"               # the year-ago column equals that quarter's own release, to rounding: no restatement
    old = {k: STQ[ago][k][0] for k in ("prem", "fee", "rev", "ben", "cost", "sga", "og", "pti", "inv")} if ago in STQ else \
        {k: RAW_OF[ago][f"{nm}_m"] for k, nm in (("prem", "prem"), ("fee", "fee"), ("rev", "rev"), ("ben", "ben"), ("cost", "drugs"), ("sga", "sga"),
                                                 ("og", "og"), ("pti", "pretax"), ("inv", "inv"))}
    for k, v in old.items():
        # tenths against tenths, or whole against whole, are equal; whole against tenths differ by rounding (a fourth quarter is the
        # rounded year less the rounded nine months, so up to $2M)
        tol = 0.11 if s["whole"] == (ago in STQ and STQ[ago]["whole"]) else 2.01
        assert abs(v - s[k][1]) < tol, (q, ago, k, v, s[k][1])
    if ago in STQ:
        assert STQ[ago]["eps"][0] == s["eps"][1] and STQ[ago]["sh"][0] == s["sh"][1], (q, "year-ago EPS")
    if tenq:                            # the 10-Q's statement of income equals the release's, both quarters, on every line used
        t = T[q]
        i = t.at("Total operating revenue |") - 6
        j = next(k for k in range(i, i + 60) if t.lines[k].strip().startswith("Dividends per share"))
        for k in ("prem", "rev", "ben", "cost", "sga", "inv", "pti", "tax", "ni"):
            if any(re.match(LAB[k], ln.strip()) for ln in t.lines[i:j]) or k not in OPTIONAL:
                assert t.row(LAB[k], i, j)[:2] == s[k], (q, k, "10-Q against the release")
            else:
                assert not any(s[k]), (q, k)
        assert t.row(r"Diluted \| [\d$]", i, j)[:2] == s["eps"], (q, "10-Q diluted EPS")
    raw = {}
    for k, nm in (("prem", "prem"), ("fee", "fee"), ("rev", "rev"), ("ben", "ben"), ("sga", "sga"), ("og", "og"), ("pti", "pretax"), ("inv", "inv")):
        raw[f"{nm}_m"], raw[f"{nm}_prior_m"] = s[k]
    raw.update(drugs_m=s["cost"][0], drugs_prior_m=s["cost"][1], rev_prev_q_m=prev_rev)
    bp = lambda a_, b_: round((s[a_][0] / s[b_][0] - s[a_][1] / s[b_][1]) * 10000 + 0.0, 1)
    ratio = lambda a_, b_: round(s[a_][0] / s[b_][0] * 100 + 0.0, 2)
    mem = d.find(r"Medical enrollment totaled (?:approximately )?([\d.]+) million members (?:at|as of) [A-Z][a-z]+ \d+, 20\d\d")
    call = d.find(r"conference call and webcast today at \d:\d\d a\.m\. Eastern (?:Standard|Daylight) Time").group(0)
    rx = next(rx for rx in (b.format(o=ORD[n], l=ORD[n].lower()) for b in BULLETS) if re.search(rx, d.flat))
    bullet = d.find(rx).group(0)
    assert f"${s['eps'][0]:.2f} per share" in bullet or (y == 2018 and n < 4), q        # three releases put no per-share figure in it
    note = f"medical members {mem.group(1)}M at the quarter's end"
    if q == "Q4 2017":
        w = d.quote("the Company recorded a one-time, non-cash deferred tax benefit from corporate tax reform of $1.1 billion")
        note += f"; net income carries the tax-law benefit ('{w}'), outside every signal"
    if s["cost"][0]:
        note += f"; the cost of products sold ({m_(s['cost'][0])} vs {m_(s['cost'][1])}) is subtracted in operating gain, as the company defines it"
    if any(s["nci"]):
        note += f"; EPS is on shareholders' net income of {m_(s['shni'][0])}, after noncontrolling interests"
    if q == "Q3 2020":
        w = d.quote("$594 related to the BCBSA litigation settlement accrual")
        d.quote("$607 related to business optimization charges")
        note += f"; SG&A holds {w.replace('$594', '$594M')} and $607M of business optimization charges"
    fees = (f"product revenue {m_(s['prod'][0])}, administrative fees and other revenue {m_(s['comb'][0])}" if s["prod"][0] else
            f"administrative fees and other revenue {m_(s['comb'][0])}" if s["comb"][0] else
            f"administrative fees {m_(s['adm'][0])} and other revenue {m_(s['oth'][0])}")
    p = dict(quarter=q, fy=y, q=n, published=pub(q), source=sid[q], release=f"{MON[int(pub(q)[5:7]) - 1]} {int(pub(q)[8:])}",
             release_time=f"8-K {SRC[sid[q]]['filed']}; '{call}'", period_end=f"{y}-{END[n]}", raw=raw,
             sales_b=round(s["rev"][0] / 1000, 4), sales_pct=pct(s["rev"][1], s["rev"][0]), seq_pct=pct(prev_rev, s["rev"][0]),
             prem_pct=pct(s["prem"][1], s["prem"][0]), fee_pct=pct(s["fee"][1], s["fee"][0]), ber=ratio("ben", "prem"),
             ber_bp=bp("ben", "prem"), sgar=ratio("sga", "rev"), sgar_bp=bp("sga", "rev"), op_margin=ratio("og", "rev"),
             op_margin_bp=bp("og", "rev"), inv_pct=pct(s["inv"][1], s["inv"][0]), eps_q=s["eps"][0], eps_q_prior=s["eps"][1],
             diluted_shares_m=s["sh"][0], members_m=float(mem.group(1)),
             sales_note=f"operating revenue {m_(s['rev'][0])} vs {m_(s['rev'][1])} a year earlier, {m_(prev_rev)} the quarter before "
                        "(premiums, fees, product and other revenue)",
             mix_note=f"premiums {m_(s['prem'][0])} ({pct(s['prem'][1], s['prem'][0]):+.1f}%), {fees} "
                      f"({pct(s['fee'][1], s['fee'][0]):+.1f}% together); net investment income {m_(s['inv'][0])} "
                      f"({pct(s['inv'][1], s['inv'][0]):+.1f}%), outside operating revenue",
             eps_note=f"diluted EPS ${s['eps'][0]:.2f} vs ${s['eps'][1]:.2f} a year earlier (GAAP net income per share; '{bullet}')",
             shares_note=f"diluted shares {s['sh'][0]:.1f}M vs {s['sh'][1]:.1f}M a year earlier", note=note, item_quotes=[bullet],
             next_print=NEXT[n].format(y=y, n=y + 1))
    if n == 4:
        t, k10 = statement(q, "Year ?(Ended|s Ended)|Twelve Months"), ST[y]
        diff = [k for k in ("prem", "fee", "rev", "ben", "cost", "sga", "pti", "tax", "ni") if t[k][0] != k10[k][0]]
        assert not diff and t["sh"][0] == SH[(y, y)] and t["eps"][0] == k10["eps"][0], (q, "release against the 10-K", diff)
        tl = "; the tax-law benefit in it, $4.14 a share" if y == 2017 else ""
        if tl:
            d.find(r"Deferred tax benefit from Tax Reform \| \(4\.21\) \| — \| \(4\.14\)")
        cst = "benefit, product and SG&A costs" if t["cost"][0] else "benefit and SG&A costs"
        p["fy_actual"] = dict(fy=y, fy_label=f"FY{y % 100:02d}", eps_normalized=t["eps"][0], revenue_usd_b=round(t["rev"][0] / 1000, 4),
                              diluted_shares_m=t["sh"][0], normalization_note=f"FY{y % 100:02d} ${t['eps'][0]:.2f} (GAAP, {q} release{tl})",
                              op_margin=round(t["og"][0] / t["rev"][0] * 100, 2),
                              op_margin_note=f"operating revenue less {cst} / operating revenue {m_(t['rev'][0])} ({q} release)",
                              pretax_margin=round(t["pti"][0] / t["rev"][0] * 100, 2),
                              pretax_margin_note=f"income before income taxes {m_(t['pti'][0])} / operating revenue {m_(t['rev'][0])} ({q} release)",
                              ber=round(t["ben"][0] / t["prem"][0] * 100, 2), sgar=round(t["sga"][0] / t["rev"][0] * 100, 2),
                              sales_growth=pct(t["rev"][1], t["rev"][0]), premium_growth=pct(t["prem"][1], t["prem"][0]),
                              tax_rate=round(t["tax"][0] / t["pti"][0], 4), tax_note=f"tax {m_(t['tax'][0])} on pre-tax {m_(t['pti'][0])} ({q} release)")
    B["prints"].append(p)
    prev_rev = s["rev"][0]

# ── the guides: every EPS guide is a one-sided bound ──
BOUND = r"(?<![Aa]djusted )[Nn]et income is (?:now )?expected to be (greater than \$(\d+\.\d\d) per share)"
ADJ = r"[Ee]xcluding these items, adjusted net income is (?:now )?expected to be greater than \$\d+\.\d\d"
REVR = r"Operating revenue is (?:now )?expected to be in the range of \$([\d.]+) - \$([\d.]+) billion"
REVA = r"Operating revenue is (?:now )?expected to be approximately \$([\d.]+) billion"
WQ = E["Q1 2020"].quote("the Company is withdrawing all other previously issued financial guidance metrics for 2020 until visibility improves")
for q, _, _ in REL:
    n, y = int(q[1]), int(q[3:])
    fy, d = y + (n == 4), E[q]
    assert re.search(rf"Full Year {fy}[ *:(]", d.flat), q
    m, a = d.find(BOUND), d.find(ADJ).group(0)
    g = dict(fy=fy, published=pub(q), source=sid[q], doc=f"{q} release", quotes=[m.group(0)], eps_bound=m.group(1))
    notes = [f"beside it, not used: '{a}'"]
    hit = re.search(REVR, d.flat) or re.search(REVA, d.flat)
    if hit:
        d.quote(hit.group(0))
        r = [float(x) for x in hit.groups()]
        g.update(rev_guide_usd_b=[r[0], r[-1]], rev_label="operating revenue")
        g["quotes"].append(hit.group(0))
    elif q == "Q1 2020":
        g.update(withdrawn=["rev_guide_usd_b"], withdrawn_quote=WQ)
        g["quotes"].append(WQ)
    elif y == 2020:
        g["quotes"].append(d.quote("the Company is not providing other financial guidance metrics for 2020"))
        notes.append("'the Company is not providing other financial guidance metrics for 2020'")
    else:
        assert q == "Q3 2021", q
        notes.append("this release states no operating revenue guide and withdraws none, so the last number stands")
    g["quotes"].append(a)
    g["note"] = "; ".join(notes)
    B["guides"].append(g)
assert [g["doc"] for g in B["guides"][63:] if "rev_guide_usd_b" not in g] == ["Q1 2020 release", "Q2 2020 release", "Q3 2020 release", "Q3 2021 release"]

# ── dividends: annual rates, each from the first filing that states it (every Q4 release) ──
for q, ann, qtr, who in (("Q4 2017", 3.00, "0.75", "Board of Directors"), ("Q4 2018", 3.20, "0.80", "Audit Committee"),
                         ("Q4 2019", 3.80, "0.95", "Audit Committee"), ("Q4 2020", 4.52, "1.13", "Audit Committee")):
    w = E[q].find(rf"the {who} declared a first quarter {int(q[3:]) + 1} dividend to shareholders of \${re.escape(qtr)} per share(?:, reflecting an increase of [\d.]+ percent "
                  rf"from the previous quarterly dividend)?\. On an annualized basis, this equates to a dividend of \${ann:.2f} per share").group(0)
    assert round(float(qtr) * 4, 4) == ann
    B["dividends"].append(dict(published=pub(q), annual=ann, quarterly=float(qtr), source=sid[q], quote=w,
                               note=f"${ann:.2f} a year (a quarterly ${qtr}; 'On an annualized basis, this equates to a dividend of ${ann:.2f} per share', {q} release)"))
for q, _, _ in REL:                     # no other release states another rate
    rate = float(re.search(r"On an annualized basis, this equates to a dividend of \$(\d\.\d\d) per share", E[q].flat).group(1))
    assert rate == [x["annual"] for x in B["dividends"] if x["published"] <= pub(q)][-1], q


# ── deals and litigation, text only: each state from the filing that reports it; a closed one has no note ──
def deal(name, key, note, *quotes):
    if key not in sid:
        q = key[5:]
        source(key, dict((a, c) for a, _, c in REL)[q], f"{q} 10-Q", "the states of the deals and of the litigation text")
    d_ = K[key[1]] if key[0] == "10-K" else T[key[5:]]
    for w in quotes:
        d_.quote(w)
    B["deals"].append(dict(deal=name, published=pub(key), source=sid[key], note=note, quotes=list(quotes)))


deal("HealthSun and America's 1st Choice", ("10-K", 2017), None, "On December 21, 2017, we completed our acquisition of HealthSun",
     "On February 15, 2018, we completed our acquisition of Freedom Health, Inc., Optimum HealthCare, Inc., America’s 1st Choice of South Carolina, Inc. and related entities")
C, CASE = "Cigna", "a terminated merger, in court: "
w1, w2 = "Cigna purported to terminate the Cigna Merger Agreement and commenced litigation against us in the Delaware Court of Chancery", "including the $1.85 billion termination fee"
deal(C, ("10-K", 2017), CASE + f"'{w1}' for damages '{w2}', and Anthem sued Cigna there (FY2017 10-K)", w1, w2, "we initiated our own litigation against Cigna in the Delaware Court")
w1 = "The litigation in Delaware continues."
deal(C, ("10-K", 2018), CASE + f"Cigna claims a $1,850M termination fee, Anthem damages; '{w1}' (FY2018 10-K)", w1, "including the $1,850 termination fee")
w1 = "In the Delaware Court litigation, trial commenced in late February 2019 and concluded in March 2019"
deal(C, "10-Q Q1 2019", CASE + f"Cigna claims a $1,850M termination fee; '{w1}' (Q1 2019 10-Q)", w1, "including the $1,850 termination fee")
w1 = "closing arguments were held in November 2019"
deal(C, ("10-K", 2019), CASE + f"Cigna claims a $1,850M termination fee; the trial is over and '{w1}' (FY2019 10-K)", w1, "including the $1,850 termination fee")
w1 = "the Delaware Court issued an opinion finding that neither party was owed damages and that we did not owe Cigna the $1,850 termination fee"
deal(C, "10-Q Q3 2020", CASE + f"'{w1}' (in $ millions; Q3 2020 10-Q)", w1)
w1 = "Cigna filed a notice of appeal in November 2020 challenging the trial court’s opinion that Anthem did not owe Cigna a termination fee"
deal(C, ("10-K", 2020), CASE + f"the Delaware Court found that neither side owed damages; '{w1}' (FY2020 10-K)", w1)
deal(C, "10-Q Q2 2021", None, "In May 2021, the Delaware Supreme Court affirmed the Delaware Court of Chancery’s ruling that neither we nor Cigna Corporation (“Cigna”) could collect damages",
     "This matter is now concluded.")
w1 = "On June 6, 2019, we announced our entrance into an agreement to acquire Beacon Health Options, Inc."
deal("Beacon Health Options", "10-Q Q2 2019", f"a pending purchase: '{w1}' (Q2 2019 10-Q)", w1)
deal("Beacon Health Options", "10-Q Q1 2020", None, "On February 28, 2020, we completed our acquisition of Beacon Health Options, Inc.")
w1 = "The BCBSA and Blue plans have approved a settlement agreement and release, or the Subscriber Settlement Agreement, with the subscriber plaintiffs."
deal("Blue Cross Blue Shield antitrust suit", "10-Q Q3 2020", f"a pending settlement of the Blue Cross Blue Shield antitrust suit: '{w1[:-1]}', subject to the court's approval (Q3 2020 10-Q)",
     w1, "All terms of the Subscriber Settlement Agreement are subject to approval by the Court before they become effective.")
w1 = "We recognized our estimated payment obligation of $548, net of third-party insurance coverage received as of December 31, 2020."
deal("Blue Cross Blue Shield antitrust suit", ("10-K", 2020), f"a pending settlement of the Blue Cross Blue Shield antitrust suit: '{w1[:-1]}' (in $ millions; FY2020 10-K)", w1)
w1 = "On February 2, 2021, we announced our entrance into an agreement with InnovaCare Health, L.P. to acquire its Puerto Rico-based subsidiaries, including MMM Holdings, LLC (“MMM”)"
deal("MMM", ("10-K", 2020), f"a pending purchase: '{w1}' (FY2020 10-K)", w1)
deal("MMM", "10-Q Q2 2021", None, "On June 29, 2021, we completed our acquisition of MMM Holdings, LLC (“MMM”)")
w1 = "On March 24, 2021, we announced our entrance into an agreement with WindRose Health Investors to acquire myNEXUS, Inc. (“myNEXUS”)."
deal("myNEXUS", "10-Q Q1 2021", f"a pending purchase: '{w1[:-1]}' (Q1 2021 10-Q)", w1)
deal("myNEXUS", "10-Q Q2 2021", None, "On April 28, 2021, we completed our acquisition of myNEXUS, Inc. (“myNEXUS”) from WindRose Health Investors")
B["deals"].sort(key=lambda x: x["published"])

# ── the history vintages: the ten fiscal years to the 10-K's year, each year from the latest 10-K that reports it ──
SIZE = {y: "We are one of the largest health benefits companies in the United States in terms of medical membership, serving "
           f"{n} million medical members through our affiliated health plans as of December 31, {y}."
        for y, n in ((2017, "40.2"), (2018, "approximately 40"), (2019, "approximately 41"), (2020, "approximately 43"))}
COST = {y: f"Our profitability depends in large part on accurately predicting {h} costs and on our ability to manage future healthcare costs "
           "through medical management, product design, negotiation of favorable provider contracts and underwriting criteria."
        for y, h in ((2018, "healthcare"), (2019, "and pricing healthcare"), (2020, "and pricing healthcare"))}
COST[2017] = ("Our profitability depends in large part on accurately predicting health care costs and on our ability to manage future health care costs through "
              "medical management, product design, negotiation of favorable provider contracts and underwriting criteria.")
TAIL = "could have an adverse effect on our business, cash flows, financial condition and results of operations."
ENROL = {2017: f"A significant reduction in the enrollment in our health benefits programs {TAIL}",
         2018: f"A significant reduction in the enrollment in our health benefits programs, particularly in states where we have large regional concentrations, {TAIL}",
         2019: f"A significant reduction in the enrollment in our health benefits or PBM products or services, particularly in states where we have large regional concentrations, {TAIL}",
         2020: f"A significant reduction in the enrollment in our health benefits programs or PBM products or services, particularly in states where we have large regional concentrations, {TAIL}"}
DIVN = {2017: (3.00, "On January 30, 2018, our Board of Directors declared a quarterly cash dividend to shareholders of $0.75 per share"),
        2018: (3.20, "On January 29, 2019, our Audit Committee declared a quarterly cash dividend to shareholders of $0.80 per share"),
        2019: (3.80, "On January 28, 2020, our Audit Committee declared a quarterly cash dividend to shareholders of $0.95 per share"),
        2020: (4.52, "On January 26, 2021, our Audit Committee declared a quarterly cash dividend to shareholders of $1.13 per share")}
SEGS = {y: ["Commercial & Specialty Business", "Government Business", "Other"] for y in (2017, 2018, 2019)}
SEGS[2020] = ["Commercial & Specialty Business", "Government Business", "IngenioRx", "Other"]
CLOUDT = {2018: f"names cloud only in two accounting standards ('{CLOUD1}' and '{CLOUD2}')",
          2020: f"names cloud only in an accounting standard ('{CLOUD2}') and in a vendor's services to the company ('{VENDOR}')"}
NOTE09 = re.search(r"2009 is GAAP, with the gain.*", BASE["history_vintages"][-1]["normalization"]).group(0)
NOTE17 = ("2017 is GAAP, with a one-time tax-law benefit of $1,108.3M in its $3,842.8M of net income, under the income without it, so the year stays; the "
          "company's adjusted $12.04 also leaves out investment results and amortization")
E["Q4 2017"].quote("Adjusted net income was $12.04 per share")
for y, d in K.items():
    key, s, old, L = ("10-K", y), ST[y], B["history_vintages"][-1], f"FY{y % 100:02d}"
    ys = [str(yy) for yy in range(y - 9, y + 1)]
    new = lambda table, prior, fn: {yy: (fn(int(yy)) if int(yy) in table else old[prior][yy]) for yy in ys}
    n5, n3 = set(SEL[y]), {y, y - 1, y - 2}
    i = d.at("Financial data by reportable segment for the years ended December 31")
    cols = SEGS[y] + (["Eliminations"] if y >= 2019 else []) + ["Total"]
    assert d.lines[i + 1].strip() == " | ".join(cols), y
    G0.record(d.file, d.lines[i + 1].strip())
    i1, i0 = d.at(f"Year ended December 31, {y}", i), d.at(f"Year ended December 31, {y - 1}", i)
    rx = r"Operating revenue(?: - unaffiliated)? \|"
    g1, g0 = d.row(rx, i1, i1 + 2, len(cols)), d.row(rx, i0, i0 + 2, len(cols))
    assert g1[-1] == s["rev"][0] and g0[-1] == s["rev"][1] and abs(sum(g1[:-1]) - g1[-1]) < 0.11 and abs(sum(g0[:-1]) - g0[-1]) < 0.11, y
    assert abs(d.row(r"Operating gain( \(loss\))? \|", i1, i1 + 5, len(cols))[-1] - s["og"][0]) < 0.11, (y, "the 10-K's consolidated operating gain")
    ann, dq = DIVN[y]
    d.quote(dq)
    assert round(float(re.search(r"\$(\d\.\d+) per share", dq).group(1)) * 4, 4) == ann
    sym = d.find(r"under the symbol “ANTM").group(0)
    why = [d.quote(x) for x in (SIZE[y], COST[y], ENROL[y])]
    growth = lambda v0, v1: pct(v0, v1) if v0 > 0 else 0.0        # 'Other' is negative in FY2017-FY2018 as the FY2018 10-K recasts it: no rate
    v = dict(
        published=pub(key), sources=sorted({*new(n5, "eps_sources", lambda _: sid[key]).values(), *new(n3, "shares_sources", lambda _: sid[key]).values()},
                                           key=lambda x: int(x[2:])),
        fy_label=L, kind="DURABLE", why=" ".join(f"'{x}'" for x in why), eps_normalized=new(n5, "eps_normalized", lambda yy: SEL[y][yy][1]),
        eps_sources=new(n5, "eps_sources", lambda _: sid[key]), eps_published=new(n5, "eps_published", lambda _: pub(key)),
        eps_excluded=dict(old["eps_excluded"]), revenue_usd_b=new(n5, "revenue_usd_b", lambda yy: round(SEL[y][yy][0] / 1000, 4)),
        revenue_sources=new(n5, "revenue_sources", lambda _: sid[key]), diluted_shares_m=new(n3, "diluted_shares_m", lambda yy: SH[(y, yy)]),
        shares_sources=new(n3, "shares_sources", lambda _: sid[key]), shares_published=new(n3, "shares_published", lambda _: pub(key)),
        normalization="GAAP diluted net income per share from continuing operations, each year from the latest 10-K that reports it (1-800 CONTACTS is a "
                      "discontinued operation from the FY2013 10-K; with it, net income per share is 2012 $8.18, 2013 $8.20, 2014 $8.99); "
                      + (f"{NOTE09}; " if y <= 2018 else "") + NOTE17,
        margin_signal_name="Operating gain margin change", dividend_annual=ann, dividend_note=f"${ann:.2f} a year: '{dq}' ({L} 10-K)",
        business_line="health benefits: " + ", ".join(SEGS[y]), groups=[[nm, round(v1 / 1000, 4), growth(v0, v1)] for nm, v1, v0 in zip(SEGS[y], g1, g0)],
        groups_basis=f"{L} operating revenue ({L} growth)", company="Anthem, Inc.", exchange="NYSE",
        listed_symbol="ANTM", listing_quote=sym, pe_window_start="2001-10-30", fiscal_year="the calendar year",
        prev_fy_op_margin=round(s["og"][0] / s["rev"][0] * 100, 2),
        prev_fy_op_margin_note=f"operating gain {m_(s['og'][0])} / operating revenue {m_(s['rev'][0])} (FY{y} 10-K)",
        prev_fy_pretax_margin=round(s["pti"][0] / s["rev"][0] * 100, 2),
        prev_fy_pretax_margin_note=f"income before income taxes {m_(s['pti'][0])} / operating revenue {m_(s['rev'][0])} (FY{y} 10-K)",
        prev_fy_ber=round(s["ben"][0] / s["prem"][0] * 100, 2), prev_fy_sgar=round(s["sga"][0] / s["rev"][0] * 100, 2),
        prev_fy_sales_growth=pct(s["rev"][1], s["rev"][0]), prev_fy_premium_growth=pct(s["prem"][1], s["prem"][0]),
        tax_rate=round(s["tax"][0] / s["pti"][0], 4), tax_note=f"tax {m_(s['tax'][0])} on pre-tax {m_(s['pti'][0])} (FY{y} 10-K)",
        cash_inv_b=round(d.row(r"Cash and investments ?\d? ?\|", n=5)[0] / 1000, 4),
        cfo_b=round(d.row(r"Net cash provided by operating activities \|", n=3)[0] / 1000, 4),
        debt_to_cap=float(d.find(r"Our consolidated debt-to-capital ratio was ([\d.]+)% and [\d.]+% as of December 31, " + str(y)).group(1)),
        cloud_words=CLOUD1 if y == 2017 else CLOUD2)
    if y in CLOUDT:
        v["cloud_text"] = CLOUDT[y]
    B["history_vintages"].append(v)

# ── theme readings: each theme live in the range, against its registered scope and the company's own 10-Ks ──
NOT = "no FY2017-FY2020 10-K of the company names {} (asserted by the generator)"
last = [sid[("10-K", y)] for y in TENK]
for t, live, basis in (
        ("CLOUD", "2012-10-30", "read again for 2018-2021: its registered scope is on-premise hardware, storage, legacy databases and data-center outsourcing; the 10-Ks name "
                                f"cloud only in accounting standards ('{CLOUD1}', '{CLOUD2}') and, from FY2020, in a vendor's services to the company ('{VENDOR}')"),
        ("ECOMMERCE", "2015-01-01", "read again for 2018-2021: its registered scope is physical retail, malls, grocery and distribution; " + NOT.format("e-commerce or Amazon")),
        ("STREAMING", "2015-08-04", "read again for 2018-2021: its registered scope is linear TV networks and pay-TV bundles; " + NOT.format("streaming")),
        ("ENERGY_TRANSITION", "2015-12-12", "read again for 2018-2021: its registered scope is oil, gas and coal reserves and refining; the FY2019 and FY2020 10-Ks name climate "
                                            f"change only as a cause of natural disasters ('{CLIMATE}'), not a substitute for the product"),
        ("EV", "2020-01-01", "its registered scope is combustion powertrains, auto parts and fuel retail; " + NOT.format("electric vehicles")),
        ("CRYPTO", "2020-10-21", "its registered scope is payments networks, banks, exchanges and remittance; " + NOT.format("cryptocurrency, digital currency or blockchain"))):
    B["theme_readings"].append(dict(theme=t, live_from=live, applies=False, basis=basis, sources=last))
B["_doc_2018_2021"] = ("2018-2021 appended by retro/generators/elv/gen_elv_2018.py (sources EL91 on); every earlier fact is unchanged. Every EPS guide is a bound; the Q1 2020 "
                       "guide's 'withdrawn' voids the FY2020 revenue guide; 'fee_m' is operating revenue other than premiums (product revenue in it from 2019) and 'drugs_m' "
                       "the cost of products sold; 'deals' also carries the states of the Cigna and Blue Cross Blue Shield litigation (text only); 'cloud_text' says where a "
                       "10-K names cloud when 'cloud_words' alone does not.")

for k in BASE:                          # every earlier fact unchanged
    if k == "sources":
        assert all(B[k][x] == BASE[k][x] for x in BASE[k])
    elif k in (*LISTS, "theme_readings"):
        assert B[k][:len(BASE[k])] == BASE[k], k
    else:
        assert B[k] == BASE[k], k
for k in LISTS:
    assert all(START <= x["published"] <= CUT for x in B[k][len(BASE[k]):]), k
    assert [x["published"] for x in B[k]] == sorted(x["published"] for x in B[k]), k
txt = json.dumps(B, ensure_ascii=False, indent=1) + "\n"
if CHECK:
    print("identical" if txt == text0 else "DIFFERS")
    sys.exit(0 if txt == text0 else 1)
with open(OUT, "w", encoding="utf-8") as fh:
    fh.write(txt)
with open(os.path.join(D, "checklist_elv_2018.json"), "w", encoding="utf-8") as fh:
    json.dump(G0.CHECK, fh, ensure_ascii=False, indent=1)
print({k: len(B[k]) - len(BASE[k]) for k in LISTS}, len(B["sources"]), "sources;", sum(map(len, G0.CHECK.values())), "strings")
