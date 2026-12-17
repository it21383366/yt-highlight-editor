"""Valorant 2026-12-17 — premium long episode (two ranked matches: Bind 13-1 W, Ascent 11-13 L).

First episode built with a game kit (config/games/valorant.json) and rendered natively on the owner's Mac.
    python examples/premium_valorant_long.py <raw_vod> <work_dir> <out.mp4> <music_dir> [draft|gfx|clips|all]
Source times are absolute seconds in the raw VOD (seg0 = 0). Round/score/kill facts come from the HUD scans
in 4_Review/Valorant 2026-12-17 (buy_phases.json, own_kills.json, round strips).
"""
import json, sys, subprocess
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from hl import premium as P, mograph

SRC, WORK, OUT, MUS = sys.argv[1], Path(sys.argv[2]), sys.argv[3], Path(sys.argv[4])
MODE = sys.argv[5] if len(sys.argv) > 5 else "all"
WORK.mkdir(parents=True, exist_ok=True)
KIT = json.load(open(Path(__file__).resolve().parent.parent / "config" / "games" / "valorant.json"))
BR = KIT["brand"]


def C(a, b, **kw):
    return dict(src=SRC, seg0=0.0, **{"in": a, "out": b}, **kw)


def SLOW(t0, hit, a, b, s=0.28):
    """Eased ramp: 1x until hit-a, slow s around the hit, back to 1x at hit+b (times relative to clip in t0)."""
    h = hit - t0
    return [[0, 1.0], [h - a, 1.0], [h - a * 0.45, s], [h + b * 0.5, s], [h + b, 1.0]]


def SB(t, us, them, rnd, dur=4.2, mode="ASCENT"):
    return {"t": t, "gfx": "scoreboard", "params": {"side": "center", "y": 0.14, "mode": mode, "us_name": "US", "them_name": "THEM",
            "events": [{"t": 0, "us": us[0], "them": them[0], "round": rnd}, {"t": 0.9, "us": us[1], "them": them[1], "round": rnd + 1}], "dur": dur}}


def BADGE(t, text, sub, dur=2.4):
    return {"t": t, "gfx": "badge", "params": {"text": text, "sub": sub, "keepcase": True, "y": 0.70, "dur": dur}}


def CAP(t, text, dur=2.4):
    return {"t": t, "gfx": "caption", "params": {"text": text, "y": 0.70, "size": 1440 * 0.05, "per": 0.24, "dur": dur}}


TICK = lambda t: {"t": t, "sfx": "soft-ui-button-click", "gain": -12}
clips = [
    # ================= COLD OPEN: result first, question open (stylised combat only, no gore)
    C(2219.0, 2223.2, tin="flash", events=[{"t": 2219.0, "mark": "open"}, {"t": 2219.6, "punch": 1.06},
        CAP(2219.4, "13–1 on Bind.", 2.6)]),
    C(3069.0, 3074.5, tin="whip", events=[{"t": 3069.0, "sfx": "whoosh-for-whip-zoom", "gain": -10},
        CAP(3069.6, "Then Ascent.", 2.4)]),
    C(4666.0, 4676.8, ramp=SLOW(4666.0, 4674.0, 1.0, 1.4), events=[{"t": 4669.9, "punch": 1.08},
        {"t": 4673.4, "sfx": "reverse-whoosh", "gain": -9}, {"t": 4673.6, "dip": 0.0}, {"t": 4674.0, "punch": 1.1},
        {"t": 4674.0, "sfx": "cinematic-braam", "gain": -7}, {"t": 4674.0, "mark": "open_hit"}]),
    C(4912.5, 4917.5, tin="flash", events=[{"t": 4913.0, "push": 1.06}, {"t": 4915.5, "mark": "open_mp"}]),
    # ================= TITLE
    C(1161.0, 1167.5, tin="flash", events=[{"t": 1161.2, "mark": "title"}, {"t": 1161.2, "sfx": "cinematic-braam", "gain": -9},
        {"t": 1161.2, "push": 1.05}, {"t": 1161.2, "gfx": "episode_title", "params": {"title": "13–1, Then Ascent", "tag": "VALORANT  ·  RANKED  ·  IRON 3",
                                                        "sub": "Two maps. One night.", "dur": 4.4}}]),
    # ================= 01 BIND
    C(1012.0, 1026.0, tin="whip", jcut=0.3, events=[{"t": 1012.2, "mark": "bind"}, {"t": 1012.0, "sfx": "whoosh-for-whip-zoom", "gain": -9},
        {"t": 1012.2, "gfx": "chapter", "params": {"num": "01", "title": "Bind", "sub": "Match 1  ·  Competitive"}},
        SB(1023.0, (0, 1), (0, 0), 1, mode="BIND")]),
    C(1101.0, 1113.5, tin="whip", events=[SB(1110.5, (1, 2), (0, 0), 2, mode="BIND"), TICK(1111.4)]),
    C(1205.5, 1214.0, events=[SB(1210.8, (2, 2), (0, 1), 3, mode="BIND")]),
    C(1306.0, 1318.0, tin="whip", events=[{"t": 1315.5, "punch": 1.08}, {"t": 1315.5, "sfx": "deep-bass-thump", "gain": -10}]),
    C(1334.0, 1357.0, events=[{"t": 1334.2, "mark": "clutch1"}, {"t": 1350.0, "push": 1.05},
        BADGE(1352.2, "CLUTCH", "Teammate  ·  Round 5"), SB(1354.2, (3, 4), (1, 1), 5, mode="BIND")]),
    C(1410.0, 1427.0, ramp=SLOW(1410.0, 1424.0, 0.9, 1.2), tin="whip", events=[{"t": 1423.6, "sfx": "reverse-whoosh", "gain": -10},
        {"t": 1423.7, "dip": 0.0}, {"t": 1424.0, "punch": 1.09}, {"t": 1424.0, "mark": "flawless"},
        BADGE(1425.0, "FLAWLESS", "Round 6  ·  last kill")]),
    # montage: rounds 7-12, music-led, scoreboard ticks
    C(1514.5, 1522.5, tin="zoom", events=[{"t": 1514.5, "sfx": "air-whoosh", "gain": -11}, {"t": 1514.5, "mark": "montage"}, SB(1520.2, (5, 6), (1, 1), 7, dur=3.6, mode="BIND")]),
    C(1624.0, 1632.0, events=[SB(1629.7, (6, 7), (1, 1), 8, dur=3.6, mode="BIND")]),
    C(1719.5, 1727.5, tin="whip", events=[SB(1724.8, (7, 8), (1, 1), 9, dur=3.6, mode="BIND")]),
    C(1810.5, 1818.0, events=[SB(1815.2, (8, 9), (1, 1), 10, dur=3.6, mode="BIND")]),
    C(1871.5, 1886.0, speed=1.25, tin="whip", events=[{"t": 1873.0, "punch": 1.07}, SB(1881.0, (9, 10), (1, 1), 11, dur=3.6, mode="BIND")]),
    C(1983.0, 1991.5, events=[SB(1988.8, (10, 11), (1, 1), 12, dur=3.6, mode="BIND")]),
    C(2104.0, 2110.5, tin="flash", events=[{"t": 2107.0, "push": 1.05}, {"t": 2104.0, "mark": "bind_mp"}, SB(2105.0, (11, 12), (1, 1), 13, mode="BIND")]),
    C(2205.0, 2224.0, events=[{"t": 2216.0, "push": 1.06}, {"t": 2222.0, "mark": "victory"},
        {"t": 2222.0, "sfx": "cinematic-braam", "gain": -8}, SB(2221.6, (12, 13), (1, 1), 14, mode="BIND")]),
    C(2255.0, 2261.0, events=[{"t": 2255.5, "push": 1.04}, CAP(2256.0, "Rank rating: +19", 2.6)]),
    # ================= 02 ASCENT
    C(2420.0, 2426.0, tin="whip", jcut=0.0, audio_gain=-30, events=[{"t": 2420.2, "mark": "ascent"},
        {"t": 2420.0, "sfx": "whoosh-for-whip-zoom", "gain": -9},
        {"t": 2420.2, "gfx": "chapter", "params": {"num": "02", "title": "Ascent", "sub": "Match 2  ·  Same night"}}]),
    C(2506.0, 2521.0, tin="whip", events=[SB(2517.0, (0, 1), (0, 0), 1)]),
    C(2592.0, 2606.0, ramp=SLOW(2592.0, 2602.0, 0.9, 1.2), events=[{"t": 2601.6, "sfx": "reverse-whoosh", "gain": -10},
        {"t": 2601.7, "dip": 0.0}, {"t": 2602.0, "punch": 1.09}, {"t": 2602.0, "mark": "asc_r2"}, SB(2603.5, (1, 2), (0, 0), 2)]),
    C(2661.0, 2672.0, tin="whip", events=[{"t": 2669.0, "punch": 1.08}, {"t": 2669.0, "sfx": "deep-bass-thump", "gain": -10}]),
    C(2682.0, 2693.0, events=[SB(2688.0, (2, 3), (0, 0), 3)]),
    C(2938.0, 2953.0, tin="whip", events=[SB(2946.0, (4, 5), (0, 0), 5), CAP(2948.0, "5–0. Easy game?", 2.6)]),
    # ================= 03 SEVEN STRAIGHT
    C(3062.0, 3075.0, tin="zoom", jcut=0.3, events=[{"t": 3062.1, "mark": "collapse"}, {"t": 3062.0, "sfx": "air-whoosh", "gain": -10},
        {"t": 3062.2, "gfx": "chapter", "params": {"num": "03", "title": "Seven Straight", "sub": "5–0  →  5–7"}},
        SB(3071.8, (5, 5), (0, 1), 6)]),
    C(3130.0, 3147.0, ramp=SLOW(3130.0, 3144.0, 0.8, 1.2), tin="whip", events=[{"t": 3135.0, "punch": 1.07},
        {"t": 3142.0, "punch": 1.08}, {"t": 3143.6, "sfx": "reverse-whoosh", "gain": -10}, {"t": 3143.7, "dip": 0.0},
        {"t": 3144.0, "punch": 1.1}, {"t": 3144.0, "mark": "k3a"}, BADGE(3145.0, "3K", "Your best round so far")]),
    C(3184.0, 3194.0, events=[SB(3189.0, (5, 5), (1, 2), 7), CAP(3190.0, "…and we still lost it.", 2.6)]),
    C(3280.0, 3289.0, tin="whip", events=[SB(3285.3, (5, 5), (2, 3), 8, dur=3.4)]),
    C(3376.0, 3386.0, events=[SB(3381.5, (5, 5), (3, 4), 9, dur=3.4)]),
    C(3469.0, 3480.0, tin="whip", events=[SB(3476.0, (5, 5), (4, 5), 10, dur=3.4)]),
    C(3550.0, 3560.0, events=[SB(3556.0, (5, 5), (5, 6), 11, dur=3.4)]),
    C(3660.0, 3671.0, tin="flash", events=[{"t": 3664.0, "push": 1.05}, SB(3667.3, (5, 5), (6, 7), 12, dur=3.4),
        CAP(3668.6, "Seven. In a row.", 2.4), {"t": 3670.9, "mark": "half"}]),
    # ================= 04 THE FIGHTBACK
    C(3758.0, 3772.0, tin="whip", jcut=0.3, events=[{"t": 3758.2, "mark": "fight"}, {"t": 3758.0, "sfx": "whoosh-for-whip-zoom", "gain": -9},
        {"t": 3758.2, "gfx": "chapter", "params": {"num": "04", "title": "The Fightback", "sub": "Second half  ·  attack"}},
        SB(3767.5, (5, 6), (7, 7), 13)]),
    C(4042.0, 4055.0, tin="whip", events=[SB(4048.0, (6, 7), (8, 8), 15)]),
    C(4210.0, 4224.0, events=[SB(4220.0, (7, 8), (9, 9), 17)]),
    C(4330.0, 4350.0, tin="whip", events=[{"t": 4342.0, "push": 1.05}, BADGE(4345.0, "CLUTCH", "Teammate  ·  9–9"), SB(4347.0, (8, 9), (9, 9), 18)]),
    C(4384.0, 4392.0, events=[{"t": 4389.0, "punch": 1.08}, {"t": 4389.0, "sfx": "deep-bass-thump", "gain": -10}]),
    C(4474.0, 4492.0, events=[{"t": 4484.0, "push": 1.05}, BADGE(4488.0, "CLUTCH ×2", "Same teammate  ·  10–9"), SB(4489.5, (9, 10), (9, 9), 19)]),
    C(4560.0, 4573.0, tin="whip", events=[SB(4569.0, (10, 10), (9, 10), 20)]),
    # ================= 05 MATCH POINT
    C(4620.0, 4632.0, tin="whip", jcut=0.3, events=[{"t": 4620.2, "mark": "mp"}, {"t": 4620.0, "sfx": "whoosh-for-whip-zoom", "gain": -9},
        {"t": 4620.2, "gfx": "chapter", "params": {"num": "05", "title": "Match Point", "sub": "10–10  ·  first to 13"}},
        {"t": 4629.0, "punch": 1.08}, {"t": 4629.0, "sfx": "deep-bass-thump", "gain": -9}]),
    C(4660.0, 4678.0, ramp=SLOW(4660.0, 4674.0, 1.0, 1.4), events=[{"t": 4670.0, "punch": 1.08}, {"t": 4670.0, "sfx": "deep-bass-thump", "gain": -10},
        {"t": 4673.4, "sfx": "reverse-whoosh", "gain": -9}, {"t": 4673.6, "dip": 0.0}, {"t": 4674.0, "punch": 1.1},
        {"t": 4674.0, "sfx": "cinematic-braam", "gain": -7}, {"t": 4674.0, "mark": "k3b"},
        BADGE(4675.0, "3K", "Round-winner  ·  11–10"), SB(4675.6, (10, 11), (10, 10), 21)]),
    C(4733.0, 4747.0, tin="whip", events=[{"t": 4743.0, "punch": 1.08}, {"t": 4743.0, "sfx": "deep-bass-thump", "gain": -10},
        SB(4744.5, (11, 11), (10, 11), 22)]),
    C(4905.0, 4920.0, tin="whip", events=[{"t": 4914.0, "push": 1.06}, SB(4910.5, (11, 11), (11, 12), 23),
        CAP(4915.5, "Their match point.", 2.6)]),
    C(4985.0, 5012.0, events=[{"t": 4985.2, "mark": "final"}, {"t": 5004.0, "push": 1.06}, {"t": 5010.0, "mark": "lost"},
        SB(5009.2, (11, 11), (12, 13), 24)]),
    C(5045.0, 5052.0, events=[{"t": 5045.5, "push": 1.04}, {"t": 5051.8, "mark": "end"},
        {"t": 5051.8, "gfx": "endcard", "params": {"title": "One Win. One Heartbreak.",
            "stats": [{"label": "Bind", "value": "13–1  W"}, {"label": "Ascent", "value": "11–13  L"}, {"label": "Rank rating", "value": "+19 / −17"}],
            "next": "Next: Ascent rematch", "dur": 6.5}}]),
]

edl = {"clips": clips, "work_res": [1280, 720], "out_res": [2560, 1440], "grade": KIT["grade"], "freeze": 6.2}
info, events, total = P.build_map(edl)
M = {e["mark"]: e["T"] for e in events if "mark" in e}
end = total + edl["freeze"]
print("timeline", round(total, 2), "with end card", round(end, 2)); print({k: round(v, 2) for k, v in M.items()})

if MODE == "draft":  # fast proxies + contact sheet to check every cut before the real render
    import cv2, numpy as np
    d = WORK / "draft"; d.mkdir(exist_ok=True)

    def one(i):
        c = clips[i]; rows = []
        for f in (0.08, 0.5, 0.92):
            t = c["in"] + (c["out"] - c["in"]) * f
            b = subprocess.run(["ffmpeg", "-v", "error", "-ss", f"{t:.2f}", "-i", SRC, "-frames:v", "1", "-vf", "scale=320:180",
                                "-f", "rawvideo", "-pix_fmt", "bgr24", "-"], capture_output=True).stdout
            rows.append(np.frombuffer(b, np.uint8).reshape(180, 320, 3) if len(b) == 320 * 180 * 3 else np.zeros((180, 320, 3), np.uint8))
        lab = np.zeros((180, 150, 3), np.uint8)
        cv2.putText(lab, f"#{i}", (4, 40), 0, 1.0, (0, 255, 255), 2)
        cv2.putText(lab, f"{int(c['in']//60)}:{c['in']%60:04.1f}", (4, 90), 0, 0.6, (255, 255, 255), 1)
        cv2.putText(lab, f"{int(c['out']//60)}:{c['out']%60:04.1f}", (4, 130), 0, 0.6, (255, 255, 255), 1)
        return np.hstack([lab] + rows)
    with ThreadPoolExecutor(8) as ex:
        R = list(ex.map(one, range(len(clips))))
    for s in range(0, len(R), 14):
        g = R[s:s + 14]
        cv2.imwrite(str(d / f"draft_{s // 14}.jpg"), np.vstack(g), [cv2.IMWRITE_JPEG_QUALITY, 80])
    print("DRAFT DONE", len(R)); sys.exit(0)

# ---------------- music (CC0, licences in 5_Music Library/CC0/licences.csv)
m = lambda n: str(MUS / n)
edl["music"] = [
    {"file": m("tricksntraps - Space Collisions.ogg"), "start": 0.0, "end": M["title"] + 0.1, "anchor": [28.9, M["open_hit"]], "gain": -10, "fade_in": 0.2, "fade_out": 0.1},
    {"file": m("Holizna - Legends.mp3"), "start": M["title"], "end": M["montage"] + 0.3, "anchor": [44.0, M["clutch1"] + 18.0], "gain": -12, "fade_in": 0.3, "fade_out": 0.5},
    {"file": m("tricksntraps - Wicked Beast.ogg"), "start": M["montage"], "end": M["ascent"] + 0.3, "anchor": [80.8, M["victory"]], "gain": -11, "fade_in": 0.3, "fade_out": 0.6},
    {"file": m("Holizna - Hard Mode.mp3"), "start": M["ascent"], "end": M["collapse"] + 0.3, "anchor": [98.7, M["asc_r2"]], "gain": -12, "fade_in": 0.6, "fade_out": 0.5},
    {"file": m("tricksntraps - Currents.ogg"), "start": M["collapse"], "end": M["fight"] + 0.3, "anchor": [119.9, M["k3a"]], "gain": -13, "fade_in": 0.8, "fade_out": 0.6},
    {"file": m("tricksntraps - Tribal Chaos.ogg"), "start": M["fight"], "end": M["mp"] + 0.3, "anchor": [23.4, M["fight"] + 9.0], "gain": -12, "fade_in": 0.5, "fade_out": 0.6},
    {"file": m("tricksntraps - Wicked Beast.ogg"), "start": M["mp"], "end": M["final"] + 0.4, "anchor": [163.9, M["k3b"]], "gain": -11, "fade_in": 0.4, "fade_out": 1.2},
    {"file": m("Holizna - Legends.mp3"), "start": M["end"] - 0.2, "end": end, "anchor": [147.4, M["end"]], "gain": -12, "fade_in": 0.6, "fade_out": 2.0},
]
edl["sfx"] = [{"name": "short-pop", "T": e["T"] + 0.05, "gain": -16} for e in events if e.get("gfx") == "caption"]
edl["sfx"] += [{"name": "soft-ui-button-click", "T": e["T"] + 0.9, "gain": -13} for e in events if e.get("gfx") == "scoreboard"]
edl["sfx"] += [{"name": "deep-bass-thump", "T": e["T"] + 0.02, "gain": -10} for e in events if e.get("gfx") == "badge"]

if MODE == "clips":
    W, H = edl["work_res"]
    plain = [i for i, c in enumerate(clips) if not c.get("ramp")]
    with ThreadPoolExecutor(5) as ex:
        list(ex.map(lambda i: P.render_clip(clips[i], i, WORK, W, H), plain))
    for i, c in enumerate(clips):
        if c.get("ramp"):
            P.render_clip(c, i, WORK, W, H)
    print("CLIPS DONE"); sys.exit(0)

gdir = WORK / "gfx"; gdir.mkdir(exist_ok=True)
gev = [e for e in events if "gfx" in e]


def gjob(k):
    i, e = k
    f = gdir / f"g{i:02d}_{e['gfx']}.mov"
    if not f.exists():
        r = mograph.Renderer(2560, 1440)
        try:
            mograph.render(e["gfx"], dict(e["params"], brand=BR), f, w=2560, h=1440, samples=4, renderer=r)
        finally:
            r.close()
    return {"file": str(f), "T": e["T"]}


with ThreadPoolExecutor(4) as ex:
    edl["_graphics_files"] = list(ex.map(gjob, list(enumerate(gev))))
json.dump(edl, open(WORK / "edl.json", "w"), indent=1, default=float)
if MODE == "gfx":
    print("GFX DONE"); sys.exit(0)
P.render(edl, WORK, OUT)
print("DONE", OUT)
