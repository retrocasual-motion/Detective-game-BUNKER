# A fire engine on the parking lot: white Seagrave pumper, Denver 1980 (reference: 5280fire.com, references/vehicles/fire_engine_1980s).
# Inside the picture the generator always puts it too close (RX-1, RX-2), so it is photographed alone on green and set in place here.
# python newspaper4.py job LABEL -> RH_steps8.json; kie_quick; python newspaper4.py put LABEL -> RH_newspaper_v4.png
import json, sys
import cv2, numpy as np
R = "E:/Projects/bunker-media/references/"; B = R + "characters/richard/steps_v3/"; k = 4992 / 1800
if sys.argv[1] == "job":
    v = cv2.imread(R + "vehicles/fire_engine_1980s/denver_seagrave_1980_b.jpg").astype(np.float32); u = 2 / 3
    for x1, y1, x2, y2 in ((172, 315, 272, 392), (300, 308, 392, 334)): v[int(y1 * u):int(y2 * u), int(x1 * u):int(x2 * u)] = np.median(v[int(y1 * u):int(y2 * u), int(x1 * u):int(x2 * u)], (0, 1))
    cv2.imwrite(B + "engine_ref.png", cv2.resize(v[:, ::-1], None, fx=2.5, fy=2.5, interpolation=cv2.INTER_CUBIC))
    P = ("A new photograph of this fire engine alone: white American Seagrave pumper of 1980, exactly the same view from the side, cab on the right, the whole vehicle inside the picture from bumper to rear step, the same proportions, rounded cab, round headlights, beacon and siren on the roof, pump panel, hoses on top, deck gun. "
         "Soft even light of an overcast winter day, no hard shadows, slightly dirty lower panels from wet road. The background and the ground are one flat pure green colour without shadows. Plain white doors: no lettering, no numbers, no logos. No people.")
    json.dump({"outDir": B, "aspect": "3:2", "jobs": [{"label": sys.argv[2], "model": "seedream-edit", "ref": B + "engine_ref.png", "prompt": P}]}, open("design/characters/richard/RH_steps8.json", "w", encoding="utf-8"), ensure_ascii=False, indent=2)
else:
    o = cv2.imread(B + "RH_newspaper_v3.png").astype(np.float32); s = cv2.imread(B + sys.argv[2] + ".png"); q = s.shape[1] / 1500
    Z, RX, GY = .36, 527, 655  # 1800-wide picture px per 1500-wide source px; the bumper; the ground under the front wheel
    U = [(-9, -9), (1509, -9), (1509, 655), (1482, 668), (1482, 735), (1395, 748), (1272, 757), (1230, 757), (1224, 785), (1205, 828), (1165, 862), (1120, 875), (1075, 875), (1030, 858), (985, 820), (958, 775), (942, 848), (900, 835), (905, 775), (742, 766), (640, 775), (540, 805), (240, 815), (140, 806), (50, 800), (30, 828), (-9, 856)]
    h = cv2.cvtColor(s, cv2.COLOR_BGR2HSV); green = (abs(h[..., 0].astype(int) - 70) < 22) & (h[..., 1] > 75) & (h[..., 2] > 60)
    m = cv2.fillPoly(np.zeros(s.shape[:2], np.uint8), [np.int32([(x * q, y * q) for x, y in U])], 255); m[green] = 0; m = cv2.morphologyEx(m, cv2.MORPH_OPEN, np.ones((7, 7), np.uint8))
    n, lab, st, _ = cv2.connectedComponentsWithStats(m); m = np.uint8(lab == 1 + st[1:, 4].argmax()) * 255; m = cv2.erode(cv2.morphologyEx(m, cv2.MORPH_CLOSE, np.ones((15, 15), np.uint8)), np.ones((5, 5), np.uint8))
    g = cv2.cvtColor(s, 6).astype(np.float32); S = Z * k / q; M = np.float32([[S, 0, (RX - 1480 * Z) * k], [0, S, (GY - 875 * Z) * k]]); sz = (o.shape[1], o.shape[0])
    L = lambda i: cv2.warpAffine(cv2.GaussianBlur(i, (0, 0), max(.45 / S, .1)), M, sz, flags=cv2.INTER_LINEAR)
    b = 6.5; a = m.astype(np.float32) / 255; f, a = cv2.GaussianBlur(L(g * a), (0, 0), b), cv2.GaussianBlur(L(a), (0, 0), b); f = f / np.maximum(a, .02) * .83 + 8
    sh = cv2.fillPoly(np.zeros(o.shape[:2], np.uint8), [np.int32([((RX + (x - 1480) * Z) * k, (GY + (y - 875) * Z) * k) for x, y in ((-60, 740), (1440, 720), (1410, 835), (1235, 868), (-60, 868))])], 255)
    sh = cv2.GaussianBlur(sh.astype(np.float32) / 255, (0, 0), 11)[..., None] * .93
    rail = np.zeros(o.shape[:2], np.uint8)
    for l in (((-8, 474), (172, 713), (325, 893)), ((-8, 735), (280, 1020))): cv2.polylines(rail, [np.int32([(x * k, y * k) for x, y in l])], False, 255, round(22 * k))
    rail[:, round(557 * k):] = 255; w = (1 - cv2.GaussianBlur(rail.astype(np.float32) / 255, (0, 0), 2))[..., None]
    gr = (cv2.GaussianBlur(np.random.default_rng(3).normal(0, 11, a.shape).astype(np.float32), (0, 0), 1.3) * 1.7)[..., None]
    r = o * (1 - sh) + (o * .1 + 14 + gr * .6) * sh; r = r * (1 - a[..., None]) + (f[..., None] + gr) * a[..., None]; r = np.uint8(np.clip(o * (1 - w) + r * w + .5, 0, 255))
    cv2.imwrite(B + "RH_newspaper_v4.png", r); cv2.imwrite(".preview/rost/n2.jpg", cv2.resize(r, (1800, 1200), interpolation=cv2.INTER_AREA), [1, 94]); cv2.imwrite(".preview/rost/n3.jpg", cv2.resize(r[1000:2200, :1700], (1700, 1200)))
