from PIL import Image, ImageDraw
import sys, math
src, out, prev = sys.argv[1:4]
im = Image.open(src).convert("RGB"); W, H = im.size
cx, cy, s, a = 1570, 680, 3.4, math.radians(12)
P = [(-7,14),(-13,8),(-14,-6),(-6,-15),(8,-14),(14,-4),(12,9),(7,14),
     (24,22),(50,14),(70,0),(88,-8),(95,-4),(91,6),(72,13),(54,27),(26,40),
     (24,70),(22,88),(34,128),(44,166),(47,180),(37,185),(32,170),(22,133),(6,102),
     (0,98),(-6,101),(-14,134),(-12,172),(-14,185),(-25,184),(-26,170),(-28,130),(-25,92),
     (-27,86),(-34,93),(-39,80),(-36,48),(-24,22)]
R = lambda x,y: (x*math.cos(a) - y*math.sin(a), x*math.sin(a) + y*math.cos(a))
pts = [(cx + s*X, cy + s*Y) for X, Y in (R(x,y) for x,y in P)]
d = ImageDraw.Draw(im)
d.line(pts + [pts[0]], fill=(112,110,104), width=15, joint="curve")
im.save(out, quality=95)
im.resize((W//2, H//2)).save(prev, quality=88)
