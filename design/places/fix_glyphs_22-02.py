# SeedVR2 рисует на делениях угольника и отверстиях полосы псевдобуквы — эти места берём из исходника (Lanczos)
import numpy as np, cv2
from PIL import Image
src=Image.open('E:/Projects/bunker-media/case_frames/nb3/N3-4c_22-02_nosheet.png').convert('RGB')
up=Image.open('E:/Projects/bunker-media/case_frames/upscale/UPA_22-02_nosheet_seedvr2_7b.png').convert('RGB')
W,H=4272,2848
def fit(im):
    s=W/im.size[0]; v=im.resize((W,round(im.size[1]*s)),Image.LANCZOS); t=(v.size[1]-H)//2; return np.asarray(v.crop((0,t,W,t+H))).astype(np.float32),t
u,t=fit(up)
k=W/2528; sl=np.asarray(src.resize((W,round(1696*k)),Image.LANCZOS)).astype(np.float32)
tt=(sl.shape[0]-H)//2; sl=sl[tt:tt+H]
m=np.zeros((H,W),np.uint8)
lines=[[(1488,1083),(1689,1204),(1576,1302)],[(1397,787),(1497,894),(1459,953)]]
for L in lines:
    P=np.array([(x*k,y*k-tt) for x,y in L],np.int32); cv2.polylines(m,[P],False,255,int(34*k))
m=cv2.GaussianBlur(m.astype(np.float32)/255,(0,0),6)[...,None]
# зерно, чтобы место не было мыльным
g=np.random.default_rng(22).normal(0,2.2,(H,W,1)).astype(np.float32)
o=u*(1-m)+(sl+g)*m
Image.fromarray(np.clip(o,0,255).astype(np.uint8)).save('E:/Projects/bunker-media/case_frames/PENDING/22/22-02_4K_nosheet.png')
v=Image.fromarray(np.clip(o,0,255).astype(np.uint8))
v.crop((int(1100*k),int(1000*k),int(1800*k),int(1450*k))).save('u_floor.png'); v.crop((int(1000*k),int(450*k),int(1700*k),int(1000*k))).save('u_break.png')
v.save('E:/Projects/Detective-game-BUNKER/.preview/nb3/22-02_PENDING_4K_nosheet.jpg',quality=92)
v.crop((int(1000*k),int(450*k),int(1800*k),int(1450*k))).save('E:/Projects/Detective-game-BUNKER/.preview/nb3/22-02_4K_center_100.png')
