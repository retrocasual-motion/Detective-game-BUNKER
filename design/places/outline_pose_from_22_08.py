"""Принятая поза контура (автор 09.12): обводка ленты с FINAL 22-08 (N3-23y), перенесённая на пол через камеру 22-08 (сдвиг +110 px по пятну)
и сжатая вокруг головы до роста человека (SCALE 0,76: NB растянул контур в глубину до 2,5 м). WORLD — точки на полу в рамке places_v3;
из них — разметка для 22-07 и для кадра Дэна 24-04 (тело в той же позе)."""
import numpy as np, sys, math
from PIL import Image, ImageDraw
sys.path.insert(0,'.')
from outline_pose_3d import project, cams, quat_track, SENS
C=[(175,548),(300,552),(310,620),(345,645),(400,655),(470,632),(462,590),(400,548),(490,525),(538,470),(548,390),(522,362),(478,372),(498,398),(482,440),(432,474),(368,400),(346,315),(330,262),(356,240),(285,246),(282,262),(266,345),(246,370),(128,335),(200,290),(85,268),(50,340),(185,425),(210,490),(150,468),(105,420),(65,392),(28,405),(70,490)]
IMG=[(1000+x,950+y) for x,y in C]
def unproject(cid,pts,W,H,dx,dy,z=0.0):
    c=cams[cid]; pos=np.array(c['pos']); tgt=np.array(c['tgt'])
    M=quat_track(tgt-pos); r=math.radians(c['roll']); Rz=np.array([[math.cos(r),-math.sin(r),0],[math.sin(r),math.cos(r),0],[0,0,1]]); M=M@Rz
    f=c['lens']/SENS[c['dev']]*W; out=[]
    for u,v in pts:
        u-=dx; v-=dy; d=M@np.array([(u-W/2)/f,-(v-H/2)/f,-1.0]); t=(z-pos[2])/d[2]; out.append(pos+t*d)
    return out
WORLD=unproject('22-08',IMG,2496,1664,110,0)
if __name__=="__main__":
    w=np.array(WORLD); print("extent m", np.ptp(w[:,0]), np.ptp(w[:,1]))
    im=Image.open('E:/Projects/bunker-media/case_frames/nb3/N3-23y_22-08.jpg').convert('RGB'); d=ImageDraw.Draw(im)
    d.line(IMG+[IMG[0]],fill=(0,255,255),width=4); im.crop((1000,950,1900,1664)).save('trace08.jpg',quality=88)
    np.save('pose_world.npy',w)
_w=np.array(WORLD); _head=_w[[2,3,4,5],:2].mean(0); SCALE=0.76
WORLD=[np.array([*(_head+(p[:2]-_head)*SCALE),0.0]) for p in _w]
