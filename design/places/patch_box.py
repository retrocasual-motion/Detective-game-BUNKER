import sys, numpy as np, cv2
from PIL import Image, ImageFilter
# pbox.py base nb out cx0 cy0 cx1 cy1 bx0 by0 bx1 by1 [feather]
base,nbf,out=sys.argv[1:4]; cr=list(map(int,sys.argv[4:8])); bx=list(map(int,sys.argv[8:12])); fe=float(sys.argv[12]) if len(sys.argv)>12 else 3
B=Image.open(base).convert('RGB'); w,h=cr[2]-cr[0],cr[3]-cr[1]
orig=np.array(B.crop(cr)).astype(np.float32)
nb=np.array(Image.open(nbf).convert('RGB').resize((w,h),Image.LANCZOS)).astype(np.float32)
b=[bx[0]-cr[0],bx[1]-cr[1],bx[2]-cr[0],bx[3]-cr[1]]
om=np.ones((h,w),np.uint8); om[max(0,b[1]-6):b[3]+6,max(0,b[0]-6):b[2]+6]=0
W=np.eye(2,3,dtype=np.float32)
try: _,W=cv2.findTransformECC(cv2.cvtColor(orig,cv2.COLOR_RGB2GRAY),cv2.cvtColor(nb,cv2.COLOR_RGB2GRAY),W,cv2.MOTION_AFFINE,(3,200,1e-5),om,5)
except cv2.error as e: print('ecc fail')
print('warp',np.round(W,3).tolist())
nb=cv2.warpAffine(nb,W,(w,h),flags=cv2.INTER_LINEAR+cv2.WARP_INVERSE_MAP,borderMode=cv2.BORDER_REFLECT)
o=om.astype(bool)
for c in range(3):
    a,r=nb[...,c][o],orig[...,c][o]; nb[...,c]=(nb[...,c]-a.mean())*(r.std()/max(a.std(),1e-3))+r.mean()
mk=np.zeros((h,w),np.uint8); mk[b[1]+2:b[3]-2,b[0]+2:b[2]-2]=255
al=np.array(Image.fromarray(mk).filter(ImageFilter.GaussianBlur(fe))).astype(np.float32)[...,None]/255
res=orig*(1-al)+nb.clip(0,255)*al
B.paste(Image.fromarray(res.astype('uint8')),(cr[0],cr[1])); B.save(out)
