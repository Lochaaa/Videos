import numpy as np,soundfile as sf
from scipy.signal import butter,sosfilt,fftconvolve,resample_poly
SR=48000;T=67.0;N=int(T*SR);r=np.random.default_rng(5);t=np.arange(N)/SR
bp=lambda x,lo,hi,o=2:sosfilt(butter(o,[lo,hi],'band',fs=SR,output='sos'),x)
lp=lambda x,f,o=2:sosfilt(butter(o,f,fs=SR,output='sos'),x)
env=lambda p:np.interp(t,[a for a,_ in p],[b for _,b in p])
mus=np.zeros((2,N));fx=np.zeros((2,N))
def add(b,x,at,g=1,pan=0):
  i=int(at*SR);x=x[:max(0,N-i)];b[0,i:i+len(x)]+=x*g*np.cos((pan+1)*np.pi/4);b[1,i:i+len(x)]+=x*g*np.sin((pan+1)*np.pi/4)
# storm
for c in(0,1):
  n=r.normal(0,1,N);fx[c]+=(bp(n,900,9000)*.028+bp(r.normal(0,1,N),150,700)*.045)*env([(0,0),(1,1),(20,.9),(26,.45),(36,.2),(40.6,0),(67,0)])
  w=bp(r.normal(0,1,N),200,600)*(.5+.5*np.sin(2*np.pi*.11*t+c))**2;fx[c]+=w*.09*env([(0,.3),(3,1),(20,.8),(30,.2),(38,0),(67,0)])
def thunder(d=5):
  n=int(d*SR);q=np.arange(n)/SR;x=lp(r.normal(0,1,n),110,3)*9+lp(r.normal(0,1,n),500)*1.2*np.exp(-q*5)
  return x*np.exp(-q*.9)*np.minimum(1,q/.02)*(.6+.4*np.sin(2*np.pi*1.7*q+1)**2)
for a,g in((.75,.5),(6.7,.34),(10.9,.3),(13.9,.42),(16.8,.2)):add(fx,thunder(),a,g,r.uniform(-.4,.4))
SA=146.83
def pluck(f,d=6.,b=1.):
  q=np.arange(int(d*SR))/SR;x=sum(np.sin(2*np.pi*f*h*(1+2e-5*h*h)*q+r.uniform(0,6))*np.exp(-q*(.45+.09*h))*(1/h**.75)*(1+2*np.exp(-((h-(16-5*q))/3.5)**2)) for h in range(1,22) if f*h<9000)
  return x*np.minimum(1,q/.006)*b
S4=[pluck(f) for f in(SA*.75,SA,SA*1.0015,SA/2)]
g=env([(0,0),(3,.6),(25,.8),(40,1),(60,1),(67,.7)])
for k in range(int(T/1.15)):
  a=k*1.15;add(mus,S4[k%4],a,.035*np.interp(a,t[::SR],g[::SR]),(-.5,.2,-.1,.5)[k%4])
def pad(fs,at,d,g,att=2.5,br=1500):
  q=np.arange(int(d*SR))/SR;e=np.minimum(1,q/att)*np.minimum(1,(d-q)/2.5)
  for pan in(-.7,.0,.7):
    x=0
    for f in fs:
      ph=2*np.pi*f*(1+r.uniform(-.002,.002))*q+.25*np.sin(2*np.pi*(4.6+r.uniform(-.4,.4))*q);x=x+sum(np.sin(h*ph)/h**1.5 for h in range(1,9))
    add(mus,lp(x*e,br),at,g/len(fs),pan)
n=lambda s:SA*2**(s/12)
pad([n(-12),n(-5)],0,24,.07,4,500)
pad([n(-12),n(-11)],13,9,.035,3,600)
pad([n(-12),n(0),n(7)],21,11,.08,4,900)
pad([n(-12),n(0),n(4),n(7)],31,10.5,.10,3,1400)
# darshan: choir-like swell
pad([n(-12),n(0),n(7),n(12),n(16),n(19)],40.3,9.5,.20,1.4,3200)
pad([n(-7),n(5),n(9),n(12),n(17)],49.2,6,.17,1.5,2800)
pad([n(-12),n(0),n(4),n(7),n(12)],54.4,12.6,.15,1.5,2200)
# bamboo flute, Mohanam pentatonic S R2 G3 P D2
def flute(notes,at,g=.06):
  tt=[];ff=[];cur=0
  for s,d in notes:tt+=[cur+.07,cur+d-.05];ff+=[s,s];cur+=d
  q=np.arange(int((cur+.8)*SR))/SR;s=np.interp(q,tt,ff);f=n(12)*2**(s/12);vib=.006*np.sin(2*np.pi*5.2*q)*np.minimum(1,(q%1.3))
  ph=2*np.pi*np.cumsum(f*(1+vib))/SR;x=np.sin(ph)+.28*np.sin(2*ph)+.1*np.sin(3*ph)+bp(r.normal(0,1,len(q)),1500,5000)*.10
  add(mus,x*np.minimum(1,q/.15)*np.minimum(1,(cur+.8-q)/.9)*(.85+.15*np.sin(2*np.pi*.5*q)),at,g,.15)
flute([(0,1.3),(2,.5),(4,1.5),(2,.4),(0,1.2)],21.8,.03)
flute([(4,.8),(7,1.3),(9,.5),(7,1.6)],27.6,.03)
flute([(7,.6),(9,.5),(12,2.2),(9,.5),(7,.5),(4,.6),(7,2.4)],42.3,.07)
flute([(9,.6),(7,.6),(4,.8),(2,.6),(4,2.0)],50.0,.06)
flute([(4,.6),(2,.6),(0,3)],60.3,.05)
def bell(f=520,d=7):
  q=np.arange(int(d*SR))/SR;return sum(a*np.sin(2*np.pi*f*m*q)*np.exp(-q*k) for m,a,k in((.5,.5,.5),(1,1,.7),(1.19,.5,1),(1.5,.35,1.3),(2,.5,1.5),(2.74,.3,2.4),(4.1,.15,4)))
for a,gg in((26.9,.05),(32.0,.05),(40.6,.13),(43.8,.06),(47,.06),(49.6,.09),(54.6,.08),(62.6,.10)):add(mus,bell(),a,gg,-.1)
def drum(f=62,d=1.6):
  q=np.arange(int(d*SR))/SR;return np.sin(2*np.pi*(f*q+18*(1-np.exp(-q*22))/22*2))*np.exp(-q*4)+lp(r.normal(0,1,len(q)),900)*np.exp(-q*45)*.5
for a,gg in((6.6,.28),(10.8,.3),(13.8,.34),(16.6,.3),(21,.2),(22.1,.13),(23.3,.15),(24.5,.18),(36.6,.16),(37.8,.2),(38.9,.26),(39.7,.32),(40.6,.55),(49.6,.4),(54.6,.35)):add(mus,drum(),a,gg)
# riser into darshan
q=np.arange(int(4.6*SR))/SR;ris=bp(r.normal(0,1,len(q)),800,6000)*(q/4.6)**3;add(mus,ris*np.minimum(1,(4.6-q)/.05),36.0,.07)
# hall reverb
L=int(3.2*SR);q=np.arange(L)/SR
for c in(0,1):
  ir=lp(r.normal(0,1,L),4500)*np.exp(-q*1.9);ir/=np.sqrt((ir**2).sum());mus[c]=mus[c]*.75+fftconvolve(mus[c],ir)[:N]*.35
vo=np.zeros(N)
at={'01':1.2,'02':6.95,'03':11.25,'04':14.3,'05':17.1,'06':21.9,'07':26.9,'08':31.9,'09':36.3,'10':55.6}
for k,a in at.items():
  x,s=sf.read(f'vo/{k}.wav');x=resample_poly(x,2,1);x=x/np.sqrt((x[abs(x)>.02]**2).mean())*.13;i=int(a*SR);vo[i:i+len(x)]+=x
sos=butter(2,75,'high',fs=SR,output='sos');vo=sosfilt(sos,vo)
e=np.sqrt(np.maximum(0,lp(vo**2,3)));duck=1-.5*np.clip(e/.06,0,1)
L=int(1.3*SR);ir=r.normal(0,1,L)*np.exp(-np.arange(L)/SR*4.5);ir=bp(ir,200,5000);ir/=np.sqrt((ir**2).sum());wet=fftconvolve(vo,ir)[:N]
mix=(mus*1.0+fx)*duck+vo*1.0+wet*.13
mix*=env([(0,0),(.4,1),(64.5,1),(66.9,0),(67,0)])
mix=np.tanh(mix*1.25)
sf.write('mix_raw.wav',mix.T,SR,subtype='PCM_24')
for nme,b in(('mus',mus),('fx',fx),('vo',vo)):print(nme,np.sqrt((b**2).mean()).round(4),abs(b).max().round(3))
