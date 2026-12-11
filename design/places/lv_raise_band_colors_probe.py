"""Проба: панель 1,5 м медкабинета в цветах зон (кодом). Маска — по геометрии (от 1,5 м до пола) и по «холодному» цвету краски."""
from PIL import Image, ImageDraw, ImageFont, ImageFilter
import numpy as np
m=np.asarray(Image.open('rb.png').convert('RGB')).astype(np.float32)
H,W,_=m.shape
R,G,B=m[...,0],m[...,1],m[...,2]
yy,xx=np.mgrid[0:H,0:W]
lerp=lambda x,x0,x1,a,b: a+(b-a)*(x-x0)/(x1-x0)
floor=np.where(xx<810, lerp(xx,0,810,1824,1080), np.where(xx<1630,1080,lerp(xx,1630,1700,1080,1110)))
top=np.where(xx<810, lerp(xx,0,810,494,655), 655)-4
w=np.clip((B-R-3)/10,0,1)*((yy>top)&(yy<floor-2)&(xx<1656))
# сквозь стекло шкафа — только явная краска
cab=(xx>=1656)&(xx<1990)
w=np.where(cab, np.clip((B-R-22)/10,0,1)*((yy>760)&(yy<900)), w)
# полосы: тёмные линии полос тоже в цвет зоны
L=m.mean(2)
for x in range(0,1656):
    t=int(round(top[0,x]+4)); n=int(round((lerp(x,0,810,120,37) if x<810 else 37)))+4; band=L[t:t+n,x]
    lo,hi=band.min(),band.max()
    w[t:t+n,x]=np.maximum(w[t:t+n,x],np.clip((hi-band)/(hi-lo+1),0,1)**0.8)
w[795:890,1200:1306]=0
w=np.asarray(Image.fromarray((w*255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(1.2))).astype(np.float32)/255
base=np.array([58,73,85.])
V=[('1 — бирюза (как сейчас)',None),('2 — терракота',[108,58,46]),('3 — оранжевый',[122,68,36]),('4 — олива',[92,84,40])]
f=ImageFont.truetype('C:/Windows/Fonts/arial.ttf',34)
tw,th,pad=1264,848,20
out=Image.new('RGB',(tw*2+pad*3,(th+56)*2+pad*2),(18,18,18)); d=ImageDraw.Draw(out)
for i,(lab,c) in enumerate(V):
    r=m if c is None else m*(1-w[...,None])+np.clip(m*(np.array(c)/base),0,255)*w[...,None]
    Image.fromarray(r.astype(np.uint8)).save(f'rb_col{i+1}.png')
    im=Image.fromarray(r.astype(np.uint8)).resize((tw,th)); x=pad+(i%2)*(tw+pad); y=pad+(i//2)*(th+56)
    out.paste(im,(x,y+56)); d.text((x+4,y+8),lab,fill=(240,240,240),font=f)
out.save('E:/Projects/Detective-game-BUNKER/.preview/case-frames/20_medkabinet_15m_cveta.jpg',quality=88)
out.resize((out.width//2,out.height//2)).save('v_cols.jpg',quality=85)
