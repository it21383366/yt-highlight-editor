# 05: Roadmap: from v9 to premium

Every phase ends with something the owner can **watch**, with a pass/fail test.
No phase is "done" on our rubric alone.

## Phase 0: Calibrate "premium" (first session back, about 1 h with the owner)
- Owner sends 2-3 **reference videos** they consider premium (any game) and says what they like in each.
- Claude breaks each one down into a **reference card**:
  - cut rate;
  - shot length distribution;
  - graphics used;
  - music style and how cuts follow it;
  - SFX density;
  - colour look;
  - hook structure.
  
  Stored in `docs/premium/references/` (links and notes only, never their footage).
- Owner answers the v9 feedback questions (`06_OWNER_CHECKLIST.md` §2).
- **Exit test:** owner agrees that the reference cards describe what they want.

## Phase 1: Toolbox on the Mac (setup session, about 1 h)
- Install Claude Code on the Mac, then Homebrew, ffmpeg 7+, Python venv, Node, whisper.cpp, RIFE, Real-ESRGAN, Remotion.
- Benchmark on a 60 s clip:
  - RIFE 4× slow motion of a payoff;
  - Real-ESRGAN 720→1440 on 10 s;
  - whisper on a 5-minute segment;
  - Remotion render of one animated title with alpha.
- Move the repo's working copy to run natively; GitHub push straight from the Mac.
- **Exit test:** one 60 s **"tech demo" clip**. Same footage as v9, but with:
  - RIFE slow motion;
  - 1440p export;
  - one Remotion title;
  - licensed music and SFX.
  
  Owner compares it with the v9 version of that moment.

## Phase 2: Sound upgrade (biggest perceived-quality lever)
- Owner chooses a music source (§3 of the checklist). Claude builds `assets/music/` and
  `assets/sfx/` with a licence log, tagged by mood, BPM and energy.
- Build the audio engine v2:
  - beat grid;
  - cut snapping;
  - music map per section;
  - J/L cuts;
  - ambience bed;
  - layered SFX presets;
  - silence before payoffs;
  - dialogue-aware ducking (whisper).
- Re-cut the GTA VI pawn-shop episode audio only, keeping the same picture.
- **Exit test:** owner listens on headphones and phone speakers; rates sound ≥ 8/10.

## Phase 3: Motion-graphics kit
- Remotion project `graphics/`:
  - episode title;
  - chapter card;
  - progress tracker;
  - map route;
  - tracked label;
  - stat roll-up;
  - end card;
  - Shorts caption styles.
  
  Brand JSON per game (fonts, colours, motion).
- HUD OCR feeds the tracker automatically (GTA cash first; racing position; Valorant score).
- **Exit test:** owner approves a **graphics reel** (all elements on real footage, 30-45 s).

## Phase 4: Picture upgrade
- RIFE slow motion and 60 fps where the source allows.
- Per-scene correction plus a per-game LUT.
- Tracked punch-ins; motion blur on fast moves.
- Shorts tracking crop plus a stacked layout option.
- 1440p export by default.
- Optional: Resolve Studio route for owner-tweakable projects.
- **Exit test:** a side-by-side A/B of 3 moments (v9 vs. new) on the owner's phone and monitor.

## Phase 5: Episode brain
- `episode.json` brief (premise, goal, stakes, beats, climax, cold open, next-episode tease).
- The planner builds from the brief, not from detector candidates.
- Multi-stream episodes: combine the same activity across streams to reach 8-20 min honestly.
- **Exit test:** the first full premium episode (GTA VI) is published privately; the owner watches it end to end.

## Phase 6: Review loop v2 (runs inside every phase above)
- **Review pack** per render:
  - low-bitrate proxy MP4 with audio, chunked so the reviewer can watch it;
  - a 6 fps frame strip around every cut and transition;
  - loudness, music/dialogue and spectral graphs;
  - a list of every graphic and SFX with timestamps.
- Reviewer rubric v2:
  - 40% craft against the reference cards;
  - 30% story/retention design (hook within 0-30 s, a re-hook every 30-60 s, payoff in the last 20%);
  - 20% audio;
  - 10% technical and policy.
- **The owner's verdict overrides the score.** Publish only when the owner approves (until trust is built).
- After publishing, read YouTube Studio analytics (intro retention at 30 s, average % viewed,
  key moments) and log the lessons in `docs/LEARNINGS.md`.

## Phase 7: Scale
- Per-game presets for Valorant, GT7, Forza 5, GTA V, Resident Evil, Minecraft.
- A Shorts format library: feat, fail, ranking, before/after, wait-for-it.
- A/B packaging (3 thumbnails + titles) for every long video.

## Order and rough effort
| Phase | Depends on | Effort (Claude sessions) |
|---|---|---|
| 0 Calibrate | owner | 1 |
| 1 Toolbox | owner installs | 1 |
| 2 Sound | 1 + music choice | 2 |
| 3 Graphics | 1 | 2-3 |
| 4 Picture | 1 | 1-2 |
| 5 Episode brain | 2, 3, 4 | 2 |
| 6 Review v2 | 1 | built alongside 2-5 |
| 7 Scale | 5 | ongoing |

## New quality bar
- An edit ships only when all of these hold:
  1. reviewer v2 ≥ 85;
  2. the owner approves;
  3. technical QC passes;
  4. every music/SFX asset has a licence row;
  5. the first 8 s are violence-free.
- From the 3rd published episode on, check that 30-s retention is at least 55-60%
  (vidIQ's 60% benchmark is a reasonable target), and adjust the cold-open style if not.
