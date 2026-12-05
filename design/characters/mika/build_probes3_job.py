# Mika Sato, face probes v3 (03.12): round 2 better (G, H, K), still plain. Light and lens of an actress headshot, a trace of mascara. 4K, 4 x 24 cr.
# Run: python -I build_probes_job.py -> MK_probes_v3.json
import json, pathlib

HERE = pathlib.Path(__file__).parent
WHO = ("Headshot of a leading Japanese film actress, 28 years old, famous for her exquisite, delicate, luminous beauty and her "
       "playful charm. Photographed by a master portrait photographer for a film magazine. ")
LOOK = ("Perfectly balanced proportions, delicate jaw and small chin, high soft cheekbones, refined nose, full soft well-shaped "
        "lips, large luminous dark brown eyes with long dark lashes, slender neck. Glossy black short hair. Round glasses with "
        "a very thin metal frame, worn properly, clear lenses without reflections, the eyes fully visible. Warm curious "
        "expression: relaxed eyebrows, lips closed, a spark of a smile in the eyes. ")
SHOT = ("She faces the camera squarely and looks into the lens, camera at eye level, 105 mm lens, tight head and shoulders, the "
        "head about half of the picture height, plain light grey background, large soft beauty light from slightly above the "
        "lens with a gentle fill from below, a soft catchlight in the eyes, crisp focus on eyes and skin. ")
SKIN = ("Photograph of a real person: clear healthy fair skin with fine visible pores, slight natural unevenness, tiny fine lines "
        "under the eyes when seen close, soft peach fuzz, single stray hairs; a trace of mascara, no other make-up. Not "
        "airbrushed, not plastic, not 3D, not anime. No moles, no blemishes. The forehead and the skin between the eyebrows are "
        "smooth: no crease, no dent. ")
WEAR = ("She wears a baggy washed-out hooded sweatshirt of a muted greyish plum colour, the hood on the back, over a plain "
        "white T-shirt. The year is 2009. ")
NOT = "No earrings, no necklace, no rings, no headphones, no coloured strands, no tattoos. No text, no logos."
F = {
    "MIKA-M": "Thin oval face, small chin, double eyelids, a soft pixie cut with a long side-swept fringe, thin dark round glasses. ",
    "MIKA-N": "Heart-shaped face, large bright eyes, a short tousled crop with light strands over the forehead, a dimple, thin "
              "gunmetal round glasses. ",
    "MIKA-O": "Graceful face with high cheekbones, full lips, a very short airy bob ending at the cheekbones, slightly messy, thin "
              "bronze round glasses. ",
    "MIKA-P": "Japanese mother and American father: soft mixed features, brown eyes, defined eyebrows, a short layered wavy cut "
              "above the neck, thin dark round glasses. ",
}
jobs = [{"label": k, "aspect": "3:4", "refs": [],
         "prompt": f"{k} (label for the list only, do not draw it). " + WHO + t + LOOK + SHOT + SKIN + WEAR + NOT}
        for k, t in F.items()]
spec = {"outDir": "E:/Projects/bunker-media/references/characters/mika/probes_v3", "resolution": "4K", "aspect": "3:4",
        "refs": {}, "jobs": jobs}
(HERE / "MK_probes_v3.json").write_text(json.dumps(spec, ensure_ascii=False, indent=2), encoding="utf-8")
print(len(jobs), "jobs")
