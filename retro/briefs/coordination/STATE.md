# Batch DE, UBER, DSV, FER, EMR, TDG, PH, TT, GEV: state of the coordinating session

Coordinator: session_01XUZFMiYafPFa3Qa6CJ9EdW, branch claude/relaxed-faraday-qj3vi4. Temporary folder: retro/briefs/ leaves the repository before the merge.

- **Condition of the owner** (start only when the other coordinator has finished): met on 2026-12-23 21:53 UTC. Pull request 21 (TSLA, HD, MCD, ABNB, AMZN,
  HLT, BKNG, CMG) is merged: the collection claude/peaceful-feynman-bldrsl is at dafb92a214 with 148 stocks. Places 149 to 157 are reserved on this branch.
- **Sessions (37):** DE, DSV, FER, EMR, TDG, PH and TT in 2008-2009, 2010-2013, 2014-2017, 2018-2021, 2022-2026, one after the other per stock (each
  builds on the branch before it); UBER and GEV in one session each. Branches claude/<ticker>-retro-<range>, tag
  retro-batch-de-uber-dsv-fer-emr-tdg-ph-tt-gev, sparse checkout retro, data, scripts, reports, routines, staging/retrospective/<T>.
- **Each finished range:** chk.sh T RANGE BASE_REF, read its log, then mrg.sh. Archive a session only after its branch is checked and merged.
- **Index:** staging/retrospective/index.json is 96,884,894 bytes for 134,673 entries (about 719 bytes each); GitHub refuses files over 104,857,600.
  This batch adds about 7,500 entries at most: about 102.3 million bytes. Measure before the pull request; if it does not fit, stop and ask the owner
  before changing the index format.
- **Known questions:** FER.MC's prices before December 2009 look like Cintra's, not Grupo Ferrovial's (brief); DSV's own investor site refuses us.
- **LATER_POINTERS** in tickers.py feeds the prompts of the later ranges; it is never a source.
- **The batch behind this one:** session_01XUZFMhcTYeLeDyuxfFpUks (BA, ETN, RTX, SIE, SU, AIR, RHM, ORLY, ADS, MBG) says it waits for our merge and takes the
  158th to 167th places after GEV. Its taxonomy anchors don't overlap ours (checked). After our merge, send it one message with the merge commit and the
  last ticker. It measures the index at 88.2 MiB now, about 97 after ours, and suggests one entry per line instead of indented JSON (about 83 after ours):
  a change to shared code, needed in our merge only if the rebuild gets near 100 MiB.
