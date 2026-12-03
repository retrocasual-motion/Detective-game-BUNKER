# Kate, sheet part 1 (phases 2-4 of CHARACTER_SHEET_PROCESS.md): 8 most needed images, 2K.
# Anchor = KT-anchor-2 (author 03.12: Kate's bun is seen from the front), back of the hair = HR-G loop.
# Accent KW-B + KW-C: a medic's hands, knitted sleeves pushed up; trait: watch dial on the INNER left wrist.
# Run: python -I build_sheet_job.py -> KT_sheet_v1.json
import json, pathlib

HERE = pathlib.Path(__file__).parent
M = "E:/Projects/bunker-media/references/characters/kate/"
LOCK = ("Image 1 shows the woman. Keep her facial features exactly the same as Image 1: face shape, jaw and chin, "
        "brown eyes, thick straight red-brown eyebrows, nose, mouth, ears, the same freckles in the same places and "
        "density, the same auburn-red hair with the soft side-swept fringe. Age 36. The skin between the eyebrows is "
        "smooth and flat: no crease, no dent. Fair skin with pores and uneven tone, no make-up, no smoothing. ")
BUN = ("Hair gathered into a low loose bun at the nape, a little toward her right side, held by a plain dark hair "
       "elastic, a few short strands loose by the ears. ")
HEAD = ("Identity reference photograph for a character sheet. Neutral light grey seamless studio background, the same "
        "soft even frontal light as Image 1, no dramatic shadows, 85mm lens, sharp focus, very high detail of real "
        "skin, unretouched. Head and shoulders, the head about 38 percent of the picture height. ")
TOP = "Plain fine-knit crew-neck sweater in muted moss green over a white T-shirt, worn for years, clean. "
NOT = ("No earrings, no necklace, no rings, no glasses, no pen or pencil, no hairpins, no badge, no text, no logos.")


def job(label, prompt, aspect="3:4", refs=("ANCHOR",)):
    return {"label": label, "aspect": aspect, "refs": list(refs),
            "prompt": f"{label} (label for the list only, do not draw it). " + prompt + NOT}


jobs = [
    job("KT_head_34L_v1", LOCK + BUN + HEAD + "Three-quarter view: head and body turned 45 degrees so that her left "
        "cheek is toward the camera and her nose points to the left edge of the frame, eyes looking where the nose "
        "points, calm, mouth closed. " + TOP),
    job("KT_head_34R_v1", LOCK + BUN + HEAD + "Three-quarter view: head and body turned 45 degrees so that her right "
        "cheek is toward the camera and her nose points to the right edge of the frame, eyes looking where the nose "
        "points, calm, mouth closed; the low bun is visible behind the neck. " + TOP),
    job("KT_head_profR_v1", LOCK + BUN + HEAD + "Exact side profile, her nose pointing to the right edge of the frame: "
        "ear, the fringe, the line of nose, lips and chin, the low bun at the nape in profile. " + TOP),
    job("KT_head_back34_v1", LOCK + HEAD + "Seen from behind at three-quarter back view. Image 2 shows the same woman's "
        "hair from behind: the same low loop bun with a dark elastic and short loose ends, carelessly done; make the "
        "hair colour that of Image 1, a little less orange. " + TOP, refs=("ANCHOR", "HAIR")),
    job("KT_expr_speak_v1", LOCK + BUN + HEAD + "Front view, she is speaking, caught mid-word: mouth half open, teeth "
        "partly visible, ordinary slightly uneven teeth; warm, quick, kind, eyes into the lens, eyebrows relaxed. "
        + TOP),
    job("KT_expr_smile_v1", LOCK + BUN + HEAD + "Front view, a soft natural smile with closed lips, more in the eyes "
        "than the mouth, a little tired; someone you would come to at night if you could not sleep. " + TOP),
    job("KT_body_front_v1", LOCK + BUN + "Full-length identity reference photograph, head to shoes fully in frame with "
        "space above and below, the camera at chest height, 50mm lens, neutral light grey seamless studio, soft even "
        "light, everything sharp, unretouched. She is 165 cm tall, about 62 kg, ordinary healthy build, narrow "
        "shoulders; natural adult proportions, her height is seven and a half heads - the head is not enlarged. "
        "Standing freely, facing the camera, arms relaxed at her sides, empty hands. " + TOP + "The knitted sleeves are "
        "pushed up to the middle of the forearms (pushed, bunched knit, not rolled or folded). Dark grey plain "
        "trousers, plain worn dark flat shoes. On the left wrist only a thin dark watch strap is seen from this side. ",
        "2:3"),
    job("KT_hands_v1", "These are the hands of the woman in Image 1. Close-up identity reference photograph, neutral "
        "light grey background, soft even light, 100mm macro lens, everything sharp, unretouched. Both forearms held "
        "in front of the moss green sweater, the knitted sleeves pushed up to the middle of the forearms. Her left "
        "forearm is turned PALM UP: we see the open palm, the inner wrist with its faint tendons, and the watch is "
        "worn the way nurses wear it - the round white dial lies on this INNER side of the wrist, right below the "
        "palm, in the middle of the soft inner skin. Her right hand lies palm down beside it: we see its back and "
        "nails. Small plain old steel watch, white dial with black hands and simple marks without brand, thin worn "
        "dark leather strap. Fair skin with a few pale freckles on the forearms, plain clean healthy hands, nails cut "
        "very short, no polish, no redness, no rash, no wounds. Exactly five fingers on each hand. ", "4:3"),
]
spec = {"outDir": M + "sheet_v1", "resolution": "2K", "aspect": "3:4",
        "refs": {"ANCHOR": M + "sheet_v1/KT_anchor_v1_2k.png", "HAIR": M + "hair_v2/HR-G_back.png"}, "jobs": jobs}
(HERE / "KT_sheet_v1.json").write_text(json.dumps(spec, ensure_ascii=False, indent=2), encoding="utf-8")
print(len(jobs), "jobs")
