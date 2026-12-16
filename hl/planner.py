"""Stage A planner: concept.json (editorial decisions) -> EDL (render instructions) + validation.

The reviewer (Claude) decides WHAT happens: concept, sequences, clips with roles, payoff times,
captions. This module decides HOW it is cut, applying the effect grammar consistently:

- hard cuts by default; continuous footage is joined with a micro crossfade
- an effect transition only for real time/place jumps, at most one every MIN_FX_GAP seconds
- one slow-motion payoff per sequence at most; shake only on impacts; punch-ins on reveals
- mission title at the start of each sequence, deadpan captions at most every CAPTION_GAP s
- music bed per sequence mood, strategic silence around payoffs, triumph sting at the end
- violence-free opening (first 8 s) and no ranges outside the source
"""
import json
from pathlib import Path

MIN_FX_GAP = 14.0
CAPTION_GAP = 10.0  # min seconds between captions (40 dropped real beats in a 4-min cut)
NO_VIOLENCE_UNTIL = 8.0
SEQ_TRANSITIONS = ["whip_l", "zoom", "whip_r", "flash"]


def ui_intervals(features_dir, pad=0.25, min_samples=2):
    """Merged (start, end) source intervals that look like menus/map/weapon wheel (from detect.ui_flags)."""
    import numpy as np
    from .detect import ui_flags
    files = sorted(Path(features_dir).glob("u_*.npz"))
    if not files:
        return []
    parts = [dict(np.load(f)) for f in files]
    u = {k: np.concatenate([q[k] for q in parts]) for k in parts[0]}
    f = ui_flags(u)
    # a menu/map/wheel must persist >= min_samples samples (2 fps -> 1 s); muzzle flashes and damage
    # overlays are brief and must not cut the action they belong to
    keep = f.copy()
    run_start = None
    for i, flag in enumerate(list(f) + [False]):
        if flag and run_start is None:
            run_start = i
        elif not flag and run_start is not None:
            if i - run_start < min_samples:
                keep[run_start:i] = False
            run_start = None
    out = []
    for t, flag in zip(u["t"], keep):
        if not flag:
            continue
        a, b = float(t) - pad, float(t) + 0.5 + pad
        if out and a <= out[-1][1]:
            out[-1][1] = max(out[-1][1], b)
        else:
            out.append([a, b])
    return out


def _minus(a, b, holes, min_len=1.2):
    segs = [[a, b]]
    for h0, h1 in holes:
        nxt = []
        for s0, s1 in segs:
            if h1 <= s0 or h0 >= s1:
                nxt.append([s0, s1])
                continue
            if h0 - s0 >= min_len:
                nxt.append([s0, h0])
            if s1 - h1 >= min_len:
                nxt.append([h1, s1])
        segs = nxt
    return [[float(x), float(y)] for x, y in segs]


def _pick_track(library, mood, used):
    files = sorted(Path(library).glob(f"{mood}_*.wav"))
    if not files:
        files = sorted(Path(library).glob("*.wav"))
    if not files:
        return None, {}
    for f in files:
        if f.name not in used:
            used.add(f.name)
            break
    else:
        f = files[0]
    meta = json.loads(Path(str(f) + ".json").read_text()) if Path(str(f) + ".json").exists() else {}
    return f, meta


def _section_offset(meta, name="main"):
    for s in meta.get("sections", []):
        if s["name"] == name:
            return s["start"]
    return 0.0


def _split_payoff(c):
    """Clip with a slow-mo payoff -> 3 pieces (lead-in 1x, payoff slow, aftermath 1x)."""
    p = c["payoff"]
    a = max(c["start"], p - c.get("slow_pre", 0.35))
    b = min(c["end"], p + c.get("slow_post", 0.9))
    parts = []
    if a - c["start"] > 0.3:
        parts.append({"start": c["start"], "end": a, "speed": 1.0})
    parts.append({"start": a, "end": b, "speed": c.get("slow_speed", 0.5), "slow": True})
    if c["end"] - b > 0.3:
        parts.append({"start": b, "end": c["end"], "speed": 1.0})
    return parts


def build_edl(concept, library, fmt="long", ui=None):
    pieces, music, silences, log = [], [], [], []
    T = 0.0
    last_fx_T = -999.0
    last_caption_T = -999.0
    used_tracks = set()
    seq_tr_i = 0

    def add_piece(p, why=""):
        nonlocal T
        od = (p.get("freeze") or (p["end"] - p["start"]) / p.get("speed", 1.0))
        p["_T"] = T
        pieces.append(p)
        if why:
            log.append(f"{T:7.2f}s  {why}")
        T += od
        return p

    def payoff_out_time(piece_T, src_start, speed, t_src):
        return piece_T + (t_src - src_start) / speed

    # ---------------- hook
    hk = concept.get("hook")
    hooks = hk if isinstance(hk, list) else ([hk] if hk else [])
    for hi, hk in enumerate(hooks):
        parts = _split_payoff(hk) if hk.get("payoff") and "slowmo" in hk.get("fx", []) else [dict(hk)]
        for i, part in enumerate(parts):
            q = {"start": part["start"], "end": part["end"], "speed": part.get("speed", 1.0),
                 "tin": "cut", "xf": 0.04 if i else (0.08 if hi else 0.0), "fx": []}
            if hk.get("cx") is not None:
                q["cx"] = hk["cx"]
            if part.get("slow"):
                q["fx"].append({"type": "push", "amount": 0.08})
            for it in hk.get("impacts", []):
                if part["start"] <= it <= part["end"]:
                    q["fx"].append({"type": "shake", "at": it, "amp": 18, "dur": 0.65})
            q["_violent"] = bool(hk.get("violent"))
            if i == 0 and hk.get("caption"):
                q["title"] = {"kind": "pop", "text": hk["caption"], "at": 0.1, "dur": hk.get("caption_dur", 2.2),
                              "scale": hk.get("caption_scale", 1.0)}
                last_caption_T = T
            add_piece(q, f"hook {'slow-mo payoff' if part.get('slow') else 'clip'}")
        last_fx_T = T
    hk = hooks[0] if hooks else None

    # ---------------- sequences
    for si, seq in enumerate(concept["sequences"]):
        seq_start_T = T
        slowmo_used = False
        prev_end = None
        pending_title = ({"kind": "mission", "text": seq["name"], "sub": seq.get("sub", ""), "at": 0.45, "dur": 3.0}
                         if seq.get("title", True) and fmt == "long" else None)
        clips = []
        for c in seq["clips"]:
            if ui and c.get("exclude_ui", True):
                subs = _minus(c["start"], c["end"], ui)
                if len(subs) != 1 or abs(subs[0][0] - c["start"]) > 0.01 or abs(subs[0][1] - c["end"]) > 0.01:
                    log.append(f"         UI screens removed from {c['start']:.1f}-{c['end']:.1f}: kept {[(round(a,1), round(b,1)) for a, b in subs]}")
                for k, (a, b) in enumerate(subs):
                    cc = dict(c, start=a, end=b)
                    if k > 0:
                        cc.pop("caption", None)
                    clips.append(cc)
            else:
                clips.append(c)
        for ci, c in enumerate(clips):
            speed = c.get("speed", 1.0 if c.get("role") != "travel" else 1.8)
            # transition into this clip
            if ci == 0:
                if si == 0 and not hk:
                    tin = "cut" if fmt == "short" else "black"
                else:
                    tin = seq.get("transition") or SEQ_TRANSITIONS[seq_tr_i % len(SEQ_TRANSITIONS)]
                    seq_tr_i += 1
                why = f"sequence '{seq['name']}' opens with {tin}"
                last_fx_T = T
            else:
                gap = c["start"] - prev_end
                if abs(gap) < 0.5:
                    tin, why = "cut", "continuous"
                elif gap < 60 or T - last_fx_T < MIN_FX_GAP:
                    tin, why = "cut", f"jump cut ({gap:.0f}s skipped)"
                else:
                    tin = c.get("transition", "zoom")
                    why = f"{tin}: time jump {gap:.0f}s"
                    last_fx_T = T
            xf = 0.04 if tin == "cut" and prev_end is not None and abs(c["start"] - prev_end) < 0.5 else None
            fx_hints = c.get("fx", [])
            parts = [{"start": c["start"], "end": c["end"], "speed": speed}]
            if c.get("payoff") and "slowmo" in fx_hints and not slowmo_used:
                parts = _split_payoff(c)
                slowmo_used = True
            for pi, part in enumerate(parts):
                q = {"start": part["start"], "end": part["end"], "speed": part.get("speed", speed),
                     "tin": tin if pi == 0 else "cut", "fx": []}
                if pi == 0 and xf is not None:
                    q["xf"] = xf
                if pi > 0:
                    q["xf"] = 0.04
                od_here = (part["end"] - part["start"]) / q["speed"]
                if pending_title and od_here >= 3.6:
                    q["title"] = pending_title
                    pending_title = None
                p = c.get("payoff")
                if p and part["start"] <= p <= part["end"]:
                    if "shake" in fx_hints:
                        q["fx"].append({"type": "shake", "at": p + 0.1, "amp": c.get("shake_amp", 14), "dur": 0.55})
                    if "punch" in fx_hints:
                        q["fx"].append({"type": "punch", "at": p - 0.1, "amount": c.get("punch", 0.12), "dur": 0.8})
                    if c.get("silence", True) and "slowmo" in fx_hints:
                        silences.append({"at": T + (p - part["start"]) / q["speed"], "pre": 0.5, "post": 1.4})
                for it in c.get("impacts", []):
                    if part["start"] <= it <= part["end"]:
                        q["fx"].append({"type": "shake", "at": it, "amp": c.get("shake_amp", 16), "dur": 0.6})
                if "push" in fx_hints and pi == 0:
                    q["fx"].append({"type": "push", "amount": 0.05})
                cap = c.get("caption")
                if cap and not q.get("title") and (c.get("caption_force") or T - last_caption_T >= CAPTION_GAP):
                    at = c.get("caption_at", 0.6)
                    # caption time is relative to the clip; place it in the part that contains it
                    part_off = (part["start"] - c["start"]) / q["speed"] if pi else 0.0
                    rel = at - part_off if pi else at
                    if 0 <= rel <= od_here - 1.8:
                        q["title"] = {"kind": "pop", "text": cap, "at": rel, "dur": min(2.8, od_here - rel),
                                      "scale": c.get("caption_scale", 1.0)}
                        last_caption_T = T
                if c.get("cx") is not None:
                    q["cx"] = c["cx"]
                q["_violent"] = bool(c.get("violent")) and (p is None or part["end"] > p - 0.5)
                add_piece(q, f"{seq['name']} clip {ci+1} ({c.get('role','')}) {why if pi == 0 else 'payoff split'}")
            prev_end = c["end"]
        # music: sequences sharing a "music_group" continue one bed; beds overlap by 1.2 s (crossfade)
        if seq.get("mood") and library:
            grp = seq.get("music_group", f"seq{si}")
            if music and music[-1].get("_group") == grp:
                music[-1]["end"] = T + 0.8
            else:
                f, meta = _pick_track(library, seq["mood"], used_tracks)
                if f:
                    st = max(0.0, seq_start_T - 0.6)
                    music.append({"file": str(f), "start": st, "end": T + 0.8, "offset": _section_offset(meta, seq.get("music_section", "main")),
                                  "rel_db": seq.get("music_db", -9), "fade_in": 1.2, "fade_out": 1.4, "_group": grp})
                    log.append(f"{st:7.2f}s  music {f.name} ({seq['mood']}, group {grp})")

    # ---------------- ending
    end = concept.get("ending")
    if end:
        q = {"freeze": end.get("dur", 3.6), "at": end["freeze_at"], "tin": "flash",
             "title": {"kind": "complete", "text": end["text"], "sub": end.get("sub", ""), "at": 0.15, "dur": end.get("dur", 3.6) - 0.15}}
        start_T = T
        add_piece(q, "ending freeze + complete card")
        if fmt == "long" and library:
            f, meta = _pick_track(library, "triumph", used_tracks)
            if f:
                music.append({"file": str(f), "start": max(0, start_T - 0.05), "end": T, "offset": _section_offset(meta, "main"),
                              "rel_db": -4, "fade_in": 0.05, "fade_out": 1.5})

    edl = {"format": fmt, "end_fade": fmt == "long", "pieces": pieces, "music": music, "silences": silences,
           "duck": {"ratio": 0.8, "max_db": 14}, "_log": log, "_duration": round(T, 2)}
    return edl


def validate(edl, source_duration):
    errs, warns = [], []
    T = 0.0
    for i, p in enumerate(edl["pieces"]):
        if "freeze" in p:
            if not (0 <= p["at"] <= source_duration):
                errs.append(f"piece {i}: freeze time outside source")
            od = p["freeze"]
        else:
            if not (0 <= p["start"] < p["end"] <= source_duration):
                errs.append(f"piece {i}: range {p['start']}-{p['end']} outside source")
            sp = p.get("speed", 1.0)
            if not (0.25 <= sp <= 6):
                errs.append(f"piece {i}: speed {sp} out of bounds")
            od = (p["end"] - p["start"]) / sp
            if od < 0.25:
                warns.append(f"piece {i}: very short ({od:.2f}s)")
        if p.get("_violent") and T < NO_VIOLENCE_UNTIL:
            errs.append(f"piece {i}: violent content at {T:.1f}s (< {NO_VIOLENCE_UNTIL}s ad-safety window)")
        t = p.get("title")
        if t and t.get("kind") == "pop" and len(t["text"].split()) > 6:
            warns.append(f"piece {i}: caption longer than 6 words")
        T += od
    for m in edl.get("music", []):
        if not Path(m["file"]).exists():
            errs.append(f"music file missing: {m['file']}")
    fx_T = [pp["_T"] for pp in edl["pieces"] if pp.get("tin") not in ("cut", None)]
    dense = [b for a, b in zip(fx_T, fx_T[1:]) if b - a < 6]
    if dense:
        warns.append(f"{len(dense)} effect transitions closer than 6 s")
    return errs, warns
