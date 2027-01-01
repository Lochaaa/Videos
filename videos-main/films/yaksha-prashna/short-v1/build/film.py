"""Yaksha Prashna short, 1080x1920. Painted 2.5D; engine shared with the lamp teaser."""
import json
_s=open('../f/film.py').read();_s=_s[:_s.index('def cut(')]
for a,b in (('W,H,FPS,DUR=1920,1080,24,67.0','W,H,FPS,DUR=1080,1920,24,66.5'),("(hY+80).astype(f32)","(hY*.62+80).astype(f32)")):
  assert a in _s,a
  _s=_s.replace(a,b)
exec(_s)
S=[0,4.85,7.85,11.8,17.0,20.1,24.4,27.6,33.95,38.6,42.85,45.35,50.85,55.6,59.2,66.5]
IW,IH=1728,3072;AS=IH/IW;TEAL=np.array([.45,.85,.9],f32);FOG=np.array([.34,.50,.56],f32)
# zoom = painting width on screen in px (>=1130 leaves room for drift): z0,z1, fx0,fx1, fy0,fy1, camx, camy, depth strength
MV={1:(1330,1160,.47,.5,.58,.5,46,8,34),2:(1180,1330,.5,.48,.45,.40,-40,0,32),3:(1130,1215,.5,.5,.5,.52,40,8,34),4:(1160,1290,.5,.5,.5,.5,-34,10,30),5:(1330,1150,.5,.5,.52,.5,0,30,26),
6:(1160,1270,.5,.5,.5,.48,-44,0,34),7:(1290,1140,.5,.5,.47,.5,0,24,34),8:(1150,1270,.48,.52,.5,.5,50,0,34),9:(1270,1150,.5,.5,.46,.5,0,34,36),10:(1180,1250,.46,.54,.47,.46,-50,0,34),
11:(1170,1300,.5,.5,.5,.49,36,0,30),12:(1260,1150,.5,.5,.48,.5,40,0,32),13:(1420,1150,.5,.5,.37,.5,0,30,30),14:(1160,1250,.5,.5,.5,.49,-44,0,34),15:(1240,1150,.5,.5,.52,.5,0,26,36)}
WATER={};EXTRA={}
exec(open('tune.py').read())
def view(k,t,u):
  z0,z1,a,b,c,d,cx,cy,rel=MV[k];e=.5*u+.5*ss(u);zo=z0*(z1/z0)**e;fx,fy=a+(b-a)*e,c+(d-c)*e
  sx,sy=W/2/zo+.012,H/2/(zo*AS)+.008;fx=min(max(fx,sx),1-sx);fy=min(max(fy,sy),1-sy)
  sw=None
  if k in WATER:
    pts=(np.array(WATER[k],f32)*[IW/4,IH/4]).astype(np.int32);mk=np.zeros((IH//4,IW//4),np.uint8);cv2.fillPoly(mk,[pts],255);mk=cv2.GaussianBlur(mk,(0,0),9).astype(f32)/255
    def sw(p,q):
      w=cv2.remap(mk,(p*IW/4).astype(f32),(q*IH/4).astype(f32),cv2.INTER_LINEAR);return w*.0022*np.sin(q*260+t*2.1+3*np.sin(p*11+t*.5)),w*.0009*np.sin(q*190-t*2.6+p*23)
  m=smap(IW,IH,fx,fy,zo,(cx*(2*u-1),cy*(2*u-1)),depth(f'{k:02d}_z.png',IH,IW,7),rel,sw)
  x=lin(samp(img(f'up/{k:02d}.png'),m,cv2.BORDER_REPLICATE));z=samp(depth(f'{k:02d}_z.png',IH,IW,7),(m[0]*1024/IH,m[1]*1024/IH),cv2.BORDER_REPLICATE)[...,None]
  return x,z,(lambda p,q:(W/2+(p-fx)*zo,H/2+(q-fy)*zo*AS))
def fog(x,z,t,g,col=FOG):return x+mist(t,16)*np.clip(1-z*1.25,0,1)*col*g
def shot(t):
  i=max(j for j in range(len(S)-1) if t>=S[j]);u=(t-S[i])/(S[i+1]-S[i]);k=i+1;x,z,px=view(k,t,u);return fx_(k,t,u,t-S[i],x,z,px)
CIN=lambda s,wt:(lambda f:(f.set_variation_by_axes([wt]),f)[1])(ImageFont.truetype('cinzel.ttf',s))
COR=lambda s,wt:(lambda f:(f.set_variation_by_axes([wt]),f)[1])(ImageFont.truetype('corm.ttf',s))
def wrap(s,f,d):
  w=s.split();best=[s]
  if d.textlength(s,font=f)>880:best=min(([' '.join(w[:i]),' '.join(w[i:])] for i in range(1,len(w))),key=lambda l:max(d.textlength(q,font=f) for q in l))
  return best
@functools.lru_cache(8)
def text(s,y0,kind='sub'):
  L=Image.new('L',(W,H));d=ImageDraw.Draw(L)
  if kind=='sub':
    f=COR(70,650);l=wrap(s,f,d);y=y0-(len(l)-1)*39
    for q in l:assert d.textlength(q,font=f)<930,q;d.text((W/2,y),q,255,font=f,anchor='mm');y+=78
  else:
    for q,y,z,g in(('YAKSHA',y0,118,12),('PRASHNA',y0+125,118,12)):
      f=CIN(z,600);ws=[d.textlength(c,font=f)+g for c in q];x=(W-sum(ws)+g)/2
      for c,wd in zip(q,ws):d.text((x,y),c,255,font=f,anchor='ls');x+=wd
    d.line((W/2-170,y0+170,W/2+170,y0+170),170,2);d.text((W/2,y0+225),'From the Mahabharata',255,font=COR(56,500),anchor='mm')
  a=np.asarray(L).astype(f32)/255;return a,cv2.GaussianBlur(a,(0,0),15)
SUB=json.load(open('sub.json'))
VG=(1-.42*np.clip((((XX-W/2)/(W/2))**2*.6+((YY-H/2)/(H/2))**2*.75-.35),0,1.3)**1.3)[...,None]
GR=np.random.default_rng(9).normal(0,1,(H+64,W+64,1)).astype(f32);GR=cv2.GaussianBlur(GR,(0,0),.7)[...,None]
def frame(n):
  t=n/FPS;x=shot(t).astype(f32);s=cv2.resize(np.clip(x,0,3),(W//4,H//4),interpolation=cv2.INTER_AREA);hi=np.clip(s-.74,0,2)
  x=x+cv2.resize(cv2.GaussianBlur(hi,(0,0),6)*.5+cv2.GaussianBlur(hi,(0,0),22)*.5,(W,H))*.5;x=x*VG;x=np.where(x>.8,.8+.2*np.tanh((x-.8)/.2),x)
  i=max(j for j in range(len(S)-1) if t>=S[j])+1
  for a,b,l in SUB:
    nx=min([q[0] for q in SUB if q[0]>a]+[99]);e=min(b+.35,nx-.04)
    if a-.05<t<e:
      k=ss(t,a-.05,a+.22)*(1-ss(t,e-.2,e));m,g=text(l,CAPY.get(i,1480));x=x*(1-.62*np.clip(g[...,None]*2.6,0,1)**.8*k);x=x*(1-m[...,None]*k)+np.array([.99,.94,.84],f32)*m[...,None]*k
  if t>63.0:
    k=ss(t,63.1,64.0);m,g=text('T',TY,'t');x=x*(1-.6*np.clip(g[...,None]*2.2,0,1)*k);x=x*(1-m[...,None]*k)+np.array([1.,.88,.58],f32)*m[...,None]*k+g[...,None]*WARM*k*.3
  x=x*ss(t,-.25,.3)*(1-ss(t,65.9,66.45));r=RN[n%1200];ox,oy=int(r[0]*63),int(r[1]*63);x=x+GR[oy:oy+H,ox:ox+W]*.016;return (x.clip(0,1)*255+.5).astype(np.uint8)
if __name__=='__main__':
  if sys.argv[1]=='still':
    for s in sys.argv[2:]:cv2.imwrite(f'v_{float(s):05.1f}.jpg',frame(int(float(s)*FPS))[:,:,::-1],[1,92])
  else:
    a,b,o=int(sys.argv[2]),int(sys.argv[3]),sys.argv[4]
    p=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r',str(FPS),'-i','-','-c:v','libx264','-preset','medium','-crf','15','-pix_fmt','yuv420p','-threads','1',o],stdin=subprocess.PIPE)
    for n in range(a,b):p.stdin.write(frame(n).tobytes())
    p.stdin.close();p.wait()
