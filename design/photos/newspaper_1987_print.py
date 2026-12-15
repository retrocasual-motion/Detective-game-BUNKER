# Газетная печать снимка 1987 (L831): RH_newspaper_v6 -> растр под 45 градусов -> краска на газетной бумаге -> скан.
# Образец тона: The Colony Courier, 24.12.1987 (texashistory.unt.edu, metapth1520348), скан с бумаги:
# плашка ~ (90,87,78), бумага ~ (212,206,190). Растр газет: 65-85 линий на дюйм.
import cv2, numpy as np, sys
M='E:/Projects/bunker-media/'; OUT=M+'references/characters/richard/newspaper_print/'
import os; os.makedirs(OUT,exist_ok=True)
MM=170; DPI=1200; W=round(MM/25.4*DPI); rng=np.random.default_rng(1987)
g=cv2.cvtColor(cv2.imread(M+'references/characters/richard/steps_v3/RH_newspaper_v6.png'),cv2.COLOR_BGR2GRAY).astype(np.float32)/255
H=round(W*g.shape[0]/g.shape[1])
def noise(s,h,w):
    k=max(1,int(s)); n=rng.standard_normal((h//k+3,w//k+3)).astype(np.float32); n=cv2.resize(n,(w,h),interpolation=cv2.INTER_CUBIC); return n/n.std()
def prep(g):      # как в репро-отделе: резкость и растянутые полутона, чтобы лицо не утонуло
    b=cv2.GaussianBlur(g,(0,0),9); g=np.clip(g+.5*(g-b),0,1)
    g=cv2.createCLAHE(1.3,(6,4)).apply((g*255).astype(np.uint8)).astype(np.float32)/255
    g=np.clip((g-.03)/.94,0,1)**.92
    return .05+.90*g          # в светах остаётся мелкая точка, в тенях — просвет
def screen(lpi):
    t=cv2.resize(prep(g),(W,H),interpolation=cv2.INTER_CUBIC)
    y,x=np.mgrid[0:H,0:W].astype(np.float32); f=lpi/DPI*2*np.pi; c=np.float32(np.sqrt(.5))
    x=x+1.0*noise(40,H,W); y=y+1.0*noise(40,H,W)
    s=(np.cos(f*c*(x+y))+np.cos(f*c*(x-y)))/4+.5
    # порог -> доля площади: выровнять распределение растровой функции
    q=np.quantile(s[::7,::7],np.linspace(0,1,257)); s=np.interp(s,q,np.linspace(0,1,257)).astype(np.float32)
    cov=np.clip(1-t-.01,0,1)                           # точка на плёнке чуть меньше: прирост добавит пресс
    ink=1/(1+np.exp(-((cov-(1-s))+.045*noise(3,H,W))*16))      # рваный край точки
    ink=cv2.GaussianBlur(ink.astype(np.float32),(0,0),2.2); ink=np.clip((ink-.28)/.5,0,1)   # прирост точки
    ink*=np.clip(.93+.035*noise(5,H,W)+.02*noise(160,H,W),.6,1)      # краска ложится неровно
    return cv2.resize(cv2.GaussianBlur(ink,(0,0),1.1),(W//2,H//2),interpolation=cv2.INTER_AREA)   # скан 600 dpi
def paper(h,w):
    p=cv2.imread(M+'references/traces/library/paper_base/TL-305.png')[:,:,:3].astype(np.float32)[200:2700,200:4000]
    p=cv2.resize(p,(w,h),interpolation=cv2.INTER_AREA) if w<p.shape[1] else cv2.resize(p,(w,h),interpolation=cv2.INTER_CUBIC)
    l=p.mean(2); d=l/cv2.GaussianBlur(l,(0,0),120); d=1+(d-1)*.5
    return np.array([184,205,215],np.float32)*d[...,None]
if __name__=='__main__':
    for lpi in (85,65):
        k=screen(lpi); h,w=k.shape; m=118
        cv2.imwrite(OUT+f'ink_{lpi}.png',np.round(255*(1-k)).astype(np.uint8))      # слой краски для вёрстки полосы (умножением)
        P=paper(h+2*m,w+2*m); K=np.zeros(P.shape[:2],np.float32); K[m:m+h,m:m+w]=k
        o=P*(1-K[...,None])+np.array([74,83,86],np.float32)*(P/np.array([184,205,215]))*K[...,None]
        o=cv2.GaussianBlur(o,(0,0),.55); cv2.imwrite(OUT+f'print_{lpi}.png',np.clip(o,0,255).round().astype(np.uint8)); print(lpi,o.shape)
    # показ: M168 — снимок целиком, M169 — лицо в 100 %
    from PIL import Image,ImageDraw,ImageFont
    I=[Image.open(OUT+f'print_{l}.png') for l in (85,65)]; F=ImageFont.truetype('arialbd.ttf',52); w,h=I[0].size
    def lab(o,x,y,n): d=ImageDraw.Draw(o); d.rectangle([x,y-70,x+66,y],fill=0); d.text((x+18,y-65),str(n),font=F,fill='white')
    a=[i.resize((1700,round(1700*h/w)),Image.LANCZOS) for i in I]; H2=a[0].height; o=Image.new('RGB',(1700,H2*2+24),(58,46,40))
    for n,i in enumerate(a): o.paste(i,(0,n*(H2+24))); lab(o,0,n*(H2+24)+H2,n+1)
    o.save('.preview/nb3/M168_news_full.jpg',quality=93,subsampling=0)
    cx,cy=int(118+4016*.512),int(118+2677*.37); o=Image.new('RGB',(1824,1000),(58,46,40))
    for n,i in enumerate(I): o.paste(i.crop((cx-450,cy-500,cx+450,cy+500)),(n*924,0)); lab(o,n*924,1000,n+1)
    o.save('.preview/nb3/M169_news_face.jpg',quality=93,subsampling=0)
