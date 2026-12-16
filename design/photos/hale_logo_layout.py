# портрет Хейла: точный знак HEXON на стене за человеком (макет для NB3)
import cv2, numpy as np
from PIL import Image, ImageFilter
D='E:/Projects/bunker-media/references/characters/richard/site_v2/'
L=Image.open('E:/Projects/bunker-media/assets/13_brands/hexon_current/hexon_now_mark_KC.png').convert('RGBA').split()[3]
i=Image.open(D+'rhS4.jpg').convert('RGB'); W,H=i.size; a=np.asarray(i)
s=cv2.resize(a,(W//3,H//3),interpolation=cv2.INTER_AREA); h,w=s.shape[:2]
m=np.full((h,w),cv2.GC_PR_BGD,np.uint8)
m[:int(.07*h)]=0; m[:int(.45*h),:int(.26*w)]=0; m[:int(.5*h),int(.75*w):]=0; m[int(.5*h):int(.62*h),int(.93*w):]=0
cv2.ellipse(m,(int(.5*w),int(.31*h)),(int(.17*w),int(.2*h)),0,0,360,1,-1)
cv2.fillPoly(m,[np.int32(np.array([[.35,.56],[.62,.56],[.82,.68],[.88,.99],[.03,.99],[.06,.70]])*[w,h])],1)
cv2.grabCut(cv2.cvtColor(s,cv2.COLOR_RGB2BGR),m,None,np.zeros((1,65)),np.zeros((1,65)),6,cv2.GC_INIT_WITH_MASK)
k=((m==1)|(m==3)).astype(np.uint8)*255
M=Image.fromarray(k).resize((W,H),Image.BICUBIC).filter(ImageFilter.GaussianBlur(2))
M.save(D+'mask.png')
def mark(size,cx,cy,blur):
    l=Image.new('L',(W,H)); g=L.resize((size,size),Image.LANCZOS); l.paste(g,(round(cx-size/2),round(cy-size/2))); return l.filter(ImageFilter.GaussianBlur(blur))
# 5: объёмный знак цвета бренда на светлой стене, справа вверху
wall=i.copy(); x=(1800,640); sh=mark(1180,x[0]+22,x[1]+26,16)
wall=Image.composite(Image.blend(wall,Image.new('RGB',(W,H),(60,66,72)),.35),wall,sh)
wall=Image.composite(Image.new('RGB',(W,H),(0x0A,0x6E,0x9C)),wall,mark(1180,*x,6))
wall.paste(i,(0,0),M); wall.save('.preview/rh/layout5.png')
# 6: белый знак на синей стене, очень крупно, слева вверху
g=np.linspace(0,1,W)[None,:,None]*.5+np.linspace(0,1,H)[:,None,None]*.2
b=Image.fromarray(np.uint8(np.clip(np.array([10,82,118])*(.72+.5*g),0,255)*np.ones((H,W,1))))
b=Image.composite(Image.new('RGB',(W,H),(205,216,222)),b,mark(1180,40,650,6)); b.paste(i,(0,0),M); b.save('.preview/rh/layout6.png')
t=Image.new('RGB',(1640,1025)); [t.paste(Image.open(f'.preview/rh/layout{n}.png').resize((820,1025)),(820*q,0)) for q,n in enumerate((5,6))]
t.save('C:/Users/USER/AppData/Local/Temp/claude/s/841019888230/scratchpad/lay.png')
