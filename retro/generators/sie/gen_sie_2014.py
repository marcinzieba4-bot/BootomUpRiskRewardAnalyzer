#!/usr/bin/env python3
"""
Extend retro/facts/SIE.json (Siemens Aktiengesellschaft; Xetra: SIE) with 2014, from its last two results releases on forms 6-K (SEC CIK 1135644).

    python3 -I retro/generators/sie/gen_sie_2014.py DIR [--check]        (--urls prints the documents this file adds)

DIR is gen_sie_2010.py's edgar.py download directory with one more fetch:
    python3 retro/tools/edgar.py fetch 1135644 DIR --from 2014-01-01 --to 2014-06-30 --forms 6-K
gen_sie_2010.py (and gen_sie.py under it) runs first, in memory, and its 2008-2013 facts must be byte for byte the committed ones (BASE_SHA); this file
only appends to them. Siemens ended its SEC registration on 2014-05-16 and no permitted source holds its later releases (retro/README.md, "SIE 2014-2017"),
so the sheet ends with the release of 2014-05-07 and the builder refuses the dates from the next release on.
"""
import contextlib
import hashlib
import io
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
BASE_SHA = "c55158159519aa6d33fc81adc7a59d77f02d176c1443acdf0c9e8e7e1dd07e9a"      # sha256 of the sheet gen_sie_2010.py writes
ADD = {
    "SI44": ("0001193125-14-023349", "6-K", "Siemens Q1 FY2014 results release"),
    "SI45": ("0001193125-14-186096", "6-K", "Siemens Q2 FY2014 results release"),
}
if "--urls" in sys.argv:
    for sid, (acc, form, title) in ADD.items():
        print(f"{sid:<5} {form:<5} https://www.sec.gov/Archives/edgar/data/1135644/{acc.replace('-', '')}/{acc}.txt  {title}")
    sys.exit()
CHECK = "--check" in sys.argv
g = {"__name__": "gen_sie_2010", "__file__": os.path.join(HERE, "gen_sie_2010.py")}
argv, sys.argv = sys.argv, [g["__file__"], sys.argv[1], "--check"]      # --check: the earlier parts write nothing but the checklist
with contextlib.redirect_stdout(io.StringIO()):
    exec(compile(open(g["__file__"], encoding="utf-8").read(), g["__file__"], "exec"), g)
sys.argv = argv
assert hashlib.sha256(g["out"].encode("utf-8")).hexdigest() == BASE_SHA, "gen_sie_2010.py no longer writes the committed 2008-2013 facts"
FACTS = json.loads(g["out"])
D, OUT, DOCS = g["D"], g["OUT"], g["DOCS"]
quote, row, cells, text, norm, sentence, line_index = (g[k] for k in ("quote", "row", "cells", "text", "norm", "sentence", "line_index"))
pct, yy, dated, accepted, path, isoday, BOUND = (g[k] for k in ("pct", "yy", "dated", "accepted", "path", "isoday", "BOUND"))
SOURCES = FACTS["sources"]

# ══════════════════════════════════════════════════════════════════
# 1. The prints, read as gen_sie_2010.py reads those of 2010-2013
# ══════════════════════════════════════════════════════════════════
PR = {"SI44": (2014, 1, "January 28, 2014", r"Beginning today at (0?7:30 a\.m\. CET), the (press) conference"),
      "SI45": (2014, 2, "May 7, 2014", r"Starting today at (8:45 a\.m\. CEST), the combined semiannual (press and analyst) conference")}
SEG = r"Siemens \| [\d,]+ \| [\d,]+ \| [\d,]+ \| [\d,]+ \| — \| — \|"
CONT = r"Income( \(loss\))? from continuing operations"
for sid, (fy, q, day, hour_rx) in PR.items():
    acc, form, title = ADD[sid]
    DOCS[sid] = (acc, form, title, None)
    d = isoday(day)
    quote(sid, day)
    assert accepted(acc).date().isoformat() == d, sid
    name = os.path.basename(path(sid)).split("__", 1)[1].replace(".rows.txt", ".htm")
    SOURCES[sid] = {"published": d, "filed": f"released {d}; 6-K accepted {accepted(acc):%Y-%m-%d %H:%M} German time", "title": title,
                    "url": f"https://www.sec.gov/Archives/edgar/data/1135644/{acc.replace('-', '')}/{name}",
                    "supports": "key figures, segment information, income statement of the quarter, outlook"}
    m = sentence(sid, hour_rx)
    hour = f"{m.group(2)} conference 'today' at {m.group(1)}, before the open"
    ls = text(sid).split("\n")
    seg = next(l for l in ls if re.match(SEG, l))                      # the quarter's segment table; a second one holds the year to date
    ts = next(l for l in ls if re.match(r"Total Sectors( \| [\d,]+){10} \|", l))
    quote(sid, seg)
    quote(sid, ts)
    w, t = cells(seg), cells(ts)
    assert w[2:4] == w[6:8] and abs(t[2] + t[4] - t[6]) < 2.5 and abs(t[3] + t[5] - t[7]) < 2.5, (sid, w, t)
    gp = row(sid, "Gross profit")[0][:2]
    p, i_p = row(sid, CONT + " before income taxes")
    assert p[:2] == w[8:10], (sid, "pre-tax", p[:2], w[8:10])
    e = row(sid, CONT, 0, line_index(sid, r"^Diluted earnings per share", lo=i_p))[0]
    inc = row(sid, CONT, 0, i_p)[0]
    raw = {"orders_m": w[0:2], "sales_m": w[2:4], "op_sales_m": t[6:8], "op_profit_m": t[8:10], "gross_m": gp, "pretax_m": p[:2], "income_m": inc[:2]}
    mg = lambda a, b: [a[0] / b[0] * 100, a[1] / b[1] * 100]
    om, gm, pm = mg(raw["op_profit_m"], raw["op_sales_m"]), mg(gp, raw["sales_m"]), mg(p[:2], raw["sales_m"])
    k = quote(sid, next(l for l in ls if l.startswith("in % of revenue (Total Sectors)")))
    assert all(abs(float(a) - b) < 0.051 for a, b in zip(re.findall(r"([\d.]+)%", k), om)), (sid, k, om)
    quote(sid, "excluding currency and portfolio effects")             # the release's words for its "Comparable" column
    org = row(sid, "Revenue", first=w[2])[0]
    assert org[:2] == w[2:4] and abs(org[2] - pct(*org[:2])) <= 0.51, (sid, org)
    org = org[3]
    m = sentence(sid, r"weighted average shares outstanding \(basic\) \(in thousands\) for the \w+ quarter amounted to ([\d,]+)")
    nq = q + 1
    FACTS["prints"].append({
        "quarter": f"Q{q} FY{yy(fy)}", "fy": fy, "q": q, "published": d, "source": sid, "release": f"released {d}", "release_time": hour, "raw": raw,
        "sales_b": round(w[2] / 1000, 3), "sales_pct": pct(*w[2:4]), "orders_pct": pct(*w[0:2]), "op_name": "Total Sectors profit",
        "op_margin": round(om[0], 2), "op_margin_bp": round((om[0] - om[1]) * 100, 1), "gross_margin": round(gm[0], 2), "gross_margin_bp": round((gm[0] - gm[1]) * 100, 1),
        "pretax_margin": round(pm[0], 2), "pretax_margin_bp": round((pm[0] - pm[1]) * 100, 1), "eps_q": e[0], "eps_q_prior": e[1],
        "shares_m": round(int(m.group(1).replace(",", "")) / 1000, 3), "shares_basis": f"basic weighted average of the quarter ({title})", "organic_pct": org,
        "organic_note": f"revenue {org:+g}% adjusted for currency and portfolio effects, as the release prints it ({pct(*w[2:4]):+.1f}% as reported)",
        "factors_note": f"orders €{w[0] / 1000:.2f}B against €{w[1] / 1000:.2f}B, book-to-bill {w[0] / w[2]:.2f}; Total Sectors profit €{t[8]:,.0f}M against €{t[9]:,.0f}M",
        "next_print": f"Q{nq} FY{yy(fy)} print (the release gives no date)"})

    # ══ 2. The outlook: basic EPS on net income "by at least 15%", a one-sided bound, like the one it repeats (gen_sie_2010.py) ══
    words = ("Assuming that revenue on an organic basis remains level year-over-year, we expect basic earnings per share (Net Income) for fiscal 2014 to grow by at least 15% from €5.08 "
             "in fiscal 2013.")
    quote(sid, words)
    FACTS["guides"].append({"fy": fy, "published": d, "source": sid, "doc": f"Q{q} FY{yy(fy)} release", "words": words, "reading": BOUND})

FACTS["_doc_2014"] = "2014 appended by retro/generators/sie/gen_sie_2014.py; the facts above it are those of gen_sie.py and gen_sie_2010.py, unchanged."
base = json.loads(g["out"])                                            # every earlier fact unchanged
assert all(SOURCES[k] == v for k, v in base["sources"].items())
for k, v in base.items():
    if k in ("prints", "guides"):
        assert FACTS[k][:len(v)] == v and len(FACTS[k]) == len(v) + 2, k
    elif k != "sources":
        assert FACTS[k] == v, k
CHECKLIST = g["g"]["CHECKLIST"]
out = json.dumps(FACTS, ensure_ascii=False, indent=1) + "\n"
with open(os.path.join(D, "checklist_sie.json"), "w", encoding="utf-8") as fh:
    json.dump(CHECKLIST, fh, ensure_ascii=False, indent=1)
if CHECK:
    print("identical" if open(OUT, encoding="utf-8").read() == out else "DIFFERS")
else:
    with open(OUT, "w", encoding="utf-8") as fh:
        fh.write(out)
    print(f"{OUT}: {len(SOURCES)} sources, {len(FACTS['prints'])} prints, {len(FACTS['guides'])} outlooks, {sum(map(len, CHECKLIST.values()))} quoted lines")
