"""v2 rendering: clean story cuts and full-screen Shorts.

Long video: video pieces are hard-cut (no text, no effects); the audio is built as ONE continuous
track where every join is an equal-power crossfade, so game sound never jumps or clicks.
Shorts: full-height 9:16 crop that follows the subject (optional pan), small optional caption.
"""
import os
import subprocess
from fractions import Fraction
from pathlib import Path

from .probe import base_video_filters
from .util import REPO, run

X264 = ["-c:v", "libx264", "-preset", "veryfast", "-crf", "18", "-profile:v", "high",
        "-pix_fmt", "yuv420p", "-color_primaries", "bt709", "-color_trc", "bt709", "-colorspace", "bt709"]
LOUD = "I=-14:TP=-1.0:LRA=11"
CAPTION_FONT = Path(os.environ.get("HL_CAPTION_FONT", "/usr/share/fonts/truetype/lato/Lato-Black.ttf"))
if not CAPTION_FONT.exists():
    CAPTION_FONT = REPO / "assets" / "fonts" / "Poppins-Bold.ttf"


def snap(t, fps):
    """Round a time to the nearest frame so video and audio lengths match exactly."""
    f = float(fps)
    return round(round(t * f) / f, 6)


def _fps(info):
    return Fraction(info["out_fps"])


# ---------------- long video ----------------

def video_piece(src, info, seg, out, fade_in=0.0, fade_out=0.0):
    dur = seg["end"] - seg["start"]
    vf = base_video_filters(info)
    if fade_in:
        vf.append(f"fade=t=in:st=0:d={fade_in}")
    if fade_out:
        vf.append(f"fade=t=out:st={max(0, dur - fade_out):.3f}:d={fade_out}")
    gop = str(int(round(float(_fps(info)) * 2)))
    run(["ffmpeg", "-v", "error", "-y", "-ss", f"{seg['start']:.3f}", "-i", src, "-t", f"{dur:.3f}",
         "-map", "0:v:0", "-an", "-vf", ",".join(vf), *X264, "-maxrate", "16M", "-bufsize", "32M",
         "-g", gop, "-video_track_timescale", "90000", out])


def audio_track(src, segs, out_wav, workdir, xfade=0.4, fade_in=0.3, fade_out=1.2):
    """One audio track; each join is an equal-power crossfade centred on the video cut."""
    h = xfade / 2
    parts = []
    n = len(segs)
    for i, s in enumerate(segs):
        a = s["start"] - (h if i > 0 else 0)
        b = s["end"] + (h if i < n - 1 else 0)
        p = Path(workdir) / f"a_{i:03d}.wav"
        run(["ffmpeg", "-v", "error", "-y", "-ss", f"{a:.3f}", "-i", src, "-t", f"{b - a:.3f}",
             "-vn", "-ac", "2", "-ar", "48000", "-c:a", "pcm_s16le", p])
        parts.append(p)
    if n == 1:
        chain, last = "[0:a]anull[x0]", "x0"
    else:
        steps, last = [], "0:a"
        for i in range(1, n):
            lab = f"x{i}"
            steps.append(f"[{last}][{i}:a]acrossfade=d={xfade}:c1=qsin:c2=qsin[{lab}]")
            last = lab
        chain = ";".join(steps)
    total = sum(s["end"] - s["start"] for s in segs)
    chain += f";[{last}]afade=t=in:st=0:d={fade_in},afade=t=out:st={max(0, total - fade_out):.3f}:d={fade_out}[out]"
    cmd = ["ffmpeg", "-v", "error", "-y"]
    for p in parts:
        cmd += ["-i", p]
    run(cmd + ["-filter_complex", chain, "-map", "[out]", "-c:a", "pcm_s16le", out_wav])
    for p in parts:
        p.unlink()
    return total


def loudnorm_wav(in_wav, out_wav):
    import json
    import re
    r = run(["ffmpeg", "-hide_banner", "-i", in_wav, "-af", f"loudnorm={LOUD}:print_format=json", "-f", "null", "-"])
    m = json.loads(re.search(r"\{[^{}]*\"input_i\"[^{}]*\}", r.stderr, re.S).group(0))
    af = (f"loudnorm={LOUD}:measured_I={m['input_i']}:measured_TP={m['input_tp']}:measured_LRA={m['input_lra']}:"
          f"measured_thresh={m['input_thresh']}:offset={m['target_offset']}:linear=true,aresample=48000,alimiter=limit=0.7:attack=3:release=60:level=false,aformat=channel_layouts=stereo")
    run(["ffmpeg", "-v", "error", "-y", "-i", in_wav, "-af", af, "-c:a", "pcm_s16le", out_wav])


def story_render(src, info, segs, out_mp4, workdir, xfade=0.4):
    """Render a story cut. segs: [{start, end}] in stream seconds, in playback order."""
    workdir = Path(workdir)
    workdir.mkdir(parents=True, exist_ok=True)
    fps = _fps(info)
    segs = [{"start": snap(s["start"], fps), "end": snap(s["end"], fps)} for s in segs]
    files = []
    for i, s in enumerate(segs):
        p = workdir / f"v_{i:03d}.mp4"
        if not p.exists():
            video_piece(src, info, s, p, fade_in=0.5 if i == 0 else 0, fade_out=1.2 if i == len(segs) - 1 else 0)
        files.append(p)
    lst = workdir / "v_list.txt"
    lst.write_text("".join(f"file '{p}'\n" for p in files))
    vid = workdir / "video.mp4"
    run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", lst, "-c", "copy", vid])
    raw = workdir / "audio_raw.wav"
    audio_track(src, segs, raw, workdir, xfade=xfade)
    norm = workdir / "audio.wav"
    loudnorm_wav(raw, norm)
    run(["ffmpeg", "-v", "error", "-y", "-i", vid, "-i", norm, "-map", "0:v", "-map", "1:a", "-c:v", "copy",
         "-c:a", "aac", "-b:a", "320k", "-ar", "48000", "-shortest", "-movflags", "+faststart", out_mp4])
    return out_mp4


# ---------------- Shorts ----------------

def _esc(s):
    return (s.replace("\\", "\\\\").replace(":", "\\:").replace("'", "’").replace("%", "\\%").replace(",", "\\,"))


def short_crop(src, info, short, out_mp4):
    """Full-screen 9:16 Short. short: start, end, cx (0-1 subject centre), optional cx_end (pan),
    optional caption (<=5 words, shown for the first 2.5 s)."""
    dur = short["end"] - short["start"]
    W, H = info["width"], info["height"]
    cw = int(round(H * 9 / 16 / 2) * 2)
    cx0 = float(short.get("cx", 0.5))
    cx1 = float(short.get("cx_end", cx0))
    xexpr = f"clip(({cx0}+({cx1}-{cx0})*t/{dur:.3f})*iw-ow/2\\,0\\,iw-ow)"
    pre = base_video_filters({**info, "height": 0})[:-1]  # tonemap (if HDR) + fps; no downscale before crop
    vf = pre + [f"crop={cw}:{H}:{xexpr}:0", "scale=1080:1920:flags=lanczos", "unsharp=5:5:0.6:5:5:0",
                "format=yuv420p"]
    cap = (short.get("caption") or "").strip()
    if cap:
        vf.append(f"drawtext=fontfile='{str(CAPTION_FONT)}':text='{_esc(cap)}':fontsize=76:fontcolor=white:"
                  f"borderw=7:bordercolor=black@0.9:shadowcolor=black@0.5:shadowx=0:shadowy=6:"
                  f"x=(w-text_w)/2:y=h*0.18:alpha='if(lt(t,2.2),1,max(0,1-(t-2.2)/0.3))':enable='lt(t,2.5)'")
    af = f"aresample=48000,afade=t=in:st=0:d=0.05,afade=t=out:st={max(0, dur - 0.4):.2f}:d=0.4,loudnorm={LOUD},aresample=48000,aformat=channel_layouts=stereo"
    run(["ffmpeg", "-v", "error", "-y", "-ss", f"{short['start']:.3f}", "-i", src, "-t", f"{dur:.3f}",
         "-map", "0:v:0", "-map", "0:a:0?", "-vf", ",".join(vf), "-af", af, *X264, "-maxrate", "20M",
         "-bufsize", "40M", "-c:a", "aac", "-b:a", "320k", "-ar", "48000", "-movflags", "+faststart", out_mp4])
    return out_mp4
