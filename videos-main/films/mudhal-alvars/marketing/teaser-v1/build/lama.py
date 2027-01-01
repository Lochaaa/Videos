import torch,numpy as np,cv2
m=torch.jit.load('../models/lama.pt',map_location='cpu').eval()
def run(a,k):
  h,w=a.shape[:2];H,W=(h+7)//8*8,(w+7)//8*8
  p=cv2.copyMakeBorder(a,0,H-h,0,W-w,cv2.BORDER_REFLECT_101);q=cv2.copyMakeBorder(k,0,H-h,0,W-w,cv2.BORDER_REFLECT_101)
  with torch.inference_mode():o=m(torch.from_numpy(p.transpose(2,0,1)[None]).float()/255,torch.from_numpy((q>0)[None,None]).float())
  return (o[0].numpy().transpose(1,2,0)[:h,:w].clip(0,1)*255).astype(np.uint8)
a=cv2.imread('/home/user/Videos/videos-main/films/mudhal-alvars/characters/_lineups/cast-lineup-v8-styleb-codex.png')[:,:,::-1].copy()
k=(cv2.imread('lineup_m.png',0)>20).astype(np.uint8)*255;k=cv2.dilate(k,np.ones((31,31),np.uint8))
k[930:,250:1290]=255
# run at reduced scale first so structure fills the big holes, then refine at full size
s=cv2.resize(a,(768,512),interpolation=cv2.INTER_AREA);ks=(cv2.resize(k,(768,512))>0).astype(np.uint8)*255
b=run(s,ks);cv2.imwrite('plate.png',cv2.resize(b,(1536,1024),interpolation=cv2.INTER_CUBIC)[:,:,::-1])
f=run(a,k);cv2.imwrite('plate_f.png',f[:,:,::-1])
cv2.imwrite('plates.jpg',np.vstack([cv2.resize(b,(1100,733)),cv2.resize(f,(1100,733))])[:,:,::-1])
