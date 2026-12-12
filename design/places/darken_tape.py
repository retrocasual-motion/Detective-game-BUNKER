"""Притушить ленту по маске разметки: python darken_tape.py <кадр> <src> <out> dx dy k"""
import sys, numpy as np
from PIL import Image, ImageDraw, ImageFilter
from scipy import ndimage as nd
sys.path.insert(0, '.')
from outline_pose_3d import project, outline
cid, src, out = sys.argv[1:4]; dx, dy, k = float(sys.argv[4]), float(sys.argv[5]), float(sys.argv[6])
im = Image.open(src).convert("RGB"); W, H = im.size
p = [(x + dx, y + dy) for x, y in project(cid, outline, W, H)]
m = Image.new("L", (W, H), 0); ImageDraw.Draw(m).line(p + [p[0]], fill=255, width=44, joint="curve")
m = np.asarray(m.filter(ImageFilter.GaussianBlur(4))).astype(np.float32) / 255
a = np.asarray(im).astype(np.float32) / 255
floor = np.stack([nd.median_filter(a[..., c], 61) for c in range(3)], -1)
L = a.mean(2); Lf = floor.mean(2)
tape = np.clip((L - Lf - 0.03) / 0.06, 0, 1) * m          # только то, что светлее пола, внутри маски
o = a * (1 - tape[..., None]) + (Lf[..., None] + (a - Lf[..., None]) * k) * tape[..., None]
Image.fromarray(np.clip(o * 255, 0, 255).astype(np.uint8)).save(out, quality=95)
