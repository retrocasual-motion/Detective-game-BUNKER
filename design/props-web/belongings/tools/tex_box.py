# Короб в странице: карты короба из evbox.json (уменьшены, крышка снята — её карты пустые) + вещи остальных семи пакетов из принятых видов.
# python tex_box.py <media/probes> <принятые виды> <tex 3D>.  Вещи семи пакетов — заготовки: лицо с фото, толщина; настоящие модели — по людям.
import sys, json, base64, cv2, numpy as np
M, S, T = sys.argv[1:4]; P = json.load(open(M + '/3d/evidencebox/maps/evbox.json', encoding='utf8')); out = {'meta': P['meta']}
enc = lambda a, q: 'data:image/webp;base64,' + base64.b64encode(cv2.imencode('.webp', a, [cv2.IMWRITE_WEBP_QUALITY, q])[1]).decode()
for k, v in P.items():
    if k == 'meta': continue
    if k.startswith(('label_', 'label', 'top_', 'rim_', 'tape_')): out[k] = enc(np.full((4, 4, 3), 128, np.uint8), 50); continue
    a = cv2.imdecode(np.frombuffer(base64.b64decode(v.split(',', 1)[1]), np.uint8), cv2.IMREAD_UNCHANGED); s = min(1, 1024 / max(a.shape[:2])); out[k] = enc(cv2.resize(a, None, fx=s, fy=s, interpolation=cv2.INTER_AREA), 84)
json.dump(out, open(T + '/evbox.json', 'w')); print('короб', round(sum(len(v) for v in out.values() if isinstance(v, str)) / 1e6, 2), 'МБ')
def sv(n, a, px=560): s = min(1, px / max(a.shape[:2])); cv2.imwrite(f'{T}/td_b_{n}.webp', cv2.resize(a, None, fx=s, fy=s, interpolation=cv2.INTER_AREA), [cv2.IMWRITE_WEBP_QUALITY, 88])
def obj(f, x, y, w, h, th=30, al=False, px=560):   # вырезка; al — с прозрачностью по отличию от фона
    a = cv2.imread(f); c = a[y:y + h, x:x + w]
    if al:
        b = np.median(a[y:y + h, max(0, x - 40):max(1, x - 10)].reshape(-1, 3), 0); d = np.abs(np.float32(cv2.GaussianBlur(c, (0, 0), 1.5)) - b).max(2) > th; d = cv2.morphologyEx(np.uint8(d), cv2.MORPH_CLOSE, np.ones((25, 25))); q, l, s, _ = cv2.connectedComponentsWithStats(d); d = np.uint8(l == 1 + np.argmax(s[1:, 4])); ct, _ = cv2.findContours(d, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE); d = cv2.drawContours(np.zeros_like(d), ct, -1, 255, -1); c = np.dstack([c, cv2.erode(d, np.ones((5, 5)))])
    return c
D = M + '/doc_aging/'
sv('album', cv2.rotate(obj(S + '/album_ref.png', 262, 182, 1262, 836), cv2.ROTATE_90_CLOCKWISE), 800); sv('lighter', obj(S + '/lighter_ref.png', 176, 232, 524, 790, 30, True), 400); sv('nb', obj(S + '/notebook_ref.png', 284, 360, 336, 540)); sv('frame', obj(S + '/frame_ref.png', 334, 196, 1138, 806, 46, True), 700); sv('rz', obj(S + '/rz_cover_ref.png', 150, 185, 812, 1222)); sv('key', obj(M + '/belongings/adam/SV_KY-2.jpg', 280, 130, 720, 1460, 26, True), 420)
e = cv2.imread(D + '46/final_closed.png'); sv('env', cv2.rotate(e[300:2430, 110:3140], cv2.ROTATE_90_CLOCKWISE), 800)
b = cv2.imread(D + '51/final/51_half_42_burnt.png', -1); ys, xs = np.where(b[..., 3] > 128); print('обгорелый, мм', [round(v / 1588 * 210) for v in (xs.min(), xs.max(), ys.min(), ys.max())]); sv('burnt', b[ys.min():ys.max(), xs.min():xs.max()])
n = cv2.imread(D + '44/final/r44-1.png'); sv('note', n[1110:2180, 780:1550], 400)
for a, b in (('k', 'kr'), ('m', 'mr')):
    for s in 'fs': sv(b + s, cv2.imread(f'{D}books3d/tex/{a}_{s}.webp'), 560)
for i in (1, 2): d = cv2.imread(f'{M}/belongings/42/disc{i}_front.png', -1); print('диск', d.shape); sv(f'disc{i}', d, 260)
