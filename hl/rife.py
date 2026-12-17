"""AI slow motion and speed ramps with RIFE (v4.26, ONNX) — replaces ffmpeg minterpolate.

Why: minterpolate (block motion compensation) warps and smears game footage. RIFE is a neural frame
interpolator; on GTA VI test frames it reconstructed the real in-between frame at 33-36 dB PSNR
vs 30 dB for frame blending (see docs/premium/07_PREMIUM_TITLES_AND_SLOWMO.md).

Model: models/rife/rife_v4.26.onnx (MIT, hzwer/Practical-RIFE; ONNX export from
github.com/Austat/ComfyUI-RIFE-ONNX). Inputs img0/img1 float32 RGB 0..1 NCHW, timestep [N].

Usage (python):
    from hl import rife
    rife.retime(src, start=534.0, end=546.5, out="ramp.mp4",
                keys=[(0.0, 1.0), (5.2, 1.0), (6.0, 0.25), (7.4, 0.25), (8.2, 1.0)],
                width=1920, height=1080)
`keys` are (seconds-from-start, speed) points; speed is eased (smoothstep) between points, so the
ramp glides in and out like a time-remap curve in After Effects/Resolve.

Resumable: frames are written to <out>.frames/NNNNNN.jpg and skipped if present; call again with
the same arguments after a timeout (the Mac VM caps commands at ~180 s; pass budget=150).
"""
import json
import math
import os
import shutil
import subprocess
import time
from pathlib import Path

import numpy as np

REPO = Path(__file__).resolve().parent.parent
MODEL = REPO / "models" / "rife" / "rife_v4.26.onnx"
_SESS = None


def session(threads=None):
    global _SESS
    if _SESS is None:
        import onnxruntime as ort
        so = ort.SessionOptions()
        so.intra_op_num_threads = threads or os.cpu_count() or 2
        so.graph_optimization_level = ort.GraphOptimizationLevel.ORT_ENABLE_ALL
        # CPU is faster than CoreML for this graph on Apple Silicon (measured M5: 0.32 vs 0.87 s/frame at 720p,
        # CoreML only takes 323/515 nodes). Opt in to CoreML with HL_COREML=1.
        want = ("CoreMLExecutionProvider", "CPUExecutionProvider") if os.environ.get("HL_COREML") == "1" else ("CPUExecutionProvider",)
        prov = [p for p in want if p in ort.get_available_providers()]
        _SESS = ort.InferenceSession(str(MODEL), so, providers=prov)
    return _SESS


def interpolate(a, b, t):
    """a, b: HxWx3 float32 RGB 0..1; t in (0,1). Returns HxWx3 float32."""
    H, W = a.shape[:2]
    ph, pw = (64 - H % 64) % 64, (64 - W % 64) % 64

    def prep(x):
        return np.ascontiguousarray(np.pad(x, ((0, ph), (0, pw), (0, 0)), mode="edge").transpose(2, 0, 1)[None])

    out = session().run(None, {"img0": prep(a), "img1": prep(b), "timestep": np.array([t], np.float32)})[0]
    return np.clip(out[0].transpose(1, 2, 0)[:H, :W], 0, 1)


def speed_at(x, keys):
    """Eased speed at x seconds (source-relative) from (time, speed) keys."""
    if x <= keys[0][0]:
        return keys[0][1]
    for (t0, s0), (t1, s1) in zip(keys, keys[1:]):
        if x <= t1:
            u = (x - t0) / max(t1 - t0, 1e-9)
            u = u * u * (3 - 2 * u)  # smoothstep ease-in-out
            return s0 + (s1 - s0) * u
    return keys[-1][1]


def output_timeline(dur, keys, fps):
    """Source positions (seconds) for each output frame, integrating the speed curve."""
    pos, out, dt = 0.0, [], 1.0 / fps
    while pos < dur - 1e-6:
        out.append(pos)
        # midpoint integration over one output frame
        s = speed_at(pos + 0.5 * dt * speed_at(pos, keys), keys)
        pos += dt * s
    return out


def _read_frames(src, start, end, w, h, fps, pre=None):
    cmd = ["ffmpeg", "-nostdin", "-v", "error", "-ss", f"{start:.3f}", "-i", str(src), "-t", f"{end - start:.3f}",
           "-vf", (pre + "," if pre else "") + f"fps={fps},scale={w}:{h}:flags=lanczos,format=rgb24", "-f", "rawvideo", "-"]
    raw = subprocess.run(cmd, capture_output=True, check=True).stdout
    n = len(raw) // (w * h * 3)
    return np.frombuffer(raw[: n * w * h * 3], np.uint8).reshape(n, h, w, 3)


def retime(src, start, end, out, keys, width=1920, height=1080, fps=30, budget=None,
           shutter=0.5, quality=18, keep_frames=False, log=print, pre=None):
    """Render [start,end] of src through an eased speed curve with RIFE in-betweens.

    shutter: 0 = crisp frames; 0.5 = 180-degree shutter (blend 2 interpolated sub-samples across half
             the frame interval) for natural motion blur on fast and slow segments alike.
    Returns 'DONE' or 'CONTINUE' (budget hit; call again).
    """
    t_begin = time.time()
    out = Path(out)
    work = Path(str(out) + ".frames")
    work.mkdir(parents=True, exist_ok=True)
    meta = json.loads(json.dumps({"src": str(src), "start": start, "end": end, "keys": keys, "w": width, "h": height, "fps": fps, "shutter": shutter, "pre": pre}))
    mf = work / "meta.json"
    if mf.exists() and json.loads(mf.read_text()) != meta:
        shutil.rmtree(work); work.mkdir(parents=True)
    mf.write_text(json.dumps(meta))

    frames = _read_frames(src, start, end, width, height, fps, pre)
    nsrc = len(frames)
    times = output_timeline(nsrc / fps, keys, fps)
    cache = {}

    def src_frame(i):
        i = min(max(i, 0), nsrc - 1)
        return frames[i].astype(np.float32) / 255.0

    def sample(p):  # p = fractional source frame index
        i0 = int(math.floor(p)); f = p - i0
        if f < 0.02 or i0 + 1 >= nsrc:
            return src_frame(i0)
        if f > 0.98:
            return src_frame(i0 + 1)
        key = (i0, round(f, 3))
        if key not in cache:
            cache[key] = interpolate(src_frame(i0), src_frame(i0 + 1), f)
            if len(cache) > 48:
                cache.pop(next(iter(cache)))
        return cache[key]

    import cv2
    done = 0
    for k, s in enumerate(times):
        fp = work / f"{k:06d}.jpg"
        if fp.exists():
            continue
        p = s * fps
        if shutter > 0:
            spd = speed_at(s, keys)
            # real footage already carries its own motion blur at ~1x; slow-mo frames are synthesised
            # crisp (RIFE), fast-forward frames get extra blur so they don't strobe.
            span = shutter * spd if spd > 1.2 else 0.0
            if span < 0.15:
                img = sample(p)
            else:
                n = 2 if span < 1.5 else min(6, int(math.ceil(span)) + 1)
                img = np.mean([sample(p + span * (j / (n - 1) - 0.5)) for j in range(n)], axis=0)
        else:
            img = sample(p)
        cv2.imwrite(str(fp), cv2.cvtColor((img * 255 + 0.5).astype(np.uint8), cv2.COLOR_RGB2BGR), [cv2.IMWRITE_JPEG_QUALITY, 96])
        done += 1
        if budget and time.time() - t_begin > budget:
            log(f"rife: {k + 1}/{len(times)} frames, CONTINUE")
            return "CONTINUE"
    subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-y", "-framerate", str(fps), "-i", str(work / "%06d.jpg"),
                    "-c:v", "libx264", "-crf", str(quality), "-preset", "medium", "-pix_fmt", "yuv420p", str(out)], check=True)
    if not keep_frames:
        shutil.rmtree(work)
    log(f"rife: DONE {out} ({len(times)} frames, {len(times) / fps:.2f}s)")
    return "DONE"
