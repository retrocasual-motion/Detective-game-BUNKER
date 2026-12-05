# Mika, sheet re-shoots: ears covered, rings on the right hand, plain sneakers, young hands. 8 images, 2K, 8 x 18 cr.
# Run: python build_sheet2_job.py -> MK_sheet_v2.json
import json, pathlib
from build_sheet_job import C, H, LOCK, HAIR, HEAD, TOP, BODY, job
HERE = pathlib.Path(__file__).parent
S = C + "sheet_v2/"
B = LOCK + HAIR + BODY.split("Short nails")[0] + ("The sneakers are completely plain unbranded black canvas, the turned-up hems hang over the ankles and hide the top of the shoes. Image 3 shows her side profile. Short nails with black polish. "
    "Her RIGHT hand wears three thin plain silver rings (index, middle, ring finger), her LEFT hand wears one thin plain ring on the index finger only. Empty hands. Pure neutral grey background without any colour tint. ")
BR = ("ANCHOR", "FRONT", "PROFR")
EARS = "The hair hangs straight down over the ears, both ears are completely hidden, nothing is tucked behind the ear. "
jobs = [
    job("MK_head_profL_v2", H + EARS + "Image 2 shows her profile from the other side: same forehead, small nose, lips and chin. Exact 90 degree side profile, only one eye visible, her nose pointing to the LEFT edge of the frame. ", "3:4", ("ANCHOR", "PROFR")),
    job("MK_head_back34_v2", LOCK + HAIR + HEAD + TOP + EARS + "Seen from behind, three-quarter back view: the blunt even line of the black bob, only a little of the cheek and jaw, the hood lying on the back. ", "3:4", ("ANCHOR", "PROFR")),
    job("MK_head_high_v2", H + EARS + "The camera hangs near the ceiling in front of her and looks steeply down, 50 degrees, like a security camera but sharp. We see mostly the top of the head and the parting, the face strongly foreshortened, "
        "the shoulders and the toes of her shoes far below. She looks straight ahead, not at the camera. "),
    job("MK_expr_speak_v2", H + "Image 2 shows her laughing: the teeth are exactly the same teeth. Front view, caught mid-word in a quick lively speech: mouth a little open, only the edges of the upper teeth visible, eyes into the lens. ", "3:4", ("ANCHOR", "LAUGH")),
    job("MK_body_front_v2", B + "Facing the camera, arms down, backs of the hands half visible: the three rings are on the hand at the LEFT side of the picture. ", "2:3", BR),
    job("MK_body_34_v2", B + "Body and head turned 45 degrees towards the left edge of the picture, arms hanging relaxed. ", "2:3", BR),
    job("MK_body_side_v2", B + "Exact side view, facing the left edge of the frame. The near hand is her LEFT hand: exactly one ring, on the index finger. ", "2:3", BR),
    job("MK_hands_v2", "The hands of the young woman in Image 1; Image 2 shows her right hand with its slim fingers and rings. Close-up identity reference photograph, plain light grey table, soft even daylight, 100mm macro lens, sharp, unretouched. "
        "She sits opposite the camera: both forearms come in from the TOP edge, palms down, fingers pointing to the BOTTOM of the picture, pushed-up cuffs of the black sweatshirt. Slim small delicate hands of a woman in her twenties, long narrow fingers, "
        "smooth young skin with fine pores and soft knuckles, hardly any veins. Short nails, black polish slightly chipped at two tips. The hand on the LEFT side of the picture wears three thin plain silver rings on index, middle and ring fingers, "
        "and has a faint washed-out smudge of blue ink on the side of the middle finger, easy to miss. The hand on the RIGHT side wears one thin ring on the index finger and nothing else. The thumbs are bare, no rings on thumbs. Exactly five fingers on each hand. ",
        "4:3", ("ANCHOR", "HAND")),
]
(HERE / "MK_sheet_v2.json").write_text(json.dumps({"outDir": S[:-1], "resolution": "2K", "aspect": "3:4",
    "refs": {"ANCHOR": S + "MK_anchor_v1_2k.png", "FRONT": S + "MK_body_front_v1.png", "PROFR": S + "MK_head_profR_v1.png", "LAUGH": S + "MK_expr_laugh_v1.png", "HAND": S + "_hand.png"},
    "jobs": jobs}, ensure_ascii=False, indent=2), encoding="utf-8")
print(len(jobs), "jobs")
