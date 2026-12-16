"""Read source video properties with ffprobe."""
import json
from fractions import Fraction

from .util import run

HDR_TRC = {"smpte2084", "arib-std-b67"}


def _fps(s):
    try:
        f = Fraction(s)
        return f if f > 0 else None
    except (ValueError, ZeroDivisionError):
        return None


def probe(path):
    r = run(["ffprobe", "-v", "error", "-print_format", "json", "-show_format", "-show_streams", path])
    j = json.loads(r.stdout)
    v = next(s for s in j["streams"] if s["codec_type"] == "video")
    a = next((s for s in j["streams"] if s["codec_type"] == "audio"), None)
    fps = _fps(v.get("avg_frame_rate", "0/0")) or _fps(v.get("r_frame_rate", "0/0")) or Fraction(30)
    # Output frame rate: keep source, cap at 60, snap near-standard rates.
    if fps > 61:
        out = Fraction(60)
    else:
        out = fps.limit_denominator(1001)
    return {
        "duration": float(j["format"]["duration"]),
        "width": int(v["width"]),
        "height": int(v["height"]),
        "fps": float(fps),
        "out_fps": f"{out.numerator}/{out.denominator}",
        "vcodec": v.get("codec_name"),
        "pix_fmt": v.get("pix_fmt"),
        "hdr": v.get("color_transfer") in HDR_TRC,
        "has_audio": a is not None,
        "size_bytes": int(j["format"].get("size", 0)),
    }


def base_video_filters(info, target_h=1080):
    """Tonemap HDR to SDR BT.709, downscale anything above 1080p, constant frame rate."""
    f = []
    if info.get("hdr"):
        f.append("zscale=t=linear:npl=100,format=gbrpf32le,zscale=p=bt709,"
                 "tonemap=hable:desat=0,zscale=t=bt709:m=bt709:r=tv")
    if info["height"] > target_h:
        f.append(f"scale=-2:{target_h}:flags=lanczos")
    f.append(f"fps={info['out_fps']}")
    f.append("format=yuv420p")
    return f
