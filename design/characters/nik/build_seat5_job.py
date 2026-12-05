# Nik, video 07, seat, round 5: the generator only joins the montage of seat5_layout.py (thighs, knees, seat between them). 4K, 24 cr each.
import json, pathlib
N = "E:/Projects/bunker-media/references/characters/nik/"; D = N + "interview_m_v1/"
P = ("Image 1 is a photo montage of a man sitting on an office chair. Turn it into one real photograph and change as little as possible. Keep exactly, in the same place and the same size: the framing, the room, his face, jacket, T-shirt, steel discs, forearms, tattoo, the position of every finger of his clasped hands, the boots, "
     "and the chair: its width, its black legs and posts, its backrest. Image 2 shows this chair empty: it must stay the same size, with no armrests. "
     "Repair only the legs: the jeans between the forearms and the knees are only a flat blue patch. Draw natural thighs in the same dark blue jeans that come from under the jacket to the knees, with the forearms resting on them, and clean edges of the shins. Legs of normal length and thickness, shins vertical, knees inside the chair width. "
     "Between the thighs the front edge of the grey seat is visible, at exactly the same height, thickness and curve as in the montage and in Image 2; under it there is only the wall. Soft contact shadows on the seat and on the carpet under the boots. Natural cloth and skin, not smoothed. No text.")
jobs = [{"label": f"NS6-{n}", "aspect": "4:5", "refs": ["A", "E"], "prompt": P} for n in (1, 2)]
(pathlib.Path(__file__).parent / "NK_seat5.json").write_text(json.dumps({"outDir": N + "seat_v1", "resolution": "4K", "aspect": "4:5", "refs": {"A": D + "_seat5.png", "E": D + "_empty.png"}, "jobs": jobs}, ensure_ascii=False, indent=2), encoding="utf-8")
