"""Почта Эммы (L453): тексты шести писем и их кадры в принятом виде C6. Запуск: python -X utf8 letters.py [номера]
Письма sarah, bounce приняты автором 16.12 дословно; terms, AB, reAB, last ждут «да».
Кадры — bunker-media/design_ui/web/mailbridge/L_*.png, показ — .preview/web/mailbridge-letters (вне git)."""
import sys
from playwright.sync_api import sync_playwright
from pages import LOGO, M, ME, MEDIA, OUT, PH, PW, in_pc
from styles import C6c, WHO, ic
MB, SW = 'Mailbridge', 'sarah.whitby@mailbridge.net'
R0 = 'Причина в таблицах не указана. Боюсь, без досье не ответить.'
R1 = 'Досье — в архиве проекта VL-31, владелец — Р. '
# ответ Эммы под каждый вариант пароля архива (claude/proposals/2026-12-16_archive-password.md); выбирает автор
RE = {
 'P1': [R0, R1 + 'Архив заперт номером активной партии. Партий две, но о неверном пароле хранилище сообщает владельцу, угадывать не стоит. Какая из них активная, выясню у медика.', 'Э.'],
 'P2': [R0, R1 + 'Архив заперт номером медицинского листа A-24. Лист — в кабинете руководителя, координатору туда входа нет. Потребуется время.', 'Э.'],
 'P3': [R0, R1 + 'Архив заперт датой. День основания компании не подошёл.', 'Э.'],
}
# ключ: (папка, кто, тема, дата, время, абзацы). Короткий набор по словам автора 16.12: без фона и без просьбы об участнике
L = {
 'bounce': ('in', MB, 'Письмо не доставлено', '29.10.2009', '18:07', ['Письмо не доставлено. Адрес j.mercer@octon-labs.net не существует.']),
 'AB': ('in', M, 'Этапы A и B', '08.10.2009', '14:05', ['Оба этапа получены. Первая часть — сегодня.', 'Вопрос по этапу A: участник A-24, пятнадцатый день. Это от вещества? Если да, нам такое не нужно. По таблицам не понять. Пришлите досье, тогда и остаток. Где оно лежит?']),
 'sarah': ('in', SW, 'Месяц без связи??', '21.09.2009', '20:46', ['Ты серьёзно? Месяц в подвале без телефона — и выкупишь старый дом? Я видела, сколько за него просят. Там что, столько платят??', 'Позвони мне, как только выйдешь. Целую.', 'С.']),
 'terms': ('in', M, 'Условия', '28.08.2009', '16:20', ['Эмма, как договорились: вы присылаете нам данные программы — этап A (2008), этап B (весна) и этап C, который начнётся в октябре. И досье на вещество.', 'Платим частями, остаток — после досье.', 'Отправляйте прямо с объекта. Наш адрес у вашего офиса есть, мы там среди поставщиков.', 'Дж. Мерсер']),
 'last': ('out', M, 'Досье', '29.10.2009', '18:06', ['Связи не было две недели, теперь я на месте. В газетах пишут про следствие. О вас на опросе не спрашивали.', 'Досье будет на этой неделе.', 'Э.']),
 'reAB': ('out', M, 'Re: Этапы A и B', '09.10.2009', '13:35', RE['P2']),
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
