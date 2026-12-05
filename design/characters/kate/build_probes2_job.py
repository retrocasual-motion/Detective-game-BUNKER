# Kate Walsh, face probes v2 (03.12): round 1 (KF-A..D) came out as near-twins with a high topknot.
# Here the bone structure, weight, hair texture and colour differ on purpose. Head and shoulders, grey wall, 2K.
# Run: python -I build_probes2_job.py -> KT_probes_v2.json
import json, os

OUT = "E:/Projects/bunker-media/references/characters/kate/probes_v2"
SHOT = ("Head-and-shoulders portrait photograph, 85 mm lens, camera at eye level, she faces the camera squarely and "
        "looks into the lens, plain light grey wall behind, soft even slightly warm light, everything on the face in "
        "sharp focus. The woman: Irish, 36 years old, a working medic. ")
COMMON = ("Fair skin with natural freckles, visible pores, an uneven tone, no visible make-up. The skin between the "
          "eyebrows is completely smooth and flat: no vertical crease, no dent, no furrow. Eyebrows relaxed, mouth "
          "closed and calm, a kind, attentive look - someone you could wake at three in the morning. She wears a "
          "plain fine-knit crew-neck sweater in muted moss green over a white T-shirt. ")
CAST = ("A well-cast character actress in a quality TV drama: a real ordinary woman, likeable, distinctive, "
        "memorable. Not a model, not glamorous, not a young girl. Slight natural asymmetry, unretouched. ")
NOT = ("Low loose bun at the nape of the neck, NOT a topknot, nothing on top of the head. No pen or pencil in the "
       "hair, no hairpins, no earrings, no necklace, no glasses, no badge, no scarf. No text, no logos, no letters.")
FACES = {
    "KF-E": "A full round face, plump soft cheeks, a soft chin, a small button nose, merry grey eyes with laugh "
            "lines; a sturdy, rounded build. Frizzy, curly ginger hair that will not stay in the bun, a halo of "
            "short curls around the face. ",
    "KF-F": "A long thin face, hollow cheeks, a long nose with a slight bump, hooded grey-green eyes, a wide thin "
            "mouth; a lean build, a long neck. Straight dark auburn hair, almost brown, parted on the side, a long "
            "strand tucked behind one ear. ",
    "KF-G": "A short wide face with very broad cheekbones, a snub nose, pale blue eyes set wide apart, a wide "
            "generous mouth, almost invisible sandy eyebrows; very dense freckles over the whole face, even the lips "
            "and eyelids. Faded strawberry-blond wavy hair parted in the middle. ",
    "KF-H": "A strong square face with a firm jaw and a straight classical nose, warm brown eyes under thick dark "
            "red-brown eyebrows, full lips, only a few freckles on the nose. Thick chestnut-red hair with a soft "
            "side-swept fringe. ",
}
jobs = [{"label": k, "aspect": "4:5", "refs": [],
         "prompt": f"{k} (label for the list only, do not draw it). " + SHOT + f + COMMON + CAST + NOT}
        for k, f in FACES.items()]
job = {"outDir": OUT, "resolution": "2K", "aspect": "4:5", "refs": {}, "jobs": jobs}
path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "KT_probes_v2.json")
json.dump(job, open(path, "w", encoding="utf-8"), ensure_ascii=False, indent=2)
print(path, len(jobs))
