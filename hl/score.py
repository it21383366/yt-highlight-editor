"""Turn raw features into a per-0.5 s "highlight score" and candidate clips."""
import numpy as np

GRID = 0.5  # seconds
A_HOP = 0.1


def _block_baseline(x, block):
    """Cheap rolling median: medians of fixed blocks, linearly interpolated."""
    n = len(x)
    if n == 0:
        return x
    bw = max(1, int(block))
    centers, meds = [], []
    for i in range(0, n, bw):
        seg = x[i:i + bw]
        seg = seg[np.isfinite(seg)]
        if len(seg):
            centers.append(i + len(x[i:i + bw]) / 2)
            meds.append(np.median(seg))
    if not meds:
        return np.zeros(n)
    return np.interp(np.arange(n), centers, meds)


def robust_z(x, baseline_block=None):
    x = np.asarray(x, np.float64)
    x = np.where(np.isfinite(x), x, np.nanmedian(x) if np.isfinite(x).any() else 0)
    base = _block_baseline(x, baseline_block) if baseline_block else np.median(x)
    d = x - base
    mad = np.median(np.abs(d)) * 1.4826 + 1e-6
    return d / mad


def _moving(x, w):
    w = max(1, int(w))
    if w == 1:
        return x.copy()
    k = np.ones(w) / w
    return np.convolve(x, k, mode="same")


def _to_grid(arr, step, n_grid, how="mean"):
    r = int(round(GRID / step))
    m = min(len(arr), n_grid * r)
    a = np.full(n_grid * r, np.nan)
    a[:m] = arr[:m]
    a = a.reshape(n_grid, r)
    with np.errstate(all="ignore"):
        return np.nanmax(a, 1) if how == "max" else np.nanmean(a, 1)


def build_score(audio, video, duration, prof):
    n = int(np.ceil(duration / GRID))
    t = np.arange(n) * GRID
    w = prof["weights"]

    rms = _to_grid(audio["rms_db"], A_HOP, n, "max")
    flux = _to_grid(audio["flux"], A_HOP, n, "mean")
    hf = _to_grid(audio["hf"], A_HOP, n, "mean")
    lf = _to_grid(audio["lf_db"], A_HOP, n, "max")

    feats = {}
    base_blk = 120 / GRID  # 2-minute local baseline: "louder than this part of the stream"
    feats["loud"] = robust_z(rms, base_blk)
    # Sudden rise vs the previous 5 s (jump scares, explosions after quiet)
    prev = _moving(np.nan_to_num(rms, nan=np.nanmedian(rms)), 10)
    prev = np.r_[np.full(5, prev[0]), prev[:-5]]
    feats["rise"] = robust_z(np.nan_to_num(rms - prev))
    feats["flux"] = robust_z(flux, base_blk)
    # Transient density: share of 0.1 s frames that are strong onsets within +-2 s
    fx = audio["flux"]
    thr = np.percentile(fx, 90) if len(fx) else 0
    on = (fx > thr).astype(np.float64)
    dens = _to_grid(_moving(on, 40), A_HOP, n, "mean")
    feats["dens"] = robust_z(dens)
    feats["lf"] = robust_z(lf, base_blk)
    feats["hf"] = robust_z(hf, base_blk)

    # Visual change from keyframes, held forward onto the grid
    if len(video["t"]) > 2:
        idx = np.clip(np.searchsorted(video["t"], t, side="right") - 1, 0, len(video["t"]) - 1)
        vdiff = np.nan_to_num(video["diff"], nan=0)[idx]
        vmean = video["mean"][idx]
        vstd = video["std"][idx]
        feats["vis"] = robust_z(vdiff, base_blk)
    else:
        vdiff = np.full(n, 10.0)
        vmean = np.full(n, 100.0)
        vstd = np.full(n, 40.0)
        feats["vis"] = np.zeros(n)

    score = np.zeros(n)
    for k, wt in w.items():
        if k in feats and wt:
            score += wt * np.clip(feats[k], -2, 6)

    # Dead time: frozen picture (menus, AFK, pause), black/loading, or near-silence
    d = prof["dead"]
    win = int(d["min_secs"] / GRID)
    static = _moving((vdiff < d["vis_diff_max"]).astype(float), win) > 0.9
    dark = vmean < d["dark_max"]
    # absolute silence only (muted / paused / no game audio); steady ambience is NOT dead time
    silent = _moving((np.nan_to_num(rms, nan=-90) < d["silence_db"]).astype(float), int(10 / GRID)) > 0.9
    dead = static | dark | silent
    extra = video.get("_extra", {}) if isinstance(video, dict) else {}
    ui = np.zeros(n, bool)
    music = np.zeros(n, bool)
    if "u" in extra:
        from .detect import ui_flags
        u = extra["u"]
        f = ui_flags(u, prof).astype(float)
        idx = np.clip(np.searchsorted(u["t"], t, side="right") - 1, 0, len(u["t"]) - 1)
        ui = f[idx] > 0
    if "m" in extra:
        from .detect import music_mask
        music = music_mask(extra["m"], t)
    dead = dead | ui
    score = np.where(dead, score - 6, score)
    score = np.where(music, score - prof.get("music_penalty", 2.0), score)

    smooth = _moving(score, 4)      # 2 s
    activity = _moving(score, 12)   # 6 s
    return {"t": t, "score": smooth, "activity": activity, "dead": dead, "feats": feats,
            "dead_share": float(dead.mean()), "ui": ui, "music": music, "music_share": float(music.mean())}


def find_candidates(sc, duration, prof, max_total):
    t, s, act = sc["t"], sc["score"], sc["activity"]
    n = len(s)
    if n == 0:
        return []
    s2 = s.copy()
    stop = max(np.percentile(s, 80), 1.5)
    ext = np.percentile(s, 70)
    pre, post = prof["pre"], prof["post"]
    mx, mn, gap = prof["max_clip"], prof["min_clip"], prof["merge_gap"]
    out, total = [], 0.0
    while total < max_total:
        i = int(np.argmax(s2))
        if not np.isfinite(s2[i]) or s2[i] < stop:
            break
        peak = t[i]
        # action onset: walk back while activity stays elevated (max 3x pre-roll)
        k = i
        while k > 0 and act[k - 1] > ext and peak - t[k - 1] < pre * 3:
            k -= 1
        onset = t[k]
        start = min(peak - pre, onset - 2)
        j = i
        while j + 1 < n and act[j + 1] > ext and t[j + 1] - start < mx:
            j += 1
        end = max(peak + post, t[j] + 1.5)
        start = max(0.0, start)
        end = min(duration, end, start + mx)
        if end - start < mn:
            end = min(duration, start + mn)
        a, b = int(max(0, (start - gap) / 0.5)), int(min(n, (end + gap) / 0.5))
        s2[a:b] = -np.inf
        out.append({"start": round(start, 2), "end": round(end, 2), "peak": round(peak, 2),
                    "onset": round(onset, 2), "score": round(float(s[i]), 2)})
        total += end - start
    out.sort(key=lambda c: -c["score"])
    for r, c in enumerate(out, 1):
        c["rank"] = r
    out.sort(key=lambda c: c["start"])
    for i, c in enumerate(out, 1):
        c["id"] = f"c{i:03d}"
    return out
