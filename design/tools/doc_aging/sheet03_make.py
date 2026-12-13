"""Лист 03 «Постановление о приостановлении»: вёрстка двух видов.
python -X utf8 sheet03_make.py <media>/probes/doc_aging <папка вывода>  → 03_A.html (форма с отметками), 03_B.html (текстом)
Текст — design/documents/tech/03_suspension.md, правки — сначала там. Слои: print (бланк) | type (машинка) | connor (ручка) | stamp.
"""
import random, sys
R, OUT = sys.argv[1], sys.argv[2]
M = 'file:///E:/Projects/bunker-media/assets/13_brands/bureau/bureau_blackwood_mark.png'; B = '#1C346E'
SIG = f'file:///{R}/signatures/connor_sig_C1-4.png'
WHO, DAY = 'Адам Коул, руководитель программы VAULTLINE', '06.11.2009'
WHERE = 'Подземный объект VAULTLINE, восточная лестница'
WHEN = '13.10.2009, около 8:45'
MANNER = ['Естественная', 'Несчастный случай', 'Самоубийство', 'Убийство', 'Не установлена']
BODY = ['Упал с верхней площадки, с высоты около 4 м: сломалось', 'ограждение. Опрошены все семеро, кто был на объекте.',
        'Падения никто не видел.', '',
        'С того же дня дверь объекта была закрыта. Группа', 'вышла 27 октября, со спасателями. Удержание группы', 'проверяется отдельно.']
BODY_B = ['13 октября 2009 года, около 8:45, Адам Коул, руководитель', 'программы VAULTLINE, упал с верхней площадки восточной',
          'лестницы подземного объекта, с высоты около 4 м:', 'сломалось ограждение. Опрошены все семеро, кто был', 'на объекте. Падения никто не видел.', '',
          'С того же дня дверь объекта была закрыта. Группа', 'вышла 27 октября, со спасателями. Удержание группы', 'проверяется отдельно.', '',
          'Смерть — несчастный случай. Дело приостановить.']
FIX = {'а': (0, .5), 'е': (0, -.6), 'р': (.5, .3), 'т': (-.4, 0), 'о': (0, .4), 'л': (.5, -.3), 'н': (0, .6), 'в': (-.5, 0), '0': (0, -.6), '9': (.4, .5)}


def tw(s):   # та же машинка бюро, что на листе 23: постоянный сдвиг литеры + немного случайного
    o = []
    for c in s:
        if c in ' \n': o.append(c); continue
        x, y = FIX.get(c.lower(), (0, 0)); x += random.gauss(0, .22); y += random.gauss(0, .2) + (.5 if c.isupper() else 0)
        o.append(f'<i style="left:{x:.2f}px;top:{y:.2f}px;opacity:{min(1, max(.74, random.gauss(.92, .07))):.2f}">{c}</i>')
    return ''.join(o)


FILT = '''<svg width="0" height="0" style="position:absolute"><filter id="strike" x="-2%" y="-10%" width="104%" height="120%"><feTurbulence baseFrequency=".38" numOctaves="2" seed="4" result="n"/><feMorphology in="SourceGraphic" operator="dilate" radius=".34" result="d"/><feDisplacementMap in="d" in2="n" scale=".9" xChannelSelector="R" yChannelSelector="G" result="e"/><feColorMatrix in="n" type="matrix" values="0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 -2.2 2.1" result="m"/><feComposite in="e" in2="m" operator="in"/><feGaussianBlur stdDeviation=".28"/></filter>
<filter id="rub" x="-5%" y="-5%" width="110%" height="110%"><feTurbulence type="fractalNoise" baseFrequency=".55" numOctaves="2" seed="7" result="f"/><feTurbulence type="fractalNoise" baseFrequency=".022" numOctaves="2" seed="11" result="g"/><feDisplacementMap in="SourceGraphic" in2="f" scale="1.5" xChannelSelector="R" yChannelSelector="G" result="e"/><feColorMatrix in="f" type="matrix" values="0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 -3.4 0 0 0 2.75" result="m"/><feColorMatrix in="g" type="matrix" values="0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 -2 0 0 2.0" result="w"/><feComposite in="e" in2="m" operator="in" result="a"/><feComposite in="a" in2="w" operator="in"/><feGaussianBlur stdDeviation=".3"/></filter></svg>'''
CSS = f'''html,body{{margin:0;background:#fff}}
.page{{position:relative;width:794px;height:1123px;overflow:hidden;color:{B};font-family:"Bahnschrift Condensed","Bahnschrift","Arial Narrow",sans-serif}}
.page>*{{position:absolute}} .n{{white-space:nowrap}} .k{{font-size:11px;letter-spacing:.7px;text-transform:uppercase;font-weight:600}} .bx{{border:1.4px solid {B};box-sizing:border-box}} .hl{{height:0;border-top:1.4px solid {B}}} .vl{{width:0;border-left:1.4px solid {B}}}
.org b{{display:block;font-size:19px;letter-spacing:.4px;font-weight:600}} .org span{{font-size:14px}} .case{{border:1.4px solid {B};padding:4px 11px;font-size:15px}} .foot{{font-size:8px;color:#666}}
.opt{{font-size:16px;letter-spacing:.2px;white-space:nowrap}} .cb{{width:15px;height:15px;border:1.4px solid {B};box-sizing:border-box}}
.tw{{font-family:"Courier New",monospace;color:#1d1d22;font-size:17.6px;line-height:1.62;white-space:pre;filter:url(#strike)}} .tw i{{position:relative;font-style:normal}}
body:not([data-layer="all"]) [class*="L-"]{{visibility:hidden}} ''' + ' '.join(f'body[data-layer="{l}"] .L-{l}{{visibility:visible!important}}' for l in ('print', 'type', 'connor', 'stamp'))
L, W = 84, 646
P = lambda s, x, y, c='k': f'<b class="{c} n L-print" style="left:{x}px;top:{y}px">{s}</b>'
T = lambda s, x, y, e='': f'<div class="tw L-type" style="left:{x}px;top:{y}px;{e}">{tw(s)}</div>'
H = lambda y: f'<i class="hl L-print" style="left:{L}px;width:{W}px;top:{y}px"></i>'
V = lambda x, y, h: f'<i class="vl L-print" style="left:{x}px;top:{y}px;height:{h}px"></i>'
INK = '#2b3f93'
RECT = f'''<svg class="L-stamp" style="left:392px;top:%dpx;transform:rotate(-4.2deg);opacity:.86" width="318" height="112" viewBox="0 0 318 112"><g filter="url(#rub)" fill="{INK}" stroke="none" font-family="Arial Narrow,Arial" font-weight="700" text-anchor="middle"><path fill-rule="evenodd" d="M4 4h310v104h-310zM9 9v94h300v-94z"/><text x="159" y="55" font-size="36" textLength="276" lengthAdjust="spacingAndGlyphs">ПРИОСТАНОВЛЕНО</text><text x="159" y="90" font-size="24" letter-spacing="3">6 НОЯ 2009</text></g></svg>'''
SEAL = f'''<svg class="L-stamp" style="left:300px;top:%dpx;transform:rotate(-9deg);opacity:.8" width="160" height="160" viewBox="0 0 160 160"><defs><path id="up" d="M80 80m-56 0a56 56 0 0 1 112 0"/><path id="dn" d="M80 80m-66 0a66 66 0 0 0 132 0"/></defs><g filter="url(#rub)" fill="{INK}" font-family="Arial Narrow,Arial" font-weight="700" font-size="12.6"><circle cx="80" cy="80" r="76" fill="none" stroke="{INK}" stroke-width="2.6"/><circle cx="80" cy="80" r="48" fill="none" stroke="{INK}" stroke-width="1.5"/><text textLength="172" lengthAdjust="spacingAndGlyphs"><textPath href="#up">ОКРУЖНОЕ БЮРО РАССЛЕДОВАНИЙ</textPath></text><text textLength="104" lengthAdjust="spacingAndGlyphs"><textPath href="#dn" startOffset="51">ОКРУГ БЛЭКВУД</textPath></text><image href="{M}" x="50" y="49" width="60" height="62"/></g></svg>'''


def page(inner, note):
    return f'''<!doctype html>
<!-- Материал 03, {note}. Собрано sheet03_make.py — правки там. Слои: print | type | connor | stamp | all. -->
<html lang="ru"><head><meta charset="utf-8"><style>{CSS}</style></head><body data-layer="all">{FILT}<div class="page">
<img class="L-print" style="left:84px;top:50px;width:62px" src="{M}"><div class="org L-print" style="left:160px;top:58px;line-height:1.25"><b>Окружное бюро расследований</b><span>Округ Блэквуд</span></div>
<div class="case n L-print" style="right:64px;top:66px">Дело № 09-1128</div>{H(124)}
<b class="n L-print" style="left:{L}px;top:137px;font-size:23px;letter-spacing:2px;font-weight:600">ПОСТАНОВЛЕНИЕ О ПРИОСТАНОВЛЕНИИ ДЕЛА</b>
{inner}<div class="foot L-print" style="left:{L}px;bottom:30px">Форма ОБР-9 · ред. 2008</div></div>
<script>document.fonts.ready.then(()=>document.body.dataset.ready='1')</script></body></html>'''


random.seed(3); y = 176
xs = [L + 10, L + 129, L + 289, L + 410, L + 507]; box = ''
for x, s in zip(xs, MANNER):
    box += f'<i class="cb L-print" style="left:{x}px;top:{y+151}px"></i><span class="opt L-print" style="left:{x+21}px;top:{y+148}px">{s}</span>'
    if s.startswith('Несч'): box += T('X', x + 1.6, y + 144, 'font-size:21px;line-height:1.35')
A = f'''<div class="bx L-print" style="left:{L}px;top:{y}px;width:{W}px;height:640px"></div>
{P('Погибший', L+9, y+7)}{T(WHO, L+12, y+22)}{V(L+508, y, 60)}{P('Дата', L+517, y+7)}{T(DAY, L+518, y+22)}{H(y+60)}
{P('Где', L+9, y+67)}{T(WHERE, L+12, y+82, 'font-size:14.8px;line-height:1.95')}{V(L+437, y+60, 60)}{P('Когда', L+446, y+67)}{T(WHEN.replace(', около', ', ок.'), L+447, y+82, 'font-size:14.8px;line-height:1.95')}{H(y+120)}
{P('Причина смерти', L+9, y+127)}{box}{H(y+186)}
{P('Основание', L+9, y+194)}{T(chr(10).join(BODY), L+12, y+222, 'line-height:1.86')}{H(y+500)}
{P('Следователь', L+9, y+508)}<img class="L-connor" style="left:{L+26}px;top:{y+536}px;width:210px" src="{SIG}">{RECT % (y+516)}'''
open(f'{OUT}/03_A.html', 'w', encoding='utf8').write(page(A, 'вид A — форма с отметками'))
random.seed(5)
Bv = f'''{T(DAY, L, 190)}{T(chr(10).join(BODY_B), L, 250, 'line-height:1.95')}
<img class="L-connor" style="left:{L+6}px;top:722px;width:210px" src="{SIG}"><i class="hl L-print" style="left:{L}px;width:270px;top:800px"></i>{P('Следователь Б. Коннор', L, 806)}{SEAL % 690}'''
open(f'{OUT}/03_B.html', 'w', encoding='utf8').write(page(Bv, 'вид B — текстом'))
