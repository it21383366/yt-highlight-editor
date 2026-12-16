"""Stage A material for the editorial review (Claude looks at these images).

storyboard(): the WHOLE stream as timestamped thumbnails (1 per `every` s, 6x6 per page) so the
reviewer understands the session's story: missions, activities, travel, menus.
strips(): dense 1 fps strips around each detector candidate (setup -> payoff -> aftermath).
Both are cheap (decode at low resolution) and resumable.
"""
import subprocess
from pathlib import Path

import cv2
import numpy as np

TW, TH = 256, 144


def _grab(src, t0, dur, fps):
    r = subprocess.run(["ffmpeg", "-v", "error", "-ss", f"{t0:.2f}", "-t", f"{dur:.2f}", "-i", str(src), "-an",
                        "-vf", f"fps={fps},scale={TW}:{TH}", "-pix_fmt", "bgr24", "-f", "rawvideo", "-"],
                       capture_output=True)
    fs = TW * TH * 3
    return [np.frombuffer(r.stdout[i * fs:(i + 1) * fs], np.uint8).reshape(TH, TW, 3)
            for i in range(len(r.stdout) // fs)]


def _ts(t):
    t = int(t)
    return f"{t // 3600}:{t % 3600 // 60:02d}:{t % 60:02d}"


def _label(img, text, color=(255, 255, 255)):
    img = img.copy()
    cv2.rectangle(img, (0, 0), (len(text) * 9 + 6, 18), (0, 0, 0), -1)
    cv2.putText(img, text, (3, 13), cv2.FONT_HERSHEY_SIMPLEX, 0.42, color, 1, cv2.LINE_AA)
    return img


def _grid(tiles, cols, header=None):
    rows = (len(tiles) + cols - 1) // cols
    blank = np.zeros((TH, TW, 3), np.uint8)
    tiles = tiles + [blank] * (rows * cols - len(tiles))
    img = np.vstack([np.hstack(tiles[r * cols:(r + 1) * cols]) for r in range(rows)])
    if header:
        bar = np.zeros((26, img.shape[1], 3), np.uint8)
        cv2.putText(bar, header, (6, 18), cv2.FONT_HERSHEY_SIMPLEX, 0.55, (255, 255, 255), 1, cv2.LINE_AA)
        img = np.vstack([bar, img])
    return img


def storyboard(src, duration, out_dir, every=10, cols=6, rows=6, budget=None, flags=None):
    """flags(t) -> optional short marker text, e.g. 'UI' / 'MUSIC', drawn in yellow."""
    import time
    t_start = time.time()
    out_dir = Path(out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    per = cols * rows * every
    pages = []
    for p, a in enumerate(np.arange(0, duration, per)):
        out = out_dir / f"story_{p:03d}.jpg"
        pages.append(out)
        if out.exists():
            continue
        if budget and time.time() - t_start > budget:
            return pages, False
        frames = _grab(src, a, min(per, duration - a), 1 / every)
        tiles = []
        for i, f in enumerate(frames):
            t = a + i * every
            mark = flags(t) if flags else ""
            tiles.append(_label(f, _ts(t) + (" " + mark if mark else ""), (0, 255, 255) if mark else (255, 255, 255)))
        cv2.imwrite(str(out), _grid(tiles, cols, f"storyboard {_ts(a)} - {_ts(min(duration, a + per))}"),
                    [cv2.IMWRITE_JPEG_QUALITY, 80])
    return pages, True


def strip(src, cand, out, pre=6, post=3, max_frames=40, cols=8, note=""):
    a = max(0, cand["start"] - pre)
    b = cand["end"] + post
    fps = 1.0 if (b - a) <= max_frames else max_frames / (b - a)
    frames = _grab(src, a, b - a, fps)
    tiles = [_label(f, _ts(a + i / fps)) for i, f in enumerate(frames)]
    head = f"{cand['id']}  detector rank {cand['rank']}  {_ts(cand['start'])}-{_ts(cand['end'])}  peak {_ts(cand['peak'])}  {note}"
    cv2.imwrite(str(out), _grid(tiles, cols, head), [cv2.IMWRITE_JPEG_QUALITY, 80])
