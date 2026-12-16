# Editing rules

## What counts as a highlight (no commentary → the gameplay must carry it)
Keep, in priority order:
1. Wins / clutches / comebacks / multi-kills / race wins / boss kills.
2. Spectacle: big crashes, explosions, chases, physics chaos, near-misses.
3. Funny or absurd moments (glitches, fails that are entertaining, not just sad deaths).
4. Tension + release: jump scares (horror), last-second saves, photo finishes.
5. Progress milestones worth context: first time reaching something, a big unlock, a key story beat.

Drop: menus, loading, lobbies, agent select, map vote, replays the game shows by itself, inventory
management, long driving with nothing happening, AFK, repeated near-identical moments (keep the best one).

## Long video structure
1. **Cold open** (5-8 s): the single best moment, optional 2-4 word overlay.
2. **Chapters** in stream order (chronological keeps the story coherent). Each chapter opens with a
   lower-third title for ~3 s.
3. Put a strong moment within the first 60 s after the cold open. If the stream started slowly,
   it's fine to skip early weak material entirely.
4. Merge clips < 8-12 s apart (profile `merge_gap`) so actions aren't chopped mid-fight.
5. Hard cuts between clips (with micro audio fades). Dip-to-black only for big time jumps (> 5 min).
6. **End card**: 15 s blurred gameplay + "Thanks for watching" for end-screen elements.

## Shorts selection
- 5 per stream, the strongest *self-contained* moments that need no context.
- Spread across the stream (≥ 2 min apart), and prefer variety of moment types.
- Start ≤ 2 s before the action; end ≤ 2 s after the payoff.
- Hook text: tease the payoff without spoiling it. ≤ 6 words. Examples (don't reuse verbatim):
  "He did NOT see this coming", "1v3 on match point", "Worst parking job ever", "Don't open that door".
- Layout: `blurfill` for most; `center` for FPS aim moments where the crosshair matters.

## Writing titles & chapters
- Specific beats generic: "Clutching a 1v4 on Ascent" > "Valorant Highlights #12".
- Game name in every title for search. Under 70 characters.
- Vary formats across uploads (question, statement, number, quote-style).
- Never claim something the video doesn't show.

## When detection is wrong
- Too many weak picks → raise `stop` floor in `score.find_candidates` or lower weights of the noisy
  signal in the profile. Too few → lower thresholds or increase `max_total`.
- Always log the change and the reason in `LEARNINGS.md`.
