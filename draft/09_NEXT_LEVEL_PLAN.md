# 09: Next-level plan: everything else we can still improve (2026-12-17)

The owner approved the premium titles and AI slow motion (07) and premium audio (08), and asked:
*"Think what other things we can improve. Best out of best."*
This is the ranked list, with what's already built in the premium test renders.

## Built into test 2 (premium episode + Short)
| Area | What changed | Where |
|---|---|---|
| Story | Cold open (payoff-first montage, no violence ≤ 8 s) → animated episode title → 4 chapter cards → persistent cash progress from the real HUD → payoff ending (vault freeze, Ken Burns) → stat end card + next-episode tease | `examples/premium_gta_long.py` |
| Camera | Eased punch-ins with micro-shake on hits, slow push-ins on tension, whip and zoom-blur transitions only at chapter changes, flash on hard reveals | `hl/premium.py` fx pass |
| Slow motion | RIFE ramps on 5 payoffs with varispeed audio and pre-impact silence | `hl/rife.py` + `hl/premium.py` |
| Picture | 720p → 2560×1440 Lanczos, contrast-adaptive sharpening, per-game grade (Vice: warm highlights, teal-leaning shadows, vibrance, gentle vignette) | `GRADES` in `hl/premium.py` |
| Audio | CC0 produced music edited to picture, recorded SFX at sync points, VAD ducking, stems, -14 LUFS | `hl/audio2.py` |
| Shorts | Payoff-first frame + tape-rewind into the story, sharp 4:3 gameplay band over a blurred fill (no soft 9:16 crop of 720p), word-pop captions in the top space, loop ending | `examples/premium_gta_short.py`, `master_vertical` |

## Next, in priority order
1. **Source quality (owner action, biggest picture gain):** record or download the VOD at 1080p60 or higher.
   - A higher-bitrate 1080p capture upscales far better than 720p.
   - 1440p uploads get YouTube's better codec.
2. **Reference calibration:** the owner sends 2-3 videos they see as premium (the friend's channel). We break them into reference cards (cut rate, graphic grammar, music density) and tune presets to match.
3. **Automatic HUD reading:** per-game OCR regions (GTA cash, racing position, Valorant score) feed the counter template automatically. Today this was read by hand.
4. **Auto-tracked labels:** OpenCV CSRT tracker → label path (proven in test 1). Next: pick targets automatically (largest moving vehicle/character).
5. **Thumbnails v2:**
   - subject cut-out with GrabCut / segmentation;
   - rim light and glow;
   - 2-3 word kinetic text in the brand kit;
   - 3 variants for YouTube A/B testing (it picks by watch-time share).
6. **Dialogue captions** (when a speech-to-text model is available on the Mac): word-timed captions for Shorts from game dialogue; chapters and summaries.
7. **Map-route template:** an animated route between pawn shops instead of driving footage. Teaches the geography and kills travel time.
8. **Per-game kits:** racing (lap/position tracker, telemetry-style lower-thirds), tactical (round score, clutch badge), horror (minimal UI, ambient score), Minecraft (build checklist, time-lapse).
9. **60 fps option** for racing/shooters: RIFE 2× on the whole timeline. That's practical once rendering runs natively on the Mac.
10. **Run natively on the Mac** (Claude Code): the 2-core cloud workspace renders this 5-minute episode in about an hour. The Mac's Apple Silicon (CoreML for RIFE, VideoToolbox encode) should be several times faster and has no 180 s command limit.
11. **Analytics loop:** after each upload, read YouTube Studio retention (30-s intro %, average viewed, key-moment dips). Log the cause in `docs/LEARNINGS.md` and adjust the cold-open and pacing presets.

## Quality bar v3
An edit ships only if all of these hold:
1. The owner approves after watching on phone and desktop.
2. The reviewer (frames plus audio stems and loudness graphs) finds no craft issue.
3. Technical QC passes (-14 LUFS, ≤ -1 dBTP, 1440p long / 1080×1920 Short, Short < 60 s).
4. Every asset has a licence row.
5. No violence in the first 8 s or in the thumbnail.
6. No synthesized placeholder music or SFX.
