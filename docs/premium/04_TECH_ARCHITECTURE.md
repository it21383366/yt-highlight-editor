# 04: Technical architecture for premium output

## The constraint we hit
Today Claude reaches the Mac through the desktop app's sandbox VM:
- aarch64, 4 cores, 3 GB RAM;
- each command is limited to about 180 s, and background jobs die;
- ffmpeg 4.4;
- **no package installs and no network**.

That is why we have:
- synthesized music and SFX;
- old `minterpolate` slow motion;
- subtitle-engine text instead of motion graphics;
- no AI tracking, upscaling or speech-to-text.

The edit's quality ceiling is the toolbox's ceiling.

## Options compared
| Option | What it means | Pros | Cons | Verdict |
|---|---|---|---|---|
| A. Stay in the sandbox VM | Status quo | Nothing to install | Ceiling already reached | ✗ |
| **B. Claude Code running natively on the Mac** | Owner installs Claude Code + Homebrew tools; Claude runs commands directly on macOS | Full CPU/GPU/Neural Engine, all RAM, no 180 s cap, can install AI tools, can push to GitHub itself | One-time setup (about 30-60 min with the owner) | **✓ Recommended** |
| C. DaVinci Resolve Studio as render engine (scripted) | Claude builds timelines in Resolve via its Python API | Pro colour, Fusion graphics, Fairlight audio, optical-flow retiming; owner can open and tweak the project | Python/external scripting needs **Studio** (paid) since Free 21.1; GUI app must run; API is quirky | Optional add-on in phase 4 |
| D. Cloud GPU rendering | Upload footage to a cloud machine | Fast GPUs | Large uploads (GBs per stream), cost, privacy | ✗ for now |

## Recommended stack (Option B)
| Job | Tool | Why |
|---|---|---|
| Video engine | Homebrew **ffmpeg 7+** with VideoToolbox | Modern filters, hardware encode/decode, much faster than the VM |
| AI slow motion / 60 fps | **RIFE** (`rife-ncnn-vulkan`, or `venhance` on Apple Silicon) | Clean interpolated frames for slow motion and 30→60 fps |
| AI upscale (when the source is below 1080p) | **Real-ESRGAN** (ncnn macOS build, or `venhance`) | Sharper 1440p masters from weaker sources |
| Motion graphics | **Remotion** (React → video with alpha) | Designed, animated titles, counters, maps and tracked labels as code; brand kit per game; free for individuals/small teams |
| Dialogue/speech | **whisper.cpp** (Metal) | Finds game dialogue so we never cut mid-line; Shorts captions; finds funny lines |
| HUD data | OpenCV + Tesseract (already used), per-game HUD regions | Cash, position, round score, wanted level → progress tracker |
| Tracking / reframing | OpenCV trackers + saliency (optionally a small detector model) | Subject-following Shorts crops and tracked punch-ins |
| Beat grid | `librosa` / `aubio` | Snap cuts and payoffs to music beats |
| Thumbnail cut-outs | `rembg` / segmentation model | Subject cut-out with glow/shadow |
| Music + SFX | Licensed libraries on disk with a licence log (`assets/licences.csv`) | Real produced audio, Content-ID-safe |
| Optional finishing | DaVinci Resolve (free for manual tweaks; Studio for scripting) | Owner can open the edit and adjust it |

## Pipeline v5 (data flow)
```
VOD (1080p60+) ─► ingest + proxies (720p ProRes proxy for fast analysis)
    ─► analysis: audio features · scene cuts · whisper transcript · HUD OCR · UI/menu mask · music/radio mask
    ─► Claude: episode.json  (premise, goal, beats, climax, cold open)  ← reviewed by owner when unsure
    ─► Claude: edl.json v2   (picture cuts, speed ramps, reframes, graphics track, music map, SFX map, J/L cuts)
    ─► render picture  (ffmpeg + RIFE for slow motion, grade LUT, tracked zooms)  @ 1440p
    ─► render graphics (Remotion, alpha)  ─► composite
    ─► audio: stems (game / ambience / music / SFX) ─► mix with ducking + silences ─► loudnorm -14 LUFS
    ─► export: long = 1440p (H.264 high bitrate or ProRes); Shorts = 1080×1920
    ─► QC (tech) + review pack (proxy clips with audio, transition strips, audio graphs) ─► reviewer + owner
```
Key data contracts stay in JSON (as today), so a future Claude can continue from the repo.

## What carries over from the current code
- `hl/planner.py` → evolves into the EDL v2 builder (graphics and music tracks added).
- `hl/edit.py` → keeps resumable rendering; the ASS titles are replaced by Remotion overlays;
  `minterpolate` is replaced by RIFE.
- `hl/qc.py`, `hl/dossier.py`, `hl/detect.py`, `hl/thumbs.py` → keep and upgrade.
- `hl/music.py`, `hl/sfx.py` (synthesized) → retired once licensed libraries are in place.
  Keep only as a fallback for UI ticks.

## Hardware notes (to confirm with the owner)
We need the Mac model, chip, RAM and free disk space:
- Apple Silicon with 16 GB+ RAM makes RIFE/Real-ESRGAN/whisper practical.
- 8 GB still works, just slower.
- A 5-hour 1080p60 stream is roughly 15-40 GB; we also need working space for proxies and renders.
