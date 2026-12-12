import numpy as np, sys
from PIL import Image, ImageDraw, ImageFilter
sys.path.insert(0,'.'); from outline_pose_3d import project, outline
N='E:/Projects/bunker-media/case_frames/nb3/'; P='E:/Projects/Detective-game-BUNKER/.claude/worktrees/bunker-places-582cd8/.preview/nb3/'
# 22-08 base: N3-23y (стойка) + пол из N3-23b (без старой ленты)
y=Image.open(N+'N3-23y_22-08.jpg').convert('RGB'); b=Image.open(N+'N3-23b_22-08.jpg').convert('RGB')
m=Image.new('L',y.size,0); ImageDraw.Draw(m).rectangle((1030,980,1820,1664),fill=255); m=m.filter(ImageFilter.GaussianBlur(12))
base08=Image.composite(b,y,m); base08.save(N+'N3-23z_22-08_base.jpg',quality=95)
def draw(im,cid,dx,dy,out):
    im=im.copy(); W,H=im.size; p=[(x+dx,y_+dy) for x,y_ in project(cid,outline,W,H)]
    ImageDraw.Draw(im).line(p+[p[0]],fill=(112,110,104),width=int(sys.argv[1]) if len(sys.argv)>1 else 14,joint='curve')
    im.save(P+out,quality=95); im.resize((W//2,H//2)).save(out.replace('.jpg','_s.jpg'),quality=88)
draw(base08,'22-08',110,0,'2_guide3d_22-08.jpg')
draw(Image.open(N+'N3-22b_22-07.jpg').convert('RGB'),'22-07',0,0,'2_guide3d_22-07.jpg')
