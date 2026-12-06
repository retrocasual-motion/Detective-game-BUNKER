from PIL import Image, ImageDraw, ImageFont
import json
d=json.load(open("spaces.json",encoding="utf-8"))
F=lambda s: ImageFont.truetype("C:/Windows/Fonts/arial.ttf",s); FB=lambda s: ImageFont.truetype("C:/Windows/Fonts/arialbd.ttf",s)
S=20; X0,X1,Y0,Y1=-26,35,-11,32
W=(X1-X0)*S; Hh=(Y1-Y0)*S
def P(x,y): return ((x-X0)*S, (Y1-y)*S)
ZC={"work":(70,72,70),"serv":(98,96,62),"live":(150,112,52)}
CORR={"Коридор жилого блока":"live","Тоннель к порталу (BP1)":"serv","Верхний коридор":"work","Поворот":"work","Восточный служебный коридор":"work","ниша С":"work","ниша Ю":"work",
      "Нижний коридор":"serv","Узел переходов":"serv","Западная галерея":"serv","Проход к кухне":"serv"}
LAB={"Коридор жилого блока":"A","Тоннель к порталу (BP1)":"D","Верхний коридор":"B","Восточный служебный коридор":"C","Нижний коридор":"E","Узел переходов":"F","Западная галерея":"G"}
SHORT={"Кабинет координатора":"Коорд.","Кабинет руководителя":"Руковод.","Комната анкет":"Анкеты","Хоз. помещение":"Хоз.","Аварийный выход":"Авар.","Общая лестница (верх)":"","Холодный склад":"Хол. скл."}
import math
BULGE={"Коридор жилого блока":+1,"Тоннель к порталу (BP1)":+1,"Верхний коридор":-1,"Восточный служебный коридор":+1,
       "Нижний коридор":-1,"Западная галерея":-1}
RAD=25.0
def arcband(x0,x1,y0,y1,axis,sg,w=2.0,n=40):
    if axis=="x": a,b,c=x0,x1,(y0+y1)/2
    else: a,b,c=y0,y1,(x0+x1)/2
    L=b-a; sag=L*L/(8*RAD); pts=[]
    for side in (-1,1):
        row=[]
        for i in range(n+1):
            t=a+L*i/n; u=(t-a)/L; off=sg*4*sag*u*(1-u)
            if axis=="x": row.append((t,c+off+side*w/2))
            else: row.append((c+off+side*w/2,t))
        pts+= row if side<0 else row[::-1]
    return pts
def level(lvl,title):
    im=Image.new("RGB",(W,Hh+60),(236,233,226)); dr=ImageDraw.Draw(im)
    dr.text((14,10),title,fill=(30,30,30),font=FB(30))
    sp=[s for s in d["spaces"] if s[1]==lvl]
    if lvl=="up" and d["tunnel"]: t=d["tunnel"]; sp.append([t[0],t[1],t[2],t[3],t[4],t[5],"serv","corry"])
    def R(x0,x1,y0,y1): a=P(x0,y1); b=P(x1,y0); return [a[0],a[1]+60,b[0],b[1]+60]
    for n,l,x0,x1,y0,y1,z,k in sp:
        if n in CORR: continue
        dr.rectangle(R(x0,x1,y0,y1),fill=(250,249,246),outline=(150,146,138),width=2)
        n=SHORT.get(n,n); f=F(13); tw=dr.textlength(n,font=f); cx=(P(x0,0)[0]+P(x1,0)[0])/2
        if tw<(x1-x0)*S-4: dr.text((cx-tw/2,(P(0,y1)[1]+P(0,y0)[1])/2+60-7),n,fill=(90,88,84),font=f)
    for nm,x0,x1,y0,y1 in d["voids"]:
        if (lvl=="up") or True: dr.rectangle(R(x0,x1,y0,y1),fill=(210,206,198),outline=(120,118,112),width=2)
        f=F(12); dr.text((P(x0,0)[0]+4,(P(0,y1)[1]+P(0,y0)[1])/2+60-7),"лестница",fill=(60,60,60),font=f)
    for n,l,x0,x1,y0,y1,z,k in sp:
        if n not in CORR: continue
        if n in BULGE:
            pp=[P(x,y) for x,y in arcband(x0,x1,y0,y1,"x" if k=="corrx" else "y",BULGE[n],w=(y1-y0) if k=="corrx" else (x1-x0))]
            dr.polygon([(px,py+60) for px,py in pp],fill=ZC[CORR[n]],outline=(20,20,20))
        else:
            dr.rectangle(R(x0,x1,y0,y1),fill=ZC[CORR[n]],outline=(20,20,20),width=2)
        if n in LAB:
            r=R(x0,x1,y0,y1); cx,cy=(r[0]+r[2])/2,(r[1]+r[3])/2
            if n in BULGE:
                L_=(x1-x0) if k=="corrx" else (y1-y0); sg_=L_*L_/(8*RAD)*BULGE[n]*S
                if k=="corrx": cy-=sg_
                else: cx+=sg_
            dr.ellipse([cx-15,cy-15,cx+15,cy+15],fill=(255,255,255),outline=(20,20,20),width=2)
            tw=dr.textlength(LAB[n],font=FB(20)); dr.text((cx-tw/2,cy-12),LAB[n],fill=(20,20,20),font=FB(20))
    ys=[s_[4] for s_ in sp]+[s_[5] for s_ in sp]
    top=P(0,max(ys))[1]+60-30; bot=P(0,min(ys))[1]+60+20
    head=im.crop((0,0,W,50)); body=im.crop((0,int(top),W,int(bot)))
    o=Image.new("RGB",(W,50+body.height),(236,233,226)); o.paste(head,(0,0)); o.paste(body,(0,50)); return o
up=level("up","Верхний уровень"); lo=level("low","Нижний уровень")
leg=Image.new("RGB",(W,330),(236,233,226)); dr=ImageDraw.Draw(leg)
items=[("note","Дуги R ≈ 25 м: A, B, C, D, E, G; прямой — только F (узел переходов). Комнаты на схеме ещё не сдвинуты: в 3D они пойдут вслед за дугой."),("live","Жилая зона: A — коридор жилого блока"),
       ("work","Рабочая зона: B — верхний коридор, C — поворот и восточный коридор (кадр 22-01)"),
       ("serv","Служебная зона: D — тоннель к порталу, E — нижний коридор, F — узел переходов, G — западная галерея")]
import textwrap
items=[(z,chr(10).join(textwrap.wrap(t,62 if z!='note' else 95))) for z,t in items]
for i,(z,t) in enumerate(items):
    (i>0) and dr.rectangle([20,20+i*70,80,70+i*70],fill=ZC[z],outline=(20,20,20),width=2); dr.multiline_text((96 if i else 20,22+i*70),t,fill=(25,25,25),font=F(21),spacing=4)
out=Image.new("RGB",(W,up.height+lo.height+leg.height),(236,233,226)); out.paste(up,(0,0)); out.paste(lo,(0,up.height)); out.paste(leg,(0,up.height+lo.height))
out.save("E:/Projects/Detective-game-BUNKER/.preview/bunker-places-v2/57_skhema_koridorov_dugi.png"); print(out.size)
