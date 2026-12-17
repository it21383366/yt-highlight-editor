# Learnings log

Append a dated entry after every stream or tuning change. Newest at the bottom.
Format: date · stream/game · length · what worked · what was wrong · changes made (file + why).

---

### 2026-12-16 · project setup · synthetic test
- Built pipeline; tested on a 6-min generated video with planted loud bursts every 75 s.
  All 5 bursts detected at the exact second (score ~24 vs ~2-4 for background).
- Fix: "silence" first used a relative threshold and flagged steady ambience as dead time (78 %).
  Now absolute `silence_db` = -50 dBFS (profiles → default.dead).
- Fix: candidate floor raised to score ≥ 1.5 so noise isn't picked as highlights.
- Loudness: loudnorm linear pass landed at -15.6 LUFS on the very peaky test audio; acceptable.
  Watch real streams; if consistently < -16, consider dynamic mode for the long video.
- Speed in the VM (veryfast x264, synthetic content): ~3 min of 1080p30 rendered in ~35 s.
  Real gameplay will be slower; expect roughly 1-2× realtime for 1080p60.
- Not yet validated on a real stream. **First real stream: review every candidate carefully and
  record per-game false positives here.**

### 2026-12-16 · GTA VI 2026-12-16 · 58 min, 720p30 · story missions + pawn-shop robberies
- Analysis + 74 review sheets in 40 s; full render (10:49 long + 5 Shorts) in ~4 min at 720p30.
- **Radio music fooled the scorer.** Driving with the car radio on scored highest (rank 1 was plain
  driving). Quick check that worked: onset-envelope autocorrelation peak at 0.3-1.2 s lag
  ("beat strength"): driving with radio 0.35-0.40, on-foot gameplay 0.08-0.15. Driving was also
  8-10 dB louder. → TODO: add a `music` penalty feature (beat strength > ~0.3 over 10 s) for
  gta/racing profiles, so the auto-pick stops rewarding radio.
- What the scorer missed / under-ranked: the best moments (Lambo flip 12:36, lowrider crash 16:51,
  fistfight 54:55) were mid/low rank because they're short spikes next to loud radio driving.
  Robberies (on foot, quieter) are the real content of GTA streams; review must hunt for them.
- False positives: map/menu screens (pause map with radio), phone apps, story dialogue under the
  bridge, walking with duffel bags. Weapon-wheel blur overlays appear inside robbery clips; tolerable
  in long form, avoid in Shorts.
- Only ~10.5 min of real action in a 58-min stream; long video kept at 10:49 rather than padding.
  Rule of thumb: expect ~18-25 % of a GTA stream to be highlight-worthy.
- Review approach that worked: add manual candidates (`"manual": true`, ids m01…) with exact
  start/end + chapter names, set all auto candidates keep=false. Continuous 60-80 s robbery
  sequences read better than chopped 14 s pieces.
- Shorts hook text: wrap now balances lines (no lone last word). Source was 720p, so Shorts are
  upscaled/soft; asked owner to download 1080p next time.
- Owner reminded: GTA VI Settings → Audio → Mute Licensed Music before streaming.

### 2026-12-16 · owner feedback round 2-3
- v1 (detector chunks + captions) rejected: radio music cut mid-song, ugly text, no shape.
- v2 (clean story cut, crossfades, no text) rejected as "just cutting": owner wants a produced edit.
- v3 engine built (`hl/edit.py`, `hl/sfx.py`): EDL-driven speed ramps, punch/shake/push, zoom/whip/
  flash/glitch transitions with blur, cinematic grade, ASS animated titles (Lato Black + pink accent),
  freeze-frame end card, synthesised SFX mixed under game audio, audio crossfades in numpy.
  Sample (Pawn Stash robbery, 75 s) rendered in ~75 s in the VM. Shorts caption must wrap to 2 lines.
- Mission title must sit above the minimap (y ≈ 0.64 H), not bottom-left.

### 2026-12-17 · v4 pipeline: concept → planner → render → QC → independent review (GTA VI 2026-12-16)
- Pipeline now: storyboard pages (`hl/dossier.py`) → hand-written `4_Review/<name>/v4/concept.json`
  (hook + sequences + ending) → `hl/planner.py` builds the EDL → `hl/edit.py` renders (resumable,
  content-hash piece cache, so small concept edits re-render only changed pieces) → `hl/qc.py` →
  contact sheets → independent reviewer subagent with a 100-point rubric. Publish bar = 85.
- Score history for this stream: v4 58 → v5 69 → v6 76 → v7 80 → v8 81 → v9 85 (publish, 3:05).
- What moved the score most:
  1. Never show the same moment twice (hook flip was replayed in full a minute later).
  2. Cut everything that is walking, parked cars, office wandering, repeated beatings: aim ~20-35 s per robbery.
  3. A running tally gives repetitive missions progress. Read it from the HUD (crop top-right at full res),
     never invent numbers. Here: Cash $2,316 → $3,634 → $4,313 → fenced $10,697.
  4. End on a strong action frame (Jason vaulting a wall with both bags), not walking; end card on a dark band, 3.6 s.
  5. Fewer music beds (4 + sting in 3 min); group adjacent sequences with `music_group`.
- Bugs found by review and fixed in code:
  - A section title silently replaced the caption on the same clip → titles now move to the first piece ≥3.6 s.
  - CAPTION_GAP 40 s dropped real beats → 10 s; tally captions use `"caption_force": true` to bypass it.
  - A caption on a clip shorter than ~2 s at high speed is dropped → slow the clip or move the caption.
  - Source fades/menus at clip edges (e.g. 807.0 dark, 547 map) → check brightness of first/last second.
  - Mission titles/pop captions need a soft dark backdrop to read over busy shops.
- The reviewer samples every 3 s and can miss a 2.8 s caption. Verify by grabbing a frame at each
  caption's exact time (see caps_v9.jpg approach) and hand that to the reviewer.
- Shorts: never open on violence (fight Short replaced by "Two bags. No car." escape). Trim parked/idle
  seconds hard; an 11.5 s Short is fine.

### 2026-12-17 · owner rejected v9 (85/100 internally) as "not premium"
- Our reviewer (3 s stills, no audio, own rubric) cannot judge craft. An internal 85 ≠ owner-quality.
- Likely causes: synthesized music/SFX, 720p30 source, subtitle-engine graphics, minterpolate slow-mo,
  thin episode story. Full research + plan in `draft/` (not adopted yet; owner to review).
- Next session: get owner's reference videos + v9 feedback (draft/06_OWNER_CHECKLIST.md) before building.

### 2026-12-17 · premium titles + AI slow motion built (owner: "do it, don't tell me can't")
- Cloud container has headless Chrome + Playwright + onnxruntime + OpenCV 5 + ffmpeg 6, and can git-clone
  public GitHub repos (release assets/HF are blocked). RIFE ONNX models were found committed in
  Austat/ComfyUI-RIFE-ONNX; fonts from google/fonts (sparse clone).
- `hl/rife.py`: RIFE 4.26 slow-mo + eased speed ramps; beats blend by 2-5 dB PSNR on GTA frames.
  Bug found: resume compared meta with tuples vs JSON lists and wiped frames. Fixed via JSON round-trip.
  Don't RIFE-blur normal-speed frames (doubles cost for nothing).
- `assets/mograph/kit.html` + `hl/mograph.py`: HTML/CSS templates → Chrome frame-by-frame → 5-6 sub-frame
  motion blur → ProRes 4444 alpha. Gotchas: flex children shrink (odometer digits vanished → flex:none);
  white light-sweep on white text is invisible; label box measured while width 0 collapses (abs inner).
- Demo: "Premium engine test 1" (titles before/after + slow-mo side-by-side) sent to owner. Waiting on feedback.

## 2026-12-17: Premium test 2 (real music + SFX, 5-min long + Short)
- Built `hl/audio2.py` + `hl/premium.py`: CC0 music cut to picture (drops anchored to story beats), CC0 SFX
  synced to peaks, Silero VAD ducking, varispeed audio on slow-mo, -14 LUFS master.
- Bug: a music anchor that lands before the track start gave a negative offset and a 16 s silent gap.
  Fixed: fall back to the next drop that fits. Always listen/plot the music stem before mastering.
- RIFE on 2 cloud cores can OOM when another render runs in parallel; it resumes from saved frames, but
  run heavy steps one at a time.
- Render cost on 2 cores: 5-min long ~1 h total (master encode alone ~33 min at 2560x1440 crf 17 → ~1 GB).
  Files over ~400 MB cannot go through outputs/commit: split for the Mac, send a 1080p preview to chat.
- Short: reverse-rewind at 7x looked like noise; 5x over a shorter span reads better. Added a bottom
  series tag under the 4:3 band so the lower third isn't empty.
- QC results: long -14.1 LUFS / -0.8 dBTP (AAC overshoot; acceptable, aim -1.5 limiter next time),
  Short -14.0 LUFS.

## 2026-12-17 (later): Premium adopted as the standard; cross-genre research
- Owner on premium test 2: "Those edits are perfect … This should be our current standards."
  → old `draft/` moved to `docs/premium/` (CLAUDE.md, WORKFLOW v5 updated; demo scripts → `examples/demo/`).
- New `draft/10-14`: technique encyclopedia, 20 genre playbooks, 2026 policy facts, improvement plan, roadmap.
- Key research findings to remember:
  - YouTube Sept 2026: graphic gaming violence in 0-7 s = no ads, 8-15 s = limited, >15 s = broader;
    thumbnails judged separately; NPC mass-kill compilations = no ads. Proposed rule: none in first 15 s.
  - Auto-dubbing would synthesize game-character voices on a no-commentary channel → propose opting out.
  - Model licences: Depth Anything V2 *Small* only (others NC); SAM 2 Apache; avoid Ultralytics YOLO
    (AGPL); HTDemucs weight licence is reported inconsistently → verify before using for radio removal.
- Owner still away from the Mac; next builds (Phase 1 in draft/14) can run in the cloud on the GTA segments.

## 2026-12-17 (evening): Native Mac rendering + first Valorant episode
- **Native Mac pipeline (owner-approved).** `~/YT/Stream Highlights/tools/` holds portable tools: static ffmpeg 9.1
  (martin-riedl.de, has libx264, h264/hevc_videotoolbox, cas, zscale), uv + venv (numpy, opencv, onnxruntime,
  playwright + chromium-headless-shell). No admin, no system changes; delete the folder to undo.
  The owner double-clicks `Start Claude Runner.command`; it runs job scripts that Claude drops into
  `tools/queue/*.sh` (logs in `tools/logs/`, `<job>.exit` when done). `tools/env.sh` sets PATH/PY/VOD/MUSDIR.
  The owner explicitly approved this runner after auto-mode blocked it once — ask again if a future session
  needs a different mechanism. Mac: Apple M5, 10 cores, 16 GB.
- **Speeds (M5 native vs cloud 2-core):** x264 medium 1440p encode 30 s of video in 12 s (cloud ~3 min);
  RIFE 0.32 s/frame at 720p on CPU (CoreML is slower: 0.87 — only 323/515 nodes supported) → rife.py now
  defaults to CPU; 45 plain clips cut in ~2.5 min with 5 parallel ffmpeg.
- **Graphics were the new bottleneck** (1.2 s/frame full-frame screenshots). Fix: kit.html `bbox()` +
  screenshot only the graphic's bounding box (5-30x fewer pixels). Still ~0.3-0.5 s/frame at 1440p with
  4 motion-blur samples; next: render graphics in parallel *with* clip cutting (they don't depend on each other),
  and avoid running Shorts + long graphics at the same time (Chrome contention).
- **Valorant event scan that works (no OCR model needed):** 2 fps HUD crops → "BUY PHASE" template match =
  round starts (49 found); banner box colour (teal=WON, red=LOST) = round ends; the owner's own kill banner
  (masked-skull emblem below the crosshair) template-matched on Canny edges = own kills, and the
  bottom-left "SWITCH PLAYER" card = spectating a teammate. Label teammate plays honestly ("Teammate").
  Banners FLAWLESS/TEAM ACE also appear for the *enemy* team — check the score before claiming them.
- **Story first:** Bind 13-1 W then Ascent 11-13 L (5-0 → seven straight losses → 11-10 → lost) made a
  stronger episode than any single clip. Long video ~9.7 min: the footage decided the length (owner's rule).
- Draft mode (`examples/premium_valorant_long.py ... draft`) makes a 3-frame contact sheet per clip in ~10 s;
  always run it before the real render — it caught 6 mistimed round ends.
- **Measured native timings, Valorant long (9:43, 47 clips, 5 RIFE ramps, 53 graphics) + 5 Shorts in parallel:**
  clips 17.6 min (RIFE ~3 min per ramp, slower while Shorts ran), graphics 34.5 min (endcard alone 10.6 min:
  full-frame background → no bbox saving), fx+audio ~2 min, master 15.4 min (53 ProRes 4444 overlay inputs
  dominate; plain encode would be ~4 min). Total ~69 min first pass; a title fix re-render ~20 min.
  Next speed-ups, in order: (1) start graphics in parallel with clip cutting; (2) endcard background as an
  ffmpeg layer, only text in Chrome; (3) pre-composite graphics per chapter or overlay only within each
  graphic's window (`enable=between(t,a,b)` + trimmed inputs); (4) render graphics with 2 motion-blur samples
  for static-ish templates (scoreboard), 4 for fast ones; (5) don't run Shorts during long-video graphics.
- The owner holds TAB (scoreboard overlay) a lot in Valorant: check title/cold-open backgrounds for the TAB
  table before using them (it ruined two title picks). A TAB-overlay detector is a cheap win for the scanner.
- AAC overshoot: master targets TP -1.5 with a -2.0 limiter now; Shorts land -1.4…-1.6 dBTP, the long one
  still -0.5 (dense mix) — acceptable for YouTube, but consider -2.5 limiter for long masters.
