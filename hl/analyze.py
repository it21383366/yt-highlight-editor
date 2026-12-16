"""Feature extraction in resumable chunks.

Audio (0.1 s hop): loudness, spectral flux (transients), high/low band energy.
Video (keyframes only, fast): brightness, contrast, change between keyframes.
"""
import re
import subprocess

import numpy as np

SR = 16000
HOP = 1600          # 0.1 s
AUDIO_CHUNK = 900   # seconds per unit
VIDEO_CHUNK = 1200
VW, VH = 64, 36


def audio_chunk(src, t0, dur):
    r = subprocess.run(["ffmpeg", "-v", "error", "-ss", str(t0), "-t", str(dur), "-i", str(src),
                        "-vn", "-ac", "1", "-ar", str(SR), "-f", "s16le", "-"], capture_output=True)
    x = np.frombuffer(r.stdout, np.int16).astype(np.float32) / 32768.0
    n = len(x) // HOP
    out = {k: np.zeros(0, np.float32) for k in ("rms_db", "flux", "hf", "lf_db")}
    if n == 0:
        return out
    fr = x[: n * HOP].reshape(n, HOP)
    win = np.hanning(HOP).astype(np.float32)
    freqs = np.fft.rfftfreq(2048, 1 / SR)
    hi, lo = freqs > 3000, freqs < 150
    rms = np.sqrt((fr ** 2).mean(1))
    flux, hf, lf = [], [], []
    prev = None
    for i in range(0, n, 2000):
        mag = np.abs(np.fft.rfft(fr[i:i + 2000] * win, n=2048, axis=1)).astype(np.float32)
        lm = np.log1p(mag * 10)
        first = lm[:1] if prev is None else prev
        d = np.diff(np.vstack([first, lm]), axis=0)
        flux.append(np.maximum(d, 0).sum(1))
        prev = lm[-1:]
        e = mag ** 2
        tot = e.sum(1) + 1e-12
        hf.append(e[:, hi].sum(1) / tot)
        lf.append(e[:, lo].sum(1))
    out["rms_db"] = (20 * np.log10(rms + 1e-6)).astype(np.float32)
    out["flux"] = np.concatenate(flux).astype(np.float32)
    out["hf"] = np.concatenate(hf).astype(np.float32)
    out["lf_db"] = (10 * np.log10(np.concatenate(lf) + 1e-12)).astype(np.float32)
    return out


_PTS = re.compile(r"pts_time:\s*([0-9.]+)")


def video_chunk(src, t0, dur):
    cmd = ["ffmpeg", "-hide_banner", "-skip_frame", "nokey", "-ss", str(t0), "-t", str(dur), "-i", str(src),
           "-an", "-vf", f"scale={VW}:{VH},format=gray,showinfo", "-vsync", "vfr", "-f", "rawvideo", "-"]
    r = subprocess.run(cmd, capture_output=True)
    times = [float(m.group(1)) for m in _PTS.finditer(r.stderr.decode("utf-8", "replace"))]
    frames = np.frombuffer(r.stdout, np.uint8)
    nf = min(len(frames) // (VW * VH), len(times))
    if nf == 0:
        return {"t": np.zeros(0), "mean": np.zeros(0), "std": np.zeros(0), "diff": np.zeros(0)}
    fr = frames[: nf * VW * VH].reshape(nf, VH, VW).astype(np.float32)
    diff = np.r_[np.nan, np.abs(np.diff(fr, axis=0)).mean((1, 2))]
    return {"t": np.array(times[:nf]) + t0, "mean": fr.mean((1, 2)), "std": fr.std((1, 2)), "diff": diff}
