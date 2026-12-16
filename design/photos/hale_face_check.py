# Сверка лица портрета Хейла с эталоном RH_anchor_v3 (совмещение по зрачкам) и цвет кожи к эталону: rhS5_v2 -> rhS5_v3
import cv2,numpy as np
D='E:/Projects/bunker-media/references/characters/richard/'
def eyes(g,guess,r=45):
    out=[]
    for (x,y) in guess:
        p=cv2.GaussianBlur(g[y-r:y+r,x-r:x+r],(0,0),5); _,_,m,_=cv2.minMaxLoc(p); out.append((x-r+m[0],y-r+m[1]))
    return out
def load(f): return cv2.imread(D+f)
A=load('sheet_v1/RH_anchor_v3_2k.png'); P=load('site_v2/rhS5_v2.png')
eA=eyes(cv2.cvtColor(A,cv2.COLOR_BGR2GRAY),[(747,913),(1104,907)],22); eP=eyes(cv2.cvtColor(P,cv2.COLOR_BGR2GRAY),[(813,744),(1090,744)],20); print(eA,eP)
def al(i,e,W=1000,H=1300,d0=360,y0=560):
    a,b=map(np.array,e); d=b-a; s=d0/np.hypot(*d); t=-np.arctan2(d[1],d[0]); c,n=s*np.cos(t),s*np.sin(t)
    M=np.array([[c,-n,0],[n,c,0]],float); M[:,2]=np.array([W/2-d0/2,y0])-M[:,:2]@a
    return cv2.warpAffine(i,M,(W,H),flags=cv2.INTER_AREA)
lab=lambda i:cv2.cvtColor(i.astype(np.float32)/255,cv2.COLOR_BGR2LAB)
reg={'лоб':(400,280,600,380),'щека L':(250,700,350,800),'щека R':(650,700,750,800),'подбородок':(430,1060,570,1120),'скула L':(280,640,360,680)}
a=al(A,eA);p=al(P,eP)
def show(n,i):
    L=lab(i)
    for k,(x,y,X,Y) in reg.items():
        m=np.median(L[y:Y,x:X].reshape(-1,3),0); print(n,k,m.round(1),'C',np.hypot(m[1],m[2]).round(1),'h',np.degrees(np.arctan2(m[2],m[1])).round(0))
show('эталон',a); show('портрет',p)
# правка: только кожа, цвет к эталону, яркость не трогать
L=lab(P); C=np.hypot(L[...,1],L[...,2]); h=np.degrees(np.arctan2(L[...,2],L[...,1]))
sk=((C>13)&(h>15)&(h<85)&(L[...,0]>18)).astype(np.float32); sk[1400:]=0
sk=cv2.morphologyEx(sk,cv2.MORPH_OPEN,np.ones((5,5))); sk=cv2.GaussianBlur(cv2.morphologyEx(sk,cv2.MORPH_CLOSE,np.ones((15,15))),(0,0),4)
ma=np.median(np.concatenate([lab(a)[y:Y,x:X].reshape(-1,3) for x,y,X,Y in reg.values()]),0); mp=np.median(np.concatenate([lab(p)[y:Y,x:X].reshape(-1,3) for x,y,X,Y in reg.values()]),0); print(ma,mp)
k=0.8; s=np.array([1+(ma[1]/mp[1]-1)*k,1+(ma[2]/mp[2]-1)*k])
Q=L.copy(); 
for c in (1,2): Q[...,c]=L[...,c]*(1+(s[c-1]-1)*sk)
q=np.clip(cv2.cvtColor(Q,cv2.COLOR_LAB2BGR)*255,0,255).round().astype(np.uint8)
cv2.imwrite(D+'site_v2/rhS5_v3.png',q)
show('после',al(q,eP))

# лист сравнения M166: эталон | как показывал | сейчас; чистый портрет M167
from PIL import Image,ImageDraw,ImageFont
f=ImageFont.truetype('arialbd.ttf',64); o=Image.new('RGB',(3040,1300),(58,46,40)); d=ImageDraw.Draw(o)
for i,m in enumerate([a,p,al(q,eP)]):
    x=i*1020; o.paste(Image.fromarray(m[...,::-1]),(x,0)); d.rectangle([x,1210,x+84,1300],fill=0); d.text((x+24,1218),str(i+1),font=f,fill='white')
o.resize((2280,975),Image.LANCZOS).save('.preview/nb3/M166_hale_face.jpg',quality=93)
Image.fromarray(q[...,::-1]).save('.preview/nb3/M167_hale_portrait.jpg',quality=94)
