import sys, json
sys.path.insert(0, ".")
from hl import edit
from hl.util import load_json, MEDIA_ROOT
V = MEDIA_ROOT/"4_Review/GTA VI 2026-12-16/v3"
info = load_json(MEDIA_ROOT/"4_Review/GTA VI 2026-12-16/job.json")["probe"]
src = str(MEDIA_ROOT/"1_Raw Streams/GTA VI.mp4")
name = sys.argv[1]; out = sys.argv[2]
edit.render_edl(src, info, json.load(open(V/f"{name}.json")), V/out, V/f"work_{name}", budget=150)
