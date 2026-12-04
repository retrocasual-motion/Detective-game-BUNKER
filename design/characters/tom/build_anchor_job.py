# Tom Bernard: the main portrait from the chosen face TC2 (seedream 4K, 6.5 cr). python build_anchor_job.py LABEL
import json, sys
B = "E:/Projects/bunker-media/references/characters/tom/"
P = ("Image 1 shows the man; use it only for his identity. Take a completely new photograph of the same man: identical broad face shape, full cheeks, small bright blue eyes, light straight eyebrows set high, short nose with a rounded tip, wide mouth, chin, ears, the same light stubble, the same thick tousled straw-blond hair on top with a fringe on the forehead, short at the sides, the ears fully open, nothing behind the ears, a clean neck. American man, 33. "
     "Head and shoulders, exact front view, looking into the lens, the head about half of the picture height. He has stopped smiling: a relaxed neutral face at rest, lips closed and straight, smooth cheeks without smile folds, eyes normally open, kind. "
     "Plain empty light grey wall, soft even frontal light, 85mm lens, f/11, the whole face equally sharp. Real healthy skin, even in tone, fine natural texture, no spots, no moles. The area between the eyebrows is smooth. "
     "Faded red-brown checked cotton shirt, open collar, plain buttons. Unretouched RAW studio photograph. No text, no logos.")
json.dump({"outDir": B + "sheet_v1", "aspect": "3:4", "jobs": [{"label": sys.argv[1], "model": "seedream-edit", "ref": B + "sheet_v1/ref_face.png", "prompt": P}]}, open("design/characters/tom/TB_anchor.json", "w", encoding="utf-8"), ensure_ascii=False, indent=2)
