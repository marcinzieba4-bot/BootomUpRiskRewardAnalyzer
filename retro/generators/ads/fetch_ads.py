#!/usr/bin/env python3
"""
Download the documents of the ADS series (adidas AG) into DIR and convert each to text (one .txt beside each file).

    python3 retro/generators/ads/fetch_ads.py DIR

The annual reports are the PDFs that adidas's own page https://company.adidas.com/en/investors/financial-reports links to (its robots.txt
allows every page; the files sit on res.cloudinary.com, whose robots.txt disallows nothing). The ad hoc releases are the company's own
text on presseportal.ch (news aktuell, the distributor of 'euro adhoc'; its robots.txt leaves /de/pm/ open). A refusal is final: no way round it.
"""
import concurrent.futures as cf
import html
import os
import re
import subprocess
import sys
import time
import urllib.request

UA = "retro-research/1.0"
AR = "https://res.cloudinary.com/confirmed-web/raw/upload/{}/adidas-group/investors/financial-publications/{}"
PP = "https://www.presseportal.ch/de/pm/100007772/{}"
URLS = {
    "ar2003": AR.format("v1706002640", "2003/gb03_gesamt_en_ic9iab.pdf"), "ar2004": AR.format("v1706002625", "2004/gb04_englisch_odytby.pdf"),
    "ar2005": AR.format("v1706002612", "2005/gb05_en_wbwymq.pdf"), "ar2006": AR.format("v1706002596", "2006/gb2006_en_nehkei.pdf"),
    "ar2007": AR.format("v1706002554", "2007/gb_2007_en_qu8twd.pdf"), "ar2008": AR.format("v1706002534", "2008/gb_2008_en_koklwm.pdf"),
    "notice2006": PP.format("100526197"), "buyback1": PP.format("100553692"), "buyback2": PP.format("100572045"), "9m2008": PP.format("100572778"),
}


def page_text(raw):
    t = re.sub(r"(?s)<(script|style).*?</\1>", "", raw)
    t = html.unescape(re.sub(r"<[^>]+>", " ", re.sub(r"(?i)</(p|tr|h\d|li|div)>|<br[^>]*>", "\n", t)))
    return "\n".join(x for x in (re.sub(r"\s+", " ", line).strip() for line in t.split("\n")) if x)


def fetch(name, d):
    out = os.path.join(d, name + ".txt")
    if os.path.exists(out):
        return f"{name}: there already"
    for i in range(4):
        try:
            with urllib.request.urlopen(urllib.request.Request(URLS[name], headers={"User-Agent": UA}), timeout=50) as r:
                body = r.read()
            break
        except OSError as e:
            if getattr(e, "code", None) in (401, 403, 404, 410) or i == 3:
                return f"{name}: FAILED {e}"
            time.sleep(2 ** i)
    if body[:4] == b"%PDF":
        pdf = os.path.join(d, name + ".pdf")
        with open(pdf, "wb") as fh:
            fh.write(body)
        subprocess.run(["pdftotext", "-layout", pdf, out], check=True, stderr=subprocess.DEVNULL)
    else:
        with open(out, "w", encoding="utf-8") as fh:
            fh.write(page_text(body.decode("utf-8", errors="replace")))
    return f"{name}: {os.path.getsize(out):,} bytes"


if __name__ == "__main__":
    os.makedirs(sys.argv[1], exist_ok=True)
    with cf.ThreadPoolExecutor(4) as ex:
        res = list(ex.map(lambda n: fetch(n, sys.argv[1]), URLS))
    print("\n".join(res))
    sys.exit(any("FAILED" in r for r in res))
