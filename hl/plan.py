"""Build the editable plan: which candidates go in the long video and which become Shorts."""
import numpy as np

SHORT_HARD_MAX = 58.0  # claimed Shorts over 60 s get blocked; stay under


def preselect(plan, prof, target):
    """Pick the strongest candidates until the long video hits its target length."""
    cands = plan["candidates"]
    lo, hi = target
    mid = (lo + hi) / 2
    total = 0.0
    for c in sorted(cands, key=lambda c: c["rank"]):
        dur = c["end"] - c["start"]
        if total + dur > hi:
            c["keep"] = False
            continue
        c["keep"] = total < mid
        if c["keep"]:
            total += dur
    plan["long_estimate_s"] = round(total, 1)
    if total < lo:
        plan.setdefault("warnings", []).append(
            f"Only {total/60:.1f} min of strong moments found (target {lo/60:.0f}-{hi/60:.0f}). "
            "Either the stream is short/quiet or thresholds need tuning; the long video will be shorter.")
    return plan


def pick_shorts(plan, prof, count=5, min_spacing=120):
    """Top-scoring moments, spread out across the stream, trimmed for Shorts pacing."""
    chosen = []
    for spacing in (min_spacing, 30):  # relax spacing if the stream is short
        for c in sorted(plan["candidates"], key=lambda c: c["rank"]):
            if len(chosen) >= count:
                break
            if c in chosen or any(abs(c["peak"] - o["peak"]) < spacing for o in chosen):
                continue
            chosen.append(c)
    shorts = []
    smin, smax = prof["short_min"], min(prof["short_max"], SHORT_HARD_MAX)
    dur_total = plan["probe"]["duration"]
    for n, c in enumerate(sorted(chosen, key=lambda c: c["rank"]), 1):
        # Hook in the first ~2 s: start just before the action begins, not long before.
        start = max(c["start"], min(c["onset"], c["peak"] - prof["short_pre"]) - 1.0)
        end = min(c["end"] + 2.0, start + smax)
        end = max(end, c["peak"] + prof["short_post"])
        if end - start < smin:
            end = start + smin
        end = min(end, dur_total, start + smax)
        shorts.append({"n": n, "candidate": c["id"], "start": round(start, 2), "end": round(end, 2),
                       "hook": "", "title": "", "layout": prof["short_layout"], "zoom": prof["short_zoom"]})
    plan["shorts"] = shorts
    return plan


def kept_segments(plan, merge_gap):
    """Chronological kept clips, merging ones that nearly touch so action isn't chopped."""
    keep = sorted([c for c in plan["candidates"] if c.get("keep")], key=lambda c: c["start"])
    segs = []
    for c in keep:
        if segs and c["start"] - segs[-1]["end"] <= merge_gap:
            segs[-1]["end"] = max(segs[-1]["end"], c["end"])
            segs[-1]["ids"].append(c["id"])
            if c.get("chapter") and not segs[-1].get("chapter"):
                segs[-1]["chapter"] = c["chapter"]
        else:
            segs.append({"start": c["start"], "end": c["end"], "ids": [c["id"]], "chapter": c.get("chapter", "")})
    return segs


def auto_chapters(segs, n_target=5):
    """Fallback chapter breaks if none were written during review: split evenly by runtime."""
    if any(s.get("chapter") for s in segs):
        return segs
    total = sum(s["end"] - s["start"] for s in segs)
    step = total / max(1, n_target)
    acc, nxt, part = 0.0, 0.0, 1
    for s in segs:
        if acc >= nxt:
            s["chapter"] = f"Part {part}"
            part += 1
            nxt += step
        acc += s["end"] - s["start"]
    return segs
