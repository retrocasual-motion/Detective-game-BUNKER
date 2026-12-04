# Master of Nik's tattoo: the flat drawing of NT6 plus the two missing outer flames (Royal Engineers: nine). Output: ink mask (white = ink) and a paper preview.
import cv2, numpy as np
def spline(p, n=400):  # Catmull-Rom through the points
    q = np.vstack([2 * p[0] - p[1], p, 2 * p[-1] - p[-2]]); o = []
    for t in np.linspace(0, len(p) - 1 - 1e-6, n):
        i = int(t); f = t - i; a, b, c, d = q[i:i + 4]
        o.append(.5 * (2 * b + (c - a) * f + (2 * a - 5 * b + 4 * c - d) * f**2 + (3 * b - a - 3 * c + d) * f**3))
    return np.array(o).T
D = "E:/Projects/bunker-media/references/characters/nik/tattoo_v1/"
g = cv2.imread(D + "NT6.png", 0); g = cv2.resize(g[:, :g.shape[1] // 2 - 4], (1376, 1536), interpolation=cv2.INTER_CUBIC).astype(np.float32)
ink = np.clip((205 - g) / 150, 0, 1); ink[:, 1300:] = 0; ink[:120] = 0; ink[1410:] = 0
new = np.zeros_like(ink)
def stroke(pts, w0, w1, flip):
    p = np.array(pts, float)
    if flip: p[:, 0] = 1379 - p[:, 0]
    u = np.linspace(0, 1, 400); x, y = spline(p)
    x = x + 1.2 * np.sin(u * 23 + flip); y = y + 1.2 * np.sin(u * 17 + 2 + flip)
    for a in range(399): cv2.line(new, (int(x[a] * 8), int(y[a] * 8)), (int(x[a + 1] * 8), int(y[a + 1] * 8)), 1.0, int(round(w0 + (w1 - w0) * u[a])), cv2.LINE_AA, 3)
for f in (0, 1):
    stroke([(592, 724), (520, 713), (440, 704), (388, 668), (352, 614), (290, 582)], 7, 9, f)           # upper edge to the tip
    stroke([(290, 582), (326, 632), (338, 690), (382, 740), (455, 757), (590, 744)], 9, 8, f)           # lower edge back to the collar
    stroke([(318, 600), (356, 652), (376, 696), (430, 728), (545, 735)], 4, 5, f)                        # inner line
ink = np.maximum(ink, new * .93)
cv2.imwrite(D + "NK_tattoo_ink.png", (ink[110:1420, 280:1100] * 255).astype(np.uint8))
cv2.imwrite(D + "NK_tattoo_flat.png", cv2.merge([244 - ink * 215, 248 - ink * 218, 250 - ink * 220]).astype(np.uint8))
