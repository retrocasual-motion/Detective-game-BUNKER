# Builds DN_sheet_fix3_v1.json: Dan's hands, a new generation (hands_v4).
# The edit hands_v2 -> v3 washed the fingers but kept the raised shiny scar and the veins (author 03.12:
# "вены странные"), so the hands are generated anew from the anchor and the body, without the old hands.
# Run: python build_sheet_fix3_job.py  (from this folder)
import json, pathlib

HERE = pathlib.Path(__file__).parent
SHEET = "E:/Projects/bunker-media/references/characters/dan/sheet_v1"

PROMPT = ("DN_hands_v4 (label for the list only, do not draw it). Image 1 shows the man; Image 2 shows his "
          "clothes. These are his hands. Identity reference photograph for a character sheet, neutral mid-grey "
          "seamless background, soft even light, 100mm macro lens, sharp focus, real skin, unretouched. Close-up of "
          "both hands of a big heavy-set 41-year-old man held in front of his body at waist height, palms down, "
          "fingers relaxed and slightly apart; behind them the plaid flannel shirt and the khaki work trousers of "
          "Image 2. The hands are fleshy and padded: broad palms, thick fingers, soft full backs of the hands. The "
          "backs of the hands are SMOOTH: veins and tendons not visible, no raised lines, no bumps, no shiny patches. "
          "Pale pinkish skin with ordinary pores, fine creases at the knuckles and a few light hairs. One small faint "
          "old scar on one knuckle, flat, matte and the same colour as the skin, hardly noticeable - no white "
          "stripes, no shiny burn. Nails cut short and straight; the fingers, knuckles and nail folds are washed and "
          "clean; only a thin dark line of grime under the tips of a few nails. No red marks, no scabs, no cuts, "
          "no plaster. On the left wrist a new polished steel watch on a steel bracelet, dark dial, no readable "
          "text; buttoned plaid shirt cuffs over the wrists. Exactly five fingers on each hand. No rings, no text.")

spec = {
    "outDir": SHEET, "resolution": "2K", "aspect": "4:3",
    "refs": {"ANCHOR": f"{SHEET}/DN_anchor_v1c_2k.png", "BODY": f"{SHEET}/DN_body_front_v1.png"},
    "jobs": [{"label": "DN_hands_v4", "aspect": "4:3", "refs": ["ANCHOR", "BODY"], "prompt": PROMPT}],
}
(HERE / "DN_sheet_fix3_v1.json").write_text(json.dumps(spec, ensure_ascii=False, indent=2), encoding="utf-8")
print(len(spec["jobs"]), "jobs")
