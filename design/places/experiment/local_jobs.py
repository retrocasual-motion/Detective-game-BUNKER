"""Задания для локальной генерации (design/tools/comfy/qwen21_control.py): те же тексты, что для облака (tile_prompts),
плюс карта высоты для контроль-сети.

  python local_jobs.py <папка выхода> <режим T|E> <сила> <комната> [<комната> …] [end=0.8] [mp=2] [pe=1] [seeds=1,2]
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
    out, mode, strength = sys.argv[1], sys.argv[2], float(sys.argv[3])
    opt = dict(a.split("=", 1) for a in sys.argv[4:] if "=" in a)
    rooms = [a for a in sys.argv[4:] if "=" not in a]
    end, mp, pe = float(opt.get("end", 0.8)), float(opt.get("mp", 2.0)), opt.get("pe", "0") == "1"
    seeds = [int(x) for x in opt.get("seeds", "1,2").split(",")]
    tag = f"{mode}_s{int(strength * 100)}_e{int(end * 100)}_mp{mp:g}" + ("_pe" if pe else "")
    jobs = []
    for r in rooms:
        refs = []
        if mode == "E":
            refs = [str(tp.GUIDE / "prep" / f"{r}.png")] + ([ROOMS[r]["look_ref"]] if ROOMS[r].get("look_ref") else []) + [str(tp.STYLE)]
            pr = TOPDOWN + tp.prompt(r, "B2")
        else:
            pr = prompt_T(r)
        for seed in seeds:
            jobs.append({"label": f"Q21{tag}_{seed}_{r}", "prompt": pr, "negative": NEG, "pe": pe,
                         "control": str(C / f"{r}_depth.png"), "refs": refs, "strength": strength, "end": end,
                         "seed": seed, "mp": mp})
    p = pathlib.Path(out); p.mkdir(parents=True, exist_ok=True)
    jf = p / f"job_Q21{tag}.json"
    jf.write_text(json.dumps({"outDir": str(p), "jobs": jobs}, ensure_ascii=False, indent=1), encoding="utf-8")
    print(jf)


if __name__ == "__main__":
    main()
