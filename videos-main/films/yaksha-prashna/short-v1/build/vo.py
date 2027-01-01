import soundfile as sf,numpy as np,json
from kokoro_onnx import Kokoro
k=Kokoro('../models/kokoro.onnx','../models/voices.bin')
say={'Pandavas':'Paandavas','Yudhishthira':'Yudishtira','Yaksha':'Yuksha','Arjuna':'Arjoona','Nakula':'Nakoola','Kunti':'Koontee','Madri':'Maadree','Bhima':'Bheema','Dharma':'Dharma'}
L=[l.strip() for l in open('script.txt') if l.strip()];t=.5;out=[]
for i,s in enumerate(L):
  q=s
  for a,b in say.items():q=q.replace(a,b)
  p=k.tokenizer.phonemize(q,'en-gb');a,sr=k.create(p,voice='bm_george',speed=.95,lang='en-gb',is_phonemes=True)
  e=np.where(abs(a)>.01)[0];a=a[max(0,e[0]-600):e[-1]+2400];sf.write(f'vo/{i:02d}.wav',a,sr);d=len(a)/sr
  out.append(dict(i=i,text=s,start=round(t,2),end=round(t+d,2)));print(f'{t:6.2f} {d:5.2f} {s[:50]} | {p[:90]}');t+=d+(.75 if i in(1,5,8,9,10,11,13) else .4)
print('total',round(t+1.6,2));json.dump(out,open('timing.json','w'),indent=1)
