import soundfile as sf,numpy as np,json
from kokoro_onnx import Kokoro
k=Kokoro('../models/kokoro.onnx','../models/voices.bin')
L=[("01","One night, in a great storm, every lamp in Tirukovalur went dark."),
("02","Poygai Aalvaar came first, looking for shelter."),
("03","Then, Bootat Aalvaar."),
("04","Then, Pay Aalvaar."),
("05","Three strangers, in a space made for one."),
("06","And in the darkness, they felt a fourth."),
("07","Poygai lit a lamp with the world itself."),
("08","Bootat Aalvaar lit a lamp with love."),
("09","And in that light, Pay Aalvaar saw the Lord."),
("10","Three saints. Two lamps. One light that never went out.")]
d={}
for i,t in L:
  p=k.tokenizer.phonemize(t,'en-gb')
  for x,y in [('tˈɜːɹuːkˌuːvɐljˌuːə','tˌɪɹʊkˈəʊvəlˌuːɹ'),('ɑːlvˈɑː','ˈɑːlvɑː'),('bˈuːtat','bˈuːtət')]:p=p.replace(x,y)
  a,sr=k.create(p,voice='bm_george',speed=.86,lang='en-gb',is_phonemes=True)
  e=np.where(abs(a)>.01)[0];a=a[max(0,e[0]-600):e[-1]+3000]
  sf.write(f'vo/{i}.wav',a,sr);d[i]=round(len(a)/sr,2);print(i,d[i],k.tokenizer.phonemize(t,'en-gb'))
json.dump(d,open('vo/dur.json','w'))
