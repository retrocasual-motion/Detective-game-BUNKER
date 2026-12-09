"""AD-1 (AC-D, таблички охрой): бирюзовый акцент (труба, три полосы, двери) меняется по зонам; яркость (яркость по Rec.709) та же."""
from PIL import Image, ImageFilter, ImageDraw
import numpy as np, os
from scipy import ndimage
BASE="E:/Projects/bunker-media/references/places/probe_gen88/GEN88-4.png"
AD1="E:/Projects/bunker-media/references/places/probe_gen89_recolor/AD-1_tablichki_ohra.png"
OUT="E:/Projects/bunker-media/references/places/probe_gen92_zone_accents/"; os.makedirs(OUT,exist_ok=True)
im=Image.open(BASE).convert("RGB"); hsv=np.asarray(im.convert("HSV")).astype(float)
H=hsv[...,0]*360/255; S=hsv[...,1]/255; V=hsv[...,2]/255
a=np.asarray(Image.open(AD1).convert("RGB")).astype(float)/255
Hh,Ww=V.shape; yy,xx=np.mgrid[0:Hh,0:Ww]
def rect(x0,y0,x1,y1): return (xx>=x0)&(xx<x1)&(yy>=y0)&(yy<y1)
def poly(pts):
    m=Image.new("L",(Ww,Hh),0); ImageDraw.Draw(m).polygon(pts,fill=255); return np.asarray(m)>0
DR=[(680,640,830,1530),(1370,830,1460,1080),(1620,630,1790,1570)]
doors_r=rect(*DR[0])|rect(*DR[1])|rect(*DR[2])
signs=poly([(482,731),(657,770),(655,875),(484,867)])|poly([(1815,761),(2016,711),(2015,861),(1816,873)])|poly([(1321,867),(1370,867),(1370,897),(1321,897)])
hue=(H>62)&(H<220); warm=(H<58)&(S>0.25)
teal=hue&(S>0.06)&(V>0.04)
Rpipe=rect(0,0,1500,840)&~doors_r
Rmid=(rect(822,930,1500,1075)|rect(1495,950,1645,1100))&~doors_r
bg=ndimage.median_filter(V,size=21)
mid=Rmid&(S<0.31)&((V-bg)>0.012); mid=ndimage.binary_closing(mid,iterations=2)&~(Rmid&(S>0.36))
acc=(teal|(Rpipe&hue&(S>0.03)&(V>0.08))|mid)&~doors_r&~signs
pip=ndimage.binary_fill_holes(ndimage.binary_closing(acc&Rpipe,iterations=14))
md=ndimage.binary_closing(acc&Rmid,iterations=4)
acc=acc|(pip&Rpipe&~warm&~signs)|(md&Rmid&~warm)
acc=acc|(ndimage.binary_dilation(acc&~Rpipe,iterations=3)&~warm&~doors_r&~signs&(V>0.05))
dm=np.zeros_like(acc)
for r in DR:
    bb=rect(*r); sub=bb&((hue&(S>0.05))|(S<0.28)|(V<0.1))
    sub=ndimage.binary_fill_holes(ndimage.binary_closing(sub,iterations=3))&bb&~(warm&~(hue&(S>0.05)))
    dm|=sub
M=acc|dm
k=np.asarray(Image.fromarray((M*255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(1.2))).astype(float)[...,None]/255
W709=np.array([0.2126,0.7152,0.0722])
Y=(a*W709).sum(-1)
# эталон: средняя насыщенность и тон бирюзы в маске, переносим на новые цвета с той же яркостью
def recolor(rgb):
    T=np.array(rgb); YT=(T*W709).sum()
    new=np.clip(T[None,None,:]*(Y/YT)[...,None],0,1)
    return a*(1-k)+new*k
C={"1_rabochaya_biryuza":None,"2_zhilaya_terrakota":(0.56,0.28,0.19),"3_zhilaya_ohra":(0.60,0.47,0.24),
   "4_sluzhebnaya_oliva":(0.42,0.43,0.22),"5_sluzhebnaya_oranzh":(0.70,0.38,0.18)}
for n,rgb in C.items():
    out=a if rgb is None else recolor(rgb)
    Image.fromarray((np.clip(out,0,1)*255).astype(np.uint8)).save(OUT+f"AD-1_{n}.png")
dbg=a*0.4; dbg[M]=[1,0,1]; Image.fromarray((dbg*255).astype(np.uint8)).resize((1200,896)).save("zone_mask.jpg")
print("ok", M.mean())
