"""Лист 23 «Заключение эксперта»: рисунок и подпись эксперта из кадров NB3 → прозрачные вырезки → вёрстка.
python -X utf8 sheet23_make.py <media>/probes/doc_aging <выход.html>   (слои print | newman; #nosketch — без рисунка)
Тексты — design/documents/tech/23_expert_report.md. Кадры: 23/nb3_N23-2.jpg (рисунок), nb3_N23-3.jpg (подписи).
"""
import sys, cv2, numpy as np
from PIL import Image
R, OUT = sys.argv[1], sys.argv[2]; PEN = (34, 38, 92)          # тёмно-синяя паста эксперта


def ink(p, box=None):
    """Чернила кадра → RGBA одного цвета: плотность — по отличию от местного тона бумаги."""
    a = np.asarray(Image.open(p).convert('RGB')).astype(np.float32)
    if box: a = a[box[1]:box[3], box[0]:box[2]]
    g = a[..., :2].mean(2); bg = cv2.GaussianBlur(cv2.dilate(g, np.ones((41, 41))), (0, 0), 25)
    d = np.clip((bg - g - 14) / 120, 0, 1)
    n, lab, st, _ = cv2.connectedComponentsWithStats((d > .1).astype(np.uint8), connectivity=8)
    keep = np.isin(lab, [i for i in range(1, n) if st[i, 4] >= 60]); d = d * cv2.dilate(keep.astype(np.uint8), np.ones((5, 5)))
    return d


def save(d, p):
    ys, xs = np.where(d > .1); d = d[ys.min():ys.max() + 1, xs.min():xs.max() + 1]
    im = np.zeros(d.shape + (4,), np.uint8); im[..., :3] = PEN; im[..., 3] = (d * 235).astype(np.uint8)
    Image.fromarray(im).save(p); return d.shape


d = ink(f'{R}/23/nb3_N23-2.jpg')
# выноска «срез» — к рваному краю: подпись с линией на 46 px левее, разрыв кромки полосы закрыть соседним участком
S = np.zeros(d.shape, np.uint8); cv2.fillPoly(S, [np.int32([[1760, 440], [1925, 440], [1925, 535], [1845, 540], [1768, 722], [1738, 722], [1800, 540], [1760, 535]])], 1)
edge = np.zeros_like(S); edge[640:676, 1735:1800] = 1
part = d * S; rest = d * (1 - S); gap = (S & edge) > 0; rest[gap] = np.roll(np.roll(d, 46, 1), -11, 0)[gap]
d = np.maximum(rest, np.roll(part, -46, 1) * (1 - np.roll(edge & S, -46, 1)))
sh = save(d, f'{R}/23/sketch.png'); ss = save(ink(f'{R}/23/nb3_N23-3.jpg', (1700, 280, 2528, 640)), f'{R}/23/newman_sig_N1-3.png'); print(sh, ss)
M = 'file:///E:/Projects/bunker-media/assets/13_brands/bureau/bureau_blackwood_mark.png'
w = 610; h = w * sh[0] / sh[1]; y0 = 262; ye = y0 + h + 46
html = f'''<!doctype html>
<!-- Материал 23. Собрано sheet23_make.py — правки там. Слои: print | newman | all. -->
<html lang="ru"><head><meta charset="utf-8"><style>
html,body{{margin:0;background:#fff}} .page{{position:relative;width:794px;height:1123px;overflow:hidden;color:#1C346E;font-family:"Bahnschrift Condensed","Bahnschrift","Arial Narrow",sans-serif}}
.page>*{{position:absolute}} .org{{left:154px;top:60px;line-height:1.25}} .org b{{display:block;font-size:17px;letter-spacing:.4px;font-weight:600}} .org span{{font-size:13px}}
.case{{right:64px;top:66px;border:1.2px solid #1C346E;padding:4px 10px;font-size:13px}} h1{{left:84px;top:140px;margin:0;font-size:21px;letter-spacing:2px;font-weight:600}}
.k{{font-size:10px;letter-spacing:.6px;text-transform:uppercase;font-weight:600}} .u{{height:0;border-bottom:.8px solid #1C346E}}
.f{{font:15.5px/1.5 "Times New Roman",serif;color:#1b1b1d;white-space:nowrap}} .f p{{margin:0 0 7px}} .foot{{left:84px;bottom:30px;font-size:8px;color:#666}}
body[data-layer="print"] .L-newman,body[data-layer="newman"] .L-print{{visibility:hidden}} .S0{{display:none}}
body.ns .S1{{display:none}} body.ns .S0{{display:block}}
</style></head><body data-layer="all"><div class="page">
<img class="L-print" style="left:84px;top:52px;width:58px" src="{M}"><div class="org L-print"><b>Окружное бюро расследований</b><span>Лаборатория</span></div>
<div class="case L-print">Дело&nbsp;№&nbsp;09-1128</div><i class="u L-print" style="left:84px;width:646px;top:120px"></i><h1 class="L-print">ЗАКЛЮЧЕНИЕ ЭКСПЕРТА</h1>
<b class="k L-print" style="left:84px;top:206px">Что исследовали</b><span class="f L-print" style="left:186px;top:198px">крепление перил, верх восточной лестницы</span><i class="u L-print" style="left:182px;width:374px;top:222px"></i>
<b class="k L-print" style="left:576px;top:206px">Дата</b><span class="f L-print" style="left:618px;top:198px">30.10.2009</span><i class="u L-print" style="left:610px;width:120px;top:222px"></i>
<img class="L-newman S1" data-keep="sketch" style="left:102px;top:{y0}px;width:{w}px" src="file:///{R}/23/sketch.png">
<div class="L-print S1" style="left:84px;top:{ye}px"><b class="k">Вывод</b><div class="f" style="margin-top:8px" data-keep="concl"><p>Плита лопнула по старой трещине. Временную стяжку срезало боковой нагрузкой.</p><p>Следов умышленного повреждения нет.</p></div></div>
<div class="L-print S0" style="left:84px;top:262px"><b class="k">Вывод</b><div class="f" style="margin-top:8px"><p>Плита лопнула по старой трещине, свежий излом — только у края.</p><p>Полосу временной стяжки срезало у хомута. Нагрузка была сбоку.</p><p>Следов умышленного повреждения нет.</p></div></div>
<div class="S1" style="left:84px;top:{ye + 140}px;width:646px"><b class="k L-print" style="position:absolute;left:0;top:34px">Эксперт</b><i class="u L-print" style="position:absolute;left:60px;width:230px;top:50px"></i><img class="L-newman" data-keep="sig" style="position:absolute;left:78px;top:14px;width:158px" src="file:///{R}/23/newman_sig_N1-3.png"></div>
<div class="S0" style="left:84px;top:430px;width:646px"><b class="k L-print" style="position:absolute;left:0;top:34px">Эксперт</b><i class="u L-print" style="position:absolute;left:60px;width:230px;top:50px"></i><img class="L-newman" style="position:absolute;left:78px;top:14px;width:158px" src="file:///{R}/23/newman_sig_N1-3.png"></div>
<div class="foot L-print">Форма ОБР-17 · ред. 2008</div></div>
<script>if(location.hash.includes('nosketch'))document.body.classList.add('ns');document.fonts.ready.then(()=>document.body.dataset.ready='1')</script></body></html>'''
open(OUT, 'w', encoding='utf8').write(html)
