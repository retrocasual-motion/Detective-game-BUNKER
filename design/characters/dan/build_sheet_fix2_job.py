# Builds DN_sheet_fix2_v1.json: author's notes of 03.12 on Dan's sheet.
# 1) the brown blotchy stain on the vest pocket (from the anchor) reads as noise -> remove it on the anchor
#    and on every sheet picture where the pocket is visible (edits, "_s" suffix);
# 2) hands_v2 -> hands_v3: veins and the raised shiny scars less visible, fingers washed - only the nails dirty.
# Run: python build_sheet_fix2_job.py  (from this folder)
import json, pathlib

HERE = pathlib.Path(__file__).parent
MEDIA = "E:/Projects/bunker-media/references/characters/dan"
SHEET = f"{MEDIA}/sheet_v1"

KEEP = ("Edit Image 1. Keep everything else exactly the same: the man, his face, skin, expression, head angle, "
        "hair, the shirt, the vest shape and its wear on the seams and pocket edges, the light, the framing. ")
STAIN = ("Only remove the brownish blotchy discoloured patch and any dark mottled stain on the vest pockets and "
         "vest front: there the canvas is the same even faded olive as the rest of the vest, plain and calm, no "
         "stains, no dark blotches, no grease marks. Do not add anything.")
VEST_PRODUCT = ("Edit Image 1. Keep the vest, its shape, pockets, zip, fading and the light exactly the same. "
                "Only remove the dark grey-brown stain on the lower pocket and any other dark blotch: the canvas "
                "there is the same even faded olive as around it. Do not add anything.")
HANDS = ("Edit Image 1. Keep everything the same: the hands, their fleshy shape and pose, the fingers, the watch, "
         "the shirt cuffs, the plaid shirt, the khaki trousers, the light, the framing. Change only the skin of the "
         "hands: the veins on the backs of the hands barely visible, soft and flat under the skin, no raised bulging "
         "veins; the scars and the old burn become faint, flat and matte - small pale marks at the same colour as "
         "the skin, not shiny, not raised, not white stripes. The fingers and knuckles are washed and clean: no grease "
         "on the fingertips, the knuckles or around the nails; only a thin dark line of grime under the tips of the "
         "nails, as on a man who works with machines and washes his hands.")


def edit(label, src, prompt, resolution=None):
    j = {"label": label, "aspect": "3:4", "refs": [src],
         "prompt": f"{label} (label for the list only, do not draw it). " + prompt}
    if resolution:
        j["resolution"] = resolution
    return j


refs = {"ANCHOR": f"{SHEET}/DN_anchor_v1.png"}
jobs = [edit("DN_anchor_v1s", "ANCHOR", KEEP + STAIN, "4K")]
for name in ["head_34L_v1", "head_34R_v1", "expr_speak_v1", "expr_speak34_v1", "expr_smile_v1",
             "expr_laugh_v2", "expr_displeased_v1", "expr_listen_v1", "expr_tired_v1"]:
    key = name.upper()
    refs[key] = f"{SHEET}/DN_{name}.png"
    jobs.append(edit(f"DN_{name}s", key, KEEP + STAIN))
refs["VEST"] = f"{SHEET}/DN_vest_v1.png"
jobs.append(dict(edit("DN_vest_v1s", "VEST", VEST_PRODUCT), aspect="4:3"))
refs["HANDS"] = f"{SHEET}/DN_hands_v2.png"
jobs.append(dict(edit("DN_hands_v3", "HANDS", HANDS), aspect="4:3"))

spec = {"outDir": SHEET, "resolution": "2K", "aspect": "3:4", "refs": refs, "jobs": jobs}
(HERE / "DN_sheet_fix2_v1.json").write_text(json.dumps(spec, ensure_ascii=False, indent=2), encoding="utf-8")
print(len(jobs), "jobs")
