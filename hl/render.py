"""FFmpeg rendering: review sheets, long-video segments, concat + loudness, vertical Shorts."""
import json
import re
import textwrap
from fractions import Fraction

from .probe import base_video_filters
from .util import FONT, fmt_ts, run

X264 = ["-c:v", "libx264", "-preset", "veryfast", "-crf", "19", "-profile:v", "high",
        "-pix_fmt", "yuv420p", "-color_primaries", "bt709", "-color_trc", "bt709", "-colorspace", "bt709"]
AUDIO = ["-c:a", "aac", "-b:a", "320k", "-ar", "48000", "-ac", "2"]
LOUD = "I=-14:TP=-1.0:LRA=11"


def _esc(s):
    """Escape text for ffmpeg drawtext text='...'."""
    return (s.replace("\\", "\\\\").replace(":", "\\:").replace("'", "’")
             .replace("%", "\\%").replace(",", "\\,"))


def _font():
    return str(FONT).replace(":", "\\:")


def encode_estimate(seconds, fps, vertical=False):
    """Rough wall-clock estimate (s) for a 4-core machine; used only to respect time budgets."""
    return seconds * fps / (28 if vertical else 40) + 6


# ---------- review ----------

def review_sheet(src, cand, out_jpg):
    """6 stills across the clip in a 3x2 grid, labelled with stream timestamps."""
    s, e = cand["start"], cand["end"]
    times = [s + (e - s) * f for f in (0.05, 0.25, 0.45, 0.6, 0.75, 0.95)]
    cmd = ["ffmpeg", "-v", "error", "-y"]
    for tt in times:
        cmd += ["-ss", f"{tt:.2f}", "-i", src]
    parts = []
    for i, tt in enumerate(times):
        lab = _esc(fmt_ts(tt, True))
        parts.append(f"[{i}:v]scale=384:216,setsar=1,trim=end_frame=1,setpts=PTS-STARTPTS,"
                     f"drawtext=fontfile='{_font()}':text='{lab}':fontsize=18:fontcolor=white:"
                     f"box=1:boxcolor=black@0.6:x=6:y=6[v{i}]")
    ins = "".join(f"[v{i}]" for i in range(6))
    layout = "0_0|384_0|768_0|0_216|384_216|768_216"
    title = _esc(f"{cand['id']}  rank {cand['rank']}  score {cand['score']}  "
                 f"{fmt_ts(s, True)}-{fmt_ts(e, True)} ({e - s:.0f}s)")
    fc = ";".join(parts) + f";{ins}xstack=inputs=6:layout={layout},pad=1152:470:0:38:color=0x111111," \
        f"drawtext=fontfile='{_font()}':text='{title}':fontsize=22:fontcolor=white:x=10:y=8[out]"
    run(cmd + ["-filter_complex", fc, "-map", "[out]", "-frames:v", "1", "-q:v", "4", out_jpg])


# ---------- long video ----------

def render_segment(src, info, seg, out_mp4):
    """One piece of the long video. Every piece uses identical encode params so they concat losslessly."""
    dur = seg["end"] - seg["start"]
    vf = base_video_filters(info)
    af = ["aresample=48000"]
    fi = 0.12
    if seg.get("kind") == "endcard":
        vf.append("gblur=sigma=18,eq=brightness=-0.22")
    if seg.get("fade_video"):
        vf.append("fade=t=in:st=0:d=0.25")
        vf.append(f"fade=t=out:st={max(0, dur - 0.25):.2f}:d=0.25")
    af.append(f"afade=t=in:st=0:d={fi}")
    af.append(f"afade=t=out:st={max(0, dur - fi):.2f}:d={fi}")
    if seg.get("kind") == "endcard":
        vf.append(_dt(seg.get("text_main", "Thanks for watching"), 78, "(h/2)-120"))
        vf.append(_dt(seg.get("text_sub", "More highlights on the channel"), 46, "(h/2)-20"))
        af.append("volume=0.35")
        af.append(f"afade=t=out:st={max(0, dur - 2):.2f}:d=2")
    if seg.get("lower_third"):
        lt = _esc(seg["lower_third"])
        vf.append(f"drawtext=fontfile='{_font()}':text='{lt}':fontsize=42:fontcolor=white:"
                  f"box=1:boxcolor=black@0.55:boxborderw=18:x=60:y=h-170:enable='between(t,0.4,3.6)'")
    if seg.get("overlay_text"):
        vf.append(_dt(seg["overlay_text"], 64, "110", enable="between(t,0,3.5)"))
    gop = ["-g", str(int(round(float(Fraction(info["out_fps"])) * 2)))]
    run(["ffmpeg", "-v", "error", "-y", "-ss", f"{seg['start']:.3f}", "-i", src, "-t", f"{dur:.3f}",
         "-map", "0:v:0", "-map", "0:a:0?", "-vf", ",".join(vf), "-af", ",".join(af),
         *X264, "-maxrate", "16M", "-bufsize", "32M", *gop, *AUDIO, "-video_track_timescale", "90000",
         out_mp4])


def _dt(text, size, y, enable=None):
    en = f":enable='{enable}'" if enable else ""
    return (f"drawtext=fontfile='{_font()}':text='{_esc(text)}':fontsize={size}:fontcolor=white:"
            f"borderw=5:bordercolor=black:x=(w-text_w)/2:y={y}{en}")


def concat(seg_files, out_mp4, list_txt):
    with open(list_txt, "w") as f:
        for p in seg_files:
            f.write("file '" + str(p).replace("'", "'\\''") + "'\n")
    run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", list_txt, "-c", "copy", out_mp4])


def loudness_measure(src):
    r = run(["ffmpeg", "-hide_banner", "-i", src, "-vn", "-af", f"loudnorm={LOUD}:print_format=json",
             "-f", "null", "-"])
    m = re.search(r"\{[^{}]*\"input_i\"[^{}]*\}", r.stderr, re.S)
    return json.loads(m.group(0))


def loudness_apply(src, measured, out_mp4):
    m = measured
    af = (f"loudnorm={LOUD}:measured_I={m['input_i']}:measured_TP={m['input_tp']}:"
          f"measured_LRA={m['input_lra']}:measured_thresh={m['input_thresh']}:"
          f"offset={m['target_offset']}:linear=true,aresample=48000")
    run(["ffmpeg", "-v", "error", "-y", "-i", src, "-map", "0:v:0", "-map", "0:a:0", "-c:v", "copy",
         "-af", af, *AUDIO, "-movflags", "+faststart", out_mp4])


def duration_of(path):
    r = run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", path])
    return float(r.stdout.strip())


# ---------- Shorts ----------

def _hook_lines(text, width=16):
    """Wrap hook text into <=3 lines of similar length (no lonely last word)."""
    text = (text or "").strip().upper()
    if not text:
        return []
    lines = textwrap.wrap(text, width)
    n = len(lines)
    if n > 1:
        for w in range(-(-len(text) // n), width + 1):  # narrowest width that still fits in n lines
            cand = textwrap.wrap(text, w)
            if len(cand) == n:
                lines = cand
                break
    return lines[:3]


def render_short(src, info, short, out_mp4):
    dur = short["end"] - short["start"]
    pre = ",".join(base_video_filters(info)[:-1])  # tonemap/scale/fps, keep format for later
    pre = pre + "," if pre else ""
    zoom = float(short.get("zoom") or 1.3)
    fw = int(round(1080 * zoom / 2) * 2)
    if short.get("layout") == "center":
        fg_chain = "[b]scale=-2:1920:flags=lanczos,crop=1080:1920[fg]"
        ov = "[bg][fg]overlay=0:0"
        fy = 0
    else:
        fg_chain = f"[b]scale={fw}:-2:flags=lanczos,crop=1080:ih[fg]"
        ov = "[bg][fg]overlay=(W-w)/2:(H-h)/2+60"
        fy = 1
    fc = (f"[0:v]{pre}split=2[a][b];"
          "[a]scale=270:480:force_original_aspect_ratio=increase,crop=270:480,boxblur=12:3,"
          "scale=1080:1920,eq=brightness=-0.14:saturation=1.15[bg];"
          f"{fg_chain};{ov},format=yuv420p")
    # Hook text: top-centre, inside the Shorts safe area (clear of top icons and bottom UI)
    lines = _hook_lines(short.get("hook"))
    y0 = 300 if fy else 260
    for i, ln in enumerate(lines):
        fc += "," + _dt(ln, 84, str(y0 + i * 100)).replace("borderw=5", "borderw=8")
    fc += "[v]"
    af = (f"aresample=48000,afade=t=in:st=0:d=0.08,afade=t=out:st={max(0, dur - 0.35):.2f}:d=0.35,"
          f"loudnorm={LOUD}")
    run(["ffmpeg", "-v", "error", "-y", "-ss", f"{short['start']:.3f}", "-i", src, "-t", f"{dur:.3f}",
         "-filter_complex", fc, "-map", "[v]", "-map", "0:a:0?", "-af", af,
         *X264, "-maxrate", "20M", "-bufsize", "40M", *AUDIO, "-movflags", "+faststart", out_mp4])
