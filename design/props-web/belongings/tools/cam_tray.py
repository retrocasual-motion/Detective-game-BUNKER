# камера лотка: углы по фото PB-6 -> K,R,t (мм, начало — центр дна крышки, Y вверх)
import numpy as np, json
from scipy.optimize import least_squares
W,D=360.,270.
def P(x,y,z): return np.array([x,y,z],float)
def rot(r):
    a=np.linalg.norm(r)+1e-12;k=r/a;K=np.array([[0,-k[2],k[1]],[k[2],0,-k[0]],[-k[1],k[0],0]]);return np.eye(3)+np.sin(a)*K+(1-np.cos(a))*K@K
cx,cy=1360,765
def model(p):
    f,h,d,ins=p[0],p[1],p[2],p[9]; R=rot(p[3:6]);t=p[6:9]
    w,dd=W/2,d/2; iw,id_=w-ins,dd-ins
    X=[P(-w,h,-dd),P(w,h,-dd),P(-w,h,dd),P(w,h,dd), P(-iw,0,-id_),P(iw,0,-id_), P(-w,-2,dd),P(w,-2,dd)]
    o=[]
    for x in X:
        c=R@x+t; o.append([cx+f*c[0]/c[2],cy+f*c[1]/c[2]])
    return np.array(o),X
obs=np.array([[1030,455],[1918,480],[652,920],[1835,1066],[1062,562],[1890,606],[705,1040],[1838,1210]],float)
best=None
for ry in (0,.2,-.2,.4):
  for rx in (.6,.9):
    # камера смотрит вниз: y вниз в кадре
    R0=np.array([[1,0,0],[0,-1,0],[0,0,-1]],float)
    import scipy.spatial.transform as T
    R=(T.Rotation.from_euler('x',rx)*T.Rotation.from_matrix(R0)*T.Rotation.from_euler('y',ry)).as_rotvec()
    p0=np.r_[2600,50,270,R,0,0,900,6]
    fn=lambda p:np.r_[(model(p)[0]-obs).ravel(),(p[2]-270)*.3,(p[9]-6)*2,(p[0]-2600)*.002]
    r=least_squares(fn,p0,max_nfev=4000)
    if best is None or r.cost<best.cost: best=r
p=best.x; print('cost',best.cost); print(dict(f=p[0],h=p[1],d=p[2],ins=p[9],t=p[6:9])); print(np.round(model(p)[0]-obs,1))
R=rot(p[3:6]); C=-R.T@p[6:9]; print('камера',C); json.dump(dict(f=p[0],W=W,h=p[1],D=p[2],R=R.tolist(),C=C.tolist(),cx=cx,cy=cy,w=2720,h_img=1530),open(__import__('sys').argv[1],'w'))
