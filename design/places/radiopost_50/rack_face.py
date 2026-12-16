"""50-1: панель приёмника из 3D (ART-119) вместо нарисованной генератором: шкала со стрелкой у «гражд.», экран 28.10, табличка, наклейка.
1) ракурс — по углам приёмника на снимке; 2) рендер модуля radiopost50.js в этом ракурсе (Playwright, прозрачный фон);
3) точная посадка по четырём углам лица; 4) свет — с самого снимка (низкие частоты), экран и лампочки — своим светом.
python rack_face.py <кадр 4272> <выход> <папка пробы 3D>"""
import sys, io, json, threading, functools, http.server, numpy as np, cv2
from PIL import Image
SRC, OUT, WEB = sys.argv[1:4]
a = np.asarray(Image.open(SRC).convert("RGB")).astype(np.float32); IH, IW = a.shape[:2]; k = IW / 2496
px = lambda x, y: ((340 + x / 5) * k, (700 + y / 5) * k)                       # координаты сняты с вырезки ×5 кадра 2496
W, H, D = .478, .390, .290
OBJ = np.float32([(-W/2, H/2, D/2), (W/2, H/2, D/2), (W/2, -H/2, D/2), (-W/2, -H/2, D/2)])
IMG = np.float32([px(436, 236), px(1462, 128), px(1518, 1062), px(518, 1274)])
f = 17 / 23.6 * IW; K = np.float32([[f, 0, IW / 2], [0, f, IH / 2], [0, 0, 1]])
H0 = cv2.getPerspectiveTransform(OBJ[:, :2].copy(), IMG); B = np.linalg.inv(K) @ H0; B /= np.sqrt(np.linalg.norm(B[:, 0]) * np.linalg.norm(B[:, 1])); B *= np.sign(B[2, 2])
U, _, Vt = np.linalg.svd(np.column_stack([B[:, 0], B[:, 1], np.cross(B[:, 0], B[:, 1])])); R = U @ Vt; t = B[:, 2] - R @ np.array([0, 0, D / 2])    # поза из гомографии лица, объектив 17 мм
proj = (K @ (R @ OBJ.T + t[:, None])).T; proj = proj[:, :2] / proj[:, 2:]; print("углы, отклонение px:", (proj - IMG).round(1).tolist())
SS = 4; x0, y0 = np.floor(IMG.min(0)).astype(int) - 30; x1, y1 = np.ceil(IMG.max(0)).astype(int) + 30; w, h = int(x1 - x0), int(y1 - y0)
F = np.diag([1, -1, -1.]); V = np.eye(4); V[:3, :3] = F @ R; V[:3, 3] = F @ t.ravel()      # OpenCV → three (вид: камера смотрит в −Z)
n_, f_ = .05, 20; P = np.zeros((4, 4)); P[0, 0] = 2 * f / w; P[1, 1] = 2 * f / h; P[0, 2] = 1 - 2 * (IW / 2 - x0) / w; P[1, 2] = 2 * (IH / 2 - y0) / h - 1
P[2, 2] = -(f_ + n_) / (f_ - n_); P[2, 3] = -2 * f_ * n_ / (f_ - n_); P[3, 2] = -1
HTML = """<!doctype html><script type="importmap">{"imports":{"three":"https://cdn.jsdelivr.net/npm/three@0.170.0/build/three.module.js"}}</script><canvas id="c"></canvas><script type="module">
import * as THREE from 'three'; import { buildRadiopost50 } from './radiopost50.js';
const J=%s, c=document.getElementById('c'), g=new THREE.WebGLRenderer({canvas:c,antialias:true,alpha:true,preserveDrawingBuffer:true}); g.setPixelRatio(1); g.setSize(J.w,J.h,false); g.setClearColor(0,0); g.toneMapping=THREE.NoToneMapping;
const s=new THREE.Scene(), cam=new THREE.PerspectiveCamera(); cam.matrixAutoUpdate=false; cam.matrixWorldInverse.set(...J.V); cam.matrixWorld.copy(cam.matrixWorldInverse).invert(); cam.matrixWorldAutoUpdate=false; cam.projectionMatrix.set(...J.P); cam.projectionMatrixInverse.copy(cam.projectionMatrix).invert();
const m=new THREE.PMREMGenerator(g), e=new THREE.Scene(); e.add(new THREE.Mesh(new THREE.SphereGeometry(5,24,16),new THREE.MeshBasicMaterial({color:new THREE.Color(.22,.22,.22),side:THREE.BackSide})));
const pl=new THREE.Mesh(new THREE.PlaneGeometry(1.5,1.5),new THREE.MeshBasicMaterial({color:new THREE.Color(16,16.6,17.5),side:THREE.DoubleSide})); pl.position.set(-1.9,1.9,1.5); pl.lookAt(0,0,0); e.add(pl); s.environment=m.fromScene(e,.02).texture; s.environmentIntensity=.9;
const d=new THREE.DirectionalLight(0xffffff,1.6); d.position.set(-1.2,.9,1.6); s.add(d);
const u=buildRadiopost50(THREE,{mapSet:'full',anisotropy:16,lowPower:false}); s.add(u); const U=u.userData; U.setEnv(null,null);
const q=U.screenCanvas,x=q.getContext('2d'),w=q.width,h=q.height,G='#7cff8a',F='"Lucida Console",Consolas,monospace'; x.fillStyle='#0a140c'; x.fillRect(0,0,w,h); x.fillStyle=G; x.textBaseline='top'; x.font=`700 ${h*.27}px ${F}`; x.fillText('28.10 11:06:20',w*.035,h*.07);
x.font=`700 ${h*.15}px ${F}`; x.textAlign='right'; x.fillText('1 ■  2 ■',w*.965,h*.11); x.textAlign='left'; x.strokeStyle='#2f6a3a'; x.lineWidth=3; x.strokeRect(w*.035,h*.5,w*.93,h*.3); x.fillStyle=G; let r=7; for(let i=0;i<90;i++){r=(r*16807)%%2147483647; const v=.1+.8*Math.pow((r%%1000)/1000,3); x.fillRect(w*(.04+.0101*i),h*(.65-.14*v),4,h*.28*v);} x.fillStyle='#fff'; x.fillRect(w*.955,h*.48,4,h*.34); U.screenChanged();
await U.ready; U.setSignal && U.setSignal(.35); for(let i=0;i<40;i++){g.render(s,cam); await new Promise(a=>setTimeout(a,60));} window.__ok=1;
</script>""" % json.dumps({"w": w * SS, "h": h * SS, "V": V.ravel().tolist(), "P": P.ravel().tolist()})
class Q(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *z): pass
    def do_GET(self):
        if self.path.startswith("/__r.html"): b = HTML.encode(); self.send_response(200); self.send_header("Content-Type", "text/html; charset=utf-8"); self.end_headers(); self.wfile.write(b)
        else: super().do_GET()
srv = http.server.ThreadingHTTPServer(("127.0.0.1", 0), functools.partial(Q, directory=WEB)); threading.Thread(target=srv.serve_forever, daemon=True).start()
from playwright.sync_api import sync_playwright
import base64
with sync_playwright() as p:
    b = p.chromium.launch(args=["--use-angle=d3d11", "--enable-gpu", "--ignore-gpu-blocklist"]); g = b.new_page(); g.on("pageerror", lambda e: print("ошибка:", e)); g.on("console", lambda m: m.type == "error" and print(m.text))
    g.goto(f"http://127.0.0.1:{srv.server_port}/__r.html"); g.wait_for_function("window.__ok", timeout=60000)
    ren = np.asarray(Image.open(io.BytesIO(base64.b64decode(g.evaluate("document.getElementById('c').toDataURL('image/png')").split(",")[1])))).astype(np.float32); b.close()
srv.shutdown()
# посадка: спроецированные углы → углы на снимке
M = cv2.getPerspectiveTransform(np.float32((proj - (x0, y0)) * SS), np.float32((IMG - (x0, y0)) * SS)); ren = cv2.warpPerspective(ren, M, (w * SS, h * SS), flags=cv2.INTER_LINEAR)
Image.fromarray(ren.astype(np.uint8)).save(OUT.rsplit(".", 1)[0] + "_render.png")
lin = lambda v: (np.clip(v, 0, 255) / 255) ** 2.2; srgb = lambda v: np.clip(v, 0, 1) ** (1 / 2.2) * 255
low = lambda v: cv2.resize(v, (w, h), interpolation=cv2.INTER_AREA)
R3 = low(lin(ren[..., :3])); ph = lin(a[y0:y1, x0:x1])
q = np.float32([(-W/2 + .005, H/2 - .004, D/2), (W/2 - .005, H/2 - .004, D/2), (W/2 - .005, -H/2 + .004, D/2), (-W/2 + .005, -H/2 + .004, D/2)])
HM = H0; quad = cv2.perspectiveTransform(q[None, :, :2], HM)[0] - (x0, y0)
m = np.zeros((h * SS, w * SS), np.float32); cv2.fillConvexPoly(m, np.int32(quad * SS), 1.); m = low(m); m = cv2.GaussianBlur(m, (0, 0), .6)
def rect(X0, X1, Y0, Y1):
    z = np.zeros((h * SS, w * SS), np.float32); c = cv2.perspectiveTransform(np.float32([[(X0, Y1), (X1, Y1), (X1, Y0), (X0, Y0)]]) / 1000, HM)[0] - (x0, y0); cv2.fillConvexPoly(z, np.int32(c * SS), 1.); return low(z)
yR = 195 - 200 - 4 - 32; yP = -195 + 55
scr = rect(-197, -43, yR - 22, yR + 22); lamp = cv2.GaussianBlur(((lambda q: q)(rect(161.5, 170.5, yP + 14.5, yP + 23.5))), (0, 0), 1.6); lit = np.maximum(scr, lamp)
paint = m * (1 - np.clip(sum((rect(-215, 215, 115, 190), rect(-100, -8, 10, 105), rect(60, 130, yP - 30, yP + 30), rect(135, 195, yR - 30, yR + 30), rect(-20, 105, yR - 20, yR + 32), rect(-222, -154, 2, 25), lit)), 0, 1))   # ровная краска: по ней снимается свет
bl = lambda v: cv2.GaussianBlur(v, (0, 0), 38); gain = np.dstack([bl(ph[..., c] * paint) / np.maximum(bl(R3[..., c] * paint), 1e-5) for c in range(3)]); print("свет, множитель:", gain[m > .9].mean(0).round(3).tolist())
white = rect(-209, 95, 130, 180) > .9; res = R3 * gain
kw = np.median(ph[white], 0) / np.maximum(np.median(R3[white], 0), 1e-5); print("шкала: снимок / рендер", kw.round(2).tolist())
WS = np.clip(rect(-210, 210, 121, 186) + rect(63, 127, yP - 22, yP + 26), 0, 1)[..., None]; res = res * (1 - WS) + R3 * kw * WS                   # стёкла подсвечены: яркость шкалы — как на снимке
es = R3 * (np.percentile(ph[scr > .9][:, 1], 97) / max(np.percentile(R3[scr > .9][:, 1], 97), 1e-5)); res = res * (1 - lit[..., None]) + es * lit[..., None]
res = cv2.GaussianBlur(srgb(res), (0, 0), .55); rng = np.random.default_rng(50); g1 = rng.normal(0, 1, (h, w, 1)) * 2.2 + rng.normal(0, 1, (h, w, 3)) * 1.1
out = a.copy(); out[y0:y1, x0:x1] = a[y0:y1, x0:x1] * (1 - m[..., None]) + (res + cv2.GaussianBlur(g1.astype(np.float32), (0, 0), .6)) * m[..., None]
Image.fromarray(np.clip(out, 0, 255).round().astype(np.uint8)).save(OUT)
