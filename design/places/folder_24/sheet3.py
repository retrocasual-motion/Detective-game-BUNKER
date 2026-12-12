import cv2, numpy as np, sys
N='E:/Projects/bunker-media/case_frames/nb3/'; S=sys.argv[1]
im=cv2.imread(N+'N3-66_sheet3.jpg').astype(np.float32); H,W=im.shape[:2]
C0=np.array([906.,914.]); U=np.array([252.,-193.])/9.2; V=np.array([128.,200.])/8.8
P1=C0+0.96*9.2*U; P2=C0+7.0*V; d=(P1-P2)/np.linalg.norm(P1-P2); nrm=np.array([d[1],-d[0]])
if (C0-P2)@nrm>0: nrm=-nrm
yy,xx=np.mgrid[0:H,0:W].astype(np.float32); sn=(xx-P2[0])*nrm[0]+(yy-P2[1])*nrm[1]
hsv=cv2.cvtColor(im.astype(np.uint8),cv2.COLOR_BGR2HSV)
white=((hsv[...,2]>185)&(hsv[...,1]<55))
def poly(p): m=np.zeros((H,W),np.uint8); cv2.fillPoly(m,[np.array(p,np.int32)],1); return m>0
# front cover inner area right of the pocket's left seam
cov=poly([(1240,360),(1410,780),(1556,1150),(1030,1440),(1000,1430),(968,1130),(940,700),(1000,560)])
oldp=poly([(975,1192),(1034,1114),(1211,881),(1260,845),(1412,770),(1556,1150),(1030,1440),(1000,1430)])
oldp_in=cv2.erode(oldp.astype(np.uint8),np.ones((25,25),np.uint8))>0
newp=cov&(sn>-1.5)
fill=newp&~oldp_in
src=oldp_in&~white
w=cv2.GaussianBlur(src.astype(np.float32),(0,0),60); f=cv2.GaussianBlur(im*src[...,None],(0,0),60)/np.maximum(w,1e-6)[...,None]; mc=np.median(im[src],0); lo=w<0.05; f[lo]=(f[lo]*(w[lo]/0.05)[:,None]+mc*(1-w[lo]/0.05)[:,None])
out=im.copy(); a=cv2.GaussianBlur(fill.astype(np.float32),(0,0),1.3)*cov
out=out*(1-a[...,None])+f*a[...,None]
rng=np.random.default_rng(1); noise=cv2.GaussianBlur(rng.normal(0,1.8,(H,W)).astype(np.float32),(0,0),0.7)
out+=(noise*a)[...,None]
# lip of the pocket: light line just on pocket side, soft shadow on paper side
for k,dv in [(0,3.0),(1,4.5),(2,4.0),(3,2.0),(4,0.8)]:
    sel=cov&(np.abs(sn-k)<0.5); out[sel]+=dv
sh=cov&(sn<0)&(sn>-7)&white
out[sh]*=(1-0.13*np.exp(sn[sh]/1.8))[:,None]
cv2.imwrite(S+'/n66_geo.png',np.clip(out,0,255).astype(np.uint8))
np.save(S+"/n66_vis.npy",(white&(sn<-2.5)&(xx>860)&(xx<1300)&(yy>680)&(yy<1200)).astype(np.uint8))
