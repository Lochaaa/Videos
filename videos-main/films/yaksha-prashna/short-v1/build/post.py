"""post.py NN[:seed]...  enlarge a painting and make its depth map"""
import torch,sys,numpy as np,cv2,onnxruntime as ort,os
from spandrel import ModelLoader
torch.set_num_threads(int(os.environ.get('TH','2')));m=ModelLoader().load_from_file('../models/esr.pth').model.eval()
so=ort.SessionOptions();so.enable_cpu_mem_arena=False;d=ort.InferenceSession('../models/depth.onnx',so)
for a in sys.argv[1:]:
  n,_,s=a.partition(':');im=cv2.imread(f'art/{n}_{s or 7}.png')[:,:,::-1].copy();h,w=im.shape[:2]
  x=((cv2.resize(im,(518,518),interpolation=cv2.INTER_AREA)/255.-[.485,.456,.406])/[.229,.224,.225]).astype(np.float32).transpose(2,0,1)[None]
  z=d.run(None,{d.get_inputs()[0].name:x})[0].squeeze();z=(z-z.min())/(z.max()-z.min());cv2.imwrite(f'{n}_z.png',(cv2.resize(z,(576,1024))*65535).astype(np.uint16))
  T=256;P=12;o=np.zeros((h*4,w*4,3),np.float32);p=cv2.copyMakeBorder(im,P,P+T,P,P+T,cv2.BORDER_REFLECT_101).astype(np.float32)/255
  with torch.inference_mode():
    for y in range(0,h,T):
      for c in range(0,w,T):
        r=m(torch.from_numpy(p[y:y+T+2*P,c:c+T+2*P].transpose(2,0,1)[None]))[0].numpy().transpose(1,2,0)[P*4:-P*4,P*4:-P*4];H,W=min(T*4,h*4-y*4),min(T*4,w*4-c*4);o[y*4:y*4+H,c*4:c*4+W]=r[:H,:W]
  o=.75*o+.25*cv2.resize(im.astype(np.float32)/255,(w*4,h*4),interpolation=cv2.INTER_CUBIC)
  cv2.imwrite(f'up/{n}.png',(cv2.resize(o,(1728,3072),interpolation=cv2.INTER_AREA).clip(0,1)*255).round().astype(np.uint8)[:,:,::-1]);print(n,flush=True)
