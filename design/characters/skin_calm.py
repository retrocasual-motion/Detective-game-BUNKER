# Dark specks on chosen areas of skin are filled from the skin around them; lines and everything outside the zones stay. q - scale (1 for 2K heads, 1.7 for 4K ones).
import cv2, numpy as np
def G(a, s): return cv2.GaussianBlur(a, (0, 0), s)
def K(n): return cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (int(n) | 1, int(n) | 1))
def calm(im, *zones, q=1.0):                             # zones: x, y, rx, ry, angle
    f = im.astype(np.float32); z = np.zeros(im.shape[:2], np.float32)
    for x, y, a, b, t in zones: cv2.ellipse(z, (x, y), (a, b), t, 0, 360, 1, -1)
    lab = cv2.cvtColor(f / 255, cv2.COLOR_BGR2LAB); w = G(lab, 3 * q); skin = ((w[..., 1] > 4) & (w[..., 2] > 5) & (w[..., 0] > 20)).astype(np.uint8)
    z = G(z, 22 * q) * G(cv2.erode(skin, K(17 * q)).astype(np.float32), 5 * q); L = lab[..., 0]; s = G(L, 1.1 * q)
    c = G(cv2.morphologyEx(s, cv2.MORPH_CLOSE, K(15 * q)), 3 * q); c -= G(c, 18 * q) - G(L, 18 * q)           # the light of the place stays
    dark = np.clip((c - s) / 1.2, 0, 1); dark = G(cv2.dilate(dark, K(3 * q)), q); grain = np.clip(L - G(L, 1.2 * q), -.8, .8)
    lab[..., 0] = L + (c + grain * .9 - L) * dark * z * .9; n = G(skin.astype(np.float32), 14 * q) + 1e-3
    for i in (1, 2): lab[..., i] += (G(lab[..., i] * skin, 14 * q) / n - lab[..., i]) * skin * z * .6
    return (cv2.cvtColor(lab, cv2.COLOR_LAB2BGR).clip(0, 1) * 255 + .5).astype(np.uint8)
