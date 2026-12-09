"""M-A (автор 08.12): гибрид — раскладку держит локальная модель (Qwen 2.1 + контроль по карте высоты из Blender),
вид доводит облачный генератор (nano banana pro), ничего не сдвигая.

  python hybrid_jobs.py <папка выхода> <комната>=<локальная картинка.png> [...]
→ job_HY_nbpro.json для design/tools/kie/kie_quick.py (18 кр. за плитку).
Первый референс — локальная картинка (JPG ~1800 px), второй — образец готовой плитки (tile_prompts.STYLE).
"""
import json, re, sys, pathlib
from PIL import Image
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import tile_prompts as tp

HEAD = ("The first attached image is a draft render of this exact room with the correct layout. Turn it into a real "
        "photograph while copying its layout exactly: every wall, every doorway, every wall lamp and every piece of "
        "furniture stays at exactly the same position, size, shape and orientation, with the same framing and the same "
        "outline of the room; do not add, remove, move, rotate, merge or resize anything, do not straighten curved walls. "
        "Change only how it looks: real materials, real light, real photographic detail. ")


def prompt(room):
    t = tp.prompt(room, "B2")
    t = re.sub(r"The first attached image is the exact layout[^.]*\.[^.]*\.", "", t)
    t = t.replace("Keep every wall, door opening and furniture piece at exactly the same position, size, shape and "
                  "orientation as in the first attached image; do not add, remove, move, rotate, swap or resize anything; "
                  "keep the same framing and the same outline of the room. ", "")
    t = re.sub(r" In the first image the dark[^.]*\.", " The dark, almost black gaps through the walls in the first image are the doorways — keep them dark and empty.", t)
    t = re.sub(r" The small bright round marks[^.]*\.", " Keep the wall lamps of the first image exactly where they are, none added.", t)
    t = t.replace("The third attached image", "The second attached image").replace("The second attached image is a sample of two finished",
                                                                              "The second attached image is a sample of two finished")
    i = t.find(". ") + 2                      # после первой фразы «Straight top-down orthographic photo …»
    return t[:i] + HEAD + t[i:]


def main():
    out = pathlib.Path(sys.argv[1]); out.mkdir(parents=True, exist_ok=True)
    jobs = []
    for a in sys.argv[2:]:
        room, img = a.split("=", 1)
        im = Image.open(img).convert("RGB"); k = 1800 / max(im.size)
        if k < 1: im = im.resize((round(im.size[0] * k), round(im.size[1] * k)), Image.LANCZOS)
        jp = out / f"src_{pathlib.Path(img).stem}.jpg"; im.save(jp, quality=93)
        w, h = im.size
        jobs.append({"label": f"HY_nbpro_{room}", "model": "nbpro", "prompt": prompt(room),
                     "ref": [str(jp), str(tp.STYLE)], "aspect": tp.META[room]["aspect"] if hasattr(tp, "META") else "4:3"})
    jf = out / "job_HY_nbpro.json"
    jf.write_text(json.dumps({"outDir": str(out), "jobs": jobs}, ensure_ascii=False, indent=1), encoding="utf-8")
    print(jf)


if __name__ == "__main__":
    main()
