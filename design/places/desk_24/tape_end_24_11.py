"""24-11: смазанный конец ленты у ручки — ровная чёрная полоса, уходящая за ручку. python tape_end_24_11.py SRC OUT"""
import sys, numpy as np, cv2
from PIL import Image
a = np.asarray(Image.open(sys.argv[1]).convert('RGB')).astype(np.float32); X, Y = 1440, 1580; c = a[Y:Y + 160, X:X + 240].copy(); k = 8
def poly(p):
    m = np.zeros((160 * k, 240 * k), np.uint8); cv2.fillPoly(m, [np.int32([[(x - X) * k, (y - Y) * k] for x, y in p])], 255)
    return cv2.GaussianBlur(cv2.resize(m, (240, 160), interpolation=cv2.INTER_AREA).astype(np.float32) / 255, (0, 0), .9)
yy, xx = np.mgrid[:160, :240]; knob = np.clip(np.hypot(xx + X - 1490, yy + Y - 1659) - 51.5, 0, 1)
blk = np.median(c[60:100, 135:150].reshape(-1, 3), 0); yel = np.median(c[70:100, 185:205].reshape(-1, 3), 0); rng = np.random.default_rng(3).normal(0, 2.2, (160, 240, 1))
print(blk, yel)
for p, col in (([(1574, 1697), (1627, 1631), (1660, 1634), (1640, 1699)], yel), ([(1515, 1622), (1627, 1630), (1574, 1697), (1515, 1693)], blk)):
    m = (poly(p) * knob)[..., None]
    if col is yel: m = m * np.clip((1628 - (xx + X)) / 10, 0, 1)[..., None]
    c = c * (1 - m) + (col + rng) * m
a[Y:Y + 160, X:X + 240] = c; Image.fromarray(np.clip(a + .5, 0, 255).astype(np.uint8)).save(sys.argv[2])
