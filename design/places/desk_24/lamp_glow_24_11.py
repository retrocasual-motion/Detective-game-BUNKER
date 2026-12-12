"""24-11: красный свет лампы над дверью. Убирает серый ободок вокруг корпуса и пятна,
свет на стене — один гладкий спад от самого корпуса. python lamp_glow_24_11.py IN OUT"""
import sys, numpy as np, cv2
from PIL import Image
src,dst=sys.argv[1:3]
a=np.asarray(Image.open(src).convert('RGB')).astype(np.float32); H,W=a.shape[:2]
CX,CY,R=1174.,482.,71.                       # лампа: центр и радиус корпуса
yy,xx=np.mgrid[0:H,0:W].astype(np.float32); r=np.hypot(xx-CX,yy-CY); r=r-3.8*np.clip((yy-CY)/np.maximum(r,1),0,1)  # снизу у корпуса толще борт
wall=np.zeros((H,W),np.uint8); cv2.fillPoly(wall,[np.array([[364,0],[1822,0],[1822,640],[364,640]])],1)
hw=np.zeros((H,W),np.uint8)                  # кабель-канал, коробки, труба к кнопке
for x0,y0,x1,y1 in ((364,186,1822,222),(594,150,704,266),(1124,144,1228,260),(1160,250,1190,412),(632,250,664,640),(890,184,926,240),(1566,178,1600,240),(624,528,684,556)): hw[y0:y1,x0:x1]=1
hwd=cv2.dilate(hw,np.ones((9,9),np.uint8))
lampm=r<R+1; clean=(wall>0)&(hwd==0)&~lampm
def mblur(v,m,s):
    w=cv2.GaussianBlur(m.astype(np.float32),(0,0),s); return cv2.GaussianBlur(v*m[...,None],(0,0),s)/np.maximum(w,1e-4)[...,None]
low=mblur(a,clean.astype(np.float32),14)
halo=clean&(r<R+62)                          # в ободке фактура считается от местного тона
low=np.where(halo[...,None],mblur(a,clean.astype(np.float32),9),low)
det=np.clip(a/np.maximum(low,4),.45,1.5)
far=clean&(r>430)
amb=mblur(a,far.astype(np.float32),150)
g=1/(1+(np.maximum(r-R,0)/190)**2); g=g[...,None]
new=amb*(1+g*np.array([.70,-.10,-.14],np.float32)); G=new/np.maximum(low,4)                      # поправка — гладкое поле, идёт и по трубе с коробкой: иначе вокруг них кайма
fine=mblur(G,clean.astype(np.float32),3); wide=mblur(G,clean.astype(np.float32),12)
G=np.where((r<R+62)[...,None],fine,wide); G=np.where(clean[...,None],G,mblur(G,clean.astype(np.float32),10))
t=np.clip((r-230)/230,0,1); m=1-t*t*(3-2*t)     # к краям — исходная стена
m*=wall; m*=np.clip((r-R)/1.5,0,1)            # корпус лампы не трогаем
pipe=(np.abs(xx-CX)<15)&(yy<CY)&(yy>250); box=(xx>1126)&(xx<1226)&(yy>146)&(yy<258); tube=(yy>190)&(yy<218)
hard=cv2.GaussianBlur((pipe|box|tube).astype(np.float32),(0,0),1.5); m*=1-hard
res=a*(1-m[...,None])+a*G*m[...,None]
# у самого корпуса старая тень сидит в фактуре: берём фактуру соседнего куска стены
det=np.clip(a/np.maximum(low,4),.75,1.2); d2=np.roll(det,-250,1); tgt=mblur(new,clean.astype(np.float32),3)*d2
k=np.clip((R+44-r)/24,0,1); k=k*k*(3-2*k)*(r>=R)*clean; k=cv2.GaussianBlur(k.astype(np.float32),(0,0),.8)*(r>=R)*(1-hard)
res=res*(1-k[...,None])+tgt*k[...,None]
# мягкая контактная тень только снизу корпуса
sh=np.clip(1-(r-R)/7,0,1)*np.clip((yy-CY)/R,0,1)*(r>=R); res*=1-.15*sh[...,None]*(wall[...,None]>0)
Image.fromarray(np.clip(res,0,255).astype(np.uint8)).save(dst,quality=96)
print('у корпуса',a[clean&(r<R+20)].mean(0),'->',res[clean&(r<R+20)].mean(0),'фон',amb[480,800])
