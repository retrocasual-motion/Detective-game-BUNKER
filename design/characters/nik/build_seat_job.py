# Nik, video 07: he must visibly sit on the real chair of the room. Layout = empty plate + his upper body (scaled so the pupils are 75 px, moved off the chair axis) + flat leg sketch.
# Cheap try-outs NS-1..4 (NK_seat.json) chose the frontal seat; here the final 4K job. Run from the repo root.
import json, pathlib, cv2, numpy as np
C = "E:/Projects/bunker-media/references/"; D = C + "characters/nik/interview_m_v1/"
pl = cv2.imread(C + "locations/interview_set/v1/IS_wide_empty_1.png"); w = cv2.imread(D + "NK_IS_W_v1.png")
X0, X1 = 1532, 3990                                                              # 2458 x 3072 fragment (4:5)
def cut():                                                                       # the man above the thighs
    s = cv2.resize(w, (1920, 1072), interpolation=cv2.INTER_AREA); gc = np.full(s.shape[:2], cv2.GC_BGD, np.uint8)
    cv2.fillPoly(gc, [np.array([(890, 130), (1045, 130), (1050, 290), (1165, 340), (1165, 590), (1060, 640), (1000, 712), (920, 712), (880, 640), (775, 590), (780, 340), (885, 290)])], cv2.GC_PR_FGD)
    cv2.fillPoly(gc, [np.array([(930, 170), (1005, 170), (1010, 300), (1100, 350), (1110, 560), (1030, 610), (985, 690), (940, 690), (900, 610), (820, 560), (840, 350), (925, 300)])], cv2.GC_FGD)
    cv2.grabCut(s, gc, None, np.zeros((1, 65)), np.zeros((1, 65)), 5, cv2.GC_INIT_WITH_MASK)
    return cv2.resize(((gc == 1) | (gc == 3)).astype(np.float32), (w.shape[1], w.shape[0]))
m = cut()
def layout(dx, name, s=.94):
    A = np.float32([[s, 0, 2772 - s * 2772 + dx], [0, s, 2007 - s * 2007 + 45]]); sz = (w.shape[1], w.shape[0])
    M = cv2.GaussianBlur(cv2.warpAffine(m, A, sz), (0, 0), 3)[..., None]; f = cv2.warpAffine(w, A, sz, flags=cv2.INTER_AREA)
    o = pl.copy(); c = 2761; J, B = (92, 58, 52), (38, 36, 52)
    for k in (-1, 1):                                                            # flat sketch: thigh, shin, boot - wide apart, outside the chair legs
        P = lambda *p: np.array([(int(c + k * x), y) for x, y in p], np.int32)
        cv2.fillPoly(o, [P((60, 1800), (420, 1660), (720, 1720), (800, 1850), (790, 2050), (520, 2060), (250, 2010), (60, 2000))], J)
        cv2.fillPoly(o, [P((545, 1900), (805, 1900), (815, 2650), (610, 2650))], J)
        cv2.fillPoly(o, [P((600, 2640), (800, 2640), (850, 2900), (810, 2960), (630, 2960), (600, 2880))], B)
    o = (o * (1 - M) + f * M).astype(np.uint8)[:, X0:X1]; cv2.imwrite(D + name + ".png", cv2.resize(o, None, fx=.8, fy=.8, interpolation=cv2.INTER_AREA))
    cv2.imwrite(".preview/nik_wide/" + name + ".jpg", cv2.resize(o, None, fx=.25, fy=.25, interpolation=cv2.INTER_AREA))
layout(-130, "_seatA"); cv2.imwrite(D + "_chair.png", cv2.resize(pl[1000:3072, 1900:3600], None, fx=.6, fy=.6, interpolation=cv2.INTER_AREA))
T = ("Image 1 is a rough montage for one photograph: a man's real upper body, a real office chair, and flat blue shapes that only mark where his legs go. Image 2 shows the same chair empty. Make it one real photograph, same framing, same room, same light. "
     "The man sits on this chair with his weight on the seat, leaning forward, forearms on his thighs, hands clasped in front. Keep his face, hair, jacket, T-shirt, steel discs, hands and tattoo exactly. "
     "His knees are wide apart, the shins go straight down OUTSIDE the two front chair legs, dark blue worn jeans, dark brown leather work boots flat on the carpet. "
     "The chair must be clearly visible and the same as in Image 2: between his legs the whole front edge of the grey fabric seat and both thin black front legs down to the floor, the rear legs behind them; {b} "
     "The seat cushion carries him: the thighs press on it, with a soft contact shadow. Shadow of the man and the chair on the carpet. Natural skin, natural cloth folds. No text, no other objects.")
b = "beside his body on the right side of the picture a vertical strip of the grey backrest and its black metal post."
jobs = [{"label": f"NS4-{n}", "aspect": "4:5", "refs": ["A", "CHAIR"], "prompt": T.format(b=b) + " Both front chair legs are fully visible from the seat to the floor, each with a gap of carpet between it and the boot. Neutral colours as in Image 1."} for n in (1, 2)]
(pathlib.Path(__file__).parent / "NK_seat4k.json").write_text(json.dumps({"outDir": C + "characters/nik/seat_v1", "resolution": "4K", "aspect": "4:5", "refs": {"A": D + "_seatA.png", "CHAIR": D + "_chair.png"}, "jobs": jobs}, ensure_ascii=False, indent=2), encoding="utf-8")
