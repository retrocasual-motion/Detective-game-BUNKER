"""Четыре стиля главной страницы VAULTLINE (S1–S4), пробы вида. Страница 1072×565 → кадр в принятом мониторе.
Запуск: python -X utf8 styles.py. Картинки — bunker-media/design_ui/web/vaultline (вне git). Фото — photo_jobs.py (локально, пробные)."""
import pathlib, sys
from PIL import Image, ImageDraw, ImageFont
from playwright.sync_api import sync_playwright
MEDIA = pathlib.Path('E:/Projects/bunker-media'); OUT = MEDIA / 'design_ui/web/vaultline'; G = (OUT / 'gen').as_uri()
MARK = (MEDIA / 'assets/13_brands/vaultline/vaultline_mark_VA_mustard.svg').as_uri()
PW, PH = 1072, 565
BASE = f'*{{box-sizing:border-box;margin:0}}body{{width:{PW}px;height:{PH}px;overflow:hidden;position:relative}}a{{cursor:pointer}}'
LEAD = 'Программы пребывания VAULTLINE — жизнь и&nbsp;работа в&nbsp;долгой изоляции.'

# S1: вход в гору. Фото во весь экран, тонкие буквы на небе, тёмная лента внизу.
S1 = f'''<style>{BASE}
body{{background:linear-gradient(100deg,rgba(14,28,66,.62) 0,rgba(14,28,66,.34) 42%,rgba(14,28,66,0) 66%),url({G}/hero_portal.png) 0 0/100% 100%;font:17px/1.5 "Segoe UI";color:#fff}}
header{{display:flex;align-items:center;padding:24px 40px}}header img{{height:54px}}
header b{{font:600 23px "Segoe UI";letter-spacing:.3em;margin-left:14px}}
h1{{position:absolute;left:40px;top:128px;font:350 76px/1 "Segoe UI Semilight","Segoe UI";letter-spacing:-.015em}}
p{{position:absolute;left:44px;top:222px;width:430px;font-size:20px}}
footer{{position:absolute;left:0;right:0;bottom:0;height:62px;background:rgba(7,11,18,.84);border-top:3px solid #C9A026;display:flex;align-items:center;padding:0 40px;gap:38px;font-size:18px}}
footer span{{margin-left:auto;color:#c9cfda;font-size:16px}}footer .in{{color:#F0C84F}}
</style><header><img src="{MARK}"><b>VAULTLINE</b></header><h1>Месяц тишины</h1><p>{LEAD}</p>
<footer><a>Программа</a><a>О компании</a><a class="in">Вход для сотрудников</a><span>1400 Бродвей, Денвер</span></footer>'''

# S2: тридцать дней. Календарь-мозаика: месяц в клетках, в клетках — быт.
pic = {1: 'hero', 3: 'corridor', 5: 'bed', 8: 'mug', 10: 'plant', 13: 'books', 16: 'pencils', 18: 'soup', 21: 'slippers', 24: 'room', 27: 'pine', 30: 'peaks'}
tint = ['#f4efe1', '#eadfbe', '#f4efe1', '#dcc478', '#f4efe1', '#C9A026', '#efe7cf']
def cell(d):
    if d in pic:
        f, pos = {'hero': ('hero_portal', '84% 70%/330%'), 'room': ('common_room_s2', '50% 60%/210%')}.get(pic[d], ('t_' + pic[d], 'center/cover'))
        return f'<i style="background:url({G}/{f}.png) {pos};color:#fff"><u style="text-shadow:0 0 6px #000,0 1px 3px #000">{d}</u></i>'
    c = tint[(d * 5) % 7]
    return f'<i style="background:{c};color:{"#fff" if c == "#C9A026" else "#8d7a3c"}"><u>{d}</u></i>'
S2 = f'''<style>{BASE}
body{{background:#fff;font:17px/1.5 Calibri;color:#3b3930}}
aside{{position:absolute;left:0;top:0;width:302px;height:100%;padding:30px 24px 24px 36px}}
aside img{{height:62px;display:block;margin-left:-7px}}aside b{{display:block;font:700 22px Calibri;letter-spacing:.2em;margin-top:8px;color:#2c2a22}}
h1{{font:300 46px/1 "Calibri Light";margin-top:34px;color:#2c2a22}}p{{margin-top:14px;font-size:18px;line-height:1.4}}
nav{{position:absolute;left:36px;bottom:26px;width:236px}}nav a{{display:block;font-size:19px;padding:7px 0;border-top:1px solid #ddd3b4}}nav a:last-child{{color:#8c6a08;font-weight:700}}
.g{{position:absolute;left:302px;top:0;width:770px;height:565px;display:grid;grid-template-columns:repeat(6,1fr);grid-template-rows:repeat(5,1fr);gap:3px;background:#fff}}
i{{position:relative;font-style:normal}}u{{position:absolute;left:9px;top:3px;text-decoration:none;font:300 27px "Calibri Light"}}
</style><aside><img src="{MARK}"><b>VAULTLINE</b><h1>Месяц тишины</h1><p>{LEAD}</p>
<nav><a>Программа</a><a>О компании</a><a>Вход для сотрудников</a></nav></aside><div class="g">{''.join(map(cell, range(1, 31)))}</div>'''

# S3: гора в разрезе. Рисунок, три комнаты под землёй — они же меню.
S3 = f'''<style>{BASE}
body{{background:#f3ecd7 url({G}/cutaway.png) 0 0/100% 100%;font:18px/1.4 Candara;color:#2b2b25}}
header{{position:absolute;left:34px;top:18px;display:flex;align-items:center}}header img{{height:44px}}header b{{font:700 20px Candara;letter-spacing:.24em;margin-left:10px}}
h1{{position:absolute;left:352px;top:44px;font:700 66px/1 Candara;color:#2b3a14;letter-spacing:-.01em}}
p{{position:absolute;left:356px;top:116px;width:640px;font-size:20px}}
a{{position:absolute;top:393px;width:260px;margin-left:-130px;text-align:center;font:700 20px Candara;color:#fbf3dc}}a.in{{color:#f3bd2b}}
</style><header><img src="{MARK}"><b>VAULTLINE</b></header><h1>Месяц тишины</h1><p>Жизнь и работа в долгой изоляции.</p>
<a style="left:194px">Программа</a><a style="left:522px">О компании</a><a class="in" style="left:846px">Вход для сотрудников</a>'''

# S4: дом под землёй. Светлая обложка журнала, большая тёплая комната, горчичная лента.
S4 = f'''<style>{BASE}
body{{background:#fbf8f0;font:17px/1.5 Constantia;color:#3a352b}}
header{{height:88px;display:flex;align-items:center;padding:0 40px}}header img{{height:56px}}header b{{font:400 27px Constantia;letter-spacing:.22em;margin-left:14px;color:#2d2922}}
nav{{margin-left:auto;display:flex;gap:30px;font-size:18px}}nav .in{{color:#8a6606}}
.ph{{height:307px;background:url({G}/common_room_s2.png) 50% 70%/cover;position:relative}}
.band{{position:absolute;left:0;right:0;top:395px;height:78px;background:linear-gradient(#cfa62c,#bd9420);border-top:1px solid #e7cb73;display:flex;align-items:center;padding:0 40px;color:#fff}}
h1{{font:italic 400 47px/1 Constantia;color:#fff;text-shadow:0 1px 2px rgba(90,60,0,.5)}}
footer{{position:absolute;left:40px;right:40px;top:473px;bottom:0;display:flex;align-items:center;font-size:19px}}footer span{{margin-left:auto;font-size:16px;color:#6d6553}}
</style><header><img src="{MARK}"><b>VAULTLINE</b><nav><a>Программа</a><a>О компании</a><a class="in">Вход для сотрудников</a></nav></header>
<div class="ph"></div><div class="band"><h1>Месяц тишины</h1></div><footer><div style="width:720px">{LEAD}</div><span>1400 Бродвей, Денвер</span></footer>'''
PAGES = dict(S1=S1, S2=S2, S3=S3, S4=S4)


def main():
    with sync_playwright() as pw:
        b = pw.chromium.launch(); pg = b.new_page(viewport={'width': PW, 'height': PH}, device_scale_factor=2)
        for s, h in PAGES.items():
            p = OUT / f'_{s}.html'; p.write_text('<!doctype html><meta charset="utf-8">' + h, encoding='utf-8')
            pg.goto(p.as_uri()); pg.wait_for_timeout(400); pg.screenshot(path=str(OUT / f'{s}.png'))
        b.close()
    sys.path.insert(0, str(MEDIA / 'design_ui/pc/_src'))
    import s10_setup, pc_kit, s7_os_a as a7, s11_player as s11
    bt = 'border:1px solid #8b96a6;background:#fff;padding:1px 8px'
    for i, s in enumerate(PAGES, 1):
        body = ('<div style="display:flex;padding:6px 8px 0;background:var(--toolbar);border-bottom:1px solid #8b96a6"><span style="padding:4px 12px;border:1px solid #8b96a6;border-bottom:0;'
                'border-radius:4px 4px 0 0;background:#fbfaf6">VAULTLINE <b style="color:#888">×</b></span><span style="padding:4px 10px;color:#555">＋</span></div>'
                f'<div class="bar" style="gap:8px"><span style="{bt}">◀</span><span style="{bt};color:#999">▶</span>'
                f'<span style="flex:1;background:#fff;border:1px solid #8b96a6;padding:2px 8px">vaultline-program.com</span><span style="{bt}">Перейти</span></div>'
                '<div class="bar" style="gap:14px;font-size:12px"><span style="color:#555">Закладки:</span><span>☆ Архив газеты</span></div>'
                f'<img src="{(OUT / f"{s}.png").as_uri()}" style="display:block;width:{PW}px;height:{PH}px">')
        scr = s10_setup.render(f'VL_{s}', s11.desk(pc_kit.win(150, 40, 1080, 690, 'Браузер — VAULTLINE', body, 'browser'), [('browser', 'VAULTLINE')], 'VAULTLINE'))
        a7.OUT = OUT; a7.matrix(scr.resize((a7.fx.SW, a7.fx.SH), Image.LANCZOS), f'PC_{s}')
        im = Image.open(OUT / f'PC_{s}.png').convert('RGB'); im.resize((1280, 720), Image.LANCZOS).save(OUT / f'PC720_{s}.png')
        d = ImageDraw.Draw(im); k = im.width / 1920
        d.text((46 * k, 30 * k), str(i), font=ImageFont.truetype('arialbd.ttf', int(64 * k)), fill='#fff', stroke_width=int(3 * k), stroke_fill='#000')
        im.save(OUT / f'SHOW_{s}.png'); print(s, im.size)


main()
