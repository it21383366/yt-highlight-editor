# Per-stream workflow

Typical time: 4 h stream → about 20-40 short `run` calls in total (analysis is quick; rendering is the bulk).

## 0. Session setup
- `get_device_info`; connect `~/YT` if needed; ask delete permission on `~/YT` once.
- `cd "$HOME/mnt/YT/Stream Highlights/highlight-editor" && git log -1 && python3 -m hl list`
- Read `docs/LEARNINGS.md` for the latest tuning notes.

## 1. Identify the stream
- Ask the owner (or infer from filename) **which game** is in the VOD. If a stream mixes games,
  split work: create one job per game section using `--name` and trim with ffmpeg *copies* into
  `4_Review/` (never touch the raw file), or run as `default` and rely on review.
- Check resolution: anything above 1080p is downscaled automatically; HDR is tonemapped to SDR.

## 2. Analyse
```
python3 -m hl new "<file>" --game <game> --name "<Game> <YYYY-MM-DD>"
python3 -m hl run "<name>" --budget 160      # repeat until WAITING FOR REVIEW
```
Name convention: `<Game> <YYYY-MM-DD>` e.g. `Valorant 2026-12-20` (stream date, not upload date).

## 3. Review (the step that makes the video good)
Open `4_Review/<name>/plan.json` and the sheets in `4_Review/<name>/sheets/` (stage + Read them;
pages of the highest-ranked first). For every candidate decide:
- `keep`: true/false. Drop menus, loading screens, lobby/waiting, map voting, repeated similar
  moments, deaths with no story. Keep fights, clutches, crashes, chases, scares, funny physics, wins.
- Aim for **15-20 min** total kept (`long_estimate_s` is a guide; recompute after edits).
- `chapter`: put a name on the first candidate of each chapter. 4-8 chapters, specific
  ("The 1v4 on Ascent", "Police chase through Vice Beach"), never "Part 2".
- `cold_open`: by default the #1 ranked kept moment. Change `start`/`end` (seconds in the stream)
  if a better 5-8 s teaser exists; set `text` (≤ 4 words, e.g. "WAIT FOR IT", "HOW?!").
- `shorts`: 5 entries. Adjust `start`/`end` so the **action starts within the first 2 s** and the
  clip ends right after the payoff. Write `hook` (on-screen text, ≤ 6 words) and `title`.
  `layout`: `blurfill` (default, whole frame + blurred fill) or `center` (full-height crop, good
  for FPS crosshair moments). `zoom` 1.2-1.5 for blurfill.
- `long.titles`: 3 options; `long.description`: 2-3 sentence summary written for humans + search.
Then `python3 -m hl approve "<name>"`.

Tell the owner what you picked (short list with timestamps) **before** rendering if they are around;
if not, proceed and note it in the final message.

## 4. Render
`python3 -m hl run "<name>" --budget 160` until `ALL DONE`.
Outputs: `2_Long Videos/<name>.mp4`, `3_Shorts/<name> - Short N.mp4`,
`2_Long Videos/<name> - upload notes.md`.

## 5. Verify (never skip)
- `ffprobe` both outputs: 1920x1080 (or source height if lower) / 1080x1920, H.264 High, yuv420p,
  48 kHz AAC, durations as planned, Shorts < 60 s.
- Extract 3-4 frames from the long video (cold open, a lower third, end card) and 1 per Short;
  look at them. Check hook text is readable and not cut off.
- Integrated loudness around -14 LUFS (`ffmpeg -i f -af ebur128 -f null -`); -16 to -13 is fine.

## 6. Clean up & hand off
- Delete `4_Review/<name>/segs/`, `long_raw.mp4` once the final is verified (they are GBs).
  Keep `plan.json`, `score.npz`, `sheets/`, `review.html`.
- Append a dated entry to `docs/LEARNINGS.md`: game, stream length, what detection missed or
  over-picked, any profile changes and why.
- `git add -A && git commit`, then push (see CLAUDE.md → GitHub).
- Tell the owner: files ready, where, upload notes location, any copyright-music warning.


## v4 procedure (current, Dec 2026)
1. `python3 -m hl new` + `run` until features exist (audio, video, music "m", UI "u").
2. Build storyboard pages (`hl/dossier.py`), look at them, write `4_Review/<name>/v4/concept.json`:
   hook (≤8 s, no violence), sequences (one story, title promise), ending freeze on a strong frame.
   Pull real numbers (cash, laps, kills) from the HUD for tally captions.
3. `python3 examples/make_edl.py` → read the log (missing captions/titles, UI cuts, music beds).
4. `python3 examples/render.py edl_long "<out>" 130`, repeat until FINISHED (≤180 s per call).
5. `hl.qc.run_qc` + `contact_sheets(every=3)` + frame grabs at every caption time.
6. Independent reviewer subagent (rubric /100). Fix and repeat until ≥85. Don't deliver below 85.
7. Shorts: `shorts.json` → `examples/make_shorts.py` → render each → QC (vertical=True).
8. Thumbnails with `hl/thumbs.make` (no violence, ≤4 words), upload notes next to the video.


## v5 premium procedure (CURRENT STANDARD, adopted 2026-12-17)
Supersedes the v4 procedure above wherever they differ. Rules: `docs/premium/`.
1. **Analyse** as before (`hl new` + `hl run` until features exist), then watch storyboard pages and
   pick the *episode*: premise, goal/stakes, progress number read from the HUD, 2-4 turns, climax,
   payoff (`docs/premium/03_PREMIUM_STYLE_BIBLE.md` §A).
2. **Cut source segments** (copies, crf ≤ 15) of every stream range you will use into
   `4_Review/<name>/premium/src/seg_<start>.mp4`. Never touch `1_Raw Streams/`.
3. **Write the episode script** by copying `examples/premium_gta_long.py` (and `_short.py`):
   - `clips`: `C(seg, in, out, speed=, ramp=SLOW(...), reverse=, tin="whip|zoom|flash", jcut=, events=[...])`
   - events: `mark` (story beat for music anchors), `punch`/`push` (camera), `sfx` (catalog name + gain),
     `dip` (pull music before a hit), `gfx` (kit template + params: episode_title, chapter, counter,
     label, caption, endcard), `freeze` (payoff hold with Ken Burns).
   - `music`: cues from `5_Music Library/CC0/` with `anchor` (drop → mark) and a licence row in
     `licences.csv`. Run `hl.audio2.music_map` once per track to see drops/bars.
   - Grade preset per game (`GRADES` in `hl/premium.py`), brand per game in `kit.html`.
4. **Render** in steps (`gfx` → `clips` → `all`); everything is resumable. RIFE ramps are the slow
   part (~1-1.5 s/frame at 720p on 2 cores); never run two RIFE jobs at once (OOM).
5. **QC (quality bar v3)**: ffprobe (2560×1440 long / 1080×1920 Short < 58 s), `ebur128` -14 LUFS
   and ≤ -1 dBTP, frame sheet at every graphic + payoff, listen to the music stem around each anchor
   (no silent gaps), check no violence in first 8 s.
6. **Deliver**: long master to `2_Long Videos/`, Shorts to `3_Shorts/`, upload notes with music
   credits/licences and the licensed-game-music warning. Files > 400 MB: split for transfer.
7. **Learn**: append to `docs/LEARNINGS.md`, keep the episode script in `history/`, commit, push.
