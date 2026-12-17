# 07: Premium titles and AI slow motion (BUILT 2026-12-17, prototype stage)

The owner asked for premium text/titles and premium slow motion: *"do it, not tell me can't"*.
Both are now built and working in the cloud workspace. They don't need DaVinci, After Effects or the Mac.

## 1. AI slow motion: `hl/rife.py`
**What:**
- RIFE v4.26, a neural frame interpolator (MIT licence, hzwer/Practical-RIFE), running through
  onnxruntime on the CPU.
- It replaces ffmpeg `minterpolate`, which warps and smears game footage.
- Model: `models/rife/rife_v4.26.onnx` (23 MB, committed). Source: the ONNX export in
  github.com/Austat/ComfyUI-RIFE-ONNX.

**Measured on GTA VI frames** (predict the real middle frame from its neighbours, 540×960, PSNR, higher is better):

| Test pair | RIFE 4.26 | frame blend | frame repeat |
|---|---|---|---|
| crash clip, frames 0-2 | **28.7 dB** | 27.0 | 24.8 |
| frames 2-4 | **33.6** | 30.3 | 27.4 |
| frames 4-6 | **35.9** | 30.8 | 28.0 |
| frames 6-8 | **35.3** | 30.2 | 27.5 |

**Speed:**
- About 3.3 s per 1080×1920 in-between frame on 2 cloud CPU cores.
- About 1 s at 608×1080.
- On the Mac natively, onnxruntime's CoreML provider is picked automatically when present (expected much faster).

**How it edits like a pro (time remapping):**
- `keys=[(t, speed), ...]` defines a speed curve. Speed changes are **eased** (smoothstep), so the clip
  glides from 100% into 25% and back. It doesn't jump like v9 did.
- Research basis:
  - speed ramps gradually change speed between normal, slow and fast;
  - editors smooth the keyframes so the change isn't instantaneous;
  - easing makes motion start slowly then accelerate.
- Frames at ~1× speed are passed through untouched (they already carry real motion blur).
  Slow-motion frames are synthesized by RIFE. Fast-forward frames (>1.2×) get extra shutter blur so they don't strobe.
- Resumable, with a `budget` in seconds per call, for the Mac VM's 180 s command limit.

**Usage:**
```python
from hl import rife
rife.retime(src, start=534.0, end=546.5, out="drift.mp4",
            keys=[(0,1.0),(3.6,1.0),(4.6,0.25),(6.6,0.25),(7.4,1.0)], width=1920, height=1080, budget=150)
```

**To check on the Mac:**
- The VM has onnxruntime (version unknown). If the model fails to load there, run RIFE on the
  cloud side or natively on the Mac.
- `pip install onnxruntime` on the Mac gets the CoreML provider.

## 2. Premium motion graphics: `assets/mograph/kit.html` + `hl/mograph.py`
**What:**
- An After-Effects-style graphics kit written in HTML/CSS/JS.
- It's rendered frame by frame in headless Chrome with a transparent background, then encoded as ProRes 4444
  (alpha) and composited over gameplay with ffmpeg.
- Each frame averages 5-6 sub-frames across a 180° shutter, so it has **real motion blur**.

**Principles built in** (from research):
- **Easing, never linear.** Motion accelerates and decelerates. Overshoot-and-settle plus follow-through
  separate considered work from amateur work.
- **Stagger** letters and elements for a cascading, intentional feel.
- **Overshoot** past the final position, then settle.
- **Motion blur**, used sparingly.
- Secondary elements lag a few frames behind the primary motion.
- Exits are faster than entries. At most 2 elements animate at once.

**Templates:**

| Template | What it does | Use |
|---|---|---|
| `episode_title` | Tag line draws in → title letters rise from a mask with overshoot → light sweep across the title → gradient bar wipes → subtitle tracks in → exits upward with acceleration | After the cold open |
| `chapter` | Outlined giant number slides in, name rises letter by letter, gradient spine grows | Each sequence |
| `counter` | Odometer digits roll right-to-left with stagger, glow pulse, "+$1,318" delta pops | Persistent progress (cash/position/score, read from the HUD) |
| `label` | Pulsing dot on the subject, elbow line draws, label box wipes open; **follows an OpenCV-tracked path** | Introducing a car, character or target |
| `caption` | Shorts captions: word-by-word pop with overshoot, active word in brand colour, phone-safe outline | Shorts |
| `endcard` | Vignette, title, stat rows roll up one by one, next-episode tease | Last 5-15 s |

**Brand kits:** `vice` (GTA), `racing` (GT7/Forza), `tactical` (Valorant/CoD), `horror` (Resident Evil)
and `blocky` (Minecraft). Each sets its own colours and fonts, so channels and games don't look like one template.
- Fonts: Anton, Bebas Neue, Montserrat, Saira Condensed and Archivo Black, all SIL OFL, in `assets/fonts/ofl/`.
- We deliberately **don't** copy Rockstar's own font or logo style (their brand).

**Tracking:** OpenCV CSRT tracker (built into OpenCV 5) → smoothed path → `label` template follows the car.

**Usage:**
```python
from hl import mograph
mograph.render("episode_title", {"title":"Pawn Shop Spree","tag":"EPISODE 01 · VICE CITY",
               "sub":"4 shops. 1 afternoon.","brand":"vice"}, "title.mov", samples=6)
mograph.overlay("bg.mp4", [("title.mov", 0.2)], "out.mp4")
```

**Where it runs:**
- Needs Chrome + Playwright. Both are present in the cloud workspace.
- The Mac VM has no Chrome, so render graphics in the cloud (or natively on the Mac after setup)
  and copy the `.mov` files over.
- Compositing works anywhere ffmpeg does.

## 3. Next upgrades for this layer
- **Map route** template: stylized SVG route drawn between locations.
- **Glass panels:** render with the live frame inside Chrome so `backdrop-filter` blur works.
- Planner integration:
  - `hl/planner.py` emits `graphics` events (title, chapter, counter events from HUD OCR, labels from the tracker);
  - `hl/edit.py` composites them;
  - RIFE replaces `minterpolate` for all `speed < 0.8` pieces.
- Per-game brand tuning with the owner's reference videos (`06_OWNER_CHECKLIST.md`).

## Sources
- Speed ramping: gradual speed change, smoothing keyframes, easing. Adobe (premiere-pro-speed-ramp; Karen X. Cheng tutorial).
- Animation principles: easing, overshoot, follow-through. Graduate School USA "Animation Principles Every Motion Designer Should Know".
- Overshoot, stagger and motion blur. Alight Motion "top animation techniques".
- Follow-through and offset. "Video Motion Graphics" (Disney principles applied to AE).
- RIFE: arXiv 2011.06294. ONNX models: github.com/Austat/ComfyUI-RIFE-ONNX (MIT).
- Headless frame-by-frame HTML rendering with alpha: dev.to dsplce.co, and hackmd "Deterministic HTML/CSS/JS Animation Rendering".
