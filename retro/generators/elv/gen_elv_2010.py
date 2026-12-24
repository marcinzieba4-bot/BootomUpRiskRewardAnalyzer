#!/usr/bin/env python3
"""
Extend retro/facts/ELV.json (WellPoint, Inc., NYSE: WLP on every date; CIK 1156039) with 2010-2013: the facts public from 2010-01-01 to
2013-12-31, from the company's own filings.

    python3 -I retro/generators/elv/gen_elv.py <dir>                  # the 2008-2009 sheet, the base (byte for byte)
    python3 -I retro/generators/elv/gen_elv_2010.py <dir> [--check]
    python3 -I retro/tools/verbatim.py <dir>/checklist_elv_2010.json

<dir> is gen_elv.py's download directory (edgar.py's default generic client name; never the owner's email), which also needs
    python3 retro/tools/edgar.py fetch 1156039 <dir> --from 2010-01-01 --to 2013-12-31 --forms 8-K 8-K/A 10-Q 10-K 10-K/A

Every earlier source, vintage, print, guide, split and rule-T value is asserted unchanged; this script only appends. As in gen_elv.py each
figure is read from its own labelled row, every identity a statement carries is asserted, every rate is computed, and every quotation is
asserted word for word in its own filing. Only filings accepted on or before 2013-12-31 are read. --check compares the output with the
committed sheet (first cut back to the base). Later ranges append to this sheet, so keep it byte-stable.

Rules (retro/README.md, "ELV 2010-2013"; decided before any 2010-2013 model was built or scored):
  - "at least $X" and "to exceed $X" are one-sided bounds, no EPS field ('eps_bound', the UNH and CAT rule): the last full year's EPS stands
    until the year's first range;
  - FY2009 is GAAP $9.88: the after-tax gain on the NextRx sale ($2,361.2M) is less than the year's income without it ($2,384.7M), so the
    year is not excluded, and no filing publishes an EPS excluding only the gain ($6.09 also removes net investment losses);
  - 'drugs_m' holds cost of drugs (to 2009) or cost of products (from Q2 2012): the company's operating gain subtracts either;
  - dividends are annual rates, each from the first filing that states it (the UNH encoding);
  - CLOUD (live from 2012-10-30) does not apply: no FY2006-FY2012 10-K contains the word 'cloud' or 'offshore'.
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
CUT, NBASE = "2013-12-31", 24
LISTS = ("history_vintages", "prints", "guides", "dividends")
Doc, pct = G0.Doc, lambda x, y, n=1: round((y / x - 1) * 100 + 0.0, n)
MON = G0.MON

text0 = open(OUT, encoding="utf-8").read()
B = json.loads(text0)
B["sources"] = {k: v for k, v in B["sources"].items() if int(k[2:]) <= NBASE}
for k in LISTS:
    B[k] = [x for x in B[k] if x["published"] < "2010-01-01"]
for k in ("_doc_2010_2013", "theme_readings"):
    B.pop(k, None)
assert len(B["sources"]) == NBASE and (len(B["history_vintages"]), len(B["prints"]), len(B["guides"]), len(B["dividends"])) == (3, 11, 15, 0)
BASE = copy.deepcopy(B)

ROWS = {r[3]: r for r in json.load(open(os.path.join(D, "allrows.json"), encoding="utf-8"))}


def good_friday(y):
    a, b, c = y % 19, y // 100, y % 100
    d, e = b // 4, b % 4
    g = (8 * b + 13) // 25
    h = (19 * a + b - d - g + 15) % 30
    i, k = c // 4, c % 4
    m = (32 + 2 * e + 2 * i - h - k) % 7
    n = (a + 11 * h + 22 * m) // 451
    mo, da = divmod(h + m - 7 * n + 114, 31)
    return dt.date(y, mo, da + 1) - dt.timedelta(days=2)


SRC = B["sources"]
sid = {}


def dated(acc):
    t = dt.datetime.fromisoformat(ROWS[acc][1].replace("Z", "+00:00")).astimezone(ZoneInfo("America/New_York"))
    d, hm = t.date(), t.strftime("%H:%M")
    assert d.isoformat() <= CUT, acc
    if hm < "09:30":
        return d.isoformat(), f"accepted {d} {hm} ET, before the open"
    if hm < "16:00":
        return d.isoformat(), f"accepted {d} {hm} ET, during the session"
    n = d + dt.timedelta(days=1)
    while n.weekday() > 4 or n == good_friday(n.year):
        n += dt.timedelta(days=1)
    return n.isoformat(), f"accepted {d} {hm} ET, after the close: counts from {n}"


def source(key, acc, title, supports):
    pub, filed = dated(acc)
    n = f"EL{len(SRC) + 1}"
    SRC[n] = dict(published=pub, filed=filed, title=title, url=G0.URL.format(nodash=acc.replace("-", ""), acc=acc), supports=supports)
    sid[key] = n


pub = lambda key: SRC[sid[key]]["published"]

# ── the 10-Ks of FY2009-FY2012 ──
TENK = {2009: "0001193125-10-034180", 2010: "0001193125-11-039172", 2011: "0001193125-12-072739", 2012: "0001193125-13-071165"}
K = {y: Doc(D, acc, "10-K__") for y, acc in TENK.items()}
for y, acc in TENK.items():
    source(("10-K", y), acc, f"WellPoint, Inc. FY{y} 10-K", "statements of income, selected financial data, segments, Items 1, 1A and 5; history vintage")
ST, SEL, SH = {}, {}, {}
for y, d in K.items():
    i = [i for i, ln in enumerate(d.lines) if ln.strip().lower() == "consolidated statements of income"
         and any(x.strip().startswith("Premiums |") for x in d.lines[i:i + 12])][-1]
    j = i + 46
    assert re.search(rf"\b{y} \| {y - 1} \| {y - 2}\b", "\n".join(d.lines[i:i + 5])), y
    R = lambda rx: d.row(rx, i, j, 3)
    has = lambda s: any(ln.strip().startswith(s) for ln in d.lines[i:j])
    s = dict(prem=R(r"Premiums \|"), adm=R(r"Administrative fees \|"), oth=R(r"Other revenue \|"), rev=R(r"Total operating revenue \|"),
             ben=R(r"Benefit expense \|"), sga=R(r"Total selling, general and administrative expense \|"), pti=R(r"Income before income tax expense \|"),
             tax=R(r"Income tax expense \|"), ni=R(r"Net income \|"), eps=R(r"Diluted \|"))
    assert not (has("Cost of drugs |") and has("Cost of products |")), y
    s["drugs"] = R(r"Cost of (drugs|products) \|")
    s["fee"] = [round(p + q, 1) for p, q in zip(s["adm"], s["oth"])]
    s["og"] = [round(r - b - g - c, 1) for r, b, g, c in zip(s["rev"], s["ben"], s["sga"], s["drugs"])]
    for k in range(3):
        assert abs(s["pti"][k] - s["tax"][k] - s["ni"][k]) < 0.11 and abs(s["prem"][k] + s["fee"][k] - s["rev"][k]) < 0.11, (y, k)
    ST[y] = s
    i = next(i for i, ln in enumerate(d.lines) if re.match(r"\s*Total operating revenue\s*[23] \|", ln))
    hdr = next(ln for ln in reversed(d.lines[:i]) if len(re.findall(r"\b20\d\d", ln)) == 5)
    yrs = [int(c) for c in re.findall(r"\b(20\d\d)", hdr)]
    assert yrs == list(range(y, y - 5, -1)), (y, yrs)
    rev = d.row(r"Total operating revenue\s*[23] \|", i, i + 1, 5)
    eps = d.row(r"Diluted net income per share \|", i, i + 20, 5)
    SEL[y] = {yy: (r, e) for yy, r, e in zip(yrs, rev, eps)}
    assert rev[:3] == s["rev"] and eps[:3] == s["eps"], y
    v = d.row(r"Denominator for diluted earnings per share \|", n=3)
    SH.update({(y, y - k): v[k] for k in range(3)})
    low = d.flat.lower()
    assert not any(w in low for w in ("cyclical", "cloud", "offshore", "off-shore")), y
for y in (2006, 2007, 2008):            # the base's 10-Ks, for the theme reading
    acc = next(v["url"] for v in SRC.values() if v["title"] == f"WellPoint, Inc. FY{y} 10-K").rsplit("/", 1)[1][:-4]
    low = Doc(D, acc, "10-K").flat.lower()
    assert "cloud" not in low and "offshore" not in low and "off-shore" not in low, y
E_OF = {}                               # diluted EPS is never restated
for y in SEL:
    for yy, (_, e) in SEL[y].items():
        assert E_OF.setdefault(yy, e) == e, (y, yy)
b08 = BASE["history_vintages"][-1]
assert all(b08["eps_normalized"][str(yy)] == E_OF[yy] for yy in range(2005, 2009))

# FY2009 and the gain on the NextRx sale: the r2 test for one-off benefits
d = K[2009]
d.quote("For the year ended December 31, 2009—net income of $4.7 billion or EPS of $9.88")
gain_q = d.find(r"Gain on sale of our prescription benefits management, or PBM business, of \$2\.4 billion or EPS of \$4\.91").group(0)
gain = d.row(r"Net gain on sale \|")[0]
assert gain == 2361.2 and gain < ST[2009]["ni"][0] - gain and 9.88 < 2 * (9.88 - 4.91)
NOTE09 = ("2009 is GAAP, with the gain on the NextRx sale ($2,361.2M after tax, $4.91 a share) in it: the gain is less than the year's income without it "
          "($2,384.7M), so the year stays, and no figure excluding only the gain is published (the adjusted $6.09 also removes net investment losses)")

# ── the releases, Q4 2009 to Q3 2013, and the 10-Qs that follow ──
REL = [("Q4 2009", "0001193125-10-013601", None), ("Q1 2010", "0001193125-10-095635", "0001193125-10-096170"),
       ("Q2 2010", "0001193125-10-167988", "0001193125-10-169193"), ("Q3 2010", "0001193125-10-245205", "0001193125-10-245878"),
       ("Q4 2010", "0001193125-11-014296", None), ("Q1 2011", "0001193125-11-110532", "0001193125-11-111114"),
       ("Q2 2011", "0001193125-11-197921", "0001193125-11-198437"), ("Q3 2011", "0001193125-11-281058", "0001193125-11-281687"),
       ("Q4 2011", "0001193125-12-022481", None), ("Q1 2012", "0001193125-12-180186", "0001193125-12-182273"),
       ("Q2 2012", "0001193125-12-313232", "0001193125-12-313785"), ("Q3 2012", "0001193125-12-455739", "0001193125-12-456839"),
       ("Q4 2012", "0001193125-13-019909", None), ("Q1 2013", "0001193125-13-168647", "0001193125-13-170158"),
       ("Q2 2013", "0001193125-13-299573", "0001193125-13-300316"), ("Q3 2013", "0001193125-13-407304", "0001156039-13-000003")]
E = {q: Doc(D, acc, "EX-99.1") for q, acc, _ in REL}
for q, acc, _ in REL:
    source(q, acc, f"WellPoint, Inc. {q} earnings release (8-K Item 2.02, exhibit 99.1)", "the quarter's statement of income, the outlook")
    assert "before the open" in SRC[sid[q]]["filed"], q
NEXT = {1: "Q2 {y} print (the quarter ends in Jun)", 2: "Q3 {y} print (the quarter ends in Sep)", 3: "Q4 {y} print (the quarter ends in Dec)",
        4: "Q1 {n} print (the quarter ends in Mar)"}
END = {1: "03-31", 2: "06-30", 3: "09-30", 4: "12-31"}
LAB = {"prem": r"Premiums \|", "adm": r"Administrative fees \|", "oth": r"Other revenue \|", "rev": r"Total operating revenue \|",
       "inv": r"Net investment income \|", "ben": r"Benefit expense \|", "sga": r"Total selling, general and administrative expense \|",
       "pti": r"Income before income tax(es| expense) \|", "tax": r"Income tax expense \|", "ni": r"Net income \|",
       "eps": r"Net income per diluted share \|", "sh": r"Diluted shares \|"}


def statement(q, period):
    d, y = E[q], int(q[3:])
    heads = [i for i, ln in enumerate(d.lines) if ln.strip() == "Consolidated Statements of Income"]
    i = next(i for i in heads if re.search(period, " ".join(d.lines[i:i + 6])))
    assert re.search(rf"{y} \| {y - 1}\b", "\n".join(d.lines[i:i + 6])), (q, "columns")
    s = {k: d.row(rx, i, i + 46)[:2] for k, rx in LAB.items()}
    cost = [ln for ln in d.lines[i:i + 46] if re.match(r"Cost of (drugs|products) \|", ln.strip())]
    assert len(cost) <= 1, q
    s["drugs"] = d.row(r"Cost of (drugs|products) \|", i, i + 46)[:2] if cost else [0.0, 0.0]
    s["cost_line"] = cost[0].split("|")[0].strip().lower() if cost else None
    assert all(None not in v for k, v in s.items() if k != "cost_line"), (q, s)
    seen = 0
    for ln in d.lines[i:i + 46]:
        for rx, n_, m_ in ((r"Benefit expense as a percentage of premiums", "ben", "prem"),
                           (r"(Total s|S)elling, general and administrative expense as a perc", "sga", "rev")):
            if re.match(rx, ln.strip()):
                shown = [float(x) for x in re.findall(r"([\d.]+)%", ln)[:2]]
                for k in range(2):
                    assert abs(s[n_][k] / s[m_][k] * 100 - shown[k]) < 0.0502, (q, ln)
                G0.record(d.file, ln.strip())
                seen += 1
    assert seen == 2, (q, "published ratios", seen)
    for k in range(2):
        assert abs(s["prem"][k] + s["adm"][k] + s["oth"][k] - s["rev"][k]) < 0.11 and abs(s["pti"][k] - s["tax"][k] - s["ni"][k]) < 0.11, (q, k)
    s["fee"] = [round(p + r, 1) for p, r in zip(s["adm"], s["oth"])]
    s["og"] = [round(r - b - g - c, 1) for r, b, g, c in zip(s["rev"], s["ben"], s["sga"], s["drugs"])]
    return s


STQ, prev_rev = {}, BASE["prints"][-1]["raw"]["rev_m"]
m_ = lambda v: f"${v:,.1f}M"
for q, acc, tenq in REL:
    n, y = int(q[1]), int(q[3:])
    d, s = E[q], statement(q, "Three Months")
    STQ[q] = s
    if tenq:                            # the 10-Q's statement of income equals the release's, both quarters, on every line used
        t = Doc(D, tenq, "10-Q__")
        i = t.at("Total operating revenue |") - 6
        for k, rx in LAB.items():
            if k not in ("sh", "eps"):
                assert t.row(rx, i, i + 40)[:2] == s[k], (q, k, "10-Q against the release")
        assert t.row(r"Diluted \|", i, i + 45)[:2] == s["eps"], (q, "10-Q diluted EPS")
    raw = {}
    for k, nm in (("prem", "prem"), ("fee", "fee"), ("rev", "rev"), ("ben", "ben"), ("sga", "sga"), ("drugs", "drugs"), ("og", "og"),
                  ("pti", "pretax"), ("inv", "inv")):
        raw[f"{nm}_m"], raw[f"{nm}_prior_m"] = s[k]
    raw["rev_prev_q_m"] = prev_rev
    bp = lambda a_, b_: round((s[a_][0] / s[b_][0] - s[a_][1] / s[b_][1]) * 10000 + 0.0, 1)
    ratio = lambda a_, b_: round(s[a_][0] / s[b_][0] * 100 + 0.0, 2)
    mem = d.find(r"Medical enrollment (?:totaled|exceeded|was) (?:nearly |approximately )?([\d.]+) million members at [A-Z][a-z]+ \d+, 20\d\d")
    call = d.find(r"conference call and webcast today at \d:\d\d a\.m\. Eastern (?:Standard|Daylight) Time").group(0)
    bullet = d.find(r"(?:Fourth quarter 20\d\d n|N)et income was \$\d\.\d\d per share, including [^.•|]*?\$\d\.\d\d per share(?: of net income)?"
                    r"(?: resulting primarily from a gain on the sale of the NextRx subsidiaries| from certain items)?"
                    r"(?:, partially offset by [^.•|]*?\$\d\.\d\d per share)?").group(0) if q != "Q1 2010" else \
        d.find(r"Net income was \$1\.96 per share, [^|•]*?\$0\.0\d per share(?:, partially offset by [^|•]*?\$0\.03 per share)?").group(0)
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
             eps_note=f"diluted EPS ${s['eps'][0]:.2f} vs ${s['eps'][1]:.2f} a year earlier (GAAP; '{bullet}')",
             shares_note=f"diluted shares {s['sh'][0]:.1f}M vs {s['sh'][1]:.1f}M a year earlier",
             note=f"medical members {mem.group(1)}M at the quarter's end" +
                  (f"; the statement's {s['cost_line']} ({m_(s['drugs'][0])}, {m_(s['drugs'][1])} a year earlier) is subtracted in operating gain"
                   if s["cost_line"] else ""), item_quotes=[bullet], next_print=NEXT[n].format(y=y, n=y + 1))
    if n == 4:
        t, k10 = statement(q, "Year ?(Ended|s Ended)"), ST[y]
        diff = [k for k in ("prem", "adm", "oth", "rev", "ben", "sga", "drugs", "pti", "tax", "ni", "eps") if t[k][0] != k10[k][0]]
        assert not diff and t["sh"][0] == SH[(y, y)], (q, "release against the 10-K", diff)
        x09 = "; with the $4.91 a share gain on the NextRx sale in it" if y == 2009 else ""
        if y == 2009:
            assert d.row(r"Gain on sale of business \|", d.at("Year Ended", d.at("GAAP Reconciliation")))[:2] == [-2361.2, -4.91]
        p["fy_actual"] = dict(fy=y, fy_label=f"FY{y % 100:02d}", eps_normalized=t["eps"][0], revenue_usd_b=round(t["rev"][0] / 1000, 4),
                              diluted_shares_m=t["sh"][0], normalization_note=f"FY{y % 100:02d} ${t['eps'][0]:.2f} (GAAP, {q} release{x09})",
                              op_margin=round(t["og"][0] / t["rev"][0] * 100, 2),
                              op_margin_note="operating revenue less benefit, SG&A and drug or product costs / operating revenue "
                                             f"{m_(t['rev'][0])} ({q} release)",
                              pretax_margin=round(t["pti"][0] / t["rev"][0] * 100, 2),
                              pretax_margin_note=f"income before income taxes {m_(t['pti'][0])} / operating revenue {m_(t['rev'][0])} ({q} release)",
                              ber=round(t["ben"][0] / t["prem"][0] * 100, 2), sgar=round(t["sga"][0] / t["rev"][0] * 100, 2),
                              sales_growth=pct(t["rev"][1], t["rev"][0]), premium_growth=pct(t["prem"][1], t["prem"][0]),
                              tax_rate=round(t["tax"][0] / t["pti"][0], 4), tax_note=f"tax {m_(t['tax'][0])} on pre-tax {m_(t['pti'][0])} ({q} release)")
    B["prints"].append(p)
    prev_rev = s["rev"][0]

# ── the guides ──
OTHER = [("8-K 2010-03-17", "0001193125-10-059110", "8-K on the 2010 financial outlook (Item 7.01)", "the FY2010 guide", "8-K__"),
         ("8-K 2011-01-07", "0001193125-11-003729", "8-K raising the FY2010 EPS guidance (Item 7.01)", "the FY2010 guide", "8-K__"),
         ("8-K 2011-02-23", "0001193125-11-043642", "2011 investor conference release (8-K, exhibit 99.1)", "the FY2011 guide; the first dividend declared", "EX-99.1"),
         ("8-K 2012-06-04", "0001193125-12-257892", "8-K on the 1-800 CONTACTS agreement (Item 7.01)", "the FY2012 guide", "8-K__"),
         ("8-K 2012-06-15", "0001193125-12-272481", "8-K on the Ormond litigation (Item 7.01)", "the FY2012 guide", "8-K__"),
         ("8-K 2013-01-08", "0001193125-13-006053", "8-K on the preliminary 2012 result (Item 7.01)", "words on the FY2012 result", "8-K__"),
         ("8-K 2013-08-13", "0001193125-13-331701", "8-K revising the FY2013 guidance (Items 7.01 and 8.01)", "the FY2013 guide", "8-K__")]
G = dict(E)
for key, acc, title, sup, pat in OTHER:
    source(key, acc, f"WellPoint, Inc. {title}", sup)
    G[key] = Doc(D, acc, pat)
NI = "net income per share, GAAP"
REVW = r"Operating revenue is (?:now )?expected to total approximately \$([\d.]+) billion"
REVR = r"Operating revenue is (?:now )?expected to be in the range of \$([\d.]+) to \$([\d.]+) billion"
BOUND = r"Net income is (?:now )?expected to be (at least \$(\d\.\d\d) per share)"
RANGE = r"Net income is (?:now )?expected to be in the range of \$(\d\.\d\d) to \$(\d\.\d\d) per share"


def guide(key, fy, rev_rx, bound=None, rng=None, note=None, eps_note=NI):
    d = G[key]
    g = dict(fy=fy, published=pub(key), source=sid[key], doc=f"{key} release" if key[0] == "Q" else f"8-K of {key[4:]}", quotes=[])
    if key[0] == "Q":
        d.quote(f"Full Year {fy}:")
    if bound:
        m = d.find(bound)
        g.update(eps_bound=m.group(1))
        g["quotes"].append(m.group(0))
    if rng:
        m = d.find(rng)
        g.update(eps_guide=[float(m.group(1)), float(m.group(2))], eps_guide_note=eps_note)
        g["quotes"].append(m.group(0))
    if rev_rx:
        m = d.find(rev_rx)
        r = [float(x) for x in m.groups()]
        g.update(rev_guide_usd_b=[r[0], r[-1]], rev_label="operating revenue")
        g["quotes"].append(m.group(0))
    if note:
        g["note"] = note
    B["guides"].append(g)
    return g


guide("Q4 2009", 2010, None, BOUND)
guide("8-K 2010-03-17", 2010, REVW, BOUND)
guide("Q1 2010", 2010, REVW, BOUND)
guide("Q2 2010", 2010, REVW, BOUND)
guide("Q3 2010", 2010, REVW, BOUND)
guide("8-K 2011-01-07", 2010, None, r"earnings per share guidance for the full year 2010 (to exceed \$(6\.60) per share)")
guide("Q4 2010", 2011, None, BOUND)
guide("8-K 2011-02-23", 2011, r"Operating revenue is expected to increase by nearly 3 percent to \$([\d.]+) billion", BOUND)
guide("Q1 2011", 2011, REVW, BOUND)
guide("Q2 2011", 2011, REVW, None, RANGE, eps_note=NI + ", with $0.15 of net investment gains")
guide("Q3 2011", 2011, REVW, None, RANGE, eps_note=NI + ", with $0.28 of net investment gains")
guide("Q4 2011", 2012, REVW, BOUND)
guide("Q1 2012", 2012, REVW, BOUND)
guide("8-K 2012-06-04", 2012, None, r"guidance for full year 2012 to be (at least \$(7\.80) per share)")
guide("8-K 2012-06-15", 2012, None, r"guidance for full year 2012 to be (at least \$(7\.57) per share)")
guide("Q2 2012", 2012, REVW, None, RANGE, eps_note=NI + ", the listed items with no net impact")
guide("Q3 2012", 2012, REVW, None, RANGE, eps_note=NI + ", with $0.07 of net gains on the listed items; adjusted $7.30-7.40")
G["Q3 2012"].quote("the Company continues to expect adjusted net income in the range of $7.30 to $7.40 per share")
w = G["8-K 2013-01-08"].find(r"full year 2012 GAAP net income will exceed the prior guidance range of \$7\.37 to \$7\.47 per share, primarily due to the "
                             r"favorable settlement of a tax matter").group(0)
guide("8-K 2013-01-08", 2012, None, note=f"the 8-K of 2013-01-08 says that '{w}' (words: the last numeric range stands)")["quotes"].append(w)
guide("Q4 2012", 2013, REVR, BOUND)
guide("Q1 2013", 2013, REVR, BOUND)
guide("Q2 2013", 2013, REVR, BOUND)
guide("8-K 2013-08-13", 2013, None, r"full year 2013 GAAP earnings per share guidance by \$0\.11 to (at least \$(7\.89))")
guide("Q3 2013", 2013, REVR, BOUND)
B["guides"].sort(key=lambda g: g["published"])

# ── dividends: annual rates, each from the first filing that states it ──
q1 = G["8-K 2011-02-23"].quote("WellPoint’s Board of Directors declared a quarterly dividend to shareholders in the first quarter of 2011 of $0.25 per share. "
                               "This quarterly rate represents an annualized dividend of $1.00 per share")
B["dividends"].append(dict(published=pub("8-K 2011-02-23"), annual=1.0, quarterly=0.25, source=sid["8-K 2011-02-23"], quote=q1,
                           note="$1.00 a year ('declared a quarterly dividend to shareholders in the first quarter of 2011 of $0.25 per share', the first; "
                                "8-K of 2011-02-23)"))
q2 = E["Q4 2011"].quote("On January 24, 2012, the Board of Directors increased the Company’s dividend by 15 percent and declared a quarterly dividend to "
                        "shareholders for the first quarter of 2012 of $0.2875 per share.")
B["dividends"].append(dict(published=pub("Q4 2011"), annual=1.15, quarterly=0.2875, source=sid["Q4 2011"], quote=q2,
                           note="$1.15 a year (a quarterly $0.2875, increased 'by 15 percent' on January 24, 2012; Q4 2011 release)"))

# ── the history vintages: the ten fiscal years to the 10-K's year, each year from the latest 10-K that reports it ──
SIZE = {2009: "We are the largest health benefits company in terms of medical membership in the United States, serving 33.7 million medical members as of December 31, 2009.",
        2010: "We are the largest health benefits company in terms of medical membership in the United States, serving 33.3 million medical members through our "
              "affiliated health plans and a total of 69.2 million individuals through all subsidiaries as of December 31, 2010.",
        2011: "We are one of the largest health benefits companies in terms of medical membership in the United States, serving 34.3 million medical members "
              "through our affiliated health plans and a total of 65.3 million individuals through all subsidiaries as of December 31, 2011.",
        2012: "We are one of the largest health benefits companies in the United States, serving 36.1 million medical members through our affiliated health plans "
              "and more than 66.5 million individuals through all subsidiaries as of December 31, 2012."}
COST = ("Our profitability depends in large part on accurately predicting health care costs and on our ability to manage future health care costs through "
        "underwriting criteria, medical management, product design and negotiation of favorable provider contracts.")
ENROL = {2009: "A reduction in the enrollment in our health benefits programs could have an adverse effect on our business and profitability."}
ENROL[2010] = ENROL[2009]
ENROL[2011] = ENROL[2012] = "A significant reduction in the enrollment in our health benefits programs could have an adverse effect on our business and profitability."
ECON = {2009: "The national economy has experienced a recent downturn, with the potential for continued higher unemployment.",
        2010: "The national economy has continued to experience a downturn, with the potential for continued higher unemployment."}
ECON[2011] = ECON[2012] = "The national economy has continued to experience a downturn, with the potential for continued high unemployment."
DIVN = {2009: (0.0, "No cash dividends have been paid on our common stock."),
        2010: (0.0, "we have not previously paid any cash dividends on our common stock through December 31, 2010"),
        2011: (1.15, "On January 24, 2012, the Board of Directors increased the quarterly shareholder cash dividend to $0.2875 per share."),
        2012: (1.50, "On February 20, 2013, our Board of Directors further increased the quarterly shareholder cash dividend to $0.375 per share.")}
DTC = {2009: r"debt-to-total capital ratio \(calculated as the sum of debt divided by the sum of debt plus shareholders’ equity\) was ([\d.]+)% as of December 31, 2009",
       2010: r"consolidated debt-to-total capital ratio was ([\d.]+)% as of December 31, 2010",
       2011: r"consolidated debt-to-total capital ratio was ([\d.]+)% and 27\.3% as of December 31, 2011",
       2012: r"consolidated debt-to-capital ratio was ([\d.]+)% and 29\.7% as of December 31, 2012"}
SEGS = ["Commercial", "Consumer", "Other"]
for y, d in K.items():
    key, s, old, L = ("10-K", y), ST[y], B["history_vintages"][-1], f"FY{y % 100:02d}"
    ys = [str(yy) for yy in range(y - 9, y + 1)]
    new = lambda table, prior, fn: {yy: (fn(int(yy)) if int(yy) in table else old[prior][yy]) for yy in ys}
    n5, n3 = set(SEL[y]), {y, y - 1, y - 2}
    i = d.at("Financial data by reportable segment for the years ended December 31 is as follows")
    seg = r"Operating revenue( from external customers)? \|"
    i1, i0 = d.at(f"Year ended December 31, {y}", i), d.at(f"Year ended December 31, {y - 1}", i)
    g1, g0 = d.row(seg, i1, i1 + 4, 4), d.row(seg, i0, i0 + 4, 4)
    assert g1[3] == s["rev"][0] and g0[3] == s["rev"][1] and abs(sum(g1[:3]) - g1[3]) < 0.11, y
    assert d.row(r"Operating gain( \(loss\))? \|", i1, i1 + 5, 4)[3] == s["og"][0], (y, "the 10-K's consolidated operating gain")
    ann, dq = DIVN[y]
    d.quote(dq)
    if ann:
        assert round(float(re.search(r"\$(0\.\d+) per share", dq).group(1)) * 4, 4) == ann
    sym = d.find(r"listed on the NYSE under the symbol “WLP").group(0)
    why = [d.quote(x) for x in (SIZE[y], COST, ENROL[y], ECON[y])]
    excl = old["eps_excluded"]["1999"]
    B["history_vintages"].append(dict(
        published=pub(key), sources=sorted({*new(n5, "eps_sources", lambda _: sid[key]).values(),
                                                                    *new(n3, "shares_sources", lambda _: sid[key]).values()}, key=lambda x: int(x[2:])),
        fy_label=L, kind="DURABLE", why=" ".join(f"'{x}'" for x in why), eps_normalized=new(n5, "eps_normalized", lambda yy: SEL[y][yy][1]),
        eps_sources=new(n5, "eps_sources", lambda _: sid[key]), eps_published=new(n5, "eps_published", lambda _: pub(key)),
        eps_excluded={"1999": excl}, revenue_usd_b=new(n5, "revenue_usd_b", lambda yy: round(SEL[y][yy][0] / 1000, 4)),
        revenue_sources=new(n5, "revenue_sources", lambda _: sid[key]), diluted_shares_m=new(n3, "diluted_shares_m", lambda yy: SH[(y, yy)]),
        shares_sources=new(n3, "shares_sources", lambda _: sid[key]), shares_published=new(n3, "shares_published", lambda _: pub(key)),
        normalization="GAAP diluted net income per share, each year from the latest 10-K that reports it" +
                      ("; 2000 and 2001 on the shares of the November 2001 demutualization and initial public offering, as each 10-K prints them" if y == 2009 else
                       "; 2001 on the shares of the November 2001 demutualization and initial public offering, as each 10-K prints it" if y == 2010 else "") +
                      f"; {NOTE09}",
        margin_signal_name="Operating gain margin change", dividend_annual=ann,
        dividend_note=(f"${ann:.2f} a year: '{dq}' ({L} 10-K)" if ann else f"none: '{dq}' ({L} 10-K)"),
        business_line="health benefits: " + ", ".join(SEGS), groups=[[nm, round(v1 / 1000, 4), pct(v0, v1)] for nm, v1, v0 in zip(SEGS, g1, g0)],
        groups_basis=f"{L} operating revenue from external customers ({L} growth)", company="WellPoint, Inc.", exchange="NYSE", listed_symbol="WLP",
        listing_quote=sym, pe_window_start="2001-10-30", fiscal_year="the calendar year", prev_fy_op_margin=round(s["og"][0] / s["rev"][0] * 100, 2),
        prev_fy_op_margin_note=f"operating gain {m_(s['og'][0])} / operating revenue {m_(s['rev'][0])} (FY{y} 10-K)",
        prev_fy_pretax_margin=round(s["pti"][0] / s["rev"][0] * 100, 2),
        prev_fy_pretax_margin_note=f"income before income taxes {m_(s['pti'][0])} / operating revenue {m_(s['rev'][0])} (FY{y} 10-K)",
        prev_fy_ber=round(s["ben"][0] / s["prem"][0] * 100, 2), prev_fy_sgar=round(s["sga"][0] / s["rev"][0] * 100, 2),
        prev_fy_sales_growth=pct(s["rev"][1], s["rev"][0]), prev_fy_premium_growth=pct(s["prem"][1], s["prem"][0]),
        tax_rate=round(s["tax"][0] / s["pti"][0], 4), tax_note=f"tax {m_(s['tax'][0])} on pre-tax {m_(s['pti'][0])} (FY{y} 10-K)",
        cash_inv_b=round(d.row(r"Cash and investments ?\d? ?\|", n=5)[0] / 1000, 4),
        cfo_b=round(d.row(r"Net cash provided by operating activities \|", n=3)[0] / 1000, 4), debt_to_cap=float(d.find(DTC[y]).group(1))))

B["theme_readings"] = [dict(theme="CLOUD", live_from="2012-10-30", applies=False,
                            basis="its registered scope is on-premise hardware, storage, legacy databases and data-center outsourcing; no FY2006-FY2012 10-K of "
                                  "WellPoint contains the word 'cloud' or 'offshore' (asserted by the generator)", sources=[sid[("10-K", 2012)]])]
B["_doc_2010_2013"] = ("2010-2013 appended by retro/generators/elv/gen_elv_2010.py (sources EL25 on); every 2008-2009 fact is unchanged. 'eps_bound' is a one-sided "
                       "EPS guide, no field; 'dividends' are annual rates; 'drugs_m' is cost of drugs to 2009, nothing in 2010 and 2011, and cost of products from Q2 2012.")

for k in BASE:                          # every earlier fact unchanged
    if k == "sources":
        assert all(B[k][x] == BASE[k][x] for x in BASE[k])
    elif k in LISTS:
        assert B[k][:len(BASE[k])] == BASE[k], k
    else:
        assert B[k] == BASE[k], k
for k in LISTS:
    assert all("2010-01-01" <= x["published"] <= CUT for x in B[k][len(BASE[k]):]), k
    assert [x["published"] for x in B[k]] == sorted(x["published"] for x in B[k]), k
txt = json.dumps(B, ensure_ascii=False, indent=1) + "\n"
if CHECK:
    print("identical" if txt == text0 else "DIFFERS")
    sys.exit(0 if txt == text0 else 1)
with open(OUT, "w", encoding="utf-8") as fh:
    fh.write(txt)
with open(os.path.join(D, "checklist_elv_2010.json"), "w", encoding="utf-8") as fh:
    json.dump(G0.CHECK, fh, ensure_ascii=False, indent=1)
print({k: len(B[k]) - len(BASE[k]) for k in LISTS}, len(B["sources"]), "sources;", sum(map(len, G0.CHECK.values())), "strings")
