# Lea: both faces on one canvas (1400 x 1600, pupils at (450, 640) and (950, 640)) - helper of morph.py
import cv2
import numpy as np

S = "E:/Projects/bunker-media/references/characters/lea/sheet_v1/"
PUP = {"LE-M7": ((1484, 1921), (2160, 1921)), "LE-P5": ((1488, 1832), (2032, 1832))}
L, R = (450, 640), (950, 640)


def canvas(name):
    im = cv2.imread(S + name + ".png")
    (a, b), (c, d) = PUP[name]
    k = (R[0] - L[0]) / np.hypot(c - a, d - b)
    t = -np.arctan2(d - b, c - a)
    M = np.array([[k * np.cos(t), -k * np.sin(t), 0], [k * np.sin(t), k * np.cos(t), 0]])
    M[:, 2] = np.array(L) - M[:, :2] @ np.array([a, b])
    return cv2.warpAffine(im, M, (1400, 1600), flags=cv2.INTER_AREA if k < 1 else cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE), M


if __name__ == "__main__":
    for n in PUP:
        c, _ = canvas(n)
        for v in range(0, 1600, 50):
            if v < 1400:
                cv2.line(c, (v, 0), (v, 1600), (0, 255, 255) if v % 100 == 0 else (120, 200, 200), 1)
            cv2.line(c, (0, v), (1400, v), (0, 255, 255) if v % 100 == 0 else (120, 200, 200), 1)
            if v % 100 == 0:
                cv2.putText(c, str(v), (2, v - 3), 0, .7, (0, 0, 255), 2)
                cv2.putText(c, str(v), (v + 2, 20), 0, .7, (0, 0, 255), 2)
        cv2.imwrite(".preview/lea_probes2/_g_" + n + ".jpg", c)
