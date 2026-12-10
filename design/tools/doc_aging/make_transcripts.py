"""Расшифровки опросов 30–36 (канон A-306) → вёрстка листов бюро (design/documents/layouts/3X_transcript.html).

Текст берётся дословно из design/documents/voice/texts/30-36_protocols.md (раздел «## 3X — …», строки цитаты «> »).
Бланк — Окружное бюро (паспорт учреждений §0, ART-148): знак слева, «Дело № 09-1128» в рамке справа, белая офисная
80 г, лазер; номер формы и «стр.» — мелко внизу. Устройство расшифровки — по настоящим полицейским расшифровкам
(LAPD 2000, Lompoc PD — ссылки в design/documents/TRANSCRIPT_REFS.md): легенда говорящих в шапке, метка говорящего
отдельной колонкой, реплика с висячим отступом.
Вариант вида — в адресе вёрстки: #v=A (колонка меток), #v=B (A + номера строк на поле), #v=C (сплошной текст
«К.: …», машинопись).

  python -P -E -X utf8 make_transcripts.py [30 31 …]
"""
import html, os, re, sys

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '../../..'))
SRC = os.path.join(ROOT, 'design/documents/voice/texts/30-36_protocols.md')
OUT = os.path.join(ROOT, 'design/documents/layouts')
MARK = 'file:///E:/Projects/bunker-media/assets/13_brands/bureau/bureau_blackwood_mark.png'


def sections():
    s = open(SRC, encoding='utf-8').read()
    body = s.split('# ТЕКСТ', 1)[1].split('# ЗАМЕЧАНИЯ', 1)[0]
    out = {}
    for m in re.finditer(r'^## (\d\d) — (.+?)\n(.*?)(?=^## \d\d — |\Z)', body, re.S | re.M):
        lines = [l[2:] if l.startswith('> ') else l[1:] for l in m.group(3).split('\n') if l.startswith('>')]
        out[m.group(1)] = (m.group(2).strip(), [l.rstrip().rstrip('\\').rstrip() for l in lines])
    return out


def esc(t):
    t = html.escape(t)
    return re.sub(r'\*\*\*', '***', t)


def build(num, name, lines):
    title, meta, qa, close = None, [], [], None
    for l in lines:
        l = l.strip()
        if not l:
            continue
        if l.startswith('**') and l.endswith('**'):
            title = l.strip('*')
        elif re.match(r'^[А-ЯA-Z][а-яa-z]?\.: ', l) or re.match(r'^[А-ЯA-Z]\.: ', l):
            sp, tx = l.split(': ', 1)
            qa.append((sp, tx))
        elif l.startswith('С расшифровкой'):
            close = l
        elif qa and not meta[-1:] == [l] and not re.match(r'^(Дело|Опрашиваем|Дата|Опрашивал|Кассета|Обозначения|Переводчик)', l):
            qa.append(('', l))
        else:
            meta.append(l)
    rows = '\n'.join(f'      <div class="qa"><span class="sp">{esc(sp)}</span><span class="tx">{esc(tx)}</span></div>'
                     for sp, tx in qa)
    metas = '\n'.join(f'      <div>{esc(m)}</div>' for m in meta if not m.startswith('Дело №'))
    sign_txt, who = close.rsplit('Подпись:', 1) if close else ('', '')
    return f'''<!doctype html>
<!--
  Материал {num} «Расшифровка аудиозаписи опроса» — {name}. Текст — канон A-306 (утверждён автором 09.12.2026),
  дословно из design/documents/voice/texts/30-36_protocols.md; собрано make_transcripts.py — правки текста там, не здесь.
  Бланк — Окружное бюро (паспорт учреждений §0). Вид: #v=A | B | C (см. make_transcripts.py). Слои: print | hand | all.
-->
<html lang="ru"><head><meta charset="utf-8">
<style>
  html,body{{margin:0;background:#fff}}
  .page{{position:relative;width:794px;min-height:1123px;box-sizing:border-box;padding:52px 64px 60px 84px;
        font-family:"Times New Roman","Liberation Serif",serif;color:#151515}}
  .hdr{{display:flex;align-items:center;gap:12px;border-bottom:1.6px solid #1C346E;padding-bottom:8px}}
  .hdr img{{width:58px;height:58px}}
  .org{{font-family:"Bahnschrift Condensed","Bahnschrift","Arial Narrow",sans-serif;color:#1C346E;line-height:1.15}}
  .org b{{display:block;font-size:17px;letter-spacing:.4px;font-weight:600}}
  .org span{{font-size:11.5px;letter-spacing:.3px}}
  .case{{margin-left:auto;border:1.2px solid #1C346E;color:#1C346E;padding:4px 10px;font-size:13px;
         font-family:"Bahnschrift Condensed","Bahnschrift","Arial Narrow",sans-serif;letter-spacing:.3px}}
  h1{{font-size:15.5px;letter-spacing:2.5px;margin:22px 0 12px;font-weight:700}}
  .meta{{font-size:13.5px;line-height:1.5;margin-bottom:14px}}
  .qa{{display:flex;font-size:13.8px;line-height:20px;margin:0 0 5px}}
  .sp{{flex:0 0 34px;font-weight:700}}
  .tx{{flex:1;text-align:left}}
  body.vC .page{{font-family:"Courier New",Courier,monospace}}
  body.vC .qa{{display:block;font-size:13px;line-height:19px;margin-bottom:6px}}
  body.vC .sp{{font-weight:400}} body.vC .sp::after{{content:": "}}
  body.vC .meta, body.vC h1{{font-family:"Courier New",monospace}}
  .nums{{display:none;position:absolute;left:44px;font-family:Arial,sans-serif;font-size:8.5px;color:#666;
         line-height:20px;text-align:right;width:22px}}
  body.vB .nums{{display:block}}
  body.vB .qa{{margin:0}}
  .close{{font-size:13.8px;margin-top:22px;position:relative;height:60px}}
  .sline{{display:inline-block;width:220px;border-bottom:1px solid #333;margin:0 8px;height:30px;vertical-align:bottom}}
  .foot{{position:absolute;left:84px;right:64px;bottom:30px;font-family:Arial,sans-serif;font-size:7.5px;color:#666;
         display:flex;justify-content:space-between;letter-spacing:.3px}}
  body:not([data-layer="all"]) .L-print, body:not([data-layer="all"]) .L-hand{{visibility:hidden}}
  body[data-layer="print"] .L-print, body[data-layer="hand"] .L-hand{{visibility:visible}}
</style></head>
<body>
<div class="page" id="page">
  <div class="L-print">
    <div class="hdr"><img src="{MARK}" alt=""><div class="org"><b>Окружное бюро расследований</b><span>округа Блэквуд</span></div>
      <div class="case" data-keep="case">Дело № 09-1128</div></div>
    <h1>{esc(title or 'РАСШИФРОВКА АУДИОЗАПИСИ ОПРОСА')}</h1>
    <div class="meta" data-keep="meta">
{metas}
    </div>
    <div class="nums" id="nums"></div>
    <div id="qa">
{rows}
    </div>
    <div class="close" data-keep="close">{esc(sign_txt.strip())} Подпись:<span class="sline"></span><span class="who">{esc(who.strip())}</span></div>
    <div class="foot"><span>Форма ОБР-12</span><span id="pg">стр. 1</span></div>
  </div>
</div>
<script>
  const P=Object.fromEntries(location.hash.slice(1).split('&').filter(Boolean).map(s=>s.split('=')));
  document.body.dataset.layer=P.layer||'all';
  document.body.classList.add('v'+(P.v||'A'));
  document.fonts.ready.then(()=>{{
    if((P.v||'A')==='B'){{const q=document.getElementById('qa'),n=document.getElementById('nums');
      n.style.top=q.offsetTop+'px';const k=Math.round(q.offsetHeight/20);
      n.innerHTML=Array.from({{length:k}},(_,i)=>i+1).join('<br>');}}
    document.body.dataset.ready='1';}});
</script>
</body></html>
'''


def main():
    want = sys.argv[1:] or [f'{i}' for i in range(30, 37)]
    sec = sections()
    for n in want:
        name, lines = sec[n]
        p = os.path.join(OUT, f'{n}_transcript.html')
        open(p, 'w', encoding='utf-8').write(build(n, name, lines))
        print(p)


if __name__ == '__main__':
    main()
