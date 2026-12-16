"""Synthesised sound effects (no copyrighted samples). All return float32 stereo arrays at 48 kHz.

Every call takes a seed so sounds vary slightly each time (avoids an identical, templated feel).
"""
import numpy as np

SR = 48000


def _noise(n, rng):
    return rng.standard_normal(n).astype(np.float32)


def _band_sweep(x, f0, f1, width, curve="up"):
    """Time-varying band-pass by STFT: centre frequency moves f0 -> f1 (log)."""
    hop, win = 256, 1024
    w = np.hanning(win).astype(np.float32)
    n = len(x)
    out = np.zeros(n + win, np.float32)
    norm = np.zeros(n + win, np.float32)
    freqs = np.fft.rfftfreq(win, 1 / SR)
    frames = max(1, (n - win) // hop + 1)
    for i in range(frames):
        a = i * hop
        seg = x[a:a + win]
        if len(seg) < win:
            seg = np.pad(seg, (0, win - len(seg)))
        p = i / max(1, frames - 1)
        if curve == "updown":
            p = 1 - abs(2 * p - 1)
        fc = f0 * (f1 / f0) ** p
        g = np.exp(-0.5 * (np.log(freqs + 1) - np.log(fc)) ** 2 / width ** 2)
        y = np.fft.irfft(np.fft.rfft(seg * w) * g, win).astype(np.float32)
        out[a:a + win] += y * w
        norm[a:a + win] += w ** 2
    out = out[:n] / np.maximum(norm[:n], 1e-3)
    return out


def _env(n, attack, release_shape=2.0, peak=0.5):
    t = np.linspace(0, 1, n, dtype=np.float32)
    up = np.clip(t / max(peak, 1e-3), 0, 1) ** attack
    down = np.clip((1 - t) / max(1 - peak, 1e-3), 0, 1) ** release_shape
    return np.minimum(up, down)


def _stereo(m, pan_from=0.0, pan_to=0.0):
    n = len(m)
    p = np.linspace(pan_from, pan_to, n, dtype=np.float32)
    left = m * np.sqrt((1 - p) / 2)
    right = m * np.sqrt((1 + p) / 2)
    st = np.stack([left, right], 1)
    return st / (np.abs(st).max() + 1e-9)


def whoosh(dur=0.5, seed=0, direction=1, bright=1.0):
    rng = np.random.default_rng(seed)
    n = int(dur * SR)
    x = _band_sweep(_noise(n, rng), 250 * bright, 3500 * bright, 0.55, "updown")
    x *= _env(n, 2.2, 2.6, 0.55)
    return _stereo(x, -0.6 * direction, 0.6 * direction)


def impact(dur=1.2, seed=0, weight=1.0):
    """Cinematic hit: pitched-down sine boom + short noise transient."""
    rng = np.random.default_rng(seed)
    n = int(dur * SR)
    t = np.arange(n, dtype=np.float32) / SR
    f = 32 + 55 * np.exp(-t * 9)
    boom = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * (3.2 / weight))
    click_n = int(0.06 * SR)
    click = _band_sweep(_noise(click_n, rng), 2500, 600, 0.8) * np.exp(-np.linspace(0, 6, click_n))
    x = boom.astype(np.float32)
    x[:click_n] += 0.6 * click / (np.abs(click).max() + 1e-9)
    return _stereo(np.tanh(1.6 * x).astype(np.float32))


def riser(dur=1.0, seed=0):
    rng = np.random.default_rng(seed)
    n = int(dur * SR)
    x = _band_sweep(_noise(n, rng), 300, 6000, 0.45, "up")
    t = np.linspace(0, 1, n, dtype=np.float32)
    tone = np.sin(2 * np.pi * np.cumsum(180 + 700 * t ** 2) / SR).astype(np.float32) * 0.25
    x = (x / (np.abs(x).max() + 1e-9) + tone) * (t ** 2.2)
    x[-int(0.02 * SR):] *= np.linspace(1, 0, int(0.02 * SR))
    return _stereo(x.astype(np.float32))


def slowdown(dur=0.7, seed=0):
    """Tape-stop style descending sweep for entering slow motion."""
    rng = np.random.default_rng(seed)
    n = int(dur * SR)
    x = _band_sweep(_noise(n, rng), 4000, 200, 0.5, "up") * _env(n, 1.5, 1.8, 0.25)
    t = np.arange(n, dtype=np.float32) / SR
    tone = np.sin(2 * np.pi * np.cumsum(220 * np.exp(-t * 3)) / SR) * np.exp(-t * 2.5) * 0.5
    return _stereo((x / (np.abs(x).max() + 1e-9) + tone).astype(np.float32))


def pop(seed=0, pitch=900):
    n = int(0.12 * SR)
    t = np.arange(n, dtype=np.float32) / SR
    x = np.sin(2 * np.pi * (pitch + 500 * np.exp(-t * 40)) * t) * np.exp(-t * 38)
    return _stereo(x.astype(np.float32))


def shutter(seed=0):
    rng = np.random.default_rng(seed)
    n = int(0.18 * SR)
    x = np.zeros(n, np.float32)
    for off, g in ((0, 1.0), (int(0.07 * SR), 0.7)):
        m = int(0.025 * SR)
        x[off:off + m] += g * _band_sweep(_noise(m, rng), 3000, 1500, 0.7) * np.exp(-np.linspace(0, 5, m))
    return _stereo(x)


def glitch(dur=0.25, seed=0):
    rng = np.random.default_rng(seed)
    n = int(dur * SR)
    t = np.arange(n) / SR
    sq = np.sign(np.sin(2 * np.pi * rng.uniform(80, 160) * t)).astype(np.float32)
    gate = (rng.random(max(1, n // 400)) > 0.35).repeat(400)[:n]
    if len(gate) < n:
        gate = np.pad(gate, (0, n - len(gate)))
    x = (0.5 * sq + 0.5 * _noise(n, rng)) * gate * _env(n, 0.5, 1.2, 0.1)
    return _stereo(x.astype(np.float32))


BANK = {"whoosh": whoosh, "impact": impact, "riser": riser, "slowdown": slowdown, "pop": pop,
        "shutter": shutter, "glitch": glitch}
