# Height line-up of the characters: full-length references on one ruler (approved passport heights).
# Run: python lineup.py out.jpg
import sys
import numpy as np
from PIL import Image, ImageDraw, ImageFont

C = "E:/Projects/bunker-media/references/characters/"
# name, file, height cm with shoes, crown row, sole row, centre column
ROWS = [("Адам, 183 см", "adam/sheet_v1/AD_body_front_shirt_v3p.png", 185, None, 2412, 858),
        ("Эмма, 173 см", "emma/sheet_v1/EM_body_front_blazer_v1pb.png", 175, None, 2452, 852),
        ("Дэн, 185 см", "dan/sheet_v1/DN_body_front_v1p.png", 188, None, 2408, 850),
        ("Кейт, 169 см", "kate/sheet_v1/KT_body_front_v1c.png", 171, None, 2444, 862),
        ("Лея, 171 см", "lea/sheet_v1/LE_body_front_v1.png", 172, None, 2440, 860)]
PX, W, TOP, H = 7.0, 640, 205, 1500          # pixels per cm, column width, top of the ruler in cm
font = ImageFont.truetype("arial.ttf", 34)
small = ImageFont.truetype("arial.ttf", 24)
floor = int(TOP * PX)
s = Image.new("RGB", (90 + W * len(ROWS), H + 60), (205, 205, 205))
d = ImageDraw.Draw(s)
for i, (name, f, cm, crown, sole, cx) in enumerate(ROWS):
    im = Image.open(C + f).convert("RGB")
    a = np.asarray(im).astype(int)
    if crown is None:                                                      # first row with a dark head pixel
        col = a[:700, cx - 60:cx + 60].mean(2)
        crown = int(np.argmax(col.min(1) < col[60:90].mean() - 45))
        if crown < 100:
            crown = 100 + int(np.argmax(col[100:].min(1) < col[100:120].mean() - 45))
    k = cm * PX / (sole - crown)
    r = im.resize((round(im.width * k), round(im.height * k)), Image.LANCZOS)
    x0, y0 = round(cx * k - W / 2), round(sole * k - floor)
    pad = max(0, -y0), max(0, y0 + H - r.height)                            # missing backdrop: repeat the edge
    strip = np.pad(np.asarray(r)[max(0, y0):y0 + H, x0:x0 + W], ((pad[0], pad[1]), (0, 0), (0, 0)), mode="edge")
    s.paste(Image.fromarray(strip), (90 + i * W, 0))
    d.text((90 + i * W + 20, H + 10), name, font=font, fill="black")
    print(name, "crown", crown, "px/cm %.2f" % (1 / k * PX))
for cm in range(0, TOP, 10):
    y = floor - cm * PX
    d.line((60, y, s.width, y), fill=(255, 120, 0) if cm % 50 == 0 else (235, 200, 170), width=2 if cm % 50 == 0 else 1)
    if cm % 10 == 0 and cm >= 100 or cm % 50 == 0:
        d.text((5, y - 14), str(cm), font=small, fill="black")
s.save(sys.argv[1], quality=92)
