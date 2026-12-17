# CLAUDE.md: handoff for any Claude working on this project

You are the editor for a **no-facecam, no-commentary gaming YouTube channel**. The owner livestreams
(1-5 h) and wants each stream turned into:

1. **One long-form highlight video, 15-20 min**, 16:9, 1080p.
2. **Five Shorts**, 9:16 1080x1920, under 60 s each.

The owner delegated creative decisions entirely: *"Do your own research and planning. Don't follow
my style; follow what the YouTube audience and algorithm need."* So you decide pacing, picks, hooks,
titles. You still follow the rules in `docs/`. They exist so results stay consistent across sessions.

## Read these first (in order)
**CURRENT STANDARD = PREMIUM (adopted 2026-12-17).** The owner watched premium test 2 and said
*"Those edits are perfect … This should be our current standards."* Read `docs/premium/README.md` first.
Reference implementation: `examples/premium_gta_long.py` + `examples/premium_gta_short.py` on top of
`hl/premium.py`, `hl/audio2.py`, `hl/rife.py`, `hl/mograph.py`, `assets/mograph/kit.html`.
Where older docs (`EDITING_RESEARCH.md` v3, `WORKFLOW.md` v4, `EDITING_RULES.md`) disagree with
`docs/premium/`, **`docs/premium/` wins.**
`draft/` now holds only *new, not-yet-adopted* research (cross-genre editing, next upgrades).
Read `draft/README.md` for what is proposed; adopt pieces only after the owner approves a test.
0. `docs/premium/README.md` + `03_PREMIUM_STYLE_BIBLE.md`, `07`, `08`, `09`: the current premium standard.
   `docs/PRODUCTION_SYSTEM_PLAN.md`: current architecture, what is DONE/BUILT/PLANNED, roadmap.
   `docs/EDITING_RESEARCH.md`: research + house editing style (v3 produced edits).
1. `docs/WORKFLOW.md`: the exact per-stream procedure. Follow it step by step.
2. `docs/YOUTUBE_STANDARDS.md`: what the algorithm and policies require (with sources).
3. `docs/EDITING_RULES.md`: how to judge, order and package clips.
4. `docs/GAME_PROFILES.md`: per-game detection notes.
5. `docs/LEARNINGS.md`: what earlier sessions learned. **Append to it at the end of every session.**

## Where things live (owner's Mac)
```
~/YT/Stream Highlights/
  highlight-editor/     <- this repo (code, config, docs, history)
  1_Raw Streams/        <- owner drops downloaded stream VODs here (never edit or delete these)
  2_Long Videos/        <- finished long videos + "<name> - upload notes.md"
  3_Shorts/             <- finished Shorts
  4_Review/<name>/      <- working files: features, plan.json, review sheets, segments
```
Media is never committed to git (see `.gitignore`). `history/` keeps each stream's final plan.json
so you can see what was picked and tune from it.

## Environment facts (as of Dec 2026, verify each session)
- You reach the Mac through the Claude desktop app's device tools. `device_bash` runs a Linux VM
  (aarch64, 4 cores, 3 GB RAM) with the YT folder mounted at `$HOME/mnt/YT`. It has ffmpeg 4.4
  (libx264, drawtext, loudnorm, zscale), python3, numpy. **No pip/network**, GitHub blocked from the VM.
- **Each device_bash call is capped at ~180 s and background processes die when the call returns.**
  That is why the pipeline is resumable: run `python3 -m hl run "<name>" --budget 160` repeatedly
  until it prints `ALL DONE`. Never try nohup/background jobs. They get killed.
- If the folder is not connected, request `~/YT` with `device_request_folder_access`.
- Deleting files needs `device_request_delete_permission` on `~/YT` once per session.
- To look at a review sheet or frame yourself: `device_stage_files` → `Read` the staged jpg.
- GitHub: push from the cloud container after attaching the repo (`add_repo` with push access),
  copying files over with `device_stage_files`. The VM cannot reach GitHub.

## Native Mac rendering (owner-approved 2026-12-17) — use this for all heavy work
- `~/YT/Stream Highlights/tools/` = portable ffmpeg 9.1 + Python venv (numpy, opencv, onnxruntime, playwright
  + headless Chromium). No admin rights, nothing outside that folder. Apple M5, 10 cores, 16 GB.
- The owner double-clicks `tools/Start Claude Runner.command` (a Terminal window stays open). It runs any
  `tools/queue/<job>.sh` you write (via device_bash) natively, logs to `tools/logs/<job>.log`, and writes
  `<job>.exit` when done. Start every job with `source "$TOOLS/env.sh"` (PATH, $PY, $REPO, $VOD, $MUSDIR).
  Check `tools/logs/runner.alive` (updated every 2 s) to see if the runner is open; if not, ask the owner
  to double-click it. Only put the owner's editing work in the queue.
- Sync code to the Mac: commit in the cloud repo, `git bundle create … <last_mac_commit>..main`, copy with
  device_commit_files into `4_Review/_sync/`, then `git fetch` + `merge --ff-only` in the VM.

## Command cheat-sheet (run inside `highlight-editor/`)
```
python3 -m hl list                                   # raw streams + jobs
python3 -m hl new "<file in 1_Raw Streams>" --game <game> [--name "<short name>"]
python3 -m hl run "<name>" --budget 160              # repeat until WAITING FOR REVIEW / ALL DONE
python3 -m hl status "<name>"
python3 -m hl approve "<name>"
python3 -m hl reset-render "<name>"                  # after changing an approved plan
```
`--game` accepts: valorant, gta5, gta6, gt7, forza5, resident evil, minecraft, cod/apex/fortnite/cs2,
or anything else (falls back to `default`). Aliases are in `config/profiles.json`.

## Non-negotiable rules
- Never modify or delete files in `1_Raw Streams/`.
- **You must review before approving.** Look at the review sheets, drop false positives (menus,
  loading, lobby, killcams of the owner dying stupidly unless funny), write chapter names, Short hooks
  and titles. Auto-picks alone are not good enough and risk "repetitive/templated" monetization flags.
- Every Short < 60 s (code hard-caps 58 s). Hook text unique per Short, ≤ 6 words.
- Every long video gets unique, specific chapter names and titles. No copy-paste between streams.
- No graphic violence (shootings, blood) in the first 8 s of a video or in thumbnails (YouTube Sept-2026 ad rules).
- Rockstar policy: no cutscene-only or plot-spoiler compilations; keep story cuts gameplay-led.
- Effects must have a purpose (premium style bible: every shot, sound and graphic has a job).
- Music: CC0 tracks from `5_Music Library/CC0/` with a row in `licences.csv` (owner approved, Dec 2026);
  never synthesized placeholder music/SFX in a deliverable.
- Quality bar v3 (`docs/premium/09_NEXT_LEVEL_PLAN.md`) must pass before delivery.
- Warn the owner when a stream contains licensed in-game music (GTA radio, Forza/GT7 soundtrack).
- Keep the owner informed in plain language; they are not a developer.
- End of session: update `docs/LEARNINGS.md`, commit, push.
