"""Контур ленты Дэна — одна поза в 3D (голова в пятне HEAD, стопы BODY из bunker_blockout.py; рука в сторону стойки).
Проекция в камеры cams.json (places_v3); перенос из рамки blockout в v3 подобран по камерам 22-08 и 24-04 (ошибка ~0,15 м).
Запуск: python outline_pose_3d.py <кадр> <снимок> <превью> — рисует контур, пятно, стойку и плиту для сверки."""
import numpy as np, json, math, sys
from PIL import Image, ImageDraw
R=np.array([[0.91218763,0.40977278],[-0.40977278,0.91218763]]); T=np.array([-18.33686308,30.17268544])
L2W=lambda p: R@np.asarray(p)+T
cams={c['id']:c for c in json.load(open('E:/Projects/bunker-media/blender/places_v3/cams.json',encoding='utf-8'))}
SENS={'D300':23.6,'W210':6.17}
def quat_track(fwd):
    f=fwd/np.linalg.norm(fwd); z=-f
    up=np.array([0,0,1.0]); x=np.cross(up,z)
    if np.linalg.norm(x)<1e-6: x=np.array([1.0,0,0])
    x/=np.linalg.norm(x); y=np.cross(z,x); return np.stack([x,y,z],1)
def project(cid,P,W,H):
    c=cams[cid]; pos=np.array(c['pos']); tgt=np.array(c['tgt'])
    M=quat_track(tgt-pos); r=math.radians(c['roll']); Rz=np.array([[math.cos(r),-math.sin(r),0],[math.sin(r),math.cos(r),0],[0,0,1]])
    M=M@Rz; sw=SENS[c['dev']]; f=c['lens']/sw*W
    out=[]
    for p in P:
        d=M.T@(np.asarray(p)-pos); out.append((W/2+f*d[0]/-d[2], H/2-f*d[1]/-d[2]))
    return out
HEAD=np.array([29.53,0.09]); FEET=np.array([27.75,0.55])
a=(FEET-HEAD)/np.linalg.norm(FEET-HEAD); n=np.array([-a[1],a[0]])
if n[1]<0: n=-n
G=[(-7,14),(-13,8),(-14,-6),(-6,-15),(8,-14),(14,-4),(12,9),(7,14),
   (24,22),(50,14),(70,0),(88,-8),(95,-4),(91,6),(72,13),(54,27),(26,40),
   (24,70),(22,88),(34,128),(44,166),(47,180),(37,185),(32,170),(22,133),(6,102),
   (0,98),(-6,101),(-14,134),(-12,172),(-14,185),(-25,184),(-26,170),(-28,130),(-25,92),
   (-27,86),(-34,93),(-39,80),(-36,48),(-24,22)]
OUT=[HEAD+a*(y/100)+n*(x/100) for x,y in G]
W3=lambda p,z=0.0: np.array([*L2W(p),z])
outline=[W3(p) for p in OUT]
hx,hy=HEAD
stain=[W3((hx-0.25,hy-0.15)),W3((hx+0.15,hy-0.15)),W3((hx+0.15,hy+0.15)),W3((hx-0.25,hy+0.15))]
post=[W3((28.7,1.3),0.04),W3((29.77,1.32),0.04),W3((31.1,0.9),0.05)]
plate=[W3((28.15,1.24)),W3((28.26,1.24)),W3((28.26,1.46)),W3((28.15,1.46))]
if __name__=="__main__":
    cid,src,out=sys.argv[1:4]
    im=Image.open(src).convert("RGB"); W,H=im.size; d=ImageDraw.Draw(im)
    for poly,col in [(outline,(0,255,255)),(stain,(255,0,0)),(plate,(255,0,255))]:
        p=project(cid,poly,W,H); d.line(p+[p[0]],fill=col,width=5)
    p=project(cid,post,W,H); d.line(p,fill=(0,255,0),width=5)
    im.resize((W//2,H//2)).save(out,quality=88)
