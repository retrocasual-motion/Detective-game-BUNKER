# Роман Кейт (46): снятые с фото настоящего экземпляра лицевая, оборот, корешок, обрез. Шаг 1 — выпрямить.
import cv2,numpy as np,os
R='E:/Projects/bunker-media/references/docs/covers_real/ab/'; W='E:/Projects/bunker-media/probes/doc_aging/46/things/thorn/'
os.makedirs(W,exist_ok=True)
def rect(f,q,w,h,out):
    i=cv2.imread(R+f); q=np.float32(q)/.3+np.float32([800,700]); ss=2
    p=cv2.warpPerspective(i,cv2.getPerspectiveTransform(q,np.float32([[0,0],[w*ss,0],[w*ss,h*ss],[0,h*ss]])),(w*ss,h*ss),flags=cv2.INTER_CUBIC)
    p=cv2.resize(p,(w,h),interpolation=cv2.INTER_AREA)
    p=cv2.fastNlMeansDenoisingColored(p,None,4,12,5,15)
    cv2.imwrite(W+out,p); return p
if __name__=='__main__':
    a=rect('big_32116543984_1.jpg',[(122,592),(563,96),(1782,455),(1648,1092)],1500,2460,'r_front.png')
    b=rect('big_32116543984_2.jpg',[(90,290),(655,58),(1694,690),(1432,1116)],1500,2460,'r_back.png')
    s=rect('big_32116543984_1.jpg',[(165,765),(122,600),(1648,1096),(1566,1278)],440,2460,'r_spine.png')
    e=rect('big_32116543984_2.jpg',[(66,480),(88,300),(1424,1120),(1240,1370)],440,2460,'r_edge.png')
    cv2.imwrite('E:/Projects/bunker-media/probes/doc_aging/46/things/thorn/check/r.jpg',cv2.resize(np.hstack([a,s,b,e]),None,fx=.48,fy=.48,interpolation=3))
