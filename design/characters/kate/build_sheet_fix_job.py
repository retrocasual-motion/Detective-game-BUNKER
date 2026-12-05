# Kate, sheet fixes (2 x 2K, 36 credits): hands_v1 - the dial was on the outer side again, so one raised palm shows it
# plainly; back34_v1 - hair too orange and another bun, so the bun of the approved side view is the reference.
# Run: python -I build_sheet_fix_job.py -> KT_sheet_fix_v1.json
import json, pathlib

HERE = pathlib.Path(__file__).parent
S = "E:/Projects/bunker-media/references/characters/kate/sheet_v1/"
jobs = [
    {"label": "KT_hands_v2", "aspect": "3:4", "refs": ["ANCHOR"], "prompt":
     "KT_hands_v2 (label for the list only, do not draw it). Close-up photograph of ONE raised left hand of the woman in "
     "Image 1, and nothing else: no face. The open PALM faces the camera, fingers up, as in a calm stop sign; below the "
     "palm we see the soft INNER side of the wrist and forearm with faint bluish veins and tendons. A small wristwatch "
     "is worn turned around, like nurses wear it: its round dial sits on this inner side of the wrist, directly below "
     "the heel of the palm, facing the camera; the buckle is hidden on the far side. Small plain old steel watch, "
     "off-white dial, black hands, simple black minute marks only - no digits, no letters, no brand; thin worn dark "
     "leather strap. The moss green knitted sleeve is pushed up to the middle of the forearm. Fair skin, plain clean "
     "healthy hand, nails cut very short, no polish, no redness, no rings. Exactly five fingers. Neutral light grey "
     "seamless background, soft even light, 100mm lens, everything sharp, unretouched real skin. No text, no logos."},
    {"label": "KT_head_back34_v2", "aspect": "3:4", "refs": ["SIDE", "ANCHOR"], "prompt":
     "KT_head_back34_v2 (label for the list only, do not draw it). Identity reference photograph for a character sheet: "
     "the same woman as in Image 1 and Image 2, seen from behind at three-quarter back view, the camera behind her right "
     "shoulder: the back of the head, the right ear and only the edge of the cheek. The same hair as in Image 1: the same "
     "dark auburn-red colour, smoothly gathered, the same small round low bun at the nape held by a plain dark elastic, "
     "a few short loose ends, not a ponytail, no broom of hair. The same moss green fine-knit sweater over a white "
     "T-shirt, no label and no seam mark on the back. Head about 38 percent of the picture height. Neutral light grey "
     "seamless studio background, the same soft light, 85mm lens, sharp, unretouched. No earrings, no necklace, no pen, "
     "no hairpins, no text, no logos."}]
spec = {"outDir": S[:-1], "resolution": "2K", "aspect": "3:4",
        "refs": {"ANCHOR": S + "KT_anchor_v1_2k.png", "SIDE": S + "KT_head_profR_v1.png"}, "jobs": jobs}
(HERE / "KT_sheet_fix_v1.json").write_text(json.dumps(spec, ensure_ascii=False, indent=2), encoding="utf-8")
