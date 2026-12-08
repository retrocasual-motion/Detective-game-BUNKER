"""Задания для локальной генерации (design/tools/comfy/qwen21_control.py): те же тексты, что для облака (tile_prompts),
плюс карта высоты для контроль-сети.

  python local_jobs.py <папка выхода> <режим T|E> <сила> <комната> [<комната> …]
T — text-to-image под контролем (вид только из текста); E — правка: опора и образец плитки как референсы + контроль.
"""
import json, sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import tile_prompts as tp
from tile_rooms import ROOMS

C = tp.GUIDE / "control"
NEG = ("perspective, side view, eye-level view, tilted camera, tall walls seen from the side, closed door, door leaf, "
       "door handle, hinges, people, text, letters, signs, clutter, stains, blurry")
TOPDOWN = ("The camera looks straight down from directly above (orthographic top-down view, like a floor plan): the floor "
           "fills the room, every wall is seen only as its cut top — a thin band of rough grey concrete with a narrow "
           "strip of the painted inner wall face; no wall is seen from the side, no perspective. ")


def prompt_T(room):
    t = tp.prompt(room, "B2")
    cut = t.find("The first attached image")
    t = t.replace("Keep every wall, door opening and furniture piece at exactly the same position, size, shape and orientation as in the first attached image; do not add, remove, move, rotate, swap or resize anything; keep the same framing and the same outline of the room. ", "")
    # всё про «прикреплённые картинки» — вон: в режиме T картинок нет, раскладку держит контроль-сеть
    import re
    t = re.sub(r"The first attached image is the exact layout[^.]*\.[^.]*\.[^.]*\.", "", t)
    t = re.sub(r" (The second|The third) attached image.*$", "", t)
    t = t.replace(" in the first attached image", "").replace(" in the first image", "").replace(" of the first image", "")
    t = re.sub(r" In the first image the dark[^.]*\.", "", t)
    t = re.sub(r" The small bright round marks[^.]*\.", "", t)
    return TOPDOWN + t


def main():
    out, mode, strength, rooms = sys.argv[1], sys.argv[2], float(sys.argv[3]), sys.argv[4:]
    jobs = []
    for r in rooms:
        refs = []
        if mode == "E":
            refs = [str(tp.GUIDE / "prep" / f"{r}.png")] + ([ROOMS[r]["look_ref"]] if ROOMS[r].get("look_ref") else []) + [str(tp.STYLE)]
            pr = TOPDOWN + tp.prompt(r, "B2")
        else:
            pr = prompt_T(r)
        for seed in (1, 2):
            jobs.append({"label": f"Q21{mode}_s{int(strength * 100)}_{seed}_{r}", "prompt": pr, "negative": NEG,
                         "control": str(C / f"{r}_depth.png"), "refs": refs, "strength": strength, "seed": seed, "mp": 2.0})
    p = pathlib.Path(out); p.mkdir(parents=True, exist_ok=True)
    jf = p / f"job_Q21{mode}_{int(strength * 100)}.json"
    jf.write_text(json.dumps({"outDir": str(p), "jobs": jobs}, ensure_ascii=False, indent=1), encoding="utf-8")
    print(jf)


if __name__ == "__main__":
    main()
