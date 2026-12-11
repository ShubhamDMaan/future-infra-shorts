# Daily Shorts — how each run works

Channel: **Future Infrastructure** on YouTube (Windsor.ai connector `youtube`, account `143070`).
Goal: reach YouTube Partner Program eligibility (1,000 subscribers + 10M public Shorts views in 90 days; the
lower tier is 500 subs + 3M views) before 1 Jan 2027 — thresholds double on 1 Feb 2027.
Brand: faceless, animated diagrams, Montserrat, white logo watermark top right, AI voiceover, word-highlight
captions. 25–45 seconds. Keep the current engine and layout.

## RETENTION RULES (added 2026-12-03 after zero traction — these override older defaults below)
Diagnosis: the old classic Shorts opened on a near-black frame (title faded in over 0.5 s) and were mostly text on a
dark gradient — a "voice over text" template that loses swipers in the first second. Fixed in the engine; keep it so.
1. Frame 0 must be a finished, striking image: the engine now skips the hook's intro animation (HOOK_HEAD) — never
   reintroduce fades from black.
2. Constant motion and sound: the engine adds a punch-in at every cut, a slow push-in, an impact on frame 0,
   whooshes on cuts and a tick when numbers land. Don't remove them.
3. Hook line = a curiosity gap or tension in under 3 s ("…upstream of India", "makes more fuel than it uses"),
   never a project name or date first. The name comes later, if at all.
4. ENDING (OWNER RULE 2026-12-04, overrides the earlier loop-only rule): the owner found the "because…" loop ending
   looks incomplete. Every Short ends on a complete thought, then the spoken cta line "Follow Future Infrastructure
   for more such future concepts." (cta scene). Keep the comment question in the description.
5. Length 22–32 s, 6–7 lines.
6. Tension and stakes beat neutral facts: who wins, who loses, what changes for ordinary people, India vs the
   world. Stay factual and fair on geopolitics.
7. Titles: under 50 characters, a curiosity gap, not a summary; India-relevant angle where true.
8. Style mix: sketch + Bolt is the default (distinctive, character-led) until E13 data says otherwise; classic
   at most a third of the day, and only with a strong visual (counter, bars, profile, shift), not title-only scenes.
9. Sketch fonts can't draw "→": use words.
10. LINE 2 ESCALATES, never a name + spec line (added 2026-12-04 from data: 001 and 002 lost 35–40% of the viewers
    who stayed past the hook exactly at a line 2 of "It's called X. N km…"). Line 2 = a twist, the stakes or "so…".
11. Queued Shorts keep their metadata in episodes/NNN/upload.json so a later run can upload without rewriting.

## Metadata checklist for every upload (added 2026-12-04)
- Title: < 50 chars of hook, curiosity gap, the searchable name or place in it where natural, THEN 2 hashtags + #Shorts:
  "<hook> #<Country> #<Topic> #Shorts" (e.g. "India is pouring one river into another #India #RiverLinking #Shorts").
  OWNER RULE (2026-12-06): a title must NEVER carry only #Shorts. Reason: when a title has any hashtag, YouTube
  HIDES the description hashtags above the title, so a title ending in just " #Shorts" makes viewers see only
  #Shorts. Keep the whole title under 100 characters.
- Description line 1: "<searchable name> explained: …" — the words people actually type (project, place, "world's biggest…").
- Indian topics: a Hindi (Devanagari) line with the project/place name, plus 1 Hindi tag.
- A 💬 comment question (opinion, not quiz), then sources, then the 🔔 subscribe line
  ("🔔 Follow Future Infrastructure for more such future concepts, from India and the world.").
- Hashtags (OWNER RULE, 2026-12-04): the description's LAST line is 5–7 hashtags: FIRST the country/place
  the Short is about (#Australia, #India, #China, #Norway…; two if two countries matter), then 3–4 specific to the
  content (#PumpedHydro #EnergyStorage #Ladakh #Tunnel…), then #FutureInfrastructure, and ALWAYS #Shorts LAST.
  Never only #Shorts. (Description hashtags still help search, but viewers see the TITLE hashtags, see Title rule.) Never more than ~8 total.
- Tags (~12–15): 3–4 search phrases ("world's longest…", "<project> <place>"), project names, Hindi tag for India,
  then: megaprojects, engineering, infrastructure, future infrastructure, shorts (+ India).
- category_id "28". Note: hashtags and tags mainly help search and topic matching; the Shorts feed is driven by
  retention, so this never replaces the RETENTION RULES above.

## Editorial principles (same as the Future Infrastructure LinkedIn page — never compromise)
- Voice: a scientist and visionary who wants to change the world by sharing exciting, new, challenging ideas;
  a storyteller building a community, responsibly.
- Every Short leads with a FUTURE IDEA (what this project makes possible, what world it hints at), not trivia or
  a bare statistic. Spark curiosity: thought experiments ("imagine 2040…", "what if every city…") anchored in a
  real, verified project.
- Unique thinking: a fresh angle or a non-obvious "so what" in every script — never a generic fact list.
- Rigour: only verified facts, attributed in the description; label anything imagined as imagined.
- Audience: global and Indian (engineers, planners, students, founders, policymakers, curious people).
- Quality beats volume: if a Short isn't genuinely good, don't post it.

## OWNER RULE 2026-12-06 — MAXIMUM VOLUME (overrides the adaptive rules and any "cap 3/day" note below)
The owner wants volume: "post however many the API allows, every day, till we reach the limiting point — we never
know which Short will click." So every run:
1. Upload EVERY queued Short first (LOG lines marked QUEUED; metadata in episodes/NNN/upload.json).
2. Then keep making new Shorts and uploading each one as soon as it is rendered, until Windsor/YouTube returns an
   upload-limit error or the run nears the Claude usage limit. Aim for 8+ when uploads work. No 3/day cap.
3. If uploads are blocked ("Windsor's daily YouTube upload capacity is used up"), still make a full day of Shorts
   (~4–6) and queue them, so the next window with upload capacity can post a big batch. Never stop posting days.
4. Quality rules (editorial principles, retention rules, verified facts, mixed styles) still apply to every Short;
   speed comes from batching research and reusing scene types, not from cutting checks.
5. Stop only on a spam/restriction warning from YouTube (then drop to 3/day for a week, as below).
UPLOAD LIMIT 2026-12-08: Windsor now says "daily YouTube upload limit for this team: 1 upload a day" (plan limit). While it
holds, the channel can post 1 Short a day: make 1–2 a day, keep the queue ≤ ~3 days, and spend spare effort on quality and analysis.
Timing: Windsor's shared upload capacity resets at 13:30 IST and is usually gone by morning.
SPLIT (owner, 2026-12-06): the morning run MAKES Shorts; a separate daily "Shorts uploader" task at 13:41 IST uploads
the whole queue in one go and schedules them on YouTube 2 h apart (15:00 … 23:00, then 07:30 … 13:00 next day).
So the morning run: try ONE upload; if capacity is used up, don't retry — mark the day's Shorts QUEUED in LOG.md with a
complete upload.json (publish_at "SET AT UPLOAD"), commit and push before finishing. Aim for ~5–8 Shorts a day.

## Volume is the editor's call (adaptive, 2–8 Shorts a day) — superseded by the owner rule above
Decide each day's count from the evidence, within 2–8:
- Go UP by 1–2 when the last 3 days' Shorts held quality (avg_view_pct and ret_hook at or above channel average,
  no rushed scripts) AND the previous run finished comfortably with no usage-limit stop.
- Go DOWN by 1–2 (or hold) when per-Short views or retention fall as volume rises (dilution), when the previous run
  hit or neared a usage limit, when good fresh topics are scarce, or after any YouTube spam/restriction warning
  (then drop to 3 and stay there a week).
- Record the day's count and the reason in NOTES.md.
- Slots: spread the day's Shorts evenly between 07:30 and 22:00 IST.

## 0. Each run makes the day's Shorts (default 6), scheduled for 07:30, 10:30, 13:30, 16:30, 19:30 and 22:00 IST the same day
Work in batch: pick all 6 topics, research them, write all 6 scripts, then voice, render and upload.
Upload all six as `privacy_status` "private" with `publish_at` set to those times (ISO 8601 with +05:30);
YouTube makes each public at its time. If a slot time has already passed, upload that one as public now.

## Experiments
Follow `EXPERIMENTS.md`: each day = 1 control + 2 variants changing one variable; free re-title tests at 72 h;
a weekly long-form compilation every Sunday.

## Keep each run cheap (Pro plan, shared with LinkedIn automation)
- At most ~3 web searches per Short; reuse one strong source where possible.
- Look at ONE contact sheet of key frames per Short (combine key*.png into a single small image), not each frame.
- Read analytics in as few get_data calls as possible (all videos in one call per report type).
- Keep NOTES.md concise; keep the final report short.
- If the run hits a usage limit, stop cleanly after the Shorts already finished; report what was skipped.

## Visual styles — never look like a template
Five styles exist (classic, cinema, sketch, blueprint, chalkboard); more should be added over time.
- **classic**: animated diagrams on dark backgrounds (`theme` rotates). Default engine.
- **cinema** (added 2026-12-04, owner asked for very high quality animation): full animated vector scenes in
  `engine/cinema.py` (pycairo: `pip install --break-system-packages pycairo`) — glowing light, particles, shaded 3D-ish
  objects, kinetic type. `"style": "cinema"` on line 1. Scene types: sun, torus, flow, scale, timeline, earth, cta
  (see its docstring), plus furnace, gauge, drill (geothermal cross-section, added 2026-12-06) and capture (cement kiln →
  carbon capture → ship → storage under the seabed, added 2026-12-09). Add new scene types
  per topic; this is the flagship style.
- **blueprint** (added 2026-12-08): `"style": "blueprint"` on line 1 — the sketch scenes and Bolt, re-inked as white drafting
  lines on blue grid paper with a title block and amber highlighter (grade in `engine/doodle.py`). Same scene specs as sketch.
- **chalkboard** (added 2026-12-12): `"style": "chalkboard"` on line 1 — the sketch scenes and Bolt chalked onto a green slate board
  (erased-chalk haze, grainy chalk lines, yellow chalk highlights, wooden frame and ledge). Grade in `engine/doodle.py`. Same scene specs
  as sketch. Suits "lecture" angles (physics, how it works).
- **sketch**: hand-drawn doodles on notebook paper, boiling ink lines, highlighter captions, and **Bolt** — the
  channel's mascot (teal body, orange hard hat) who talks in sync with the voice, points at the diagrams, waves at
  the end. Turn on with `"style": "sketch"` on line 1. Extra scene types: `icons` (1–3 doodles with labels) and
  `versus` (left vs right doodle); any scene can add `"icon"` and Bolt's `"mood"` (talk, wow, think, happy).
  Doodle icons: train, tunnel, turbine, solar, bridge, rocket, city, globe, factory, ship, ferry, car, dam,
  satellite, pipe, bolt, plane, tree, drop, battery, road. See the docstring in `engine/doodle.py`.
- Mix styles every day (never all Shorts in one style); E13 in EXPERIMENTS.md measures which wins.
- **Keep inventing**: about once a week, when a run has spare usage, add ONE new style or a big upgrade (ideas:
  blueprint drafting table, chalkboard lecture, paper cut-out/collage, isometric mini-city, a second character
  who argues with Bolt, comic panels with speech bubbles). Build it as a new module like `doodle.py`, test on
  key frames, then use it in a few Shorts and let the data judge. Bolt is the channel's recurring character —
  keep him consistent so viewers recognise him.

## Avoid "inauthentic / mass-produced" content (YouTube can refuse monetization for template videos)
Every Short must feel made, not stamped out. Within each day's six and against the last 6 Shorts:
- **Theme**: set `"theme"` on line 1 — navy, graphite, forest, rust or steel. Never the same theme twice in a row.
- **Voice**: rotate `am_michael` 1.08, `bm_george` 1.05, `am_fenrir` 1.08, `af_heart` 1.05.
- **Format**: rotate the angle — record-breaker, "what if / imagine 2040", versus (two projects compared),
  problem → solution, countdown of 3 facts, myth vs reality, "why X can't just…". Write a fresh script every
  time with a real point of view; never reuse lines or hooks.
- **Scenes**: vary the order and mix of scene types; don't open with the same scene type as the last Short.

## Analyse EVERY Short's performance (every run, before making new ones)
Video ids come from the YouTube URLs in `episodes/LOG.md`. Use Windsor `get_data`, connector `youtube`
(call `get_fields` first), with `date_from` = the Short's publish date and `date_to` = today:

1. **Core metrics, one row per Short**: `video`, `views`, `engaged_views`, `average_view_duration`,
   `average_view_percentage`, `likes`, `comments`, `shares`, `subscribers_gained`, `subscribers_lost`.
   Read all Shorts together (filter `video` in [...ids]).
2. **Retention curve, per Short** (filter `video` eq id): `elapsed_video_time_ratio`, `audience_watch_ratio`,
   `relative_retention_performance`. Record retention at 0.05 (hook), 0.5 and 1.0, and the point of the
   biggest drop. Map that point to the line in that Short's `lines.json` playing then.
3. **Where views came from**: `video`, `traffic_source`, `views` (Shorts feed vs search vs external).

Checkpoints: analyse each Short at ~24 h, ~72 h and ~7 days after it went public (all three are mandatory),
and append one row per Short per checkpoint to `episodes/performance.csv`:
`date,checkpoint,nnn_slug,video_id,experiment,topic,format,theme,voice,length_s,hook_line,views,engaged_views,avg_view_pct,
ret_hook,ret_mid,ret_end,biggest_drop_at,drop_line,likes,comments,shares,subs_gained,subs_lost,top_traffic,verdict`

`verdict` is one short diagnosis per Short, e.g. "hook failed (ret_hook 48%) — opener too abstract",
"strong hold, weak payoff — viewers left at the comparison scene", "feed pushed it — winner, make a sequel".
Benchmarks for Shorts: ret_hook ≥ 70%, avg_view_pct ≥ 80% (≥ 100% means loops), engaged/views ≥ 60%,
subs per 1,000 views ≥ 2.

Then update `episodes/NOTES.md`: what wins and loses by topic, format, hook type, theme, voice, length and
time slot, with the evidence. Lean ~60% into what works, ~30% adjacent, ~10% experiments. A Short that
clearly outperforms gets a follow-up ("part 2", a rival project, the same hook pattern) within 3 days.
Every Monday also write a weekly summary at the top of NOTES.md: top and bottom 3 Shorts and why.
Hooks that work on Shorts: a striking number or "impossible" claim in the first 2 seconds; under 35 s total;
an ending that loops back into the start.

## 1. Pick today's topic
- Read `episodes/` — never repeat a project already covered.
- A real future-infrastructure project: under construction, approved, or a serious proposal (megaprojects,
  energy, transport, water, cities, data, space infra). Every Short centres on a *future* idea, not trivia.
- Mix global and Indian projects (roughly 1 in 3 Indian). Prefer ones with striking numbers.
- Research with web search; use only figures confirmed by at least one strong source (official body,
  Wikipedia + a news source). Skip any number sources disagree on, or say "about".

## 2. Write `episodes/NNN-slug/lines.json`
6–8 lines. Each line: `scene`, `say` (spoken; numbers in words, tricky names spelled phonetically),
`cap` (caption; numerals ok), plus a scene spec:
- `title`: `text`, `kicker`, optional `sub`, `accent_line` (index of the line to colour amber), `size`, `y`, `icon` ("roundabout")
- `counter`: `value`, `unit`, `label`, `decimals`, `bar`, `sub`
- `profile`: `depth`, `label` (cross-section dipping below sea level — only for tunnels/undersea)
- `bars`: `title`, `unit`, `items` [{name, value, hi}]
- `tubes`: `title`, `tubes`, `lanes`, `sub`
- `shift`: `before` {when, what}, `after` {when, what}
- `cta`: spoken line (OWNER WORDING 2026-12-04): "Follow Future Infrastructure for more such future concepts."
  Never "a new megaproject every day". Engine end cards default to this wording; leave `text` unset.
Line 1 is a hook (under 4 s). Use varied scene types; at least one numeric scene.

## 3. Build
```
pip install --break-system-packages -q kokoro-onnx soundfile
curl -sL -o engine/kokoro.onnx https://github.com/thewh1teagle/kokoro-onnx/releases/download/model-files-v1.0/kokoro-v1.0.onnx
curl -sL -o engine/voices.bin  https://github.com/thewh1teagle/kokoro-onnx/releases/download/model-files-v1.0/voices-v1.0.bin
python3 engine/voice.py episodes/NNN-slug/lines.json episodes/NNN-slug/audio VOICE SPEED   # from the rotation above
python3 engine/render.py episodes/NNN-slug --frames --logo engine/logo_white.png   # look at build/key*.png, fix overlaps
python3 engine/render.py episodes/NNN-slug --logo engine/logo_white.png
cp episodes/NNN-slug/short.mp4 videos/NNN-slug.mp4
```
Check: duration 25–58 s, text inside the frame, nothing overlapping.

## 4. Publish
Commit `episodes/NNN-slug/lines.json` and `videos/NNN-slug.mp4` (not audio/build/model files), push to `main`.
Then Windsor `execute_action` connector `youtube`, account `143070`, action `upload_video`:
- `video_url`: `https://raw.githubusercontent.com/ShubhamDMaan/future-infra-shorts/main/videos/NNN-slug.mp4`
- `title`: hooky hook (<50 chars) + ` #<Country> #<Topic> #Shorts` — never only #Shorts; under 100 chars total
- `description`: 2–3 sentence summary with the key facts, then the 🔔 subscribe line from the metadata checklist, then the hashtags
- `tags`, `category_id` "28", `made_for_kids` false, `privacy_status` "private", `publish_at` slot time (see step 0)
Append a line per Short to `episodes/LOG.md`: date, NNN-slug, slot time, theme, voice, format, YouTube URL. Commit and push.
