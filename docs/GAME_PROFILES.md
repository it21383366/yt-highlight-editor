# How detection works & per-game notes

## Signals (all computed from the VOD; no commentary/cam needed)
| key | what it measures | good for |
|---|---|---|
| `loud` | loudness vs the surrounding 2 min | fights, explosions, crowds |
| `rise` | sudden jump vs previous 5 s | jump scares, crashes, ambush |
| `flux` | transient strength (spectral flux) | gunfire, impacts |
| `dens` | how many sharp transients in ±2 s | sustained firefights |
| `lf` | bass energy | explosions, engines hitting limiter, impacts |
| `hf` | treble share | gunfire, glass, UI stings |
| `vis` | picture change between keyframes | fast action, camera whips |

Each is a robust z-score (median/MAD), clipped to [-2, 6], multiplied by the profile weight and
summed. **Dead time** (frozen picture ≥ `min_secs`, dark frames below `dark_max`, or absolute
silence below `silence_db`) gets -6. Peaks become candidates; windows grow while activity stays high.

Video is read from keyframes only (fast). Audio at 16 kHz mono, 0.1 s hop.

## Profiles (`config/profiles.json`)
- **valorant / shooter**: short punchy clips; transient density dominates. Buy phase is quiet
  and gets skipped naturally. Shorts use stronger zoom (1.45) so enemies are visible.
- **gta** (V, VI): explosions/chases → `lf` + `rise`. Longer windows; chases need context.
  ⚠ Licensed radio music raises loudness and Content ID risk.
- **racing** (GT7, Forza 5): engine noise is constant, so `loud` is weak; rely on `rise`
  (crashes), `flux` and `vis`. Overtakes are hard to hear. Review matters most here.
  ⚠ Soundtrack music is claimed often.
- **horror** (Resident Evil): `rise` is king (scares after silence). Dark scenes are normal:
  `dark_max` lowered to 8 so they aren't marked dead.
- **minecraft**: quiet game; creepers/TNT/damage show as `rise`/`lf`. Longer max clips (builds,
  mob fights need context).
- **default**: balanced; used for unknown games.

Add a game: new profile entry + aliases, start from the closest existing one, run, review, tune,
log it in LEARNINGS.md.

## Ideas not built yet (in rough value order)
1. Chat replay velocity (YouTube live chat JSON) as an extra signal. Very strong for streams.
2. OCR of kill-feed / "VICTORY" / position text per game.
3. Auto thumbnail frame + text render.
