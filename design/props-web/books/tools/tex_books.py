# Карты двух книг для 3D: python tex_books.py  (вход — probes/doc_aging/4[16]/final, выход — probes/doc_aging/books3d/tex)
# Цвет — фото экземпляров (books_letter.py); форзац и первая страница — с фото NB3 41/final/book_open.jpg; рельеф — только из заломов и потёртостей, буквы не выпирают.
import cv2, numpy as np, os
from PIL import Image, ImageDraw, ImageFont
M='E:/Projects/bunker-media/probes/doc_aging/'; O=M+'books3d/tex/'; FN='E:/Projects/bunker-media/references/docs/covers_real/fonts/'; os.makedirs(O,exist_ok=True)
rng=np.random.default_rng(41); G=lambda a,s:cv2.GaussianBlur(a,(0,0),s)
def save(n,a,q=90): cv2.imwrite(O+n+'.webp',a,[cv2.IMWRITE_WEBP_QUALITY,q])
def noise(h,w,s,seed): r=np.random.default_rng(seed); k=max(1,int(s/4)); n=r.normal(0,1,(h//k+3,w//k+3)).astype(np.float32); n=G(n,max(.8,s/k)); n=cv2.resize(n,(w,h),interpolation=cv2.INTER_CUBIC); return (n-n.mean())/n.std()
def normal(h,k): dx=cv2.Sobel(h,cv2.CV_32F,1,0,ksize=3)*k; dy=cv2.Sobel(h,cv2.CV_32F,0,1,ksize=3)*k; z=np.ones_like(h); l=np.sqrt(dx*dx+dy*dy+1); return np.dstack([z/l,dy/l,-dx/l])*127.5+127.5  # BGR = Z, Y(вверх), X
# ---- потёртость: светлое и бесцветное тоньше ~2 мм; длинные прямые (рамки, линейки) и буквы вычитаются
def wear(img,ink):
    f=img.astype(np.float32)/255; l=f.max(2); s=l-f.min(2); d=np.clip(l-cv2.medianBlur((l*255).astype(np.uint8),41).astype(np.float32)/255-.06,0,1)*np.clip(1.15-2.2*s,0,1)
    sd=cv2.medianBlur((s*255).astype(np.uint8),61).astype(np.float32)/255-s; d=np.maximum(d,np.clip(G(sd,1)-.17,0,1)*np.clip((l-.6)*4,0,1))   # на цветном: краска сошла — цвет бледнее соседей
    b=(d>.05).astype(np.uint8); ln=cv2.morphologyEx(b,cv2.MORPH_OPEN,np.ones((1,170),np.uint8))|cv2.morphologyEx(b,cv2.MORPH_OPEN,np.ones((170,1),np.uint8))
    return np.clip(d*3,0,1)*(1-G(cv2.dilate(np.maximum(ln,ink),np.ones((9,9),np.uint8)).astype(np.float32),2))
def face(tag,src,ink,seed,gl):
    c=cv2.imread(src)[...,:3]; h,w=c.shape[:2]; W=wear(c,ink(h,w)); save(tag,c,90)
    hm=-G(W,1.6)*1.0+noise(h,w,130,seed)*.055+noise(h,w,34,seed+1)*.012   # залом продавлен; бумага под плёнкой чуть волнистая
    n=normal(cv2.resize(hm,(w//2,h//2),interpolation=cv2.INTER_AREA),1.5); save(tag+'_n',n,92)
    r=gl+.028*noise(h,w,90,seed+2)+.014*noise(h,w,12,seed+3)+.42*G(W,2.2); sc=np.zeros((h,w),np.uint8)   # редкие тонкие царапины плёнки — только в матовости
    q=np.random.default_rng(seed+9)
    for _ in range(46): x,y=q.integers(0,w),q.integers(0,h); a=q.uniform(0,6.28); L=q.uniform(30,260); cv2.line(sc,(int(x),int(y)),(int(x+L*np.cos(a)),int(y+L*np.sin(a))),int(q.uniform(40,130)),1,cv2.LINE_AA)
    r=np.clip(r+G(sc.astype(np.float32)/255,.7)*.35,.2,.95); save(tag+'_r',cv2.resize((r*255).astype(np.uint8),(w//2,h//2),interpolation=cv2.INTER_AREA),88)
K=M+'46/final/book/'; C=M+'41/final/book/'; U=M+'46/things/thorn/out/'
def ink(base,src,*no,keep=None):  # буквы = разница с картой до набора; no — участки рисунка, где светлое не залом; keep — полоса настоящего залома поверх них
    def f(h,w):
        m=np.zeros((h,w),np.uint8)
        for q in no: cv2.fillPoly(m,[np.array(q,np.int32)],1)
        if keep: k=np.zeros_like(m); cv2.polylines(k,[np.array(keep,np.int32)],False,1,90); m[k>0]=0
        if base: i=cv2.resize(cv2.imread(U+base),(w,h)).astype(np.int16); m|=(G(np.abs(i-cv2.imread(src)[...,:3].astype(np.int16)).max(2).astype(np.float32),1.5)>14).astype(np.uint8)
        return cv2.dilate(m,np.ones((9,9),np.uint8))
    return f
B=lambda x0,y0,x1,y1:[(x0,y0),(x1,y0),(x1,y1),(x0,y1)]
face('k_f',K+'front.png',ink(None,None,B(55,45,1290,2460),B(1290,90,1440,420),B(1290,1500,1400,2460)),1,.40); face('k_b',K+'back.png',ink(None,None,B(90,45,1445,2460)),5,.42); face('k_s',K+'spine.png',lambda h,w:np.zeros((h,w),np.uint8),9,.46)
face('m_f',C+'front.png',ink('mk_front.png',C+'front.png',B(110,150,1400,1600),B(60,20,1000,150),keep=[(780,170),(1495,580)]),13,.36)
face('m_b',C+'back.png',ink('mk_back.png',C+'back.png',B(30,50,520,640),B(560,1480,1470,2310),B(90,2030,720,2370)),17,.40); face('m_s',C+'spine.png',lambda h,w:(lambda m:[m.__setitem__((slice(150,2350),slice(50,205)),1),m][1])(np.zeros((h,w),np.uint8)),21,.42)
for t,d in (('k_e',K),('m_e',C)): save(t,cv2.imread(d+'edge.png')[...,:3],88)
# ---- форзац и первая страница с фото: верхний и нижний край — ломаные, чтобы снять изгиб листа
P=cv2.imread(M+'41/final/book_open.jpg'); Z=P.shape[1]/2100
def unroll(top,bot,w=1200,h=1968):
    t=np.array(top,np.float32); b=np.array(bot,np.float32); u=np.linspace(0,1,w,dtype=np.float32)
    def pl(p): s=np.r_[0,np.cumsum(np.hypot(*np.diff(p,axis=0).T))]; s/=s[-1]; return np.interp(u,s,p[:,0]),np.interp(u,s,p[:,1])
    (tx,ty),(bx,by)=pl(t),pl(b); v=np.linspace(0,1,h)[:,None]; mx=tx[None]*(1-v)+bx[None]*v; my=ty[None]*(1-v)+by[None]*v; return cv2.remap(P,(mx*Z).astype(np.float32),(my*Z).astype(np.float32),cv2.INTER_AREA if 0 else cv2.INTER_CUBIC)
ins=unroll([(172,112),(500,142),(800,182),(1034,226)],[(158,1640),(600,1598),(850,1571),(1034,1542)])
pg=unroll([(1050,226),(1120,203),(1250,190),(1500,185),(1760,187),(1852,199)],[(1050,1542),(1120,1559),(1300,1569),(1600,1567),(1852,1552)])
def flat(i,tone,k,s=260):  # общий свет снимка убрать (его даёт сцена), пожелтение к краям оставить на долю 1−k
    f=i.astype(np.float32); d=f.copy(); g=cv2.cvtColor(i,cv2.COLOR_BGR2GRAY); m=(g<110).astype(np.uint8); m=cv2.dilate(m,np.ones((13,13),np.uint8)); lo=G(cv2.inpaint(i,m,9,cv2.INPAINT_TELEA).astype(np.float32),s); return np.clip(f/lo**k*(lo.mean((0,1))**k)*(np.array(tone,np.float32)/lo.mean((0,1))),0,255)
tone=(206,224,232); ins=flat(ins,(208,222,229),.75); pg=flat(pg,(191,213,226),.55)
g=cv2.cvtColor(pg.astype(np.uint8),cv2.COLOR_BGR2GRAY); m=cv2.dilate((g<150).astype(np.uint8),np.ones((11,11),np.uint8)); m[:230]=0; m[1000:]=0; m[:,:180]=0; m[:,1100:]=0
def sheet(tag,a,seed):
    a=np.clip(a,0,255).astype(np.uint8); save(tag,a,90); l=cv2.cvtColor(a,cv2.COLOR_BGR2GRAY).astype(np.float32)/255; l=np.where(l<.55,G(l,20),l); h,w=l.shape; n=normal(cv2.resize((l-G(l,9))*1.3+noise(h,w,160,seed)*.05,(w//2,h//2),interpolation=cv2.INTER_AREA),1.2); save(tag+'_n',n,90)
sheet('m_i',ins,31); sheet('m_p',pg,32)
# Кейт: та же бумага другой стороной, без надписи; титул — наш набор, только автор и название
cl=cv2.inpaint(np.clip(pg,0,255).astype(np.uint8),m,9,cv2.INPAINT_TELEA).astype(np.float32); gr=pg-G(pg,6); patch=np.roll(gr,700,0); cl=cl*(1-m[...,None])+(G(cl,5)+patch*.9)*m[...,None]
cl=cl[::-1]*np.array([.965,.99,1.0]); t=Image.new('L',(1200,1968),0); d=ImageDraw.Draw(t)
for s,f,z,y in (('Колин Маккалоу','Alice',62,330),('ПОЮЩИЕ','Philosopher-Bold',128,690),('В ТЕРНОВНИКЕ','Philosopher-Bold',128,830),('роман','Alice',52,1030)):
    fp=[x for x in os.listdir(FN) if x.lower().startswith(f.lower().split('-')[0]) and ('bold' in x.lower() or '-' not in f)][0]; F=ImageFont.truetype(FN+fp,z); d.text((610-d.textlength(s,font=F)/2,y),s,font=F,fill=255)
t=G(np.asarray(t).astype(np.float32)/255,.9)*(.86+.06*noise(1968,1200,3,40)); cl=cl*(1-t[...,None])+np.array([46,44,50.])*t[...,None]
sheet('k_p',cl,33); sheet('k_i',ins[::-1]*np.array([.94,.99,1.]),34)
# картон закладки — кусок форзаца, темнее и теплее
bm=ins[300:300+820,300:300+330]; bm=cv2.resize(bm,(330,820))*np.array([.80,.90,.97]); save('k_m',np.clip(bm+noise(820,330,2,50)[...,None]*2.2+noise(820,330,40,51)[...,None]*2,0,255).astype(np.uint8),90)
L=[cv2.resize(cv2.imread(O+x+'.webp'),(420,690)) for x in ('k_f','k_f_n','k_f_r','m_f_n','m_b_n','m_i','m_p','k_i','k_p')]; cv2.imwrite(M+'books3d/check_tex.jpg',np.hstack(L)); print(sum(os.path.getsize(O+f) for f in os.listdir(O))/1e6,'МБ')
