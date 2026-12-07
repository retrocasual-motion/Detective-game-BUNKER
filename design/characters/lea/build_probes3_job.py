# Lea Moreau, face probes v3 (03.12): round 2 stayed plain (the references and the list of wrinkles pulled it down). Here no
# pictures as references: beauty first, types of LEA-C and LEA-E in words, real but young skin. 4K, 8 x 24 cr.
# Run: python -I build_probes3_job.py -> LE_probes_v3.json
import json, pathlib

HERE = pathlib.Path(__file__).parent
WHO = ("Close casting portrait of a strikingly beautiful French film actress, 32 years old, breathtaking natural beauty, the "
       "face everyone remembers after the film. ")
LOOK = ("Perfectly balanced proportions, thin oval face, high sculpted cheekbones, delicate jaw, refined nose, full soft "
        "well-shaped lips, large luminous almond eyes with long dark lashes, graceful long neck. Dark hair down to the "
        "shoulders, worn loose. Soft quiet expression: relaxed eyebrows, lips closed, a trace of a smile in the eyes, "
        "attentive, gentle, a little mysterious by nature but friendly. ")
SHOT = ("She faces the camera squarely and looks into the lens, the camera at eye level, 85 mm lens, head and shoulders, the "
        "head about 40 percent of the picture height, plain light grey seamless background, large soft flattering window "
        "light from the front, eyes and skin in crisp focus. ")
SKIN = ("Real photograph, medium format, no retouching and no beauty filter: no foundation, natural healthy skin with visible "
        "fine pores, subtle uneven tone, a few barely visible freckles, delicate fine lines under the eyes when seen close, "
        "natural lip texture, peach fuzz at the jaw, single stray hairs. Not plastic, not airbrushed, not 3D. The skin "
        "between the eyebrows is smooth: no crease, no dent. ")
WEAR = ("She wears a plain charcoal cotton shirt with a small collar, modestly buttoned, and an old soft silk scarf close "
        "around the neck, muted faded ochre with a thin brown border, tied in a small knot at the SIDE of the neck, short "
        "ends. ")
NOT = "No earrings, no necklace, no rings, no glasses, no hairpins, no beret. No text, no logos."
F = {
    "LEA-M": "Long soft parted fringe, glossy dark brown hair, green-hazel eyes, full lips. ",
    "LEA-N": "Long full fringe just above the eyes, dark chestnut-black hair, big wide-set hazel eyes, slightly upturned nose. ",
    "LEA-O": "Very fair skin, pale blue-grey eyes in contrast with dark brown hair, side parting, delicate bones. ",
    "LEA-P": "Blue-grey eyes, dark brown hair with a soft natural wave parted in the middle, strong cheekbones, wide lovely "
             "mouth. ",
    "LEA-Q": "Parted fringe and slightly tousled dark brown hair as after a walk, light green eyes, small straight nose. ",
    "LEA-R": "Dark brown eyes with a warm deep look, dark eyebrows, almost black hair tucked behind one ear, light olive skin. ",
    "LEA-S": "Light grey eyes, thick natural dark eyebrows, dark hair with a long fringe swept aside, a classic face of a French "
             "film of the 1960s, but a woman of 2009. ",
    "LEA-T": "Green eyes, fine arched eyebrows, dark wavy hair to the shoulders, a full lower lip, a slight dimple when she "
             "almost smiles. ",
}
jobs = [{"label": k, "aspect": "3:4", "refs": [],
         "prompt": f"{k} (label for the list only, do not draw it). " + WHO + t + LOOK + SHOT + SKIN + WEAR + NOT}
        for k, t in F.items()]
spec = {"outDir": "E:/Projects/bunker-media/references/characters/lea/probes_v3", "resolution": "4K", "aspect": "3:4",
        "refs": {}, "jobs": jobs}
(HERE / "LE_probes_v3.json").write_text(json.dumps(spec, ensure_ascii=False, indent=2), encoding="utf-8")
print(len(jobs), "jobs")
