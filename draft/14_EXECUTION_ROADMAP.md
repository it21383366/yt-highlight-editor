# 14: Execution roadmap for the next upgrades (cloud now, Mac later)

Status: DRAFT (2026-12-17). Every phase ends in a **test the owner watches**, like premium tests 1-2.
Nothing in `draft/` becomes standard until the owner approves its test.

## Constraints today
- The owner's Mac is off (out of office). The cloud workspace has 2 cores, no GPU and ~8 GB RAM.
  - It can clone public GitHub repos.
  - HuggingFace and release-asset downloads are blocked.
- The cloud workspace has GTA VI 2026-12-16 source segments only (in `/home/claude/prem/src`, not in git).
  Other genres need the owner's VODs. Until then, we build and unit-test on GTA footage, plus
  short public-domain/CC0 test clips if available.
- Render speed: ~1 h per 5-min premium episode.

## Phase 1: Foundations (cloud, now) → *Test 3: "same GTA episode, kit-driven"*
1. `config/genres/*.json` (20 genres from `11`) + `config/games/gta6.json`. Loader in `hl/kits.py`.
2. `hl/premium.py` reads grade, budgets and SFX family from the kit (no hard-coded "vice").
3. SFX catalog tags + rotation (`13` §G1); `lcut`, low-pass FX, tape-stop and reverb tail keys.
4. New clip modes: `replay`, `timelapse`, `jumpcut`, `stutter`, `letterbox`.
5. kit.html templates: `position`, `scoreboard`, `attempts`, `badge`, `timer`, `lower_third`, `route`,
   `arrow`, `replay_bug`, `checklist`. Add brands `souls`, `sports`, `cozy`, `scifi`.
6. Automated reviewer v2 (`13` §K) on test 2 as the baseline.

**Acceptance:** re-render the GTA test from the kit. It must match test 2's quality, plus 1 replay, 1 map route and an
L-cut used where they have a job. Reviewer report attached.

## Phase 2: Camera intelligence and depth (cloud if models are reachable, else Mac)
1. Find licence-clean model files reachable from GitHub:
   - Depth Anything V2 Small ONNX;
   - SAM 2.1 tiny ONNX;
   - RF-DETR/RT-DETR ONNX + ByteTrack.
   Record each licence in `models/*/LICENSE`. If they are unreachable, queue them for the Mac.
2. Subject-centred punch-ins; tracked vertical reframe for Shorts; auto-tracked labels.
3. 2.5D parallax freeze; text-behind-subject title; thumbnail cut-outs (3 variants).

**Acceptance (Test 4):** a GTA Short using the tracked reframe, and a long-video title using text-behind-subject, plus a
parallax end card and 3 thumbnails. The owner picks which effects to keep.

## Phase 3: Event engine and planner (needs more VODs, ideally on the Mac)
1. HUD OCR (template digits first, OCR model second) for GTA cash, racing position/lap, Valorant score.
2. Audio event labels; banner detection (WASTED / VICTORY / K.O.).
3. Episode planner that drafts `episode.py` from events + shape; reviewer gates.

**Acceptance (Test 5):** from a fresh raw VOD, the planner's draft (after Claude's review) needs ≤ 20% manual
changes. Real numbers appear in every counter.

## Phase 4: Genre pilots (owner provides 1 VOD per genre)
Make one 5-min test + 1 Short in each of:
- racing (GT7 or Forza);
- tactical shooter (Valorant);
- horror (Resident Evil);
- sandbox (Minecraft).

Use each genre's playbook. The owner rates each one, and the approved kits become standard.

## Phase 5: Packaging and platform
- 3 titles + 3 thumbnails per video; auto chapters; translated metadata; a Related Video plan.
- Proposed rule updates from `12` added to CLAUDE.md after approval.

## Phase 6: Native Mac pipeline + analytics loop
- Owner installs the tools (`docs/premium/06_OWNER_CHECKLIST.md`).
- Measure render speed; switch to full-length 15-20 min episodes at premium density.
- Weekly retention review into LEARNINGS.

## What the owner needs to send or decide (when back)
1. One raw VOD from each of: a racing game, Valorant (or another shooter), Resident Evil (or another horror game), and Minecraft.
2. If possible, record or save **replays** in racing and sports games, for cinematic cameras.
3. Approve or decline the proposed rule changes in `12`:
   - the 15-second violence rule;
   - auto-dub off;
   - 3 thumbnails and 3 titles per video.
4. Optional: 2-3 videos from the friend's channel as a reference for calibration.
