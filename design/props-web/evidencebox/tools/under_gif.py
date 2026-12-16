# набросок перехода «стол → под стол → короб в руках»: окно 16:9 едет по высокому кадру NB3 (EB-4); не камера страницы
import sys, math
from PIL import Image, ImageDraw, ImageFont
tall, hold, out = sys.argv[1], sys.argv[2], sys.argv[3]
T = Image.open(tall).convert('RGB'); W = T.width; WH = int(W * 9 / 16); Y1 = T.height - WH; OW, OH = 800, 450; FPS = 20
Hd = Image.open(hold).convert('RGB').resize((OW, OH), Image.LANCZOS); f = ImageFont.truetype('C:/Windows/Fonts/arialbd.ttf', 40); fs = ImageFont.truetype('C:/Windows/Fonts/arial.ttf', 17)
def view(u): y = int(round(Y1 * u)); return T.crop((0, y, W, y + WH)).resize((OW, OH), Image.LANCZOS)
def pill(im, txt, top, a=1.0):
    d = ImageDraw.Draw(im, 'RGBA'); w = int(d.textlength(txt, font=fs)) + 34; x = (OW - w) // 2; y = 6 if top else OH - 36
    d.rounded_rectangle((x, y, x + w, y + 30), radius=15, fill=(18, 16, 14, int(190 * a)), outline=(214, 200, 170, int(150 * a))); d.text((x + 17, y + 5), txt, font=fs, fill=(232, 224, 204, int(255 * a)))
def mark(im, n): d = ImageDraw.Draw(im); d.rectangle((0, 0, 56, 56), fill=(0, 0, 0)); d.text((17, 5), str(n), font=f, fill=(255, 255, 255)); return im
ease = lambda t: (1 - math.cos(math.pi * t)) / 2
def build(n, ms):
    fr = []; mv = max(2, int(round(ms / 1000 * FPS)))
    for i in range(int(1.2 * FPS)): im = view(0); pill(im, '˅  Под стол', False); fr.append(im)
    for i in range(1, mv + 1): fr.append(view(ease(i / mv)))
    for i in range(int(1.6 * FPS)): im = view(1); pill(im, '˄  Стол', True); fr.append(im)
    for i in range(1, mv + 1): fr.append(view(1 - ease(i / mv)))
    for i in range(1, 7): fr.append(Image.blend(view(0), Hd, i / 6))      # короб «в руках» над столом — смесью кадров (набросок)
    for i in range(int(1.8 * FPS)): fr.append(Hd.copy())
    fr = [mark(x, n).quantize(colors=128, method=Image.FASTOCTREE, dither=Image.NONE) for x in fr]
    fr[0].save('%s/under_%d.gif' % (out, n), save_all=True, append_images=fr[1:], duration=int(1000 / FPS), loop=0, optimize=False); return len(fr), mv
print(build(1, 800), build(2, 1100), W, WH, Y1)
# лента кадров хода для проверки глазами
mv = 16; row = [view(ease(i / mv)).resize((400, 225)) for i in range(0, mv + 1, 2)]; sh = Image.new('RGB', (400 * 3, 225 * 3))
for k, im in enumerate(row): sh.paste(im, (400 * (k % 3), 225 * (k // 3)))
sh.save('%s/under_strip.jpg' % out, quality=85)
