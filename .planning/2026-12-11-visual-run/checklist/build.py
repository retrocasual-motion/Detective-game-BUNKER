# -*- coding: utf-8 -*-
"""Собирает страницу-чеклист из списка ручной проверки и списка выборов отчёта прогона."""
import html
import io
import json
import re
import sys

REPO = sys.argv[1]
OUT = sys.argv[2]
HERE = sys.argv[3]

manual = io.open(REPO + '/game/docs/A272_MANUAL_CHECK.md', encoding='utf-8').read()
report = io.open(REPO + '/vscode-tasks/VISUAL_RUN_REPORT.md', encoding='utf-8').read()


def items(text):
    """Пункты «- [ ] …» с продолжениями строк."""
    out, cur = [], None
    for line in text.splitlines():
        if line.startswith('- [ ] '):
            cur = [line[6:].strip()]
            out.append(cur)
        elif cur is not None and line.startswith('  ') and line.strip():
            cur.append(line.strip())
        else:
            cur = None
    return [' '.join(x) for x in out]


def inline(s, keys=()):
    s = html.escape(s, quote=False)
    s = re.sub(r'`([^`]+)`', r'<code>\1</code>', s)
    s = re.sub(r'\*\*([^*]+)\*\*', r'<b>\1</b>', s)

    def refs(m):
        def one(k):
            w = k.group(0)
            return '<button type="button" class="ref" data-ref="%s">%s</button>' % (w, w) if w in keys else w
        return m.group(1) + re.sub(r'[A-Z][A-Z0-9]{1,3}', one, m.group(2))
    return re.sub(r'(вопрос[ыа]? )((?:[A-Z][A-Z0-9]{1,3})(?: и [A-Z][A-Z0-9]{1,3})*)', refs, s)


# ---- выборы из отчёта
sec = report[report.index('## Список для проверки автором'):]
blocks = re.split(r'^### ', sec, flags=re.M)[1:]

PATCH = {
    'RF-C': 'как RF-A, но колесо мыши над клавишами тоже меняет масштаб',
    'LL-C': 'ноутбук в руках закрыт, крышку открывают щелчком (вариант LO-B)',
    'SK-B': 'снять границу приближения для ноутбука',
    'SK-C': 'засчитывать по щелчку на наклейке',
    'VS-C': 'отдельной строкой под кадром (похоже на расшифровку, которую задание запрещает)',
}
TOP = [
    {'id': 'NS', 'main': True,
     'title': 'Номер на обложке служебной книжки совпадает с ответом дела (пароль архива проекта).',
     'opts': [('NS-A', 'фото обложки показано как есть, в коде игры числа нет'),
              ('NS-B', 'поменять номер на табличке на нейтральный (надпись нанесена кодом, новая генерация не нужна)'),
              ('NS-C', 'оставить намеренно')],
     'note': 'До решения тестерам эту обложку лучше не выдавать. Смотреть: VR-9.2.'},
    {'id': 'SV', 'main': True,
     'title': 'Сохранённая страница на ноутбуке выглядит настоящей страницей издания, с названием и адресом в шапке. '
              'Адрес стал заметнее: не слишком ли это подсказывает путь к сайту?',
     'opts': [('SV-A', 'открывается вкладкой браузера'), ('SV-B', 'открывается окном документа, как раньше')],
     'note': 'Смотреть: VR-11.9.'},
    {'id': 'SP', 'main': True,
     'title': 'На картинках листов 11, 30, 32, 51 есть названия, которых нет в тексте пакета («Сильвер-Ридж», «Блэквуд» в шапках).',
     'opts': [('SP-A', 'картинки показаны'), ('SP-B', 'не показывать, пока не сверены с пакетом')],
     'note': 'Смотреть: VR-6.3.'},
]


def parse_choice(text):
    m = re.match(r'\*\*([A-Z0-9]+)-([A-Z0-9]+)( \(главный\))?\*\*\s*(.*)$', text)
    if not m:
        return None
    pfx, cur, main, rest = m.group(1), m.group(1) + '-' + m.group(2), bool(m.group(3)), m.group(4)
    if '; иначе ' not in rest:
        return {'info': '%s — %s' % (cur, rest)}
    cur_text, alt = rest.split('; иначе ', 1)
    note = ''
    k = re.search(r'\. (На компьютере с видеокартой.*)$', alt)
    if k:
        note, alt = k.group(1), alt[:k.start()]
    marks = list(re.finditer(r'(?<![\w-])' + re.escape(pfx) + r'-[A-Z0-9]+\b', alt))
    opts = [(cur, cur_text.strip())]
    for i, mk in enumerate(marks):
        end = marks[i + 1].start() if i + 1 < len(marks) else len(alt)
        t = alt[mk.end():end].strip().lstrip('—').strip().rstrip(';,. ').strip()
        oid = mk.group(0)
        opts.append((oid, PATCH.get(oid, t)))
    for oid, t in opts:
        assert t, 'нет текста у ' + oid
    return {'id': pfx, 'cur': cur, 'main': main, 'opts': opts, 'note': note}


stage_choices = {}   # номер этапа -> {'done':…, 'choices':[…], 'infos':[…]}
for b in blocks:
    head, _, body = b.partition('\n')
    m = re.match(r'Этап (\d+)', head)
    if not m:
        continue
    n = 1 if m.group(1) == '0' else int(m.group(1))
    done = ''
    dm = re.search(r'^Сделано: (.*?)(?:\n\n|\n- \[)', body, flags=re.S | re.M)
    if dm:
        done = ' '.join(dm.group(1).split())
    ch, infos = [], []
    for it in items(body):
        if it.startswith('**VR-') or 'см. в начале списка' in it:
            continue
        c = parse_choice(it)
        assert c, it
        if 'info' in c:
            infos.append(c['info'])
        else:
            ch.append(c)
    stage_choices[n] = {'done': done, 'choices': ch, 'infos': infos}

_all = [c for s in stage_choices.values() for c in s['choices']]
for c in _all:  # две пары с одной меткой (ST-A/B и ST-C/D) — называем по действующему варианту
    if sum(1 for x in _all if x['id'] == c['id'] or x['cur'].rsplit('-', 1)[0] == c['id']) > 1:
        c['id'] = c['cur']
keys = {c['id'] for s in stage_choices.values() for c in s['choices']} | {c['id'] for c in TOP}

# ---- пункты ручной проверки
msec = manual[manual.index('## Прогон «вид игры»'):]
by_stage = {}
for it in items(msec):
    m = re.match(r'(VR-(\d+)\.(\d+))\s+(.*)$', it)
    assert m, it
    if m.group(1) == 'VR-14.4':
        continue  # «пройти список выборов» — это сама страница
    by_stage.setdefault(int(m.group(2)), []).append((m.group(1), m.group(4)))

TITLES = {
    1: ('Этапы 0–1', 'Этапы 0–1. Шрифты и заглушки'),
    2: ('Этап 2', 'Этап 2. Основа интерфейса'),
    3: ('Этап 3', 'Этап 3. Комната: кадры, места, камера'),
    4: ('Этап 4', 'Этап 4. Живые части комнаты'),
    5: ('Этап 5', 'Этап 5. Вещи в руках'),
    6: ('Этап 6', 'Этап 6. Стол: свет вещей, устройства, листы'),
    7: ('Этап 7', 'Этап 7. Папки дела'),
    8: ('Этап 8', 'Этап 8. Звонок без звука'),
    9: ('Этап 9', 'Этап 9. Блокнот — служебная книжка'),
    10: ('Этап 10', 'Этап 10. Экран компьютера следователя'),
    11: ('Этап 11', 'Этап 11. Экраны ноутбука 47'),
    12: ('Этап 12', 'Этап 12. Экраны телефона 48'),
    13: ('Этап 13', 'Этап 13. Экран камеры 24'),
    14: ('Этап 14', 'Этап 14. Сквозная проверка'),
    15: ('Правки 16.12', 'Правки автора после первого запуска (16.12)'),
}


def choice_json(c):
    return {'id': c['id'], 'main': c.get('main', False), 'title': inline(c['title']) if c.get('title') else '',
            'opts': [{'id': o, 'html': inline(t)} for o, t in c['opts']],
            'note': inline(c['note']) if c.get('note') else ''}


stages = [{'id': 'top', 'nav': 'Три находки', 'title': 'Сначала — три находки, они важнее остальных', 'done': '',
           'checks': [], 'choices': [choice_json(c) for c in TOP], 'infos': []}]
for n in range(1, 16):
    sc = stage_choices[n]
    stages.append({
        'id': 's%d' % n, 'nav': TITLES[n][0], 'title': TITLES[n][1],
        'done': inline('Сделано: ' + sc['done']) if sc['done'] else '',
        'checks': [{'id': i, 'html': inline(t, keys)} for i, t in by_stage[n]],
        'choices': [choice_json(c) for c in sc['choices']],
        'infos': [inline('Без выбора: ' + i) for i in sc['infos']],
    })

ids = [c['id'] for s in stages for c in s['checks'] + s['choices']]
assert len(ids) == len(set(ids)), [i for i in ids if ids.count(i) > 1]
for i in ids:
    assert re.fullmatch(r'[A-Za-z0-9_.\-]+', i), i

data = json.dumps({'stages': stages}, ensure_ascii=False).replace('<', '\\u003c')
tpl = io.open(HERE + '/template.html', encoding='utf-8').read()
assert tpl.count('/*DATA*/') == 1
io.open(OUT, 'w', encoding='utf-8', newline='\n').write(tpl.replace('/*DATA*/', data))

nc = sum(len(s['checks']) for s in stages)
np_ = sum(len(s['choices']) for s in stages)
print('пунктов', nc, 'выборов', np_)
for s in stages:
    print('==', s['title'], len(s['checks']), len(s['choices']), s['infos'])
    for c in s['choices']:
        print('  ', c['id'], '|', ' || '.join(o['id'] + ': ' + re.sub('<[^>]+>', '', o['html']) for o in c['opts']), '|', c['note'][:60])
