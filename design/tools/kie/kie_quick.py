# Quick cheap try-outs on kie.ai (text only): z-image 0.8 cr, seedream 4.5 - 6.5 cr, nano-banana-2 1K - 8 cr. For choosing a look; final pictures - kie_batch.ps1.
# Usage: python kie_quick.py job.json   job: {"outDir", "aspect", "jobs": [{"label", "model": "z-image"|"seedream"|"nb2"|"nbpro" (2K, 18 cr)|"seedream-edit" (4K, 6.5 cr), "prompt", "ref": "optional local image or list, nb2, nbpro and seedream-edit only", "aspect": "optional, overrides spec aspect"}]}
# The key is read from KIE_API_KEY (process or Windows user variable) and is never printed.
import json, os, pathlib, sys, time, urllib.request, winreg
from concurrent.futures import ThreadPoolExecutor

API = "https://api.kie.ai/api/v1"
M = {"z-image": ("z-image", {}, .8), "seedream": ("seedream/4.5-text-to-image", {"quality": "basic", "nsfw_checker": False}, 6.5),
     "nb2": ("nano-banana-2", {"resolution": "1K", "output_format": "png"}, 8),
     "nbpro": ("nano-banana-pro", {"resolution": "2K", "output_format": "png"}, 18),
     "seedream-edit": ("seedream/4.5-edit", {"quality": "high", "nsfw_checker": False}, 6.5)}
key = os.environ.get("KIE_API_KEY")
if not key:
    with winreg.OpenKey(winreg.HKEY_CURRENT_USER, "Environment") as k:
        key = winreg.QueryValueEx(k, "KIE_API_KEY")[0]
H = {"Authorization": "Bearer " + key, "Content-Type": "application/json", "User-Agent": "Mozilla/5.0"}


def call(path, body=None):
    r = urllib.request.Request(API + path, json.dumps(body).encode() if body else None, H)
    for k in range(5):  # reading is repeated after a broken connection; a paid launch is not (it could be charged twice)
        try:
            return json.load(urllib.request.urlopen(r, timeout=60))
        except OSError:
            if body or k == 4:
                raise
            time.sleep(5)


def refs(j):
    r = j.get("ref") or []
    return [r] if isinstance(r, str) else r


def upload(path):
    p, b, n = pathlib.Path(path), b"kiequickboundary", bytes([13, 10])
    def part(name, val, fn=""):
        return b"--" + b + n + f'Content-Disposition: form-data; name="{name}"{fn}'.encode() + n + n + val + n
    body = part("uploadPath", b"bunker-refs") + part("fileName", p.name.encode()) + part("file", p.read_bytes(), f'; filename="{p.name}"') + b"--" + b + b"--" + n
    r = urllib.request.Request("https://kieai.redpandaai.co/api/file-stream-upload", body, {**H, "Content-Type": "multipart/form-data; boundary=" + b.decode()})
    return json.load(urllib.request.urlopen(r, timeout=120))["data"]["downloadUrl"]


def run(j):
    try:
        return go(j)
    except Exception as e:   # не только OSError: обрыв при скачивании (IncompleteRead) ронял всю пачку после оплаты
        return f"{j['label']}: network {type(e).__name__} {e}"


def go(j):
    model, extra, _ = M[j["model"]]
    if j.get("ref"):
        extra = {**extra, "image_urls" if "seedream" in model else "image_input": [urls[p] for p in refs(j)]}
    r = call("/jobs/createTask", {"model": model, "input": {"prompt": j["prompt"], "aspect_ratio": j.get("aspect", spec.get("aspect", "3:4")), **extra}})
    if r.get("code") != 200:
        return f"{j['label']}: {r.get('code')} {r.get('msg')}"
    t = r["data"]["taskId"]
    # 09.12: обрыв SSL при опросе потерял два оплаченных задания без taskId — номер пишем сразу после запуска
    with open(out / "_kie_log.jsonl", "a", encoding="utf-8") as f:
        f.write(json.dumps({"label": j["label"], "taskId": t, "state": "created"}, ensure_ascii=False) + chr(10))
    for _ in range(120):
        time.sleep(4)
        s = call(f"/jobs/recordInfo?taskId={t}")["data"]
        if s["state"] == "fail":
            return f"{j['label']}: fail {s.get('failMsg')}"
        if s["state"] == "success":
            url = json.loads(s["resultJson"])["resultUrls"][0]
            q = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
            # задание уже оплачено: скачивание повторяем, а при неудаче пишем taskId и адрес, чтобы забрать вручную
            for k in range(5):
                try:
                    (out / (j["label"] + ".png")).write_bytes(urllib.request.urlopen(q, timeout=120).read()); break
                except Exception:
                    if k == 4:
                        with open(out / "_kie_log.jsonl", "a", encoding="utf-8") as f:
                            f.write(json.dumps({**j, "taskId": t, "url": url, "download": "failed"}, ensure_ascii=False) + "\n")
                        raise
                    time.sleep(5)
            with open(out / "_kie_log.jsonl", "a", encoding="utf-8") as f:
                f.write(json.dumps({**j, "taskId": t, "credits": s.get("creditsConsumed")}, ensure_ascii=False) + "\n")
            return f"{j['label']}: ok {s.get('creditsConsumed')}"
    return f"{j['label']}: timeout {t}"


spec = json.loads(pathlib.Path(sys.argv[1]).read_text(encoding="utf-8"))
out = pathlib.Path(spec["outDir"])
out.mkdir(parents=True, exist_ok=True)
bal = call("/chat/credit")["data"]
print("jobs", len(spec["jobs"]), "cost", round(sum(M[j["model"]][2] for j in spec["jobs"]), 1), "balance", bal)
urls = {p: upload(p) for p in {p for j in spec["jobs"] for p in refs(j)}}
with ThreadPoolExecutor(8) as ex:
    for m in ex.map(run, spec["jobs"]):
        print(m, flush=True)
print("balance", call("/chat/credit")["data"])
