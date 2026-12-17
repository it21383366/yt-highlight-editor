# docs/premium/: the premium house standard (CURRENT)

**Status: ADOPTED as the house standard on 2026-12-17.** Written as a draft while the owner's Mac was
off; the owner then watched premium test 2 (5-min GTA VI episode + Short) and approved it:
*"Those edits are perfect … This should be our current standards."* Where `docs/EDITING_RESEARCH.md`
(v3), `docs/EDITING_RULES.md` or the v4 section of `docs/WORKFLOW.md` disagree, this folder wins.

**How to make a video in this standard:** copy `examples/premium_gta_long.py` /
`examples/premium_gta_short.py` (they declare clips, markers, music cues, SFX and graphics as data) and
follow `docs/WORKFLOW.md` → "v5 premium procedure".

## Why this exists
- The owner watched the GTA VI 2026-12-16 v9 long video and the five Shorts.
- Verdict: *"still not in good standard for YouTube. Edits need to be more premium."*
- Our internal reviewer had scored v9 at 85/100. That gap is itself a finding: our review method
  (3-second contact sheets, no audio, no motion) cannot see what makes an edit feel premium.
  See `02_GAP_ANALYSIS.md`.

## Reading order
| File | What it answers |
|---|---|
| `01_RESEARCH.md` | What premium gaming edits do: picture, motion, sound, music, story, Shorts, policy. Includes sources. |
| `02_GAP_ANALYSIS.md` | Where v9 falls short of that, and why (tools, source footage, music, review method). |
| `03_PREMIUM_STYLE_BIBLE.md` | The proposed new house style: what every video must have, with per-game variants. |
| `04_TECH_ARCHITECTURE.md` | Which tools to add on the Mac and why. Options are compared, with a recommendation. |
| `05_ROADMAP.md` | Build order in phases, each with a test the owner can watch. Includes the new quality bar. |
| `07_PREMIUM_TITLES_AND_SLOWMO.md` | **BUILT:** AI slow motion (RIFE) + motion-graphics title engine, with measurements and usage |
| `08_PREMIUM_AUDIO.md` | **BUILT:** real music edited to picture (drops on payoffs), recorded SFX at sync points, dialogue ducking, stems |
| `09_NEXT_LEVEL_PLAN.md` | Everything else to improve, ranked, and what test 2 already includes |
| `06_OWNER_CHECKLIST.md` | What the owner needs to install, decide and send when back in the office. |

## The plan in one paragraph
The biggest problems aren't missing effects. Four things matter more:
1. **Source and picture quality.** The source was 720p30, upscaled to 1080p.
2. **Cheap-sounding audio.** The music and sound effects were synthesized by code.
3. **Template-looking graphics.** Subtitle-engine text, not designed motion graphics.
4. **A review loop that never watched or heard the video.**

The fix has five parts:
- Move rendering from the 3 GB sandbox VM onto the Mac itself, with modern ffmpeg plus AI slow-motion and upscaling.
- Replace synthesized music and sound effects with licensed, safelisted libraries.
- Build a real motion-graphics layer with a designed channel brand kit.
- Add a story layer, so each video is an episode with stakes and progress, not a highlight reel. This also protects monetization under YouTube's inauthentic and reused content rules.
- Review the actual rendered video with sound, plus owner feedback against 2-3 reference videos the owner picks as "premium".
