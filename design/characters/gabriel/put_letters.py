# Puts the lettering of the workshop on the blank T-shirt. The ink follows the folds (the brightness bends it a little) and keeps the cloth under it.
import sys, cv2, numpy as np
from PIL import Image
L = "E:/Projects/bunker-media/references/characters/gabriel/letters_v1/"
INK = np.float32((52, 44, 52))                                              # BGR: faded brown-black
def put(im, k, cx, cy, width, angle=0, squeeze=1, strength=.72, bend=1.0):  # centre and width of the 2400x1600 drawing in pixels of im
    m = cv2.imdecode(np.fromfile(L + f"GL{k}.png", np.uint8), 0); m = cv2.GaussianBlur(m, (0, 0), max(.1, 2400 / width * .4)); s = width / 2400
    T = cv2.getRotationMatrix2D((1200, 800), angle, s); T[0] *= 1; T[:, 2] += (cx - 1200, cy - 800); T[0] = (T[0] - (0, 0, cx)) * squeeze + (0, 0, cx)
    h, w = im.shape[:2]; a = cv2.warpAffine(m, T, (w, h), flags=cv2.INTER_AREA).astype(np.float32) / 255
    g = cv2.GaussianBlur(cv2.cvtColor(im, cv2.COLOR_BGR2GRAY).astype(np.float32), (0, 0), width / 90); gx, gy = cv2.Sobel(g, 5, 1, 0) * bend, cv2.Sobel(g, 5, 0, 1) * bend; c = width / 120
    X, Y = np.meshgrid(np.arange(w, dtype=np.float32), np.arange(h, dtype=np.float32)); a = cv2.remap(a, X + np.clip(gx * .35, -c, c), Y + np.clip(gy * .35, -c, c), cv2.INTER_LINEAR)
    f = im.astype(np.float32); sh = g[..., None] / max(g[int(cy), int(cx)], 1); t = cv2.GaussianBlur(f, (0, 0), 2.5); ink = INK * sh + (f - t) * .6; a = (a * strength)[..., None]
    return np.uint8(np.clip(f * (1 - a) + ink * a + .5, 0, 255))
if __name__ == "__main__":
    im = cv2.imread("E:/Projects/bunker-media/references/characters/gabriel/sheet_v1/GB_body_front_v2.png"); r = []
    for k in (1, 2, 3):
        o = put(im, k, 838, 860, 400 if k < 3 else 440)[230:1130, 438:1238]; o = cv2.resize(o, None, fx=1.1, fy=1.1, interpolation=cv2.INTER_CUBIC); cv2.putText(o, f"GL{k}", (16, 48), 0, 1.4, (255, 255, 255), 4, cv2.LINE_AA); r.append(o)
    cv2.imwrite(".preview/gabriel_letters/nadpisi.jpg", np.hstack(r), [1, 94])
