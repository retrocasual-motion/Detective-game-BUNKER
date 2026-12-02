# Builds AD_sheet_v1.json (phases 2-4 of CHARACTER_SHEET_PROCESS.md) from shared prompt parts.
# Run: python -I build_sheet_job.py  (writes the JSON next to this file)
import json, pathlib

HERE = pathlib.Path(__file__).parent
MEDIA = "E:/Projects/bunker-media/references/characters/adam"

LOCK = ("Image 1 shows the man. Keep his facial features exactly the same as Image 1: face shape, "
        "lean cheeks, jaw and chin, eyes, eyebrows, nose, mouth, ears, hairline, skin with freckles "
        "and sun spots on the forehead, fine greying stubble, the short salt-and-pepper hair. "
        "The vertical crease between the eyebrows stays a light thin natural line, never a deep groove. ")
GLASSES = ("He wears the same thin half-rim silver metal glasses as in Image 1, narrow rectangular "
           "lenses, metal bar on top and clear lower edge. ")
NOGLASSES = ("He is not wearing glasses at all; show a faint natural pressure mark on the sides of the "
             "nose bridge where glasses usually sit. ")
STUDIO_HEAD = ("Identity reference photograph for a character sheet. Neutral mid-grey seamless studio "
               "background, the same soft even frontal light from a large softbox with gentle fill as "
               "Image 1, no dramatic shadows, 85mm lens, sharp focus, very high detail of real skin, "
               "unretouched, no makeup. ")
STUDIO_BODY = ("Full-length identity reference photograph for a character sheet, head to shoes fully in "
               "frame with space above and below. Neutral light grey seamless studio background and "
               "floor, soft even light, no dramatic shadows, 50mm lens, everything sharp, real skin, "
               "unretouched. The man is about 183 cm tall, lean and wiry, narrow waist, no belly, long "
               "arms and legs, upright posture, arms relaxed at his sides, empty hands. ")
SHIRT = "Light grey oxford button-down shirt, top button open. "
OUTFIT = ("Light grey oxford button-down shirt, sleeves buttoned at the wrist, tucked into dark charcoal "
          "wool trousers, plain black leather belt, plain black leather lace-up shoes, slightly worn. ")
COAT = ("Over it a plain charcoal grey wool car coat, hip length, single-breasted, open, simple collar, "
        "slightly worn at the cuffs, like the coat in Image 2. ")
NOT = ("No text, no logos, no letters, no jewelry, no rings on any finger, no wedding ring, no watch, "
       "no bracelet, no tie, no pen in pocket, no keys, no badge.")


def job(label, prompt, aspect, refs=("ANCHOR",)):
    return {"label": label, "aspect": aspect, "refs": list(refs),
            "prompt": f"{label} (label for the list only, do not draw it). " + prompt}


jobs = [
    # Phase 2: head turnaround
    job("AD_head_front_noglasses_v1", LOCK + NOGLASSES + STUDIO_HEAD +
        "Head and shoulders, front view, facing the camera straight, eyes into the lens, neutral relaxed "
        "expression, mouth closed. " + SHIRT + NOT, "3:4"),
    job("AD_head_34L_v1", LOCK + GLASSES + STUDIO_HEAD +
        "Head and shoulders, three-quarter view: his head and body turned 45 degrees to his right so the "
        "left side of his face is toward the camera, eyes looking forward in the direction of his nose, "
        "neutral expression, mouth closed. " + SHIRT + NOT, "3:4"),
    job("AD_head_34R_v1", LOCK + GLASSES + STUDIO_HEAD +
        "Head and shoulders, three-quarter view: his head and body turned 45 degrees to his left so the "
        "right side of his face is toward the camera, eyes looking forward in the direction of his nose, "
        "neutral expression, mouth closed. " + SHIRT + NOT, "3:4"),
    job("AD_head_profL_v1", LOCK + GLASSES + STUDIO_HEAD +
        "Head and shoulders, exact side profile, his nose pointing to the left edge of the frame, one "
        "side of his face only: ear, the temple arm of the glasses, the shape of the nose, lips, jaw and chin in profile, "
        "neutral expression. " + SHIRT + NOT, "3:4"),
    job("AD_head_profR_v1", LOCK + GLASSES + STUDIO_HEAD +
        "Head and shoulders, exact side profile, his nose pointing to the right edge of the frame, one "
        "side of his face only: ear, the temple arm of the glasses, the shape of the nose, lips, jaw and chin in "
        "profile, neutral expression. " + SHIRT + NOT, "3:4"),
    job("AD_head_back34_v1", LOCK + GLASSES + STUDIO_HEAD +
        "Head and shoulders seen from behind at three-quarter back view: the back and side of his head, "
        "the haircut at the nape and around the ear, the grey at the temples, the temple arm of the "
        "glasses behind the ear, the collar of the shirt from behind. " + SHIRT + NOT, "3:4"),
    job("AD_head_34L_noglasses_v1", LOCK + NOGLASSES + STUDIO_HEAD +
        "Head and shoulders, three-quarter view: his head turned 45 degrees to his right so the left "
        "side of his face is toward the camera, eyes looking forward, neutral expression, mouth closed. "
        + SHIRT + NOT, "3:4"),
    job("AD_head_high_v1", LOCK + GLASSES + STUDIO_HEAD +
        "Head and shoulders photographed from slightly above, camera 40 cm higher than his eyes, he "
        "looks up into the lens: shows the hairline, the thinning at the temples and the top of the "
        "short haircut. Neutral expression. " + SHIRT + NOT, "3:4"),
    # Phase 3: expressions
    job("AD_expr_overglasses_v1", LOCK + GLASSES + STUDIO_HEAD +
        "Head and shoulders, front view. His signature look: head slightly lowered, the glasses slid a "
        "little down the nose, he looks straight at the camera over the top edge of the glasses, calm, "
        "strict, waiting for an answer, mouth closed in a straight line. " + SHIRT + NOT, "3:4"),
    job("AD_expr_speak_v1", LOCK + GLASSES + STUDIO_HEAD +
        "Head and shoulders, front view, he is speaking, caught mid-word: mouth half open on a vowel, "
        "upper and lower teeth partly visible, natural ordinary slightly uneven teeth, eyebrows relaxed, "
        "eyes into the lens, a calm manager giving instructions. " + SHIRT + NOT, "3:4"),
    job("AD_expr_speak34_v1", LOCK + GLASSES + STUDIO_HEAD +
        "Head and shoulders, three-quarter view, the left side of his face toward the camera, he is "
        "speaking mid-sentence to someone just off camera: mouth open, teeth partly visible, one eyebrow "
        "slightly raised, matter-of-fact. " + SHIRT + NOT, "3:4"),
    job("AD_expr_smile_v1", LOCK + GLASSES + STUDIO_HEAD +
        "Head and shoulders, front view, a short reserved closed-mouth smile, more in the corners of the "
        "mouth and the eyes than a grin, eyes into the lens. He rarely smiles. " + SHIRT + NOT, "3:4"),
    job("AD_expr_laugh_v1", LOCK + GLASSES + STUDIO_HEAD +
        "Head and shoulders, front view, a brief genuine dry laugh: mouth open, teeth visible, eyes "
        "narrowed with crow's feet, head tilted back a little, natural, not exaggerated. "
        + SHIRT + NOT, "3:4"),
    job("AD_expr_displeased_v1", LOCK + GLASSES + STUDIO_HEAD +
        "Head and shoulders, front view, displeased and cold: eyebrows drawn together, the crease "
        "between them a little more visible but still a natural thin fold, lips pressed, a hard look "
        "into the lens. Not angry shouting, controlled. " + SHIRT + NOT, "3:4"),
    # Phase 4: body, hands, glasses
    job("AD_body_front_coat_v1", LOCK + GLASSES + STUDIO_BODY + OUTFIT + COAT +
        "Front view, facing the camera, neutral expression. " + NOT, "2:3", ("ANCHOR", "COAT")),
    job("AD_body_34_coat_v1", LOCK + GLASSES + STUDIO_BODY + OUTFIT + COAT +
        "Three-quarter view, body turned 45 degrees to his right, face toward the camera at three-quarter, "
        "neutral expression. " + NOT, "2:3", ("ANCHOR", "COAT")),
    job("AD_body_front_shirt_v1", LOCK + GLASSES + STUDIO_BODY + OUTFIT +
        "No coat. Front view, facing the camera, neutral expression. " + NOT, "2:3"),
    job("AD_body_side_shirt_v1", LOCK + GLASSES + STUDIO_BODY + OUTFIT +
        "No coat. Exact side view, his nose pointing to the left edge of the frame, full silhouette: posture, slight forward set of the head, "
        "flat stomach, length of arms and legs. " + NOT, "2:3"),
    job("AD_hands_v1", "Image 1 shows the man; these are his hands. " + STUDIO_HEAD.replace("85mm", "100mm macro") +
        "Close-up of both hands of a lean 47-year-old man held in front of a light grey shirt at waist "
        "height, palms down, fingers relaxed and slightly apart: long fingers, visible tendons and veins, "
        "short clean nails, light freckles on the backs of the hands, fine greying hair on the wrists, "
        "shirt cuffs buttoned. Exactly five fingers on each hand. " + NOT, "4:3"),
    job("AD_glasses_v1", "Image 1 shows the man; this is his pair of glasses alone. Product reference "
        "photograph of the same thin half-rim silver metal glasses as in Image 1, lying unfolded on a "
        "neutral light grey surface, seen from the front and slightly above: narrow rectangular lenses, "
        "metal bar on top, clear lower edge held by thin nylon thread, small adjustable nose pads, thin "
        "straight temple arms with dark tips. Ordinary used glasses of 2009, light fine scratches on the "
        "metal, no brand marks, no text, no logo. Soft even light, everything sharp.", "4:3"),
]

spec = {
    "outDir": f"{MEDIA}/sheet_v1",
    "resolution": "2K",
    "aspect": "3:4",
    "refs": {
        "ANCHOR": f"{MEDIA}/sheet_v1/AD_anchor_v3.png",
        "COAT": f"{MEDIA}/probes_v2/AD-A1-3_full_coat.png",
    },
    "jobs": jobs,
}
(HERE / "AD_sheet_v1.json").write_text(json.dumps(spec, ensure_ascii=False, indent=2), encoding="utf-8")
print(len(jobs), "jobs")
