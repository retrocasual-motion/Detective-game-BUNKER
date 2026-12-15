# выцветание отпечатка 43: тени вверх, тёплый сдвиг, мягкость объектива, зерно
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont
B='E:/Projects/bunker-media/assets/04_photos/43_emma_dog_1978/'
a=Image.open(B+'43_emma_front_cut.png').convert('RGBA'); al=a.split()[3]
x=np.asarray(a.convert('RGB')).astype(np.float32)/255
m=np.zeros(x.shape[:2],np.float32); cv2.fillPoly(m,[np.int32([(44,48),(1350,42),(1358,996),(46,1000)])],1); m=cv2.GaussianBlur(m,(0,0),1.5)[...,None]
s=cv2.GaussianBlur(x,(0,0),1.05)
g=s.mean(2,keepdims=True); s=g+(s-g)*.76
lo=np.array([.175,.130,.125]); hi=np.array([.965,.935,.865]); s=lo+s*(hi-lo)
rng=np.random.default_rng(43); n=cv2.GaussianBlur(rng.normal(0,1,x.shape[:2]).astype(np.float32),(0,0),.9); s=s+(n/n.std()*.012)[...,None]
y=np.clip(x*(1-m)+s*m,0,1); o=Image.fromarray((y*255).astype('uint8')); o.putalpha(al)
import os; os.makedirs('E:/Projects/bunker-media/assets/04_photos/43_emma_dog_1978/pending',exist_ok=True); o.save(B+'pending/43_emma_front_faded_v1.png')
F=ImageFont.truetype('arialbd.ttf',56); W=Image.new('RGB',(1400,2090),(60,48,38))
for k,i in enumerate((a,o)):
    W.paste(i.convert('RGB'),(0,k*1050),al); d=ImageDraw.Draw(W); d.rectangle([0,k*1050,84,k*1050+84],fill=0); d.text((26,k*1050+10),str(k+1),fill='white',font=F)
W.save('.preview/nb3/M158_emma.jpg',quality=93)
