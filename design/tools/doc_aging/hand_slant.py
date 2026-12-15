"""Наклон рукописи NB3 влево по словам: у каждого слова свой угол (k0 ± разброс), мелкие части (точки, «т», точки «ё»)
— к строке, на линии которой стоят. Почерк Кейт: сдвиг 0,52, разброс 0,03 (автор 11.12).

python -P -E hand_slant.py SRC OUT K0 x0,y0,x1,y1 CUT1,CUT2,... JITTER [alpha]
"""
import sys, numpy as np
from PIL import Image, ImageFilter
from scipy import ndimage as nd
src, out, k0, jit = sys.argv[1], sys.argv[2], float(sys.argv[3]), float(sys.argv[6])
box = tuple(int(v) for v in sys.argv[4].split(','))
cuts = [int(v) for v in sys.argv[5].split(',') if v]   # y boundaries between lines
rng = np.random.default_rng(11)
im = Image.open(src).convert('L').crop(box)
a = np.asarray(im).astype(float)
bg = np.asarray(im.filter(ImageFilter.GaussianBlur(40))).astype(float)
ink = np.clip((bg - a - 12) / 110.0, 0, 1)
H, W = ink.shape
lab, n = nd.label(nd.binary_dilation(ink > 0.08, iterations=2))
coms = nd.center_of_mass(ink > 0.08, lab, range(1, n+1))
areas = nd.sum(ink > 0.08, lab, range(1, n+1))
bounds = [0] + cuts + [H]
# baseline per line: 85% mass row
bases=[]
for i in range(len(bounds)-1):
    prof = ink[bounds[i]:bounds[i+1]].sum(1); hi = np.where(prof > prof.max()*0.5)[0]; bases.append(bounds[i] + int(hi[-1]))
# words per line: gaps > 28 px in columns of that line
def words(li):
    cols = (ink[bounds[li]:bounds[li+1]] > 0.3).sum(0) > 0
    segs=[]; x=0
    while x < W:
        if cols[x]:
            x0=x; gap=0
            while x < W and gap < 28:
                gap = 0 if cols[x] else gap+1; x+=1
            segs.append([x0, x-gap, k0 + rng.normal(0, jit)])
        x+=1
    return segs
W_ = [words(i) for i in range(len(bounds)-1)]
outa = np.zeros_like(ink)
for ci,(cy,cx) in enumerate(coms):
    li = max(i for i in range(len(bounds)-1) if cy >= bounds[i])
    if areas[ci] < 400:
        below = [j for j in range(len(bases)) if bases[j] + 25 >= cy]
        if below: li = min(below, key=lambda j: bases[j] - cy)
    k = k0
    for x0,x1,kk in W_[li]:
        if x0-5 <= cx <= x1+5: k = kk; break
    m = (lab == ci+1) * ink
    hb = bases[li]
    # dst(x,y) = src(x + k*(hb-y), y): tops (y<hb) move LEFT for k>0
    img = Image.fromarray((m*255).astype(np.uint8))
    t = img.transform(img.size, Image.AFFINE, (1, -k, k*hb, 0, 1, 0), resample=Image.BICUBIC)
    outa = np.maximum(outa, np.asarray(t).astype(float)/255)
if len(sys.argv) > 7 and sys.argv[7] == 'alpha':      # прозрачная вырезка: альфа = чернила, цвет кладёт сборка
    rgba = np.zeros((H, W, 4), np.uint8); rgba[..., :3] = (0x33, 0x33, 0x8c); rgba[..., 3] = (outa*255).astype(np.uint8)
    Image.fromarray(rgba, 'RGBA').save(out); sys.exit()
col = np.array([0x33,0x33,0x8c], float)
rgb = (1-outa[...,None])*250 + outa[...,None]*col
Image.fromarray(rgb.astype(np.uint8)).save(out)
