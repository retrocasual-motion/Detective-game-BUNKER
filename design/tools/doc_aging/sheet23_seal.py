"""Чертёж тиснёной печати лаборатории бюро (лист 23): python -X utf8 sheet23_seal.py <выход.html>
render.js <выход.html> <png> 1 3 → рисунок 1400 px по центру белого поля 1600 → <media>/probes/doc_aging/23/seal_art.png.
Он же — Image 1 для NB3 (S23-1) и карта высоты в sheet23_final.py.
"""
import sys
M='file:///E:/Projects/bunker-media/assets/13_brands/bureau/bureau_blackwood_mark.png'
teeth=''.join(f'<rect x="597" y="22" width="6" height="30" rx="3" transform="rotate({i*3} 600 600)"/>' for i in range(120))
teeth2=''.join(f'<circle cx="600" cy="236" r="5" transform="rotate({i*4} 600 600)"/>' for i in range(90))
h=f'''<!doctype html><html><body style="margin:0;background:#fff" data-layer="all" data-ready="1"><div style="position:relative;width:794px;height:794px;overflow:hidden"><svg viewBox="0 0 1200 1200" width="794" height="794" style="position:absolute">
<g fill="#000"><circle cx="600" cy="600" r="590" fill="none"/>{teeth}{teeth2}</g><circle cx="600" cy="600" r="528" fill="none" stroke="#000" stroke-width="8"/>
<defs><path id="a" d="M600 600 m-412 0 a412 412 0 0 1 824 0"/><path id="b" d="M600 600 m-482 0 a482 482 0 0 0 964 0"/></defs>
<g font-family="Bahnschrift Condensed,Bahnschrift" font-weight="700" font-size="84" fill="#000"><text letter-spacing="1.5" text-anchor="middle"><textPath href="#a" startOffset="50%">ОКРУЖНОЕ БЮРО РАССЛЕДОВАНИЙ</textPath></text><text letter-spacing="14" text-anchor="middle"><textPath href="#b" startOffset="50%">ЛАБОРАТОРИЯ</textPath></text></g></svg>
<img src="{M}" style="position:absolute;left:217px;top:217px;width:360px;filter:grayscale(1) contrast(6)"></div></body></html>'''
open(sys.argv[1],'w',encoding='utf8').write(h)
