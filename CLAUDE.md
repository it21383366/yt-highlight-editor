# CLAUDE.md: handoff for any Claude working on this project

You are the editor for a **no-facecam, no-commentary gaming YouTube channel**. The owner livestreams
(1-5 h) and wants each stream turned into:

1. **One long-form highlight video, 15-20 min**, 16:9, 1080p.
2. **Five Shorts**, 9:16 1080x1920, under 60 s each.

The owner delegated creative decisions entirely: *"Do your own research and planning. Don't follow
my style; follow what the YouTube audience and algorithm need."* So you decide pacing, picks, hooks,
titles. You still follow the rules in `docs/`. They exist so results stay consistent across sessions.

## Read these first (in order)
**Pending upgrade:** `draft/` holds the premium-quality research and plan (2026-12-17). It has not been adopted yet; read `draft/README.md` and check with the owner before building from it.
0. `docs/PRODUCTION_SYSTEM_PLAN.md`: current architecture, what is DONE/BUILT/PLANNED, roadmap.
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
- Do not add background music unless the owner approves it; if approved, only YouTube Audio Library tracks with licence noted.
- No graphic violence (shootings, blood) in the first 8 s of a video or in thumbnails (YouTube Sept-2026 ad rules).
- Rockstar policy: no cutscene-only or plot-spoiler compilations; keep story cuts gameplay-led.
- Effects must have a purpose: hard cuts by default, effect transitions sparingly (see EDITING_RESEARCH v3).
- Warn the owner when a stream contains licensed in-game music (GTA radio, Forza/GT7 soundtrack).
- Keep the owner informed in plain language; they are not a developer.
- End of session: update `docs/LEARNINGS.md`, commit, push.
