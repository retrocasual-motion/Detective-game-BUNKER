# lite_under_final.py <base> <out_dir> — прогон вида «Под стол» в лёгкой странице настоящим временем: кнопка «Короба», стрелка (сама 4 с и у нижнего края),
# «Положить» мышью, прежние виды (доска, телефон), окна другой формы, boxes=0. Печатает PASS/FAIL по каждому пункту.
import sys
from playwright.sync_api import sync_playwright
base, out = sys.argv[1], sys.argv[2]; R = []
def ok(nm, v, extra=''): R.append((nm, bool(v))); print('PASS' if v else 'FAIL', nm, extra)
with sync_playwright() as p:
    b = p.chromium.launch(args=['--use-angle=d3d11', '--enable-gpu', '--ignore-gpu-blocklist'])
    def page(q, w=1600, h=900):
        pg = b.new_page(viewport={'width': w, 'height': h}, device_scale_factor=1); pg.msgs = []
        pg.on('pageerror', lambda e: pg.msgs.append('ERR ' + str(e)[:200])); pg.on('console', lambda m: pg.msgs.append(m.text[:200]) if m.type == 'error' else None)
        pg.goto(base + 'lite.html?' + q); pg.wait_for_function('window.__ready === true', timeout=120000); pg.wait_for_timeout(3500); return pg
    S = lambda pg: pg.evaluate('window.__unState()'); show = lambda pg: pg.evaluate("document.getElementById('navUnder').classList.contains('show')")
    pg = page('lamp=1')
    pg.mouse.move(800, 300); pg.wait_for_timeout(600); ok('стрелка скрыта, пока указатель не внизу', not show(pg))
    pg.mouse.move(800, 880); pg.wait_for_timeout(500); ok('стрелка проявляется у нижнего края', show(pg)); pg.screenshot(path=out + '/f_arrow.png')
    pg.mouse.move(800, 300); pg.wait_for_timeout(500)
    t = lambda: pg.evaluate("document.getElementById('bBox').textContent")
    pg.click('#bBox'); a = t(); pg.click('#bBox'); c = t(); pg.mouse.move(800, 880); pg.wait_for_timeout(400); hid = not show(pg); pg.keyboard.press('ArrowDown'); pg.wait_for_timeout(1200); un0 = S(pg)['un']
    ok('кнопка «Короба»: пустой → нет', 'пустой' in a and 'нет' in c, a + ' / ' + c); ok('коробов нет: стрелки нет и ↓ не работает', hid and not un0)
    pg.mouse.move(800, 300); pg.click('#bBox'); pg.wait_for_timeout(700); ok('короба принесли: стрелка сама видна', show(pg)); pg.wait_for_timeout(4300); ok('через 4 с стрелка гаснет', not show(pg))
    pg.mouse.move(800, 880); pg.wait_for_timeout(400); pg.click('#navUnder'); pg.wait_for_timeout(1300); ok('щелчок по стрелке — под стол', S(pg)['un'])
    x, y = pg.evaluate('window.__unPt("seized")'); pg.mouse.click(x, y); pg.wait_for_timeout(1800); s = S(pg); ok('щелчок по коробу — в руках', s['hold'] and not s['busy'] and not s['un'])
    pg.screenshot(path=out + '/f_hold.png'); pg.click('#heldB'); pg.wait_for_timeout(900); s = S(pg); ok('«Положить» мышью', not s['hold'] and not s['busy'])
    pg.keyboard.press('ArrowUp'); pg.wait_for_timeout(1500); pg.screenshot(path=out + '/f_wall.png'); v1 = pg.evaluate('window.__view ? window.__view() : null'); pg.keyboard.press('ArrowDown'); pg.wait_for_timeout(1500)
    ok('доска и обратно без ошибок', not pg.msgs, str(v1))
    if pg.evaluate("!!document.getElementById('bPhone') && !document.getElementById('bPhone').hidden"):
        pg.click('#bPhone'); pg.wait_for_timeout(1800); pg.screenshot(path=out + '/f_phone.png'); pg.keyboard.press('Escape'); pg.wait_for_timeout(1500); ok('телефон и обратно без ошибок', not pg.msgs)
    else: print('SKIP телефон: кнопка не готова')
    pg.keyboard.press('ArrowDown'); pg.wait_for_timeout(350); pg.keyboard.press('ArrowUp'); pg.wait_for_timeout(1600); s = S(pg); pg.screenshot(path=out + '/f_abort.png'); ok('ход прерван на середине — вернулись к столу', not s['un'] and not pg.msgs)
    ok('ошибок консоли нет (основной прогон)', not pg.msgs, str(pg.msgs[:3])); pg.close()
    for nm, w, h in (('wide', 2000, 800), ('narrow', 1000, 900)):
        pg = page('clean=1&lamp=1&view=under', w, h); pg.screenshot(path='%s/f_%s.png' % (out, nm)); ok('окно %d×%d: вид открыт' % (w, h), S(pg)['un'] and not pg.msgs); pg.close()
    pg = page('boxes=0'); pg.mouse.move(800, 880); pg.wait_for_timeout(500); h0 = not show(pg); pg.keyboard.press('ArrowDown'); pg.wait_for_timeout(1200); ok('boxes=0: стрелки нет, ↓ не работает', h0 and not S(pg)['un'] and not pg.msgs); pg.close()
    pg = page('under=0'); ok('under=0: страница работает без вида', not pg.msgs and pg.evaluate("document.getElementById('bBox').hidden")); pg.close()
    b.close()
print('ИТОГ: %d из %d' % (sum(v for _, v in R), len(R)))
