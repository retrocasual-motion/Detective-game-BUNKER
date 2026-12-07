# Lea Moreau, anchors round 2 (03.12): the author wants darker black hair and a sadness hidden deep in the eyes, faces P and T.
# Edits of LE-anchor-P and -T, two strengths of the sadness each. 4K, 4 x 24 cr.
# Run: python build_anchor2_job.py -> LE_sheet_anchor2.json
import json, pathlib
from PIL import Image

HERE = pathlib.Path(__file__).parent
S = "E:/Projects/bunker-media/references/characters/lea/sheet_v1/"
for n in "PT":
    q = pathlib.Path(S + f"LE-anchor-{n}_2k.png")
    if not q.exists():
        Image.open(S + f"LE-anchor-{n}.png").convert("RGB").resize((1792, 2400), Image.LANCZOS).save(q)
KEEP = ("Edit this portrait. The same woman: keep her facial features exactly the same as Image 1 - face shape, jaw, eye colour, "
        "eyebrows, nose, mouth, ears - and keep the haircut with its waves, the shirt, the pose, the light grey background and the "
        "soft even frontal light. Change two things. 1) HAIR: natural black hair, deep soft black with only a faint warm "
        "brown sheen where the light falls, not blue, not dyed-looking, single strands visible; eyebrows stay dark brown. "
        "2) EYES: ")
SAD = {"1": "there is an old sadness deep in her eyes, which she hides: the face is composed and friendly, the lips keep a faint polite "
            "smile, but the smile does not reach the eyes; the gaze is quiet and a little distant, the upper eyelids slightly "
            "heavier at the outer corners. It is noticed only on a second look. ",
       "2": "her eyes are deeply sad although she tries to hide it: the lips are calm with almost no smile, the eyes are slightly "
            "moist and shining, without tears, the gaze goes through the viewer into a memory, the upper eyelids are lowered "
            "a little and heavier at the outer corners, soft tired shadows under the eyes. Still dignified and gentle, no "
            "crying, no suffering grimace. "}
REST = ("The forehead and eyebrows stay completely relaxed: no frown, no vertical crease, no dent between the eyebrows. Real unretouched "
        "skin without make-up: pores, slightly uneven tone, fine soft lines under the eyes; clean light skin along the jaw without "
        "any grey shadow or stubble, no moles, no dark spots. The ochre silk scarf is tied in a small knot at the side of the neck, "
        "on the right side of the picture. The head is about 38 percent of the picture height. No earrings, no necklace, no text, no "
        "logos.")
jobs = [{"label": f"LE-{n}{k}", "aspect": "3:4", "refs": [n],
         "prompt": f"LE-{n}{k} (label for the list only, do not draw it). " + KEEP + t + REST} for n in "PT" for k, t in SAD.items()]
spec = {"outDir": S[:-1], "resolution": "4K", "aspect": "3:4", "refs": {n: S + f"LE-anchor-{n}_2k.png" for n in "PT"}, "jobs": jobs}
(HERE / "LE_sheet_anchor2.json").write_text(json.dumps(spec, ensure_ascii=False, indent=2), encoding="utf-8")
print(len(jobs), "jobs")
