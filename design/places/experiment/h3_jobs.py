"""Задания для MiniMax H3-Image (design/tools/comfy/h3_image.py) — локально, бесплатно.

  python h3_jobs.py <папка выхода> G <комната> [<комната> …] [mp=6] [seeds=1,2]
      с нуля, как облачный nano banana: опора из Blender (gen/prep) + образец готовой плитки, тот же текст (tile_prompts)
      [style=a.png] — другой образец вида вместо STYLE (напр. принятая кухня, TILES_LOOK.md);
      [add=текст] — дописать в конец задания (камера строго сверху, число ламп и т. п.)
  python h3_jobs.py <папка выхода> E <комната>=<картинка.png> "<правка>" [mp=6] [seeds=1,2] [refs=a.png;b.png] [keep=0] [tag=K1]
      правка готовой плитки: <Picture 1> — плитка, текст — что поменять; остальное не трогать
      refs — образцы вида (<Picture 2>, <Picture 3>…); keep=0 — без фразы «остальное не трогать» (переделка вида);
      tag — метка варианта в имени файла
"""
import json, re, sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import tile_prompts as tp
from tile_rooms import ROOMS

KEEP = (" Change nothing else: keep every wall, the floor, all furniture, the lamps, the light, the colours, the framing "
        "and the photographic look of <Picture 1> exactly as they are.")


def tags(t, n_look):
    """Облачный текст говорит «first/second/third attached image» — у H3 картинки зовутся <Picture n>."""
    t = t.replace("The first attached image", "<Picture 1>").replace("the first attached image", "<Picture 1>")
    t = t.replace("in the first image", "in <Picture 1>").replace("of the first image", "of <Picture 1>")
    t = t.replace("In the first image", "In <Picture 1>")
    if n_look:
        t = t.replace("The second attached image", "<Picture 2>")
        t = t.replace("The third attached image", "<Picture 3>")
    else:
        t = t.replace("The second attached image", "<Picture 2>")
    return t


def main():
    out, mode = pathlib.Path(sys.argv[1]), sys.argv[2]
    opt = dict(a.split("=", 1) for a in sys.argv[3:] if "=" in a and not a.startswith(("E:", "C:", "D:")) and "=" not in a.split("=", 1)[1][:3])
    args = [a for a in sys.argv[3:] if a.split("=", 1)[0] not in ("mp", "seeds", "refs", "keep", "tag", "style", "add")]
    mp = float(opt.get("mp", 6)); seeds = [int(x) for x in opt.get("seeds", "1,2").split(",")]
    jobs = []
    if mode == "G":
        for r in args:
            look = [ROOMS[r]["look_ref"]] if ROOMS[r].get("look_ref") else []
            refs = [str(tp.GUIDE / "prep" / f"{r}.png")] + look + [opt.get("style", str(tp.STYLE))]
            pr = tags(tp.prompt(r, "B2"), len(look)) + ((" " + opt["add"]) if opt.get("add") else "")
            for s in seeds:
                jobs.append({"label": f"H3G_mp{mp:g}_{s}_{r}", "prompt": pr, "refs": refs, "mp": mp, "seed": s,
                             "aspect": [tp.META[r]["w"], tp.META[r]["h"]]})
    else:
        room, img = args[0].split("=", 1)
        extra = [r for r in opt.get("refs", "").split(";") if r]
        pr = "Edit <Picture 1>, a top-down photo of one room of an underground shelter. " + args[1]
        if opt.get("keep", "1") != "0": pr += KEEP
        tag = opt.get("tag", "")
        for s in seeds:
            jobs.append({"label": f"H3E{tag}_mp{mp:g}_{s}_{room}", "prompt": pr, "refs": [img] + extra, "mp": mp, "seed": s})
    out.mkdir(parents=True, exist_ok=True)
    jf = out / f"job_H3{mode}.json"
    jf.write_text(json.dumps({"outDir": str(out), "jobs": jobs}, ensure_ascii=False, indent=1), encoding="utf-8")
    print(jf, len(jobs))


if __name__ == "__main__":
    main()
