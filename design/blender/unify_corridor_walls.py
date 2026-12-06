"""GEN89-1 -> стены одного цвета: нижняя часть стен поднимается по яркости и тону до верхней (фактура остаётся)."""
from PIL import Image, ImageDraw, ImageFilter
import numpy as np
def rgb_to_hsv(a):
    r,g,b=a[...,0],a[...,1],a[...,2]; mx=a.max(-1); mn=a.min(-1); d=mx-mn
    h=np.zeros_like(mx); nz=d>1e-6
    rm=nz&(mx==r); gm=nz&(mx==g)&~rm; bm=nz&~rm&~gm
    h[rm]=((g-b)[rm]/d[rm])%6; h[gm]=(b-r)[gm]/d[gm]+2; h[bm]=(r-g)[bm]/d[bm]+4
    s=np.where(mx>1e-6,d/np.maximum(mx,1e-6),0)
    return np.stack([h/6,s,mx],-1)
def hsv_to_rgb(hsv):
    h,s,v=hsv[...,0]*6,hsv[...,1],hsv[...,2]; i=np.floor(h).astype(int)%6; f=h-np.floor(h)
    p=v*(1-s); q=v*(1-s*f); t=v*(1-s*(1-f))
    r=np.choose(i,[v,q,p,p,t,v]); g=np.choose(i,[t,v,v,q,p,p]); b=np.choose(i,[p,p,t,v,v,q])
    return np.stack([r,g,b],-1)
SRC="E:/Projects/bunker-media/references/places/probe_gen89/GEN89-1.png"
im=Image.open(SRC).convert("RGB"); a=np.asarray(im).astype(float)/255
hsv=rgb_to_hsv(a); H,S,V=hsv[...,0]*360,hsv[...,1],hsv[...,2]
Hh,Ww=V.shape; yy,xx=np.mgrid[0:Hh,0:Ww]
def poly(pts):
    m=Image.new("L",(Ww,Hh),0); ImageDraw.Draw(m).polygon(pts,fill=255); return np.asarray(m)>0
def rect(x0,y0,x1,y1): return (xx>=x0)&(xx<x1)&(yy>=y0)&(yy<y1)
floor=poly([(495,1792),(697,1465),(817,1385),(900,1255),(1005,1180),(1140,1127),(1275,1093),(1380,1075),(1490,1065),(1500,1135),(1545,1270),(1605,1405),(1642,1480),(1777,1562),(1890,1792)])
teal=(H>85)&(H<210)&(S>0.08)
orange=(H<30)&(S>0.6)
red=((H<12)|(H>340))&(S>0.5)
dark_obj=rect(2060,880,2185,1100)|rect(2110,880,2150,990)
YL=900
low=(yy>YL+6)&~floor&~teal&~orange&~red&~dark_obj
up_band=(yy>YL-90)&(yy<YL-8)&~teal&~orange&~red
lo_band=(yy>YL+8)&(yy<YL+90)&low
out=a.copy()
for side in (xx<1000, xx>=1000):
    u=up_band&side; l=lo_band&side; m=low&side
    k=np.median(V[u])/np.median(V[l]); dh=np.median(H[u])-np.median(H[l]); ks=np.median(S[u])/np.median(S[l])
    print("k",round(k,2),"dh",round(dh,1),"ks",round(ks,2))
    h2=hsv.copy(); h2[...,2]=np.clip(V*k,0,1); h2[...,0]=((H+dh)%360)/360; h2[...,1]=np.clip(S*ks,0,1)
    new=hsv_to_rgb(h2)
    w=np.asarray(Image.fromarray((m*255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(2))).astype(float)[...,None]/255
    out=out*(1-w)+new*w
Image.fromarray((np.clip(out,0,1)*255).astype(np.uint8)).save("E:/Projects/bunker-media/references/places/probe_gen89/GEN89-1_odnotonnye_steny.png")
dbg=(a*0.4); dbg[low]=[1,0,1]; dbg[floor]=dbg[floor]*0.5+np.array([0,0.5,0])
Image.fromarray((dbg*255).astype(np.uint8)).resize((1200,896)).save("unify_mask.jpg")
