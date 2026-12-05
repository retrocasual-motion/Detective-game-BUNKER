# Lea, roll 05: other poses of the hands (author 03.12: "what other poses can there be"). Edit of LE_IS_M_v1, only arms and hands change.
# Taken poses: Adam - hands on thighs, Emma - crossed arms, Dan - on knees, Kate - on the bag. 4K, 4 x 24 cr.
# Run: python build_poses_job.py -> LE_poses_v1.json
import json, pathlib, sys
from PIL import Image

HERE = pathlib.Path(__file__).parent
C = "E:/Projects/bunker-media/references/characters/lea/"
D = C + "interview_m_v1/"
Image.open(D + "LE_IS_M_v1.png").convert("RGB").resize((2752, 1536), Image.LANCZOS).save(D + "_v1_2k.png")
P = ("Edit Image 1, a video still of a woman sitting on a chair. Change ONLY the position of her arms and hands; her head, face, gaze, hair, scarf, "
     "shirt, the chair, the wall, light, colour and framing stay exactly as they are. New pose: ")
Q = (" Natural, relaxed, unposed, as people sit when a camera is on. Slim hands as in Image 2 with long thin fingers, short natural nails, calm skin, "
     "correct anatomy, exactly five fingers on each hand, the hands in proportion to the head. At the base of the left ring finger only a barely "
     "noticeable slightly paler band of skin, no edge. No rings, no watch, no objects, no text.")
V = {"LP-A": "her hands lie in her lap with the fingers loosely interlaced, thumbs touching, the left hand a little on top.",
     "LP-B": "her hands lie in her lap, the right hand loosely holds the fingers of the left hand, and the right thumb rests on the base of the left ring "
             "finger, as if from a habit of turning a ring that is not there any more.",
     "LP-C": "her left hand lies palm down on her thigh, the right hand is raised to her neck and two fingers absently hold the hanging end of the scarf.",
     "LP-D": "her right forearm lies across her lap, the right hand open and relaxed on the left thigh; the left arm is folded over her body and the left hand "
             "quietly holds the right arm just below the elbow, a closed, shy pose, not crossed arms."}
V2 = {"LP-E": "both hands are in her lap close together, the LEFT hand (on the right side of the picture) is held palm down in front of her with the fingers "
              "relaxed, and the thumb and forefinger of her RIGHT hand hold the base of the left ring finger from above and below, the gesture of turning a "
              "wedding ring - but the finger is bare, there is no ring at all. The old pose with one hand lying on the other must disappear."}
if len(sys.argv) > 1:          # second run: python build_poses_job.py 2 -> LE_poses_v2.json (LP-A did not change the pose)
    V = V2
jobs = [{"label": k, "aspect": "16:9", "refs": ["STILL", "HANDS"], "prompt": f"{k} (label for the list only, do not draw it). " + P + v + Q} for k, v in V.items()]
spec = {"outDir": C + "interview_m_v1", "resolution": "4K", "aspect": "16:9",
        "refs": {"STILL": D + "_v1_2k.png", "HANDS": C + "sheet_v1/LE_hands_v2c.png"}, "jobs": jobs}
(HERE / f"LE_poses_v{len(sys.argv)}.json").write_text(json.dumps(spec, ensure_ascii=False, indent=2), encoding="utf-8")
