# Experiment system

Goal: find, as fast as possible, what gets this channel more views, watch time and subscribers.
Budget: Claude Pro plan, shared with an 8-runs-a-day LinkedIn task. ONE run a day, 6 Shorts per run,
plus cheap in-run experiments that cost almost nothing (title edits, compilations). Never add runs.

## Daily design: 2 controls + 4 variants (6 Shorts)
- **Controls (2)** = the current best recipe (see "Current best recipe" below; start: record-breaker format,
  number hook in the first 2 s, 30–38 s, navy).
- **Variants (4)** = the control with **exactly one variable changed**. Run TWO experiments a day, two Shorts
  each (the next two untested variables in the backlog), so each level gets 2 Shorts of evidence per day.
- Topics still differ (never repeat a project); keep topic category comparable when possible.
- Write the experiment id in the Short's LOG line and in `performance.csv` column `experiment`
  (e.g. `E03-length:20s`, `control`).

## Backlog (test top to bottom; re-test winners after ~2 weeks)
| id | variable | levels |
|---|---|---|
| E01 | hook type | big number · question · "impossible" claim · "POV: you're driving…" |
| E02 | length | ~20 s · ~30 s · ~45 s |
| E03 | loop ending | last line flows back into the first line vs plain CTA ending |
| E04 | pace | voice speed 1.0 · 1.15 |
| E05 | voice | am_michael · bm_george · am_fenrir · af_heart |
| E06 | theme | navy · graphite · forest · rust · steel |
| E07 | title style | statement · question · number-first · "India's…"/country-first |
| E08 | topic category | transport · energy · water · space · cities/data · India-specific |
| E09 | posting slot | 09:00 · 14:00 · 20:00 IST (already rotates; compare across days) |
| E10 | CTA | "follow for daily megaprojects" vs a comment question ("Would you drive it?") |
| E11 | series branding | "Megaproject #N" in kicker vs none |
| E13 | visual style | classic diagrams vs sketch (doodles + Bolt) — and each new style as it's built |
| E12 | first frame | headline on screen at 0 s vs number counter at 0 s |

## Free experiments (no new video needed)
- **Re-title test**: at the 72 h checkpoint, any Short below the channel median views gets ONE new title in a
  different title style (Windsor `update_video_details`). Log old/new title in NOTES.md; compare at 7 days.
- **Weekly compilation (watch hours)**: every Sunday run, also build a long-form video from the week's Shorts with
  `python3 engine/compile.py videos/weekly-YYYY-WW.mp4 videos/<this week's Shorts in order>`, commit, and upload it
  public (not a Short: no #Shorts) titled like "7 Megaprojects That Will Change the World — Week N", with the
  chapter list the script prints in the description, category 28. Shorts-feed views don't count toward the
  4,000 watch hours; long-form does. Compare its watch time week to week.

## Reading results
- Judge at the 72 h checkpoint; confirm at 7 days. Primary metric: views; then avg_view_pct, ret_hook,
  subs per 1,000 views. A level "wins" if it beats the control by ≥ 25% on views or ≥ 10 points on avg_view_pct
  across at least 2 Shorts; otherwise "no clear difference" — keep the control's level.
- Winners update "Current best recipe" immediately. Keep a results table below.

## Current best recipe
- (2026-12-03, editor's call after zero traction, before data) style: sketch + Bolt · hook: curiosity gap/tension
  in < 3 s, finished image at frame 0 · length: 22–32 s · ending: loop line, no CTA card (E03 adopted as default;
  re-test a CTA ending later) · engine motion + SFX on · voice: rotate · title: curiosity gap < 50 chars.
  Shorts before 012 used the old recipe (fade-in hook, CTA card, no SFX): compare old vs new as "E14 recipe v2".
- (2026-12-04, from data) + line 2 escalates the hook (twist/stakes), never a name + spec line. Baseline to beat:
  engaged/views 29%, ret at end 8%.

- (2026-12-05, from data) hook = a question or problem→solution tension (003 pattern) over a bare big number;
  complete ending + spoken follow line (owner rule). Searchable "<name> explained:" first line (search drove Khavda).

- (2026-12-06, from data) the feed scaled the two Shorts whose hook is a CONCRETE TRANSFORMATION in one sentence
  (009 "sell Australian sunshine to Singapore by cable" 966 views +2 subs; 008 "3 hours becomes 15 minutes" 317 views),
  both ~25–30 s, both classic with a counter at frame 0. Both lost ~30 pts at a spec line 2 — the line-2 twist rule is
  now the single biggest fix. Recipe: transformation hook + counter at frame 0 + twist line 2 + 25–32 s + follow line.

- (2026-12-07) no change to the recipe: the 12-04 v2 Shorts got no feed tests, so there is no new evidence. Hold the
  12-06 recipe; trim to ≤ 32 s (12-07 Shorts ran 33–37 s).

- (2026-12-08) no change: 7-day data on 001–007 confirms line 2 is where the old Shorts died (002, 015 lose ~75 pts at 13–27%).
  017–029 still have no analytics (lag). Hold the 12-06 recipe; keep 25–32 s (today 30–37 s).

- (2026-12-09, from data) style is not the gate: cinema 017 (650 views, 58% engaged, 2 comments) and sketch 018 (246, +1 sub) both won
  feed tests with a CONCRETE one-sentence hook. Recipe: concrete hook naming a whole industry or place ("every steel beam…") +
  explain-why line 2 + India angle + any style (rotate) + 30–36 s + follow line. Post 1–2 a day, spaced: only the first 1–2 uploads
  of a day got feed tests (12-06: 017/018 tested, 019–024 not).

- (2026-12-10, from data) no feed tests since 12-06 (022–031 got ~40 feed views in total), while SEARCH reliably brings views to named projects
  (025 19/20, 010, 011 after re-title). Recipe adds: the searchable project/place name in the title (name-first or hook + name), "<name> explained:"
  line 1, Hindi line for India — on top of the 12-09 concrete-hook recipe for the feed.

- (2026-12-11, from data) no change to the feed recipe (no new feed tests to learn from: only 030 got a second small wave, 17% engaged).
  E17 final: searchable name/claim re-titles add a slow search tail (011 9 → 22, 014 4 → 10, 001 4 → 8; 12-10 name-first batch already
  022 11 → 20, 025 20 → 29, 028 6 → 11). So every new upload is name-first ("<Project>: <hook>") from 039 on (E19 tracks it).
  Length crept to 42 s on 039/040 — trim to ≤ 36 s next run.

- (2026-12-12, from data) no change to the feed recipe. 030's curve shows a line 2 that EXPLAINS ("The trick: …go under it") still loses ~30 pts:
  line 2 must add conflict or stakes (a reversal, a rival, a risk). Name-first titles confirmed again (E17b question re-titles flat). New
  chalkboard style enters the E13 rotation (041). Keep ≤ 36 s.

- (2026-12-13, from data) no change to the core recipe, one sharpening: three paradox/wordplay hooks in a row (030, 032, 033) failed small feed
  samples at 11–20% engaged, while both 12-06 winners named a concrete physical industry or resource with stakes. Hooks = a concrete physical claim
  with a number on screen at frame 0 (043 "gas plant → sunshine factory", 044 "200 million litres per ship"); no clever framings. Keep ≤ 36 s.

- (2026-12-14, from data) no change to the feed recipe (no new feed tests). 7-day finals 022–029 confirm the search floor: the only Shorts that
  kept growing carry a name people type (Delhi–Mumbai Expressway 33 search views, Fervo 16, Gibraltar 16). Every new Short = concrete number hook at
  frame 0 (feed) + a high-search project name first in the title (search). Keep ≤ 36 s.

- (2026-12-15, from data) no change to the recipe. 035 (017-pattern follow-up) got a feed sample but only 32% engaged; every feed sample since 12-06
  stalls at 40–80 views. Keep concrete physical claim + visual at frame 0, conflict line 2, searchable name first in the title; keep ≤ 36 s.

## Results
| experiment | levels compared | Shorts | result | decided |
|---|---|---|---|---|
| E01 hook type | big number (002, 006 controls) vs question (003, 005) | 4 | 72 h: question avg_view_pct 72.6 / 58.4 vs number 31.5 / n.a.; engaged 59% / 40% vs 32% / 0%. Question wins by >10 pts on avg viewed across 2 Shorts (views small: 22/10 vs 105/1) | 2026-12-05: QUESTION / curiosity hook adopted (provisional, re-test at higher views) |
| E02 length | ~20 s (004 17 s, 009 25 s) · ~30–38 s (controls) · ~45 s (007, 48 s; 017 45 s) | 6 | 72 h: 17 s Brenner only 9% engaged — short length doesn't rescue a weak hook; 007 dead (never tested) | no clear difference yet |
| E14 recipe v2 | old (001–011) vs v2: frame-0 hook, motion+SFX, loop ending (012 onward) | 4 | 72 h: v2 012/013/014/016 = 5/38/4/1 views (feed barely tested them; 013's test failed, 18% engaged) vs old 008/009 = 317/966. Distribution, not retention, was the limit — maybe caution after the upload-limit episode, maybe abstract hooks | 2026-12-07: inconclusive; keep v2 engine (it can't hurt retention), judge again on 017–024 |
| E13 visual style | classic (008 control, 009) vs sketch + Bolt (010, 011, 013) vs cinema (016, 017, 022) | 8 + matched set 025–029 | 72 h: classic 317 / 966 views vs sketch 36 / 9; 72 h 12-09: cinema 017 650 views (58% engaged), sketch 018 246 (+1 sub), classic 019 13; avg viewed classic 52 / 46 vs sketch 34 / 70. Classic wins views >25% across 2 Shorts, but the classic pair also had the stronger hooks (confound). Cinema: no data yet. 72 h 12-07: sketch 013 failed its feed test (18% engaged); cinema 016 never tested (1 view). Matched test 12-07: same recipe in classic 025/028, sketch 026/029, cinema 027 | 2026-12-09: no style wins on its own — all three have won a feed test with a concrete hook; keep rotating styles, judge on the matched set 025–029 |
| E18 uploads per day (observational) | 1st–2nd vs 3rd+ upload of the same day (12-03, 12-06) | 13 | 12-06: 1st 650, 2nd 246, 3rd 13, 4th–9th 0–5 views at 48–72 h; 12-03: 1st/3rd tested (379/1,199), 2nd/4th small | 2026-12-09: provisional — 1–2 Shorts a day, spaced; extra same-day uploads look wasted |
| E17 re-titles (free) | 001 place-first, 006 time-shift, 007 question, 011 claim, 012 tension, 014 metaphor, 016 number — all applied 12-08 05:20 IST | 7 | ~48 h: 011 ~9→20 (17 from search), 014 4→10, 012 5→6, others flat | 2026-12-11 FINAL: 011 9 → 22 (19 search), 014 4 → 10, 001 4 → 8; 006/007/012/016 ±1. Name/claim titles win (search); adopted for re-titles and new uploads |
| E15 winner follow-up | 020 Kedarnath (Zojila pattern), 021 Xlinks (Sun Cable pattern) vs originals; 035 Brevik cement (017 Stegra pattern) | 3 | 72 h: 020/021 1 view each — never tested (4th/5th uploads of the day). 035 at 72 h (12-15): 57 views, 51 feed, 32% engaged, 1 share vs 017's 665 / 58% | 2026-12-15: follow-ups don't inherit the winner's reach; the pattern helps (035 beat paradox hooks) but isn't enough alone |
| E17b re-titles 12-09 (free) | 019, 020, 021 → question style | 3 | 12-12: 13 → 16, 1 → 2, 1 → 3 (flat) | 2026-12-12 FINAL: question titles don't help; name-first stays the re-title style |
| E16 batch vs spaced posting (owner, 7 Dec) | Uploader runs 7–10 Dec: alternate Shorts go live together at 19:00 IST (E16-batch) vs spaced 2 h apart (E16-spaced). Compare 24 h views, avg % viewed and Shorts-feed share per group, matched on style where possible. If batch ≥ spaced, recommend to the owner 2 batches/day (e.g. 13:00 + 19:00); else keep spaced. Uploader returns to spaced from 11 Dec unless the owner chooses batch. | 8 | final 12-12: batch 025/027/029/031/032 = 34/0/4/10/15 vs spaced 026/028/030 = 12/11/82; only one feed test (spaced 030) | 2026-12-12 FINAL: no measurable difference; keep spaced (moot under the 1 upload/day limit) |
| E17c re-titles 12-10 (free) | 022, 023, 024, 027, 029 → name-first search titles ("<Project>: <hook>") | 5 | 12-13: 20 → 22, 13 → 13, 5 → 7, 0 → 0, 2 → 4 (all gains from search) | 2026-12-13 FINAL: small search tail; name-first stays default |
| E13 blueprint 2nd test | 038 Nusantara (blueprint) vs 037 Pinnapuram (classic control) | 2 | queued | — |
| E17c interim (12-11, ~24 h) | name-first re-titles 022–029 | 5 | 022 11 → 20, 023 8 → 13, 024 4 → 5, 027 0 → 0, 029 0 → 2 (+ un-retitled 025 20 → 29, 028 6 → 11 also growing via search) | final 12-13 |
| E17d re-title 12-11 (free) | 031 → "Ladakh 13 GW solar: power from the roof of India" (name-first) | 1 | 8 → 11 | 2026-12-14 FINAL: flat (low-search name) |
| E19 name-first title at upload | 038 Nusantara, 039 Jeddah Tower, 040 Vadhavan (name-first) vs hook-only titles 030–037 | queued | measure 7-day YT_SEARCH views per Short | — |
| E17e re-title 12-12 (free) | 032 Kiruna → "Kiruna: the Swedish town that is moving east" (name-first) | 1 | 15 → 17 (search 4) | 2026-12-15 FINAL: flat |
| E13 chalkboard 1st test | 041 IIT Madras hyperloop (chalkboard, new style) vs 042 Stad Ship Tunnel (classic control) | 2 | queued | — |
| E17f re-title 12-13 (free) | 033 → "Grand Paris Express: a metro that skips Paris" (name-first) | 1 | 45 views at re-title | compare 12-16 |
| E20 hook concreteness (observational) | concrete physical claim + number (017, 018, 043, 044) vs paradox/wordplay (030, 032, 033, 038, 039) | 9 | 12-13: paradox 030/032/033 failed feed samples at 11–20% engaged; concrete 017/018 won at 43–58% | judge when 043/044 are live |
| Weekly compilation 12-13 | weekly-2026-50 built, not uploaded (1/day slot kept for Shorts) | — | weekly-2026-49 ≈0 views after 6 days | upload only with spare capacity |
| E17g re-title 12-14 (free) | 034 → "NEOM green hydrogen: Saudi Arabia bets on sunshine" (name-first) | 1 | 6 → 13 at ~24 h (+6 feed, +2 search) | compare 12-17 |
| E20 concrete hook, 12-14 batch | 045 Onkalo (classic, 100,000-year counter), 046 Perur (sketch, 400 M litres counter) | 2 | queued | judge with 043/044 |
| E13 blueprint 3rd test + E20 | 047 Kulasekarapattinam (blueprint, concrete "stop swerving" hook, Indian) vs 048 Hornsea 3 (classic counter, control) | 2 | queued | — |
