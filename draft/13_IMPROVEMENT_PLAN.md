# 13: Improvement plan: what else makes the premium standard better, for every game

Status: DRAFT (2026-12-17). Builds on `docs/premium/09_NEXT_LEVEL_PLAN.md`; that list still stands.
This file adds what the cross-genre research (`10`, `11`, `12`) showed is missing, with a technical design.

The big shift: test 2 was **hand-scripted for one GTA stream**. To serve "a lot of games" at premium
quality, the system needs three parts:
- **game kits**, so any game gets its own look, sound and graphics;
- **event understanding**, so the story writes itself from real game data;
- **smarter camera and audio tools**, so the techniques in `10` are one line each in an episode script.

Ranked by value for the effort:

| # | Improvement | Why it matters | Effort |
|---|---|---|---|
| A | Game kits + genre presets | Every game looks and sounds distinct and on-brand; fights "templated" flags | M |
| B | Event engine v2 (HUD OCR + audio events + visual events) | Real numbers and turns drive the story; less manual work per stream | L |
| C | Episode planner (auto-draft script from events + genre shape) | Turns a 3-hour VOD into a draft episode script for review | L |
| D | Subject-aware camera (tracking) | Punch-ins and Shorts crops follow the action, not the frame centre | M |
| E | Depth and segmentation effects | 2.5D freezes, text-behind-subject, cut-out thumbnails: the "friend's channel" wow | M |
| F | New clip modes: replay, time-lapse, jump-cut, stutter, split-screen, PiP, letterbox | Covers techniques the genres need | S-M |
| G | Audio v2: SFX tagging, foley sweeteners, ambience beds, low-pass FX, music library v2, game-music removal | Sound is the biggest perceived-quality lever | M |
| H | Graphics kit v2: scoreboard, position tracker, attempt counter, streak badge, timer, map route, arrows, lower third | Genre signature graphics | M |
| I | Packaging v2: 3 thumbnails + 3 titles, chapters auto, translated metadata, Related Video plan | Click-through and watch-time share | S-M |
| J | Shorts v2: format library, loop engineering, tracked vertical reframes | Shorts discovery | M |
| K | Automated reviewer v2 (metrics + checklists) | Catch craft issues before the owner sees them | M |
| L | Performance: native Mac pipeline | 1 h per 5 min on 2 cloud cores is too slow for 15-20 min episodes | M (owner setup) |
| M | Analytics loop | Tune presets from real retention data | S (needs Studio access) |

---

## A. Game kits and genre presets
A file per game, `config/games/<game>.json`, inheriting from `config/genres/<genre>.json`:
```json
{
  "game": "Forza Horizon 5", "genre": ["racing", "open_world"],
  "brand": {"primary": "#FF3D8B", "accent": "#00E5FF", "title_font": "Anton", "body_font": "Saira Condensed",
            "kit": "racing"},
  "grade": {"preset": "clean_punch", "vibrance": 0.15, "contrast": 1.06},
  "hud": {"position": {"box": [0.86, 0.04, 0.12, 0.08], "type": "ordinal"},
          "lap": {"box": [0.86, 0.12, 0.12, 0.05], "type": "fraction"}},
  "progress": "position",
  "episode_shape": "race_story",
  "music_moods": ["dnb", "electronic_drive"],
  "sfx_palette": ["whoosh_fast", "impact_metal", "tick_ui"],
  "budgets": "racing",
  "licensed_music_risk": "high: in-game radio",
  "shorts_formats": ["last_lap_overtake", "comeback_timelapse", "crash_of_week"]
}
```
Then:
- `hl/premium.py` reads `grade`;
- `kit.html` reads `brand`;
- `audio2` reads `music_moods` and `sfx_palette`;
- the planner reads `episode_shape`, `progress` and `budgets`.

New `kit.html` brands per genre (§H). The unknown-game protocol in `11` creates a kit in about 10 minutes.

## B. Event engine v2 (what happened, with numbers)
Today we detect "loud or busy" moments. Premium stories need **typed events**:

| Source | Detects | How (licence-clean, CPU-friendly) |
|---|---|---|
| **HUD OCR** | cash, position, lap, round score, kill feed, timer, "VICTORY / WASTED / K.O. / ENEMY FELLED" banners | Crop the kit's HUD boxes at 2 fps, then run OCR. Options are a small ONNX text recogniser such as PaddleOCR (Apache-2.0) or template digit matching for fixed fonts (fast, exact). Change detection → events. |
| **Audio events** | gunfire bursts, explosions, crashes, engine redline, sirens, crowd roar, music/radio present, speech | Existing spectral features plus Silero VAD; add an audio classifier (e.g. YAMNet-class, check its licence) → labelled timeline |
| **Visual events** | scene cuts, menus/loading (UI-heavy, static), death/fade screens, big motion, photo-mode | Frame-difference, colour histograms, "UI-ness" score, dark/flat detection (partly built) |
| **Chat replay** (if VOD has it) | crowd reaction spikes | Chat velocity from the YouTube live-chat JSON (owner downloads with the VOD) |

Output: `events.json`, a list like
`{t, type: "position_change", from: 5, to: 4}` or `{t, type: "banner", text: "WASTED"}`.
Counters, trackers and chapter turns then come from real data, never invented values.

## C. Episode planner (draft script generator)
- **Inputs:** events.json, the genre `episode_shape`, budgets, the music library map.
- **Output:** a draft `episode.py` in the same format as `examples/premium_gta_long.py`. Each item carries a
  confidence and a reason ("chapter turn: wanted level 0 → 3 at 1:02:14").
- **Shape templates:**
  - race_story;
  - heist_spree;
  - match_rounds;
  - the_wall (souls/raid);
  - build_reveal;
  - survival_days;
  - run (roguelike);
  - chapter_recap (story).
- **Required checks:**
  - no graphic violence in the first 15 s;
  - each chapter has a turn;
  - payoffs get the budgeted slow-mo;
  - captions are unique against `history/`.
- **A human or Claude review still decides.** The planner removes the 2-3 h of manual scrubbing, not the judgement.

## D. Subject-aware camera
- **Detector + tracker:** RF-DETR (Apache-2.0) or RT-DETR plus ByteTrack (MIT) for people and vehicles. Avoid Ultralytics YOLO (AGPL).
- **SAM 2 (Apache-2.0)** for precise masks on a chosen subject.
- **Uses:**
  1. Punch-ins centre on the subject's box (critically damped smoothing).
  2. Shorts vertical reframes follow the subject. Fall back to the 4:3 band layout when the subject leaves.
  3. Tracked labels attach automatically to the subject.
  4. "Spotlight" (desaturate others) uses the SAM mask.
- **CPU cost:** run detection at 5 fps on 640 px frames and interpolate the boxes. That is practical on 2 cores for selected clips only.

## E. Depth and segmentation effects
- **Model:** Depth Anything V2 **Small** ONNX (Apache-2.0; ~100 MB fp32, ~27 MB uint8 variants exist).
- **Effects:**
  - **2.5D parallax freeze:** depth → 3 layers → OpenCV inpaint of disoccluded edges → eased camera drift. Use for the episode title, payoff freezes and the end card.
  - **Text-behind-subject:** render the title layer, then composite the SAM 2 subject mask over it.
  - **Rack focus:** depth-weighted blur ramp.
  - **Thumbnail cut-outs:** subject mask → rim glow → brand background → 2-3 word title (§I).
- **Getting the models:** HuggingFace is blocked from the cloud workspace. Look for GitHub mirrors (allowed), or the owner's Mac downloads them once.

## F. New clip modes in `hl/premium.py`
| Mode | Parameters | Implementation |
|---|---|---|
| `replay` | `of=<clip>, speed=0.5, crop=auto, tag=True` | Re-render a span at slow-mo with a tighter subject crop and a small REPLAY bug |
| `timelapse` | `factor=20, blend=4` | Frame sampling + `tmix` blend + stabilise (`deshake`/vidstab if available) |
| `jumpcut` | `spans=[...], punch_alt=True` | Sequence of short spans alternating 100/108% |
| `stutter` | `at, len=0.4, n=3` | Repeat with progressive punch |
| `split` | `a=<clip>, b=<clip>, layout=h/v` | Two panels, separator, labels |
| `pip` | `main, inset, corner` | Rounded inset with shadow |
| `letterbox` | `ratio=2.39, ease=12f` | Animated bars |
| `lcut` | `sec` | Audio tail overlaps the next clip |

## G. Audio v2
1. **SFX catalog tags.** Tag the 272 CC0 sounds by family (whoosh-fast/soft, impact-metal/body/bass,
   UI tick, riser, cash, glass, crowd). Never pick the same file twice in a row. Pick by family plus a rotation.
2. **Foley sweeteners.** Event-triggered layers under game sounds (cash pickup, reload, landing, door).
3. **Ambience beds.** Generate a continuous bed per location from the stream's own quiet room tone
   (sampled from nearby non-event audio) to hide jump-cut seams.
4. **FX.** Low-pass "muffle" sweep, throw-reverb tails and tape-stop as `events` keys.
5. **Music library v2.**
   - Expand the CC0 library by genre mood (dnb, orchestral, dark ambient, lo-fi, western, synthwave).
   - Pre-compute the music map (BPM, downbeats, drops, energy curve).
   - Tag mood by spectral features.
   - Licence rows stay mandatory.
6. **Game-music removal (optional).**
   - Stem-separate game audio and drop the music stem on sections with licensed radio or soundtrack.
   - **Blocked until the licence is verified** (`12` §8).
   - Even when it works, Content ID can still match faint residue. Treat it as risk reduction, not a guarantee.

## H. Graphics kit v2 (`assets/mograph/kit.html`)
- **New templates:**
  - `scoreboard` (two teams, animated digit flip);
  - `position` (P-number with up/down arrow and colour);
  - `attempts` (counter with skull/retry icon);
  - `badge` (streak, clutch 1vX, ace, combo);
  - `timer` (mono, red under 10 s);
  - `route` (map line A → B with pins over a blurred frame);
  - `arrow` / `circle` (stroke-on);
  - `lower_third` (location · time);
  - `bars` (letterbox);
  - `replay_bug`;
  - `checklist` (build/survival goals).
- **New brands:**
  - racing (exists);
  - tactical (exists);
  - horror (exists);
  - blocky (exists);
  - plus `souls` (serif, gold, ember particles), `sports` (broadcast bug), `cozy` (rounded, pastel), `scifi` (mono, scanline glitch on transitions).

## I. Packaging v2
- **Thumbnails:**
  - 3 variants per long video, each a different reason to click (`12` §5);
  - built from SAM 2 cut-outs, brand background and ≤ 3 words;
  - no graphic violence;
  - checked at 168×94 px (the mobile size).
- **Titles:** 3 variants (specific activity + stakes) that match the cold open.
- **Chapters:** auto-generated from markers, and they must pass the 00:00 / ≥ 3 / ≥ 10 s rules.
- **Translated metadata:** titles and descriptions in 3-5 top viewer languages. Auto-dub off (`12` §7).
- **Shorts:** each gets a Related Video link to the matching long video. Upload notes list which one.

## J. Shorts v2
- **Format library**, rotated so no two consecutive Shorts share one:
  - payoff-first rewind;
  - wait-for-it;
  - before/after;
  - attempt 1 vs N;
  - ranking (top 3);
  - POV challenge;
  - time-compressed comeback;
  - deadpan fail.
- **Loop engineering:** the last frame and sound lead back into the first (same shot or same caption).
- **Hook audit:** the first frame is a frame of action or intrigue with a ≤ 6-word premise. Swipes happen in seconds.
- **Layouts:**
  - 4:3 sharp band (built);
  - tracked full-height crop (new, §D);
  - stacked "zoom + context".

## K. Automated reviewer v2
A report `qc_review.json` plus contact sheets, run before any owner delivery. It measures:
- **shot-length curve** (flags 20 s+ of no change, or monotonous rhythm);
- **effect budget** vs genre (from `10` §J);
- **music stem continuity** (no silent gaps; anchors hit within ±2 frames);
- **dialogue clarity** (dialogue ≥ 6 dB above music during VAD speech);
- **SFX repetition** (same file twice in a row);
- **caption uniqueness** across `history/`;
- **graphic-violence-in-first-15 s check** (red-pixel/gore heuristics plus manual confirm);
- **text safe areas**;
- **loudness and true peak.**

A subagent reviewer then watches frame sheets *and* reads the metrics, scoring against the premium style bible.

## L. Performance: native Mac
Same as `docs/premium/09` #10: run Claude Code on the Mac (CoreML/VideoToolbox, no 180 s cap). A 20-min
episode at test-2 density would take about 4 h on 2 cloud cores. On an Apple Silicon Mac it should be a fraction of that
(to measure).

## M. Analytics loop
After each upload, record:
- **long videos:** 30-s retention, average view duration, retention dips with their timestamps, Test & Compare winners;
- **Shorts:** viewed-vs-swiped.

Log the cause of each dip (for example "travel section at 6:10") in `docs/LEARNINGS.md`, then adjust the genre budgets and shapes.
