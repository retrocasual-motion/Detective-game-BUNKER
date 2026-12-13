"""Разговорник Мики (41): печатные развороты — 34–35 «Знакомство» и испанско-русский словарик целиком, с. 226–233.

Слова — design/documents/voice/texts/41_dictionary_es_ru.txt (полный алфавит: показанные страницы ничего не подсказывают выбором).
python -X utf8 design/tools/doc_aging/rz41_pages.py   → 41/things/print/rz_034.png, rz_226.png … rz_232.png и marks.json
"""
import json, os
from playwright.sync_api import sync_playwright
R = os.path.abspath(os.path.join(os.path.dirname(__file__), '../../..')).replace('\\', '/')
OUT = 'E:/Projects/bunker-media/probes/doc_aging/41/things/print/'; FIRST, PAGES = 226, 8
CSS = '''*{box-sizing:border-box;margin:0}body{background:#fff;width:1800px;color:#1c1c1c;font:400 23px/29px "Segoe UI",Arial,sans-serif}
.s{position:relative;width:1800px;height:1400px;overflow:hidden}.p{position:absolute;top:0;width:900px;height:1400px;padding:84px 60px 0 84px}
.p.r{left:900px;padding:84px 84px 0 60px}.h{display:flex;justify-content:space-between;font-size:21px;color:#b23a2c;border-bottom:3px solid #b23a2c;padding-bottom:8px;margin-bottom:18px}
.h b{font-weight:700;color:#1c1c1c;font-size:24px}.c{position:absolute;top:148px;height:1168px;width:366px}.p .c1{left:84px}.p .c2{left:474px}.p.r .c1{left:60px}.p.r .c2{left:450px}
.L{font:700 30px/38px Georgia,serif;color:#b23a2c;margin-top:8px}.c>.L:first-child{margin-top:0}.e{padding-left:20px;text-indent:-20px}.e b{font-weight:700}
.v{background:#f6e9dc;padding:18px 20px 22px}.v h3{font:700 25px/31px Georgia,serif;color:#b23a2c;margin-bottom:8px}.v h4{font:700 23px/29px "Segoe UI";color:#b23a2c;margin-top:12px}
.n{position:absolute;bottom:44px;font-weight:700;font-size:24px}.p .n{left:84px}.p.r .n{left:auto;right:84px}'''
VERBS = '''<div class="v"><h3>Если глагола нет в словаре</h3><p>Ищите его начало: <b>cantaban</b> → <b>cantar</b>.</p>
<h4>cantar — петь</h4><p><b>canto</b> — я пою<br><b>canté</b> — я спел<br><b>cantó</b> — он спел<br><b>cantaban</b> — они пели<br><b>cantará</b> — он споёт</p>
<h4>comer — есть</h4><p><b>como</b> — я ем<br><b>comí</b> — я поел<br><b>comió</b> — он поел<br><b>comían</b> — они ели<br><b>comerá</b> — он поест</p>
<h4>Особые формы</h4><p><b>digo, dijo</b> → decir<br><b>estoy, estuvo</b> → estar<br><b>fui, fue</b> → ir, ser<br><b>hago, hizo</b> → hacer<br><b>hay, hubo</b> → haber<br><b>pido, pidió</b> → pedir<br><b>pierdo, perdió</b> → perder<br><b>puedo, pudo</b> → poder<br><b>quiero, quiso</b> → querer<br><b>sé, supo</b> → saber<br><b>tengo, tuvo</b> → tener<br><b>vuelvo, volvió</b> → volver</p></div>'''
JS = '''([W,first,n,V])=>{const b=document.body;let html='';for(let i=0;i<n;i++){const r=i%2;if(!r)html+='<div class="s">';
html+=`<div class="p ${r?'r':''}"><div class="h"><span>${r?'<b class=gw></b>':'СЛОВАРЬ'}</span><span>${r?'испанско-русский':'<b class=gw></b>'}</span></div><div class="c c1"></div><div class="c c2"></div><div class="n">${first+i}</div></div>`;if(r)html+='</div>'}
b.innerHTML=html;const C=[...document.querySelectorAll('.c')];let k=0,last='';const key=s=>s[0].normalize('NFD')[0].toUpperCase();
const full=()=>C[k].lastElementChild.getBoundingClientRect().bottom>C[k].getBoundingClientRect().bottom;
for(const [a,t] of W){const g=[];if(key(a)!==last){last=key(a);const h=document.createElement('div');h.className='L';h.textContent=last;g.push(h)}
const e=document.createElement('div');e.className='e';e.innerHTML=`<b>${a}</b> — ${t}`;e.dataset.w=a;g.push(e);g.forEach(x=>C[k].append(x));
if(full()){g.forEach(x=>x.remove());k++;if(k>=C.length)return 'OVER '+a;g.forEach(x=>C[k].append(x))}}
document.querySelectorAll('.p').forEach(p=>{const e=[...p.querySelectorAll('.e')];if(e.length)p.querySelector('.gw').textContent=e[0].dataset.w.split(/[ ,(:]/)[0]+' – '+e[e.length-1].dataset.w.split(/[ ,(:]/)[0]});
const z=C[C.length-1];z.innerHTML=V;return 'cols '+(k+1)+' of '+C.length+' box '+(z.firstChild.getBoundingClientRect().bottom-z.getBoundingClientRect().bottom)}'''

if __name__ == '__main__':
    os.makedirs(OUT, exist_ok=True)
    W = [l.rstrip('\n').split('|') for l in open(f'{R}/design/documents/voice/texts/41_dictionary_es_ru.txt', encoding='utf8')]
    with sync_playwright() as p:
        b = p.chromium.launch(channel='chrome')
        g = b.new_page(viewport={'width': 1800, 'height': 1400}, device_scale_factor=2)
        g.set_content(f'<meta charset=utf-8><style>{CSS}</style>'); print(len(W), g.evaluate(JS, [W, FIRST, PAGES, VERBS]))
        for i, e in enumerate(g.query_selector_all('.s')): e.screenshot(path=f'{OUT}rz_{FIRST + 2 * i}.png')
        g.goto(f'file:///{R}/design/documents/layouts/41_phrasebook_spread.html'); g.wait_for_timeout(300); g.screenshot(path=OUT + 'rz_034.png')
        m = g.evaluate("[...document.querySelectorAll('[data-u]')].map(e=>{const q=document.createRange();q.selectNodeContents(e);const t=q.getBoundingClientRect();return [e.textContent,t.left,t.top,t.right,t.bottom]})")
        json.dump(m, open(OUT + 'marks.json', 'w', encoding='utf8'), ensure_ascii=False); print(m); b.close()
