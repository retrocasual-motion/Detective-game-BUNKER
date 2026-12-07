# Second pass for the frames whose faces had dots, crumbs or plastic skin: Dan, Nik, Lea, Gabriel. Seedream 4.5 edit, 6.5 cr. each.
# The head crop is given SMALL (old dots do not survive), the skin comes from the clean portrait of skin_refresh_v1. See SKIN.md.
# Run: python face_detail2.py job [DN NK ...] [round]; kie_quick; python face_detail2.py put DN_r1 ...
import json, pathlib, sys
import cv2, numpy as np
C = "E:/Projects/bunker-media/references/characters/"; S = C + "skin_refresh_v1/"; O = C + "face_detail_v2/"; N = 960
# frame in, frame out, clean portrait, head middle (full px), words
V = {"DN": ("dan/interview_m_v1/DN_IS_M_v2", "dan/interview_m_v1/DN_IS_M_v3", "DN_P4", (2733, 590), "a heavy fair-skinned man of 42 with thin short hair, clean-shaven"),
     "NK": ("nik/interview_m_v1/NK_IS_M_v5", "nik/interview_m_v1/NK_IS_M_v6", "NK_P4", (2746, 920), "a lean man of 41 with a thin pale scar on the forehead, clean-shaven"),
     "LE": ("lea/interview_m_v2/LE_IS_M_v4", "lea/interview_m_v2/LE_IS_M_v5", "LE_P1", (2829, 749), "a woman of 35 with wavy black hair, pale skin and her own light natural freckles on the nose and the upper cheeks, small soft lines under the eyes"),
     "GB": ("gabriel/interview_m_v1/GB_IS_M_solo", "gabriel/interview_m_v1/GB_IS_M_solo2", "GB_P1", (2733, 711), "a brown-skinned man of 34 with exactly the same thick combed black hair")}
# One reference only: with the clean portrait as Image 2 the head turned to three quarters (r1); the words "turn of the head" do the same.
P = ("Sharpen this soft picture into a real sharp photograph of the same person ({w}). Full frontal face, looking straight into the lens. Keep the composition, face shape, features, expression, hair outline, collar, wall, light and colours exactly the same and in the same place; only the fine surface is new: "
     "real dry matte human skin with fine visible pores and natural soft unevenness, not retouched, not airbrushed, no make-up, no oily shine, no separate dots, specks and flakes, single hairs, clear irises. Unretouched RAW photograph, no text.")
WIDE = {"LE": (("lea/interview_m_v2/LE_IS_W_v2", "lea/interview_m_v2/LE_IS_W_v3"), (2809, 671)), "NK": (("nik/interview_m_v1/NK_IS_W_v5", "nik/interview_m_v1/NK_IS_W_v6"), (2763, 740)),
        "GB": (("gabriel/interview_m_v1/GB_IS_W_solo", "gabriel/interview_m_v1/GB_IS_W_solo2"), (2752, 626))}
# The defects that the generator copies are taken out of the input first: white crumbs round Dan's mouth, the shine on Gabriel's skin.
def clean(k, c):
    c = c.copy()
    if k == "DN": a = c[560:860, 300:660]; a[:] = cv2.GaussianBlur(cv2.morphologyEx(a, cv2.MORPH_OPEN, cv2.getStructuringElement(2, (9, 9))), (0, 0), 1.5)
    if k == "GB":
        h = cv2.cvtColor(c, cv2.COLOR_BGR2LAB).astype(np.float32); m = cv2.GaussianBlur(np.float32((h[..., 1] > 136) & (h[..., 2] > 136)), (0, 0), 6); q = h[..., 0]; t = 138
        h[..., 0] = q * (1 - m) + m * np.where(q > t, t + (q - t) * .4, q); c = cv2.cvtColor(np.uint8(np.clip(h, 0, 255)), cv2.COLOR_LAB2BGR)
    return c
def box(e): return max(e[0] - N // 2, 0), max(e[1] - N // 2, 0)
if sys.argv[1] == "job":
    pathlib.Path(O).mkdir(exist_ok=True); jobs = []; r = sys.argv[2]
    for k in sys.argv[3:] or V:
        v = V[k]; x, y = box(v[3]); c = cv2.imread(C + v[0] + ".png")[y:y + N, x:x + N]; cv2.imwrite(O + k + "_crop.png", c); c = clean(k, c)
        if k == 'GB' and pathlib.Path(C + v[1] + '.png').exists(): c = cv2.imread(C + v[1] + '.png')[y:y + N, x:x + N]  # the second step starts from the first, already without shine
        s = cv2.resize(cv2.resize(c, {'DN': (360, 360), 'LE': (640, 640)}.get(k, (440, 440)), interpolation=cv2.INTER_AREA), (1024, 1024), interpolation=cv2.INTER_CUBIC); cv2.imwrite(O + k + "_in.png", s)
        cv2.imwrite(O + k + "_skin.png", cv2.resize(cv2.imread(S + v[2] + ".png"), (1080, 1443), interpolation=cv2.INTER_AREA))
        jobs.append({"label": f"{k}_{r}", "model": "seedream-edit", "ref": O + k + "_in.png", "prompt": P.format(w=v[4])})
    (pathlib.Path(__file__).parent / "face_detail2.json").write_text(json.dumps({"outDir": O, "aspect": "1:1", "jobs": jobs}, ensure_ascii=False, indent=2), encoding="utf-8")
else:  # put DN_r3 ...: rough place by SIFT, exact by ECC, broad colour and light of the old frame, fine surface of the new photograph
    EY = {"DN": (474, 417), "NK": (475, 451), "LE": (485, 456), "GB": (500, 448)}; K = 5504 / 1920; M = 473 / N; rows = []
    FACE = ((-64, -58), (0, -84), (64, -58), (74, 0), (62, 72), (36, 110), (0, 124), (-36, 110), (-62, 72), (-74, 0))
    HEAD = ((-100, -90), (-60, -140), (0, -152), (60, -140), (102, -90), (108, 20), (98, 70), (70, 100), (40, 124), (0, 130), (-40, 124), (-70, 100), (-98, 70), (-108, 20))
    G = lambda a: cv2.GaussianBlur(cv2.createCLAHE(2, (6, 6)).apply(cv2.cvtColor(np.uint8(np.clip(cv2.resize(a, (473, 473), interpolation=cv2.INTER_AREA), 0, 255)), 6)), (0, 0), 2)
    for a in sys.argv[2:]:
        k = a[:2]; v = V[k]; im = cv2.imread(C + v[0] + ".png"); x, y = box(v[3]); raw = im[y:y + N, x:x + N]; t = clean(k, raw).astype(np.float32); g = cv2.resize(cv2.imread(O + a + ".png"), (2048, 2048), interpolation=cv2.INTER_AREA)
        pol = lambda p: cv2.fillPoly(np.zeros((N, N), np.uint8), [np.int32([(EY[k][0] + i * K, EY[k][1] + j * K) for i, j in p])], 255); f = pol([(i, j * 1.22 if j > 100 else j) for i, j in FACE] if k == 'DN' else FACE)
        D = cv2.SIFT_create(8000, contrastThreshold=.01); q = [D.detectAndCompute(i, m) for i, m in ((np.uint8(t), f), (cv2.resize(g, (N, N), interpolation=cv2.INTER_AREA), None))]
        m = [i for i, j in cv2.BFMatcher().knnMatch(q[0][1], q[1][1], k=2) if i.distance < .8 * j.distance]
        A, ok = cv2.estimateAffinePartial2D(np.float32([q[0][0][i.queryIdx].pt for i in m]), np.float32([q[1][0][i.trainIdx].pt for i in m]), ransacReprojThreshold=6)
        A = A.astype(np.float32); A[:, 2] *= M; cc, A = cv2.findTransformECC(G(t), G(g), A, cv2.MOTION_AFFINE, (3, 400, 1e-7), cv2.resize(f, (473, 473)), 5); A[:, 2] /= M; print(a, "points", int(ok.sum()), "match", round(cc, 3), A.round(3).tolist())
        B = A * (2048 / N); h = cv2.warpAffine(g, B, (N, N), flags=cv2.INTER_AREA | cv2.WARP_INVERSE_MAP, borderMode=cv2.BORDER_REPLICATE).astype(np.float32)
        e = (45 if k == 'GB' else 12) * K; h *= (cv2.GaussianBlur(t, (0, 0), e) + 2) / (cv2.GaussianBlur(h, (0, 0), e) + 2)
        w = cv2.GaussianBlur(cv2.erode(pol(HEAD) if k == "GB" else f, np.ones((11, 11))).astype(np.float32) / 255, (0, 0), 5 * K)[..., None]
        if k == "GB":  # the old wall stays: without this a light halo appears round the hair
            l = cv2.cvtColor(raw, cv2.COLOR_BGR2LAB).astype(np.float32); d = np.linalg.norm(l - np.median(l[:60], (0, 1)), axis=2); z = cv2.morphologyEx(np.uint8(d > 22) * 255, cv2.MORPH_CLOSE, np.ones((25, 25))); z = cv2.drawContours(np.zeros_like(z), cv2.findContours(z, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE)[0], -1, 255, -1); w *= cv2.GaussianBlur(cv2.dilate(z, np.ones((5, 5))).astype(np.float32) / 255, (0, 0), 2)[..., None]
        o = im.copy(); o[y:y + N, x:x + N] = np.clip(raw * (1 - w) + h * w + .5, 0, 255); cv2.imwrite(C + v[1] + ".png", o); cv2.imwrite(C + v[1] + "_1080.png", cv2.resize(o, (1920, 1080), interpolation=cv2.INTER_AREA)); rows.append(np.hstack([raw, o[y:y + N, x:x + N]]))
        if k in WIDE:  # the wide frame is the same photograph, smaller: the new head goes there too
            p, u = WIDE[k]; wi = cv2.imread(C + p[0] + ".png"); X, Y = u[0] - 300, max(u[1] - 300, 0); c = wi[Y:Y + 600, X:X + 600]; q = [D.detectAndCompute(i, m) for i, m in ((c, None), (raw, f))]
            m = [i for i, j in cv2.BFMatcher().knnMatch(q[0][1], q[1][1], k=2) if i.distance < .75 * j.distance]
            T, ok = cv2.estimateAffinePartial2D(np.float32([q[1][0][i.trainIdx].pt for i in m]), np.float32([q[0][0][i.queryIdx].pt for i in m]), ransacReprojThreshold=2); sc = np.hypot(T[0, 0], T[1, 0]); print("  wide: points", int(ok.sum()), "scale", round(sc, 3))
            lo = lambda i: cv2.warpAffine(cv2.GaussianBlur(i, (0, 0), .45 / sc), T, (600, 600), flags=cv2.INTER_CUBIC)
            n, ww = lo(h), lo(w[..., 0])[..., None]; r = lo(raw.astype(np.float32)); n *= (cv2.GaussianBlur(c.astype(np.float32), (0, 0), 60) + 2) / (cv2.GaussianBlur(np.where(r.sum(2, keepdims=True) > 0, r, c), (0, 0), 60) + 2)
            old = c.copy(); wi[Y:Y + 600, X:X + 600] = np.clip(c * (1 - ww) + n * ww + .5, 0, 255); cv2.imwrite(C + p[1] + ".png", wi); cv2.imwrite(C + p[1] + "_1080.png", cv2.resize(wi, (1920, 1080), interpolation=cv2.INTER_AREA)); rows.append(cv2.resize(np.hstack([old, wi[Y:Y + 600, X:X + 600]]), (1920, 960)))
    cv2.imwrite(".preview/rost/put.jpg", np.vstack(rows), [1, 94])
