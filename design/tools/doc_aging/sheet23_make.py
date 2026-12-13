"""Лист 23 «Заключение эксперта»: рисунок и подпись эксперта из кадров NB3 → прозрачные вырезки → вёрстка.
python -X utf8 sheet23_make.py <media>/probes/doc_aging <выход.html>   (слои print | type | newman)
Набор — F23-1 (автор 13.12: «1, машинка»): бланк ОБР-17 с графами, заполнен на машинке; другие виды — sheet23_fonts.py.
Тексты — design/documents/tech/23_expert_report.md. Кадры: 23/nb3_N23-2.jpg (рисунок), nb3_N23-3.jpg (подписи).
"""
import sys, cv2, numpy as np
from PIL import Image
R, OUT = sys.argv[1], sys.argv[2]; PEN = (26, 30, 88)          # тёмно-синяя паста эксперта


def ink(p, box=None):
    """Чернила кадра → RGBA одного цвета: плотность — по отличию от местного тона бумаги."""
    a = np.asarray(Image.open(p).convert('RGB')).astype(np.float32)
    if box: a = a[box[1]:box[3], box[0]:box[2]]
    g = a[..., :2].mean(2); bg = cv2.GaussianBlur(cv2.dilate(g, np.ones((41, 41))), (0, 0), 25)
    d = np.clip((bg - g - 14) / 168, 0, 1)
    n, lab, st, _ = cv2.connectedComponentsWithStats((d > .1).astype(np.uint8), connectivity=8)
    keep = np.isin(lab, [i for i in range(1, n) if st[i, 4] >= 60]); d = d * cv2.dilate(keep.astype(np.uint8), np.ones((5, 5)))
    return d


def save(d, p):
    ys, xs = np.where(d > .1); d = d[ys.min():ys.max() + 1, xs.min():xs.max() + 1]
    im = np.zeros(d.shape + (4,), np.uint8); im[..., :3] = PEN; im[..., 3] = (d * 250).astype(np.uint8)
    Image.fromarray(im).save(p); return d.shape


d = ink(f'{R}/23/nb3_N23-2.jpg')
# выноска «срез» — к рваному краю: подпись с линией на 46 px левее, разрыв кромки полосы закрыть соседним участком
S = np.zeros(d.shape, np.uint8); cv2.fillPoly(S, [np.int32([[1760, 440], [1925, 440], [1925, 535], [1845, 540], [1768, 722], [1738, 722], [1800, 540], [1760, 535]])], 1)
edge = np.zeros_like(S); edge[640:676, 1735:1800] = 1
part = d * S; rest = d * (1 - S); gap = (S & edge) > 0; rest[gap] = np.roll(np.roll(d, 46, 1), -11, 0)[gap]
d = np.maximum(rest, np.roll(part, -46, 1) * (1 - np.roll(edge & S, -46, 1)))
sh = save(d, f'{R}/23/sketch.png'); ss = save(ink(f'{R}/23/nb3_N23-3.jpg', (1700, 280, 2528, 640)), f'{R}/23/newman_sig_N1-3.png'); print(sh, ss)

import random  # noqa: E402
M = 'file:///E:/Projects/bunker-media/assets/13_brands/bureau/bureau_blackwood_mark.png'; B = '#1C346E'
C1, C2, C3 = 'Плита лопнула по старой трещине.', 'Временную стяжку срезало боковой нагрузкой.', 'Следов умышленного повреждения нет.'
OBJ = 'Крепление перил, верх восточной лестницы'
FIX={'а':(0,.5),'е':(0,-.6),'р':(.5,.3),'т':(-.4,0),'о':(0,.4),'л':(.5,-.3),'н':(0,.6),'в':(-.5,0),'0':(0,-.6),'9':(.4,.5)}
random.seed(23)
def tw(s):   # машинка: у каждой литеры свой постоянный сдвиг + немного случайного, удар разной силы
    o=[]
    for c in s:
        if c==' ': o.append(' '); continue
        x,y=FIX.get(c.lower(),(0,0)); x+=random.gauss(0,.22); y+=random.gauss(0,.2)+(.5 if c.isupper() else 0)
        o.append(f'<i style="left:{x:.2f}px;top:{y:.2f}px;opacity:{min(1,max(.74,random.gauss(.92,.07))):.2f}">{c}</i>')
    return ''.join(o)

L, W, y, s1 = 84, 646, 176, 600
html = f'''<!doctype html>
<!-- Материал 23, набор F23-1. Собрано sheet23_make.py — правки там. Слои: print (бланк) | type (машинка) | newman (ручка) | all. -->
<html lang="ru"><head><meta charset="utf-8"><style>html,body{{margin:0;background:#fff}}
.page{{position:relative;width:794px;height:1123px;overflow:hidden;color:{B};font-family:"Bahnschrift Condensed","Bahnschrift","Arial Narrow",sans-serif}}
.page>*{{position:absolute}} .n{{white-space:nowrap}} .k{{font-size:11px;letter-spacing:.7px;text-transform:uppercase;font-weight:600}} .bx{{border:1.4px solid {B};box-sizing:border-box}} .hl{{height:0;border-top:1.4px solid {B}}} .vl{{width:0;border-left:1.4px solid {B}}}
.org b{{display:block;font-size:19px;letter-spacing:.4px;font-weight:600}} .org span{{font-size:14px}} .case{{border:1.4px solid {B};padding:4px 11px;font-size:15px}} .foot{{font-size:8px;color:#666}}
.tw{{font-family:"Courier New",monospace;color:#1d1d22;font-size:19.6px;line-height:1.5;white-space:pre;filter:url(#strike)}} .tw i{{position:relative;font-style:normal}}
body:not([data-layer="all"]) [class*="L-"]{{visibility:hidden}} {" ".join(f'body[data-layer="{l}"] .L-{l}{{visibility:visible!important}}' for l in ("print", "type", "newman"))}
</style></head><body data-layer="all"><svg width="0" height="0" style="position:absolute"><filter id="strike" x="-2%" y="-10%" width="104%" height="120%"><feTurbulence baseFrequency=".38" numOctaves="2" seed="4" result="n"/><feMorphology in="SourceGraphic" operator="dilate" radius=".34" result="d"/><feDisplacementMap in="d" in2="n" scale=".9" xChannelSelector="R" yChannelSelector="G" result="e"/><feColorMatrix in="n" type="matrix" values="0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 -2.2 2.1" result="m"/><feComposite in="e" in2="m" operator="in"/><feGaussianBlur stdDeviation=".28"/></filter></svg><div class="page">
<img class="L-print" style="left:84px;top:50px;width:62px" src="{M}"><div class="org L-print" style="left:160px;top:58px;line-height:1.25"><b>Окружное бюро расследований</b><span>Лаборатория</span></div>
<div class="case n L-print" style="right:64px;top:66px">Дело № 09-1128</div><i class="hl L-print" style="left:{L}px;width:{W}px;top:124px"></i>
<b class="n L-print" style="left:{L}px;top:137px;font-size:23px;letter-spacing:2.4px;font-weight:600">ЗАКЛЮЧЕНИЕ ЭКСПЕРТА</b>
<div class="bx L-print" style="left:{L}px;top:{y}px;width:{W}px;height:792px"></div>
<b class="k L-print" style="left:{L+9}px;top:{y+7}px">Что исследовали</b><div class="tw L-type" style="left:{L+12}px;top:{y+22}px">{tw(OBJ)}</div>
<i class="vl L-print" style="left:{L+496}px;top:{y}px;height:60px"></i><b class="k L-print" style="left:{L+505}px;top:{y+7}px">Дата</b><div class="tw L-type" style="left:{L+506}px;top:{y+22}px">{tw("30.10.2009")}</div>
<i class="hl L-print" style="left:{L}px;width:{W}px;top:{y+60}px"></i><img class="L-newman" style="left:{L+(W-s1)/2}px;top:{y+104}px;width:{s1}px" src="file:///{R}/23/sketch.png">
<i class="hl L-print" style="left:{L}px;width:{W}px;top:{y+446}px"></i><b class="k L-print" style="left:{L+9}px;top:{y+454}px">Вывод</b>
<div class="tw L-type" style="left:{L+12}px;top:{y+484}px;line-height:2.1">{tw(C1)}
{tw(C2)}
{tw(C3)}</div>
<i class="hl L-print" style="left:{L}px;width:{W}px;top:{y+656}px"></i><b class="k L-print" style="left:{L+9}px;top:{y+664}px">Эксперт</b><img class="L-newman" style="left:{L+90}px;top:{y+692}px;width:178px" src="file:///{R}/23/newman_sig_N1-3.png">
<div class="foot L-print" style="left:{L}px;bottom:30px">Форма ОБР-17 · ред. 2008</div></div>
<script>document.fonts.ready.then(()=>document.body.dataset.ready='1')</script></body></html>'''
open(OUT, 'w', encoding='utf8').write(html)
