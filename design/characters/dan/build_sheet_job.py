# Builds DN_sheet_v1.json (phases 2-4 of CHARACTER_SHEET_PROCESS.md) for Dan Miller.
# Words from DN_PASSPORT.md: type "the fixer", face pleasant as cast, the rest an ordinary working man;
# accent DN-A + DN-B (vest) + DN-C (hands, unlike Gabriel's); no dent between the brows (author 03.12).
# Run: python -I build_sheet_job.py  (writes the JSON next to this file)
import json, pathlib

HERE = pathlib.Path(__file__).parent
MEDIA = "E:/Projects/bunker-media/references/characters/dan"

LOCK = ("Image 1 shows the man. Keep his facial features exactly the same as Image 1: the round face, cheeks, "
        "jaw and chin, small grey-blue eyes, eyebrows, nose, mouth, ears, the balding hairline with a receding "
        "front and thinning crown and the short sides, skin with pores, uneven tone and squint lines; shaved "
        "this morning. The area between the eyebrows stays smooth: no vertical crease, no dent above the nose. "
        "Not younger, not slimmer, not groomed or polished. ")
STUDIO_HEAD = ("Identity reference photograph for a character sheet. Neutral mid-grey seamless studio "
               "background, the same soft even frontal light from a large softbox with gentle fill as "
               "Image 1, no dramatic shadows, 85mm lens, sharp focus, very high detail of real skin, "
               "unretouched. ")
STUDIO_BODY = ("Full-length identity reference photograph for a character sheet, head to boots fully in "
               "frame with space above and below. Neutral light grey seamless studio background and floor, "
               "soft even light, no dramatic shadows, 50mm lens, everything sharp, real skin, unretouched. "
               "The man is about 185 cm, broad shoulders, heavy-set with a small belly, a thick neck, standing "
               "solidly, arms relaxed at his sides, empty hands. ")
TOP = ("A worn muted blue-grey plaid flannel work shirt, collar open; over it the faded olive canvas work vest "
       "of Image 1, worn but intact, no holes. ")
OUTFIT = ("A worn muted blue-grey plaid flannel work shirt, sleeves down and buttoned at the wrists (not rolled "
          "up); over it a faded olive canvas work vest with many pockets, as in Image 1: faded on the shoulders, "
          "pocket edges slightly worn, intact, no holes; the pockets full and a little sagging, flaps mostly "
          "closed, only shapeless bulges and dark indistinct edges, no readable object. Worn khaki work "
          "trousers, scuffed brown leather work boots. On his left wrist a new, clearly more expensive watch "
          "than anything else he wears: polished steel case and steel bracelet, dark dial, no scratches, no "
          "readable brand. ")
HANDS = ("Big fleshy hands, pale pinkish skin, thick short fingers, nails cut short and straight, dark grey grease "
         "ingrained in the cracks by the nails and in the knuckle creases (washed but not quite clean), a couple "
         "of small old pale scars and one small old burn mark on the back of a hand; no fresh cuts, no scabs, "
         "no plaster. ")
NOT = ("No text, no logos, no patch, no label, no rings, no wedding ring, no necklace, no glasses, no cap, no "
       "keys, no radio, no tape measure, no pen behind the ear.")


def job(label, prompt, aspect, refs=("ANCHOR",)):
    return {"label": label, "aspect": aspect, "refs": list(refs),
            "prompt": f"{label} (label for the list only, do not draw it). " + prompt}


jobs = [
    # Phase 2: head turnaround
    job("DN_head_34L_v1", LOCK + STUDIO_HEAD +
        "Head and shoulders, three-quarter view: his head and body turned 45 degrees to his right so the left "
        "side of his face is toward the camera, eyes looking forward in the direction of his nose, neutral "
        "expression, mouth closed. " + TOP + NOT, "3:4"),
    job("DN_head_34R_v1", LOCK + STUDIO_HEAD +
        "Head and shoulders, three-quarter view: his head and body turned 45 degrees to his left so the right "
        "side of his face is toward the camera, eyes looking forward in the direction of his nose, neutral "
        "expression, mouth closed. " + TOP + NOT, "3:4"),
    job("DN_head_profL_v1", LOCK + STUDIO_HEAD +
        "Head and shoulders, exact side profile, his nose pointing to the left edge of the frame: ear, the "
        "receding hairline and the short sides in profile, the shape of the nose, lips, chin and the thick neck, "
        "neutral expression. " + TOP + NOT, "3:4"),
    job("DN_head_profR_v1", LOCK + STUDIO_HEAD +
        "Head and shoulders, exact side profile, his nose pointing to the right edge of the frame: ear, the "
        "receding hairline and the short sides in profile, the shape of the nose, lips, chin and the thick neck, "
        "neutral expression. " + TOP + NOT, "3:4"),
    job("DN_head_back34_v1", LOCK + STUDIO_HEAD +
        "Head and shoulders seen from behind at three-quarter back view: the back and side of his head, the "
        "thinning crown and the short-cut back and sides, the thick neck, the collar of the shirt and the back "
        "of the vest. " + TOP + NOT, "3:4"),
    job("DN_head_high_v1", LOCK + STUDIO_HEAD +
        "Head and shoulders photographed from slightly above, camera 40 cm higher than his eyes, he looks up "
        "into the lens: shows the receding hairline and the thinning crown from above. Neutral expression. "
        + TOP + NOT, "3:4"),
    # Phase 3: expressions
    job("DN_expr_speak_v1", LOCK + STUDIO_HEAD +
        "Head and shoulders, front view, he is speaking, caught mid-word: mouth half open on a vowel, upper and "
        "lower teeth partly visible, ordinary slightly uneven teeth, eyebrows relaxed, eyes into the lens, a "
        "slow plain-spoken engineer explaining what he looks after. " + TOP + NOT, "3:4"),
    job("DN_expr_speak34_v1", LOCK + STUDIO_HEAD +
        "Head and shoulders, three-quarter view, the left side of his face toward the camera, he is speaking "
        "mid-sentence to someone just off camera: mouth open, teeth partly visible, calm and matter-of-fact. "
        + TOP + NOT, "3:4"),
    job("DN_expr_smile_v1", LOCK + STUDIO_HEAD +
        "Head and shoulders, front view, a short reserved smile with closed lips, brief and to the point, more "
        "in the eyes than the mouth, not jolly. " + TOP + NOT, "3:4"),
    job("DN_expr_laugh_v1", LOCK + STUDIO_HEAD +
        "Head and shoulders, front view, a short low laugh he keeps down: mouth slightly open, teeth a little "
        "visible, eyes narrowed with squint lines, head tilted down a little; natural, restrained, not loud. "
        + TOP + NOT, "3:4"),
    job("DN_expr_displeased_v1", LOCK + STUDIO_HEAD +
        "Head and shoulders, front view, displeased: brows lowered and level, eyes narrowed, lips pressed, jaw "
        "set, a heavy flat look into the lens; still no deep vertical crease between the brows. Strong but "
        "controlled. " + TOP + NOT, "3:4"),
    job("DN_expr_listen_v1", LOCK + STUDIO_HEAD +
        "Head and shoulders, front view, his trait: head tilted slightly to one side as if listening to a sound "
        "in the building, eyes a little off the lens toward the sound, mouth closed, attentive and calm. "
        + TOP + NOT, "3:4"),
    job("DN_expr_tired_v1", LOCK + STUDIO_HEAD +
        "Head and shoulders, front view, tired and thoughtful: gaze down and past the camera, eyelids heavy, "
        "mouth relaxed and closed, a little stubble shadow is fine. " + TOP + NOT, "3:4"),
    # Phase 4: body, hands, watch, vest
    job("DN_body_front_v1", LOCK + STUDIO_BODY + OUTFIT + "Front view, facing the camera, neutral expression. "
        + NOT, "2:3"),
    job("DN_body_34_v1", LOCK + STUDIO_BODY + OUTFIT + "Three-quarter view, body turned 45 degrees to his right, "
        "face toward the camera at three-quarter, neutral expression. " + NOT, "2:3"),
    job("DN_body_side_v1", LOCK + STUDIO_BODY + OUTFIT + "Exact side view, his nose pointing to the left edge of "
        "the frame, full silhouette: posture, belly, the vest pockets in profile, length of arms and legs. " + NOT,
        "2:3"),
    job("DN_hands_v1", "Image 1 shows the man; these are his hands. " + STUDIO_HEAD.replace("85mm", "100mm macro") +
        "Close-up of both hands of a big heavy-set 41-year-old man held in front of the plaid flannel shirt at "
        "waist height, palms down, fingers relaxed and slightly apart. " + HANDS + "On the left wrist the new "
        "polished steel watch on a steel bracelet, dark dial; buttoned plaid shirt cuffs. Exactly five fingers on "
        "each hand. " + NOT, "4:3"),
    job("DN_watch_v1", "Product reference photograph of a man's new steel wristwatch of 2008 lying on a neutral "
        "light grey surface, seen from above at a slight angle: round polished steel case about 42 mm, steel link "
        "bracelet, dark dial with clean applied hour markers and luminous hands, a date window, no brand name, no "
        "text, no logo; brand new, no scratches - clearly more expensive than a worker's watch, but not flashy, "
        "no gold. Soft even light, everything sharp.", "4:3", ()),
    job("DN_vest_v1", "Product reference photograph of a man's olive canvas work vest as in Image 1, laid flat on a "
        "neutral light grey surface, front view: many pockets with flaps, a front zip, faded on the shoulders, "
        "pocket edges slightly worn, an old faint washed-out grease mark, intact, no holes, no fringe; pockets "
        "empty and flat. No patch, no label, no brand mark, no text. Soft even light, everything sharp.", "4:3"),
]

spec = {
    "outDir": f"{MEDIA}/sheet_v1",
    "resolution": "2K",
    "aspect": "3:4",
    "refs": {"ANCHOR": f"{MEDIA}/sheet_v1/DN_anchor_v1.png"},
    "jobs": jobs,
}
(HERE / "DN_sheet_v1.json").write_text(json.dumps(spec, ensure_ascii=False, indent=2), encoding="utf-8")
print(len(jobs), "jobs")
