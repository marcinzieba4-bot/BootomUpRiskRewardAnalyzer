#!/usr/bin/env python3
"""Compare Yahoo's BAX closes of 2021-2026 with prices Baxter's filings print: the closing price on the cover pages of the FY2021 to FY2023 10-Ks
(the later covers give only a market value), the average price of the shares repurchased in 2021 and 2022 (inside the year's range), and the absence of
any factor in Yahoo's series after 2015-07-01: neither business sold for cash left one.

    python3 -I retro/generators/bax/price_check_2022.py <dir>     # <dir>: the downloads of gen_bax_2022.py's docstring
"""
import datetime as dt
import glob
import os
import re
import sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(os.path.dirname(HERE)))
import retro_tool  # noqa: E402
from build_acn import load_series  # noqa: E402
raw = load_series("BAX")
ACC = {2021: "0001628280-22-003432", 2022: "0001628280-23-002864", 2023: "0001628280-24-003932"}
T = {y: re.sub(r"\s+", " ", open(glob.glob(os.path.join(sys.argv[1], "tenk", a, "10-K__*.rows.txt"))[0], encoding="utf-8").read()) for y, a in ACC.items()}
bad = 0
for y, t in T.items():
    m = re.search(r"as of (June \d+, \d{4}) .{0,120}?per share closing sale price of \$([\d.]+)", t)
    d = dt.datetime.strptime(m.group(1), "%B %d, %Y").date().isoformat()
    ok = abs(raw[d][2] - float(m.group(2))) < 0.005
    bad += not ok
    print(f"FY{y} 10-K cover, {d}: ${m.group(2)}; Yahoo ${raw[d][2]:.2f} {'equal' if ok else 'DIFFERS'}")
for y in (2021, 2022):
    m = re.search(rf"We repurchased ([\d.]+) million shares under this authority pursuant to (?:a )?Rule 10b5-1 plans? for \$(\d+) million in cash in {y}", T[y])
    n, usd = float(m.group(1)), float(m.group(2))
    lo, hi = usd / (n + 0.05), usd / (n - 0.05)              # the share count is rounded to 0.1 million
    a, b = min(raw[d][1] for d in raw if d[:4] == str(y)), max(raw[d][0] for d in raw if d[:4] == str(y))
    ok = lo <= b and hi >= a
    bad += not ok
    print(f"{y}: {n} million shares for ${usd:.0f} million, ${lo:.2f}-{hi:.2f} each; Yahoo's range ${a:.2f}-{b:.2f}: {'overlaps' if ok else 'OUTSIDE'}")
c = retro_tool.chart("BAX")
f = sorted(dt.datetime.fromtimestamp(v["date"] + c["meta"]["gmtoffset"], dt.timezone.utc).date().isoformat() for v in c.get("events", {}).get("splits", {}).values())
print("Yahoo's factors:", f)
bad += bool([d for d in f if d > "2015-07-01"])
print("all agree" if not bad else f"{bad} differ")
sys.exit(1 if bad else 0)
