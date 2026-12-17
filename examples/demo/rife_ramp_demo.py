import sys; sys.path.insert(0,"/home/claude/yt-highlight-editor")
from hl import rife
S="/mnt/user-data/uploads/YT/Stream Highlights/3_Shorts/GTA VI 2026-12-16 - s5_rental.mp4"
keys=[(0.0,1.0),(3.6,1.0),(4.6,0.25),(6.6,0.25),(7.4,1.0)]
while rife.retime(S,0.0,9.5,"ramp_rife.mp4",keys,width=608,height=1080,fps=30,budget=1500)!="DONE": pass
