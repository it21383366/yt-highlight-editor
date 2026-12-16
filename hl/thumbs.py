"""Thumbnail concepts (1280x720 JPEG < 2 MB): frame from real gameplay + bold <= 4-word text.

The editor picks the source times (real moments only, no violence/blood); this module grades the
frame (contrast, saturation, subject vignette), optionally zooms on the subject and sets the text
with a heavy outline + accent bar. Never invents events.
"""
import subprocess
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageEnhance, ImageFilter, ImageFont

from .util import REPO

FONT = REPO / "assets" / "fonts" / "Lato-Black.ttf"
W, H = 1280, 720


def grab(src, t, scale=1.0):
    r = subprocess.run(["ffmpeg", "-v", "error", "-ss", f"{t:.3f}", "-i", str(src), "-frames:v", "1",
                        "-vf", "scale=1920:-2:flags=lanczos", "-f", "image2pipe", "-vcodec", "png", "-"],
                       capture_output=True)
    from io import BytesIO
    return Image.open(BytesIO(r.stdout)).convert("RGB")


def make(src, t, text, out, zoom=1.0, cx=0.5, cy=0.5, text_pos="left", accent=(255, 61, 139)):
    img = grab(src, t)
    w, h = img.size
    cw, ch = int(w / zoom), int(h / zoom)
    x0 = int(min(max(cx * w - cw / 2, 0), w - cw))
    y0 = int(min(max(cy * h - ch / 2, 0), h - ch))
    img = img.crop((x0, y0, x0 + cw, y0 + ch)).resize((W, H), Image.LANCZOS)
    img = ImageEnhance.Contrast(img).enhance(1.15)
    img = ImageEnhance.Color(img).enhance(1.25)
    img = img.filter(ImageFilter.UnsharpMask(radius=2, percent=60, threshold=2))
    # vignette toward the subject
    yy, xx = np.mgrid[0:H, 0:W]
    d = np.sqrt(((xx - cx * W) / W) ** 2 + ((yy - cy * H) / H) ** 2)
    vig = np.clip(1.15 - d * 0.9, 0.45, 1.0)[..., None]
    img = Image.fromarray((np.asarray(img).astype(np.float32) * vig).clip(0, 255).astype(np.uint8))
    if text:
        dr = ImageDraw.Draw(img)
        words = text.upper().split()
        lines = [" ".join(words[: (len(words) + 1) // 2]), " ".join(words[(len(words) + 1) // 2:])] if len(words) > 2 else [" ".join(words)]
        size = 118 if len(lines) == 2 else 132
        font = ImageFont.truetype(str(FONT), size)
        x = 56 if text_pos == "left" else None
        y = H - 70 - len(lines) * (size + 6)
        for i, ln in enumerate(lines):
            tw = dr.textlength(ln, font=font)
            xx_ = x if x is not None else (W - tw) / 2
            yy_ = y + i * (size + 6)
            dr.text((xx_ + 6, yy_ + 8), ln, font=font, fill=(0, 0, 0))
            dr.text((xx_, yy_), ln, font=font, fill=(255, 255, 255), stroke_width=9, stroke_fill=(0, 0, 0))
        bx = x if x is not None else (W - 300) / 2
        dr.rectangle([bx, H - 58, bx + 300, H - 44], fill=accent)
    img.save(out, "JPEG", quality=92)
    return out
