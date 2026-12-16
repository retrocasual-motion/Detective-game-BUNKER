"""Первые экраны четырёх сайтов: снимок 1072×565 (место страницы в окне браузера ПК, S17_BR-B), лист 2×2
и те же страницы в принятом мониторе. Запуск: python -X utf8 render.py. Картинки — в bunker-media/design_ui/web (вне git)."""
import pathlib, sys
from PIL import Image, ImageDraw, ImageFont
from playwright.sync_api import sync_playwright
HERE = pathlib.Path(__file__).parent
MEDIA = pathlib.Path('E:/Projects/bunker-media')
OUT = MEDIA / 'design_ui/web/first-screens'; OUT.mkdir(parents=True, exist_ok=True)
PW, PH = 1072, 565
SITES = [('1_vaultline', 'VAULTLINE', 'vaultline-program.com'), ('2_aspen-bank', 'Aspen Bank', 'aspen-bank.com'),
         ('3_mesa-supply', 'Mesa Supply', 'mesa-supply.com'), ('4_octon-labs', 'OCTON Labs', 'octon-labs.net')]


def num(im, x, y, n):
    ImageDraw.Draw(im).text((x + 42, y + 34), str(n), font=ImageFont.truetype('arialbd.ttf', 64), fill='#fff', anchor='mm')


with sync_playwright() as pw:
    b = pw.chromium.launch(); pg = b.new_page(viewport={'width': PW, 'height': PH}, device_scale_factor=2)
    for s, *_ in SITES:
        t = (HERE / f'{s}.html').read_text(encoding='utf-8').replace('M/', MEDIA.as_uri() + '/', 99)
        p = OUT / f'_{s}.html'; p.write_text(t, encoding='utf-8')
        pg.goto(p.as_uri()); pg.wait_for_timeout(300); pg.screenshot(path=str(OUT / f'{s}.png'))
    b.close()

g = 36
N = 84  # поле слева под цифру: цифра не закрывает страницу
sheet = Image.new('RGB', ((PW * 2 + N) * 2 + g, (PH * 2 + g) * 2 + g), '#2a2b2e')
for i, (s, *_) in enumerate(SITES):
    x, y = (i % 2) * (PW * 2 + N), g + (i // 2) * (PH * 2 + g)
    sheet.paste(Image.open(OUT / f'{s}.png').convert('RGB'), (x + N, y)); num(sheet, x, y, i + 1)
sheet.resize((sheet.width * 3 // 5, sheet.height * 3 // 5), Image.LANCZOS).save(OUT / 'SHEET_first-screens.png')

sys.path.insert(0, str(MEDIA / 'design_ui/pc/_src'))
import s10_setup  # noqa: E402,F401
import pc_kit, s7_os_a as a7, s11_player as s11  # noqa: E402,E401
for i, (s, name, url) in enumerate(SITES):
    bt = 'border:1px solid #8b96a6;background:#fff;padding:1px 8px'
    body = (f'<div style="display:flex;padding:6px 8px 0;background:var(--toolbar);border-bottom:1px solid #8b96a6"><span style="padding:4px 12px;border:1px solid #8b96a6;border-bottom:0;'
            f'border-radius:4px 4px 0 0;background:#fbfaf6">{name} <b style="color:#888">×</b></span><span style="padding:4px 10px;color:#555">＋</span></div>'
            f'<div class="bar" style="gap:8px"><span style="{bt}">◀</span><span style="{bt};color:#999">▶</span>'
            f'<span style="flex:1;background:#fff;border:1px solid #8b96a6;padding:2px 8px">{url}</span><span style="{bt}">Перейти</span></div>'
            f'<div class="bar" style="gap:14px;font-size:12px"><span style="color:#555">Закладки:</span><span>☆ Архив газеты</span></div>'
            f'<img src="{(OUT / f"{s}.png").as_uri()}" style="display:block;width:{PW}px;height:{PH}px">')
    scr = s10_setup.render(f'W1_{s}', s11.desk(pc_kit.win(150, 40, 1080, 690, f'Браузер — {name}', body, 'browser'), [('browser', name)], name))
    a7.OUT = OUT
    a7.matrix(scr.resize((a7.fx.SW, a7.fx.SH), Image.LANCZOS), f'PC_{s}')
    im = Image.open(OUT / f'PC_{s}.png').convert('RGB')
    im.resize((1280, 720), Image.LANCZOS).save(OUT / f'PC720_{s}.png')

pcs = Image.new('RGB', (1280 * 2 + 70 * 2, (720 + 24) * 2 + 24), '#2a2b2e')
for i, (s, *_) in enumerate(SITES):
    x, y = (i % 2) * (1280 + 70), 24 + (i // 2) * 744
    pcs.paste(Image.open(OUT / f'PC720_{s}.png'), (x + 70, y)); num(pcs, x - 7, y, i + 1)
pcs.save(OUT / 'SHEET_in-monitor.png')
