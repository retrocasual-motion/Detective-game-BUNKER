# test_controls.py — проверка подвижных частей стойки радиопоста 50 на странице пробы (headless Chrome, Playwright).
# Запуск: python tools/test_controls.py http://127.0.0.1:8750/ shots        (на Windows — с PYTHONUTF8=1)
# Заодно снимает кадры движения (переключатель, антенна, клавиша, ручка) — смотреть глазами до сдачи.
import sys, os
from playwright.sync_api import sync_playwright
base, out = sys.argv[1], sys.argv[2]; os.makedirs(out, exist_ok=True)
PT = '''([name, off]) => { const o = window.__phone.getObjectByName(name); o.updateWorldMatrix(true, false);
  const p = o.localToWorld(new o.position.constructor(off[0], off[1], off[2])).project(window.__camera);
  const r = document.getElementById('view').getBoundingClientRect(); return [r.left + (p.x + 1) / 2 * r.width, r.top + (1 - p.y) / 2 * r.height]; }'''
with sync_playwright() as p:
    b = p.chromium.launch(args=['--use-angle=d3d11', '--enable-gpu', '--ignore-gpu-blocklist'])
    pg = b.new_page(viewport={'width': 1280, 'height': 800}); msgs = []
    pg.on('console', lambda m: msgs.append(m.text) if m.type in ('error', 'warning') else None); pg.on('pageerror', lambda e: msgs.append('ERR ' + str(e)))
    U = lambda expr: pg.evaluate('window.__phone.userData.' + expr)
    rp = lambda: pg.evaluate('window.__rp()')
    quat = lambda: pg.evaluate('window.__st.q.toArray()')
    turned = lambda a, c: any(abs(x - y) > 1e-3 for x, y in zip(a, c))
    at = lambda name, off: pg.evaluate(PT, [name, list(off)])
    part = lambda xy: pg.evaluate('([x,y])=>window.__partAt({clientX:x, clientY:y})', list(xy))
    bad = 0
    def say(ok, text):
        global bad
        bad += 0 if ok else 1; print(('ok  ' if ok else 'ПЛОХО ') + text)
    def go(view):
        pg.goto(base + 'index.html#view=' + view); pg.reload(); pg.wait_for_function('window.__ready===true'); pg.wait_for_timeout(900)
    def arc(name, off, deg, steps=12, rad=46):
        # обвести указателем дугу вокруг центра детали: deg > 0 — по часовой стрелке (на экране)
        import math
        c = at(name, off); a0 = -math.pi / 2; pg.mouse.move(c[0] + rad * math.cos(a0), c[1] + rad * math.sin(a0)); pg.mouse.down()
        for i in range(1, steps + 1):
            a = a0 + math.radians(deg) * i / steps; pg.mouse.move(c[0] + rad * math.cos(a), c[1] + rad * math.sin(a))
        pg.wait_for_timeout(150)
    def click(xy, hold=250):
        pg.mouse.move(*xy); pg.mouse.down(); pg.wait_for_timeout(hold); pg.mouse.up(); pg.wait_for_timeout(350)

    go('rec')
    r0 = rp(); say(r0['mode'] == 'search' and abs(r0['tune'] - 0.38) < 1e-6 and r0['ant'] and r0['power'], f'как при изъятии: режим {r0["mode"]}, стрелка {r0["tune"]}, антенна выдвинута, питание есть')
    # клавиши регистратора
    xy = at('btn_play', (0, 0, 0.005)); h = part(xy); pg.mouse.move(*xy); pg.mouse.down(); pg.wait_for_timeout(300); d = round(U("keyDepth('btn_play')"), 2); pg.mouse.up(); pg.wait_for_timeout(1300); r1 = rp()
    say(h == 'btn_play' and d == 1 and round(U("keyDepth('btn_play')"), 2) == 0 and r1['playing'] and r1['pos'] > r0['pos'] + 0.8, f'пуск: луч попал в {h} | держим {d} | запись идёт: {round(r1["pos"] - r0["pos"], 1)} с')
    click(at('btn_play', (0, 0, 0.005))); r2 = rp(); say(not r2['playing'], 'пуск ещё раз: запись стоит')
    click(at('btn_next', (0, 0, 0.005))); r3 = rp(); say(r3['pos'] > r2['pos'], f'к следующему звуку: {round(r2["pos"])} → {round(r3["pos"])} с')
    click(at('btn_prev', (0, 0, 0.005))); r4 = rp(); say(r4['pos'] < r3['pos'], f'к предыдущему звуку: {round(r3["pos"])} → {round(r4["pos"])} с')
    click(at('btn_mark', (0, 0, 0.005))); r5 = rp(); say(r5['marks'] == 1, f'метка: меток {r5["marks"]}')
    # колесо масштаба: обводим по кругу — оно идёт за указателем, шкала крупнее, вещь не вращается
    q0 = quat(); v0 = rp()['view']; j0 = rp()['jog']; arc('jog', (0, 0, 0.016), 120); pg.screenshot(path=f'{out}/k_jog.png'); pg.mouse.up(); pg.wait_for_timeout(300); r6 = rp()
    say(abs((r6['jog'] - j0) - 2.094) < 0.12 and (r6['view'][1] - r6['view'][0]) < (v0[1] - v0[0]) * 0.6 and not turned(q0, quat()), f'колесо: обвели 120° по часовой — повернулось на {round((r6["jog"] - j0) * 57.3)}° | отрезок на экране {round((v0[1] - v0[0]) / 60)} → {round((r6["view"][1] - r6["view"][0]) / 60)} мин | вещь не повернулась')
    arc('jog', (0, 0, 0.016), -120); pg.mouse.up(); pg.wait_for_timeout(200); say(abs(rp()['jog'] - j0) < 0.12, f'колесо обратно на 120°: вернулось ({round((rp()["jog"] - j0) * 57.3)}°)')
    # приёмник: ручку настройки обводим по кругу — она идёт за указателем и ведёт стрелку, вещь не вращается
    go('rx')
    q0 = quat(); x0 = pg.evaluate("window.__phone.getObjectByName('pointer').position.x"); k0 = pg.evaluate("window.__phone.getObjectByName('knob_tune').rotation.z")
    arc('knob_tune', (0, 0, 0.03), 180, 16, 60); pg.screenshot(path=f'{out}/k_knob.png'); pg.mouse.up(); pg.wait_for_timeout(300); r7 = rp()
    x1 = pg.evaluate("window.__phone.getObjectByName('pointer').position.x"); k1 = pg.evaluate("window.__phone.getObjectByName('knob_tune').rotation.z")
    say(abs((k0 - k1) - 3.1416) < 0.15 and abs(r7['tune'] - 0.466) < 0.01 and x1 > x0 + 0.02 and not turned(q0, quat()), f'ручка настройки: обвели 180° по часовой — повернулась на {round((k0 - k1) * 57.3)}° | стрелка 0.38 → {round(r7["tune"], 3)} (на {round((x1 - x0) * 1000)} мм) | вещь не повернулась')
    arc('knob_tune', (0, 0, 0.03), -360 * 4, 96, 60); pg.mouse.up(); pg.wait_for_timeout(200); say(abs(rp()['tune'] - 0.10) < 1e-6, f'четыре оборота против часовой: стрелка {round(rp()["tune"], 2)} (упор — край делений 0.10)')
    # переключатель: щелчок — режим меняется, рычажок перекидывается за ~0,1 с
    xy = at('sw_mode', (0, 0, 0.012)); h = part(xy); t0 = round(U('modeT()'), 2); pg.mouse.move(*xy); pg.screenshot(path=f'{out}/f_sw_00.png'); pg.mouse.down(); pg.mouse.up(); seq = []
    for i in range(1, 5): pg.wait_for_timeout(25); seq.append(round(U('modeT()'), 2)); pg.screenshot(path=f'{out}/f_sw_{i:02d}.png')
    pg.wait_for_timeout(300); r8 = rp(); say(h == 'sw_mode' and r8['mode'] == 'manual' and round(U('modeT()'), 2) == 0, f'переключатель: луч попал в {h} | режим {r8["mode"]} | ход рычажка по кадрам {t0} → {seq} → {round(U("modeT()"), 2)}')
    # ведение с пустого места панели — поворот вещи, ничего не срабатывает
    q0 = quat(); xy = at('receiver_front', (0.03, -0.085, 0.001)); h = part(xy); pg.mouse.move(*xy); pg.mouse.down(); pg.mouse.move(xy[0] + 70, xy[1] + 10, steps=6); pg.mouse.up(); pg.wait_for_timeout(500)
    say(h is None and turned(q0, quat()) and rp()['mode'] == 'manual', f'ведение с пустой панели: часть {h} | вещь повернулась | режим не изменился')
    # антенна: нажали — складывается (кадры), нажали — выдвигается
    go('antenna')
    xy = at('antenna_sec0', (0, 0.04, 0)); h = part(xy); pg.mouse.move(*xy); pg.screenshot(path=f'{out}/f_ant_00.png'); pg.mouse.down(); pg.mouse.up(); seq = []
    for i in range(1, 7): pg.wait_for_timeout(110); seq.append(round(U('antennaT()'), 2)); pg.screenshot(path=f'{out}/f_ant_{i:02d}.png')
    pg.wait_for_timeout(500); say(h == 'antenna' and not rp()['ant'] and round(U('antennaT()'), 2) == 0, f'антенна: луч попал в {h} | сложена | ход по кадрам 1 → {seq} → {round(U("antennaT()"), 2)}')
    xy = at('antenna_sec0', (0, 0.03, 0)); click(xy, 80); pg.wait_for_timeout(900); say(rp()['ant'] and round(U('antennaT()'), 2) == 1, 'антенна: нажали ещё раз — выдвинута')
    # питание: лампочка, прибор, экран
    go('psu'); pg.evaluate('window.__phone.userData.setPower(false)'); pg.wait_for_timeout(600); pg.screenshot(path=f'{out}/k_power_off.png')
    a_off = round(pg.evaluate("window.__phone.getObjectByName('meter_psu_needle').rotation.z"), 2); pg.evaluate('window.__phone.userData.setPower(true)'); pg.wait_for_timeout(600)
    a_on = round(pg.evaluate("window.__phone.getObjectByName('meter_psu_needle').rotation.z"), 2); say(a_off > 0.5 and a_on < 0, f'питание: стрелка блока питания {a_off} (выкл) → {a_on} (вкл)')
    # покой и вид сзади
    go('face'); pg.wait_for_timeout(1200); f0 = pg.evaluate('window.__frames()'); pg.wait_for_timeout(1500); f1 = pg.evaluate('window.__frames()'); say(f1 == f0, f'в покое за 1,5 с нарисовано кадров: {f1 - f0}')
    go('back'); xy = at('btn_play', (0, 0, 0.005)); h = part(xy); say(h is None, f'сзади луч в место клавиши попал в {h}')
    print('замечаний:', bad, '| сообщения страницы:', [m for m in msgs if 'favicon' not in m][:5])
    b.close()
