import numpy as np, sys
from PIL import Image, ImageDraw
sys.path.insert(0,'.')
from outline_pose_3d import project, stain, post, plate
from outline_pose_from_22_08 import WORLD
N='E:/Projects/bunker-media/case_frames/nb3/'; P='E:/Projects/Detective-game-BUNKER/.claude/worktrees/bunker-places-582cd8/.preview/nb3/'
im=Image.open(N+'N3-22b_22-07.jpg').convert('RGB'); W,H=im.size
p=project('22-07',[np.array([w[0],w[1],0.0]) for w in WORLD],W,H)
chk=im.copy(); d=ImageDraw.Draw(chk); d.line(p+[p[0]],fill=(0,255,255),width=5)
for poly,col in [(stain,(255,0,0)),(plate,(255,0,255))]:
    q=project('22-07',poly,W,H); d.line(q+[q[0]],fill=col,width=4)
q=project('22-07',post,W,H); d.line(q,fill=(0,255,0),width=4)
chk.resize((W//2,H//2)).save('chk07b.jpg',quality=88)
ImageDraw.Draw(im).line(p+[p[0]],fill=(112,110,104),width=15,joint='curve')
im.save(P+'2_guide08pose_22-07.jpg',quality=95); im.resize((W//2,H//2)).save('g07b.jpg',quality=88)
