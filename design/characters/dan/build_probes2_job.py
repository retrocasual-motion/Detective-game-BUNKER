# Dan Miller, face probes v2 (03.12): author - none of DP-A..D hit; nearest DP-D, but all too cheerful and kind.
# Type "the fixer" (reshala): does what he is told without questions, quickly and cleanly; not evil, not jolly.
# Four faces DF-A..DF-D, medium window of the interview set only (face choice). DF-A is an edit of DP-D_roll.
# Fixes from v1: about 40 (not 50), clean-shaven, no logos, pocket contents indistinct, only old pale marks on
# hands (fresh red scrapes read as a fight - a false clue). 1K. Run: python -I build_probes2_job.py -> DN_probes_v2.json
import json, os

V1 = "E:/Projects/bunker-media/references/locations/interview_set/v1/"
P1 = "E:/Projects/bunker-media/references/characters/dan/probes_v1/"
OUT = "E:/Projects/bunker-media/references/characters/dan/probes_v2"

TYPE = ("He is the man who does what he is told without asking questions - told to come, he comes and gets it "
        "done, quickly and cleanly. Not evil, not jolly: a calm, closed, businesslike face, a level steady "
        "attentive gaze straight into the lens, as if listening to a task; mouth calmly closed, the corners "
        "neither up nor down, no smile; jaw relaxed, not clenched. Composed and economical. ")
BODY = ("An American man, 41 years old, looks about 40 - not older; big: about 185 cm, broad shoulders, heavy, "
        "a small belly, a short thick neck. Balding: high receding hairline, thinning crown, sides cut short; "
        "not a shaved head. Freshly clean-shaven this morning, no stubble at all. Fair skin, a little "
        "weathered, slightly ruddy cheeks, visible pores, uneven tone, a few lines at the eyes - not deeply "
        "lined. ")
CLOTHES = ("Worn soft muted blue-grey plaid flannel work shirt, sleeves down and buttoned at the wrists; over it "
           "a faded olive canvas work vest with many pockets, the pockets full and sagging but the flaps mostly "
           "closed, only shapeless bulges and dark indistinct edges, no readable object; faded shoulders, frayed "
           "pocket edges, an old washed-out grease stain. The vest has NO patch, NO label, NO brand mark. Worn "
           "khaki work trousers. On his left wrist a new, clearly more expensive steel watch on a steel bracelet, "
           "no scratches, no readable brand. Big fleshy hands, thick short fingers, nails cut short, dark grey "
           "grease ingrained in the cracks by the nails and knuckle creases; only old pale healed scars, NO "
           "fresh cuts, NO scabs, NO red scrapes. ")
SET = ("Image 1 is a fixed empty set seen through the camera for a medium shot: keep the room exactly - "
       "framing, grey wall, the guest chair, soft slightly warm light, colour; do not move the camera. Seat on "
       "that chair, centred, square to the camera, the frame cutting at his knees, sitting solidly, leaning "
       "forward a little, forearms on his thighs, big hands loosely clasped between his knees, the man: ")
NOT = (" Sharp focus on the face, real skin detail, unretouched documentary video still. Ordinary real person, "
       "slight asymmetry, not a model, not an actor, not a villain, not a thug. No rings, no necklace, no "
       "glasses, no cap, no beard, no moustache, no keys, no radio, no tape measure, no pen behind the ear. "
       "No text, no logos, no letters.")
FACES = {
    "DF-B": "A round face with a heavy jaw, small deep-set grey eyes under straight low brows, a short straight "
            "nose, thin firm lips; dark-blond hair.",
    "DF-C": "A round fleshy face, a broad nose with a slight old bend, flat straight eyebrows, light brown eyes, a "
            "small tight mouth; mid-brown hair with grey at the sides.",
    "DF-D": "A round face with heavy eyelids and a hint of a double chin, watchful pale grey-blue eyes, a wide "
            "short nose, a straight mouth; sandy-brown hair.",
}
jobs = [{"label": "DF-A", "aspect": "16:9", "refs": ["PLATE", "DPD"],
         "prompt": "DF-A (label for the list only, do not draw it). " + SET +
                   "the same man as Image 2 - keep his face shape and features: the wide round face, broad flat "
                   "nose, warm brown eyes, heavy eyelids, dark brown thinning hair grey at the sides - but about "
                   "40, younger and less weathered than in Image 2, and a different expression. " + TYPE + BODY +
                   CLOTHES + NOT}]
for k, face in FACES.items():
    jobs.append({"label": k, "aspect": "16:9", "refs": ["PLATE"],
                 "prompt": f"{k} (label for the list only, do not draw it). " + SET + face + " " + TYPE + BODY +
                           CLOTHES + NOT})
job = {"outDir": OUT, "resolution": "1K", "aspect": "16:9",
       "refs": {"PLATE": V1 + "IS_M_window_empty.png", "DPD": P1 + "DP-D_roll.png"}, "jobs": jobs}
path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "DN_probes_v2.json")
json.dump(job, open(path, "w", encoding="utf-8"), ensure_ascii=False, indent=2)
print(path, len(jobs))
