# Nik, video 07, seat, round 3: proportions are right (NS-5..10), now the chair must be open: knees inside the chair legs, base = Emma's frame where the whole chair is seen / the empty chair.
import json, pathlib, cv2
C = "E:/Projects/bunker-media/references/"; N = C + "characters/nik/"; D = N + "interview_m_v1/"
e = cv2.imread(C + "characters/emma/interview_v1/EM_IS_Wplace_1.png"); k = e.shape[1] / 5504; w = e.shape[0] / k
cv2.imwrite(D + "_emma.png", cv2.resize(e[:, int(1532 * k):int(3990 * k)], (1475, 1843), interpolation=cv2.INTER_AREA))
p = cv2.imread(C + "locations/interview_set/v1/IS_wide_empty_1.png"); cv2.imwrite(D + "_empty.png", cv2.resize(p[:, 1532:3990], (1475, 1843), interpolation=cv2.INTER_AREA))
L = ("He wears the same open brown jacket with a dark corduroy collar and rolled sleeves, grey T-shirt, thin steel chain with two small round steel discs, dark blue jeans, dark brown leather boots. "
     "He sits in the exact middle of the chair, the body symmetrical to it, leaning forward slightly from the hips, forearms on his thighs, hands clasped above the gap between the knees. "
     "His knees are only hip-width apart, one fist between them, shins vertical, boots flat side by side with a small gap. So his legs take only the middle half of the chair width. "
     "The chair is an armless office chair, seen whole around him: the grey seat sticks out on both sides of his thighs, both black front legs stand free in clear carpet to the left and to the right of his shins, the two short black posts and both edges of the grey backrest are visible behind his arms. No armrests. "
     "Natural proportions of a fit 178 cm man, legs neither long nor thick. Plain forearms, no tattoo. Calm hard look into the camera. Natural skin, not smoothed. No text.")
A = "Edit Image 1. Keep the room, the camera, the light and the chair exactly as they are, replace the seated woman with the man from Image 2 and Image 3, who is a little taller and broader. " + L
B = "Image 1 is an empty room with a chair: keep the room, the camera, the light and the chair exactly as they are. Seat on this chair the man from Image 2 and Image 3, in the same size relative to the chair and the room as in Image 2. " + L
F, K = N + "sheet_v1/NK_body_front_v2.png", N + "sheet_v1/NK_anchor_v1_2k.png"
jobs = [{"label": f"NS-{n}", "model": "nb2", "ref": [D + "_emma.png", F, K], "prompt": A} for n in (11, 12, 13)] + [{"label": f"NS-{n}", "model": "nb2", "ref": [D + "_empty.png", N + "seat_v1/NS-10.png", K], "prompt": B} for n in (14, 15)]
(pathlib.Path(__file__).parent / "NK_seat3.json").write_text(json.dumps({"outDir": N + "seat_v1", "aspect": "4:5", "jobs": jobs}, ensure_ascii=False, indent=2), encoding="utf-8")
