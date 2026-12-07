# Lea, sheet: fixes of part 1 and the independent half of part 2 (2K, 9 x 18 cr.).
# Part 1 rejects: 34R (wide dark nose), profL (not a true profile), back34 (not from behind), speak (two rows of teeth), hands (coarse, red).
# Run: python build_sheet2_job.py -> LE_sheet2_v1.json
import json
from build_sheet_job import BODY, EYES, HAIR, HEAD, HERE, LOCK, S, SCARF, SHIRT, job

jobs = [
    job("LE_head_34R_v2", LOCK + HAIR + EYES + HEAD + "Three-quarter view: head and body turned 45 degrees, her nose points to the "
        "RIGHT edge of the frame, eyes looking where the nose points, mouth closed. Image 2 shows her turned the other way: the "
        "same straight slim nose with a small neat tip, evenly lit, no dark shadow on it. The scarf knot is on the far side. " + SHIRT
        + SCARF, refs=("ANCHOR", "L34")),
    job("LE_head_profL_v2", LOCK + HAIR + HEAD + "A STRICT side profile like a passport profile photo: the camera is exactly "
        "perpendicular to her gaze, the head turned a full 90 degrees, nose pointing to the LEFT edge of the frame. Only one eye, "
        "one eyebrow, one nostril and half of the mouth exist in the picture; the far eye and far cheek cannot be seen. A clean "
        "outline of forehead, straight slim nose, lips and chin against the grey. Hair tucked behind the ear. " + SHIRT + SCARF),
    job("LE_head_back34_v2", HEAD + "The woman of Image 1 photographed FROM BEHIND, she stands with her back to the camera and looks "
        "away from us: we see the back of her head, her black wavy loose hair to the shoulders with a soft natural parting at the "
        "crown, the back of the shirt and shoulders. Her head is turned a little to the left, so past the hair only the edge of the "
        "left cheekbone and jaw is seen; no eyes, no nose, no mouth. The ochre scarf shows only as a narrow strip between hair and "
        "collar. " + SHIRT),
    job("LE_expr_speak_v2", LOCK + HAIR + EYES + HEAD + "Front view, she is speaking quietly, caught on a soft vowel: the lips parted "
        "naturally about a centimetre, only the lower edges of the upper front teeth are seen, even, natural off-white, close "
        "together; the lower teeth are hidden by the lip, darkness of the mouth between. Attentive, eyes into the lens. " + SHIRT
        + SCARF),
    job("LE_hands_v2", "These are the hands of the 32-year-old slim woman in Image 1. Close-up identity reference photograph from her "
        "own point of view: both hands rest side by side on a plain light grey table, palms down, relaxed, fingers pointing to the "
        "top of the picture, cuffs of the charcoal cotton shirt at the wrists. Soft even neutral light, 100mm macro lens, sharp, "
        "unretouched. Beautiful slender hands with long thin fingers, young smooth fair skin of the same calm tone as her face, not "
        "red, fine pores, only light creases on the knuckles, veins almost invisible, short oval clean nails without polish. Her left "
        "hand is on the LEFT of the picture. On its ring finger, between the palm knuckle and the middle joint, close to the palm "
        "knuckle, a narrow straight band 4 mm wide where a ring was worn for years: the skin there is a shade paler and a touch "
        "narrower, easy to miss. No ring anywhere. Exactly five fingers on each hand. ", "4:3"),
    job("LE_head_high_v1", LOCK + HAIR + HEAD + "HIGH ANGLE: the camera hangs near the ceiling in front of her and looks steeply down, 45 "
        "degrees. She does not know about it: she looks straight ahead along the floor of the room, NOT at the camera, head level. So "
        "we see mostly the top of her head and the parting, the forehead, the upper eyelids, the nose from above, a small "
        "foreshortened chin, the tops of both shoulders and the grey floor behind her. Relaxed, calm face. " + SHIRT + SCARF),
    job("LE_expr_displeased_v1", LOCK + HAIR + HEAD + "Front view. A restrained disapproval, acted the way a good film actor does it, with "
        "very little: lips closed and slightly pressed, the corners of the mouth a little down, the head turned a few degrees away "
        "while the eyes stay on the lens, a level, cool, unconvinced look, lower eyelids slightly tightened. The forehead is relaxed "
        "and smooth, both eyebrows level and far apart; the chin smooth. " + SHIRT + SCARF),
    job("LE_expr_sad_v1", LOCK + HAIR + HEAD + "Front view. A moment when she thinks nobody is looking and stops hiding her grief: the face is "
        "still, the mouth closed and soft, the gaze has dropped a little below and past the camera, the eyes slightly moist and far "
        "away, upper eyelids a little heavy. No tears, no frown, no drama; it must read at a glance as deep quiet sadness. " + SHIRT
        + SCARF),
    job("LE_body_34_v1", LOCK + HAIR + BODY + "Image 2 shows the same woman standing: keep the same clothes, shoes, figure and the same size of "
        "the head against the body. Three-quarter view, the whole body turned 45 degrees, her nose pointing to the left edge of the "
        "frame. " + SCARF, "2:3", ("ANCHOR", "BODY", "L34")),
]
spec = {"outDir": S[:-1], "resolution": "2K", "aspect": "3:4",
        "refs": {"ANCHOR": S + "LE_anchor_v1_2k.png", "L34": S + "LE_head_34L_v1.png", "BODY": S + "LE_body_front_v1.png"}, "jobs": jobs}
(HERE / "LE_sheet2_v1.json").write_text(json.dumps(spec, ensure_ascii=False, indent=2), encoding="utf-8")
print(len(jobs), "jobs")
