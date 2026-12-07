# Kate, video 04: the generator paled her freckles. Existing small warm-dark spots on the open skin of the face are made
# stronger (nothing new is drawn). Run after fix_envelope.py: python freckles_back.py -> KT_IS_M_1_e.png + 1080 copy
import cv2
import numpy as np

D = "E:/Projects/bunker-media/references/characters/kate/interview_m_v1/"
im = cv2.imdecode(np.fromfile(D + "KT_IS_M_1_d.png", np.uint8), 1)
X, Y, W, H = 2350, 180, 800, 920
c = im[Y:Y + H, X:X + W].astype(np.float32)
m = np.zeros((H, W), np.float32)
P = lambda x, y: (int((x - 1000) / .969), int((y - 1069) / .969))
cv2.ellipse(m, P(1400, 1580), (225, 310), 0, 0, 360, 1, -1)
for a, b in [((1180, 1415), (1350, 1566)), ((1415, 1415), (1600, 1566)), ((1290, 1712), (1500, 1800)), ((1325, 1630), (1465, 1695))]:
    cv2.rectangle(m, P(*a), P(*b), 0, -1)
cv2.fillPoly(m, [np.int32([P(1100, 1200), P(1480, 1230), P(1200, 1440), P(1100, 1480)])], 0)    # fringe
m = cv2.GaussianBlur(m, (0, 0), 12)
m *= np.clip((700 - np.arange(H)) / 150, .15, 1)[:, None]            # the lower face stays quiet: spots there read as acne
cv2.ellipse(m, P(1400, 1610), (62, 60), 0, 0, 360, .35, -1)           # sides of the nose: shading, not freckles
m[:, :] = cv2.GaussianBlur(m, (0, 0), 6)
m[(cv2.GaussianBlur(im[Y:Y + H, X:X + W], (0, 0), 8).mean(2) < 125)] = 0   # hair edge
m = cv2.GaussianBlur(m, (0, 0), 4)
g = c[..., 1] * .7 + c[..., 0] * .3                                   # freckles are darkest in green and blue
band = cv2.GaussianBlur(g, (0, 0), 2.2) - cv2.GaussianBlur(g, (0, 0), 7)
spot = np.clip(-band - 1.2, 0, 9) * m
c -= spot[..., None] * np.float32([1.7, 1.45, .7])
im[Y:Y + H, X:X + W] = np.clip(c, 0, 255).astype(np.uint8)
cv2.imencode(".png", im)[1].tofile(D + "KT_IS_M_1_e.png")
cv2.imencode(".png", cv2.resize(im, (1920, 1080), interpolation=cv2.INTER_AREA))[1].tofile(D + "KT_IS_M_1_e_1080.png")
old = cv2.imdecode(np.fromfile(D + "KT_IS_M_1_d.png", np.uint8), 1)[Y:Y + H, X:X + W]
cv2.imencode(".png", np.hstack([old, im[Y:Y + H, X:X + W]]))[1].tofile(D + "_a.png")
