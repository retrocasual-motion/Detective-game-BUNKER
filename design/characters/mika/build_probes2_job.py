# Mika Sato, face probes v2 (03.12): round 1 came out plain ('real person, not a model' pulled it down). Beauty first, as with Lea. 4K, 6 x 24 cr.
# Run: python -I build_probes_job.py -> MK_probes_v2.json
import json, pathlib

HERE = pathlib.Path(__file__).parent
WHO = ("Close casting portrait of a strikingly beautiful Japanese-American film actress, 28 years old, breathtaking natural "
       "beauty with a lively charm, the face everyone remembers after the film. Feminine, youthful. ")
LOOK = ("Perfectly balanced proportions, delicate jaw and small chin, high soft cheekbones, refined nose, full soft well-shaped "
        "lips, large luminous dark brown eyes with long dark lashes, slender neck. Glossy black short hair. Round glasses with "
        "a very thin metal frame, worn properly, clear lenses without reflections, the eyes fully visible. Warm curious "
        "expression: relaxed eyebrows, lips closed, a spark of a smile in the eyes. ")
SHOT = ("She faces the camera squarely and looks into the lens, the camera at eye level, 85 mm lens, head and shoulders, the "
        "head about 40 percent of the picture height, plain light grey seamless background, large soft flattering window "
        "light from the front, eyes and skin in crisp focus. ")
SKIN = ("Real photograph, medium format, no retouching and no beauty filter: no foundation, natural healthy skin with visible "
        "fine pores, subtle uneven tone, delicate fine lines under the eyes when seen close, natural lip texture, single stray "
        "hairs. Not plastic, not airbrushed, not 3D, not anime. No moles. The skin between the eyebrows is smooth: no crease, "
        "no dent. ")
WEAR = ("She wears a baggy washed-out hooded sweatshirt of a muted greyish plum colour, the hood on the back, over a plain "
        "white T-shirt. The year is 2009. ")
NOT = "No earrings, no necklace, no rings, no headphones, no coloured strands, no tattoos. No text, no logos."
F = {
    "MIKA-G": "A soft pixie cut with a long side-swept fringe, thin oval face, thin black round glasses. ",
    "MIKA-H": "A short French bob to the cheekbones with a light airy fringe, heart-shaped face, thin gold-bronze round glasses. ",
    "MIKA-I": "A short tousled wavy crop that leaves the neck open, a dimple when she almost smiles, thin gunmetal round glasses. ",
    "MIKA-J": "A layered short cut tucked behind the ears, a parted fringe, wide-set eyes, thin silver round glasses. ",
    "MIKA-K": "Half Japanese, half American features, a slightly messy short bob with the parting on the side, expressive dark "
              "eyebrows, thin dark tortoiseshell round glasses. ",
    "MIKA-L": "A textured pixie cut with short feathery strands at the temples and the nape, large almond eyes, a wide lovely "
              "mouth, thin bronze round glasses. ",
}
jobs = [{"label": k, "aspect": "3:4", "refs": [],
         "prompt": f"{k} (label for the list only, do not draw it). " + WHO + t + LOOK + SHOT + SKIN + WEAR + NOT}
        for k, t in F.items()]
spec = {"outDir": "E:/Projects/bunker-media/references/characters/mika/probes_v2", "resolution": "4K", "aspect": "3:4",
        "refs": {}, "jobs": jobs}
(HERE / "MK_probes_v2.json").write_text(json.dumps(spec, ensure_ascii=False, indent=2), encoding="utf-8")
print(len(jobs), "jobs")
