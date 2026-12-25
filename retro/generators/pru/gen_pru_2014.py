#!/usr/bin/env python3
"""
Extend retro/facts/PRU.json to 2014-2017 from Prudential Financial, Inc.'s own SEC filings (CIK 1137774).

    python3 -I retro/generators/pru/gen_pru_2014.py --filings <dir> [--out retro/facts/PRU.json]

It first runs gen_pru_2010.py (2008-2013), requires that sheet byte for byte (SHA-256 below), and only appends to its lists. Downloads: those of
the docstrings of gen_pru.py and gen_pru_2010.py, then

    python3 retro/tools/edgar.py fetch 1137774 <dir> --from 2014-01-01 --to 2017-12-31 --forms 10-K 10-K/A 10-Q 10-Q/A
    python3 retro/tools/edgar.py fetch 1137774 <dir> --from 2014-01-01 --to 2017-12-31 --forms 8-K 8-K/A

Every figure is read from its own labelled row; rates and ratios are computed here and again by the builder; every row and quotation is
asserted in its filing and written to <dir>/checklist_pru.json (all ranges). No filing accepted after 2017-12-31 is opened.

What the range adds to the rules of gen_pru.py and gen_pru_2010.py (retro/README.md, "PRU 2014-2017"; decided before any model of the range was
built or scored):
  - FY2013 is a loss, $(1.57) a share, and out from its 10-K. The company's adjusted figure is a profit, but it leaves out realized gains and
    losses and currency marks, which recur (the FY2008 reading). FY2012, $1.01 as the FY2013 10-K revises it, stands until the FY2014 10-K;
  - the Class B Stock was bought back on 2015-01-02. The Common Stock reflects the Financial Services Businesses to the end of 2014 and the whole
    company from 2015. No filing recasts an earlier year's EPS. From the first quarter of 2015 the statement read is the consolidated one, with
    both years of each comparison whole; the year-ago EPS and book value a share stay those of the former businesses, as the filings print them;
  - annual revenue comes from the latest filing that reports the year: the combining statement (two years) to the FY2014 10-K, and the selected data
    (five years, the whole company) from the FY2015 10-K;
  - a quarter still counts from its 10-Q or 10-K: no release gives policyholders' benefits on the statement's basis.
"""
import argparse
import hashlib
import json
import os
import re
import sys
import tempfile
from datetime import datetime, timedelta
from zoneinfo import ZoneInfo

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import gen_pru as G  # noqa: E402
import gen_pru_2010 as P  # noqa: E402
from gen_pru import M, US, derived, pct, r1  # noqa: E402

BASE_SHA = "870d74de8def4ed350078f8ec23374f551d3be93d265705efe44b6f14c3d6abc"      # the 2008-2013 sheet
CLOSED = {"2014-01-20", "2014-02-17", "2014-04-18", "2014-05-26", "2014-07-04", "2014-09-01", "2014-11-27", "2014-12-25", "2015-01-01", "2015-01-19", "2015-02-16", "2015-04-03",
          "2015-05-25", "2015-07-03", "2015-09-07", "2015-11-26", "2015-12-25", "2016-01-01", "2016-01-18", "2016-02-15", "2016-03-25", "2016-05-30", "2016-07-04", "2016-09-05",
          "2016-11-24", "2016-12-26", "2017-01-02", "2017-01-16", "2017-02-20", "2017-04-14", "2017-05-29", "2017-07-04", "2017-09-04", "2017-11-23", "2017-12-25"}
REL, TENQ, EPSB, XB = G.REL.replace("99.0", "99.1"), G.TENQ, G.EPSB, P.XB
STMT = lambda q: ("the {} print: the statement of the Financial Services Businesses" if q.endswith(("2013", "2014")) else "the {} print: the statement of operations").format(q)
TK = "Prudential Financial FY{} 10-K"
r_ = lambda q, acc: (acc, "eightk", "EX-99.1__*", REL.format(q), EPSB.format(q))
q_ = lambda q, acc: (acc, "tenq", "10-Q__*", TENQ.format(q), STMT(q))
x_ = lambda acc, d, item, sup: (acc, "eightk", "8-K__*", XB.format(d, item), sup)
# id: (accession, folder, main-document glob, title, what it supports); the dates come from the acceptance times in <dir>/allrows.json
NEW = {
    "PR95": r_("Q4 2013", "0001193125-14-036884"),
    "PR96": ("0001193125-14-073074", "tenk", "10-K__*", TK.format(2013), "2009-2013 EPS, 2012-2013 revenue, the 2011-2013 diluted share counts, the business, the quarterly dividend of $0.53; the Q4 2013 print"),
    "PR97": r_("Q1 2014", "0001193125-14-187476"),
    "PR98": q_("Q1 2014", "0001193125-14-189986"),
    "PR99": x_("0001193125-14-232088", "2014-06-10", "Item 8.01", "the share repurchase programme of June 2014"),
    "PR100": r_("Q2 2014", "0001193125-14-298272"),
    "PR101": q_("Q2 2014", "0001193125-14-300765"),
    "PR102": x_("0001193125-14-385391", "2014-10-28", "Item 8.01", "an interest in AFP Habitat to be acquired"),
    "PR103": r_("Q3 2014", "0001193125-14-398521"),
    "PR104": q_("Q3 2014", "0001193125-14-401146"),
    "PR105": x_("0001193125-14-430966", "2014-12-02", "Item 8.01", "the Class B Stock to be repurchased"),
    "PR106": x_("0001193125-14-439711", "2014-12-11", "Item 7.01", "the 2015 outlook (display only)"),
    "PR107": x_("0001193125-15-000594", "2015-01-02", "Item 8.01", "the Class B Stock repurchased and cancelled"),
    "PR108": r_("Q4 2014", "0001193125-15-033701"),
    "PR109": ("0001193125-15-056366", "tenk", "10-K__*", TK.format(2014), "2010-2014 EPS, 2013-2014 revenue, the 2012-2014 diluted share counts, the business, the quarterly dividend of $0.58; the Q4 2014 print"),
    "PR110": r_("Q1 2015", "0001193125-15-174562"),
    "PR111": q_("Q1 2015", "0001193125-15-177113"),
    "PR112": x_("0001193125-15-218065", "2015-06-09", "Item 8.01", "the share repurchase programme of June 2015"),
    "PR113": r_("Q2 2015", "0001193125-15-278696"),
    "PR114": q_("Q2 2015", "0001137774-15-000114"),
    "PR115": r_("Q3 2015", "0001193125-15-366166"),
    "PR116": q_("Q3 2015", "0001137774-15-000132"),
    "PR117": x_("0001193125-15-399684", "2015-12-10", "Items 7.01 and 8.01", "the 2016 outlook (display only); the share repurchase programme for 2016"),
    "PR118": r_("Q4 2015", "0001193125-16-457629"),
    "PR119": ("0001137774-16-000226", "tenk", "10-K__*", TK.format(2015), "2011-2015 EPS and revenue, the 2013-2015 diluted share counts, the business, the quarterly dividend of $0.70; the Q4 2015 print"),
    "PR120": x_("0001193125-16-490146", "2016-03-02", "Item 8.01", "the interest in AFP Habitat acquired"),
    "PR121": r_("Q1 2016", "0001193125-16-577688"),
    "PR122": q_("Q1 2016", "0001137774-16-000243"),
    "PR123": r_("Q2 2016", "0001193125-16-670153"),
    "PR124": x_("0001193125-16-670153", "2016-08-03", "Item 8.01", "the share repurchase programme for 2016 raised"),
    "PR125": q_("Q2 2016", "0001137774-16-000256"),
    "PR126": r_("Q3 2016", "0001193125-16-757063"),
    "PR127": q_("Q3 2016", "0001137774-16-000266"),
    "PR128": x_("0001193125-16-793941", "2016-12-15", "Items 7.01 and 8.01", "the 2017 outlook (display only); the share repurchase programme for 2017"),
    "PR129": r_("Q4 2016", "0001193125-17-034669"),
    "PR130": x_("0001193125-17-034669", "2017-02-08", "Item 7.01", "the quarterly dividend of $0.75"),
    "PR131": ("0001137774-17-000084", "tenk", "10-K__*", TK.format(2016), "2012-2016 EPS and revenue, the 2014-2016 diluted share counts, the business; the Q4 2016 print"),
    "PR132": r_("Q1 2017", "0001193125-17-156284"),
    "PR133": q_("Q1 2017", "0001137774-17-000092"),
    "PR134": r_("Q2 2017", "0001193125-17-245829"),
    "PR135": q_("Q2 2017", "0001137774-17-000104"),
    "PR136": r_("Q3 2017", "0001193125-17-329441"),
    "PR137": q_("Q3 2017", "0001137774-17-000119"),
    "PR138": x_("0001193125-17-368947", "2017-12-14", "Items 7.01 and 8.01", "the 2018 outlook (display only); the share repurchase programme for 2018"),
}
SESSION = {"PR106", "PR117", "PR128", "PR138"}        # accepted while the market was open: public before that day's close
TENK = {"PR96": 2013, "PR109": 2014, "PR119": 2015, "PR131": 2016}
WHOLE = 2015                                           # the first year in which the Common Stock reflects the whole company
AMF = "Asset management and service fees"
LINES = {"prem": "Premiums", "fees": "Policy charges and fee income", "nii": "Net investment income", "gains": r"Total realized investment gains \(losses\), net",
         "rev": "Total revenues", "ben": "Policyholders’ benefits", "exp": "Total benefits and expenses",
         "pre": r"INCOME \(LOSS\) (FROM CONTINUING OPERATIONS )?BEFORE INCOME TAXES AND EQUITY", "tax": r"(Total income|Income) tax"}
KEYS = ("prem", "fees", "nii", "gains", "other", "rev", "ben", "pre")


def statement(f, title, whole, years, at=0, n=2):
    """A statement of operations with this period line: {line: [the year, a year before]}, the rows used and the consolidated revenues. To 2014 the
    supplemental combining statement (columns Financial Services Businesses, Closed Block Business, Consolidated, for each period); from 2015 the
    consolidated one, whose n columns hold the year and the year before from column `at` on."""
    name = r"(Unaudited Interim )?" + ("Consolidated" if whole else "Supplemental Combining") + " Statements of Operations$"
    i = next(k for k, x in enumerate(f.lines) if x.startswith(title) and re.match(name, f.lines[k - 1]))
    head = " ".join(f.lines[i + 1:i + 5])
    assert f"{years[0]} | {years[1]}" in head and whole != bool(re.search(r"Financial ?Services ?Businesses \| Closed ?Block ?Business \| Consolidated", head)), (f.sid, title, head)
    f.quote(f.lines[i])
    get = lambda lab: f.row(lab, n if whole else 6, i, i + 40)
    pick = (lambda x: [x[at], x[at + 1]]) if whole else (lambda x: [x[0], x[3]])
    v, rows, cons = {}, [f.lines[i]], None
    for k, lab in LINES.items():
        r, x = get(lab)
        if not whole:
            assert all(abs(x[a] + x[a + 1] - x[a + 2]) <= 1 for a in (0, 3)), (f.sid, title, k, "the two businesses do not add up")
        v[k] = pick(x)
        rows.append(r)
        if k == "rev":
            cons = v[k] if whole else [x[2], x[5]]
    other = [get("Asset management fees and other income")] if any(x.startswith("Asset management fees and other") for x in f.lines[i:i + 20]) else [get(AMF), get("Other income")]
    v["other"] = [sum(pick(x)[a] for _, x in other) for a in (0, 1)]
    rows += [r for r, _ in other]
    for a in (0, 1):
        assert abs(sum(v[k][a] for k in ("prem", "fees", "nii", "gains", "other")) - v["rev"][a]) <= 1, (f.sid, title, "revenue components")
        assert abs(v["rev"][a] - v["exp"][a] - v["pre"][a]) <= 1, (f.sid, title, "revenues less expenses")
    return {"v": v, "rows": rows, "cons": cons}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--filings", required=True)
    ap.add_argument("--out", default=os.path.join(HERE, "..", "..", "facts", "PRU.json"))
    a = ap.parse_args()

    # ── the 2008-2013 sheet, unchanged ──
    fd, tmp = tempfile.mkstemp(suffix=".json")
    os.close(fd)
    argv, sys.argv = sys.argv, ["gen_pru_2010.py", "--filings", a.filings, "--out", tmp]
    P.main()
    sys.argv = argv
    raw0 = open(tmp, "rb").read()
    os.remove(tmp)
    assert hashlib.sha256(raw0).hexdigest() == BASE_SHA, "the 2008-2013 facts must stay as built"
    facts, base = json.loads(raw0), json.loads(raw0)

    # ── dates from the acceptance times ──
    acc_t = {x[3]: x[1] for x in json.load(open(os.path.join(a.filings, "allrows.json")))}

    def dated(sid, acc):
        t = datetime.fromisoformat(acc_t[acc].replace("Z", "+00:00")).astimezone(ZoneInfo("America/New_York"))
        stamp, day, hour = t.strftime("%Y-%m-%d %H:%M"), t.date(), t.hour + t.minute / 60
        assert day.year <= 2017 and day.weekday() < 5 and (9.5 <= hour < 16) == (sid in SESSION), (sid, stamp, "filed during market hours or on a weekend: decide its date")
        if sid in SESSION:
            return day.isoformat(), G.DURING.format(stamp)
        assert hour >= 16, (sid, stamp)
        while True:
            day += timedelta(days=1)
            if day.weekday() < 5 and day.isoformat() not in CLOSED:
                return day.isoformat(), G.AFTER.format(stamp)

    for sid, (acc, sub, pat, title, sup) in NEW.items():
        G.SRC[sid] = (acc, sub, pat, *dated(sid, acc), title, sup)
        facts["sources"][sid] = {"published": G.SRC[sid][3], "filed": G.SRC[sid][4], "title": title, "url": G.URL.format(nodash=acc.replace("-", ""), acc=acc), "supports": sup}
    F = {sid: G.Filing(a.filings, sid) for sid in ("PR93", "PR94", *NEW)}
    pub = lambda sid: G.SRC[sid][3]
    assert [pub(s) for s in G.SRC] == sorted(pub(s) for s in G.SRC), "source ids follow publication order"
    Q = lambda sid, s: "'" + F[sid].quote(s) + "'"
    day = lambda sid: G.SRC[sid][4].split()[1]          # the day the filing was accepted
    FILED = {s: f"FY{y} 10-K" for s, y in TENK.items()}

    # ── the annual statements, the five-year selected data and the note on earnings per share ──
    Y, EPS, REV5, SH = {}, {}, {}, {}
    for sid, y in TENK.items():
        f, whole = F[sid], y >= WHOLE
        Y[sid] = statement(f, f"Years Ended December 31, {y}, {y - 1} and {y - 2}" if whole else f"Years Ended December 31, {y} and {y - 1}", whole, (y, y - 1), n=3 if whole else 2)
        i = next(k for k, x in enumerate(f.lines) if x.startswith("Income Statement Data"))
        assert any(x.startswith(" | ".join(str(y - k) for k in range(5))) for x in f.lines[i - 4:i]), (sid, "years of the table")
        j = next(k for k in range(i, i + 60) if f.lines[k].startswith("Diluted earnings per share—Common Stock"))
        row, v = f.row(r"Income \(loss\) from continuing operations attributable to", 5, j, j + 3)
        EPS[sid] = {"v": dict(zip(range(y, y - 5, -1), v)), "row": row}
        if whole:
            row, v = f.row("Total revenues", 5, i, i + 15)
            assert v[:2] == Y[sid]["v"]["rev"]
            REV5[sid] = {"v": dict(zip(range(y, y - 5, -1), v)), "row": row}
        if y == 2013:                                   # the 10-K/A of 2014-06-04 corrects three columns of the balance sheet data: the income data are the same
            G.SRC["PR96A"] = ("0001193125-14-225681", "tenk", "10-K_A__*")
            g = G.Filing(a.filings, "PR96A")
            del G.SRC["PR96A"]
            ln = next(x for x in g.lines[next(k for k, x in enumerate(g.lines) if x.startswith("Diluted earnings per share")):] if x.startswith("Income (loss) from continuing operations"))
            assert [G.num(c) for c in ln.split("|")[1:]] == list(EPS[sid]["v"].values())
        k = next(k for k, x in enumerate(f.lines) if re.match(r"Diluted earnings per share ?(\(1\))?(\(2\))?$", x.strip()))
        got = []
        if whole:                                       # the whole company's years, then the former Financial Services Businesses' in a table of their own
            m = y - WHOLE + 1
            got = [f.row(r"Income \(loss\) from continuing operations attributable to Prudential Financial available", 3 * m, k, k + 4)]
            k = next(j for j in range(k + 4, len(f.lines)) if re.match(r"Diluted earnings per share ?(\(1\))?$", f.lines[j].strip()))
            got.append(f.row(r"Income \(loss\) from continuing operations attributable to the Financial Services Businesses available", 3 * (3 - m), k, k + 4))
        else:
            got = [f.row(r"Income \(loss\) from continuing operations attributable to the Financial Services Businesses available", 9, k, k + 4)]
        yy = y
        for row, v in got:
            for z in range(0, len(v), 3):
                assert v[z + 2] == EPS[sid]["v"][yy], (sid, yy, "the note's EPS against the selected data")
                SH[(sid, yy)] = (v[z + 1], row)
                yy -= 1
        assert yy == y - 3

    # ── the vintages: each year from the latest filing that reports it, ten fiscal years to the latest ──
    v12 = base["history_vintages"][-1]
    lead = "Prudential Financial, Inc., a financial services leader with approximately ${} trillion of assets under management as of December 31, {}, has operations in the United States, Asia, Europe and Latin America."
    comp = "In each of our businesses we face intense competition"
    AUM = {"PR96": "1.107", "PR109": "1.176", "PR119": "1.184", "PR131": "1.264"}
    # the word appears in the 10-Ks only for a bank capital buffer and for industry sectors of the bond portfolio
    CYC = re.compile(r"(counter-?|non-|consumer |Consumer Non-)cyclical|cyclical sectors|energy sector and extractive enterprises, which are historically cyclical", re.I)
    climate = "climate change regulation may affect the prospects of companies and other entities whose securities we hold"
    why, themes, cloud = {}, {}, {}
    for sid, y in TENK.items():
        f = F[sid]
        q = f.quote(lead.format(AUM[sid], y))
        f.quote(comp)
        left = [m.start() for m in re.finditer("cyclical", f.flat, re.I) if not CYC.search(f.flat[max(0, m.start() - 70):m.end() + 9])]
        assert not left, (sid, "the filing calls something cyclical: read it", [f.flat[k - 80:k + 40] for k in left])
        why[sid] = f"'{q}' ({FILED[sid]}); '{comp}' (Item 1); the filing calls neither the company nor its business cyclical, so DURABLE (label only)"
        for w in (r"\bcloud", r"e-commerce|electronic commerce|online (retail|shop|sales)|internet retail", r"\bstreaming|cord-cutting|pay[- ]tv|television"):
            assert not re.search(w, f.flat, re.I), (sid, w)
        cloud[sid] = f"the {FILED[sid]} does not mention cloud computing"
        themes[sid] = {"ECOMMERCE": f"the {FILED[sid]} does not mention e-commerce or online retail"}
        if y >= 2014:
            themes[sid].update(STREAMING=f"the {FILED[sid]} does not mention streaming or television",
                               ENERGY_TRANSITION=f"the {FILED[sid]} names climate change regulation as a risk to what it invests in ('{f.quote(climate)}'), not to what it sells")
    head = v12["normalization"].split("; 2008-2012 from")[0]
    old = "the Common Stock reflects the Financial Services Businesses."
    assert head != v12["normalization"] and head.count(old) == 1
    HEAD = {"PR96": head, "PR109": head.replace(old, "the Common Stock reflected the Financial Services Businesses until the Class B Stock was bought back on January 2, 2015."),
            **dict.fromkeys(("PR119", "PR131"), head.replace(old, "the Common Stock reflected the Financial Services Businesses to the end of 2014 and reflects the whole company from 2015; no filing recasts the earlier years' EPS."))}
    K0 = {**{s: v for s, v in {"PR14": "FY2007 10-K", "PR26": "FY2008 10-K", "PR41": "FY2009 10-K", "PR56": "FY2010 10-K", "PR70": "FY2011 10-K", "PR84": "FY2012 10-K"}.items()}, **FILED}

    def spans(src):
        """'2009-2013 from the FY2013 10-K, 2008 from ...', newest first."""
        out = []
        for y in sorted(src, reverse=True):
            if out and out[-1][0] == src[y]:
                out[-1][1] = y
            else:
                out.append([src[y], y, y])
        return ", ".join((f"{lo}" if lo == hi else f"{lo}-{hi}") + f" from the {K0[s]}" for s, lo, hi in out)

    ltc = F["PR96"].quote("This includes the absence of a $698 million net charge in 2012 associated with long-term care products")
    rev_ = F["PR96"].quote("reflecting updates to the estimated profitability of our businesses primarily driven by the impact of our annual reviews and updates of assumptions performed in the third quarter of each year")
    aoi13 = F["PR95"].row("Financial Services Businesses after-tax adjusted operating income", 4, next(k for k, x in enumerate(F["PR95"].lines) if x.startswith("Earnings per share of Common Stock (diluted)")))
    assert aoi13[1][2] == 9.67
    kept12 = (f"FY2012's $1.01 stays at GAAP: its largest listed charge, for long-term care ('{ltc}'), is in a line '{rev_}', which recurs, as do the currency and derivative marks")
    NORM = {"PR96": f"; {kept12}; FY2013 is a loss on this basis, and the company's adjusted $9.67 for it leaves out realized losses and currency marks, which recur, so the year has no P/E",
            "PR109": "; FY2012's $1.01 and FY2014's $3.20 stay at GAAP: assumption reviews and derivative and currency marks recur, and no listed one-off comes near either year's income",
            "PR119": "; the years kept from FY2012 on stay at GAAP: assumption reviews and derivative and currency marks recur, and no listed one-off comes near their income",
            "PR131": "; the years kept from FY2012 on stay at GAAP: assumption reviews and derivative and currency marks recur, and no listed one-off comes near their income"}

    def vintage(sid, bvps):
        y, p, lbl, doc = TENK[sid], facts["history_vintages"][-1], f"FY{TENK[sid] % 100:02d}", FILED[sid]
        t, whole, years = Y[sid]["v"], y >= WHOLE, [str(k) for k in range(max(2002, y - 9), y + 1)]
        eps, src, out = {}, {}, {}
        for k in years:
            x = EPS[sid]["v"].get(int(k))
            src[k] = sid if x is not None else p["eps_sources"][k]
            if k == "2009":
                out[k] = p["eps_excluded"][k] + (f", ${x:.2f} in the {doc}" if x is not None else "")
            elif x is not None and x < 0:
                assert k == "2013"
                out[k] = f"a loss, $({-x:.2f}) a share from continuing operations ({doc})"
            elif x is not None:
                eps[k] = x
            elif k in p["eps_excluded"]:
                out[k] = p["eps_excluded"][k]
            else:
                eps[k] = p["eps_normalized"][k]
        R = {str(k): x for k, x in REV5[sid]["v"].items()} if whole else {str(y - k): t["rev"][k] for k in (0, 1)}
        S = {str(k): x for (s, k), x in SH.items() if s == sid}
        pf = [t["prem"][k] + t["fees"][k] for k in (0, 1)]
        who = "the whole company" if whole else "Financial Services Businesses"
        note = f"{lbl} income (loss) from continuing operations before income taxes and equity in earnings of operating joint ventures {M(t['pre'][0])} / total revenues {M(t['rev'][0])}, {who} ({doc})"
        margin = round(t["pre"][0] / t["rev"][0] * 100, 2)
        v = {"published": pub(sid), "sources": [sid], "company": "Prudential Financial, Inc.", "exchange": "NYSE", "fy_label": lbl,
             "eps_normalized": eps, "eps_sources": src, "eps_excluded": out, "eps_first_excluded": {},
             "revenue_usd_b": {k: round(R[k] / 1000, 3) if k in R else p["revenue_usd_b"][k] for k in years}, "revenue_sources": {k: sid if k in R else p["revenue_sources"][k] for k in years},
             "diluted_shares_m": {k: S[k][0] if k in S else p["diluted_shares_m"][k] for k in years}, "shares_sources": {k: sid if k in S else p["shares_sources"][k] for k in years},
             "shares_rows": {k: S[k][1] if k in S else p["shares_rows"][k] for k in years}, "margin_signal_name": "Pre-tax margin change",
             "prev_fy_op_margin": margin, "prev_fy_op_margin_note": note, "prev_fy_pretax_margin": margin, "prev_fy_pretax_margin_note": note,
             "prev_fy_benefit_ratio": round(t["ben"][0] / pf[0] * 100, 1), "prev_fy_sales_growth": r1(pct(t["rev"][1], t["rev"][0])), "prev_fy_pf_growth": r1(pct(pf[1], pf[0])),
             "tax_rate": round(t["tax"][0] / t["pre"][0], 4), "tax_note": f"{lbl} income tax {M(t['tax'][0])} on pre-tax {M(t['pre'][0])} ({doc})",
             "pe_window_start": "2002-01-01", "fiscal_year": "years ended December 31", "rows": [EPS[sid]["row"]] + ([REV5[sid]["row"]] if whole else []) + Y[sid]["rows"]}
        v["groups"] = [[n, round(t[k][0] / 1000, 3), r1(pct(t[k][1], t[k][0])) if min(t[k]) > 0 else None] for k, n in
                       (("prem", "Premiums"), ("fees", "Policy charges and fees"), ("nii", "Net investment income"), ("other", "Asset mgmt fees and other"), ("gains", "Realized investment gains"))]
        assert abs(sum(g[1] for g in v["groups"]) - t["rev"][0] / 1000) < 0.003 and min(v["diluted_shares_m"].values()) > 400
        v.update(groups_basis=f"{lbl} total revenues by line ({lbl} growth)", business_line=v12["business_line"], kind="DURABLE", why=why[sid],
                 normalization=f"{HEAD[sid]}; {spans(src)}; years before 2008 are not restated for the accounting of acquisition costs, a seam{NORM[sid]}", book_value_ps=bvps, cloud_note=cloud[sid], theme_notes=themes[sid])
        if whole:
            first = min(k for k, s in v["revenue_sources"].items() if s in REV5)
            v["revenue_basis"] = f"total revenues, USD bn: the whole company from {first}, the Financial Services Businesses to {int(first) - 1}"
        return v

    # ── the prints: the statement from the 10-Q or 10-K, per-share figures from the results release before it ──
    prints, releases = facts["prints"], facts["releases"]
    ORD = {1: "Three Months Ended March 31, {} and {}", 2: "Three {}Months Ended June 30, {} and {}", 3: "Three {}Months Ended September 30, {} and {}"}
    NINE = {2013: statement(F["PR94"], "Nine Months Ended September 30, 2013 and 2012", False, (2013, 2012))}
    GAPS = {}

    def add(q, y, rel, doc, next_print, note=""):
        g, what, whole = F[doc], "10-K" if q == 4 else "10-Q", y >= WHOLE
        if q < 4:
            if not whole:
                c = statement(g, f"Three Months Ended {['March 31', 'June 30', 'September 30'][q - 1]}, {y} and {y - 1}", False, (y, y - 1))
                if q == 3:
                    NINE[y] = statement(g, f"Nine Months Ended September 30, {y} and {y - 1}", False, (y, y - 1))
            else:
                title = ORD[q].format(*([] if q == 1 else ["and Six " if q == 2 else "and Nine "]), y, y - 1)
                c = statement(g, title, True, (y, y - 1), n=2 if q == 1 else 4)
                if q == 3:
                    NINE[y] = statement(g, title, True, (y, y - 1), at=2, n=4)
            v, rows, how = c["v"], c["rows"], "the 10-Q's " + ("statement of operations" if whole else "combining statement")
        else:                                              # the year less the nine months, both columns; the consolidated quarter is the check
            n, t = NINE[y], Y[doc]
            v = {k: [t["v"][k][i] - n["v"][k][i] for i in (0, 1)] for k in KEYS}
            rows, how = t["rows"] + n["rows"], "the 10-K's year less the third quarter 10-Q's nine months"
            i = max(k for k, x in enumerate(g.lines) if x.startswith("The unaudited quarterly results of operations for the years ended"))
            gaps = []
            for col, yy in ((0, y), (1, y - 1)):
                j = next(k for k in range(i, i + 45) if g.lines[k].strip() == str(yy))
                qr = g.row("Total revenues", 4, j)
                gaps.append(t["cons"][col] - n["cons"][col] - qr[1][3])
                rows.append(qr[0])
            GAPS[y] = gaps
        f = F[rel]
        i = next(k for k, x in enumerate(f.lines) if x.startswith("Earnings per share of Common Stock (diluted)"))
        n_ = 2 if q == 1 else 4
        PFI = r"attributable to Prudential Financial, Inc"
        ni = f.row(r"Net income (\(loss\) )?(of Financial Services Businesses )?" + PFI, n_, i)
        disc = y < 2017                                     # from 2017 the release has no line for discontinued operations: net income is the figure
        if disc:
            eps = f.row(r"(Income|Income \(loss\)) from continuing operations \(after-tax\) (of Financial Services Businesses )?" + PFI, n_, i)
        else:
            assert not any(re.search("discontinued operations", x) for x in f.lines[i:i + 12])
            eps = ni
        op = f.row(r"(Financial Services Businesses a|A)fter-tax adjusted operating income", 2, i)
        sh = f.row(r"Weighted average number of outstanding Common shares \(diluted", 2, i)
        k = next(k for k in range(i, len(f.lines)) if re.match(r"Total (attributed )?equity \||GAAP book value \(total PFI equity\)", f.lines[k]))
        eq = f.row(r"(Total (attributed )?equity|GAAP book value \(total PFI equity\))", 2, k)
        bv1 = f.row(r"(Per share of Common Stock ?[-—] ?diluted|GAAP book value per [Cc]ommon share ?- ?diluted)", 2, k)
        ex = next(k for k in range(i, len(f.lines)) if re.match(r"(Attributed equity|Equity) excluding accumulated other comprehensive income|GAAP book value excluding AOCI per share", f.lines[k]))
        bx = f.row(r"(Per share of Common Stock ?[-—] ?diluted|GAAP book value excluding AOCI per share)", 2, ex)
        prev_q = prints[-1]["raw"]["revenue_m"]
        if (q, y) == (1, WHOLE):                            # the quarter before, for the whole company
            prev_q = Y["PR109"]["cons"][0] - NINE[2014]["cons"][0]
            assert prev_q == 15725
        raw = {"revenue_m": v["rev"][0], "revenue_prior_m": v["rev"][1], "revenue_prev_q_m": prev_q,
               "premiums_m": v["prem"][0], "premiums_prior_m": v["prem"][1], "fees_m": v["fees"][0], "fees_prior_m": v["fees"][1], "nii_m": v["nii"][0], "nii_prior_m": v["nii"][1],
               "other_m": v["other"][0], "other_prior_m": v["other"][1], "benefits_m": v["ben"][0], "benefits_prior_m": v["ben"][1], "pretax_m": v["pre"][0], "pretax_prior_m": v["pre"][1],
               "bvps": bv1[1][0], "bvps_prior": bv1[1][1]}
        d = derived(raw)
        if q == 4:
            assert eps[1][2] == EPS[doc]["v"][y], (y, "the release's EPS for the year against the 10-K")
            if any(GAPS[y]):
                assert y == 2013
                note += (f"; the 10-K gives 2013 and 2012 on a new accounting for performance fees and the 10-Q's nine months are on the old one, so this subtraction gives consolidated revenues {M(abs(GAPS[y][0]))} "
                         f"{'above' if GAPS[y][0] > 0 else 'below'} the 10-K's own quarterly figure, and {M(abs(GAPS[y][1]))} {'above' if GAPS[y][1] > 0 else 'below'} it for the year before")
        sg = lambda x: "n/r" if x is None else f"{x:+.1f}%"
        eps_text = (f"quarter income (loss) from continuing operations per diluted share of Common Stock {US(eps[1][0])} vs {US(eps[1][1])}, net income (loss) {US(ni[1][0])} vs {US(ni[1][1])}" if disc else
                    f"quarter net income per diluted share of Common Stock {US(eps[1][0])} vs {US(eps[1][1])}, with no discontinued operations")
        p = {"quarter": f"Q{q} {y}", "fy": y, "q": q, "published": pub(doc), "source": doc, "extra_sources": [rel], "release": pub(doc), "release_time": G.SRC[doc][4], "raw": raw, **d,
             "bvps_now": raw["bvps"], "eps_q": eps[1][0], "eps_q_prior": eps[1][1], "op_eps_q": op[1][0], "op_eps_q_prior": op[1][1], "diluted_shares_m": sh[1][0],
             "next_print": next_print,
             "sales_note": f"total revenues {'' if whole else 'of the Financial Services Businesses '}{M(raw['revenue_m'])} vs {M(raw['revenue_prior_m'])} a year earlier ({sg(d['sales_pct'])}; {'the whole company, ' if whole else ''}{how}), realized investment gains (losses) of {M(v['gains'][0])} vs {M(v['gains'][1])} in",
             "pf_note": f"premiums and policy charges {M(raw['premiums_m'] + raw['fees_m'])} ({sg(d['pf_pct'])}), premiums alone {M(raw['premiums_m'])} ({sg(d['prem_pct'])}); net investment income {M(raw['nii_m'])} ({sg(d['nii_pct'])}); "
                        f"asset management fees and other income {M(raw['other_m'])} vs {M(raw['other_prior_m'])}; policyholders' benefits {M(raw['benefits_m'])}, {d['ben']:.1f}% of premiums and policy charges",
             "eps_note": f"{eps_text}; on the company's adjusted operating basis {US(op[1][0])} vs {US(op[1][1])}; "
                         f"pre-tax income (loss) from continuing operations {M(raw['pretax_m'])} vs {M(raw['pretax_prior_m'])}",
             "shares_note": f"{sh[1][0]:,.1f}M average diluted shares in the quarter; {'' if whole else 'attributed '}equity per diluted share {US(bv1[1][0])} vs {US(bv1[1][1])} a year earlier ({US(bx[1][0])} vs {US(bx[1][1])} without accumulated other comprehensive income)",
             "rows": list(dict.fromkeys(rows)) + list(dict.fromkeys([eps[0], ni[0], op[0], sh[0], eq[0], bv1[0], bx[0]]))}
        if note:
            p["note"] = note
        prints.append(p)
        year = f" and {US(eps[1][2])} for {y}" if q == 4 else ""
        gaap = (y, q) >= (2016, 2)                          # from then on the supplement (exhibit 99.2) reconciles revenues and expenses to GAAP, benefits in another line
        reason = ("its supplement gives revenue lines on the GAAP basis but not policyholders' benefits as the statement of operations has them" if gaap else
                  f"it prints the lines of the statement{'' if whole else ' of the Financial Services Businesses'} on the adjusted basis only")
        releases.append({"published": pub(rel), "source": rel, "quarter": p["quarter"], "tag": f"({p['quarter']} release public, its {what} not yet)",
                         "text": f"the release of {day(rel)} gives {p['quarter']} at {US(eps[1][0])} a share{' from continuing operations' if disc else ''}{year}; {reason}, so the "
                                 f"quarter{' and the year' if q == 4 else ''} count{'' if q == 4 else 's'} from the {what}",
                         "next": f"the {what} for {p['quarter']}, whose results release is public"})

    NEXT = {1: "Q2 {} earnings (early August)", 2: "Q3 {} earnings (early November)", 3: "Q4 {} earnings (early February)"}
    nx = lambda q, y: f"Q1 {y + 1} earnings (early May)" if q == 4 else NEXT[q].format(y)
    prt = "the year-ago quarter held about $32 billion of premiums from two pension risk transfers (" + \
          Q("PR96", "In 2012, we completed two significant non-participating group annuity pension risk transfer transactions for which the premiums associated with these transactions represented approximately 38% of Prudential Financial’s 2012 total consolidated revenue.") + ")"
    F["PR111"].quote("For the three months ended March 31, 2015, represents consolidated earnings per share of Common Stock. For the three months ended March 31, 2014, represents earnings of the Company’s former Financial Services Businesses")
    one = "the Class B Stock is gone since January 2, 2015, so both columns of the statement are the whole company; the year-ago EPS and equity per share are those of the former Financial Services Businesses"
    for q, y, rel, doc, note in ((4, 2013, "PR95", "PR96", prt), (1, 2014, "PR97", "PR98", ""), (2, 2014, "PR100", "PR101", ""), (3, 2014, "PR103", "PR104", ""), (4, 2014, "PR108", "PR109", ""),
                                 (1, 2015, "PR110", "PR111", one), (2, 2015, "PR113", "PR114", one), (3, 2015, "PR115", "PR116", one), (4, 2015, "PR118", "PR119", one),
                                 (1, 2016, "PR121", "PR122", ""), (2, 2016, "PR123", "PR125", ""), (3, 2016, "PR126", "PR127", ""), (4, 2016, "PR129", "PR131", ""),
                                 (1, 2017, "PR132", "PR133", ""), (2, 2017, "PR134", "PR135", ""), (3, 2017, "PR136", "PR137", "")):
        add(q, y, rel, doc, nx(q, y), note)
    bv = lambda y: next(p["bvps_now"] for p in prints if (p["q"], p["fy"]) == (4, y))
    for sid, y in TENK.items():
        facts["history_vintages"].append(vintage(sid, bv(y)))

    # ── guides: every one is on after-tax adjusted operating income, so all are text ──
    only = "a figure without realized investment gains and losses: display only"
    gd = lambda sid, fy, text: {"published": pub(sid), "source": sid, "fy": fy, "eps_lo": None, "eps_hi": None, "text": text}
    G_ = {"PR93": (2014, Q("PR93", "the Company will achieve Common Stock earnings per share in the range of $ 8.75 to $ 9.25 for 2014, based on after-tax adjusted operating income of the Financial Services Businesses"))}
    for s, y, r in (("PR106", 2015, "$9.60 to $10.10"), ("PR117", 2016, "$9.75 to $10.25"), ("PR128", 2017, "$10.15 to $10.65"), ("PR138", 2018, "$11.20 to $11.70")):
        G_[s] = (y, Q(s, f"the Company will achieve Common Stock earnings per share in the range of {r} for {y}, based on after-tax adjusted operating income"))
    tax = "; its tax rate " + Q("PR138", "does not reflect the potential impact from U.S. federal tax reform")
    ids = list(G_)
    for k, s in enumerate(ids[:-1]):
        y, n = G_[s][0], ids[k + 1]
        facts["guides"] += [gd(s, y, f"the 8-K of {day(s)} guides {y} on adjusted operating income only ({G_[s][1]}), {only}"),
                            gd(n, y, f"the 8-K of {day(s)} gave {y} on adjusted operating income only; the 8-K of {day(n)} gives {y + 1} on the same basis ({G_[n][1]}), {only}{tax if n == 'PR138' else ''}")]

    q4 = lambda sid, x, q: {"published": pub(sid), "annual": round(4 * x, 2), "source": sid, "note": f"${4 * x:.2f} a year, four times the quarterly ${x:.2f} ({q})"}
    facts["dividends"] += [
        q4("PR96", 0.53, Q("PR96", "On February 11, 2014, Prudential Financial’s Board of Directors declared a cash dividend of $0.53 per share of Common Stock.")),
        q4("PR109", 0.58, Q("PR109", "On February 10, 2015, Prudential Financial’s Board of Directors declared a cash dividend of $0.58 per share of Common Stock")),
        q4("PR119", 0.70, Q("PR119", "On February 9, 2016, Prudential Financial’s Board of Directors declared a cash dividend of $0.70 per share of Common Stock, payable on March 17, 2016.")),
        q4("PR130", 0.75, Q("PR130", "Today the Company announced the declaration of a quarterly dividend of $0.75 per share of Common Stock")),
    ]
    C = lambda sid, text, *qs: {"published": pub(sid), "source": sid, "text": text.format(*[Q(sid, q) for q in qs])}
    auth = "has authorized the repurchase of up to ${} billion of its outstanding Common Stock during the period from {}, {} through {}, {}."
    facts["capital"] += [
        C("PR99", "the Board {0}", auth.format("1.0", "July 1", 2014, "June 30", 2015)),
        C("PR102", "an interest in a Chilean pension manager to be bought: {0}", "The Company would expect to acquire indirectly between approximately 34 and 40 percent of AFP Habitat from ILC"),
        C("PR105", "the Class B Stock is to be bought back: {0}; {1}", "Prudential Financial will, subject to certain conditions, repurchase from the Class B Holders 2,000,000 shares of the Class B Stock, representing all of the outstanding shares of the Class B stock, for an aggregate cash purchase price of $650.8 million",
          "our future earnings per share of Common Stock will reflect the consolidated earnings of Prudential Financial"),
        C("PR107", "the company {0}", "completed the repurchase and cancellation of all of the outstanding shares of its Class B Stock"),
        C("PR112", "the Board {0}", auth.format("1.0", "July 1", 2015, "June 30", 2016)),
        C("PR117", "the Board {0}", auth.format("1.5", "January 1", 2016, "December 31", 2016)),
        C("PR120", "an interest in a Chilean pension manager is bought: {0}", "The Company indirectly acquired approximately 40 percent of AFP Habitat from ILC."),
        C("PR124", "the repurchase programme is raised: {0}", "the Company’s aggregate Common Stock share repurchase authorization for the full year 2016 is $2.0 billion"),
        C("PR128", "the Board {0}", auth.format("1.25", "January 1", 2017, "December 31", 2017)),
        C("PR138", "the Board {0}", auth.format("1.5", "January 1", 2018, "December 31", 2018)),
    ]
    facts["share_class"] = [{"published": pub("PR107"), "source": "PR107", "text": "one class of common stock from this filing on: the Common Stock no longer reflects a part of the company"}]
    facts["_doc"] = base["_doc"].replace("gen_pru.py and gen_pru_2010.py", "gen_pru.py, gen_pru_2010.py and gen_pru_2014.py")
    assert facts["_doc"] != base["_doc"]

    # ── the earlier facts are unchanged ──
    for k, x in base.items():
        if isinstance(x, list):
            assert facts[k][:len(x)] == x, (k, "an earlier fact changed")
        elif k == "sources":
            assert all(facts[k][s] == y for s, y in x.items())
        elif k != "_doc":
            assert facts[k] == x, k
    for k in ("history_vintages", "prints", "releases", "dividends", "capital"):
        assert [x["published"] for x in facts[k]] == sorted(x["published"] for x in facts[k]), (k, "publication order")
    json.dump(facts, open(a.out, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    json.dump(G.CHECK, open(os.path.join(a.filings, "checklist_pru.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print(f"{a.out}: " + ", ".join(f"{len(facts[k])} {k}" for k in ("history_vintages", "prints", "releases", "guides", "dividends", "capital", "sources")) + f"; {sum(map(len, G.CHECK.values()))} strings to verify")
    print("the fourth quarters against the 10-Ks' quarterly tables:", GAPS)
    for v in facts["history_vintages"][len(base["history_vintages"]):]:
        print(v["published"], v["fy_label"], v["eps_normalized"], list(v["eps_excluded"]), v["prev_fy_op_margin"], v["book_value_ps"], v["revenue_usd_b"], v["diluted_shares_m"])
    for p in prints[len(base["prints"]):]:
        print(p["quarter"], p["published"], *(p[k] for k in ("sales_pct", "seq_pct", "pf_pct", "ben_bp", "nii_pct", "bvps_pct", "pretax_margin_bp", "eps_q", "eps_q_prior", "op_eps_q", "bvps_now")))


if __name__ == "__main__":
    main()
