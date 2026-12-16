"""Original music generator: the channel owns every track (no samples, no Content ID risk).

Moods: drive (synthwave), action (dark trap), tension, playful, triumph, chill (lo-fi).
Each track has sections (intro / main / break / main2 / outro) so the editor can cut on phrases.
Writes 48 kHz stereo WAV + JSON metadata (bpm, key, section times, licence).
"""
import json
import wave
from pathlib import Path

import numpy as np

SR = 48000
NOTE = {n: i for i, n in enumerate(["C", "C#", "D", "D#", "E", "F", "F#", "G", "G#", "A", "A#", "B"])}


def hz(name, octave):
    return 440.0 * 2 ** ((NOTE[name] + 12 * (octave + 1) - 69) / 12)


def chord_notes(root, quality, octave=3):
    steps = {"m": [0, 3, 7], "M": [0, 4, 7], "m7": [0, 3, 7, 10], "M7": [0, 4, 7, 11], "7": [0, 4, 7, 10],
             "sus": [0, 5, 7]}[quality]
    base = NOTE[root] + 12 * (octave + 1)
    return [440.0 * 2 ** ((base + s - 69) / 12) for s in steps]


# ---------------------------------------------------------------- DSP helpers

def lowpass(x, fc, q=0.7):
    n = len(x)
    if n < 8:
        return x
    X = np.fft.rfft(x)
    f = np.fft.rfftfreq(n, 1 / SR)
    X *= 1 / np.sqrt(1 + (f / max(fc, 20)) ** (4 * q + 2))
    return np.fft.irfft(X, n).astype(np.float32)


def highpass(x, fc):
    n = len(x)
    X = np.fft.rfft(x)
    f = np.fft.rfftfreq(n, 1 / SR)
    X *= 1 - 1 / np.sqrt(1 + (f / fc) ** 4)
    return np.fft.irfft(X, n).astype(np.float32)


def adsr(n, a=0.005, d=0.1, s=0.6, r=0.1):
    t = np.arange(n) / SR
    dur = n / SR
    env = np.where(t < a, t / max(a, 1e-4), np.where(t < a + d, 1 - (1 - s) * (t - a) / max(d, 1e-4), s))
    rel_start = max(dur - r, 0)
    env = np.where(t > rel_start, env * np.clip(1 - (t - rel_start) / max(r, 1e-4), 0, 1), env)
    return env.astype(np.float32)


def saw(f, n, detune=0.0, phase=0.0):
    t = np.arange(n) / SR
    return (2 * ((t * f * (1 + detune) + phase) % 1) - 1).astype(np.float32)


def sine(f, n, phase=0.0):
    return np.sin(2 * np.pi * f * np.arange(n) / SR + phase).astype(np.float32)


def reverb(x, seconds=1.8, mix=0.25, seed=0):
    """FFT convolution with a decaying-noise impulse response (stereo decorrelated)."""
    rng = np.random.default_rng(seed)
    n_ir = int(seconds * SR)
    t = np.arange(n_ir) / SR
    out = np.zeros((len(x) + n_ir, 2), np.float32)
    for ch in range(2):
        ir = rng.standard_normal(n_ir).astype(np.float32) * np.exp(-t * 6.9 / seconds)
        ir = lowpass(ir, 6000)
        ir /= np.sqrt((ir ** 2).sum()) + 1e-9
        L = len(x) + n_ir
        nfft = 1 << (L - 1).bit_length()
        y = np.fft.irfft(np.fft.rfft(x[:, ch], nfft) * np.fft.rfft(ir, nfft), nfft)[:L]
        out[:, ch] = y
    dry = np.vstack([x, np.zeros((n_ir, 2), np.float32)])
    return (dry * (1 - mix) + out * mix)[: len(x)]


# ---------------------------------------------------------------- instruments

def kick(n=int(0.45 * SR), punch=1.0):
    t = np.arange(n) / SR
    f = 45 + 110 * np.exp(-t * 28)
    x = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 7.5)
    x[: int(0.004 * SR)] += 0.6 * np.random.default_rng(1).standard_normal(int(0.004 * SR))
    return np.tanh(1.8 * punch * x).astype(np.float32)


def snare(n=int(0.3 * SR), seed=2, tone=190):
    rng = np.random.default_rng(seed)
    t = np.arange(n) / SR
    noise = highpass(rng.standard_normal(n).astype(np.float32), 1500) * np.exp(-t * 18)
    body = np.sin(2 * np.pi * tone * t) * np.exp(-t * 30)
    return (0.8 * noise / (np.abs(noise).max() + 1e-9) + 0.5 * body).astype(np.float32)


def clap(seed=3):
    rng = np.random.default_rng(seed)
    n = int(0.35 * SR)
    x = np.zeros(n, np.float32)
    for k, off in enumerate((0, 0.011, 0.022)):
        s = int(off * SR)
        m = int(0.25 * SR) if k == 2 else int(0.012 * SR)
        burst = rng.standard_normal(m).astype(np.float32) * np.exp(-np.arange(m) / SR * (14 if k == 2 else 200))
        x[s:s + m] += burst[: n - s]
    return lowpass(highpass(x, 900), 6000)


def hat(open_=False, seed=4):
    rng = np.random.default_rng(seed)
    n = int((0.22 if open_ else 0.05) * SR)
    t = np.arange(n) / SR
    x = highpass(rng.standard_normal(n).astype(np.float32), 7000) * np.exp(-t * (14 if open_ else 80))
    return (x / (np.abs(x).max() + 1e-9)).astype(np.float32)


def bass_note(f, n, kind="saw", cutoff=500, glide_from=None):
    if kind == "808":
        t = np.arange(n) / SR
        ff = f if glide_from is None else f + (glide_from - f) * np.exp(-t * 18)
        x = np.sin(2 * np.pi * np.cumsum(np.full(n, ff) if np.isscalar(ff) else ff) / SR)
        x = np.tanh(2.2 * x) * adsr(n, 0.003, 0.4, 0.7, 0.08)
        return x.astype(np.float32)
    x = 0.6 * saw(f, n) + 0.6 * sine(f / 2, n)
    return lowpass(x, cutoff) * adsr(n, 0.004, 0.12, 0.65, 0.05)


def pad(freqs, n, bright=1800):
    x = np.zeros(n, np.float32)
    for f in freqs:
        for d in (-0.006, -0.002, 0.002, 0.006):
            x += saw(f, n, d, phase=np.random.default_rng(int(f)).random())
    x = lowpass(x / (len(freqs) * 4), bright)
    return x * adsr(n, 0.35, 0.3, 0.85, 0.4)


def pluck(f, n, bright=3500):
    x = 0.7 * saw(f, n) + 0.3 * sine(2 * f, n)
    a = lowpass(x, bright) * np.exp(-np.arange(n) / SR * 7)
    b = lowpass(x, bright * 0.25) * np.exp(-np.arange(n) / SR * 3)
    return (0.6 * a + 0.4 * b).astype(np.float32) * adsr(n, 0.002, 0.05, 1, 0.03)


def keys(freqs, n):
    x = np.zeros(n, np.float32)
    t = np.arange(n) / SR
    for f in freqs:
        x += (np.sin(2 * np.pi * f * t) + 0.3 * np.sin(4 * np.pi * f * t) * np.exp(-t * 3)).astype(np.float32)
    return x / len(freqs) * np.exp(-t * 1.2) * adsr(n, 0.004, 0.2, 0.8, 0.2)


# ---------------------------------------------------------------- sequencer

class Track:
    def __init__(self, bpm, bars, seed=0):
        self.bpm, self.bars = bpm, bars
        self.beat = 60 / bpm
        self.n = int(bars * 4 * self.beat * SR) + SR
        self.bus = {k: np.zeros(self.n, np.float32) for k in ("drums", "bass", "music", "fx")}
        self.kicks = []
        self.rng = np.random.default_rng(seed)

    def at(self, bar, beat):
        return int((bar * 4 + beat) * self.beat * SR)

    def add(self, bus, x, pos, gain=1.0):
        if pos >= self.n:
            return
        e = min(self.n, pos + len(x))
        self.bus[bus][pos:e] += x[: e - pos] * gain

    def mix(self, pump=0.0, rev=0.22, width=0.6, seed=0):
        drums, bass, mus, fx = (self.bus[k] for k in ("drums", "bass", "music", "fx"))
        if pump > 0 and self.kicks:  # sidechain pumping on music & bass
            env = np.ones(self.n, np.float32)
            rel = int(self.beat * 0.75 * SR)
            curve = 1 - pump * np.exp(-np.arange(rel) / (rel / 4))
            for k in self.kicks:
                e = min(self.n, k + rel)
                env[k:e] = np.minimum(env[k:e], curve[: e - k])
            mus = mus * env
            bass = bass * (0.5 + 0.5 * env)
        d = int(0.011 * SR)  # Haas-style width on music bus
        musL = mus
        musR = np.concatenate([np.zeros(d, np.float32), mus[:-d]]) * width + mus * (1 - width)
        st = np.stack([drums + bass + musL + fx, drums + bass + musR + fx], 1)
        wet = reverb(np.stack([mus + 0.35 * drums, mus + 0.35 * drums], 1), 2.2, 1.0, seed)
        st = st + rev * wet
        st /= np.abs(st).max() + 1e-9
        return np.tanh(st * 1.4) / np.tanh(1.4) * 0.89


PROG = {
    "drive": [("A", "m"), ("F", "M"), ("C", "M"), ("G", "M")],
    "action": [("A", "m"), ("F", "M"), ("D", "m"), ("E", "M")],
    "tension": [("D", "m"), ("D", "m"), ("A#", "M"), ("A", "sus")],
    "playful": [("C", "M"), ("A", "m"), ("F", "M"), ("G", "M")],
    "triumph": [("C", "M"), ("G", "M"), ("A", "m"), ("F", "M")],
    "chill": [("D", "m7"), ("G", "7"), ("C", "M7"), ("A", "m7")],
}
BPM = {"drive": 104, "action": 140, "tension": 92, "playful": 118, "triumph": 122, "chill": 82}


def sections(bars):
    """intro 4 | main | break 4 | main2 | outro 4 (bar indices)."""
    main = (bars - 12) // 2
    return [("intro", 0, 4), ("main", 4, 4 + main), ("break", 4 + main, 8 + main),
            ("main2", 8 + main, 8 + 2 * main), ("outro", 8 + 2 * main, bars)]


def compose(mood, bars=48, seed=0):
    bpm = BPM[mood]
    tr = Track(bpm, bars, seed)
    prog = PROG[mood]
    secs = sections(bars)
    rng = np.random.default_rng(seed)
    K, S, C, H, HO = kick(), snare(seed=seed + 2), clap(seed + 3), hat(False, seed + 4), hat(True, seed + 5)
    motif = rng.choice([0, 2, 4, 7, 9, 12], 8)          # arp/lead motif (scale degrees in semitones)

    def sec_of(bar):
        return next(s for s in secs if s[1] <= bar < s[2])[0]

    for bar in range(bars):
        sec = sec_of(bar)
        root, q = prog[bar % len(prog)]
        ch = chord_notes(root, q, 3)
        rootf = hz(root, 1 if mood in ("action", "drive") else 2)
        full = sec in ("main", "main2")
        bar_len = int(4 * tr.beat * SR)
        # --- harmony
        if mood in ("drive", "tension", "triumph", "action"):
            tr.add("music", pad(ch, bar_len, 1400 if mood == "tension" else 2200), tr.at(bar, 0),
                   0.55 if mood != "action" else 0.35)
        if mood == "chill":
            for b in (0, 2.5):
                tr.add("music", keys(chord_notes(root, q, 4), int(1.4 * tr.beat * SR)), tr.at(bar, b), 0.5)
        if mood == "playful":
            for b in (0, 1, 1.5, 2.5, 3):
                nf = chord_notes(root, q, 4)[int(b * 2) % 3]
                tr.add("music", pluck(nf, int(0.3 * SR), 3000), tr.at(bar, b), 0.55)
        # --- arp / lead
        if mood in ("drive", "action", "triumph") and sec != "intro":
            step = 0.25 if mood == "drive" else 0.5
            for i in range(int(4 / step)):
                semi = motif[i % len(motif)]
                f = chord_notes(root, q, 4)[0] * 2 ** (semi / 12)
                if mood == "action" and i % 2 == 1 and not full:
                    continue
                tr.add("music", pluck(f, int(step * tr.beat * SR * 1.6), 4500 if full else 2500),
                       tr.at(bar, i * step), 0.28 if mood == "drive" else 0.32)
        # --- bass
        if sec != "intro" or mood == "tension":
            if mood == "drive":
                for i in range(8):
                    f = rootf * (2 if i % 2 else 1)
                    tr.add("bass", bass_note(f, int(0.45 * tr.beat * SR), cutoff=700), tr.at(bar, i * 0.5), 0.55)
            elif mood == "action":
                tr.add("bass", bass_note(rootf, int(2.6 * tr.beat * SR), "808"), tr.at(bar, 0), 0.75)
                tr.add("bass", bass_note(rootf * 1.5, int(1.2 * tr.beat * SR), "808", glide_from=rootf),
                       tr.at(bar, 2.75), 0.6)
            elif mood == "tension":
                for i in range(16 if full else 8):
                    st = 0.25 if full else 0.5
                    tr.add("bass", bass_note(hz("D", 1), int(st * 0.8 * tr.beat * SR), cutoff=300 + 30 * i),
                           tr.at(bar, i * st), 0.5)
            elif mood == "playful":
                for b in (0, 2):
                    tr.add("bass", bass_note(rootf, int(0.35 * tr.beat * SR), cutoff=900), tr.at(bar, b), 0.6)
            else:  # triumph / chill
                tr.add("bass", bass_note(rootf, int(3.8 * tr.beat * SR), cutoff=400), tr.at(bar, 0), 0.6)
        # --- drums
        if sec == "intro" or (sec == "break" and mood != "tension"):
            if sec == "break" and bar % 4 == 3:  # snare roll into the drop
                for i in range(8):
                    tr.add("drums", S, tr.at(bar, 2 + i * 0.25), 0.15 + 0.06 * i)
            continue
        if mood == "drive" or mood == "triumph":
            for b in range(4):
                tr.add("drums", K, tr.at(bar, b), 0.9)
                tr.kicks.append(tr.at(bar, b))
                tr.add("drums", H, tr.at(bar, b + 0.5), 0.25)
            for b in (1, 3):
                tr.add("drums", S, tr.at(bar, b), 0.6)
        elif mood == "action":
            for b in (0, 2.5):
                tr.add("drums", K, tr.at(bar, b), 1.0)
                tr.kicks.append(tr.at(bar, b))
            tr.add("drums", C, tr.at(bar, 2), 0.7)
            for i in range(8):
                tr.add("drums", H, tr.at(bar, i * 0.5), 0.22)
            if bar % 2 == 1:  # trap hat roll
                for i in range(6):
                    tr.add("drums", H, tr.at(bar, 3 + i / 6), 0.16)
        elif mood == "tension":
            if full:
                tr.add("drums", K, tr.at(bar, 0), 0.7)
                tr.kicks.append(tr.at(bar, 0))
                for i in range(16):
                    tr.add("drums", H, tr.at(bar, i * 0.25), 0.12 if i % 4 else 0.2)
        elif mood == "playful":
            for b in (0, 2):
                tr.add("drums", K, tr.at(bar, b), 0.6)
            for b in (1, 3):
                tr.add("drums", C, tr.at(bar, b), 0.4)
            for i in range(8):
                tr.add("drums", H, tr.at(bar, i * 0.5 + (0.08 if i % 2 else 0)), 0.15)
        elif mood == "chill":
            tr.add("drums", K, tr.at(bar, 0), 0.6)
            tr.add("drums", K, tr.at(bar, 2.5), 0.45)
            for b in (1, 3):
                tr.add("drums", S, tr.at(bar, b + 0.04), 0.35)
            for i in range(8):
                tr.add("drums", H, tr.at(bar, i * 0.5 + (0.1 if i % 2 else 0)), 0.1)
    if mood == "chill":  # vinyl crackle
        r = np.random.default_rng(seed + 9)
        crackle = (r.random(tr.n) > 0.9993).astype(np.float32) * r.uniform(-0.3, 0.3, tr.n)
        tr.add("fx", lowpass(crackle, 4000), 0, 0.5)
    pump = {"drive": 0.45, "action": 0.3, "triumph": 0.35}.get(mood, 0.0)
    out = tr.mix(pump=pump, rev=0.18 if mood != "chill" else 0.12, seed=seed)
    beat = 60 / bpm
    meta = {"mood": mood, "bpm": bpm, "bars": bars, "key": PROG[mood][0][0] + PROG[mood][0][1],
            "sections": [{"name": s, "start": round(a * 4 * beat, 3), "end": round(b * 4 * beat, 3)} for s, a, b in secs],
            "licence": "Original composition generated by highlight-editor for this channel. Owned by the channel. No samples.",
            "attribution_required": False}
    return out[: int(bars * 4 * beat * SR)], meta


def write(path, x, meta):
    with wave.open(str(path), "wb") as w:
        w.setnchannels(2)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes((np.clip(x, -1, 1) * 32767).astype("<i2").tobytes())
    Path(str(path) + ".json").write_text(json.dumps(meta, indent=2))


def build_library(out_dir, seeds=(1,), moods=tuple(PROG)):
    out_dir = Path(out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    made = []
    for mood in moods:
        for s in seeds:
            p = out_dir / f"{mood}_{s:02d}.wav"
            if p.exists():
                continue
            x, meta = compose(mood, bars=48 if BPM[mood] < 120 else 64, seed=s)
            write(p, x, meta)
            made.append(p.name)
    return made
