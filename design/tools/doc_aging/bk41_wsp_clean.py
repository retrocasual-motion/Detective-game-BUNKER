# Кристи (41): лицо и оборот настоящего экземпляра WSP — выпрямить, снять английские надписи. Дальше SeedVR2 и books_letter.py.
import cv2,numpy as np
from kn46_clean import fill,grow,noise
R='E:/Projects/bunker-media/references/docs/covers_real/ab/'; W='E:/Projects/bunker-media/probes/doc_aging/46/things/thorn/'
def get(k,y0,x0,q,gain=(1.4,1.25,1.29)):
    p=cv2.imread(R+f'big_32108848166_{k}.jpg'); q=np.float32(q)/.45+np.float32([x0,y0]); w,h=2000,3240
    p=cv2.warpPerspective(p,cv2.getPerspectiveTransform(q,np.float32([[0,0],[w,0],[w,h],[0,h]])),(w,h))
    p=cv2.resize(p,(1000,1620),interpolation=cv2.INTER_AREA); p=np.clip(p*np.array(gain),0,255).astype(np.uint8)
    L=cv2.cvtColor(p,cv2.COLOR_BGR2LAB); L[...,1:]=cv2.GaussianBlur(cv2.medianBlur(L[...,1:],5),(0,0),2.5); return cv2.cvtColor(L,cv2.COLOR_LAB2BGR)
def wipe(p,boxes,t=24,k=41):
    g=p.max(2); th=(g.astype(int)-cv2.morphologyEx(cv2.medianBlur(g,5),cv2.MORPH_OPEN,np.ones((k,k),np.uint8))>t).astype(np.uint8)*255
    m=np.zeros_like(th)
    for x0,y0,x1,y1 in boxes: m[y0:y1,x0:x1]=th[y0:y1,x0:x1]
    m=grow(m,11)
    e=cv2.GaussianBlur(cv2.erode(cv2.GaussianBlur(p,(0,0),2.5),np.ones((k,k),np.uint8)),(0,0),k/2.5).astype(np.float32)*1.12+3
    a=cv2.GaussianBlur(m,(0,0),2)[...,None]/255.; o=p*(1-a)+e*a; return noise(o,m,5)
a=get(1,1150,2500,[(99,86),(1284,79),(1241,1884),(156,1908)])
o=wipe(a,[(58,1110,950,1545)],20,121); cv2.imwrite(W+'in/mk_front.png',o)
b=get(2,900,2700,[(88,90),(1284,102),(1250,1944),(140,2004)])
o2=wipe(wipe(b,[(385,20,975,112)],16,75),[(385,104,975,1140)],16,31); cv2.imwrite(W+'in/mk_back.png',o2)
cv2.imwrite('E:/Projects/bunker-media/probes/doc_aging/46/things/thorn/check/mk.jpg',np.hstack([o,b,o2]))
