# All accepted characters and Nik in clothes 1 / 2 / 5 in one sheet, same head size (pupil distance 60 px). Usage: python lineup.py out.jpg
import sys
from PIL import Image, ImageDraw, ImageFont
C = "E:/Projects/bunker-media/references/characters/"
T = [("Адам", "adam/interview_m_v1/AD_IS_M_2_c_1080", 962, 222, 75), ("Эмма", "emma/interview_m_v1/EM_IS_M_2_cb_1080", 960, 252, 75), ("Дэн", "dan/interview_m_v1/DN_IS_M_2_c_1080", 960, 194, 75),
     ("Кейт", "kate/interview_m_v1/KT_IS_M_v1_1080", 960, 222, 75), ("Лея", "lea/interview_m_v2/LE_IS_M_v3_1080", 990, 212, 75), ("Мика", "mika/interview_m_v1/MK_IS_M_v1_1080", 984, 224, 75),
     ("Ник 1", "nik/room_v1/NR1", 687, 200, 75), ("Ник 2", "nik/room_v1/NR2", 695, 214, 68), ("Ник 5", "nik/room_v1/NR5", 689, 208, 68)]
w, h, up = 620, 590, 145; S = Image.new("RGB", (w * 3 + 20, h * 3 + 20), "white"); f = ImageFont.truetype("arialbd.ttf", 30)
for k, (n, p, x, y, d) in enumerate(T):
    i = Image.open(C + p + ".png").convert("RGB"); s = d / 60
    t = i.resize((w, h), Image.LANCZOS, box=(x - w / 2 * s, y - up * s, x + w / 2 * s, min(i.height, y + (h - up) * s)))
    ImageDraw.Draw(t).text((12, 8), n, "white", f, stroke_width=2, stroke_fill="black"); S.paste(t, (k % 3 * (w + 10), k // 3 * (h + 10)))
S.save(sys.argv[1], quality=92)
