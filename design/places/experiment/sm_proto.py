"""Прототип карты: сшивки SM-B (sm_stitch.py) → proto/tiles/ (вне git).

  python sm_proto.py [pxm=300]
Берёт sm/stitch_<ярус>_key_<pxm>.png (а если его нет — sm/stitch_<ярус>_key.png, 150 px/м) и пишет:
  proto/tiles/<ярус>_ov.webp            — весь ярус одной картинкой (длинная сторона 4096), видна сразу;
  proto/tiles/<ярус>/<ряд>_<кол>.webp   — куски 1024×1024 полной чёткости, ui.js подгружает их при приближении;
  proto/tiles/tiles.json                — {levels:[{lvl,file,x0,y1,w_m,h_m,grid:{dir,px,cols,rows,W,H}}]}.
Порода остаётся тёмной, как в принятой сшивке: карта — одна картинка, а не вырезки комнат на светлом листе.
12.12 (вид «призрак», A3): порода прозрачна (маска rock из sm_stitch.py, край смягчён) — нижний ярус виден под верхним;
alpha=0 — по-старому, без прозрачности.
12.12: лёгкое затемнение карты (было SVG-фильтром #dim в ui.js: насыщенность .92, яркость .86/.86/.88) запечено в плитки —
фильтр на больших картинках тормозил смену ярусов и сдвиг; dim=0 — без него.
"""
import json, sys, shutil
import numpy as np
import cv2
from pathlib import Path
from PIL import Image

Image.MAX_IMAGE_PIXELS = None
SM = Path("E:/Projects/bunker-media/places/experiment/sm")
OUT = Path(__file__).resolve().parent / "proto" / "tiles"
opt = dict(a.split("=", 1) for a in sys.argv[1:] if "=" in a)
PXM = int(opt.get("pxm", 300))
ALPHA = opt.get("alpha", "1") != "0"
DIM = opt.get("dim", "1") != "0"
_s = 0.92
_M = np.array([[0.213 + 0.787 * _s, 0.715 - 0.715 * _s, 0.072 - 0.072 * _s],
               [0.213 - 0.213 * _s, 0.715 + 0.285 * _s, 0.072 - 0.072 * _s],
               [0.213 - 0.213 * _s, 0.715 - 0.715 * _s, 0.072 + 0.928 * _s]], np.float32) * np.array([[.86], [.86], [.88]], np.float32)
def dimmed(t):   # то же, что фильтр #dim (sRGB): прозрачность не трогаем
    if not DIM: return t
    a = np.asarray(t); rgb = np.clip(a[..., :3].astype(np.float32) @ _M.T + 0.5, 0, 255).astype(np.uint8)
    return Image.fromarray(np.concatenate([rgb, a[..., 3:]], -1) if a.shape[-1] == 4 else rgb)
TILE, OV = 1024, 4096

OUT.mkdir(parents=True, exist_ok=True)
for old in ("level_up.webp", "level_low.webp"):
    if (OUT / old).exists(): (OUT / old).unlink()
old = json.load(open(OUT / "tiles.json", encoding="utf-8")) if (OUT / "tiles.json").exists() else {}
levels = []
for lvl in ("up", "low"):
    src, meta = SM / f"stitch_{lvl}_key_{PXM}.png", SM / f"stitch_{lvl}_key_{PXM}.json"
    if not src.exists():
        src, meta = SM / f"stitch_{lvl}_key.png", SM / f"stitch_{lvl}_key.json"
    st = json.load(open(meta)); im = Image.open(src).convert("RGB"); W, H = im.size; p = st["px_per_m"]
    mk = Path(str(src)[:-4] + "_masks.npy")
    if ALPHA and mk.exists():   # прозрачная порода: rock — второй слой масок sm_stitch.py
        rock = np.unpackbits(np.load(mk))[W * H: 2 * W * H].reshape(H, W)
        a = cv2.GaussianBlur(((1 - rock) * 255).astype(np.uint8), (0, 0), 0.8 * p / 150); del rock
        im.putalpha(Image.fromarray(a)); del a
    k = OV / max(W, H)
    dimmed(im.resize((round(W * k), round(H * k)), Image.LANCZOS)).save(OUT / f"{lvl}_ov.webp", quality=88, method=4)
    d = OUT / lvl
    if d.exists(): shutil.rmtree(d)
    d.mkdir()
    cols, rows = -(-W // TILE), -(-H // TILE)
    for r in range(rows):
        for c in range(cols):
            dimmed(im.crop((c * TILE, r * TILE, min(W, (c + 1) * TILE), min(H, (r + 1) * TILE)))).save(d / f"{r}_{c}.webp", quality=86, method=4)
    levels.append(dict(lvl=lvl, file=f"{lvl}_ov.webp", x0=st["x0"], y1=st["y1"], w_m=W / p, h_m=H / p,
                       grid=dict(dir=lvl, px=TILE, cols=cols, rows=rows, W=W, H=H, px_per_m=p)))
    print(lvl, src.name, f"{W}×{H}", f"{p} px/м", f"{cols}×{rows} кусков", flush=True)
json.dump(dict(levels=levels, redo={}, src="sm_proto.py", dim=DIM), open(OUT / "tiles.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
