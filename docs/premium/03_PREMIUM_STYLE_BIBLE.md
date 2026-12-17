# 03: Premium style bible (proposed house style v5)

This replaces the "effects toolkit" mindset from `docs/EDITING_RESEARCH.md` v3. Premium means
**deliberate**: every shot, sound and graphic has a job. If something has no job, it is removed.

---

## A. Episode design (decided before any cutting)
Every long video is an **episode** with a written one-page brief (`episode.json`):
1. **Premise:** one sentence a viewer would repeat. Example: "Lucia and Jason rob every pawn shop in Vice City in one afternoon."
2. **Goal and stakes:** what success looks like, shown on screen (target $, laps, rounds, objective).
3. **Progress system:** a persistent on-screen tracker read from real game data
   (cash, shops 2/4, position P13 → P1, round score). It ticks with sound at every change.
4. **Obstacles / turns:** 2-4 moments where things go wrong or change. These are the mid-video hooks.
5. **Climax:** the biggest moment, kept for the last third (escalation).
6. **Payoff ending:** final result, a stat card (time, total, best moment), and a tease of the next episode.
7. **Cold open (0-15 s):** the most intriguing moment *without* its resolution, plus the premise.
   No violence in the first 8 s.

**Length:** whatever the activity supports. Target 8-20 min by covering a whole activity or
combining several streams of the same activity into one episode. Never pad.

## B. Picture
- **Master:** native 1080p or better source. Prefer 60 fps for driving and shooter games.
- **Export:** long videos at **2560×1440** (H.264 high bitrate, or ProRes for upload) for the
  VP9 encode. Shorts at 1080×1920.
- **Upscaling:** AI upscale (Real-ESRGAN) only when the source is below 1080p. Always run a
  check frame first; reject if faces or text get mushy.
- **Colour, per game:**
  - **GTA VI:** warm Vice City pastel, gentle contrast, highlight protection, slight teal shadows.
  - **Forza / GT7:** clean and punchy.
  - **Resident Evil:** cool, crushed blacks.
  - **Minecraft:** natural, saturated.
  - **Valorant:** neutral, sharp.
  
  Grade = correction (exposure/white balance per scene), then the game LUT, then light sharpening.
  Grain is optional and very light.
- **Slow motion:** only on payoffs, using AI interpolation (RIFE). Ramp in and out over 6-10 frames.
  Never more than once per sequence.
- **Camera feel:**
  - Tracked punch-ins (zoom follows the subject) with eased curves.
  - Motion blur on fast zooms and whips only.
  - Varied shot scale: wide establishing shot → mid → tight on payoff.

## C. Motion-graphics system (one designed kit per game, same grammar)
Built as code-driven templates (see `04_TECH_ARCHITECTURE.md`) and rendered with transparency.
| Element | Use | Rules |
|---|---|---|
| **Episode title card** | After the cold open | 2-3 s, kinetic type, game-themed background blur of the live frame |
| **Chapter card** | Each sequence | Number + name, slides in on a sound, leaves in under 2.5 s, never over the HUD |
| **Progress tracker** | Whole video | Small, top-right, counts up with a tick SFX; data from the game HUD (OCR) or manual entry |
| **Map / route animation** | Moving between locations | Stylized line drawn A → B over a blurred frame; 2-3 s. Replaces boring travel footage |
| **Tracked labels** | Introducing a character, car or target | Thin line + label that follows the object; once per subject |
| **Stat / reveal card** | Payoffs | Number rolls up, e.g. "+$3,634" |
| **Deadpan caption** | Comedy beats only | Max 1 per 45-60 s; style varies per game; ≤ 6 words |
| **End card** | Last 10-15 s | Result stats + next-episode tease; leave space for YouTube end-screen elements |

Motion language:
- One easing family (fast-out, slow-settle).
- Shapes enter in the direction of the action.
- Never more than 2 graphic elements on screen at once.
- Colours and fonts come from the game's brand kit (`brand/<game>.json`), so videos don't all look like one template.

## D. Sound
Layers, from bottom to top:
1. **Game audio:** cleaned and level-matched per clip. Dialogue is intelligible (ducks everything else).
2. **Ambience bed:** continuous room tone or city/track ambience under cuts, so jumps don't feel choppy.
3. **Music:** licensed tracks chosen per section mood.
   - Cut points snap to beats (beat grid detected).
   - A drop or hit lands on the payoff frame.
   - Music stops or dips before big moments (silence gives emphasis).
4. **SFX:** recorded library layers.
   - Transitions: whoosh. Impacts: thump + whoosh + detail.
   - UI ticks for counters.
   - Risers only into real payoffs.
   - Each SFX has a stated job, and no SFX type repeats twice in a row.
5. **Edits:**
   - J-cuts (hear the next scene first) into new locations.
   - L-cuts out of dramatic moments.
   - 10-30 ms fades on every audio edit (no clicks).

Mix targets: -14 LUFS integrated, true peak ≤ -1 dBTP; dialogue ≥ 6 dB above music. Music rights are recorded for every track.

## E. Shorts (designed for vertical, not cropped)
- **First second:** the payoff or the most absurd frame, plus a 2-5 word on-screen premise.
- **Framing:** subject-tracked 9:16 crop. When context matters, use a stacked layout:
  - top: zoomed action;
  - bottom: wider context or the rebuilt HUD stat.
- **Length:** 15-35 s typical. Loop ending: the last frame flows back into the first.
- **Captions:** big, centre-safe, word-by-word timing for any game dialogue.
- **Variety:** rotate formats (feat, fail, ranking, before → after, "wait for it") so the channel isn't one template.

## F. Packaging
- **Thumbnail:**
  - one subject, cut out (segmented) with an edge glow or shadow;
  - one bold idea in ≤ 3 words, or none;
  - high colour contrast against YouTube's UI;
  - 3 variants per video for A/B, judged by watch-time share.
- **Title:** specific activity + specific stakes, and it must match the cold open
  (YouTube scores the first 30 s against the promise).
- **Series naming:** e.g. "Vice City Crime Spree, Ep. 3", so viewers binge episodes and session time grows.

## G. Per-game presets (starting points)
| Game | Episode shape | Music mood | Signature graphic |
|---|---|---|---|
| GTA VI / V | Heist/crime spree with a money tracker | Synthwave / trap / Miami | Map route + cash counter |
| Forza 5 / GT7 | One race or championship; P-position comeback | Electronic / drum & bass | Position tracker + lap delta |
| Valorant / CoD / Apex | Match story: round score, clutches, MVP | Hybrid trap / EDM | Round tracker + kill-streak badge |
| Resident Evil | Survival chapter: ammo, health, objective | Dark ambient, mostly silence | Objective card + minimal UI |
| Minecraft | Build or challenge goal, before → after | Light / chill | Goal checklist + time-lapse |
