# The faces of the accepted medium frames get real detail: the head is re-photographed in 2K with the skin of the approved portrait (18 cr. each) and put back on the same place.
# Run: python face_detail.py job   -> face_detail.json;  kie_batch;  python face_detail.py put [AD EM ...]
import json, pathlib, sys
import cv2, numpy as np
C = "E:/Projects/bunker-media/references/characters/"; K = 5504 / 1920; OUT = C + "face_detail_v1/"; N = 330
# frame in, frame out, portrait, middle between the eyes (frame px), words about the person
V = {"AD": ("adam/interview_m_v1/AD_IS_M_1_c", "adam/interview_m_v1/AD_IS_M_v2", "adam/sheet_v1/AD_anchor_v3", (962, 203), "a thin 53-year-old man in thin metal glasses: the glasses stay exactly in place"),
     "EM": ("emma/interview_m_v1/EM_IS_M_2_c", "emma/interview_m_v1/EM_IS_M_v2", "emma/sheet_v1/EM_anchor_v1", (955, 257), "a composed woman, no visible make-up"),
     "DN": ("dan/interview_m_v1/DN_IS_M_1_c", "dan/interview_m_v1/DN_IS_M_v2", "dan/sheet_v1/DN_anchor_v1c", (950, 185), "a heavy fair-skinned man"),
     "KT": ("kate/interview_m_v1/KT_IS_M_v2", "kate/interview_m_v1/KT_IS_M_v3", "kate/sheet_v1/KT_anchor_v1", (966, 264), "a freckled red-haired woman: freckles as in Image 2"),
     "MK": ("mika/interview_m_v1/MK_IS_M_v2", "mika/interview_m_v1/MK_IS_M_v3", "mika/sheet_v2/MK_anchor_v1", (980, 287), "a young woman with black hair and a fringe: every strand of the fringe stays in place")}
TAKE = {"DN": "f3"}  # Adam: the accepted frame is detailed enough, new photographs move the glasses - his frame stays
P = ("{k} (label for the list only, do not draw it). Image 1 is a crop from a video frame: the skin on it is too smooth and soft. Photograph exactly the same picture again as a real sharp photograph: the same framing, the same position and size of the head, eyes, nose, mouth, ears, hair outline, collar, the same expression, the same wall, light and colours - every contour stays in place. "
     "Only the surface becomes real: take the skin from Image 2 (the same person, {w}): fine pores, slightly uneven tone, fine natural lines, single hairs, clear irises, separate eyelashes. Matte, not oily, not pink, not older, not retouched, no exaggerated texture. The skin between the eyebrows stays smooth: no new crease, no dent. No text.")
def box(e): return [round(v * K) for v in (e[0] - N / 2, max(e[1] - N * .48, 0))] + [round(N * K)]
if sys.argv[1] == "job":
    pathlib.Path(OUT).mkdir(exist_ok=True); refs, jobs = {}, []
    for k, v in V.items():
        x, y, n = box(v[3]); cv2.imwrite(OUT + f"{k}_crop.png", cv2.imread(C + v[0] + ".png")[y:y + n, x:x + n]); a = cv2.imread(C + v[2] + ".png"); s = 2000 / max(a.shape[:2])
        cv2.imwrite(OUT + f"{k}_ref.png", cv2.resize(a, None, fx=s, fy=s, interpolation=cv2.INTER_AREA)); refs |= {k + "C": OUT + f"{k}_crop.png", k + "R": OUT + f"{k}_ref.png"}; jobs.append({"label": f"{k}_f1", "refs": [k + "C", k + "R"], "prompt": P.format(k=f"{k}_f1", w=v[4])})
    (pathlib.Path(__file__).parent / "face_detail.json").write_text(json.dumps({"outDir": OUT, "resolution": "2K", "aspect": "1:1", "refs": refs, "jobs": jobs}, ensure_ascii=False, indent=2), encoding="utf-8")
else:
    G = lambda a: cv2.GaussianBlur(cv2.createCLAHE(2, (6, 6)).apply(cv2.cvtColor(np.uint8(np.clip(cv2.resize(a, (473, 473), interpolation=cv2.INTER_AREA), 0, 255)), 6)), (0, 0), 2); rows = []
    for k in sys.argv[2:] or ["EM", "DN", "KT", "MK"]:  # AD or AD_f3
        k, _, take = k.partition("_"); take = take or TAKE.get(k, "f1"); v = V[k]; im = cv2.imread(C + v[0] + ".png"); x, y, n = box(v[3]); t = im[y:y + n, x:x + n].astype(np.float32); g = cv2.resize(cv2.imread(OUT + f"{k}_{take}.png"), (n, n), interpolation=cv2.INTER_AREA)
        f = cv2.fillPoly(np.zeros((n, n), np.uint8), [np.int32([((v[3][0] + a) * K - x, (v[3][1] + b) * K - y) for a, b in ((-62, -62), (0, -88), (62, -62), (72, 0), (60, 72), (34, 108), (0, 120), (-34, 108), (-60, 72), (-72, 0))])], 255)
        D = cv2.SIFT_create(6000, contrastThreshold=.01); q = [D.detectAndCompute(np.uint8(np.clip(i, 0, 255)), m) for i, m in ((t, f), (g, None))]  # rough place by the points of the face, then ECC
        m = [i for i, j in cv2.BFMatcher().knnMatch(q[0][1], q[1][1], k=2) if i.distance < .8 * j.distance]
        A, ok = cv2.estimateAffinePartial2D(np.float32([q[0][0][i.queryIdx].pt for i in m]), np.float32([q[1][0][i.trainIdx].pt for i in m]), ransacReprojThreshold=6); print(k, "points", int(ok.sum()), end=" "); A = A.astype(np.float32); A[:, 2] *= 473 / n; cc, A = cv2.findTransformECC(G(t), G(g), A, cv2.MOTION_AFFINE, (3, 400, 1e-7), cv2.resize(f, (473, 473)), 5); A[:, 2] *= n / 473; print(k, round(cc, 3), A.round(3).tolist())
        h = cv2.warpAffine(g, A, (n, n), flags=cv2.INTER_LANCZOS4 | cv2.WARP_INVERSE_MAP, borderMode=cv2.BORDER_REPLICATE).astype(np.float32); e = 5 * K; h *= (cv2.GaussianBlur(t, (0, 0), e) + 2) / (cv2.GaussianBlur(h, (0, 0), e) + 2)
        w = cv2.GaussianBlur(cv2.erode(f, np.ones((11, 11))).astype(np.float32) / 255, (0, 0), 5 * K)[..., None]; o = im.copy(); o[y:y + n, x:x + n] = np.clip(t * (1 - w) + h * w + .5, 0, 255)
        cv2.imwrite(C + v[1] + ".png", o); cv2.imwrite(C + v[1] + "_1080.png", cv2.resize(o, (1920, 1080), interpolation=cv2.INTER_AREA)); rows.append(np.vstack([cv2.resize(q[y:y + n, x:x + n], (520, 520), interpolation=cv2.INTER_AREA) for q in (im, o)]))
    cv2.imwrite(".preview/rost/_d.jpg", np.hstack(rows), [1, 94])
