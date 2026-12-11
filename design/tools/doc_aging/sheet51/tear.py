import json,sys,random,math
import numpy as np
sys.stdout.reconfigure(encoding='utf-8')
d=json.load(open(sys.argv[1],encoding='utf-8')); out=sys.argv[2]
words=d['words']
def tear(yr, seed):
    rnd=random.Random(seed)
    # опорные точки (мм): слева через верхушки «погиб.», ступенька после «Я…», по зазору над строкой «в 1998-м…», вверх по пустому полю
    key=[(0,126.2),(12,125.9),(25,125.6),(37,125.5),(50,125.3),(60,124.9),(63.6,124.4),(63.8,122.0),(64.0,119.6),(64.3,117.9),(66.5,117.0),
         (80,116.4),(95,116.0),(110,116.3),(125,115.8),(134,115.6),(140,112.0)]
    # пустое поле: от (140,112) к правому краю (210, yr) — с изгибом
    n=8
    for i in range(1,n+1):
        t=i/n; x=140+70*t; y=112+(yr-112)*(t**0.9)
        key.append((x,y))
    pts=[]
    for (x0,y0),(x1,y1) in zip(key,key[1:]):
        L=max(1,int(math.hypot(x1-x0,y1-y0)/0.5))
        for k in range(L):
            t=k/L; pts.append([x0+(x1-x0)*t, y0+(y1-y0)*t])
    pts.append(list(key[-1]))
    pts=np.array(pts)
    # шум: в коридоре с текстом мелкий (±0,35 мм), в пустом поле крупнее (±1,6 мм)
    nz=0.0; out=[]
    for x,y in pts:
        amp=1.6 if x>136 else 0.35
        nz=0.85*nz+rnd.uniform(-1,1)*amp*0.4
        out.append([round(float(x),2), round(float(y+nz),2)])
    return out
def check(t):
    xs=np.array([p[0] for p in t]); ys=np.array([p[1] for p in t])
    ty=lambda x: float(np.interp(x,xs,ys))
    res={}
    for w in words:
        top=w['y']+1.0; bot=w['b']-0.9   # высота знаков внутри строки
        a=[ty(x) for x in np.linspace(w['x'],w['r'],8)]
        if max(a)<top: side='42'
        elif min(a)>bot: side='51'
        else: side='CUT'
        res.setdefault(side,[]).append(w['w'])
    return res, ty
T={}
for lab,yr in (('1',44.0),('2',82.0)):
    t=tear(yr,11); res,ty=check(t)
    T[lab]={'points_mm':t,'left_edge_mm':round(ty(0),1),'right_edge_mm':round(ty(210),1),'ratio':round(ty(0)/ty(210),2),
            'cut_words':res.get('CUT',[]),'last_51':[w for w in res.get('51',[])][-6:],'first_42':res.get('42',[])[:6]}
    print(lab,T[lab]['left_edge_mm'],T[lab]['right_edge_mm'],T[lab]['ratio'],'CUT:',T[lab]['cut_words'],'| 51 end:',T[lab]['last_51'],'| 42 start:',T[lab]['first_42'])
json.dump(T,open(out,'w',encoding='utf-8'),ensure_ascii=False)
