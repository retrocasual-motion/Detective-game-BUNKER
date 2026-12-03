# Kate Walsh, compare round (03.12): author likes KF-A and KF-H - put both in identical conditions.
# _port: same studio portrait; _roll: medium window of the interview set with the accent KW-B + KW-C.
# Run: python -I build_compare_job.py -> KT_compare_v1.json
import json, os

P = "E:/Projects/bunker-media/references/characters/kate/"
PLATE = "E:/Projects/bunker-media/references/locations/interview_set/v1/IS_M_window_empty.png"
LOCK = ("Keep this woman's facial features exactly the same as in the face reference: face shape, eyes and eye colour, "
        "eyebrows, nose, mouth, skin, freckles, hair colour and hairline, age 36. It must be recognisably the same "
        "person. The skin between the eyebrows is smooth and flat - no vertical crease, no dent. ")
HAIR = {"KF-A": "Her light copper hair is combed back softly into a low loose bun at the nape of the neck, not a "
                "topknot; a few short strands at the temples. ",
        "KF-H": "Her dark red hair keeps its soft side-swept fringe, the rest in a low loose bun at the nape of the "
                "neck. "}
CLOTHES = ("She wears a plain fine-knit crew-neck sweater in muted moss green over a white T-shirt, everyday, worn "
           "for years, clean, no stains")
NOT = (" Real skin detail with pores, unretouched, not a model, no visible make-up. No pen or hairpin in the hair, no "
       "rings, no earrings, no necklace, no glasses, no badge. No text, no logos, no letters.")
jobs = []
for k in ("KF-A", "KF-H"):
    jobs.append({"label": f"{k}_port", "aspect": "4:5", "refs": [k], "prompt":
                 f"{k} (label for the list only, do not draw it). Image 1 is the face reference. " + LOCK +
                 "New photograph: head and shoulders, strictly frontal, head upright and straight, shoulders square to "
                 "the camera, looking into the lens, 85 mm lens, plain neutral light grey background, soft even neutral "
                 "light from the front. Mouth closed, a calm kind attentive expression with a barely visible smile. " +
                 HAIR[k] + CLOTHES + "." + NOT})
    jobs.append({"label": f"{k}_roll", "aspect": "16:9", "refs": ["PLATE", k], "prompt":
                 f"{k} (label for the list only, do not draw it). Image 1 is a fixed empty set seen through the camera "
                 "for a medium shot: keep the room exactly - framing, grey wall, the guest chair, soft slightly warm "
                 "light, colour; do not move the camera. Image 2 is the face reference of the woman. " + LOCK +
                 "Seat her on that chair, centred, square to the camera, the frame cutting at her knees, looking into "
                 "the lens, about 165 cm tall, ordinary build, her scale fits the chair. Mouth closed, a calm kind "
                 "expression with a barely visible smile. " + HAIR[k] + CLOTHES +
                 ", the knitted sleeves pushed up (not rolled) to the middle of the forearms as if she is about to wash "
                 "her hands; dark grey trousers. Her hands rest in her lap with the fingers loosely interlaced and the "
                 "palms turned up, so the inner sides of both wrists face the camera. On the INNER side of her left "
                 "wrist (the palm side, where a pulse is taken) sits the small round white dial of a plain steel watch "
                 "on a narrow dark leather strap. A medic's hands: very short clean nails, knuckles only faintly drier "
                 "and pinker." + NOT})
job = {"outDir": P + "compare_v1", "resolution": "2K", "aspect": "16:9",
       "refs": {"PLATE": PLATE, "KF-A": P + "probes_v1/KF-A_face_ref.png", "KF-H": P + "probes_v2/KF-H.png"},
       "jobs": jobs}
path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "KT_compare_v1.json")
json.dump(job, open(path, "w", encoding="utf-8"), ensure_ascii=False, indent=2)
print(path, len(jobs))
