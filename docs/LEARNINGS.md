# Learnings log

Append a dated entry after every stream or tuning change. Newest at the bottom.
Format: date · stream/game · length · what worked · what was wrong · changes made (file + why).

---

### 2026-12-16 · project setup · synthetic test
- Built pipeline; tested on a 6-min generated video with planted loud bursts every 75 s.
  All 5 bursts detected at the exact second (score ~24 vs ~2-4 for background).
- Fix: "silence" first used a relative threshold and flagged steady ambience as dead time (78 %).
  Now absolute `silence_db` = -50 dBFS (profiles → default.dead).
- Fix: candidate floor raised to score ≥ 1.5 so noise isn't picked as highlights.
- Loudness: loudnorm linear pass landed at -15.6 LUFS on the very peaky test audio; acceptable.
  Watch real streams; if consistently < -16, consider dynamic mode for the long video.
- Speed in the VM (veryfast x264, synthetic content): ~3 min of 1080p30 rendered in ~35 s.
  Real gameplay will be slower; expect roughly 1-2× realtime for 1080p60.
- Not yet validated on a real stream. **First real stream: review every candidate carefully and
  record per-game false positives here.**
