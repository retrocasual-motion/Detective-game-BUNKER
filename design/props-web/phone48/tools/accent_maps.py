# accent_maps.py — расцветка PG-B (выбор автора 02.12.2026): спинка и бока телефона — тёмно-синий металлик.
# «Цвет для Габриэля, мужской» — только у телефона; в вещах и одежде персонажа не повторяется (S6-C отвергнут).
# Перекрашиваются фото-карты пластика: back_* (крышка, без накладки камеры) и side_* (рамка между швами).
# Перед, обод, полоса и кнопки под экраном, боковые кнопки, накладка камеры — без изменений.
#   цвет   — тёмно-синий: тон фото (узор точек, засаленность, мягкая тень) сохраняется отношением яркости к средней;
#            светлые пыль и потёртости остаются серыми (не синеют);
#   ORM    — металл 0,15 с мелкой «искрой» (металлик-лак: блик синеет), шероховатость — как на фото, AO — как было;
#   нормали — без изменений (узор точек, потёртости).
# Износ не добавляется и не убирается (ART-113).
# Запуск: python tools/accent_maps.py <textures/pbr>  (исходники — в <pbr>/_pre_accent/, первый запуск их туда копирует)
import os, sys, shutil
import cv2, numpy as np

PBR = sys.argv[1] if len(sys.argv) > 1 else 'textures/pbr'
NAVY = np.array([0x09, 0x0e, 0x1d], np.float32) / 255.0   # sRGB, RGB: в тени почти чёрный, на свету синий (#1a2440 выходил королевским синим, #10182e — автор: «более тёмный оттенок»)
METAL, FLAKE = 0.15, 0.18

pre = os.path.join(PBR, '_pre_accent')
files = [('src', f) for f in ('back_albedo.png', 'back_orm.png')] + \
        [(d, f) for d in ('pack', 'pack_low') for f in ('back_a.jpg', 'back_orm.jpg', 'side_a.jpg', 'side_orm.jpg')]
for d, f in files:
    os.makedirs(os.path.join(pre, d), exist_ok=True)
    if not os.path.exists(os.path.join(pre, d, f)): shutil.copy2(os.path.join(PBR, d, f), os.path.join(pre, d, f))

to_lin = lambda a: np.where(a <= 0.04045, a / 12.92, ((a + 0.055) / 1.055) ** 2.4)
to_srgb = lambda a: np.where(a <= 0.0031308, a * 12.92, 1.055 * np.clip(a, 0, None) ** (1 / 2.4) - 0.055)
u8 = lambda a: np.clip(a * 255 + 0.5, 0, 255).astype(np.uint8)
navy_lin = to_lin(NAVY[::-1])                                  # BGR, линейный

def recolor(alb, orm, plastic, seed):
    """alb, orm — BGR float 0…1 (orm: B = металл, G = шероховатость, R = AO); plastic — 0…1, где красить."""
    L = to_lin(alb) @ np.array([0.0722, 0.7152, 0.2126], np.float32)
    ref = np.median(L[plastic > 0.5]) + 1e-6
    ratio = np.clip(L / ref, 0, 4)
    keep = np.clip((ratio - 2.0) / 3.0, 0, 1)                   # светлая пыль и потёртости — остаются серыми
    new = to_srgb(navy_lin[None, None, :] * np.minimum(ratio, 2.0)[..., None])
    out_a = alb * (1 - plastic[..., None]) + (new * (1 - keep[..., None]) + alb * keep[..., None]) * plastic[..., None]
    rs = np.random.RandomState(seed)
    flake = np.clip(rs.normal(0, 1, L.shape).astype(np.float32), 0, 3) / 3          # искра металлика
    out_o = orm.copy()
    out_o[..., 0] = orm[..., 0] * (1 - plastic) + np.clip(METAL + FLAKE * flake, 0, 1) * (1 - keep) * plastic
    return out_a, out_o

def plastic_mask(orm):
    metal = (orm[..., 0] > 0.5).astype(np.uint8)
    metal = cv2.dilate(metal, np.ones((5, 5), np.uint8))       # накладка камеры и её кромка остаются как были
    return cv2.GaussianBlur(1.0 - metal.astype(np.float32), (0, 0), 1.0)

# спинка: src (полный размер) → pack, pack_low
alb = cv2.imread(os.path.join(pre, 'src', 'back_albedo.png')).astype(np.float32) / 255
orm = cv2.imread(os.path.join(pre, 'src', 'back_orm.png')).astype(np.float32) / 255
H, W = alb.shape[:2]
a2, o2 = recolor(alb, orm, plastic_mask(orm), 48)
cv2.imwrite(os.path.join(PBR, 'src', 'back_albedo.png'), u8(a2)); cv2.imwrite(os.path.join(PBR, 'src', 'back_orm.png'), u8(o2))
for d, hh in (('pack', 2048), ('pack_low', 1024)):
    size = (int(round(hh * W / H)), hh)
    cv2.imwrite(os.path.join(PBR, d, 'back_a.jpg'), cv2.resize(u8(a2), size, interpolation=cv2.INTER_AREA), [cv2.IMWRITE_JPEG_QUALITY, 94])
    cv2.imwrite(os.path.join(PBR, d, 'back_orm.jpg'), cv2.resize(u8(o2), size, interpolation=cv2.INTER_AREA), [cv2.IMWRITE_JPEG_QUALITY, 95])

# рамка (полоса по периметру): исходника крупнее нет — каждый набор отдельно
for d in ('pack', 'pack_low'):
    sa = cv2.imread(os.path.join(pre, d, 'side_a.jpg')).astype(np.float32) / 255
    so = cv2.imread(os.path.join(pre, d, 'side_orm.jpg')).astype(np.float32) / 255
    a3, o3 = recolor(sa, so, np.ones(sa.shape[:2], np.float32), 49)
    cv2.imwrite(os.path.join(PBR, d, 'side_a.jpg'), u8(a3), [cv2.IMWRITE_JPEG_QUALITY, 95])
    cv2.imwrite(os.path.join(PBR, d, 'side_orm.jpg'), u8(o3), [cv2.IMWRITE_JPEG_QUALITY, 95])
print('спинка', W, 'x', H, '| рамка — pack, pack_low | готово')
