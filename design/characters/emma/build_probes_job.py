# Emma Pierce, face probes v1 (02.12): four faces EP-A..EP-D, each as
#  - _roll: seated in the fixed interview set (plate IS_wide_empty_1), like meet video 02;
#  - _full: full-length reference on a light grey backdrop.
# Words come from EM_PASSPORT.md. Run: python -I build_probes_job.py -> EM_probes_v1.json
import json, os

PLATE = "E:/Projects/bunker-media/references/locations/interview_set/v1/IS_wide_empty_1.png"
OUT = "E:/Projects/bunker-media/references/characters/emma/probes_v1"

BASE = ("a British woman, 38 years old, looks about 40, about 169 cm, slim but not athletic, very straight "
        "posture. Natural blonde hair (no bright platinum dye) combed smoothly back into a low strict bun at "
        "the nape, no fringe, neat but natural, a couple of fine flyaway hairs at the temples. Fair English skin, a little dry, visible pores, "
        "uneven tone, fine lines at the eyes, slight shadows under the eyes, little or no makeup. ")
FACES = {
    "EP-A": "A narrow long face with a high forehead, a thin straight nose, light grey eyes, medium lips, "
            "a neat small chin; ash-wheat blonde hair. Reserved, neutral expression.",
    "EP-B": "A narrow face with defined cheekbones, a narrow slightly aquiline nose, a narrow pointed chin, "
            "grey-blue eyes, a firm mouth; darker honey-blonde hair. Composed, a little severe.",
    "EP-C": "A plain long face, a slightly long nose with a small bump on the bridge, thin lips, grey eyes, "
            "faint tired shadows; dark-blonde hair with naturally darker roots. A practical office manager.",
    "EP-D": "A soft narrow oval face, a soft jawline, wide-set pale blue eyes, light eyebrows and lashes, "
            "very fair skin; light wheat-blonde hair. Calm, polite, reserved.",
}
CARDIGAN = {"EP-A": "camel", "EP-B": "oatmeal", "EP-C": "camel", "EP-D": "oatmeal"}
CLOTHES = ("She looks well-groomed and tidy, but natural, not mannequin-perfect. She wears a fresh, ironed white cotton blouse with a turn-down collar, top button open, tucked in, ordinary soft creases at the elbows and waist; "
           "straight-cut navy trousers; plain dark leather flat shoes; a small simple watch with a round light "
           "dial on a thin brown leather strap on her left wrist, dial facing outward. Over her shoulders, "
           "sleeves NOT on her arms, hangs a fine-gauge {c} cashmere cardigan, soft drape, even deep colour, "
           "no pilling: the empty sleeves hang loose in front, not tied. ")
NOT = ("Ordinary real person, slight facial asymmetry, not a model, not a glamorous actress. No rings, no "
       "earrings, no necklace, no brooch, no badge, no glasses, no nail polish. No text, no logos, no letters.")

jobs = []
for key, face in FACES.items():
    who = BASE + face + " " + CLOTHES.format(c=CARDIGAN[key])
    jobs.append({"label": f"{key}_roll", "aspect": "16:9", "refs": ["PLATE"],
                 "prompt": f"{key} (label for the list only, do not draw it). Image 1 is a fixed empty set: "
                           "keep the room exactly - camera, framing, grey wall, skirting board, carpet, the "
                           "guest chair, soft slightly warm light, neutral colour. Seat on that chair, centred, "
                           "upright and square to the camera, knees together, hands folded on her lap, looking "
                           "straight into the lens, mouth closed, the woman: " + who +
                           "The scale of her body fits the chair. " + NOT})
    jobs.append({"label": f"{key}_full", "aspect": "2:3",
                 "prompt": f"{key} (label for the list only, do not draw it). Plain full-length reference "
                           "photograph of one woman standing straight, facing the camera, arms relaxed, against "
                           "a neutral light grey paper backdrop, even soft light, everything in focus, ordinary "
                           "2009 digital camera look. The woman: " + who + NOT})

job = {"outDir": OUT, "resolution": "1K", "aspect": "16:9", "refs": {"PLATE": PLATE}, "jobs": jobs}
path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "EM_probes_v1.json")
with open(path, "w", encoding="utf-8") as f:
    json.dump(job, f, ensure_ascii=False, indent=2)
print(path, len(jobs))
