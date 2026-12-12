import cv2, numpy as np, sys
from PIL import Image, ImageDraw, ImageFont
S=sys.argv[1]; N='E:/Projects/bunker-media/case_frames/nb3/'
K=60; cw,ch=21*K,int(29.7*K)
FB='C:/Windows/Fonts/FuturaPTBold.otf'; FK='C:/Windows/Fonts/FuturaPTBook.otf'; FD='C:/Windows/Fonts/FuturaPTDemi.otf'; HW='C:/Windows/Fonts/Inkfree.ttf'
def font(p,cap):
    f=ImageFont.truetype(p,100); b=f.getbbox('H'); return ImageFont.truetype(p,max(6,int(round(100*cap*K/(b[3]-b[1])))))
def tx(d,x,base,t,f,fill): d.text((x*K,base*K-f.getmetrics()[0]),t,font=f,fill=fill)
rgb=Image.new('RGB',(cw,ch),(255,255,255)); d=ImageDraw.Draw(rgb)
teal=(31,78,95); blk=(28,28,30); gry=(90,90,92); pen=(40,52,120)
logo=Image.open('E:/Projects/bunker-media/assets/13_brands/hexon_old_2008/concepts/hexon_old_R1A.png').convert('RGBA'); ls=int(1.05*K); logo=logo.resize((ls,ls),Image.LANCZOS)
from PIL import ImageFilter
spot=Image.new('L',(ls,ls),0); ImageDraw.Draw(spot).ellipse((ls*0.12,ls*0.12,ls*0.88,ls*0.88),fill=150); spot=spot.filter(ImageFilter.GaussianBlur(ls*0.12))
rgb.paste(Image.new('RGB',(ls,ls),(120,128,130)),(int(1.2*K),int(1.05*K)),spot)
tx(d,2.5,2.0,'HEXON BIO',font(FB,0.8),teal); tx(d,2.53,2.55,'hexon-bio.com',font(FK,0.24),teal)
fF=font(FK,0.3); t='Форма HX-MED-03 · № '; w=d.textlength(t,font=fF); tx(d,19.8-w/K-2.3,1.8,t,fF,blk); d.line(((19.8-2.25)*K,1.82*K,19.8*K,1.82*K),fill=blk,width=2)
tx(d,19.8-2.1,1.72,'0589/08',font(HW,0.3),pen)
d.rectangle((1.2*K,2.9*K,19.8*K,2.97*K),fill=teal)
fT=font(FD,0.42); tx(d,1.2,3.9,'Медицинский осмотр участника. Программа № VL-31 · Этап A',fT,blk)
rows=[('Дата осмотра','22.09.2008'),('Рост, вес','183 см, 81 кг'),('Давление, пульс','125/80, 68'),('Температура','36,6'),('Жалобы','нет'),('Аллергия','нет'),('Особые отметки','—'),('Допуск','допущен'),('Осмотр провела','К. Уолш')]
fl=font(FK,0.26); fh=font(HW,0.34); y=4.9
for a,b in rows:
    d.rectangle((1.2*K,y*K,19.8*K,(y+1.0)*K),outline=gry,width=2); d.line((7.2*K,y*K,7.2*K,(y+1.0)*K),fill=gry,width=2)
    tx(d,1.45,y+0.65,a,fl,blk); tx(d,7.5,y+0.7,b,fh,pen); y+=1.0
tx(d,1.2,y+1.2,'Подпись ______________',fl,blk)
for hy in (10.85,18.85):
    d.ellipse(((0.9-0.28)*K,(hy-0.28)*K,(0.9+0.28)*K,(hy+0.28)*K),fill=(70,64,58))
for i in range(3):
    d.line((0.0*K,(29.7-2.2+i*0.03)*K,2.0*K,29.7*K),fill=(225,225,225) if i!=1 else (200,200,200),width=2)
rgb.save(S+'/form70_flat.png')
im=cv2.imread(N+'N3-70_open3.jpg').astype(np.float32); H,W=im.shape[:2]
TL=np.array([1479.,306.]); TR=np.array([1849.,550.]); BL=np.array([1007.,777.])
U=(TR-TL)/21.; V=(BL-TL)/29.7
M=np.array([[U[0]/K,V[0]/K,TL[0]],[U[1]/K,V[1]/K,TL[1]]],np.float32)
ink=cv2.warpAffine(np.array(rgb)[:,:,::-1].astype(np.float32),M,(W,H),flags=cv2.INTER_AREA,borderValue=(255,255,255))
ink=cv2.GaussianBlur(ink,(0,0),0.6)
sheet=np.zeros((H,W),np.uint8); cv2.fillPoly(sheet,[np.array([TL,TR,TR+(BL-TL),BL],np.int32)],1)
sheet=cv2.erode(sheet,np.ones((5,5),np.uint8))
hsv=cv2.cvtColor(im.astype(np.uint8),cv2.COLOR_BGR2HSV)
white=(hsv[...,1]<45)&(hsv[...,2]>170)
op=np.where(white,0.88,0.35).astype(np.float32)*sheet
op=cv2.GaussianBlur(op,(0,0),1.0)
mult=1-(1-ink/255.)*op[...,None]
out=im*mult
cv2.imwrite(S+'/n70_text.png',np.clip(out,0,255).astype(np.uint8))
cv2.imwrite(S+'/n70t_z.jpg',np.clip(out,0,255).astype(np.uint8)[250:1250,950:1900])
