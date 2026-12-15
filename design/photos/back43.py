# оборот фото 43: бумага NB3 + строка рукой Эммы (NB3) умножением; контур — зеркальный контур лицевой
import numpy as np, cv2
from PIL import Image, ImageOps
P='E:/Projects/bunker-media/assets/04_photos/43_emma_dog_1978/pending/'
bk=np.asarray(Image.open(P+'nb/back43.jpg').convert('RGB')).astype(np.float32)/255
k=bk.shape[1]/1600; W,H=round(1400*k),round(1035*k); x0,y0=round(100*k),round(82*k)
bk=bk[y0:y0+H,x0:x0+W]
al=ImageOps.mirror(Image.open(P+'43_emma_front_faded_v1.png')).split()[3].resize((W,H),Image.LANCZOS)
hw=np.asarray(Image.open(P+'nb/hw_emma43.jpg').convert('RGB').crop((160,430,1060,720))).astype(np.float32)/255
d=1-hw.min(2)/np.median(hw.min(2)); d=np.clip((d-.06)/.62,0,1)
s=W*.40/900; M=cv2.getRotationMatrix2D((0,0),1.6,s); M[:,2]+=[W*.13,H*.20]
d=cv2.warpAffine(d,M,(W,H),flags=cv2.INTER_AREA)[...,None]
ink=np.array([.17,.22,.50]); out=bk*(1-d*.86)+ink*d*.86
o=Image.fromarray((np.clip(out,0,1)*255).astype('uint8')); o.putalpha(al); o.save(P+'43_emma_back_v1.png'); print(o.size)
