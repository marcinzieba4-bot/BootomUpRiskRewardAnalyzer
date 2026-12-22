#!/usr/bin/env python3
"""
Generate retro/facts/ELV.json (2008-2009) from WellPoint, Inc.'s own SEC filings (CIK 1156039; Anthem, Inc. to 2004-11-30).

    python3 -I retro/generators/elv/gen_elv.py <dir> [--out FILE] [--check]

Downloads (retro/tools/edgar.py with its default generic client name; never the owner's email):

    python3 retro/tools/edgar.py index 1156039 <dir>
    python3 retro/tools/edgar.py fetch 1156039 <dir> --from 2006-10-01 --to 2010-02-28 --forms 8-K 8-K/A 10-Q 10-K 10-K/A
    python3 retro/tools/edgar.py fetch 1156039 <dir> --from 2001-01-01 --to 2006-09-30 --forms 10-K 10-K405 10-K/A

Every figure is read from its own labelled row (the FY2001 10-K405, a plain-text filing, by label and dot leader); every identity a
statement carries is asserted; every growth rate, ratio, margin and rule-T value is computed here and again by the builder; every
quotation is asserted verbatim and written to <dir>/checklist_elv.json for retro/tools/verbatim.py.

Rules (retro/README.md, "ELV"; decided before any ELV model was built or scored):
  - revenue is total operating revenue (premiums, administrative fees and other revenue), the measure the company guides;
  - EPS is GAAP diluted net income per share: the company's 'adjusted' $5.48 for 2008 also removes net realized investment losses,
    which recur in every quarter (the CB and PGR rule);
  - FY1999 is distorted (the AAPL FY2002 test: $71.8M after tax of foundation endowments and the $41.9M OIG settlement against $50.9M of
    income from continuing operations), so the history starts with FY2000; the P/E window starts at the 2001-10-30 listing;
  - per-share figures before 2002 are the 10-Ks' own, on the shares of the demutualization and initial public offering;
  - a guide is the fiscal year's net income per share and operating revenue; the 8-K of 2009-12-01 adds only the gain on the NextRx sale
    to the range the Q3 2009 release gives without it, so the range without it stands (the ACN rule for an announced item).
"""
import argparse
import datetime as dt
import glob
import json
import math
import os
import re
import sys
from zoneinfo import ZoneInfo

URL = "https://www.sec.gov/Archives/edgar/data/1156039/{nodash}/{acc}.txt"
CHECK = {}
norm = lambda x: re.sub(r"\s+", " ", x)
MON = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]


def record(f, text):
    CHECK.setdefault(f, [])
    if text not in CHECK[f]:
        CHECK[f].append(text)


def num(c):
    c = c.replace("$", "").strip()
    if c == "—":
        return 0.0
    m = re.fullmatch(r"(\()?\s*([\d,]*\.?\d+)\s*(\))?", c)
    if not m:
        return None
    v = float(m.group(2).replace(",", ""))
    return -v if m.group(1) else v


def cells(ln):
    return [num(c) for c in re.sub(r"\s*\|\s*\)", ")", ln).split("|")[1:]]


class Doc:
    def __init__(self, root, acc, pattern):
        fs = [f for sub in ("tenk", "tenq", "eightk") for f in sorted(glob.glob(os.path.join(root, sub, acc, pattern + "*.rows.txt")))]
        assert len(fs) == 1, (acc, pattern, fs)
        self.file, self.acc = fs[0], acc
        self.text = open(fs[0], encoding="utf-8", errors="replace").read()
        self.lines = self.text.split("\n")
        self.flat = norm(self.text)

    def quote(self, s):
        assert norm(s) in self.flat, (self.acc, "quotation not found", s[:140])
        record(self.file, s)
        return s

    def find(self, rx):
        m = re.search(rx, self.flat)
        assert m, (self.acc, "not found", rx)
        self.quote(m.group(0))
        return m

    def row(self, rx, start=0, stop=None, n=None):
        for ln in self.lines[start:stop]:
            if re.match(rx, ln.strip()):
                v = cells(ln)[:n] if n else cells(ln)
                assert not n or (len(v) == n and None not in v), (self.acc, rx, ln)
                record(self.file, ln.strip())
                return v
        raise AssertionError((self.acc, "row not found", rx))

    def at(self, s, start=0, nth=0):
        hits = [i for i in range(start, len(self.lines)) if s in self.lines[i]]
        assert len(hits) > nth, (self.acc, "marker not found", s)
        return hits[nth]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("dir")
    ap.add_argument("--out", default=os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "facts", "ELV.json"))
    ap.add_argument("--check", action="store_true", help="compare with --out instead of writing it")
    a = ap.parse_args()
    D = a.dir
    acc_time = {r[3]: dict(filingDate=r[0], acceptanceDateTime=r[1]) for r in json.load(open(os.path.join(D, "allrows.json")))}
    sources, sid = {}, {}

    def dated(acc):
        """(the date a fact of this filing gets, EDGAR's acceptance in words): after the 16:00 ET close the next weekday counts."""
        r = acc_time[acc]
        t = dt.datetime.fromisoformat(r["acceptanceDateTime"].replace("Z", "+00:00"))
        if t.year < 2002 or t.strftime("%H:%M:%S") in ("05:00:00", "04:00:00"):
            return r["filingDate"], f"filed {r['filingDate']} (EDGAR gives the date only)"
        e = t.astimezone(ZoneInfo("America/New_York"))
        d, hm = e.date(), e.strftime("%H:%M")
        if hm < "09:30":
            return d.isoformat(), f"accepted {d} {hm} ET, before the open"
        if hm <= "16:00":
            return d.isoformat(), f"accepted {d} {hm} ET, during the session"
        n = d + dt.timedelta(days=1)
        while n.weekday() > 4:
            n += dt.timedelta(days=1)
        return n.isoformat(), f"accepted {d} {hm} ET, after the close: counts from {n}"

    def source(key, acc, title, supports):
        pub, filed = dated(acc)
        n = f"EL{len(sources) + 1}"
        sources[n] = dict(published=pub, filed=filed, title=title, url=URL.format(nodash=acc.replace("-", ""), acc=acc), supports=supports)
        sid[key] = n
        return n

    pub = lambda key: sources[sid[key]]["published"]
    pct = lambda x, y, n=1: round((y / x - 1) * 100 + 0.0, n)

    # ── the 10-Ks ──
    TENK = {2001: "0000950131-02-001063", 2002: "0000950131-03-001203", 2003: "0001193125-04-030877", 2004: "0001193125-05-049418",
            2005: "0001193125-06-037706", 2006: "0001193125-07-039867", 2007: "0001193125-08-035367", 2008: "0001193125-09-033022"}
    K = {y: Doc(D, acc, "10-K") for y, acc in TENK.items()}
    for y, acc in TENK.items():
        nm = "Anthem, Inc." if y < 2004 else "WellPoint, Inc."
        source(("10-K", y), acc, f"{nm} FY{y} 10-K{'405' if y == 2001 else ''}",
               ("statements of income, selected financial data, segments, Items 1 and 1A; history vintage" if y >= 2006 else
                "statements of income (rule T)" + ("; the 1999 charges" if y == 2001 else
                                                  "; the diluted shares of 2001 and 2000" if y == 2002 else
                                                  "; per-share and operating revenue history of the earliest years" if y >= 2004 else "")))

    # ── annual statements of income: {fy: {line: [values of FY, FY-1, FY-2]}} ──
    ST = {}
    f = K[2001]                                                        # plain text: label, dot leader, three figures
    i0 = f.flat.index("CONSOLIDATED STATEMENTS OF INCOME Year ended December 31")
    st = f.flat[i0:i0 + 3600]
    def tl(label):
        m = re.search(label + r"[ .]*((?:\$? ?\(?[\d,]+\.\d\)? ?|-- ?){3})", st)
        assert m, label
        f.quote(m.group(0).strip())
        return [0.0 if x == "--" else num(x) for x in re.findall(r"\(?[\d,]+\.\d\)?|--", m.group(1))]
    ST[2001] = dict(prem=tl("Premiums"), adm=tl("Administrative fees"), oth=tl("Other revenue"), rev=tl("Total operating revenue"),
                    ben=tl("Benefit expense"), sga=tl("Administrative expense"), drugs=[0.0] * 3, endow=tl("Endowment of non-profit foundations"),
                    cont=tl("Income from continuing operations(?= *\\.)"))
    for y in range(2002, 2009):
        d = K[y]
        heads = [i for i, ln in enumerate(d.lines) if ln.strip().lower() == "consolidated statements of income"
                 and any(x.strip().startswith("Premiums |") for x in d.lines[i:i + 12])]
        assert heads, y
        i, j = heads[-1], heads[-1] + 45
        assert re.search(rf"{y} \| {y - 1} \| {y - 2}$", "\n".join(x.strip() for x in d.lines[i:i + 5]), re.M), y
        R = lambda rx: d.row(rx, i, j, 3)
        s = dict(prem=R(r"Premiums \|"), adm=R(r"Administrative fees \|"), oth=R(r"Other revenue \|"), rev=R(r"Total operating revenue \|"),
                 ben=R(r"Benefit expense \|"),
                 sga=R(r"Administrative expense \|" if y < 2004 else r"Total selling, general and administrative expense \|"),
                 drugs=R(r"Cost of drugs \|") if y >= 2004 else [0.0] * 3,
                 pti=R(r"Income before income tax"), tax=R(r"Income tax"+r"(es| expense) \|"), ni=R(r"Net income \|"),
                 eps=R(r"Diluted( net income)? \|"))
        ST[y] = s
        for k in range(3):
            if y >= 2004:
                assert abs(s["pti"][k] - s["tax"][k] - s["ni"][k]) < 0.11, (y, k)
            assert abs(s["ni"][k]) > 0
    for y, s in ST.items():
        s["fee"] = [round(p + q, 1) for p, q in zip(s["adm"], s["oth"])]
        s["og"] = [round(r - b - g - c, 1) for r, b, g, c in zip(s["rev"], s["ben"], s["sga"], s["drugs"])]
        for k in range(3):
            assert abs(s["prem"][k] + s["fee"][k] - s["rev"][k]) < 0.11, (y, k, "operating revenue")

    # ── selected financial data of the FY2004-FY2008 10-Ks: operating revenue and diluted EPS, five years ──
    SEL = {}
    for y in range(2004, 2009):
        d = K[y]
        i = next(i for i, ln in enumerate(d.lines) if re.match(r"\s*Total operating revenue\s*2", ln))
        hdr = next(ln for ln in reversed(d.lines[:i]) if len(re.findall(r"\b20\d\d", ln)) == 5)
        yrs = [int(c) for c in re.findall(r"\b(20\d\d)", hdr)]
        assert yrs == list(range(y, y - 5, -1)), (y, yrs)
        rev = d.row(r"Total operating revenue\s*2", i, i + 1, 5)
        eps = d.row(r"Diluted (income from continuing operations|net income per share) \|", i, i + 20, 5)
        SEL[y] = {yy: (r, e) for yy, r, e in zip(yrs, rev, eps)}
        assert [SEL[y][yy][0] for yy in yrs[:3]] == ST[y]["rev"] and [SEL[y][yy][1] for yy in yrs[:3]] == ST[y]["eps"], y

    # ── diluted shares, millions ──
    SH = {}
    for y in range(2004, 2009):
        v = K[y].row(r"Denominator for diluted earnings per share \|", n=3)
        SH.update({(y, y - k): v[k] for k in range(3)})
    v = K[2003].row(r"Denominator for diluted earnings per share \|", n=3)
    SH[(2003, 2001)] = round(v[2] / 1e6, 6)
    v = K[2002].row(r"Denominator for diluted earnings per share \|", n=2)
    SH[(2002, 2000)] = round(v[1] / 1e6, 6)          # "the weighted-average shares ... from November 2, 2001 ... for 2001 and 2000"
    K[2002].quote("the weighted-average shares outstanding and the effect of dilutive securities for the period from November 2, 2001 to "
                  "December 31, 2001 as shown above was used to calculate pro forma earnings per share for 2001 and 2000.")
    K[2004].quote("There were no shares or dilutive securities outstanding prior to November 2, 2001")

    # ── FY1999, the distorted year (the FY2001 10-K405) ──
    f = K[2001]
    f.find(r"The 1999 operating gain includes a non-recurring charge of \$41\.9 million related to the settlement agreement with the Office of "
           r"Inspector General")
    K[2002].find(r"contributions totaling \$114\.1 million \(\$71\.8 million, net of tax\) to non-profit foundations")
    assert ST[2001]["endow"][2] == 114.1 and ST[2001]["cont"][2] == 50.9
    assert 50.9 / (50.9 + 71.8) < 0.5                  # under half already with the endowments alone
    excluded_note = ("1999 is distorted (the AAPL FY2002 test): $50.9M of income from continuing operations after $71.8M (net of tax) of "
                     "contributions to non-profit foundations and the $41.9M Office of Inspector General settlement, under half the income "
                     "without them; no figure excluding only them is published, so the history starts with 2000")

    # ── rule T: the changes of 2000-2006, each from the latest 10-K published by 2008-01-04 whose statements report both years ──
    KEYS = {"prem": ("premium growth, %", 1, False), "ber": ("benefit expense ratio change, bp", 10, True),
            "fee": ("administrative fees and other revenue growth, %", 1, False), "sgar": ("SG&A expense ratio change, bp", 10, True),
            "opm": ("operating gain margin change, bp", 10, False)}
    raws = {}
    for y in range(2000, 2007):
        ky = min(y + 1 if y < 2006 else 2006, 2006)
        k = ky - y
        s = ST[ky]
        two = lambda n: [s[n][k + 1], s[n][k]]
        raws[y] = dict(source=sid[("10-K", ky)], prem_m=two("prem"), fee_m=two("fee"), rev_m=two("rev"), ben_m=two("ben"), sga_m=two("sga"),
                       drugs_m=two("drugs"), og_m=two("og"))
    def rt(k, r):
        g = lambda n: (r[n][1] / r[n][0] - 1) * 100
        q = lambda n, m: (r[n][1] / r[m][1] - r[n][0] / r[m][0]) * 10000
        return {"prem": lambda: round(g("prem_m") + 0.0, 2), "fee": lambda: round(g("fee_m") + 0.0, 2),
                "ber": lambda: round(q("ben_m", "prem_m") + 0.0, 1), "sgar": lambda: round(q("sga_m", "rev_m") + 0.0, 1),
                "opm": lambda: round(q("og_m", "rev_m") + 0.0, 1)}[k]()
    rule_t = {}
    for k, (name, unit, lower) in KEYS.items():
        vals = {str(y): rt(k, raws[y]) for y in raws}
        v = sorted(vals.values())
        n = len(v)
        med = v[n // 2] if n % 2 else (v[n // 2 - 1] + v[n // 2]) / 2
        worst, best = (v[-1], v[0]) if lower else (v[0], v[-1])
        r = lambda x: math.floor(x / unit + 0.5) * unit
        rule_t[k] = dict(measure=name + " (each pair of years from the latest 10-K published by 2008-01-04 whose statements report both)",
                         unit=unit, lower_is_better=lower, values=vals,
                         thresholds=dict(BEAR=r(worst + (worst - med)), BASE=r(worst), BULL=r(med), XBULL=r(best)),
                         raw={str(y): raws[y] for y in raws})

    # ── the releases (8-K Item 2.02, exhibit 99.1) ──
    REL = [("Q4 2006", "0001193125-07-011319"), ("Q1 2007", "0001193125-07-089408"), ("Q2 2007", "0001193125-07-161124"),
           ("Q3 2007", "0001193125-07-224219"), ("Q4 2007", "0001193125-08-010045"), ("Q1 2008", "0001193125-08-087265"),
           ("Q2 2008", "0001193125-08-155710"), ("Q3 2008", "0001193125-08-213922"), ("Q4 2008", "0001193125-09-012491"),
           ("Q1 2009", "0001193125-09-084004"), ("Q2 2009", "0001193125-09-157482"), ("Q3 2009", "0001193125-09-215424")]
    E = {q: Doc(D, acc, "EX-99.1") for q, acc in REL}
    for q, acc in REL:
        source(q, acc, f"WellPoint, Inc. {q} earnings release (8-K Item 2.02, exhibit 99.1)", "the quarter's statement of income, the outlook")
        assert "before the open" in sources[sid[q]]["filed"], q
    INCL = {  # the items the release's headline lists inside the quarter's EPS: (the note, the words quoted)
        "Q1 2007": ("", []), "Q2 2007": ("", []),
        "Q3 2007": (", including $0.01 of net realized investment gains", ["which included $0.01 per share in net realized investment gains"]),
        "Q4 2007": (", including net realized investment gains of less than $0.01",
                    ["which included net realized investment gains of less than $0.01 per share"]),
        "Q1 2008": (", including net realized investment losses of $0.06", ["which included net realized investment losses of $0.06 per share"]),
        "Q2 2008": (", including net realized investment losses of $0.03", ["which included net realized investment losses of $0.03 per share"]),
        "Q3 2008": (", including $0.71 of net realized investment losses, a $0.17 impairment charge on State Sponsored intangible assets and "
                    "$0.90 of income tax benefits",
                    ["Net realized investment losses of $562.6 million pre-tax, or $0.71 per share", "which totaled $141.4 million pre-tax, or $0.17 per share",
                     "Income tax benefits totaling $460.8 million, or $0.90 per share"]),
        "Q4 2008": (", including net realized investment losses of $0.69", ["net realized investment losses of $350.5 million after-tax, or $0.69 per share"]),
        "Q1 2009": (", including net realized investment losses of $0.46", ["net realized investment losses of $228.4 million after-tax, or $0.46 per share"]),
        "Q2 2009": (", including net investment losses of $0.07", ["including net investment losses of $0.07 per share"]),
        "Q3 2009": (", including $0.03 of net investment gains and a $0.28 impairment charge on certain intangible assets",
                    ["net investment gains of $21.5 million pre-tax, or $0.03 per share, and an impairment charge totaling $205.5 million pre-tax, or "
                     "$0.28 per share, for certain intangible assets"]),
    }
    NEXT = {1: "Q2 {y} print (the quarter ends in Jun)", 2: "Q3 {y} print (the quarter ends in Sep)", 3: "Q4 {y} print (the quarter ends in Dec)",
            4: "Q1 {n} print (the quarter ends in Mar)"}
    END = {1: "03-31", 2: "06-30", 3: "09-30", 4: "12-31"}
    LAB = {"prem": r"Premiums \|", "adm": r"Administrative fees \|", "oth": r"Other revenue \|", "rev": r"Total operating revenue \|",
           "inv": r"Net investment income \|", "ben": r"Benefit expense \|", "sga": r"Total selling, general and administrative expense \|",
           "drugs": r"Cost of drugs \|", "pti": r"Income before income tax(es| expense) \|", "ni": r"Net income \|",
           "eps": r"Net income per diluted share \|", "sh": r"Diluted shares \|"}

    def statement(q, period):
        d = E[q]
        heads = [i for i, ln in enumerate(d.lines) if ln.strip() == "Consolidated Statements of Income"]
        i = next(i for i in heads if re.search(period, " ".join(d.lines[i:i + 4])))
        y = int(q[3:])
        assert re.search(rf"{y} \| {y - 1}\b", "\n".join(d.lines[i:i + 5])), (q, "columns")
        s = {k: d.row(rx, i, i + 45)[:2] for k, rx in LAB.items()}
        assert all(None not in v for v in s.values()), (q, s)
        ratios = [ln for ln in d.lines[i:i + 45] if re.match(r"(Benefit expense as a percentage|Selling, general and administrative expense as a perc)", ln)]
        for ln, (n_, m_) in zip(ratios, (("ben", "prem"), ("sga", "rev"))):
            shown = [float(x) for x in re.findall(r"([\d.]+)%", ln)[:2]]
            for k in range(2):
                assert abs(s[n_][k] / s[m_][k] * 100 - shown[k]) < 0.0501, (q, ln)
            record(d.file, ln.strip())
        for k in range(2):
            assert abs(s["prem"][k] + s["adm"][k] + s["oth"][k] - s["rev"][k]) < 0.11, (q, k)
        s["fee"] = [round(p + r, 1) for p, r in zip(s["adm"], s["oth"])]
        s["og"] = [round(r - b - g - c, 1) for r, b, g, c in zip(s["rev"], s["ben"], s["sga"], s["drugs"])]
        return s

    d = E["Q4 2006"]                    # only its operating revenue, the sequential base of Q1 2007
    i = next(i for i, ln in enumerate(d.lines) if "Three Months EndedDecember 31" in ln and "per share" in ln)
    prev_rev = d.row(LAB["rev"], i, i + 12)[0]
    prints = []
    for q, acc in REL[1:]:
        n, y = int(q[1]), int(q[3:])
        d, s = E[q], statement(q, "Three Months")
        R2 = lambda k: round(s[k][0], 1)
        raw = {}
        for k, nm in (("prem", "prem"), ("fee", "fee"), ("rev", "rev"), ("ben", "ben"), ("sga", "sga"), ("drugs", "drugs"), ("og", "og"),
                      ("pti", "pretax"), ("inv", "inv")):
            raw[f"{nm}_m"], raw[f"{nm}_prior_m"] = s[k]
        raw["rev_prev_q_m"] = prev_rev
        bp = lambda a_, b_: round((s[a_][0] / s[b_][0] - s[a_][1] / s[b_][1]) * 10000 + 0.0, 1)
        ratio = lambda a_, b_: round(s[a_][0] / s[b_][0] * 100 + 0.0, 2)
        mem = d.find(r"Medical enrollment (?:totaled|exceeded) (?:more than |approximately )?([\d.]+) million members(?: at| as of)")
        call = d.find(r"conference call and webcast today at 8:30 a\.m\. Eastern (?:Standard|Daylight) Time").group(0)
        words, quotes = INCL[q]
        for x in quotes:
            d.quote(x)
        m_ = lambda v: f"${v:,.1f}M"
        p = dict(quarter=q, fy=y, q=n, published=pub(q), source=sid[q], release=f"{MON[int(pub(q)[5:7]) - 1]} {int(pub(q)[8:])}",
                 release_time=f"8-K {sources[sid[q]]['filed']}; '{call}'", period_end=f"{y}-{END[n]}", raw=raw,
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
                 eps_note=f"diluted EPS ${s['eps'][0]:.2f} vs ${s['eps'][1]:.2f} a year earlier (GAAP){words}",
                 shares_note=f"diluted shares {s['sh'][0]:.1f}M vs {s['sh'][1]:.1f}M a year earlier",
                 note=f"medical members {mem.group(1)}M at the quarter's end", item_quotes=quotes, next_print=NEXT[n].format(y=y, n=y + 1))
        if n == 4:
            t = statement(q, "Year Ended")
            d10 = ST[y]
            assert all(t[k][0] == d10[k][0] for k in ("prem", "rev", "ben", "sga", "drugs", "pti", "ni", "eps")), (q, "release vs 10-K")
            tax = E[q].row(r"Income tax expense \|", E[q].at("Year Ended" if y == 2007 else "Year EndedDecember 31", E[q].at("Consolidated Statements of Income", 0, 1)))[0]
            assert abs(t["pti"][0] - tax - t["ni"][0]) < 0.11
            p["fy_actual"] = dict(fy=y, fy_label=f"FY{y % 100:02d}", eps_normalized=t["eps"][0], revenue_usd_b=round(t["rev"][0] / 1000, 4),
                                  diluted_shares_m=t["sh"][0], normalization_note=f"FY{y % 100:02d} ${t['eps'][0]:.2f} (GAAP, {q} release)",
                                  op_margin=round(t["og"][0] / t["rev"][0] * 100, 2),
                                  op_margin_note=f"operating revenue less benefit, SG&A and drug costs / operating revenue {m_(t['rev'][0])} ({q} release)",
                                  pretax_margin=round(t["pti"][0] / t["rev"][0] * 100, 2),
                                  pretax_margin_note=f"income before income taxes {m_(t['pti'][0])} / operating revenue {m_(t['rev'][0])} ({q} release)",
                                  ber=round(t["ben"][0] / t["prem"][0] * 100, 2), sgar=round(t["sga"][0] / t["rev"][0] * 100, 2),
                                  sales_growth=pct(t["rev"][1], t["rev"][0]), premium_growth=pct(t["prem"][1], t["prem"][0]),
                                  tax_rate=round(tax / t["pti"][0], 4), tax_note=f"tax {m_(tax)} on pre-tax {m_(t['pti'][0])} ({q} release)")
        prints.append(p)
        prev_rev = s["rev"][0]

    # ── the guides: the fiscal year's net income per share and operating revenue ──
    source("8-K 2007-12-11", "0001193125-07-263042", "WellPoint, Inc. 2007 investor conference release (8-K, exhibit 99.1)", "the FY2008 guide")
    source("8-K 2008-03-10", "0001193125-08-051554", "WellPoint, Inc. revised 2008 guidance release (8-K, exhibit 99.1)", "the FY2008 guide")
    source("8-K 2009-02-24", "0001193125-09-035918", "WellPoint, Inc. 2009 investor conference release (8-K, exhibit 99.1)", "the FY2009 guide")
    source("8-K 2009-12-01", "0001193125-09-244519", "WellPoint, Inc. 8-K on the closing of the NextRx sale (Items 2.01 and 7.01)",
           "the FY2009 guide with the gain on the sale")
    G = {k: Doc(D, sources[sid[k]]["url"].rsplit("/", 1)[1][:-4], "8-K__" if k.endswith("12-01") else "EX-99.1") for k in sid if str(k).startswith("8-K")}
    G.update(E)
    guides = []

    def guide(key, fy, eps_q, rev_q, note, doc=None, eps=None, rev=None, rev_label="operating revenue", **kw):
        d = G[key]
        d.quote(eps_q)
        e = eps or [float(x) for x in re.findall(r"\$(\d+\.\d\d)", eps_q)[:2 if " - " in eps_q or " to " in eps_q else 1]]
        g = dict(fy=fy, published=pub(key), source=sid[key], doc=doc or (f"{key} release" if key[0] == "Q" else f"8-K of {key[4:]}"), quotes=[eps_q],
                 eps_guide=[e[0], e[-1]], eps_guide_note=note)
        if rev_q:
            d.quote(rev_q)
            r = rev or [float(re.search(r"\$([\d.]+) billion", rev_q).group(1))]
            g.update(rev_guide_usd_b=[r[0], r[-1]], rev_label=rev_label)
            g["quotes"].append(rev_q)
        g.update(kw)
        guides.append(g)

    NI = "net income per share, GAAP"
    guide("Q4 2006", 2007, "The Company continues to expect net income of $5.53 per share.", "Operating revenue is expected to total approximately $61.9 billion.", NI)
    guide("Q1 2007", 2007, "The Company now expects net income of $5.54 per share", "Operating revenue is now expected to total approximately $61.1 billion.", NI)
    guide("Q2 2007", 2007, "The Company now expects net income of $5.55 per share", "Operating revenue is now expected to total approximately $60.5 billion.", NI)
    guide("Q3 2007", 2007, "The Company now expects net income of $5.56 per share", "Operating revenue is now expected to total approximately $60.2 billion.", NI)
    guide("8-K 2007-12-11", 2008, "Net income is expected to be $6.41 per fully diluted share", "Operating revenue is expected to total approximately $63.9 billion", NI)
    guide("Q4 2007", 2008, "The Company continues to expect net income of $6.41 per share", "Operating revenue is now expected to total approximately $62.6 billion.", NI)
    guide("8-K 2008-03-10", 2008, "The Company now expects net income to be in the range of $5.76 to $6.01 per share, assuming net realized investment gains of "
          "approximately $0.06 per share.", "Operating revenue is now expected to be approximately $62.0 billion.", NI + ", with about $0.06 of net realized gains")
    guide("Q1 2008", 2008, "The Company now expects net income to be in the range of $5.42 to $5.67 per share, including net realized investment losses of $0.06 per share.",
          "Operating revenue is now expected to total approximately $62.3 billion.", NI + ", with $0.06 of net realized losses")
    guide("Q2 2008", 2008, "The Company now expects net income to be in the range of $5.42 - $5.57 per share, including net realized investment losses of $0.06 per share.",
          "Operating revenue is now expected to total approximately $61.9 billion.", NI + ", with $0.06 of net realized losses")
    guide("Q3 2008", 2008, "The Company now expects net income to be in the range of $5.43 - $5.49 per share.",
          "Operating revenue is now expected to total approximately $61.7 billion.",
          NI + ", with $0.78 of net realized losses, a $0.17 impairment and $0.90 of tax benefits")
    for x in ("Net realized investment losses of $0.78 per share", "Expenses of $0.17 per share related to the third quarter impairment",
              "Income tax benefits totaling $0.90 per share"):
        G["Q3 2008"].quote(x)
    fy08 = ST[2008]["rev"][0] / 1000
    guide("8-K 2009-02-24", 2009, "Net income is expected to be in the range of $5.51 to $5.66 per share",
          "Operating revenue is expected to grow by approximately $400 million, or 1 percent, in 2009.",
          NI + ", assuming no future net realized gains or losses", rev=[round(fy08 + 0.4, 4)],
          rev_label=f"operating revenue (about $400M of growth on FY08's ${fy08:.3f}B)")
    G["8-K 2009-02-24"].quote("The 2009 guidance assumes no future net realized investment gains or losses")
    guide("Q1 2009", 2009, "The Company now expects net income to be in the range of $5.14 - $5.20 per share, including net realized investment losses of $0.46 per share.",
          "Operating revenue is now expected to total approximately $61.2 billion.", NI + ", with $0.46 of net realized losses")
    guide("Q2 2009", 2009, "The Company now expects net income to be in the range of $5.06 - $5.12 per share, including net investment losses of $0.54 per share.",
          "Operating revenue is now expected to total approximately $60.6 billion.", NI + ", with $0.54 of net investment losses")
    guide("Q3 2009", 2009, "The Company now expects net income to be in the range of $5.06 - $5.12 per share, including $0.52 per share of net investment losses incurred "
          "through the first nine months of 2009, and the impairment charge of $0.28 per share recorded during the third quarter.",
          "Operating revenue is now expected to total approximately $60.9 billion.",
          NI + ", with $0.52 of net investment losses and the $0.28 impairment, without the NextRx sale")
    G["Q3 2009"].quote("Full Year 2009 (assumes no impact from the NextRx transaction, other than the impairment charge recorded during the third quarter of 2009):")
    assert round(9.40 - 4.34, 2) == 5.06 and round(9.46 - 4.34, 2) == 5.12
    guide("8-K 2009-12-01", 2009, "WellPoint revised its earnings per share guidance for the full year 2009 to a range of $9.40 - $9.46.", None,
          "without the estimated $4.34 net gain on the NextRx sale and related charges, as the Q3 2009 release guides", eps=[5.06, 5.12],
          eps_gaap=[9.40, 9.46])
    guides[-1]["quotes"].append(G["8-K 2009-12-01"].quote("An estimated fourth quarter 2009 net gain of $4.34 per share, resulting from the sale of the NextRx "
                                                        "subsidiaries and restructuring and other related charges."))

    # ── the history vintages ──
    WHY = {
        2006: ["We are the largest health benefits company in terms of commercial membership in the United States, serving over 34 million medical members as of "
               "December 31, 2006."],
        2007: ["We are the largest health benefits company in terms of commercial membership in the United States, serving 34.8 million medical members as of "
               "December 31, 2007."],
        2008: ["We are the largest health benefits company in terms of medical membership in the United States, serving 35.0 million medical members as of "
               "December 31, 2008."]}
    COST = ("Our profitability depends in large part on accurately predicting health care costs and on our ability to manage future health care costs through "
            "underwriting criteria, medical management, product design and negotiation of favorable provider contracts.")
    ENROL = "A reduction in the enrollment in our health benefits programs could have an adverse effect on our business and profitability."
    SEGS = {2006: ["Health Care", "Specialty", "Other"], 2007: ["Commercial and Consumer Business", "Specialty, Senior & State-Sponsored", "Other"],
            2008: ["Commercial", "Consumer", "Other"]}
    vintages = []
    for y in (2006, 2007, 2008):
        d, key = K[y], ("10-K", y)
        assert "cyclical" not in d.flat.lower(), y
        yrs = list(range(2000, y + 1))
        ke = {yy: next(k for k in range(y, 2003, -1) if yy in SEL[k]) for yy in yrs}          # the latest 10-K by then that reports the year
        ks = {yy: (max(k for k in range(2004, y + 1) if (k, yy) in SH) if yy >= 2002 else 2003 if yy == 2001 else 2002) for yy in yrs}
        s = ST[y]
        why = [d.quote(x) for x in WHY[y] + [COST, ENROL]]
        if y == 2008:
            why.append(d.quote("The national economy has experienced a recent downturn, with the potential for higher unemployment."))
        i = d.at("Financial data by reportable segment for the years ended December 31 is as follows")
        g1 = d.row(r"Operating revenue from external customers \|", i, i + 8, 4)
        i2 = d.at(f"Year ended December 31, {y - 1}", i)
        g0 = d.row(r"Operating revenue from external customers \|", i2, i2 + 4, 4)
        assert g1[3] == s["rev"][0] and g0[3] == s["rev"][1] and abs(sum(g1[:3]) - g1[3]) < 0.11, y
        assert d.row(r"Operating gain( \(loss\))? \|", i, i + 8, 4)[3] == s["og"][0], (y, "the 10-K's consolidated operating gain")
        div = d.quote("No cash dividends have been paid on our common stock.")
        d.find(r"New York Stock Exchange")
        sym = d.find(r"listed on the NYSE under the symbol “WLP”").group(0)
        cash = d.row(r"Cash and investments ?3? ?\|", n=5)[0]
        cfo = d.row(r"Net cash provided by operating activities \|", n=3)[0]
        dtc = float(d.find(rf"debt-to-total capital ratio \(calculated as the sum of debt divided by the sum of debt plus shareholders’ equity\) was ([\d.]+)% as of "
                           rf"December 31, {y}").group(1))
        L = f"FY{y % 100:02d}"
        m_ = lambda v: f"${v:,.1f}M"
        vintages.append(dict(
            published=pub(key), sources=[sid[("10-K", k)] for k in range(2001, y + 1)], fy_label=L, kind="DURABLE",
            why=" ".join(f"'{x}'" for x in why), eps_normalized={str(yy): SEL[ke[yy]][yy][1] for yy in yrs},
            eps_sources={str(yy): sid[("10-K", ke[yy])] for yy in yrs}, eps_published={str(yy): pub(("10-K", ke[yy])) for yy in yrs},
            eps_excluded={"1999": excluded_note}, revenue_usd_b={str(yy): round(SEL[ke[yy]][yy][0] / 1000, 4) for yy in yrs},
            revenue_sources={str(yy): sid[("10-K", ke[yy])] for yy in yrs},
            diluted_shares_m={str(yy): SH[(ks[yy], yy)] for yy in yrs}, shares_sources={str(yy): sid[("10-K", ks[yy])] for yy in yrs},
            shares_published={str(yy): pub(("10-K", ks[yy])) for yy in yrs},
            normalization="GAAP diluted net income per share, each year from the latest 10-K that reports it; 2000 and 2001 on the shares of the "
                          "November 2001 demutualization and initial public offering, as each 10-K prints them; " + excluded_note,
            margin_signal_name="Operating gain margin change", dividend_annual=0.0, dividend_note=f"none: '{div}' ({L} 10-K)",
            business_line="health benefits: " + ", ".join(SEGS[y]),
            groups=[[nm, round(v1 / 1000, 4), pct(v0, v1)] for nm, v1, v0 in zip(SEGS[y], g1, g0)],
            groups_basis=f"{L} operating revenue from external customers ({L} growth)", company="WellPoint, Inc.", exchange="NYSE", listed_symbol="WLP",
            listing_quote=sym, pe_window_start="2001-10-30", fiscal_year="the calendar year", prev_fy_op_margin=round(s["og"][0] / s["rev"][0] * 100, 2),
            prev_fy_op_margin_note=f"operating gain {m_(s['og'][0])} / operating revenue {m_(s['rev'][0])} (FY{y} 10-K)",
            prev_fy_pretax_margin=round(s["pti"][0] / s["rev"][0] * 100, 2),
            prev_fy_pretax_margin_note=f"income before income taxes {m_(s['pti'][0])} / operating revenue {m_(s['rev'][0])} (FY{y} 10-K)",
            prev_fy_ber=round(s["ben"][0] / s["prem"][0] * 100, 2), prev_fy_sgar=round(s["sga"][0] / s["rev"][0] * 100, 2),
            prev_fy_sales_growth=pct(s["rev"][1], s["rev"][0]), prev_fy_premium_growth=pct(s["prem"][1], s["prem"][0]),
            tax_rate=round(s["tax"][0] / s["pti"][0], 4), tax_note=f"tax {m_(s['tax'][0])} on pre-tax {m_(s['pti'][0])} (FY{y} 10-K)",
            cash_inv_b=round(cash / 1000, 4), cfo_b=round(cfo / 1000, 4), debt_to_cap=dtc))
    K[2002].find(r"began trading on the New York Stock Exchange \(“NYSE”\) under the symbol “ATH” on October 30, 2001")
    K[2006].quote("WellPoint, Inc. (name changed from Anthem, Inc. effective November 30, 2004)")
    split_q = K[2005].find(r"On April 25, 2005, WellPoint’s Board of Directors approved a two-for-one split of shares of common stock, which was effected in "
                           r"the form of a 100 percent common stock dividend\.").group(0)

    out = dict(
        _doc="Dated fact sheet for ELV: WellPoint, Inc., NYSE: WLP on every 2008-2009 date (Anthem, Inc., NYSE: ATH, to 2004-11-30; CIK 1156039). ELV is "
             "only the series key and Yahoo's symbol. Generated by retro/generators/elv/gen_elv.py from the filings; do not edit by hand. Every fact "
             "carries its source and publication date; the builder uses a fact only from that date.",
        ticker="ELV", sources=sources, history_vintages=vintages, prints=prints, guides=guides, dividends=[], events=[], company_names=[],
        splits=[dict(effective="2005-06-01", ratio=2, source=sid[("10-K", 2005)], quote=split_q,
                     note="two-for-one, to shareholders of record on May 13, 2005; Yahoo's split date 2005-06-01 (the first trading day on the new basis)")],
        distributions=[], rule_t=rule_t,
        price_basis="Yahoo's ELV series starts at the 2001-10-30 listing and books one split, the 2-for-1 of 2005-06-01, so every 2008-2009 close is the price as "
                    "traded and the window's earlier days are on the post-2005 share basis. Per-share facts published before the split (2000 and 2001 "
                    "where the FY2003 and FY2004 10-Ks are their latest source) are divided by it and share counts multiplied (the shared on_basis helper). "
                    "Yahoo books no dividend before 2011 and no distribution in the range.")
    txt = json.dumps(out, ensure_ascii=False, indent=1) + "\n"
    if a.check:
        same = open(a.out, encoding="utf-8").read() == txt
        print("identical" if same else "DIFFERS")
        sys.exit(0 if same else 1)
    with open(a.out, "w", encoding="utf-8") as fh:
        fh.write(txt)
    json.dump(CHECK, open(os.path.join(D, "checklist_elv.json"), "w"), ensure_ascii=False, indent=1)
    print(len(prints), "prints,", len(guides), "guides,", len(vintages), "vintages,", sum(map(len, CHECK.values())), "strings;",
          {k: v["thresholds"] for k, v in rule_t.items()})


if __name__ == "__main__":
    main()
