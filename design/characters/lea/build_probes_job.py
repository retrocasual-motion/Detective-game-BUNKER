# Lea Moreau, face probes v1 (03.12): six different thin-faced types, one shot, one set of clothes. 2K, 6 x 18 cr.
# Face only is chosen here; the accent (LK-...) is a separate choice. Scarf trait is canon (A-277), tied at the side.
# Run: python -I build_probes_job.py -> LE_probes_v1.json
import json, pathlib

HERE = pathlib.Path(__file__).parent
SHOT = ("Head-and-shoulders portrait photograph, 85 mm lens, camera at eye level, she faces the camera squarely and looks "
        "into the lens, the head about 38 percent of the picture height, plain light grey seamless background, soft even "
        "slightly warm light, everything on the face in sharp focus. The woman: French, 32 years old, teaches drawing, "
        "171 cm tall, 53 kg, slender, a thin face, dark hair down to the shoulders, worn loose. ")
COMMON = ("Skin with visible pores and an uneven tone, no visible make-up. The skin between the eyebrows is completely "
          "smooth and flat: no vertical crease, no dent, no furrow. Eyebrows relaxed, mouth closed. She is quiet and "
          "attentive: she looks at you the way people look when they are about to draw you; not sad, not mysterious, not "
          "dangerous. She wears a plain loose charcoal cotton shirt with a small collar open at the neck, worn for years, "
          "clean, and an old soft silk scarf around the neck, muted faded ochre with a thin brown border, tied in a small "
          "knot at the SIDE of the neck. ")
CAST = ("A well-cast character actress in a quality European TV drama: a real woman, likeable, distinctive, memorable, "
        "easy to tell from others. Not a model, not glamorous, not a young girl. Slight natural asymmetry, unretouched. ")
NOT = ("No earrings, no necklace, no rings, no glasses, no pencil, no hairpins, no beret, no stripes, no badge. No text, "
       "no logos, no letters.")
FACES = {
    "LEA-A": "A long narrow oval face, high forehead, large dark brown eyes, a long thin straight nose, a small soft mouth; "
            "olive skin. Straight dark brown hair parted in the middle, tucked behind one ear. ",
    "LEA-B": "A thin face with high sharp cheekbones and slightly hollow cheeks, grey-green eyes a little hooded, a nose "
            "with a fine bump, a wide thin-lipped mouth; pale skin. Almost black wavy hair parted on the side. ",
    "LEA-C": "A thin triangular face with a pointed chin, wide-set hazel eyes, a short straight nose, a full lower lip; "
            "light skin. Dark hair cut blunt at the shoulders with a long uneven fringe down to "
            "the eyebrows. ",
    "LEA-D": "A lean face with a strong straight jaw, deep-set dark eyes under straight heavy dark eyebrows, a prominent "
            "Roman nose, an expressive wide mouth; warm olive southern-French skin. Thick unruly dark curls to the "
            "shoulders. ",
    "LEA-E": "A thin delicate face, a slightly long upper lip, light blue-grey eyes that contrast with the dark hair, thin "
            "arched eyebrows, a narrow nose slightly turned up, faint lines at the corners of the mouth; very fair skin. "
            "Fine dark brown hair, slightly untidy, parted on the side. ",
    "LEA-F": "A thin face with soft almond-shaped brown eyes, rounded eyebrows, a nose with a slightly broad tip, "
            "a calm mouth with upturned corners, ears that show through the hair; light golden skin. Smooth black-brown hair to the shoulders, half of it pushed back. ",
}
jobs = [{"label": k, "aspect": "3:4", "refs": [],
         "prompt": f"{k} (label for the list only, do not draw it). " + SHOT + f + COMMON + CAST + NOT}
        for k, f in FACES.items()]
spec = {"outDir": "E:/Projects/bunker-media/references/characters/lea/probes_v1", "resolution": "2K", "aspect": "3:4",
        "refs": {}, "jobs": jobs}
(HERE / "LE_probes_v1.json").write_text(json.dumps(spec, ensure_ascii=False, indent=2), encoding="utf-8")
print(len(jobs), "jobs")
