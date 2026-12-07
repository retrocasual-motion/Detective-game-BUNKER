"""Перекраска акцентов GEN88-4 (труба, три полосы, таблички) без генерации: двери не трогаются.
Проба цвета AD-1…4 (06.12), выход — bunker-media/references/places/probe_gen89_recolor/."""
from PIL import Image, ImageFilter
import numpy as np, sys
im=Image.open("E:/Projects/bunker-media/references/places/probe_gen88/GEN88-4.png").convert("RGB")
a=np.asarray(im).astype(float)/255
hsv=np.asarray(im.convert("HSV")).astype(float)
H=hsv[...,0]*360/255; S=hsv[...,1]/255; V=hsv[...,2]/255
Hh,Ww=V.shape
def rect(x0,y0,x1,y1):
    m=np.zeros_like(V,bool); m[y0:y1,x0:x1]=True; return m
teal=(H>62)&(H<220)&(S>0.06)&(V>0.04)
doors=rect(680,640,830,1530)|rect(1370,830,1460,1080)|rect(1620,630,1790,1570)
from PIL import ImageDraw
def poly(pts):
    mm=Image.new("L",(Ww,Hh),0); ImageDraw.Draw(mm).polygon(pts,fill=255); return np.asarray(mm)>0
signs=poly([(482,731),(657,770),(655,875),(484,867)])|poly([(1815,761),(2016,711),(2015,861),(1816,873)])|poly([(1321,867),(1370,867),(1370,897),(1321,897)])
signp=signs
arrow=signs&(S<0.2)&(V>0.5)
hue=(H>62)&(H<220)
Rpipe=rect(0,0,1500,840)&~doors
Rmid=(rect(822,930,1500,1075)|rect(1495,950,1645,1100))&~doors
from scipy import ndimage
bg=ndimage.median_filter(V,size=21)
mid=Rmid&(S<0.31)&((V-bg)>0.012)
mid=ndimage.binary_closing(mid,iterations=2)&~(Rmid&(S>0.36))
acc=(teal|(Rpipe&hue&(S>0.03)&(V>0.08))|mid)&~doors&~signs
warm=(H<58)&(S>0.25)
pip=ndimage.binary_fill_holes(ndimage.binary_closing(acc&Rpipe,iterations=14))
md=ndimage.binary_closing(acc&Rmid,iterations=4)
acc=acc|(pip&Rpipe&~warm&~signs)|(md&Rmid&~warm)
ln=ndimage.binary_dilation(acc&~Rpipe,iterations=3)&~warm&~doors&~signs&(V>0.05)
acc=acc|ln
signp=signs&~((S<0.2)&(V>0.5))
def soft(m,r=1.2): return np.asarray(Image.fromarray((m*255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(r))).astype(float)/255
def paint(out,m,rgb,vref):
    k=soft(m)[...,None]
    sh=V/vref
    base=np.clip(sh,0,1.35)[...,None]; hi=np.clip(sh-1.35,0,None)[...,None]*0.35
    new=np.clip(np.array(rgb)[None,None,:]*base+hi,0,1)
    return out*(1-k)+new*k
vacc=np.median(V[acc]); vs=np.median(V[signp]); print("vref",vacc,vs)
DARK=(0.11,0.11,0.11)
C={"ochre":(0.62,0.43,0.17),"orange":(0.74,0.36,0.13),"yellow":(0.80,0.65,0.14),"sand":(0.70,0.62,0.48)}
out_dir="E:/Projects/bunker-media/references/places/probe_gen89_recolor/"
import os; os.makedirs(out_dir,exist_ok=True)
jobs=[("1_tablichki_ohra",{"signs":"ochre"}),("2_ohra",{"signs":"ochre","acc":"ochre"}),
      ("3_oranzh",{"signs":"orange","acc":"orange"}),("4_zholtyj",{"signs":"yellow","acc":"yellow"})]
for name,spec in jobs:
    out=a.copy()
    if "acc" in spec: out=paint(out,acc,C[spec["acc"]],vacc)
    out=paint(out,signp&~arrow,C[spec["signs"]],vs)
    out=paint(out,arrow,DARK,1.0)
    Image.fromarray((out*255).astype(np.uint8)).save(out_dir+f"AD-{name}.png")
dbg=(a*0.35); dbg[acc]=[1,0,1]; dbg[signp&~arrow]=[0,1,0]; dbg[arrow]=[1,1,0]
Image.fromarray((dbg*255).astype(np.uint8)).resize((1200,896)).save("mask2.jpg")
