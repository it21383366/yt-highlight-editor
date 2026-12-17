# 02: Gap analysis: GTA VI 2026-12-16 v9 vs. a premium edit

v9 facts:
- 3:05 long video, 1920×1080, 30 fps.
- Independent reviewer score: 85/100.
- Owner verdict: **not YouTube standard, needs to be premium**.

The owner didn't list specific faults, so the causes below are ranked by how much I expect each
to drag down perceived quality. Each is tied to a measurable fact about our pipeline.
`06_OWNER_CHECKLIST.md` asks the owner to confirm which ones they noticed.

## Why our reviewer said 85 and the owner said no
Our review loop had blind spots by design:
- It saw **one still frame every 3 seconds**. It never saw motion, transitions, timing or easing.
- It **never heard the audio**. The audio score was always "unverified".
- It scored against our own rubric. It never compared the video with real premium videos side by side.
- It mostly checked **correctness**: no menus, captions present, no repeats.
  Premium is about **craft and feel**, which this method can't see.

→ Fix in `05_ROADMAP.md` phase 0:
- review real motion (proxy video clips plus dense frame strips around every cut);
- measure audio objectively (spectrum, loudness curve, music/SFX ratio);
- the owner scores against 2-3 reference videos they pick.

## Gaps, ranked
| # | Area | What v9 has | What premium looks like | Root cause | Impact |
|---|---|---|---|---|---|
| 1 | **Music** | Procedurally composed synth beds from `hl/music.py` | Real produced tracks matched to mood, with cuts landing on beats and drops on payoffs | No licensed library; owner said "use your own", so I generated it | Very high: audio drives perceived quality |
| 2 | **Sound design** | Synthesized whoosh/impact/riser from `hl/sfx.py`, placed by rule | Layered, recorded SFX (thump + whoosh + foley), J/L cuts, silence before payoffs, ambience continuity | No SFX library; rules too generic | High |
| 3 | **Picture source** | 720p30 source upscaled to 1080p | Sharp 1080p60 or 1440p source; upload at 1440p for VP9 | Stream VOD downloaded at 720p; 30 fps | High: soft image on any modern screen |
| 4 | **Graphics** | Subtitle-engine text (libass): one font, one pink bar, fade and slide | Designed brand kit: animated lower-thirds, tracked labels, map/route animations, counters that tick, glass/blur panels, consistent motion language | ASS subtitles can't do designed motion graphics | High: graphics are where "template" shows first |
| 5 | **Story** | Sequence titles, plus a cash tally (added late) | Episode premise up front, a goal, stakes and obstacles, a progress system, a reveal or twist, a payoff ending, a reason to watch the next episode | We pick moments, then label them; story isn't designed first | High, and it's also the monetization shield (see 01 §2) |
| 6 | **Slow motion / speed** | `minterpolate` (old optical flow) or frame repeat | AI interpolation (RIFE) for clean slow motion; speed ramps eased in and out | Old ffmpeg in a sandbox, no AI models | Medium-high: our slow motion looks choppy or warped |
| 7 | **Camera feel** | Digital punch-ins and shakes, static centre crop for Shorts | Tracked reframing that follows the subject, eased zooms with motion blur, varied shot scale | No tracking implemented | Medium |
| 8 | **Colour** | One fixed mild grade | Per-scene correction, then a consistent look per game; gentle sharpening; optional fine grain | One global filter | Medium |
| 9 | **Length** | 3:05 | 8-20 min for long form, reached by covering a whole activity or several streams per episode, not by padding | One 58-minute stream with about 10 min of action | Medium: no mid-rolls, weak session watch time |
| 10 | **Shorts** | Centre crop, one caption, 11-28 s | Subject-tracked 9:16, payoff within 1 s, designed caption style, loop ending, readable HUD info rebuilt as graphics | Static crop; little Shorts-specific design | Medium |
| 11 | **Packaging** | Code-generated thumbnails: frame + big text | Designed thumbnail: cut-out subject, depth, colour contrast, one idea, 3 variants for A/B (picked by watch-time share) | Simple Pillow compositing | Medium (CTR) |
| 12 | **Compute** | 3 GB, 4-core VM; 180 s per command; ffmpeg 4.4; no installs | Native Mac with GPU/Neural Engine, modern ffmpeg, AI tools, real NLE/motion tools | We work through the desktop app's sandbox VM | Enabler for 3, 4, 6, 7, 10 |

## What v9 did right (keep it)
- Clean structure: hook, then sequences, then an ending.
- Cuts only remove waiting.
- No menus or maps on screen; no repeated moments.
- Real numbers from the HUD instead of invented ones.
- Loudness at -14 LUFS with true peak below -1 dB.
- Resumable renders.
- Rights-safe assets.
- Violence-free first 8 s and thumbnails.

These become the *floor*, not the target.

## Honest constraints
- **Source quality caps everything.** No editing turns 720p30 into a premium image.
  AI upscaling helps, but recording or downloading at 1080p60 (or higher) is the single biggest picture fix.
- **"Premium" is partly taste.** We need the owner's reference videos to calibrate.
  Otherwise we'll keep optimizing our own rubric.
- **No-commentary limits the narrative tools.** We can tell the story with structure, graphics,
  game dialogue and sound only. A voice track would be a separate owner decision; see `06_OWNER_CHECKLIST.md`.
