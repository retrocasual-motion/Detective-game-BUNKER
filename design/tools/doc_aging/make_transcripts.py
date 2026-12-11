"""Расшифровки опросов 30–36 (канон A-306) → вёрстка листов бюро (design/documents/layouts/3X_transcript.html).

Текст берётся дословно из design/documents/voice/texts/30-36_protocols.md (раздел «## 3X — …», строки цитаты «> »).
Бланк — Окружное бюро (паспорт учреждений §0, ART-148): знак слева, «Дело № 09-1128» в рамке справа, белая офисная
80 г, лазер; номер формы и «стр.» — мелко внизу. Устройство расшифровки — по настоящим полицейским расшифровкам
(LAPD 2000, Lompoc PD — ссылки в design/documents/TRANSCRIPT_REFS.md): легенда говорящих в шапке, метка говорящего
отдельной колонкой, реплика с висячим отступом.
Тело — машинопись «К.: …», метки говорящих жирным (выбор автора 11.12). Вид шапки — в адресе: #h=1|2|3.
«Кассета №» — рукой Коннора (NB3), номера по порядку записи (TAPES).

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
    t = html.escape(t).replace('***', '\x00')
    t = re.sub(r'\*(.+?)\*', r'<i>\1</i>', t)          # курсив разметки: *(П. переводит)*
    return t.replace('\x00', '***')


TAPES = {'36': 1, '34': 2, '32': 3, '35': 4, '30': 5, '33': 6, '31': 7}   # порядок записи 28–29.10
HAND = 'file:///E:/Projects/bunker-media/probes/doc_aging/hand/connor_tape_{n}.png'
SIGS = {   # подпись опрашиваемого, его паста (HANDS.md); выбор автора 11.12
    '30': 'file:///E:/Projects/bunker-media/probes/doc_aging/signatures/dan_sig_D2-2.png',
    '31': 'file:///E:/Projects/bunker-media/probes/doc_aging/signatures/leah_sig_L3-4.png',      # ручка бюро, синяя #2e3a78 (автор 11.12: не карандаш)
    '32': 'file:///E:/Projects/bunker-media/probes/doc_aging/signatures/emma_sig_E1-6.png',
    '33': 'file:///E:/Projects/bunker-media/probes/doc_aging/signatures/mika_sig_M2-4.png',
    '34': 'file:///E:/Projects/bunker-media/probes/doc_aging/signatures/gabriel_sig_G6-4.png',   # латиницей (канон)
    '35': 'file:///E:/Projects/bunker-media/probes/doc_aging/signatures/kate_sig_K2-2.png',
    '36': 'file:///E:/Projects/bunker-media/probes/doc_aging/51/sign/nick_sig2.png',
}


def parse(lines):
    title, meta, qa, close = None, [], [], None
    for l in lines:
        l = l.strip()
        if not l:
            continue
        if l.startswith('**') and l.endswith('**'):
            title = l.strip('*')
        elif l.startswith('<sub>'):                    # испанская реплика (34): мельче и бледнее
            l = re.sub(r'</?sub>', '', l).strip().strip('*')
            qa.append(l.split(': ', 1) + ['es'])
        elif re.match(r'^[А-ЯA-Z][а-яa-z]?\.: ', l):
            qa.append(l.split(': ', 1) + [''])
        elif l.startswith('С расшифровкой'):
            close = l
        elif qa:
            qa[-1][1] += ' ' + l                       # перенос строки в исходнике — та же реплика
        elif meta and meta[-1].endswith(';'):
            meta[-1] += ' ' + l
        else:
            meta.append(l)
    f = {'note': ''}
    for m in meta:
        if m.startswith('Дело №'):
            continue
        if 'Кассета №' in m:
            f['note'] = m.split('Кассета №')[0].strip()
            continue
        k, v = m.split(':', 1)
        f[k.strip()] = v.strip()
    d = re.match(r'(\S+) · начало записи (\S+) · окончание (\S+)', f.pop('Дата'))
    f['date'], f['t0'], f['t1'] = d.groups()
    f['who'] = next(k for k in f if k.startswith('Опрашиваем'))
    return title, f, qa, close


def build(num, name, lines):
    title, f, qa, close = parse(lines)
    who_k = f['who']
    tape = f'<img class="L-connor tape" src="{HAND.format(n=TAPES[num])}" alt="">'
    rows = '\n'.join(f'      <p class="qa {c}"><b>{esc(sp)}:</b> {esc(tx)}</p>' for sp, tx, c in qa)
    note = f'<div class="note">{esc(f["note"])}</div>' if f['note'] else ''
    sign_txt, who = close.rsplit('Подпись:', 1) if close else ('', '')
    sh = {'32': 32, '33': 36}.get(num)   # низкие вырезки без выносных петель — мельче, чтобы буквы были одного роста с остальными
    sig = (f'<img class="L-subject sig" src="{SIGS[num]}" alt=""' + (f' style="height:{sh}px;bottom:-4px"' if sh else '') + '>') if num in SIGS else ''
    # три вида шапки (#h=1|2|3); тело — машинопись, метки говорящих жирным
    h1 = f'''<table class="grid">
      <tr><td colspan="4"><i>{esc(who_k)}</i>{esc(f[who_k])}</td></tr>
      <tr><td><i>Дата</i>{f["date"]}</td><td><i>Начало записи</i>{f["t0"]}</td><td><i>Окончание</i>{f["t1"]}</td>
          <td class="tp"><i>Кассета №</i>{tape}</td></tr>
      <tr><td colspan="4"><i>Опрашивал</i>{esc(f["Опрашивал"])}</td></tr>
      <tr><td colspan="4" class="leg"><i>Обозначения</i>{esc(f["Обозначения"])}</td></tr>
    </table>{note}'''
    h2 = f'''<div class="rows">
      <div><i>{esc(who_k)}</i><span>{esc(f[who_k])}</span></div>
      <div><i>Дата</i><span>{f["date"]}&nbsp;&nbsp;·&nbsp;&nbsp;{f["t0"]}–{f["t1"]}</span><i class="r">Кассета №</i><span class="tp">{tape}</span></div>
      <div><i>Опрашивал</i><span>{esc(f["Опрашивал"])}</span></div>
      <div class="leg"><i>Обозначения</i><span>{esc(f["Обозначения"])}</span></div>
    </div>{note}'''
    h3 = f'''<div class="band">
      <div>{esc(who_k)}: {esc(f[who_k])}</div>
      <div>Дата: {f["date"]}&nbsp;&nbsp;&nbsp;Опрашивал: {esc(f["Опрашивал"])}</div>
      <div>Кассета № <span class="tp">{tape}</span>&nbsp;&nbsp;&nbsp;Обозначения: {esc(f["Обозначения"])}</div>
      {note}
    </div>
    <div class="mark">— НАЧАЛО ЗАПИСИ {f["t0"]} —</div>'''
    return f'''<!doctype html>
<!--
  Материал {num} «Расшифровка аудиозаписи опроса» — {name}. Текст — канон A-306 (утверждён автором 09.12.2026),
  дословно из design/documents/voice/texts/30-36_protocols.md; собрано make_transcripts.py — правки текста там, не здесь.
  Бланк — Окружное бюро (паспорт учреждений §0). Тело — машинопись (выбор автора 11.12, вариант 3).
  Шапка: #h=1 (таблица) | 2 (строки формы) | 3 (машинопись, серая полоса). Кассета № — рукой Коннора (кассета {TAPES[num]}
  по порядку записи). Слои: print | connor | subject | all. Страница: #p=1|2.
-->
<html lang="ru"><head><meta charset="utf-8">
<style>
  html,body{{margin:0;background:#fff}}
  .page{{position:relative;width:794px;height:1123px;overflow:hidden;box-sizing:border-box;padding:52px 64px 60px 84px;
        font-family:"Courier New",Courier,monospace;color:#151515}}
  .hdr{{display:flex;align-items:center;gap:12px;border-bottom:1.6px solid #1C346E;padding-bottom:8px}}
  .hdr img{{width:58px;height:58px}}
  .sans,.org,.case,.grid i,.rows i,.foot{{font-family:"Bahnschrift Condensed","Bahnschrift","Arial Narrow",sans-serif}}
  .org{{color:#1C346E;line-height:1.15}}
  .org b{{display:block;font-size:17px;letter-spacing:.4px;font-weight:600}}
  .org span{{font-size:11.5px;letter-spacing:.3px}}
  .case{{margin-left:auto;border:1.2px solid #1C346E;color:#1C346E;padding:4px 10px;font-size:13px;letter-spacing:.3px}}
  h1{{font-size:14.5px;letter-spacing:2px;margin:20px 0 10px;font-weight:700}}
  .tp img,.tp{{vertical-align:bottom}}
  img.tape{{height:23px;margin:-7px 0 -5px 4px}}
  .note{{font-size:11px;margin:6px 0 0}}
  /* 1 — таблица бланка: подписи граф печатные синие, значения — машинопись */
  .grid{{width:100%;border-collapse:collapse;font-size:11px}}
  .grid td{{border:.8px solid #1C346E;padding:5px 6px 4px;vertical-align:top;line-height:14px}}
  .grid i{{display:block;font-style:normal;font-size:7.5px;letter-spacing:.7px;text-transform:uppercase;color:#1C346E;line-height:9.5px;margin-bottom:2px}}
  .grid .leg{{font-size:10px}}
  .grid .tp{{width:112px}}
  .grid img.tape{{height:19px;margin:-4px 0 -4px 3px}}
  /* 2 — строки формы: подпись графы слева, значение на линии */
  .rows{{border-top:2.4px double #1C346E;border-bottom:.9px solid #1C346E;padding:6px 0 7px;font-size:12.5px}}
  .rows div{{display:flex;align-items:baseline;margin:3px 0}}
  .rows i{{flex:0 0 96px;font-style:normal;font-size:9px;letter-spacing:.8px;text-transform:uppercase;color:#1C346E}}
  .rows i.r{{flex:0 0 auto;margin:0 8px 0 auto}}
  .rows span{{border-bottom:.6px dotted #8a93b0;padding:0 2px 1px}}
  .rows .tp{{min-width:110px}}
  .rows .leg{{font-size:11px}}
  /* 3 — машинопись мельче в серой полосе + отбивка «начало записи» */
  .band{{background:#ececec;padding:7px 10px 8px;font-size:11px;line-height:16px;border-left:3px solid #9a9a9a}}
  .band .tp{{display:inline-block;min-width:100px;border-bottom:.8px solid #555}}
  .mark{{text-align:center;font-size:11px;letter-spacing:1.5px;margin:14px 0 4px}}
  .body{{margin-top:16px}}
  .qa{{font-size:13px;line-height:19px;margin:0 0 6px}}
  .qa b{{font-weight:700}}
  .qa.es{{font-size:11px;line-height:15px;color:#555;font-style:italic;margin:-2px 0 3px}}
  .qa.es b{{font-weight:400}}
  .close{{font-size:13px;margin-top:24px;position:relative;line-height:19px}}
  .sgn{{display:inline-block;margin-top:22px}}
  .sline{{display:inline-block;position:relative;width:200px;border-bottom:1px solid #333;margin:0 8px;height:30px;vertical-align:bottom}}
  img.sig{{position:absolute;left:34px;bottom:-9px;height:44px;transform:rotate(-2deg)}}
  .cont{{font-family:"Bahnschrift Condensed","Bahnschrift","Arial Narrow",sans-serif;font-size:9.5px;letter-spacing:.5px;
         color:#1C346E;border-bottom:.8px solid #1C346E;padding-bottom:4px}}
  #pg2 .body{{margin-top:14px}}
  .foot{{position:absolute;left:84px;right:64px;bottom:30px;font-size:8px;color:#666;
         display:flex;justify-content:space-between;letter-spacing:.3px}}
  body:not([data-layer="all"]) [class*="L-"]{{visibility:hidden}}
  body[data-layer="print"] .L-print, body[data-layer="connor"] .L-connor, body[data-layer="subject"] .L-subject{{visibility:visible}}
  body[data-layer="print"] .L-print [class*="L-"]{{visibility:hidden}}
  .H{{display:none}} body.h1 .H1, body.h2 .H2, body.h3 .H3{{display:block}}
</style></head>
<body>
<div class="page" id="pg1">
  <div class="L-print">
    <div class="hdr"><img src="{MARK}" alt=""><div class="org"><b>Окружное бюро расследований</b><span>округа Блэквуд</span></div>
      <div class="case" data-keep="case">Дело № 09-1128</div></div>
    <h1>{esc(title or 'РАСШИФРОВКА АУДИОЗАПИСИ ОПРОСА')}</h1>
    <div class="H H1" data-keep="meta1">{h1}</div>
    <div class="H H2" data-keep="meta2">{h2}</div>
    <div class="H H3" data-keep="meta3">{h3}</div>
    <div class="body" id="b1">
{rows}
    </div>
  </div>
  <div class="foot L-print"><span>Форма ОБР-12</span><span class="pn">стр. 1</span></div>
</div>
<div class="page" id="pg2">
  <div class="L-print">
    <div class="cont">Дело № 09-1128 · Расшифровка аудиозаписи опроса · {esc(name)} · {f["date"]}</div>
    <div class="body" id="b2"></div>
    <div class="H H3 mark" id="endmark">— КОНЕЦ ЗАПИСИ {f["t1"]} —</div>
    <div class="close" id="close" data-keep="close">{esc(sign_txt.strip())}<br><span class="sgn">Подпись:<span class="sline">{sig}</span>{esc(who.strip())}</span></div>
  </div>
  <div class="foot L-print"><span>Форма ОБР-12</span><span class="pn">стр. 2</span></div>
</div>
<script>
  const P=Object.fromEntries(location.hash.slice(1).split('&').filter(Boolean).map(s=>s.split('=')));
  document.body.dataset.layer=P.layer||'all';
  document.body.classList.add('h'+(P.h||'1'));
  const LIMIT=1123-78;   // низ текста над подвалом
  Promise.all([document.fonts.ready,...[...document.images].map(i=>i.complete?1:new Promise(r=>{{i.onload=i.onerror=r;}}))]).then(()=>{{
    const pg1=document.getElementById('pg1'),b1=document.getElementById('b1'),b2=document.getElementById('b2');
    const top=pg1.getBoundingClientRect().top;
    const over=e=>e.getBoundingClientRect().bottom-top>LIMIT;
    while(b1.lastElementChild&&over(b1.lastElementChild)) b2.prepend(b1.lastElementChild);
    let n=2;
    if(!b2.children.length){{   // всё уместилось на первой — концовка туда же, если влезает
      const c=document.getElementById('pg2').querySelector('.L-print');
      for(const id of ['endmark','close']) b1.after(document.getElementById(id));
      if(!over(document.getElementById('close'))) n=1; else {{
        for(const id of ['endmark','close']) c.append(document.getElementById(id));
        // подпись одна на странице не остаётся: две последние реплики — с ней (как в настоящих расшифровках)
        for(let k=0;k<2&&b1.children.length>1;k++) b2.prepend(b1.lastElementChild);
      }}
    }}
    document.querySelectorAll('.pn').forEach((e,i)=>e.textContent=`стр. ${{i+1}} из ${{n}}`);
    if(n===1) document.getElementById('pg2').remove();
    else if((P.p||'1')==='2') pg1.remove(); else document.getElementById('pg2').style.display='none';
    document.body.dataset.pages=n; document.body.dataset.ready='1';
  }});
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
