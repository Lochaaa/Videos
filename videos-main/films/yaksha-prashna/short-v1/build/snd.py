import re
s=open('../f/snd.py').read()
head=s[:s.index('# storm')].replace('T=67.0','T=66.5');plk=s[s.index('SA=146.83'):s.index('S4=')]
pad=s[s.index('def pad'):s.index("pad([n(-12),n(-5)],0")];fl=s[s.index('# bamboo flute'):s.index('flute([(0,1.3)')];bell=s[s.index('def bell'):s.index('for a,gg in((26.9')];drum=s[s.index('def drum'):s.index('for a,gg in((6.6')]
exec(head+plk+pad+fl+bell+drum)
import json
# lake and night air: soft water, slow wind, sparse crickets
for c in(0,1):
  w=r.normal(0,1,N);fx[c]+=bp(w,250,900)*.035*(.6+.4*np.sin(2*np.pi*.17*t+c*1.3))*env([(0,1),(50,.7),(56,1),(66.5,.6)])
  fx[c]+=bp(r.normal(0,1,N),300,1400)*.05*(.5+.5*np.sin(2*np.pi*.09*t+c))**2*env([(0,.2),(23.9,.3),(25,1.9),(27.4,1),(28.5,.2),(66.5,.2)])
  fx[c]+=np.sin(2*np.pi*(4100+c*130)*t)*np.clip(np.sin(2*np.pi*19*t),0,1)*(np.sin(2*np.pi*.7*t+c*2)>.55)*.0035*env([(0,1),(7.5,1),(8,.2),(17,.9),(50,.5),(51,0),(66.5,0)])
def drop(f=900):
  q=np.arange(int(.35*SR))/SR;return np.sin(2*np.pi*(f*q+900*q*q))*np.exp(-q*16)*np.minimum(1,q/.003)
for a,f in((.4,800),(12.1,900),(12.9,1100),(14.6,760),(19.0,620),(20.9,980),(34.3,720)):add(fx,drop(f),a,.16,r.uniform(-.5,.5))
S4=[pluck(f) for f in(SA*.75,SA,SA*1.0015,SA/2)]
for k in range(int(T/1.15)):
  a=k*1.15;add(mus,S4[k%4],a,.034*np.interp(a,[0,20,50,62,66],[.5,.8,1,1,.6]),(-.5,.2,-.1,.5)[k%4])
pad([n(-12),n(-5)],0,13,.07,2.5,520);pad([n(-12),n(-11)],11.5,9.5,.05,3,650);pad([n(-12),n(-5),n(3)],20,9,.06,3,800)
pad([n(-12),n(-2),n(3)],27.4,7.5,.07,2.5,900);pad([n(-12),n(-11),n(-5)],33.5,10,.07,2.5,800)
pad([n(-12),n(0),n(4),n(7)],42.6,9,.10,2,1400);pad([n(-12),n(0),n(7),n(12),n(16),n(19)],50.9,6.5,.19,1.1,3200);pad([n(-7),n(5),n(9),n(12)],55.6,5,.15,1.3,2600);pad([n(-12),n(0),n(4),n(7),n(12)],59,7.5,.14,1.5,2200)
flute([(0,1.0),(-5,.6),(-3,.5),(0,1.3)],5.3,.025);flute([(7,.6),(5,.5),(3,.5),(0,1.6)],20.8,.03);flute([(4,.8),(7,1.0),(9,.5),(7,1.5)],45.8,.035)
flute([(7,.4),(9,.4),(12,1.9),(9,.5),(7,1.2)],51.3,.06);flute([(4,.6),(7,.6),(9,.5),(12,1.6)],55.9,.05);flute([(4,.7),(2,.6),(0,2.6)],62.5,.05)
for a,g in((.3,.06),(20.1,.06),(42.95,.10),(51,.14),(55.7,.07),(62.9,.11)):add(mus,bell(),a,g,-.1)
for a,g in((0.3,.30),(4.9,.22),(11.9,.2),(17.0,.3),(18.1,.34),(19.3,.5),(24.45,.25),(34,.45),(38.75,.34),(40.4,.34),(42.95,.3),(50.95,.55),(59.3,.28),(61.6,.4)):add(mus,drum(),a,g)
q=np.arange(int(2.6*SR))/SR;add(mus,bp(r.normal(0,1,len(q)),800,6000)*(q/2.6)**3*np.minimum(1,(2.6-q)/.05),48.35,.07)
L=int(3.2*SR);q=np.arange(L)/SR
for c in(0,1):
  ir=lp(r.normal(0,1,L),4500)*np.exp(-q*1.9);ir/=np.sqrt((ir**2).sum());mus[c]=mus[c]*.75+fftconvolve(mus[c],ir)[:N]*.35
vo=np.zeros(N);SUB=[]
for d in json.load(open('timing.json')):
  x,sr=sf.read(f"vo/{d['i']:02d}.wav");e=np.sqrt(np.convolve(x**2,np.ones(480)/480,'same'));tx=d['text']
  parts=[p.strip() for p in re.split(r'(?<=[.?!])\s+|(?<=die,)\s+',tx)];cuts=[0.];tot=len(tx);acc=0;D=len(x)/sr
  for p in parts[:-1]:
    acc+=len(p)+1;g=acc/tot*D;c=np.arange(0,len(x),120);c=c[abs(c/sr-g)<.8];lo=np.convolve(e,np.ones(2400)/2400,'same')
    cuts.append(float(c[np.argmin(lo[c]+abs(c/sr-g)*.002)]/sr))
  cuts.append(D)
  for p,a,b in zip(parts,cuts,cuts[1:]):SUB.append([round(d['start']+a,2),round(d['start']+b,2),p])
  x=resample_poly(x,2,1);x=x/np.sqrt((x[abs(x)>.02]**2).mean())*.13;i=int(d['start']*SR);vo[i:i+len(x)]+=x
json.dump(SUB,open('sub.json','w'),indent=0);[print(*z) for z in SUB]
vo=sosfilt(butter(2,75,'high',fs=SR,output='sos'),vo);e=np.sqrt(np.maximum(0,lp(vo**2,3)));duck=1-.5*np.clip(e/.06,0,1)
L=int(1.3*SR);ir=r.normal(0,1,L)*np.exp(-np.arange(L)/SR*4.5);ir=bp(ir,200,5000);ir/=np.sqrt((ir**2).sum());wet=fftconvolve(vo,ir)[:N]
mix=np.tanh(((mus+fx)*duck+vo+wet*.13)*env([(0,0),(.15,1),(64.3,1),(66.4,0),(66.5,0)])*1.25);sf.write('mix_raw.wav',mix.T,SR,subtype='PCM_24')
for nme,b in(('mus',mus),('fx',fx),('vo',vo)):print(nme,np.sqrt((b**2).mean()).round(4),abs(b).max().round(3))
