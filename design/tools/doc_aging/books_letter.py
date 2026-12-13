# Шаг 3: русские надписи на настоящих обложках + карты для 3D (перед, оборот, корешок, обрез) + вид «в руках».
import cv2,numpy as np,os
from PIL import Image,ImageDraw,ImageFont
M='E:/Projects/bunker-media/'; T=M+'probes/doc_aging/46/things/thorn/'; F=M+'references/docs/covers_real/fonts/'
K=M+'probes/doc_aging/46/final/book/'; C=M+'probes/doc_aging/41/final/book/'
for d in (K,C): os.makedirs(d,exist_ok=True)
PH,YE,JO,AL=F+'Philosopher-Bold.ttf',F+'YesevaOne-Regular.ttf',F+'Jost.ttf',F+'Alice-Regular.ttf'
NAR='C:/Windows/Fonts/arialnb.ttf' if os.path.exists('C:/Windows/Fonts/arialnb.ttf') else 'C:/Windows/Fonts/bahnschrift.ttf'
def font(f,s,w=None):
    x=ImageFont.truetype(f,s)
    if w:
        x.set_variation_by_axes([w])
    return x
def box(m,t,f,x0,x1,y0,y1,sw=9): # растянуть слово точно в рамку
    ft=font(f,600); b=ft.getbbox(t,stroke_width=sw); im=Image.new('L',(b[2]-b[0]+4,b[3]-b[1]+4))
    ImageDraw.Draw(im).text((2-b[0],2-b[1]),t,font=ft,fill=255,stroke_width=sw,stroke_fill=255)
    im=np.array(im.resize((x1-x0,y1-y0),Image.LANCZOS),np.float32)/255; m[y0:y1,x0:x1]=np.maximum(m[y0:y1,x0:x1],im)
def para(m,txt,ft,x,y,w,lh,gap):
    im=Image.fromarray((m*255).astype(np.uint8)); d=ImageDraw.Draw(im)
    for p in txt.split('\n'):
        ln=''
        for q in p.split(' '):
            if d.textlength((ln+' '+q).strip(),font=ft)>w: d.text((x,y),ln,font=ft,fill=255); y+=lh; ln=q
            else: ln=(ln+' '+q).strip()
        d.text((x,y),ln,font=ft,fill=255); y+=lh+gap
    m[:]=np.array(im,np.float32)/255; return y
def ink(i,m,c,seed=1,tex=.35,soft=1.1): # краска: чуть неровная, фактура карты просвечивает
    h,w=i.shape[:2]; r=np.random.default_rng(seed); i=i.astype(np.float32)
    n=cv2.GaussianBlur(r.normal(0,1,(h,w)).astype(np.float32),(0,0),2); n/=n.std()
    m=np.clip(cv2.GaussianBlur(m,(0,0),soft),0,1)*(.955+.02*n)
    hi=i-cv2.GaussianBlur(i,(0,0),6); return np.clip(i*(1-m[...,None])+(np.array(c,np.float32)+hi*tex)*m[...,None],0,255).astype(np.uint8)
def keep(i,o,thr,k=13): # светлые заломы — поверх букв
    g=cv2.cvtColor(i,cv2.COLOR_BGR2GRAY).astype(np.float32); t=g-cv2.morphologyEx(g,cv2.MORPH_OPEN,np.ones((k,k),np.uint8))
    a=np.clip((t-thr)/25,0,1)[...,None]; return (o*(1-a)+i*a).astype(np.uint8)
BLACK=(34,30,30); CREAM=(168,212,220)
# ---------- Кейт
f=cv2.imread(T+'out/f_front.png'); h,w=f.shape[:2]; m=np.zeros((h,w),np.float32)
box(m,'БЕСТСЕЛЛЕР № 1',PH,104,640,164,222,4); box(m,'AVON/35741/$2.50',NAR,1030,1335,176,212,0)
m[248:253,104:1392]=1; m[420:425,104:1392]=1
box(m,'КОЛИН МАККАЛОУ',PH,100,1394,284,396,10); box(m,'ПОЮЩИЕ',PH,102,1390,462,886); box(m,'В',PH,102,330,848,1168); box(m,'ТЕРНОВНИКЕ',PH,100,1396,1212,1526)
o=ink(f,m,BLACK)
g=(m<.5).astype(np.uint8); n,l,s,_=cv2.connectedComponentsWithStats(g,connectivity=4) # солнце в «О»
for k in range(1,n):
    x,y,a,b,ar=s[k]
    if 250<x<520 and 440<y<700 and ar>9000 and b>150:
        q=cv2.GaussianBlur(cv2.dilate((l==k).astype(np.float32),np.ones((5,5))),(0,0),1)[...,None]
        sun=f.astype(np.float32)-cv2.GaussianBlur(f.astype(np.float32),(0,0),8)+np.array([38,104,226.]); o=np.clip(np.where(m[...,None]>.5,o,o*(1-q)+sun*q),0,255).astype(np.uint8); print('sun',s[k]); break
o=keep(f,o,28); KF=cv2.resize(o,(1500,2460),interpolation=cv2.INTER_AREA)
b=cv2.imread(T+'out/n_back.png'); m=np.zeros(b.shape[:2],np.float32); box(m,'ПОЮЩИЕ В ТЕРНОВНИКЕ',PH,150,1350,86,196,6)
TXT=('Австралия, двадцатые годы. Семья Клири приезжает в Дрохеду, овечье имение, где до ближайшего соседа полдня верхом.\n'
 'Мэгги — единственная девочка в доме, полном братьев. Время для неё находится только у молодого священника. Ральф сослан в эту глушь за дерзость; он умён, честолюбив и давно дал обет. Мэгги вырастет, и обет станет мешать обоим.\n'
 'А потом будет правда, которую она скажет ему слишком поздно.')
y=para(m,TXT,font(JO,66,500),152,262,1200,86,42); print('text end',y)
box(m,'СЕМЕЙНАЯ САГА',PH,152,560,y+6,y+52,4)
KB=keep(b,ink(b,m,BLACK,2,soft=.7),34)
s0=cv2.imread(T+'out/n_spine.png'); mm=np.zeros(s0.shape[:2],np.float32); mm[70:300,170:300]=1; mm=cv2.GaussianBlur(mm,(0,0),14)[...,None]
s0=(s0*(1-mm)+np.roll(s0,-240,0)*mm).astype(np.uint8) # след марки — кусок того же корешка ниже
s0=cv2.resize(s0,(400,2460),interpolation=cv2.INTER_AREA); m=np.zeros(s0.shape[:2],np.float32)
box(m,'КОЛИН',PH,28,190,700,748,8); box(m,'МАККАЛОУ',PH,28,320,762,810,8); box(m,'ПОЮЩИЕ',PH,28,300,838,922,9); box(m,'В',PH,28,72,926,988,9); box(m,'ТЕРНОВНИКЕ',PH,28,378,1004,1072,9)
KS=keep(s0,ink(s0,m,BLACK,3),40,9)
def pages(n,w,h=2460,seed=11): # обрез: листы по толщине, тон — как на фото экземпляра (пожелтел к краям)
    r=np.random.default_rng(seed); x=np.arange(w)[None,:]+cv2.GaussianBlur(r.normal(0,1,(h,1)).astype(np.float32),(0,0),160)*26+cv2.GaussianBlur(r.normal(0,1,(h,w)).astype(np.float32),(0,0),sigmaX=3,sigmaY=40)*9
    t=np.repeat(r.normal(0,1,n),4); t=cv2.GaussianBlur(t.astype(np.float32)[None],(0,0),1.1)[0]; t/=t.std()
    v=t[np.clip((x/w*(len(t)-1)).astype(int),0,len(t)-1)]
    u=np.abs(np.linspace(-1,1,h))[:,None]**6; b=np.array([150,188,206.])[None,None]*(1+.045*v[...,None]-.10*u[...,None])
    return np.clip(b+cv2.GaussianBlur(r.normal(0,1,(h,w)).astype(np.float32),(0,0),.8)[...,None]*4,0,255).astype(np.uint8)
E_=pages(230,400)
# ---------- Мика
f=cv2.imread(T+'out/mk_front.png'); f=cv2.resize(f,(1500,2430)); m=np.zeros(f.shape[:2],np.float32)
box(m,'И никого',YE,290,1215,1700,1880,7); box(m,'не стало',YE,290,1215,1915,2055,7); m[2082:2086,105:1412]=1; box(m,'Агата Кристи',YE,330,1185,2125,2270,6)
MF=keep(f,ink(f,m,CREAM,4,.5),999)
b=cv2.resize(cv2.imread(T+'out/mk_back.png'),(1500,2430)); m=np.zeros(b.shape[:2],np.float32); box(m,'Агата Кристи',YE,582,1180,48,150,6); m[164:167,582:1410]=1
T2=('Восемь гостей и двое слуг собираются на острове. Хозяин дома не появляется.\n'
 'После ужина голос с пластинки обвиняет каждого из них в убийстве, за которое никого не судили. Лодки с берега нет. К утру гостей становится меньше.\n'
 'Самый известный роман Агаты Кристи.')
print('text end',para(m,T2,font(AL,70),584,200,800,90,30)); MB=ink(b,m,CREAM,5,.5,.7)
st=MB[260:2390,60:520]; base=cv2.GaussianBlur(cv2.resize(MB[700:1500,200:540],(300,2430)),(0,0),25).astype(np.float32)*.9
r=np.random.default_rng(7); base+=cv2.GaussianBlur(r.normal(0,1,base.shape[:2]).astype(np.float32),(0,0),1.1)[...,None]*4
for x,a in ((70,46),(152,30),(228,60)): # вертикальные заломы корешка
    xs=x+cv2.GaussianBlur(r.normal(0,1,(2430,1)).astype(np.float32),(0,0),60).ravel()*50; am=np.clip(cv2.GaussianBlur(r.normal(0,1,(2430,1)).astype(np.float32),(0,0),14).ravel()*9+.55,0,1)
    X=np.arange(300)[None,:]; g=np.exp(-((X-xs[:,None])/1.5)**2)*am[:,None]*a; base+=g[...,None]
m=np.zeros((300,2430),np.float32); box(m,'Агата Кристи',YE,150,820,95,215,5); box(m,'И никого не стало',YE,930,1960,95,200,5); m=cv2.rotate(m,cv2.ROTATE_90_CLOCKWISE)
MS=ink(np.clip(base*.62,0,255).astype(np.uint8),m,CREAM,6,.6)
MS=cv2.resize(MS,(250,2430),interpolation=cv2.INTER_AREA)
for d,a in ((K,dict(front=KF,back=KB,spine=KS,edge=E_)),(C,dict(front=MF,back=MB,spine=MS,edge=pages(110,250,2430,12)))):
    for k,v in a.items(): cv2.imwrite(d+k+'.png',v)
S='E:/Projects/bunker-media/probes/doc_aging/46/things/thorn/check/'
H=1400; R=lambda i:cv2.resize(i,(int(i.shape[1]*H/i.shape[0]),H),interpolation=3)
cv2.imwrite(S+'k.jpg',np.hstack([R(x) for x in (KB,KS,KF,E_)])); cv2.imwrite(S+'m.jpg',np.hstack([R(x) for x in (MB,MS,MF)]))
# скруглённые стёртые углы у крышек (альфа); у корешка углы прямые
for d,hh in ((K,2460),(C,2430)):
    for n,right in (('front',True),('back',False)):
        v=cv2.imread(d+n+'.png')[...,:3]; h,w=v.shape[:2]; a=np.full((h,w),255,np.uint8); R_=34
        for y0,yc in ((0,R_),(h-R_,h-R_-1)):
            x0,xc=(w-R_,w-R_-1) if right else (0,R_); a[y0:y0+R_,x0:x0+R_]=0; cv2.circle(a,(xc,yc),R_,255,-1)
        a=cv2.GaussianBlur(a,(0,0),1.2); cv2.imwrite(d+n+'.png',np.dstack([v,a]))
