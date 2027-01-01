import numpy as np,cv2,torch
exec(open('lama.py').read().split("a=cv2.imread")[0])
R=lambda p,f=1:cv2.imread(p,f)
a=R('/home/user/Videos/videos-main/films/mudhal-alvars/characters/_lineups/cast-lineup-v8-styleb-codex.png')
k=(R('lineup_m.png',0)>20).astype(np.uint8)*255;k=cv2.dilate(k,np.ones((31,31),np.uint8));k[930:,250:1290]=255
f=cv2.GaussianBlur(cv2.resize(k,(3072,2048)).astype(np.float32)/255,(0,0),14)[...,None];f=np.clip(f*1.6,0,1)
pl=cv2.resize(R('plate.png'),(3072,2048),interpolation=cv2.INTER_CUBIC)*f+R('up/lineup.png')*(1-f)
cv2.imwrite('plate_on.png',pl.clip(0,255).astype(np.uint8))
def flames(im,boxes):
  x=im.astype(np.float32)/255;l=x.max(2);m=((l>.86)&(x[...,2]-x[...,0]>.12)&(x[...,1]>.55)).astype(np.uint8);b=np.zeros_like(m)
  h,w=m.shape
  for x0,y0,x1,y1 in boxes:b[int(y0*h):int(y1*h),int(x0*w):int(x1*w)]=1
  return m*b
def off(im,m,s,name):
  sm=cv2.resize(im,None,fx=s,fy=s,interpolation=cv2.INTER_AREA);h,w=sm.shape[:2]
  k=cv2.dilate(cv2.resize(m*255,(w,h),interpolation=cv2.INTER_AREA),np.ones((13,13),np.uint8));k=(k>10).astype(np.uint8)*255
  o=run(sm[:,:,::-1].copy(),k)[:,:,::-1]
  H,W=im.shape[:2];f=cv2.GaussianBlur(cv2.resize(k,(W,H)).astype(np.float32)/255,(0,0),5)[...,None]
  o=cv2.resize(o,(W,H),interpolation=cv2.INTER_CUBIC)*f+im*(1-f);cv2.imwrite(name+'_off.png',o.clip(0,255).astype(np.uint8));cv2.imwrite(name+'_fl.png',cv2.GaussianBlur(m*255,(0,0),2))
  return o
p=pl.clip(0,255).astype(np.uint8);o1=off(p,flames(p,[(0,.1,.12,.2),(0,.34,.11,.42),(.33,.34,.39,.41)]),.5,'plate')
q=R('up/poiclose.png');o2=off(q,flames(q,[(.78,.1,1,.3),(.62,.1,.78,.3)]),.5,'poiclose')
cv2.imwrite('off.jpg',np.hstack([cv2.resize(o1,(1350,900)),cv2.resize(o2,(720,900))]))
d=R('plate_on.png')[:,:,::-1];
