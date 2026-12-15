# Шаг 2: снять английские надписи (лицо — планшетный скан настоящего экземпляра, корешок и оборот — kn46_thorn.py).
import cv2,numpy as np
R='E:/Projects/bunker-media/references/docs/covers_real/ab/'; W='E:/Projects/bunker-media/probes/doc_aging/46/things/thorn/'
def fill(i,m):
    """гладкая заливка неба под буквами: взвешенное размытие от мелкого к крупному"""
    i=i.astype(np.float32); w=(m==0).astype(np.float32); o=i.copy(); done=w.copy()
    for s in (2,4,8,16,32,64):
        n=cv2.GaussianBlur(i*w[...,None],(0,0),s); d=cv2.GaussianBlur(w,(0,0),s)
        ok=((done<.5)&(d>.25)); o[ok]=(n/np.maximum(d,1e-4)[...,None])[ok]; done[ok]=1
    rest=done<.5
    if rest.any(): o[rest]=(n/np.maximum(d,1e-4)[...,None])[rest]
    a=cv2.GaussianBlur(o,(0,0),2.2); k=(m>0)[...,None]; return np.where(k,a,i)
def dark(i,k,t): # тёмное тоньше k
    g=i.min(2) if 0 else cv2.cvtColor(i,cv2.COLOR_BGR2GRAY)
    return (cv2.morphologyEx(g,cv2.MORPH_CLOSE,np.ones((k,k),np.uint8)).astype(int)-g>t).astype(np.uint8)*255
def grow(m,k): return cv2.dilate(m,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(k,k)))
def noise(i,m,a=5):
    n=cv2.GaussianBlur(np.random.default_rng(4).normal(0,1,i.shape[:2]),(0,0),.8)*a
    return np.clip(i+n[...,None]*(m>0)[...,None],0,255).astype(np.uint8)
def like(i,ref,a=.85): # цвет как у лицевой
    A=cv2.cvtColor(i,cv2.COLOR_BGR2LAB).astype(np.float32); B=cv2.cvtColor(ref,cv2.COLOR_BGR2LAB).astype(np.float32)
    h=A.shape[0]; H=B.shape[0]; o=A.copy()
    M=lambda X,u,v:(X[int(u*len(X)):int(v*len(X))].reshape(-1,3).mean(0),X[int(u*len(X)):int(v*len(X))].reshape(-1,3).std(0))
    q=[]
    for u,v in ((.04,.5),(.7,1)):
        (m1,s1),(m2,s2)=M(A,u,v),M(B,u,v); q.append((A-m1)*np.clip(s2/s1,.75,1.2)+m2)
    t=np.clip((np.arange(h)/h-.55)/.15,0,1)[:,None,None]; o=q[0]*(1-t)+q[1]*t
    return cv2.cvtColor(np.clip(A*(1-a)+o*a,0,255).astype(np.uint8),cv2.COLOR_LAB2BGR)
if __name__=='__main__':
    f=cv2.imread(R+'t_18977884269.jpg'); h,w=f.shape[:2]; print(f.shape)
    g=cv2.cvtColor(f,cv2.COLOR_BGR2GRAY); m=np.where(g<128,255,0).astype(np.uint8)
    m[580:]=0; m[:,:14]=0; m[:,528:]=0
    m=grow(m,13); m[:14,:48]=255; m[582:]=0
    cv2.circle(m,(262,371),84,255,-1); m[440:578,108:190]=255                        # солнце внутри О
    f2=noise(fill(f,m),m); cv2.imwrite(W+'n_front.png',f2)
    b=cv2.resize(cv2.imread(W+'c_back.png'),(720,1181),interpolation=cv2.INTER_AREA)
    m=dark(b,17,13); m[805:]=0; m[:,:58]=0; m[:14]=0
    t=dark(b,15,16); t[:822]=0; t[856:]=0; t[:,:58]=0; t[:,412:]=0
    m=grow(m|t,7); b2=noise(fill(b,m),m,4); b2=like(b2,f2); cv2.imwrite(W+'n_back.png',b2)
    s=cv2.imread(W+'r_spine.png'); s=s[30:2450,22:418]; s=np.clip(s*np.array([1.75,1.48,1.48]),0,255).astype(np.uint8)
    L=cv2.cvtColor(s,cv2.COLOR_BGR2LAB); L[...,1:]=cv2.GaussianBlur(L[...,1:],(0,0),5); s=cv2.resize(cv2.cvtColor(L,cv2.COLOR_LAB2BGR),(194,1181),interpolation=cv2.INTER_AREA)
    m=dark(s,23,16); m[:60]=0; m[125:345]=0; m[565:1100]=0; m[1150:]=0; m[:,124:129]=0; m=cv2.morphologyEx(grow(m,7),cv2.MORPH_CLOSE,np.ones((23,23),np.uint8)); m[:,125:128]=0
    s2=noise(fill(s,m),m,4); s2=like(s2,f2); cv2.imwrite(W+'n_spine.png',s2)
    k=1181/h; cv2.imwrite('E:/Projects/bunker-media/probes/doc_aging/46/things/thorn/check/n.jpg',np.hstack([cv2.resize(f2,None,fx=k,fy=k),s2,b2]))
