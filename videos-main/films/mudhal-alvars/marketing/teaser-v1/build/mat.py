import onnxruntime as ort,numpy as np,cv2,time
L='/home/user/Videos/videos-main/library/characters/';B='/sheet/style-b/'
src={'lineup':('/home/user/Videos/videos-main/films/mudhal-alvars/characters/_lineups/cast-lineup-v8-styleb-codex.png',None),
'perfull':(L+'perumal'+B+'perumal-identity-ref-v4.png',None),'poiclose':(L+'poigai-alvar'+B+'poigai-alvar-closeup-ref-v8.png',None),'perclose':(L+'perumal'+B+'perumal-closeup-ref-v4.png',None),
'poipray':(L+'poigai-alvar'+B+'poigai-alvar-expressions-marks12c-codex.png',(1,2)),'bhoopray':(L+'bhoothathalvar'+B+'bhoothathalvar-expressions-marks12c-codex.png',(1,2)),
'peyup':(L+'peyalvar'+B+'peyalvar-expressions-marks12c-codex.png',(0,2)),'bhooface':(L+'bhoothathalvar'+B+'bhoothathalvar-element-face-v2.png',None),'peyface':(L+'peyalvar'+B+'peyalvar-element-face-v2.png',None)}
so=ort.SessionOptions();so.intra_op_num_threads=4;so.enable_cpu_mem_arena=False;so.enable_mem_pattern=False
m=ort.InferenceSession('../models/birefnet.onnx',so);d=ort.InferenceSession('../models/depth.onnx',so)
print(d.get_inputs()[0].shape,m.get_inputs()[0].shape)
mu=np.array([.485,.456,.406],np.float32);sd=np.array([.229,.224,.225],np.float32)
th=[]
for n,(f,o) in src.items():
  t=time.time();a=cv2.imread(f)[:,:,::-1]
  if o:a=a[o[0]*512:o[0]*512+512,o[1]*512:o[1]*512+512]
  h,w=a.shape[:2];x=lambda s:((cv2.resize(a,s,interpolation=cv2.INTER_AREA)/255.-mu)/sd).astype(np.float32).transpose(2,0,1)[None]
  r=m.run(None,{m.get_inputs()[0].name:x((1024,1024))})[-1].squeeze();r=1/(1+np.exp(-r)) if r.min()<-.01 or r.max()>1.01 else r
  z=d.run(None,{d.get_inputs()[0].name:x((518,518))})[0].squeeze();z=(z-z.min())/(z.max()-z.min())
  r=cv2.resize(r,(w,h),interpolation=cv2.INTER_CUBIC).clip(0,1);z=cv2.resize(z,(w,h),interpolation=cv2.INTER_CUBIC).clip(0,1)
  cv2.imwrite(f'{n}_m.png',(r*255).astype(np.uint8));cv2.imwrite(f'{n}_z.png',(z*65535).astype(np.uint16))
  g=np.zeros_like(a)+np.array([40,60,110],np.uint8);c=(a*r[...,None]+g*(1-r[...,None])).astype(np.uint8)
  v=np.hstack([a,c,np.repeat((z*255).astype(np.uint8)[...,None],3,2)]);th.append(cv2.resize(v,(900,int(900*v.shape[0]/v.shape[1]))));print(n,round(time.time()-t,1),flush=True)
c1=np.vstack(th[:4]);c2=np.vstack(th[4:]);H=max(len(c1),len(c2));P=lambda q:np.vstack([q,np.zeros((H-len(q),900,3),np.uint8)])
cv2.imwrite('mat.jpg',np.hstack([P(c1),P(c2)])[:,:,::-1])
