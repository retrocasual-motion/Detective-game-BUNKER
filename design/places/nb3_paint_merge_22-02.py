import numpy as np, cv2
from PIL import Image, ImageDraw
a=np.asarray(Image.open('E:/Projects/bunker-media/case_frames/dm/CF6M2_22-02.png').convert('RGB')).astype(np.float32)
b=np.asarray(Image.open('n33_aligned.png').convert('RGB')).astype(np.float32)
H,W=a.shape[:2]
P=[[(497,428),(905,101),(1264,152),(1264,470),(1180,488),(1140,472),(850,338),(705,392),(690,440),(560,478)],
   [(1080,355),(1264,325),(1264,700),(1170,690),(1080,640)],
   [(232,350),(560,330),(560,440),(232,450)]]
pm=Image.new('L',(W,H),0); d=ImageDraw.Draw(pm)
for p in P: d.polygon([(x*2,y*2) for x,y in p],fill=255)
pm=np.asarray(pm)>0
# оливка в правке: зеленовато-жёлтая, тёмная
hsv=cv2.cvtColor(np.clip(b,0,255).astype(np.uint8),cv2.COLOR_RGB2HSV).astype(int)
ol=(hsv[...,0]>=18)&(hsv[...,0]<=40)&(hsv[...,1]>55)&(hsv[...,2]<170)
ol=cv2.morphologyEx(ol.astype(np.uint8),cv2.MORPH_OPEN,np.ones((3,3),np.uint8))>0
top=np.full(W,H); 
for x in range(W):
    ys=np.nonzero(ol[:,x]&pm[:,x])[0]
    if len(ys): top[x]=ys.min()
top=cv2.medianBlur(top.astype(np.float32).reshape(1,-1),5).ravel() if False else top
top=np.minimum.accumulate(top) if False else top
from scipy.ndimage import median_filter
top=median_filter(top,size=41)
yy=np.arange(H)[:,None]
m=pm&(yy>=top[None,:]-3)
m=cv2.GaussianBlur(m.astype(np.float32),(0,0),2)[...,None]
o=a*(1-m)+b*m
Image.fromarray(np.clip(o,0,255).astype(np.uint8)).save('E:/Projects/bunker-media/case_frames/nb3/N3-3c_22-02_walls.png')
oo=Image.fromarray(np.clip(o,0,255).astype(np.uint8))
oo.crop((1100,150,2528,1000)).save('n33c_wall_100.png'); oo.resize((1264,848)).save('n33c_small.jpg')
