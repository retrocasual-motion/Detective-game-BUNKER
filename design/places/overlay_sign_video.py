"""Наложение знака на ролик у чистой стены (VT-C).
Знак переносится разницей «кадр со знаком − чистый кадр», а не картинкой поверх:
шум и зерно видео остаются под краской.
usage: python overlay_sign_video.py CLEAN.mp4 SIGN_STILL.png BASE_STILL.png OUT.mp4 FFMPEG
"""
import sys, subprocess, numpy as np, cv2

clean, sign, base, out, ff = sys.argv[1:6]
cap = cv2.VideoCapture(clean)
W, H, fps = int(cap.get(3)), int(cap.get(4)), cap.get(5)
s = cv2.resize(cv2.imread(sign), (W, H), interpolation=cv2.INTER_AREA).astype(np.float32)
b = cv2.resize(cv2.imread(base), (W, H), interpolation=cv2.INTER_AREA).astype(np.float32)
d = s - b
m = (np.abs(d).mean(2) > 3).astype(np.uint8)
m = cv2.GaussianBlur(cv2.dilate(m, np.ones((3, 3))).astype(np.float32), (0, 0), 1.0)[..., None]
delta = d * m
p = subprocess.Popen([ff, '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'bgr24',
                      '-s', f'{W}x{H}', '-r', str(fps), '-i', '-', '-i', clean,
                      '-map', '0:v', '-map', '1:a?', '-c:v', 'libx264', '-crf', '14',
                      '-pix_fmt', 'yuv420p', '-c:a', 'copy', out], stdin=subprocess.PIPE)
while True:
    ok, f = cap.read()
    if not ok:
        break
    p.stdin.write(np.clip(f.astype(np.float32) + delta, 0, 255).astype(np.uint8).tobytes())
p.stdin.close(); p.wait()
print('ok', out)
