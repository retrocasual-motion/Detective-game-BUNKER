# Крышка-лоток: грани с фото PB-6 по камере cam.json -> атлас td_tray (2048×1024) + нормали + раскладка в geo.json. python tex_tray.py <media 45> <tex 3D>
import sys, json, cv2, numpy as np
D, T = sys.argv[1:3]; C = json.load(open(T + '/cam.json')); a = cv2.imread(D + '/PB-6.jpg'); R = np.array(C['R']); c = np.array(C['C']); W, Dp, H, I = C['W'], C['D'], C['h'], 5.9; w, d, iw, idd = W / 2, Dp / 2, W / 2 - I, Dp / 2 - I
obs = {(-w, H, -d): (1030, 455), (w, H, -d): (1918, 480), (-w, H, d): (652, 920), (w, H, d): (1835, 1066)}
def pr(p):
    q = R @ (np.array(p, float) - c); return [C['cx'] + C['f'] * q[0] / q[2], C['cy'] + C['f'] * q[1] / q[2]]
def face(P, sz, g=0): # P: лв, пв, пн, лн (мм) -> прямая грань
    s = np.float32([pr(p) for p in P]); m = cv2.getPerspectiveTransform(s, np.float32([[0, 0], [sz[0], 0], [sz[0], sz[1]], [0, sz[1]]])); return cv2.warpPerspective(a, m, sz, flags=cv2.INTER_AREA if g else cv2.INTER_CUBIC)
F = dict(floor=face([(-iw, 0, -idd), (iw, 0, -idd), (iw, 0, idd), (-iw, 0, idd)], (1280, 1010)), back=face([(-iw, H, -idd), (iw, H, -idd), (iw, 0, -idd), (-iw, 0, -idd)], (1280, 190)), left=face([(-iw, H, idd), (-iw, H, -idd), (-iw, 0, -idd), (-iw, 0, idd)], (1010, 190)), front=face([(-w, H, d), (w, H, d), (w, 0, d), (-w, 0, d)], (1280, 190)))
f = lambda v: v.astype(np.float32)
def light(v, s, tgt, y0=0, y1=None): # убрать свет снимка: низкие частоты -> один тон; тени углов вернёт сцена
    v = f(v); q = v[y0:y1]; b = cv2.GaussianBlur(q, (0, 0), s, borderType=cv2.BORDER_REFLECT); v[y0:y1] = q / np.maximum(b, 8) * np.float32(tgt); return v
CR, IN = (172, 196, 214), (150, 177, 199) # BGR: кремовый край и картон внутри
fl = light(F['floor'][70:800, 30:1160], 90, IN); m = fl[::-1]; n = 120; w = np.linspace(0, 1, n)[:, None, None]; fl = np.vstack([fl[:-n], fl[-n:] * (1 - w) + m[:n] * w, m[n:]])[:1000]; fl = cv2.resize(fl, (1280, 1010))
bk = F['back'][:, 24:1262]; bk = np.vstack([light(bk[:50], 18, CR), light(bk[54:176], 30, IN)]); bk = cv2.resize(bk, (1280, 190))
lf = F['left'][:, 160:980]; lf = np.vstack([light(lf[:42], 16, CR), light(lf[45:176], 60, IN)]); lf = cv2.resize(lf, (1010, 190))
fr = F['front'][:, 14:1266]; t, b, e = light(fr[21:49], 30, CR), f(fr[57:151]), light(fr[162:187], 30, CR); t = cv2.resize(t, (1252, 46)); e = cv2.resize(e, (1252, 32)); b = b * .8 + np.float32((74, 40, 26)) * .6; fr = cv2.resize(np.vstack([t, b, e]), (1280, 190))
X = np.zeros((2048, 1290, 3), np.float32); y = 0; U = {} # грани столбиком, поле 8 px
rim = cv2.resize(light(F['front'][22:46, 20:1260], 30, (176, 200, 218)), (1280, 44)); top = cv2.resize(light(F['floor'][300:800, 260:1200], 60, CR), (1280, 360))
for k, v in dict(floor=fl, back=bk, left=lf, front=fr, rim=rim, bot=top).items():
    hh, ww = v.shape[:2]; p = cv2.copyMakeBorder(v[:, :ww], 4, 4, 5, 5, cv2.BORDER_REPLICATE)
    if y + hh + 8 > 2048: raise SystemExit('не влезло')
    X[y:y + hh + 8, :ww + 10] = p; U[k] = [5 / 1290, 1 - (y + 4) / 2048, (5 + ww) / 1290, 1 - (y + 4 + hh) / 2048]; y += hh + 8
x = np.clip(X, 0, 255).astype(np.uint8); cv2.imwrite(T + '/td_tray.webp', x, [cv2.IMWRITE_WEBP_QUALITY, 86]); g = cv2.GaussianBlur(cv2.cvtColor(x, cv2.COLOR_BGR2GRAY).astype(np.float32), (0, 0), 1.2)
gx, gy = cv2.Sobel(g, cv2.CV_32F, 1, 0) * .02, cv2.Sobel(g, cv2.CV_32F, 0, 1) * .02; n = np.dstack([np.ones_like(g), gy, -gx]); n /= np.linalg.norm(n, axis=2, keepdims=True); cv2.imwrite(T + '/td_tray_n.webp', cv2.resize(((n * .5 + .5) * 255).astype(np.uint8), None, fx=.5, fy=.5, interpolation=cv2.INTER_AREA), [cv2.IMWRITE_WEBP_QUALITY, 80])
G = json.load(open(T + '/geo.json')); G['tray'] = dict(W=W, D=Dp, H=H, I=I, uv=U); json.dump(G, open(T + '/geo.json', 'w')); cv2.imwrite('.preview/b3/tr.png', x); print(y)
