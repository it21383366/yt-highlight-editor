import sys,json; sys.path.insert(0,"/home/claude/yt-highlight-editor")
import numpy as np
from hl import mograph
p=json.load(open("lab_path.json")); a=np.array(p)
k=7; sm=[ [a[i,0], a[max(0,i-k):i+k+1,1].mean(), a[max(0,i-k):i+k+1,2].mean()] for i in range(len(a))]
r=mograph.Renderer(1920,1080)
jobs=[("episode_title",{"title":"Pawn Shop Spree","tag":"EPISODE 01  ·  VICE CITY","sub":"4 shops. 1 afternoon.","dur":4.3},"g1.mov"),
("chapter",{"num":"02","title":"Vice City Pawn","sub":"Pawn shop 2 of 4"},"g2.mov"),
("counter",{"label":"CASH","events":[{"t":0,"value":2316},{"t":1.1,"value":3634}],"dur":4.1},"g3.mov"),
("label",{"title":"Rental Lambo","sub":"Not insured","path":sm,"dur":3.1},"g4.mov"),
("endcard",{"title":"Vice City: Robbed","stats":[{"label":"Cash","value":10697,"money":True},{"label":"Pawn shops","value":4},{"label":"Cars wrecked","value":3}],"next":"Next episode: the yacht","dur":5.3},"g5.mov")]
for n,pp,o in jobs: mograph.render(n,pp,o,samples=5,renderer=r)
r.close(); print("GFX DONE")
