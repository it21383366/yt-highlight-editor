"""GTA VI 2026-12-16 — premium test Short: "It's a rental." (vertical, ~33 s, loops).

    python3 examples/premium_gta_short.py <src_dir> <work_dir> <out.mp4> <music_dir> [gfx|clips|all]
"""
import json, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from hl import premium as P, mograph

SRC, WORK, OUT = Path(sys.argv[1]), Path(sys.argv[2]), sys.argv[3]
MUS = Path(sys.argv[4]); MODE = sys.argv[5] if len(sys.argv) > 5 else "all"
WORK.mkdir(parents=True, exist_ok=True)
C = lambda seg, a, b, **kw: dict(src=str(SRC / f"seg_{seg}.mp4"), seg0=seg, **{"in": a, "out": b}, **kw)
CAP = lambda text, per=0.22, dur=2.2: {"gfx": "caption", "params": {"text": text, "y": 0.135, "size": 1920 * 0.05, "per": per, "dur": dur}}

clips = [
    # payoff first (frame 1 = car upside down mid-air), then rewind to the start of the story
    C(752, 759.9, 760.9, ramp=[[0, 0.3], [1.0, 0.3]], events=[{"t": 759.9, **CAP("It's a rental.", 0.2, 1.9)}, {"t": 759.9, "dip": 0.0}]),
    C(752, 755.6, 760.9, reverse=True, speed=5.0, events=[{"t": 760.9, "sfx": "record-rewind-whoosh", "gain": -7}]),
    C(712, 712.5, 716.0, tin="flash", events=[{"t": 712.7, **CAP("Rental Lambo. Day 1.", 0.2, 2.4)}, {"t": 712.5, "mark": "story"}]),
    C(712, 722.0, 727.4, events=[{"t": 723.2, "punch": 1.08}]),
    C(530, 538.0, 544.5, tin="whip", events=[{"t": 538.0, "sfx": "fast-cloth-whoosh", "gain": -10}, {"t": 540.5, "punch": 1.07}]),
    C(752, 754.0, 764.8, ramp=[[0, 1.0], [3.9, 1.0], [4.2, 0.22], [5.3, 0.22], [5.9, 1.0]], tin="whip",
      events=[{"t": 754.0, "sfx": "whoosh-for-whip-zoom", "gain": -10}, {"t": 757.6, "sfx": "reverse-whoosh", "gain": -8},
              {"t": 757.9, "dip": 0.0}, {"t": 763.0, "punch": 1.12}, {"t": 763.0, "sfx": "cinematic-braam", "gain": -5},
              {"t": 763.0, "mark": "land"}]),
    C(752, 764.8, 768.6, events=[{"t": 765.0, **CAP("Parking: nailed it", 0.22, 2.6)}]),
]
edl = {"clips": clips, "work_res": [1280, 720], "grade": "vice", "freeze": 0.0}
info, events, total = P.build_map(edl)
M = {e["mark"]: e["T"] for e in events if "mark" in e}
print("short", round(total, 2), {k: round(v, 2) for k, v in M.items()})
edl["music"] = [{"file": str(MUS / "final_level.mp3"), "start": 0.0, "end": total, "anchor": [15.604, M["land"]],
                 "gain": -9, "fade_in": 0.05, "fade_out": 0.4}]
edl["sfx"] = [{"name": "short-pop", "T": e["T"] + 0.05, "gain": -15} for e in events if e.get("gfx") == "caption"]

gdir = WORK / "gfx"; gdir.mkdir(exist_ok=True)
if MODE in ("all", "gfx"):
    r, files = None, []
    for i, e in enumerate([e for e in events if "gfx" in e]):
        f = gdir / f"g{i:02d}_{e['gfx']}.mov"
        if not f.exists():
            r = r or mograph.Renderer(1080, 1920)
            mograph.render(e["gfx"], dict(e["params"], brand="vice"), f, w=1080, h=1920, samples=4, renderer=r)
        files.append({"file": str(f), "T": e["T"]})
    if r: r.close()
    json.dump(files, open(WORK / "gfx.json", "w"))
    if MODE == "gfx":
        print("GFX DONE"); sys.exit(0)
W, H = edl["work_res"]
for i, c in enumerate(clips):
    P.render_clip(c, i, WORK, W, H)
if MODE == "clips":
    print("CLIPS DONE"); sys.exit(0)
files = json.load(open(WORK / "gfx.json"))
tl = WORK / "timeline.mp4"
(WORK / "list.txt").write_text("".join(f"file '{WORK / f'clip_{i:03d}.mp4'}'\n" for i in range(len(clips))))
P.run(["ffmpeg", "-nostdin", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", str(WORK / "list.txt"), "-c", "copy", str(tl)])
fxv = P.fx_pass(edl, info, events, tl, WORK / "fx.mp4", W, H, 0.0)
audio = P.build_audio(edl, info, events, total, WORK, 0.0)
P.master_vertical(fxv, audio, files, OUT, tag="GTA 6  ·  PAWN SHOP SPREE  ·  EP 1")
print("DONE", OUT)
