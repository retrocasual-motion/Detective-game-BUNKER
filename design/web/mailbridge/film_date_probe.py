import sys,base64,pathlib;sys.path.insert(0,'.');sys.argv=['x']
import letters as l
from playwright.sync_api import sync_playwright
from PIL import Image,ImageDraw,ImageFont
import numpy as np,cv2
FR=pathlib.Path('C:/Users/USER/AppData/Local/Temp/claude/s/647458371652/scratchpad/fr');M='E:/Projects/bunker-media/'
d=lambda p:'data:image/png;base64,'+base64.b64encode(open(M+p,'rb').read()).decode()
old=d('assets/13_brands/hexon_old_2008/concepts/hexon_old_R1A.png');now=d('assets/13_brands/hexon_current/hexon_now_mark_KC.png');rh=d('references/characters/richard/frames_v1/RH_oldfilm_v1.png')
base='<!doctype html><meta charset=utf-8><style>*{box-sizing:border-box;margin:0}body{width:1072px;height:565px;font:16px/1.5 Tahoma;overflow:hidden;background:#fff;color:#26323a}</style>'
F='''<style>.v{width:672px;height:504px;margin:12px auto;background:#0b1418;position:relative;overflow:hidden;color:#d9e4e6}.c{position:absolute;inset:0;display:flex;flex-direction:column;align-items:center;justify-content:center;filter:blur(.45px)}.c img{width:150px;filter:brightness(0) invert(.86)}.n{font:600 40px/1 "Century Gothic",Futura,Tahoma;letter-spacing:.06em;margin:24px 0 8px}.s{font:19px Georgia;color:#a9bcc0}.d{position:absolute;bottom:46px;font:20px Georgia;color:#9fb2b7}.q{position:absolute;left:30px;bottom:52px;font:20px Georgia;color:#fff;text-shadow:0 1px 3px #000}.t{position:absolute;left:0;right:0;bottom:0;height:26px;background:rgba(0,0,0,.6);font:12px/26px Tahoma;padding-left:12px}.b{position:absolute;left:100px;right:14px;top:11px;height:4px;background:#50616a}.b i{display:block;height:4px;background:#c9d8dc}</style>'''
def film(t,a=0,b=0,c=0,txt='',rich=False):
    inner=f'<img src="{rh}" style="width:672px;height:504px"><div class=q>Р. Хейл, основатель</div>' if rich else f'<div class=c><img src="{old}" style="opacity:{a}"><div class=n style="opacity:{a}">HEXON BIO</div><div class=s style="opacity:{b}">спокойствие — это наука</div><div class=d style="opacity:{c}">{txt}</div></div>'
    return base+F+f'<div class=v>{inner}<div class=t>▶ 0:{t:02d} / 0:24<div class=b><i style="width:{t/24*100:.0f}%"></i></div></div></div>'
H=f'<style>.h{{display:flex;align-items:center;gap:16px;padding:18px 40px;border-bottom:3px solid #0A6E9C}}.h img{{height:52px}}.h b{{font-size:24px;color:#0A6E9C}}.m{{width:640px;margin:56px auto}}h1{{font-size:24px;font-weight:normal;margin-bottom:10px}}p{{color:#5b6a72}}.f{{margin-top:34px;display:flex;align-items:center;gap:14px}}.i{{border:1px solid #8ea2ad;padding:9px 14px;width:210px;height:48px;font-size:19px;letter-spacing:.04em}}.k{{background:#0A6E9C;color:#fff;padding:10px 26px}}table{{border-collapse:collapse;width:100%;margin-top:14px}}td{{border-bottom:1px solid #d5dfe4;padding:7px 4px;vertical-align:top}}td:first-child{{width:150px;color:#5b6a72}}.o{{margin-top:22px;font-size:17px}}</style><div class=h><img src="{now}"><b>HEXON BIO</b><span>Хранилище документов</span></div>'
def door(v): return base+H+f'<div class=m><h1>Архив проекта программы № VL-31</h1><p>Электронные копии бумаг офиса программы<br>Владелец — Р. Хейл. Зашифровано владельцем</p><div class=f><span>Пароль владельца</span><span class=i>{v or "<span style=color:#9aa7ae>ДД.ММ.ГГГГ</span>"}</span><span class=k>Открыть</span></div></div>'
dos=base+H+'<div class=m style="margin-top:30px;width:760px"><h1>Досье вещества X-17</h1><table><tr><td>Вещество</td><td>X-17</td></tr><tr><td>Назначение</td><td>снижение панической дезорганизации поведения при угрозе</td></tr><tr><td>Форма</td><td>стик, растворить в воде; суточная доза — 1 стик</td></tr></table><div class=o>Основание программы: инцидент 12.12.1987, ТЦ „Пайн-Плаза“;<br>приложение: вырезка — газета округа, 14.12.1987</div></div>'
W1='12.12.1987 — чтобы это не повторилось';W2='с 12.12.1987'
fu='hexon-bio.com/media';du='docs.hexon-bio.com/vl-31'
P=[('rich',film(19,rich=True),fu,1600),('k1',film(20,.4),fu,120),('k2',film(20,1),fu,700),('k3',film(21,1,.5),fu,120),('k4',film(21,1,1),fu,700),('k5',film(22,1,1,.5,W2),fu,120),('k6',film(23,1,1,1,W2),fu,1000),('end',film(24,1,1,1,W2),fu,2600),
 ('d0',door(''),du,1700),('d1',door('12.'),du,300),('d2',door('12.12.'),du,300),('d3',door('12.12.1987'),du,1300),('dos',dos,du,3500),('w1',film(24,1,1,1,W1),fu,0)]
with sync_playwright() as pw:
    b=pw.chromium.launch();pg=b.new_page(viewport={'width':l.PW,'height':l.PH},device_scale_factor=2)
    for n,h,u,t in P: pg.set_content(h);pg.wait_for_timeout(200);pg.screenshot(path=str(FR/f'{n}.png'))
    b.close()
O=pathlib.Path('E:/Projects/Detective-game-BUNKER/.preview/web/film-date');O.mkdir(parents=True,exist_ok=True)
G=[];T=[]
for n,h,u,t in P:
    l.in_pc(FR/f'{n}.png',FR,n,'HEXON BIO' if u==fu else 'Хранилище документов',u)
    im=Image.open(FR/f'PC_{n}.png').convert('RGB')
    if t: G.append(im.crop((395,95,1645,895)).resize((1000,640),Image.LANCZOS));T.append(t)
G[0].save(O/'film.gif',save_all=True,append_images=G[1:],duration=T,loop=0,optimize=True)
w=None
for cc in('avc1','mp4v'):
    w=cv2.VideoWriter(str(O/f'film_{cc}.mp4'),cv2.VideoWriter_fourcc(*cc),25,(1000,640));print(cc,w.isOpened())
    if w.isOpened():
        for g,t in zip(G,T):
            f=cv2.cvtColor(np.array(g),cv2.COLOR_RGB2BGR)
            for _ in range(round(t/40)): w.write(f)
        w.release();break
ft=ImageFont.truetype('C:/Windows/Fonts/arialbd.ttf',44)
for i,n in((1,'w1'),(2,'end')):
    im=Image.open(FR/f'PC_{n}.png').convert('RGB').resize((1600,900),Image.LANCZOS);dr=ImageDraw.Draw(im);dr.rectangle((0,0,55,62),fill=(12,12,12));dr.text((15,6),str(i),font=ft,fill=(240,240,240));im.save(O/f'{i}.jpg',quality=92)
s=Image.new('RGB',(2000,1920))
for k,i in enumerate((0,4,7,8,11,12)): s.paste(G[i],((k%2)*1000,(k//2)*640))
s.save(FR/'sheet.png')
