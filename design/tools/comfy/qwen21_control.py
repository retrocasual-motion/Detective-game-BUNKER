"""Локальная генерация плиток карты: Qwen-Image 2.1 + Fun ControlNet Union (ComfyUI на этом компьютере, бесплатно).

Зачем (автор 08.12): облачный генератор по картинке-опоре сдвигает стены, рисует закрытые двери и перспективу.
Контроль-сеть получает карту высоты из Blender (design/blender/experiment_room_controls.py → controls.py) и держит
каждую стену, проём и вещь на своём месте; вид и материалы — из текста задания и референсов.

  python qwen21_control.py <job.json>
job.json: {"outDir": "...", "server": "http://127.0.0.1:8188",
           "jobs": [{"label", "prompt", "negative", "control": "<карта>.png", "refs": ["опора.png", "образец.jpg"],
                     "strength": 0.9, "end": 1.0, "mp": 2.0, "steps": 25, "seed": 1, "ref_res": 1024}]}
refs пустой — чистый text-to-image под контролем; с refs — режим правки (первый ref задаёт размер кадра).
ComfyUI: D:/AI/ComfyUI_windows_portable (run_nvidia_gpu.bat), модели — в его models/.
"""
import json, sys, time, uuid, pathlib, urllib.request, urllib.parse, shutil
from PIL import Image

COMFY = pathlib.Path("D:/AI/ComfyUI_windows_portable/ComfyUI")
INPUT = COMFY / "input" / "bunker"


def post(server, path, data):
    req = urllib.request.Request(server + path, data=json.dumps(data).encode(), headers={"Content-Type": "application/json"})
    return json.load(urllib.request.urlopen(req))


def get(server, path):
    return json.load(urllib.request.urlopen(server + path))


def stage(p, size=None):
    """Картинку — в input/ ComfyUI (он читает только оттуда); size — привести к размеру кадра (контроль = кадр)."""
    INPUT.mkdir(parents=True, exist_ok=True)
    p = pathlib.Path(p)
    name = f"{uuid.uuid4().hex[:8]}_{p.stem.encode('ascii', 'ignore').decode() or 'img'}.png"
    im = Image.open(p).convert("RGB")
    if size: im = im.resize(size, Image.LANCZOS)
    im.save(INPUT / name)
    return f"bunker/{name}"


def frame_size(control, mp):
    w, h = Image.open(control).size
    k = (mp * 1e6 / (w * h)) ** 0.5
    return int(round(w * k / 32) * 32), int(round(h * k / 32) * 32)


def graph(j, ctl_name, ref_names, W, H):
    g = {
        "unet": {"class_type": "UNETLoader", "inputs": {"unet_name": "qwen_image_2.1_int8_convrot.safetensors", "weight_dtype": "default"}},
        "clip": {"class_type": "CLIPLoader", "inputs": {"clip_name": "qwen3vl_8b_int8_convrot.safetensors", "type": "qwen_image", "device": "default"}},
        "vae": {"class_type": "VAELoader", "inputs": {"vae_name": "qwen_image_2.1_vae_bf16.safetensors"}},
        "patch": {"class_type": "ModelPatchLoader", "inputs": {"name": "qwen_image_2.1_fun_controlnet_union_int8_convrot.safetensors"}},
        "ctl": {"class_type": "LoadImage", "inputs": {"image": ctl_name}},
        "cn": {"class_type": "ZImageFunControlnet", "inputs": {"model": ["unet", 0], "model_patch": ["patch", 0], "vae": ["vae", 0],
                                                              "strength": j.get("strength", 0.9), "image": ["ctl", 0],
                                                              "start_percent": 0.0, "end_percent": j.get("end", 1.0)}},
        "enc": {"class_type": "TextEncodeQwenImage21", "inputs": {"clip": ["clip", 0], "prompt": j["prompt"],
                                                                 "negative_prompt": j.get("negative", ""), "vae": ["vae", 0],
                                                                 "resolution": j.get("ref_res", 1024)}},
        "lat": {"class_type": "EmptyLatentImage", "inputs": {"width": W, "height": H, "batch_size": 1}},
        "ks": {"class_type": "KSampler", "inputs": {"model": ["cn", 0], "positive": ["enc", 0], "negative": ["enc", 1],
                                                    "latent_image": ["lat", 0], "seed": j.get("seed", 1), "steps": j.get("steps", 25),
                                                    "cfg": j.get("cfg", 1.0), "sampler_name": "euler", "scheduler": "simple", "denoise": 1.0}},
        "dec": {"class_type": "VAEDecode", "inputs": {"samples": ["ks", 0], "vae": ["vae", 0]}},
        "save": {"class_type": "SaveImage", "inputs": {"images": ["dec", 0], "filename_prefix": "bunker/q21"}},
    }
    for i, r in enumerate(ref_names, 1):
        g[f"ref{i}"] = {"class_type": "LoadImage", "inputs": {"image": r}}
        g["enc"]["inputs"][f"images.image_{i}"] = [f"ref{i}", 0]
    return g


def run(job_path):
    J = json.load(open(job_path, encoding="utf-8"))
    server = J.get("server", "http://127.0.0.1:8188")
    out = pathlib.Path(J["outDir"]); out.mkdir(parents=True, exist_ok=True)
    for j in J["jobs"]:
        W, H = frame_size(j["control"], j.get("mp", 2.0))
        ctl = stage(j["control"], (W, H))
        refs = [stage(r, (W, H) if i == 0 and j.get("ref1_frame", True) else None) for i, r in enumerate(j.get("refs", []))]
        g = graph(j, ctl, refs, W, H)
        if refs: g["enc"]["inputs"]["resolution"] = 0          # первый ref уже размером кадра — без пересчёта (иначе правка сдвигается)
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
                    src = COMFY / "output" / im.get("subfolder", "") / im["filename"]
                    dst = out / f"{j['label']}.png"; shutil.copy(src, dst)
                    print(j["label"], "ok", f"{time.time() - t0:.0f} s", W, H, dst); break
            time.sleep(2)


if __name__ == "__main__":
    run(sys.argv[1])
