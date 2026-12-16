"""v3 edit engine: an edit decision list (EDL) -> finished video with motion, transitions,
animated titles, colour grade and a synthesised sound-effects layer.

EDL format (JSON):
{
  "format": "long" | "short",
  "pieces": [
    {"start": s, "end": s,              # source seconds (or "freeze": dur, "at": s)
     "speed": 1.0,                       # <1 slow-mo (motion-interpolated), >1 speed-up
     "tin": "cut|flash|zoom|whip_l|whip_r|glitch|black",   # transition INTO this piece
     "xf": 0.3,                          # audio crossfade at that join (s); default by tin
     "fx": [{"type": "punch", "at": s, "amount": 0.12, "dur": 0.6},
            {"type": "shake", "at": s, "amp": 14, "dur": 0.5},
            {"type": "push", "amount": 0.06}],
     "title": {"kind": "mission|pop|complete", "text": "...", "sub": "...", "at": 0.4, "dur": 3},
     "cx": 0.5}                          # Shorts only: horizontal subject centre (0-1)
  ]
}
Times in "fx" are SOURCE seconds; title "at" is seconds into the piece.
"""
import json
import math
import subprocess
import wave
from fractions import Fraction
from pathlib import Path

import numpy as np

from . import sfx
from .probe import base_video_filters
from .util import REPO, run

SR = 48000
X264 = ["-c:v", "libx264", "-preset", "veryfast", "-crf", "18", "-profile:v", "high", "-pix_fmt", "yuv420p",
        "-color_primaries", "bt709", "-color_trc", "bt709", "-colorspace", "bt709"]
FONT_DIR = REPO / "assets" / "fonts"
TITLE_FONT = "Lato Black"
ACCENT = "&H008B3DFF"   # ASS colour (BGR): hot pink #FF3D8B
LOUD = "I=-14:TP=-1.0:LRA=11"
XF_DEFAULT = {"cut": 0.06, "flash": 0.12, "zoom": 0.3, "whip_l": 0.3, "whip_r": 0.3, "glitch": 0.08, "black": 0.5}
T_HALF = 0.2  # length of each half of a motion transition (s)


# ---------------------------------------------------------------- helpers

def _fps(info):
    return Fraction(info["out_fps"])


def _snap(t, fps):
    f = float(fps)
    return round(t * f) / f


def plan_timeline(edl, info):
    fps = _fps(info)
    T = 0.0
    out = []
    for i, p in enumerate(edl["pieces"]):
        q = dict(p)
        q.setdefault("speed", 1.0)
        q.setdefault("tin", "cut" if i else "black")
        q.setdefault("xf", XF_DEFAULT.get(q["tin"], 0.1) if i else 0.0)
        if "freeze" in q:
            q["od"] = _snap(q["freeze"], fps)
        else:
            q["od"] = _snap((q["end"] - q["start"]) / q["speed"], fps)
        q["T"] = T
        T += q["od"]
        out.append(q)
    for i, q in enumerate(out):
        q["tout"] = out[i + 1]["tin"] if i + 1 < len(out) else "end"
    return out, T


def _ass_time(t):
    t = max(0, t)
    h = int(t // 3600)
    m = int(t % 3600 // 60)
    s = t % 60
    return f"{h}:{m:02d}:{s:05.2f}"


def _ass_esc(s):
    return s.replace("\\", "").replace("{", "(").replace("}", ")")


# ---------------------------------------------------------------- titles (ASS / libass)

def write_ass(path, title, W, H):
    k = title.get("kind", "pop")
    a = float(title.get("at", 0.3))
    d = float(title.get("dur", 2.5))
    txt = _ass_esc(title.get("text", "").upper())
    sub = _ass_esc(title.get("sub", "").upper())
    head = (f"[Script Info]\nScriptType: v4.00+\nPlayResX: {W}\nPlayResY: {H}\nWrapStyle: 2\nScaledBorderAndShadow: yes\n\n"
            "[V4+ Styles]\nFormat: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, "
            "Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, "
            "MarginL, MarginR, MarginV, Encoding\n"
            f"Style: T,{TITLE_FONT},{int(H*0.085)},&H00FFFFFF,&H00FFFFFF,&H00101010,&H96000000,0,0,0,0,100,100,2,0,1,0,4,1,0,0,0,1\n"
            f"Style: S,{TITLE_FONT},{int(H*0.042)},{ACCENT},{ACCENT},&H00101010,&H96000000,0,0,0,0,100,100,6,0,1,0,3,1,0,0,0,1\n"
            f"Style: P,{TITLE_FONT},{int(H*(0.055 if W > H else 0.042))},&H00FFFFFF,&H00FFFFFF,&H00000000,&H64000000,0,0,0,0,100,100,1,0,1,{int(H*0.006)},{int(H*0.004)},5,0,0,0,1\n"
            f"Style: C,{TITLE_FONT},{int(H*0.11)},&H00FFFFFF,&H00FFFFFF,&H00101010,&HA0000000,0,0,0,0,100,100,4,0,1,0,6,5,0,0,0,1\n\n"
            "[Events]\nFormat: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text\n")
    ev = []
    s0, s1 = _ass_time(a), _ass_time(a + d)
    if k == "mission":
        x, y = int(W * 0.065), int(H * 0.56)
        bw, bh = int(W * 0.42), int(H * 0.17)
        ev.append(f"Dialogue: 0,{s0},{s1},T,,0,0,0,,{{\\an7\\pos({x-int(W*0.03)},{y-int(H*0.10)})\\p1\\c&H000000&\\1a&H70&\\blur18\\fad(150,350)}}m 0 0 l {bw} 0 {bw} {bh} 0 {bh}{{\\p0}}")
        ev.append(f"Dialogue: 2,{s0},{s1},T,,0,0,0,,{{\\an1\\move({x-80},{y},{x},{y},0,320)\\fad(120,350)\\blur10\\t(0,260,\\blur0)}}{txt}")
        ev.append(f"Dialogue: 1,{_ass_time(a+0.12)},{s1},T,,0,0,0,,{{\\an7\\pos({x},{y+int(H*0.012)})\\p1\\c{ACCENT}\\fscx0\\t(0,380,\\fscx100)\\fad(0,350)}}m 0 0 l {int(W*0.30)} 0 {int(W*0.30)} {int(H*0.010)} 0 {int(H*0.010)}{{\\p0}}")
        if sub:
            ev.append(f"Dialogue: 2,{_ass_time(a+0.28)},{s1},S,,0,0,0,,{{\\an7\\move({x+60},{y+int(H*0.035)},{x},{y+int(H*0.035)},0,300)\\fad(150,350)}}{sub}")
    elif k == "complete":
        cx, cy = W // 2, int(H * 0.46)
        ev.append(f"Dialogue: 0,{s0},{s1},T,,0,0,0,,{{\\an7\\pos(0,{cy-int(H*0.13)})\\p1\\c&H000000&\\1a&H60&\\blur25\\fad(200,300)}}m 0 0 l {W} 0 {W} {int(H*0.32)} 0 {int(H*0.32)}{{\\p0}}")
        ev.append(f"Dialogue: 2,{s0},{s1},C,,0,0,0,,{{\\an5\\pos({cx},{cy})\\fsp40\\t(0,700,0.5,\\fsp6)\\fscx115\\fscy115\\t(0,250,\\fscx100\\fscy100)\\fad(90,400)}}{txt}")
        ev.append(f"Dialogue: 1,{_ass_time(a+0.15)},{s1},C,,0,0,0,,{{\\an5\\pos({cx},{cy+int(H*0.085)})\\p1\\c{ACCENT}\\fscx0\\t(0,420,\\fscx100)\\fad(0,400)}}m 0 0 l {int(W*0.24)} 0 {int(W*0.24)} {int(H*0.008)} 0 {int(H*0.008)}{{\\p0}}")
        if sub:
            ev.append(f"Dialogue: 2,{_ass_time(a+0.3)},{s1},S,,0,0,0,,{{\\an5\\pos({cx},{cy+int(H*0.13)})\\fad(200,400)}}{sub}")
    else:  # pop caption
        cx, cy = W // 2, int(H * (0.20 if H > W else 0.16))
        if H > W and len(txt) > 14:  # vertical: two balanced lines so the pop never overflows
            import textwrap
            for wdt in range(len(txt) // 2, len(txt)):
                lines = textwrap.wrap(txt, wdt)
                if len(lines) <= 2:
                    break
            txt = "\\N".join(lines)
        sc = 100 * float(title.get("scale", 1.0))
        fs = H * (0.055 if W > H else 0.042) * sc / 100
        nl = txt.count("\\N") + 1
        longest = max(len(x) for x in txt.split("\\N"))
        bw, bh = int(min(W * 0.96, longest * fs * 0.68 + fs * 1.6)), int(nl * fs * 1.25 + fs * 0.7)
        ev.append(f"Dialogue: 0,{s0},{s1},P,,0,0,0,,{{\\an7\\pos({cx - bw // 2},{cy - bh // 2})\\p1\\bord0\\shad0\\c&H000000&\\1a&H78&\\blur16\\fad(60,220)}}m 0 0 l {bw} 0 {bw} {bh} 0 {bh}{{\\p0}}")
        ev.append(f"Dialogue: 2,{s0},{s1},P,,0,0,0,,{{\\an5\\pos({cx},{cy})\\fscx{sc*0.35:.0f}\\fscy{sc*0.35:.0f}\\t(0,110,\\fscx{sc*1.16:.0f}\\fscy{sc*1.16:.0f})\\t(110,210,\\fscx{sc:.0f}\\fscy{sc:.0f})\\fad(40,220)}}{txt}")
    Path(path).write_text(head + "\n".join(ev) + "\n")


# ---------------------------------------------------------------- video piece

def _piece_filters(q, info, W, H, vertical, is_last, ass_path):
    od = q["od"]
    fps = _fps(info)
    f = []
    if "freeze" in q:
        f += ["trim=end_frame=1", "setpts=PTS-STARTPTS", f"tpad=stop_mode=clone:stop_duration={od:.3f}"]
    else:
        if q["speed"] != 1:
            f.append(f"setpts=PTS/{q['speed']}")
        if q["speed"] < 0.8:
            f.append(f"minterpolate=fps={fps}:mi_mode=mci:mc_mode=aobmc:me_mode=bidir:vsbmc=1")
    f += base_video_filters({**info, "height": 0})[:-1]  # tonemap if HDR + fps
    if vertical:
        sw, sh = info["width"], info["height"]
        cw = int(round(sh * 9 / 16 / 2) * 2)
        cx = float(q.get("cx", 0.5))
        x0 = int(min(max(cx * sw - cw / 2, 0), sw - cw))
        f += [f"crop={cw}:{sh}:{x0}:0", f"scale={W}:{H}:flags=lanczos"]
    else:
        f.append(f"scale={W}:{H}:flags=lanczos")
    # cinematic grade: a touch more contrast/saturation, soft vignette, light sharpen
    f += ["eq=contrast=1.06:saturation=1.14:gamma=0.98", "vignette=PI/6", "unsharp=5:5:0.45:5:5:0"]

    # ---- motion: zoom Z(t), offsets DX(t), DY(t)
    Z = ["1"]
    DX, DY = ["0"], ["0"]
    fx = q.get("fx", [])
    src0 = q.get("start", 0)
    sp = q["speed"]

    def ot(src_t):  # source time -> output time in piece
        return (src_t - src0) / sp if "freeze" not in q else 0

    if any(e["type"] == "shake" for e in fx):
        Z.append("0.035")
    for e in fx:
        if e["type"] == "push":
            Z.append(f"{e.get('amount', 0.06)}*t/{od:.3f}")
        elif e["type"] == "punch":
            tp, a, h = ot(e["at"]), e.get("amount", 0.12), e.get("dur", 0.6)
            Z.append(f"{a}*clip((t-{tp:.3f})/0.09,0,1)*(1-clip((t-{tp+h:.3f})/0.35,0,1))")
        elif e["type"] == "shake":
            ts, A, d = ot(e["at"]), e.get("amp", 14), e.get("dur", 0.5)
            env = f"between(t,{ts:.3f},{ts+d:.3f})*(1-(t-{ts:.3f})/{d})"
            DX.append(f"{A}*sin(2*PI*17*t)*{env}")
            DY.append(f"{A*0.7}*sin(2*PI*23*t+1)*{env}")
    tin, tout = q["tin"], q["tout"]
    if tin == "zoom":
        Z.append(f"0.45*pow(max(0,1-t/{T_HALF}),2)")
    if tout == "zoom":
        Z.append(f"0.45*pow(max(0,(t-{od-T_HALF:.3f})/{T_HALF}),2)")
    for side, sign in (("whip_l", 1), ("whip_r", -1)):
        if tin == side:
            Z.append(f"0.18*max(0,1-t/{T_HALF})")
            DX.append(f"{-sign}*(iw-{W})/2*pow(max(0,1-t/{T_HALF}),2)")
        if tout == side:
            Z.append(f"0.18*max(0,(t-{od-T_HALF:.3f})/{T_HALF})")
            DX.append(f"{sign}*(iw-{W})/2*pow(max(0,(t-{od-T_HALF:.3f})/{T_HALF}),2)")
    z = "+".join(Z)
    if z != "1":
        f.append(f"scale=w='2*trunc(iw*({z})/2)':h='2*trunc(ih*({z})/2)':eval=frame:flags=bicubic")
        dx = "+".join(DX)
        dy = "+".join(DY)
        f.append(f"crop={W}:{H}:x='clip((iw-{W})/2+{dx},0,iw-{W})':y='clip((ih-{H})/2+{dy},0,ih-{H})'")

    # ---- motion blur / flashes / glitch on the transition halves
    if tin == "zoom":
        f.append(f"gblur=sigma=14:enable='lt(t,{T_HALF*0.6:.3f})'")
    if tout == "zoom":
        f.append(f"gblur=sigma=14:enable='gt(t,{od-T_HALF*0.6:.3f})'")
    if tin in ("whip_l", "whip_r"):
        f.append(f"dblur=angle=0:radius=45:enable='lt(t,{T_HALF*0.8:.3f})'")
    if tout in ("whip_l", "whip_r"):
        f.append(f"dblur=angle=0:radius=45:enable='gt(t,{od-T_HALF*0.8:.3f})'")
    if tin == "glitch":
        f.append("rgbashift=rh=16:bh=-16:gv=6:enable='lt(t,0.13)'")
    if tout == "glitch":
        f.append(f"rgbashift=rh=-16:bh=16:enable='gt(t,{od-0.08:.3f})'")
    if tin == "flash":
        f.append("fade=t=in:st=0:d=0.22:color=white")
    if tout == "flash":
        f.append(f"fade=t=out:st={od-0.07:.3f}:d=0.07:color=white")
    if tin == "black":
        f.append("fade=t=in:st=0:d=0.45")
    if tout == "black":
        f.append(f"fade=t=out:st={od-0.35:.3f}:d=0.35")
    if is_last:
        f.append(f"fade=t=out:st={max(0, od-0.6):.3f}:d=0.6")
    if ass_path:
        f.append(f"subtitles=filename='{ass_path}':fontsdir='{FONT_DIR}'")
    f.append("format=yuv420p")
    return f


def render_piece(src, info, q, out, W, H, vertical, is_last, workdir, idx):
    ass = None
    if q.get("title"):
        ass = Path(workdir) / f"t_{idx:03d}.ass"
        write_ass(ass, q["title"], W, H)
    vf = _piece_filters(q, info, W, H, vertical, is_last, str(ass) if ass else None)
    gop = str(int(round(float(_fps(info)) * 2)))
    if "freeze" in q:
        inp = ["-ss", f"{q['at']:.3f}", "-i", src]
    else:
        inp = ["-ss", f"{q['start']:.3f}", "-i", src, "-t", f"{q['end'] - q['start']:.3f}"]
    run(["ffmpeg", "-v", "error", "-y", *inp, "-map", "0:v:0", "-an", "-vf", ",".join(vf), "-t", f"{q['od']:.3f}",
         *X264, "-maxrate", "20M", "-bufsize", "40M", "-g", gop, "-video_track_timescale", "90000", out])


# ---------------------------------------------------------------- audio timeline

def _read_audio(src, a, dur, filters=None):
    cmd = ["ffmpeg", "-v", "error", "-ss", f"{max(0, a):.3f}", "-i", src, "-t", f"{dur:.3f}", "-vn"]
    if filters:
        cmd += ["-af", ",".join(filters)]
    cmd += ["-ac", "2", "-ar", str(SR), "-f", "f32le", "-"]
    r = subprocess.run(cmd, capture_output=True)
    x = np.frombuffer(r.stdout, np.float32).reshape(-1, 2).copy()
    if a < 0:  # pad silence for windows before 0
        x = np.vstack([np.zeros((int(-a * SR), 2), np.float32), x])
    return x


def _fit(x, n):
    if len(x) >= n:
        return x[:n]
    return np.vstack([x, np.zeros((n - len(x), 2), np.float32)])


def build_audio(src, pieces, total, out_wav, seed=7, music=None, silences=None, duck=None):
    N = int(round(total * SR)) + SR
    buf = np.zeros((N, 2), np.float32)
    events = []
    n = len(pieces)
    for i, q in enumerate(pieces):
        h_in = q["xf"] / 2 if i > 0 else 0.0
        h_out = pieces[i + 1]["xf"] / 2 if i + 1 < n else 0.0
        L = int(round((q["od"] + h_in + h_out) * SR))
        if "freeze" in q:
            x = _read_audio(src, q["at"] - 1.0, 2.0, ["lowpass=f=550", "aecho=0.8:0.7:90|160:0.35|0.25"])
            reps = int(math.ceil(L / max(1, len(x))))
            x = _fit(np.tile(x, (reps, 1)), L) * 0.45
        else:
            sp = q["speed"]
            a = q["start"] - h_in * sp
            dur = (q["end"] - q["start"]) + (h_in + h_out) * sp
            filt = None
            if sp < 1:
                filt = [f"aresample={SR}", f"asetrate={int(SR*sp)}", f"aresample={SR}"]   # slowed + pitched down: classic slow-mo
            elif sp > 1:
                chain, s = [], sp
                while s > 2.0:
                    chain.append("atempo=2.0")
                    s /= 2.0
                chain.append(f"atempo={s:.4f}")
                filt = chain
            x = _fit(_read_audio(src, a, dur, filt), L)
        # equal-power fades over the crossfade regions (min 8 ms to avoid clicks)
        fi = max(int(2 * h_in * SR), int(0.008 * SR))
        fo = max(int(2 * h_out * SR), int(0.008 * SR))
        x[:fi] *= np.sin(np.linspace(0, np.pi / 2, fi, dtype=np.float32))[:, None]
        x[-fo:] *= np.cos(np.linspace(0, np.pi / 2, fo, dtype=np.float32))[:, None]
        s0 = int(round((q["T"] - h_in) * SR))
        s0c = max(0, s0)
        buf[s0c:s0c + len(x) - (s0c - s0)] += x[s0c - s0:]

        # ---- SFX cues
        T = q["T"]
        tin = q["tin"]
        if i > 0 and tin in ("zoom", "whip_l", "whip_r"):
            events.append((T - 0.27, "whoosh", 0.9, {"dur": 0.5, "direction": -1 if tin == "whip_r" else 1}))
        if i > 0 and tin == "flash":
            events.append((T - 0.02, "impact", 1.0, {"weight": 0.9}))
        if tin == "glitch":
            events.append((T - 0.05, "glitch", 0.55, {}))
        if q["speed"] < 0.8 and "freeze" not in q:
            events.append((T - 0.08, "slowdown", 0.6, {}))
            rd = min(max(q["od"] - 0.2, 0.8), 3.0)   # riser builds through the slow-mo into the payoff
            events.append((T + q["od"] - rd, "riser", 0.55, {"dur": rd}))
        if "freeze" in q:
            events.append((T, "shutter", 0.8, {}))
            events.append((T, "impact", 1.0, {"weight": 1.2}))
        for e in q.get("fx", []):
            if e["type"] in ("punch", "shake"):
                t = T + ((e["at"] - q.get("start", 0)) / q["speed"] if "freeze" not in q else 0)
                w = 0.55 if e["type"] == "punch" else 0.9
                events.append((t, "impact", w, {"weight": 0.7}))
        if q.get("title"):
            tt = T + float(q["title"].get("at", 0.3))
            k = q["title"].get("kind", "pop")
            if k == "mission":
                events.append((tt - 0.05, "whoosh", 0.6, {"dur": 0.45}))
                events.append((tt + 0.25, "impact", 0.6, {"weight": 0.8}))
            elif k == "complete":
                events.append((tt - 0.9, "riser", 0.45, {"dur": 0.9}))
                events.append((tt, "impact", 1.0, {"weight": 1.3}))
            else:
                events.append((tt, "pop", 0.5, {}))

    # SFX level follows the programme level so effects sit in the mix, not on top of it
    active = buf[: int(total * SR)]
    rms = float(np.sqrt(np.mean(active ** 2))) if len(active) else 0.05
    if music:
        mix_music(buf, total, music, rms, silences or [], duck or {})
    base = float(np.clip(rms * 3.2, 0.04, 0.45))
    for k, (t, name, g, kw) in enumerate(events):
        snd = sfx.BANK[name](seed=seed + k, **kw)
        s0 = int(round(t * SR))
        if s0 < 0:
            snd = snd[-s0:]
            s0 = 0
        e = min(N, s0 + len(snd))
        buf[s0:e] += snd[: e - s0] * (g * base)
    buf = buf[: int(round(total * SR))]
    buf = np.tanh(buf * 1.1) / np.tanh(1.1)  # gentle soft-clip safety
    with wave.open(str(out_wav), "wb") as w:
        w.setnchannels(2)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes((np.clip(buf, -1, 1) * 32767).astype("<i2").tobytes())


# ---------------------------------------------------------------- music bed

def _load_wav(path, offset, n):
    with wave.open(str(path), "rb") as w:
        sr, ch = w.getframerate(), w.getnchannels()
        total = w.getnframes()
        start = int(offset * sr) % max(1, total)
        w.setpos(start)
        raw = w.readframes(min(n, total - start))
        x = np.frombuffer(raw, "<i2").astype(np.float32).reshape(-1, ch) / 32768
        while len(x) < n:  # loop the track if the section is longer than the file
            w.setpos(0)
            more = np.frombuffer(w.readframes(n - len(x)), "<i2").astype(np.float32).reshape(-1, ch) / 32768
            fade = min(len(x), len(more), int(0.05 * sr))
            if fade:
                more[:fade] *= np.linspace(0, 1, fade)[:, None]
            x = np.vstack([x, more])
    if ch == 1:
        x = np.repeat(x, 2, 1)
    return x[:n]


def _env_db(buf, hop=2400):
    n = len(buf) // hop
    fr = buf[: n * hop].reshape(n, hop, 2)
    return 20 * np.log10(np.sqrt((fr ** 2).mean((1, 2))) + 1e-6), hop


def mix_music(buf, total, music, game_rms, silences, duck):
    """Music bed under the game audio.
    - level: rel_db below the programme's average game level (default -9 dB)
    - ducking: when the game gets loud (gunshots, crashes, dialogue) the bed drops (ratio dB per dB)
    - strategic silence: bed fades out before a payoff and returns after it
    """
    N = int(round(total * SR))
    game_db, hop = _env_db(buf[:N])
    thr = duck.get("thr_db", 20 * np.log10(game_rms + 1e-6) + 3)
    ratio, max_red = duck.get("ratio", 0.8), duck.get("max_db", 14)
    red = np.clip((game_db - thr) * ratio, 0, max_red)
    # attack fast, release slow (per hop = 50 ms)
    sm = np.zeros_like(red)
    for i in range(len(red)):
        prev = sm[i - 1] if i else 0
        sm[i] = red[i] if red[i] > prev else prev - (prev - red[i]) * 0.12
    duck_gain = np.repeat(10 ** (-sm / 20), hop)
    duck_gain = np.pad(duck_gain, (0, max(0, N - len(duck_gain))), constant_values=1.0)[:N]
    sil = np.ones(N, np.float32)
    for s in silences:
        a, b = int((s["at"] - s.get("pre", 0.45)) * SR), int((s["at"] + s.get("post", 1.2)) * SR)
        r = int(0.15 * SR)
        for i0, i1, val in ((a - r, a, None), (a, b, 0.0), (b, b + r, None)):
            i0c, i1c = max(0, i0), min(N, i1)
            if i1c <= i0c:
                continue
            if val is None:
                ramp = np.linspace(1, 0, i1 - i0) if i1 == a else np.linspace(0, 1, i1 - i0)
                sil[i0c:i1c] = np.minimum(sil[i0c:i1c], ramp[i0c - i0:i1c - i0])
            else:
                sil[i0c:i1c] = 0
    base = 10 ** ((20 * np.log10(game_rms + 1e-6) + 0) / 20)
    for m in music:
        a, b = int(m["start"] * SR), min(N, int(m["end"] * SR))
        if b <= a:
            continue
        x = _load_wav(m["file"], m.get("offset", 0.0), b - a)
        mr = float(np.sqrt((x ** 2).mean()) + 1e-6)
        g = base / mr * 10 ** (m.get("rel_db", -9) / 20)
        fi, fo = int(m.get("fade_in", 1.0) * SR), int(m.get("fade_out", 1.5) * SR)
        env = np.ones(b - a, np.float32)
        if fi:
            env[:fi] = np.linspace(0, 1, min(fi, b - a))[: len(env[:fi])]
        if fo:
            env[-fo:] = np.minimum(env[-fo:], np.linspace(1, 0, min(fo, b - a)))
        buf[a:b] += x * (g * env * duck_gain[a:b] * sil[a:b])[:, None]


# ---------------------------------------------------------------- driver

def render_edl(src, info, edl, out_mp4, workdir, budget=None, est_fps=25):
    """Resumable: pieces already rendered are skipped. Returns True when the final file is written."""
    import time
    t_start = time.time()
    workdir = Path(workdir)
    workdir.mkdir(parents=True, exist_ok=True)
    vertical = edl.get("format") == "short"
    W, H = (1080, 1920) if vertical else (1920, 1080)
    pieces, total = plan_timeline(edl, info)
    files = []
    import hashlib
    for i, q in enumerate(pieces):
        key = json.dumps({k: v for k, v in q.items() if k not in ("T", "_T")}, sort_keys=True, default=str)
        key += f"|last={i == len(pieces) - 1 and edl.get('end_fade', True)}|{W}x{H}"
        p = workdir / f"p_{hashlib.sha1(key.encode()).hexdigest()[:12]}.mp4"
        files.append(p)
        if p.exists():
            continue
        est = q["od"] * float(_fps(info)) / est_fps * (4 if q["speed"] < 0.8 else 1) + 4
        if budget and time.time() - t_start + est > budget:
            print(f"PAUSED at piece {i+1}/{len(pieces)}")
            return False
        tmp = workdir / (p.stem + ".part.mp4")
        render_piece(src, info, q, tmp, W, H, vertical, i == len(pieces) - 1 and edl.get("end_fade", True), workdir, i)
        tmp.rename(p)
        print(f"  piece {i+1}/{len(pieces)} ({q['od']:.1f}s, {q['tin']}) done")
    lst = workdir / "list.txt"
    new_list = "".join(f"file '{p}'\n" for p in files)
    if not lst.exists() or lst.read_text() != new_list:
        for stale in ("video.mp4", "audio_raw.wav", "audio.wav"):
            (workdir / stale).unlink(missing_ok=True)
    lst.write_text(new_list)
    sig = json.dumps([edl.get("music"), edl.get("silences"), edl.get("duck")], sort_keys=True, default=str)
    sigf = workdir / "audio_sig.txt"
    if not sigf.exists() or sigf.read_text() != sig:
        for stale in ("audio_raw.wav", "audio.wav"):
            (workdir / stale).unlink(missing_ok=True)
    sigf.write_text(sig)
    # each assembly step is resumable (a step's output is written to .part then renamed)
    vid = workdir / "video.mp4"
    if not vid.exists():
        run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", lst, "-c", "copy", workdir / "video.part.mp4"])
        (workdir / "video.part.mp4").rename(vid)
        print("  video joined")
        if budget and time.time() - t_start > budget * 0.6:
            print("PAUSED after join"); return False
    raw = workdir / "audio_raw.wav"
    if not raw.exists():
        build_audio(src, pieces, total, workdir / "audio_raw.part.wav", music=edl.get("music"),
                    silences=edl.get("silences"), duck=edl.get("duck"))
        (workdir / "audio_raw.part.wav").rename(raw)
        print("  audio mixed")
        if budget and time.time() - t_start > budget * 0.5:
            print("PAUSED after mix"); return False
    from .story import loudnorm_wav
    norm = workdir / "audio.wav"
    if not norm.exists():
        loudnorm_wav(raw, workdir / "audio.part.wav")
        (workdir / "audio.part.wav").rename(norm)
        print("  loudness normalised")
        if budget and time.time() - t_start > budget * 0.5:
            print("PAUSED after loudnorm"); return False
    tmp = Path(str(out_mp4) + ".part.mp4")
    run(["ffmpeg", "-v", "error", "-y", "-i", vid, "-i", norm, "-map", "0:v", "-map", "1:a", "-c:v", "copy",
         "-c:a", "aac", "-b:a", "320k", "-ar", str(SR), "-shortest", "-movflags", "+faststart", tmp])
    tmp.rename(out_mp4)
    print(f"DONE {out_mp4} ({total:.1f}s)")
    return True
