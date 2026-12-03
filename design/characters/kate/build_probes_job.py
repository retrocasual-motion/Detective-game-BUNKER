# Kate Walsh, face probes v1 (03.12): four faces KF-A..KF-D in the fixed interview set (medium window), 2K.
# Only the canon trait (watch dial on the inner wrist, reddish bun, freckles); no accent yet (KW-... is text only).
# Run: python -I build_probes_job.py -> KT_probes_v1.json
import json, os

PLATE = "E:/Projects/bunker-media/references/locations/interview_set/v1/IS_M_window_empty.png"
OUT = "E:/Projects/bunker-media/references/characters/kate/probes_v1"

SET = ("Image 1 is a fixed empty set seen through the camera for a medium shot: keep the room exactly - "
       "framing, grey wall, the guest chair, soft slightly warm light, colour; do not move the camera. Seat on "
       "that chair, centred, square to the camera, the frame cutting at her knees, looking straight into the "
       "lens, the woman: ")
BASE = ("an Irish woman, 36 years old, a working medic; about 165 cm, ordinary healthy build, narrow shoulders. "
        "Natural muted reddish hair (not bright orange, not dyed) gathered into a simple bun at the back of the "
        "head, held by a plain hair tie, a few short strands loose at the temples. Fair skin with natural "
        "freckles on the nose, cheeks and forehead, pores and a slightly uneven tone, fine lines at the eyes, "
        "pale lashes, no visible make-up. The skin between her eyebrows is smooth and flat - no vertical crease, "
        "no dent, no furrow. A warm, attentive, slightly tired expression, the mouth closed and relaxed with just "
        "a hint of a smile: someone you could wake at three in the morning. ")
FACES = {
    "KF-A": "A soft oval face, rounded cheeks, a short slightly upturned nose, light grey-blue eyes, full pale "
            "lips; light copper hair.",
    "KF-B": "A longer face with a straight, rather prominent nose, a firm chin, green-hazel eyes with slightly "
            "drooping outer corners, a wide thin-lipped mouth; dark auburn hair.",
    "KF-C": "A heart-shaped face with wide high cheekbones and a small pointed chin, dense freckles, large clear "
            "blue eyes set wide apart, a small straight nose; strawberry-blond hair.",
    "KF-D": "A square-ish open face with a strong jaw and a broad forehead, deep-set warm brown eyes under "
            "straight reddish brows, a slightly wide nose, a well-shaped mouth; red-brown hair.",
}
CLOTHES = ("She wears a plain fine-knit crew-neck sweater in muted moss green over a white T-shirt, dark grey "
           "trousers; comfortable everyday clothes, worn for years, clean, no stains. A small plain steel watch "
           "on a narrow dark leather strap on her left wrist, worn the nurse's way: the dial is on the INNER side "
           "of the wrist. Her hands lie in her lap, the left one loosely palm up, so the small dial on the inner "
           "wrist is just visible. Short clean nails. ")
CAST = ("She looks like a well-cast character actress in a quality TV drama: a real ordinary woman with a "
        "likeable, interesting, memorable face. Not a model, not glamorous, not a girl. Slight natural asymmetry. "
        "Sharp focus on the face, real skin detail, unretouched documentary video still. ")
NOT = ("No pen or pencil in the hair, no hairpins, no rings, no earrings, no necklace, no glasses, no badge, no "
       "white coat, no scrubs, no stethoscope, no scarf, no jacket. No text, no logos, no letters.")

jobs = [{"label": k, "aspect": "16:9", "refs": ["PLATE"],
         "prompt": f"{k} (label for the list only, do not draw it). " + SET + BASE + f + " " + CLOTHES + CAST + NOT}
        for k, f in FACES.items()]
job = {"outDir": OUT, "resolution": "2K", "aspect": "16:9", "refs": {"PLATE": PLATE}, "jobs": jobs}
path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "KT_probes_v1.json")
json.dump(job, open(path, "w", encoding="utf-8"), ensure_ascii=False, indent=2)
print(path, len(jobs))
