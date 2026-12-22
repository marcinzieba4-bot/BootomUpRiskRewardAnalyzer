#!/usr/bin/env python3
"""
Extend retro/facts/ELV.json (WellPoint, Inc., NYSE: WLP; Anthem, Inc., NYSE: ANTM, from 2014-12-02; CIK 1156039) with 2014-2017: the
facts public from 2014-01-01 to 2017-12-31, from the company's own filings.

    python3 -I retro/generators/elv/gen_elv.py <dir>                  # the 2008-2009 sheet, the base (byte for byte)
    python3 -I retro/generators/elv/gen_elv_2010.py <dir>             # 2010-2013
    python3 -I retro/generators/elv/gen_elv_2014.py <dir> [--check]
    python3 -I retro/tools/verbatim.py <dir>/checklist_elv_2014.json

<dir> is gen_elv.py's download directory (edgar.py's default generic client name; never the owner's email), which also needs
    python3 retro/tools/edgar.py fetch 1156039 <dir> --from 2014-01-01 --to 2017-12-31 --forms 8-K 8-K/A 10-Q 10-K 10-K/A
    python3 retro/tools/edgar.py fetch 1156039 <dir> --from 2014-09-20 --to 2014-09-25 --forms "DEF 14A"

Every earlier source, vintage, print, guide, dividend, split, theme reading and rule-T value is asserted unchanged; this script only
appends. As in gen_elv.py each figure is read from its own labelled row, every identity a statement carries is asserted, every rate is
computed, and every quotation is asserted word for word in its own filing. Only filings accepted by 2017-12-31 are read. --check compares
the output with the committed sheet (first cut back to the base). Later ranges append to this sheet, so keep it byte-stable.

Rules (retro/README.md, "ELV 2014-2017"; decided before any 2014-2017 model was built or scored):
  - EPS is from continuing operations from the first filing that prints it (the FY2013 10-K, after 1-800 CONTACTS became a discontinued
    operation; the LOW and UNP rule). The Q4 2013 and Q4 2014 releases print net income per share only, so that stands until the 10-K;
  - "above", "greater than" and "at least $X" are one-sided bounds, no field, for EPS ('eps_bound') and for revenue (words in the note);
  - the name and symbol change on 2014-12-03 ('company_names'), the first session after the 8-K that reports it;
  - announced deals are text ('deals'), each state from the filing that reports it; a closed one has no note and drops out.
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
START, CUT, NBASE = "2014-01-01", "2017-12-31", 51
LISTS = ("history_vintages", "prints", "guides", "dividends")
Doc, pct, MON = G0.Doc, lambda x, y, n=1: round((y / x - 1) * 100 + 0.0, n), G0.MON
m_ = lambda v: f"${v:,.1f}M" if v >= 0 else f"$({-v:,.1f})M"

text0 = open(OUT, encoding="utf-8").read()
B = json.loads(text0)
B["sources"] = {k: v for k, v in B["sources"].items() if int(k[2:]) <= NBASE}
for k in LISTS:
    B[k] = [x for x in B[k] if x["published"] < START]
B["theme_readings"] = B["theme_readings"][:1]
for k in ("_doc_2014_2017", "company_names", "deals"):
    B.pop(k, None)
assert len(B["sources"]) == NBASE and [len(B[k]) for k in LISTS] == [7, 27, 38, 2] and len(B["theme_readings"]) == 1, [len(B[k]) for k in LISTS]
BASE = copy.deepcopy(B)
ROWS = {r[3]: r for r in json.load(open(os.path.join(D, "allrows.json"), encoding="utf-8"))}
SRC, sid = B["sources"], {}
HOLIDAYS = {"2014-04-18", "2015-04-03", "2016-03-25", "2017-04-14", "2015-01-01", "2016-01-01", "2017-01-02", "2014-07-04"}


def dated(acc):
    t = dt.datetime.fromisoformat(ROWS[acc][1].replace("Z", "+00:00")).astimezone(ZoneInfo("America/New_York"))
    d, hm = t.date(), t.strftime("%H:%M")
    assert START <= d.isoformat() <= CUT, acc
    if hm < "09:30":
        return d.isoformat(), f"accepted {d} {hm} ET, before the open"
    if hm < "16:00":
        return d.isoformat(), f"accepted {d} {hm} ET, during the session"
    n = d + dt.timedelta(days=1)
    while n.weekday() > 4 or n.isoformat() in HOLIDAYS:
        n += dt.timedelta(days=1)
    return n.isoformat(), f"accepted {d} {hm} ET, after the close: counts from {n}"


def source(key, acc, title, supports):
    pub_, filed = dated(acc)
    n = f"EL{len(SRC) + 1}"
    SRC[n] = dict(published=pub_, filed=filed, title=f"{'WellPoint' if pub_ < '2014-12-03' else 'Anthem'}, Inc. {title}",
                  url=G0.URL.format(nodash=acc.replace("-", ""), acc=acc), supports=supports)
    sid[key] = n


pub = lambda key: SRC[sid[key]]["published"]

# ── the 10-Ks of FY2013-FY2016 ──
TENK = {2013: "0001156039-14-000003", 2014: "0001156039-15-000003", 2015: "0001156039-16-000018", 2016: "0001156039-17-000002"}
K = {y: Doc(D, acc, "10-K__") for y, acc in TENK.items()}
for y, acc in TENK.items():
    source(("10-K", y), acc, f"FY{y} 10-K", "statements of income, selected financial data, segments, Items 1, 1A and 5; history vintage")
PTI, NICO = r"Income (from continuing operations )?before income tax(es| expense) \|", r"Income from continuing operations \|"
DISC = r"[()A-Za-z ]*(?i:income|loss)[()A-Za-z ]*from discontinued operations, net of tax ?\d?(\(1\))? \|"
ST, SEL, SH = {}, {}, {}
for y, d in K.items():
    i = [i for i, ln in enumerate(d.lines) if ln.strip().lower() == "consolidated statements of income"
         and any(x.strip().startswith("Premiums |") for x in d.lines[i:i + 12])][-1]
    j = i + 48
    assert re.search(rf"\b{y} \| {y - 1} \| {y - 2}\b", "\n".join(d.lines[i:i + 5])), y
    R = lambda rx: d.row(rx, i, j, 3)
    assert not any(ln.strip().startswith(("Cost of drugs", "Cost of products")) for ln in d.lines[i:j]), y
    s = dict(prem=R(r"Premiums \|"), adm=R(r"Administrative fees \|"), oth=R(r"Other revenue \|"), rev=R(r"Total operating revenue \|"),
             ben=R(r"Benefit expense \|"), sga=R(r"Total selling, general and administrative expense \|"), pti=R(PTI),
             tax=R(r"Income tax expense \|"), nico=R(NICO), disc=R(DISC), ni=R(r"Net income \|"),
             eps=R(r"Diluted - continuing operations \|"), epsd=R(r"Diluted - discontinued operations \|"), epst=R(r"Diluted net income per share \|"))
    s["fee"] = [round(p + q, 1) for p, q in zip(s["adm"], s["oth"])]
    s["og"] = [round(r - b - g, 1) for r, b, g in zip(s["rev"], s["ben"], s["sga"])]
    for k in range(3):
        assert abs(s["pti"][k] - s["tax"][k] - s["nico"][k]) < 0.11 and abs(s["nico"][k] + s["disc"][k] - s["ni"][k]) < 0.11, (y, k)
        assert abs(s["prem"][k] + s["fee"][k] - s["rev"][k]) < 0.11 and abs(s["eps"][k] + s["epsd"][k] - s["epst"][k]) < 0.0101, (y, k)
    ST[y] = s
    i = next(i for i, ln in enumerate(d.lines) if re.match(r"\s*Total operating revenue\s*3 \|", ln))
    hdr = next(ln for ln in reversed(d.lines[:i]) if len(re.findall(r"\b20\d\d", ln)) == 5)
    yrs = [int(c) for c in re.findall(r"\b(20\d\d)", hdr)]
    assert yrs == list(range(y, y - 5, -1)), (y, yrs)
    rev = d.row(r"Total operating revenue\s*3 \|", i, i + 1, 5)
    eps = d.row(r"Diluted net income per share - continuing operations \|", i, i + 20, 5)
    SEL[y] = {yy: (r, e) for yy, r, e in zip(yrs, rev, eps)}
    assert rev[:3] == s["rev"] and eps[:3] == s["eps"], y
    v = d.row(r"Denominator for diluted earnings per share \|", n=3)
    SH.update({(y, y - k): v[k] for k in range(3)})
    low = d.flat.lower()
    assert not any(w in low for w in ("cyclical", "offshore", "off-shore", "e-commerce", "ecommerce", "amazon", "streaming", "climate change",
                                      "national economy")), y
    assert ("cloud" in low) == (y >= 2015), y
CLOUDW = "Customer’s Accounting for Fees Paid in a Cloud Computing Arrangement"
for y in (2015, 2016):                  # cloud: the accounting standard on cloud computing arrangements, nothing else
    K[y].quote(CLOUDW)
    assert all("cloud computing arrangement" in K[y].flat.lower()[m.start():m.start() + 27] for m in re.finditer("cloud", K[y].flat.lower())), y
E_OF = {int(yy): e for yy, e in BASE["history_vintages"][-1]["eps_normalized"].items()}
for y in SEL:                           # only 2012 moves with the basis ($8.18 to $8.17); nothing else is restated
    for yy, (_, e) in SEL[y].items():
        assert E_OF.setdefault(yy, e) == e or (yy, E_OF[yy], e) == (2012, 8.18, 8.17), (y, yy)
TOT = {yy: ST[yy]["epst"][0] for yy in ST} | {2012: ST[2013]["epst"][1]}
assert TOT == {2012: 8.18, 2013: 8.20, 2014: 8.99, 2015: 9.38, 2016: 9.21}

# ── the releases, Q4 2013 to Q3 2017, and the 10-Qs that follow ──
REL = [("Q4 2013", "0001193125-14-025245", None), ("Q1 2014", "0001193125-14-168859", "0001156039-14-000005"),
       ("Q2 2014", "0001193125-14-285569", "0001156039-14-000011"), ("Q3 2014", "0001193125-14-385958", "0001156039-14-000013"),
       ("Q4 2014", "0001193125-15-022519", None), ("Q1 2015", "0001193125-15-154234", "0001156039-15-000006"),
       ("Q2 2015", "0001193125-15-266931", "0001156039-15-000011"), ("Q3 2015", "0001193125-15-355329", "0001156039-15-000014"),
       ("Q4 2015", "0001193125-16-438986", None), ("Q1 2016", "0001193125-16-557495", "0001156039-16-000020"),
       ("Q2 2016", "0001193125-16-659014", "0001156039-16-000026"), ("Q3 2016", "0001193125-16-756099", "0001156039-16-000028"),
       ("Q4 2016", "0001193125-17-026526", None), ("Q1 2017", "0001193125-17-137799", "0001156039-17-000005"),
       ("Q2 2017", "0001193125-17-235594", "0001156039-17-000011"), ("Q3 2017", "0001193125-17-318390", "0001156039-17-000013")]
E = {q: Doc(D, acc, "EX-99.1") for q, acc, _ in REL}
for q, acc, _ in REL:
    source(q, acc, f"{q} earnings release (8-K Item 2.02, exhibit 99.1)", "the quarter's statement of income, the outlook")
    assert "before the open" in SRC[sid[q]]["filed"], q
NEXT = {1: "Q2 {y} print (the quarter ends in Jun)", 2: "Q3 {y} print (the quarter ends in Sep)", 3: "Q4 {y} print (the quarter ends in Dec)",
        4: "Q1 {n} print (the quarter ends in Mar)"}
END = {1: "03-31", 2: "06-30", 3: "09-30", 4: "12-31"}
LAB = {"prem": r"Premiums \|", "adm": r"Administrative fees \|", "oth": r"Other revenue \|", "rev": r"Total operating revenue \|",
       "inv": r"Net investment income \|", "ben": r"Benefit expense \|", "sga": r"Total selling, general and administrative expense \|",
       "pti": PTI, "tax": r"Income tax expense \|", "ni": r"Net income \|", "eps": r"Net income per diluted share \|", "sh": r"Diluted shares \|"}


def two(d, rx, i, j):
    v = d.row(rx, i, j)[:2]
    assert len(v) == 2 and None not in v, (d.acc, rx, v)
    return v


def disc(d, i, j):
    return two(d, DISC, i, j) if any(re.match(DISC, ln.strip()) for ln in d.lines[i:j]) else [0.0, 0.0]


def statement(q, period):
    d, y = E[q], int(q[3:])
    heads = [i for i, ln in enumerate(d.lines) if ln.strip() == "Consolidated Statements of Income"]
    i = next(i for i in heads if re.search(period, " ".join(d.lines[i:i + 6])))
    assert re.search(rf"{y} \| {y - 1}\b", "\n".join(d.lines[i:i + 6])), (q, "columns")
    j = next(k for k in range(i, i + 50) if d.lines[k].strip().startswith("Diluted shares |")) + 4
    s = {k: two(d, rx, i, j) for k, rx in LAB.items()}
    s["disc"] = disc(d, i, j)
    assert not any(ln.strip().startswith("Cost of ") for ln in d.lines[i:j]), q
    seen = 0
    for ln in d.lines[i:j]:
        for rx, n_, b_ in ((r"Benefit expense as a percentage of premiums", "ben", "prem"),
                           (r"Selling, general and administrative expense as a perc", "sga", "rev")):
            if re.match(rx, ln.strip()):
                shown = [float(x) for x in re.findall(r"([\d.]+)%", ln)[:2]]
                for k in range(2):
                    assert abs(s[n_][k] / s[b_][k] * 100 - shown[k]) < 0.0502, (q, ln)
                G0.record(d.file, ln.strip())
                seen += 1
    assert seen == 2, (q, "published ratios", seen)
    for k in range(2):
        assert abs(s["prem"][k] + s["adm"][k] + s["oth"][k] - s["rev"][k]) < 0.11, (q, k)
        assert abs(s["pti"][k] - s["tax"][k] + s["disc"][k] - s["ni"][k]) < 0.11, (q, k)
    s["fee"] = [round(p + r, 1) for p, r in zip(s["adm"], s["oth"])]
    s["og"] = [round(r - b - g, 1) for r, b, g in zip(s["rev"], s["ben"], s["sga"])]
    return s


STQ, prev_rev = {}, BASE["prints"][-1]["raw"]["rev_m"]
ORD = {1: "first", 2: "second", 3: "third", 4: "fourth"}
for q, acc, tenq in REL:
    n, y = int(q[1]), int(q[3:])
    d, s = E[q], statement(q, "Three Months")
    STQ[q] = s
    ago = f"Q{n} {y - 1}"
    if y >= 2015 or q == "Q4 2014":     # the year-ago column equals that quarter's own release: no print is restated after Q4 2013
        assert all(STQ[ago][k][0] == s[k][1] for k in LAB), (q, ago, "a restated year-ago quarter")
    if tenq:                            # the 10-Q's statement of income equals the release's, both quarters, on every line used
        t = Doc(D, tenq, "10-Q__")
        i = t.at("Total operating revenue |") - 6
        for k, rx in LAB.items():
            if k not in ("sh", "eps"):
                assert t.row(rx, i, i + 40)[:2] == s[k], (q, k, "10-Q against the release")
        assert t.row(r"Diluted(?: net income per share)? \| [\d$]", i, i + 45)[:2] == s["eps"], (q, "10-Q diluted EPS")
    raw = {}
    for k, nm in (("prem", "prem"), ("fee", "fee"), ("rev", "rev"), ("ben", "ben"), ("sga", "sga"), ("og", "og"), ("pti", "pretax"), ("inv", "inv")):
        raw[f"{nm}_m"], raw[f"{nm}_prior_m"] = s[k]
    raw.update(drugs_m=0.0, drugs_prior_m=0.0, rev_prev_q_m=prev_rev)
    bp = lambda a_, b_: round((s[a_][0] / s[b_][0] - s[a_][1] / s[b_][1]) * 10000 + 0.0, 1)
    ratio = lambda a_, b_: round(s[a_][0] / s[b_][0] * 100 + 0.0, 2)
    mem = d.find(r"Medical enrollment totaled approximately ([\d.]+) million members at [A-Z][a-z]+ \d+, 20\d\d")
    call = d.find(r"conference call and webcast today at \d:\d\d a\.m\. Eastern (?:Standard|Daylight) Time").group(0)
    bullet = d.find(rf"{ORD[n]} quarter {y} net income was \$[\d.,]+ million, or \$\d\.\d\d per share\. These results included net [^.|•]*?\$\d\.\d\d per share").group(0)
    assert f"${s['eps'][0]:.2f} per share" in bullet, q
    note = f"medical members {mem.group(1)}M at the quarter's end"
    if any(s["disc"]):
        note += (f"; net income carries {m_(s['disc'][0])} from discontinued operations ({m_(s['disc'][1])} a year earlier), the 1-800 CONTACTS "
                 "business, outside every signal")
    if q == "Q4 2013":
        note += "; the quarter before is as first published, with that business in it, so the sequential change crosses the reclassification"
    p = dict(quarter=q, fy=y, q=n, published=pub(q), source=sid[q], release=f"{MON[int(pub(q)[5:7]) - 1]} {int(pub(q)[8:])}",
             release_time=f"8-K {SRC[sid[q]]['filed']}; '{call}'", period_end=f"{y}-{END[n]}", raw=raw,
             sales_b=round(s["rev"][0] / 1000, 4), sales_pct=pct(s["rev"][1], s["rev"][0]), seq_pct=pct(prev_rev, s["rev"][0]),
             prem_pct=pct(s["prem"][1], s["prem"][0]), fee_pct=pct(s["fee"][1], s["fee"][0]), ber=ratio("ben", "prem"),
             ber_bp=bp("ben", "prem"), sgar=ratio("sga", "rev"), sgar_bp=bp("sga", "rev"), op_margin=ratio("og", "rev"),
             op_margin_bp=bp("og", "rev"), inv_pct=pct(s["inv"][1], s["inv"][0]), eps_q=s["eps"][0], eps_q_prior=s["eps"][1],
             diluted_shares_m=s["sh"][0], members_m=float(mem.group(1)),
             sales_note=f"operating revenue {m_(s['rev'][0])} vs {m_(s['rev'][1])} a year earlier, {m_(prev_rev)} the quarter before "
                        "(premiums, administrative fees and other revenue)",
             mix_note=f"premiums {m_(s['prem'][0])} ({pct(s['prem'][1], s['prem'][0]):+.1f}%), administrative fees {m_(s['adm'][0])} and other "
                      f"revenue {m_(s['oth'][0])} ({pct(s['fee'][1], s['fee'][0]):+.1f}% together); net investment income {m_(s['inv'][0])} "
                      f"({pct(s['inv'][1], s['inv'][0]):+.1f}%), outside operating revenue",
             eps_note=f"diluted EPS ${s['eps'][0]:.2f} vs ${s['eps'][1]:.2f} a year earlier (GAAP net income per share; '{bullet}')",
             shares_note=f"diluted shares {s['sh'][0]:.1f}M vs {s['sh'][1]:.1f}M a year earlier", note=note, item_quotes=[bullet],
             next_print=NEXT[n].format(y=y, n=y + 1))
    if n == 4:
        t, k10 = statement(q, "Year ?(Ended|s Ended)|Twelve Months"), ST[y]
        diff = [k for k in ("prem", "adm", "oth", "rev", "ben", "sga", "pti", "tax", "disc", "ni") if t[k][0] != k10[k][0]]
        assert not diff and t["sh"][0] == SH[(y, y)] and t["eps"][0] == k10["epst"][0], (q, "release against the 10-K", diff)
        co = (f"; net income per share, the only figure the release prints, with {m_(t['disc'][0])} from the discontinued 1-800 CONTACTS business in it"
              if t["disc"][0] else "")
        p["fy_actual"] = dict(fy=y, fy_label=f"FY{y % 100:02d}", eps_normalized=t["eps"][0], revenue_usd_b=round(t["rev"][0] / 1000, 4),
                              diluted_shares_m=t["sh"][0], normalization_note=f"FY{y % 100:02d} ${t['eps'][0]:.2f} (GAAP, {q} release{co})",
                              op_margin=round(t["og"][0] / t["rev"][0] * 100, 2),
                              op_margin_note=f"operating revenue less benefit and SG&A costs / operating revenue {m_(t['rev'][0])} ({q} release)",
                              pretax_margin=round(t["pti"][0] / t["rev"][0] * 100, 2),
                              pretax_margin_note=f"income before income taxes {m_(t['pti'][0])} / operating revenue {m_(t['rev'][0])} ({q} release)",
                              ber=round(t["ben"][0] / t["prem"][0] * 100, 2), sgar=round(t["sga"][0] / t["rev"][0] * 100, 2),
                              sales_growth=pct(t["rev"][1], t["rev"][0]), premium_growth=pct(t["prem"][1], t["prem"][0]),
                              tax_rate=round(t["tax"][0] / t["pti"][0], 4), tax_note=f"tax {m_(t['tax'][0])} on pre-tax {m_(t['pti'][0])} ({q} release)")
    B["prints"].append(p)
    prev_rev = s["rev"][0]

# ── the guides ──
OTHER = [("8-K 2014-01-07", "0001193125-14-004278", "8-K on the 1-800 CONTACTS impairment (Items 2.02 and 7.01)", "the FY2013 guide", "8-K__"),
         ("8-K 2014-01-13", "0001193125-14-009489", "8-K on the preliminary 2013 result (Items 2.02 and 7.01)", "the FY2013 guide", "8-K__"),
         ("8-K 2014-03-21", "0001193125-14-109022", "2014 investor conference release (8-K, exhibit 99.1)", "the FY2014 guide", "EX-99.1"),
         ("8-K 2014-08-12", "0001193125-14-306698", "8-K on the debt refinancing (Items 7.01 and 8.01)", "the FY2014 guide", "8-K__"),
         ("8-K 2015-01-13", "0001193125-15-008817", "8-K on the preliminary 2014 result (Items 2.02 and 7.01)", "the FY2014 guide", "8-K__"),
         ("8-K 2015-07-24", "0001193125-15-261907", "8-K on the Cigna merger agreement and the FY2015 outlook (Items 2.02, 7.01 and 8.01)",
          "the FY2015 guide; the agreement", "8-K__"),
         ("8-K 2016-01-12", "0001193125-16-427226", "8-K on the preliminary 2015 result (Items 2.02 and 7.01)", "the FY2015 guide", "8-K__"),
         ("8-K 2017-01-10", "0001193125-17-006246", "8-K on the preliminary 2016 result (Items 2.02 and 7.01)", "the FY2016 guide", "8-K__")]
G = dict(E)
for key, acc, title, sup, pat in OTHER:
    source(key, acc, title, sup)
    G[key] = Doc(D, acc, pat)
NI = "net income per share, GAAP"
BOUND = r"Net income is (?:now )?expected to be ((?:above|greater than) \$(\d+\.\d\d) per share)"
RANGE = r"Net income is now expected to be (?:within|in) the range of \$(\d+\.\d\d) [–-] \$(\d+\.\d\d) per share"
ADJ = r"[Ee]xcluding th(?:is|ese) items?, adjusted net income is (?:now )?expected to be (?:(?:in|within) the range of |approximately |greater than )\$\d+\.\d\d(?: [–-] \$\d+\.\d\d)?"
REVA = r"Operating revenue is (?:now )?expected to (?:be|grow to) approximately \$([\d.]+) billion"
REVR = r"Operating revenue is (?:now )?expected to (?:be )?(?:in|within) the range of \$([\d.]+) [–-] \$([\d.]+) billion"
REVB = r"Operating revenue is (?:now )?expected to be greater than \$[\d.]+ billion"


def guide(key, fy, rev=None, bound=None, rng=None, eps_note=NI, notes=(), adj=True):
    d = G[key]
    g = dict(fy=fy, published=pub(key), source=sid[key], doc=f"{key} release" if key[0] == "Q" else f"8-K of {key[4:]}", quotes=[])
    if key[0] == "Q":
        assert re.search(rf"Full Year {fy}[ *:(]", d.flat), key
    if bound:
        m = d.find(bound)
        g.update(eps_bound=m.group(1))
        g["quotes"].append(m.group(0))
    if rng:
        m = d.find(rng)
        x = [float(v) for v in m.groups()]
        g.update(eps_guide=[x[0], x[-1]], eps_guide_note=eps_note)
        g["quotes"].append(m.group(0))
    if rev:
        m = d.find(rev)
        r = [float(x) for x in m.groups()]
        g.update(rev_guide_usd_b=[r[0], r[-1]], rev_label="operating revenue")
        g["quotes"].append(m.group(0))
    notes = list(notes)
    if adj:
        m = d.find(ADJ).group(0)
        g["quotes"].append(m)
        notes.append(f"beside it, not used: '{m}'")
    if notes:
        g["note"] = "; ".join(notes)
    B["guides"].append(g)
    return g


REVN = "'{}' is a one-sided bound, so the last number stands"
guide("8-K 2014-01-07", 2013, bound=r"WellPoint now expects GAAP net income of (at least \$(7\.88) per share) for the full year 2013", adj=False)
guide("8-K 2014-01-13", 2013, rng=r"now expects full year 2013 net income to be \$(8\.20) per share", adj=False,
      eps_note=NI + ", with the 1-800 CONTACTS impairment in it; the company's preliminary result")
guide("Q4 2013", 2014, REVA, BOUND, adj=False)
guide("8-K 2014-03-21", 2014, r"Operating Revenue \(1\) \| \$70\.2 billion \| \$(73\.0) billion",
      r"expects full year 2014 net income to be (greater than \$(8\.20) per share)", adj=False)
for q in ("Q1 2014", "Q2 2014"):
    b = E[q].find(REVB).group(0)
    guide(q, 2014, None, BOUND, notes=[REVN.format(b)])["quotes"].append(b)
guide("8-K 2014-08-12", 2014, bound=r"now expects net income for the full year 2014 to be (greater than \$(8\.61) per share)", adj=False)
guide("Q3 2014", 2014, REVR, None, RANGE)
guide("8-K 2015-01-13", 2014, rng=r"currently expects full year 2014 net income to be \$(8\.99) per share", adj=False,
      eps_note=NI + "; the company's preliminary result")
guide("Q4 2014", 2015, REVR, BOUND)
guide("Q1 2015", 2015, REVA, BOUND)
guide("8-K 2015-07-24", 2015, bound=r"now expects full year 2015 net income to be (greater than \$(9\.75) per share)", adj=False)
guide("Q2 2015", 2015, REVA, BOUND)
guide("Q3 2015", 2015, REVA, None, RANGE)
guide("8-K 2016-01-12", 2015, rng=r"expects full year 2015 net income to be approximately \$(9\.38) per share", adj=False,
      eps_note=NI + "; the company's preliminary result")
guide("8-K 2016-01-12", 2016, bound=r"currently expects net income to be (greater than \$(10\.35) per share)", adj=False)
guide("Q4 2015", 2016, r"Operating Revenue \| \$78\.4 billion \| \$([\d.]+) - \$([\d.]+) billion", BOUND)
guide("Q1 2016", 2016, REVR, BOUND)
guide("Q2 2016", 2016, REVR, BOUND)
guide("Q3 2016", 2016, REVA, None, r"Net income is now expected to be approximately \$(9\.28) per share")
guide("8-K 2017-01-10", 2016, rng=r"expects full year 2016 net income to be approximately \$(9\.21) per share", adj=False,
      eps_note=NI + "; the company's preliminary result")
guide("Q4 2016", 2017, REVR, BOUND)
guide("Q1 2017", 2017, REVR, BOUND)
guide("Q2 2017", 2017, REVR, BOUND)
guide("Q3 2017", 2017, REVR, None, RANGE)
B["guides"].sort(key=lambda g: g["published"])

# ── dividends: annual rates, each from the first filing that states it (the FY2015 10-K gives $2.60) ──
for q, ann, qtr, rx in (("Q4 2013", 1.75, "0.4375", r"declared a first quarter 2014 dividend to shareholders of \$0\.4375 per share\. On an annualized basis, this equates to a dividend of \$1\.75 per share"),
                        ("Q4 2014", 2.50, "0.625", r"declared a first quarter 2015 dividend to shareholders of \$0\.625 per share\. On an annualized basis, this equates to a dividend of \$2\.50 per share"),
                        ("Q2 2017", 2.80, "0.70", r"declared a third quarter 2017 dividend to shareholders of \$0\.70 per share, an increase of \$0\.05 per share from the second quarter dividend\. On an annualized basis, this equates to a dividend of \$2\.80 per share")):
    w = E[q].find(rx).group(0)
    assert round(float(qtr) * 4, 4) == ann
    B["dividends"].append(dict(published=pub(q), annual=ann, quarterly=float(qtr), source=sid[q], quote=w,
                               note=f"${ann:.2f} a year (a quarterly ${qtr}; 'On an annualized basis, this equates to a dividend of ${ann:.2f} per share', {q} release)"))

# ── the name and the symbol ──
source("name", "0001193125-14-430982", "8-K on the change of name to Anthem, Inc. (Items 5.02 and 5.03)", "the new name, effective 2014-12-02")
source("proxy", "0001193125-14-349184", "2014 special meeting proxy statement (DEF 14A)", "the new NYSE symbol, at the change of name")
N8 = Doc(D, "0001193125-14-430982", "8-K__")
fs = [os.path.join(r, f) for r, _, ff in os.walk(os.path.join(D, "other", "0001193125-14-349184")) for f in ff if f.startswith("DEF 14A__") and f.endswith(".rows.txt")]
assert len(fs) == 1
P14 = Doc.__new__(Doc)
P14.file, P14.acc = fs[0], "0001193125-14-349184"
P14.text = open(fs[0], encoding="utf-8", errors="replace").read()
P14.lines, P14.flat = P14.text.split("\n"), G0.norm(P14.text)
B["company_names"] = [dict(published=pub("name"), name="Anthem, Inc.", symbol="ANTM", source=sid["name"], symbol_source=sid["proxy"], quotes=[
    N8.quote("The amendment to the Articles was effective on December 2, 2014"),
    N8.quote("to amend the name of the Company to Anthem, Inc."),
    P14.quote("We expect that our common stock will begin trading under a new NYSE symbol, “ANTM,” which we have already reserved, at the time we effect our name change.")])]
E["Q4 2014"].quote("Anthem, Inc. (NYSE: ANTM)")          # the first release under it, a check on the expectation

# ── deals, text only: each state from the filing that reports it; a closed one has no note ──
B["deals"] = []


def deal(name, key, note, *quotes):
    for d_, w in quotes:
        d_.quote(w)
    B["deals"].append(dict(deal=name, published=pub(key), source=sid[key], note=note, quotes=[w for _, w in quotes]))


def cigna(key, acc, title, w, note, pat="8-K__"):
    source(key, acc, title, "the state of the Cigna deal")
    deal("Cigna", key, note.format(w), (Doc(D, acc, pat), w))


deal("1-800 CONTACTS", "Q4 2013", "a pending sale: the company 'entered into agreements to divest its 1-800 CONTACTS subsidiary' (Q4 2013 release)",
     (E["Q4 2013"], "entered into agreements to divest its 1-800 CONTACTS subsidiary"))
deal("1-800 CONTACTS", ("10-K", 2013), None, (K[2013], "The divestitures were completed on January 31, 2014."))
source("simply", "0001193125-14-449428", "8-K on the Simply Healthcare agreement (Item 7.01, exhibit 99.1)", "the Simply Healthcare deal")
deal("Simply Healthcare", "simply", "a pending purchase: 'it has entered into an agreement to acquire Simply Healthcare Holdings, Inc.' (8-K of 2014-12-22)",
     (Doc(D, "0001193125-14-449428", "EX-99.1"), "it has entered into an agreement to acquire Simply Healthcare Holdings, Inc."))
deal("Simply Healthcare", ("10-K", 2014), None, (K[2014], "On February 17, 2015, we completed our acquisition of Simply Healthcare Holdings, Inc."))
OUTSIDE = "; the guide leaves out its benefits and the costs still to come"
cigna("8-K 2015-06-22", "0001193125-15-229740", "8-K on the proposal to Cigna (Items 7.01 and 8.01)",
      "its proposal to acquire all of the outstanding shares of common stock of Cigna Corporation (“Cigna”) for consideration of $184 per share in cash and shares of common stock of Anthem",
      "a proposed merger: Anthem published '{}' (8-K of 2015-06-22)")
w = G["8-K 2015-07-24"].quote("pursuant to which the Company will acquire all outstanding shares of Cigna")
deal("Cigna", "8-K 2015-07-24", f"a pending merger: Anthem and Cigna signed an Agreement and Plan of Merger dated July 23, 2015, '{w}' (8-K of 2015-07-24){OUTSIDE}",
     (G["8-K 2015-07-24"], w), (G["8-K 2015-07-24"], "they have entered into an Agreement and Plan of Merger, dated as of July 23, 2015"),
     (G["8-K 2015-07-24"], "This guidance does not include any future merger related transaction costs"))
cigna("8-K 2015-12-03", "0001193125-15-394038", "8-K on the vote on the Cigna merger (Items 5.07 and 8.01)",
      "approved the issuance of Anthem common stock to Cigna Corporation (“Cigna”) shareholders",
      "a pending merger: Anthem's shareholders '{}' for the merger agreed on July 23, 2015 (8-K of 2015-12-03)" + OUTSIDE)
cigna("8-K 2016-07-21", "0001193125-16-653206", "8-K on the antitrust suit against the Cigna merger (Item 8.01)",
      "the decision by the U.S. Department of Justice (“DOJ”) to file a civil antitrust lawsuit to block the Company’s acquisition of Cigna Corporation",
      "a pending merger: Anthem responds to '{}' and 'is fully committed to challenging the DOJ’s decision in court' (8-K of 2016-07-21)" + OUTSIDE)
Doc(D, "0001193125-16-653206", "8-K__").quote("is fully committed to challenging the DOJ’s decision in court")
cigna("8-K 2017-02-09", "0001193125-17-035280", "8-K on the District Court's ruling on the Cigna merger (Item 8.01)",
      "the decision by the U.S. District Court for the District of Columbia granting the U.S. Department of Justice’s request to block the Company’s proposed acquisition of Cigna Corporation",
      "a blocked merger: '{}'; Anthem intends to appeal (8-K of 2017-02-09)" + OUTSIDE)
cigna("8-K 2017-02-15", "0001193125-17-044351", "8-K on the suit against Cigna (Item 8.01)",
      "seeking a temporary restraining order to enjoin Cigna from terminating, and taking any action contrary to the terms of, that certain Agreement and Plan of Merger",
      "a blocked merger under appeal: Anthem sued Cigna, '{}' (8-K of 2017-02-15)" + OUTSIDE)
cigna("8-K 2017-04-28", "0001193125-17-148549", "8-K on the Court of Appeals' ruling on the Cigna merger (Item 8.01)",
      "affirming the ruling of the U.S. District Court for the District of Columbia, which blocks the Company’s proposed acquisition of Cigna Corporation",
      "a blocked merger: the Court of Appeals decided, '{}' (8-K of 2017-04-28)" + OUTSIDE)
cigna("8-K 2017-05-12", "0001193125-17-168291", "8-K terminating the Cigna merger agreement (Items 1.02 and 7.01)",
      "on May 12, 2017, the Company delivered to Cigna a notice terminating the Agreement and Plan of Merger",
      "a terminated merger: '{}' (8-K of 2017-05-12)")
source("10-Q Q3 2017", "0001156039-17-000013", "Q3 2017 10-Q", "the pending America's 1st Choice and HealthSun acquisitions")
Q3 = Doc(D, "0001156039-17-000013", "10-Q__")
h1, h2 = "On September 20, 2017, we announced that we entered into an agreement to acquire HealthSun Health Plans, Inc.", \
    "On October 24, 2017, we announced that we entered into an agreement to acquire Freedom Health, Inc., Optimum HealthCare, Inc., America’s 1st Choice of South Carolina, Inc. and related entities"
deal("HealthSun and America's 1st Choice", "10-Q Q3 2017", f"two pending purchases: '{h1}' and '{h2}' (Q3 2017 10-Q)", (Q3, h1), (Q3, h2))
B["deals"].sort(key=lambda x: x["published"])

# ── the history vintages: the ten fiscal years to the 10-K's year, each year from the latest 10-K that reports it ──
SIZE = {2013: "We are one of the largest health benefits companies in terms of medical membership in the United States, serving 35.7 million medical members through "
              "our affiliated health plans and more than 67.8 million individuals through all subsidiaries as of December 31, 2013.",
        2014: "We are one of the largest health benefits companies in terms of medical membership in the United States, serving 37.5 million medical members through "
              "our affiliated health plans as of December 31, 2014.",
        2015: "We are one of the largest health benefits companies in terms of medical membership in the United States, serving 38.6 million medical members through "
              "our affiliated health plans as of December 31, 2015.",
        2016: "We are one of the largest health benefits companies in the United States in terms of medical membership, serving 39.9 million medical members through "
              "our affiliated health plans as of December 31, 2016."}
COST = {2013: "Our profitability depends in large part on accurately predicting health care costs and on our ability to manage future health care costs through "
              "underwriting criteria, medical management, product design and negotiation of favorable provider contracts."}
COST[2014] = COST[2013]
COST[2015] = COST[2016] = ("Our profitability depends in large part on accurately predicting health care costs and on our ability to manage future health care costs "
                           "through medical management, product design, negotiation of favorable provider contracts and underwriting criteria.")
ENROL = "A significant reduction in the enrollment in our health benefits programs could have an adverse effect on our business and profitability."
DIVN = {2013: (1.75, "On January 28, 2014, our Board of Directors declared a quarterly cash dividend to shareholders of $0.4375 per share."),
        2014: (2.50, "On January 27, 2015, our Board of Directors declared a quarterly cash dividend to shareholders of $0.6250 per share."),
        2015: (2.60, "On February 18, 2016, our Board of Directors declared a quarterly cash dividend to shareholders of $0.6500 per share."),
        2016: (2.60, "On February 22, 2017, our Board of Directors declared a quarterly cash dividend to shareholders of $0.6500 per share.")}
SEGS = ["Commercial & Specialty Business", "Government Business", "Other"]
NOTE09 = next(m.group(0) for m in [re.search(r"2009 is GAAP, with the gain.*", BASE["history_vintages"][-1]["normalization"])])
for y, d in K.items():
    key, s, old, L = ("10-K", y), ST[y], B["history_vintages"][-1], f"FY{y % 100:02d}"
    ys = [str(yy) for yy in range(y - 9, y + 1)]
    new = lambda table, prior, fn: {yy: (fn(int(yy)) if int(yy) in table else old[prior][yy]) for yy in ys}
    n5, n3 = set(SEL[y]), {y, y - 1, y - 2}
    i = d.at("Financial data by reportable segment for the years ended December 31 is as follows")
    G0.record(d.file, d.lines[i + 1].strip())
    assert d.lines[i + 1].strip() == "Commercial and Specialty Business | Government Business | Other | Total", y
    i1, i0 = d.at(f"Year ended December 31, {y}", i), d.at(f"Year ended December 31, {y - 1}", i)
    g1, g0 = d.row(r"Operating revenue \|", i1, i1 + 4, 4), d.row(r"Operating revenue \|", i0, i0 + 4, 4)
    assert g1[3] == s["rev"][0] and g0[3] == s["rev"][1] and abs(sum(g1[:3]) - g1[3]) < 0.11, y
    assert d.row(r"Operating gain( \(loss\))? \|", i1, i1 + 5, 4)[3] == s["og"][0], (y, "the 10-K's consolidated operating gain")
    ann, dq = DIVN[y]
    d.quote(dq)
    assert round(float(re.search(r"\$(0\.\d+) per share", dq).group(1)) * 4, 4) == ann
    symbol = "WLP" if y == 2013 else "ANTM"
    sym = d.find(rf"under the symbol “{symbol}").group(0)
    why = [d.quote(x) for x in (SIZE[y], COST[y], ENROL)]
    tot = ", ".join(f"{yy} ${v:.2f}" for yy, v in TOT.items() if yy <= min(y, 2014))
    v = dict(
        published=pub(key), sources=sorted({*new(n5, "eps_sources", lambda _: sid[key]).values(), *new(n3, "shares_sources", lambda _: sid[key]).values()},
                                           key=lambda x: int(x[2:])),
        fy_label=L, kind="DURABLE", why=" ".join(f"'{x}'" for x in why), eps_normalized=new(n5, "eps_normalized", lambda yy: SEL[y][yy][1]),
        eps_sources=new(n5, "eps_sources", lambda _: sid[key]), eps_published=new(n5, "eps_published", lambda _: pub(key)),
        eps_excluded=dict(old["eps_excluded"]), revenue_usd_b=new(n5, "revenue_usd_b", lambda yy: round(SEL[y][yy][0] / 1000, 4)),
        revenue_sources=new(n5, "revenue_sources", lambda _: sid[key]), diluted_shares_m=new(n3, "diluted_shares_m", lambda yy: SH[(y, yy)]),
        shares_sources=new(n3, "shares_sources", lambda _: sid[key]), shares_published=new(n3, "shares_published", lambda _: pub(key)),
        normalization="GAAP diluted net income per share from continuing operations, each year from the latest 10-K that reports it (1-800 CONTACTS is a "
                      f"discontinued operation from the FY2013 10-K; with it, net income per share is {tot}); {NOTE09}",
        margin_signal_name="Operating gain margin change", dividend_annual=ann, dividend_note=f"${ann:.2f} a year: '{dq}' ({L} 10-K)",
        business_line="health benefits: " + ", ".join(SEGS), groups=[[nm, round(v1 / 1000, 4), pct(v0, v1)] for nm, v1, v0 in zip(SEGS, g1, g0)],
        groups_basis=f"{L} operating revenue ({L} growth)", company="WellPoint, Inc." if y == 2013 else "Anthem, Inc.", exchange="NYSE",
        listed_symbol=symbol, listing_quote=sym, pe_window_start="2001-10-30", fiscal_year="the calendar year",
        prev_fy_op_margin=round(s["og"][0] / s["rev"][0] * 100, 2),
        prev_fy_op_margin_note=f"operating gain {m_(s['og'][0])} / operating revenue {m_(s['rev'][0])} (FY{y} 10-K)",
        prev_fy_pretax_margin=round(s["pti"][0] / s["rev"][0] * 100, 2),
        prev_fy_pretax_margin_note=f"income before income taxes {m_(s['pti'][0])} / operating revenue {m_(s['rev'][0])} (FY{y} 10-K)",
        prev_fy_ber=round(s["ben"][0] / s["prem"][0] * 100, 2), prev_fy_sgar=round(s["sga"][0] / s["rev"][0] * 100, 2),
        prev_fy_sales_growth=pct(s["rev"][1], s["rev"][0]), prev_fy_premium_growth=pct(s["prem"][1], s["prem"][0]),
        tax_rate=round(s["tax"][0] / s["pti"][0], 4), tax_note=f"tax {m_(s['tax'][0])} on pre-tax {m_(s['pti'][0])} (FY{y} 10-K)",
        cash_inv_b=round(d.row(r"Cash and investments ?\d? ?\|", n=5)[0] / 1000, 4),
        cfo_b=round(d.row(r"Net cash provided by operating activities \|", n=3)[0] / 1000, 4),
        debt_to_cap=float(d.find(r"Our consolidated debt-to-capital ratio was ([\d.]+)% and [\d.]+% as of December 31, " + str(y)).group(1)))
    if y >= 2015:
        v["cloud_words"] = CLOUDW
    B["history_vintages"].append(v)

# ── theme readings: each theme live in the range, against its registered scope and the company's own 10-Ks ──
NOT = "no FY2013-FY2016 10-K of the company names {} (asserted by the generator)"
last = [sid[("10-K", y)] for y in TENK]
for t, live, basis in (
        ("CLOUD", "2012-10-30", "read again for 2014-2017: its registered scope is on-premise hardware, storage, legacy databases and data-center outsourcing; the FY2013 "
                                f"and FY2014 10-Ks do not name cloud, the FY2015 and FY2016 ones only in an accounting standard ('{CLOUDW}')"),
        ("ECOMMERCE", "2015-01-01", "its registered scope is physical retail, malls, grocery and distribution; " + NOT.format("e-commerce or Amazon")),
        ("STREAMING", "2015-08-04", "its registered scope is linear TV networks and pay-TV bundles; " + NOT.format("streaming")),
        ("ENERGY_TRANSITION", "2015-12-12", "its registered scope is oil, gas and coal reserves and refining; " + NOT.format("climate change"))):
    B["theme_readings"].append(dict(theme=t, live_from=live, applies=False, basis=basis, sources=last))
B["_doc_2014_2017"] = ("2014-2017 appended by retro/generators/elv/gen_elv_2014.py (sources EL52 on); every earlier fact is unchanged. EPS is from continuing "
                       "operations from the FY2013 10-K vintage; 'company_names' carries the new name and symbol, 'deals' the published states of each announced "
                       "deal (text only; no note once closed), 'cloud_words' the only place a 10-K names cloud; 'drugs_m' is 0 (no such line).")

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
with open(os.path.join(D, "checklist_elv_2014.json"), "w", encoding="utf-8") as fh:
    json.dump(G0.CHECK, fh, ensure_ascii=False, indent=1)
print({k: len(B[k]) - len(BASE[k]) for k in LISTS}, len(B["deals"]), "deal states;", len(B["sources"]), "sources;", sum(map(len, G0.CHECK.values())), "strings")
