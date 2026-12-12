"""Мягко осветлить кадр: гамма по яркости, цвет и насыщенность сохраняются.
python lift_mid.py SRC OUT [GAMMA=0.9]"""
import sys, numpy as np
from PIL import Image
src, out = sys.argv[1], sys.argv[2]; g = float(sys.argv[3]) if len(sys.argv) > 3 else 0.9
A = np.asarray(Image.open(src).convert('RGB')).astype(np.float32) / 255
Y = A @ np.float32([0.299, 0.587, 0.114]); Y2 = np.power(np.clip(Y, 1e-4, 1), g)
B = np.clip(A * (Y2 / np.maximum(Y, 1e-4))[..., None], 0, 1)
Image.fromarray((B * 255 + 0.5).astype(np.uint8)).save(out)
