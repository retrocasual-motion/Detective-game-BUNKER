# Builds EM_sheet_v1.json (phases 2-4 of CHARACTER_SHEET_PROCESS.md) for Emma Pierce.
# Words from EM_PASSPORT.md. Run: python -I build_sheet_job.py  (writes the JSON next to this file)
import json, pathlib

HERE = pathlib.Path(__file__).parent
MEDIA = "E:/Projects/bunker-media/references/characters/emma"

LOCK = ("Image 1 shows the woman. Keep her facial features exactly the same as Image 1: narrow long face shape, "
        "cheeks, jaw and chin, grey-green eyes, eyebrows, thin straight nose, mouth, ears, hairline with a centre "
        "parting, skin with pores, fine lines and slight shadows under the eyes, the medium brown hair combed "
        "smoothly back into a low bun at the nape with a couple of fine flyaway hairs. Not younger, not prettier, "
        "not wider, not glamorous. ")
STUDIO_HEAD = ("Identity reference photograph for a character sheet. Neutral mid-grey seamless studio "
               "background, the same soft even frontal light from a large softbox with gentle fill as "
               "Image 1, no dramatic shadows, 85mm lens, sharp focus, very high detail of real skin, "
               "unretouched, little or no makeup. ")
STUDIO_BODY = ("Full-length identity reference photograph for a character sheet, head to shoes fully in "
               "frame with space above and below. Neutral light grey seamless studio background and "
               "floor, soft even light, no dramatic shadows, 50mm lens, everything sharp, real skin, "
               "unretouched. The woman is about 169 cm tall, slim but not athletic, very straight posture, "
               "shoulders back, arms relaxed at her sides, empty hands. ")
TOP = "White cotton shirt with a turn-down collar, top button open, under a well-cut dark navy wool blazer worn normally. "
OUTFIT = ("White cotton shirt with a turn-down collar, top button open, tucked into straight-cut navy trousers; "
          "plain dark leather flat shoes; a small simple watch with a round light dial on a thin brown leather "
          "strap on her left wrist, dial facing outward. Well-groomed and tidy but natural, ordinary soft "
          "creases at the elbows and waist. ")
BLAZER_ON = ("A well-cut dark navy wool blazer of good quality, slightly darker than the trousers, worn normally "
             "with arms in the sleeves, unbuttoned, like Image 2. ")
BLAZER_SH = ("The same dark navy wool blazer draped over her shoulders, arms NOT in the sleeves, the empty "
             "sleeves hanging at her sides, like Image 2. ")
NOT = ("No text, no logos, no letters, no rings on any finger, no wedding ring, no earrings, no necklace, "
       "no brooch, no bracelet, no glasses, no badge, no nail polish.")


def job(label, prompt, aspect, refs=("ANCHOR",)):
    return {"label": label, "aspect": aspect, "refs": list(refs),
            "prompt": f"{label} (label for the list only, do not draw it). " + prompt}


jobs = [
    # Phase 2: head turnaround
    job("EM_head_34L_v1", LOCK + STUDIO_HEAD +
        "Head and shoulders, three-quarter view: her head and body turned 45 degrees to her right so the "
        "left side of her face is toward the camera, eyes looking forward in the direction of her nose, "
        "neutral expression, mouth closed. " + TOP + NOT, "3:4"),
    job("EM_head_34R_v1", LOCK + STUDIO_HEAD +
        "Head and shoulders, three-quarter view: her head and body turned 45 degrees to her left so the "
        "right side of her face is toward the camera, eyes looking forward in the direction of her nose, "
        "neutral expression, mouth closed. " + TOP + NOT, "3:4"),
    job("EM_head_profL_v1", LOCK + STUDIO_HEAD +
        "Head and shoulders, exact side profile, her nose pointing to the left edge of the frame, one side of "
        "her face only: ear, the low bun at the back, the shape of the nose, lips, jaw and chin in profile, "
        "neutral expression. " + TOP + NOT, "3:4"),
    job("EM_head_profR_v1", LOCK + STUDIO_HEAD +
        "Head and shoulders, exact side profile, her nose pointing to the right edge of the frame, one side of "
        "her face only: ear, the low bun at the back, the shape of the nose, lips, jaw and chin in profile, "
        "neutral expression. " + TOP + NOT, "3:4"),
    job("EM_head_back34_v1", LOCK + STUDIO_HEAD +
        "Head and shoulders seen from behind at three-quarter back view: the back and side of her head, "
        "the smooth hair and the low bun at the nape in detail, how it is pinned, a few fine loose hairs, "
        "the collar of the shirt and blazer from behind. " + TOP + NOT, "3:4"),
    job("EM_head_high_v1", LOCK + STUDIO_HEAD +
        "Head and shoulders photographed from slightly above, camera 40 cm higher than her eyes, she looks "
        "up into the lens: shows the centre parting, the hairline and the smooth top of the hair. Neutral "
        "expression. " + TOP + NOT, "3:4"),
    # Phase 3: expressions
    job("EM_expr_speak_v1", LOCK + STUDIO_HEAD +
        "Head and shoulders, front view, she is speaking, caught mid-word: mouth half open on a vowel, upper "
        "and lower teeth partly visible, natural ordinary slightly uneven teeth, eyebrows relaxed, eyes into "
        "the lens, a precise coordinator explaining the schedule. " + TOP + NOT, "3:4"),
    job("EM_expr_speak34_v1", LOCK + STUDIO_HEAD +
        "Head and shoulders, three-quarter view, the left side of her face toward the camera, she is speaking "
        "mid-sentence to someone just off camera: mouth open, teeth partly visible, polite and businesslike. "
        + TOP + NOT, "3:4"),
    job("EM_expr_smile_v1", LOCK + STUDIO_HEAD +
        "Head and shoulders, front view, a short polite closed-mouth smile, reserved, more in the corners of "
        "the mouth than a grin, eyes into the lens. " + TOP + NOT, "3:4"),
    job("EM_expr_laugh_v1", LOCK + STUDIO_HEAD +
        "Head and shoulders, front view, a brief genuine laugh she tries to hold back: mouth open, teeth "
        "visible, eyes narrowed with fine lines, head tilted down a little, natural, not exaggerated. "
        + TOP + NOT, "3:4"),
    job("EM_expr_displeased_v1", LOCK + STUDIO_HEAD +
        "Head and shoulders, front view, clearly displeased: eyebrows drawn together and down, a short fold "
        "between them, eyes narrowed, lips pressed thin, nostrils slightly tense, a cold hard look into the "
        "lens. Strong but controlled, no shouting. " + TOP + NOT, "3:4"),
    job("EM_expr_displeased34_v1", LOCK + STUDIO_HEAD +
        "Head and shoulders, three-quarter view, the left side of her face toward the camera, clearly "
        "displeased with someone just off camera: eyebrows drawn together, lips pressed, chin slightly up, "
        "a cold look. Strong but controlled. " + TOP + NOT, "3:4"),
    job("EM_expr_tired_v1", LOCK + STUDIO_HEAD +
        "Head and shoulders, front view, tired and thoughtful: gaze slightly down and past the camera, "
        "eyelids a little heavy, mouth relaxed and closed, the shadows under the eyes as in Image 1, not "
        "darker. " + TOP + NOT, "3:4"),
    # Phase 4: body, hands, watch
    job("EM_body_front_blazer_v1", LOCK + STUDIO_BODY + OUTFIT + BLAZER_ON +
        "Front view, facing the camera, neutral expression. " + NOT, "2:3", ("ANCHOR", "BLAZER_ON")),
    job("EM_body_34_blazer_v1", LOCK + STUDIO_BODY + OUTFIT + BLAZER_ON +
        "Three-quarter view, body turned 45 degrees to her right, face toward the camera at three-quarter, "
        "neutral expression. " + NOT, "2:3", ("ANCHOR", "BLAZER_ON")),
    job("EM_body_front_shoulders_v1", LOCK + STUDIO_BODY + OUTFIT + BLAZER_SH +
        "Front view, facing the camera, neutral expression. " + NOT, "2:3", ("ANCHOR", "BLAZER_SH")),
    job("EM_body_side_shirt_v1", LOCK + STUDIO_BODY + OUTFIT +
        "No blazer. Exact side view, her nose pointing to the left edge of the frame, full silhouette: "
        "straight posture, the low bun, flat stomach, length of arms and legs. " + NOT, "2:3"),
    job("EM_hands_v1", "Image 1 shows the woman; these are her hands. " + STUDIO_HEAD.replace("85mm", "100mm macro") +
        "Close-up of both hands of a slim 38-year-old woman held in front of a white shirt at waist height, "
        "palms down, fingers relaxed and slightly apart: slender fingers, short neat unpainted nails, slightly "
        "dry skin on the knuckles, fine veins; on the left wrist a small simple watch with a round light dial "
        "on a thin brown leather strap, dial facing outward; white shirt cuffs. Exactly five fingers on each "
        "hand. " + NOT, "4:3"),
    job("EM_watch_v1", "Product reference photograph of a woman's small simple wristwatch of 2009 lying on a "
        "neutral light grey surface, seen from above at a slight angle: round case about 28 mm, polished "
        "steel slightly dulled by wear, light cream dial with thin dark hour markers and slim hands, no "
        "numbers, no brand name, no text, no logo; thin brown leather strap, creased and darkened near the "
        "buckle from daily wear. Soft even light, everything sharp.", "4:3", ()),
]

spec = {
    "outDir": f"{MEDIA}/sheet_v1",
    "resolution": "2K",
    "aspect": "3:4",
    "refs": {
        "ANCHOR": f"{MEDIA}/sheet_v1/EM_anchor_v1.png",
        "BLAZER_ON": f"{MEDIA}/coat_v1/KD-B.png",
        "BLAZER_SH": f"{MEDIA}/coat_v1/KD-C.png",
    },
    "jobs": jobs,
}
(HERE / "EM_sheet_v1.json").write_text(json.dumps(spec, ensure_ascii=False, indent=2), encoding="utf-8")
print(len(jobs), "jobs")
