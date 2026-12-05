# Lea Moreau, anchor candidates (03.12): the author chose LEA-P and LEA-T - "not a model, more human". Each face as it is, and two
# merges. One plan with the other anchors. 4K, 4 x 24 cr.  Run: python -I build_anchor_job.py -> LE_sheet_anchor.json
import json, pathlib
from PIL import Image

HERE = pathlib.Path(__file__).parent
P = "E:/Projects/bunker-media/references/characters/lea/probes_v3/"
for n in "PT":                                                        # 4K files are too heavy to upload
    q = pathlib.Path(P + f"LEA-{n}_2k.png")
    if not q.exists():
        Image.open(P + f"LEA-{n}.png").convert("RGB").resize((1792, 2400), Image.LANCZOS).save(q)
SAME = ("Keep her facial features exactly the same as Image 1: face shape, jaw and chin, eyes and their colour, eyebrows, nose, "
        "mouth, ears, hairline, the same wavy dark brown hair to the shoulders. ")
SHOT = ("Identity reference portrait for a character sheet: she faces the camera squarely, head level, looks into the lens, the "
        "camera at eye level, 85 mm lens, head and shoulders, centred, the head about 38 percent of the picture height with "
        "space above, plain neutral light grey seamless background, soft even frontal light without dramatic shadows, "
        "everything in sharp focus. ")
WHO = ("A French woman of 32 who teaches drawing: beautiful in a natural, human way, like somebody you could really know, not a "
       "model; warm, quiet and attentive, mouth closed, eyebrows relaxed, the trace of a smile. ")
SKIN = ("Unretouched real skin without make-up: visible pores, slightly uneven tone, fine soft lines under the eyes and at their "
        "corners, faint redness near the nostrils, natural lips, stray hairs; a few pale freckles at most, no moles, no dark "
        "spots. No smoothing. The skin between the eyebrows is smooth and flat: no crease, no dent. ")
WEAR = ("A charcoal cotton shirt with a small plain collar buttoned up, worn for years, clean; an old soft silk scarf, muted faded "
        "ochre with a thin brown border, close around the neck, tied in a small knot at the LEFT side of her neck (right side of the "
        "picture), short ends. ")
NOT = "No earrings, no necklace, no rings, no glasses, no hairpins. No text, no logos."
MIX = "Image 1 and Image 2 show two women who look like sisters. Make ONE woman, a believable blend of both: "
F = {
    "LE-anchor-P": (["P"], SAME),
    "LE-anchor-T": (["T"], SAME),
    "LE-anchor-PT1": (["P", "T"], MIX + "the face shape, cheekbones, nose and blue-grey eyes of Image 1, the warm half-smile, the "
                      "lively look and the slightly tousled hair with a side parting of Image 2. "),
    "LE-anchor-PT2": (["T", "P"], MIX + "the face, green eyes, eyebrows and smile of Image 1, the finer jaw, the thinner face and the "
                      "longer wavy hair with a middle parting of Image 2. "),
}
jobs = [{"label": k, "aspect": "3:4", "refs": r,
         "prompt": f"{k} (label for the list only, do not draw it). " + t + SHOT + WHO + SKIN + WEAR + NOT}
        for k, (r, t) in F.items()]
spec = {"outDir": "E:/Projects/bunker-media/references/characters/lea/sheet_v1", "resolution": "4K", "aspect": "3:4",
        "refs": {n: P + f"LEA-{n}_2k.png" for n in "PT"}, "jobs": jobs}
(HERE / "LE_sheet_anchor.json").write_text(json.dumps(spec, ensure_ascii=False, indent=2), encoding="utf-8")
print(len(jobs), "jobs")
