# Mika Sato, face probes v1 (03.12): as with Lea's round 3 - no references, beauty first, but a real person. 4K, 6 x 24 cr.
# Run: python -I build_probes_job.py -> MK_probes_v1.json
import json, pathlib

HERE = pathlib.Path(__file__).parent
WHO = ("Close casting portrait of a lovely Japanese-American film actress, 29 years old, naturally beautiful and instantly "
       "likeable: a real, warm, bright person, not a fashion model. ")
LOOK = ("Harmonious face, clear lively dark brown eyes, well-shaped natural eyebrows, soft natural lips. Short black hair. "
        "Round glasses with a thin frame, clear lenses without reflections, the eyes fully visible behind them, the frame in "
        "a natural size. Friendly curious expression: relaxed eyebrows, lips closed, the beginning of a smile. ")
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
    "MIKA-A": "Oval face, a short pixie cut with a soft side-swept fringe, thin black metal round glasses. ",
    "MIKA-B": "Heart-shaped face, a slightly tousled short crop with some strands standing up, thin dark tortoiseshell round "
              "glasses, a small dimple. ",
    "MIKA-C": "Soft round face, a short bob to the ears with an uneven fringe, thin silver round glasses, full cheeks. ",
    "MIKA-D": "Fine narrow face with high cheekbones, a boyish short haircut, ears visible, thin black round glasses. ",
    "MIKA-E": "Wide open face, larger expressive eyes, thick layered short hair down to the cheekbones, thin bronze metal round "
              "glasses, a wide kind mouth. ",
    "MIKA-F": "Delicate features, single eyelids, a short wavy messy haircut that leaves the neck open, thin gunmetal round "
              "glasses, an amused look. ",
}
jobs = [{"label": k, "aspect": "3:4", "refs": [],
         "prompt": f"{k} (label for the list only, do not draw it). " + WHO + t + LOOK + SHOT + SKIN + WEAR + NOT}
        for k, t in F.items()]
spec = {"outDir": "E:/Projects/bunker-media/references/characters/mika/probes_v1", "resolution": "4K", "aspect": "3:4",
        "refs": {}, "jobs": jobs}
(HERE / "MK_probes_v1.json").write_text(json.dumps(spec, ensure_ascii=False, indent=2), encoding="utf-8")
print(len(jobs), "jobs")
