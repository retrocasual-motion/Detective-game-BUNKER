# make_board.py — доска: найти на плоской картинке каждый лист и снимок, чтобы в сцене они стали отдельными тонкими вещами
# с настоящими тенями и кнопками. Вход — картинка доски, где листы лежат раздельно, без кнопок и теней (GEN55 BD2).
# Листы отличаются от пробки цветом: по этому признаку строится маска, у каждого пятна берётся наименьший охватывающий прямоугольник.
# Выход:
#   <tex>/board_a.jpg          — картинка доски, обрезанная под размер доски (с неё листы берут свой рисунок), 4096 по ширине;
#   <папка js>/board_items.js  — листы: центр (доли доски: u вправо, v вверх), ширина и высота (в долях ШИРИНЫ доски), поворот (рад), признак «листок-наклейка»;
#   <проверка>/board_mask.jpg  — прямоугольники поверх картинки.
# Пробка под листами — отдельная чистая фактура (cork_a.jpg, cork_n.png из GEN52).
# Запуск: python tools/make_board.py <картинка доски> <tex> <папка для board_items.js> <папка проверки> <ширина доски, м> <высота, м> [срез края = 0.012]
import sys, os, json, math, numpy as np, cv2
SRC, TEX, JSD, CHK = sys.argv[1:5]; BW, BH = float(sys.argv[5]), float(sys.argv[6])
INSET = float(sys.argv[7]) if len(sys.argv) > 7 else 0.012      # доля высоты, срезаемая с каждого края (кайма кадра, нарисованная рама)
img = cv2.imread(SRC); b = int(img.shape[0] * INSET); img = img[b:-b, b:-b]; h0, w0 = img.shape[:2]      # белая кайма сгенерированного кадра срезается
ch = min(h0, int(round(w0 * BH / BW))); cw = min(w0, int(round(ch * BW / BH))); y0, x0 = (h0 - ch) // 2, (w0 - cw) // 2; img = img[y0:y0 + ch, x0:x0 + cw]
W = min(cw, 8192); H = int(round(W * BH / BW)); img = cv2.resize(img, (W, H), interpolation=cv2.INTER_AREA)      # в полном разрешении генерации: к доске подходят вплотную
cv2.imwrite(os.path.join(TEX, 'board_a.jpg'), img, [cv2.IMWRITE_JPEG_QUALITY, 92])
s = 2048 / W; small = cv2.resize(img, None, fx=s, fy=s, interpolation=cv2.INTER_AREA); sm = cv2.GaussianBlur(small, (0, 0), 3); lab = cv2.cvtColor(sm, cv2.COLOR_BGR2LAB).astype(np.float32)
cork = np.median(lab.reshape(-1, 3), 0); L, A, Bc = lab[..., 0], lab[..., 1] - 128, lab[..., 2] - 128; chroma = np.hypot(A, Bc)
# пробка — насыщенный рыже-коричневый. Лист — то, что на неё не похоже: бумага и снимки почти без цвета, наклейки заметно желтее, белое заметно светлее
paper = (chroma < 11) | (Bc > 34) | (L > cork[0] + 30) | ((A < 2) & (chroma < 16))
m = paper.astype(np.uint8) * 255; m = cv2.morphologyEx(m, cv2.MORPH_OPEN, np.ones((9, 9), np.uint8)); m = cv2.morphologyEx(m, cv2.MORPH_CLOSE, np.ones((13, 13), np.uint8))
c0, _ = cv2.findContours(m, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE); m[:] = 0; cv2.drawContours(m, [c for c in c0 if cv2.contourArea(c) > 2200], -1, 255, -1)      # снимок с белой каймой заливается целиком
m = cv2.morphologyEx(m, cv2.MORPH_OPEN, np.ones((15, 15), np.uint8))                                       # тонкие перемычки между соседними листами рвутся
cs, _ = cv2.findContours(m, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE); items = []; vis = small.copy(); hsv = cv2.cvtColor(small, cv2.COLOR_BGR2HSV)
for c in cs:
    if cv2.contourArea(c) < 2200: continue
    (cx, cy), (rw, rh), ang = cv2.minAreaRect(c)
    if cv2.contourArea(c) < 0.86 * rw * rh:                              # несколько листов внахлёст: не прямоугольник, берётся контур целиком
        ce = cv2.approxPolyDP(c, 2.5, True)[:, 0, :].astype(np.float32); cm = ce.mean(0); ce = cm + (ce - cm) * 0.985
        items.append({'p': [[round(float(q[0] / (W * s)), 4), round(float(1 - q[1] / (H * s)), 4)] for q in ce]}); cv2.polylines(vis, [ce.astype(np.int32)], True, (255, 0, 255), 3); continue
    if ang > 45: ang -= 90; rw, rh = rh, rw
    if ang < -45: ang += 90; rw, rh = rh, rw
    rw -= 7; rh -= 7                                                 # чуть внутрь: по краю листа остаётся ореол пробки
    if rw < 30 or rh < 30: continue
    mk = np.zeros(m.shape, np.uint8); cv2.drawContours(mk, [c], -1, 255, -1); hh, ss, vv = [float(v) for v in cv2.mean(hsv, mask=mk)[:3]]
    note = 1 if (18 <= hh <= 36 and ss > 55 and rw * rh < 0.012 * m.shape[0] * m.shape[1]) else 0        # маленький жёлтый листок — наклейка: без кнопки
    items.append([round(cx / (W * s), 4), round(1 - cy / (H * s), 4), round(rw / (W * s), 4), round(rh / (W * s), 4), round(-math.radians(ang), 4), note])
    box = cv2.boxPoints(((cx, cy), (rw, rh), ang)).astype(np.int32); cv2.polylines(vis, [box], True, (0, 255, 255) if not note else (255, 200, 0), 3)
cv2.imwrite(os.path.join(CHK, 'board_mask.jpg'), vis, [cv2.IMWRITE_JPEG_QUALITY, 85])
open(os.path.join(JSD, 'board_items.js'), 'w', encoding='utf-8').write('// Листы на доске: [u, v, ширина, высота (в долях ширины доски), поворот (рад), наклейка] или { p: контур } для листов внахлёст. Собирает tools/make_board.py; руками не править.\nexport const BOARD_ITEMS = ' + json.dumps(items, separators=(',', ':')) + ';\n')
print('листов', len(items), 'из них наклеек', sum(i[5] for i in items if isinstance(i, list)), 'групп внахлёст', sum(1 for i in items if isinstance(i, dict)), 'пробка Lab', cork.round(1), 'картинка', (W, H))
