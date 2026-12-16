# Вещи Сато и Уолш: вырезки лиц, оборотов и торцов из принятых снимков. python tex_mk.py <probes> <куда>
import sys, cv2, numpy as np
P, O = sys.argv[1:3]; rd = lambda f: cv2.imdecode(np.fromfile(P + '/' + f, np.uint8), 1)
def sv(n, i, h):
    i = cv2.resize(i, (round(i.shape[1] * h / i.shape[0]), h), interpolation=cv2.INTER_AREA if h < i.shape[0] else cv2.INTER_CUBIC); cv2.imencode('.webp', i, [cv2.IMWRITE_WEBP_QUALITY, 90])[1].tofile(f'{O}/td_{n}.webp'); print(n, i.shape[:2])
def quad(i, th, box=None, ins=3):   # четыре угла вещи на ровном фоне -> прямоугольник
    if box: x, y, X, Y = box; i = i[y:Y, x:X]
    s = 1000 / max(i.shape[:2]); g = cv2.GaussianBlur(cv2.resize(i, None, fx=s, fy=s, interpolation=cv2.INTER_AREA), (5, 5), 0).astype(int); b = np.median(np.concatenate([g[:8].reshape(-1, 3), g[-8:].reshape(-1, 3), g[:, :8].reshape(-1, 3)]), 0); m = (np.abs(g - b).max(2) > th).astype(np.uint8)
    m = cv2.morphologyEx(m, cv2.MORPH_OPEN, np.ones((7, 7))); c = max(cv2.findContours(m, 0, 2)[0], key=cv2.contourArea)[:, 0].astype(float); x0, y0 = np.percentile(c, 1, 0); x1, y1 = np.percentile(c, 99, 0); return c / s, [v / s for v in (x0, y0, x1, y1)], i
def flat(i, q, w, h): return cv2.warpPerspective(i, cv2.getPerspectiveTransform(np.float32(q), np.float32([[0, 0], [w, 0], [w, h], [0, h]])), (w, h), flags=cv2.INTER_AREA)
rect = lambda i, x, y, X, Y: i[y:Y, x:X]
nb = rd('doc_aging/41/final/notebook.jpg'); sv('nb_f', rect(nb, 417, 517, 926, 1326), 1100)
s2 = rd('belongings/41/SV_NB-S2.jpg'); k = 2720 / 900; r = lambda *a: rect(s2, *[round(v * k) for v in a])
sv('nb_b', r(124.5, 71.5, 354.5, 435), 900); sv('nb_s', r(430, 74, 471, 434), 900); sv('nb_t', cv2.rotate(r(545, 157, 775, 197), cv2.ROTATE_90_CLOCKWISE), 600); sv('nb_e', cv2.rotate(cv2.hconcat([cv2.flip(r(660, 315, 774, 352), 1), r(660, 315, 774, 352)]), cv2.ROTATE_90_CLOCKWISE), 600)
for n, f in (('env_f', 'final_front'), ('env_b', 'final_closed')):
    i = rd(f'doc_aging/46/{f}.png'); c, b, i = quad(i, 26); print(n, [round(v) for v in b]); x, y, X, Y = b; dx, dy = X - x, Y - y; sv(n, rect(i, round(x + dx * .010), round(y + dy * .006), round(X - dx * .006), round(Y - dy * .062)), 1200)
i = rd('doc_aging/41/final/rz_cover.jpg'); c, b, i = quad(i, 40); sm = c.sum(1); df = c[:, 0] - c[:, 1]; q = [c[sm.argmin()], c[df.argmax()], c[sm.argmax()], c[df.argmin()]]; print('rz', np.round(q).tolist()); sv('rz_f', flat(i, q, 1000, 1500), 1300)
s1 = rd('belongings/41/SV_RZ-S1.jpg'); sv('rz_b', rect(s1, 129, 264, 790, 1270), 1000)
t2 = rd('belongings/41/SV_RZ-S2.jpg'); k = 1752 / 675; r = lambda *a: rect(t2, *[round(v * k) for v in a])
sv('rz_s', cv2.rotate(r(69, 92, 605, 133), cv2.ROTATE_90_CLOCKWISE), 1000); sv('rz_p', cv2.rotate(r(72, 323, 603, 359), cv2.ROTATE_90_CLOCKWISE), 900); sv('rz_e', cv2.rotate(r(150, 545, 530, 584), cv2.ROTATE_90_CLOCKWISE), 700)
