import cv2, numpy as np
D='E:/Projects/bunker-media/case_frames/nb3/'; S='C:/Users/USER/AppData/Local/Temp/claude/s/841019888230/scratchpad/'
base=cv2.imread(D+'LD-10c.jpg').astype(np.float32)
old=base[330:730,1000:1600].copy()
def lum(a): return a@np.array([.114,.587,.299],np.float32)
rd=lambda n: cv2.resize(cv2.imread(D+n),(600,400),interpolation=cv2.INTER_AREA).astype(np.float32)
s=rd('LE-10c_region.jpg')
paper=np.median(old[300:330,200:330].reshape(-1,3),axis=0); P=lum(paper)
t=np.clip(lum(s)/P,0,1)
def mask(polys,sig):
    k=np.zeros((400,600),np.float32)
    for p in polys: cv2.fillPoly(k,[np.array(p)],1)
    return cv2.GaussianBlur(k,(0,0),sig)
# палец: штриховка легче; графит — цветом бумаги, без лилового
kf=mask([[(125,213),(250,130),(325,103),(350,125),(350,188),(270,218),(190,236),(150,236)]],5)
t2=1-(1-t)*0.62
tex=base[60:460,60:660]; tex=tex/cv2.GaussianBlur(tex,(0,0),12)*paper
finger=np.minimum(old*1.0+0,t2[...,None]*tex)   # не светлее прежнего рисунка
kt=mask([[(415,12),(535,12),(535,92),(415,92)]],4)
tip=t[...,None]*tex
o=old*(1-kf[...,None])+finger*kf[...,None]
o=o*(1-kt[...,None])+tip*kt[...,None]
out=base.copy(); out[330:730,1000:1600]=o
out=np.clip(out,0,255).astype(np.uint8); cv2.imwrite(D+'LE-10_final.jpg',out,[1,96])
c=np.zeros((1740,1300,3),np.uint8); c[:867]=cv2.resize(out,(1300,867),interpolation=cv2.INTER_AREA); c[870:1737]=cv2.resize(out[350:750,1000:1600],(1300,867),interpolation=cv2.INTER_CUBIC); cv2.imwrite(S+'p10.jpg',c)
