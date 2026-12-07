# Lea, meet video 05, MEDIUM shot (method of INTERVIEW_SET.md): Image 1 = plate IS_M_window_empty, 2 = anchor, 3 = body, 4 = hands.
# Accent LK-A (author 03.12): the scarf and the mark of the removed ring, nothing more. No notebook, no pencils. 4K, 2 attempts x 24 cr.
# Run: python build_interview_m_job.py -> LE_interview_m_v1.json
import json, pathlib

HERE = pathlib.Path(__file__).parent
C = "E:/Projects/bunker-media/references/"
S = C + "characters/lea/sheet_v1/"
P = ("Image 1 is a fixed empty set seen through the camera for a medium shot: keep it exactly - the same framing and zoom, the grey "
     "wall, the guest chair, light and colour; do not move or redraw anything in the room. Seat the woman from Image 2 on that chair, "
     "centred and square to the camera, sitting upright and quiet with her back against the chair back, not leaning toward the camera, "
     "the frame cutting at her knees. She is thin, 171 cm, 53 kg, narrow shoulders, as in Image 3: her head is small in the frame, from "
     "chin to crown about 18 percent of the picture height, its top clearly below the top edge. She looks straight into the lens, calm, "
     "mouth closed; deep in her eyes there is an old sadness that she hides. Her face must be exactly the face of Image 2 with the same "
     "amount of real detail: blue-grey eyes, soft straight dark eyebrows, the same nose and lips, black wavy loose hair to the "
     "shoulders. The skin between the eyebrows is smooth: no crease, no dent. Sharp focus on the face, real skin with pores and first "
     "fine lines, unretouched documentary video still, no smoothing, not pink. Clothes: loose charcoal grey washed cotton shirt with a "
     "small collar, top button open, long sleeves buttoned; the old silk scarf in faded ochre with a thin brown border, close around the "
     "neck, its small knot on the left side of her neck (right side of the picture), short ends; black plain trousers. Her hands are "
     "folded calmly in her lap: the LEFT hand lies palm down on top of the right one, the back of the left hand and all its fingers are "
     "seen, slim hands as in Image 4, short natural nails, exactly five fingers each. At the base of the left ring finger the skin is a "
     "shade paler in a narrow band where a ring used to be, barely noticeable, not emphasised. She is lit by the same soft slightly warm "
     "light as the room in Image 1. No rings, no watch, no earrings, no necklace, no glasses, no notebook, no pencil, no bag, no badge, "
     "no text, no logos, no other people.")
jobs = [{"label": f"LE_IS_M_{n}", "aspect": "16:9", "refs": ["PLATE_M", "ANCHOR", "BODY", "HANDS"],
         "prompt": f"LE_IS_M_{n} (label for the list only, do not draw it). " + P} for n in (1, 2)]
spec = {"outDir": C + "characters/lea/interview_m_v1", "resolution": "4K", "aspect": "16:9",
        "refs": {"PLATE_M": C + "locations/interview_set/v1/IS_M_window_empty.png", "ANCHOR": S + "LE_anchor_v1_2k.png",
                 "BODY": S + "LE_body_front_v1.png", "HANDS": S + "LE_hands_v2c.png"}, "jobs": jobs}
(HERE / "LE_interview_m_v1.json").write_text(json.dumps(spec, ensure_ascii=False, indent=2), encoding="utf-8")
