"""39-1, щит ключей: переписать шесть полосок чётче (автор 13.12: «чтобы можно было приблизить и прочитать»).
Старые чернила снимаются по синеве, бумага восстанавливается из соседних точек; буквы — тот же почерк, что в tape_labels.py,
но рисуются крупно и ложатся по четырём углам полоски. Вне полосок кадр не меняется.  python key_labels.py SRC OUT"""
import sys, random, numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont
SRC, OUT = sys.argv[1:3]
FONT = "C:/Windows/Fonts/segoepr.ttf"; INK = np.array([24, 32, 98], float); S = 12
# углы полосок в кадре 4272 px: лев-верх, прав-верх, прав-низ, лев-низ
T = [("1 — медкабинет", (248, 977, 351, 991, 352, 1030, 250, 1018)), ("2 — шкаф мед.", (414, 998, 499, 1008, 500, 1045, 416, 1035)),
     ("3 — кабинет\nрук. (авар.)", (549, 1014, 620, 1022, 621, 1056, 551, 1048)), ("4 — склад мед.", (271, 1254, 369, 1250, 371, 1290, 275, 1294)),
     ("5 — душевая", (432, 1247, 515, 1243, 517, 1278, 434, 1284)), ("6 — запасной", (564, 1242, 632, 1239, 634, 1272, 566, 1277))]
im = np.asarray(Image.open(SRC).convert("RGB")).astype(np.float32); res = im.copy(); rnd = random.Random(40); rng = np.random.default_rng(39)
def write(text, w, h):
    """строки «от руки» в прямоугольнике w×h (крупно): маска чернил 0..1"""
    lines = text.split("\n"); n = len(lines); fs = 200; rows = []
    for t in lines:
        c = Image.new("L", (int(fs * .9 * len(t)) + 400, 560), 0); x = 150; base = 340
        for ch in t:
            if ch == " ": x += fs * .22; continue
            f = ImageFont.truetype(FONT, int(fs * rnd.uniform(.96, 1.05))); g = Image.new("L", c.size, 0)
            ImageDraw.Draw(g).text((x, base + rnd.uniform(-5, 5)), ch, font=f, fill=255, anchor="ls", stroke_width=2)
            g = g.rotate(rnd.uniform(-3, 3), resample=Image.BICUBIC, center=(x + 50, base)); c = Image.fromarray(np.maximum(np.asarray(c), np.asarray(g)))
            x += f.getlength(ch) * (.98 if ch == "—" else rnd.uniform(1.0, 1.05))
        rows.append(c.crop(c.getbbox()))
    W = max(r.size[0] for r in rows); out = Image.new("L", (w, h), 0); kx = w * .90 / W; ky = min(kx * 1.3, h * (.62 if n == 1 else .46) / max(r.size[1] for r in rows))
    for i, r in enumerate(rows):
        r = r.resize((int(r.size[0] * kx), int(r.size[1] * ky)), Image.LANCZOS); cy = h * (.5 if n == 1 else (.29, .72)[i]); out.paste(r, (int(w * .05), int(cy - r.size[1] / 2)))
    return np.asarray(out).astype(np.float32) / 255
for text, q in T:
    q = np.float32(q).reshape(4, 2); x0, y0 = np.floor(q.min(0)).astype(int) - 2; x1, y1 = np.ceil(q.max(0)).astype(int) + 2
    a = im[y0:y1, x0:x1]; loc = np.float32(q - (x0, y0)); tape = np.zeros(a.shape[:2], np.uint8); cv2.fillConvexPoly(tape, np.int32(loc), 1); tape = cv2.erode(tape, np.ones((3, 3), np.uint8), iterations=2)
    blue = cv2.GaussianBlur(a[..., 2] - a[..., 0], (0, 0), .8); ref = np.median(blue[tape > 0])
    old = cv2.dilate(((blue > ref + 7) & (tape > 0)).astype(np.uint8), np.ones((3, 3), np.uint8), iterations=2) * tape
    if text[0] == "3": cv2.circle(old, (618 - int(x0), 1037 - int(y0)), 3, 1, -1)          # дырочка читалась как точка после «кабинет»
    ok = ((tape > 0) & (old == 0)).astype(np.float32); k = lambda v: cv2.GaussianBlur(v, (0, 0), 5); paper = np.dstack([k(a[..., c] * ok) / np.maximum(k(ok), 1e-3) for c in range(3)])
    grain = (a - paper)[(ok > 0) & (np.abs(a - paper).max(2) < 14)]; fill = paper + grain[rng.integers(0, len(grain), a.shape[:2])]
    m = cv2.GaussianBlur(old.astype(np.float32), (0, 0), .7)[..., None]; b = a * (1 - m) + fill * m
    w = int(np.linalg.norm(q[1] - q[0])) * S; h = int(np.linalg.norm(q[3] - q[0])) * S; t = write(text, w, h)
    M = cv2.getPerspectiveTransform(np.float32([(0, 0), (w, 0), (w, h), (0, h)]), loc * S); big = cv2.warpPerspective(t, M, (a.shape[1] * S, a.shape[0] * S), flags=cv2.INTER_AREA)
    t = cv2.GaussianBlur(cv2.resize(big, (a.shape[1], a.shape[0]), interpolation=cv2.INTER_AREA), (0, 0), .45); t = np.clip(t * 1.2, 0, .86)[..., None] * (tape[..., None] > 0)
    res[y0:y1, x0:x1] = b * (1 - t) + INK * (paper / 185) * t
Image.fromarray(np.clip(res, 0, 255).round().astype(np.uint8)).save(OUT)
