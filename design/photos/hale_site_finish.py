# портрет Хейла: сверка знака с оригиналом, цвет знака, глубина резкости стены
import cv2, numpy as np
from PIL import Image, ImageDraw, ImageFont
D='E:/Projects/bunker-media/references/characters/richard/site_v2/'
L=Image.open('E:/Projects/bunker-media/assets/13_brands/hexon_current/hexon_now_mark_KC.png').convert('RGBA').split()[3]
W,H=1817,2272; P=np.asarray(Image.open(D+'mask.png')).astype(np.float32)/255
dist=cv2.distanceTransform((P<.5).astype(np.uint8),cv2.DIST_L2,5)
far=np.clip((dist-8)/45,0,1)[...,None]
out={}
for n,(cx,cy) in {5:(1800,640),6:(40,650)}.items():
    a=np.asarray(Image.open(D+f'rhS{n}.jpg').convert('RGB')).astype(np.float32)
    l=Image.new('L',(W,H)); l.paste(L.resize((1180,1180),Image.LANCZOS),(cx-590,cy-590)); g=(np.asarray(l)>128)&(dist>25)
    hsv=cv2.cvtColor(a.astype(np.uint8),cv2.COLOR_RGB2HSV)
    s=(hsv[...,1]>110) if n==5 else (a.min(-1)>120); s&=(dist>25); s[1300:]=False
    print(n,'совпадение формы IoU',round((g&s).sum()/(g|s).sum(),3),'цвет знака',np.median(a[cv2.erode(g.astype(np.uint8),np.ones((15,15)))>0],0))
    # оттенок знака у генератора верный (198° против 199° у #0A6E9C), только темнее в тени — не трогать
    if n==6:   # голубые крапинки на кромке воротника от вырезки — в нейтральный светлый
        z=a[1060:1640,570:860]; blue=((z[...,2]-z[...,0])>10)&(z.max(-1)>95)&(P[1060:1640,570:860]>.5); k=cv2.GaussianBlur(cv2.dilate(blue.astype(np.float32),np.ones((3,3))),(0,0),1)[...,None]
        z[:]=z*(1-k)+(z.max(-1,keepdims=True)*np.array([1,.985,.965],np.float32))*k
    b=cv2.GaussianBlur(a,(0,0),5.5); r=a*(1-far)+b*far
    rng=np.random.default_rng(n); r+=far*rng.normal(0,1.6,(H,W,1)); out[n]=Image.fromarray(np.uint8(np.clip(r,0,255))); out[n].save(D+f'rhS{n}_v2.png')
I=[Image.open(D+'rhS4.jpg').convert('RGB'),out[5],out[6]]
F=ImageFont.truetype('arialbd.ttf',60); S=Image.new('RGB',(2300,960),(60,48,38)); d=ImageDraw.Draw(S)
for k,i in enumerate(I):
    x=20+k*760; S.paste(i.resize((740,925),Image.LANCZOS),(x,18)); d.rectangle([x,863,x+80,943],fill=0); d.text((x+24,869),str(k+1),fill='white',font=F)
S.save('.preview/nb3/M165_hale_bg.jpg',quality=94)
T=Image.new('RGB',(2100,1500))
for k,i in enumerate(I): T.paste(i.crop((560,500,1260,1300)),(k*700,0))
T.paste(I[1].crop((1100,100,1800,800)),(0,800)); T.paste(I[2].crop((200,100,900,800)),(700,800)); T.paste(I[2].crop((570,1060,920,1410)).resize((700,700)),(1400,800))
T.save('C:/Users/USER/AppData/Local/Temp/claude/s/841019888230/scratchpad/chk.jpg',quality=94)
