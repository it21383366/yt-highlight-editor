import json, sys
sys.path.insert(0, ".")
from hl import edit
from hl.util import MEDIA_ROOT, load_json
D = MEDIA_ROOT / "4_Review/GTA VI 2026-12-16/v4"
info = load_json(MEDIA_ROOT / "4_Review/GTA VI 2026-12-16/job.json")["probe"]
src = str(MEDIA_ROOT / "1_Raw Streams/GTA VI.mp4")
name, out = sys.argv[1], sys.argv[2]
ok = edit.render_edl(src, info, json.load(open(D / f"{name}.json")), out, D / f"work_{name}", budget=float(sys.argv[3]) if len(sys.argv) > 3 else 150)
print("FINISHED" if ok else "CONTINUE")
