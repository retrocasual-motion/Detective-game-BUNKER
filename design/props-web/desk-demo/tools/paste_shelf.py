from PIL import Image, ImageFilter
import numpy as np
O = 'C:/Users/USER/AppData/Local/Temp/claude/474608e3ad58a8b5/b2ed686c-d1ce-4917-8abf-38dcaa999841/scratchpad/desk/v3/'
G = 'E:/Projects/bunker-media/probes/3d/desk_demo/'
a = Image.open(G + 'gen63/TG9_on_b.png').convert('RGB'); b = Image.open(G + 'gen64/TG10_day.png').convert('RGB'); W, H = a.size
DX = int(0.0375 * W); X0 = int(0.853 * W); Y1 = int(0.3215 * H)                       # участок полки в новом кадре и сдвиг до принятого места
A = np.asarray(a).astype(np.float32); B = np.asarray(b).astype(np.float32)
ys = slice(int(0.25 * H), int(0.31 * H))
ms = B[ys, int(0.855 * W):int(0.862 * W)].reshape(-1, 3).mean(0); md = A[ys, int(0.8925 * W):int(0.8995 * W)].reshape(-1, 3).mean(0)
gain = md / ms; print('wall src', ms.round(1), 'dst', md.round(1), 'gain', gain.round(3))
src = np.clip(B[0:Y1, X0:W - DX] * gain, 0, 255)
m = np.zeros((H, W), np.float32); m[0:int(0.25 * H), X0 + DX + 70:W] = 1; m[0:int(0.305 * H), X0 + DX + 70:int(0.95 * W)] = 1   # лежащие папки на картотеке не берём: их не просили
m = np.asarray(Image.fromarray((m * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(28))).astype(np.float32) / 255
m[:, W - 80:] = np.maximum(m[:, W - 80:], m[:, W - 81:W - 80])                      # у правого края кадра размытие не должно возвращать старое
m[Y1:, :] = 0
out = A.copy(); reg = out[0:Y1, X0 + DX:W]; mm = m[0:Y1, X0 + DX:W, None]; out[0:Y1, X0 + DX:W] = reg * (1 - mm) + src * mm
im = Image.fromarray(out.round().astype(np.uint8)); im.save(G + 'gen64/TG10_day_final.png')
t = im.copy(); t.thumbnail((1400, 1400)); t.save(O + 'tg10f.jpg', quality=85)
box = (int(W * 0.8), 0, W, int(H * 0.45)); im.crop(box).resize((1100, 1105)).save(O + 'tg10f_shelf.jpg', quality=90)
