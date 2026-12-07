# Mika J3 portraits for the author: one head size, J3 beside them; second file - skin close-ups.
from PIL import Image, ImageDraw, ImageFont
D = "E:/Projects/bunker-media/references/characters/mika/sheet_v1/"
F = ImageFont.truetype("arialbd.ttf", 44)
# crops in the 1000 px wide frame: whole head, then face
P = [("J3 (было)", "_j3_color", None, None), ("MJ-A", "JC-1c", (110, 20, 870, 1033), (290, 200, 710, 780)),
     ("MJ-B", "JC-2c", (130, 30, 880, 1030), (310, 220, 730, 800)), ("MJ-C", "JD-2c", (120, 10, 890, 1037), (270, 200, 690, 780))]
def tag(i, t):
    d = ImageDraw.Draw(i); w = d.textlength(t, font=F)
    d.rectangle((0, 0, w + 36, 66), fill="black"); d.text((18, 8), t, font=F, fill="white"); return i
w = Image.new("RGB", (2400, 3200), "white"); z = Image.new("RGB", (2700, 1243))
for k, (t, f, b, c) in enumerate(P):
    im = Image.open(D + f + ".png").convert("RGB"); s = im.width / 1000
    i = (im.crop([int(v * s) for v in b]) if b else im).resize((1192, 1590), Image.LANCZOS)
    w.paste(tag(i, t), ((k % 2) * 1204, (k // 2) * 1604))
    if c:
        z.paste(tag(im.crop([int(v * s) for v in c]).resize((892, 1232), Image.LANCZOS), t), ((k - 1) * 904, 0))
O = "../../../.preview/mika_j3/"
w.save(O + "1_portraits.jpg", quality=93); z.save(O + "2_skin.jpg", quality=94)
