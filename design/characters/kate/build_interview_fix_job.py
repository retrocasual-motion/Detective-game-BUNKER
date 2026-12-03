# Kate, video 04 fix (2 x 4K, 48 credits): edit of KT_IS_M_1 - only the hands and the bag. The envelope was too big and
# bright (a shouting clue), the open palm looked like begging. The face is later taken back from KT_IS_M_1 by code.
# Run: python build_interview_fix_job.py (needs PIL for the 2K copy) -> KT_interview_m_v2.json
import json, os
from PIL import Image

K = "E:/Projects/bunker-media/references/characters/kate/"
Image.open(K + "interview_m_v1/KT_IS_M_1.png").convert("RGB").resize((2752, 1536), Image.LANCZOS).save(
    K + "interview_m_v1/KT_IS_M_1_2k.png")
A = ("Edit Image 1. Keep everything exactly as it is: the woman, her face, hair, sweater, position and size in the frame, "
     "the chair, the wall, the light and the colours. Change only the bag and the hands. The bag: a small plain dark grey "
     "canvas shoulder bag standing on her lap, clean and evenly coloured, a little faded, no white scuffs, no holes, no "
     "patch, no letters, no cross; its flap is closed. The big sheet of paper is gone. Instead, in the flat side pocket "
     "there is a thin strip of an old envelope: only its upper edge, a few millimetres high, peeks over the pocket edge, "
     "dull greyish paper, worn soft corner, easily missed, nothing written. ")
H = {1: "The hands: calmly folded on top of the closed bag, the left hand lying relaxed on its back in the palm of the "
        "right hand, fingers softly curled, as a person sits quietly and waits. ",
     2: "The hands: both resting on top of the closed bag, the left forearm turned so that its inner side is up, the right "
        "hand loosely laid over the left fingers. "}
E = ("So the soft inner side of the left wrist is turned to the camera, and the watch worn as in Image 2 is seen on it: the "
     "small dial on the inner side of the wrist, a thin dark strap. No watch on the outer side. Plain clean hands of "
     "ordinary size, very short nails, exactly five fingers each, two hands only. No text, no logos, no rings.")
jobs = [{"label": f"KT_IS_M_{n + 2}", "aspect": "16:9", "refs": ["FRAME", "HANDS"],
         "prompt": f"KT_IS_M_{n + 2} (label for the list only, do not draw it). " + A + H[n] + E} for n in (1, 2)]
job = {"outDir": K + "interview_m_v1", "resolution": "4K", "aspect": "16:9",
       "refs": {"FRAME": K + "interview_m_v1/KT_IS_M_1_2k.png", "HANDS": K + "sheet_v1/KT_hands_v2.png"}, "jobs": jobs}
path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "KT_interview_m_v2.json")
json.dump(job, open(path, "w", encoding="utf-8"), ensure_ascii=False, indent=2)
print(path, len(jobs))
