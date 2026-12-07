# Lea, sheet part 1 (phases 2-4 of CHARACTER_SHEET_PROCESS.md): 8 images, 2K, 8 x 18 cr.  Anchor = LE-Q1c (author 03.12).
# Scarf knot on HER left side; hint: faint pale strip and dent of a removed ring on the left ring finger.
# Run: python build_sheet_job.py -> LE_sheet_v1.json
import json, pathlib

HERE = pathlib.Path(__file__).parent
S = "E:/Projects/bunker-media/references/characters/lea/sheet_v1/"
LOCK = ("Image 1 shows the woman. Keep her facial features exactly the same as Image 1: face shape, jaw and chin, blue-grey "
        "eyes, dark brown straight soft eyebrows, nose, mouth, ears. Age 32. The skin between the eyebrows is smooth and flat: "
        "no crease, no dent. Real fair skin with visible pores, uneven tone and first fine lines by the eyes, as in Image 1, no "
        "make-up, no smoothing, not pink. ")
HAIR = ("The same black wavy hair, loose, to the shoulders, with the parting a little toward her right side and the fuller wave "
        "over her left temple. ")
EYES = "Deep in her eyes there is an old sadness that she hides; the face itself stays calm. "
HEAD = ("Identity reference photograph for a character sheet. Neutral light grey seamless studio background, the same soft even "
        "frontal light as Image 1, no dramatic shadows, 85mm lens, tack sharp, very high detail of real skin, unretouched. Head "
        "and shoulders, the head about 38 percent of the picture height. ")
SHIRT = ("The same charcoal grey washed cotton shirt with a small collar, top button open, worn for years, clean. ")
SCARF = ("The same old soft silk scarf in faded ochre with a thin brown border, close around the neck, tied in one small knot on "
         "the LEFT side of her neck (her own left), two short ends. ")
NOT = "No earrings, no necklace, no rings, no glasses, no pencil, no hairpins, no badge, no text, no logos."


def job(label, prompt, aspect="3:4", refs=("ANCHOR",)):
    return {"label": label, "aspect": aspect, "refs": list(refs),
            "prompt": f"{label} (label for the list only, do not draw it). " + prompt + NOT}


BODY = ("Full-length identity reference photograph, head to shoes fully in frame with space above and below, the camera at "
        "chest height, 50mm lens, neutral light grey seamless studio, soft even light, everything sharp, unretouched. She is "
        "171 cm tall, 53 kg, thin, with long limbs and narrow shoulders, healthy, not a fashion model; natural adult "
        "proportions, her height is seven and a half heads - the head is not enlarged. Standing quietly, arms relaxed at her "
        "sides, empty hands. The charcoal shirt is loose, hangs over the trousers, long sleeves buttoned at the wrists; dark "
        "plain trousers, plain worn dark flat shoes. ")
jobs = [
    job("LE_head_34L_v1", LOCK + HAIR + EYES + HEAD + "Three-quarter view: head and body turned 45 degrees so that her left cheek "
        "is toward the camera and her nose points to the left edge of the frame, eyes looking where the nose points, mouth "
        "closed. The scarf knot is on the side turned to the camera. " + SHIRT + SCARF),
    job("LE_head_34R_v1", LOCK + HAIR + EYES + HEAD + "Three-quarter view: head and body turned 45 degrees so that her right cheek "
        "is toward the camera and her nose points to the right edge of the frame, eyes looking where the nose points, mouth "
        "closed. The scarf knot is on the far side, almost hidden. " + SHIRT + SCARF),
    job("LE_head_profL_v1", LOCK + HAIR + HEAD + "Exact side profile, her nose pointing to the LEFT edge of the frame, the left "
        "side of the head toward the camera: the hair is tucked behind the ear and falls to the shoulder, the line of forehead, "
        "nose, lips and chin, the scarf knot in front of us. " + SHIRT + SCARF),
    job("LE_head_back34_v1", LOCK + HEAD + "Seen from behind at three-quarter back view: the black wavy hair to the shoulders from "
        "behind, a little of the cheek and jaw, the ochre scarf only just seen under the hair. " + SHIRT + SCARF),
    job("LE_expr_speak_v1", LOCK + HAIR + EYES + HEAD + "Front view, she is speaking quietly, caught mid-word: mouth half open, "
        "upper teeth partly visible, ordinary natural teeth; attentive, eyes into the lens, eyebrows relaxed. " + SHIRT + SCARF),
    job("LE_expr_smile_v1", LOCK + HAIR + EYES + HEAD + "Front view, a small shy natural smile with closed lips; the eyes do not "
        "quite join in. " + SHIRT + SCARF),
    job("LE_body_front_v1", LOCK + HAIR + BODY + "Facing the camera. " + SCARF, "2:3"),
    job("LE_hands_v1", "These are the hands of the woman in Image 1. Close-up identity reference photograph, neutral light grey "
        "background, soft even light, 100mm macro lens, everything sharp, unretouched. Seen from her own point of view: both hands rest one beside the other, fingers pointing to the top of the picture, palms "
        "down, on a plain light grey table, the cuffs of the charcoal cotton shirt at the wrists. Thin long fingers of a woman who "
        "draws, short clean unpolished nails, fair skin, fine lines on the knuckles, veins hardly seen. The left hand is the one on "
        "the LEFT of the picture, its thumb points to the right. At the base of the ring finger of this left hand there was a ring "
        "for years and it is gone: a narrow band of skin there is very slightly paler and very slightly pressed in, easy to miss. "
        "No ring anywhere. Exactly five fingers on each hand. ", "4:3"),
]
if __name__ == "__main__":
    from PIL import Image
    a = Image.open(S + "LE-Q1c.png").convert("RGB")
    a.save(S + "LE_anchor_v1.png")
    a.resize((1792, 2400), Image.LANCZOS).save(S + "LE_anchor_v1_2k.png")
    spec = {"outDir": S[:-1], "resolution": "2K", "aspect": "3:4", "refs": {"ANCHOR": S + "LE_anchor_v1_2k.png"}, "jobs": jobs}
    (HERE / "LE_sheet_v1.json").write_text(json.dumps(spec, ensure_ascii=False, indent=2), encoding="utf-8")
    print(len(jobs), "jobs")
