# Обои телефона 48 (L949): снимок NB3 -> камера телефона 2009 года -> кадр 3:5 -> примерка на экран кода (ART-106).
import cv2, numpy as np, pathlib, sys
from playwright.sync_api import sync_playwright
D='E:/Projects/bunker-media/references/characters/ana/'; T=pathlib.Path('.preview/ana').resolve(); rng=np.random.default_rng(48)
CX={1:.52,2:.49,3:.47,4:.46,5:.52,6:.56,7:.5,8:.47,9:.5,10:.47}; IDS=[int(a) for a in sys.argv[3:]] or [4,5,6,7]; OUT=sys.argv[1:3]   # запуск: ana_wallpaper.py кадры.jpg экран.jpg 4 5 6 7
TOP={8:.055,9:.06,10:.07}   # сколько срезать сверху (доля высоты): лицо выше поля кода
SKY={7:(380,190)}   # ровное небо сверху тянем, чтобы лицо встало ниже уведомлений: (сколько строк, на сколько)
def phone_cam(i,cx,sky=None,top=0):
    i=i[round(i.shape[0]*top):]
    if sky: a,b=sky; i=np.vstack([cv2.resize(i[:a],(i.shape[1],a+b),interpolation=cv2.INTER_CUBIC),i[a:-b]])
    h,w=i.shape[:2]; cw=round(h*.6); x=int(np.clip(w*cx-cw/2,0,w-cw)); i=i[:,x:x+cw]
    s=cv2.resize(i,(960,1600),interpolation=cv2.INTER_AREA).astype(np.float32)          # 2 Мп: деталь камеры телефона
    s=cv2.GaussianBlur(s,(0,0),.75); s=s+.7*(s-cv2.GaussianBlur(s,(0,0),1.6))            # мягкая оптика и резкость прошивки
    l=s.mean(2,keepdims=True)/255; n=rng.standard_normal(s.shape).astype(np.float32); n=.6*cv2.GaussianBlur(n,(0,0),.9)*2+.4*n.mean(2,keepdims=True)
    s=s+n*(3.6-2.2*l); s=255*np.clip((s/255-.015)*1.05,0,1)**.97                         # шум в тенях, света чуть подрезаны
    b=cv2.imencode('.jpg',np.clip(s,0,255).astype(np.uint8),[1,82])[1]; return cv2.imdecode(b,1)
HTML='''<style>*{box-sizing:border-box;margin:0}body{background:#3a2e28;display:flex;gap:30px;padding:30px;width:max-content;font-family:"Segoe UI",Tahoma,sans-serif;color:#fff}
.p{width:540px;height:900px;position:relative;overflow:hidden;border-radius:6px;outline:14px solid #0b0b0c;background-size:cover}
.st{position:absolute;inset:0 0 auto;height:36px;background:#0b0b0c;font-weight:700;font-size:23px;color:#f5c33b;text-align:right;padding:2px 10px}
.c{position:absolute;left:18px;top:42px;font-size:56px;font-weight:200;text-shadow:0 1px 5px #000a}.d{position:absolute;right:18px;top:74px;font-size:22px;text-shadow:0 1px 4px #000c}
.n{position:absolute;left:18px;right:18px;height:54px;border-radius:9px;background:rgb(18 18 20/.66);border:1px solid #ffffff40;font-size:24px;padding:9px 18px}
.g{position:absolute;inset:500px 0 0;background:linear-gradient(transparent,rgb(8 8 10/.72) 34%)}.t{position:absolute;top:556px;width:100%;text-align:center;font-size:26px;text-shadow:0 1px 4px #000}
.o{position:absolute;top:596px;width:100%;display:flex;justify-content:center;gap:20px}.o i{width:20px;height:20px;border:3px solid #fff;border-radius:50%}
.k{position:absolute;left:50px;right:50px;top:628px;display:grid;grid-template-columns:repeat(3,1fr);gap:8px}.k b{height:58px;border-radius:8px;background:linear-gradient(rgb(60 60 64/.72),rgb(20 20 23/.78));border:1px solid #ffffff45;text-align:center;font:400 33px/54px "Segoe UI"}
u{position:absolute;left:0;bottom:0;width:66px;height:66px;background:#000;font:700 46px/64px Arial;text-align:center;text-decoration:none;z-index:9}</style>'''
def ui(n): return f'<div class=p style="background-image:url(ana{n}_phone.jpg)"><div class=g></div><div class=st>09:40</div><div class=c>09:40</div><div class=d>Mon, 16 Nov</div><div class=n style="top:126px"><b>Ana</b> — 41 missed calls</div><div class=n style="top:188px"><b>Voicemail</b> — 3 new</div><div class=t>Enter passcode</div><div class=o><i></i><i></i><i></i><i></i></div><div class=k>'+''.join(f'<b>{k}</b>' if k!='' else '<span></span>' for k in '1 2 3 4 5 6 7 8 9'.split()+['','0','⌫'])+f'</div><u>{IDS.index(n)+1}</u></div>'
if __name__=='__main__':
    for n in IDS:
        o=phone_cam(cv2.imread(D+f'ana{n}.jpg'),CX[n],SKY.get(n),TOP.get(n,0)); cv2.imwrite(D+f'ana{n}_phone.jpg',o,[1,93]); cv2.imwrite(str(T/f'ana{n}_phone.jpg'),o,[1,93])
    (T/'m.html').write_text('<meta charset=utf8>'+HTML+''.join(ui(n) for n in IDS),encoding='utf8')
    with sync_playwright() as p:
        b=p.chromium.launch(); g=b.new_page(viewport={'width':30+570*len(IDS),'height':960}); g.goto((T/'m.html').as_uri()); g.screenshot(path=str(T/'m.png')); b.close()
    cv2.imwrite(OUT[1],cv2.imread(str(T/'m.png')),[1,94])
    I=[cv2.imread(D+f'ana{n}_phone.jpg') for n in IDS]
    for n,i in enumerate(I,1): cv2.rectangle(i,(0,1600),(110,1490),(0,0,0),-1); cv2.putText(i,str(n),(32,1574),cv2.FONT_HERSHEY_DUPLEX,2.4,(255,255,255),5,cv2.LINE_AA)
    g=np.full((1600,24,3),(40,46,58),np.uint8); cv2.imwrite(OUT[0],cv2.resize(np.hstack(sum([[i,g] for i in I],[])[:-1]),None,fx=.8,fy=.8,interpolation=cv2.INTER_AREA),[1,93])
