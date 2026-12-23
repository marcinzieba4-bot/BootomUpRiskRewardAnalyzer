# Batch DE, UBER, DSV, FER, EMR, TDG, PH, TT, GEV: state of the coordinating session

Coordinator: session_01XUZFMiYafPFa3Qa6CJ9EdW, branch claude/relaxed-faraday-qj3vi4. Temporary folder: retro/briefs/ leaves the repository before the merge.

- **Condition of the owner:** start only when the other coordinator has finished. That is session_01XUZFMjDXUJ2hFYyFgeHeq9 (TSLA, HD, MCD, ABNB,
  AMZN, HLT, BKNG, CMG; branch claude/amazing-davinci-w7667s; started 2026-12-23 19:05 UTC). Finished means: its pull request into the
  collection branch claude/peaceful-feynman-bldrsl is merged. The batch before it (HAL to RHO) is merged: pull request 20, d806c81435, 140 stocks.
- **Then:** fetch the collection; `git checkout -B claude/relaxed-faraday-qj3vi4 origin/claude/peaceful-feynman-bldrsl`, bring back this folder, run
  `python3 retro/briefs/coordination/slots.py <short sha> <stocks>`, compile firewall.py, commit, push; start the first nine sessions.
- **Sessions (37):** DE, DSV, FER, EMR, TDG, PH and TT in 2008-2009, 2010-2013, 2014-2017, 2018-2021, 2022-2026, one after the other per stock (each
  builds on the branch before it); UBER and GEV in one session each. Branches claude/<ticker>-retro-<range>, tag
  retro-batch-de-uber-dsv-fer-emr-tdg-ph-tt-gev, sparse checkout retro, data, scripts, reports, routines, staging/retrospective/<T>.
- **Each finished range:** chk.sh T RANGE BASE_REF, read its log, then mrg.sh. Archive a session only after its branch is checked and merged.
- **Index:** staging/retrospective/index.json is 92,480,612 bytes for 128,545 entries (about 719 bytes each); GitHub refuses files over 104,857,600.
  The batch before this one adds about 6,800 entries and this one about 7,500: about 102.7 million bytes. Measure before the pull request; if it does
  not fit, stop and ask the owner before changing the index format.
- **Known questions:** FER.MC's prices before December 2009 look like Cintra's, not Grupo Ferrovial's (brief); DSV's own investor site refuses us.
- **LATER_POINTERS** in tickers.py feeds the prompts of the later ranges; it is never a source.
- **The batch behind this one:** session_01XUZFMhcTYeLeDyuxfFpUks (BA, ETN, RTX, SIE, SU, AIR, RHM, ORLY, ADS, MBG) says it waits for our merge and takes the
  158th to 167th places after GEV. Its taxonomy anchors don't overlap ours (checked). After our merge, send it one message with the merge commit and the
  last ticker. It measures the index at 88.2 MiB now, about 97 after ours, and suggests one entry per line instead of indented JSON (about 83 after ours):
  a change to shared code, needed in our merge only if the rebuild gets near 100 MiB.
