# Production system plan (v4)

Inputs: the owner's ChatGPT "master prompt" (saved as `docs/reference/master_prompt_chatgpt.md`), our own
research (`EDITING_RESEARCH.md`), official YouTube / publisher pages verified 2026-12-16, and what
actually runs in this environment. Status words: **DONE** = implemented and tested on real
footage; **BUILT** = implemented, tested on samples only; **PLANNED** = not implemented.

---

## 1. What we take from the master prompt (and what we adapt)

| Master prompt idea | Verdict | Why / how |
|---|---|---|
| Not a trimming tool: a production studio that makes editorial decisions | **Adopt** | Matches owner feedback on v1/v2. |
| Multimodal analysis: cheap signals first, expensive AI only on candidates | **Adopt** | Cheap: audio/video features, scdet, blackdetect, freezedetect, OCR. Expensive: Claude reviewing dense frame strips around candidates (we have no Gemini/YOLO/Whisper here). |
| 0-100 highlight score with factors and penalties | **Adopt** | Claude fills the rubric per candidate after looking at frames; detector score only nominates. |
| Micro-story: Setup → Build-up → Payoff → Reaction; 3-10 s before, 2-5 s after | **Adopt** | v1 trimmed to detector windows; v3 EDLs follow this. Enforced by validator (min lead-in / aftermath). |
| Concept first, then structure (hook 0-5 s, payoff by ~30 s, escalation, clean ending) | **Adopt** | Becomes `concept.json` per production. |
| Hard cuts default, effects selective, avoid constant flashy/glitch transitions | **Adopt**, tighten v3 | v3 sample used ~1 effect transition per 5 s; new rule: ≤ 1 per 15-20 s outside montages, glitch rare. |
| Punch-in 110-135 %, tracked on the subject, not screen centre | **Adopt** | PLANNED: OpenCV subject tracking (optical flow / saliency) for zoom targets and Shorts crops. |
| Don't apply a universal grade; game footage is already graded | **Adopt** | v3 applied one mild grade everywhere → make grade per-scene/optional, default very light. |
| Don't upscale just to claim resolution; don't fake 60 fps | **Adapt** | Never fake 60 fps. Long video: keep native resolution by default; upscale to 1080p only when we add zooms/titles (reason logged in EDL). Ask owner for 1080p60 downloads. |
| Background music with mood mapping, ducking, strategic silence | **Owner decision** | Owner earlier said no music. Only YouTube Audio Library is known-safe for Content ID. Engine can support it; off until owner says yes. |
| Selective AI narration as default for faceless channels | **Owner decision** | Channel identity is "no commentary"; no TTS engine is installed and network installs are blocked. Alternative already possible: sparse deadpan *text* captions (clearly editorial). |
| Captions from Whisper | **Not available here** | Whisper can't be installed. No player mic anyway. Game dialogue already has in-game subtitles. |
| Thumbnails: 3 concepts, ≤ 4 words, accurate | **Adopt** | PLANNED: frame picker (sharpness + saliency) + Pillow/OpenCV compositing. |
| 5-10 titles ranked, description, chapters, pinned comment | **Adopt** | Partly DONE (upload notes); extend to ranked list + pinned comment. |
| Rights registry, licence records | **Adopt** | Simple `rights.json`: footage (owner), fonts (OFL), SFX (synthesised in-house), music (none). |
| Independent quality reviewer on the RENDERED output | **Adopt** | Technical QC automated (PLANNED: blackdetect/freezedetect/ebur128/true-peak/AV-sync/safe-area) + a separate Claude reviewer agent that only sees the render. |
| YouTube Data API upload, Analytics API learning loop | **Later** | Needs the owner's Google OAuth credentials and network access the sandbox doesn't have. Owner uploads manually meanwhile; we log results by hand into `history/`. |
| 13 agents | **Adapt** | Stages + prompts in one pipeline, not 13 processes. Independent reviewer is the one that must be separate. |
| Remotion, YOLO, PaddleOCR, librosa, Gemini, ElevenLabs, n8n, R2 | **Not now** | Can't install in the sandbox (no network). We use ffmpeg + libass + OpenCV + Tesseract + numpy + Claude instead, which covers the essential features. |

## 2. Verified facts that change our rules (official sources)
- **No-commentary gameplay is a monetisation risk.** YouTube's gaming-rights page says videos that
  simply show someone playing may not be accepted for monetisation, especially for long stretches.
  → Our value must come from real editorial work: selection, story, edit, graphics, sound design.
  (support.google.com/youtube/answer/138161)
- **Recommendation signals = appeal, engagement, satisfaction.** Hooks must deliver the title/
  thumbnail promise; retention comes from storytelling, anticipation and varied structure/editing.
  (answer/16559650)
- **Retention report:** check 30-s intro retention, top moments, spikes (engaging *or confusing*),
  dips. Bring strong material earlier. (answer/9314415)
- **Rockstar video policy:** fan gameplay uploads are welcome, but an *edited combination of
  cutscenes and/or plot dialogue* counts as a spoiler and isolated cinematics get removed; the
  policy is written for non-commercial fan use. → Story cuts must stay gameplay-led; no
  cutscene-only videos; avoid ending/plot reveals; owner accepts residual risk for monetised uploads.
- **Graphic game violence and ads (Sept 2026 update, ahead of GTA 6):** graphic violence in the
  first ~7 s of a video is not ad-eligible; thumbnails with graphic violence also risk limited ads.
  → **No shootings/blood in the first 8 s or in thumbnails.** The v3 cold open (shooting) must change.
- **Audio Library:** only YouTube Audio Library tracks are known copyright-safe for Content ID;
  Creative Commons tracks need description credit. (answer/3376882)

## 3. Environment reality (checked 2026-12-16)
Available in the Mac's sandbox VM: ffmpeg 4.4 (xfade 42 transitions, scdet, blackdetect,
freezedetect, silencedetect, loudnorm, ebur128, sidechaincompress, alimiter, minterpolate, libass),
Python 3.10 + numpy, OpenCV 5, Pillow, Tesseract + pytesseract, onnxruntime (no models), Node.
Not available: pip/npm installs (no network), Whisper, YOLO, librosa, scipy, TTS. 180 s per command,
no background processes → everything stays chunked and resumable. GitHub only via the cloud side.

## 4. Current capabilities
| Area | Status |
|---|---|
| Ingest + ffprobe metadata, HDR→SDR, VFR-safe fps | DONE |
| Audio/visual feature scan, dead-time detection, candidate generation | DONE (radio music fools it) |
| Review sheets / review.html | DONE |
| Radio-music detection (beat strength) | manual check DONE, not in pipeline |
| Clean story renderer with crossfaded audio (v2) | BUILT |
| EDL engine: speed ramps, slow-mo, punch, shake, push, zoom/whip/flash/glitch/black transitions, freeze frames, libass animated titles, grade (v3) | BUILT |
| Synthesised SFX bank + SFX auto-cueing + level-matched mix | BUILT |
| Shorts: full-screen crop, pop caption, slow-mo/shake | BUILT (static crop centre) |
| Loudness 2-pass -14 LUFS, H.264/AAC 48 kHz, faststart | DONE |
| Upload notes (titles/description/chapters/tags) | DONE (basic) |
| Rulebook + learnings + GitHub | DONE |

## 5. Roadmap (in order; each stage ends with a test on real footage and a rendered review)

**Stage A: Editorial brain (highest value)**
1. Candidate dossier: for each detector candidate, dense frame strip (1 fps around event) +
   audio stats → Claude fills `highlights.json` (description, evidence, category, tone,
   setup/payoff/aftermath times, 0-100 score with factor breakdown, risks, Shorts suitability).
2. Concept + structure (`concept.json`): pick concept (e.g. "pawn-shop spree"), hook, order,
   escalation, ending; reject production if not enough ≥ 70-score material.
3. Auto-draft EDL from highlights using an **effect grammar** with budgets (max effects per
   minute, no repeats back-to-back, slow-mo once per sequence, violence-free first 8 s).
4. EDL validator: ranges, lead-in/aftermath minimums, gaps, durations, title safe areas, HUD
   collision (minimap/kill-feed boxes per game profile), rights for every asset.

**Stage B: Better detection (cheap signals)**
5. Radio/music detector in the pipeline (penalise; flag Content ID risk per clip).
6. UI detector: map/pause/weapon-wheel/phone screens (blur via Laplacian variance, large flat UI
   regions, OCR of menu words with Tesseract) → auto-exclude.
7. Scene-cut points (scdet) for natural cut boundaries; black/freeze/silence detect.
8. HUD OCR per game: GTA wanted stars/cash change, Valorant kill feed/round score, racing position.

**Stage C: Visual quality**
9. Subject tracking (OpenCV optical flow + saliency) → tracked punch-ins and moving Shorts crops.
10. Per-scene light grade (only when it helps), native-resolution policy.
11. Thumbnail generator: 3 concepts, frame scoring, ≤ 4 words, violence-free, 1280×720.

**Stage D: QC and packaging**
12. Automatic technical QC report on the rendered file (black/freeze frames, loudness, true peak,
    AV sync, duration, caption safe areas) with timestamps.
13. Independent reviewer agent: watches frame strips of the final render + reads the EDL, scores
    with the 100-point rubric, lists fixes; max 2 revision loops.
14. Packaging: 5-10 ranked titles, description, chapters, pinned comment, rights/attribution,
    production manifest + decision log.

**Stage E: Optional / owner-gated**
15. Music from YouTube Audio Library (owner downloads tracks into `assets/music/` with licence
    info) + ducking + strategic silence.
16. Text commentary captions (deadpan editorial jokes), if owner wants.
17. Upload + analytics via YouTube APIs once owner provides OAuth and network allows it.

## 6. Quality bar
Final test (from the brief): would a viewer watch this for fun without knowing it was automated?
If the independent reviewer scores < 85 or any mandatory check fails, we revise, not publish.
