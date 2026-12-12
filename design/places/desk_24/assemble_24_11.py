"""24-11 чистовой: верх кадра с лампой (апскейл) + дверь, пломба, лента и стены из прежнего кадра 4000×3000.
python assemble_24_11.py TOP.png FRAME.png OUT.png"""
import sys, numpy as np, cv2
from PIL import Image
t,f,out=sys.argv[1:4]
U=np.asarray(Image.open(t).convert('RGB').resize((4000,3000),Image.LANCZOS)).astype(np.float32)
O=np.asarray(Image.open(f).convert('RGB')).astype(np.float32); H,W=3000,4000
G=lambda a,s: cv2.GaussianBlur(a,(0,0),s)
E=lambda a:(lambda g:G((g-G(g,50))/(G(g,50)+10),3))(cv2.cvtColor(a.astype(np.uint8),cv2.COLOR_RGB2GRAY).astype(np.float32))
h=4; sm=lambda a:cv2.resize(a,(W//h,H//h),interpolation=cv2.INTER_AREA)
eu,eo=sm(E(U)),sm(E(O)); m=np.zeros((H//h,W//h),np.uint8); m[1100//h:2960//h]=255; m[1300//h:2200//h,1600//h:2600//h]=0
M=np.array([[1,0,0],[0,1,-977/h],[0,0,1]],np.float32)
cc,M=cv2.findTransformECC(eu,eo,M,cv2.MOTION_HOMOGRAPHY,(3,400,1e-7),m,5); print('совпадение',round(cc,4))
Sc=np.diag([h,h,1.]); M=Sc@M@np.linalg.inv(Sc)
Ow=cv2.warpPerspective(O,M,(W,H),flags=cv2.INTER_LANCZOS4|cv2.WARP_INVERSE_MAP,borderMode=cv2.BORDER_REPLICATE)
yy,xx=np.mgrid[:H,:W].astype(np.float32)
L,R,T=int(sys.argv[4]) if len(sys.argv)>4 else 1240,2790,1107
# тон стен: столбцы слева и справа от двери, над дверью — между ними
band=slice(1140,1480); g=np.ones((W,3),np.float32)
for c in range(3):
    a=Ow[band,:,c].mean(0); b=U[band,:,c].mean(0); r=G((a/np.maximum(b,3))[None],45)[0]
    x0,x1=L-70,R+80; r[x0:x1]=np.interp(np.arange(x0,x1),[x0,x1],[r[x0],r[x1-1]]); g[:,c]=G(r[None].astype(np.float32),60)[0]
print('тон слева/над дверью/справа',g[300].round(2),g[2000].round(2),g[3600].round(2))
lamp=np.exp(-(np.hypot(xx-2010,yy-825)/520)**2)[...,None]                      # у лампы свет лампы, а не тон стены
up=U*(g[None]*(1-.75*lamp)+.75*lamp)
door=(xx>L+3)&(xx<R-6)
sw=np.clip((yy-1150)/150,0,1); sw=sw*sw*(3-2*sw); sd=np.clip((yy-T)/4,0,1)
w=np.where(door,sd,sw).astype(np.float32); w=G(w,1.2)[...,None]
r=up*(1-w)+Ow*w
# отсвет лампы на верхней планке наличника
sh=np.exp(-((xx-2010)/420)**2)*np.exp(-np.clip(yy-T,0,None)/45)*(yy>=T)*door; r+=G(sh.astype(np.float32),2)[...,None]*np.float32([58,4,4])
Image.fromarray(np.clip(r+.5,0,255).astype(np.uint8)).save(out)
