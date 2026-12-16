"""Почта Mailbridge (L249, L453): варианты вида внутри ОС следователя. Запуск: python -X utf8 pages.py
Проба вида, не чистовик. Письмо подруги — принятый текст 16.12 дословно; у остальных писем только отправитель,
тема и дата из пакета и L453_EMMA_MAIL_HANDOFF.md. Картинки — bunker-media/design_ui/web/mailbridge (вне git)."""
import pathlib, sys
from playwright.sync_api import sync_playwright
sys.path.insert(0, str(pathlib.Path(__file__).parents[1]))
from pcframe import in_pc, MEDIA, PW, PH  # noqa: E402
OUT = MEDIA / 'design_ui/web/mailbridge'; OUT.mkdir(parents=True, exist_ok=True)
ME = 'e.pierce.uk@mailbridge.net'
M = 'j.mercer@octon-labs.net'
INBOX = [('Mailbridge', 'Новости Mailbridge', '10.11.2009'), ('Mailbridge', 'Письмо не доставлено', '29.10.2009'),
         (M, 'C', '12.10.2009'), (M, 'B', '08.10.2009'), (M, 'A', '04.10.2009'),
         ('Книжный дом «Пейдж»', 'Ваш заказ отправлен', '26.09.2009'),
         ('sarah.whitby@mailbridge.net', 'Месяц без связи??', '21.09.2009'),
         (M, 'Условия', '28.08.2009'), ('Mailbridge', 'Добро пожаловать', '22.08.2009')]
SEL = 6
BODY = ('<p>Ты серьёзно? Месяц в подвале без телефона — и&nbsp;выкупишь старый дом? Я&nbsp;видела, сколько за&nbsp;него просят. '
        'Там что, столько платят??</p><p>Позвони мне, как только выйдешь. Целую.</p><p>С.</p>')
LOGO = '<span class="lg"><b>mail</b>bridge</span>'
CSS = f"""*{{box-sizing:border-box;margin:0}}body{{width:{PW}px;height:{PH}px;overflow:hidden;background:#fff;font:16px/1.4 Tahoma,sans-serif;color:#2b2f36}}
.lg{{font:30px/1 Tahoma,sans-serif;color:#666;letter-spacing:-.02em}}.lg b{{color:#2A7AE2}}a{{color:#1a5fb8;text-decoration:underline}}
table{{border-collapse:collapse;width:100%;table-layout:fixed}}td,th{{text-align:left;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}}th{{font-weight:normal}}p{{margin:0 0 .8em}}"""


def rows(h, pad, sel=None, subj='a'):
    return ''.join(f'<tr class="{"on" if i == sel else ""}" style="height:{h}px"><td style="padding-left:{pad}px">{f}</td><td><{subj}>{s}</{subj}></td><td>{d}</td></tr>'
                   for i, (f, s, d) in enumerate(INBOX))


# ── A1: список страницей, письмо отдельной страницей (Yahoo, SquirrelMail) ──
A1 = CSS + """.h{height:66px;display:flex;align-items:center;padding:0 26px}.h div{margin-left:auto}
.t{height:42px;display:flex;align-items:flex-end;gap:4px;padding:0 26px;background:linear-gradient(#5aa2f2,#2A7AE2 60%,#2470d2)}
.t span{padding:8px 20px 9px;border-radius:6px 6px 0 0;color:#fff;background:rgba(255,255,255,.18)}.t .on{background:#fff;color:#1d4f94;font-weight:bold}
th{height:36px;color:#5b6675;border-bottom:1px solid #c9d8ea;background:linear-gradient(#f8fbff,#e9f1fb)}td{border-bottom:1px solid #e6ecf4}
.l{padding:22px 34px}.l h1{font:24px/1.2 Tahoma;margin:20px 0 10px}.m{color:#5b6675;border-bottom:1px solid #c9d8ea;padding-bottom:14px;margin-bottom:20px;line-height:1.6}.m b{color:#2b2f36;font-weight:normal}.b{font-size:18px;line-height:1.55;max-width:760px}"""
a1h = f'<div class="h">{LOGO}<div>{ME} &nbsp;·&nbsp; <a>Выйти</a></div></div><div class="t"><span class="on">Входящие (9)</span><span>Отправленные (3)</span></div>'
A1_LIST = f'<style>{A1}</style>{a1h}<table><colgroup><col width="400"><col><col width="150"></colgroup><tr><th style="padding-left:34px">От кого</th><th>Тема</th><th>Дата ▼</th></tr>{rows(42, 34)}</table>'
A1_LET = (f'<style>{A1}</style>{a1h}<div class="l"><a>‹ Ко всем письмам</a><h1>Месяц без связи??</h1>'
          f'<div class="m">От кого: <b>sarah.whitby@mailbridge.net</b><br>Кому: <b>{ME}</b><br>Дата: <b>21.09.2009</b></div><div class="b">{BODY}</div></div>')

# ── A2: папки слева, список сверху, письмо снизу (Hushmail, Yahoo 2007) ──
A2 = CSS + """.h{height:52px;display:flex;align-items:center;padding:0 18px;background:linear-gradient(#fff,#e4eefb);border-bottom:1px solid #9fbde2}.h div{margin-left:auto}
.g{display:grid;grid-template-columns:196px 1fr;height:513px}.s{background:#e3edf9;border-right:1px solid #9fbde2;padding:12px 0}
.s span{display:block;padding:8px 18px}.s .on{background:#2A7AE2;color:#fff}
th{height:28px;background:linear-gradient(#3c86e4,#1f62b8);color:#fff}td{border-bottom:1px solid #edf2f8}tr.on td{background:#cfe2fa}
.p{border-top:4px solid #c3d8f1;padding:12px 18px}.p h1{font:bold 18px/1.2 Tahoma}.m{color:#5b6675;margin:4px 0 12px;padding-bottom:9px;border-bottom:1px solid #d3e0f0}.b{font-size:17px}.b p{margin-bottom:.45em}"""
A2_P = (f'<style>{A2}</style><div class="h">{LOGO}<div>{ME} &nbsp;·&nbsp; <a>Выйти</a></div></div><div class="g"><div class="s"><span class="on">Входящие (9)</span><span>Отправленные (3)</span></div>'
        f'<div><table><colgroup><col width="350"><col><col width="126"></colgroup><tr><th style="padding-left:18px">От кого</th><th>Тема</th><th>Дата ▼</th></tr>{rows(28, 18, SEL, "span")}</table>'
        f'<div class="p"><h1>Месяц без связи??</h1><div class="m">sarah.whitby@mailbridge.net, 21.09.2009</div><div class="b">{BODY}</div></div></div></div>')

# ── A3: папки, узкий список, письмо справа (Hotmail, ноябрь 2008) ──
A3 = CSS + """.h{height:60px;display:flex;align-items:center;padding:0 22px;background:linear-gradient(90deg,#fff 20%,#d9ebff 62%,#a9d0fb)}.h div{margin-left:auto}
.g{display:grid;grid-template-columns:170px 342px 1fr;height:505px}.s{padding:16px 0 0 10px}.s span{display:block;padding:8px 12px;border-radius:5px 0 0 5px;color:#1a5fb8}.s .on{background:#dcebfd;color:#153f78;font-weight:bold}
.c{border:solid #c8d9ec;border-width:0 1px;background:#fbfdff}.r{height:56px;padding:7px 14px;border-bottom:1px solid #e3ebf5;position:relative;white-space:nowrap;overflow:hidden}.r i{position:absolute;right:12px;top:32px;font-style:normal;color:#7b8796;font-size:15px}
.r span{display:block}.r u{text-decoration:none;color:#5b6675;display:block}.r.on{background:linear-gradient(#e4f0ff,#cde2fb);box-shadow:inset 4px 0 #2A7AE2}
.p{padding:22px 30px}.p h1{font:24px/1.2 Tahoma;color:#1d4f94}.m{color:#5b6675;margin:10px 0 18px;padding-bottom:14px;border-bottom:1px solid #d3e0f0;line-height:1.55}.b{font-size:18px;line-height:1.55}"""
A3_P = (f'<style>{A3}</style><div class="h">{LOGO}<div>{ME} &nbsp;·&nbsp; <a>Выйти</a></div></div><div class="g"><div class="s"><span class="on">Входящие 9</span><span>Отправленные 3</span></div><div class="c">'
        + ''.join(f'<div class="r{" on" if i == SEL else ""}"><span>{f}</span><u>{s}</u><i>{d[:5]}</i></div>' for i, (f, s, d) in enumerate(INBOX))
        + f'</div><div class="p"><h1>Месяц без связи??</h1><div class="m">От кого: sarah.whitby@mailbridge.net<br>Кому: {ME}<br>21.09.2009</div><div class="b">{BODY}</div></div></div>')

# ── вход и «Забыли пароль?» ──
# висячий мост: пилоны на 268 и 804, трос провисает к полотну, подвески от троса до полотна
def cable(x):
    d = (x - 536) / 268 if 268 <= x <= 804 else (268 - x) / 268 if x < 268 else (x - 804) / 268
    return 30 + 112 * ((1 - d * d) if 268 <= x <= 804 else min(1, d) ** .8)


BR = ('<svg viewBox="0 0 1072 190" width="1072" height="190" style="position:absolute;left:0;bottom:0" fill="none" stroke="#9cc6f6" stroke-width="3">'
      + '<path d="M' + 'L'.join(f'{x} {cable(x):.1f}' for x in range(0, 1073, 4)) + '"/>'
      + ''.join(f'<path d="M{x} {cable(x):.0f}V152" stroke-width="1"/>' for x in range(16, 1072, 18) if cable(x) < 148)
      + '<path d="M0 152H1072" stroke-width="5"/>' + ''.join(f'<path d="M{x - 7} 190V26M{x + 7} 190V26M{x - 7} 60H{x + 7}M{x - 7} 104H{x + 7}" stroke-width="4"/>' for x in (268, 804)) + '</svg>')
B = CSS + """body{position:relative;background:linear-gradient(#fff 0,#f3f9ff 45%,#d3e8ff)}.lg{font-size:46px}
.w{position:absolute;left:92px;top:118px;width:420px}.w p{margin:18px 0 0;font-size:20px;line-height:1.45;color:#4a5566}
.x{position:absolute;right:92px;top:62px;width:390px;background:#fff;border:1px solid #a9c8ec;border-radius:8px;box-shadow:0 3px 12px rgba(40,90,150,.18);overflow:hidden}
.x h1{font:bold 18px/1 Tahoma;color:#fff;padding:13px 22px;background:linear-gradient(#5aa2f2,#2A7AE2 60%,#2470d2)}.x form{padding:20px 22px 22px}
label{display:block;margin-bottom:14px;color:#4a5566}.i{display:block;height:36px;line-height:34px;margin-top:5px;border:1px solid #8fa9c8;padding:0 10px;background:#fff;color:#2b2f36;font-size:17px;box-shadow:inset 0 1px 3px rgba(0,0,0,.12)}
.q{font-size:20px;color:#2b2f36;margin:2px 0 14px}.f{display:flex;align-items:center;justify-content:space-between;margin-top:20px}.k{padding:9px 26px;border:1px solid #1d5cae;border-radius:5px;color:#fff;font-weight:bold;background:linear-gradient(#5aa2f2,#2A7AE2 55%,#2470d2)}"""
left = f'<div class="w">{LOGO}<p>Бесплатная почта.<br>Ваш ящик — имя@mailbridge.net.</p></div>'
B1 = f'<style>{B}</style>{BR}{left}<div class="x"><h1>Вход в почту</h1><form><label>Адрес ящика<span class="i">{ME}</span></label><label>Пароль<span class="i">&nbsp;</span></label><div class="f"><span class="k">Войти</span><a>Забыли пароль?</a></div></form></div>'
B2 = f'<style>{B}</style>{BR}{left}<div class="x"><h1>Восстановление доступа</h1><form><label>{ME}</label><div>Контрольный вопрос:</div><div class="q">Кличка вашей первой собаки?</div><label>Ваш ответ<span class="i">&nbsp;</span></label><div class="f"><span class="k">Продолжить</span><a>Вернуться ко входу</a></div></form></div>'

PAGES = {'B1_login': (B1, '/'), 'B2_question': (B2, '/vosstanovlenie'), 'A1_list': (A1_LIST, '/mail'), 'A1_letter': (A1_LET, '/mail/7'), 'A2': (A2_P, '/mail'), 'A3': (A3_P, '/mail')}
if __name__ == '__main__':
    only = sys.argv[1:] or PAGES
    with sync_playwright() as pw:
        b = pw.chromium.launch(); pg = b.new_page(viewport={'width': PW, 'height': PH}, device_scale_factor=2)
        for n in only:
            pg.set_content('<!doctype html><meta charset="utf-8">' + PAGES[n][0]); pg.wait_for_timeout(150); pg.screenshot(path=str(OUT / f'{n}.png'))
            print(n, pg.evaluate('[document.documentElement.scrollWidth,document.documentElement.scrollHeight]'))
        b.close()
    for n in only:
        in_pc(OUT / f'{n}.png', OUT, n, 'Mailbridge', 'mailbridge.net' + PAGES[n][1].rstrip('/'))
    # показ автору: метка в тёмном углу кадра, сам экран не закрыт
    from PIL import Image, ImageDraw, ImageFont
    S = MEDIA.parent / 'Detective-game-BUNKER/.preview/web/mailbridge'; S.mkdir(parents=True, exist_ok=True)
    for n, l in (('B1_login', '1'), ('B2_question', '2'), ('A1_list', 'A1'), ('A1_letter', 'A1'), ('A2', 'A2'), ('A3', 'A3')):
        im = Image.open(OUT / f'PC_{n}.png').convert('RGB')
        ImageDraw.Draw(im).text((98, 80), l, font=ImageFont.truetype('arialbd.ttf', 72), fill='#fff', anchor='mm'); im.save(S / f'{n}.png')
