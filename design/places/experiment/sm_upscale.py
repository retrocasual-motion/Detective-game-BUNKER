"""SM-B: апскейл принятых генераций карты SeedVR2 7B (11.12) — для сшивки в высоком разрешении.

Пурпурный ключ верха стен перед апскейлом заливается тоном верха стен (TOP_RGB из sm_stitch): SeedVR2 рисует у
пурпура зелёную кайму на гранях стен. Маску ключа сшивка берёт из исходной генерации, цвет — из апскейла.
Масштаб: ≥ 2×, до ~640 пикс./м (сшивка 300), не больше 3× и 8192 пикс. по длинной стороне.
Вход: sm_lists.json, gen/nb3_sm/<метка>.jpg, sm/post_<ярус>.json (правки рамкой). Выход: gen/nb3_sm_up/<метка>.png, sm/up/post_up_*.png.
Запуск: python design/places/experiment/sm_upscale.py [метка …]   (без меток — все; готовые пропускаются)
"""
import json, math, os, subprocess, sys, time
from pathlib import Path
import numpy as np, cv2

HERE = Path(__file__).resolve().parent
MEDIA = Path("E:/Projects/bunker-media/places/experiment")
GEN, UP, SM = MEDIA / "gen/nb3_sm", MEDIA / "gen/nb3_sm_up", MEDIA / "sm"
SEED = Path("D:/AI/ComfyUI_windows_portable/ComfyUI/custom_nodes/ComfyUI-SeedVR2_VideoUpscaler")
PY = Path("D:/AI/ComfyUI_windows_portable/python_embeded/python.exe")
TOP_RGB = (163.4, 156.1, 141.7)          # = sm_stitch.TOP_RGB
TARGET, FMIN, FMAX, LONG_MAX = 640, 2.0, 3.0, 8192


def magenta_loose(rgb):
    r, g, b = [rgb[..., i].astype(np.int16) for i in range(3)]
    strict = (r - g > 55) & (b - g > 55) & (r > 70) & (b > 70)
    loose = (r - g > 12) & (b - g > 12) & (r - b < 40)
    near = cv2.dilate(strict.astype(np.uint8), np.ones((7, 7), np.uint8)) > 0
    return strict | (loose & near)


MAX_OUT = 16.5e6                         # пикс. на выходе за один проход: больше — не влезает в 32 ГБ и идёт в 10 раз дольше
OV = 96                                  # перекрытие плиток (пикс. входа)


def job(src, dst, density):
    rgb = cv2.imread(str(src))[..., ::-1]
    H, W = rgb.shape[:2]
    f = min(FMAX, max(FMIN, TARGET / density)) if density else 3.0
    f = min(f, LONG_MAX / max(W, H))
    m = magenta_loose(rgb)
    if m.any():                                   # ключ → ровный тон верха стен (без каймы при апскейле)
        m = cv2.dilate(m.astype(np.uint8), np.ones((3, 3), np.uint8)) > 0
        rgb = rgb.copy(); rgb[m] = np.array(TOP_RGB, np.uint8)
    # сетка плиток: каждая ≤ MAX_OUT на выходе
    nx = ny = 1
    while True:
        tw, th = math.ceil((W + (nx - 1) * OV) / nx), math.ceil((H + (ny - 1) * OV) / ny)
        if tw * th * f * f <= MAX_OUT: break
        if tw >= th: nx += 1
        else: ny += 1
    xs = [round(i * (W - tw) / (nx - 1)) if nx > 1 else 0 for i in range(nx)]
    ys = [round(j * (H - th) / (ny - 1)) if ny > 1 else 0 for j in range(ny)]
    tin, tout = UP / "_in" / dst.stem, UP / "_out" / dst.stem
    for d in (tin, tout):
        d.mkdir(parents=True, exist_ok=True)
        for q in d.glob("*.png"): q.unlink()
    for j, y in enumerate(ys):
        for i, x in enumerate(xs):
            cv2.imwrite(str(tin / f"t{j}_{i}.png"), rgb[y:y + th, x:x + tw, ::-1].copy())
    short = int(round(min(tw, th) * f / 16) * 16)
    cmd = [str(PY), "inference_cli.py", str(tin), "--output", str(tout), "--output_format", "png",
           "--resolution", str(short), "--max_resolution", str(LONG_MAX + 64),
           "--dit_model", "seedvr2_ema_7b_fp16.safetensors", "--model_dir", "../../models/SEEDVR2",
           "--color_correction", "lab", "--vae_encode_tiled", "--vae_decode_tiled", "--batch_size", "1",
           "--cache_dit", "--cache_vae"]
    t = time.time()
    r = subprocess.run(cmd, cwd=SEED, capture_output=True, text=True, encoding="utf-8", errors="replace",
                       env={**os.environ, "PYTHONUTF8": "1"})
    OW, OH = round(W * f), round(H * f)
    acc = np.zeros((OH, OW, 3), np.float32); wsum = np.zeros((OH, OW), np.float32)
    ok = True
    for j, y in enumerate(ys):
        for i, x in enumerate(xs):
            q = tout / f"t{j}_{i}.png"
            if not q.exists(): ok = False; continue
            o = cv2.imread(str(q)).astype(np.float32)
            X0, Y0 = round(x * f), round(y * f); X1, Y1 = min(OW, round((x + tw) * f)), min(OH, round((y + th) * f))
            if o.shape[:2] != (Y1 - Y0, X1 - X0):
                o = cv2.resize(o, (X1 - X0, Y1 - Y0), interpolation=cv2.INTER_LANCZOS4)
            ramp = OV * f
            wx = np.ones(X1 - X0, np.float32); wy = np.ones(Y1 - Y0, np.float32)
            r_ = np.clip((np.arange(X1 - X0) + 0.5) / ramp, 0, 1)
            if i > 0: wx = np.minimum(wx, r_)
            if i < nx - 1: wx = np.minimum(wx, r_[::-1])
            r_ = np.clip((np.arange(Y1 - Y0) + 0.5) / ramp, 0, 1)
            if j > 0: wy = np.minimum(wy, r_)
            if j < ny - 1: wy = np.minimum(wy, r_[::-1])
            w2 = wy[:, None] * wx[None, :]
            acc[Y0:Y1, X0:X1] += o * w2[..., None]; wsum[Y0:Y1, X0:X1] += w2
    if ok:
        cv2.imwrite(str(dst), np.clip(acc / np.maximum(wsum, 1e-6)[..., None], 0, 255).astype(np.uint8))
    print(f"{src.name}: {W}x{H} ×{f:.2f} плиток {nx}x{ny} → {OW}x{OH} {time.time() - t:.0f} c {'OK' if ok else 'ОШИБКА'}",
          flush=True)
    if not ok: print(r.stdout[-2000:], r.stderr[-2000:], flush=True)
    return ok


def main(only):
    lists = json.load(open(HERE / "sm_lists.json", encoding="utf-8"))
    meta = json.load(open(SM / "crops.json", encoding="utf-8"))
    jobs = []
    for lv in ("up", "low"):
        for p in lists[lv]:
            n, lab = p.split("=")
            w = cv2.imread(str(GEN / f"{lab}.jpg")).shape[1]
            jobs.append((lab, GEN / f"{lab}.jpg", UP / f"{lab}.png", w / meta[n]["w_m"]))
    for pe in [e for lv in ("up", "low") if (SM / f"post_{lv}.json").exists()
               for e in json.load(open(SM / f"post_{lv}.json", encoding="utf-8"))]:   # 11.12: и правки рамкой RB-*
        s = SM / pe["file"]
        jobs.append((s.stem, s, SM / "up" / (s.stem + ".png"), pe.get("px_per_m", 150) * cv2.imread(str(s)).shape[1] / pe["w"]))
    UP.mkdir(parents=True, exist_ok=True); (SM / "up").mkdir(exist_ok=True)
    for lab, s, d, dens in jobs:
        if only and lab not in only: continue
        if d.exists(): continue
        job(s, d, dens)


if __name__ == "__main__":
    main(set(sys.argv[1:]))
