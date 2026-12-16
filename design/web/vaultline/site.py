"""Сайт VAULTLINE в стиле S1: главная, пребывание (общая зона, комната), условия. Текст — ЧЕРНОВИК до «да» автора (CONTENT.md).
Запуск: python -X utf8 site.py → bunker-media/design_ui/web/vaultline/SITE_*.png"""
import pathlib, sys
from PIL import Image, ImageDraw, ImageFilter, ImageFont
from playwright.sync_api import sync_playwright
sys.path.insert(0, str(pathlib.Path(__file__).parents[1]))
from pcframe import in_pc, MEDIA, PW, PH  # noqa: E402
OUT = MEDIA / 'design_ui/web/vaultline'; GEN = OUT / 'gen'
MARK = (MEDIA / 'assets/13_brands/vaultline/vaultline_mark_VA_mustard.svg').as_uri()
U = lambda n: (GEN / f'{n}.png').as_uri()


def door():
    """Новая дверь портала (portal_s2) вклеена в исходное фото: остальной кадр не тронут."""
    a, b = (Image.open(GEN / f'{n}.png').convert('RGB') for n in ('hero_portal', 'portal_s2'))
    m = Image.new('L', a.size); ImageDraw.Draw(m).rounded_rectangle((1545, 632, 1722, 930), 20, fill=255)
    a.paste(b, (0, 0), m.filter(ImageFilter.GaussianBlur(7))); a.save(GEN / 'hero_final.png')


CSS = f'''*{{box-sizing:border-box;margin:0}}body{{width:{PW}px;height:{PH}px;overflow:hidden;position:relative;background-size:100% 100%;font:18px/1.5 "Segoe UI";color:#fff}}
header{{display:flex;align-items:center;padding:24px 40px;position:relative}}header img{{height:54px}}header b{{font:600 23px "Segoe UI";letter-spacing:.3em;margin-left:14px}}
h1{{font:350 76px/1 "Segoe UI Semilight","Segoe UI";letter-spacing:-.015em}}h2{{font:350 40px/1.1 "Segoe UI Semilight","Segoe UI";margin-bottom:10px}}
footer{{position:absolute;left:0;right:0;bottom:0;height:62px;background:rgba(7,11,18,.86);border-top:3px solid #C9A026;display:flex;align-items:center;padding:0 40px;gap:38px}}
footer a.on{{color:#fff;border-bottom:2px solid #C9A026}}footer a{{color:#dfe3ea}}footer .in{{color:#F0C84F}}footer span{{margin-left:auto;color:#c9cfda;font-size:16px}}'''
def foot(on=''):
    return '<footer>' + ''.join(f'<a class="{"on" if t == on else c}">{t}</a>' for t, c in (('Пребывание', ''), ('Условия', ''), ('Вход для сотрудников', 'in'))) + '<span>1400 Бродвей, Денвер</span></footer>'
HEAD = f'<header><img src="{MARK}"><b>VAULTLINE</b></header>'

HOME = f'''<style>{CSS}body{{background-image:linear-gradient(100deg,rgba(14,28,66,.62) 0,rgba(14,28,66,.34) 42%,rgba(14,28,66,0) 66%),url({U('hero_final')})}}
h1{{position:absolute;left:40px;top:128px}}p{{position:absolute;left:44px;top:222px;width:470px;font-size:20px}}</style>{HEAD}
<h1>Месяц тишины</h1><p>Тридцать дней в&nbsp;настоящем убежище под горой. Воздух, вода, свет, кухня&nbsp;— всё должно выдержать месяц с&nbsp;людьми внутри. Поживите и&nbsp;проверьте, а&nbsp;мы заплатим.</p>{foot()}'''

STAY = f'''<style>{CSS}body{{background-color:#15110e;background-repeat:no-repeat}}body:before{{content:'';position:absolute;left:0;right:0;top:0;height:130px;background:linear-gradient(rgba(8,8,10,.66),rgba(8,8,10,0))}}
.p{{position:absolute;left:0;right:0;bottom:62px;background:rgba(12,10,9,.78);padding:16px 40px 18px;display:grid;grid-template-columns:250px 1fr;align-items:center}}.p h2{{font-size:34px;margin:0}}.p p{{font-size:18px;line-height:1.45}}
.t{{position:absolute;right:40px;top:36px;display:flex;gap:8px}}.t a{{width:104px;height:56px;border:2px solid rgba(255,255,255,.55);background-size:cover;background-position:center}}.t .on{{border-color:#F0C84F}}</style>'''
def stay(n, title, text, i, up):
    t = ''.join(f'<a class="{"on" if k == i else ""}" style="background-image:url({U(x)})"></a>' for k, x in enumerate(('lounge_s4', 'room_s3')))
    return f'{STAY}<style>body{{background-image:url({U(n)});background-position:0 {up}px}}</style>{HEAD}<div class="t">{t}</div><div class="p"><h2>{title}</h2><p>{text}</p></div>{foot("Пребывание")}'
LOUNGE = stay('lounge_s4', 'Общая зона', 'Экранов нет. Есть гитара, шахматы, проигрыватель и&nbsp;пластинки. Кофе варим сами: жалобы принимаем, рецепт не&nbsp;меняем.', 0, -62)
ROOM = stay('room_s3', 'Ваша комната', 'У&nbsp;каждого своя. Под землёй так тихо, что первые ночи спят плохо. Если не&nbsp;спится, медик рядом в&nbsp;любое время.', 1, -62)

T = [('Психолог', 'До заезда&nbsp;— тесты, с&nbsp;некоторыми ещё и&nbsp;беседа. Всё, что вы скажете, останется в&nbsp;программе.'),
     ('Аллергии', 'Назовите их на&nbsp;осмотре. Дальше это наша забота.'),
     ('Витамины', 'Солнца под землёй нет, поэтому витамин D, кальций и&nbsp;магний&nbsp;— каждое утро.'),
     ('Анкета', 'Каждый вечер, пять минут. Плохих ответов не&nbsp;бывает.'),
     ('Тревога', 'Учебная, одна за&nbsp;заезд. О&nbsp;ней предупредим.'),
     ('Связь', 'Телефоны сдаются при заезде. Если дома что-то случится, мы передадим.'),
     ('Язык', 'Английский не&nbsp;обязателен: найдём переводчика.'),
     ('Оплата', 'После тридцатого дня. Раньше&nbsp;— по&nbsp;заявке через руководителя.')]
TERMS = f'''<style>{CSS}body{{background-image:linear-gradient(rgba(9,16,32,.80),rgba(9,16,32,.80)),url({U('hero_final')})}}header{{padding-bottom:0}}
.g{{position:absolute;left:40px;right:40px;top:100px}}.l{{display:grid;grid-template-columns:1fr 1fr;gap:0 44px}}.l div{{border-top:1px solid rgba(201,160,38,.6);padding:8px 0 0;height:88px}}.l b{{color:#F0C84F;font:600 18px "Segoe UI";display:block}}.l p{{font-size:17px;line-height:1.35}}</style>
{HEAD}<div class="g"><div class="l">{''.join(f'<div><b>{a}</b><p>{b}</p></div>' for a, b in T)}</div></div>{foot('Условия')}'''
PAGES = dict(home=(HOME, ''), lounge=(LOUNGE, '/stay'), room=(ROOM, '/stay'), terms=(TERMS, '/terms'))

if __name__ == '__main__':
    door()
    with sync_playwright() as pw:
        b = pw.chromium.launch(); pg = b.new_page(viewport={'width': PW, 'height': PH}, device_scale_factor=2)
        for n, (h, _) in PAGES.items():
            p = OUT / f'_{n}.html'; p.write_text('<!doctype html><meta charset="utf-8">' + h, encoding='utf-8')
            pg.goto(p.as_uri()); pg.wait_for_timeout(400); pg.screenshot(path=str(OUT / f'SITE_{n}.png'))
        b.close()
    for i, (n, (_, u)) in enumerate(PAGES.items(), 1):
        in_pc(OUT / f'SITE_{n}.png', OUT, f'SITE_{n}', 'VAULTLINE', 'vaultline-program.com' + u)
        im = Image.open(OUT / f'PC_SITE_{n}.png').convert('RGB'); k = im.width / 1920
        ImageDraw.Draw(im).text((46 * k, 30 * k), str(i), font=ImageFont.truetype('arialbd.ttf', int(64 * k)), fill='#fff', stroke_width=int(3 * k), stroke_fill='#000')
        im.save(OUT / f'SHOW_{n}.png')
