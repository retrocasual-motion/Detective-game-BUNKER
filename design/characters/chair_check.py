# The same chair in every roll: the accepted medium frames cropped at one place, with the empty plate first.
import sys
from PIL import Image, ImageDraw, ImageFont
Image.MAX_IMAGE_PIXELS = None
C = "E:/Projects/bunker-media/references/"; f = ImageFont.truetype("arialbd.ttf", 26)
V = [("Адам", "adam/interview_m_v1/AD_IS_M_1_c_1080"), ("Эмма", "emma/interview_m_v1/EM_IS_M_2_c_1080"), ("Дэн", "dan/interview_m_v1/DN_IS_M_1_c_1080"),
     ("Кейт", "kate/interview_m_v1/KT_IS_M_v2_1080"), ("Лея", "lea/interview_m_v2/LE_IS_M_v4_1080"), ("Мика", "mika/interview_m_v1/MK_IS_M_v2_1080"), ("Ник", "nik/interview_m_v1/NK_IS_M_v4_1080")]
def plate(y): return Image.open(C + "locations/interview_set/v1/IS_wide_empty_1.png").convert("RGB").crop((1074, y, 1074 + 3378, y + 1900)).resize((1920, 1080), 3)
I = [("Пустая комната", plate(200))] + [(n, Image.open(C + "characters/" + p + ".png").convert("RGB")) for n, p in V]
S = Image.new("RGB", (4 * 608, 2 * 688), "white")
for k, (n, i) in enumerate(I):
    t = i.crop((560, 0, 1360, 1080)).resize((600, 810), 3).crop((0, 130, 600, 810)); d = ImageDraw.Draw(t)
    d.text((12, 8), n, fill="white", font=f, stroke_width=3, stroke_fill=(40, 40, 46)); S.paste(t, (k % 4 * 608, k // 4 * 688))
S.save(sys.argv[1], quality=92)
