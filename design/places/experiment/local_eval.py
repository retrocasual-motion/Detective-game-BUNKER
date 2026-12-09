"""Оценка локальных генераций (имена «<метка>_<комната>.png»): автопроверка tiles.score и вид плитки, как на карте
(пол + полоса стены 0,4 м, остальное — фон листа).

  python local_eval.py <папка> [<папка> …] [--sheet <файл.jpg>] [--room <комната>]
"""
import sys, json, pathlib
from PIL import Image, ImageDraw
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import tiles

META = json.load(open(tiles.GUIDE / "guides.json", encoding="utf-8"))
BG = (34, 32, 30)


def as_tile(p, name):
    m = META[name]
    g = Image.open(p).convert("RGB").resize((m["w"], m["h"]), Image.LANCZOS)
    out = Image.new("RGB", g.size, BG)
    out.paste(g, (0, 0), tiles.room_mask(name, m, 0.4))
    return out


def main():
    args = sys.argv[1:]
    sheet = args[args.index("--sheet") + 1] if "--sheet" in args else None
    only = args[args.index("--room") + 1] if "--room" in args else None
    dirs = [a for i, a in enumerate(args) if not a.startswith("--") and (i == 0 or args[i - 1] not in ("--sheet", "--room"))]
    cells = []
    for d in dirs:
        for p in sorted(pathlib.Path(d).glob("*.png")):
            name = p.stem.rsplit("_", 1)[-1]
            if name not in META or (only and name != only): continue
            s = tiles.score(p, name, META[name])
            print(p.parent.name, p.stem, {k: s[k] for k in ("edge", "off_m", "extra", "door_ok", "false_gaps", "pass") if k in s})
            cells.append((f"{p.parent.name}/{p.stem}", as_tile(p, name)))
    if sheet and cells:
        w = 900
        th = [(t, im.resize((w, round(im.size[1] * w / im.size[0])))) for t, im in cells]
        h = max(im.size[1] for _, im in th) + 22
        S = Image.new("RGB", (w * 2, h * ((len(th) + 1) // 2)), (255, 255, 255))
        dr = ImageDraw.Draw(S)
        for k, (t, im) in enumerate(th):
            x, y = (k % 2) * w, (k // 2) * h
            S.paste(im, (x, y + 22)); dr.text((x + 6, y + 4), f"{k + 1}  {t}", fill=(0, 0, 0))
        S.save(sheet, quality=88)
        print(sheet)


if __name__ == "__main__":
    main()
