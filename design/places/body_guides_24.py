"""Разметка для кадров Дэна 24-03, 24-04 (тело Адама, 13.10): серый рендер v3 без старого бруса-тела + поза контура 22-08
(outline_pose_from_22_08.WORLD), папка слева от тела (вид 24-03), очки в 0,5 м от головы, пятно у головы, стойка с поручнем.
24-03: точка ниже по маршу (ступень ~14, 2,45 м), иначе голова под камерой и не входит в кадр (60°).
python body_guides_24.py <render 24-03> <render 24-04> <out dir>"""
import numpy as np, sys
from PIL import Image, ImageDraw
sys.path.insert(0, '.')
import outline_pose_3d as op
from outline_pose_from_22_08 import WORLD
CAM03 = dict(pos=[9.6, 17.15, 2.45], tgt=[7.95, 18.75, 0.3])
w = np.array(WORLD); head = w[[2, 3, 4, 5], :2].mean(0); feet = w[[11, 12, 13, 23, 24, 25, 26, 27], :2].mean(0)
ax = (feet - head) / np.linalg.norm(feet - head); side = np.array([ax[1], -ax[0]])
if side[1] > 0: side = -side                       # к маршу (юг) — слева от тела на 24-03
torso = head + ax * 0.55
def rect(c, u, a, b):
    v = np.array([-u[1], u[0]]); return [np.array([*(c + u * x + v * y), 0.0]) for x, y in ((-a, -b), (a, -b), (a, b), (-a, b))]
folder = rect(torso + side * 0.55, ax, 0.16, 0.12)
glasses = rect(head + side * 0.5 + ax * 0.05, side, 0.07, 0.025)
def guide(cid, src, out):
    im = Image.open(src).convert('RGB'); W, H = im.size; d = ImageDraw.Draw(im)
    P = lambda pts: op.project(cid, pts, W, H)
    d.polygon(P(op.stain), fill=(95, 30, 26))
    d.polygon(P([np.array([p[0], p[1], 0.0]) for p in WORLD]), fill=(60, 62, 68), outline=(30, 30, 34))
    hp = P([np.array([*head, 0.1])])[0]; r = abs(P([np.array([*(head + side * 0.11), 0.1])])[0][0] - hp[0]) + 6
    d.ellipse((hp[0] - r, hp[1] - r * 0.8, hp[0] + r, hp[1] + r * 0.8), fill=(154, 127, 106))
    d.polygon(P(folder), fill=(47, 79, 138)); d.polygon(P(glasses), fill=(25, 25, 25))
    d.line(P(op.post), fill=(107, 111, 72), width=7); d.polygon(P(op.plate), fill=(90, 90, 90))
    im.save(out, quality=95)
if __name__ == "__main__":
    r3, r4, o = sys.argv[1:4]
    op.cams['24-03'].update(CAM03); guide('24-03', r3, o + '/G_24-03.jpg')
    op.cams['24-04'] = dict(op.cams['24-04']); guide('24-04', r4, o + '/G_24-04.jpg')
    print('head', head.round(2), 'feet', feet.round(2), 'folder', np.array(folder)[:, :2].mean(0).round(2), 'glasses', np.array(glasses)[:, :2].mean(0).round(2))
