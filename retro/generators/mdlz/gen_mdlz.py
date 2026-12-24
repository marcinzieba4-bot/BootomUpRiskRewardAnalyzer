#!/usr/bin/env python3
"""
Generate retro/facts/MDLZ.json (2008-2009) from Kraft Foods Inc.'s own SEC filings (CIK 1103982; NYSE: KFT in this range).

    python3 -I retro/generators/mdlz/gen_mdlz.py --filings <dir> [--out retro/facts/MDLZ.json]

<dir> is the edgar.py download folder: python3 retro/tools/edgar.py index 1103982 <dir>, then
    edgar.py fetch 1103982 <dir> --from 2007-01-01 --to 2010-01-31 --forms 8-K 8-K/A 10-K 10-K/A 10-Q
    edgar.py fetch 1103982 <dir> --from 2002-01-01 --to 2006-12-31 --forms 10-K
Every figure is read from its own labelled row (the row text is kept in the fact) or from a sentence asserted present in its filing; every
rate, margin and rule-T value is computed here and again by the builder; every quotation is asserted verbatim and written to
<dir>/checklist_mdlz.json for retro/tools/verbatim.py.

Rules (retro/README.md, "MDLZ"): calendar fiscal years; diluted GAAP EPS, from continuing operations once a business is discontinued, each
year from the latest filing that reports it (the EPS "excluding items" removes the 2004-2008 Restructuring Program's costs, booked in every
year of it, and is shown only); a one-sided bound ("at least") gives no field and the last numeric figure for the year stands; BASE the
fiscal year's organic net revenue growth guide, else the latest quarter's; rule T over the years the 10-Ks published by 2008-01-04 report.
To extend: add releases to REL, 10-Ks to TENK, vintages to VINT and guides below; nothing published later changes an earlier entry.
"""
import argparse
import glob
import json
import math
import os
import re

URL = "https://www.sec.gov/Archives/edgar/data/1103982/{nodash}/{acc}.txt"
CHECK = {}          # file -> the strings verbatim.py must find in it
norm = lambda x: re.sub(r"\s+", " ", x)


def record(files, text):
    for f in files:
        if norm(text) in norm(open(f, encoding="utf-8", errors="replace").read()):
            CHECK.setdefault(f, [])
            if text not in CHECK[f]:
                CHECK[f].append(text)
            return
    raise AssertionError(("not in any file", text[:120]))


class Filing:
    def __init__(self, root, acc, pattern="*.rows.txt"):
        fs = []
        for sub in ("tenk", "tenq", "eightk", "other"):
            fs += sorted(glob.glob(os.path.join(root, sub, acc, pattern)))
        assert fs, (acc, pattern, "no file")
        self.files, self.acc = fs, acc
        self.text = "\n".join(open(f, encoding="utf-8", errors="replace").read() for f in fs)
        self.lines = self.text.split("\n")
        self.ntext = norm(self.text)

    def quote(self, s):
        assert norm(s) in self.ntext, (self.acc, "quotation not found", s[:140])
        record(self.files, s)
        return s

    def row(self, regex, start=0, nth=0, end=None):
        hits = [ln for ln in self.lines[start:end] if re.match(regex, ln)]
        assert len(hits) > nth, (self.acc, "row not found", regex)
        record(self.files, hits[nth])
        return hits[nth], nums(hits[nth])

    def index(self, rx, start=0, nth=0):
        hits = [i for i, ln in enumerate(self.lines[start:], start) if re.match(rx, ln)]
        assert len(hits) > nth, (self.acc, "marker not found", rx)
        return hits[nth]


def nums(ln):
    """The numeric cells of a row (label skipped): '(1,234)' -> -1234; percent and pp cells and dashes skipped."""
    out = []
    ln = re.sub(r"\s*\|\s*\)", ")", ln)              # '(3 | )%': a negative split over two cells
    for c in [c.strip() for c in ln.split("|")[1:]]:
        c = c.replace("$", "").strip()
        m = re.fullmatch(r"(\()?\s*([\d,]+(?:\.\d+)?)\s*\)?", c)
        if m:
            v = float(m.group(2).replace(",", ""))
            out.append(-v if m.group(1) else v)
    return out


def txt_nums(ln):
    """The numbers of a plain-text table row after its label."""
    return [float(x.replace(",", "")) for x in re.findall(r"(?<![\w.])\d[\d,]*(?:\.\d+)?", re.split(r"\s{2,}|\$", ln.strip(), maxsplit=1)[1])]


def organic_cells(ln):
    """(reported %, organic %, the growth drivers in pp) of a reconciliation's Kraft Foods row."""
    ln = re.sub(r"\s*\|\s*\)", ")", ln)
    ln = re.sub(r"\s*\|\s*pp", "pp", ln)
    val = lambda c: (-1 if c.startswith("(") else 1) * float(re.search(r"\d+\.\d", c).group(0))
    cells = [c.strip() for c in ln.split("|")[1:]]
    p = [val(c) for c in cells if c.endswith("%")]
    d = [val(c) for c in cells if c.endswith("pp")]
    assert len(p) == 2 and len(d) in (2, 3), ln
    return p[0], p[1], d


pct = lambda a, b: round((b / a - 1) * 100 + 0.0, 2)
g1 = lambda a, b: round((b / a - 1) * 100 + 0.0, 1)
mg = lambda x, r: round(x / r * 100 + 0.0, 2)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--filings", required=True)
    ap.add_argument("--out", default=os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "facts", "MDLZ.json"))
    a = ap.parse_args()
    F = lambda acc, pat="*.rows.txt": Filing(a.filings, acc, pat)
    sources, sid = {}, {}

    def add_source(key, published, filed, title, acc, supports):
        n = f"KFT{len(sources) + 1}"
        sources[n] = {"published": published, "filed": filed, "title": title,
                      "url": URL.format(nodash=acc.replace("-", ""), acc=acc), "supports": supports}
        sid[key] = n
        return n

    # ── the 10-Ks: fiscal year -> (accession, the date a fact gets, EDGAR acceptance, file pattern) ──
    TENK = {
        2001: ("0000950123-02-002512", "2002-03-14", "filed 2002-03-14 (EDGAR gives the date only)", "EX-13__*.txt"),
        2002: ("0001047469-03-010159", "2003-03-26", "accepted 2003-03-25 17:25 ET, after the close: counts from 2003-03-26", "EX-13__*.txt"),
        2003: ("0001047469-04-007643", "2004-03-12", "accepted 2004-03-12 12:47 ET, during the session", "EX-13__*.txt"),
        2004: ("0001047469-05-006214", "2005-03-14", "accepted 2005-03-11 16:19 ET, after the close: counts from 2005-03-14", "10-K__*.rows.txt"),
        2005: ("0001047469-06-003200", "2006-03-13", "accepted 2006-03-10 16:34 ET, after the close: counts from 2006-03-13", "10-K__*.rows.txt"),
        2006: ("0001047469-07-001530", "2007-03-01", "accepted 2007-03-01 15:39 ET, during the session", "10-K__*.rows.txt"),
        2007: ("0001193125-08-037590", "2008-02-26", "accepted 2008-02-25 17:23 ET, after the close: counts from 2008-02-26", "10-K__*.rows.txt"),
        2008: ("0001193125-09-040798", "2009-02-27", "accepted 2009-02-27 15:10 ET, during the session", "10-K__*.rows.txt"),
    }
    K = {fy: F(v[0], v[3]) for fy, v in TENK.items()}
    for fy, (acc, pub, filed, _) in TENK.items():
        add_source(("10-K", fy), pub, filed, f"Kraft Foods Inc. FY{fy} 10-K" + (" (Exhibit 13, the annual report)" if fy <= 2003 else ""), acc,
                   "the five-year selected financial data" + ("; history vintage" if fy >= 2006 else "; earlier years; rule T"))

    # ── the five-year selected data of each 10-K ──
    def five(fy, f):
        out = {}
        if fy <= 2003:
            i = next(i for i, ln in enumerate(f.lines) if re.match(r"^\s+%d\*?\s+%d\s+%d\s+%d\s+%d\s*$" % tuple(fy - k for k in range(5)), ln)
                     and any("Net earnings" in x for x in f.lines[i:i + 30]))
            years = [fy - k for k in range(5)]
            record(f.files, f.lines[i].strip())
            for k, rx in {"sales": r"^\s*(Operating|Net) revenues\*?\s", "cogs": r"^\s*Cost of sales\*?\s", "oi": r"^\s*Operating income\s",
                          "ebt": r"^\s*Earnings before income taxes", "eps": r"^\s*Diluted EPS\s",
                          "shares": r"^\s*Weighted average shares \(millions\)-- ?Diluted"}.items():
                ln = next(x for x in f.lines[i:i + 45] if re.match(rx, x))
                record(f.files, ln.strip())
                v = txt_nums(ln)
                assert len(v) == 5, (fy, k, ln)
                out[k] = (norm(ln.strip()), dict(zip(years, v)))
            out["net"] = out["eps"]
            return out
        hdr_rx = r"^%d \| %d \| %d \| %d \| %d$" % tuple(fy - k for k in range(5))
        i = f.index(hdr_rx)
        hdr = f.row(hdr_rx, i)[0]
        years = [int(x) for x in hdr.split(" | ")]
        j = f.index(r"^Diluted EPS", i)
        for k, (rx, s, e) in {"sales": (r"^Net revenues \|", i, i + 6), "cogs": (r"^Cost of sales \|", i, i + 6),
                              "oi": (r"^Operating income \|", i, i + 7), "ebt": (r"^Earnings from continuing operations,? ?before income taxes", i, i + 11),
                              "tax": (r"^Provision for income taxes \|", i, i + 12), "eps": (r"^Continuing operations \|", j, j + 2),
                              "net": (r"^Net earnings", j, j + 4),
                              "shares": (r"^Weighted[- ]average shares.*Diluted \|", i, i + 30)}.items():
            ln, v = f.row(rx, s, end=e)
            assert len(v) == 5, (fy, k, ln)
            out[k] = (ln, dict(zip(years, v)))
        out["hdr"] = hdr
        return out

    S = {fy: five(fy, K[fy]) for fy in TENK}

    # ── rule T: each change from the latest 10-K published by 2008-01-04 that reports both years; the organic measures from the dollar effects
    # the 10-Ks' net revenue sentences state (volume/mix and net pricing, over the prior year's net revenues) ──
    pair = lambda y: max(fy for fy in range(2001, 2007) if y - 1 >= fy - 4 and y <= fy)
    SENT = {   # year: (the 10-K, the sentence's opening, volume/mix $M, net pricing $M or None, the change stated)
        2000: (2001, "Reported operating revenues for 2000 decreased $265 million (1.0%) from 1999,", 756, 49, -265,
               ["higher volume/mix ($756 million)", "higher pricing ($49 million)"]),
        2002: (2003, "Net revenues increased $489 million (1.7%), due primarily to higher volume/mix ($401 million)", 401, None, 489, []),
        2003: (2004, "Net revenues increased $1,250 million (4.3%), due to favorable currency ($726 million), higher pricing ($477 million,", 75,
               477, 1250, ["higher volume/mix ($75 million)"]),
        2004: (2005, "Net revenues increased $1,670 million (5.5%), due primarily to favorable currency ($838 million), higher volume/mix ($560 "
                     "million), higher net pricing ($265 million,", 560, 265, 1670, []),
        2005: (2006, "Net revenues increased $1,945 million (6.0%) due primarily to favorable volume/mix ($1,086 million, including the benefit of "
                     "the 53rd week), favorable currency ($533 million), higher net pricing ($453 million,", 1086, 453, 1945, []),
        2006: (2006, "Net revenues increased $243 million (0.7%), due primarily to favorable volume/mix ($244 million, including the 53rd week in "
                     "2005), higher net pricing ($229 million,", 244, 229, 243, []),
    }
    keys = {"org": ("Organic net revenue growth", 1), "vol": ("Volume/mix contribution", 1), "sales": ("Net revenue growth", 1),
            "gross_margin": ("Gross margin change", 10), "op_margin": ("Operating margin change", 10)}
    rule_t = {}
    for k, (name, unit) in keys.items():
        vals, raw = {}, {}
        if k in ("org", "vol"):
            for y, (fy, s, vm, pr, chg, more) in SENT.items():
                if k == "org" and pr is None:
                    continue
                f = K[fy]
                f.quote(s)
                for m in more:
                    f.quote(m)
                base = S[fy]["sales"][1][y - 1]
                assert abs(S[fy]["sales"][1][y] - base - chg) < 1, (y, "the sentence and the table differ")
                eff = [vm] if k == "vol" else [vm, pr]
                for x in eff:
                    assert f"(${x:,} million" in s + " ".join(more), (y, x)
                vals[str(y)] = round(sum(eff) / base * 100 + 0.0, 2)
                raw[str(y)] = {"effects_m": eff, "sales_prior_m": base, "source": sid[("10-K", fy)], "text": " ... ".join([s] + more)}
            years = ("the years whose net revenue sentence in the latest 10-K published by 2008-01-04 states "
                     + ("the volume/mix effect in dollars (2000, 2002-2006)" if k == "vol" else
                        "both the volume/mix and the net pricing effect in dollars (2000, 2003-2006; 2002's lower prices have no figure)")
                     + "; 2001's names only the Nabisco acquisition; 2005 includes a 53rd week")
        else:
            for y in range(1998, 2007):
                fy = pair(y)
                s0, s1 = S[fy]["sales"][1][y - 1], S[fy]["sales"][1][y]
                if k == "sales":
                    r, v = {"sales_m": [s0, s1]}, pct(s0, s1)
                else:
                    val = (lambda z: S[fy]["sales"][1][z] - S[fy]["cogs"][1][z]) if k == "gross_margin" else (lambda z: S[fy]["oi"][1][z])
                    r = {("gm_m" if k == "gross_margin" else "oi_m"): [val(y - 1), val(y)], "sales_m": [s0, s1]}
                    v = round((val(y) / s1 - val(y - 1) / s0) * 10000 + 0.0, 1)
                vals[str(y)], raw[str(y)] = v, {**r, "source": sid[("10-K", fy)]}
            years = "FY1998-FY2006 (nine changes; no filing read reports 1996), each from the latest 10-K published by 2008-01-04 reporting both years"
        srt = sorted(vals.values())
        n = len(srt)
        med = srt[n // 2] if n % 2 else (srt[n // 2 - 1] + srt[n // 2]) / 2
        rnd = lambda x: math.floor(x / unit + 0.5) * unit
        thr = dict(zip(("BEAR", "BASE", "BULL", "XBULL"), (rnd(2 * srt[0] - med), rnd(srt[0]), rnd(med), rnd(srt[-1]))))
        rule_t[k] = {"name": name, "unit": unit, "lower_is_better": False, "values": vals, "raw": raw, "thresholds": thr, "years": years}

    # ── the quarterly releases (8-K Item 2.02, Exhibit 99.1) ──
    REL = [  # quarter, fy, q, accession, published, acceptance, period, next print, EPS excluding items (quoted; shown only)
        ("Q2 FY07", 2007, 2, "0001193125-07-167357", "2007-08-01", "accepted 2007-08-01 07:00 ET, before the open", "April - June 2007",
         "Q3 FY07 print (late October)"),
        ("Q3 FY07", 2007, 3, "0001193125-07-230370", "2007-10-31", "accepted 2007-10-31 07:18 ET, before the open", "July - September 2007",
         "Q4 FY07 print (late January)"),
        ("Q4 FY07", 2007, 4, "0001193125-08-014951", "2008-01-30", "accepted 2008-01-30 07:44 ET, before the open", "October - December 2007",
         "Q1 FY08 print (late April)"),
        ("Q1 FY08", 2008, 1, "0001193125-08-096319", "2008-04-30", "accepted 2008-04-30 07:19 ET, before the open", "January - March 2008",
         "Q2 FY08 print (late July)"),
        ("Q2 FY08", 2008, 2, "0001193125-08-158496", "2008-07-28", "accepted 2008-07-28 07:39 ET, before the open", "April - June 2008",
         "Q3 FY08 print (late October)"),
        ("Q3 FY08", 2008, 3, "0001193125-08-218420", "2008-10-29", "accepted 2008-10-29 07:13 ET, before the open", "July - September 2008",
         "Q4 FY08 print (early February)"),
        ("Q4 FY08", 2008, 4, "0001193125-09-018157", "2009-02-04", "accepted 2009-02-04 07:12 ET, before the open", "October - December 2008",
         "Q1 FY09 print (early May)"),
        ("Q1 FY09", 2009, 1, "0001193125-09-098772", "2009-05-05", "accepted 2009-05-05 07:16 ET, before the open", "January - March 2009",
         "Q2 FY09 print (early August)"),
        ("Q2 FY09", 2009, 2, "0001193125-09-163755", "2009-08-05", "accepted 2009-08-04 16:09 ET, after the close: counts from 2009-08-05",
         "April - June 2009", "Q3 FY09 print (early November)"),
        ("Q3 FY09", 2009, 3, "0001193125-09-222095", "2009-11-04", "accepted 2009-11-03 16:12 ET, after the close: counts from 2009-11-04",
         "July - September 2009", "Q4 FY09 print (February)"),
    ]
    prints, relf = [], {}
    for quarter, fy, q, acc, pub, acc_t, period, nxt in REL:
        f = relf[quarter] = F(acc, "EX-99.1__*.rows.txt")
        cont = (fy, q) >= (2008, 3)        # the Post cereals business discontinued from the Q3 FY08 release
        src = add_source(("rel", quarter), pub, acc_t, f"Kraft Foods Inc. {quarter} results ({period}; 8-K Item 2.02, Exhibit 99.1)", acc,
                         f"{quarter}: net revenues, organic net revenue growth and its drivers, gross profit, operating income, diluted EPS and shares"
                         + (", the fiscal year" if q == 4 else "") + "; the outlook")

        def stmt(nth):
            i = f.index(r"^Net revenues \|", nth=nth)
            rows, v = {}, {}
            for k, rx in {"sales": r"^Net revenues \|", "gm": r"^Gross profit \|", "oi": r"^Operating income \|",
                          "ebt": r"^Earnings (from continuing operations )?before income taxes \|", "tax": r"^Provision for income taxes \|"}.items():
                rows[k], v[k] = f.row(rx, i, end=i + 14)
            j = f.index(r"^Diluted", i)
            if cont:
                rows["eps"], v["eps"] = f.row(r"^- Continuing operations \|", j, end=j + 2)
                rows["eps_total"], v["eps_total"] = f.row(r"^- Net earnings", j, end=j + 4)
            else:
                rows["eps"], v["eps"] = f.row(r"^Diluted \| ", j, end=j + 1)
            s = f.index(r"^Average shares outstanding:", j)
            rows["shares"], v["shares"] = f.row(r"^Diluted \| ", s, end=s + 3)
            return rows, v
        rows, v = stmt(0)
        org_row = next(ln for ln in f.lines if re.match(r"^Kraft Foods \| [\d,]{5,} \|", ln) and "pp" in ln)
        record(f.files, org_row)
        rep, org, drv = organic_cells(org_row)
        assert nums(org_row)[0] == v["sales"][0] and abs(rep - g1(v["sales"][1], v["sales"][0])) < 0.051, (quarter, org_row)
        vol = round(sum(drv[:-1]) + 0.0, 1)       # volume plus mix (one line from the Q1 FY09 release)
        assert abs(vol + drv[-1] - org) < 0.21, (quarter, org, drv)
        r = {"sales_m": v["sales"][0], "sales_prior_m": v["sales"][1], "gm_m": v["gm"][0], "gm_prior_m": v["gm"][1], "oi_m": v["oi"][0],
             "oi_prior_m": v["oi"][1], "eps_q": v["eps"][0], "eps_q_prior": v["eps"][1], "dil_sh_m": v["shares"][0], "org_pct": org,
             "drivers_pp": drv, "sales_pct_stated": rep}
        gm, gm0, om, om0 = mg(r["gm_m"], r["sales_m"]), mg(r["gm_prior_m"], r["sales_prior_m"]), mg(r["oi_m"], r["sales_m"]), \
            mg(r["oi_prior_m"], r["sales_prior_m"])
        p = {"quarter": quarter, "fy": fy, "q": q, "published": pub, "source": src, "release": pub, "period": period,
             "release_time": f"8-K {acc_t}" + ("" if "after the close" in acc_t else ": public before that day's open"),
             "raw": r, "rows": {**rows, "organic": org_row}, "sales_b": round(r["sales_m"] / 1000, 3), "sales_pct": g1(r["sales_prior_m"], r["sales_m"]),
             "org_pct": org, "vol_pct": vol, "gm": gm, "gm_bp": round((gm - gm0) * 100, 1), "opm": om, "opm_bp": round((om - om0) * 100, 1),
             "eps_q": r["eps_q"], "eps_q_prior": r["eps_q_prior"], "diluted_shares_m": r["dil_sh_m"], "next_print": nxt}
        p["sales_note"] = (f"net revenues ${r['sales_m']:,.0f}M vs ${r['sales_prior_m']:,.0f}M a year earlier"
                           + ("; continuing operations (the Post cereals business discontinued), the year-ago quarter as the release shows it" if cont else ""))
        d = (f"volume {drv[0]:+.1f}pp and mix {drv[1]:+.1f}pp" if len(drv) == 3 else f"volume/mix {drv[0]:+.1f}pp")
        p["org_note"] = f"organic net revenues {org:+.1f}%: {d}, price {drv[-1]:+.1f}pp (the release's reconciliation)"
        p["margin_note"] = f"gross margin {gm:.2f}% ({p['gm_bp']:+.0f}bp), operating income ${r['oi_m']:,.0f}M, a {om:.2f}% operating margin ({p['opm_bp']:+.0f}bp)"
        p["eps_note"] = f"diluted ${r['eps_q']:.2f} vs ${r['eps_q_prior']:.2f}" + (
            f" from continuing operations (net ${v['eps_total'][0]:.2f} vs ${v['eps_total'][1]:.2f} with the discontinued business)" if cont else "")
        if fy <= 2008:       # the company's figure excluding items (columns three and four of the statement): shown only
            assert len(v["eps"]) == 4, (quarter, rows["eps"])
            p["eps_note"] += (f"; ${v['eps'][2]:.2f} vs ${v['eps'][3]:.2f} excluding items, shown only (it removes the Restructuring Program's "
                              "costs, booked every year since 2004)")
        if q == 4:
            yr_rows, y = stmt(1)
            lab = f"FY{fy % 100:02d}"
            p["fy_actual"] = {
                "fy": fy, "fy_label": lab, "eps": y["eps"][0], "eps_gaap": y["eps"][0], "revenue_usd_b": round(y["sales"][0] / 1000, 3),
                "diluted_shares_m": y["shares"][0], "margin": mg(y["oi"][0], y["sales"][0]),
                "margin_note": f"{lab} operating income ${y['oi'][0]:,.0f}M / net revenues ${y['sales'][0]:,.0f}M ({quarter} release)",
                "pretax_margin": mg(y["ebt"][0], y["sales"][0]),
                "pretax_note": f"{lab} earnings before income taxes ${y['ebt'][0]:,.0f}M / net revenues ${y['sales'][0]:,.0f}M ({quarter} release)",
                "gross_margin": mg(y["gm"][0], y["sales"][0]), "tax_rate": round(y["tax"][0] / y["ebt"][0], 4),
                "tax_note": f"{lab} income taxes ${y['tax'][0]:,.0f}M / earnings before income taxes ${y['ebt'][0]:,.0f}M ({quarter} release)",
                "sales_growth": g1(y["sales"][1], y["sales"][0]), "rows": yr_rows,
                "note": (f"the {quarter} release's fiscal year: diluted EPS ${y['eps'][0]:.2f}" + (" from continuing operations" if cont else "")
                         + f" (${y['eps'][2]:.2f} excluding items, shown only), net revenues ${y['sales'][0]:,.0f}M, {y['shares'][0]:,.0f}M diluted "
                         "shares (the 10-K replaces them)")}
        prints.append(p)

    # ── filings between 10-Ks that first print a year on a new basis ──
    restatements = []
    acc = "0001193125-08-198503"
    f = F(acc, "EX-99.1__*.rows.txt")
    s1 = add_source(("8-K", "2008-09-19"), "2008-09-19", "accepted 2008-09-19 12:44 ET, during the session",
                    "Kraft Foods Inc. 8-K: net revenues and operating income restated for the Post cereals split-off (Item 8.01)", acc,
                    "FY2006 and FY2007 net revenues without the Post cereals business")
    ln, v = f.row(r"^Net Revenues - As Restated \| 33,256")
    assert (v[0], v[-1]) == (33256, 36134)
    restatements.append({"published": "2008-09-19", "source": s1, "eps": {}, "revenue_usd_b": {"2006": 33.256, "2007": 36.134}, "rows": [ln],
                         "why": "FY06 and FY07 net revenues $33,256M and $36,134M without the Post cereals business (split off on 2008-08-04), as the "
                                "8-K of 2008-09-19 first prints them; no EPS restated in it; earlier years keep the business (a seam)"})
    acc = "0001193125-08-253979"
    f = F(acc, "EX-99.1__*.rows.txt")
    s2 = add_source(("8-K", "2008-12-16"), "2008-12-16", "accepted 2008-12-16 09:17 ET, before the open",
                    "Kraft Foods Inc. 8-K: FY2006 and FY2007 statements of earnings with the Post cereals business discontinued (Item 8.01)", acc,
                    "FY2006 and FY2007 diluted EPS from continuing operations")
    ln, v = f.row(r"^Continuing operations \|", f.index(r"^Diluted earnings per share:"))
    ls, w = f.row(r"^Net revenues \|")
    assert v == [1.48, 1.71] and w == [36134, 33256]
    restatements.append({"published": "2008-12-16", "source": s2, "eps": {"2007": 1.48, "2006": 1.71},
                         "revenue_usd_b": {"2006": 33.256, "2007": 36.134}, "rows": [ln, ls],
                         "why": "FY07 $1.48 and FY06 $1.71 diluted from continuing operations (net $1.62 and $1.85 with the Post cereals business), as "
                                "the 8-K of 2008-12-16 first prints them; earlier years keep the business (a seam)"})
    acc = "0001193125-09-063360"
    f = F(acc, "EX-99.1__*.rows.txt")
    s3 = add_source(("8-K", "2009-03-26"), "2009-03-26", "accepted 2009-03-25 21:57 ET, after the close: counts from 2009-03-26",
                    "Kraft Foods Inc. 8-K: FY2006-FY2008 restated for the average cost method, excise taxes and new standards (Item 7.01)", acc,
                    "FY2006-FY2008 diluted EPS from continuing operations and net revenues on the 2009 basis")
    eps, rev, rws = {}, {}, []
    for y in (2008, 2007, 2006):
        i = f.index(r"^For the Twelve Months Ended December 31, %d" % y)
        j = f.index(r"^Diluted", i)
        ln, v = f.row(r"^- Continuing operations \|", j, end=j + 2)
        ls, w = f.row(r"^Net revenues \|", i, end=i + 8)
        eps[str(y)], rev[str(y)] = v[-1], round(w[-1] / 1000, 3)
        rws += [ln, ls]
    assert eps == {"2008": 1.22, "2007": 1.56, "2006": 1.70} and rev == {"2008": 41.932, "2007": 35.858, "2006": 33.018}, (eps, rev)
    restatements.append({"published": "2009-03-26", "source": s3, "eps": eps, "revenue_usd_b": rev, "rows": rws,
                         "why": "FY06 $1.70, FY07 $1.56 and FY08 $1.22 and their net revenues on the basis adopted on 2009-01-01 (U.S. inventories at "
                                "average cost, excise taxes net, participating securities in the share count), as the 8-K of 2009-03-26 first prints "
                                "them; earlier years as before (a seam)"})

    # ── history vintages: the FY2006, FY2007 and FY2008 10-Ks and the 8-K of 2009-11-03 that revises the FY2008 10-K ──
    acc = "0001193125-09-222247"
    R1, R2, R3 = (F(acc, f"EX-99.{k}__*.rows.txt") for k in (1, 2, 3))
    sid[("10-K", "2008r")] = add_source(
        ("8-K", "2009-11-04"), "2009-11-04", "accepted 2009-11-03 17:06 ET, after the close: counts from 2009-11-04",
        "Kraft Foods Inc. 8-K: the FY2008 10-K's selected data, MD&A and statements revised (Item 8.01, Exhibits 99.1-99.3)", acc,
        "FY2004-FY2008 on the 2009 basis; history vintage")
    S["2008r"] = five(2008, R1)

    def groups(f, names, total, fy):
        """The segment table (three years of net revenues) whose latest year sums to the company's."""
        got = {}
        for nm in names:
            got[nm] = [(ln, nums(ln)) for ln in f.lines if ln.startswith(nm + " | ") and len(nums(ln)) == 3 and "%" not in ln]
        for i, (ln, v) in enumerate(got[names[0]]):
            for shift in range(-1, 2):
                try:
                    pick = [(ln, v)] + [got[nm][i + shift] for nm in names[1:]]
                except IndexError:
                    continue
                if i + shift >= 0 and sum(x[1][0] for x in pick) == total:
                    for x in pick:
                        record(f.files, x[0])
                    return [[nm, round(x[1][0] / 1000, 3), g1(x[1][1], x[1][0])] for nm, x in zip(names, pick)], [x[0] for x in pick]
        # rows of one table lie together: scan for a run that sums to the total
        for i, ln in enumerate(f.lines):
            if ln.startswith(names[0] + " | ") and len(nums(ln)) == 3:
                pick = []
                for nm in names:
                    c = [(x, nums(x)) for x in f.lines[i:i + 14] if x.startswith(nm + " | ") and len(nums(x)) == 3]
                    if c:
                        pick.append(c[0])
                if len(pick) == len(names) and sum(x[1][0] for x in pick) == total:
                    for x in pick:
                        record(f.files, x[0])
                    return [[nm, round(x[1][0] / 1000, 3), g1(x[1][1], x[1][0])] for nm, x in zip(names, pick)], [x[0] for x in pick]
        raise AssertionError((fy, "no segment table sums to", total))

    NA = ["North America Beverages", "North America Cheese & Foodservice", "North America Convenient Meals", "North America Grocery",
          "North America Snacks & Cereals", "European Union"]
    US = ["U.S. Beverages", "U.S. Cheese", "U.S. Convenient Meals", "U.S. Grocery", "U.S. Snacks", "Canada & N.A. Foodservice"]
    line = "packaged food: snacks (biscuits and chocolate), beverages, cheese, convenient meals and grocery products"
    VINT = [  # key, last year, published, filing for statements, segments, business line, competition quote
        (2006, 2006, K[2006], NA + ["Developing Markets, Oceania & North Asia"], line,
         "The Company manufactures and markets packaged food products, consisting principally of beverages, cheese, snacks, convenient meals and "
         "various packaged grocery products.",
         "In order to protect existing market share or capture increased market share in this highly competitive environment, the Company may also need "
         "to increase its spending on marketing, advertising and new product innovation."),
        (2007, 2007, K[2007], NA + ["Developing Markets"], line + "; the Danone biscuit business acquired in November 2007",
         "We manufacture and market packaged food products, including snacks, beverages, cheese, convenient meals and various packaged grocery "
         "products, worldwide in more than 150 countries.", "We operate in a highly competitive industry, which may affect our profitability."),
        (2008, 2008, K[2008], US + ["European Union", "Developing Markets"], line + "; the Post cereals business split off in August 2008",
         "We manufacture and market packaged food products, including snacks, beverages, cheese, convenient meals and various packaged grocery "
         "products, in approximately 150 countries.", "We operate in a highly competitive industry, which may affect our profitability."),
        ("2008r", 2008, R3, US + ["Kraft Foods Europe", "Kraft Foods Developing Markets"], line + "; the Post cereals business split off in August 2008",
         "We manufacture and market packaged food products, including snacks, beverages, cheese, convenient meals and various packaged grocery "
         "products, in approximately 150 countries.", "We operate in a highly competitive industry, which may affect our profitability."),
    ]
    vintages = []
    for key, fy, f, segs, bl, q1, q2 in VINT:
        s, src = S[key], sid[("10-K", key)]
        doc = "8-K of 2009-11-03" if key == "2008r" else f"FY{fy} 10-K"
        yrs = list(range(fy - 9, fy + 1))
        chain = [key] + [k for k in range(2008, 2000, -1) if k < fy or (key == "2008r" and k <= fy)]
        pick = {}
        for y in yrs:
            pick[y] = next(k for k in chain if y in S[k]["sales"][1])
        eps = {str(y): S[pick[y]]["eps"][1][y] for y in yrs}
        for w in ("cyclical",):
            assert w not in K[min(fy, 2008)].text.lower(), (fy, w)
        body = K[2008] if key == "2008r" else f
        q1, q2 = body.quote(q1), body.quote(q2)
        ol, ov = f.row(r"^Net cash provided by operating activities \|", nth=-1 if key == 2008 else 0)
        cl, cv = f.row(r"^Capital expenditures \| \(")
        tl, tv = f.row(r"^Repurchase of (Class A common stock|Common Stock) \| \(")
        lab = f"FY{fy % 100:02d}"
        sv, oi, ebt, tax, cg = (s[k][1][fy] for k in ("sales", "oi", "ebt", "tax", "cogs"))
        gr, grows = groups(f, segs, sv, key)
        carried = sorted({pick[y] for y in yrs if pick[y] != key}, key=str)
        car = "; ".join(f"FY{min(y for y in yrs if pick[y] == k) % 100:02d}" + (f"-FY{max(y for y in yrs if pick[y] == k) % 100:02d}"
                        if sum(pick[y] == k for y in yrs) > 1 else "") + f" from the FY{k} 10-K" for k in carried)
        basis = {2006: "from continuing operations (the sugar confectionery business sold in 2005 is discontinued from FY00; FY97-FY99 are net EPS, no "
                       "continuing figure printed)",
                 2007: "from continuing operations (the sugar confectionery business sold in 2005 is discontinued from FY00; FY98-FY99 are net EPS, no "
                       "continuing figure printed)",
                 2008: "from continuing operations (the Post cereals business discontinued from FY04, so FY03 and earlier keep it: a seam; FY99 is net "
                       "EPS)",
                 "2008r": "from continuing operations on the 2009 basis from FY04 (the Post cereals business discontinued, U.S. inventories at average "
                          "cost, participating securities in the share count); FY03 and earlier as first printed: a seam; FY99 is net EPS"}[key]
        vintages.append({
            "published": "2009-11-04" if key == "2008r" else TENK[fy][1], "sources": [src] + ([sid[("10-K", 2008)]] if key == "2008r" else []),
            "company": "Kraft Foods Inc.", "exchange": "NYSE", "symbol": "KFT", "business_line": bl, "doc": doc, "fy_label": lab,
            "fiscal_year_ends": {str(y): f"{y}-12-31" for y in yrs},
            "eps_normalized": eps, "eps_gaap": {str(y): S[pick[y]]["net"][1][y] for y in yrs},
            "eps_sources": {str(y): sid[("10-K", pick[y])] for y in yrs}, "eps_excluded": {},
            "revenue_usd_b": {str(y): round(S[pick[y]]["sales"][1][y] / 1000, 3) for y in yrs},
            "revenue_sources": {str(y): sid[("10-K", pick[y])] for y in yrs},
            "diluted_shares_m": {str(y): S[pick[y]]["shares"][1][y] for y in yrs}, "shares_sources": {str(y): sid[("10-K", pick[y])] for y in yrs},
            "pe_window_start": "2001-06-13", "op_margins": {str(y): mg(S[pick[y]]["oi"][1][y], S[pick[y]]["sales"][1][y]) for y in yrs},
            "prev_fy_op_margin": mg(oi, sv), "prev_fy_op_margin_note": f"{lab} operating income ${oi:,.0f}M / net revenues ${sv:,.0f}M ({doc})",
            "check_pretax_margin": mg(ebt, sv), "check_pretax_note": f"{lab} earnings before income taxes ${ebt:,.0f}M / net revenues ${sv:,.0f}M ({doc})",
            "tax_rate": round(tax / ebt, 4), "tax_note": f"{lab} income taxes ${tax:,.0f}M / earnings before income taxes ${ebt:,.0f}M ({doc})",
            "prev_fy_sales_growth": g1(s["sales"][1][fy - 1], sv), "gross_margin": mg(sv - cg, sv),
            "normalization": f"diluted GAAP EPS {basis}, each year from the latest filing that reports it: the {doc}'s five years, {car}; the company's EPS "
                             "excluding items is not used (it removes the Restructuring Program's costs, booked every year since 2004)",
            "shares_note": "diluted weighted average shares, millions, each year from the latest filing that reports it; 1,455M before the June 2001 "
                           "initial public offering",
            "margin_signal_name": "Operating margin change", "kind": "DURABLE", "kind_text": "A branded packaged food company",
            "why": f"'{q1}' '{q2}' (the FY{fy} 10-K, which does not call the business cyclical, so DURABLE, label only)",
            "groups": gr, "groups_basis": f"{lab} segment net revenues ({doc})", "group_rows": grows,
            "fcf_b": round((ov[0] + cv[0]) / 1000, 2), "fcf_label": lab,
            "fcf_note": f"net cash provided by operating activities ${ov[0]:,.0f}M less capital expenditures ${-cv[0]:,.0f}M (the statement of cash flows)",
            "cash_return_text": f"share repurchases ${-tv[0]:,.0f}M in {lab} (the statement of cash flows)",
            "rows": {**{k: s[k][0] for k in ("sales", "cogs", "oi", "ebt", "tax", "eps", "net", "shares")}, "cfo": ol, "capex": cl, "buyback": tl}})

    # ── guides ──
    rel = {p["quarter"]: p for p in prints}
    E8 = {}
    for key, acc, pub, filed, title in [
            ("2007-02-20", "0001104659-07-012241", "2007-02-20", "accepted 2007-02-20 14:15 ET, during the session",
             "Kraft Foods Inc. 8-K: long-term strategy and guidance, an analyst conference (Item 7.01)"),
            ("2007-09-12", "0001193125-07-199872", "2007-09-13", "accepted 2007-09-12 17:00 ET, after the close: counts from 2007-09-13",
             "Kraft Foods Inc. 8-K: 2007 EPS guidance raised, an investor conference (Item 8.01)"),
            ("2008-09-03", "0001193125-08-188928", "2008-09-03", "accepted 2008-09-03 09:42 ET, during the session",
             "Kraft Foods Inc. 8-K: 2008 guidance updated and 2009 guidance given, an investor conference (Item 8.01)")]:
        E8[key] = (pub, add_source(("8-K", key), pub, filed, title, acc, "organic net revenue and EPS guidance"), f"8-K of {key}", F(acc))
    guides = []
    BOUND = "a one-sided bound, no figure (the last numeric figure for the year, if any, stands)"

    def G(kind, at, fy, quote, **kw):
        pub, src, doc, f = (rel[at]["published"], rel[at]["source"], f"{at} release", relf[at]) if at in rel else E8[at]
        guides.append({"kind": kind, "fy": fy, "published": pub, "source": src, "doc": doc, "quote": f.quote(quote), **kw})

    G("eps", "2007-02-20", 2007, "in 2007, Kraft expects earnings per share of $1.50 to $1.55, or $1.75 to $1.80, excluding 25 cents of restructuring "
      "costs.", eps_guide=[1.50, 1.55], ex_items=[1.75, 1.80])
    G("fy_org", "2007-02-20", 2007, "Grow its top line 3% to 4% organically", org_pct=[3, 4])
    G("fy_org", "2007-02-20", 2008, "Kraft will again grow revenue 3% to 4% organically, with operating income exceeding revenue growth.", org_pct=[3, 4])
    G("eps", "Q2 FY07", 2007, "Additionally, expectations for fully diluted EPS are increased to $1.55 to $1.60, up from $1.50 to $1.55 previously.",
      eps_guide=[1.55, 1.60], ex_items=[1.75, 1.80])
    G("org_bound", "Q2 FY07", 2007, "The company now expects organic net revenue growth of 4%-plus in 2007, up from its previous guidance of 3%-4%.",
      why=BOUND, level=4)
    G("eps", "2007-09-12", 2007, "And today, Kraft raised its guidance on full-year diluted EPS to $1.60 to $1.62 on a reported basis, from a previous "
      "range of $1.55 to $1.60.", eps_guide=[1.60, 1.62], ex_items=[1.80, 1.82])
    G("eps", "Q3 FY07", 2007, "Expectations for fully diluted EPS are also unchanged at $1.60 to $1.62, or $1.80 to $1.82 excluding items affecting "
      "comparability.", eps_guide=[1.60, 1.62], ex_items=[1.80, 1.82])
    G("org_bound", "Q3 FY07", 2007, "The company continues to expect strong organic net revenue growth of 4%-plus in 2007", why=BOUND, level=4)
    G("org_bound", "Q4 FY07", 2008, "Kraft has raised its outlook for organic net revenue growth to at least 4%, up from a previous expectation of "
      "3%-4%.", why=BOUND, level=4)
    G("eps_bound", "Q4 FY07", 2008, "2008 fully diluted EPS are expected to be at least $1.56 per share, or $1.90 excluding $0.34 per diluted share in "
      "costs related to the final year of the company’s restructuring program.", why=BOUND, level=1.56, ex_items=1.90)
    G("org_bound", "Q1 FY08", 2008, "Kraft has raised its outlook for 2008 organic net revenue growth to at least 5 percent", why=BOUND, level=5)
    G("eps_bound", "Q1 FY08", 2008, "The company also confirmed its expectation that 2008 EPS will be at least $1.56 per share, or $1.90 excluding "
      "items.", why=BOUND, level=1.56, ex_items=1.90)
    G("org_bound", "Q2 FY08", 2008, "Kraft has raised its outlook for 2008 organic net revenue growth to at least 6 percent", why=BOUND, level=6)
    G("eps_bound", "Q2 FY08", 2008, "the company now expects 2008 EPS of at least $1.54 per share versus a previous expectation of at least $1.56 per "
      "share", why=BOUND, level=1.54, ex_items=1.92)
    G("org_bound", "2008-09-03", 2008, "the company projects organic net revenue growth of at least 6 percent and earnings per share, excluding items, of "
      "at least $1.88, reflecting an impact of ($0.04) from exiting the Post cereals business.", why=BOUND, level=6)
    G("org_bound", "2008-09-03", 2009, "In 2009, the company is targeting organic net revenue growth of at least 4 percent and earnings per share of at "
      "least $2.00 on a GAAP basis.", why=BOUND, level=4)
    G("eps_bound", "2008-09-03", 2009, "2009 Guidance of at Least $2.00 EPS (GAAP) Announced", why=BOUND, level=2.00)
    G("fy_org", "Q3 FY08", 2008, "Kraft has raised its outlook for 2008 organic net revenue growth to 7 percent, up from a previous expectation of at "
      "least 6 percent.", org_pct=[7, 7])
    G("eps_bound", "Q3 FY08", 2008, "the company now expects 2008 GAAP EPS of at least $1.96 per share versus a previous expectation of at least $1.54 "
      "per share, reflecting an increase of $0.52 related to the exit of the Post cereals business", why=BOUND, level=1.96, ex_items=1.88)
    G("org_bound", "Q3 FY08", 2009, "Additionally, the company reiterated its 2009 guidance for organic net revenue growth of at least 4 percent and GAAP "
      "EPS of at least $2.00.", why=BOUND, level=4)
    G("fy_org", "Q4 FY08", 2009, "The company now expects 2009 organic net revenue growth of approximately 3 percent, down from a previous expectation of "
      "at least 4 percent", org_pct=[3, 3])
    G("eps", "Q4 FY08", 2009, "the company now expects 2009 GAAP EPS of $1.88 per share versus a previous expectation of at least $2.00 per share.",
      eps_guide=[1.88, 1.88], note=relf["Q4 FY08"].quote("In addition, the company expects a $0.09 impact from spending on cost savings initiatives in "
                                                         "2009 and a tax rate of approximately 31.5 percent"))
    s = ("the company reaffirmed its confidence in achieving 2009 organic net revenue growth of approximately 3 percent and diluted EPS of $1.88 per "
         "share.")
    G("fy_org", "Q1 FY09", 2009, s, org_pct=[3, 3])
    G("eps", "Q1 FY09", 2009, s, eps_guide=[1.88, 1.88])
    G("fy_org", "Q2 FY09", 2009, "The company’s outlook for 2009 organic net revenue growth of approximately 3 percent and a 31.5 percent full-year "
      "effective tax rate remain unchanged.", org_pct=[3, 3])
    G("eps_bound", "Q2 FY09", 2009, "Kraft Foods increased its guidance for 2009 diluted earnings per share to at least $1.93 versus the prior "
      "expectation of $1.88.", why=BOUND, level=1.93)
    G("fy_org", "Q3 FY09", 2009, "The company also revised its forecast for 2009 organic net revenue growth to be approximately 2 percent versus a prior "
      "expectation of approximately 3 percent.", org_pct=[2, 2])
    G("eps_bound", "Q3 FY09", 2009, "Kraft Foods increased its guidance for 2009 diluted earnings per share to at least $1.97 versus the previous "
      "expectation of at least $1.93.", why=BOUND, level=1.97)
    guides.sort(key=lambda g: g["published"])       # stable: filing order within a day

    # ── dividends (the first filing read that states the rate) and the listing ──
    dividends = []
    for acc, pub, filed, rate, quote, lab in [
            ("0001193125-07-233672", "2007-11-02", "accepted 2007-11-02 14:45 ET, during the session", 0.27,
             "In the third quarter of 2007, our Board of Directors approved an 8.0% increase in the current quarterly dividend rate to $0.27 per share on "
             "our Common Stock.", "Q3 FY07"),
            ("0001193125-08-221342", "2008-10-31", "accepted 2008-10-31 13:57 ET, during the session", 0.29,
             "In the third quarter of 2008, our Board of Directors approved a 7.4% increase in the current quarterly dividend rate to $0.29 per share",
             "Q3 FY08")]:
        s_ = add_source(("10-Q", lab), pub, filed, f"Kraft Foods Inc. {lab} 10-Q", acc, f"the quarterly dividend rate, ${rate}")
        dividends.append({"published": pub, "source": s_, "quarterly": rate, "quote": F(acc, "10-Q__*.rows.txt").quote(quote),
                          "note": f"${rate:.2f} a quarter ({lab} 10-Q)"})
    relf["Q2 FY07"].quote("(NYSE: KFT)")
    K[2006].quote("Class A Common Stock, no par value | New York Stock Exchange")
    listings = [{"published": "2007-03-01", "effective": "2001-06-13", "source": sid[("10-K", 2006)], "exchange": "NYSE", "symbol": "KFT",
                 "note": "the New York Stock Exchange (the FY2006 10-K's cover); first trading day 2001-06-13"}]

    # ── the one-off tests (the AAPL FY2002 test and its mirror), on the items the filings list, before tax against pre-tax earnings ──
    k6, k8 = K[2006], K[2008]
    ln6, v6 = k6.row(r"^Asset impairment and exit costs \| 1,002 \| 479 \| 603$")
    ln8, v8 = k8.row(r"^Asset impairment and exit costs \| 1,024 \| 440 \| 999$")
    one_off = {"rows": [ln6, ln8], "tests": {}}
    for y, c, e in [(2004, v6[2], S[2006]["ebt"][1][2004]), (2005, v6[1], S[2006]["ebt"][1][2005]), (2006, v6[0], S[2006]["ebt"][1][2006]),
                    (2007, v8[1], S[2008]["ebt"][1][2007]), (2008, v8[0], S[2008]["ebt"][1][2008])]:
        assert c < e, (y, c, e)            # reported earnings are over half the earnings without the charges: the year stays
        one_off["tests"][str(y)] = {"charges_m": c, "pretax_m": e, "share": round(c / e, 3)}

    facts = {
        "_doc": "Dated facts for the MDLZ retrospective series (Kraft Foods Inc., NYSE: KFT, in 2008-2009), generated by "
                "retro/generators/mdlz/gen_mdlz.py from the filings; do not edit by hand. Every value has a source and the date it became public.",
        "ticker": "MDLZ", "cik": 1103982, "sources": sources, "splits": [], "distributions": [], "company_names": [], "listings": listings,
        "rule_t": rule_t, "history_vintages": vintages, "restatements": restatements, "prints": prints, "guides": guides, "dividends": dividends,
        "events": [], "one_off_tests": one_off}
    with open(a.out, "w", encoding="utf-8") as fh:
        json.dump(facts, fh, ensure_ascii=False, indent=1)
        fh.write("\n")
    with open(os.path.join(a.filings, "checklist_mdlz.json"), "w", encoding="utf-8") as fh:
        json.dump(CHECK, fh, ensure_ascii=False, indent=1)
    print(f"{a.out}: {len(sources)} sources, {len(prints)} prints, {len(vintages)} vintages, {len(restatements)} restatements, {len(guides)} guides; "
          f"{sum(map(len, CHECK.values()))} strings to check")
    for k, r in rule_t.items():
        print(k, r["values"], r["thresholds"])


if __name__ == "__main__":
    main()
