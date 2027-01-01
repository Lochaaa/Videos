import torch,gc
from transformers import AutoTokenizer,AutoModel
from scenes import S,ST
Z='../models/zi/';tk=AutoTokenizer.from_pretrained(Z+'tokenizer');m=AutoModel.from_pretrained(Z+'text_encoder',dtype=torch.bfloat16,low_cpu_mem_usage=True).eval();o={}
import sys
if len(sys.argv)>1:S=[q for q in S if q[0] in sys.argv[1:]];o=torch.load('emb.pt')
for n,p in S:
  x=tk.apply_chat_template([{'role':'user','content':ST+p}],tokenize=False,add_generation_prompt=True,enable_thinking=True)
  i=tk(x,return_tensors='pt',truncation=True,max_length=512)
  with torch.inference_mode():o[n]=m(**i,output_hidden_states=True).hidden_states[-2][0].clone()
  print(n,o[n].shape,flush=True)
torch.save(o,'emb.pt')
