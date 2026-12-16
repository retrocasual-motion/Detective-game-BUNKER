"""Почта Эммы (L453): тексты 12 писем и их кадры в принятом виде C6. Запуск: python -X utf8 letters.py [номера]
Три письма (sarah, reC, bounce) приняты автором 16.12 дословно; остальные девять — черновик, ждут «да».
Кадры — bunker-media/design_ui/web/mailbridge/L_*.png, показ — .preview/web/mailbridge-letters (вне git)."""
import sys
from playwright.sync_api import sync_playwright
from pages import LOGO, M, ME, MEDIA, OUT, PH, PW, in_pc
from styles import C6c, WHO, ic
MB, BK, SW = 'Mailbridge', 'Книжный дом «Пейдж»', 'sarah.whitby@mailbridge.net'
# ключ: (папка, кто, тема, дата, время, абзацы)
L = {
 'news': ('in', MB, 'Новости Mailbridge', '10.11.2009', '09:00', ['Здравствуйте!', 'У почты новый вид: папки, список писем и само письмо теперь на одном экране. Все ваши письма на месте.', 'Mailbridge']),
 'bounce': ('in', MB, 'Письмо не доставлено', '29.10.2009', '18:07', ['Письмо не доставлено. Адрес j.mercer@octon-labs.net не существует.']),
 'C': ('in', M, 'C', '12.10.2009', '13:30', ['По этапу C пришли дни 1–11, exp_000262. Ждём полностью.', 'Остаток — после досье.']),
 'B': ('in', M, 'B', '08.10.2009', '14:05', ['Этап B получен, exp_000247. Нежелательных явлений нет.', 'Без досье на вещество от этих таблиц мало толку. Где оно лежит?']),
 'A': ('in', M, 'A', '04.10.2009', '14:40', ['Этап A получен, exp_000231. Нежелательное явление одно, нас это устраивает.', 'Первая часть — сегодня.']),
 'book': ('in', BK, 'Ваш заказ отправлен', '26.09.2009', '07:12', ['Здравствуйте!', 'Заказ № 55120 передан в доставку. В посылке две книги:', 'Дж. Хэрриот. О всех созданиях — больших и малых<br>Р. Хант, М. Сур. Старый дом: уход и ремонт', 'Спасибо, что покупаете у нас.']),
 'sarah': ('in', SW, 'Месяц без связи??', '21.09.2009', '20:46', ['Ты серьёзно? Месяц в подвале без телефона — и выкупишь старый дом? Я видела, сколько за него просят. Там что, столько платят??', 'Позвони мне, как только выйдешь. Целую.', 'С.']),
 'terms': ('in', M, 'Условия', '28.08.2009', '16:20', ['Эмма, как договорились: вы присылаете данные трёх этапов — A (2008), B (весна) и C (октябрь). Платим за каждый, остаток — после досье на вещество.', 'Отправляйте с объекта обычной выгрузкой, ваш офис наш адрес уже внёс в список.', 'Для C нужен один участник с ограниченным английским, при нём переводчик. Нам важно, что он станет делать, пока ему не перевели. За него платим отдельно.', 'Дж. Мерсер']),
 'hello': ('in', MB, 'Добро пожаловать', '22.08.2009', '21:34', ['Здравствуйте!', f'Ваш ящик {ME} создан. Если забудете пароль, мы зададим контрольный вопрос, который вы выбрали.', 'Mailbridge']),
 'reC': ('out', M, 'Re: C', '29.10.2009', '18:06', ['Связь была закрыта, теперь я на месте. Досье будет на этой неделе.', 'Э.']),
 'reB': ('out', M, 'Re: B', '09.10.2009', '13:35', ['Досье — в архиве проекта VL-31, владелец — Р. Боюсь, быстро не получится: архив заперт номером активной партии. Какая из них активная, координатору не сообщают. Партии — у медика.', 'Э.']),
 'reT': ('out', M, 'Re: Условия', '30.08.2009', '22:15', ['Условия подходят. Такой участник будет: анкеты набора всё равно идут через координатора.', 'Заезд — первого октября. Первая отправка — на той же неделе.', 'Э.']),
}
nb = lambda s: __import__('re').sub(r'(?<![А-Яа-яё])([А-Яа-яё]{1,2}) ', r'\1&nbsp;', s).replace(' —', '&nbsp;—')


def page(k):
    box, who, subj, d, t, body = L[k]
    ks = [x for x in L if L[x][0] == box]
    tabs = ''.join(f'<span{" class=on" if b == box else ""}>{ic(b)}{n}</span>' for b, n in (('in', 'Входящие 9'), ('out', 'Отправленные 3')))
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
