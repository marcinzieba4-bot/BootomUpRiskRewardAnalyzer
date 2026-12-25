"""fastrun.py ARGS...: retro/retro_tool.py ARGS (run from the checkout), with a substring test before the anachronism regexes.
A later name is skipped only when its letters appear nowhere in the model, ignoring case; the original pit_checks judges all others. Names with a
non-ASCII letter are never skipped, and a model holding a character that folds onto an ASCII letter (U+017F, U+212A, U+0130, U+0131) gets the full list."""
import os, sys
sys.path.insert(0, os.path.join(os.getcwd(), "retro")); import retro_tool as rt
full = rt.pit_checks
def quick(g, src, tax):
    if any(c in src for c in "\u017f\u212a\u0130\u0131"): return full(g, src, tax)
    low = src.lower(); a = tax["anachronisms"]
    return full(g, src, {**tax, "anachronisms": {**a, "terms": [t for t in a["terms"] if not t["term"].isascii() or t["term"].lower() in low]}})
rt.pit_checks = quick
if __name__ == "__main__": rt.main()
