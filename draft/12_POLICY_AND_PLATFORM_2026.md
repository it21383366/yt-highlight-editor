# 12: Policy and platform facts that shape the edit (checked 2026-12-17)

Status: DRAFT. The research found **two rule changes to propose** (marked ⚠).

## 1. Graphic gaming violence and ads (Sept 2026 update) ⚠
YouTube's September 2026 update sets ad eligibility by *when* graphic gaming violence first appears
([Outlook Respawn](https://respawn.outlookindia.com/gaming/gaming-news/youtube-updates-gaming-violence-ad-rules-ahead-of-gta-6),
[Express Tribune](https://tribune.com.pk/story/2627692/youtube-updates-gaming-violence-monetisation-rules-ahead-of-gta-6-launch)):

| When it first appears | Ads |
|---|---|
| 0-7 s | no ads |
| 8-15 s | limited ads |
| after 15 s | broader eligibility |

Other points from the same coverage:
- Thumbnails are judged separately.
- Videos built around NPC mass-killing compilations get no ads.
- Cutscenes count, including the *first unobscured graphic frame*.
- Blurred or concealed graphic scenes can qualify.
- "Graphic" means severe injury or killing focused on bodily fluids or body parts. Ordinary gameplay, mild blood
  and unrealistic violence face fewer restrictions.

**Proposed rule change (from "first 8 s" to "first 15 s"):** no *graphic* violence (blood, gore, close-up
killing) in the first 15 s, in any thumbnail, or in any Short. Ordinary gameplay combat is fine.
When a cutscene or finisher is graphic, cut away, blur, or move it later.

## 2. Age restriction for realistic violence (since 17 Nov 2025)
- **What triggers it:** video-game content with realistic human characters that focuses on torture or mass violence against non-combatants.
- **What reviewers weigh:**
  - how long the scene lasts;
  - how zoomed-in or prominent it is;
  - how human-like the characters look.
- **What YouTube said:** missions can sometimes be played in ways that avoid it ([PC Gamer](https://www.pcgamer.com/software/platforms/youtube-updates-its-policy-on-violent-videogame-clips-with-guidelines-that-seem-aimed-at-the-incoming-flood-of-gta-6-videos), [Gamereactor](https://www.gamereactor.eu/?p=115138)).
- **Why it matters:** age-restricted videos lose monetization and reach ([Outlook Respawn](https://respawn.outlookindia.com/amp/story/gaming/gaming-news/youtube-tightens-age-restrictions-on-violent-gaming-videos)).
- **Editing rule:** keep violent moments fleeting and part of the story. Never make violence the subject of a segment. Most relevant to GTA VI, RDR, The Last of Us and Mortal Kombat.

## 3. Inauthentic / reused content (monetization)
- **The rule:**
  - Mass-produced or templated content is not monetizable.
  - Compilations are fine *"where the editing tells a story"* ([vidIQ summary of YouTube policy](https://vidiq.com/blog/post/youtube-reused-content-policy-guide/)).
  - The policy applies to the whole channel ([YouTube Help](https://support.google.com/youtube/answer/1311392)).
- **July 2026 clarification:** three categories are spelled out, including "content that looks like it's made with a template". The rules themselves didn't change ([Tubefilter](https://www.tubefilter.com/2026/07/13/youtube-inauthentic-content-monetization-policy-update/amp/)).
- **Our defences:**
  - every episode has its own story, chapter names, captions and title;
  - per-game kits so videos don't look like one template;
  - rotate Short formats;
  - never reuse a caption or hook across videos (log them in `history/` and check before writing).

## 4. Shorts
- Shorts can be up to 3 minutes. Clips of *licensed* music are still capped at 60 s ([Toptal](https://www.toptal.com/creator/post/youtube-shorts-length)). Our 58 s cap stays (CLAUDE.md).
- Distribution starts with "viewed vs swiped away"; it is the first test every Short faces ([Metricool](https://metricool.com/youtube-shorts-algorithm), [vidIQ](https://vidiq.com/blog/post/get-more-views-youtube-shorts/)). → The first frame must already be the hook.
- 15-35 s tends to maximise completion; use longer only if the story needs it ([vidIQ](https://vidiq.com/blog/post/get-more-views-youtube-shorts/)).
- **Related Video link** is the one routing tool from a Short to a long video. Set it on every Short ([YouTube blog](https://blog.youtube/creator-and-artist-stories/youtube-related-videos-traffic-guide/), [AIR](https://air.io/en/audience-growth/how-to-grow-your-youtube-channel-in-2025)). The volume it sends is small, so also use Shorts as topic tests ([OutlierKit](https://outlierkit.com/resources/youtube-shorts-to-long-form/)).
- Test & Compare is **not** available for Shorts ([YouTube Help](https://support.google.com/youtube/answer/13861714)).

## 5. Packaging tests
- Test & Compare runs up to 3 titles, thumbnails or title+thumbnail combinations.
- The winner is chosen on **watch-time share**, not CTR ([YouTube Help](https://support.google.com/youtube/answer/16391400), [SEJ](https://www.searchenginejournal.com/youtube-title-a-b-testing-rolls-out-globally-to-creators/562571/)).
- **Rule:**
  - Every long video ships with 3 thumbnails and 3 titles, each a *different reason to click* ([Single Grain](https://www.singlegrain.com/video-marketing/youtube-thumbnail-testing-compare-reasons-to-click/)).
  - All three must match the cold open, because misleading packaging loses watch time and therefore loses the test.

## 6. Chapters
- First timestamp 00:00, at least 3 chapters, each at least 10 s ([YouTube Help](https://support.google.com/youtube/answer/9884579)).
- Chapters can show as key moments in Google Search ([Gyre](https://gyre.pro/blog/youtube-video-chapters-how-to-add-them-why-they-increase-views)).
- **Rule:** generate the chapter list from the episode script's chapter markers automatically, so the description always matches the cards.

## 7. Dubbing and languages ⚠
- **Auto-dubbing:**
  - YouTube's auto-dubbing works in 27 languages ([YouTube blog](https://blog.youtube/creator-and-artist-stories/youtube-auto-dubbing-explained/)).
  - For eligible channels it is on by default; creators can opt out or review dubs before they go live ([Android Central](https://www.androidcentral.com/apps-software/youtube/youtubes-new-trick-automatically-re-dubs-any-video-into-your-native-tongue)).
  - We have no commentary, so auto-dub would only translate *game character dialogue* with a synthetic voice. That would damage the game's own audio.
  - **Proposed rule:** turn off automatic dubbing in Studio upload defaults. Add translated **titles, descriptions and captions** instead. That brings language reach without touching the audio.
- **Multi-language audio tracks:** creators who uploaded their own tracks saw over 25% of watch time come from non-primary languages ([Android Authority](https://www.androidauthority.com/p-3596733)). That is commentary-driven, so it's not applicable to us.

## 8. Music and SFX licensing
- **Current standard:** CC0 tracks with a licence row (`docs/premium/08`).
- **Game audio:**
  - Licensed in-game music (GTA radio, Forza/GT7/EA FC soundtracks, boss themes) can be Content ID claimed.
  - Warn the owner as before.
  - Proposed: an optional stem-separation pass to remove music while keeping SFX and dialogue (plan §G).
- **Separation model licence check:** reports conflict on whether the HTDemucs weights are MIT or non-commercial ([Ghilda ONNX card says MIT](https://huggingface.co/Ghilda/htdemucs-onnx) vs [HRSadeghi says CC BY-NC for v3/v4 checkpoints](https://huggingface.co/HRSadeghi/demucs-onnx)). **Verify against the upstream repo before any use.** If it is unclear, find a clearly licensed alternative or skip the step.

## 9. Model licences for new tools (commercial channel = commercial use)
| Tool | Use | Licence | OK? |
|---|---|---|---|
| Depth Anything V2 **Small** | depth effects | Apache-2.0 ([source](https://cdn.jsdelivr.net/gh/depthanything/depth-anything-v2@main/README.md)) | ✅ Small only; Base/Large/Giant are CC-BY-NC ❌ |
| SAM 2 / 2.1 | segmentation, tracking, cut-outs | Apache-2.0 ([Meta](https://ai.meta.com/blog/segment-anything-2/)) | ✅ |
| Ultralytics YOLO | detection | AGPL-3.0 or paid ([Ultralytics](https://www.ultralytics.com/blog/is-yolo-free-for-commercial-use)) | ❌ avoid |
| RF-DETR / RT-DETR + ByteTrack | detection + tracking | Apache-2.0 / MIT ([Roboflow](https://roboflow.com/blog/best-commercially-usable-object-detection-models), [Lightly](https://www.lightly.ai/blog/best-ultralytics-alternatives-in-2026)) | ✅ |
| RIFE v4.26 | slow-mo | MIT | ✅ (in use) |
| Silero VAD | speech mask | MIT | ✅ (in use) |
| Whisper | game-dialogue captions | MIT (to verify for the chosen export) | ✅ likely |
| HTDemucs | music removal | **unclear** (see §8) | ⚠ verify |

## Proposed changes to CLAUDE.md (only after owner approval)
1. Replace the "first 8 s" rule with: "no graphic violence in the first 15 s, in thumbnails, or in Shorts".
2. Add: "Turn off auto-dubbing; ship translated titles and descriptions instead."
3. Add: "Every Short gets a Related Video link to its long video; every long video ships 3 thumbnails and 3 titles for Test & Compare."
