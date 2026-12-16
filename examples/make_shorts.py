import json, sys
sys.path.insert(0, ".")
from hl import planner
from hl.util import MEDIA_ROOT, load_json
D = MEDIA_ROOT / "4_Review/GTA VI 2026-12-16/v4"
dur = load_json(MEDIA_ROOT / "4_Review/GTA VI 2026-12-16/job.json")["probe"]["duration"]
for name, c in json.load(open(D / "shorts.json")).items():
    e = planner.build_edl(c, MEDIA_ROOT / "5_Music Library/Original", fmt="short")
    e["end_fade"] = False
    err, warn = planner.validate(e, dur)
    print(name, e["_duration"], err, warn)
    json.dump(e, open(D / f"edl_{name}.json", "w"), indent=1, default=lambda o: o.item() if hasattr(o, "item") else str(o))
