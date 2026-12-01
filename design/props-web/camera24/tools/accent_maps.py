# accent_maps.py — акцент CB-E (выбор автора 02.12.2026): внешнее декоративное кольцо объектива — оливковая краска.
# Кольцо одето в фото переда (проекция спереди), поэтому перекрашивается сама фото-карта: src/front_* → pack/, pack_low/.
# Что делаем на кольце (16,7…20,45 мм от центра объектива, край 20,45…20,65 мм — на фото кольцо чуть шире отверстия пластины 20,25 мм):
#   цвет   — олива #5f5f40; с фото переносятся только мелкие детали (потёртости, пыль в канавках) верхними частотами,
#            крупные полосы хромового блика из фото не переносятся — у краски их нет;
#   ORM    — металл 0 (краска), шероховатость ~0,55 + мелкие детали фото; AO — как было;
#   нормали — рельеф фото ослаблен вдвое (проточки кольца видны сквозь тонкую краску).
# Износ не добавляется и не убирается: та же карта деталей, что была на хроме (ART-113).
# Запуск: python tools/accent_maps.py <textures/pbr>   (первый запуск кладёт исходники в <pbr>/_pre_accent/ и дальше берёт их оттуда)
import os, sys, shutil
import cv2, numpy as np

PBR = sys.argv[1] if len(sys.argv) > 1 else 'textures/pbr'
WMM, HMM = 95.0, 57.0
LENS = (17.0, 1.4)                       # центр объектива, мм (CAMERA24.front.lens), X вправо, Z вниз от середины
R_IN, R_OUT, R_FEATHER = 16.7, 20.45, 20.65
# цвет краски: палитра — олива #5f5f40 «как видно»; альбедо темнее (#4c4c33): при белом свете страницы #5f5f40 выходил
# хаки (спуск на снимке 145/142/115 против 99/97/74 на принятой картинке CB-E, GEN50)
OLIVE = np.array([0x4c, 0x4c, 0x33], np.float32) / 255.0   # sRGB, порядок RGB
ROUGH = 0.62

pre = os.path.join(PBR, '_pre_accent')
os.makedirs(pre, exist_ok=True)
for f in ('front_albedo.png', 'front_orm.png', 'front_normal.png'):
    if not os.path.exists(os.path.join(pre, f)): shutil.copy2(os.path.join(PBR, 'src', f), os.path.join(pre, f))
for d in ('pack', 'pack_low'):
    os.makedirs(os.path.join(pre, d), exist_ok=True)
    for f in ('front_a.jpg', 'front_orm.jpg', 'front_n.png'):
        if not os.path.exists(os.path.join(pre, d, f)): shutil.copy2(os.path.join(PBR, d, f), os.path.join(pre, d, f))

alb = cv2.imread(os.path.join(pre, 'front_albedo.png')).astype(np.float32) / 255.0   # BGR
orm = cv2.imread(os.path.join(pre, 'front_orm.png')).astype(np.float32) / 255.0      # B = металл, G = шероховатость, R = AO
nrm = cv2.imread(os.path.join(pre, 'front_normal.png')).astype(np.float32) / 255.0   # BGR = (z, y, x)
H, W = alb.shape[:2]; k = W / WMM
cx, cy = (LENS[0] + WMM / 2) * k, (LENS[1] + HMM / 2) * k
yy, xx = np.mgrid[0:H, 0:W]; r = np.hypot(xx - cx, yy - cy) / k

# маска кольца: внутри — резко по внутреннему краю (там стенка-канавка), снаружи — мягко
inner = np.clip((r - (R_IN - 0.08)) / 0.16, 0, 1)
outer = np.clip((R_FEATHER - r) / (R_FEATHER - R_OUT), 0, 1)   # край кольца на фото чуть шире отверстия пластины (20,25 мм)
mask = (inner * outer).astype(np.float32)
m3 = mask[..., None]

# мелкие детали фото (верхние частоты яркости, σ ≈ 0,25 мм) — потёртости и пыль, без крупных бликов хрома
L = alb @ np.array([0.114, 0.587, 0.299], np.float32)
sig = 0.25 * k
detail = L - cv2.GaussianBlur(L, (0, 0), sig)
detail = np.clip(detail / (np.percentile(np.abs(detail[mask > 0.5]), 98) + 1e-6), -1, 1)
dark = np.clip(cv2.GaussianBlur(L, (0, 0), 2 * sig) - L, 0, None)   # пыль в канавках — темнее
paint = OLIVE[::-1][None, None, :] * (1.0 + 0.18 * detail[..., None]) - 0.6 * dark[..., None] * OLIVE[::-1]
# едва заметная неровность покраски (облака ~2 мм, ±3 %)
rs = np.random.RandomState(24)
cloud = cv2.resize(cv2.GaussianBlur(rs.normal(0, 1, (int(HMM / 2), int(WMM / 2))).astype(np.float32), (0, 0), 1.0), (W, H), interpolation=cv2.INTER_CUBIC)
cloud /= np.abs(cloud).max() + 1e-6
paint *= (1.0 + 0.03 * cloud[..., None])
alb2 = alb * (1 - m3) + np.clip(paint, 0, 1) * m3

orm2 = orm.copy()
orm2[..., 0] = orm[..., 0] * (1 - mask)                                               # металл → 0
orm2[..., 1] = orm[..., 1] * (1 - mask) + np.clip(ROUGH - 0.06 * detail, 0.35, 0.8) * mask
n = nrm * 2 - 1; flat = np.zeros_like(n); flat[..., 0] = 1                             # BGR: z — в канале B
n2 = n * (1 - 0.5 * m3) + flat * (0.5 * m3); n2 /= np.linalg.norm(n2, axis=2, keepdims=True)
nrm2 = (n2 + 1) / 2

u8 = lambda a: np.clip(a * 255 + 0.5, 0, 255).astype(np.uint8)
cv2.imwrite(os.path.join(PBR, 'src', 'front_albedo.png'), u8(alb2))
cv2.imwrite(os.path.join(PBR, 'src', 'front_orm.png'), u8(orm2))
cv2.imwrite(os.path.join(PBR, 'src', 'front_normal.png'), u8(nrm2))
for d, ww in (('pack', 2048), ('pack_low', 1024)):
    size = (ww, int(round(ww * H / W)))
    cv2.imwrite(os.path.join(PBR, d, 'front_a.jpg'), cv2.resize(u8(alb2), size, interpolation=cv2.INTER_AREA), [cv2.IMWRITE_JPEG_QUALITY, 94])
    cv2.imwrite(os.path.join(PBR, d, 'front_orm.jpg'), cv2.resize(u8(orm2), size, interpolation=cv2.INTER_AREA), [cv2.IMWRITE_JPEG_QUALITY, 95])
    rn = cv2.resize(n2, size, interpolation=cv2.INTER_AREA); rn /= np.linalg.norm(rn, axis=2, keepdims=True)
    cv2.imwrite(os.path.join(PBR, d, 'front_n.png'), u8((rn + 1) / 2), [cv2.IMWRITE_PNG_COMPRESSION, 9])
# плитка краски (olive_a.jpg) для спуска и края диска: та же фото-плитка металла (tile_orm, канал G — разброс с фото),
# переведённая в разброс тона ±6 %, и облачность покраски ±3 %; бесшовная, как сама плитка
for d in ('pack', 'pack_low'):
    tg = cv2.imread(os.path.join(PBR, d, 'tile_orm.jpg')).astype(np.float32)[..., 1] / 255.0
    z = (tg - tg.mean()) / (tg.std() + 1e-6)
    s_ = tg.shape[0]; cl = cv2.resize(cv2.GaussianBlur(rs.normal(0, 1, (8, 8)).astype(np.float32), (0, 0), 1.0), (s_, s_), interpolation=cv2.INTER_CUBIC)
    cl /= np.abs(cl).max() + 1e-6
    ta = OLIVE[::-1][None, None, :] * (1 + np.clip(0.06 * z, -0.12, 0.12)[..., None] + 0.03 * cl[..., None])
    cv2.imwrite(os.path.join(PBR, d, 'olive_a.jpg'), u8(ta), [cv2.IMWRITE_JPEG_QUALITY, 94])
print('кольцо: пикселей', int((mask > 0.5).sum()), '| размер', W, 'x', H, '| готово')
