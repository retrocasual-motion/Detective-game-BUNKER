# The newspaper photo of 1987: chosen frame RV-3; the rescuer is softer (moving, out of focus), the torn cuff is gone. -> steps_v3/RH_newspaper_v1.png
import cv2, numpy as np
B = "E:/Projects/bunker-media/references/characters/richard/steps_v3/"
im = cv2.imread(B + "RV-3.png").astype(np.float32); k = 4992 / 1800; H = im.shape[:2]
gr = cv2.GaussianBlur(np.random.default_rng(1).normal(0, 11, H).astype(np.float32), (0, 0), 1.3)[..., None] * 1.6  # film grain for the softened places
MAN = [(1140, -30), (1255, -30), (1262, 30), (1350, 80), (1402, 170), (1395, 235), (1365, 290), (1372, 400), (1315, 430), (1315, 520), (1305, 722), (1232, 722), (1235, 580), (1150, 490), (1140, 370), (1080, 290), (1070, 190), (1095, 90), (1140, 60)]
w = cv2.GaussianBlur(cv2.fillPoly(np.zeros(H, np.uint8), [np.int32([(x * k, y * k) for x, y in MAN])], 255).astype(np.float32) / 255, (0, 0), 4.5 * k)[..., None]
o = im * (1 - w) + (cv2.GaussianBlur(im, (0, 0), 9) + gr) * w
x0, y0 = int(960 * k) - 480, int(1010 * k) - 480; p = o[y0:y0 + 960, x0:x0 + 960]
zone = cv2.fillPoly(np.zeros((960, 960), np.uint8), [np.int32([(692, 672), (770, 690), (850, 715), (850, 830), (690, 830), (722, 772), (724, 757), (710, 750), (704, 712)])], 255)
f = cv2.dilate(np.uint8((cv2.GaussianBlur(p, (0, 0), 2)[..., 0] > 34) & (zone > 0)) * 255, np.ones((9, 9), np.uint8)) & zone
q = np.minimum(cv2.inpaint(np.uint8(np.clip(p, 0, 255)), f, 7, cv2.INPAINT_TELEA).astype(np.float32), 15) + gr[y0:y0 + 960, x0:x0 + 960] * .35
a = cv2.GaussianBlur(f.astype(np.float32) / 255, (0, 0), 2.5)[..., None]; p[:] = p * (1 - a) + q * a
o = np.uint8(np.clip(o, 0, 255)); cv2.imwrite(B + "RH_newspaper_v1.png", o)
cv2.imwrite(".preview/rost/n.jpg", cv2.resize(o, (1800, 1200), interpolation=3), [1, 94])
cv2.imwrite(".preview/rost/nz.jpg", np.hstack([cv2.resize(o[0:2100, 2800:4100], (594, 960), interpolation=3), o[y0:y0 + 960, x0:x0 + 960]]))
