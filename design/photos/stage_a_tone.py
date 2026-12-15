# этап A, шесть анкетных фото: один тон (как у Тома, tom_tone.py) и чуть разный кадр у каждого
import numpy as np
from PIL import Image, ImageDraw, ImageFont
P='E:/Projects/bunker-media/assets/04_photos/L991_stage_a_2008/pending/'
S={'A-11':('pA11',.965,.010,.020,.5),'A-17':('pA17',.955,.030,.005,-.4),'A-23':('pA23',.975,.004,.018,.3),
   'A-24':('tomA_1',1,0,0,0),'A-29':('pA29',.960,.026,.028,-.6),'A-31':('pA31',.970,.014,.000,.4)}
def tone(a):
    w=np.median(a[250:450,500:1250].reshape(-1,3),0); k=1+(w.mean()/w-1)*.65
    b=np.clip(a*k,0,1)**.80*1.05; b=np.where(b>.88,.88+(1-np.exp(-(b-.88)/.12))*.12,b); return np.clip(b,0,1),w
O={}
for c,(f,z,x,y,r) in S.items():
    i=Image.open(P+f+'.jpg').convert('RGB'); W,H=i.size
    b,w=tone(np.asarray(i).astype(np.float32)/255); i=Image.fromarray((b*255).astype('uint8'))
    if r: i=i.rotate(r,Image.BICUBIC)
    if z<1:
        m=.012; x=min(max(x,m),1-z-m) if z<1-2*m else (1-z)/2; y=min(max(y,m),1-z-m) if z<1-2*m else (1-z)/2
        i=i.crop((round(x*W),round(y*H),round((x+z)*W),round((y+z)*H))).resize((W,H),Image.LANCZOS)
    i.save(P+c+'_v1.png'); O[c]=i; q=np.asarray(i); print(c,w.round(2),'углы',[q[a,b].tolist() for a in(0,-1) for b in(0,-1)])
F=ImageFont.truetype('arialbd.ttf',54); T=Image.new('RGB',(2260,2000),(60,48,38)); d=ImageDraw.Draw(T)
for k,c in enumerate(O):
    x,y=20+k%3*747,20+k//3*990; T.paste(O[c].resize((727,969),Image.LANCZOS),(x,y)); d.rectangle([x,y,x+76,y+76],fill=0); d.text((x+23,y+7),str(k+1),fill='white',font=F)
T.save('.preview/nb3/M163_stage_a.jpg',quality=93)
