#!/usr/bin/env python3
"""
Convert the scanned Iberdrola filings the IBE fact sheet reads into text (retro/README.md, "IBE"), beside each PDF in DIR:

    python3 -I retro/generators/ibe/ocr_ibe.py DIR

The CNMV serves the audited annual accounts (www.cnmv.es/AUDITA/<year>/<nreg>.pdf) and some relevant-fact notices as scanned
images with no text layer. For the accounts only the pages the fact sheet reads are converted (PAGES): each page's own embedded
image (pdfimages, the scan's native resolution) through tesseract (Spanish, --psm 6); the .txt holds one '=== page N ===' block per
page. A notice with no text layer is converted whole at 150 dpi (pdftoppm). Text PDFs (the results presentations and reports) are
converted with retro/tools/pdf2text.py instead. OCR text is what verbatim.py checks the transcribed rows against; every figure the
generator takes from it is also checked against the statement's own arithmetic (gen_ibe.py), since OCR can misread a digit.
"""
import glob
import os
import subprocess
import sys
import tempfile

PAGES = {"9036": [100, 217], "9638": [102, 203], "10329": [120, 232], "10978": [248, 372],
         "11721": [232, 365]}   # P&L and the EPS note (FY2009 from the 2010-2013 batch; FY2010 on have a text layer)
NOTICES = ["84170", "97663"]                                                                     # scanned relevant-fact notices


def ocr_image(path):
    return subprocess.run(["tesseract", path, "-", "-l", "spa", "--psm", "6"], capture_output=True, text=True,
                          env={**os.environ, "OMP_THREAD_LIMIT": "2"}, check=True).stdout


def main(d):
    for nreg, pages in PAGES.items():
        out = []
        for p in pages:
            with tempfile.TemporaryDirectory() as t:
                subprocess.run(["pdfimages", "-f", str(p), "-l", str(p), "-png", os.path.join(d, f"{nreg}.pdf"), os.path.join(t, "im")],
                               check=True)
                imgs = sorted(glob.glob(os.path.join(t, "im-*.png")))
                assert len(imgs) == 1, (nreg, p, "one scanned image per page expected")
                out.append(f"=== page {p} ===\n" + ocr_image(imgs[0]))
        with open(os.path.join(d, f"{nreg}.txt"), "w", encoding="utf-8") as fh:
            fh.write("\n".join(out))
        print(f"{nreg}.txt: pages {pages}")
    for nreg in NOTICES:
        with tempfile.TemporaryDirectory() as t:
            subprocess.run(["pdftoppm", "-r", "150", "-gray", os.path.join(d, f"{nreg}.pdf"), os.path.join(t, "p")], check=True)
            text = "\n".join(f"=== page {n} ===\n" + ocr_image(f) for n, f in enumerate(sorted(glob.glob(os.path.join(t, "p-*.pgm"))), 1))
        with open(os.path.join(d, f"{nreg}.txt"), "w", encoding="utf-8") as fh:
            fh.write(text)
        print(f"{nreg}.txt: whole notice")


if __name__ == "__main__":
    main(sys.argv[1])
