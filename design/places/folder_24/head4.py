import cv2, numpy as np, sys
from PIL import Image
S=sys.argv[1]; P=sys.argv[2]
im=cv2.imread(P+'/24-04_v5.png').astype(np.float32); H,W=im.shape[:2]
C=np.array([3390.,1868.]); T=np.array([3514.,1869.]); L=np.array([3404.,1915.])
tri=np.zeros((H,W),np.uint8); cv2.fillPoly(tri,[np.array([C,T,L],np.int32)],1)
inner=cv2.erode(tri,np.ones((3,3),np.uint8))>0
x0,y0,x1,y1=3380,1860,3525,1922
r=im[y0:y1,x0:x1]; m=inner[y0:y1,x0:x1]
lum=r.mean(2); bright=m&(lum>np.percentile(lum[m],40))
wgt=cv2.GaussianBlur(bright.astype(np.float32),(0,0),6); f=cv2.GaussianBlur(r*bright[...,None],(0,0),6)/np.maximum(wgt,1e-6)[...,None]
rng=np.random.default_rng(5); nz=rng.normal(0,1.6,r.shape[:2]).astype(np.float32)
paper=f+nz[...,None]
r2=r.copy(); r2[m]=paper[m]
im[y0:y1,x0:x1]=r2
K=80; flat=cv2.imread(S+'/head3_flat.png').astype(np.float32)
U=np.array([14.,0.17]); V=(L-C)/np.linalg.norm(L-C)*8.6
M=np.array([[U[0]/K,V[0]/K,C[0]],[U[1]/K,V[1]/K,C[1]]],np.float32)
ink=cv2.warpAffine(flat,M,(W,H),flags=cv2.INTER_AREA,borderValue=(255,255,255))
ink=cv2.GaussianBlur(ink,(0,0),0.45)
vis=cv2.GaussianBlur(inner.astype(np.float32),(0,0),0.6)
mult=1-(1-ink/255.)*0.85
im=im*(1-vis[...,None])+im*mult*vis[...,None]
cv2.imwrite(P+'/24-04_v5b.png',np.clip(im,0,255).astype(np.uint8))
cv2.imwrite(S+'/v5b_04corner.png',cv2.resize(np.clip(im[1850:1930,3370:3540],0,255).astype(np.uint8),(680,320),interpolation=cv2.INTER_NEAREST))
