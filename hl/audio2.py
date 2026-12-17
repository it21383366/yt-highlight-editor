"""Premium audio engine (v5): licensed/CC0 music edited to picture, real SFX, dialogue-aware ducking.

Replaces the procedural music (hl/music.py) and synthesized SFX (hl/sfx.py).
Principles (docs/premium/08_PREMIUM_AUDIO.md):
  * music is a story layer: one track per story section, entering on downbeats, drops landing on payoffs
  * music ducks under game dialogue (Silero VAD) and dips to near-silence right before big payoffs
  * SFX are real recordings placed by their sync point (the moment the sound peaks), never randomly
  * game audio is levelled clip-to-clip so cuts don't jump in loudness; 8 ms fades on every edit
  * master: two-pass loudnorm to -14 LUFS, true peak <= -1 dBTP
"""
import json
import math
import re
import subprocess
from pathlib import Path

import numpy as np

from . import musicanalysis as MA

SR = 48000
REPO = Path(__file__).resolve().parent.parent
SFX_DIR = REPO / "assets" / "sfx" / "soundkit"
VAD_MODEL = REPO / "models" / "vad" / "silero_vad.onnx"


# ----------------------------------------------------------------------------- I/O
def load(path, sr=SR, start=None, dur=None):
    cmd = ["ffmpeg", "-nostdin", "-v", "error"]
    if start is not None:
        cmd += ["-ss", f"{start:.4f}"]
    cmd += ["-i", str(path)]
    if dur is not None:
        cmd += ["-t", f"{dur:.4f}"]
    cmd += ["-vn", "-ac", "2", "-ar", str(sr), "-f", "f32le", "-"]
    raw = subprocess.run(cmd, capture_output=True, check=True).stdout
    return np.frombuffer(raw, np.float32).reshape(-1, 2).copy()


def save(path, x, sr=SR):
    p = subprocess.Popen(["ffmpeg", "-nostdin", "-v", "error", "-y", "-f", "f32le", "-ar", str(sr), "-ac", "2", "-i", "-",
                          "-c:a", "pcm_s24le", str(path)], stdin=subprocess.PIPE)
    p.communicate(np.ascontiguousarray(x, np.float32).tobytes())


def db(x):
    return 10 ** (x / 20)


def fade(x, fin=0.008, fout=0.008, sr=SR):
    n = len(x)
    a, b = min(int(fin * sr), n // 2), min(int(fout * sr), n // 2)
    if a:
        x[:a] *= np.linspace(0, 1, a)[:, None] ** 2
    if b:
        x[-b:] *= np.linspace(1, 0, b)[:, None] ** 2
    return x


# ----------------------------------------------------------------------------- music map
def music_map(path, cache_dir=None):
    """beats, bpm, downbeats, per-bar energy (dB) and 'drops' (bars where energy jumps after a lull)."""
    cache = Path(cache_dir or "/tmp") / (Path(path).stem + ".map.json")
    if cache.exists():
        return json.loads(cache.read_text())
    mono = MA.load(path, stereo=False)
    beats, bpm = MA.beats(mono)
    env, _ = MA.onset_env(mono)
    fps = MA.SR / 512
    # choose downbeat phase (0..3) that maximises onset strength on bar starts
    strength = [sum(env[min(len(env) - 1, int(b * fps))] for b in beats[ph::4]) for ph in range(4)]
    ph = int(np.argmax(strength))
    downs = beats[ph::4]
    bars = []
    for i in range(len(downs) - 1):
        a, b = int(downs[i] * MA.SR), int(downs[i + 1] * MA.SR)
        seg = mono[a:b]
        bars.append(float(20 * np.log10(np.sqrt((seg ** 2).mean()) + 1e-7)))
    bars = np.array(bars)
    drops = []
    med = float(np.median(bars))
    for i in range(1, len(bars)):
        lull = bars[max(0, i - 4):i].min()
        if bars[i] - lull > 3.5 and bars[i] >= med - 1.0 and (not drops or downs[i] - drops[-1] > 8):
            drops.append(round(float(downs[i]), 3))
    out = {"bpm": round(float(bpm), 2), "beats": [round(float(b), 3) for b in beats], "downbeats": [round(float(d), 3) for d in downs],
           "bar_db": [round(float(v), 2) for v in bars], "drops": drops, "dur": len(mono) / MA.SR}
    cache.write_text(json.dumps(out))
    return out


# ----------------------------------------------------------------------------- SFX
_SFX_CAT = None


def sfx_catalog():
    global _SFX_CAT
    if _SFX_CAT is None:
        _SFX_CAT = {m["name"]: m for m in json.loads((SFX_DIR / "catalog.json").read_text()) if m.get("file")}
    return _SFX_CAT


def sfx(name):
    m = sfx_catalog()[name]
    x = load(SFX_DIR / m["file"])
    sync = m.get("syncMs")
    sync = float(sync) / 1000 if sync not in (None, "null", "None") else None
    if sync is None:  # peak of the envelope = hit point
        e = np.abs(x).mean(1)
        sync = float(np.argmax(np.convolve(e, np.ones(480) / 480, "same"))) / SR
    return x, sync


def place(bus, x, at, gain_db=0.0):
    """Add x into bus starting at time `at` (s). Grows nothing; clips to bus length."""
    i = int(round(at * SR))
    if i < 0:
        x, i = x[-i:], 0
    n = min(len(x), len(bus) - i)
    if n > 0:
        bus[i:i + n] += x[:n] * db(gain_db)


def add_sfx(bus, name, hit, gain_db=-8.0):
    x, sync = sfx(name)
    place(bus, x, hit - sync, gain_db)


# ----------------------------------------------------------------------------- dialogue detection
def speech_mask(x, sr=SR, thresh=0.5, pad=0.25):
    """Silero VAD (MIT) on a stereo buffer -> boolean array at 100 Hz (10 ms) of 'someone is talking'."""
    import onnxruntime as ort
    sess = ort.InferenceSession(str(VAD_MODEL), providers=["CPUExecutionProvider"])
    mono = x.mean(1)
    # resample to 16 kHz
    n16 = int(len(mono) * 16000 / sr)
    m16 = np.interp(np.linspace(0, len(mono) - 1, n16), np.arange(len(mono)), mono).astype(np.float32)
    win, ctx = 512, 64
    state = np.zeros((2, 1, 128), np.float32)
    context = np.zeros((1, ctx), np.float32)
    probs = []
    for i in range(0, len(m16) - win, win):
        chunk = m16[i:i + win][None]
        inp = np.concatenate([context, chunk], axis=1)
        out, state = sess.run(None, {"input": inp, "state": state, "sr": np.array(16000, np.int64)})
        context = chunk[:, -ctx:]
        probs.append(float(out[0][0]))
    probs = np.array(probs)
    # 32 ms frames -> 10 ms grid
    t = np.arange(int(len(mono) / sr * 100)) / 100
    p = np.interp(t, (np.arange(len(probs)) * win + win / 2) / 16000, probs)
    m = p > thresh
    k = int(pad * 100)
    if k:
        m = np.convolve(m.astype(float), np.ones(2 * k + 1), "same") > 0
    return m


def gain_curve(n, points, default_db=0.0, sr=SR):
    """points: list of (t, db) breakpoints -> per-sample linear gain (piecewise linear in dB)."""
    if not points:
        return np.full(n, db(default_db), np.float32)
    pts = sorted(points)
    t = np.arange(n) / sr
    g = np.interp(t, [p[0] for p in pts], [p[1] for p in pts], left=pts[0][1], right=pts[-1][1])
    return (10 ** (g / 20)).astype(np.float32)


def duck_points(mask, depth_db=-9.0, attack=0.12, release=0.45, base_db=0.0):
    """Breakpoints that pull music down while mask (100 Hz) is True."""
    pts = [(0.0, base_db)]
    on = False
    for i, v in enumerate(mask):
        t = i / 100
        if v and not on:
            pts += [(max(0, t - attack), base_db), (t, base_db + depth_db)]
            on = True
        elif not v and on:
            pts += [(t, base_db + depth_db), (t + release, base_db)]
            on = False
    return pts


# ----------------------------------------------------------------------------- music placement
def music_cue(path, length, tl_start, tl_end, anchor=None, offset=0.0, gain_db=-6.0, fade_in=0.6, fade_out=1.6,
              end_on_bar=True, cache_dir=None):
    """Return (stereo array covering tl_start..tl_end, info). anchor=(music_t, tl_t) aligns a musical moment
    (e.g. a drop) to a timeline moment (a payoff)."""
    mm = music_map(path, cache_dir)
    if anchor is not None:
        lead = anchor[1] - tl_start
        offset = anchor[0] - lead
        if offset < 0:  # requested drop comes too early in the track: use the first drop that fits
            later = [d for d in mm["drops"] if d - lead >= 0]
            offset = (later[0] - lead) if later else 0.0
    dur = tl_end - tl_start
    # if the track would run out, loop back by whole bars (seamless at downbeats)
    x = load(path)
    need = int((offset + dur) * SR) + SR
    if offset < 0:
        x = np.concatenate([np.zeros((int(-offset * SR), 2), np.float32), x])
        offset = 0.0
    if len(x) < need and len(mm["downbeats"]) > 16:
        d = mm["downbeats"]
        loop_a, loop_b = int(d[8] * SR), int(d[-4] * SR)
        while len(x) < need:
            seg = x[loop_a:loop_b].copy()
            xf = int(0.03 * SR)
            seg[:xf] *= np.linspace(0, 1, xf)[:, None]
            x[-xf:] *= np.linspace(1, 0, xf)[:, None]
            x = np.concatenate([x, seg])
    a = int(offset * SR)
    y = x[a:a + int(dur * SR)].copy()
    if len(y) < int(dur * SR):
        y = np.concatenate([y, np.zeros((int(dur * SR) - len(y), 2), np.float32)])
    y = fade(y, fade_in, fade_out)
    return y * db(gain_db), {"offset": offset, "bpm": mm["bpm"]}


# ----------------------------------------------------------------------------- master
def loudnorm(in_wav, out_wav, target=-14.0, tp=-1.0):
    m = subprocess.run(["ffmpeg", "-nostdin", "-hide_banner", "-i", str(in_wav), "-af",
                        f"loudnorm=I={target}:TP={tp}:LRA=11:print_format=json", "-f", "null", "-"],
                       capture_output=True, text=True).stderr
    j = json.loads(m[m.rfind("{"):m.rfind("}") + 1])
    af = (f"loudnorm=I={target}:TP={tp}:LRA=11:measured_I={j['input_i']}:measured_TP={j['input_tp']}:"
          f"measured_LRA={j['input_lra']}:measured_thresh={j['input_thresh']}:offset={j['target_offset']}:linear=true,"
          f"alimiter=limit={db(tp - 0.3):.3f}:attack=2:release=50:level=false,aresample=48000")
    subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-y", "-i", str(in_wav), "-af", af, "-c:a", "pcm_s24le", str(out_wav)], check=True)
    return j
