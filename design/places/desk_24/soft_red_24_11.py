"""24-11: обычный свет коридора + красная лампа в стороне (вместо сплошного красного). python soft_red_24_11.py IN OUT REF_22-01"""
import sys, numpy as np, cv2
from PIL import Image
L=lambda p:np.asarray(Image.open(p).convert('RGB')).astype(np.float32)
a=L(sys.argv[1]); ref=L(sys.argv[3]); H,W=a.shape[:2]; G=lambda v,s:cv2.GaussianBlur(v,(0,0),s)
yy,xx=np.mgrid[:H,:W].astype(np.float32)
up=ref[700:900,2900:3200].mean((0,1)); dn=ref[1650:1800,2950:3300].mean((0,1))       # стена и панель при обычном свете, 22-01
hull=np.int32([(1236,142),(1900,131),(2762,135),(2745,1000),(2704,1800),(2650,2800),(2636,2962),(2530,2958),(2506,2862),(1440,2815),(1412,2850),(1394,2896),(1296,2894),(1266,2000),(1246,1129)])   # дверь с наличником
dm=np.zeros((H,W),np.uint8); cv2.fillPoly(dm,[hull],1); door=dm>0
sub=6; b=cv2.resize(a,(W//sub,H//sub),interpolation=cv2.INTER_AREA); z=lambda m:cv2.resize(m.astype(np.float32),(W//sub,H//sub),interpolation=cv2.INTER_AREA)
call=(xx>1010)&(xx<1190)&(yy>1100)&(yy<1300); sat=a[...,2]>a[...,0]                   # пожарная кнопка и бирюзовые полосы — не мерить
field=[]
for neutral,zone in ((up,yy<960),(dn,yy>1060)):
    m=z(zone&~door&~call&~sat); n=neutral/neutral[0]
    s=90/sub*3; c=[G(b[...,i]*m,s)/np.maximum(G(m,s),1e-3) for i in range(3)]
    field.append(np.stack([np.ones_like(c[0])]+[np.clip(c[0]*n[i]/np.maximum(c[i],2),1,4) for i in (1,2)],-1))
t=np.clip((z(yy)/1-960)/100,0,1)[...,None]; f=field[0]*(1-t)+field[1]*t
f=cv2.resize(f.astype(np.float32),(W,H),interpolation=cv2.INTER_CUBIC)
keep=.42+.33*np.clip((xx-2900)/500,0,1)*np.clip((1900-yy)/900,0,1)                     # красный остаётся там, куда светит лампа в конце коридора
w=np.where(door,0,1).astype(np.float32); w=G(w,1.5)
r=a*np.power(f,((1-keep)*w)[...,None])
l0=a@np.float32([.3,.59,.11]); l1=r@np.float32([.3,.59,.11]); r*=np.where(l1>0,np.power(np.maximum(l0,1)/np.maximum(l1,1),.55),1)[...,None]
Image.fromarray(np.clip(r+.5,0,255).astype(np.uint8)).save(sys.argv[2])
