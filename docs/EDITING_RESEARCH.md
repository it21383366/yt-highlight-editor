# Editing research & v2 plan (2026-12-16)

Written after the owner rejected the first GTA VI edit ("sound badly mixed, editing bad, on-screen
text bad"). This replaces the editing approach in EDITING_RULES.md once the owner approves v2.

## What went wrong in v1 (diagnosis)
1. **Audio**: no music was added, but the GTA car radio was in the recording. Every cut jumped
   mid-song to another song or to silence, with only 0.12 s fades → sounds like badly mixed
   background music. Loudness normalisation then lifted the radio further.
2. **Cutting**: clips were detector windows (start/end where a loudness score crossed a threshold),
   not where the action naturally starts and ends. Weapon-wheel menus, map screens and
   half-finished actions stayed in; 14 s fragments were glued in recording order with no shape.
3. **Text**: generic all-caps overlays ("HOLD MY BEER", lower-thirds, end-card text) on a channel
   whose audience chose *no commentary*: they feel like interruptions, not value.
4. **Shorts**: a small 16:9 band floating on a blurred background, soft 720p upscale.

## Research findings (paraphrased; sources at bottom)

### No-commentary audience
- People watch no-commentary to experience the game itself, like a show. Story games are watched
  for missions and cutscenes; channels report some of their most-watched uploads are cutscenes and
  gameplay stitched into "movies" [gamesradar].
- Menus and waiting are retention killers on no-commentary videos; large drop-offs happen before
  gameplay starts [game retention study].
- Implication: **don't interrupt the game**. Minimal or no text; keep scenes complete; cut travel,
  menus, loading, inventory.

### Structure & cutting
- Pick one genre per edit; don't mix dialogue/story with stunt-montage rhythm [eklipse GTA edits].
- Start each clip as late as the viewer can still follow; end just after the payoff; cut on
  movement; for jumps keep the last second of run-up and the landing [eklipse].
- Montages are ordered by escalation (open strong, end on biggest); story edits follow the story
  and keep each scene complete [eklipse].
- Don't pad to hit a target length; stop when strong moments run out [eklipse].
- Cut dead space before it becomes visible; cut to audio peaks (impacts) rather than arbitrary
  points; speed ramps / flashes only at 2-3 peak moments per video [veo3ai].

### Audio
- Hard cuts between different background sounds feel sudden; use crossfades / J-cuts / L-cuts so
  sound flows across edits [hollyland, adorama].
- Game audio should carry the realism; let it breathe during action [veo3ai].
- Licensed radio cannot be cleanly removed after recording without AI stem separation (Demucs,
  Adobe Podcast) [OBS forum, demucs]; YouTube Studio's *Erase song* can remove a claimed song after
  upload [mubert]. Best fix is at the source: GTA VI *Mute Licensed Music*.
- YouTube loudness target about -13 to -15 LUFS [sweetwater].

### Shorts
- Viewers decide in 1-2 s; first frame must already show action/tension; 15-30 s; 4-7 word caption,
  large, high-contrast, inside safe areas; loop end to start where possible [dor.gg].
- **Fill the vertical frame** with gameplay; don't leave empty bars; keep character/crosshair/
  important HUD in the crop [dor.gg, eklipse vertical mistakes]. Chase-cam / centred action crops
  well; side-on or edge-of-frame payoffs don't [eklipse].
- Captions only where the viewer needs context; action clips need little text [eklipse].

### Text design
- Avoid decorative fonts; text must be legible on phones; don't cover HUD/action; place text in
  empty areas; don't put too much on screen [videomaker, wochit, lyger subtitling guide].

## Reference analysis: top-viewed videos (YouTube, checked 2026-12-16 via browser + storyboards)

| Video | Views | Length | What the edit does |
|---|---|---|---|
| Champs Network: "GTA 6 – CRAZY 5-Star Police Chase & Rampage at Vice Ocean Beach!" (no commentary) | 7.9M | 8:43 | ONE themed activity, long continuous takes, almost no cuts, no captions, small watermark only. Title = specific action + specific place. |
| Shirrako: "GTA 6 - Best Ending (True Ending)" (no commentary) | 8.7M | 12:01 | One complete story beat, unedited cutscenes + gameplay. |
| MKIceAndFire / Shirrako full walkthroughs (no commentary) | 4-14M | 4-36 h | Complete missions; longplay format. |
| Red Arcade: "GTA 6 CRASHES But They Get Worse As You Watch.." | 730K | 20:49 | Many 5-15 s clips ordered by **escalation**, small "LEVEL N" badge top-right, tiny source tag top-left, rare meme caption at bottom; 9 description chapters. |
| Rawzu: "20 Minutes of Satisfying Valorant Clips" | 2.6M | 20:19 | Back-to-back fights, no dead time, chapters by situation (clutches, retakes…). |
| Valorant montages (Zishu etc.) | 1-6M | 1:30-2:40 | Music-synced montages, not our format (we add no music). |
| PureGameplay / Throneful GT7 (no commentary) | 0.6-2.6M | 25-45 min | One complete race, onboard, untouched. |
| RE4 Remake "All Cutscenes (Game Movie)" | 2.3M | 2:53 h | Story-only cut. |
| GTA 6 Shorts (LuJax "Lucia Asked Jason…", 22 s) | n/a | 18-30 s | Full-screen 9:16 crop centred on the character; game's own subtitles; no big hook caption. |
| GTA 6 Shorts "Ranking the funniest…" | n/a | ~58 s | Black header band with title, numbered list 1-5, clip in middle: a list format. |
| FH5 / GT7 Shorts (jumps, P13→P1) | n/a | 45-65 s | Chase-cam crop; title states the feat with a number. |

**Takeaways for a no-commentary channel**
1. Winning no-commentary GTA videos are **one clear activity per video** (a chase, a heist, a mission, an ending) with a specific title, *not* a mixed bag of a session. A 1-4 h stream should therefore become **one main video about its best continuous activity**, not a highlight mash-up. Leftover great moments feed Shorts.
2. Long takes are fine, even preferred, as long as nothing boring is on screen. Cuts remove waiting, not action.
3. Compilations work when themed and escalating ("get worse as you watch"), with a small level counter as the only graphic.
4. Shorts: fill the screen with a crop centred on the subject; text is optional and small; the gameplay is the hook.
5. Racing: complete races or a single comeback ("P13 to P1") beat random race fragments.

## v2 editing plan

### Long video
- Owner decision (2026-12-16): style depends on the game; no text in long videos; minimal text in Shorts.
- Per-game default format:
  - GTA / open world: **one themed episode** around the stream's best continuous activity
    (e.g. "Pawn shop robbery spree", "5-star chase"), story cut, 8-20 min. If the stream has two
    strong activities, make two videos rather than one mash-up.
  - Resident Evil / story games: story cut of the chapter(s) played, cutscenes kept.
  - Valorant / FPS: action cut of rounds/fights, chapters by situation, escalation order.
  - GT7 / Forza: one complete race or a comeback race (story cut); stunts/crashes → Shorts or a
    themed escalating compilation once enough footage exists.
- **Two cut styles, chosen per stream:**
  - *Story cut* (GTA story, Resident Evil, Minecraft progression): missions/scenes in order,
    each kept complete (setup → action → result), cutscenes kept, travel/menus/loading/inventory
    removed. Reads like an episode.
  - *Action cut* (Valorant/FPS, chaos sessions): rounds/fights trimmed to payoff, open with a
    strong moment, escalate.
- **Cut points** = natural boundaries: scene changes (ffmpeg `scdet`), cutscene start/end,
  entering/leaving a vehicle or building, round start/end. Never mid-action, never on a menu.
- **Auto-remove**: map/pause screens, weapon wheel (blur overlay), phone menus, loading/black,
  long straight driving.
- **No on-screen text** by default. Chapters go in the description only. No cold-open caption.
  End: last scene fades out over ~2 s; YouTube end-screen elements sit over real gameplay.
- Cold open (optional): 3-6 s of the best moment, no text, then straight into the story.

### Audio
- Never add music. Crossfade every cut (0.4-0.8 s equal-power `acrossfade`); match clip loudness
  before joining; final -14 LUFS.
- Detect radio music (beat-strength feature, see LEARNINGS) and avoid cutting inside it; prefer
  scenes without it. Recommend *Mute Licensed Music*; tell owner to use *Erase song* in Studio if
  a claim appears.

### Shorts
- Full-screen 9:16 crop of gameplay (no blurred band). Crop centre set per Short to follow the
  subject (car/character), with optional slow pan if the subject moves.
- 15-35 s, action visible in the first second, end right after the payoff.
- Caption only when context is needed: ≤ 5 words, appears for the first ~2.5 s, heavy font with
  thick outline + shadow, upper-middle safe area. Some Shorts get no text.

### Process
- **Style sample first**: before rendering everything, render a ~60-90 s sample of the long cut
  and one Short; owner approves the look, then full render.
- Source quality: download streams at 1080p60 where available.

## Sources
- https://www.gamesradar.com/no-commentary-playthroughs-are-the-netflix-of-videogames
- https://docs.google.com/document/d/1D4ZcUCErHkwATVYicddPUOBJMljW4lYo3HBW53uqdHQ (game retention study)
- https://blog.eklipse.gg/streaming-tips-2/gta-edits-montages.html
- https://clip.dor.gg/en/blog/gaming-shorts-viral-pattern
- https://www.veo3ai.io/blog/gaming-video-edit
- https://store.hollyland.com/blogs/creator-hub/make-perfect-transition-audio
- https://www.adorama.com/alc/recording-techniques-and-audio-cuts/
- https://www.sweetwater.com/insync/how-to-master-audio-for-youtube/
- https://mubert.com/blog/?p=6479 (YouTube Erase song)
- https://obsproject.com/forum/threads/how-to-separate-different-output-audios.120827/
- https://blog.eklipse.gg/basic-knowledge/common-vertical-video-mistakes-streamers-fix.html
- https://www.videomaker.com/?p=86632 ; https://www.wochit.com/blog/3-mistakes-avoid-using-text-videos/
- https://lyger.github.io/scripts/guides/subtitling.html

## v3: owner wants a *produced* edit (2026-12-16)
Owner feedback on v2: "you just cut and added simple text; I need a good edit: transitions,
animations, motion." So the house style is now **produced gameplay edits**, built with `hl/edit.py`
(EDL renderer) + `hl/sfx.py` (synthesised SFX, no copyrighted samples).

### Effects toolkit and when to use it (research-backed: speed ramps into payoffs, zoom/whip
transitions with motion blur, layered whoosh/impact SFX under every move, pop-in text ~0.3-0.5 s,
freeze frame / slow-mo replay for the key moment; and restraint so effects stay meaningful)
| Effect | EDL | Use for |
|---|---|---|
| Speed-up | `speed: 1.3-1.8` | travel, lockpicking, looting: anything repetitive |
| Slow-mo (motion interpolated, audio pitched down + "slowdown" SFX) | `speed: 0.5-0.6` | the single best beat of a sequence (shot, jump, crash) |
| Punch-in zoom (+impact SFX) | `fx punch` | reveals, hits, a character entering |
| Camera shake (+boom) | `fx shake` | gunshots, crashes, landings |
| Slow push-in | `fx push` | calm establishing shots, title shots |
| Zoom transition (blur + whoosh) | `tin: zoom` | jumping forward in time inside a scene |
| Whip transition (directional blur + panned whoosh) | `tin: whip_l / whip_r` | moving to a new place/room |
| Flash (+impact) | `tin: flash` | after a teaser, into a title, into a freeze |
| Glitch (RGB split + glitch SFX) | `tin: glitch` | after violence/chaos, sparingly |
| Mission title (slide-in + accent bar) | `title kind mission` | start of every activity/chapter |
| Freeze + "complete" card (riser + boom) | `freeze` + `title kind complete` | end of an activity |
| Pop caption | `title kind pop` | Shorts hook, ≤ 5 words, 2 lines max |
Rules: max one slow-mo per sequence; max ~1 transition effect per 5-8 s; plain cuts inside
continuous action; cold open = 2-3 s slow-mo teaser of the best beat, then flash to the title.
Long videos are output at 1920x1080 (upscaled from 720p sources) for better YouTube encoding.
