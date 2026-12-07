"""Копирует фоны и вырезает портреты для макетов OP (места карты в игре).

Медиа вне git: исходники в E:/Projects/bunker-media, результат — в mock/assets/ (в .gitignore).
Запуск: python prep_assets.py
"""
from pathlib import Path
from PIL import Image, ImageFilter, ImageEnhance

MEDIA = Path("E:/Projects/bunker-media")
OUT = Path(__file__).parent / "assets"
OUT.mkdir(exist_ok=True)

ANCH = MEDIA / "references/characters"
PEOPLE = {
    "adam": "adam/sheet_v1/AD_anchor_v3.png", "emma": "emma/sheet_v1/EM_anchor_v1b.png",
    "dan": "dan/sheet_v1/DN_anchor_v2.png", "kate": "kate/sheet_v1/KT_anchor_v1.png",
    "lea": "lea/sheet_v1/LE_anchor_v2.png", "mika": "mika/sheet_v2/MK_anchor_v1.png",
    "nik": "nik/sheet_v1/NK_anchor_v2.png", "gabriel": "gabriel/sheet_v1/GB_anchor_v2.png",
}
# центр лица на якоре (доли кадра), подобрано по листу якорей
CY = {"adam": .37, "emma": .33, "dan": .32, "kate": .38, "lea": .39, "mika": .37, "nik": .35, "gabriel": .36}
CX = {"kate": .5}
for k, rel in PEOPLE.items():
    im = Image.open(ANCH / rel).convert("RGB")
    w, h = im.size
    side = int(w * 0.74)
    cx, cy = int(w * CX.get(k, 0.48)), int(h * CY[k])
    box = (cx - side // 2, cy - side // 2, cx + side // 2, cy + side // 2)
    im.crop(box).resize((256, 256), Image.LANCZOS).save(OUT / f"p_{k}.jpg", quality=90)

SHOTS = MEDIA / "probes/3d/desk_demo/shots/w125_final"
TEX = MEDIA / "probes/3d/desk_demo/tex"
# стол ночью — для фона экрана игры (как осмотр IN-E: лёгкое размытие и затемнение)
night = Image.open(SHOTS / "full_desk_night.png").convert("RGB")
blur = night.filter(ImageFilter.GaussianBlur(9))
ImageEnhance.Brightness(blur).enhance(0.55).save(OUT / "bg_desk_blur.jpg", quality=88)
Image.open(SHOTS / "full_desk.png").convert("RGB").save(OUT / "bg_desk.jpg", quality=88)
Image.open(SHOTS / "full_wall.png").convert("RGB").save(OUT / "bg_wall.jpg", quality=88)
for t in ["wood_a.jpg", "desk_a_a.jpg", "cork_a.jpg", "screen.jpg"]:
    if (TEX / t).exists():
        Image.open(TEX / t).convert("RGB").save(OUT / t, quality=88)
print("ok", sorted(p.name for p in OUT.iterdir()))

# рендеры сверху (design/blender/experiment_topdown.py) → assets/td_<вид>_<уровень>.png и td_meta.json
TD = MEDIA / "places/experiment/td"
if TD.exists():
    import shutil
    for p in TD.glob("*_*.png"):
        shutil.copy(p, OUT / f"td_{p.name}")
    if (TD / "meta.json").exists():
        shutil.copy(TD / "meta.json", OUT / "td_meta.json")
