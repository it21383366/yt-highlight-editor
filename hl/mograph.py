"""Premium motion graphics: render assets/mograph/kit.html templates to alpha video with real motion blur.

Each output frame = average of `samples` sub-frames spread over a 180-degree shutter (like After Effects'
motion blur), accumulated in premultiplied alpha so edges stay clean.

    from hl import mograph
    mograph.render("episode_title", {"title": "Pawn Shop Spree", "tag": "Episode 01 · Vice City",
                   "sub": "4 shops. 1 afternoon.", "brand": "vice"}, "title.mov")
    mograph.overlay("bg.mp4", [("title.mov", 1.0)], "out.mp4")

Needs: playwright + Chromium (the cloud container has both; on the Mac: `pip install playwright &&
playwright install chromium`). The Mac's sandbox VM has no Chrome, so render graphics on the cloud
side or natively on the Mac, then composite anywhere with ffmpeg.
"""
import json
import shutil
import subprocess
import time
from pathlib import Path

import cv2
import numpy as np

REPO = Path(__file__).resolve().parent.parent
KIT = REPO / "assets" / "mograph" / "kit.html"


class Renderer:
    def __init__(self, w=1920, h=1080):
        from playwright.sync_api import sync_playwright
        self.w, self.h = w, h
        self._pw = sync_playwright().start()
        self.browser = self._pw.chromium.launch(args=["--force-color-profile=srgb", "--font-render-hinting=none"])
        self.page = self.browser.new_page(viewport={"width": w, "height": h}, device_scale_factor=1)
        self.page.goto(KIT.as_uri())

    def close(self):
        self.browser.close()
        self._pw.stop()

    def frames(self, name, params, fps=30, samples=6, shutter=0.5):
        """Yield premultiplied-accumulated BGRA uint8 frames."""
        dur = self.page.evaluate(f"setup({json.dumps(name)}, {json.dumps(params)}, {self.w}, {self.h})")
        self.page.evaluate("fontsReady()")
        n = int(round(dur * fps))
        for k in range(n):
            acc = np.zeros((self.h, self.w, 4), np.float32)
            ss = max(1, samples)
            for s in range(ss):
                off = ((s + 0.5) / ss - 0.5) * shutter if ss > 1 else 0.0
                t = max(0.0, (k + off) / fps)
                # screenshot only the area the graphic covers (+ margin for shadows/glow): 5-30x faster
                bb = self.page.evaluate(f"(seek({t:.5f}), bbox())")
                if not bb:
                    continue
                pad = int(0.06 * self.h)
                x0, y0 = max(0, int(bb[0]) - pad), max(0, int(bb[1]) - pad)
                x1, y1 = min(self.w, int(bb[2]) + pad + 1), min(self.h, int(bb[3]) + pad + 1)
                if x1 - x0 < 2 or y1 - y0 < 2:
                    continue
                png = self.page.screenshot(omit_background=True, type="png",
                                           clip={"x": x0, "y": y0, "width": x1 - x0, "height": y1 - y0})
                img = cv2.imdecode(np.frombuffer(png, np.uint8), cv2.IMREAD_UNCHANGED).astype(np.float32)
                hh, ww = min(img.shape[0], y1 - y0), min(img.shape[1], x1 - x0)
                img = img[:hh, :ww]
                a = img[:, :, 3:4] / 255.0
                acc[y0:y0 + hh, x0:x0 + ww, :3] += img[:, :, :3] * a
                acc[y0:y0 + hh, x0:x0 + ww, 3:4] += a
            acc /= ss
            a = np.clip(acc[:, :, 3:4], 1e-6, 1)
            rgb = np.where(acc[:, :, 3:4] > 1e-4, acc[:, :, :3] / a, 0)
            yield np.dstack([np.clip(rgb, 0, 255), np.clip(acc[:, :, 3:4] * 255, 0, 255)]).astype(np.uint8)


def render(name, params, out, w=1920, h=1080, fps=30, samples=6, shutter=0.5, renderer=None, log=print):
    """Render one template to a ProRes 4444 .mov with alpha (or a PNG folder if out ends with '/')."""
    t0 = time.time()
    r = renderer or Renderer(w, h)
    out = Path(out)
    tmp = out.with_suffix(".pngs")
    shutil.rmtree(tmp, ignore_errors=True)
    tmp.mkdir(parents=True)
    n = 0
    for n, fr in enumerate(r.frames(name, params, fps, samples, shutter), 1):
        cv2.imwrite(str(tmp / f"{n:05d}.png"), fr, [cv2.IMWRITE_PNG_COMPRESSION, 1])
    if renderer is None:
        r.close()
    subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-y", "-framerate", str(fps), "-i", str(tmp / "%05d.png"),
                    "-c:v", "prores_ks", "-profile:v", "4444", "-pix_fmt", "yuva444p10le", "-alpha_bits", "16",
                    str(out)], check=True)
    shutil.rmtree(tmp)
    log(f"mograph: {name} -> {out} ({n} frames, {time.time() - t0:.0f}s)")
    return out


def overlay(bg, layers, out, crf=16):
    """Composite alpha .mov layers over bg video. layers: [(path, start_seconds), ...]"""
    cmd = ["ffmpeg", "-nostdin", "-v", "error", "-y", "-i", str(bg)]
    for p, _ in layers:
        cmd += ["-i", str(p)]
    chain, last = [], "[0:v]"
    for i, (_, st) in enumerate(layers, 1):
        chain.append(f"[{i}:v]setpts=PTS-STARTPTS+{st}/TB,format=yuva444p10le[l{i}]")
        chain.append(f"{last}[l{i}]overlay=eof_action=pass:format=auto[v{i}]")
        last = f"[v{i}]"
    cmd += ["-filter_complex", ";".join(chain), "-map", last, "-map", "0:a?", "-c:v", "libx264", "-crf", str(crf),
            "-preset", "medium", "-pix_fmt", "yuv420p", "-c:a", "copy", str(out)]
    subprocess.run(cmd, check=True)
    return out
