# Dan Miller, face probes v1 (03.12): four faces DP-A..DP-D, each as
#  - _roll: seated in the fixed interview set, medium window (IS_M_window_empty), like meet video 03;
#  - _full: full-length reference on a light grey backdrop (hands visible: accent DN-C).
# Words come from DN_PASSPORT.md (accent DN-A + DN-B + DN-C, author 03.12). 1K.
# Run: python -I build_probes_job.py -> DN_probes_v1.json
import json, os

PLATE = "E:/Projects/bunker-media/references/locations/interview_set/v1/IS_M_window_empty.png"
OUT = "E:/Projects/bunker-media/references/characters/dan/probes_v1"

BASE = ("an American man, 41 years old, looks about 40, big: about 185 cm, broad shoulders, heavy, a small belly, "
        "not fat and not muscular, a short thick neck. Balding: a high receding hairline and a thinning crown, "
        "the sides cut short; not a shaved head, no comb-over. Clean-shaven this morning. Fair weathered skin, "
        "ruddy on the cheeks and nose, visible pores, uneven tone, squint lines at the eyes. A good-natured "
        "half-smile in one corner of the mouth, lips closed. ")
FACES = {
    "DP-A": "A round broad face with full cheeks and a soft chin, small light grey eyes, a short wide nose; "
            "dark-blond thinning hair with first grey at the sides.",
    "DP-B": "A round face with a heavier jaw, small hazel eyes under thick brows, a slightly bulbous nose; "
            "mid-brown hair, the crown clearly thinning.",
    "DP-C": "A round face that was boyish once, a few faded freckles, pale blue eyes, a small snub nose; "
            "sandy-brown hair receding at the temples into a widow's peak.",
    "DP-D": "A wide round face, a broad flat nose, warm brown eyes, heavy eyelids; dark brown hair cut very "
            "short, thinning on top, grey at the sides.",
}
CLOTHES = ("He wears a worn work shirt of soft muted blue-grey plaid flannel, sleeves down and buttoned at the "
           "wrists (not rolled up); over it a faded olive canvas work vest with many pockets, the pockets full "
           "and sagging, only indistinct edges of things showing at the top of the pockets (a dark handle, the "
           "spine of a small notebook, the end of a small flashlight), nothing readable; the vest faded on the "
           "shoulders, frayed pocket edges, an old washed-out grease stain on the chest. Worn khaki work "
           "trousers, scuffed brown leather work boots. On his left wrist a new, clearly more expensive "
           "watch than anything else he wears: polished steel case and steel bracelet, no scratches, clean "
           "dark dial, no readable brand. His hands are big, fleshy, pale pinkish skin, thick short fingers, "
           "nails cut short and straight, dark grey grease ingrained in the cracks by the nails and in the "
           "knuckle creases (washed but not quite clean), a couple of small white scars and one small old burn "
           "mark on the back of a hand; no plaster, no cuts. ")
NOT = ("Ordinary real person, slight facial asymmetry, not a model, not an actor, not a villain, not a hero. "
       "No rings, no wedding ring, no necklace, no glasses, no cap, no beard, no moustache, no keys, no radio, "
       "no tape measure, no pen behind the ear. No text, no logos, no letters.")

jobs = []
for key, face in FACES.items():
    who = BASE + face + " " + CLOTHES
    jobs.append({"label": f"{key}_roll", "aspect": "16:9", "refs": ["PLATE"],
                 "prompt": f"{key} (label for the list only, do not draw it). Image 1 is a fixed empty set "
                           "seen through the camera for a medium shot: keep the room exactly - framing, grey "
                           "wall, the guest chair, soft slightly warm light, colour; do not move the camera. "
                           "Seat on that chair, centred, square to the camera, the frame cutting at his knees, "
                           "sitting solidly and a little hunched, big hands resting on his knees, looking "
                           "straight into the lens, the man: " + who +
                           "The scale of his body fits the chair. Sharp focus on the face, real skin detail, "
                           "unretouched documentary video still. " + NOT})
    jobs.append({"label": f"{key}_full", "aspect": "2:3",
                 "prompt": f"{key} (label for the list only, do not draw it). Plain full-length reference "
                           "photograph of one man standing straight, facing the camera, arms relaxed at his "
                           "sides, hands visible, against a neutral light grey paper backdrop, even soft light, "
                           "everything in focus, ordinary 2009 digital camera look. The man: " + who + NOT})

job = {"outDir": OUT, "resolution": "1K", "aspect": "16:9", "refs": {"PLATE": PLATE}, "jobs": jobs}
path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "DN_probes_v1.json")
with open(path, "w", encoding="utf-8") as f:
    json.dump(job, f, ensure_ascii=False, indent=2)
print(path, len(jobs))
