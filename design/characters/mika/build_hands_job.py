# Mika's hands again, perfectly clean skin (author 04.12: one pen line at most, no dirt). 18 cr. The line is added by clean_sheet.py.
import json, pathlib
S = "E:/Projects/bunker-media/references/characters/mika/sheet_v2/"
P = ("MK_hands_v4 (label for the list only, do not draw it). The same photograph as Image 1: the same two hands, the same pose, rings, black nail polish, sleeves, table, framing and light. The only change: the skin is completely clean. "
     "Remove the blue-violet ink blots on the middle finger. No ink, no stains, no bruises, no grey or blue spots anywhere, even natural young skin with its real fine pores and knuckle lines. Sharp unretouched photograph. No text.")
(pathlib.Path(__file__).parent / "MK_hands.json").write_text(json.dumps({"outDir": S[:-1], "resolution": "2K", "aspect": "4:3", "refs": {"H": S + "MK_hands_v2.png"},
    "jobs": [{"label": "MK_hands_v4", "aspect": "4:3", "refs": ["H"], "prompt": P}]}, ensure_ascii=False, indent=2), encoding="utf-8")
