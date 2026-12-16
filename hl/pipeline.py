"""Resumable pipeline. Every stage skips work already on disk, so it can run in short bursts."""
import datetime as dt
import html
import shutil
from pathlib import Path

import numpy as np

from . import analyze, render
from .plan import auto_chapters, kept_segments, pick_shorts, preselect
from .probe import probe
from .score import build_score, find_candidates
from .util import (HISTORY, LONG_DIR, MEDIA_ROOT, RAW_DIR, SHORTS_DIR, WORK_DIR, Budget, fmt_ts,
                   load_json, load_profile, safe_name, save_json, settings)


class OutOfTime(Exception):
    pass


def wd(name):
    return WORK_DIR / name


def job(name):
    j = load_json(wd(name) / "job.json")
    if not j:
        raise SystemExit(f"No job named '{name}'. Run:  python3 -m hl new <video> --game <game>")
    return j


def src_path(j):
    p = Path(j["source"])
    return p if p.is_absolute() else MEDIA_ROOT / p


# ---------------- setup ----------------

def new(video, game, name=None):
    v = Path(video)
    if not v.exists():
        cand = RAW_DIR / video
        if cand.exists():
            v = cand
        else:
            raise SystemExit(f"Video not found: {video}")
    v = v.resolve()
    name = safe_name(name or v.stem)
    d = wd(name)
    d.mkdir(parents=True, exist_ok=True)
    info = probe(v)
    try:
        rel = str(v.relative_to(MEDIA_ROOT.resolve()))
    except ValueError:
        rel = str(v)
    prof = load_profile(game)
    save_json(d / "job.json", {"name": name, "source": rel, "game": game, "profile": prof["profile_key"],
                               "probe": info, "created": dt.datetime.now().isoformat(timespec="seconds")})
    print(f"Job '{name}' created: {info['width']}x{info['height']} @ {info['fps']:.2f} fps, "
          f"{fmt_ts(info['duration'], True)} long, HDR={info['hdr']}, profile={prof['profile_key']}")
    return name


# ---------------- stages ----------------

def stage_features(name, budget):
    j = job(name)
    src, dur = src_path(j), j["probe"]["duration"]
    fdir = wd(name) / "features"
    fdir.mkdir(exist_ok=True)
    from . import detect
    for kind, chunk, fn, est in (("a", analyze.AUDIO_CHUNK, analyze.audio_chunk, 25),
                                 ("v", analyze.VIDEO_CHUNK, analyze.video_chunk, 40),
                                 ("m", 1800, detect.music_chunk, 20),
                                 ("u", 900, detect.ui_chunk, 60)):
        for i, t0 in enumerate(np.arange(0, dur, chunk)):
            out = fdir / f"{kind}_{i:04d}.npz"
            if out.exists():
                continue
            if not budget.allows(est):
                raise OutOfTime(f"features {kind} chunk {i}")
            np.savez(out, **fn(src, float(t0), float(min(chunk, dur - t0))))
            print(f"  features {kind} {fmt_ts(t0, True)} done")


def _load_features(name, dur):
    fdir = wd(name) / "features"
    audio = {k: [] for k in ("rms_db", "flux", "hf", "lf_db")}
    afiles = sorted(fdir.glob("a_*.npz"))
    n = int(round(analyze.AUDIO_CHUNK / 0.1))
    for p in afiles:
        z = np.load(p)
        for k in audio:
            a = z[k]
            # pad each chunk to its nominal length so timing never drifts
            if p != afiles[-1] and len(a) < n:
                a = np.r_[a, np.full(n - len(a), np.nan if k != "flux" else 0)]
            audio[k].append(a[:n])
    audio = {k: np.concatenate(v) if v else np.zeros(0) for k, v in audio.items()}
    vid = {k: [] for k in ("t", "mean", "std", "diff")}
    for p in sorted(fdir.glob("v_*.npz")):
        z = np.load(p)
        for k in vid:
            vid[k].append(z[k])
    vid = {k: np.concatenate(v) if v else np.zeros(0) for k, v in vid.items()}
    extra = {}
    for kind in ("m", "u"):
        parts = [dict(np.load(p)) for p in sorted(fdir.glob(f"{kind}_*.npz"))]
        if parts:
            extra[kind] = {k: np.concatenate([q[k] for q in parts]) for k in parts[0]}
    vid["_extra"] = extra
    return audio, vid


def stage_plan(name, budget):
    d = wd(name)
    if (d / "plan.json").exists():
        return
    j = job(name)
    prof = load_profile(j["game"])
    st = settings()
    target = (st.get("long_min_s", 900), st.get("long_max_s", 1200))
    dur = j["probe"]["duration"]
    audio, vid = _load_features(name, dur)
    sc = build_score(audio, vid, dur, prof)
    np.savez(d / "score.npz", t=sc["t"], score=sc["score"], dead=sc["dead"])
    cands = find_candidates(sc, dur, prof, max_total=target[1] * 2.2)
    plan = {"name": name, "game": j["game"], "profile": prof["profile_key"], "probe": j["probe"],
            "approved": False, "dead_share": round(sc["dead_share"], 3), "music_share": round(sc.get("music_share", 0), 3), "candidates": cands,
            "cold_open": {"enabled": True, "text": ""},
            "endcard": {"enabled": True, "seconds": 15},
            "long": {"titles": [], "description": "", "tags": prof.get("tags", [])},
            "notes": []}
    preselect(plan, prof, target)
    pick_shorts(plan, prof, count=st.get("shorts_per_stream", 5))
    save_json(d / "plan.json", plan)
    print(f"  plan: {len(cands)} candidates, ~{plan['long_estimate_s']/60:.1f} min preselected, "
          f"{len(plan['shorts'])} Shorts, dead time {sc['dead_share']*100:.0f}%")


def stage_review(name, budget):
    d = wd(name)
    plan = load_json(d / "plan.json")
    src = src_path(job(name))
    sdir = d / "sheets"
    sdir.mkdir(exist_ok=True)
    for c in plan["candidates"]:
        out = sdir / f"{c['id']}.jpg"
        if out.exists():
            continue
        if not budget.allows(8):
            raise OutOfTime("review sheets")
        render.review_sheet(src, c, out)
    write_review_html(name)


def write_review_html(name):
    d = wd(name)
    plan = load_json(d / "plan.json")
    short_ids = {s["candidate"]: s["n"] for s in plan.get("shorts", [])}
    rows = []
    for c in plan["candidates"]:
        tag = ("KEEP" if c.get("keep") else "skip") + (f" · SHORT {short_ids[c['id']]}" if c["id"] in short_ids else "")
        rows.append(f"<div class='c {'k' if c.get('keep') else ''}'><h3>{c['id']} — {html.escape(tag)} — "
                    f"rank {c['rank']} — {fmt_ts(c['start'], True)} to {fmt_ts(c['end'], True)} "
                    f"({c['end']-c['start']:.0f}s)</h3><img src='sheets/{c['id']}.jpg' loading='lazy'></div>")
    (d / "review.html").write_text(
        "<!doctype html><meta charset='utf-8'><title>Review " + html.escape(name) + "</title>"
        "<style>body{background:#111;color:#eee;font:14px system-ui;margin:20px}"
        ".c{margin:0 0 18px;opacity:.55}.c.k{opacity:1}img{max-width:100%}h3{margin:4px 0}</style>"
        f"<h1>{html.escape(name)}</h1><p>Highlighted = in the long video. Edit plan.json to change, "
        "then run <code>python3 -m hl approve</code>.</p>" + "".join(rows))


def build_render_list(plan, prof, dur):
    st = settings()
    segs = auto_chapters(kept_segments(plan, prof["merge_gap"]))
    items = []
    kept = [c for c in plan["candidates"] if c.get("keep")]
    co = plan.get("cold_open", {})
    if co.get("enabled") and kept:
        best = min(kept, key=lambda c: c["rank"])
        s = co.get("start", max(best["start"], best["peak"] - 3.5))
        e = co.get("end", min(best["end"], s + 7.5))
        items.append({"kind": "cold", "start": s, "end": e, "overlay_text": co.get("text", "")})
    prev_end = None
    for s in segs:
        gap_fade = prev_end is not None and s["start"] - prev_end > st.get("dip_to_black_gap_s", 300)
        items.append({"kind": "clip", "start": s["start"], "end": s["end"], "chapter": s.get("chapter", ""),
                      "lower_third": s.get("chapter", "") if st.get("lower_thirds", True) and
                      not s.get("chapter", "").startswith("Part ") else "",
                      "fade_video": bool(gap_fade or (prev_end is None and items)), "ids": s["ids"]})
        prev_end = s["end"]
    ec = plan.get("endcard", {})
    if ec.get("enabled") and segs:
        n = ec.get("seconds", 15)
        a = segs[-1]["end"] + 1 if segs[-1]["end"] + 1 + n <= dur else max(0, segs[-1]["start"])
        items.append({"kind": "endcard", "start": a, "end": min(dur, a + n), "fade_video": True,
                      "text_main": ec.get("text_main", "Thanks for watching"),
                      "text_sub": ec.get("text_sub", "More highlights on the channel")})
    return items


def stage_long(name, budget):
    d = wd(name)
    plan = load_json(d / "plan.json")
    j = job(name)
    info, src = j["probe"], src_path(j)
    prof = load_profile(j["game"])
    final = LONG_DIR / f"{name}.mp4"
    if final.exists():
        return
    if "render" not in plan:
        plan["render"] = {"items": build_render_list(plan, prof, info["duration"])}
        save_json(d / "plan.json", plan)
    items = plan["render"]["items"]
    sdir = d / "segs"
    sdir.mkdir(exist_ok=True)
    files = []
    for i, it in enumerate(items):
        out = sdir / f"seg_{i:03d}.mp4"
        files.append(out)
        if out.exists():
            continue
        est = render.encode_estimate(it["end"] - it["start"], info["fps"])
        if not budget.allows(est):
            raise OutOfTime(f"long segment {i+1}/{len(items)}")
        tmp = out.with_suffix(".part.mp4")
        render.render_segment(src, info, it, tmp)
        tmp.rename(out)
        print(f"  segment {i+1}/{len(items)} ({it['kind']}, {it['end']-it['start']:.0f}s) done")
    raw = d / "long_raw.mp4"
    if not raw.exists():
        if not budget.allows(40):
            raise OutOfTime("concat")
        render.concat(files, d / "long_raw.part.mp4", d / "concat.txt")
        (d / "long_raw.part.mp4").rename(raw)
        print("  concat done")
    meas = d / "loudness.json"
    if not meas.exists():
        if not budget.allows(90):
            raise OutOfTime("loudness measure")
        save_json(meas, render.loudness_measure(raw))
        print("  loudness measured")
    if not budget.allows(120):
        raise OutOfTime("loudness apply")
    LONG_DIR.mkdir(parents=True, exist_ok=True)
    tmp = LONG_DIR / f".{name}.part.mp4"
    render.loudness_apply(raw, load_json(meas), tmp)
    # chapter times from real segment durations
    t, chapters = 0.0, []
    for f, it in zip(files, items):
        if it.get("chapter"):
            chapters.append([round(t, 2), it["chapter"]])
        t += render.duration_of(f)
    plan["render"]["chapters"] = chapters
    plan["render"]["long_duration"] = round(t, 2)
    save_json(d / "plan.json", plan)
    tmp.rename(final)
    print(f"  LONG VIDEO DONE: {final.name} ({fmt_ts(t)})")


def stage_shorts(name, budget):
    d = wd(name)
    plan = load_json(d / "plan.json")
    j = job(name)
    info, src = j["probe"], src_path(j)
    SHORTS_DIR.mkdir(parents=True, exist_ok=True)
    for s in plan.get("shorts", []):
        out = SHORTS_DIR / f"{name} - Short {s['n']}.mp4"
        if out.exists():
            continue
        est = render.encode_estimate(s["end"] - s["start"], info["fps"], vertical=True)
        if not budget.allows(est):
            raise OutOfTime(f"short {s['n']}")
        tmp = SHORTS_DIR / f".{name} - Short {s['n']}.part.mp4"
        render.render_short(src, info, s, tmp)
        tmp.rename(out)
        print(f"  Short {s['n']} done ({s['end']-s['start']:.0f}s)")


def stage_notes(name, budget):
    d = wd(name)
    plan = load_json(d / "plan.json")
    prof = load_profile(plan["game"])
    out = LONG_DIR / f"{name} - upload notes.md"
    lg = plan.get("long", {})
    chapters = _clean_chapters(plan.get("render", {}).get("chapters", []))
    tags = lg.get("tags") or prof.get("tags", [])
    L = [f"# Upload notes: {name}", "", "## Long video", "", f"File: `2_Long Videos/{name}.mp4`", "",
         "### Title options"]
    L += [f"- {t}" for t in (lg.get("titles") or [f"{prof['label']} Stream Highlights"])]
    L += ["", "### Description (paste into YouTube)", "", "```", lg.get("description", "").strip(), ""]
    if len(chapters) >= 3:
        L += [f"{fmt_ts(c[0])} {c[1]}" for c in chapters] + [""]
    L += ["Full stream: <add link to the original live stream>", "",
          " ".join("#" + t.replace(" ", "") for t in tags[:3]), "```", "",
          "### Tags", ", ".join(tags), "",
          "### Checklist",
          "- Thumbnail: use a frame from the cold-open moment; 3-4 words max, big text.",
          "- Add end screen elements over the last 15 s (the blurred end card).",
          "- Link the full stream in the description and pin a comment asking what moment was best.",
          "- Category: Gaming. Set the game title in Studio so it gets the game shelf.", "",
          "## Shorts", ""]
    for s in plan.get("shorts", []):
        title = s.get("title") or f"{(s.get('hook') or 'Clip').strip()} | {prof['label']}"
        L += [f"### Short {s['n']}", f"File: `3_Shorts/{name} - Short {s['n']}.mp4` "
              f"({s['end']-s['start']:.0f}s, from {fmt_ts(s['start'], True)} in the stream)",
              f"- Title: {title} #shorts", f"- Hashtags: " + " ".join("#" + t.replace(" ", "") for t in tags[:3]),
              "- Link the long video as the Short's related video.", ""]
    out.write_text("\n".join(L))
    HISTORY.mkdir(exist_ok=True)
    shutil.copy(d / "plan.json", HISTORY / f"{name}.plan.json")
    print(f"  notes written: {out.name}")


def _clean_chapters(ch):
    """YouTube rules: first at 0:00, each >= 10 s, at least 3."""
    out = []
    for t, label in ch:
        if out and t - out[-1][0] < 10:
            continue
        out.append([t, label])
    if out:
        out[0][0] = 0
    return out


# ---------------- driver ----------------

def run_job(name, budget_s=160):
    budget = Budget(budget_s)
    try:
        stage_features(name, budget)
        stage_plan(name, budget)
        stage_review(name, budget)
        plan = load_json(wd(name) / "plan.json")
        if not plan.get("approved"):
            print(f"WAITING FOR REVIEW: open 4_Review/{name}/review.html, edit plan.json, then "
                  f"`python3 -m hl approve \"{name}\"`")
            return "review"
        stage_long(name, budget)
        stage_shorts(name, budget)
        stage_notes(name, budget)
        print("ALL DONE")
        return "done"
    except OutOfTime as e:
        print(f"PAUSED (time budget) at: {e}. Run the same command again to continue.")
        return "paused"


def approve(name):
    p = wd(name) / "plan.json"
    plan = load_json(p)
    plan["approved"] = True
    save_json(p, plan)
    print("approved")


def reset_render(name):
    """Call after editing an approved plan: drops rendered pieces so they rebuild."""
    d = wd(name)
    plan = load_json(d / "plan.json")
    plan.pop("render", None)
    save_json(d / "plan.json", plan)
    for p in list((d / "segs").glob("*.mp4")) + [d / "long_raw.mp4", d / "loudness.json"]:
        if p.exists():
            p.unlink()
    print("render state cleared (final files in 2_Long Videos / 3_Shorts were left alone)")


def status(name):
    d = wd(name)
    j = job(name)
    dur = j["probe"]["duration"]
    na = len(list((d / "features").glob("a_*.npz"))) if (d / "features").exists() else 0
    nv = len(list((d / "features").glob("v_*.npz"))) if (d / "features").exists() else 0
    import math
    print(f"{name}: audio {na}/{math.ceil(dur/analyze.AUDIO_CHUNK)}, video {nv}/{math.ceil(dur/analyze.VIDEO_CHUNK)}")
    plan = load_json(d / "plan.json")
    if plan:
        sheets = len(list((d / "sheets").glob("*.jpg"))) if (d / "sheets").exists() else 0
        print(f"plan: {len(plan['candidates'])} candidates, sheets {sheets}, approved={plan.get('approved')}")
        if plan.get("render"):
            segs = len(list((d / "segs").glob("seg_*.mp4")))
            print(f"long: {segs}/{len(plan['render']['items'])} segments, final={(LONG_DIR / (name + '.mp4')).exists()}")
        done = sum((SHORTS_DIR / f'{name} - Short {s["n"]}.mp4').exists() for s in plan.get("shorts", []))
        print(f"shorts: {done}/{len(plan.get('shorts', []))}")
