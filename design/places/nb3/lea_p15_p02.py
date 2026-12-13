import cv2, numpy as np
from PIL import Image, ImageDraw, ImageFont
B='E:/Projects/bunker-media/case_frames/'; D=B+'nb3/'; P=B+'PENDING/40/'; V='E:/Projects/Detective-game-BUNKER/.claude/worktrees/bunker-places-582cd8/.preview/nb3/'
f=ImageFont.truetype('C:/Windows/Fonts/arialbd.ttf',64)
def lab(a,n,o):
    im=Image.fromarray(a[...,::-1]); d=ImageDraw.Draw(im); d.rectangle((0,0,84,84),fill='black'); d.text((42,42),n,font=f,fill='white',anchor='mm'); im.save(V+o,quality=93)
def shift(b,a,box):
    x0,y0,x1,y1=box; g=lambda q: cv2.cvtColor(q,cv2.COLOR_BGR2GRAY).astype(np.float32)[y0:y1,x0:x1]
    return cv2.phaseCorrelate(g(b),g(a))
base=cv2.imread(P+'40-15_v1.jpg')
for n,poly,o in (('15a',[(1045,600),(1120,590),(1500,1180),(1380,1210),(1120,960),(1030,680)],'v2'),('15b',[(900,615),(1110,590),(1110,700),(960,830),(900,830)],'v3')):
    a=cv2.imread(D+f'LF-{n}.jpg'); (dx,dy),r=shift(base,a,(1000,40,2400,950)); print(n,dx,dy,r)
    a=cv2.warpAffine(a,np.float32([[1,0,-dx],[0,1,-dy]]),(2496,1664),borderMode=cv2.BORDER_REPLICATE).astype(np.float32)
    m=np.zeros(base.shape[:2],np.float32); cv2.fillPoly(m,[np.array(poly)],1); m=cv2.GaussianBlur(m,(0,0),10)[...,None]
    q=lambda z: np.percentile(z.reshape(-1,3)[::31],70,axis=0); a*=q(base)/q(a)
    c=np.clip(base*(1-m)+a*m,0,255).astype(np.uint8); cv2.imwrite(P+f'40-15_{o}.jpg',c,[1,96]); lab(c,o[1] and {'v2':'1','v3':'2'}[o],f'M152_40-15_{o}.jpg')
    cv2.imwrite(f'z_{o}.jpg',c[540:1240,850:1650])
a=cv2.imread(D+'LF-02a.jpg').astype(np.float32); ref=cv2.imread(P+'40-02_v1.jpg'); q=lambda z: np.percentile(z.reshape(-1,3)[::31],70,axis=0); a=np.clip(a*q(ref)/q(a),0,255).astype(np.uint8)
cv2.imwrite(P+'40-02_v2.jpg',a,[1,96]); lab(ref,'1','M153_40-02_v1.jpg'); lab(a,'2','M153_40-02_v2.jpg')
z=np.hstack([cv2.imread('z_v2.jpg'),cv2.imread('z_v3.jpg')]); z2=cv2.resize(a[700:1400,1050:2250],(1600,933)); cv2.imwrite('z3.jpg',np.vstack([z,z2]))
