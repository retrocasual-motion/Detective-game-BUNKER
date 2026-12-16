"""Страница сайта на компьютере следователя: принятая ОС, окно браузера с вкладкой, монитор.
Основа — bunker-media/design_ui/pc/_src (ART-92, 93, 95, 98); здесь только сборка, вид ОС не меняется."""
import pathlib, sys
from PIL import Image
MEDIA = pathlib.Path('E:/Projects/bunker-media')
PW, PH = 1072, 565  # место страницы в окне браузера
sys.path.insert(0, str(MEDIA / 'design_ui/pc/_src'))
import s10_setup  # noqa: E402
import pc_kit, s7_os_a as a7, s11_player as s11  # noqa: E402,E401


def in_pc(png, out, name, tab, url):
    """Снимок страницы png (PW×PH, 2×) → кадр монитора out/PC_name.png (1920×1080) и PC720_name.png."""
    bt = 'border:1px solid #8b96a6;background:#fff;padding:1px 8px'
    body = (f'<div style="display:flex;padding:6px 8px 0;background:var(--toolbar);border-bottom:1px solid #8b96a6"><span style="padding:4px 12px;border:1px solid #8b96a6;border-bottom:0;'
            f'border-radius:4px 4px 0 0;background:#fbfaf6">{tab} <b style="color:#888">×</b></span><span style="padding:4px 10px;color:#555">＋</span></div>'
            f'<div class="bar" style="gap:8px"><span style="{bt}">◀</span><span style="{bt};color:#999">▶</span>'
            f'<span style="flex:1;background:#fff;border:1px solid #8b96a6;padding:2px 8px">{url}</span><span style="{bt}">Перейти</span></div>'
            f'<div class="bar" style="gap:14px;font-size:12px"><span style="color:#555">Закладки:</span><span>☆ Архив газеты</span></div>'
            f'<img src="{pathlib.Path(png).as_uri()}" style="display:block;width:{PW}px;height:{PH}px">')
    scr = s10_setup.render(f'W_{name}', s11.desk(pc_kit.win(150, 40, 1080, 690, f'Браузер — {tab}', body, 'browser'), [('browser', tab)], tab))
    a7.OUT = out
    a7.matrix(scr.resize((a7.fx.SW, a7.fx.SH), Image.LANCZOS), f'PC_{name}')
    Image.open(out / f'PC_{name}.png').convert('RGB').resize((1280, 720), Image.LANCZOS).save(out / f'PC720_{name}.png')
