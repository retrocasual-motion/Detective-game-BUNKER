import cv2, numpy as np, sys
S=sys.argv[1]; N='E:/Projects/bunker-media/case_frames/nb3/'; K=60
flat=cv2.imread(S+'/form70_flat.png').astype(np.float32)
base=cv2.imread(N+'N3-69_open3.jpg').astype(np.float32); H,W=base.shape[:2]
hsv=cv2.cvtColor(base.astype(np.uint8),cv2.COLOR_BGR2HSV)
def apply(im,TL,TR,BL,poly,clean,name):
    U=(np.float32(TR)-TL)/21.; V=(np.float32(BL)-TL)/29.7
    M=np.array([[U[0]/K,V[0]/K,TL[0]],[U[1]/K,V[1]/K,TL[1]]],np.float32)
    ink=cv2.warpAffine(flat,M,(W,H),flags=cv2.INTER_AREA,borderValue=(255,255,255)); ink=cv2.GaussianBlur(ink,(0,0),0.6)
    sheet=np.zeros((H,W),np.uint8); cv2.fillPoly(sheet,[np.int32(poly)],1); sheet=cv2.erode(sheet,np.ones((5,5),np.uint8))
    paper=(hsv[...,1]<40)&(hsv[...,2]>150)&(sheet>0)
    if clean:
        bl=cv2.medianBlur(np.clip(im,0,255).astype(np.uint8),41).astype(np.float32)
        rng=np.random.default_rng(1); noise=rng.normal(0,1.6,(H,W,1)).astype(np.float32)
        lap=(paper[...,None])
        im=np.where(lap,bl+noise,im)
    op=paper.astype(np.float32)*0.88; op=cv2.GaussianBlur(op,(0,0),1.0)
    out=im*(1-(1-ink/255.)*op[...,None])
    cv2.imwrite(S+'/'+name,np.clip(out,0,255).astype(np.uint8)); return out
# FD-C: top sheet of the stack
apply(base.copy(),(902,633),(1452,509),(1141,1399),[(1452,509),(902,633),(891,654),(1141,1399),(1746,1258),(1781,1232),(1687,1022),(1477,525)],True,'n69C.png')
# FD-D: sheet fully in the pocket, top visible
TL=np.float32((589,742)); TR0=np.float32((791,687)); d=(TR0-TL)/np.linalg.norm(TR0-TL)
s=np.linalg.norm(np.float32((1141,1399))-np.float32((902,633)))/29.7*0.96
TR=TL+d*21*s; BL=np.float32((657,1250)); BL=TL+(BL-TL)/np.linalg.norm(BL-TL)*29.7*s
apply(base.copy(),TL,TR,BL,[(791,687),(589,742),(657,1250),(862,1192),(966,1179)],False,'n69D.png')
for n in ('n69C','n69D'):
    im=cv2.imread(S+'/'+n+'.png'); cv2.imwrite(S+'/'+n+'_z.jpg',im[450:1450,500:1850])
