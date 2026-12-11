import cv2, numpy as np, sys
S=sys.argv[1]; N='E:/Projects/bunker-media/case_frames/nb3/'; K=60
flat=cv2.imread(S+'/form70_flat.png').astype(np.float32)
im=cv2.imread(N+'N3-73_floor3.jpg').astype(np.float32); H,W=im.shape[:2]
TL=np.float32((1510,1350)); TR=np.float32((1230,1565)); BL=np.float32((1183,973))
U=(TR-TL)/21.; V=(BL-TL)/29.7
M=np.array([[U[0]/K,V[0]/K,TL[0]],[U[1]/K,V[1]/K,TL[1]]],np.float32)
ink=cv2.warpAffine(flat,M,(W,H),flags=cv2.INTER_AREA,borderValue=(255,255,255)); ink=cv2.GaussianBlur(ink,(0,0),0.6)
sheet=np.zeros((H,W),np.uint8); cv2.fillPoly(sheet,[np.int32([TL,TR,TR+(BL-TL),BL])],1); sheet=cv2.erode(sheet,np.ones((5,5),np.uint8))
hsv=cv2.cvtColor(im.astype(np.uint8),cv2.COLOR_BGR2HSV)
white=(hsv[...,1]<40)&(hsv[...,2]>165)
op=np.where(white,0.88,0.3).astype(np.float32)*sheet; op=cv2.GaussianBlur(op,(0,0),1.0)
out=np.clip(im*(1-(1-ink/255.)*op[...,None]),0,255).astype(np.uint8)
cv2.imwrite(S+'/n73_text.png',out); cv2.imwrite(S+'/n73t_z.jpg',out[900:1650,850:1650])
r=cv2.rotate(out[1150:1600,1150:1560],cv2.ROTATE_180); cv2.imwrite(S+'/n73t_rot.jpg',cv2.resize(r,None,fx=2,fy=2))
