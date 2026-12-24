#!/usr/bin/env python3
"""Generate retro/facts/PANW.json (Palo Alto Networks, Inc., CIK 1327567, PANW) for the whole history, 2012-07-20 to 2026-12-18, from the filings.

The discipline of the other generators (retro/README.md, "PANW"): each figure from its own row by label, each quoted sentence asserted
present in its own filing, every derived figure (growth rate, margin, one-off test, rule-T value) computed here, never typed, and a verbatim
checklist written. The sheet holds: the prospectus, the FY2012 to FY2022 10-Ks and the Q4 releases that print their losses first (no date can
be built on them); the fourteen quarterly releases from Q4 FY2023, the first of which prints the first full year of positive earnings per
share; the FY2023 to FY2026 10-Ks; the two stock splits; the repurchase authorizations; the text notes; the filings' own words for the
durability and theme calls; and the rule-T values of the filings public on the first buildable date. Every quarter's revenue, operating income,
earnings per share and deferred revenue are asserted against that quarter's 10-Q. Run:

    python3 retro/tools/edgar.py index 1327567 <dir>
    python3 retro/tools/edgar.py fetch 1327567 <dir> --from 2012-07-01 --to 2026-12-20 --forms 8-K 8-K/A 10-Q 10-K 424B4
    python3 -I retro/generators/panw/gen_panw.py --filings <dir> [--out retro/facts/PANW.json]
    python3 -I retro/tools/verbatim.py <dir>/checklist_panw.json

A later range appends with its own gen_panw_<range>.py, asserting this sheet's facts unchanged.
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

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(os.path.dirname(HERE)))
_ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
_ap.add_argument("--filings", required=True, help="folder edgar.py wrote (allrows.json, tenk/, tenq/, eightk/, other/); outside the repo")
_ap.add_argument("--out", help="fact sheet to write (default retro/facts/PANW.json)")
_ap.add_argument("--checklist", help="verbatim checklist to write (default <filings>/checklist_panw.json)")
A = _ap.parse_args()
SP = os.path.abspath(A.filings)
sys.path.insert(0, os.path.join(REPO, "retro"))
import retro_tool  # noqa: E402

ET = ZoneInfo("America/New_York")
CUT = "2026-12-18"
CIK = 1327567
FILINGS = {r[3]: r for r in json.load(open(os.path.join(SP, "allrows.json")))}
chart = retro_tool.chart("^GSPC")
off = chart["meta"]["gmtoffset"]
TDAYS = sorted({dt.datetime.fromtimestamp(t + off, dt.timezone.utc).date().isoformat()
                for t, c in zip(chart["timestamp"], chart["indicators"]["quote"][0]["close"]) if c is not None})
CHECK, TEXT = {}, {}


def norm(s):
    return re.sub(r"\s+", " ", s).strip()


def path(acc, pattern):
    hits = [p for sub in ("tenk", "eightk", "tenq", "other") for p in glob.glob(os.path.join(SP, sub, acc, pattern))]
    assert len(hits) == 1, (acc, pattern, hits)
    return hits[0]


def lines(p):
    if p not in TEXT:
        with open(p, encoding="utf-8", errors="replace") as fh:
            TEXT[p] = [norm(x) for x in fh.read().split("\n")]
    return TEXT[p]


def flat(p):
    return norm(" ".join(lines(p)))


def quote(p, s):
    assert norm(s) in flat(p), (p, s[:120])
    CHECK.setdefault(p, []).append(s)
    return s


def num(c):
    c = c.strip().replace("$", "").replace(",", "")
    if c in ("—", "–", "-"):
        return 0.0
    m = re.fullmatch(r"(\()?\s*(\d+(?:\.\d+)?)\s*(\))?", c)
    return None if not m else -float(m.group(2)) if m.group(1) else float(m.group(2))


def values(x):
    return [v for v in (num(c) for c in re.sub(r"\s*\|\s*\)", ")", x).split("|")[1:]) if v is not None]


def row(p, label, n, nth=0):
    """The nth row whose label matches the pattern whole (footnote marks aside) and that holds exactly n figures."""
    hits = [x for x in lines(p) if re.fullmatch(label, re.sub(r"\s*\(\d\)(\(\d\))*$", "", x.split("|")[0].strip())) and len(values(x)) == n and "%" not in x]
    assert len(hits) > nth, (p, label, n, len(hits))
    CHECK.setdefault(p, []).append(hits[nth])
    return values(hits[nth])


def published(acc):
    """The acceptance-time rule: accepted at or after 16:00 ET, the next trading day; otherwise that day."""
    t = dt.datetime.fromisoformat(FILINGS[acc][1].replace("Z", "+00:00")).astimezone(ET)
    day = t.date().isoformat()
    if t.hour >= 16 or day not in TDAYS:
        day = next(d for d in TDAYS if d > day)
    assert day <= CUT, acc
    when = "after the close" if t.hour >= 16 else ("before the open" if (t.hour, t.minute) < (9, 30) else "during the session")
    return day, f"{t:%Y-%m-%d %H:%M} ET ({when})"


pct = lambda a, b: round((b / a - 1) * 100, 1)
SOURCES, P, D = {}, {}, {}


def source(sid, acc, pattern, title):
    p = path(acc, pattern + ".rows.txt")
    day, filed = published(acc)
    name = os.path.basename(p).split("__")[1].replace(".rows.txt", "")
    SOURCES[sid] = {"published": day, "filed": filed, "title": title,
                    "url": f"https://www.sec.gov/Archives/edgar/data/{CIK}/{acc.replace('-', '')}/{name}.htm"}
    P[sid], D[sid] = p, day


# ── the filings, in order of publication ─────────────────────────────────────
Q4_LOSS = {2012: "0001193125-12-386605", 2013: "0001193125-13-361421", 2014: "0001327567-14-000025", 2015: "0001327567-15-000022", 2016: "0001327567-16-000057",
           2017: "0001327567-17-000021", 2018: "0001327567-18-000018", 2019: "0001327567-19-000023", 2020: "0001327567-20-000025", 2021: "0001327567-21-000020",
           2022: "0001327567-22-000020"}
TENK = {2012: "0001193125-12-415530", 2013: "0001327567-13-000026", 2014: "0001327567-14-000028", 2015: "0001327567-15-000027", 2016: "0001327567-16-000064",
        2017: "0001327567-17-000027", 2018: "0001327567-18-000024", 2019: "0001327567-19-000032", 2020: "0001327567-20-000032", 2021: "0001327567-21-000029",
        2022: "0001327567-22-000028", 2023: "0001327567-23-000024", 2024: "0001327567-24-000029", 2025: "0001327567-25-000027", 2026: "0001327567-26-000023"}
REL = {(2023, 3): "0001327567-23-000012", (2023, 4): "0001327567-23-000020", (2024, 1): "0001327567-23-000030", (2024, 2): "0001327567-24-000003",
       (2024, 3): "0001327567-24-000015", (2024, 4): "0001327567-24-000023", (2025, 1): "0001327567-24-000036", (2025, 2): "0001327567-25-000006",
       (2025, 3): "0001327567-25-000015", (2025, 4): "0001327567-25-000024", (2026, 1): "0001327567-25-000032", (2026, 2): "0001327567-26-000003",
       (2026, 3): "0001327567-26-000012", (2026, 4): "0001327567-26-000019", (2027, 1): "0001327567-26-000030"}
TENQ = {(2023, 1): "0001327567-22-000038", (2023, 2): "0001327567-23-000006", (2023, 3): "0001327567-23-000014", (2024, 1): "0001327567-23-000032",
        (2024, 2): "0001327567-24-000005", (2024, 3): "0001327567-24-000017", (2025, 1): "0001327567-24-000040", (2025, 2): "0001327567-25-000010",
        (2025, 3): "0001327567-25-000017", (2026, 1): "0001327567-25-000035", (2026, 2): "0001327567-26-000005", (2026, 3): "0001327567-26-000015",
        (2027, 1): "0001327567-26-000033"}
EK = {"buy23": ("0001327567-23-000035", "8-K__*", "Palo Alto Networks 8-K, Item 8.01: repurchase authorization"),
      "ibm": ("0001327567-24-000010", "8-K__*", "Palo Alto Networks 8-K, Item 8.01: agreement for IBM's QRadar SaaS assets"),
      "ibm2": ("0001327567-24-000026", "8-K__*", "Palo Alto Networks 8-K, Item 8.01: the QRadar SaaS assets acquired"),
      "split24": ("0001193125-24-277082", "8-K__*", "Palo Alto Networks 8-K: charter amendment for the two-for-one stock split"),
      "cyb": ("0001193125-25-169870", "8-K__*", "Palo Alto Networks 8-K, Item 1.01: merger agreement with CyberArk"),
      "chr": ("0001193125-26-029489", "8-K__*", "Palo Alto Networks 8-K, Item 7.01: the Chronosphere acquisition completed"),
      "cyb2": ("0001193125-26-045600", "8-K__*", "Palo Alto Networks 8-K, Item 8.01: the CyberArk acquisition completed"),
      "buy26": ("0001327567-26-000009", "8-K__*", "Palo Alto Networks 8-K, Item 8.01: repurchase authorization")}
lab = lambda k: f"Q{k[1]} FY{k[0]}"
todo = [("prospectus", "0001193125-12-308058", "424B4__*", "Palo Alto Networks, Inc. 424B4, prospectus of the initial public offering")]
todo += [(f"L{y}", a, "EX-99.1__*", f"Palo Alto Networks Q4 FY{y} earnings release (8-K, exhibit 99.1)") for y, a in Q4_LOSS.items()]
todo += [(f"K{y}", a, "10-K__*", f"Palo Alto Networks, Inc. FY{y} 10-K") for y, a in TENK.items()]
todo += [(lab(k), a, "EX-99.1__*", f"Palo Alto Networks {lab(k)} earnings release (8-K, exhibit 99.1)") for k, a in REL.items()]
todo += [(k, *v) for k, v in EK.items()]
todo.sort(key=lambda x: (published(x[1])[0], FILINGS[x[1]][1]))
SID = {}
for i, (key, acc, pat, title) in enumerate(todo, 1):
    SID[key] = f"PA{i}"
    source(f"PA{i}", acc, pat, title)
p_, d_ = (lambda k: P[SID[k]]), (lambda k: D[SID[k]])

# ── the years before the first usable one ────────────────────────────────────
EPS_ROW = r"Net (income \(loss\)|loss|income) per share( attributable to common stockholders)?, (basic and )?diluted"
eps_l = lambda p, n: row(p, EPS_ROW, n)
pros_eps = [v for v in (values(x) for x in lines(p_("prospectus")) if x.startswith("Diluted |")) if len(v) == 5]
early_k = {}
for y in range(2012, 2023):
    v = eps_l(p_(f"K{y}"), 3)
    early_k[y] = {str(y - i): v[i] for i in range(3)}
FIVE = eps_l(p_("K2012"), 5)      # FY2012 back to FY2008
q4_losses = []
for y in range(2012, 2023):
    r = (values([x for x in lines(p_(f"L{y}")) if re.match(r"Net (income|loss).*per share.*basic and diluted", x)][0]) if y == 2012 else eps_l(p_(f"L{y}"), 4))
    e = r[2]
    assert e == early_k[y][str(y)] and e <= 0, (y, r)
    q4_losses.append({"fy": y, "eps": e, "published": d_(f"L{y}"), "source": SID[f"L{y}"]})
ni12 = row(p_("K2012"), r"Net income \(loss\)", 3)[0]
nic12 = row(p_("K2012"), r"Net income \(loss\) attributable to common stockholders, basic and diluted", 3)[0]
assert (ni12, nic12, FIVE[0]) == (737.0, 0.0, 0.0), (ni12, nic12)
FY12_NOTE = "net income of $737 thousand, none of it left for common stockholders"

# ── the releases from Q4 FY2023 ──────────────────────────────────────────────
SH = r"Weighted-average shares used to compute net income( \(loss\))? per share, diluted"


def statement(p, n):
    g = lambda label, nth=0: row(p, label, n, nth)
    return {"product": g("Product"), "sub": g("Subscription and support"), "rev": g("Total revenue"), "gross": g("Total gross profit"),
            "opex": g("Total operating expenses"), "oi": g(r"Operating income( \(loss\))?"), "pti": g(r"Income( \(loss\))? before income taxes"),
            "tax": g(r"Provision for( \(benefit from\))? income taxes"), "ni": g(r"Net income( \(loss\))?"), "eps": g(EPS_ROW), "sh": g(SH)}


def balance(p):
    g = lambda label: row(p, label, 2)[0]
    conv = [values(x) for x in lines(p) if x.startswith("Convertible senior notes, net |") and len(values(x)) == 2]
    return {"deferred": g("Deferred revenue") + g("Long-term deferred revenue"), "cash": g("Cash and cash equivalents") + g("Short-term investments"),
            "notes": conv[0][0] if conv else None}


DEF = {}           # total deferred revenue at each quarter's end, as first published
for k in sorted(set(TENQ) | set(REL)):
    if k in TENQ:
        q = path(TENQ[k], "10-Q__*.rows.txt")
        DEF[k] = round(row(q, "Deferred revenue", 2)[0] + row(q, "Long-term deferred revenue", 2)[0], 1)
    if k in REL:
        v = round(balance(p_(lab(k)))["deferred"], 1)
        assert DEF.get(k, v) == v, (k, DEF[k], v)
        DEF[k] = v


def guide(k):
    """The next quarter's and the fiscal year's total revenue ranges, in dollars and in the growth the release states for them."""
    p, (y, q) = p_(lab(k)), k
    hits = [x for x in lines(p) if x.startswith("•Total revenue in the range of")]
    assert len(hits) == 2, (k, hits)
    out = []
    for h in hits:
        quote(p, h)
        lo, hi = (float(x) for x in re.search(r"\$([\d.]+) billion to \$([\d.]+) billion", h).groups())
        g = [int(x) for x in re.findall(r"(\d+)%", h)]
        assert len(g) in (1, 2) and g == sorted(g), (k, h)
        out.append(([lo, hi], g if len(g) == 2 else g * 2, h.lstrip("•")))
    ny, nq = (y + (q == 4), q % 4 + 1)
    names = ("first", "second", "third", "fourth")
    i = [j for j, x in enumerate(lines(p)) if x.startswith("•Total revenue in the range of")]
    head = [next(x for x in reversed(lines(p)[:j]) if x.startswith("For the fiscal")) for j in i]
    assert head[0].startswith(f"For the fiscal {names[nq - 1]} quarter {ny}, we ") and head[1].startswith(f"For the fiscal year {ny}, we "), (k, head)
    CHECK[p] += head
    ng = [x for x in lines(p) if x.startswith("•Diluted non-GAAP net income per share in the range of")]
    assert len(ng) == 2, k
    quote(p, ng[1])
    ex = re.search(r"Guidance for non-GAAP financial measures excludes share-based compensation-related charges", flat(p)).group(0)
    quote(p, ex)
    return {"fy": ny, "eps": None, "none_given": "no release, 10-Q or 10-K guides GAAP earnings per share or a GAAP margin",
            "period": f"Q{nq} FY{ny}", "revenue_usd_b": out[0][0], "growth": out[0][1], "quote": out[0][2],
            "year_revenue_usd_b": out[1][0], "year_growth": out[1][1], "year_quote": out[1][2], "non_gaap_quote": ng[1].lstrip("•"), "non_gaap_excludes": ex}


def rpo(k):
    p = p_(lab(k))
    m = re.search(r"Remaining performance obligations? grew (\d+)% year over year to \$([\d.]+) billion", flat(p))
    quote(p, m.group(0))
    return {"rpo_b": float(m.group(2)), "rpo_pct": int(m.group(1))}


def derived(r):
    m = lambda a, b: a / b * 100
    gm, om = (lambda s: m(r["gross" + s + "_m"], r["rev" + s + "_m"])), (lambda s: m(r["oi" + s + "_m"], r["rev" + s + "_m"]))
    op, rv = m(r["opex_m"], r["opex_prior_m"]) - 100, m(r["rev_m"], r["rev_prior_m"]) - 100
    return {"revenue_b": round(r["rev_m"] / 1000, 4), "revenue_pct": pct(r["rev_prior_m"], r["rev_m"]), "sub_pct": pct(r["sub_prior_m"], r["sub_m"]),
            "deferred_b": round(r["deferred_m"] / 1000, 4), "deferred_pct": pct(r["deferred_prior_m"], r["deferred_m"]),
            "gross_margin": round(gm(""), 2), "gross_margin_bp": round((gm("") - gm("_prior")) * 100, 1), "opex_pct": round(op, 1), "opex_gap_pp": round(op - rv, 1),
            "op_margin": round(om(""), 2), "op_margin_bp": round((om("") - om("_prior")) * 100, 1)}


prints, FY = [], {}
for k in sorted(REL):
    p, (y, q) = p_(lab(k)), k
    s = statement(p, 2 if q == 1 else 4)
    if k in TENQ:
        t, n = path(TENQ[k], "10-Q__*.rows.txt"), 2 if q == 1 else 4
        for key, label in (("sub", "Subscription and support"), ("rev", "Total revenue"), ("oi", r"Operating (income|loss|income \(loss\))"), ("eps", EPS_ROW), ("sh", SH)):
            assert row(t, label, n)[:2] == s[key][:2], (k, key)
    for i in range(len(s["rev"])):
        assert abs(s["product"][i] + s["sub"][i] - s["rev"][i]) < 1.01 and abs(s["gross"][i] - s["opex"][i] - s["oi"][i]) < 1.01, (k, i)
    if k == (2023, 3):          # the quarter before the first print: its growth only
        prior = {"quarter": lab(k), "source": SID[lab(k)], "sub_pct": pct(s["sub"][1], s["sub"][0])}
        continue
    b = balance(p)
    r = {}
    for key in ("sub", "rev", "gross", "opex", "oi"):
        r[key + "_m"], r[key + "_prior_m"] = s[key][:2]
    r.update(deferred_m=DEF[k], deferred_prior_m=DEF.get((y - 1, q)) or 0, ni_m=s["ni"][0], eps_q=s["eps"][0], eps_q_prior=s["eps"][1], dil_sh_m=s["sh"][0],
             cash_m=round(b["cash"], 1), notes_m=b["notes"])
    if k == (2023, 4):
        r["deferred_prior_m"] = round(sum(row(p, x, 2)[1] for x in ("Deferred revenue", "Long-term deferred revenue")), 1)
    assert abs(r["ni_m"] / r["dil_sh_m"] - r["eps_q"]) < 0.011, (k, r["ni_m"] / r["dil_sh_m"], r["eps_q"])
    ny, nq = y + (q == 4), q % 4 + 1
    prints.append({"quarter": lab(k), "fy": y, "q": q, "published": d_(lab(k)), "source": SID[lab(k)], "release": d_(lab(k)),
                   "release_time": SOURCES[SID[lab(k)]]["filed"], "raw": r, **derived(r), **rpo(k),
                   "shares_note": "the quarter's average diluted shares" + (", basic because of the quarter's loss" if r["ni_m"] < 0 else ""),
                   "next_print": f"Q{nq} FY{ny} results (the release date was not yet public)", "guide": guide(k)})
    if q == 4:
        FY[y] = {key: v[2] for key, v in s.items()}
        FY[f"{y - 1} prior"] = {key: v[3] for key, v in s.items()}
prints[0]["prior_quarter"] = prior
revs = {(x["fy"], x["q"]): x["raw"]["rev_m"] for x in prints}
revs.update({(x["fy"] - 1, x["q"]): x["raw"]["rev_prior_m"] for x in prints if (x["fy"] - 1, x["q"]) not in revs})
for x in prints:            # the stated growth is the dollar range on the year-ago quarter, to the rounding of both
    nq, ny = x["q"] % 4 + 1, x["fy"] + (x["q"] == 4)
    if (ny - 1, nq) in revs:
        got = [pct(revs[(ny - 1, nq)], v * 1000) for v in x["guide"]["revenue_usd_b"]]
        assert all(abs(a - b) < 1.0 for a, b in zip(got, x["guide"]["growth"])), (x["quarter"], got, x["guide"]["growth"])

# ── the stock splits ─────────────────────────────────────────────────────────
P22, P25 = p_("L2022"), p_("Q1 FY2025")
splits = [
    {"ratio": 3, "label": "three-for-one", "effective": "2022-09-14", "published": d_("L2022"), "source": SID["L2022"],
     "quote": quote(P22, "two additional shares for every share held on the record date, and trading will begin on a split-adjusted basis on September 14, 2022.")},
    {"ratio": 2, "label": "two-for-one", "effective": "2024-12-16", "published": d_("Q1 FY2025"), "source": SID["Q1 FY2025"],
     "quote": quote(P25, "Palo Alto Networks announced that its board of directors has approved a two-for-one forward stock split of the company’s outstanding shares of common stock."),
     "effective_source": SID["split24"], "effective_quote": quote(p_("split24"), "split-adjusted basis at market open on December 16, 2024.")}]

# ── each full year and its one-off test (the AAPL FY2002 test and its mirror) ─
ITEM = lambda y, label: row(p_(f"Q4 FY{y}"), label, 4)[2]
AC, LI = r"Acquisition-related costs", r"Litigation-related charges"
q2 = p_("Q2 FY2024")
quote(q2, "GAAP net income for the fiscal second quarter 2024 included a $1.5 billion net tax benefit from a release of the company’s valuation allowance.")
quote(p_("Q4 FY2024"), "During fiscal year 2024, it included a tax benefit from a release of our valuation allowance on U.S. federal, U.S. states other than California, and "
      "United Kingdom deferred tax assets.")
VA10K = quote(p_("K2024"), "during the year ended July 31, 2024, we recognized a net tax benefit of $1.7 billion relating to our valuation allowance release.")
OBBB = quote(p_("K2025"), "we recorded a deferred tax provision of $218.5 million arising from the remeasurement of our basis differences")
MARK = row(p_("Q4 FY2026"), r"Change in fair value of convertible senior notes and capped calls", 4)[2]
ITEMS = {2023: ({"acquisition-related costs": ITEM(2023, AC), "litigation-related charges": ITEM(2023, LI)}, {}),
         2024: ({"acquisition-related costs": ITEM(2024, AC), "litigation-related charges": ITEM(2024, LI)}, {"net tax benefit from the release of the valuation allowance": 1500.0}),
         2025: ({}, {"acquisition-related credit": -ITEM(2025, AC), "litigation-related credit": -ITEM(2025, LI)}),
         2026: ({"acquisition-related costs": ITEM(2026, AC), "litigation-related charges": ITEM(2026, LI),
                 "change in fair value of the CyberArk convertible notes and capped calls": MARK}, {})}
LATER = {2024: ({}, {"net tax benefit from the release of the valuation allowance": 1700.0}), 2025: ({"deferred tax remeasurement (the 2025 tax act)": 218.5}, {})}   # the 10-K's amounts


def one_off(y, tenk=False):
    ch, be = (dict(x) for x in ITEMS[y])
    if tenk and y in LATER:
        ch.update(LATER[y][0]); be.update(LATER[y][1])
    ni = FY[y]["ni"]
    c, b = round(sum(ch.values()), 1), round(sum(be.values()), 1)
    assert all(v > 0 for v in [*ch.values(), *be.values()]), (y, ch, be)
    benefits_out, charges_out = b > 0 and b > ni - b, c > 0 and ni < (ni + c) / 2
    return {"fy": y, "eps_gaap": FY[y]["eps"], "net_income_m": ni, "listed_charges_m": ch, "listed_benefits_m": be, "charges_total_m": c, "benefits_total_m": b,
            "income_without_benefits_m": round(ni - b, 1), "income_without_items_m": round(ni + c - b, 1), "distorted": benefits_out or charges_out,
            "kept": not (benefits_out or charges_out), "source": SID[f"K{y}"] if tenk else SID[f"Q4 FY{y}"]}


TESTS, TESTS_K = {y: one_off(y) for y in ITEMS}, {y: one_off(y, True) for y in ITEMS}
assert [y for y in TESTS if not TESTS[y]["kept"]] == [2024, 2026] == [y for y in TESTS_K if not TESTS_K[y]["kept"]], (TESTS, TESTS_K)
EXCL = {2024: lambda t: (f"GAAP net income of ${t['net_income_m'] / 1000:.1f} billion holds a net tax benefit of ${t['benefits_total_m'] / 1000:.1f} billion from the release of a "
                         f"valuation allowance, more than the ${t['income_without_benefits_m'] / 1000:.1f} billion without it (the mirror test)"),
        2026: lambda t: (f"GAAP net income of ${t['net_income_m']:.0f} million is after ${t['charges_total_m']:.0f} million of listed one-off charges (${MARK:.0f} million of fair value "
                         f"changes of the convertible notes and capped calls that came with CyberArk, ${ITEMS[2026][0]['acquisition-related costs']:.0f} million of acquisition-related "
                         f"costs, ${ITEMS[2026][0]['litigation-related charges']:.0f} million of litigation charges), more than the income itself (the one-off test)")}
NORM = "GAAP diluted EPS; the company's non-GAAP EPS also removes share-based compensation and the amortization of acquired intangibles, which recur, so it is not used"
START = "the history starts with FY2023, the first year of positive earnings per share"
seg = lambda f, g: [["Product", round(f["product"] / 1000, 4), pct(g["product"], f["product"])],
                    ["Subscription and support", round(f["sub"] / 1000, 4), pct(g["sub"], f["sub"])]]
for pr in prints:
    if pr["q"] != 4:
        continue
    y = pr["fy"]
    f, t, g = FY[y], TESTS[y], FY[f"{y - 1} prior"]
    pr["fy_actual"] = {
        "fy": y, "eps": f["eps"] if t["kept"] else None, "eps_gaap": f["eps"], "revenue_m": f["rev"], "net_income_m": f["ni"], "diluted_shares_m": f["sh"],
        "pretax_margin": round(f["pti"] / f["rev"] * 100, 2), "tax_rate": round(f["tax"] / f["pti"], 4), "one_off_test": t, "excluded": not t["kept"],
        "revenue_growth": pct(g["rev"], f["rev"]), "groups": seg(f, g), "groups_basis": f"FY{y} revenue by type (Q4 FY{y} release)",
        "revenue_note": "revenue from FY2023: the history starts after the loss of FY2022",
        "shares_note": "average diluted shares from FY2023" + (": one count, no net buyback" if y == 2023 else ""),
        "normalization": f"{NORM}; {START}",
        "note": f"GAAP diluted EPS ${f['eps']:.2f}" + (", the first full year of positive earnings per share" if y == 2023 else "" if t["kept"] else ", excluded")}
    if not t["kept"]:
        pr["fy_actual"]["excluded_note"] = EXCL[y](t)

# ── the vintages ─────────────────────────────────────────────────────────────
Q_BUS = {2022: "Palo Alto Networks, Inc. is a global cybersecurity provider with a vision of a world where each day is safer and more secure than the one before."}
Q_BUS.update({2023: Q_BUS[2022], 2024: Q_BUS[2022], 2025: "Palo Alto Networks, Inc. is a global cybersecurity provider and our vision is a world where each day is safer and more "
              "secure than the one before.", 2026: "Palo Alto Networks, Inc. is a global artificial intelligence (“AI”) cybersecurity provider and our vision is a world where each day is "
              "safer and more secure than the one before."})
Q_COMP = "We operate in the intensely competitive enterprise security industry that is characterized by constant change and innovation."
Q_SEAS = "Our business is affected by seasonal fluctuations in customer spending patterns."
Q_CYC = "We expect our revenue to vary from quarter to quarter based on seasonal and cyclical factors"
words = lambda y: dict(words_from=f"FY{y} 10-K ({SID[f'K{y}']})", why_quotes=[quote(p_(f"K{y}"), x) for x in (Q_BUS[y], Q_COMP, Q_SEAS, Q_CYC)])
per = lambda y, e: {"issuer": "Palo Alto Networks, Inc.", "start": f"{int(y) - 1}-08-01", "end": f"{y}-07-31", "months": 12, "eps_diluted": e}
said = lambda y, e: f"no income left for common stockholders, ${e:.2f} GAAP" if e == 0 else f"a loss per share, $({-e:.2f}) GAAP"
CHECK[p_("prospectus")] = ["Diluted | (2.01) | (1.78) | (0.88) | (0.48) | 0.00"]
blank = {"eps_normalized": {}, "one_off_tests": {}, "revenue_usd_b": {}, "diluted_shares_m": {}, "revenue_note": "", "shares_note": "", "normalization": ""}
pe = {"2009": FIVE[3], "2010": FIVE[2], "2011": FIVE[1]}
assert any(v[:3] == [pe["2009"], pe["2010"], pe["2011"]] for v in pros_eps), pros_eps[:4]
vint = [{"published": d_("prospectus"), "source": SID["prospectus"], "kind": "IPO prospectus", "fy_label": "FY11", "periods": {y: per(y, e) for y, e in pe.items()},
         "eps_gaap": pe, "eps_excluded": {y: said(y, e) for y, e in pe.items()}, **blank}]
for y in range(2012, 2023):
    e3 = dict(sorted(early_k[y].items()))
    f3 = FY["2022 prior"]
    vint.append({"published": d_(f"K{y}"), "source": SID[f"K{y}"], "kind": f"FY{y} 10-K", "fy_label": f"FY{y % 100}", "periods": {z: per(z, e) for z, e in e3.items()},
                 "eps_gaap": e3, "eps_excluded": {z: said(z, e) for z, e in e3.items()}, **blank,
                 **({"groups": seg(f3, {k: row(p_("K2022"), l, 3)[1] for k, l in (("product", "Product"), ("sub", "Subscription and support"))}),
                     "groups_basis": "FY2022 revenue by type (FY2022 10-K)", **words(2022)} if y == 2022 else {})})
for y in range(2023, 2027):
    p, f = p_(f"K{y}"), FY[y]
    k = math.prod(s["ratio"] for s in splits if s["effective"] <= d_(f"K{y}") and s["effective"] > "2023-01-01")      # this 10-K's share basis over FY2023's own
    e3, r3, s3 = eps_l(p, 3), row(p, "Total revenue", 3), row(p, SH, 3)
    tol = 0.6 if y == 2026 else 0.11            # the FY2026 10-K prints whole millions
    assert (e3[0], r3[0], s3[0]) == (f["eps"], f["rev"], f["sh"]), (y, e3, r3, s3)
    hist = [z for z in range(2023, y + 1)]
    basis = lambda z: k if d_(f"K{z}") < "2024-12-16" else 1
    epsb = {z: round(FY[z]["eps"] / basis(z), 4) for z in hist}
    shb = {z: FY[z]["sh"] * basis(z) for z in hist}
    for i in (1, 2):
        if y - i >= 2023:
            assert e3[i] == epsb[y - i] and abs(r3[i] - FY[y - i]["rev"]) <= tol and abs(s3[i] - shb[y - i]) <= 0.6, (y, i, e3, r3, s3)
            shb[y - i] = s3[i]
    a = next(q["fy_actual"] for q in prints if q["q"] == 4 and q["fy"] == y)
    T_ = {z: TESTS_K[z] for z in hist}
    lastk = [z for z in hist if T_[z]["kept"]][-1]
    ak = next(q["fy_actual"] for q in prints if q["q"] == 4 and q["fy"] == lastk)
    vint.append({"published": d_(f"K{y}"), "source": SID[f"K{y}"], "kind": f"FY{y} 10-K", "fy_label": f"FY{y % 100}", "periods": {str(y - i): per(y - i, e3[i]) for i in (2, 1, 0)},
                 "eps_normalized": {str(z): epsb[z] for z in hist if T_[z]["kept"]}, "eps_gaap": {str(z): epsb[z] for z in hist},
                 "eps_excluded": {str(z): EXCL[z](T_[z]) for z in hist if not T_[z]["kept"]}, "one_off_tests": {str(z): T_[z] for z in hist},
                 "revenue_usd_b": {str(z): round(FY[z]["rev"] / 1000, 4) for z in hist}, "diluted_shares_m": {str(z): shb[z] for z in hist},
                 "prev_fy_pretax_margin": ak["pretax_margin"], "check_year": lastk, "tax_rate": ak["tax_rate"], "prev_fy_revenue_growth": a["revenue_growth"],
                 "groups": a["groups"], "groups_basis": f"FY{y} revenue by type (FY{y} 10-K)", **{x: a[x] for x in ("revenue_note", "shares_note", "normalization")}, **words(y)})

# ── no dividend, repurchase authorizations, text notes ───────────────────────
ND = "We have never declared or paid any dividends on our common stock."
no_dividend = [{"published": d_(f"K{y}"), "source": SID[f"K{y}"], "quote": quote(p_(f"K{y}"), ND)} for y in range(2022, 2027)]
prog = lambda key, text, s: {"published": d_(key), "source": SID[key], "text": text, "quote": quote(p_(key), s)}
buyback_programs = [
    prog("L2022", "repurchase authority of $1 billion to the end of 2023", "increasing the remaining authorization for future share repurchases to $1 billion, expiring December 31, 2023."),
    prog("buy23", "a further $316.7 million of repurchases authorized", "approved the repurchase of up to an additional $316.7 million of the Company’s common stock."),
    prog("Q4 FY2024", "repurchase authority of $1 billion to the end of 2025", "increasing the remaining authorization for future share repurchases to $1 billion, expiring December 31, 2025."),
    prog("buy26", "a further $1.0 billion of repurchases authorized", "approved the repurchase of up to an additional $1.0 billion of the Company’s common stock.")]
notes = [
    {"published": d_("ibm"), "source": SID["ibm"], "kind": "deal", "text": "an agreement of May 15, 2024 to buy IBM's QRadar SaaS assets",
     "quote": quote(p_("ibm"), "the Company has entered into an Asset Purchase Agreement dated May 15, 2024, between the parties.")},
    {"published": d_("ibm2"), "source": SID["ibm2"], "kind": "deal", "replaces": SID["ibm"], "text": "IBM's QRadar SaaS assets bought on August 31, 2024",
     "quote": quote(p_("ibm2"), "The acquisition was consummated on August 31, 2024.")},
    {"published": d_("cyb"), "source": SID["cyb"], "kind": "deal", "text": "an agreement of July 30, 2025 to buy CyberArk for 2.2005 shares and $45.00 in cash per CyberArk share",
     "quote": quote(p_("cyb"), "will be converted into the right to receive 2.2005 shares of common stock, par value $0.0001 per share, of PANW (the “PANW Shares”) and $45.00 in cash")},
    {"published": d_("chr"), "source": SID["chr"], "kind": "deal", "text": "Chronosphere bought on January 29, 2026",
     "quote": quote(p_("chr"), "completed the previously announced transactions contemplated by the Agreement and Plan of Merger")},
    {"published": d_("cyb2"), "source": SID["cyb2"], "kind": "deal", "replaces": SID["cyb"], "text": "CyberArk bought on February 11, 2026, with its convertible notes",
     "quote": quote(p_("cyb2"), "On the Closing Date, PANW completed the acquisition of CyberArk")},
    {"published": d_("Q3 FY2026"), "source": SID["Q3 FY2026"], "kind": "deal", "text": "the quarter's revenue includes $388 million from CyberArk and Chronosphere",
     "quote": quote(p_("Q3 FY2026"), "This includes $388 million from CyberArk and Chronosphere.")}]

# ── the live themes, read on each 10-K ───────────────────────────────────────
theme_reads = []
Q_CL = {False: "public cloud vendors and startups that offer solutions for cloud security (private, public, and hybrid cloud)",
        True: "public cloud vendors and startups that offer solutions for cloud security (private, public and hybrid cloud)"}
Q_AI = "We have incorporated, and are continuing to develop and deploy, AI into many of our products"
Q_AIR = "Cloud infrastructure providers and advanced AI companies increasingly offer native security and observability capabilities that compete directly with our offerings."
Q_AIE = ("If these or other AI companies develop and commercialize security products or embed security functionality into their broader AI platforms, customers may choose to "
         "consolidate their security spend with such providers rather than purchase our solutions")
for y in range(2022, 2027):
    p, d, s, doc = p_(f"K{y}"), d_(f"K{y}"), SID[f"K{y}"], f"FY{y} 10-K"
    low = flat(p).lower()
    assert not re.search(r"streaming|\bglp|obesity|electric vehicle|cryptocurrenc|e-commerce", low.split("fasb.org")[-1] if y != 2022 else "") , (y, "a theme word to read first")
    add = lambda theme, reading, **kw: theme_reads.append({"theme": theme, "published": d, "source": s, "doc": doc, "reading": reading, **kw})
    out = "out of scope: a seller of security products and subscriptions, and "
    qc = quote(p, Q_CL[y == 2022])
    add("CLOUD", f"the company secures public clouds as well as customers' own networks, and the {doc} counts among its rivals '{qc}'; it names cloud vendors as rivals in one "
                 "category, not as a replacement for its products, so CLOUD stays off the watch list")
    add("ECOMMERCE", out + "not a retailer or distributor")
    add("STREAMING", out + "no television network or pay-TV business")
    add("ENERGY_TRANSITION", out + "no reserves and no refinery")
    add("EV", out + "no vehicles or fuel")
    add("CRYPTO", out + "no payments network, bank or exchange")
    add("GLP1", out + "no food, beverage or medical device")
    if y == 2026:
        add("GENAI", "on the watch list in the 10-K's own words", risk_quote=quote(p, Q_AIR), effect_quote=quote(p, Q_AIE))
    elif y == 2022:
        add("GENAI", f"the scope names software seats, and security software is sold by subscription; the {doc} names no AI company as a rival, so GENAI is live but off the watch list")
    else:
        assert not re.search(r"advanced ai companies|foundational ai model", low), y
        quote(p, Q_AI)
        add("GENAI", f"the scope names software seats, and security software is sold by subscription; the {doc} has AI as part of the company's own products ('{Q_AI}') and names no "
                     "AI company as a rival, so GENAI is live but off the watch list")


# ── rule T over the ten fiscal years to the first buildable date ─────────────
def rt(vals, unit, unit_name, lower, src):
    v = sorted(vals.values())
    med = (v[4] + v[5]) / 2
    assert len(v) == 10
    worst, best = (v[-1], v[0]) if lower else (v[0], v[-1])
    r = lambda x: math.floor(x / unit + 0.5) * unit
    return {"unit": unit, "unit_name": unit_name, "lower_is_better": lower, "values": vals, "source": src,
            "thresholds": {"BEAR": r(worst + (worst - med)), "BASE": r(worst), "BULL": r(med), "XBULL": r(best)}}


# each change from the latest filing public on the first buildable date that reports both years on one basis
SEL = lambda y, label, i: row(p_(f"K{y}"), label, 5)[i]
OL, DL = r"Operating (loss|income \(loss\)|income)", r"Total deferred revenue"
raw_t, src_t = {}, {}
for y, k5 in ((2014, 2017), (2015, 2018), (2016, 2018)):           # five-year tables: y is in column k5 - y
    i = k5 - y
    raw_t[y] = {n: (SEL(k5, l, i + 1), SEL(k5, l, i)) for n, l in (("rev", "Total revenue"), ("gross", "Total gross profit"), ("oi", OL), ("deferred", DL))}
    src_t[y] = SID[f"K{k5}"]
for y in range(2017, 2023):                                          # three-year statements: the next 10-K's, the FY2022 10-K's for FY2022
    kk = min(y + 1, 2022)
    i = kk - y
    raw_t[y] = {n: tuple(reversed(row(p_(f"K{kk}"), l, 3)[i:i + 2])) for n, l in (("rev", "Total revenue"), ("gross", "Total gross profit"), ("oi", OL))}
    src_t[y] = SID[f"K{kk}"]
raw_t[2017]["deferred"] = (SEL(2018, DL, 2), SEL(2018, DL, 1))
raw_t[2018]["deferred"] = (SEL(2020, DL, 3), SEL(2020, DL, 2))
raw_t[2019]["deferred"] = (SEL(2020, DL, 2), SEL(2020, DL, 1))
for y in (2020, 2021, 2022):
    raw_t[y]["deferred"] = tuple(reversed(row(p_(f"K{y}"), DL, 2)))
SUBL = r"(Services|Subscription and support)"
for y in range(2014, 2023):
    kk = min(y + 1, 2022)
    raw_t[y]["sub"] = tuple(reversed(row(p_(f"K{kk}"), SUBL, 3)[kk - y:kk - y + 2]))
raw_t[2023] = {n: (FY["2022 prior"][n], FY[2023][n]) for n in ("rev", "gross", "oi", "sub")}
raw_t[2023]["deferred"] = (prints[0]["raw"]["deferred_prior_m"], prints[0]["raw"]["deferred_m"])
src_t[2023] = SID["Q4 FY2023"]
RT = {n: {} for n in ("sub", "deferred", "gross_margin", "opex_gap", "op_margin")}
for y in sorted(raw_t):
    t = raw_t[y]
    ox = [t["gross"][i] - t["oi"][i] for i in (0, 1)]
    RT["sub"][str(y)], RT["deferred"][str(y)] = pct(*t["sub"]), pct(*t["deferred"])
    RT["gross_margin"][str(y)] = round((t["gross"][1] / t["rev"][1] - t["gross"][0] / t["rev"][0]) * 10000, 1)
    RT["op_margin"][str(y)] = round((t["oi"][1] / t["rev"][1] - t["oi"][0] / t["rev"][0]) * 10000, 1)
    RT["opex_gap"][str(y)] = round((ox[1] / ox[0] - t["rev"][1] / t["rev"][0]) * 100, 1)
SRC = ", ".join(f"{s} ({y})" for y, s in src_t.items()) + "; subscription and support and deferred revenue from the same or the neighbouring 10-K"
rule_t = {"sub": rt(RT["sub"], 1, "%", False, SRC), "deferred": rt(RT["deferred"], 1, "%", False, SRC), "gross_margin": rt(RT["gross_margin"], 10, "bp", False, SRC),
          "opex_gap": rt(RT["opex_gap"], 1, "pp", True, SRC), "op_margin": rt(RT["op_margin"], 10, "bp", False, SRC)}

listing = {"first_trading_day": "2012-07-20", "exchange": "New York Stock Exchange", "symbol": "PANW", "source": SID["K2012"], "published": d_("K2012"),
           "quote": quote(p_("K2012"), "Our common stock, $0.0001 par value per share, began trading on the New York Stock Exchange on July 20, 2012, where its prices are quoted under the symbol “PANW.”"),
           "moved": {"exchange": "Nasdaq", "on": "2021-10-22", "published": d_("K2022"), "source": SID["K2022"], "quote": quote(p_("K2022"), "Prior to October 22, 2021, our common stock traded on the New York Stock Exchange")}}

# ── the price series against prices the filings print ────────────────────────
pc = retro_tool.chart("PANW")
raw_px = {}
po, pq = pc["meta"]["gmtoffset"], pc["indicators"]["quote"][0]
for i, t in enumerate(pc["timestamp"]):
    if pq["close"][i] is not None:
        raw_px[dt.datetime.fromtimestamp(t + po, dt.timezone.utc).date().isoformat()] = (pq["high"][i], pq["low"][i], pq["close"][i])
n_px = 0
QN = {"First": ("08-01", "10-31"), "Second": ("11-01", "01-31"), "Third": ("02-01", "04-30"), "Fourth": ("05-01", "07-31")}
for y in range(2013, 2019):
    rows_ = [x for x in lines(p_(f"K{y}")) if re.match(r"(First|Second|Third|Fourth) Quarter \|", x) and len(values(x)) == 2][-4:]
    for x in rows_:
        a, b = QN[x.split()[0]]
        a, b = (f"{y - 1}-{a}", f"{y - 1}-{b}") if a[:2] == "08" else (f"{y - 1}-{a}", f"{y}-{b}") if a[:2] == "11" else (f"{y}-{a}", f"{y}-{b}")
        span = [k for k in raw_px if a <= k <= b]
        fx = retro_tool.split_factor(pc, b)
        got = (max(raw_px[k][0] for k in span) * fx, min(raw_px[k][1] for k in span) * fx)
        assert all(abs(g - v) < 0.02 for g, v in zip(got, values(x))), (y, x, got)
        CHECK.setdefault(p_(f"K{y}"), []).append(x)
        n_px += 2
assert n_px == 48
for y, months in ((2020, (5, 7)), (2021, (5, 6, 7)), (2022, (5, 6, 7))):         # the 10-K's monthly average repurchase prices, inside the month's range (June 2020 holds an accelerated purchase priced over several months)
    for m in months:
        name = ("May", "June", "July")[m - 5]
        x = next(z for z in lines(p_(f"K{y}")) if re.match(rf"{name} 1, {y} to ", z))
        avg = values(x)[1]
        span = [k for k in raw_px if k.startswith(f"{y}-{m:02d}")]
        fx = retro_tool.split_factor(pc, span[-1])
        assert min(raw_px[k][1] for k in span) * fx - 0.01 <= avg <= max(raw_px[k][0] for k in span) * fx + 0.01, (y, m, avg)
        CHECK.setdefault(p_(f"K{y}"), []).append(x)

adds_nothing = [
    "S-1 of 2012-04-06 and its amendments (superseded by the prospectus of 2012-07-20), and the prospectus of 2012-10-18 for holders' shares",
    "the quarterly releases and 10-Qs of Q1 FY2013 to Q2 FY2023: quarters only, before the first positive year (Q3 FY2023's growth is the first print's comparison)",
    f"the 10-Qs beyond their releases: each repeats the quarter (asserted for the {sum(1 for k in TENQ if k in REL)} quarters from Q3 FY2023 that have one)",
    "8-Ks of 2023-04-19 (credit agreement), 2023-06-05 and 2023-06-08 (the chief executive's stock award, an investor event), 2023-11-15, 2024-11-15 and 2025-11-21 (proxy supplements), "
    "2023-11-29 (an investor presentation), 2025-07-30 (the joint press release on CyberArk), 2025-09-25 (an antitrust waiting period), 2026-03-23 (a conversion period of the CyberArk "
    "notes) and 2026-04-13 (a credit agreement)",
    "8-Ks on directors, officers, by-laws and votes from August 2023 (2023-12-14, 2024-12-17, 2025-02-13, 2025-11-19, 2025-12-11, 2026-08-21, 2026-12-10)"]
sheet = {
    "_doc": "Dated fact sheet for PANW (Palo Alto Networks, Inc.), generated by retro/generators/panw/gen_panw.py from the filings; every value carries its source and "
            "publication date. Rules and calls: retro/README.md, \"PANW\". Never edit by hand; a later batch appends with its own generator.",
    "ticker": "PANW", "company": "Palo Alto Networks, Inc.", "price_basis": "Yahoo's split-adjusted close put on the AS_OF share basis: the price as traded",
    "series_start": "2012-07-20", "listing": listing, "sources": SOURCES, "q4_losses": q4_losses, "fy2012_note": FY12_NOTE, "history_vintages": vint, "restatements": [],
    "prints": prints, "guide_words": [], "guides": [], "dividends": [], "no_dividend": no_dividend, "buyback_programs": buyback_programs, "events": [], "splits": splits,
    "distributions": [], "company_names": [], "theme_reads": theme_reads, "notes": notes, "adds_nothing": adds_nothing, "rule_t": rule_t}
out = A.out or os.path.join(REPO, "retro", "facts", "PANW.json")
with open(out, "w", encoding="utf-8") as fh:
    json.dump(sheet, fh, ensure_ascii=False, indent=1)
    fh.write("\n")
ck = A.checklist or os.path.join(SP, "checklist_panw.json")
with open(ck, "w", encoding="utf-8") as fh:
    json.dump({p: sorted(set(v)) for p, v in CHECK.items()}, fh, ensure_ascii=False, indent=1)
print(f"{out}: {len(SOURCES)} sources, {len(vint)} vintages, {len(prints)} prints; {ck}: {sum(len(set(v)) for v in CHECK.values())} strings; {n_px} quarterly prices")
