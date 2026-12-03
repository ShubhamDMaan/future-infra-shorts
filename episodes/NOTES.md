# Learnings

- 2026-12-02: channel started; ep 001 Rogfast (navy, am_michael, record-breaker).

## Run log
- 2026-12-02 (run 05:18 IST): channel subs 0. 001 Rogfast had no analytics rows yet (<24 h) — analyse at next run.
  Volume: 6 (default; no performance data yet). Run finished comfortably (~10 min, 6 web searches, no limit warnings).
  Made 002–007: 2 controls (bullet train, Fehmarnbelt), E01 hook:question ×2 (Northern Lights, Khavda),
  E02 length 20s (Brenner, 17 s) and 45s (BAS, 48 s) — one Short per E02 level, so E02 needs one more of each.
  Voice balanced: each pair has one am_michael + one bm_george so voice doesn't confound the experiment.
  Indian share: 3/6 (bullet train, Khavda, BAS).
  Engine: bars scene now accepts `decimals` (needed for 1.5 Mt).
- Next run: first 24 h checkpoint for 001–007; finish E02 (one more ~20 s and ~45 s); start E03 loop ending.
- 2026-12-03 (run 05:18 IST): ANALYTICS BLOCKED — Windsor get_data returned "daily YouTube API quota of Windsor.ai is used
  up" (resets midnight PT = 13:30 IST), twice. 001–007 have NO 24 h data; logged as 24h-missed in performance.csv.
  Uploads (execute_action) still worked. Windsor is on a TRIAL plan (force_refresh unavailable) — owner should check
  it hasn't expired. Next run: read 001–011 together (001–007 at ~72 h, 008–011 at ~24 h).
  Volume: 4 (down from 6) — no performance evidence to justify 6, and the analytics quota failure risked a backlog.
  Not a spam/restriction signal. Run finished comfortably (~10 min, 4 web searches + 1 fetch, no limit warnings).
  Made 008–011: control (Zojila, classic), E02 20s (Sun Cable, 25 s, classic), E13 sketch ×2 (sand battery, PFBR) —
  first sketch-style Shorts on the channel. Styles 2 classic / 2 sketch. Indian 2/4 (Zojila, PFBR).
  Slots for 4/day: 07:30, 12:20, 17:10, 22:00.
  Engine gotcha: sketch fonts (Caveat/PatrickHand) can't draw "→" — it renders as a box. Use words in sketch Shorts.
- Next run: analytics first; if data arrives, decide E01 (hook) and E02; one more ~45 s Short for E02; E03 loop ending.
- 2026-12-03 12:45 IST (owner live: "zero subscribers, step up your game"): diagnosed classic hook frame 0 as near-black
  (fade-in) + text-on-gradient look. Engine upgraded (frame-0 hook, camera punch/push, SFX). New retention rules in
  GUIDE.md, recipe v2 in EXPERIMENTS.md. Made 012-medog-mega-dam (sketch, am_fenrir, loop ending, 31 s) — upload
  rate-limited twice by YouTube; NOT UPLOADED. Next run: upload 012 first (as a normal slot), then the day's Shorts.
  Next run must read analytics for 001–011 (quota resets 13:30 IST) and look at where viewers drop.
- 2026-12-04 02:20 IST (owner live, asked for hashtags/SEO): all 11 Shorts (001–011) got new descriptions (searchable
  first line, Hindi line for Indian topics, comment question, subscribe line, broad-first hashtags) and expanded tags
  via update_video_details — titles unchanged (keeps the 72 h re-title test clean). Metadata checklist now in GUIDE.md.
  UPLOADS BLOCKED: upload_video has returned "YouTube rate-limited the upload" on every try since 2026-12-03 12:40 IST
  (4 tries over ~14 h), while metadata updates work. Likely a channel-level upload cap (new/unverified channel; 13 uploads
  in 2 days incl. a duplicate Rogfast MTjmi4k-P9E) — owner asked to verify the channel and check Studio.
  012-medog-mega-dam still NOT uploaded. Run rule until uploads work: try ONE upload first (012); if it is
  rate-limited, make at most 2 new Shorts, commit them, and stop — don't pile up a backlog. Treat as a possible
  restriction: cap volume at 3/day for a week once uploads resume.
