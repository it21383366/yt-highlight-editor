import sys,subprocess; sys.path.insert(0,"/home/claude/yt-highlight-editor")
from hl import mograph
F="/home/claude/yt-highlight-editor/assets/fonts/ofl"
A=f"{F}/Anton-Regular.ttf"; S=f"{F}/SairaCondensed-Bold.ttf"
def run(c): subprocess.run(["ffmpeg","-nostdin","-v","error","-y"]+c,check=True)
def slate(out,t1,t2,dur=2.4):
    run(["-f","lavfi","-i",f"color=c=0x0B1026:s=1920x1080:r=30:d={dur}","-vf",
      f"drawtext=fontfile={A}:text='{t1}':fontsize=110:fontcolor=white:x=(w-tw)/2:y=h/2-120:alpha='min(1,t*3)',"
      f"drawbox=x=(iw-500)/2:y=ih/2+20:w=500:h=8:color=0xFF3D8B:t=fill,"
      f"drawtext=fontfile={S}:text='{t2}':fontsize=40:fontcolor=0xFF9A3D:x=(w-tw)/2:y=h/2+60:alpha='min(1,max(0,t*3-0.5))'",
      "-c:v","libx264","-crf","16","-pix_fmt","yuv420p",out])
def tag(src,out,text,color):
    run(["-i",src,"-vf",f"drawbox=x=40:y=980:w=560:h=64:color=black@0.6:t=fill,drawtext=fontfile={S}:text='{text}':fontsize=40:fontcolor={color}:x=60:y=990",
         "-c:v","libx264","-crf","16","-pix_fmt","yuv420p",out])
slate("s0.mp4","PREMIUM ENGINE  -  TEST 1","TITLES  +  AI SLOW MOTION   ·   BEFORE vs AFTER",3.0)
slate("s1.mp4","TITLES  -  BEFORE","what v9 used (subtitle engine)")
tag("titles_old.mp4","p1.mp4","BEFORE  ·  v9 titles","white")
slate("s2.mp4","TITLES  -  AFTER","new motion-graphics kit  ·  real motion blur")
mograph.overlay("bg_titles.mp4",[("g1.mov",0.2),("g2.mov",4.6),("g3.mov",7.6),("g4.mov",11.8),("g5.mov",15.0)],"titles_new.mp4")
tag("titles_new.mp4","p2.mp4","AFTER  ·  new engine","0xFF9A3D")
slate("s3.mp4","SLOW MOTION","left: v9 (minterpolate, hard switch)   ·   right: AI RIFE + eased speed ramp")
d1=float(subprocess.check_output(["ffprobe","-v","error","-show_entries","format=duration","-of","csv=p=0","ramp_old.mp4"]))
d2=float(subprocess.check_output(["ffprobe","-v","error","-show_entries","format=duration","-of","csv=p=0","ramp_rife.mp4"]))
D=max(d1,d2)+0.5
run(["-f","lavfi","-i",f"color=c=0x0B1026:s=1920x1080:r=30:d={D}","-i","ramp_old.mp4","-i","ramp_rife.mp4","-filter_complex",
     f"[1:v]tpad=stop_mode=clone:stop_duration={D}[a];[2:v]tpad=stop_mode=clone:stop_duration={D}[b];"
     f"[0:v][a]overlay=290:0:shortest=1[x];[x][b]overlay=1022:0:shortest=1,"
     f"drawtext=fontfile={S}:text='BEFORE  ·  v9':fontsize=44:fontcolor=white:x=290+(608-tw)/2:y=30:box=1:boxcolor=black@0.55:boxborderw=12,"
     f"drawtext=fontfile={S}:text='AFTER  ·  AI SLOW-MO':fontsize=44:fontcolor=0xFF9A3D:x=1022+(608-tw)/2:y=30:box=1:boxcolor=black@0.55:boxborderw=12",
     "-t",str(D),"-c:v","libx264","-crf","16","-pix_fmt","yuv420p","p3.mp4"])
open("list.txt","w").write("".join(f"file '{f}'\n" for f in ["s0.mp4","s1.mp4","p1.mp4","s2.mp4","p2.mp4","s3.mp4","p3.mp4"]))
run(["-f","concat","-safe","0","-i","list.txt","-c:v","libx264","-crf","18","-preset","medium","-pix_fmt","yuv420p","-movflags","+faststart","premium_test1.mp4"])
print("ASSEMBLED")
