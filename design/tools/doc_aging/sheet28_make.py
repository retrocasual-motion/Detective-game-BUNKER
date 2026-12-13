"""Лист 28 «Протокол изъятия»: бланк бюро + строки Коннора (вырезки sheet28_hand.py) → вёрстка 28_seizure.html.
python -X utf8 sheet28_make.py <media>/probes/doc_aging <выход.html>   Тексты — design/documents/tech/28_seizure.md.
"""
import sys, numpy as np
from PIL import Image
R, OUT = sys.argv[1], sys.argv[2]
SMALL = {'date', 'raw', 'obj', 'note1', 'tray', 'pierce', 'dot', 't3', 't4', 't5', 't6', 't7', 't8'}   # кадры C5, C6 крупнее C4


def img(k, x, base, s=1.0, p=None, cls='L-connor', f=None):
    """Вырезка k: левый край x, базовая линия base (css px)."""
    p = p or f'{R}/28/hand/{k}.png'; im = Image.open(p); a = np.asarray(im)[..., 3] / 255.
    f = (f or (0.0655 if k in SMALL else 0.094)) * s
    pr = np.convolve(a.sum(1), np.ones(7) / 7, 'same'); h = len(pr); lo = int(h * .35)
    b = lo + int(np.argmax(pr[lo:-12] - pr[lo + 12:]) + 6)      # самый резкий спад строки = базовая линия
    if k == 'comma': b = h * .45
    if k[:1] in 'mn' and k[1:].isdigit() or k == 'dot': b = h - 10   # номера и числа без хвостов — по низу
    return f'<img class="{cls}" style="left:{x}px;top:{base - b * f:.1f}px;width:{im.width * f:.1f}px" src="file:///{p}">'


rows, hand, y0, rh = [], [], 372, 35
for i in range(1, 13):
    y = y0 + (i - 1) * rh
    rows.append(f'<i class="ln" style="top:{y}px"></i>')
    if i < 10:
        j = [0, 2, -1, 1, 0, 2, -1, 1, 0][i - 1]
        hand += [img(f'm{i}', 96 + j, y - 4), img(f't{i}', 176 - j, y - 4), img(f'n{i}', 640 + j * 2, y - 4)]
end = y0 + 11 * rh
hand += [img('obj', 178, 219), img('date', 520, 219), img('note1', 178, end + 79), img('pierce', 492, end + 79), img('comma', 549, end + 80), img('tray', 178, end + 79 + rh), img('dot', 310, end + 79 + rh)]
S = f'{R}/signatures/'
sig = [img('', 200, 1000, 1, S + 'connor_sig_C1-4.png', 'L-connor', .24), img('', 200, 1040, 1, S + 'dan_sig_D2-2.png', 'L-dan', .2),
       img('', 530, 1040, 1, S + 'emma_sig_E1-6.png', 'L-emma', .18)]
ye = y0 + 8 * rh
html = f'''<!doctype html>
<!-- Материал 28. Собрано sheet28_make.py — правки там. Слои: print | connor | dan | emma | all. -->
<html lang="ru"><head><meta charset="utf-8"><style>
html,body{{margin:0;background:#fff}} .page{{position:relative;width:794px;height:1123px;overflow:hidden;color:#1C346E;
 font-family:"Bahnschrift Condensed","Bahnschrift","Arial Narrow",sans-serif}} .page *{{position:absolute}} .page img{{display:block}}
.org b{{position:static;display:block;font-size:17px;letter-spacing:.4px;font-weight:600;white-space:nowrap}} .org{{left:154px;top:62px;line-height:1.2}} .org span{{position:static;font-size:11.5px}}
.case{{right:64px;top:66px;border:1.2px solid #1C346E;padding:4px 10px;font-size:13px}}
h1{{left:84px;top:140px;margin:0;font-size:21px;letter-spacing:2px;font-weight:600;white-space:nowrap}}
.k{{font-size:10px;letter-spacing:.6px;text-transform:uppercase;white-space:nowrap}} .u{{height:0;border-bottom:.8px solid #1C346E}}
.ln{{left:84px;width:646px;height:0;border-bottom:.7px solid #8f9cc0}} .v{{width:0;border-left:.7px solid #8f9cc0}}
.bx{{width:13px;height:13px;border:1.2px solid #1C346E}} .t{{font-size:15px;white-space:nowrap}}
svg{{left:0;top:0}} .foot{{left:84px;bottom:30px;font-size:8px;color:#666}}
body:not([data-layer="all"]) [class*="L-"]{{visibility:hidden}}
{"".join(f'body[data-layer="{l}"] .L-{l}{{visibility:visible}}' for l in ("print", "connor", "dan", "emma"))}
</style></head><body data-layer="all" data-ready="1"><div class="page">
<div class="L-print"><img style="left:84px;top:52px;width:58px" src="file:///E:/Projects/bunker-media/assets/13_brands/bureau/bureau_blackwood_mark.png">
</div><div class="org L-print"><b>Окружное бюро расследований</b><span>округа Блэквуд</span></div><div class="case L-print">Дело&nbsp;№&nbsp;09-1128</div>
<i class="u L-print" style="left:84px;width:646px;top:120px"></i><h1 class="L-print">ПРОТОКОЛ ИЗЪЯТИЯ · БУМАГИ</h1>
<b class="k L-print" style="left:84px;top:206px">Откуда</b><i class="u L-print" style="left:170px;width:280px;top:222px"></i>
<b class="k L-print" style="left:474px;top:206px">Дата</b><i class="u L-print" style="left:512px;width:218px;top:222px"></i>
<b class="k L-print" style="left:84px;top:262px">На месте</b>
<i class="bx L-print" style="left:176px;top:259px"></i><span class="t L-print" style="left:198px;top:257px">просмотрены</span>
<i class="bx L-print" style="left:330px;top:259px"></i><span class="t L-print" style="left:352px;top:257px">упакованы, как лежали, не просмотрены</span>
<b class="k L-print" style="left:90px;top:{y0 - rh - 14}px">Пачка</b><b class="k L-print" style="left:178px;top:{y0 - rh - 14}px">Помещение</b><b class="k L-print" style="left:640px;top:{y0 - rh - 14}px">Листов</b>
<i class="u L-print" style="left:84px;width:646px;top:{y0 - rh + 2}px"></i>
<div class="L-print">{"".join(rows)}<i class="v" style="left:168px;top:{y0 - rh + 2}px;height:{12 * rh - 2}px"></i><i class="v" style="left:628px;top:{y0 - rh + 2}px;height:{12 * rh - 2}px"></i></div>
<b class="k L-print" style="left:84px;top:{end + 66}px">Отметки</b><i class="u L-print" style="left:170px;width:560px;top:{end + 83}px"></i><i class="u L-print" style="left:170px;width:560px;top:{end + 83 + rh}px"></i>
<b class="k L-print" style="left:84px;top:988px">Изъял</b><i class="u L-print" style="left:170px;width:190px;top:1004px"></i><span class="t L-print" style="left:368px;top:988px;font-size:13px">Б. Коннор</span>
<b class="k L-print" style="left:84px;top:1028px">При изъятии</b><i class="u L-print" style="left:170px;width:190px;top:1044px"></i><span class="t L-print" style="left:368px;top:1028px;font-size:13px">Д. Миллер</span>
<i class="u L-print" style="left:490px;width:180px;top:1044px"></i><span class="t L-print" style="left:678px;top:1028px;font-size:13px">Э. Пирс</span>
<div class="foot L-print">Форма ОБР-14</div>
{"".join(hand + sig)}
<svg class="L-connor" width="794" height="1123" fill="none" stroke="#1b1b22" stroke-linecap="round"><path stroke-width="1.7" d="M331 258 Q338 264 346 275 M346 256 Q339 264 329 274"/>
<path stroke-width="1.5" d="M182 {ye + 16} C320 {ye + 42},470 {ye + 66},702 {end - 9}"/></svg>
</div></body></html>'''
open(OUT, 'w', encoding='utf-8', newline='\n').write(html)
