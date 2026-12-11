import json, sys, numpy as np, cv2
from PIL import Image, ImageFilter
S=sys.argv[1]; N='E:/Projects/bunker-media/case_frames/nb3/'; P='E:/Projects/bunker-media/case_frames/PENDING/24/'
J=json.load(open(S+'/faces.json'))
def go(base_path, key, nbfile, out):
    cr,box=J[key]; w,h=cr[2]-cr[0],cr[3]-cr[1]
    base=Image.open(base_path).convert('RGB'); orig=np.array(base.crop(cr)).astype(np.float32)
    nb=np.array(Image.open(N+nbfile).convert('RGB').resize((w,h),Image.LANCZOS)).astype(np.float32)
    outm=np.ones((h,w),np.uint8); bx=[box[0]-cr[0],box[1]-cr[1],box[2]-cr[0],box[3]-cr[1]]
    outm[bx[1]-10:bx[3]+10,bx[0]-10:bx[2]+10]=0
    g1=cv2.cvtColor(orig,cv2.COLOR_RGB2GRAY); g2=cv2.cvtColor(nb,cv2.COLOR_RGB2GRAY)
    W=np.eye(2,3,dtype=np.float32)
    try:
        _,W=cv2.findTransformECC(g1,g2,W,cv2.MOTION_AFFINE,(cv2.TERM_CRITERIA_EPS|cv2.TERM_CRITERIA_COUNT,200,1e-5),outm,5)
    except cv2.error as e: print('ecc fail',e)
    print(key,'warp',np.round(W,3).tolist())
    nb=cv2.warpAffine(nb,W,(w,h),flags=cv2.INTER_LINEAR+cv2.WARP_INVERSE_MAP,borderMode=cv2.BORDER_REFLECT)
    o=outm.astype(bool)
    for c in range(3):
        a,b=nb[...,c][o],orig[...,c][o]; nb[...,c]=(nb[...,c]-a.mean())*(b.std()/max(a.std(),1e-3))+b.mean()
    mk=np.zeros((h,w),np.uint8); mk[bx[1]+4:bx[3]-4,bx[0]+4:bx[2]-4]=255
    al=np.array(Image.fromarray(mk).filter(ImageFilter.GaussianBlur(8))).astype(np.float32)[...,None]/255
    res=orig*(1-al)+nb.clip(0,255)*al
    base.paste(Image.fromarray(res.astype('uint8')),(cr[0],cr[1])); base.save(out)
pass #go(P+'24-03_v2.png','f3','N3-60_f3.jpg',P+'24-03_v3.png')
import os
if os.environ.get('F4'): go(P+'24-04_v2.png','f4',os.environ['F4'],P+'24-04_v3.png')
