# карточка 45: следы с серого поля (NB3) ложатся на снимок; оборот — бумага NB3 + рука Дэна
import numpy as np, cv2
from PIL import Image
P='E:/Projects/bunker-media/assets/04_photos/45_dan_daughter_2008/pending/'
W,H=2000,2800                                                        # 6,35 × 8,9 см, 5:7
def card(f):
    a=np.asarray(Image.open(P+'nb/'+f).convert('RGB')).astype(np.float32); g=a.mean(2)
    m=(cv2.GaussianBlur(g,(0,0),2)>78).astype(np.uint8); n,l,s,_=cv2.connectedComponentsWithStats(m); k=1+np.argmax(s[1:,4]); x,y,w,h=s[k,:4]
    m=cv2.morphologyEx((l==k).astype(np.uint8),cv2.MORPH_CLOSE,np.ones((15,15)))
    c=cv2.resize(a[y:y+h,x:x+w],(W,H),interpolation=cv2.INTER_CUBIC)/255; al=cv2.resize(m[y:y+h,x:x+w].astype(np.float32),(W,H),interpolation=cv2.INTER_LINEAR)
    print(f,x,y,w,h,round(w/h,4)); return c,np.clip((cv2.GaussianBlur(al,(0,0),2)-.5)*2.2,0,1)
def save(c,al,f): o=Image.fromarray((np.clip(c,0,1)*255).astype('uint8')); o.putalpha(Image.fromarray((al*255).astype('uint8'))); o.save(P+f)
f,al=card('card45_f.jpg'); g=f.mean(2)
d=g-np.median(g)
ph=Image.open(P+'p45_v4.jpg').convert('RGB'); w=3128; h=w*7//5; x=136; y=70
ph=np.asarray(ph.crop((x,y,x+w,y+h)).resize((W,H),Image.LANCZOS)).astype(np.float32)/255
ph=.025+ph*.945                                                      # отпечаток: чёрный не до нуля
wear=np.clip((d-.10)/.28,0,1)[...,None]                               # стёрто до бумаги
lo=cv2.GaussianBlur(np.clip(d,-.06,.06),(0,0),14); hi=np.clip(d,-.10,.10)-lo
soft=(np.clip(lo*3.2,-.07,.07)+hi*1.5)[...,None]                                    # сгиб, царапины, потёртая полоса
out=ph+soft; out=out*(1-wear)+np.array([.93,.925,.90])*wear
save(out,al,'45_daughter_front_v1.png')
b,ab=card('card45_b.jpg')
hw=Image.open(P+'nb/hw_dan45.jpg').convert('RGB').crop((110,420,1060,780)); hw=np.asarray(hw).astype(np.float32)/255
q=1-hw.min(2)/np.median(hw.min(2)); q=np.clip((q-.06)/.62,0,1)
s=W*.60/950; M=cv2.getRotationMatrix2D((0,0),2.2,s); M[:,2]+=[W*.17,H*.20]
q=cv2.warpAffine(q,M,(W,H),flags=cv2.INTER_CUBIC)[...,None]; q=np.clip(q,0,1)
save(b*(1-q*.88)+np.array([.13,.16,.46])*q*.88,ab,'45_daughter_back_v1.png')
