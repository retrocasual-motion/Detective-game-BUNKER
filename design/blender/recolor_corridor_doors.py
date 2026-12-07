"""AC-C2: двери другим цветом (перекраска по маске бирюзы, тень и фактура сохраняются)."""
from PIL import Image, ImageFilter
import numpy as np, os
SRC="E:/Projects/bunker-media/references/places/probe_gen89/GEN89-1_odnotonnye_steny.png"
OUT="E:/Projects/bunker-media/references/places/probe_gen90_doors/"; os.makedirs(OUT,exist_ok=True)
im=Image.open(SRC).convert("RGB"); a=np.asarray(im).astype(float)/255
hsv=np.asarray(im.convert("HSV")).astype(float); H=hsv[...,0]*360/255; S=hsv[...,1]/255; V=hsv[...,2]/255
m=(H>85)&(H<210)&(S>0.08)&(V>0.03)
from scipy import ndimage
m=ndimage.binary_opening(m,iterations=1); m=ndimage.binary_closing(m,iterations=2)
lab,n=ndimage.label(m); sizes=ndimage.sum(m,lab,range(1,n+1)); keep=np.isin(lab,1+np.where(sizes>800)[0]); m=keep
yy,xx=np.mgrid[0:V.shape[0],0:V.shape[1]]
for x0,y0,x1,y1 in [(688,650,826,1525),(1378,836,1452,1068),(1634,636,1782,1568)]:
    bb=(xx>=x0)&(xx<x1)&(yy>=y0)&(yy<y1)
    sub=bb&(m|(S<0.28)|(V<0.1))
    sub=ndimage.binary_fill_holes(ndimage.binary_closing(sub,iterations=3))&bb&~((S>0.3)&(H>15)&(H<75)&~m)
    m=m|sub
k=np.asarray(Image.fromarray((m*255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(1.2))).astype(float)[...,None]/255
vref=np.median(V[m]); print("door px",m.mean(),"vref",vref)
C={"1_grafit":(0.115,0.115,0.11),"2_svetlo_seryj":(0.34,0.33,0.30),"3_temnaya_oliva":(0.16,0.165,0.105),"4_priglush_biryuza":(0.11,0.17,0.17)}
for n_,rgb in C.items():
    sh=V/vref; base=np.clip(sh,0,1.35)[...,None]
    new=np.clip(np.array(rgb)[None,None,:]*base,0,1)
    out=a*(1-k)+new*k
    Image.fromarray((out*255).astype(np.uint8)).save(OUT+f"AC-C2_dveri_{n_}.png")
dbg=a*0.4; dbg[m]=[1,0,1]; Image.fromarray((dbg*255).astype(np.uint8)).resize((1200,896)).save("doors_mask.jpg")
