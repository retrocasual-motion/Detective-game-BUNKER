# Kate, sheet part 2 on two contact sheets. Run: python sheet2_preview.py out_folder
import sys
from PIL import Image, ImageDraw, ImageFont

S = "E:/Projects/bunker-media/references/characters/kate/sheet_v1/"
f = ImageFont.truetype("arial.ttf", 36)


def sheet(items, cols, w, h, out):
    rows = -(-len(items) // cols)
    s = Image.new("RGB", (w * cols, (h + 56) * rows), "white")
    d = ImageDraw.Draw(s)
    for i, (n, t) in enumerate(items):
        im = Image.open(S + n + ".png").convert("RGB")
        im.thumbnail((w - 8, h))
        x, y = i % cols * w, i // cols * (h + 56)
        s.paste(im, (x, y))
        d.text((x + 10, y + h + 8), t, font=f, fill="black")
    s.save(out, quality=92)


sheet([("KT_head_profL_v1", "профиль влево"), ("KT_head_high_v2", "сверху"), ("KT_expr_speak34_v1", "говорит, ¾"),
       ("KT_expr_laugh_v2", "смех"), ("KT_expr_displeased_v3", "недовольство"), ("KT_expr_tired_v3", "усталость")], 3, 700, 930,
      sys.argv[1] + "/KT_sheet2_head.jpg")
sheet([("KT_body_front_v1c", "анфас"), ("KT_body_34_v1", "¾"), ("KT_body_side_v1c", "бок")], 3, 800, 1190,
      sys.argv[1] + "/KT_sheet2_body.jpg")
