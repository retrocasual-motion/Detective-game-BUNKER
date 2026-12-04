# Gabriel and Mika, roll 08: three local re-photographs of GR-1 (18 cr. each): job -> GB_fix08.json; put -> GB_IS_M_v1.
import json, pathlib, sys, cv2, numpy as np
C = "E:/Projects/bunker-media/references/characters/"; O = C + "gabriel/interview_m_v1/"; H, W = 3072, 5504; K = W / 1920
B = {"a": (2100, 1532, 1540), "b": (3080, 780, 760), "c": (380, 1972, 1100)}   # crop: x, y, side (4K px)
P = {"a": "Remove the plaster from the finger of the hand lying on the thigh: bare natural skin, a short nail and knuckle creases there. The jeans are whole: the torn white patches and frayed spots become ordinary worn blue denim with the same folds.",
     "b": "The plaster on the index finger is a real used fabric adhesive bandage: thin, soft, skin-coloured, wrapped tightly around the last joint of the finger and following its shape, slightly frayed at the edge, not wider than the finger, not a ring, not a tube; the fingertip above it is normal and as wide as the neighbouring fingertips.",
     "c": "The hands in the lap get natural anatomy: five separate fingers on each hand, the right hand loosely holds the blue ballpoint pen; only two thin plain silver rings at the base of two fingers, no ring near a nail; short nails with slightly chipped black polish."}
if sys.argv[1] == "job":
    im = cv2.imread(O + "GR-1.png"); refs, jobs = {}, []
    for k, (x, y, n) in B.items():
        cv2.imwrite(O + f"_fix_{k}.png", im[y:y + n, x:x + n]); refs[k.upper()] = O + f"_fix_{k}.png"
        jobs.append({"label": f"GX-{k}", "refs": [k.upper()], "prompt": f"GX-{k} (label for the list only, do not draw it). Image 1 is a crop of a real photograph. Photograph exactly the same picture again: the same framing, position, size, light, colours, sharpness and film grain, every contour stays in place. Only this changes: {P[k]} Nothing else changes. No text."})
    (pathlib.Path(__file__).parent / "GB_fix08.json").write_text(json.dumps({"outDir": O, "resolution": "2K", "aspect": "1:1", "refs": refs, "jobs": jobs}, ensure_ascii=False, indent=2), encoding="utf-8")
else:
    o = cv2.imread(O + "GR-1.png").astype(np.float32); G = lambda a: cv2.GaussianBlur(cv2.cvtColor(np.uint8(np.clip(cv2.resize(a, (600, 600), interpolation=cv2.INTER_AREA), 0, 255)), 6), (0, 0), 1.5)
    for k, M in (("a", [[(45, 560), (110, 450), (260, 480), (262, 660), (45, 640)], [(5, 640), (330, 640), (320, 798), (5, 798)], [(545, 480), (660, 490), (765, 640), (782, 798), (560, 798), (540, 600)]]), ("b", [[(240, 60), (338, 60), (338, 260), (240, 260)]])):      # masks in an 800-px crop
        x, y, n = B[k]; t = o[y:y + n, x:x + n]; g = cv2.resize(cv2.imread(O + f"GX-{k}.png"), (n, n), interpolation=cv2.INTER_AREA).astype(np.float32); m = np.zeros((800, 800), np.uint8)
        for p in M: cv2.fillPoly(m, [np.int32(p)], 255)
        A = np.eye(2, 3, dtype=np.float32); cc, A = cv2.findTransformECC(G(t), G(g), A, cv2.MOTION_AFFINE, (3, 300, 1e-7), cv2.resize(255 - m, (600, 600)), 5); print(k, round(cc, 4)); A[:, 2] *= n / 600
        g = cv2.warpAffine(g, A, (n, n), flags=cv2.INTER_LANCZOS4 | cv2.WARP_INVERSE_MAP, borderMode=cv2.BORDER_REPLICATE); q = cv2.resize(m, (n, n)) == 0
        g *= (t[q].mean(0) / g[q].mean(0)); w = cv2.GaussianBlur(cv2.resize(m, (n, n)).astype(np.float32) / 255, (0, 0), n / 130)[..., None]; o[y:y + n, x:x + n] = t * (1 - w) + g * w
    # no crease between the eyebrows: its middle frequencies are flattened, the pores stay
    q = o[480:740, 2620:2900]; m = np.zeros(q.shape[:2], np.uint8); cv2.ellipse(m, (133, 138), (34, 66), 0, 0, 360, 255, -1); m = cv2.GaussianBlur(m.astype(np.float32) / 255, (0, 0), 12)[..., None]; q -= (cv2.GaussianBlur(q, (0, 0), 3) - cv2.GaussianBlur(q, (0, 0), 30)) * m * .85
    # the plaster is a little lighter than the skin: it is his mark and must be seen in the frame
    m = np.zeros((H, W), np.uint8); cv2.fillPoly(m, [np.int32([(3337, 911), (3385, 915), (3386, 982), (3333, 978)])], 255); o *= 1 + cv2.GaussianBlur(m.astype(np.float32) / 255, (0, 0), 2.2)[..., None] * np.float32([.26, .28, .16])
    # the wall colour and light of the room plate
    s = lambda a: cv2.resize(a, (1920, 1080), interpolation=cv2.INTER_AREA); Z = lambda a, e: cv2.GaussianBlur(a, (0, 0), e)
    p = s(cv2.imread("E:/Projects/bunker-media/references/locations/interview_set/v1/IS_M_window_empty.png")).astype(np.float32); r = s(o); w = np.ones((1080, 1920), np.float32); w[90:, :1330] = 0; w[90:420, 450:800] = 1; w[90:380, :150] = 1
    f = (Z(p * w[..., None], 60) + 1e-3 * Z(p * w[..., None], 260)) / (Z(r * w[..., None], 60) + 1e-3 * Z(r * w[..., None], 260) + 1e-6); l = f.mean(2, keepdims=True); f = l * (f / l) ** .9; f[:, :1330] = np.minimum(f[:, :1330], f[200:360, 500:760].mean((0, 1)) * 1.02); f = Z(f, 40)
    o *= cv2.resize(f, (W, H), interpolation=cv2.INTER_CUBIC)
    # the soft shadow on the wall to the left of each person, as in the other rolls: smooth, only skin and colourful cloth are left out
    r = s(o); Y, X = np.mgrid[:1080, :1920].astype(np.float32); m = Z(np.clip((58 - (r.max(2) - r.min(2))) / 18, 0, 1), 1.5)
    d = sum(a * np.exp(-((X - x) / sx) ** 2 - np.abs((Y - y) / sy) ** 2.5) for a, x, y, sx, sy in ((.24, 645, 860, 110, 440), (.17, 0, 860, 110, 420)))
    o *= 1 - cv2.resize(d * m, (W, H), interpolation=cv2.INTER_CUBIC)[..., None] * np.float32([.9, 1.03, 1.]); o = np.uint8(np.clip(o + .5, 0, 255)); cv2.imwrite(O + "GB_IS_M_v1.png", o); cv2.imwrite(O + "GB_IS_M_v1_1080.png", s(o))
    c = s(cv2.imread(C + "adam/interview_m_v1/AD_IS_M_1_c.png")); cv2.imwrite(".preview/rost/_a.jpg", np.vstack([s(o), c]), [1, 93])
