import json, sys
sys.path.insert(0, ".")
from hl import planner
from hl.util import MEDIA_ROOT, load_json
D = MEDIA_ROOT / "4_Review/GTA VI 2026-12-16/v4"
c = json.load(open(D / "concept.json"))
dur = load_json(MEDIA_ROOT / "4_Review/GTA VI 2026-12-16/job.json")["probe"]["duration"]
ui = planner.ui_intervals(MEDIA_ROOT / "4_Review/GTA VI 2026-12-16/features")
e = planner.build_edl(c, MEDIA_ROOT / "5_Music Library/Original", ui=ui)
err, warn = planner.validate(e, dur)
print("duration", e["_duration"], "pieces", len(e["pieces"]), "errors", err, "warnings", warn)
print("\n".join(e["_log"]))
json.dump(e, open(D / "edl_long.json", "w"), indent=1, default=lambda o: o.item() if hasattr(o, "item") else str(o))
