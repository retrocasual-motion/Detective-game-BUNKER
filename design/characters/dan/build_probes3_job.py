# Dan Miller, face probes v3 (03.12): author - DF-B is the best so far ("the most average", keep it), but all
# faces feel unpleasant: like heavy drinkers / guys from the yard. Characters must be real but visually
# appealing, cast like actors in a good TV drama - even villains. Type stays "the fixer".
# DG-A: edit of DF-B (same face, made appealing); DG-B..D: new faces. Medium window of the set, 1K.
# Run: python -I build_probes3_job.py -> DN_probes_v3.json
import json, os

V1 = "E:/Projects/bunker-media/references/locations/interview_set/v1/"
P2 = "E:/Projects/bunker-media/references/characters/dan/probes_v2/"
OUT = "E:/Projects/bunker-media/references/characters/dan/probes_v3"

CAST = ("He looks like a well-cast character actor in a quality TV drama: a real ordinary man, but a "
        "likeable, interesting, memorable face that is pleasant to look at. Healthy skin with natural pores and "
        "a light warm tone - not red, no broken veins, no puffiness, not weathered; clear bright eyes; neat and "
        "well-kept, a fresh short haircut. ")
TYPE = ("He is the man who does what he is told without asking questions - told to come, he comes and gets it "
        "done, quickly and cleanly. Not evil, not jolly: a calm, composed, businesslike face, a level steady "
        "attentive gaze straight into the lens, as if listening to a task; mouth calmly closed, no smile. ")
BODY = ("An American man, 41, looks about 40; big: about 185 cm, broad shoulders, solid and heavy-set, a small "
        "belly, a thick neck. Balding: a receding hairline and thinning crown, the sides cut short and neat; "
        "not a shaved head, no comb-over. Freshly clean-shaven, no stubble. ")
CLOTHES = ("A muted blue-grey plaid flannel work shirt, clean, sleeves down and buttoned; over it an olive canvas "
           "work vest with many pockets, well-used and softly faded but clean and cared for, pocket flaps closed, "
           "only soft bulges, no readable object; no patch, no label, no brand mark. Khaki work trousers, clean. "
           "On his left wrist a new, clearly more expensive steel watch on a steel bracelet, no readable brand. "
           "Big strong hands, thick fingers, short clean nails, only a faint trace of dark grease in the cracks "
           "by the nails, an old pale scar; no fresh cuts. ")
SET = ("Image 1 is a fixed empty set seen through the camera for a medium shot: keep the room exactly - "
       "framing, grey wall, the guest chair, soft slightly warm light, colour; do not move the camera. Seat on "
       "that chair, centred, square to the camera, the frame cutting at his knees, sitting solidly, leaning "
       "forward a little, forearms on his thighs, hands loosely clasped between his knees, the man: ")
NOT = (" Sharp focus on the face, real skin detail, unretouched documentary video still, natural slight "
       "asymmetry. Not a model, not glamorous, not a thug, not a villain. No rings, no necklace, no glasses, no "
       "cap, no beard, no moustache, no keys, no radio, no tape measure, no pen behind the ear. No text, no "
       "logos, no letters.")
FACES = {
    "DG-B": "A round face with a strong defined jaw, clear grey eyes, straight brows, a straight nose, firm lips; "
            "dark-blond hair. A reliable foreman you trust at once.",
    "DG-C": "A soft round face with good bone structure under it, calm hazel-green eyes, thick dark brows, a "
            "short straight nose, a well-shaped mouth; dark brown hair. A quiet professional.",
    "DG-D": "A broad round face with high cheekbones, deep-set light blue eyes under heavy brows, a strong nose, "
            "a firm chin with a slight cleft; light brown hair cut very short. Calm, a little intense, charismatic.",
}
jobs = [{"label": "DG-A", "aspect": "16:9", "refs": ["PLATE", "DFB"],
         "prompt": "DG-A (label for the list only, do not draw it). " + SET +
                   "the same man as Image 2 - keep his face shape, features, eyes, nose, mouth and hairline - but "
                   "made pleasant to look at, as if cast for a TV drama: healthier skin, clearer eyes, fresher and "
                   "neater, the same calm composed expression. " + CAST + TYPE + BODY + CLOTHES + NOT}]
for k, face in FACES.items():
    jobs.append({"label": k, "aspect": "16:9", "refs": ["PLATE"],
                 "prompt": f"{k} (label for the list only, do not draw it). " + SET + face + " " + CAST + TYPE +
                           BODY + CLOTHES + NOT})
job = {"outDir": OUT, "resolution": "1K", "aspect": "16:9",
       "refs": {"PLATE": V1 + "IS_M_window_empty.png", "DFB": P2 + "DF-B.png"}, "jobs": jobs}
path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "DN_probes_v3.json")
json.dump(job, open(path, "w", encoding="utf-8"), ensure_ascii=False, indent=2)
print(path, len(jobs))
