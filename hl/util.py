"""Shared helpers: paths, subprocess, JSON, timing."""
import json
import os
import re
import subprocess
import time
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
# Media lives next to the repo by default:  <Stream Highlights>/highlight-editor (this repo)
MEDIA_ROOT = Path(os.environ.get("HL_MEDIA_ROOT", REPO.parent))
RAW_DIR = MEDIA_ROOT / "1_Raw Streams"
LONG_DIR = MEDIA_ROOT / "2_Long Videos"
SHORTS_DIR = MEDIA_ROOT / "3_Shorts"
WORK_DIR = MEDIA_ROOT / "4_Review"
FONT = REPO / "assets" / "fonts" / "Poppins-Bold.ttf"
PROFILES = REPO / "config" / "profiles.json"
SETTINGS = REPO / "config" / "settings.json"
HISTORY = REPO / "history"


def run(cmd, binary=False, check=True):
    r = subprocess.run([str(c) for c in cmd], capture_output=True, text=not binary)
    if check and r.returncode != 0:
        err = r.stderr if not binary else r.stderr.decode("utf-8", "replace")
        raise RuntimeError(f"command failed ({r.returncode}): {' '.join(map(str, cmd))[:600]}\n{err[-2500:]}")
    return r


def load_json(p, default=None):
    p = Path(p)
    if not p.exists():
        return default
    with open(p) as f:
        return json.load(f)


def save_json(p, obj):
    p = Path(p)
    p.parent.mkdir(parents=True, exist_ok=True)
    tmp = p.with_suffix(p.suffix + ".tmp")
    with open(tmp, "w") as f:
        json.dump(obj, f, indent=2, default=_np)
    os.replace(tmp, p)


def _np(o):
    """numpy scalars -> plain Python for JSON."""
    if hasattr(o, "item"):
        return o.item()
    raise TypeError(f"not JSON serializable: {type(o)}")


def fmt_ts(sec, always_hours=False):
    sec = max(0, int(round(sec)))
    h, rem = divmod(sec, 3600)
    m, s = divmod(rem, 60)
    if h or always_hours:
        return f"{h}:{m:02d}:{s:02d}"
    return f"{m}:{s:02d}"


def safe_name(s):
    s = re.sub(r"[^\w\- ]+", "", s, flags=re.UNICODE).strip()
    return re.sub(r"\s+", " ", s)[:80] or "stream"


class Budget:
    """Time budget so each call finishes inside a host's per-command limit."""

    def __init__(self, seconds):
        self.deadline = time.time() + seconds if seconds else None

    def left(self):
        return float("inf") if self.deadline is None else self.deadline - time.time()

    def allows(self, estimate):
        return self.left() > estimate


def settings():
    return load_json(SETTINGS, {})


def load_profile(game):
    data = load_json(PROFILES)
    key = (game or "default").lower().strip()
    key = data.get("aliases", {}).get(key, key)
    base = dict(data["profiles"]["default"])
    over = data["profiles"].get(key, {})
    merged = {**base, **over}
    merged["weights"] = {**base["weights"], **over.get("weights", {})}
    merged["dead"] = {**base["dead"], **over.get("dead", {})}
    merged["profile_key"] = key if key in data["profiles"] else "default"
    return merged
