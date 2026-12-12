"""Печать коробки HealthWay (11 × 14 × 8 см) развёртками и макет кадра 39-2 на столе медика.
usage: LOGO OUT_DIR  → art_back/front/real/fake.png, sheet.png (развёртки одним листом), layout.jpg"""
import sys, numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont
W,H,D=11,14,8; K=100; BG=(250,250,246); G=(46,158,79); DG=(31,92,52); TX=(58,60,58)
F=lambda n,s: ImageFont.truetype(n,s); T,TB='trebuc.ttf','trebucbd.ttf'
def face(w):
    im=Image.new('RGB',(w*K,H*K),BG); d=ImageDraw.Draw(im)
    d.rectangle([0,1190,im.width,1300],fill=G); return im,d
def logo(im,L,x,y,w):
    a=np.asarray(L.resize((w,w//3),3)).astype(float)/np.array([253,252,248]); b=np.asarray(im.crop((x,y,x+w,y+w//3))).astype(float)
    im.paste(Image.fromarray((np.clip(a,0,1)*b).astype(np.uint8)),(x,y))
def wrap(d,x,y,t,f,w,fill,lh):
    l=''
    for q in t.split():
        if d.textlength(l+' '+q,font=f)>w and l: d.text((x,y),l,font=f,fill=fill); y+=lh; l=q
        else: l=(l+' '+q).strip()
    d.text((x,y),l,font=f,fill=fill); return y+lh
def arts(L):
    b,d=face(W); logo(b,L,60,50,520); y=270
    d.text((80,y),'Комплекс для изоляции',font=F(TB,64),fill=DG); y+=100
    for h,t in (('Состав:','кальция карбонат, мальтодекстрин, магния цитрат, кислота лимонная, ароматизатор «лимон», витамин D3.'),('Применение:','1 стик в день. Растворить в стакане воды и выпить.'),('Хранение:','в сухом месте, при температуре до 25 °C.')):
        d.text((80,y),h,font=F(TB,42),fill=TX); y=wrap(d,80,y+50,t,F(T,42),940,TX,50)+18
    d.line([80,y+8,1020,y+8],fill=G,width=4); y+=26
    d.text((80,y),'Горячая линия HealthWay · справки по партиям',font=F(T,40),fill=TX); d.text((80,y+46),'1-800-555-0120',font=F(TB,86),fill=DG); print('back bottom',y+140)
    f,d=face(W); logo(f,L,70,110,960)
    d.text((80,560),'Комплекс',font=F(TB,124),fill=DG); d.text((80,690),'для изоляции',font=F(TB,124),fill=DG)
    d.text((80,870),'витамин D, кальций, магний',font=F(T,66),fill=TX); d.text((80,1010),'30 стиков',font=F(TB,84),fill=TX)
    r,d=face(D); logo(r,L,60,60,440)
    for i,t in enumerate(('Партия 0418','HW-09','годен до 03.2011')): d.text((80,330+i*80),t,font=F('arialbd.ttf',62),fill=(45,45,45))
    g=np.random.default_rng(4); x=80
    while x<440: w=int(g.integers(3,10)); d.rectangle([x,680,x+w,880],fill=(25,25,25)); x+=w+int(g.integers(4,10))
    d.text((90,888),'0 41800 09311 5',font=F('arial.ttf',38),fill=(25,25,25))
    yy,xx=np.mgrid[:210,:210]; h=np.stack([196+38*np.sin((xx+yy)/30+p) for p in (0,2,4)],-1)
    rr=np.hypot(xx-105,yy-105); h*=(1-.12*((rr<80)&(rr>70)))[...,None]; r.paste(Image.fromarray(h.clip(0,255).astype(np.uint8)),(520,690))
    d.rectangle([600,760,650,830],outline=(140,150,150),width=0)
    k,d=face(D); logo(k,L,60,60,440); d.rounded_rectangle([90,430,710,680],14,fill=(255,255,255),outline=(200,200,196),width=3); d.text((126,505),'партия 0417',font=F('cour.ttf',84),fill=(30,30,30))
    return b,f,r,k
if __name__=='__main__':
    L=Image.open(sys.argv[1]).convert('RGB'); O=sys.argv[2]; b,f,r,k=arts(L)
    for n,i in (('back',b),('front',f),('real',r),('fake',k)): i.save(f'{O}/art_{n}.png')
    s=Image.new('RGB',(1100*2+800*2+150,1460),(90,90,90)); x=30
    for i in (f,b,r,k): s.paste(i,(x,30)); x+=i.width+30
    s.resize((s.width//2,s.height//2),3).save(O+'/sheet.png')
    CW,CH=2400,1600; C=np.array([-36,-50,50.]); P=np.array([-36,19,7.]); n=(P-C)/np.linalg.norm(P-C); R=np.cross(n,[0,0,1]); R/=np.linalg.norm(R); U=np.cross(R,n); FL=3150
    pr=lambda p:(lambda q:[CW/2+FL*(q@R)/(q@n),CH/2-FL*(q@U)/(q@n)])(np.asarray(p,float)-C)
    cv=np.full((CH,CW,3),(22,62,78),np.float32)
    def fill(Q,c):
        global cv
        m=np.zeros((CH,CW),np.uint8); cv2.fillPoly(m,[np.int32(np.array([pr(q) for q in Q])*16)],255,cv2.LINE_AA,4); m=m[...,None]/255.; cv=cv*(1-m)+np.array(c)*m
    def quad(im,Q,s):
        global cv
        a=np.asarray(im).astype(np.float32)*s; h,w=a.shape[:2]; a=cv2.resize(a,(w//2,h//2),interpolation=cv2.INTER_AREA); h//=2; w//=2
        M=cv2.getPerspectiveTransform(np.float32([[0,0],[w,0],[w,h],[0,h]]),np.float32([pr(q) for q in Q])); m=cv2.warpPerspective(np.ones((h,w),np.float32),M,(CW,CH))[...,None]
        cv=cv*(1-m)+cv2.warpPerspective(a,M,(CW,CH),flags=cv2.INTER_AREA)*m
    fill([(-75,62,0),(75,62,0),(75,0,0),(-75,0,0)],(140,82,44)); fill([(-75,0,0),(75,0,0),(75,0,-3),(-75,0,-3)],(95,52,28))
    def block(x0,x1,y0,y1,h,c):
        c=np.array(c); fill([(x0,y1,h),(x1,y1,h),(x1,y0,h),(x0,y0,h)],c); fill([(x0,y0,h),(x1,y0,h),(x1,y0,0),(x0,y0,0)],c*.7)
        if x0>C[0]: fill([(x0,y1,h),(x0,y0,h),(x0,y0,0),(x0,y1,0)],c*.6)
        if x1<C[0]: fill([(x1,y0,h),(x1,y1,h),(x1,y1,0),(x1,y0,0)],c*.6)
    block(-70,-54,42,56,2.5,(190,180,160)); block(-50,-26,38,58,12,(170,175,160)); block(-8,36,40,53,2,(215,210,195)); 
    def box(x,y,a,fw,fe,open_=False):
        c,s=np.cos(a),np.sin(a); Q=lambda p,q,z:(x+p*c-q*s,y+p*s+q*c,z); w,d=W/2,D/2; global cv
        g=np.int32([pr(Q(p*1.1+.8,q*1.1+.4,0)) for p,q in ((-w,-d),(w,-d),(w,d),(-w,d))]); m=np.zeros((CH,CW),np.float32); cv2.fillConvexPoly(m,g,1); cv*=1-.5*cv2.GaussianBlur(m,(0,0),20)[...,None]
        top=[Q(-w,d,H),Q(w,d,H),Q(w,-d,H),Q(-w,-d,H)]
        if open_: fill(top,(60,58,54)); fill([Q(-w,d,H+6),Q(w,d,H+6),Q(w,d,H),Q(-w,d,H)],(225,224,216))
        else: fill(top,(250,250,246))
        quad(fw,[Q(-w,-d,H),Q(w,-d,H),Q(w,-d,0),Q(-w,-d,0)],.93)
        quad(fe,[Q(w,-d,H),Q(w,d,H),Q(w,d,0),Q(w,-d,0)],.8)
    box(-37,31,.07,f,r,True); box(-50,15,-.58,b,k); box(-25,13.5,-.92,b,r)
    Image.fromarray(cv.clip(0,255).astype(np.uint8)).save(O+'/layout.jpg',quality=94)
