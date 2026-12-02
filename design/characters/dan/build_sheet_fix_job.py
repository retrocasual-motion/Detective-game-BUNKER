# Builds DN_sheet_fix_v1.json: fixes to Dan's sheet v1 after the check of 03.12.
# hands_v2 - hands were long and sinewy (Gabriel's type), red scabs on knuckles, blue jeans;
# laugh_v2 - laugh too wide and jolly (type "fixer");
# back34_v2 - stitched square on the back of the vest (reads as a removed patch).
# Run: python -I build_sheet_fix_job.py
import json, pathlib
import build_sheet_job as base

HERE = pathlib.Path(__file__).parent
MEDIA = base.MEDIA

jobs = [
    base.job("DN_hands_v2", "Image 1 shows the man; Image 2 shows his clothes. These are his hands. "
        "Identity reference photograph for a character sheet, neutral mid-grey seamless background, soft even light, "
        "100mm macro lens, sharp focus, real skin, unretouched. Close-up of both hands of a big heavy-set 41-year-old "
        "man held in front of his body at waist height, palms down, fingers relaxed and slightly apart; behind them "
        "the plaid flannel shirt and the khaki work trousers of Image 2 (not jeans). The hands are FLESHY and PUDGY: "
        "broad padded palms, thick short sausage-like fingers, soft full backs of the hands, veins and tendons NOT "
        "visible, knuckles sunk in flesh; pale pinkish skin. Nails cut short and straight. Dark grey machine grease "
        "ingrained in the cracks around the nails and in the knuckle creases, washed but not quite clean. Two small "
        "old WHITE scars and one small old pale shiny burn mark on the back of one hand, all long healed: no red "
        "marks, no scabs, no fresh scratches, no cuts, no plaster, no redness on the knuckles. On the left wrist the "
        "new polished steel watch on a steel bracelet, dark dial, as before; buttoned plaid shirt cuffs over the "
        "wrists. Exactly five fingers on each hand. " + base.NOT, "4:3", ("ANCHOR", "BODY")),
    base.job("DN_expr_laugh_v2", base.LOCK + base.STUDIO_HEAD +
        "Head and shoulders, front view, a short quiet laugh through the nose that he keeps in: lips closed or barely "
        "parted, no teeth or only a hint of the upper teeth, mouth corners up only a little, eyes narrowed with squint "
        "lines, head dipped slightly; a brief dry chuckle of a reserved man, not a grin, not jolly, not a big smile. "
        + base.TOP + base.NOT, "3:4"),
    base.job("DN_head_back34_v2", "Edit Image 1. Keep everything exactly the same - the man, his head, hair, ears, "
        "neck, the shirt collar, the vest, the light, the framing. Only remove the small stitched square on the back "
        "of the vest below the collar: there the canvas is plain and continuous, the same faded olive canvas with the "
        "same wear as around it, no stitched square, no patch, no outline of a removed label.", "3:4", ("BACK",)),
]

spec = {
    "outDir": f"{MEDIA}/sheet_v1",
    "resolution": "2K",
    "aspect": "3:4",
    "refs": {
        "ANCHOR": f"{MEDIA}/sheet_v1/DN_anchor_v1.png",
        "BODY": f"{MEDIA}/sheet_v1/DN_body_front_v1.png",
        "BACK": f"{MEDIA}/sheet_v1/DN_head_back34_v1.png",
    },
    "jobs": jobs,
}
(HERE / "DN_sheet_fix_v1.json").write_text(json.dumps(spec, ensure_ascii=False, indent=2), encoding="utf-8")
print(len(jobs), "jobs")
