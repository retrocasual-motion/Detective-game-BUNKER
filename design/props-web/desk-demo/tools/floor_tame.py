# floor_tame.py <цвет.jpg> <шероховатость.jpg> <выход цвет> <выход шероховатость> [порог=9] [остаток=0.22]
# Приглушить на фактуре пола белёсые следы (точки, мазки, светлые царапины): там, где точка заметно светлее своего окружения,
# её отличие от окружения сжимается до «остатка». Рисунок досок, щели, тёмные сучки и общая потёртость не меняются. Узоров не добавляет.
import sys, numpy as np, cv2
a, r, oa, orr = sys.argv[1:5]; thr = float(sys.argv[5]) if len(sys.argv) > 5 else 9.0; keep = float(sys.argv[6]) if len(sys.argv) > 6 else 0.22
img = cv2.imread(a).astype(np.float32); L = img.max(axis=2)
med = np.stack([cv2.medianBlur(img[..., i].astype(np.uint8), 41).astype(np.float32) for i in range(3)], axis=2); med = cv2.GaussianBlur(med, (0, 0), 6); mL = med.max(axis=2)
m = np.clip((L - mL - thr) / (thr * 1.2), 0, 1); m = cv2.GaussianBlur(cv2.dilate(m, np.ones((3, 3), np.uint8)), (0, 0), 1.2); m = np.clip(m * 1.6, 0, 1)[..., None]
out = img * (1 - m) + (med + (img - med) * keep) * m; cv2.imwrite(oa, np.clip(out, 0, 255).astype(np.uint8), [cv2.IMWRITE_JPEG_QUALITY, 93])
R = cv2.imread(r).astype(np.float32); mr = cv2.GaussianBlur(cv2.medianBlur(R.astype(np.uint8), 41).astype(np.float32), (0, 0), 6)
if R.shape[:2] != m.shape[:2]: m = cv2.resize(m[..., 0], (R.shape[1], R.shape[0]))[..., None]
cv2.imwrite(orr, np.clip(R * (1 - m) + (mr + (R - mr) * keep) * m, 0, 255).astype(np.uint8), [cv2.IMWRITE_JPEG_QUALITY, 93])
print('доля тронутых точек %.2f %%' % (100 * float((m > 0.3).mean())), 'средний цвет до', img.mean(axis=(0, 1)).round(1), 'после', out.mean(axis=(0, 1)).round(1))
