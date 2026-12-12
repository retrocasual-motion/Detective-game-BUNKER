"""Приглушение знака VAULTLINE на кадре IS (автор 11.12: «не такие яркие… как будто им пару лет… не отвлекали от персонажей»).
Знак есть только там, где кадр отличается от base_EM (та же стена без знака). В Lab: цвет = стена + (знак − стена) × k,
светлота = знак × (1 − t) + стена × t. Где знака нет, кадр не меняется; края краски не дают каёмки (маска только «где знак», с запасом).
python mute_sign.py SIGN.png BASE.png OUT.png k t
"""
import sys, numpy as np, cv2

def run(sign, base, out, k, t):
    s8, b8 = cv2.imread(sign), cv2.imread(base)
    S = cv2.cvtColor(s8, cv2.COLOR_BGR2LAB).astype(float)
    B = cv2.cvtColor(b8, cv2.COLOR_BGR2LAB).astype(float)
    d = np.abs(s8.astype(float) - b8).mean(2)
    w = cv2.GaussianBlur(cv2.dilate((d > 4).astype(np.uint8), np.ones((5, 5))).astype(float), (0, 0), 1.5)[..., None]
    O = S.copy()
    O[..., 0] = S[..., 0] * (1 - t) + B[..., 0] * t
    O[..., 1:] = B[..., 1:] + (S[..., 1:] - B[..., 1:]) * k
    o = cv2.cvtColor(np.clip(O, 0, 255).astype(np.uint8), cv2.COLOR_LAB2BGR).astype(float)
    cv2.imwrite(out, np.clip(s8 * (1 - w) + o * w, 0, 255).astype(np.uint8))   # вне знака — пиксель в пиксель

if __name__ == "__main__":
    a = sys.argv[1:]; run(a[0], a[1], a[2], float(a[3]), float(a[4]))
