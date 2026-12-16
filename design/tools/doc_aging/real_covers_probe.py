# Пробы 13.12: русская надпись на настоящих обложках (Кейт — K1, Мика — M1). Исходники: bunker-media/references/docs/covers_real/
import cv2,numpy as np,os
from PIL import Image,ImageDraw,ImageFont
R='E:/Projects/bunker-media/references/docs/covers_real/'; F=R+'fonts/'
O='.preview/voice/covers/'; os.makedirs(O,exist_ok=True)
def txt(shape,items,sw=9):
    """items: text,font,x0,x1,ytop,ybot -> mask, scaled to fit the box"""
    m=np.zeros(shape[:2],np.float32)
    for t,f,x0,x1,y0,y1 in items:
        ft=ImageFont.truetype(F+f,600); b=ft.getbbox(t,stroke_width=sw)
        im=Image.new('L',(b[2]-b[0]+8,b[3]-b[1]+8)); ImageDraw.Draw(im).text((4-b[0],4-b[1]),t,font=ft,fill=255,stroke_width=sw,stroke_fill=255)
        im=np.array(im.resize((x1-x0,y1-y0),Image.LANCZOS),np.float32)/255
        m[y0:y1,x0:x1]=np.maximum(m[y0:y1,x0:x1],im)
    return m
# --- K1
i=cv2.imread(R+'thorn_0380018179.jpg'); h,w=i.shape[:2]
g=i[:,:,2].astype(int); mk=np.zeros((h,w),np.uint8); mk[(g<175)]=255; mk[916:]=0
cv2.rectangle(mk,(345,480),(535,675),255,-1)
mk=cv2.dilate(mk,np.ones((15,15),np.uint8)); mk[924:]=0
bg=cv2.inpaint(i,mk,9,cv2.INPAINT_TELEA)
bl=cv2.GaussianBlur(bg,(0,0),14); a=cv2.GaussianBlur(mk,(0,0),5)[...,None]/255.
n=(cv2.GaussianBlur(np.random.default_rng(1).normal(0,1,(h,w)),(0,0),1.0)*7)[...,None]
bg=np.clip(bg*(1-a)+(bl+n)*a,0,255)
P='Philosopher-Bold.ttf'
m=txt((h,w),[('КОЛИН МАККАЛОУ',P,48,880,136,214),('ПОЮЩИЕ',P,50,850,245,450),('В',P,50,190,478,682),('ТЕРНОВНИКЕ',P,50,885,712,905),('МЕЖДУНАРОДНЫЙ БЕСТСЕЛЛЕР',P,150,780,76,106)])
cv2.rectangle(m,(48,62),(880,64),1,-1); cv2.rectangle(m,(48,117),(880,119),1,-1)
# sun inside the "О" of ПОЮЩИЕ: fill its counter
inv=(m<.5).astype(np.uint8); cnt,lab,st,ce=cv2.connectedComponentsWithStats(inv,connectivity=4)
for k in range(1,cnt):
    x,y,ww,hh,ar=st[k]
    if 240<y<460 and 170<x<330 and ar>2500:
        s=cv2.dilate((lab==k).astype(np.uint8),np.ones((3,3)))[...,None]; bg=bg*(1-s)+np.array([32,98,222.])*s; break
m=cv2.GaussianBlur(m,(0,0),.7)[...,None]
out=bg*(1-m)+np.array([30,32,42.])*m
cv2.imwrite(O+'k1_ru.jpg',out.astype(np.uint8),[1,93])
# --- M1 (stone face): rectify
p=cv2.imread(R+'ab/big_32108848166_1.jpg')[1150:5550,2500:5600]
q=np.float32([[95,82],[1288,75],[1245,1888],[152,1912]])/.45
W,H=1500,2430
p=cv2.warpPerspective(p,cv2.getPerspectiveTransform(q,np.float32([[0,0],[W,0],[W,H],[0,H]])),(W,H),flags=cv2.INTER_AREA)
p=cv2.resize(p,None,fx=1,fy=1); p=np.clip(p.astype(np.float32)*1.25,0,255).astype(np.uint8)
cv2.imwrite(O+'m1_en.jpg',p,[1,93])

p=cv2.fastNlMeansDenoisingColored(p,None,7,12,5,15).astype(np.float32)
p=np.clip(p*np.array([1.12,1.0,1.03]),0,255)
cv2.imwrite(O+'m1_en.jpg',p.astype(np.uint8),[1,94])
p[105:142,690:780]=p[69:106,632:722]
g=p.max(2); mk=np.zeros((H,W),np.uint8)
mk[1662:2310,85:1425]=(g[1662:2310,85:1425]>62)*255
for a,b in ((165,690),(780,945)): mk[105:142,a:b]=(g[105:142,a:b]>50)*255
mk=cv2.dilate(mk,np.ones((17,17),np.uint8)); mk[:,1426:]=0; mk[1640:1659]=0
small=cv2.inpaint(cv2.resize(p.astype(np.uint8),(W//2,H//2)),cv2.resize(mk,(W//2,H//2),interpolation=0),7,cv2.INPAINT_TELEA)
bg=cv2.GaussianBlur(cv2.resize(small,(W,H)),(0,0),9).astype(np.float32)
bg[1600:]=np.minimum(bg[1600:],np.array([34,30,30.])); bg[:1600]=np.minimum(bg[:1600],np.array([62,56,54.]))
n=(cv2.GaussianBlur(np.random.default_rng(2).normal(0,1,(H,W)),(0,0),1.3)*5)[...,None]
a=cv2.GaussianBlur(mk,(0,0),3)[...,None]/255.
p=p*(1-a)+(bg+n)*a
Y='YesevaOne-Regular.ttf'
m=txt((H,W),[('И никого',Y,300,1215,1690,1850),('не стало',Y,300,1215,1880,2025),('Агата Кристи',Y,330,1190,2085,2205)],7)
cv2.line(m,(100,2045),(1412,2047),1,2)
m=cv2.GaussianBlur(m,(0,0),1.3)[...,None]
tx=cv2.GaussianBlur(np.random.default_rng(3).normal(0,1,(H,W)),(0,0),1.6)[...,None]*12
p=p*(1-m)+(np.array([158,200,205.])+tx)*m
cv2.imwrite(O+'m1_ru.jpg',np.clip(p,0,255).astype(np.uint8),[1,94])
