"""GTA VI 2026-12-16 — premium test episode (5 min), built with hl/premium.py.

Run in an environment with Chrome+Playwright (graphics) and the source segments in SRC.
    python3 examples/premium_gta_long.py <src_dir> <work_dir> <out.mp4>
"""
import json, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from hl import premium as P, mograph

SRC, WORK, OUT = Path(sys.argv[1]), Path(sys.argv[2]), sys.argv[3]
MODE = sys.argv[5] if len(sys.argv) > 5 else "all"
MUS = Path(sys.argv[4]) if len(sys.argv) > 4 else Path("/home/claude/music_sel")
WORK.mkdir(parents=True, exist_ok=True)


def C(seg, a, b, **kw):
    return dict(src=str(SRC / f"seg_{seg}.mp4"), seg0=seg, **{"in": a, "out": b}, **kw)


SLOW = lambda pre, s0, s1, post: [[0, 1.0], [pre, 1.0], [s0, 0.25], [s1, 0.25], [post, 1.0]]

clips = [
    # ---------------- COLD OPEN (no violence in first 8 s): payoff-first montage, music builds
    C(2128, 2131.5, 2134.2, events=[{"t": 2131.5, "mark": "open"}]),
    C(2052, 2055.2, 2057.9, tin="flash", events=[{"t": 2056.0, "punch": 1.09}, {"t": 2056.0, "sfx": "deep-bass-thump", "gain": -10}]),
    C(752, 757.6, 764.6, ramp=SLOW(1.95, 2.25, 3.15, 3.75), tin="whip",
      events=[{"t": 757.6, "sfx": "whoosh-for-whip-zoom", "gain": -10},
              {"t": 759.8, "sfx": "reverse-whoosh", "gain": -9}, {"t": 759.8, "dip": 0.0},
              {"t": 763.0, "punch": 1.1}, {"t": 763.0, "sfx": "cinematic-braam", "gain": -6}, {"t": 763.0, "mark": "flip_land"}]),
    # ---------------- EPISODE TITLE + the rental
    C(712, 712.5, 717.0, tin="flash", events=[{"t": 712.6, "mark": "title"},
              {"t": 712.6, "gfx": "episode_title", "params": {"title": "Pawn Shop Spree", "tag": "EPISODE 01  ·  VICE CITY", "sub": "4 shops. 1 afternoon.", "dur": 4.3}},
              {"t": 712.6, "sfx": "cinematic-braam", "gain": -9}]),
    C(712, 717.0, 721.2, events=[{"t": 717.5, "gfx": "label", "params": {"title": "Rental Lambo", "sub": "Not insured", "path": [[0, 1280, 640], [3.2, 1300, 600]], "dur": 3.0}},
              {"t": 717.5, "sfx": "soft-ui-button-click", "gain": -14}]),
    C(712, 722.0, 727.6, events=[{"t": 723.2, "punch": 1.07}]),
    C(530, 534.5, 546.5, tin="whip", events=[{"t": 534.5, "sfx": "fast-cloth-whoosh", "gain": -12}, {"t": 540.5, "punch": 1.06},
              {"t": 539.5, "gfx": "caption", "params": {"text": "It's a rental.", "y": 0.72, "size": 1440 * 0.05, "per": 0.25, "dur": 2.4}}]),
    C(752, 762.6, 768.4, events=[{"t": 763.4, "gfx": "caption", "params": {"text": "Parking: nailed it", "y": 0.72, "size": 1440 * 0.05, "per": 0.22, "dur": 2.6}}]),
    # ---------------- 01 PAWN STASH
    C(776, 778.0, 795.0, speed=1.6, tin="whip", jcut=0.3, events=[{"t": 778.2, "mark": "stash"},
              {"t": 778.2, "gfx": "chapter", "params": {"num": "01", "title": "Pawn Stash", "sub": "Pawn shop 1 of 4"}},
              {"t": 778.0, "sfx": "whoosh-for-whip-zoom", "gain": -11}]),
    C(776, 807.6, 821.0, events=[{"t": 808.0, "push": 1.06}]),
    C(835, 838.0, 841.8),
    C(835, 847.6, 852.8, events=[{"t": 849.4, "punch": 1.07}]),
    C(835, 855.6, 858.9, ramp=SLOW(0.5, 0.65, 1.2, 1.5), events=[{"t": 856.25, "sfx": "reverse-whoosh", "gain": -11},
              {"t": 856.3, "dip": 0.0}, {"t": 857.2, "sfx": "deep-bass-thump", "gain": -9}]),
    C(904, 906.3, 908.8, events=[{"t": 907.0, "punch": 1.06}, {"t": 907.0, "sfx": "soft-ui-button-click", "gain": -13}]),
    C(904, 913.0, 921.0, speed=1.5, events=[{"t": 914.0, "mark": "safe"}]),
    C(904, 923.0, 929.0),
    C(904, 936.0, 943.5, events=[{"t": 937.0, "gfx": "counter", "params": {"label": "CASH", "side": "left", "events": [{"t": 0, "value": 0}, {"t": 1.0, "value": 2316}], "dur": 4.6}}]),
    # ---------------- the getaway
    C(1000, 1003.0, 1009.0, tin="whip", events=[{"t": 1003.0, "sfx": "fast-metal-whoosh", "gain": -11}, {"t": 1003.0, "mark": "getaway"}]),
    C(1000, 1009.0, 1013.5, ramp=SLOW(1.6, 1.85, 2.6, 2.9), events=[{"t": 1010.7, "sfx": "reverse-whoosh", "gain": -9},
              {"t": 1011.0, "dip": 0.0}, {"t": 1011.1, "punch": 1.1}, {"t": 1011.1, "sfx": "cinematic-braam", "gain": -8}, {"t": 1011.1, "mark": "crash"}]),
    C(1000, 1013.5, 1019.0, events=[{"t": 1015.5, "gfx": "caption", "params": {"text": "Smooth getaway", "y": 0.72, "size": 1440 * 0.05, "per": 0.25, "dur": 2.4}}]),
    C(1000, 1024.5, 1030.5, speed=2.0),
    # ---------------- 02 VICE CITY PAWN
    C(1036, 1044.0, 1052.0, speed=1.25, tin="whip", jcut=0.3, events=[{"t": 1044.2, "mark": "vcp"},
              {"t": 1044.2, "gfx": "chapter", "params": {"num": "02", "title": "Vice City Pawn", "sub": "Pawn shop 2 of 4"}},
              {"t": 1044.0, "sfx": "whoosh-for-whip-zoom", "gain": -11}]),
    C(1036, 1052.0, 1059.5, events=[{"t": 1052.5, "push": 1.05}]),
    C(1070, 1073.0, 1090.0, speed=1.3, events=[{"t": 1086.0, "punch": 1.07}, {"t": 1086.0, "sfx": "deep-bass-thump", "gain": -11}]),
    C(1155, 1156.0, 1172.0, speed=1.6),
    C(1212, 1214.0, 1232.0, speed=1.5, events=[{"t": 1226.0, "gfx": "counter", "params": {"label": "CASH", "side": "left", "events": [{"t": 0, "value": 2316}, {"t": 1.0, "value": 3634}], "dur": 4.6}}]),
    C(1268, 1270.0, 1277.0, tin="zoom", events=[{"t": 1270.0, "sfx": "air-whoosh", "gain": -12}, {"t": 1276.0, "punch": 1.06},
              {"t": 1272.4, "gfx": "caption", "params": {"text": "Borrowing. Again.", "y": 0.72, "size": 1440 * 0.05, "per": 0.25, "dur": 2.4}}]),
    # ---------------- 03 DOWNTOWN PAWN
    C(1436, 1437.0, 1445.0, tin="whip", jcut=0.3, events=[{"t": 1437.2, "mark": "downtown"},
              {"t": 1437.2, "gfx": "chapter", "params": {"num": "03", "title": "Downtown Pawn", "sub": "Pawn shop 3 of 4  ·  with Jason"}},
              {"t": 1437.0, "sfx": "whoosh-for-whip-zoom", "gain": -11}]),
    C(1465, 1467.0, 1473.5, events=[{"t": 1471.0, "punch": 1.07}]),
    C(1515, 1515.5, 1522.0, speed=1.5),
    C(1515, 1523.0, 1534.5, speed=1.3),
    C(1574, 1576.0, 1586.0, speed=1.3),
    C(1574, 1586.0, 1591.0, events=[{"t": 1586.4, "gfx": "counter", "params": {"label": "CASH", "side": "left", "events": [{"t": 0, "value": 3634}, {"t": 1.0, "value": 4313}], "dur": 4.4}}]),
    # ---------------- the fence
    C(1718, 1720.0, 1724.0, speed=2.0, tin="zoom", events=[{"t": 1720.0, "sfx": "air-whoosh", "gain": -12}]),
    C(1922, 1924.0, 1931.0, events=[{"t": 1924.4, "gfx": "counter", "params": {"label": "CASH  ·  FENCED", "side": "left", "events": [{"t": 0, "value": 5214}, {"t": 1.0, "value": 10697}], "dur": 5.0}}]),
    # ---------------- 04 FAST CASH (finale)
    C(2015, 2019.0, 2027.0, speed=1.3, tin="whip", jcut=0.3, events=[{"t": 2019.2, "mark": "fastcash"},
              {"t": 2019.2, "gfx": "chapter", "params": {"num": "04", "title": "Fast Cash", "sub": "Pawn shop 4 of 4  ·  Jason solo"}},
              {"t": 2019.0, "sfx": "whoosh-for-whip-zoom", "gain": -11}]),
    C(2015, 2030.0, 2041.0, events=[{"t": 2036.0, "punch": 1.06}]),
    C(2052, 2054.0, 2060.0, ramp=SLOW(1.6, 1.8, 2.6, 2.9), events=[{"t": 2055.7, "sfx": "reverse-whoosh", "gain": -10},
              {"t": 2056.0, "dip": 0.0}, {"t": 2056.0, "punch": 1.08}, {"t": 2056.0, "sfx": "cinematic-braam", "gain": -8}, {"t": 2056.0, "mark": "smash"}]),
    C(2052, 2060.0, 2071.0, speed=1.3),
    C(2097, 2099.5, 2104.8),
    C(2128, 2132.0, 2136.0, events=[{"t": 2132.2, "push": 1.05}]),
    C(2128, 2140.3, 2143.5, events=[{"t": 2143.3, "mark": "vault"}, {"t": 2143.3, "sfx": "cinematic-braam", "gain": -7},
              {"t": 2143.3, "gfx": "endcard", "params": {"title": "Vice City: Robbed",
                "stats": [{"label": "Cash", "value": 10697, "money": True}, {"label": "Pawn shops", "value": 4}, {"label": "Rental Lambos", "value": 1, "suffix": " (RIP)"}],
                "next": "Next episode: the big score", "dur": 6.0}}]),
]

edl = {"clips": clips, "work_res": [1280, 720], "out_res": [2560, 1440], "grade": "vice", "freeze": 5.8}
info, events, total = P.build_map(edl)
M = {e["mark"]: e["T"] for e in events if "mark" in e}
end = total + edl["freeze"]
print("timeline", round(total, 2), "with end card", round(end, 2)); print({k: round(v, 2) for k, v in M.items()})

# ---------------- music: one track per story section; drops land on payoffs; ducked under dialogue
edl["music"] = [
    {"file": str(MUS / "drama.mp3"), "start": 0.0, "end": M["title"] + 0.1, "anchor": [58.886, M["flip_land"]], "gain": -11, "fade_in": 0.3, "fade_out": 0.1},
    {"file": str(MUS / "speed_limit.mp3"), "start": M["title"], "end": M["stash"] + 0.4, "offset": 0.0, "gain": -13, "fade_in": 0.05, "fade_out": 0.6},
    {"file": str(MUS / "fires_uptown.mp3"), "start": M["stash"], "end": M["getaway"] + 0.3, "anchor": [25.008, M["safe"]], "gain": -12, "fade_in": 0.8, "fade_out": 0.5},
    {"file": str(MUS / "flawless_getaway.flac"), "start": M["getaway"], "end": M["vcp"] + 0.3, "anchor": [55.774, M["crash"]], "gain": -12, "fade_in": 0.2, "fade_out": 0.6},
    {"file": str(MUS / "make_money.mp3"), "start": M["vcp"], "end": M["fastcash"] + 0.3, "anchor": [11.099, M["vcp"] + 2.0], "gain": -14, "fade_in": 0.4, "fade_out": 0.6},
    {"file": str(MUS / "drama.mp3"), "start": M["fastcash"], "end": M["vault"] + 0.05, "anchor": [99.451, M["smash"]], "gain": -12, "fade_in": 0.5, "fade_out": 0.05},
    {"file": str(MUS / "machines.mp3"), "start": M["vault"], "end": end, "anchor": [96.502, M["vault"] + 0.02], "gain": -12, "fade_in": 0.02, "fade_out": 2.0},
]
edl["sfx"] = [{"name": "money-bag-jingle", "T": e["T"] + 1.0, "gain": -9} for e in events if e.get("gfx") == "counter"]
edl["sfx"] += [{"name": "short-pop", "T": e["T"] + 0.05, "gain": -16} for e in events if e.get("gfx") == "caption"]

# ---------------- graphics at output resolution
gdir = WORK / "gfx"; gdir.mkdir(exist_ok=True)
if MODE == "clips":
    W, H = edl["work_res"]
    for i, c in enumerate(edl["clips"]):
        P.render_clip(c, i, WORK, W, H)
    print("CLIPS DONE"); sys.exit(0)
r = None
files = []
for i, e in enumerate([e for e in events if "gfx" in e]):
    f = gdir / f"g{i:02d}_{e['gfx']}.mov"
    if not f.exists():
        if r is None:
            r = mograph.Renderer(2560, 1440)
        mograph.render(e["gfx"], dict(e["params"], brand="vice"), f, w=2560, h=1440, samples=4, renderer=r)
    files.append({"file": str(f), "T": e["T"]})
if r: r.close()
edl["_graphics_files"] = files
json.dump(edl, open(WORK / "edl.json", "w"), indent=1, default=float)
if MODE == "gfx":
    print("GFX DONE"); sys.exit(0)
P.render(edl, WORK, OUT)
print("DONE", OUT)
