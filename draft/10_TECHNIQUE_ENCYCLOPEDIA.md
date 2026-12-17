# 10: Editing technique encyclopedia: every tool, its job, and how to use it premium

Status: DRAFT research (2026-12-17). Not adopted. Covers every game genre, not only GTA.
The adopted house standard is `docs/premium/`. This file says which tool to use, when to use it,
and how to use it well.

**The one rule above all others:** a technique is allowed only when it has a *job*. The job must
be one of these:
1. **Clarify:** the viewer understands what happened.
2. **Emphasise:** this moment matters more.
3. **Compress:** skip time without confusion.
4. **Shape emotion:** tension, release, comedy, awe.
5. **Orient:** where are we, what is the goal, how far along.
6. **Brand:** this is *our* channel.

If you can't name the job, don't use the technique. Premium edits feel premium because of *restraint plus
precision*, not effect count. Montage guides say pacing expectations in gaming are high: frame-accurate
beat sync, speed ramps and polished effects. They also say no amount of sync rescues dull clips. Clip
choice comes first ([OnsetEngine](https://onsetengine.pages.dev/guides/edit-gaming-esports-montages-fast),
[DOR](https://clip.dor.gg/en/blog/how-to-make-gaming-montage)).

Legend for "Engine":
- **BUILT:** in `hl/premium.py`, `hl/audio2.py`, `hl/rife.py` or `hl/mograph.py`.
- **PARTIAL:** exists but limited.
- **NEW:** to build (see `13_IMPROVEMENT_PLAN.md`).

---

## A. Cutting (where one shot becomes the next)

| Technique | Job | Premium execution | Overuse / never | Engine |
|---|---|---|---|---|
| **Hard cut** | Default join | Cut on action: mid-movement, mid-swing, mid-turn. The motion hides the cut. | Cutting on a static frame or a half-faded HUD message | BUILT |
| **Cut on action / match on motion** | Invisible continuity across a time skip | The car exits frame left in A and enters from the right in B, with the same direction and speed | Mismatched screen direction (crossing the line) | NEW: motion-vector match |
| **Match cut (shape/graphic)** | Elegant time or location jump | Same shape or colour in the same screen position: wheel → wheel, sun → headlight, crosshair → round icon | More than 1-2 per video, because the trick becomes visible | NEW (needs frame similarity search) |
| **Smash cut** | Comedy or shock contrast | Loud to silent, or calm to chaos, on a single frame with no transition | Using it on non-contrasting shots | BUILT (just a cut, needs the planning rule) |
| **J-cut** (audio leads) | Pull the viewer into the next scene | Next scene's ambience or engine 0.3-1.0 s before the picture | Leading with music only | BUILT (`jcut=`) |
| **L-cut** (audio trails) | Let a payoff breathe | Explosion tail, crowd or radio continues over the next shot | Trailing dialogue that clashes with new dialogue | PARTIAL: add `lcut=` |
| **Jump cut** (same angle, time skipped) | Compress repetitive action (looting, building, menus) | 3-6 quick jumps with a tiny punch alternation (100% / 108%) so it reads as intentional | Hiding mistakes in a story moment | NEW: `jumpcut` sequence helper |
| **Cutaway / insert** | Show the detail that matters (cash HUD, fuel gauge, kill feed, map) | 0.6-1.2 s zoomed insert of the HUD element, then back | Inserting where the HUD is unreadable | NEW: HUD-zoom insert template |
| **Cross-cut / parallel action** | Tension between two threads (co-op partner, chase vs police) | Alternate shots that shorten as the threads converge | Cutting between threads with no causal link | NEW (needs multi-POV or timeline separation) |
| **Elliptical cut / "time-skip" card** | Skip long travel, grind or waiting | Map-route animation or "20 MINUTES LATER" card with a whoosh | Skipping the *cause* of a payoff | PARTIAL (chapter cards); map route NEW |
| **Montage sequence** | Show progress over time (grind, training, building, tries) | Music-led, cuts on beats, 6-15 shots, progress counter rising | Montage of moments that each deserved a full scene | BUILT (music-anchored) |
| **Pre-lap title / cold open** | Hook: show the end first | Most intriguing frame *without* resolution, then "earlier…" or rewind | Spoiling the actual climax result | BUILT |

**Cutting rhythm rules (all genres):**
- Shot length should vary. A steady metronome of 2-second cuts is tiring.
- Use fast passages (0.4-1.5 s shots) for chaos and slow ones (4-10 s) for tension and atmosphere.
- Retention studies of long videos favour tight pacing with a visual reset every 10-20 s in the opening minutes. Once the viewer is hooked, the gaps can widen to 25-40 s ([AIR Media-Tech](https://air.io/en/youtube-hacks/advanced-retention-editing-cutting-patterns-that-keep-viewers-past-minute-8)).
- Calm and intense passages should alternate on purpose.

## B. Time manipulation

| Technique | Job | Premium execution | Overuse / never | Engine |
|---|---|---|---|---|
| **Speed ramp** (velocity) | Emphasise impact inside continuous action | Eased ramp 1× → 0.25× over 6-10 frames before impact, hold, ease back. Audio varispeeds with the picture. | Ramps on every kill (montage disease); linear ramps | BUILT (RIFE, smoothstep) |
| **AI slow motion** | Reveal what was too fast to see | RIFE frame synthesis, not frame blending; pre-impact silence | Over 3-4 per 5 min; on slow, uneventful motion | BUILT |
| **Speed-up (fast forward)** | Compress travel and routine | 1.3-2× still reads as real time; above 2× use `tmix` blur and a whoosh. Above 6×, use a time-lapse look. | Speeding dialogue | BUILT |
| **Time-lapse / hyperlapse** | Show long construction or travel as one beat | 10-60× with frame-sampling plus motion blur; stabilise; music-led | Time-lapse of a menu | NEW: `timelapse` clip mode (sample + blend) |
| **Freeze frame** | Introduce, judge or punctuate | 0.6-1.5 s hold with a Ken Burns push, label or caption, and a "record scratch" or impact | More than 1 per chapter | BUILT |
| **Freeze + character/vehicle intro card** | Introduce a recurring subject | Freeze, subject cut-out (SAM 2), name in brand type, 1 s, then unfreeze | Introducing NPCs that never matter | NEW (segmentation) |
| **Rewind / reverse** | Show *how* we got here after a payoff-first open | VHS or tape-rewind look, 4-6× reverse, rewind SFX, then play | Rewinding more than once per video | BUILT (Short) |
| **Instant replay** | Let the viewer re-see a skill moment | Replay at 0.5× from a tighter crop. A small "REPLAY" tag shows it is a repeat, not new action. | Replaying routine actions | NEW: `replay` clip option (auto-crop on subject) |
| **Stutter / repeat** | Comedy or "did that just happen" | Repeat the key 0.4 s two or three times, each punch-in tighter | Using it in serious moments | NEW (trivial) |
| **Bullet-time orbit** | Hero moment | Only possible from replay or photo-mode cameras. Otherwise fake it with a depth-based 2.5D parallax (see D). | Faking 3D with a visible stretch | NEW (depth) |

## C. Camera (virtual camera moves on the captured frame)

| Technique | Job | Premium execution | Overuse / never | Engine |
|---|---|---|---|---|
| **Punch-in** (snap zoom) | Emphasis on a hit or reaction | 105-112%, centred on the *subject* (not frame centre), eased 3-5 frames, micro-shake 1-3 px | Punch on every cut; centre-frame punch that crops the subject | BUILT (centre only) → NEW subject-centred |
| **Slow push-in** | Build tension | 100 → 106% over 3-8 s, linear or ease-in | On action shots (fights the motion) | BUILT |
| **Pull-out / reveal** | Show the scale of a payoff (crash, build, horde) | Start tight (115%), ease out to 100% | Pulling out to reveal nothing | NEW (trivial) |
| **Digital pan / reframe** | Fix composition; vertical crops | Follow the subject with critically damped smoothing (no jitter) | Visible lag behind fast subjects | NEW: tracker-driven (RF-DETR/ByteTrack or SAM 2) |
| **Camera shake** | Physical impact | Decaying 2-6 px noise, 6-10 frames; motion-blurred | Constant shake (nausea); shake on UI-heavy frames | BUILT |
| **Whip pan / whip transition** | Energetic scene change | 6-8 frames directional blur and offset, plus a whoosh, in the direction of on-screen motion | More than once per chapter change | BUILT |
| **Zoom-blur transition** | Dive into a new location | Radial blur in, cut, radial blur out on a whoosh | Using it as a default join | BUILT |
| **Letterbox (2.39:1 bars)** | "Cinematic" mode: cutscene-like, establishing beats | Ease bars in over 12 frames before a beat, out after | Permanent bars on gameplay (the HUD is lost) | NEW (trivial) |
| **Split screen** | Simultaneity (co-op partners, before/after, rival positions) | Two panels with a thin separator and labels; synced on action | Splitting two boring shots | NEW: layout template |
| **Picture-in-picture** | Show context while focusing (minimap, rear view, kill feed) | Rounded panel, drop shadow, 20-25% size, corner opposite the action | PiP covering the HUD | NEW |
| **Multi-angle replay** | Racing, sports and fighting replays | Use the game's own replay cams when recorded; otherwise crop variety | Mixing frame rates | NEW (needs replay capture by owner) |

## D. Depth and segmentation effects (premium "wow", use rarely)

These need models. Depth Anything V2 **Small** is Apache-2.0; its larger sizes are non-commercial, so
never use them ([Depth Anything V2](https://cdn.jsdelivr.net/gh/depthanything/depth-anything-v2@main/README.md),
[Roboflow licence note](https://roboflow.com/model-licenses/depth-anything-v2)). SAM 2 is Apache-2.0 and
segments and tracks objects in video ([Meta](https://ai.meta.com/blog/segment-anything-2/)).

| Technique | Job | Premium execution | Overuse / never | Engine |
|---|---|---|---|---|
| **2.5D parallax freeze** | Hero freeze frames (payoff, end card, episode title) | Depth map, split into 3 layers, inpaint the gaps, camera drift 2-3 s | On busy frames with thin objects (hair, fences) | NEW |
| **Text-behind-subject** | Premium title look | Title rendered *between* the background and the segmented character/car | Every title; when the subject mask is poor | NEW |
| **Rack focus (fake DoF)** | Direct attention in a busy frame | Depth-based blur ramps from background to subject over 10 frames | Blurring gameplay the viewer wants to read | NEW |
| **Subject glow / rim light** | Thumbnails and intro cards | Segmented subject, outer glow in the brand colour | On moving video (looks cheap) | NEW (thumbs) |
| **Background desaturate / spotlight** | Point out a target or threat | Everything but the subject goes 70% grey for 1 s with an "attention" SFX | Overuse makes the HUD hard to read | NEW |

## E. Picture: colour, texture and finishing

| Technique | Job | Premium execution | Overuse / never | Engine |
|---|---|---|---|---|
| **Correction** (exposure, white balance per scene) | Consistency | Normalise each clip toward a reference luma and white point before the look | Skipping it (clips jump in brightness) | NEW: auto-match |
| **Per-game look** (grade/LUT) | Brand and mood | Gentle: highlight protection, slight split-tone, vibrance, not saturation | Teal-orange everything; crushed HUD | BUILT (vice), NEW presets |
| **Sharpening** (CAS) | Perceived detail after upscale | 0.4-0.6 strength after scaling | Halos | BUILT |
| **AI upscale** | Sub-1080 sources | Real-ESRGAN-class only after a check-frame QA; never on text-heavy UIs | Waxy faces | NEW (Mac) |
| **Grain** | Bind graphics and footage, hide banding | Very light, luma-only, only in cinematic/horror kits | On racing/esports (reads as noise) | NEW |
| **Vignette** | Draw the eye | 10-15% in cinematic kits | On UI-dense frames | BUILT |
| **Flash frame / exposure dip** | Hit punctuation, transition | 1-2 frames white or brand colour at 30-60% | Strobing (photosensitivity risk); more than 1 per 20 s | BUILT |
| **Chromatic aberration / glitch** | Digital-world flavour (cyber, hacking, sci-fi, error) | 2-4 frames on a transition only | As a constant effect | NEW (kit-specific) |
| **Glow / bloom** | Neon, magic, night cities | Threshold bloom at quarter size | Blowing out the HUD | NEW (kit-specific) |
| **Black and white / desaturate** | Flashback, "death", recap | Fade 70-100% desaturation for flashbacks | Long stretches | NEW (trivial) |

## F. Motion graphics and text

| Technique | Job | Premium execution | Overuse / never | Engine |
|---|---|---|---|---|
| **Episode title** | Promise and brand | 2-4 s after the cold open, kinetic type, light sweep | Before the hook | BUILT |
| **Chapter card** | Orientation | Number + specific name; in under 2.5 s | "Part 2" names | BUILT |
| **Progress tracker / counter** | Stakes made visible | Real HUD numbers (cash, laps, round score, days survived, blocks placed) | Invented numbers | BUILT (manual values) → NEW HUD OCR |
| **Tracked label / call-out** | Introduce a subject or point at a detail | Thin leader line follows the object; 2-3 s; once per subject | Labelling obvious things | PARTIAL (path keyframes) → NEW auto-track |
| **Map / route animation** | Orient and compress travel | Stylised route draws A → B over a blurred frame, with location pins | Real map screenshots with no styling | NEW |
| **Stat / reveal card** | Payoff numbers | Odometer roll-up with ticks; final number lands on a music hit | Stat spam | BUILT |
| **Deadpan caption** | Comedy beat | ≤ 6 words, after the beat, 1 per 45-60 s | Explaining the joke; meme fonts | BUILT |
| **Dialogue subtitles** | Accessibility, Shorts retention, foreign viewers | Word-timed, brand font, safe area | Burned-in on long videos (use an SRT upload instead) | NEW (Whisper) |
| **Kill / combo / streak badge** | Skill moments (shooters, fighting, sports) | Small badge pops with a tick SFX; counts streaks | Every kill in a 40-kill match | NEW |
| **Scoreboard / round tracker** | Match structure (tactical shooters, sports, fighting) | Persistent mini-score that animates on change | Duplicating an on-screen game scoreboard | NEW |
| **Lower third** (location / time / mission) | Orient at chapter start | "VICE BEACH · 2:14 PM" in tracked type | Every scene | PARTIAL (`label`) |
| **End card** | Session time, next video | Results + tease; leave the end-screen zones clear | Asking for subs with no reason | BUILT |
| **Countdown / timer** | Ticking-clock tension (heists, raids, speedruns) | Mono-spaced timer from real HUD time, turns red under 10 s | Fake urgency | NEW |
| **Arrows / circles** | Point at a tiny detail | Hand-drawn style stroke animates on, 1 s | MS-Paint red circles (cheap) | NEW |

Graphic grammar, from `docs/premium/03`:
- one easing family;
- shapes enter in the direction of the action;
- at most 2 graphic elements on screen at once;
- colours and fonts from a per-game brand.

## G. Sound

| Technique | Job | Premium execution | Overuse / never | Engine |
|---|---|---|---|---|
| **Music edited to picture** | Emotion and pace | Drops land on payoffs, sections change at story beats, loops on downbeats | One track wall-to-wall | BUILT |
| **Beat-snapped cuts** | Montage energy | Cuts within ±1 frame of beats only in montage passages | Snapping story cuts (they become predictable) | PARTIAL (music map exists; snapping helper NEW) |
| **Music dropout (silence)** | Emphasis before a hit | Music pulls 0.3-1.0 s before impact, slams back on the hit | Every hit | BUILT (`dip`) |
| **Ducking under dialogue** | Clarity | VAD-driven, -8 dB, 150 ms attack, 400 ms release | Pumping | BUILT |
| **Whoosh / riser / impact layers** | Sell motion and transitions | Layered: whoosh plus low thump plus detail; no repeats back to back | The same whoosh on every cut | BUILT |
| **Foley sweetening** | Exaggerate game sounds (cash, reload, door, footsteps) | Add a library layer at -6 to -10 dB under the game sound on key actions | Replacing game audio entirely | NEW (catalog tags) |
| **Low-pass "underwater" / muffle** | Disorientation (explosion, hit, death, flashback) | 300-800 Hz low-pass sweep plus a ringing tone, 1-2 s | Long durations | NEW (trivial) |
| **Reverb / echo tail** | Make the final word or hit linger | Throw reverb on the last syllable or impact into silence | On everything | NEW |
| **Record scratch / tape stop** | Comedy freeze | Pitch-down to stop, 0.4 s | Every freeze | BUILT (SFX) |
| **Ambience bed** | Hide cut seams | Continuous city, track or room tone under jump cuts | Loud beds that mask dialogue | NEW |
| **Stem separation** | Remove licensed in-game radio music while keeping SFX and dialogue | Source separation of game audio, then drop the music stem | Assuming it removes all Content ID risk | NEW (licence check needed: see 13) |
| **Loudness and true peak** | Platform consistency | -14 LUFS, ≤ -1 dBTP (target -1.5 for AAC overshoot) | Brick-walled masters | BUILT |

## H. Story devices

| Device | Job | Premium execution | Engine |
|---|---|---|---|
| **Cold open (in medias res)** | Hook | Most intriguing *non-graphic* frame first; question, not answer | BUILT |
| **Premise line** | Promise | ≤ 7-word title/sub ("4 shops. 1 afternoon.") | BUILT |
| **Goal + stakes on screen** | Investment | Target number, rival, timer, lives | PARTIAL |
| **Rule of three** | Rhythm | Three attempts, three shops, three rounds: escalate each | Planning rule |
| **Setup → payoff** | Satisfaction | Show the car/weapon/plan early and pay it off later (label it on first show) | Planning rule |
| **Turn / complication** | Mid-video hooks | Police arrive, ammo out, rival overtakes: chapter break *on* the turn | Planning rule |
| **Callback** | Comedy and cohesion | Repeat an early caption or SFX at the end ("Rental Lambo. Day 2.") | Planning rule |
| **Ticking clock** | Tension | Timer graphic from real HUD | NEW |
| **Recap (end)** | Satisfaction and session time | Stat card + 3-shot fast recap + next-episode tease | BUILT |
| **Cliffhanger** | Next-video click | End on an unresolved setup ("Next: the big score") | BUILT |

## I. Comedy editing toolkit (no-commentary friendly)

No voice means the *edit* is the comedian:
- **Deadpan caption.** Understatement after the disaster ("Parking: nailed it").
- **Freeze + record scratch.** Optionally add "You're probably wondering how I got here."
- **Ironic music swap.** Calm elevator or classical music under chaos. It must be CC0/licensed.
- **Slow zoom on the victim**, in silence.
- **Hard cut to the aftermath**, skipping the obvious failure.
- **Repeat** the fail three times from tighter crops.
- **Speed-up** of awkward struggling, 2-4×, with a light comedic track.
- **Fake documentary lower third** for an NPC ("Gary · Witnessed everything").

Budget: about 1 comedy device per 45-60 s in comedy-friendly genres (open-world, sandbox, party, physics).
Rarely in horror or tactical games, except as release after tension.

## J. Budgets per 5 minutes of long-form (starting values; calibrate with analytics)

| Element | Racing | Open-world / crime | Shooter (tactical/BR) | Horror | Sandbox / build | Story / cinematic | Sports | Fighting |
|---|---|---|---|---|---|---|---|---|
| Slow-mo ramps | 3-4 | 3-5 | 2-4 (clutches) | 1-2 | 1-2 | 1-2 | 3-4 (goals) | 2-3 (finishers) |
| Punch-ins | 6-10 | 8-12 | 8-14 | 4-6 | 4-8 | 2-4 | 6-10 | 8-12 |
| Effect transitions (whip/zoom) | 3-4 | 3-5 | 3-5 | 1-2 | 2-4 | 1-2 | 3-4 | 3-4 |
| Captions (comedy) | 1-2 | 4-6 | 2-3 | 0-1 | 4-6 | 0-1 | 1-2 | 1-2 |
| Music sections | 3-5 | 4-6 | 3-5 | 2-3 (sparse) | 3-4 | 2-4 | 3-5 | 3-4 |
| Flash frames | 2-3 | 2-4 | 3-5 | 0-2 (scares only) | 1-2 | 0-1 | 2-3 | 3-4 |

**Never in any genre:**
- graphic violence in the first 15 s or in the thumbnail (see `12_POLICY_AND_PLATFORM_2026.md`);
- strobing above 3 flashes per second;
- synthesized placeholder audio;
- effects on menus or loading screens;
- the same SFX twice in a row.

## Sources
- [OnsetEngine: anatomy of gaming montages (build-up, breakdown, drop) and audience expectations](https://onsetengine.pages.dev/guides/edit-gaming-esports-montages-fast)
- [DOR: montage workflow; dull clips can't be rescued by sync](https://clip.dor.gg/en/blog/how-to-make-gaming-montage)
- [Eklipse: music sync as the biggest montage lever; why montages fail](https://blog.eklipse.gg/beginner-guide-2/how-to-make-gaming-montage.html)
- [AIR Media-Tech: retention editing patterns past minute 8](https://air.io/en/youtube-hacks/advanced-retention-editing-cutting-patterns-that-keep-viewers-past-minute-8)
- [Depth Anything V2 licence (Small = Apache-2.0, others NC)](https://cdn.jsdelivr.net/gh/depthanything/depth-anything-v2@main/README.md)
- [Meta: SAM 2 (Apache-2.0, video segmentation and tracking)](https://ai.meta.com/blog/segment-anything-2/)
- Horror pacing and sound: [Pixflow horror sound design](https://pixflow.net/blog/horror-sound-design/), [Lightworks on jump scares](https://lwks.com/blog/why-most-filmmakers-fail-at-jump-scares-dont-fall-into-the-trap), [PC Gamer: developers on jump scares](https://pcgamer.com/what-horror-game-creators-think-about-jump-scares)
- Earlier research in `docs/premium/01_RESEARCH.md`, `07`, `08` (sources listed there)
