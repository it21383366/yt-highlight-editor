"""Cheap extra detectors (stage B): licensed-music likelihood and UI/menu screens.

music: beat strength = peak of the onset-envelope autocorrelation at 0.3-1.2 s lag, per 10 s window.
       Learned on GTA VI: radio music ~0.35-0.45, on-foot gameplay ~0.08-0.15.
ui:    per keyframe (320x180): sharpness (Laplacian variance), flat-area share, edge density.
       Weapon wheel / pause blur the whole frame -> sharpness collapses vs the local median.
       Map / phone / menu screens -> large flat colour areas + few natural edges.
"""
import re
import subprocess

import cv2
import numpy as np

M_SR, M_HOP, M_WIN = 8000, 400, 10.0
UW, UH = 320, 180


def music_chunk(src, t0, dur):
    r = subprocess.run(["ffmpeg", "-v", "error", "-ss", str(t0), "-t", str(dur), "-i", str(src), "-vn",
                        "-ac", "1", "-ar", str(M_SR), "-f", "s16le", "-"], capture_output=True)
    x = np.frombuffer(r.stdout, np.int16).astype(np.float32) / 32768
    per = int(M_WIN * M_SR)
    out_t, beat, rms = [], [], []
    win = np.hanning(M_HOP).astype(np.float32)
    lags = np.arange(int(M_WIN * M_SR / M_HOP)) * M_HOP / M_SR
    sel = (lags > 0.3) & (lags < 1.2)
    for i in range(0, max(0, len(x) - per // 2), per):
        seg = x[i:i + per]
        n = len(seg) // M_HOP
        if n < 40:
            break
        fr = seg[: n * M_HOP].reshape(n, M_HOP)
        m = np.abs(np.fft.rfft(fr * win, axis=1))
        on = np.maximum(np.diff(np.log1p(100 * m), axis=0), 0).sum(1)
        on -= on.mean()
        ac = np.correlate(on, on, "full")[len(on) - 1:]
        ac /= ac[0] + 1e-9
        s = sel[: len(ac)]
        beat.append(float(ac[s].max()) if s.any() else 0.0)
        rms.append(float(20 * np.log10(np.sqrt((seg ** 2).mean()) + 1e-9)))
        out_t.append(t0 + i / M_SR)
    return {"t": np.array(out_t), "beat": np.array(beat), "rms": np.array(rms)}


def ui_chunk(src, t0, dur, fps=2):
    """Decode at 2 fps (short menus/wheels last 1-5 s; keyframes every ~6 s miss them)."""
    r = subprocess.run(["ffmpeg", "-v", "error", "-ss", str(t0), "-t", str(dur), "-i", str(src), "-an",
                        "-vf", f"fps={fps},scale={UW}:{UH}", "-pix_fmt", "bgr24", "-f", "rawvideo", "-"],
                       capture_output=True)
    fs = UW * UH * 3
    n = len(r.stdout) // fs
    edges, water, sharp, bright = [], [], [], []
    for i in range(n):
        img = np.frombuffer(r.stdout[i * fs:(i + 1) * fs], np.uint8).reshape(UH, UW, 3)
        g = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
        core = g[18:-18, 18:-18]
        edges.append(float((cv2.Canny(core, 60, 160) > 0).mean()))
        sharp.append(float(cv2.Laplacian(core, cv2.CV_32F).var()))
        bright.append(float(core.mean()))
        hsv = cv2.cvtColor(img, cv2.COLOR_BGR2HSV)
        h, sat, v = hsv[..., 0], hsv[..., 1], hsv[..., 2]
        water.append(float(((h >= 85) & (h <= 100) & (sat > 60) & (v > 150)).mean()))
    return {"t": t0 + np.arange(n) / fps, "edges": np.array(edges), "water": np.array(water),
            "sharp": np.array(sharp), "bright": np.array(bright)}


def ui_flags(u, prof=None):
    """Boolean per sample. Calibrated on GTA VI (2026-12-16):
    pause map: map-water colour share 0.15-0.45 (gameplay ~0.00);
    weapon wheel / blur overlay: edge density 0.004-0.036 (gameplay 0.08-0.18)."""
    if len(u.get("t", [])) == 0:
        return np.zeros(0, bool)
    p = (prof or {}).get("ui", {})
    is_map = u["water"] > p.get("map_water", 0.10)
    is_blur = (u["edges"] < p.get("blur_edges", 0.04)) & (u["bright"] > p.get("min_bright", 35))
    return is_map | is_blur


def music_mask(m, grid_t, beat_thr=0.27, rms_thr=-27.5):
    """Per grid time: True where the 10 s window looks like licensed music (radio): a steady beat
    AND clearly louder than on-foot gameplay (GTA VI: radio -20..-25 dBFS, on foot -30..-33)."""
    if len(m.get("t", [])) == 0:
        return np.zeros(len(grid_t), bool)
    idx = np.clip(np.searchsorted(m["t"], grid_t, side="right") - 1, 0, len(m["t"]) - 1)
    return (m["beat"][idx] > beat_thr) & (m["rms"][idx] > rms_thr)
