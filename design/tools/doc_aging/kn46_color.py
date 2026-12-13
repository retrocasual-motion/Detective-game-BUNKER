# Шаг 1б: цвет граней к тону настоящей бумаги (после kn46_thorn.py, до kn46_clean.py)
import cv2,numpy as np
W='E:/Projects/bunker-media/probes/doc_aging/46/things/thorn/'; S='E:/Projects/bunker-media/probes/doc_aging/46/things/thorn/check/'
def col(n,wbox):
    i=cv2.imread(W+f'r_{n}.png').astype(np.float32); x0,y0,x1,y1=wbox
    w=np.percentile(i[y0:y1,x0:x1].reshape(-1,3),85,0); print(n,w)
    i=np.clip(i*(np.array([178,216,232])/w),0,255)
    L=cv2.cvtColor((i/255).astype(np.float32),cv2.COLOR_BGR2LAB)
    for c in (1,2): L[...,c]=cv2.GaussianBlur(cv2.medianBlur(L[...,c],5),(0,0),6)
    L[...,0]+=.6*(L[...,0]-cv2.GaussianBlur(L[...,0],(0,0),2.2))
    o=np.clip(cv2.cvtColor(L,cv2.COLOR_LAB2BGR),0,1)*255
    cv2.imwrite(W+f'c_{n}.png',o.astype(np.uint8)); return o.astype(np.uint8)
a=col('front',(20,2150,200,2420)); b=col('back',(10,1900,200,2400)); s=col('spine',(250,2230,400,2440)); e=col('edge',(0,0,200,2400))
cv2.imwrite(S+'c_a.jpg',cv2.resize(a,None,fx=.6,fy=.6,interpolation=3)); cv2.imwrite(S+'c_b.jpg',cv2.resize(np.hstack([s,b,e]),None,fx=.6,fy=.6,interpolation=3))
