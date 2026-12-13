# Крупные предметы кадра (лоток PB-6, короб PB-5, пакет PB-2) -> вырезки по разнице с затемнённым столом. python cut_scene.py <media 45> <work> <tex>
import sys, json, cv2, numpy as np
D, O, T = sys.argv[1:4]; dim = cv2.imread(O + '/dim.png'); W, H = 2720, 1530; d = cv2.resize(dim, (W, H), interpolation=cv2.INTER_CUBIC).astype(np.float32); M = {}; V = [cv2.resize(d, (960, 540))]
for n, f, th in (('tray', 6, 30), ('box', 5, 30), ('bag', 2, 20)):
    a = cv2.imread(f'{D}/PB-{f}.jpg'); m = (np.abs(cv2.GaussianBlur(a, (0, 0), 2).astype(np.float32) - cv2.GaussianBlur(d, (0, 0), 2)).max(2) > th).astype(np.uint8)
    m = cv2.morphologyEx(m, cv2.MORPH_OPEN, np.ones((7, 7))); m = cv2.morphologyEx(m, cv2.MORPH_CLOSE, np.ones((61, 61))); m = cv2.morphologyEx(m, cv2.MORPH_OPEN, np.ones((9, 9)))
    c, _ = cv2.findContours(m, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE); c = max(c, key=cv2.contourArea); m[:] = 0; 
    if n == 'bag':      # плёнка почти прозрачна — контур вручную (пиксели кадра 1600 × 900)
        for q in ([(558,133),(1039,133),(1041,400),(1043,789),(800,788),(561,791),(558,500)], [(1030,198),(1046,203),(1063,224),(1079,256),(1094,290),(1082,298),(1064,262),(1048,236),(1030,224)], [(1085,274),(1134,272),(1274,396),(1203,474),(1061,344),(1060,311)]): cv2.fillPoly(m, [np.array([(x * 1.7, y * 1.7) for x, y in q], np.int32)], 1)
    else: cv2.fillPoly(m, [cv2.convexHull(c)], 1); m = cv2.erode(m, np.ones((7, 7)))
    al = np.clip((cv2.GaussianBlur(m.astype(np.float32), (0, 0), 1.6) - .25) / .5, 0, 1); x, y, w, h = cv2.boundingRect(m); x -= 4; y -= 4; w += 8; h += 8
    o = np.dstack([a, (al * 255).astype(np.uint8)])[y:y + h, x:x + w]; cv2.imwrite(f'{T}/{n}.webp', o, [cv2.IMWRITE_WEBP_QUALITY, 88]); M[n] = [x / W, y / H, w / W, h / H]
    V.append(cv2.resize(a * al[..., None] + np.array([90, 200, 60]) * (1 - al[..., None]), (960, 540)))
cv2.imwrite(T + '/room.jpg', dim, [cv2.IMWRITE_JPEG_QUALITY, 88]); cv2.imwrite(T + '/desk.jpg', cv2.imread(O + '/desk.png'), [cv2.IMWRITE_JPEG_QUALITY, 88])
j = json.load(open(T + '/meta.json')); j['scene'] = M; json.dump(j, open(T + '/meta.json', 'w')); print(M); cv2.imwrite(O + '/c.png', np.vstack([np.hstack(V[:2]), np.hstack(V[2:])]))
