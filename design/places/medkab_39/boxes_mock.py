"""Быстрый набросок кадра 39-2 (три коробки HealthWay) и проба «МК-02» на 39-1. Не чистовой вид.
usage: FINAL_39-1 LOGO OUT_DIR"""
import sys, numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont, ImageFilter
src, logo, out = sys.argv[1:4]
W,H,D = 14,11,8.5      # см: ширина, высота, глубина коробки (оценка)
K=60                   # точек на см в развёртке
F=lambda n,s: ImageFont.truetype(n,s)
T,TB,AR='trebuc.ttf','trebucbd.ttf','arial.ttf'
LG=Image.open(logo).convert('RGB')
G=(46,158,79)
def face(w,h,top=True):
    im=Image.new('RGB',(int(w*K),int(h*K)),(246,246,242)); d=ImageDraw.Draw(im)
    if top: d.rectangle([0,im.height-int(1.5*K),im.width,im.height-int(.5*K)],fill=G)
    return im,d
def back():
    im,d=face(W,H); l=LG.resize((300,100)); im.paste(l,(40,30))
    d.text((40,150),'Комплекс для изоляции',font=F(TB,42),fill=(30,60,40))
    y=215
    for t in ('Состав на 1 стик: карбонат кальция,','цитрат магния, витамин D3, лимонная','кислота, мальтодекстрин.','Хранить в сухом месте при +5…+25 °C.','30 стиков'):
        d.text((40,y),t,font=F(T,27),fill=(50,50,50)); y+=36
    d.text((40,y+12),'Горячая линия HealthWay',font=F(TB,27),fill=(30,60,40)); d.text((40,y+46),'1-800-555-0120',font=F(TB,42),fill=(30,60,40))
    d.text((390,y+62),'(справки по партиям)',font=F(T,24),fill=(50,50,50)); return im
def end(real):
    im,d=face(D,H)
    if real:
        for i,t in enumerate(('Партия 0418','HW-09','годен до 03.2011')): d.text((35,70+i*44),t,font=F(T,34),fill=(40,40,40))
        rng=np.random.default_rng(4); x=35
        while x<300: w=int(rng.integers(2,8)); d.rectangle([x,240,x+w,340],fill=(20,20,20)); x+=w+int(rng.integers(3,8))
        h=np.zeros((110,110,3),np.uint8); yy,xx=np.mgrid[:110,:110]
        for c,p in enumerate((0,2,4)): h[...,c]=185+45*np.sin((xx+yy)/14+p)
        im.paste(Image.fromarray(h),(350,235)); d.ellipse([375,260,435,320],outline=(120,140,130),width=5)
    else:
        d.rectangle([50,150,440,290],fill=(255,255,255),outline=(190,190,185),width=2); d.text((80,186),'партия 0417',font=F('cour.ttf',52),fill=(25,25,25))
    return im
def front():
    im,d=face(W,H); im.paste(LG.resize((600,200)),(60,50))
    d.text((60,290),'Комплекс для изоляции',font=F(TB,52),fill=(30,60,40)); d.text((60,365),'витамин D, кальций, магний',font=F(T,36),fill=(50,50,50)); d.text((60,425),'30 стиков',font=F(TB,40),fill=(50,50,50)); return im
# камера
CW,CH=2400,1600; C=np.array([0,-62,38.]); L=np.array([0,0,4.5])
f=(L-C)/np.linalg.norm(L-C); r=np.cross(f,[0,0,1]); r/=np.linalg.norm(r); u=np.cross(r,f); FL=3050
def pr(p): q=np.asarray(p,float)-C; return [CW/2+FL*(q@r)/(q@f), CH/2-FL*(q@u)/(q@f)]
cv=np.zeros((CH,CW,3),np.float32); yy,xx=np.mgrid[:CH,:CW]
cv[:]=np.array([118,74,44]); cv*= (1.08-.45*(((xx-1200)/1500)**2+((yy-800)/1100)**2))[...,None]
def quad(im,P,k):
    global cv
    a=np.asarray(im).astype(np.float32)*k; h,w=a.shape[:2]
    M=cv2.getPerspectiveTransform(np.float32([[0,0],[w,0],[w,h],[0,h]]),np.float32([pr(p) for p in P]))
    m=cv2.warpPerspective(np.ones((h,w),np.float32),M,(CW,CH),flags=cv2.INTER_AREA)[...,None]
    cv=cv*(1-m)+cv2.warpPerspective(a,M,(CW,CH),flags=cv2.INTER_AREA)*m
def box(x,y,ang,fw,fe,side):
    global cv
    c,s=np.cos(ang),np.sin(ang); R=lambda a,b,z:[x+a*c-b*s,y+a*s+b*c,z]
    g=np.int32([pr(R(a*1.12+.6,b*1.12+.6,0)) for a,b in ((-W/2,-D/2),(W/2,-D/2),(W/2,D/2),(-W/2,D/2))])
    m=np.zeros((CH,CW),np.float32); cv2.fillConvexPoly(m,g,1); cv*=1-.55*cv2.GaussianBlur(m,(0,0),22)[...,None]
    w,d=W/2,D/2
    quad(face(W,D,False)[0],[R(-w,d,H),R(w,d,H),R(w,-d,H),R(-w,-d,H)],1.0)
    quad(fw,[R(-w,-d,H),R(w,-d,H),R(w,-d,0),R(-w,-d,0)],.9)
    if side>0: quad(fe,[R(w,-d,H),R(w,d,H),R(w,d,0),R(w,-d,0)],.74)
    else: quad(fe,[R(-w,d,H),R(-w,-d,H),R(-w,-d,0),R(-w,d,0)],.74)
box(0,15,0.06,front(),end(True),1)
box(-13.5,-1,-.62,back(),end(False),1)
box(11,-1,-.62,back(),end(True),1)
Image.fromarray(np.clip(cv,0,255).astype(np.uint8)).save(out+'/M113.jpg',quality=92)
# «МК-02» на копире общего вида (39-1) и увеличения
a=Image.open(src).convert('RGB'); s=Image.new('RGB',(480,190),(226,224,214)); d=ImageDraw.Draw(s); d.text((50,30),'МК-02',font=F('arialbd.ttf',120),fill=(45,45,45))
P=np.float32([[2672,1600],[2726,1601],[2726,1622],[2672,1621]]); M=cv2.getPerspectiveTransform(np.float32([[0,0],[480,0],[480,190],[0,190]]),P)
A=np.asarray(a).astype(np.float32); m=cv2.warpPerspective(np.ones((190,480),np.float32),M,a.size,flags=cv2.INTER_AREA)
b=cv2.GaussianBlur(np.asarray(s).astype(np.float32),(0,0),4); b=cv2.warpPerspective(b,M,a.size,flags=cv2.INTER_AREA)*.72
A=A*(1-m[...,None])+b*m[...,None]; a=Image.fromarray(A.clip(0,255).astype(np.uint8))
o=Image.new('RGB',(1812,900)); o.paste(a.crop((160,920,700,1460)).resize((900,900),3),(0,0)); o.paste(a.crop((2500,1390,2800,1690)).resize((900,900),3),(912,0))
d=ImageDraw.Draw(o)
for i,x in enumerate((0,912)): d.rectangle([x,0,x+70,76],fill=(0,0,0)); d.text((x+18,4),str(i+1),font=F('arialbd.ttf',58),fill=(255,255,255))
o.save(out+'/M114.jpg',quality=93)
