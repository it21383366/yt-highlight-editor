# highlight-editor

Turns long gaming livestream recordings (1-5 h, no facecam, no commentary) into:
- a **15-20 min highlight video** (16:9, 1080p) with cold open, chapters and end card, and
- **5 YouTube Shorts** (9:16, 1080x1920, < 60 s) with hook text,
- plus **upload notes** (titles, description with chapters, tags) for each.

Built to be run by Claude on the owner's Mac. **Any new Claude session: read `CLAUDE.md` first.**

## How it works
1. **Analyse** game audio (loudness, sudden spikes, transient density, bass) and picture change
   to score every half-second of the stream; frozen/black/silent stretches are marked dead.
2. **Plan**: top moments become candidates; strongest are pre-selected to fill 15-20 min;
   5 spread-out moments become Shorts. Contact sheets + `review.html` are generated.
3. **Review** (Claude, optionally the owner): drop false positives, name chapters, write hooks/titles,
   then approve.
4. **Render** with ffmpeg in small resumable steps: long video segments → concat → loudness
   normalisation (-14 LUFS) → Shorts → upload notes.

## Folder layout
```
Stream Highlights/
  highlight-editor/   this repo
  1_Raw Streams/      put downloaded stream recordings here
  2_Long Videos/      results + upload notes
  3_Shorts/
  4_Review/           working files per stream
```

## Running it yourself on macOS (optional, faster than the VM)
```
brew install ffmpeg python
pip3 install numpy
cd "~/YT/Stream Highlights/highlight-editor"
python3 -m hl new "My stream.mp4" --game valorant --name "Valorant 2026-12-20"
python3 -m hl run "Valorant 2026-12-20" --budget 0      # 0 = no time limit
# review 4_Review/<name>/review.html + plan.json, then:
python3 -m hl approve "Valorant 2026-12-20"
python3 -m hl run "Valorant 2026-12-20" --budget 0
```

## Docs
- `docs/WORKFLOW.md`: step-by-step per stream
- `docs/YOUTUBE_STANDARDS.md`: algorithm, policy, encoding rules with sources
- `docs/EDITING_RULES.md`: what to keep, how to structure, how to write hooks/titles
- `docs/GAME_PROFILES.md`: detection signals and per-game tuning
- `docs/LEARNINGS.md`: running log of what each session learned
