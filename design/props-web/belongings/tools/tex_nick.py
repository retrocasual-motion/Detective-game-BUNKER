# Вещи Харта: карты из принятых снимков (зажигалка LT-1, жетоны E1, обгоревшая половина 42). python tex_nick.py <probes> <куда>
import sys, cv2, numpy as np
P, O = sys.argv[1:3]; rd = lambda f, m=1: cv2.imdecode(np.fromfile(P + '/' + f, np.uint8), m)
def sv(n, i, h, q=90):
    i = cv2.resize(i, (max(2, round(i.shape[1] * h / i.shape[0])), h), interpolation=cv2.INTER_AREA if h < i.shape[0] else cv2.INTER_CUBIC); b = cv2.imencode('.webp', i, [cv2.IMWRITE_WEBP_QUALITY, q])[1]; b.tofile(f'{O}/td_{n}.webp'); print(n, i.shape[:2], len(b) // 1024, 'КБ')
def steel(i, box, r=.085):   # вырезка стороны; край и фон за скруглённым углом закрыть соседней сталью
    x, y, X, Y = box; c = i[y:Y, x:X].copy(); h, w = c.shape[:2]; R, q = r * h / 1.54, max(3, round(h * .008)); yy, xx = np.mgrid[0:h, 0:w].astype(np.float32); dx = np.maximum(np.abs(xx - w / 2) - (w / 2 - q - R), 0); dy = np.maximum(np.abs(yy - h / 2) - (h / 2 - q - R), 0)
    return cv2.inpaint(c, ((np.hypot(dx, dy) > R) * 255).astype(np.uint8), 7, cv2.INPAINT_TELEA)
a, b = rd('belongings/42/SV_LT-1.jpg'), rd('belongings/42/SV_LT-S1.jpg')
sv('lt_f', steel(a, (284, 316, 974, 1396)), 1080); sv('lt_b', cv2.flip(steel(b, (116, 368, 684, 1214)), 1)[:, ::-1], 860)
sv('lt_h', steel(b, (807, 370, 998, 1214)), 860); sv('lt_s', steel(b, (1115, 370, 1308, 1214)), 860); sv('lt_u', steel(b, (1411, 1024, 1964, 1214), .3), 200); sv('lt_t', steel(b, (2055, 1026, 2612, 1214), .3), 200)
for n, f in (('d1f', 'D1_front'), ('d1b', 'D1_back_hand'), ('d2f', 'D2_front'), ('d2b', 'D2_back')):
    i = rd(f'belongings/42/{f}.png'); sv(n, i[54:1546, 54:1546], 900)
s = rd('doc_aging/51/final/51_half_42_burnt.png', -1)[890:2158, 0:800]; k = s[..., 3]   # 105,8 x 167,7 мм
c = cv2.inpaint(s[..., :3], (cv2.erode(k, np.ones((3, 3))) < 200).astype(np.uint8) * cv2.dilate((k > 10).astype(np.uint8), np.ones((15, 15))), 4, cv2.INPAINT_TELEA); sv('burn_f', np.dstack([c, k]), 1268, 92)
m = cv2.medianBlur(c, 31); m = cv2.GaussianBlur(m, (0, 0), 3); hi = c.astype(np.float32) - cv2.GaussianBlur(c, (0, 0), 6); d = np.clip((110 - cv2.GaussianBlur(cv2.cvtColor(c, 6), (0, 0), 14).astype(np.float32)) / 50, 0, 1)[..., None]
sv('burn_b', np.dstack([np.clip(m + hi * d, 0, 255).astype(np.uint8), k])[:, ::-1], 1268, 90)   # оборот — без букв, тот же ожог зеркально
# жестянка (TN-1 — крышки трёх видов, TN-2 — нутро и бока) и сложенный снимок (PH-2)
def lum(i): return cv2.cvtColor(i, cv2.COLOR_BGR2LAB).astype(np.float32)
a, b, q = rd('belongings/42/c3/TN-1.jpg'), rd('belongings/42/c3/TN-2.jpg'), rd('belongings/42/c3/PH-2.jpg'); k = a.shape[1] / 1500; y0 = a.shape[0] * .25; e = b.shape[1] / 1500
crop = lambda i, s, x, y, X, Y, oy=0: i[round(oy + y * s):round(oy + Y * s), round(x * s):round(X * s)]
def fill(i, r):   # фон за скруглённым углом закрыть соседней краской
    h, w = i.shape[:2]; yy, xx = np.mgrid[0:h, 0:w].astype(np.float32); R = r * h; dx = np.maximum(np.abs(xx - w / 2) - (w / 2 - R), 0); dy = np.maximum(np.abs(yy - h / 2) - (h / 2 - R), 0); return cv2.inpaint(i, ((np.hypot(dx, dy) > R - 3) * 255).astype(np.uint8), 7, cv2.INPAINT_TELEA)
TOP = {'g': (94, 58, 493, 363), 'b': (552, 58, 951, 363), 'o': (1008, 58, 1407, 363)}; side = {'f': (240, 882, 727, 1014), 's': (892, 882, 1261, 1014)}
G = lum(crop(a, k, 130, 90, 160, 330, y0)).reshape(-1, 3).mean(0)
for n, bx in TOP.items():
    t = crop(a, k, *bx, y0); sv(f'tn_{n}t', fill(t, .2), 760); C = lum(t)[round(t.shape[0] * .8):round(t.shape[0] * .88)].reshape(-1, 3); C = np.median(C, 0)
    for m, sb in side.items():
        s = crop(b, e, *sb); L = lum(s); w = np.clip((128 - L[..., 1] - 4) / 12, 0, 1)[..., None]   # красим только зелёное, сталь не трогаем
        if n != 'g': L = L + w * (C - G) * (.9, 1, 1)
        sv(f'tn_{n}{m}', cv2.cvtColor(np.clip(L, 0, 255).astype(np.uint8), cv2.COLOR_LAB2BGR), 250)
sv('tn_li', fill(crop(b, e, 520, 89, 980, 421), .2), 760); sv('tn_bi', fill(crop(b, e, 522, 429, 978, 766), .2), 760)
sv('ph_f', q[10:-10, 12:-12], 1300, 92)
