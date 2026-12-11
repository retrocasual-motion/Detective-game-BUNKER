import cv2, numpy as np, sys
S=sys.argv[1]; N='E:/Projects/bunker-media/case_frames/nb3/'; K=60
flat=cv2.imread(S+'/form70_flat.png').astype(np.float32)
im=cv2.imread(N+'N3-71_open4.jpg').astype(np.float32); H,W=im.shape[:2]
y1=24.0
src=np.float32([[0,0],[21*K,0],[21*K,y1*K],[0,y1*K]])
dst=np.float32([[421,568],[590,384],[1283,661],[1138,991]])
Hm=cv2.getPerspectiveTransform(src,dst)
ink=cv2.warpPerspective(flat,Hm,(W,H),flags=cv2.INTER_AREA,borderValue=(255,255,255))
ink=cv2.GaussianBlur(ink,(0,0),0.6)
full=cv2.perspectiveTransform(np.float32([[[0,0],[21*K,0],[21*K,29.7*K],[0,29.7*K]]]),Hm)[0]
sheet=np.zeros((H,W),np.uint8); cv2.fillPoly(sheet,[full.astype(np.int32)],1); sheet=cv2.erode(sheet,np.ones((5,5),np.uint8))
hsv=cv2.cvtColor(im.astype(np.uint8),cv2.COLOR_BGR2HSV)
white=(hsv[...,1]<45)&(hsv[...,2]>160)
op=np.where(white,0.88,0.35).astype(np.float32)*sheet; op=cv2.GaussianBlur(op,(0,0),1.0)
out=im*(1-(1-ink/255.)*op[...,None])
cv2.imwrite(S+'/n71_text.png',np.clip(out,0,255).astype(np.uint8))
cv2.imwrite(S+'/n71t_z.jpg',np.clip(out,0,255).astype(np.uint8)[330:1050,380:1350])
