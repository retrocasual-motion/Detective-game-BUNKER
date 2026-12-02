# Emma, phase 1 anchor (02.12): studio identity portrait from EP-B_full (author's face choice),
# blazer worn as in KD-B. 3 attempts, 4K. Run: python -I build_anchor_job.py -> EM_sheet_anchor.json
import json, os
M = "E:/Projects/bunker-media/references/characters/emma/"
PROMPT = ("Image 1 shows the woman. Create a studio identity reference portrait of the same woman. Keep her facial "
          "features exactly the same as Image 1: narrow long face shape, grey-green eyes, thin straight nose, mouth, "
          "ears, hairline with a centre parting, the medium brown hair combed smoothly back into a low bun at the "
          "nape; not younger, not prettier, not wider. Head and shoulders, front view, facing the camera straight, "
          "eyes looking into the lens, neutral composed expression, mouth closed. British woman, 38, looks about 40. "
          "Neutral mid-grey seamless studio background, soft even frontal light from a large softbox with gentle "
          "fill, no dramatic shadows, 85mm lens, sharp focus on the whole face, very high detail: real skin with "
          "pores, fine lines at the eyes, slight shadows under the eyes, uneven natural tone, little or no makeup, "
          "a couple of fine flyaway hairs at the temples. Clothes as Image 2: white cotton shirt with a turn-down "
          "collar, top button open, under a well-cut dark navy wool blazer worn normally. Unretouched documentary "
          "photograph, not glamorous. No text, no logos, no earrings, no necklace, no brooch, no jewelry.")
jobs = [{"label": f"EM-anchor-{n}", "aspect": "3:4", "refs": ["FACE", "COAT"],
         "prompt": f"EM-anchor-{n} (label for the list only, do not draw it). " + PROMPT} for n in (1, 2, 3)]
job = {"outDir": M + "sheet_v1", "resolution": "4K", "aspect": "3:4",
       "refs": {"FACE": M + "probes_v1/EP-B_full.png", "COAT": M + "coat_v1/KD-B.png"}, "jobs": jobs}
path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "EM_sheet_anchor.json")
json.dump(job, open(path, "w", encoding="utf-8"), ensure_ascii=False, indent=2)
print(path, len(jobs))
