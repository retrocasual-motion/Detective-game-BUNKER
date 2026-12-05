# probe2.py <url> <out_dir> <crop x0,y0,x1,y1> name=js ... — менять материал под точкой кадра (переменная m) и снимать вырезку
import sys, os, io
from playwright.sync_api import sync_playwright
url, out, crop = sys.argv[1], sys.argv[2], [int(v) for v in sys.argv[3].split(',')]
PICK = "(() => { const { THREE, scene, camera } = window.__desk; const rc = new THREE.Raycaster(); rc.setFromCamera(new THREE.Vector2(950 / 2400 * 2 - 1, -(730 / 1350 * 2 - 1)), camera); window.__m = rc.intersectObjects(scene.children, true)[0].object.material; return window.__m.name; })()"
with sync_playwright() as p:
    b = p.chromium.launch(args=['--use-angle=d3d11', '--enable-gpu', '--ignore-gpu-blocklist', '--enable-unsafe-swiftshader'])
    pg = b.new_page(viewport={'width': 2400, 'height': 1350}, device_scale_factor=1); pg.goto(url); pg.wait_for_function('window.__ready === true', timeout=40000); pg.wait_for_timeout(600); print(pg.evaluate(PICK))
    for a in sys.argv[4:]:
        name, js = a.split('=', 1); r = pg.evaluate("(() => { const m = window.__m, D = window.__desk, THREE = D.THREE; " + js + "; m.needsUpdate = true; D.render(); return 'ok'; })()"); pg.wait_for_timeout(500)
        pg.screenshot(path=os.path.join(out, name + '.png'), clip={'x': crop[0], 'y': crop[1], 'width': crop[2] - crop[0], 'height': crop[3] - crop[1]}); print(name, r)
    b.close()
