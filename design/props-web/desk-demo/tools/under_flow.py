# under_flow.py — проба «под столом» настоящей камерой: кадры комнаты (полная страница демо, наклон камеры) + набор under.js с коробами.
# Наклон без сдвига глаза: промежуточные кадры комнаты получаются точным пересчётом двух снимков (стол −11° и под стол −48°), без повторного рендера.
# python under_flow.py <base_url> <out_dir> [plates|flow]
import sys, io, os, base64, math
import numpy as np, cv2
from playwright.sync_api import sync_playwright
from PIL import Image, ImageDraw, ImageFont
base, out, mode = sys.argv[1], sys.argv[2], (sys.argv[3] if len(sys.argv) > 3 else 'flow')
W, H, FOV, PD, PU, FPS, TA = 1600, 900, 45.0, -11.0, -48.0, 20, 0.3
os.makedirs(out, exist_ok=True)
png = lambda u: Image.open(io.BytesIO(base64.b64decode(u.split(',', 1)[1])))
f = (H / 2) / math.tan(math.radians(FOV / 2)); K = np.array([[f, 0, W / 2], [0, f, H / 2], [0, 0, 1]], float); Ki = np.linalg.inv(K)
def Hm(a, b, sgn=-1):      # кадр с наклоном a → кадр с наклоном b
    d = math.radians(b - a) * sgn; R = np.array([[1, 0, 0], [0, math.cos(d), -math.sin(d)], [0, math.sin(d), math.cos(d)]], float); return K @ R @ Ki
def warp(im, a, b):
    M = Hm(a, b); arr = np.asarray(im.convert('RGB')); o = cv2.warpPerspective(arr, M, (W, H), flags=cv2.INTER_LANCZOS4); m = cv2.warpPerspective(np.full((H, W), 255, np.uint8), M, (W, H), flags=cv2.INTER_LINEAR)
    return o, m
def room(pl, pitch):      # кадр комнаты с наклоном pitch из двух снимков
    o1, m1 = warp(pl['d'], PD, pitch); o2, m2 = warp(pl['u'], PU, pitch); k = (cv2.GaussianBlur(cv2.erode(m1, np.ones((41, 41), np.uint8)), (0, 0), 12).astype(np.float32) / 255)[..., None]
    return Image.fromarray((o1 * k + o2 * (1 - k)).astype(np.uint8))
with sync_playwright() as p:
    b = p.chromium.launch(args=['--use-angle=d3d11', '--enable-gpu', '--ignore-gpu-blocklist']); msgs = []
    if mode == 'plates':
        for lamp in (1, 0):
            for nm, pt in (('d', PD), ('u', PU)):
                pg = b.new_page(viewport={'width': W, 'height': H}, device_scale_factor=1); pg.on('pageerror', lambda e: msgs.append(str(e)[:300]))
                pg.goto(base + 'index.html?clean=1&view=desk&lamp=%d&ch=1.24&cz=1.17&cf=45&cp=%s' % (lamp, pt)); pg.wait_for_function('window.__ready === true', timeout=180000); pg.wait_for_timeout(5000)
                pg.screenshot(path='%s/plate_%s_%d.png' % (out, nm, lamp)); pg.close()
        print('plates', msgs); b.close(); sys.exit()
    pl = {l: {k: Image.open('%s/plate_%s_%d.png' % (out, k, l)) for k in 'du'} for l in (1, 0)}
    pg = b.new_page(viewport={'width': W, 'height': H}, device_scale_factor=1); pg.on('pageerror', lambda e: msgs.append(str(e)[:300])); pg.on('console', lambda m: msgs.append(m.text[:200]) if m.type in ('error', 'warning') else None)
    pg.goto(base + 'under_probe.html?' + (sys.argv[5] if len(sys.argv) > 5 else '')); pg.wait_for_function('window.__ready === true', timeout=120000); pg.wait_for_timeout(1500); print('hits', pg.evaluate('window.__clear()'))
    ease = lambda t: (1 - math.cos(math.pi * min(1, max(0, t)))) / 2
    def shot(lamp, pitch, a=0, u=0, spin=0):
        s = png(pg.evaluate('window.__frame({lamp:%d,pitch:%s,a:%s,u:%s,spin:%s})' % (lamp, pitch, a, u, spin))); r = room(pl[lamp], pitch).convert('RGBA'); r.alpha_composite(s); return r.convert('RGB')
    if mode == 'stills':
        for lamp in (1, 0):
            shot(lamp, PU).save('%s/still_under_%d.png' % (out, lamp)); shot(lamp, PD, 1, 1).save('%s/still_hand_%d.png' % (out, lamp)); shot(lamp, PU, 1, 0).save('%s/still_near_%d.png' % (out, lamp)); shot(lamp, PD).save('%s/still_desk_%d.png' % (out, lamp))
            for i, e in enumerate((0.25, 0.5, 0.75)): shot(lamp, PU + (PD - PU) * e, 1, e).save('%s/still_mid%d_%d.png' % (out, i, lamp))
        print(msgs); b.close(); sys.exit()
    font = ImageFont.truetype('C:/Windows/Fonts/arialbd.ttf', 30)
    for tag, lamp, D in [v.split(':') for v in sys.argv[4].split(',')]:
        lamp, D = int(lamp), float(D); fr = []; n = max(2, round(D * FPS))
        na = max(2, round(TA * FPS))
        seq = [(PD, 0, 0, 0)] * int(0.8 * FPS) + [(PD + (PU - PD) * ease(i / n), 0, 0, 0) for i in range(1, n + 1)] + [(PU, 0, 0, 0)] * int(1.0 * FPS)
        seq += [(PU, ease(i / na), 0, 0) for i in range(1, na + 1)] + [(PU + (PD - PU) * ease(i / n), 1, ease(i / n), 0) for i in range(1, n + 1)] + [(PD, 1, 1, 0)] * int(0.5 * FPS)
        seq += [(PD, 1, 1, 0.55 * math.sin(2 * math.pi * i / 36)) for i in range(1, 37)] + [(PD, 1, 1, 0)] * int(0.6 * FPS)
        cache = {}
        for q in seq:
            if q not in cache:
                im = shot(lamp, *q).resize((800, 450), Image.LANCZOS); d = ImageDraw.Draw(im); d.rectangle([0, 0, 44, 44], fill=(0, 0, 0)); d.text((13, 5), tag, font=font, fill=(255, 255, 255)); cache[q] = im
            fr.append(cache[q])
        pal = fr[len(fr) // 2].quantize(160, method=Image.Quantize.MEDIANCUT, dither=Image.Dither.NONE)
        g = [x.quantize(palette=pal, dither=Image.Dither.FLOYDSTEINBERG) for x in fr]; g[0].save('%s/under_real_%s.gif' % (out, tag), save_all=True, append_images=g[1:], duration=int(1000 / FPS), loop=0)
        st = [fr[i] for i in np.linspace(0, len(fr) - 1, 24).astype(int)]; sh = Image.new('RGB', (6 * 400, 4 * 225)); [sh.paste(x.resize((400, 225)), ((i % 6) * 400, (i // 6) * 225)) for i, x in enumerate(st)]; sh.save('%s/strip_%s.jpg' % (out, tag), quality=85)
        print(tag, len(fr), 'frames', os.path.getsize('%s/under_real_%s.gif' % (out, tag)) // 1024, 'KB')
    print(msgs); b.close()
