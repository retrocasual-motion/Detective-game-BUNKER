import sys; sys.path.insert(0,'E:/Projects/Detective-game-BUNKER/.claude/worktrees/docs-tech-5b3f12/design/tools/doc_aging')
import cv2,numpy as np
from assemble import normal_map
K=float(sys.argv[1]); IND=float(sys.argv[2]); tag=sys.argv[3]
def rd(p): return cv2.imread(p,cv2.IMREAD_UNCHANGED)
def fill(x,m):
    hole=m>0; k=(~hole).astype(np.float32); out=x.copy(); done=~hole
    for sg in (3,8,20,60):
        den=cv2.GaussianBlur(k,(0,0),sg)
        if x.ndim==3: f=cv2.GaussianBlur(x*k[...,None],(0,0),sg)/np.maximum(den,1e-4)[...,None]
        else: f=cv2.GaussianBlur(x*k,(0,0),sg)/np.maximum(den,1e-4)
        new=(den>0.05)&~done; out[new]=f[new]; done|=new
    return out
c1=rd('c1.png').astype(np.float32)/255; H,W=c1.shape[:2]
nb=cv2.resize(rd('nb3_W2c.jpg'),(W,H),interpolation=cv2.INTER_AREA).astype(np.float32)/255
g1=cv2.cvtColor(c1,cv2.COLOR_BGR2GRAY); gn=cv2.cvtColor(nb,cv2.COLOR_BGR2GRAY)
# paper-only fill: mask = our ink OR NB3's ink (NB3 letters sit slightly off)
near=cv2.dilate((g1<0.85).astype(np.uint8),np.ones((25,25),np.uint8))>0
m=cv2.dilate(((g1<0.85)|((gn<0.75)&near)).astype(np.uint8),np.ones((7,7),np.uint8))
p1=fill(c1,m); pn=fill(nb,m)
# restore NB3 fine paper grain inside holes: take grain from our paper (same TL-154 family) to avoid flat patches
grain=c1/np.maximum(p1,1e-3)            # our ink + our grain relative to our paper
ink=np.clip(grain,0,1)
pn_hp=pn  # NB3 paper with wear, smooth inside holes
img=np.clip(pn*ink,0,1)
# library wear layer
Wl=rd('lw_with.png').astype(np.float32)/255; Nl=rd('lw_none.png').astype(np.float32)/255
tm=cv2.imread('tmask.png',0)
wear=fill(np.clip(Wl/np.maximum(Nl,1e-3),0.3,1.3),tm)
img=np.clip(img*wear**K,0,1)
# relief
Hw=rd('lw_with_height.png').astype(np.float32)/65535*2-1; Hn=rd('lw_none_height.png').astype(np.float32)/65535*2-1
dh=cv2.GaussianBlur(fill(Hw-Hn,tm),(0,0),2.0)
cole=rd('cur_cole.png'); mil=rd('cur_miller.png')
hm=((cv2.cvtColor(cole,cv2.COLOR_BGR2GRAY)<200)|(cv2.cvtColor(mil,cv2.COLOR_BGR2GRAY)<200)).astype(np.uint8)
hm=cv2.GaussianBlur(cv2.dilate(hm,np.ones((7,7),np.uint8)).astype(np.float32),(0,0),2)
indent=np.minimum(Hn-cv2.GaussianBlur(Hn,(0,0),8),0)*hm
Ln=cv2.cvtColor(pn,cv2.COLOR_BGR2GRAY); Ln/=np.median(Ln)
wave=(cv2.GaussianBlur(Ln,(0,0),12)-cv2.GaussianBlur(Ln,(0,0),150))*3.0
gN=cv2.cvtColor(Nl,cv2.COLOR_BGR2GRAY)
def zone(p): 
    z=(cv2.cvtColor(rd(p),cv2.COLOR_BGR2GRAY)<200).astype(np.uint8); return cv2.dilate(z,np.ones((15,15),np.uint8))>0
zc=zone('cur_cole.png'); zm=zone('cur_miller.png')
hz=(zc|zm).astype(np.uint8)
dens=np.clip(1-gN/np.maximum(fill(gN,cv2.dilate(hz,np.ones((9,9),np.uint8))),1e-3),0,1)*(zc|zm)
dens=cv2.erode(dens,np.ones((3,3),np.uint8))
DC=float(sys.argv[4]) if len(sys.argv)>4 else 0.35
groove=cv2.GaussianBlur(dens,(0,0),0.9)*(DC*zc+0.05*zm)
h=Hn+wave+dh*K-groove*IND
n=normal_map(h,6.0)
Ld=np.array([-0.55,-0.55,0.63],np.float32); Ld/=np.linalg.norm(Ld)
shade=np.clip(n@Ld,0,1)/Ld[2]
cv2.imwrite(f'{tag}.png',(img*255+.5).astype(np.uint8))
cv2.imwrite(f'{tag}_lit.png',(np.clip(img*shade[...,None],0,1)*255+.5).astype(np.uint8))
cv2.imwrite(f'{tag}_height.png',(np.clip(0.5+h*0.5,0,1)*65535).astype(np.uint16))
cv2.imwrite(f'{tag}_normal.png',cv2.cvtColor(((n*0.5+0.5)*255+.5).astype(np.uint8),cv2.COLOR_RGB2BGR))
t1=g1<120/255; t2=cv2.cvtColor(img,cv2.COLOR_BGR2GRAY)<120/255
print(tag,'extra ink',int((t2&~cv2.dilate(t1.astype(np.uint8),np.ones((3,3),np.uint8)).astype(bool)).sum()))
