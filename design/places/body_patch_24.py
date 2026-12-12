import json, sys, numpy as np
from PIL import Image, ImageFilter
N='E:/Projects/bunker-media/case_frames/nb3/'
J=json.load(open(sys.argv[1]))
def paste(base, job, nbfile, boxsel=None, diffmask=False, feather=10):
    src,cr,boxes=J[job]; w,h=cr[2]-cr[0],cr[3]-cr[1]
    nb=np.array(Image.open(N+nbfile).convert('RGB').resize((w,h),Image.LANCZOS)).astype(float)
    orig=np.array(base.crop(cr)).astype(float)
    m=np.zeros((h,w),bool)
    for b in boxes: m[b[1]-cr[1]-8:b[3]-cr[1]+8, b[0]-cr[0]-8:b[2]-cr[0]+8]=True
    for c in range(3):
        a,o=nb[...,c][~m],orig[...,c][~m]; nb[...,c]=(nb[...,c]-a.mean())*(o.std()/max(a.std(),1e-3))+o.mean()
    sel=[boxes[i] for i in boxsel] if boxsel is not None else boxes
    mk=np.zeros((h,w),np.uint8)
    for b in sel: mk[b[1]-cr[1]+2:b[3]-cr[1]-2, b[0]-cr[0]+2:b[2]-cr[0]-2]=255
    if diffmask:
        # only pixels where the object is: NB differs from local floor; also replace the old object pixels
        d=np.abs(nb-orig).mean(2); obj=(d>30).astype(np.uint8)*255
        obj=Image.fromarray(obj).filter(ImageFilter.MinFilter(3)).filter(ImageFilter.MaxFilter(13)).filter(ImageFilter.GaussianBlur(3))
        mk=(np.array(obj).astype(float)*(mk/255.0)).astype(np.uint8)
        al=np.array(Image.fromarray(mk)).astype(float)[...,None]/255
    else:
        al=np.array(Image.fromarray(mk).filter(ImageFilter.GaussianBlur(feather/2))).astype(float)[...,None]/255
    res=orig*(1-al)+nb.clip(0,255)*al
    base.paste(Image.fromarray(res.astype('uint8')),(cr[0],cr[1])); return base
P=sys.argv[2]
b=Image.open(N+'N3-49_24-03.jpg').convert('RGB')
b=paste(b,'c49k','N3-54_c49k.jpg'); b=paste(b,'c49g','N3-55_c49g.jpg',diffmask=True); b.save(P+'/24-03_v2.png')
b=Image.open(N+'N3-52_24-04.jpg').convert('RGB')
b=paste(b,'c52s','N3-56_c52s.jpg',boxsel=[0]); b=paste(b,'c52s','N3-56_c52s.jpg',boxsel=[1],diffmask=True); b.save(P+'/24-04_v2.png')
print('ok')
