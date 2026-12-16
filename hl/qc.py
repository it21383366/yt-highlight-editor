"""Automatic technical QC on a RENDERED file (not on the plan).

Checks: container/codec/resolution/fps, duration vs EDL, A/V duration match, integrated loudness and
true peak, black frames, frozen frames, long silences. Produces a JSON report with timestamps and a
pass/fail list of mandatory checks. Also writes contact sheets for the independent reviewer.
"""
import json
import re
import subprocess
from pathlib import Path

from .util import run


def probe(path):
    r = run(["ffprobe", "-v", "error", "-print_format", "json", "-show_streams", "-show_format", path])
    return json.loads(r.stdout)


def _ffmpeg_detect(path, vf=None, af=None):
    cmd = ["ffmpeg", "-hide_banner", "-nostdin", "-i", path]
    cmd += ["-vf", vf] if vf else ["-vn"]
    cmd += ["-af", af] if af else ["-an"]
    cmd += ["-f", "null", "-"]
    return subprocess.run(cmd, capture_output=True, text=True).stderr


def loudness(path):
    err = _ffmpeg_detect(path, af="ebur128=peak=true")
    I = re.findall(r"I:\s+(-?[\d.]+) LUFS", err)
    tp = re.findall(r"Peak:\s+(-?[\d.]+) dBFS", err)
    return (float(I[-1]) if I else None, float(tp[-1]) if tp else None)


def run_qc(path, expected_duration=None, vertical=False):
    rep = {"file": str(path), "issues": [], "mandatory_fail": []}
    j = probe(path)
    v = next(s for s in j["streams"] if s["codec_type"] == "video")
    a = next((s for s in j["streams"] if s["codec_type"] == "audio"), None)
    dur = float(j["format"]["duration"])
    rep.update({"duration": round(dur, 2), "video": f"{v['codec_name']} {v.get('profile')} {v['width']}x{v['height']} {v['r_frame_rate']} {v.get('pix_fmt')}",
                "audio": f"{a['codec_name']} {a['sample_rate']}Hz {a['channels']}ch" if a else None})
    if a is None:
        rep["mandatory_fail"].append("no audio stream")
    if v["codec_name"] != "h264" or v.get("pix_fmt") != "yuv420p":
        rep["mandatory_fail"].append("video not H.264 yuv420p")
    want = (1080, 1920) if vertical else None
    if want and (v["width"], v["height"]) != want:
        rep["mandatory_fail"].append(f"Shorts must be 1080x1920, got {v['width']}x{v['height']}")
    if vertical and dur >= 60:
        rep["mandatory_fail"].append(f"Short is {dur:.1f}s (>= 60 s)")
    if expected_duration and abs(dur - expected_duration) > 1.0:
        rep["issues"].append(f"duration {dur:.1f}s differs from plan {expected_duration:.1f}s")
    if a:
        ad = float(a.get("duration", dur))
        vd = float(v.get("duration", dur))
        if abs(ad - vd) > 0.15:
            rep["mandatory_fail"].append(f"audio/video length mismatch {ad:.2f} vs {vd:.2f}")
    I, tp = loudness(path)
    rep["loudness_lufs"], rep["true_peak_dbfs"] = I, tp
    if I is not None and not (-16.5 <= I <= -12.5):
        rep["issues"].append(f"integrated loudness {I} LUFS outside -16.5..-12.5")
    if tp is not None and tp > -0.5:
        rep["issues"].append(f"true peak {tp} dBFS (> -0.5)")
    err = _ffmpeg_detect(path, vf="blackdetect=d=0.6:pix_th=0.06,freezedetect=n=0.002:d=2.5")
    blacks = re.findall(r"black_start:([\d.]+) black_end:([\d.]+)", err)
    freezes = re.findall(r"freeze_start: ([\d.]+).*?freeze_end: ([\d.]+)", err, re.S)
    rep["black"] = [(float(s), float(e)) for s, e in blacks]
    rep["frozen"] = [(float(s), float(e)) for s, e in freezes]
    for s, e in rep["black"]:
        if s > 1.0 and e < dur - 2.0:
            rep["issues"].append(f"black frames {s:.1f}-{e:.1f}s")
    for s, e in rep["frozen"]:
        rep["issues"].append(f"frozen picture {s:.1f}-{e:.1f}s (ok only if it is a planned freeze frame)")
    err = _ffmpeg_detect(path, af="silencedetect=n=-45dB:d=2.0")
    sil = re.findall(r"silence_start: ([\d.]+)[\s\S]*?silence_end: ([\d.]+)", err)
    rep["silence"] = [(float(s), float(e)) for s, e in sil]
    for s, e in rep["silence"]:
        rep["issues"].append(f"silence {s:.1f}-{e:.1f}s")
    rep["pass"] = not rep["mandatory_fail"]
    return rep


def contact_sheets(path, out_dir, every=4.0, cols=6, rows=5, width=320):
    """Frame grids of the FINAL render for the independent reviewer."""
    out_dir = Path(out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    per = cols * rows
    vf = (f"fps=1/{every},scale={width}:-2,drawtext=fontfile=/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf:"
          f"text='%{{pts\\:hms}}':x=4:y=4:fontsize=14:fontcolor=yellow:box=1:boxcolor=black@0.6,tile={cols}x{rows}")
    run(["ffmpeg", "-v", "error", "-y", "-i", path, "-vf", vf, "-q:v", "4", str(out_dir / "sheet_%03d.jpg")])
    return sorted(out_dir.glob("sheet_*.jpg"))
