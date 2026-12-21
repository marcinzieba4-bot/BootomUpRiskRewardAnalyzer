#!/usr/bin/env python3
"""Cache the 13 issuer announcements after the initial common dividend."""
from argparse import ArgumentParser
from pathlib import Path
import time
from urllib.request import Request, urlopen

BASE = "https://investor.t-mobile.com/news-releases/news-release-details/"


def main():
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("--filings", required=True, type=Path)
    directory = parser.parse_args().filings / "ir"
    directory.mkdir(parents=True, exist_ok=True)
    slugs = ["t-mobile-declares-quarterly-cash-dividend" + suffix
             for suffix in [""] + [f"-{index}" for index in range(9)]]
    slugs += [f"t-mobile-announces-{rate}-quarterly-dividend-increase" for rate in (35, 16, 15)]
    for slug in slugs:
        path = directory / (slug + ".html")
        if not path.exists():
            request = Request(BASE + slug, headers={"User-Agent": "Mozilla/5.0 (compatible; financial research)"})
            with urlopen(request, timeout=60) as response:
                body = response.read()
            if b"field--name-field-nir-news-date" not in body:
                raise RuntimeError(f"Check investor relations page for {slug}")
            path.write_bytes(body)
            time.sleep(1)
        print(path)


if __name__ == "__main__":
    main()
