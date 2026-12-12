"""24-11: размер лампы над дверью без новой генерации. python lamp_size_24_11.py IN OUT РАДИУС"""
import sys, numpy as np, cv2
from PIL import Image
src,dst,RN=sys.argv[1],sys.argv[2],float(sys.argv[3])
a=np.asarray(Image.open(src).convert('RGB')).astype(np.float32); CX,CY,R=1174,482,71.
k=RN/R; up=int(round(RN-R)); L=90
b=a.copy()
xa,xb=1150,1200; ya=396; src0=a[ya:414,xa:xb]; cy0=ya-up            # только муфта, труба остаётся своей
fx=np.clip(np.minimum(np.arange(xb-xa)-6,xb-xa-7-np.arange(xb-xa))/4.,0,1)[None,:,None]; fy=np.clip(np.arange(414-ya)/3.,0,1)[:,None,None]
b[cy0:cy0+414-ya,xa:xb]=b[cy0:cy0+414-ya,xa:xb]*(1-fx*fy)+src0*fx*fy        # муфта трубы поднимается вместе с верхом корпуса
p=a[CY-L:CY+L,CX-L:CX+L]; n=int(round(2*L*k)); p=cv2.resize(p,(n,n),interpolation=cv2.INTER_CUBIC)
p=np.clip(p+.5*(p-cv2.GaussianBlur(p,(0,0),1.6)),0,255)
y,x=np.mgrid[0:n,0:n].astype(np.float32); y-=n/2; x-=n/2; r=np.hypot(x,y); rr=RN+3.8*k*np.clip(y/np.maximum(r,1),0,1)
q=np.clip((rr-r)/1.6,0,1)[...,None]
y0,x0=CY-n//2,CX-n//2; z=b[y0:y0+n,x0:x0+n]
sh=np.clip(1-(r-rr)/9,0,1)*np.clip(y/RN,0,1)*(r>=rr-1); z*=1-.15*sh[...,None]
b[y0:y0+n,x0:x0+n]=z*(1-q)+p*q
Image.fromarray(np.clip(b,0,255).astype(np.uint8)).save(dst)
