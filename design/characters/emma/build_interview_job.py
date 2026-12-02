# Emma in the interview set (meet video 02): placed into the fixed empty plate IS_wide_empty_1 the same way
# as Adam (AD_IS_Wplace). Blazer worn (author 02.12). Two attempts, 4K. Run: python -I build_interview_job.py
import json, os
V1 = "E:/Projects/bunker-media/references/locations/interview_set/v1/"
SHEET = "E:/Projects/bunker-media/references/characters/emma/sheet_v1/"
PLACE = ("Image 1 is a fixed empty set: keep it exactly, pixel for pixel - the same camera, framing, grey wall, "
         "skirting board, carpet, the single outlet, the guest chair, light, colour; change nothing in the room. "
         "Seat the woman from Image 2 on that chair, centred, upright and square to the camera, knees together, "
         "hands folded on her lap, looking straight into the lens, mouth closed, calm and composed. Her face and "
         "features exactly as Image 2 (narrow long face, not younger, not prettier, not wider), the medium brown "
         "hair smoothly back in a low bun; her clothes and build as Image 3: white cotton shirt with a turn-down "
         "collar, top button open, a well-cut dark navy wool blazer worn normally, unbuttoned, straight navy "
         "trousers, dark leather flat shoes, a small watch with a light dial on a thin brown strap on her left "
         "wrist, dial outward. She is lit by the same soft slightly warm light as the room in Image 1; the scale "
         "of her body fits the chair (she is about 169 cm, slim). No text, no logos, no rings, no earrings, no "
         "necklace, no other people.")
jobs = [{"label": f"EM_IS_Wplace_{n}", "aspect": "16:9", "refs": ["WPLATE", "ANCHOR", "BODY"],
         "prompt": f"EM_IS_Wplace_{n} (label for the list only, do not draw it). " + PLACE} for n in (1, 2)]
job = {"outDir": "E:/Projects/bunker-media/references/characters/emma/interview_v1", "resolution": "4K", "aspect": "16:9",
       "refs": {"WPLATE": V1 + "IS_wide_empty_1.png", "ANCHOR": SHEET + "EM_anchor_v1.png",
                "BODY": SHEET + "EM_body_front_blazer_v1.png"}, "jobs": jobs}
path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "EM_interview_v1.json")
json.dump(job, open(path, "w", encoding="utf-8"), ensure_ascii=False, indent=2)
print(path, len(jobs))
