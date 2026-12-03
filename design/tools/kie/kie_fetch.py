# Fetch an already paid task that timed out on our side (no new charge). Usage: python kie_fetch.py taskId out.png
import json, os, pathlib, sys, time, urllib.request, winreg
key = os.environ.get("KIE_API_KEY") or winreg.QueryValueEx(winreg.OpenKey(winreg.HKEY_CURRENT_USER, "Environment"), "KIE_API_KEY")[0]


def get(u, h):
    for k in range(30):  # the connection drops now and then
        try:
            return urllib.request.urlopen(urllib.request.Request(u, headers={"User-Agent": "Mozilla/5.0", **h}), timeout=90).read()
        except OSError as e:
            last = type(e).__name__
            time.sleep(6)
    sys.exit("no connection: " + last)


for _ in range(80):
    s = json.loads(get("https://api.kie.ai/api/v1/jobs/recordInfo?taskId=" + sys.argv[1], {"Authorization": "Bearer " + key}))["data"]
    if s["state"] in ("success", "fail"):
        break
    time.sleep(5)
print(s["state"], s.get("failMsg") or "")
if s["state"] == "success":
    pathlib.Path(sys.argv[2]).write_bytes(get(json.loads(s["resultJson"])["resultUrls"][0], {}))
