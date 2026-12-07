# Nik, video 07, seat, round 4: A - frontal armless chair (edit of NS-14), B - the chair turned about 25 degrees so that it reads whole.
import json, pathlib
N = "E:/Projects/bunker-media/references/characters/nik/"; D = N + "interview_m_v1/"; K = N + "sheet_v1/NK_anchor_v1_2k.png"
A = ("Edit Image 1. Keep the man, his pose, his body size, the room and the light exactly. Change only the chair: it must be the armless office chair from Image 2, with no armrests at all. Behind his arms on both sides two short straight black posts with rounded tops and the edges of the grey fabric backrest are visible, "
     "the grey seat sticks out a little on both sides of his thighs, the two black front legs stand free outside his shins, each with a gap. The steel chain holds two small round steel discs. Natural photo, no text.")
B = ("Image 1 is a photo of a man on a chair in a room. Image 2 shows the same room with the empty armless chair. Image 3 is his face. New photograph in the same room, same camera, same light, same wall and floor. "
     "The same armless chair now stands turned about {g} degrees {s}, in the middle of the frame, and the man sits in the exact middle of its seat, his body turned the same way, his face and eyes to the camera. "
     "He leans forward slightly, forearms on his thighs, hands clasped between the knees, knees a little wider than the hips, both boots flat on the carpet. Same man, same clothes, same body size in the frame as in Image 1; natural proportions of a fit 178 cm man, legs neither long nor thick. "
     "The whole chair reads clearly: the grey backrest behind his back, the side of the grey seat, the black frame and at least three legs on the floor. No armrests. The steel chain holds two small round steel discs. Plain forearms, no tattoo. Calm hard look. Natural skin, not smoothed. No text.")
S14, S12, M = N + "seat_v1/NS-14.png", N + "seat_v1/NS-12.png", D + "_empty.png"
jobs = [{"label": f"NS-{n}", "model": "nb2", "ref": [S14, M], "prompt": A} for n in (16, 17)]
jobs += [{"label": f"NS-{n}", "model": "nb2", "ref": [S12, M, K], "prompt": B.format(g=g, s=s)} for n, g, s in ((18, 25, "to the left of the picture"), (19, 25, "to the right of the picture"), (20, 35, "to the left of the picture"), (21, 35, "to the right of the picture"))]
(pathlib.Path(__file__).parent / "NK_seat4.json").write_text(json.dumps({"outDir": N + "seat_v1", "aspect": "4:5", "jobs": jobs}, ensure_ascii=False, indent=2), encoding="utf-8")
