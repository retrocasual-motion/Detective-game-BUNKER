# The lettering of the carpentry workshop on Gabriel's T-shirt: three drafts (GL1-GL3), one faded colour, cracked by washing. White mask on black, 2400x1600.
import math, sys
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont
W, H = 2400, 1600; OUT = "E:/Projects/bunker-media/references/characters/gabriel/letters_v1/"
F = lambda n, s: ImageFont.truetype("C:/Windows/Fonts/" + n, s)

def line(im, t, f, y, gap=0):
    d = ImageDraw.Draw(im); w = sum(d.textlength(c, f) + gap for c in t) - gap; x = W / 2 - w / 2
    for c in t: d.text((x, y), c, 255, f, anchor="lm"); x += d.textlength(c, f) + gap

def arc(im, t, f, cy, r, gap=0):                       # letters stand on an arch with the centre (W/2, cy)
    d = ImageDraw.Draw(im); w = [d.textlength(c, f) + gap for c in t]; a = -sum(w) / 2 / r; k = 700
    for c, v in zip(t, w):
        m = a + v / 2 / r; g = Image.new("L", (k, k)); ImageDraw.Draw(g).text((k / 2, k / 2), c, 255, f, anchor="ms")
        g = g.rotate(-math.degrees(m), Image.BICUBIC); x, y = W / 2 + r * math.sin(m), cy - r * math.cos(m); im.paste(255, (round(x - k / 2), round(y - k / 2)), g); a += v / r

def saw(im, x, y, s):                                  # a hand saw, seen from the side
    p = [(0, 0), (900, 60), (900, 130)] + [q for i in range(30) for q in ((900 - i * 30 - 15, 160), (900 - i * 30 - 30, 135))] + [(0, 190)]
    d = ImageDraw.Draw(im); T = lambda L: [(x + a * s, y + b * s) for a, b in L]
    d.polygon(T(p), fill=255); d.polygon(T([(-250, -20), (-60, -40), (10, -10), (10, 200), (-40, 235), (-230, 240), (-275, 190), (-235, 110)]), fill=255)
    d.ellipse(T([(-190, 45), (-60, 165)])[0] + T([(-190, 45), (-60, 165)])[1], fill=0)
    for q in ((-25, 30), (-25, 170)): d.ellipse((x + (q[0] - 12) * s, y + (q[1] - 12) * s, x + (q[0] + 12) * s, y + (q[1] + 12) * s), fill=0)

def plane(im, x, y, s):                                # a hand plane
    d = ImageDraw.Draw(im); T = lambda L: [(x + a * s, y + b * s) for a, b in L]
    d.polygon(T([(-420, 60), (-400, 0), (-120, -10), (-60, -60), (120, -20), (400, 0), (430, 70), (430, 100), (-420, 100)]), fill=255)
    d.polygon(T([(150, -10), (170, -130), (235, -190), (300, -170), (290, -120), (255, -100), (270, 0)]), fill=255); d.ellipse((x - 340 * s, y - 120 * s, x - 240 * s, y - 25 * s), fill=255); d.rectangle((x - 310 * s, y - 40 * s, x - 270 * s, y + 5 * s), fill=255)
    d.polygon(T([(-40, -50), (20, -190), (60, -180), (30, -40)]), fill=255)


def worn(im, seed):
    n = lambda s: (lambda a: (a - a.mean()) / a.std())(cv2.GaussianBlur(np.random.default_rng(seed + s).normal(0, 1, (H, W)).astype(np.float32), (0, 0), s))
    a = np.float32(im) / 255; g = np.random.default_rng(seed).normal(0, 1, (H, W)).astype(np.float32); v = cv2.GaussianBlur(g, (0, 0), 2, sigmaY=14); h = cv2.GaussianBlur(g[::-1], (0, 0), 14, sigmaY=2)
    cr = np.maximum(v / v.std(), h / h.std()) + n(90) * .5; a *= np.clip((2.1 - cr) / .25, 0, 1) * np.clip(.82 + .1 * n(60) + .06 * n(4), 0, 1)
    return Image.fromarray(np.uint8(np.clip(cv2.GaussianBlur(a, (0, 0), 1.2), 0, 1) * 255))

def draft(k):
    im = Image.new("L", (W, H))
    if k == 1: arc(im, "RIDGEWAY", F("georgiab.ttf", 285), 2600, 2080, 16); saw(im, 1000, 760, .95); line(im, "CABINET SHOP", F("georgiab.ttf", 165), 1130, 14)
    if k == 2: line(im, "Duncan & Sons", F("segoescb.ttf", 270), 560); plane(im, 1200, 900, .75); line(im, "CUSTOM WOODWORK", F("impact.ttf", 130), 1110, 12)
    if k == 3:
        d = ImageDraw.Draw(im); d.rectangle((420, 380, 1980, 1200), outline=255, width=26); d.rectangle((462, 422, 1938, 1158), outline=255, width=8)
        line(im, "MILL CREEK", F("impact.ttf", 250), 610, 8); line(im, "CARPENTRY", F("impact.ttf", 250), 860, 8); line(im, "doors  ·  tables  ·  repairs", F("georgiab.ttf", 110), 1060)
    return im

if __name__ == "__main__":
    import os; os.makedirs(OUT, exist_ok=True); L = []
    for k in (1, 2, 3): m = worn(draft(k), k * 10); m.save(OUT + f"GL{k}.png"); L.append(m.resize((800, 533)))
    s = Image.new("L", (2400, 533)); [s.paste(m, (i * 800, 0)) for i, m in enumerate(L)]; s.save(".preview/gabriel_letters/_f.png")
