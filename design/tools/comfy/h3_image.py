"""Локальная генерация и правка картинок: MiniMax H3-Image в ComfyUI (D:/AI, бесплатно). Автор 08.12: «хочу Минимакс» —
лучшая открытая модель правки (Artificial Analysis, выше Nano Banana Pro). Лицензия: не для ЕС/США/Великобритании/Кореи;
автор в Steam продавать не будет.

  python h3_image.py <job.json>
job.json: {"outDir": "...", "server": "http://127.0.0.1:8188",
           "jobs": [{"label", "prompt", "refs": ["картинка 1.png", ...], "mp": 6, "seed": 1, "steps": 6}]}
В тексте картинки — <Picture 1>, <Picture 2>, … по порядку refs. Без refs — генерация с нуля.
Размер кадра — по пропорции первой картинки (или "aspect": [w, h]) и mp мегапикселей, кратно 32.
Схема — как шаблон ComfyUI image_minimax_h3_image_edit (6 шагов, cfg 1, euler/simple, негатив = обнулённый позитив).
"""
import json, sys, time, uuid, pathlib, urllib.request, shutil
from PIL import Image

COMFY = next(p for p in (pathlib.Path("D:/AI/Models/ComfyUI_windows_portable/ComfyUI"), pathlib.Path("D:/AI/ComfyUI_windows_portable/ComfyUI")) if p.exists())
INPUT = COMFY / "input" / "bunker"


def post(server, path, data):
    req = urllib.request.Request(server + path, data=json.dumps(data).encode(), headers={"Content-Type": "application/json"})
    return json.load(urllib.request.urlopen(req))


def get(server, path):
    return json.load(urllib.request.urlopen(server + path))


def stage(p):
    INPUT.mkdir(parents=True, exist_ok=True)
    p = pathlib.Path(p)
    name = f"{uuid.uuid4().hex[:8]}_{p.stem.encode('ascii', 'ignore').decode() or 'img'}.png"
    Image.open(p).convert("RGB").save(INPUT / name)
    return f"bunker/{name}"


def frame(j):
    w, h = j.get("aspect") or Image.open(j["refs"][0]).size
    k = (j.get("mp", 6) * 1e6 / (w * h)) ** 0.5
    return int(round(w * k / 32) * 32), int(round(h * k / 32) * 32)


def graph(j, refs, W, H):
    g = {
        "unet": {"class_type": "UNETLoader", "inputs": {"unet_name": "minimax_h3_image_pruned_int8_convrot.safetensors", "weight_dtype": "default"}},
        "clip": {"class_type": "CLIPLoader", "inputs": {"clip_name": "qwen3vl_32b_minimax_h3_int8_convrot.safetensors", "type": "minimax", "device": "default"}},
        "vae": {"class_type": "VAELoader", "inputs": {"vae_name": "minimax_h3_image_vae_fp16.safetensors"}},
        "enc": {"class_type": "MiniMaxH3ImageConditioning", "inputs": {"clip": ["clip", 0], "vae": ["vae", 0], "prompt": j["prompt"],
                                                                      "width": W, "height": H}},
        "neg": {"class_type": "ConditioningZeroOut", "inputs": {"conditioning": ["enc", 0]}},
        "ks": {"class_type": "KSampler", "inputs": {"model": ["unet", 0], "positive": ["enc", 0], "negative": ["neg", 0],
                                                    "latent_image": ["enc", 1], "seed": j.get("seed", 1), "steps": j.get("steps", 6),
                                                    "cfg": 1.0, "sampler_name": "euler", "scheduler": "simple", "denoise": 1.0}},
        "dec": {"class_type": "VAEDecode", "inputs": {"samples": ["ks", 0], "vae": ["vae", 0]}},
        "save": {"class_type": "SaveImage", "inputs": {"images": ["dec", 0], "filename_prefix": "bunker/h3"}},
    }
    for i, r in enumerate(refs, 1):
        g[f"ref{i}"] = {"class_type": "LoadImage", "inputs": {"image": r}}
        g["enc"]["inputs"][f"images.image_{i}"] = [f"ref{i}", 0]
    return g


def run(job_path):
    J = json.load(open(job_path, encoding="utf-8"))
    server = J.get("server", "http://127.0.0.1:8188")
    out = pathlib.Path(J["outDir"]); out.mkdir(parents=True, exist_ok=True)
    for j in J["jobs"]:
        W, H = frame(j)
        g = graph(j, [stage(r) for r in j.get("refs", [])], W, H)
        t0 = time.time()
        pid = post(server, "/prompt", {"prompt": g, "client_id": "bunker"})["prompt_id"]
        while True:
            h = get(server, f"/history/{pid}")
            if pid in h:
                st = h[pid].get("status", {})
                if st.get("status_str") == "error":
                    print(j["label"], "ERROR", json.dumps(st.get("messages", [])[-1:], ensure_ascii=False)[:800]); break
                imgs = [im for o in h[pid]["outputs"].values() for im in o.get("images", [])]
                if imgs:
                    im = imgs[0]
                    dst = out / f"{j['label']}.png"
                    shutil.copy(COMFY / "output" / im.get("subfolder", "") / im["filename"], dst)
                    print(j["label"], "ok", f"{time.time() - t0:.0f} s", W, H, dst, flush=True); break
            time.sleep(2)


if __name__ == "__main__":
    run(sys.argv[1])
