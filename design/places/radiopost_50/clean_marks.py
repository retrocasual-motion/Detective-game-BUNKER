"""50-1: убрать псевдобуквы генератора (корешки папок, кромка клавиатуры, мышь, эмблема на переговорном устройстве). Координаты — кадр 4272 × 2848 из RP-A4.
python clean_marks.py <кадр> <выход>"""
import sys, numpy as np, cv2
from PIL import Image
a = np.asarray(Image.open(sys.argv[1]).convert("RGB")).astype(np.float32); k = 4272 / 1800; out = a.copy(); rng = np.random.default_rng(5)
def zone(org, off, s, pts): return np.float32([((x - off[0]) / s + org[0] * k, (y - off[1]) / s + org[1] * k) for x, y in pts])
def ell(c, rx, ry, ang=0): t = np.linspace(0, 2 * np.pi, 40); A = np.radians(ang); return [(c[0] + rx * np.cos(q) * np.cos(A) - ry * np.sin(q) * np.sin(A), c[1] + rx * np.cos(q) * np.sin(A) + ry * np.sin(q) * np.cos(A)) for q in t]
def apply(p, fill, feather=1.2):
    m = np.zeros(a.shape[:2], np.float32); cv2.fillConvexPoly(m, np.int32(np.round(p * 16)), 1., cv2.LINE_AA, 4); m = cv2.GaussianBlur(m, (0, 0), feather)[..., None]; out[:] = out * (1 - m) + fill * m
def smooth(p, pad=5):   # ровная поверхность: закраска от краёв + зерно кадра
    x0, y0 = np.int32(p.min(0)) - 60; x1, y1 = np.int32(p.max(0)) + 60; r = np.clip(out[y0:y1, x0:x1], 0, 255).astype(np.uint8); m = np.zeros(r.shape[:2], np.uint8); cv2.fillConvexPoly(m, np.int32(p - (x0, y0)), 255); m = cv2.dilate(m, np.ones((pad, pad)))
    q = cv2.GaussianBlur(cv2.inpaint(r, m, 7, cv2.INPAINT_TELEA).astype(np.float32), (0, 0), 3); f = out.copy(); f[y0:y1, x0:x1] = q + cv2.GaussianBlur(rng.normal(0, 1, q.shape[:2] + (1,)).astype(np.float32), (0, 0), .7)[..., None] * 3.5; apply(p, f, 2.0)
A, B, C = ((320, 700), (0, 0), 1.6), ((925, 780), (810, 0), 2), ((1450, 595), (800, 760), 2)
for q in ([(952, 140), (1057, 203), (1044, 252), (942, 188)], [(943, 221), (1031, 283), (1023, 333), (934, 270)]):      # корешки: пустая наклейка с двумя линейками
    p = zone(*B, q); m = np.zeros(a.shape[:2], np.uint8); cv2.fillConvexPoly(m, np.int32(p), 1); px = a[m > 0]; tone = px[px.mean(1) > np.percentile(px.mean(1), 55)].mean(0)
    L = np.ones(a.shape[:2] + (1,), np.float32) * (tone * .93) + cv2.GaussianBlur(rng.normal(0, 1, a.shape[:2]).astype(np.float32), (0, 0), .8)[..., None] * 4
    u = p[1] - p[0]; v = p[3] - p[0]
    for w in (.38, .66): cv2.line(L, tuple(np.int32(np.round((p[0] + v * w + u * .1) * 16)).tolist()), tuple(np.int32(np.round((p[0] + v * w + u * .9) * 16)).tolist()), (tone * .62).tolist(), 1, cv2.LINE_AA, 4)
    apply(p, L, .8)
def flat(p, q=45):      # тёмный пластик: ровный тон самой детали, без затекания цвета стола
    m = np.zeros(a.shape[:2], np.uint8); cv2.fillConvexPoly(m, np.int32(p), 1); px = a[m > 0]; lum = px.mean(1); tone = px[np.abs(lum - np.percentile(lum, q)) < 8].mean(0)
    low = cv2.GaussianBlur(a, (0, 0), 14).mean(2, keepdims=True); g = np.clip(low / low[m > 0].mean(), .8, 1.25)
    apply(p, tone * g + cv2.GaussianBlur(rng.normal(0, 1, a.shape[:2]).astype(np.float32), (0, 0), .7)[..., None] * 3, 2.2)
flat(zone(*A, [(73, 120), (112, 120), (142, 156), (110, 159), (72, 162)])); smooth(zone(*A, [(58, 186), (73, 190), (66, 322), (44, 322), (42, 250)])); flat(zone(*A, ell((234, 56), 33, 11, -17)), 40)
M = ((100, 530), (0, 760), 1.5)
for q in ([(506, 1466), (556, 1402), (566, 1408), (518, 1480)], [(492, 1494), (512, 1482), (516, 1494), (496, 1512)]): smooth(zone(*M, q), 3)      # марка на рамке монитора
smooth(zone(*C, ell((1219, 1005), 48, 56)))
Image.fromarray(np.clip(out, 0, 255).round().astype(np.uint8)).save(sys.argv[2])
