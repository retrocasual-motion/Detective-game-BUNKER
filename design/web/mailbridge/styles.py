"""Стили почты Mailbridge на раскладке A3 (выбрана автором 16.12): C1 — как было, C2–C5 — новые.
Цвет логотипа и висячий мост — у всех. Запуск: python -X utf8 styles.py [C2 ...]. Картинки — bunker-media (вне git)."""
import sys
from PIL import Image, ImageDraw, ImageFont
from playwright.sync_api import sync_playwright
from pages import A3_P, B1, BODY, CSS, INBOX, LOGO, ME, MEDIA, OUT, PH, PW, SEL, in_pc
LET = 'Месяц без связи??'
FROM = 'sarah.whitby@mailbridge.net'


def bridge(w, h, t1, t2, deck, top, col, k=1.0, fill=None, legs=True):
    """Висячий мост: пилоны t1 и t2, полотно на высоте deck, верх пилонов top; трос висит до полотна."""
    def y(x):
        if t1 <= x <= t2:
            d = (2 * x - t1 - t2) / (t2 - t1); return top + (deck - 8 * k - top) * (1 - d * d)
        s = (t2 - t1) / 2; d = min(1, ((t1 - x) if x < t1 else (x - t2)) / s); return top + (deck - 2 - top) * d ** .85
    e = h if legs else deck
    g = 'M' + 'L'.join(f'{x} {y(x):.1f}' for x in range(0, w + 1, 4))
    return (f'<g fill="none" stroke="{col}"><path stroke-width="{2.6 * k}" d="{g}"/><path stroke-width="{.9 * k}" d="' + ''.join(f'M{x} {y(x):.0f}V{deck}' for x in range(10, w, round(17 * k)) if deck - y(x) > 6)
            + f'"/><path stroke-width="{4.5 * k}" d="M0 {deck}H{w}"/><path stroke-width="{3.6 * k}" d="' + ''.join(
                f'M{t - 6 * k} {e}V{top - 5}M{t + 6 * k} {e}V{top - 5}M{t - 6 * k} {top + (deck - top) * .3}h{12 * k}M{t - 6 * k} {top + (deck - top) * .68}h{12 * k}' for t in (t1, t2)) + '"/></g>')


def svg(body, w=PW, h=PH, css='position:absolute;left:0;top:0'):
    return f'<svg viewBox="0 0 {w} {h}" width="{w}" height="{h}" style="{css}">{body}</svg>'


def ic(k, s=30):
    g = {'in': '<path d="M5 17 9 6h14l4 11v9H5z" fill="url(#i)" stroke="#4678b5"/><path d="M5 17h7l2 3h4l2-3h7v9H5z" fill="#fff" stroke="#4678b5"/><path d="M16 3v8m-4-4 4 5 4-5" fill="none" stroke="#2A7AE2" stroke-width="2.6"/>',
         'out': '<path d="M3 16 29 4l-6 22-8-6z" fill="url(#i)" stroke="#4678b5"/><path d="M29 4 15 20v8l4-5" fill="#fff" stroke="#4678b5"/>',
         'mail': '<path d="M4 8h24v17H4z" fill="#fff" stroke="#6d93c2" stroke-width="1.5"/><path d="m4 13 12-9 12 9-12 8z" fill="#f3f8ff" stroke="#6d93c2" stroke-width="1.5"/>',
         'fold': '<path d="M3 8h10l3 3h13v15H3z" fill="#f0c44c" stroke="#a37a16"/><path d="M3 14h26v12H3z" fill="#ffe08a" stroke="#a37a16"/>'}[k]
    return f'<svg viewBox="0 0 32 32" width="{s}" height="{s}"><defs><linearGradient id="i" x2="0" y2="1"><stop stop-color="#eef6ff"/><stop offset="1" stop-color="#8dbcf0"/></linearGradient></defs>{g}</svg>'


def rows(pre=''):
    return ''.join(f'<div class="r{" on" if i == SEL else ""}">{pre}<div><span>{f}</span><u>{s}</u></div><i>{d[:5]}</i></div>' for i, (f, s, d) in enumerate(INBOX))


WHO = ME  # «Выйти» убрано: ссылка, которая игроку ничего не даёт (правило автора 16.12)
R = '.r{position:relative;white-space:nowrap;overflow:hidden;line-height:1.32;display:flex;align-items:center;gap:10px}.r span,.r u{display:block}.r u{text-decoration:none}.r i{position:absolute;right:12px;bottom:5px;font-style:normal}'
FORM = '.i{display:block;height:36px;line-height:34px;margin:5px 0 14px;padding:0 10px;font-size:17px;border:1px solid #8fa9c8;background:#fff}.f{display:flex;align-items:center;justify-content:space-between;margin-top:20px}label{display:block}'
FIELDS = f'<label>Адрес ящика<span class="i">{ME}</span></label><label>Пароль<span class="i">&nbsp;</span></label><div class="f"><span class="k">Войти</span><a>Забыли пароль?</a></div>'
FREE = 'Бесплатная почта.<br>Ваш ящик — имя@mailbridge.net.'

# ── C2 глянец 2007: серебристо-голубые панели, объёмные значки, блестящие кнопки (.Mac Mail) ──
GL = 'linear-gradient(#8ec3fb,#4b95ee 49%,#2A7AE2 51%,#4d9bf2)'
C2c = CSS + R + FORM + f""".h{{height:64px;display:flex;align-items:center;padding:0 22px;background:linear-gradient(#fdfeff,#dfe8f2 50%,#cdd9e7 51%,#e6edf5);border-bottom:1px solid #8fa5bf}}.h div{{margin-left:auto;padding:7px 16px;border-radius:17px;background:linear-gradient(#fff,#e9eff6);border:1px solid #a9bbd0;color:#33445a}}
.g{{display:grid;grid-template-columns:194px 344px 1fr;height:501px}}.s{{background:linear-gradient(#eaf0f8,#d4dfec);padding:12px 8px;border-right:1px solid #8fa5bf}}.s span{{display:flex;align-items:center;gap:9px;padding:6px 8px;border-radius:9px;margin-bottom:4px;color:#2c3e55}}
.s .on,.r.on{{background:{GL};color:#fff;text-shadow:0 1px 1px rgba(0,40,100,.5)}}.s .on{{box-shadow:0 1px 3px rgba(30,70,120,.5)}}
.c{{border-right:1px solid #8fa5bf}}.r{{height:55.6px;padding:0 10px}}.r:nth-child(even){{background:#eef4fb}}.r u,.r i{{color:#5c6d82}}.r.on u,.r.on i{{color:#fff}}.r.on{{background:{GL}}}
.p .m{{background:linear-gradient(#fbfcfe,#e3eaf2);border-bottom:1px solid #a9bbd0;padding:16px 26px;color:#55677d;line-height:1.5}}.p h1{{font:bold 21px/1.3 Tahoma;color:#22344b}}.b{{font-size:18px;line-height:1.55;padding:22px 26px}}
.k{{padding:9px 30px;border-radius:19px;background:{GL};color:#fff;font-weight:bold;border:1px solid #1f5fb4;text-shadow:0 1px 1px rgba(0,40,100,.5);box-shadow:0 2px 4px rgba(30,70,120,.35)}}"""
C2 = (f'<style>{C2c}</style><div class="h">{LOGO}<div>{WHO}</div></div><div class="g"><div class="s"><span class="on">{ic("in")}Входящие 9</span><span>{ic("out")}Отправленные 3</span></div>'
      f'<div class="c">{rows(ic("mail", 26))}</div><div class="p"><div class="m"><h1>{LET}</h1>От кого: {FROM}<br>Кому: {ME}<br>21.09.2009</div><div class="b">{BODY}</div></div></div>')
C2L = (f'<style>{C2c}body{{background:linear-gradient(#b9d6f6,#eef6ff 60%,#fff 78%,#cfe2f7)}}.x{{position:absolute;left:336px;top:34px;width:400px;border-radius:16px;background:linear-gradient(#fff,#edf3fa);border:1px solid #9db4cf;box-shadow:0 8px 26px rgba(30,70,120,.35);padding:26px 30px}}.x .lg{{font-size:42px;display:block;text-align:center}}.x p{{text-align:center;margin:10px 0 18px;color:#55677d;line-height:1.35}}.i{{border-radius:7px;box-shadow:inset 0 2px 4px rgba(0,0,0,.18)}}</style>'
       + svg(bridge(PW, PH, 190, 882, 470, 300, '#7fb2ec', 1.25, legs=False) + f'<g transform="translate(0 946) scale(1 -1)" opacity=".28">{bridge(PW, PH, 190, 882, 470, 372, "#7fb2ec", 1.25, legs=False)}</g>')
       + f'<div class="x">{LOGO}<p>{FREE}</p>{FIELDS}</div>')

# ── C3 рисунок на всю страницу: небо, холмы, вода, мост; листы почты лежат поверх (темы почты 2008) ──
SKY = ('<defs><linearGradient id="sk" x2="0" y2="1"><stop stop-color="#5fa8f2"/><stop offset=".55" stop-color="#bfe0ff"/><stop offset="1" stop-color="#f2f9ff"/></linearGradient>'
       '<linearGradient id="wa" x2="0" y2="1"><stop stop-color="#8cc0f3"/><stop offset="1" stop-color="#2f78cf"/></linearGradient><filter id="bl" x="-30%" y="-200%" width="160%" height="500%"><feGaussianBlur stdDeviation="7"/></filter></defs>')
CL = '<g fill="#fff" opacity=".8" filter="url(#bl)"><ellipse cx="{0}" cy="{1}" rx="90" ry="13"/><ellipse cx="{2}" cy="{3}" rx="50" ry="15"/></g>'


def scene(deck, top, t1, t2, hill, k):
    return svg(SKY + f'<rect width="{PW}" height="{PH}" fill="url(#sk)"/>' + CL.format(420, top + 4, 450, top - 4) + CL.format(930, top + 22, 900, top + 14)
               + f'<path d="M0 {deck + 12}V{deck - hill}Q120 {deck - hill * 1.9} 250 {deck - hill * .8}T520 {deck - hill * .5}T800 {deck - hill * 1.1}T{PW} {deck - hill * 1.3}V{deck + 12}z" fill="#93bfe9"/>'
               f'<path d="M0 {deck + 12}V{deck - hill * .3}Q160 {deck - hill} 330 {deck - hill * .2}T700 {deck - hill * .25}T{PW} {deck - hill * .5}V{deck + 12}z" fill="#6ea5dc"/>'
               f'<rect y="{deck + 8}" width="{PW}" height="{PH}" fill="url(#wa)"/>' + bridge(PW, deck + 40 * k, t1, t2, deck, top, '#fff', k)
               + ''.join(f'<path d="M{t - 17 * k} {deck + 40 * k}h{34 * k}v{9 * k}h-{34 * k}z" fill="#fff"/><path d="M{t - 13 * k} {deck + 49 * k}h{26 * k}v{26 * k}h-{26 * k}z" fill="#fff" opacity=".22"/>' for t in (t1, t2)))


C3c = CSS + R + FORM + """body{position:relative}.h{position:absolute;left:0;right:0;top:0;height:88px}.h .lg{position:absolute;left:18px;top:16px;padding:9px 16px 11px;border-radius:7px;background:rgba(255,255,255,.93)}.h div{position:absolute;right:18px;top:12px;background:rgba(255,255,255,.93);padding:5px 14px;border-radius:7px}
.g{position:absolute;left:18px;right:18px;top:94px;bottom:12px;display:grid;grid-template-columns:166px 336px 1fr;gap:10px}.g>*{background:rgba(255,255,255,.965);border-radius:7px;overflow:hidden;box-shadow:0 2px 8px rgba(10,50,110,.3)}
.s{align-self:start;padding:6px}.s span{display:block;padding:9px 10px;border-radius:5px;color:#1a5fb8}.s .on{background:#2A7AE2;color:#fff}
.r{height:51px;padding:0 14px;border-bottom:1px solid #dfeaf6}.r u,.r i{color:#5b6b80}.r.on{background:#d3e7fd}
.p{padding:20px 26px}.p h1{font:24px/1.2 Tahoma;color:#1d4f94}.m{color:#5b6675;margin:10px 0 18px;padding-bottom:14px;border-bottom:1px solid #cfe0f2;line-height:1.5}.b{font-size:18px;line-height:1.55}
.k{padding:9px 28px;border-radius:5px;background:#2A7AE2;color:#fff;font-weight:bold}"""
C3 = (f'<style>{C3c}</style>{scene(88, 14, 330, 690, 22, .8)}<div class="h">{LOGO}<div>{WHO}</div></div><div class="g"><div class="s"><span class="on">Входящие 9</span><span>Отправленные 3</span></div>'
      f'<div class="c">{rows()}</div><div class="p"><h1>{LET}</h1><div class="m">От кого: {FROM}<br>Кому: {ME}<br>21.09.2009</div><div class="b">{BODY}</div></div></div>')
C3L = (f'<style>{C3c}.x{{position:absolute;left:70px;top:46px;width:380px;border-radius:9px;background:rgba(255,255,255,.96);padding:26px 28px 28px;box-shadow:0 4px 18px rgba(10,50,110,.35)}}.x .lg{{font-size:42px}}.x p{{margin:12px 0 20px;color:#4a5566}}</style>'
       f'{scene(420, 150, 560, 930, 70, 1.5)}<div class="x">{LOGO}<p>{FREE}</p>{FIELDS}</div>')

# ── C4 рабочая почта начала 2000-х: синие полосы, прямые углы, жёлтые папки, Verdana (Hushmail) ──
BAR = 'background:#1f62b8;color:#fff;font:bold 16px/34px Verdana;padding:0 12px;height:34px;border-bottom:2px solid #16498a'
C4c = CSS + R + FORM + f"""body{{font-family:Verdana,sans-serif;letter-spacing:-.03em}}.h{{height:58px;display:flex;align-items:center;padding:0 16px}}.h div{{margin-left:auto}}.q{{{BAR}}}
.g{{display:grid;grid-template-columns:186px 354px 1fr;height:507px;border-top:1px solid #16498a}}.s{{background:#d7e5f6;border-right:2px solid #1f62b8}}.s span{{display:flex;gap:7px;align-items:center;padding:8px 8px 2px;color:#123f7c;text-decoration:underline}}.s .on{{font-weight:bold;color:#000;text-decoration:none}}
.c{{border-right:2px solid #1f62b8}}.r{{height:52.3px;padding:0 10px;border-bottom:1px solid #b9cfe9}}.r:nth-child(odd){{background:#f0f5fc}}.r u{{color:#123f7c;text-decoration:underline}}.r i{{color:#444}}.r.on{{background:#ffefb5}}
.m{{background:#d7e5f6;padding:10px 16px;line-height:1.5;border-bottom:1px solid #1f62b8}}.b{{font-size:17px;line-height:1.55;padding:18px 16px}}
.k{{padding:6px 22px;background:#e8e8e8;border:2px outset #f4f4f4;color:#000}}.i{{border:2px inset #ccc;line-height:31px}}"""
C4 = (f'<style>{C4c}</style><div class="h">{LOGO}<div>{WHO}</div></div><div class="g"><div class="s"><div class="q">Папки</div><span class="on">{ic("fold", 24)}Входящие</span><span>{ic("fold", 24)}Отправленные</span></div>'
      f'<div class="c"><div class="q">Входящие: 9 писем</div>{rows()}</div><div class="p"><div class="q">{LET}</div><div class="m">От кого: {FROM}<br>Кому: {ME}<br>Дата: 21.09.2009</div><div class="b">{BODY}</div></div></div>')
C4L = (f'<style>{C4c}.ban{{position:absolute;left:0;right:0;top:92px;height:150px;background:#1f62b8;border:solid #16498a;border-width:2px 0;overflow:hidden}}.x{{position:absolute;left:560px;top:120px;width:400px;background:#fff;border:2px solid #16498a}}.x form{{padding:18px 20px 20px;background:#eaf1fa}}.w{{position:absolute;left:60px;top:282px;font-size:20px;line-height:1.5}}</style>'
       f'<div class="h" style="height:92px;padding-left:56px"><span style="zoom:1.45">{LOGO}</span></div><div class="ban">{svg(bridge(PW, 150, 130, 480, 112, 24, "#cfe2fa", 1.0), PW, 150)}</div><div class="w">{FREE}</div><div class="x"><div class="q">Вход в почту</div><form>{FIELDS}</form></div>')

# ── C5 чистая 2011: сплошная синяя колонка, много белого, крупный тонкий заголовок (новый Yahoo) ──
C5c = CSS + R + FORM + """body{font-family:'Segoe UI',Tahoma,sans-serif;font-size:17px}.g{display:grid;grid-template-columns:204px 336px 1fr;height:565px}.s{background:#2A7AE2;position:relative;overflow:hidden;color:#fff}.s .t{background:#fff;height:72px;padding:20px 0 0 18px}
.s span.n{display:flex;justify-content:space-between;padding:11px 18px}.s .on{background:#1c5fbd;font-weight:600}.s .e{position:absolute;left:18px;bottom:14px;z-index:2}.s .e a{color:#fff}
.c{background:#f5f8fb}.r{height:62.7px;padding:0 18px;border-bottom:1px solid #e1e8f0}.r u,.r i{color:#66768a}.r i{bottom:8px;right:16px;font-size:16px}.r.on{background:#fff;box-shadow:inset 4px 0 #2A7AE2}
.p{padding:34px 38px}.p .a{color:#66768a;text-align:right;margin:-12px 0 20px}.p h1{font:34px/1.15 'Segoe UI Light','Segoe UI';color:#2A7AE2}.m{color:#66768a;margin:12px 0 24px;line-height:1.5}.b{font-size:19px;line-height:1.55}
.k{padding:9px 32px;background:#2A7AE2;color:#fff;font-weight:600}.i{height:40px;line-height:38px;border-color:#b5c5d8}"""
C5 = (f'<style>{C5c}</style><div class="g"><div class="s"><div class="t">{LOGO}</div><span class="n on"><b style="font-weight:600">Входящие</b>9</span><span class="n"><b style="font-weight:400">Отправленные</b>3</span>'
      + svg(bridge(204, 150, 44, 158, 88, 14, 'rgba(255,255,255,.55)', .75), 204, 150, 'position:absolute;left:0;bottom:44px') + f'<div class="e"><a>Выйти</a></div></div>'
      f'<div class="c">{rows()}</div><div class="p"><div class="a">{ME}</div><h1>{LET}</h1><div class="m">{FROM}<br>21.09.2009</div><div class="b">{BODY}</div></div></div>')
C5L = (f'<style>{C5c}.l{{position:absolute;left:0;top:0;bottom:0;width:560px;background:#2A7AE2;overflow:hidden}}.l p{{position:absolute;left:52px;top:60px;color:#fff;font:32px/1.35 "Segoe UI Light","Segoe UI"}}.x{{position:absolute;left:622px;top:78px;width:386px}}.x .lg{{font-size:44px;display:block;margin-bottom:34px}}</style>'
       f'<div class="l"><p>{FREE}</p>{svg(bridge(560, 380, 130, 430, 290, 70, "rgba(255,255,255,.8)", 1.5), 560, 380, "position:absolute;left:0;bottom:0")}</div><div class="x">{LOGO}{FIELDS}</div>')

# ── C6 = C1 + C2 (автор 16.12): цвета, шапка и выделение — C1; значки и полоса над письмом — C2 ──
C6c = CSS + R + """.h{height:60px;display:flex;align-items:center;padding:0 22px;background:linear-gradient(90deg,#fff 20%,#d9ebff 62%,#a9d0fb);border-bottom:1px solid #b5d0ee}.h div{margin-left:auto}
.g{display:grid;grid-template-columns:210px 336px 1fr;height:505px}.s{padding:14px 0 0 8px}.s span{display:flex;white-space:nowrap;align-items:center;gap:9px;padding:6px 8px;border-radius:5px 0 0 5px;color:#1a5fb8}.s .on{background:#dcebfd;color:#153f78;font-weight:bold}
.c{border:solid #c8d9ec;border-width:0 1px;background:#fbfdff}.r{height:56.1px;padding:0 12px;border-bottom:1px solid #e3ebf5}.r u{color:#5b6675}.r i{color:#6d7a8a}.r.on{background:linear-gradient(#e4f0ff,#cde2fb);box-shadow:inset 4px 0 #2A7AE2}
.m{background:linear-gradient(#fbfdff,#dcebfb);border-bottom:1px solid #b5d0ee;padding:17px 28px 16px;color:#55677d;line-height:1.5}.m h1{font:24px/1.25 Tahoma;color:#1d4f94;margin-bottom:6px}.b{font-size:18px;line-height:1.55;padding:24px 28px}"""
C6 = (f'<style>{C6c}</style><div class="h">{LOGO}<div>{WHO}</div></div><div class="g"><div class="s"><span class="on">{ic("in")}Входящие 9</span><span>{ic("out")}Отправленные 3</span></div>'
      f'<div class="c">{rows(ic("mail", 26))}</div><div class="p"><div class="m"><h1>{LET}</h1>От кого: {FROM}<br>Кому: {ME}<br>21.09.2009</div><div class="b">{BODY}</div></div></div>')

P = {'C1': (A3_P, B1), 'C2': (C2, C2L), 'C3': (C3, C3L), 'C4': (C4, C4L), 'C5': (C5, C5L), 'C6': (C6, B1)}
if __name__ == '__main__':
    S = MEDIA.parent / 'Detective-game-BUNKER/.preview/web/mailbridge-style'; S.mkdir(parents=True, exist_ok=True)
    only = sys.argv[1:] or list(P)
    with sync_playwright() as pw:
        b = pw.chromium.launch(); pg = b.new_page(viewport={'width': PW, 'height': PH}, device_scale_factor=2)
        for n in only:
            for j, part in enumerate(('box', 'login')):
                pg.set_content('<!doctype html><meta charset="utf-8">' + P[n][j]); pg.wait_for_timeout(150); pg.screenshot(path=str(OUT / f'{n}_{part}.png'))
                print(n, part, pg.evaluate('[document.documentElement.scrollHeight,...[...document.querySelectorAll(".c,.p,.s,.r>div,.x")].filter(e=>e.scrollHeight>e.clientHeight+2||e.scrollWidth>e.clientWidth+2).map(e=>e.className+e.textContent.slice(0,20))]'))
        b.close()
    for n in only:
        for part, u in (('box', '/mail'), ('login', '')):
            in_pc(OUT / f'{n}_{part}.png', OUT, f'{n}_{part}', 'Mailbridge', 'mailbridge.net' + u)
            im = Image.open(OUT / f'PC_{n}_{part}.png').convert('RGB')
            ImageDraw.Draw(im).text((98, 80), n, font=ImageFont.truetype('arialbd.ttf', 72), fill='#fff', anchor='mm'); im.save(S / f'{n}_{part}.png')
