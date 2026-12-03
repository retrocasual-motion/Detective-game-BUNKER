# Accidental ballpoint strokes on skin (Mika's hint, 04.12): a thin blue-violet line that skips in the skin grooves, starts with a dot
# of ink and fades out at the end. Used by clean_sheet.py and finish_video06.py.
import cv2
import numpy as np

INK = np.array([.60, .24, .22], np.float32)                      # what a solid line lets through, BGR


def reskin(a, mask, s=4., soft=2):                               # take a colour spot out, keep the skin texture: the colour is stretched from the border
    ys, xs = np.where(mask); q = int(s * 6)
    sl = np.s_[ys.min() - q:ys.max() + q, xs.min() - q:xs.max() + q]
    out = a.astype(np.float32).copy(); b = out[sl].copy(); k = mask[sl] == 0
    ok = k.astype(np.float32)[..., None]
    low = cv2.GaussianBlur(b * ok, (0, 0), s) / (cv2.GaussianBlur(ok, (0, 0), s)[..., None] + 1e-4)      # border colour without the spot
    z = np.where(k[..., None], low, low[k].mean(0)).astype(np.float32)
    for r in (16, 8, 4, 2, 1):
        for _ in range(300):
            z = cv2.blur(z, (2 * r + 1, 2 * r + 1)); z[k] = low[k]
    f = z + (b - cv2.GaussianBlur(b, (0, 0), s))
    w = cv2.GaussianBlur(1 - ok[..., 0], (0, 0), soft)[..., None]
    out[sl] = b * (1 - w) + f * w
    return out


def stroke(a, p0, p1, bend=0., width=4., dark=.8, seed=0):       # p0 -> p1 in pixels; bend = sagitta in parts of the length
    rng = np.random.default_rng(seed)
    p0, p1 = np.float32(p0), np.float32(p1)
    d = p1 - p0; L = float(np.hypot(*d)); nrm = np.array([-d[1], d[0]]) / L
    x0, y0 = (np.minimum(p0, p1) - L * .4 - 12).astype(int); x1, y1 = (np.maximum(p0, p1) + L * .4 + 12).astype(int)
    b = a[y0:y1, x0:x1].astype(np.float32); S = 4                # drawn four times larger
    n = int(L * S); t = np.linspace(0, 1, n)
    wob = cv2.GaussianBlur(np.interp(t, np.linspace(0, 1, 6), rng.normal(0, width * .25, 6))[None].astype(np.float32), (0, 0), n / 12, borderType=cv2.BORDER_REPLICATE)[0]
    xy = p0 + d * t[:, None] + nrm * (bend * L * 4 * t * (1 - t) + wob)[:, None]
    run = np.interp(t, np.linspace(0, 1, 14), rng.uniform(.6, 1, 14)) * np.clip((1 - t) / .45, 0, 1) ** .7 * np.clip(.55 + t * 6, 0, 1)
    m = np.zeros((b.shape[0] * S, b.shape[1] * S), np.float32)
    for (x, y), v in zip((xy - (x0, y0)) * S, run):
        r = max(width * S / 2 * (.65 + .35 * v), 1)
        cx, cy = int(x), int(y); q = int(r + 2); yy, xx = np.mgrid[cy - q:cy + q + 1, cx - q:cx + q + 1]
        s = np.clip(r - np.hypot(xx - x, yy - y) + .5, 0, 1) * v
        m[cy - q:cy + q + 1, cx - q:cx + q + 1] = np.maximum(m[cy - q:cy + q + 1, cx - q:cx + q + 1], s)
    m = cv2.resize(m, (b.shape[1], b.shape[0]), interpolation=cv2.INTER_AREA)
    g = b.mean(2); rel = g - cv2.GaussianBlur(g, (0, 0), max(width * .8, 1.2)); rel /= rel.std() + 1e-3      # ridges take the ink, grooves do not
    m *= np.clip(.85 + rel * .22 + cv2.GaussianBlur(rng.normal(0, 1, g.shape).astype(np.float32), (0, 0), 1.2) * .35, .15, 1.1)
    m = (cv2.GaussianBlur(m, (0, 0), max(width * .13, .45)) + .10 * cv2.GaussianBlur(m, (0, 0), width * .7)) * dark      # a little ink soaks in
    out = a.astype(np.float32).copy()
    out[y0:y1, x0:x1] = b * (1 - np.clip(m, 0, 1)[..., None] * (1 - INK))
    return out
