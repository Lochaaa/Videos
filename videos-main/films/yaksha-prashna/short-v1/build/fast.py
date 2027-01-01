"""fast.py W H STEPS name[:seed] ...   paints scenes from emb.pt with the bf16 (AMX) model"""
import sys,time,torch,os
from diffusers import ZImageTransformer2DModel,AutoencoderKL,FlowMatchEulerDiscreteScheduler,ZImagePipeline
torch.set_num_threads(4);Z='../models/zi/';W,H,N=map(int,sys.argv[1:4]);E=torch.load('emb.pt');t=time.time()
tr=ZImageTransformer2DModel.from_pretrained(Z+'transformer',torch_dtype=torch.bfloat16,low_cpu_mem_usage=True)
p=ZImagePipeline(FlowMatchEulerDiscreteScheduler.from_pretrained(Z+'scheduler'),AutoencoderKL.from_pretrained(Z+'vae',torch_dtype=torch.float32),None,None,tr);print('load',round(time.time()-t),flush=True)
os.makedirs('art',exist_ok=True)
for a in sys.argv[4:]:
  n,_,s=a.partition(':');s=int(s or 7);t=time.time()
  with torch.inference_mode():im=p(prompt=None,prompt_embeds=[E[n].to(torch.bfloat16)],width=W,height=H,num_inference_steps=N,guidance_scale=0.,generator=torch.Generator().manual_seed(s)).images[0]
  im.save(f'art/{n}_{s}.png');print(n,s,round(time.time()-t),'s',flush=True)
