"""Лист 23: три варианта набора бланка (1 — графы и машинка, 2 — синие плашки, 3 — антиква). Рисунок и подпись — вырезки sheet23_make.py.
python -X utf8 sheet23_fonts.py   → .preview/n23v/v1…v3.html, дальше render.js. Запускать из корня рабочей копии.
"""
import random
from PIL import Image
R='E:/Projects/bunker-media/probes/doc_aging/23'; M='file:///E:/Projects/bunker-media/assets/13_brands/bureau/bureau_blackwood_mark.png'
sw,sh=Image.open(R+'/sketch.png').size
B='#1C346E'; C1='Плита лопнула по старой трещине.'; C2='Временную стяжку срезало боковой нагрузкой.'; C3='Следов умышленного повреждения нет.'
OBJ='Крепление перил, верх восточной лестницы'
FIX={'а':(0,.5),'е':(0,-.6),'р':(.5,.3),'т':(-.4,0),'о':(0,.4),'л':(.5,-.3),'н':(0,.6),'в':(-.5,0),'0':(0,-.6),'9':(.4,.5)}
random.seed(23)
def tw(s):   # машинка: у каждой литеры свой постоянный сдвиг + немного случайного, удар разной силы
    o=[]
    for c in s:
        if c==' ': o.append(' '); continue
        x,y=FIX.get(c.lower(),(0,0)); x+=random.gauss(0,.22); y+=random.gauss(0,.2)+(.5 if c.isupper() else 0)
        o.append(f'<i style="left:{x:.2f}px;top:{y:.2f}px;opacity:{min(1,max(.74,random.gauss(.92,.07))):.2f}">{c}</i>')
    return ''.join(o)
def sk(x,y,w): return f'<img class="L-newman" style="left:{x}px;top:{y}px;width:{w}px" src="file:///{R}/sketch.png">'
def sig(x,y,w=170): return f'<img class="L-newman" style="left:{x}px;top:{y}px;width:{w}px" src="file:///{R}/newman_sig_N1-3.png">'
HEAD='''<!doctype html><html lang="ru"><head><meta charset="utf-8"><style>html,body{margin:0;background:#fff}
.page{position:relative;width:794px;height:1123px;overflow:hidden;color:%s;font-family:"Bahnschrift Condensed","Bahnschrift","Arial Narrow",sans-serif}
.page>*{position:absolute} .n{white-space:nowrap} .k{font-size:11px;letter-spacing:.7px;text-transform:uppercase;font-weight:600} .bx{border:1.4px solid %s;box-sizing:border-box} .hl{height:0;border-top:1.4px solid %s} .vl{width:0;border-left:1.4px solid %s}
.org b{display:block;font-size:19px;letter-spacing:.4px;font-weight:600} .org span{font-size:14px} .case{border:1.4px solid %s;padding:4px 11px;font-size:15px}
.foot{font-size:8px;color:#666} .tw{font-family:"Courier New",monospace;color:#1d1d22;font-size:19.6px;line-height:1.5;white-space:pre;filter:url(#strike)} .tw i{position:relative;font-style:normal}
%s</style></head><body data-layer="all" data-ready="1"><svg width="0" height="0" style="position:absolute"><filter id="strike" x="-2%%" y="-10%%" width="104%%" height="120%%"><feMorphology operator="dilate" radius=".34"/><feTurbulence baseFrequency=".55" numOctaves="2" seed="4" result="n"/><feDisplacementMap in2="n" in="SourceGraphic" scale="0"/><feMorphology in="SourceGraphic" operator="dilate" radius=".34" result="d"/><feDisplacementMap in="d" in2="n" scale="1.5" xChannelSelector="R" yChannelSelector="G" result="e"/><feColorMatrix in="n" type="matrix" values="0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 -2.6 2.35" result="m"/><feComposite in="e" in2="m" operator="in"/><feGaussianBlur stdDeviation=".22"/></filter></svg><div class="page">'''
def head(css=''): return HEAD%(B,B,B,B,B,css)
org=f'<img style="left:84px;top:50px;width:62px" src="{M}"><div class="org" style="left:160px;top:58px;line-height:1.25"><b>Окружное бюро расследований</b><span>Лаборатория</span></div>'
E='</div></body></html>'
# 1 — бланк с графами, заполнен на машинке (Arkansas State Crime Laboratory)
L,W=84,646; y=176; s1=600
v1=head()+org+f'''<div class="case n" style="right:64px;top:66px">Дело № 09-1128</div><i class="hl" style="left:{L}px;width:{W}px;top:124px"></i>
<b class="n" style="left:{L}px;top:137px;font-size:23px;letter-spacing:2.4px;font-weight:600">ЗАКЛЮЧЕНИЕ ЭКСПЕРТА</b>
<div class="bx" style="left:{L}px;top:{y}px;width:{W}px;height:792px"></div>
<b class="k" style="left:{L+9}px;top:{y+7}px">Что исследовали</b><div class="tw" style="left:{L+12}px;top:{y+22}px">{tw(OBJ)}</div>
<i class="vl" style="left:{L+496}px;top:{y}px;height:60px"></i><b class="k" style="left:{L+505}px;top:{y+7}px">Дата</b><div class="tw" style="left:{L+506}px;top:{y+22}px">{tw("30.10.2009")}</div>
<i class="hl" style="left:{L}px;width:{W}px;top:{y+60}px"></i>{sk(L+(W-s1)/2,y+92,s1)}
<i class="hl" style="left:{L}px;width:{W}px;top:{y+446}px"></i><b class="k" style="left:{L+9}px;top:{y+454}px">Вывод</b>
<div class="tw" style="left:{L+12}px;top:{y+484}px;line-height:2.1">{tw(C1)}
{tw(C2)}
{tw(C3)}</div>
<i class="hl" style="left:{L}px;width:{W}px;top:{y+656}px"></i><b class="k" style="left:{L+9}px;top:{y+664}px">Эксперт</b>{sig(L+90,y+690,200)}
<div class="foot" style="left:{L}px;bottom:30px">Форма ОБР-17 · ред. 2008</div>'''+E
# 2 — компьютерный бланк с синими плашками (St. Louis County)
bar=lambda t,yy:f'<div style="left:{L}px;top:{yy}px;width:{W}px;height:30px;background:{B};color:#fff;text-align:center;font:700 14.5px/30px Arial;letter-spacing:1.2px">{t}</div>'
css='.a{font:700 17px/1.7 Arial;color:#17181c;white-space:nowrap}.l{font:400 15px/1.7 Arial;color:#17181c;white-space:nowrap}'
v2=head(css)+f'''<img style="left:{L}px;top:44px;width:80px" src="{M}"><div class="n" style="left:{L+100}px;top:50px;width:546px;text-align:center;font:700 23px/1.2 Arial;letter-spacing:.2px">ОКРУЖНОЕ БЮРО РАССЛЕДОВАНИЙ</div>
<div class="n" style="left:{L+100}px;top:82px;width:546px;text-align:center;font:400 18px/1.2 Arial;letter-spacing:.6px">ЛАБОРАТОРИЯ · ЗАКЛЮЧЕНИЕ ЭКСПЕРТА</div><i style="left:{L+100}px;top:116px;width:546px;border-top:3px solid {B}"></i>
<div class="bx" style="left:{L}px;top:156px;width:{W}px;height:84px"></div>
<span class="l" style="left:{L+12}px;top:164px">Дело №:</span><span class="a" style="left:{L+140}px;top:163px">09-1128</span><span class="l" style="left:{L+430}px;top:164px">Дата:</span><span class="a" style="left:{L+484}px;top:163px">30.10.2009</span>
<span class="l" style="left:{L+12}px;top:200px">Исследовали:</span><span class="a" style="left:{L+140}px;top:199px">{OBJ}</span>
{bar("ИССЛЕДОВАНИЕ",252)}<div class="bx" style="left:{L}px;top:290px;width:{W}px;height:350px"></div>{sk(L+(W-s1)/2,324,s1)}
{bar("ВЫВОД",652)}<div class="bx" style="left:{L}px;top:690px;width:{W}px;height:138px"></div><div class="a" style="left:{L+16}px;top:706px;line-height:2.05">{C1}<br>{C2}<br>{C3}</div>
<div class="bx" style="left:{L}px;top:840px;width:{W}px;height:92px"></div><span class="l" style="left:{L+12}px;top:880px">Эксперт:</span><i style="left:{L+86}px;top:906px;width:250px;border-top:1.2px solid #17181c"></i>{sig(L+110,862,190)}
<div class="foot" style="left:{L}px;bottom:30px">Форма ОБР-17 · ред. 2008</div>'''+E
# 3 — официальное письмо лаборатории, антиква (Connecticut Forensic Science Laboratory)
P="'Palatino Linotype','Book Antiqua',serif"; css=f'.p{{font:400 18.5px/1.6 {P};color:#17171a;white-space:nowrap}}.pb{{font:700 15px/1.6 {P};color:#17171a;letter-spacing:.5px;white-space:nowrap}}'
v3=head(css)+f'''<img style="left:362px;top:38px;width:70px" src="{M}"><div class="n" style="left:0;width:794px;top:130px;text-align:center;font:700 22px/1.3 {P};letter-spacing:1.6px;color:{B}">ОКРУЖНОЕ БЮРО РАССЛЕДОВАНИЙ</div>
<div class="n" style="left:0;width:794px;top:161px;text-align:center;font:400 15.5px/1.3 {P};letter-spacing:4px;color:{B}">ЛАБОРАТОРИЯ</div><div class="n" style="left:0;width:794px;top:206px;text-align:center;font:700 20px/1.3 {P};letter-spacing:1px;color:#17171a;text-decoration:underline;text-underline-offset:4px">ЗАКЛЮЧЕНИЕ ЭКСПЕРТА</div>
<span class="pb" style="left:{L}px;top:262px">ДЕЛО №:</span><span class="p" style="left:{L+160}px;top:258px">09-1128</span><span class="pb" style="left:{L+404}px;top:262px">ДАТА:</span><span class="p" style="left:{L+474}px;top:258px">30.10.2009</span>
<span class="pb" style="left:{L}px;top:296px">ИССЛЕДОВАЛИ:</span><span class="p" style="left:{L+160}px;top:292px">{OBJ.lower()}</span><i style="left:{L}px;top:340px;width:{W}px;border-top:2.4px solid #17171a"></i>
{sk(L+(W-s1)/2,378,s1)}<span class="pb" style="left:{L}px;top:704px">ВЫВОД:</span><div class="p" style="left:{L}px;top:732px;line-height:1.75">{C1}<br>{C2}<br>{C3}</div>
{sig(L+10,888,190)}<i style="left:{L}px;top:932px;width:260px;border-top:1.2px solid #17171a"></i><span class="p" style="left:{L}px;top:936px;font-size:15px">Р. Ньюмен, эксперт</span>
<div class="foot" style="left:{L}px;bottom:30px">Форма ОБР-17 · ред. 2008</div>'''+E
for i,v in enumerate((v1,v2,v3),1): open(f'.preview/n23v/v{i}.html','w',encoding='utf8').write(v)
