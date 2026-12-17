"""Valorant 2026-12-17 — five premium Shorts (vertical 1080x1920, sharp 4:3 band over blurred fill).

    python examples/premium_valorant_shorts.py <raw_vod> <work_root> <out_dir> <music_dir> <short_id|all>
Each Short uses a different format (draft/10 §J rotation) and a unique <=6-word hook.
"""
import json, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from hl import premium as P, mograph

SRC, ROOT, OUTD, MUS = sys.argv[1], Path(sys.argv[2]), Path(sys.argv[3]), Path(sys.argv[4])
WHICH = sys.argv[5] if len(sys.argv) > 5 else "all"
KIT = json.load(open(Path(__file__).resolve().parent.parent / "config" / "games" / "valorant.json"))
C = lambda a, b, **kw: dict(src=SRC, seg0=0.0, **{"in": a, "out": b}, **kw)
CAP = lambda t, text, per=0.22, dur=2.2: {"t": t, "gfx": "caption", "params": {"text": text, "y": 0.10, "size": 1920 * 0.048, "per": per, "dur": dur}}
SB = lambda t, us, them, rnd, mode="ASCENT", dur=3.6: {"t": t, "gfx": "scoreboard", "params": {"side": "center", "y": 0.205, "mode": mode,
        "events": [{"t": 0, "us": us[0], "them": them[0], "round": rnd}, {"t": 0.9, "us": us[1], "them": them[1], "round": rnd + 1}], "dur": dur}}
BADGE = lambda t, text, sub, dur=2.2: {"t": t, "gfx": "badge", "params": {"text": text, "sub": sub, "keepcase": True, "y": 0.745, "size": 0.06, "dur": dur}}


def SLOW(t0, hit, a, b, s=0.28):
    h = hit - t0
    return [[0, 1.0], [h - a, 1.0], [h - a * 0.45, s], [h + b * 0.5, s], [h + b, 1.0]]


m = lambda n: str(MUS / n)
SHORTS = {
    # 1. clutch payoff — hook = stakes, payoff in slow-mo
    "s1_my_round": dict(tag="VALORANT  ·  ASCENT  ·  10–10", music=(m("tricksntraps - Wicked Beast.ogg"), 163.9, "hit"), clips=[
        C(4664.6, 4667.6, events=[CAP(4664.6, "10–10. My round.", 0.2, 2.6), SB(4664.8, (10, 10), (10, 10), 21, dur=2.8)]),
        C(4622.0, 4631.0, tin="whip", events=[{"t": 4622.0, "sfx": "whoosh-for-whip-zoom", "gain": -10}, {"t": 4629.0, "punch": 1.1},
                                             {"t": 4629.0, "sfx": "deep-bass-thump", "gain": -8}]),
        C(4664.0, 4678.0, ramp=SLOW(4664.0, 4674.0, 1.0, 1.4), tin="whip", events=[{"t": 4670.0, "punch": 1.1},
            {"t": 4670.0, "sfx": "deep-bass-thump", "gain": -8}, {"t": 4673.4, "sfx": "reverse-whoosh", "gain": -8},
            {"t": 4673.6, "dip": 0.0}, {"t": 4674.0, "punch": 1.12}, {"t": 4674.0, "sfx": "cinematic-braam", "gain": -6},
            {"t": 4674.0, "mark": "hit"}, BADGE(4674.6, "3K", "Round-winner  ·  11–10", 2.6), SB(4676.0, (10, 11), (10, 10), 21, dur=2.6)]),
    ]),
    # 2. time-compressed collapse — 7 losses in ~25 s
    "s2_seven_straight": dict(tag="VALORANT  ·  ASCENT  ·  RANKED", music=(m("tricksntraps - Currents.ogg"), 119.9, "low"), clips=[
        C(2946.0, 2951.0, events=[CAP(2946.0, "5–0 up. Then this.", 0.2, 2.8), SB(2946.2, (4, 5), (0, 0), 5, dur=3.2)]),
        C(3070.0, 3074.5, tin="whip", events=[SB(3070.2, (5, 5), (0, 1), 6, dur=2.6)]),
        C(3186.0, 3193.0, tin="whip", events=[SB(3189.0, (5, 5), (1, 2), 7, dur=2.6)]),
        C(3283.5, 3289.0, tin="whip", events=[SB(3284.6, (5, 5), (2, 3), 8, dur=2.6)]),
        C(3379.5, 3385.5, tin="whip", events=[SB(3381.0, (5, 5), (3, 4), 9, dur=2.6), {"t": 3381.0, "mark": "low"}]),
        C(3474.0, 3480.0, tin="whip", events=[SB(3475.5, (5, 5), (4, 5), 10, dur=2.6)]),
        C(3553.5, 3559.5, tin="whip", events=[SB(3555.0, (5, 5), (5, 6), 11, dur=2.6)]),
        C(3663.0, 3671.0, tin="flash", events=[SB(3666.0, (5, 5), (6, 7), 12, dur=3.0), {"t": 3667.0, "push": 1.06},
                                              CAP(3668.0, "Seven. In a row.", 0.22, 2.8)]),
    ]),
    # 3. teammate spotlight — same teammate clutches twice
    "s3_two_clutches": dict(tag="VALORANT  ·  ASCENT  ·  9–9", music=(m("tricksntraps - Tribal Chaos.ogg"), 23.4, "c1"), clips=[
        C(4486.0, 4489.5, events=[CAP(4486.0, "Same teammate. Two clutches.", 0.18, 3.0)]),
        C(4333.0, 4348.0, tin="whip", events=[SB(4333.2, (8, 8), (9, 9), 18, dur=3.0), {"t": 4342.0, "push": 1.06},
                                             {"t": 4344.6, "mark": "c1"}, BADGE(4344.8, "CLUTCH", "9–9")]),
        C(4476.0, 4492.0, tin="whip", events=[{"t": 4484.0, "push": 1.06}, BADGE(4488.0, "CLUTCH ×2", "Next round  ·  10–9", 2.6),
                                             SB(4489.0, (9, 10), (9, 9), 19, dur=2.8)]),
    ]),
    # 4. montage — Bind stomp, scoreboard racing to 13
    "s4_thirteen_one": dict(tag="VALORANT  ·  BIND  ·  RANKED", music=(m("Holizna - Legends.mp3"), 110.5, "vic"), clips=[
        C(2219.0, 2222.6, events=[CAP(2219.0, "Iron 3 lobby: 13–1.", 0.2, 2.6)]),
        C(1018.0, 1026.0, tin="whip", events=[SB(1022.6, (0, 1), (0, 0), 1, mode="BIND", dur=2.6)]),
        C(1106.0, 1112.5, tin="whip", events=[SB(1110.2, (1, 2), (0, 0), 2, mode="BIND", dur=2.4)]),
        C(1347.0, 1356.0, tin="whip", events=[BADGE(1352.2, "CLUTCH", "Teammate"), SB(1353.6, (3, 4), (1, 1), 5, mode="BIND", dur=2.2)]),
        C(1418.0, 1427.0, ramp=SLOW(1418.0, 1424.0, 0.9, 1.2), tin="whip", events=[{"t": 1424.0, "punch": 1.1},
            {"t": 1423.7, "dip": 0.0}, {"t": 1424.0, "sfx": "deep-bass-thump", "gain": -8}, BADGE(1425.0, "FLAWLESS", "5–1")]),
        C(1626.5, 1631.5, tin="zoom", events=[SB(1629.0, (6, 7), (1, 1), 8, mode="BIND", dur=2.4)]),
        C(1722.0, 1727.0, tin="whip", events=[SB(1724.0, (7, 8), (1, 1), 9, mode="BIND", dur=2.4)]),
        C(1985.5, 1991.0, tin="whip", events=[SB(1987.8, (10, 11), (1, 1), 12, mode="BIND", dur=2.4)]),
        C(2213.0, 2224.0, tin="flash", events=[{"t": 2216.0, "push": 1.06}, {"t": 2222.0, "mark": "vic"},
                                              {"t": 2222.0, "sfx": "cinematic-braam", "gain": -6}, SB(2220.8, (12, 13), (1, 1), 14, mode="BIND", dur=3.0)]),
    ]),
    # 5. heartbreak — up 11-10, lose three straight
    "s5_up_eleven_ten": dict(tag="VALORANT  ·  ASCENT  ·  MATCH POINT", music=(m("tricksntraps - Space Collisions.ogg"), 28.9, "mp"), clips=[
        C(4672.5, 4677.0, events=[CAP(4672.5, "We were up 11–10…", 0.2, 2.8), SB(4674.0, (10, 11), (10, 10), 21, dur=2.8)]),
        C(4733.0, 4746.0, tin="whip", events=[{"t": 4743.0, "punch": 1.08}, SB(4744.0, (11, 11), (10, 11), 22, dur=2.8)]),
        C(4906.0, 4920.0, tin="whip", events=[SB(4909.0, (11, 11), (11, 12), 23, dur=3.0), {"t": 4914.0, "push": 1.06},
                                             {"t": 4915.0, "mark": "mp"}, CAP(4915.4, "Their match point.", 0.2, 2.6)]),
        C(4995.0, 5011.5, events=[{"t": 5004.0, "push": 1.06}, {"t": 5008.6, "dip": 0.0}, SB(5009.2, (11, 11), (12, 13), 24, dur=2.4)]),
        C(5045.0, 5050.0, tin="flash", events=[{"t": 5045.2, "push": 1.05}, {"t": 5045.0, "sfx": "deep-bass-thump", "gain": -8}]),
    ]),
}


def build(sid, spec):
    work = ROOT / sid; work.mkdir(parents=True, exist_ok=True)
    out = OUTD / f"Valorant 2026-12-17 - {sid}.mp4"
    edl = {"clips": spec["clips"], "work_res": [1280, 720], "grade": KIT["grade"], "freeze": 0.0}
    info, events, total = P.build_map(edl)
    assert total < 58.0, (sid, total)
    M = {e["mark"]: e["T"] for e in events if "mark" in e}
    print(sid, "duration", round(total, 2), M, flush=True)
    f, a, mk = spec["music"]
    edl["music"] = [{"file": f, "start": 0.0, "end": total, "anchor": [a, M[mk]], "gain": -10, "fade_in": 0.05, "fade_out": 0.5}]
    edl["sfx"] = [{"name": "short-pop", "T": e["T"] + 0.05, "gain": -15} for e in events if e.get("gfx") == "caption"]
    edl["sfx"] += [{"name": "soft-ui-button-click", "T": e["T"] + 0.9, "gain": -13} for e in events if e.get("gfx") == "scoreboard"]
    gdir = work / "gfx"; gdir.mkdir(exist_ok=True)
    r, files = None, []
    for i, e in enumerate([e for e in events if "gfx" in e]):
        g = gdir / f"g{i:02d}_{e['gfx']}.mov"
        if not g.exists():
            r = r or mograph.Renderer(1080, 1920)
            mograph.render(e["gfx"], dict(e["params"], brand=KIT["brand"]), g, w=1080, h=1920, samples=4, renderer=r)
        files.append({"file": str(g), "T": e["T"]})
    if r: r.close()
    W, H = edl["work_res"]
    for i, c in enumerate(edl["clips"]):
        P.render_clip(c, i, work, W, H)
    tl = work / "timeline.mp4"
    (work / "list.txt").write_text("".join(f"file '{work / f'clip_{i:03d}.mp4'}'\n" for i in range(len(edl["clips"]))))
    P.run(["ffmpeg", "-nostdin", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", str(work / "list.txt"), "-c", "copy", str(tl)])
    fxv = P.fx_pass(edl, info, events, tl, work / "fx.mp4", W, H, 0.0)
    audio = P.build_audio(edl, info, events, total, work, 0.0)
    P.master_vertical(fxv, audio, files, out, grade=KIT["grade"], tag=spec["tag"], accent=KIT["short_tag_accent"])
    print("DONE", out, flush=True)


if __name__ == "__main__":
    OUTD.mkdir(parents=True, exist_ok=True)
    ids = list(SHORTS) if WHICH == "all" else WHICH.split(",")
    if len(ids) > 1:
        from concurrent.futures import ProcessPoolExecutor
        import subprocess
        procs = [subprocess.Popen([sys.executable, __file__, SRC, str(ROOT), str(OUTD), str(MUS), sid]) for sid in ids]
        sys.exit(max(p.wait() for p in procs))
    build(ids[0], SHORTS[ids[0]])
