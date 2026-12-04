# Nik, video 07, seat again (author 04.12: in v2 the legs are twice too big and he sits off the chair centre). No leg sketch:
# the real seated size comes from Adam on the same chair (AD_IS_Wplace_1), the man from NK_body_front + anchor.
import json, pathlib, cv2
C = "E:/Projects/bunker-media/references/"; N = C + "characters/nik/"; D = N + "interview_m_v1/"
a = cv2.imread(C + "locations/interview_set/v1/AD_IS_Wplace_1.png"); print(a.shape); k = a.shape[1] / 5504
cv2.imwrite(D + "_adam.png", cv2.resize(a[:, int(1532 * k):int(3990 * k)], (1475, 1843), interpolation=cv2.INTER_AREA))
T = ("Edit Image 1. Replace the seated man with the man from Image 2 and Image 3: same face, short dark hair greying at the temples, open brown jacket with a dark corduroy collar and rolled sleeves, grey T-shirt, thin steel chain with two small round steel discs, dark blue jeans, dark brown leather boots. "
     "Keep the room, the camera, the light, the chair and its position exactly as in Image 1. He has the same body size in the frame as the man in Image 1: same head size, same leg length, same thickness of legs, natural proportions of a fit 178 cm man. "
     "He sits exactly in the middle of the seat, the body symmetrical to the chair. {p} "
     "The chair is clearly readable: grey seat corners beside his thighs, both black front legs standing free to the left and to the right of his shins, the black posts and the edges of the grey backrest behind him on both sides. Plain forearms, no tattoo. Looks into the camera, calm and hard. Natural skin, not smoothed. No text.")
P = ["He leans forward slightly from the hips, forearms resting on his thighs, hands loosely clasped between the knees. Knees shoulder-width apart, shins vertical, both boots flat on the carpet inside the chair legs.",
     "He leans forward a little, elbows on the thighs close to the body, hands clasped. Knees apart just a little wider than the hips, feet flat, slightly turned out, between the front legs of the chair.",
     "He sits on the whole seat, the back bent forward slightly, shoulders relaxed, forearms on the thighs, fingers interlaced in front of the knees. Feet under the knees, a shoulder-width apart."]
jobs = [{"label": f"NS-{5 + i * 2 + n}", "model": "nb2", "ref": [D + "_adam.png", N + "sheet_v1/NK_body_front_v2.png", N + "sheet_v1/NK_anchor_v1_2k.png"], "prompt": T.format(p=p)} for i, p in enumerate(P) for n in (0, 1)]
(pathlib.Path(__file__).parent / "NK_seat2.json").write_text(json.dumps({"outDir": N + "seat_v1", "aspect": "4:5", "jobs": jobs}, ensure_ascii=False, indent=2), encoding="utf-8")
