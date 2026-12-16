import cv2, numpy as np, sys
from PIL import Image, ImageDraw, ImageFont
S=sys.argv[1]; K=80  # px per cm
FB='C:/Windows/Fonts/FuturaPTBold.otf'; FK='C:/Windows/Fonts/FuturaPTBook.otf'; FD='C:/Windows/Fonts/FuturaPTDemi.otf'
def font(path,cap_cm):
    f=ImageFont.truetype(path,100); b=f.getbbox('H'); return ImageFont.truetype(path,int(round(100*cap_cm*K/(b[3]-b[1]))))
cw,ch=21*K,7*K
rgb=Image.new('RGB',(cw,ch),(255,255,255)); d=ImageDraw.Draw(rgb)
teal=(31,78,95); blk=(28,28,30)
fH=font(FB,0.72); 
# place "HEXON B" so that B right edge at 6.1 cm, baseline 1.6 cm
wB=d.textlength('HEXON B',font=fH); x0=6.85*K-wB; base=1.5*K
asc=fH.getmetrics()[0]
d.text((x0,base-asc),'HEXON BIO',font=fH,fill=teal)
logo=Image.open('E:/Projects/bunker-media/assets/13_brands/hexon_old_2008/concepts/hexon_old_R1A.png').convert('RGBA')
ls=int(0.85*K); logo=logo.resize((ls,ls),Image.LANCZOS); rgb.paste(logo,(int(x0-0.22*K-ls),int(base-0.79*K)),logo)
fS=font(FK,0.22); d.text((x0+0.03*K,1.95*K-fS.getmetrics()[0]),'hexon-bio.com',font=fS,fill=teal)
fF=font(FK,0.3); t='Форма HX-MED-03 · № ________'; d.text((20*K-d.textlength(t,font=fF),1.3*K-fF.getmetrics()[0]),t,font=fF,fill=blk)
d.rectangle((0.85*K,2.28*K,20*K,2.33*K),fill=teal)
fT=font(FD,0.34); d.text((0.85*K,3.0*K-fT.getmetrics()[0]),'Медицинский осмотр участника. Программа № VL-31 · Этап A',font=fT,fill=blk)
fL=font(FK,0.26); d.text((0.85*K,3.75*K-fL.getmetrics()[0]),'Дата осмотра __________   Рост, вес __________',font=fL,fill=(70,70,72))
print('HEXON x0 cm',round(x0/K,2))
rgb.save(S+'/head3_flat.png')
img=cv2.imread(S+'/n66_geo.png').astype(np.float32); H,W=img.shape[:2]
C0=np.array([906.,914.]); U=np.array([252.,-193.])/9.2; V=np.array([128.,200.])/8.8
M=np.array([[U[0]/K,V[0]/K,C0[0]],[U[1]/K,V[1]/K,C0[1]]],np.float32)
ink=cv2.warpAffine(np.array(rgb)[:,:,::-1].astype(np.float32),M,(W,H),flags=cv2.INTER_AREA,borderValue=(255,255,255))
ink=cv2.GaussianBlur(ink,(0,0),0.6)
vis=np.load(S+'/n66_vis.npy').astype(np.uint8); vis=cv2.erode(vis,np.ones((3,3),np.uint8)).astype(np.float32)
vis=cv2.GaussianBlur(vis,(0,0),0.8)
mult=1-(1-ink/255.)*0.88
out=img*(1-vis[...,None])+img*mult*vis[...,None]
cv2.imwrite(S+'/n66_final.png',np.clip(out,0,255).astype(np.uint8))
cv2.imwrite(S+'/n66f_z.jpg',np.clip(out,0,255).astype(np.uint8)[650:1150,850:1300])
