# Phase 6: Adam's face in three case-like scenes (identity test, not case assets).
# Run: python -I build_scene_test_job.py  ->  AD_scene_test_v1.json
import json, os

SHEET = "E:/Projects/bunker-media/references/characters/adam/sheet_v1/"
OUT = "E:/Projects/bunker-media/references/characters/adam/scene_test_v1"

LOCK = ("Image 1 shows the man. Keep his facial features exactly the same as Image 1: face shape, "
        "lean cheeks, jaw and chin, eyes, eyebrows, nose, mouth, ears, hairline, skin with freckles "
        "and sun spots on the forehead, fine greying stubble, the short salt-and-pepper hair. "
        "The vertical crease between the eyebrows stays a light thin natural line. "
        "He wears the same thin half-rim silver metal glasses as in Image 1, narrow rectangular "
        "lenses, metal bar on top and clear lower edge. ")
OUTFIT = ("Light grey oxford button-down shirt, top button open, sleeves buttoned at the wrist, dark "
          "charcoal wool trousers, plain black belt. No coat, no jacket. ")
NOT = ("Autumn 2009, a real amateur photo, not a film still, no cinematic grading. No date stamp, no "
       "timestamp, no text, no letters, no numbers, no logos, no signs with writing. No jewelry, no rings, "
       "no watch, no tie, no pen in the shirt pocket, no badge, no lanyard, no keys in hands. "
       "No other people.")

SCENES = {
    "AD_test_roll01": ("16:9", ["ANCHOR", "SPEAK", "BODY"],
        "Frame grab from an amateur HD camcorder on a tripod, 2009, 1080i consumer camcorder look: "
        "auto exposure, slightly soft focus, mild video noise and compression, flat colour, built-in "
        "lens, eye-level static framing. Image 2 shows how his mouth looks when he speaks; Image 3 shows "
        "his clothes. He sits on a plain chair in the common area of an underground facility, framed "
        "from mid-thigh up, centred, looking straight into the camera, in the middle of a short sentence, "
        "mouth slightly open, calm and firm, hands resting on his knees. Behind him a painted concrete "
        "wall in warm off-white; on the wall above his shoulder a plain dark blank plaque with nothing "
        "written on it (a logo will be added later); at the far left edge a corner of a cork notice board "
        "with blurred pinned papers, nothing legible. Warm daytime interior light from floor lamps and "
        "muted ceiling light, no window. " + OUTFIT),
    "AD_test_flash": ("1:1", ["ANCHOR", "HEAD34"],
        "Casual snapshot taken with a cheap 2009 compact digital camera with the built-in flash: direct "
        "frontal flash, slightly flat overexposed skin highlights, hard short shadow on the wall behind, "
        "moderate sensor noise, slightly uneven framing. Image 2 shows his head from a three-quarter "
        "angle. Head and shoulders, he faces the camera, neutral, slightly tired, a faint impatient look "
        "as if asked to pose. Behind him, out of focus, his office in an underground facility: a "
        "wooden cabinet with glass doors and a desk lamp glowing. " + OUTFIT),
    "AD_test_dan": ("4:3", ["ANCHOR", "HEAD34", "SIDE"],
        "Photo taken on the move with a cheap 2009 compact digital camera (Cyber-shot class), built-in "
        "flash in front, 4:3, horizon slightly tilted, moderate sensor noise, background falls into "
        "darkness beyond the flash. Image 2 and Image 3 show his head and body from the side. Technical "
        "room of an underground facility: grey painted concrete, pipes, a large grey electrical panel "
        "of a generator with switches and gauges, ceiling lamps in wire cage guards. He stands beside "
        "the panel, seen three-quarter from the front, looking at the panel, not at the camera, head "
        "slightly lowered, looking over the top of his glasses. " + OUTFIT),
}

jobs = []
for label, (aspect, refs, body) in SCENES.items():
    for n in (1, 2):
        name = f"{label}_v{n}"
        jobs.append({"label": name, "aspect": aspect, "refs": refs,
                     "prompt": f"{name} (label for the list only, do not draw it). " + LOCK + body + NOT})

job = {"outDir": OUT, "resolution": "2K", "aspect": "16:9",
       "refs": {"ANCHOR": SHEET + "AD_anchor_v3.png",
                "SPEAK": SHEET + "AD_expr_speak_v1.png",
                "BODY": SHEET + "AD_body_front_shirt_v3.png",
                "HEAD34": SHEET + "AD_head_34L_v1.png",
                "SIDE": SHEET + "AD_body_side_shirt_v1.png"},
       "jobs": jobs}
path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "AD_scene_test_v1.json")
with open(path, "w", encoding="utf-8") as f:
    json.dump(job, f, ensure_ascii=False, indent=2)
print(path, len(jobs))
