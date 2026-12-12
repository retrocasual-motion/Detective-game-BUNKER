import cv2, numpy as np, sys
S=sys.argv[1]; N='E:/Projects/bunker-media/case_frames/nb3/'; K=60
flat=cv2.imread(S+'/form70_flat.png').astype(np.float32)
im=cv2.imread(N+'N3-74_floor4.jpg').astype(np.float32); H,W=im.shape[:2]
src=np.float32([[0,0],[21*K,0],[21*K,29.7*K],[0,29.7*K]])
dst=np.float32([[2051,1166],[1761,1385],[1212,1048],[1510,865]])
Hm=cv2.getPerspectiveTransform(src,dst)
ink=cv2.warpPerspective(flat,Hm,(W,H),flags=cv2.INTER_AREA,borderValue=(255,255,255)); ink=cv2.GaussianBlur(ink,(0,0),0.6)
sheet=np.zeros((H,W),np.uint8); cv2.fillPoly(sheet,[np.int32(dst)],1); sheet=cv2.erode(sheet,np.ones((5,5),np.uint8))
hsv=cv2.cvtColor(im.astype(np.uint8),cv2.COLOR_BGR2HSV)
white=(hsv[...,1]<40)&(hsv[...,2]>165)
op=np.where(white,0.88,0.3).astype(np.float32)*sheet; op=cv2.GaussianBlur(op,(0,0),1.0)
out=np.clip(im*(1-(1-ink/255.)*op[...,None]),0,255).astype(np.uint8)
cv2.imwrite(S+'/n74_text.png',out); cv2.imwrite(S+'/n74t_z.jpg',out[780:1450,950:2150])
