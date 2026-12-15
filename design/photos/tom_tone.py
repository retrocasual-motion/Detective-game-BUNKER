# фото Тома (A-24): стена светлее и нейтральнее, лицо и клетка почти не трогаются
import numpy as np
from PIL import Image, ImageDraw, ImageFont
P='E:/Projects/bunker-media/assets/04_photos/L991_stage_a_2008/pending/'
a=np.asarray(Image.open(P+'tomA_1.jpg').convert('RGB')).astype(np.float32)/255
w=np.median(a[250:450,500:1250].reshape(-1,3),0); print('стена',w)
k=(w.mean()/w); k=1+(k-1)*.65                         # баланс: остаток зелени офисных ламп остаётся
b=a*k; b=np.clip(b,0,1)**.80; b=b*1.05
b=np.where(b>.88,.88+(1-np.exp(-(b-.88)/.12))*.12,b)  # мягкий верх
o=Image.fromarray((np.clip(b,0,1)*255).astype('uint8')); o.save(P+'tomA_1_tone.png')
print('стена после',np.median(np.asarray(o)[250:450,500:1250].reshape(-1,3),0)); F=ImageFont.truetype('arialbd.ttf',60)
c=Image.open('E:/Projects/bunker-media/case_frames/FINAL/40/40-17.jpg').convert('RGB'); print(c.size)
W=Image.new('RGB',(2300,1440),(60,48,38)); W.paste(o.resize((1050,1400),Image.LANCZOS),(20,20))
c=c.crop((780,0,2100,1664)); c=c.resize((1111,1400),Image.LANCZOS); W.paste(c,(1130,20)); d=ImageDraw.Draw(W)
for k,x in((1,20),(2,1130)): d.rectangle([x,20,x+84,104],fill=0); d.text((x+26,28),str(k),fill='white',font=F)
W.save('.preview/nb3/M162_tom.jpg',quality=93)
