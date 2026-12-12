"""Аварийная лампа (та же, что на 24-11) в готовых кадрах. python alarm_lamps_final.py FINAL_DIR NB3_DIR OUT_DIR
22-01, 22-08 — погашенная (28.10 тревоги нет): вклейка зон из LP-1 и LP-2. 24-03, 24-07 — красный свет коридора за проёмом (13.10, ART-20)."""
import sys, numpy as np, cv2
from PIL import Image
F,N,O=sys.argv[1:4]
L=lambda p:np.asarray(Image.open(p).convert('RGB')).astype(np.float32)
sv=lambda a,p:Image.fromarray(np.clip(a+.5,0,255).astype(np.uint8)).save(f'{O}/{p}')
G=lambda a,s:cv2.GaussianBlur(a,(0,0),s)
def paste(a,nb,crop,zones,dim=1.,blur=0):
    x0,y0,x1,y1=crop; w,h=x1-x0,y1-y0; o=a[y0:y1,x0:x1].copy()
    n=cv2.resize(L(nb),(w,h),interpolation=cv2.INTER_AREA)
    if blur: n=G(n,blur)
    e=lambda v:G(cv2.cvtColor(v.astype(np.uint8),cv2.COLOR_RGB2GRAY).astype(np.float32),1.5)
    m=np.full((h,w),255,np.uint8)
    for p in zones: cv2.fillPoly(m,[np.int32(p)-[x0,y0]],0)
    cc,M=cv2.findTransformECC(e(o),e(n),np.eye(2,3,dtype=np.float32),cv2.MOTION_AFFINE,(3,300,1e-7),m,5); print('совпадение',round(cc,4),M.round(3).tolist())
    n=cv2.warpAffine(n,M,(w,h),flags=cv2.INTER_LANCZOS4|cv2.WARP_INVERSE_MAP,borderMode=cv2.BORDER_REPLICATE)
    for p in zones:
        z=np.zeros((h,w),np.uint8); cv2.fillPoly(z,[np.int32(p)-[x0,y0]],255); z=z.astype(np.float32)/255
        ring=cv2.dilate(z,np.ones((41,41)))-z; s=30                       # тон — по кольцу вокруг зоны
        g=np.stack([G(o[...,c]*ring,s)/np.maximum(G(n[...,c]*ring,s),1e-3) for c in range(3)],-1); g=np.clip(g,.7,1.4)
        zz=G(z,5)[...,None]; o=o*(1-zz)+n*g*zz
    a[y0:y1,x0:x1]=o; return a
R=lambda x0,y0,x1,y1:[(x0,y0),(x1,y0),(x1,y1),(x0,y1)]
a=L(f'{F}/22/22-01.png')
a=paste(a,f'{N}/LP-1_2201.jpg',(1950,0,3850,1425),[R(3415,128,3645,545),R(2610,745,2760,905),R(2318,778,2446,892)]); sv(a,'22-01_lamp.png')
a=L(f'{F}/22/22-08.png')
a=paste(a,f'{N}/LP-2_2208.jpg',(1650,600,2450,1200),[R(2052,752,2160,958)],blur=.8); sv(a,'22-08_lamp.png')
# 22-12: та же лампа над дверью узла связи, за ступенью (вырезка из LP-2, масштаб по латунной табличке у двери)
a=L(f'{F}/22/22-12.png'); b=L(f'{N}/LP-2_2208.jpg')
P=np.float32([(383,60),(490,60),(490,130),(478,130),(478,620),(495,625),(492,685),(540,690),(590,720),(640,800),(670,900),(681,1030),(669,1160),(630,1290),(570,1390),(510,1428),(440,1425),(380,1439),(310,1419),(255,1370),(225,1290),(180,1190),(157,1120),(120,1115),(120,1085),(155,1055),(175,950),(205,850),(260,765),(340,715),(385,685),(383,620),(398,615),(398,130),(383,130)])*1.052/3+[1180,480]
q=8; al=np.zeros(b.shape[:2],np.uint8); cv2.fillPoly(al,[np.int32(P*q)],255,cv2.LINE_AA,3); al=al.astype(np.float32)/255
k=800/2336*1.03; c=np.float32([1180+421/3,480+1115/3]); to=np.float32([2652,1877])
M=np.float32([[k,0,to[0]-k*c[0]],[0,k,to[1]-k*c[1]]]); H,W=a.shape[:2]; sg=.5/k*.8
w=lambda v:cv2.warpAffine(G(v,sg),M,(W,H),flags=cv2.INTER_AREA,borderMode=cv2.BORDER_CONSTANT)
lamp,la=w(b*al[...,None]),w(al); lamp=lamp/np.maximum(la,1e-3)[...,None]
wall=np.zeros((H*1,W),np.uint8); cv2.fillPoly(wall,[np.int32(np.float32([(2500,1796),(2628,1796),(2628.5,1823),(2633,1829),(2639,1828),(2664.7,1828),(2666.3,1832.6),(2693.2,1926.5),(2500,1926.5)])*q)],255,cv2.LINE_AA,3); wall=G(wall.astype(np.float32)/255,.6)
tone=a[1850:1900,2600:2612].mean((0,1))/b[900:1000,1190:1215].mean((0,1)); tone=tone**.75; print('тон',tone.round(2))
sh=cv2.warpAffine(G(la,3.5),np.float32([[1,0,4],[0,1,4]]),(W,H)); a*=(1-.45*sh*wall)[...,None]
m=(la*wall)[...,None]; a=a*(1-m)+lamp*tone*m; sv(a,'22-12_lamp.png')

def red(a,parts,tint=(1.02,.36,.30),dim=.82):
    """красный свет коридора: часть = (многоугольник, сила вверху, сила внизу, мягкость края); тихо, как на 24-05"""
    H,W=a.shape[:2]; t=np.zeros((H,W),np.float32); yy=np.mgrid[:H,:W][0].astype(np.float32)
    for p,k0,k1,f in parts:
        p=np.float32(p); z=np.zeros((H,W),np.uint8); cv2.fillPoly(z,[np.int32(p)],255,cv2.LINE_AA)
        u=np.clip((yy-max(p[:,1].min(),0))/np.ptp(np.clip(p[:,1],0,H)),0,1); t=np.maximum(t,G(z.astype(np.float32)/255,f)*(k0+(k1-k0)*u))
    lum=(a@np.float32([.35,.5,.15]))[...,None]; t=t[...,None]
    r=.6*a*np.float32([1.08,.5,.45])+.4*lum*np.float32(tint)
    return a*(1-t)+r*dim*t
K=lambda pts,s,x,y:[(x+p[0]*s,y+p[1]*s) for p in pts]
a=L(f'{F}/24/24-07.png'); s=3100/1500
a=red(a,[(K([(205,-5),(398,-5),(392,108),(372,420),(347,775),(345,790),(156,812),(160,700),(183,340)],s,900,0),.92,.62,2.2),
         (K([(398,-5),(470,-5),(425,790),(350,785)],s,900,0),.35,.12,26),
         (K([(640,1058),(760,1042),(1372,968),(1378,1075),(640,1075)],4/3,0,2300-535*4/3),.75,.75,3)]); sv(a,'24-07_red.png')
a=L(f'{F}/24/24-03.png'); s=4000/1800
a=red(a,[(K([(338,-5),(812,-5),(815,181),(757,176),(371,243)],s,0,0),.85,.5,3),
         (K([(372,215),(757,160),(830,185),(800,205),(380,285)],s,0,0),.3,.1,22)]); sv(a,'24-03_red.png')
