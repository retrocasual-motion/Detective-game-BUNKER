# Kate, meet video 04, MEDIUM shot (same method as Adam, Emma, Dan): Image 1 = plate IS_M_window_empty, 2 = anchor,
# 3 = hands (watch dial on the inner wrist). Upright pose, pupils 75+-3 px on 1920x1080 (SCALE.md). Hint KA: worn
# envelope edge in the pocket of the medical bag on her knees, nothing readable. 4K, 2 attempts.
# Run: python -I build_interview_m_job.py -> KT_interview_m_v1.json
import json, os

V1 = "E:/Projects/bunker-media/references/locations/interview_set/v1/"
S = "E:/Projects/bunker-media/references/characters/kate/sheet_v1/"
P = ("Image 1 is a fixed empty set seen through the camera for a medium shot: keep it exactly - the same framing and "
     "zoom, the grey wall, the guest chair, light and colour; do not move or redraw anything in the room. Seat the "
     "woman from Image 2 on that chair, centred and square to the camera, sitting upright with her back against the "
     "chair back, not leaning toward the camera, the frame cutting at her knees. She is small, 165 cm, 62 kg, narrow "
     "shoulders: her head is small in the frame, about 18 percent of the picture height, its top clearly below the top "
     "edge. She looks straight into the lens, warm and calm, mouth closed, almost a smile in the eyes. Her face must "
     "be exactly the face of Image 2 with the same amount of real detail: brown eyes, thick straight red-brown "
     "eyebrows, the same freckles, auburn-red hair with a side-swept fringe and the low loose bun partly visible "
     "beside the neck on the left side of the picture. The skin between the eyebrows is smooth: no crease, no dent. "
     "Sharp focus on the face, unretouched documentary video still, no smoothing, not younger. Clothes: plain "
     "fine-knit crew-neck sweater in muted moss green over a white T-shirt, the knitted sleeves pushed up to the "
     "middle of the forearms, dark grey trousers. On her knees stands a small worn dark grey canvas medical shoulder "
     "bag, closed, plain, no cross, no letters; from its flat front pocket sticks out by about a centimetre the edge "
     "of an old paper envelope with soft worn corners, blank, nothing written on the visible part, not emphasised. "
     "Her hands lie relaxed on top of the bag: the right hand palm down, the left hand resting open with the PALM UP, "
     "so that the inner side of her left wrist is seen with the watch worn as in Image 3 - the dial on the inner side "
     "of the wrist, a thin dark strap, small in the frame. Plain clean hands, very short nails, exactly five fingers "
     "each. She is lit by the same soft slightly warm light as the room in Image 1. No text, no logos, no badge, no "
     "rings, no earrings, no necklace, no glasses, no pen, no stethoscope, no book, no other people.")
jobs = [{"label": f"KT_IS_M_{n}", "aspect": "16:9", "refs": ["PLATE_M", "ANCHOR", "HANDS"],
         "prompt": f"KT_IS_M_{n} (label for the list only, do not draw it). " + P} for n in (1, 2)]
job = {"outDir": "E:/Projects/bunker-media/references/characters/kate/interview_m_v1", "resolution": "4K",
       "aspect": "16:9", "refs": {"PLATE_M": V1 + "IS_M_window_empty.png", "ANCHOR": S + "KT_anchor_v1_2k.png",
                                  "HANDS": S + "KT_hands_v2.png"}, "jobs": jobs}
path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "KT_interview_m_v1.json")
json.dump(job, open(path, "w", encoding="utf-8"), ensure_ascii=False, indent=2)
print(path, len(jobs))
