# Mika, character sheet from MK_anchor_v1 (phases 2-4 of CHARACTER_SHEET_PROCESS.md): 15 images, 2K, 15 x 18 cr.
# Run: python build_sheet_job.py -> MK_sheet_v1.json
import json, pathlib
HERE = pathlib.Path(__file__).parent
C = "E:/Projects/bunker-media/references/characters/mika/"
LOCK = ("Image 1 shows the woman. Keep her facial features exactly the same as Image 1: face shape, jaw and chin, dark brown eyes, straight dark eyebrows, nose, full lips. Japanese-American, 28, "
        "youthful but clearly an adult. Smooth between the eyebrows, no crease, no dent. Real skin with fine visible pores, slightly uneven tone, natural unpainted lips, no make-up, not smoothed. ")
HAIR = "The same straight black bob ending just above the shoulders, with thin see-through bangs. "
HEAD = ("Identity reference photograph for a character sheet. Neutral light grey seamless background, the same soft daylight from the front left as Image 1, 85mm lens, tack sharp, very high detail "
        "of real skin and hair, unretouched. Head and shoulders, the head about 40 percent of the picture height. ")
TOP = "The same oversized washed-black hooded sweatshirt, hood on the back, black drawstrings, white T-shirt at the neck. "
NOT = "No glasses, no earrings, no necklace, no moles, no freckles, no bag, no badge, no text, no logos."
BODY = ("Full-length identity reference photograph, head to shoes fully in frame with space above and below, camera at chest height, 50mm lens, neutral light grey seamless studio, soft even light, everything sharp, unretouched. "
        "She is 163 cm tall, 54 kg, small ordinary build, not a fashion model; natural adult proportions, her height is seven heads, the head is not enlarged. Relaxed slightly slouched stance, weight on one leg. "
        "Clothes exactly as in Image 2: oversized washed-black hooded sweatshirt with the sleeves pushed up to the elbows, loose faded blue jeans with turned-up hems, worn black canvas high-top sneakers with white toes, "
        "plain canvas at the ankle, no star, no badge. Short nails with black polish, thin silver rings on the right index, middle and ring fingers. Empty hands. ")


def job(label, prompt, aspect="3:4", refs=("ANCHOR",)):
    return {"label": label, "aspect": aspect, "refs": list(refs), "prompt": f"{label} (label for the list only, do not draw it). " + prompt + NOT}


H = LOCK + HAIR + HEAD + TOP
BR = ("ANCHOR", "OUTFIT")
jobs = [
    job("MK_head_34L_v1", H + "Three-quarter view: head and body turned 45 degrees, her nose points to the LEFT edge of the frame, eyes looking where the nose points, mouth closed. "),
    job("MK_head_34R_v1", H + "Three-quarter view: head and body turned 45 degrees, her nose points to the RIGHT edge of the frame, eyes looking where the nose points, mouth closed. "),
    job("MK_head_profL_v1", H + "Exact side profile, her nose pointing to the LEFT edge of the frame; the hair is tucked behind the ear, the line of forehead under the bangs, small nose, full lips and chin. "),
    job("MK_head_profR_v1", H + "Exact side profile, her nose pointing to the RIGHT edge of the frame; the hair covers the ear. "),
    job("MK_head_back34_v1", LOCK + HAIR + HEAD + TOP + "Seen from behind, three-quarter back view: the blunt even line of the black bob, a little of the cheek and jaw, the hood lying on the back. "),
    job("MK_head_high_v1", H + "Seen from a camera high above in front, about 45 degrees down, like a ceiling camera but sharp: the parting, the top of the head, the bangs, she looks ahead of her, not up. "),
    job("MK_expr_speak_v1", H + "Front view, caught mid-word in a quick lively speech: mouth half open, ordinary natural teeth partly visible, eyes into the lens. "),
    job("MK_expr_sly_v1", H + "Front view, a small sly half-smile: lips closed, one corner of the mouth raised, eyes slightly narrowed, she knows she has caught you. "),
    job("MK_expr_laugh_v1", H + "Front view, a real short laugh, natural ordinary teeth, eyes narrowed by the laugh, small natural folds. "),
    job("MK_expr_displeased_v1", H + "Front view, openly suspicious and annoyed: lips pressed, one eyebrow a little higher, chin down, staring at you. "),
    job("MK_expr_fear_v1", H + "Front view, frightened but hiding it: eyes a little wider, lips slightly parted, breath held, slight shadows under the eyes of a sleepless night. "),
    job("MK_body_front_v1", LOCK + HAIR + BODY + "Facing the camera, arms down. ", "2:3", BR),
    job("MK_body_34_v1", LOCK + HAIR + BODY + "Body turned 45 degrees, one hand in the jeans pocket. ", "2:3", BR),
    job("MK_body_side_v1", LOCK + HAIR + BODY + "Exact side view, facing the left edge of the frame. ", "2:3", BR),
    job("MK_hands_v1", "These are the hands of the woman in Image 1, as in Image 2. Close-up identity reference photograph, neutral light grey background, soft even light, 100mm macro lens, everything sharp, unretouched. "
        "Seen from her own point of view: both hands rest one beside the other, palms down, fingers pointing to the top of the picture, on a plain light grey table, pushed-up cuffs of the black sweatshirt on the forearms. "
        "Slim small hands of a 28-year-old, natural skin, fine knuckle lines, short nails with black polish slightly chipped at two tips. The RIGHT hand is on the right side of the picture, its thumb points to the left: three thin "
        "plain silver rings, one each on its index, middle and ring fingers; a small hardened writer's callus on the side of the last joint of its middle finger and a faint washed-out smudge of blue ink beside it, easy to miss. "
        "The left hand is on the left of the picture, its thumb points to the right, one thin silver ring on its index finger, NO ring on its ring finger. Exactly five fingers on each hand. ", "4:3", ("ANCHOR", "HAND")),
]
if __name__ == "__main__":
    from PIL import Image
    S = C + "sheet_v2/"
    im = Image.open(C + "outfits_v1/MO-A.png").convert("RGB")     # the right figure: the bob
    im.crop((im.width * 2 // 3, 0, im.width, im.height)).resize((1224, 2048), Image.LANCZOS).save(S + "_outfit.png")
    im = Image.open(C + "interview_m_v1/MK_IS_M_v1.png").convert("RGB"); k = im.width / 1920
    im.crop([int(v * k) for v in (780, 400, 1000, 650)]).resize((900, 1023), Image.LANCZOS).save(S + "_hand.png")
    (HERE / "MK_sheet_v1.json").write_text(json.dumps({"outDir": S[:-1], "resolution": "2K", "aspect": "3:4",
        "refs": {"ANCHOR": S + "MK_anchor_v1_2k.png", "OUTFIT": S + "_outfit.png", "HAND": S + "_hand.png"}, "jobs": jobs}, ensure_ascii=False, indent=2), encoding="utf-8")
    print(len(jobs), "jobs")
