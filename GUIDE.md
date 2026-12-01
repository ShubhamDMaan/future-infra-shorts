# Daily Shorts — how each run works

Channel: **Future Infrastructure** on YouTube (Windsor.ai connector `youtube`, account `143070`).
Goal: reach YouTube Partner Program eligibility (1,000 subscribers + 10M public Shorts views in 90 days; the
lower tier is 500 subs + 3M views) before 1 Jan 2027 — thresholds double on 1 Feb 2027.
Brand: faceless, animated diagrams, Montserrat, white logo watermark top right, AI voiceover, word-highlight
captions. 25–45 seconds. Keep the current engine and layout.

## 0. Each run makes 3 Shorts, scheduled for 09:00, 14:00 and 20:00 IST the same day
Upload all three as `privacy_status` "private" with `publish_at` set to those times (ISO 8601 with +05:30);
YouTube makes each public at its time. If a slot time has already passed, upload that one as public now.

## Avoid "inauthentic / mass-produced" content (YouTube can refuse monetization for template videos)
Every Short must feel made, not stamped out. Within each day's three and against the last 6 Shorts:
- **Theme**: set `"theme"` on line 1 — navy, graphite, forest, rust or steel. Never the same theme twice in a row.
- **Voice**: rotate `am_michael` 1.08, `bm_george` 1.05, `am_fenrir` 1.08, `af_heart` 1.05.
- **Format**: rotate the angle — record-breaker, "what if / imagine 2040", versus (two projects compared),
  problem → solution, countdown of 3 facts, myth vs reality, "why X can't just…". Write a fresh script every
  time with a real point of view; never reuse lines or hooks.
- **Scenes**: vary the order and mix of scene types; don't open with the same scene type as the last Short.

## Learn from the numbers (every run)
Before choosing topics, read the channel's stats with Windsor `get_data` (call `get_fields` first; per-video
views, average view duration / percentage viewed, likes, subscribers gained). Note which topics, hooks, themes and
lengths do best; lean ~60% into what works, ~30% adjacent, ~10% experiments. Log learnings in `episodes/NOTES.md`.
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
- `cta`: `text` — always the last line: "Follow for a new megaproject every day."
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
- `title`: hooky, under 70 chars, ends with ` #Shorts`
- `description`: 2–3 sentence summary with the key facts, then "Follow Future Infrastructure for a new megaproject every day.", then 5–7 hashtags
- `tags`, `category_id` "28", `made_for_kids` false, `privacy_status` "private", `publish_at` slot time (see step 0)
Append a line per Short to `episodes/LOG.md`: date, NNN-slug, slot time, theme, voice, format, YouTube URL. Commit and push.
