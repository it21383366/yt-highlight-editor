# 01: Research: what "premium" means for a gaming YouTube edit (Dec 2026)

Findings are paraphrased. Sources are numbered at the bottom. Earlier research in
`docs/EDITING_RESEARCH.md` still holds; this file adds what it missed.
Where a source is a vendor blog or a forum, it is marked **[weak]**: use it as a direction, not as fact.

---

## 1. Retention: the measurable definition of "premium"
- YouTube Studio's **Intro** metric is the share of viewers still watching after 30 seconds [1].
  - A high value means the opening matched what the title and thumbnail promised [1].
  - YouTube itself suggests experimenting with different styles in the first 30 s [2].
- Benchmarks from vidIQ's own channel analytics [4]:
  - A good long-form video keeps about **60% of viewers at 30 s**.
  - It reaches about **30% average percentage viewed**.
  - Their own videos ranged from about 68% down to under 40% at the 30 s mark, purely from the opening.
- **Hook-deliver cycle** [3]: one hook at the start is not enough. Strong videos keep doing
  hook → payoff → new hook → payoff. They open on action or a result, never on "hey guys".
- Retention graph reading [5, weak]: losing more than 40% in the first 30 s means the intro needs work.
  The final 20% of the video also matters as a satisfaction signal.
- **Packaging test:** YouTube's A/B tool compares up to **3 titles and/or thumbnails** and picks
  the winner by **watch-time share**, not click-through rate [6][7].
  - So the thumbnail must promise what the video actually delivers. A clickbait winner loses on watch time.

**Implication:** premium = the first 30 s *and* every 30-60 s after it give the viewer a reason
to stay. Effects only help when they serve that.

## 2. Monetization risk: why editorial value must be visible
- **Inauthentic content.** YouTube renamed "repetitious content" to "inauthentic content" on
  15 July 2025 [8].
  - It covers mass-produced or repetitive videos, including ones that **look made from a template
    with little variation between videos** [8].
  - It is judged **across the whole channel** [8].
  - In July 2026 YouTube clarified three categories [9][10]:
    1. generic, repetitive or template-based content;
    2. unsatisfying or off-putting content;
    3. AI personas on sensitive topics.
- **Reused content.** A GTA 6 compilation guide summarizes the reused-content page as follows
  [11, weak but quotes YouTube]:
  - Game clips "stitched together … with little or no commentary" are a risk.
  - Adding a narrative is allowed.
  - Music-only compilations sit close to the line, and animated titles and transitions do **not**
    count as commentary.
  - Graphic violence in the first ~7 s doesn't monetize. Shock compilations (killing NPCs back to
    back) can be demonetized.
- **Implication for a no-commentary channel.** Our value must come from *story and selection*:
  - a clear episode premise with stakes;
  - a visible structure (chapters, progress, numbers from the game);
  - deliberate pacing.
  
  Effects alone won't carry it. Our reusable templates (same title card, same captions every
  video) must vary per game and per episode.

## 3. Story: what separates a premium edit from a highlight reel
- **Cinematic** means *direction*: choosing where the viewer looks, when things move, how the
  sound changes, and what final image rewards their attention [12].
  - A raw recording shows what happened; an edit chooses what matters [12].
- **GTA cinematics** follow the story, not the player. They build to a payoff, use slow motion
  only on the impact, and run at normal speed either side of it [13].
- **Escalation** [14]: order clips so each tops the last, and save the biggest moment for the end,
  not for chronological order.
- **Compilations** [11, weak]:
  - 5-8 moments of 10-20 s each, trimmed to the key moment;
  - the strongest moment opens the video;
  - each moment is numbered and named;
  - one repeated transition style instead of a mix.
- **Multiple narrative layers** [15, weak]: a gaming episode carries several stories at once.
  - Channel: what this channel is.
  - Game: the overarching plot.
  - Episode: today's goal.
  - Moment: this chase.
  
  Premium edits make the *episode* narrative explicit.
- **Pacing** [16, weak]: highlight reels cut dead space before it becomes visible. Editors cite
  a jump cut roughly every 5-10 s for momentum.

## 4. Picture quality
- **YouTube's codec choice** [17][18][19, forum evidence, not official]:
  - Uploads at **1440p or higher** reliably get the higher-quality VP9 encode.
  - 1080p uploads from small channels often get the weaker AVC encode.
  - Pro tests found a 4K upload produced a visibly better VP9 stream [20].
  - So **export long videos at 1440p**, even when the master is 1080p.
- **AI upscaling and interpolation now run locally on Apple Silicon:**
  - Real-ESRGAN (super-resolution) has a native macOS build [21].
  - RIFE (AI frame interpolation for smooth slow motion and 30 → 60 fps) has a native macOS build [22][23].
  - `venhance` wraps both with Metal/MPS and VideoToolbox on Apple Silicon [22].
  - RIFE was built for real-time, high-quality interpolation [23]. Optical-flow slow motion
    beats frame duplication, but can produce artifacts on messy footage [24].
- Our ffmpeg `minterpolate` is a much older, weaker method. This is a big visible gap in our slow motion.

## 5. Motion graphics and text
- Pro gaming editors typically provide [25][26, weak, freelancer listings, but consistent]:
  - custom motion graphics and kinetic text;
  - tracked text that follows the subject;
  - dynamic punch-ins timed to comedy or impact;
  - colour grading;
  - layered sound design.
- **Tracked captions:** the SMii7Y-style breakdown builds outlined, drop-shadowed pop captions
  as reusable Text+ templates, then motion-tracks them to the subject [27]. DaVinci Resolve's
  **free** version includes the tracker [27].
- **Kinetic typography** is about hierarchy and timing, not decoration [28, weak].
  Text must guide attention without overloading it.
- **Code-driven motion graphics:** Remotion renders React/HTML/CSS/SVG/WebGL compositions to real
  MP4, with spring physics and an easing library [29][30][31].
  - It is free for individuals and small teams [32].
  - Graphics can be rendered with transparency and composited over gameplay.
  - This is the realistic way for an automated editor to reach After-Effects-like titles, maps and counters.
- **Resolve scripting:**
  - Resolve has a Python/Lua scripting API for projects, timelines, markers and renders [33].
  - **Since Free 21.1, Python and external scripting require Resolve Studio** (paid) [33].
  - Community CLIs such as `dvr` wrap that API for agents [34].

## 6. Sound: the biggest perceived-quality lever
- Viewers forgive average visuals faster than bad or distracting audio [35, weak][36, weak].
- **Layering** [37, weak][38, weak]:
  - A "hero" impact is several layers: low thump + whoosh for movement + small foley detail.
  - A whoosh just **before** an impact adds motion [39].
  - Reversed impacts make risers [40].
- **J-cuts and L-cuts** [41][42]:
  - J-cut: the next scene's audio starts before the picture cut, pulling the viewer forward.
  - L-cut: the previous scene's sound carries over the cut, so it feels continuous.
- **Silence:**
  - Dropping music and ambience for a beat emphasizes a key moment [38].
  - Duck music with automation, not one fixed level [43].
- **Restraint:** if you can't say what a sound is doing, remove it [43].

## 7. Music licensing (real music, not synthesized)
- YouTube states that only **YouTube Audio Library** music and SFX are known copyright-safe;
  those tracks won't be claimed by Content ID [44][45].
  - Even so, a few Audio Library tracks can carry third-party claims. Check Studio [46].
- **Epidemic Sound:**
  - Safelists the connected channel with Content ID before any scan runs [47].
  - One channel per subscription [48].
  - Reported Creator pricing around $10/month billed yearly (2025) [49] to ~$15/month [48]. Check before buying.
- **Uppbeat:**
  - Has a free tier of 10 downloads/month [50].
  - Safelisting clears Content ID automatically [51].
- **NoCopyrightSounds (NCS):** free EDM catalogue widely used in gaming montages [52].
- **Implication:** with real, mood-matched music we can **cut to the beat**. Montage editors trim
  car shots to 1-3 s and let the music carry the edit [14]. Our procedural music can't support that.

## 8. Shorts
- Shorts can be up to 3 minutes [53][54], but most high-retention Shorts land around **15-45 s** [54, weak].
- **Full-screen 9:16 is mandatory** [55][56, weak]:
  - no black bars or tiny subjects;
  - re-frame for the vertical story, not a blind centre crop [57, weak];
  - tracking reframing keeps the important element centred [58, weak].
- **Loop design** [55]: endings that flow back into the start get rewatched.
- **Payoff in the first seconds** [14]. Captions must survive the crop, because the game HUD becomes unreadable [59].
- **Swipe-away:** above ~70% in 0-2 s kills a Short; loops above 1.0× are a strong signal [60, weak].

## 9. What top no-commentary GTA videos actually do (from our 2026-12-16 browser study)
See `docs/EDITING_RESEARCH.md` → reference table. Key points:
- The biggest no-commentary hits (5-14M views) are **one activity per video, long takes, almost no effects**.
- Escalation compilations use **one small graphic system** (a LEVEL counter) and chapters.

**Premium ≠ more effects.** It means:
- polished, deliberate pictures and sound;
- a clear promise;
- one consistent graphic system;
- effects only at payoffs.

---

## Sources
1. YouTube Help: Measure key moments for audience retention (Intro metric). https://support.google.com/youtube/answer/9314415
2. YouTube Help (same article, regional): experiment with the first 30 s. https://support.google.com/youtube/answer/9314415?hl=en-11&
3. vidIQ: 3 Secrets to Improve Audience Retention (hook-deliver cycle). https://vidiq.com/es/blog/post/audience-retention-secrets-youtube/
4. vidIQ: What's a good retention rate. https://vidiq.com/es/blog/post/increase-audience-retention-youtube/
5. OpusClip: Retention graphs explained [weak]. https://www.opus.pro/blog/youtube-retention-graphs-explained
6. YouTube Help: A/B test titles & thumbnails. https://support.google.com/youtube/answer/16391400
7. Search Engine Journal: title A/B testing rollout. https://www.searchenginejournal.com/youtube-title-a-b-testing-rolls-out-globally-to-creators
8. YouTube Help: YPP monetization policies (inauthentic content). https://support.google.com/youtube/answer/1311392
9. Tubefilter, 2026-07-13: inauthentic content categories. https://www.tubefilter.com/2026/07/13/youtube-inauthentic-content-monetization-policy-update/
10. TechCrunch, 2026-07-20. https://techcrunch.com/2026/07/20/youtube-clarifies-policies-around-ai-slop-and-upsetting-videos/
11. cut.pro: GTA 6 compilation guide (quotes YouTube's reused-content page) [weak]. https://cut.pro/en/blog/gta-6-highlights-compilation-2026
12. Jack Righteous: GTA 6 cinematic gameplay no-commentary guide [weak]. https://jackrighteous.com/blogs/ai-art-visuals-creatives/gta-6-cinematic-gameplay-no-commentary-video-guide
13. Eklipse: GTA cinematic videos [weak]. https://blog.eklipse.gg/streaming-tips-2/gta-cinematic-videos.html
14. Eklipse: GTA edits and montages [weak]. https://blog.eklipse.gg/streaming-tips-2/gta-edits-montages.html
15. Gist: How to edit gameplay footage (narrative layers) [weak]. https://gist.github.com/waylonflinn/42e10340d1a0438bf0cc374ed7b9b1d9
16. Veo3AI: gaming video edit (cites Amplify My Ads) [weak]. https://www.veo3ai.io/blog/gaming-video-edit
17. OBS forum: YouTube encoders, 1440p → VP9. https://obsproject.com/forum/threads/youtube-choosing-its-own-encoders-how-to-get-the-best-quality-1080p.154105/
18. OBS forum: upscaling lifehack. https://obsproject.com/forum/threads/lifehack-how-to-improve-image-quality-of-livestreams-uploads-to-youtube-by-upscaling.140425/
19. Shotcut forum: max quality on YouTube. https://forum.shotcut.org/t/advises-on-how-to-get-maximum-quality-from-youtube/31004
20. ProVideo Coalition: is 4K upload worth it. https://www.provideocoalition.com/uploading-to-youtube-is-4k-worth-it/amp/
21. Real-ESRGAN ncnn executables (macOS build). https://mintlify.com/xinntao/Real-ESRGAN/guides/ncnn-executable
22. venhance (RIFE + Real-ESRGAN on Apple Silicon). https://libraries.io/npm/venhance
23. RIFE paper (ECCV 2022). https://arxiv.org/pdf/2011.06294
24. Envato Tuts+: slow motion and frame interpolation in Resolve. https://photography.tutsplus.com/tutorials/how-to-do-slow-motion-speed-ramping-frame-interpolation-in-davinci-resolve--cms-107659
25. Fiverr gaming editor listing (motion graphics, sound design) [weak]. https://www.fiverr.com/s/VYlr9w5
26. Fiverr gaming editor listing (zooms, grading, mastering) [weak]. https://fiverr.com/deepanshu_6/edit-high-energy-gaming-video-editing-for-youtube
27. SMii7Y style breakdown (Resolve Text+ captions, tracker). https://stealcreatorsedit-newsletter.beehiiv.com/p/smii7y-style-breakdown-episode-5
28. Fueler: motion graphics skills [weak]. https://www.fueler.io/blog/motion-graphics-skills-every-video-editor-should-know
29. Remotion. https://remotion.dev/
30. LogRocket: Remotion (canvas/CSS/SVG/WebGL, spring). https://blog.logrocket.com/remotion-a-framework-for-making-videos-in-react/
31. Remotion CLI docs. https://remotion.dev/docs/cli/
32. Remotion licence summary. https://publish.obsidian.md/petermilovcik/1+Notes/Remotion
33. DaVinci Resolve Club: scripting API and Free 21.1 limits (2026-11). https://davinciresolveclub.com/davinci-resolve-scripting-api.md
34. dvr: CLI/Python library for Resolve. https://github.com/mhadifilms/dvr
35. JoinBrands masterclass: audio vs visuals [weak]. https://joinbrands.com/blog/joinbrands-creator-masterclass-live-4-editing-for-virality/
36. CapCut: gaming creators and AI tools [weak]. https://www.capcut.com/create/ai-video-editing-tools-for-gaming-creators
37. Pixflow: SFX layering [weak]. https://pixflow.net/blog/?p=92769
38. SFX Engine: sound design tips (layering, silence) [weak]. https://sfxengine.com/blog/sound-design-tips-for-video-editors
39. Sound On Sound: sound design for visual media. https://www.soundonsound.com/techniques/sound-design-visual-media-radio
40. Artlist: sound design tips. https://new-blog.artlist.io/blog/?p=626
41. Adorama: J-cut / L-cut. https://www.adorama.com/alc/?p=116585
42. Hollyland: transition audio. https://store.hollyland.com/blogs/creator-hub/make-perfect-transition-audio
43. Overseer OS: YouTube sound design [weak]. https://www.overseeros.com/blog/youtube-sound-design
44. Hackceleration: royalty-free music for YouTube 2026. https://hackceleration.com/labs/use-case/royalty-free-music-for-youtube
45. Photutorial: YouTube music without claims. https://photutorial.com/youtube-music-without-copyright-claims/
46. LicenseOrg: Audio Library vs Epidemic. https://licenseorg.com/compare/youtube-audio-library-vs-epidemic-sound
47. Cultural Daily: keeping videos monetized 2026. https://www.culturaldaily.com/how-creators-can-keep-videos-monetized-in-2026/
48. Fluxnote: Epidemic Sound vs Artlist 2026. https://fluxnote.io/guides/epidemic-sound-vs-artlist-2026
49. Paste Magazine: royalty-free music guide (2025 pricing). https://www.pastemagazine.com/article/royalty-free-music-for-creators
50. vidIQ: Audio Library and free music 2026. https://vidiq.com/ru/blog/post/how-to-best-free-music-youtube-royalty-free
51. Uppbeat vs Epidemic Sound. https://uppbeat.io/blog/royalty-free-and-copyright-free-music/uppbeat-vs-epidemic-sound-how-do-they-compare
52. vidIQ: free music sources (NCS). https://vidiq.com/pt/blog/post/how-to-best-free-music-youtube-royalty-free
53. Hootsuite: YouTube Shorts specs. https://blog.hootsuite.com/youtube-shorts/
54. Kompozy: Shorts workflow tips [weak]. https://kompozy.io/how-to/youtube-shorts-workflow-tips
55. OpusClip: ideal Shorts length & format [weak]. https://www.opus.pro/blog/ideal-youtube-shorts-length-format-retention
56. ShortGenius: Shorts best practices 2026 [weak]. https://shortgenius.com/blog/youtube-shorts-best-practices
57. unil.ink: Shorts guide 2026 [weak]. https://unil.ink/blog/youtube-shorts-guide-2026
58. OpusClip: YouTube Gaming and AI clipping [weak]. https://www.opus.pro/blog/youtube-gaming-8-8b-hours-ai-clipping-helps-creators-win
59. Eklipse: vertical video mistakes [weak]. https://blog.eklipse.gg/basic-knowledge/common-vertical-video-mistakes-streamers-fix.html
60. unil.ink (swipe-away, loop ratio) [weak]. https://unil.ink/blog/youtube-shorts-guide-2026
