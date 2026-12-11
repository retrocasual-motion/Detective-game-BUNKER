# Записка 44: перекраска чернил NB3-кадра в пасты Габриэля (HANDS.md, «Пасты»): верх — #2a52b5, приписка — варианты PN. Черновик VOICE 11.12.
import numpy as np, sys
from PIL import Image, ImageDraw, ImageFont, ImageFilter
D='E:/Projects/bunker-media/probes/doc_aging/44/'
SRC=sys.argv[1] if len(sys.argv)>1 else 'nb3_N44-2.jpg'
im=np.asarray(Image.open(D+SRC).convert('RGB')).astype(np.float32)
H,W,_=im.shape; L=np.array([.299,.587,.114])
lum=im@L
bg=np.asarray(Image.fromarray(im.astype(np.uint8)).filter(ImageFilter.MaxFilter(15)).filter(ImageFilter.GaussianBlur(6))).astype(np.float32)
dark=np.clip((bg@L-lum)/(bg@L-40),0,1)
a=np.clip((dark-0.40)/0.45,0,1)
def hexc(h): return np.array([int(h[i:i+2],16) for i in (1,3,5)],np.float32)
TOP=tuple(map(int,sys.argv[2].split(','))) if len(sys.argv)>2 else (340,360,1450,800)
BOT=tuple(map(int,sys.argv[3].split(','))) if len(sys.argv)>3 else (340,900,1150,1180)
TAG=sys.argv[4] if len(sys.argv)>4 else ''
font=ImageFont.truetype('arial.ttf',90)
for k,(c2,st) in {1:('#1a1a1a',1.0),2:('#3b3f8f',1.0),3:('#4a4a4a',0.72)}.items():
    out=im.copy()
    for (x0,y0,x1,y1),col,stv in ((TOP,hexc('#2a52b5'),1.0),(BOT,hexc(c2),st)):
        s=(slice(y0,y1),slice(x0,x1)); al=(a[s]*stv)[...,None]; m=(a[s]>0)[...,None]
        out[s]=np.where(m,bg[s]*(1-al)+col*al,out[s])
    o=Image.fromarray(np.clip(out,0,255).astype(np.uint8)); o.save(D+f'note44{TAG}_pn{k}.png')
    d=ImageDraw.Draw(o); d.rectangle((W-150,0,W,130),fill='white'); d.text((W-110,15),str(k),fill='black',font=font)
    o.save(f'.preview/voice/44{TAG}_pn_{k}.jpg',quality=92)
    c=o.crop((TOP[0]-60,TOP[1]-60,TOP[2]+60,BOT[3]+60)); d=ImageDraw.Draw(c); d.rectangle((0,0,110,110),fill='white'); d.text((25,8),str(k),fill='black',font=font)
    c.save(f'.preview/voice/44{TAG}_pn_{k}_100.jpg',quality=92)
print('ok')
