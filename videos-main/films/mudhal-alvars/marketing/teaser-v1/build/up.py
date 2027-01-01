import torch,sys,numpy as np,cv2,time
from spandrel import ModelLoader
torch.set_num_threads(2)
m=ModelLoader().load_from_file('../models/esr.pth').model.eval()
L='/home/user/Videos/videos-main/library/characters/';F='/home/user/Videos/videos-main/films/mudhal-alvars/characters/_lineups/cast-lineup-v8-styleb-codex.png'
B='/sheet/style-b/'
t=lambda n,f,r,c:(n,L+f,(r*512,c*512))
J={'a':[('lineup',F,None),('perfull',L+'perumal'+B+'perumal-identity-ref-v4.png',None)],
'b':[('poiclose',L+'poigai-alvar'+B+'poigai-alvar-closeup-ref-v8.png',None),('perclose',L+'perumal'+B+'perumal-closeup-ref-v4.png',None),
 t('poipray','poigai-alvar'+B+'poigai-alvar-expressions-marks12c-codex.png',1,2),t('bhoopray','bhoothathalvar'+B+'bhoothathalvar-expressions-marks12c-codex.png',1,2),
 t('peyup','peyalvar'+B+'peyalvar-expressions-marks12c-codex.png',0,2),('bhooface',L+'bhoothathalvar'+B+'bhoothathalvar-element-face-v2.png',None),('peyface',L+'peyalvar'+B+'peyalvar-element-face-v2.png',None)]}[sys.argv[1]]
for n,f,o in J:
  t0=time.time();a=cv2.imread(f)[:,:,::-1]
  if o:a=a[o[0]:o[0]+512,o[1]:o[1]+512]
  a=a.copy();h,w=a.shape[:2];out=np.zeros((h*4,w*4,3),np.float32);T=256;P=12
  p=cv2.copyMakeBorder(a,P,P+T,P,P+T,cv2.BORDER_REFLECT_101).astype(np.float32)/255
  with torch.inference_mode():
    for y in range(0,h,T):
      for x in range(0,w,T):
        q=torch.from_numpy(p[y:y+T+2*P,x:x+T+2*P].transpose(2,0,1)[None]);r=m(q)[0].numpy().transpose(1,2,0)[P*4:-P*4,P*4:-P*4]
        hh,ww=min(T*4,h*4-y*4),min(T*4,w*4-x*4);out[y*4:y*4+hh,x*4:x*4+ww]=r[:hh,:ww]
  big=cv2.resize(a.astype(np.float32)/255,(w*4,h*4),interpolation=cv2.INTER_CUBIC)
  out=.75*out+.25*big
  s=.5 if max(h,w)>1000 else 1
  out=cv2.resize(out,None,fx=s,fy=s,interpolation=cv2.INTER_AREA) if s<1 else out
  cv2.imwrite(f'up/{n}.png',(out.clip(0,1)*255).round().astype(np.uint8)[:,:,::-1]);print(n,out.shape,round(time.time()-t0),flush=True)
