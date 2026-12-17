"""Objective music measurements (no listening possible): used to rank licensed/CC0 tracks.

features(path) -> dict: dur, lufs, lra, rolloff95 (Hz), bass_ratio (20-150 Hz energy share),
air_ratio (8-16 kHz share), width (side/mid RMS), bpm, beat_clarity (0..1), sections (energy changes).
"""
import json, re, subprocess
import numpy as np

SR = 22050


def load(path, sr=SR, stereo=True):
    raw = subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-i", str(path), "-ac", "2", "-ar", str(sr), "-f", "f32le", "-"],
                         capture_output=True, check=True).stdout
    x = np.frombuffer(raw, np.float32).reshape(-1, 2)
    return x if stereo else x.mean(1)


def loudness(path):
    err = subprocess.run(["ffmpeg", "-nostdin", "-i", str(path), "-af", "ebur128", "-f", "null", "-"], capture_output=True, text=True).stderr
    I = re.findall(r"I:\s+(-?[\d.]+) LUFS", err); L = re.findall(r"LRA:\s+([\d.]+) LU", err)
    return (float(I[-1]) if I else None, float(L[-1]) if L else None)


def onset_env(mono, sr=SR, hop=512, n=2048):
    win = np.hanning(n).astype(np.float32)
    frames = np.lib.stride_tricks.sliding_window_view(mono, n)[::hop] * win
    S = np.abs(np.fft.rfft(frames, axis=1))
    S = np.log1p(10 * S)
    flux = np.maximum(0, np.diff(S, axis=0)).sum(1)
    flux -= np.convolve(flux, np.ones(16) / 16, mode="same")
    return np.maximum(flux, 0), S


def tempo(env, sr=SR, hop=512):
    env = env - env.mean()
    ac = np.correlate(env, env, mode="full")[len(env) - 1:]
    fps = sr / hop
    lo, hi = int(fps * 60 / 180), int(fps * 60 / 70)
    seg = ac[lo:hi]
    # weight toward 120 bpm (log-gaussian), like librosa's prior
    lags = np.arange(lo, hi)
    bpm = 60 * fps / lags
    w = np.exp(-0.5 * (np.log2(bpm / 120) / 0.9) ** 2)
    k = int(np.argmax(seg * w))
    clarity = float(seg[k] / (ac[0] + 1e-9))
    return float(bpm[k]), clarity


def beats(path_or_mono, bpm=None, sr=SR, hop=512):
    """Dynamic-programming beat tracker (Ellis 2007). Returns beat times (s)."""
    mono = load(path_or_mono, stereo=False) if isinstance(path_or_mono, str) else path_or_mono
    env, _ = onset_env(mono, sr, hop)
    if bpm is None:
        bpm, _ = tempo(env, sr, hop)
    fps = sr / hop
    period = 60 * fps / bpm
    env = env / (env.std() + 1e-9)
    N = len(env); score = env.copy(); back = np.full(N, -1)
    lo, hi = int(round(period / 2)), int(round(2 * period))
    for i in range(hi, N):
        prev = np.arange(i - hi, i - lo)
        pen = -100 * (np.log((i - prev) / period)) ** 2
        j = int(np.argmax(score[prev] + pen))
        score[i] = env[i] + score[prev][j] + pen[j]
        back[i] = prev[j]
    i = int(np.argmax(score[-int(period * 2):])) + N - int(period * 2)
    out = []
    while i >= 0:
        out.append(i); i = back[i]
    return np.array(out[::-1]) / fps, bpm


def features(path):
    x = load(path)
    mono = x.mean(1)
    dur = len(mono) / SR
    I, LRA = loudness(path)
    env, S = onset_env(mono[: SR * 120])
    bpm, clar = tempo(env)
    spec = (S ** 2).mean(0) if S.size else np.zeros(1025)
    f = np.fft.rfftfreq(2048, 1 / SR)
    seg = mono[: SR * 120]; seg = seg[: len(seg) // 2048 * 2048]
    P = np.abs(np.fft.rfft(seg.reshape(-1, 2048) * np.hanning(2048), axis=1)) ** 2 if len(seg) > SR * 3 else None
    p = P.mean(0) if P is not None else spec
    c = np.cumsum(p) / p.sum()
    roll = float(f[np.searchsorted(c, 0.95)])
    bass = float(p[(f > 20) & (f < 150)].sum() / p.sum())
    air = float(p[(f > 8000) & (f < 11000)].sum() / p.sum())
    mid, side = (x[:, 0] + x[:, 1]) / 2, (x[:, 0] - x[:, 1]) / 2
    width = float(np.sqrt((side ** 2).mean()) / (np.sqrt((mid ** 2).mean()) + 1e-9))
    # energy curve in 4 s windows → number of section changes
    w = SR * 4; e = np.array([np.sqrt((mono[i:i + w] ** 2).mean()) for i in range(0, len(mono) - w, w)])
    ed = 20 * np.log10(e + 1e-6)
    sections = int((np.abs(np.diff(ed)) > 4).sum())
    return dict(dur=round(dur, 1), lufs=I, lra=LRA, rolloff95=round(roll), bass=round(bass, 3), air=round(air, 4),
                width=round(width, 2), bpm=round(bpm, 1), beat_clarity=round(clar, 3), sections=sections)


if __name__ == "__main__":
    import sys, glob, os
    res = {}
    for p in sorted(glob.glob(sys.argv[1] + "/*")):
        try:
            res[os.path.basename(p)] = features(p)
        except Exception as e:
            res[os.path.basename(p)] = {"error": str(e)[:80]}
        print(os.path.basename(p)[:60], res[os.path.basename(p)], flush=True)
    json.dump(res, open(sys.argv[2], "w"), indent=1)
