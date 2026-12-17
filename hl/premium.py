"""Premium render engine (v5). One JSON-able EDL -> finished long video or Short.

Stages (each resumable by file existence):
  1. clips    : each clip cut from its source at work resolution; speed changes; RIFE slow-mo ramps
  2. timeline : clips concatenated (hard cuts), time-map from source events to timeline
  3. fx       : per-frame camera work in numpy/OpenCV: eased punch-ins, push-ins, whip/zoom-blur
                transitions, flashes, end freeze (Ken Burns)
  4. graphics : motion-graphics templates rendered in headless Chrome at output res (hl/mograph)
  5. audio    : game audio levelled + J-cuts, music cues edited to picture (drops on payoffs),
                dialogue ducking (Silero VAD), slow-mo varispeed, real SFX at sync points, -14 LUFS master
  6. master   : upscale (lanczos) + CAS sharpen + per-game grade + graphics overlay + mux

EDL clip fields: src, seg0 (source time of file start), in, out (source seconds), speed (constant) or
ramp [[t_from_in, speed], ...], tin ('whip'|'zoom'|'flash'|None), events [{t: source_s, ...}].
Event kinds: {"punch": 1.08} {"push": 1.06} {"sfx": name, "gain": dB} {"gfx": tpl, "params": {..}}
{"dip": seconds} (music pre-impact silence) {"freeze": seconds} (only on last clip).
"""
import json
import math
import shutil
import subprocess
import time
from pathlib import Path

import cv2
import numpy as np

from . import audio2 as A
from . import rife

FPS = 30
REPO_FONTS = Path(__file__).resolve().parent.parent / 'assets' / 'fonts' / 'ofl'


def run(cmd):
    subprocess.run(cmd, check=True)


def ease_out(u):
    return 1 - (1 - u) ** 3


def ease_io(u):
    return u * u * (3 - 2 * u)


# ----------------------------------------------------------------------------- 1. clips
def clip_frames_map(c):
    """Return list of source times (absolute) for each output frame of clip c."""
    dur = c["out"] - c["in"]
    if c.get("ramp"):
        rel = rife.output_timeline(dur, [tuple(k) for k in c["ramp"]], FPS)
    else:
        sp = c.get("speed", 1.0)
        n = int(round(dur / sp * FPS))
        rel = [k * sp / FPS for k in range(n)]
        if c.get("reverse"):
            rel = rel[::-1]
    return [c["in"] + r for r in rel]


def render_clip(c, i, work, W, H, log=print):
    out = work / f"clip_{i:03d}.mp4"
    if out.exists():
        return out
    src, s0 = c["src"], c["seg0"]
    a, b = c["in"] - s0, c["out"] - s0
    crop = c.get("crop")  # [x, y, w, h] in source pixels (Shorts)
    vf = []
    if crop:
        vf.append("crop=%d:%d:%d:%d" % (crop[2], crop[3], crop[0], crop[1]))
    if c.get("ramp"):
        tmp = work / f"clip_{i:03d}.rife.mp4"
        pre = ("crop=%d:%d:%d:%d" % (crop[2], crop[3], crop[0], crop[1])) if crop else None
        while rife.retime(src, a, b, str(tmp), [tuple(k) for k in c["ramp"]], width=W, height=H, fps=FPS,
                          budget=None, log=log, pre=pre, quality=12) != "DONE":
            pass
        shutil.move(str(tmp), str(out))
        return out
    sp = c.get("speed", 1.0)
    vf += [f"scale={W}:{H}:flags=lanczos"]
    if c.get("reverse"):
        vf += ["reverse"]
    if sp != 1.0:
        vf += [f"setpts=PTS/{sp}"]
        if sp >= 1.8:  # fast-forward: blend frames for natural motion blur
            vf += [f"fps={FPS * 2}", "tmix=frames=2", f"fps={FPS}"]
    vf += [f"fps={FPS}", "format=yuv420p"]
    n = int(round((b - a) / sp * FPS))
    run(["ffmpeg", "-nostdin", "-v", "error", "-y", "-ss", f"{a:.4f}", "-i", str(src), "-t", f"{b - a:.4f}", "-an",
         "-vf", ",".join(vf), "-frames:v", str(n), "-c:v", "libx264", "-crf", "12", "-preset", "veryfast", str(out)])
    return out


# ----------------------------------------------------------------------------- 2. timeline map
def build_map(edl):
    """Per clip: timeline start, frame count, source-time list. Map events to timeline seconds."""
    T, info = 0.0, []
    for c in edl["clips"]:
        fm = clip_frames_map(c)
        info.append({"T": T, "n": len(fm), "src_times": fm})
        T += len(fm) / FPS
    events = []
    for c, inf in zip(edl["clips"], info):
        st = np.array(inf["src_times"])
        for e in c.get("events", []):
            k = int(np.searchsorted(st, e["t"]))
            k = min(max(k, 0), inf["n"] - 1)
            events.append(dict(e, T=inf["T"] + k / FPS, clip=edl["clips"].index(c)))
    return info, events, T


# ----------------------------------------------------------------------------- 3. fx pass
def fx_pass(edl, info, events, src_video, out, W, H, freeze=0.0, log=print):
    if Path(out).exists():
        return out
    n_total = sum(i["n"] for i in info)
    starts = [round(i["T"] * FPS) for i in info]
    zoom = np.ones(n_total + int(freeze * FPS) + 2)
    shake = np.zeros((len(zoom), 2))
    flash = np.zeros(len(zoom))
    whip = np.zeros(len(zoom))  # signed blur amount
    zblur = np.zeros(len(zoom))
    for ci, (c, inf) in enumerate(zip(edl["clips"], info)):
        f0, n = starts[ci], inf["n"]
        for e in [e for e in events if e["clip"] == ci]:
            k = int(round(e["T"] * FPS))
            if "push" in e:  # slow push-in over the rest of the clip
                for j in range(k, f0 + n):
                    u = (j - k) / max(1, f0 + n - k)
                    zoom[j] *= 1 + (e["push"] - 1) * ease_io(u)
            if "punch" in e:
                s = e["punch"]
                for j in range(k - 2, min(f0 + n, k + 24)):
                    d = j - (k - 2)
                    u = ease_out(min(1, d / 4)) if d < 4 else 1 - ease_io(min(1, (d - 4) / 20))
                    zoom[j] *= 1 + (s - 1) * u
                for j in range(k, min(f0 + n, k + 6)):
                    amp = 6 * (1 - (j - k) / 6) * H / 720
                    shake[j] += [amp * math.sin(j * 2.1), amp * math.cos(j * 2.7)]
        tin = c.get("tin")
        if tin == "whip" and ci > 0:
            for d in range(-4, 6):
                j = f0 + d
                if 0 <= j < len(whip):
                    whip[j] = (1 - abs(d + 0.5) / 5.5) * (1 if d >= 0 else -1)
        elif tin == "zoom" and ci > 0:
            for d in range(-4, 7):
                j = f0 + d
                if 0 <= j < len(zblur):
                    zblur[j] = max(0, 1 - abs(d) / 6)
                    zoom[j] *= 1 + 0.18 * max(0, 1 - abs(d) / 6) * (1 if d >= 0 else 0.6)
        elif tin == "flash" and ci > 0:
            for d in range(0, 8):
                if f0 + d < len(flash):
                    flash[f0 + d] = math.exp(-d / 2.2)
    nf = int(freeze * FPS)
    for d in range(nf):  # Ken Burns on the frozen last frame
        zoom[n_total + d] = 1 + 0.05 * ease_io(d / max(1, nf))

    rd = subprocess.Popen(["ffmpeg", "-nostdin", "-v", "error", "-i", str(src_video), "-f", "rawvideo", "-pix_fmt", "bgr24", "-"],
                          stdout=subprocess.PIPE)
    wr = subprocess.Popen(["ffmpeg", "-nostdin", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{W}x{H}",
                           "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-crf", "12", "-preset", "veryfast", "-pix_fmt", "yuv420p",
                           str(out)], stdin=subprocess.PIPE)
    sz = W * H * 3
    last = None
    k = 0
    while True:
        buf = rd.stdout.read(sz)
        if len(buf) < sz:
            break
        last = np.frombuffer(buf, np.uint8).reshape(H, W, 3)
        wr.stdin.write(_apply(last, k, zoom, shake, flash, whip, zblur, W, H).tobytes())
        k += 1
    for d in range(nf):
        wr.stdin.write(_apply(last, k + d, zoom, shake, flash, whip, zblur, W, H).tobytes())
    wr.stdin.close(); wr.wait(); rd.wait()
    log(f"fx: {k} frames + {nf} freeze")
    return out


def _apply(img, k, zoom, shake, flash, whip, zblur, W, H):
    z = zoom[k] if k < len(zoom) else 1.0
    sx, sy = shake[k] if k < len(shake) else (0, 0)
    out = img
    if abs(z - 1) > 1e-4 or sx or sy:
        M = np.float32([[z, 0, (1 - z) * W / 2 + sx], [0, z, (1 - z) * H / 2 + sy]])
        out = cv2.warpAffine(img, M, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)
    w = whip[k] if k < len(whip) else 0
    if abs(w) > 0.02:
        L = int(abs(w) * W * 0.06) * 2 + 1
        ker = np.zeros((1, L), np.float32); ker[0, :] = 1.0 / L
        out = cv2.filter2D(out, -1, ker)
        shift = int(w * W * 0.05)
        out = np.roll(out, shift, axis=1)
    zb = zblur[k] if k < len(zblur) else 0
    if zb > 0.02:  # radial zoom blur via averaging scaled copies
        acc = out.astype(np.float32)
        for s in (1.02, 1.045, 1.07):
            M = np.float32([[1 + (s - 1) * zb, 0, -(s - 1) * zb * W / 2], [0, 1 + (s - 1) * zb, -(s - 1) * zb * H / 2]])
            acc += cv2.warpAffine(out, M, (W, H), borderMode=cv2.BORDER_REFLECT)
        out = (acc / 4).astype(np.uint8)
    f = flash[k] if k < len(flash) else 0
    if f > 0.01:
        out = cv2.addWeighted(out, 1 - 0.85 * f, np.full_like(out, 255), 0.85 * f, 0)
    return out


# ----------------------------------------------------------------------------- 5. audio
def clip_audio(c, inf):
    """Game audio for one clip following its frame time-map (varispeed in slow-mo, tempo-kept for constant speed)."""
    src, s0 = c["src"], c["seg0"]
    n_out = int(round(inf["n"] / FPS * A.SR))
    if c.get("ramp"):
        x = A.load(src, start=c["in"] - s0 - 0.05, dur=c["out"] - c["in"] + 0.1)
        st = np.array(inf["src_times"]) - c["in"] + 0.05
        tf = np.arange(len(st)) / FPS
        to = np.arange(n_out) / A.SR
        pos = np.interp(to, tf, st) * A.SR
        y = np.stack([np.interp(pos, np.arange(len(x)), x[:, ch]) for ch in (0, 1)], 1).astype(np.float32)
        # duck the slowed parts and darken them (cinematic slow-mo)
        sp = np.gradient(pos) / 1.0
        g = np.clip(sp, 0.25, 1.0) ** 0.8
        y *= g[:, None]
        return y
    sp = c.get("speed", 1.0)
    if c.get("reverse"):
        return np.zeros((n_out, 2), np.float32)
    x = A.load(src, start=c["in"] - s0, dur=c["out"] - c["in"])
    if abs(sp - 1) > 1e-3:
        tmp_in, tmp_out = Path("/tmp/_ca_in.wav"), Path("/tmp/_ca_out.wav")
        A.save(tmp_in, x)
        chain = []
        r = sp
        while r > 2.0:
            chain.append("atempo=2.0"); r /= 2
        chain.append(f"atempo={r:.4f}")
        run(["ffmpeg", "-nostdin", "-v", "error", "-y", "-i", str(tmp_in), "-af", ",".join(chain), str(tmp_out)])
        x = A.load(tmp_out)
        x *= A.db(-2.5)  # sped-up sections sit back a little
    if len(x) < n_out:
        x = np.concatenate([x, np.zeros((n_out - len(x), 2), np.float32)])
    return x[:n_out]


def build_audio(edl, info, events, total, work, freeze=0.0, log=print):
    master = work / "master.wav"
    if master.exists():
        return master
    N = int((total + freeze) * A.SR) + A.SR
    game = np.zeros((N, 2), np.float32)
    for ci, (c, inf) in enumerate(zip(edl["clips"], info)):
        x = clip_audio(c, inf)
        # level each clip so cuts don't jump: target -22 dBFS RMS, clamp +-8 dB
        rms = float(np.sqrt((x ** 2).mean()) + 1e-9)
        g = (np.clip(-22 - 20 * np.log10(rms), -8, 8) if rms > 1e-5 else 0.0) + c.get("audio_gain", 0.0)
        x = A.fade(x * A.db(g), 0.01, 0.01)
        jc = c.get("jcut", 0.0)  # J-cut: start this clip's sound early, under the previous picture
        if jc > 0:
            pre = A.load(c["src"], start=max(0, c["in"] - c["seg0"] - jc), dur=jc) * A.db(g)
            A.place(game, A.fade(pre, jc * 0.8, 0.005), inf["T"] - jc)
        A.place(game, x, inf["T"])
    # dialogue detection on the game bus
    mask = A.speech_mask(game[: int(total * A.SR)])
    log(f"audio: speech in {mask.mean() * 100:.0f}% of timeline")
    music = np.zeros_like(game)
    for cue in edl.get("music", []):
        y, inf2 = A.music_cue(cue["file"], None, cue["start"], cue["end"],
                              anchor=(cue["anchor"][0], cue["anchor"][1]) if cue.get("anchor") else None,
                              offset=cue.get("offset", 0.0), gain_db=cue.get("gain", -6.0),
                              fade_in=cue.get("fade_in", 0.4), fade_out=cue.get("fade_out", 1.2), cache_dir=work)
        A.place(music, y, cue["start"])
        log(f"audio: music {Path(cue['file']).name} {cue['start']:.1f}-{cue['end']:.1f} offset {inf2['offset']:.2f}")
    # automation: ducking under dialogue, pre-impact dips, slow-mo dips
    pts = A.duck_points(mask, depth_db=-8.0)
    for e in events:
        if "dip" in e:
            d = e["dip"]
            pts += [(e["T"] - d - 0.08, 0.0), (e["T"] - d, -22.0), (e["T"] - 0.02, -22.0), (e["T"], 0.0)]
    # combine: duck curve and dips both applied (multiply)
    duck = A.gain_curve(len(music), A.duck_points(mask, depth_db=-8.0))
    dips = [p for e in events if "dip" in e for p in
            [(e["T"] - e["dip"] - 0.08, 0.0), (e["T"] - e["dip"], -22.0), (e["T"] - 0.03, -22.0), (e["T"] + 0.01, 0.0)]]
    dipc = A.gain_curve(len(music), sorted(dips) if dips else [])
    music *= (duck * dipc)[:, None]
    sfx = np.zeros_like(game)
    for e in events:
        if "sfx" in e:
            A.add_sfx(sfx, e["sfx"], e["T"], e.get("gain", -8.0))
    for s in edl.get("sfx", []):
        A.add_sfx(sfx, s["name"], s["T"], s.get("gain", -8.0))
    mix = game + music + sfx
    A.save(work / "mix_raw.wav", mix[: int((total + freeze) * A.SR)])
    for name, bus in (("stem_game", game), ("stem_music", music), ("stem_sfx", sfx)):
        A.save(work / f"{name}.wav", bus[: int((total + freeze) * A.SR)])
    A.loudnorm(work / "mix_raw.wav", master)
    return master


# ----------------------------------------------------------------------------- 4+6 graphics & master
GRADES = {
    # warm Vice City: lifted contrast, warm highlights / slightly teal shadows, vibrance, gentle vignette
    "vice": "eq=contrast=1.07:brightness=0.005:saturation=1.16:gamma=0.98,"
            "colorbalance=rs=-0.02:gs=0.0:bs=0.03:rh=0.045:gh=0.01:bh=-0.035,"
            "curves=all='0/0 0.06/0.04 0.5/0.52 0.94/0.97 1/1',vignette=angle=0.35",
    "neutral": "eq=contrast=1.04:saturation=1.08",
    # tactical shooters (Valorant/CS2): readability first. Mild contrast, clean whites, slightly cool
    # shadows, saturation kept near game look so enemy outlines/abilities stay true. No vignette (HUD corners).
    "tactical": "eq=contrast=1.06:saturation=1.06:gamma=0.99,"
                "colorbalance=rs=-0.01:bs=0.02:rh=0.01:bh=-0.005,"
                "curves=all='0/0 0.05/0.035 0.5/0.51 0.95/0.975 1/1'",
}


def master(edl, fx_video, audio, graphics, out, OW, OH, grade="vice", crf=17, log=print):
    vf = [f"scale={OW}:{OH}:flags=lanczos", "cas=strength=0.55", GRADES.get(grade, GRADES["neutral"]), "format=yuv420p"]
    cmd = ["ffmpeg", "-nostdin", "-v", "error", "-y", "-i", str(fx_video), "-i", str(audio)]
    for g in graphics:
        cmd += ["-i", str(g["file"])]
    chain = [f"[0:v]{','.join(vf)}[b0]"]
    last = "[b0]"
    for i, g in enumerate(graphics, 2):
        chain.append(f"[{i}:v]setpts=PTS-STARTPTS+{g['T']:.3f}/TB[g{i}]")
        chain.append(f"{last}[g{i}]overlay=eof_action=pass:format=auto[v{i}]")
        last = f"[v{i}]"
    cmd += ["-filter_complex", ";".join(chain), "-map", last, "-map", "1:a", "-c:v", "libx264", "-preset", "medium",
            "-crf", str(crf), "-profile:v", "high", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "320k", "-ar", "48000",
            "-movflags", "+faststart", "-shortest", str(out)]
    t0 = time.time()
    run(cmd)
    log(f"master: {out} in {time.time() - t0:.0f}s")
    return out


def render(edl, work, out, log=print):
    work = Path(work); work.mkdir(parents=True, exist_ok=True)
    W, H = edl.get("work_res", [1280, 720])
    OW, OH = edl.get("out_res", [2560, 1440])
    for i, c in enumerate(edl["clips"]):
        render_clip(c, i, work, W, H, log)
    info, events, total = build_map(edl)
    (work / "timemap.json").write_text(json.dumps({"total": total, "events": events,
                                                   "clips": [{"T": i["T"], "n": i["n"]} for i in info]}, indent=1, default=float))
    tl = work / "timeline.mp4"
    if not tl.exists():
        (work / "list.txt").write_text("".join(f"file '{work / f'clip_{i:03d}.mp4'}'\n" for i in range(len(edl["clips"]))))
        run(["ffmpeg", "-nostdin", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", str(work / "list.txt"),
             "-c", "copy", str(tl)])
    freeze = edl.get("freeze", 0.0)
    fxv = fx_pass(edl, info, events, tl, work / "fx.mp4", W, H, freeze, log)
    audio = build_audio(edl, info, events, total, work, freeze, log)
    gfx = edl.get("_graphics_files", [])
    return master(edl, fxv, audio, gfx, out, OW, OH, edl.get("grade", "vice"), log=log), info, events, total


def master_vertical(fx_video, audio, graphics, out, grade="vice", crop=(160, 0, 960, 720), crf=17, log=print, tag=None, accent="0xFF3D8B"):
    """Shorts 1080x1920: sharp 4:3 gameplay band in the middle over a blurred, darkened fill of the same frame."""
    x, y, w, h = crop
    fh = int(round(1080 * h / w / 2)) * 2
    top = (1920 - fh) // 2
    g = GRADES.get(grade, GRADES["neutral"])
    chain = [f"[0:v]split[a][b]",
             f"[a]scale=-2:1920:flags=bilinear,crop=1080:1920,boxblur=28:3,eq=brightness=-0.16:saturation=0.75[bg]",
             f"[b]crop={w}:{h}:{x}:{y},scale=1080:{fh}:flags=lanczos,cas=strength=0.6,{g}[fg]",
             f"[bg][fg]overlay=0:{top},format=yuv420p" + (
                 f",drawbox=x=(iw-620)/2:y={top + fh + 120}:w=620:h=6:color={accent}@0.9:t=fill,"
                 f"drawtext=fontfile={REPO_FONTS}/SairaCondensed-Bold.ttf:text='{tag}':fontsize=44:fontcolor=0xFFF4E6:"
                 f"x=(w-tw)/2:y={top + fh + 150}:shadowcolor=black@0.6:shadowx=0:shadowy=3" if tag else "") + "[b0]"]
    cmd = ["ffmpeg", "-nostdin", "-v", "error", "-y", "-i", str(fx_video), "-i", str(audio)]
    for gf in graphics:
        cmd += ["-i", str(gf["file"])]
    last = "[b0]"
    for i, gf in enumerate(graphics, 2):
        chain.append(f"[{i}:v]setpts=PTS-STARTPTS+{gf['T']:.3f}/TB[g{i}]")
        chain.append(f"{last}[g{i}]overlay=eof_action=pass:format=auto[v{i}]")
        last = f"[v{i}]"
    cmd += ["-filter_complex", ";".join(chain), "-map", last, "-map", "1:a", "-c:v", "libx264", "-preset", "medium", "-crf", str(crf),
            "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "320k", "-ar", "48000", "-movflags", "+faststart", "-shortest", str(out)]
    run(cmd)
    log(f"master_vertical: {out}")
    return out
