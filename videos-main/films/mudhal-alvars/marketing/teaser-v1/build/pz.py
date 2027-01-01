import onnxruntime as ort,numpy as np,cv2
so=ort.SessionOptions();so.enable_cpu_mem_arena=False
d=ort.InferenceSession('../models/depth.onnx',so);a=cv2.imread('plate_on.png')[:,:,::-1]
x=((cv2.resize(a,(518,518),interpolation=cv2.INTER_AREA)/255.-[.485,.456,.406])/[.229,.224,.225]).astype(np.float32).transpose(2,0,1)[None]
z=d.run(None,{d.get_inputs()[0].name:x})[0].squeeze();z=(z-z.min())/(z.max()-z.min());cv2.imwrite('plate_z.png',(cv2.resize(z,(1536,1024))*65535).astype(np.uint16));cv2.imwrite('pz.jpg',cv2.resize(z,(900,600))*255)
