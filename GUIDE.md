# Daily Short — how each run works

Channel: **Future Infrastructure** on YouTube (Windsor.ai connector `youtube`, account `143070`).
Brand: faceless, animated diagrams on dark navy, Montserrat, cyan + amber accents, white logo watermark top right,
AI voiceover (Kokoro `am_michael`, speed 1.08), word-highlight captions. 30–45 seconds. Keep the current format.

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
python3 engine/voice.py episodes/NNN-slug/lines.json episodes/NNN-slug/audio am_michael 1.08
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
- `tags`, `category_id` "28", `made_for_kids` false, `privacy_status` "public"
Append a line to `episodes/LOG.md`: date, NNN-slug, YouTube URL. Commit and push.
