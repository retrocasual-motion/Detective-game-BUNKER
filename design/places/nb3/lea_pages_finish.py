import cv2, numpy as np, os
D='E:/Projects/bunker-media/case_frames/nb3/'; P='E:/Projects/bunker-media/case_frames/PENDING/40/'; os.makedirs(P,exist_ok=True)
V='E:/Projects/Detective-game-BUNKER/.claude/worktrees/bunker-places-582cd8/.preview/nb3/'
from PIL import Image, ImageDraw, ImageFont
# файл, обрезка (слева, сверху, справа, снизу), пятна: (x,y,r) -> сдвиг образца
J={'01':('LC-01b',(6,8,6,0),[(2270,205,110,(0,180))]),
'02':('LC-02',(10,10,10,10),[]),
'03':('LB-03',(14,24,20,0),[(180,310,120,(220,60))]),
'06':('LB-06',(8,20,10,0),[]),
'08':('LB-08',(24,26,10,10),[]),
'10':('LE-10_final',(0,12,18,8),[]),
'12':('LC-12b',(12,20,30,8),[]),
'15':('LC-15c',(50,14,6,20),[(210,310,120,(-10,330)),(2270,290,90,(0,260))])}
ref=np.percentile(cv2.imread(D+'LT-9.jpg').reshape(-1,3)[::37],70,axis=0)
f=ImageFont.truetype('C:/Windows/Fonts/arialbd.ttf',64)
for n,(s,(l,t,r,b),sp) in J.items():
    a=cv2.imread(D+s+'.jpg').astype(np.float32); H,W=a.shape[:2]
    for x,y,R,(dx,dy) in sp:
        m=np.zeros((H,W),np.float32); cv2.circle(m,(x,y),R-30,1,-1); m=cv2.GaussianBlur(m,(0,0),12)[...,None]
        src=np.roll(a,(-dy,-dx),(0,1)); lo=lambda q: cv2.GaussianBlur(q,(0,0),60)
        a=a*(1-m)+src*m
    a=a[t:H-b,l:W-r]; h,w=a.shape[:2]
    # ровно 3:2
    if w/h>1.5: c=int(round(w-h*1.5)); a=a[:,c//2:w-(c-c//2)]
    else: c=int(round(h-w/1.5)); a=a[c//2:h-(c-c//2)]
    p=np.percentile(a.reshape(-1,3)[::37],70,axis=0); a=a*(ref/p)
    a=cv2.resize(np.clip(a,0,255).astype(np.uint8),(2496,1664),interpolation=cv2.INTER_CUBIC)
    cv2.imwrite(P+f'40-{n}_v1.jpg',a,[1,96])
    im=Image.fromarray(a[...,::-1]); d=ImageDraw.Draw(im); d.rectangle((0,0,84,84),fill='black'); d.text((42,42),str(int(n)),font=f,fill='white',anchor='mm'); im.save(V+f'M151_40-{n}.jpg',quality=92)
T=[cv2.resize(cv2.imread(V+f'M151_40-{n}.jpg'),(950,633),interpolation=cv2.INTER_AREA) for n in J]
cv2.imwrite('sheetA.jpg',np.vstack([np.hstack(T[i:i+2]) for i in (0,2)])); cv2.imwrite('sheetB.jpg',np.vstack([np.hstack(T[i:i+2]) for i in (4,6)]))
