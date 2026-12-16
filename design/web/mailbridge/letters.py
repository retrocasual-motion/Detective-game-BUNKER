"""Почта Эммы (L453): тексты шести писем и их кадры в принятом виде C6. Запуск: python -X utf8 letters.py [номера]
Письма sarah, bounce приняты автором 16.12 дословно; terms, AB, reAB, last ждут «да».
Кадры — bunker-media/design_ui/web/mailbridge/L_*.png, показ — .preview/web/mailbridge-letters (вне git)."""
import sys
from playwright.sync_api import sync_playwright
from pages import LOGO, M, ME, MEDIA, OUT, PH, PW, in_pc
from styles import C6c, WHO, ic
MB, SW = 'Mailbridge', 'sarah.whitby@mailbridge.net'
# ключ: (папка, кто, тема, дата, время, абзацы). Короткий набор по словам автора 16.12: без фона и без просьбы об участнике
L = {
 'bounce': ('in', MB, 'Письмо не доставлено', '29.10.2009', '18:07', ['Письмо не доставлено. Адрес j.mercer@octon-labs.net не существует.']),
 'AB': ('in', M, 'Этапы A и B', '08.10.2009', '14:05', ['Эмма, данные этапов A и B получены, спасибо. Первая часть оплачена сегодня.', 'По этапу A один вопрос. Участник A-24 выбыл на пятнадцатый день, причина не указана. Есть ли основания связывать это с веществом?', 'Без досье оценить не можем. Сообщите, пожалуйста, когда его ждать.', 'Дж. Мерсер']),
 'sarah': ('in', SW, 'Месяц без связи??', '21.09.2009', '20:46', ['Ты серьёзно? Месяц в подвале без телефона — и выкупишь старый дом? Я видела, сколько за него просят. Там что, столько платят??', 'Позвони мне, как только выйдешь. Целую.', 'С.']),
 'terms': ('in', M, 'Условия', '28.08.2009', '16:20', ['Эмма, подтверждаю условия.', 'От вас — данные программы: этап A (2008), этап B (весна 2009) и этап C, который начнётся в октябре, а также досье на вещество. От нас — оплата частями, остаток после досье.', 'Отправлять можно прямо с объекта: наш адрес у вашего офиса есть, мы проходим как поставщик.', 'Дж. Мерсер']),
 'last': ('out', M, 'Досье', '29.10.2009', '18:06', ['Связи не было две недели, теперь я на месте. О следствии вы, вероятно, читали. О вас на опросе не спрашивали.', 'По досье понадобится ещё время. Договорённость в силе?', 'Э.']),
 'reAB': ('out', M, 'Re: Этапы A и B', '09.10.2009', '13:35', ['Причина в таблицах не указана. Боюсь, без досье не ответить.', 'Досье — в архиве проекта VL-31. Владелец — Р., пароль знает только он. Потребуется время.', 'Э.']),
}
N = {b: sum(v[0] == b for v in L.values()) for b in ('in', 'out')}
nb = lambda s: __import__('re').sub(r'(?<![А-Яа-яё])([А-Яа-яё]{1,2}) ', r'\1&nbsp;', s).replace(' —', '&nbsp;—')


def page(k):
    box, who, subj, d, t, body = L[k]
    ks = [x for x in L if L[x][0] == box]
    tabs = ''.join(f'<span{" class=on" if b == box else ""}>{ic(b)}{n}</span>' for b, n in (('in', f'Входящие {N["in"]}'), ('out', f'Отправленные {N["out"]}')))
    lst = ''.join(f'<div class="r{" on" if x == k else ""}">{ic("mail", 26)}<div><span>{L[x][1]}</span><u>{L[x][2]}</u></div><i>{L[x][3][:5]}</i></div>' for x in ks)
    fr, to = (who, ME) if box == 'in' else (ME, who)
    return (f'<style>{C6c}.b{{padding-bottom:0}}.b p:last-child{{margin:0}}</style><div class="h">{LOGO}<div>{WHO}</div></div><div class="g"><div class="s">{tabs}</div><div class="c">{lst}</div>'
            f'<div class="p"><div class="m"><h1>{subj}</h1>От кого: {fr}<br>Кому: {to}<br>{d}, {t}</div><div class="b">{"".join(f"<p>{nb(p)}</p>" for p in body)}</div></div></div>')


if __name__ == '__main__':
    ks = sys.argv[1:] or list(L)
    with sync_playwright() as pw:
        b = pw.chromium.launch(); pg = b.new_page(viewport={'width': PW, 'height': PH}, device_scale_factor=2)
        for k in ks:
            pg.set_content('<!doctype html><meta charset="utf-8">' + page(k)); pg.wait_for_timeout(150); pg.screenshot(path=str(OUT / f'L_{k}.png'))
            print(k, pg.evaluate('(()=>{const b=document.querySelector(".b").getBoundingClientRect();return [document.documentElement.scrollHeight,Math.round(b.bottom),document.documentElement.scrollWidth]})()'))
        b.close()
    for k in ks:
        in_pc(OUT / f'L_{k}.png', OUT, f'L_{k}', 'Mailbridge', 'mailbridge.net/mail')
