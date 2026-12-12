"""Лист 51 (верхняя половина, принят сессией документов 09.12: probes/doc_aging/51/t2f_51.png) — в кадр 22-02 кодом.
Место — из 3D (break_detail_v3.build_sheet: верх к западу, рваный край к проёму, 0,6 м от края, поворот 6°), проекция
камерой 22-02 + сдвиг (−73, +16) px 4K — невязка перевода координат, сверено по серому рендеру. Тон бумаги — от пола
вокруг (×RATIO), зерно кадра, подъём рваного края и тень.  python sheet51_into_22_02.py [RATIO] [OUT] [SRC] [CAM] [OFFX OFFY]
24-05 (Дэн, 13.10): CAM 24-05, сдвиг (+102, −6) px 4000×3000 — по листу серого рендера cams/24-05"""
import sys, math, numpy as np
sys.path.insert(0, __import__('os').path.dirname(__file__))
from outline_pose_3d import project, L2W
SX,U=26.0,4.0; x0,yc,rot=SX+0.75,0.09,6.0
ca,sa=math.cos(math.radians(rot)),math.sin(math.radians(rot))
def W(s,t):
    lx,ly=t,s-0.105
    return np.array([*L2W((x0+lx*ca-ly*sa, yc+lx*sa+ly*ca)), U+0.0012])
def corners(Wd,Hd):  # doc mm corners (s,t): A4 full
    pts=[(0,0),(0.21,0),(0.21,0.297),(0,0.297)]
    return np.array(project('22-02',[W(s,t) for s,t in pts],Wd,Hd),float)
import sys, numpy as np, cv2
from PIL import Image
from scipy import ndimage as nd
RATIO=float(sys.argv[1]) if len(sys.argv)>1 else 1.8
SRC=sys.argv[3] if len(sys.argv)>3 else 'E:/Projects/bunker-media/case_frames/PENDING/22/22-02_4K_nosheet.png'
DOC='E:/Projects/bunker-media/probes/doc_aging/51/t2f_51.png'
OUT=sys.argv[2] if len(sys.argv)>2 else 'E:/Projects/bunker-media/case_frames/PENDING/22/22-02_4K_sheet51.png'
img=np.asarray(Image.open(SRC).convert('RGB')).astype(np.float32); H,Wd=img.shape[:2]
CAM=sys.argv[4] if len(sys.argv)>4 else '22-02'
OFF=np.array([float(sys.argv[5]),float(sys.argv[6])] if len(sys.argv)>6 else [-73,16],np.float32)
dst=np.array(project(CAM,[W(s,t) for s,t in [(0,0),(0.21,0),(0.21,0.297),(0,0.297)]],Wd,H),np.float32)+OFF
doc=Image.open(DOC).convert('RGBA'); sw=int(np.linalg.norm(dst[0]-dst[1])*2.5)
doc=doc.resize((sw,int(sw*doc.height/doc.width)),Image.LANCZOS); d=np.asarray(doc).astype(np.float32)
h,w=d.shape[:2]; src=np.array([[0,0],[w,0],[w,h],[0,h]],np.float32)
M=cv2.getPerspectiveTransform(src,dst)
wr=cv2.warpPerspective(d,M,(Wd,H),flags=cv2.INTER_AREA if False else cv2.INTER_LINEAR,borderValue=(0,0,0,0))
wr=cv2.GaussianBlur(wr,(0,0),0.8)
a=wr[...,3:4]/255; rgb=wr[...,:3]
# local light: floor brightness around the sheet
Lf=nd.gaussian_filter(img.mean(2),60)
ys,xs=np.where(a[...,0]>0.5); cy,cx=int(ys.mean()),int(xs.mean())
ring=np.zeros((H,Wd),bool); ring[cy-260:cy+260,cx-360:cx+360]=True; ring&=a[...,0]<0.01
floor=img[ring].mean(0); print('floor',floor.round(1))
paper_doc=np.array([245.7,245.2,242.6])
hue=floor/floor.mean(); target=np.clip(floor.mean()*RATIO*(0.75+0.25*hue)*np.array([1.0,0.985,0.95]),0,245)
light=(Lf/Lf[cy,cx])[...,None]
paper=rgb/paper_doc*target*light
# torn edge slightly lifted: catches a bit more flash toward the tear (v direction in doc)
vv=np.zeros((h,w),np.float32)+np.linspace(0,1,h,dtype=np.float32)[:,None]
vw=cv2.warpPerspective(vv,M,(Wd,H),flags=cv2.INTER_LINEAR)
paper=paper*(0.96+0.12*np.clip((vw[...,None]-0.25)/0.2,0,1))
# film/sensor grain like the frame
hf=img.mean(2)-nd.gaussian_filter(img.mean(2),1.5); sig=float(np.std(hf[ring]))*0.8
paper=paper+np.random.default_rng(5).normal(0,sig,paper.shape[:2])[...,None]
# soft contact shadow, stronger under torn (lifted) edge side
lift=a[...,0]*np.clip((vw-0.25)/0.2,0,1)
sh=0.6*nd.gaussian_filter(np.roll(lift,(-7,4),(0,1)),5)+0.25*nd.gaussian_filter(a[...,0],3)
base=img*(1-np.clip(sh,0,0.45)[...,None])
out=base*(1-a)+paper*a
Image.fromarray(out.clip(0,255).astype(np.uint8)).save(OUT)
print('target',target.round(1),'centre',cx,cy)
Image.fromarray(out.clip(0,255).astype(np.uint8)).crop((cx-450,cy-300,cx+450,cy+300)).save('s51crop.jpg',quality=92)
Image.fromarray(out.clip(0,255).astype(np.uint8)).resize((1424,949)).save('s51full.jpg',quality=88)
