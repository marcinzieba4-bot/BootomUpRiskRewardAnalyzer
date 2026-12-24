#!/usr/bin/env python3
"""How far each SIE 2014 judgement call moves the 29 classes: sens_sie_2010.py's variants and classifier on the dates of 2014 (in memory, into a scratch
folder; no outcome is read), with the outlook variant extended to the two releases of 2014. Variants that cannot reach these dates are left out.

    PART=0/4 python3 retro/generators/sie/sens_sie_2014.py <scratch-out>        (PART=k/n: every nth variant, a separate <scratch-out> for each part)
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
f10 = os.path.join(HERE, "sens_sie_2010.py")
src = open(f10, encoding="utf-8").read()
for old, new in (('weekly_dates("2009-12-31", "2013-12-31", sorted(raw), facts0["prints"])\nassert len(dates) == 209',
                  '[d for d in weekly_dates("2014-01-06", "2014-07-27", sorted(raw), facts0["prints"]) if not B.gate(d)]\nassert len(dates) == 29'),
                 ('if __name__ == "__main__":\n', 'def main():\n')):
    assert src.count(old) == 1, old
    src = src.replace(old, new)
g = {"__name__": "sens_sie_2010", "__file__": f10}
exec(compile(src, f10, "exec"), g)
V, C, guide, B, engine0 = (g[k] for k in ("V", "C", "guide", "B", "engine0"))
for k in [k for k in V if "FY2001" in k or k.startswith(("FY2011's", "FY2012's", "FY2013's", "FY2014's", "the four Sectors"))]:
    del V[k]                                                           # years and outlooks out of the window, or replaced below
f = C()
for sid, shares in (("SI42", 843.138), ("SI44", 844.115), ("SI45", 845.672)):
    guide(f, sid, income_lo_m=5.08 * 1.15 * shares, income_hi_m=5.08 * 1.15 * shares, income_quote="variant")
V["FY2014's 'at least 15%' as a figure (5.84)"] = (f, engine0, B)
f = C()
for p in f["prints"]:
    if p["quarter"] == "Q2 FY14":
        p["orders_pct"] = -12.9
V["Q2 FY14's orders (-13.2%) just inside their BASE band"] = (f, engine0, g["variant_module"]("        check_print(p)\n", "        pass\n"))
if __name__ == "__main__":
    g["main"]()
