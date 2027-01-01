import numpy as np,cv2,sys,subprocess,functools
from PIL import Image,ImageDraw,ImageFont
cv2.setNumThreads(1)
W,H,FPS,DUR=1920,1080,24,67.0
S=[0,6.6,10.8,13.8,16.6,21.0,26.0,31.2,35.8,40.6,49.6,54.6,62.6,67.0]
f32=np.float32
YY,XX=np.mgrid[0:H,0:W].astype(f32)
hY,hX=np.mgrid[0:H//2,0:W//2].astype(f32)*2
ss=lambda x,a=0.,b=1.:(lambda q:q*q*(3-2*q))(np.clip((x-a)/(b-a),0,1))
def lin(x):return (x.astype(f32)/255)
@functools.lru_cache(3)
def img(n,s=1.0):
  a=cv2.imread(n)[:,:,::-1]
  return cv2.resize(a,None,fx=s,fy=s,interpolation=cv2.INTER_AREA) if s!=1 else a.copy()
@functools.lru_cache(3)
def gray(n,h,w):
  a=cv2.imread(n,cv2.IMREAD_UNCHANGED).astype(f32);a/=65535 if n.endswith('_z.png') else 255
  return cv2.resize(a,(w,h),interpolation=cv2.INTER_LINEAR)
@functools.lru_cache(3)
def depth(n,h,w,sig):
  z=gray(n,1024 if h>=w*0 else h,int(1024*w/h));return cv2.GaussianBlur(z,(0,0),sig)
def smap(w,h,fx,fy,zoom,cam=(0,0),z=None,rel=0,sway=None):
  """output->source maps. (fx,fy)=source point (0..1) at frame centre, zoom=output px per source-width unit"""
  sc=zoom/w;rel=rel/45.
  u=(hX-W/2)/sc+fx*w;v=(hY-H/2)/sc+fy*h
  if z is not None:
    zh,zw=z.shape
    for _ in range(2):
      d=cv2.remap(z,(u*zw/w).astype(f32),(v*zh/h).astype(f32),cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE)
      u=(hX-W/2)/sc+fx*w+cam[0]*rel*(d-.5)/sc;v=(hY-H/2)/sc+fy*h+cam[1]*rel*(d-.5)/sc
  if sway is not None:du,dv=sway(u/w,v/h);u=u+du*w;v=v+dv*w
  up=lambda q:cv2.resize(q.astype(f32),(W,H),interpolation=cv2.INTER_LINEAR)
  # half-res grid sits on even pixels: correct the half-pixel offset of resize
  return up(u)+.5/sc*0,up(v)
def samp(a,m,b=cv2.BORDER_REFLECT_101,bv=0):return cv2.remap(a,np.asarray(m[0],f32),np.asarray(m[1],f32),cv2.INTER_CUBIC if a.ndim==3 else cv2.INTER_LINEAR,borderMode=b,borderValue=bv)
def grade(x,tint,sat=1.,gam=1.):
  l=(x@np.array([.3,.59,.11],f32))[...,None];y=l+(x-l)*sat
  if gam!=1:y=np.maximum(y,0)**gam
  return y*np.array(tint,f32)
def shade(z,light,k=6.):
  """soft relief light from a screen-space position using the depth map as a surface"""
  q=cv2.GaussianBlur(z[::4,::4],(0,0),3);gx=cv2.Sobel(q,cv2.CV_32F,1,0)*k;gy=cv2.Sobel(q,cv2.CV_32F,0,1)*k
  lx=(light[0]-XX[::4,::4])/W;ly=(light[1]-YY[::4,::4])/W;d2=lx*lx+ly*ly;n=np.sqrt(1+gx*gx+gy*gy);r=np.sqrt(d2+.09)
  s=np.clip((-gx*lx-gy*ly+.3)/(n*r),0,1.6)/(1+5*d2)
  return cv2.resize(s,(W,H),interpolation=cv2.INTER_LINEAR)[...,None]
def radial(x,y,r,p=2.):return np.exp(-(((XX-x)**2+(YY-y)**2)/(r*r))**(p/2))[...,None]
def flick(t,s=0):return 1+.10*np.sin(t*11.3+s)+.07*np.sin(t*23.1+2*s)+.05*np.sin(t*37+s*3)
def bolt(t):
  e=0
  for a,g in((.5,1.),(.72,.6),(3.1,.35),(6.62,.9),(6.85,.5),(9.2,.25),(10.84,.9),(11.02,.5),(13.84,1.),(14.05,.6),(16.64,.8),(18.9,.4),(19.05,.3)):
    if t>=a:e+=g*np.exp(-(t-a)*9)
  return e
RN=np.random.default_rng(11).random((1200,8)).astype(f32)
def rain(t,n,ln,sp,br,wd=1,sl=.10,seed=0):
  L=np.zeros((H,W),np.uint8)
  for i in range(n):
    r=RN[(i+seed)%1200];y=((r[0]+t*sp*(.8+.4*r[1]))%1.0)*(H+2*ln)-ln;cyc=int(r[0]+t*sp*(.8+.4*r[1]));x=((r[2]+cyc*.377)%1)*(W+200)-100-y*sl
    l=ln*(.7+.6*r[3]);cv2.line(L,(int(x*8),int(y*8)),(int((x-l*sl)*8),int((y+l)*8)),int(255*br*(.4+.6*r[4])),wd,cv2.LINE_AA,3)
  L=cv2.GaussianBlur(L,(0,0),.8+wd*.5);return L.astype(f32)[...,None]/255*np.array([.62,.78,1.],f32)
def motes(t,n,col,g=1.,up=.03,seed=0,big=1.,att=None):
  h,w=H//2,W//2;L=np.zeros((h,w),f32)
  for i in range(n):
    r=RN[(i*7+seed)%1200];q=r[0]+t*up*(.5+r[1]);y=(1-q%1)*h*1.1-.05*h;x=((r[2]+int(q)*.31)%1)*w+np.sin(t*(.3+.7*r[3])+6.3*r[4])*26
    if att:
      k=att[2];x+=(att[0]/2-x)*k*(.4+.6*r[5]);y+=(att[1]/2-y)*k*(.4+.6*r[6])
    R=(1+5*r[5]**5*3)*big;a=g*(.5+.5*np.sin(t*(1+2*r[6])+9*r[7]))*(.9 if R<3 else .16);m=int(R*2+3);xi,yi=int(x),int(y)
    if m<xi<w-m and m<yi<h-m:
      yy,xx=np.mgrid[-m:m+1,-m:m+1];L[yi-m:yi+m+1,xi-m:xi+m+1]+=a*np.exp(-((xx-(x-xi))**2+(yy-(y-yi))**2)/(R*R))
  return cv2.resize(L,(W,H),interpolation=cv2.INTER_LINEAR)[...,None]*np.array(col,f32)
NZ=np.tile(np.random.default_rng(3).random((64,2048)).astype(f32),(1,3));NZ=cv2.GaussianBlur(NZ,(0,0),5)[:,2048:4096];NZ=(NZ-NZ.min())/(NZ.max()-NZ.min())
MIST=sum(cv2.resize(np.random.default_rng(20+i).random((5*2**i,9*2**i)).astype(f32),(2400,1350),interpolation=cv2.INTER_CUBIC)/2**i for i in range(5));MIST=np.clip((MIST-MIST.min())/(MIST.max()-MIST.min())*1.7-.45,0,1)
def mist(t,v=30):
  x=(hX*1.0+t*v)%2400;x=np.minimum(x,2399-x)*1.9%2399;return cv2.resize(cv2.remap(MIST,x.astype(f32),(hY+80).astype(f32),cv2.INTER_LINEAR),(W,H))[...,None]
def rays(cx,cy,t,pw=1.6,fall=900):
  dx=hX-cx;dy=hY-cy;a=(np.arctan2(dy,dx)/(2*np.pi)%1)*2048;r=np.sqrt(dx*dx+dy*dy)
  m=lambda row:cv2.remap(NZ,a.astype(f32),np.full(a.shape,row,f32),cv2.INTER_LINEAR,borderMode=cv2.BORDER_WRAP)
  q=m(10+4*np.sin(t*.25))*m(40+5*np.sin(t*.19+1));q=np.clip(q*2.2,0,1.5)**pw*np.exp(-r/fall);return cv2.resize(q,(W,H))[...,None]
WARM=np.array([1.,.66,.28],f32);GOLD=np.array([1.,.80,.42],f32)
def over(bg,fg,a):return bg*(1-a)+fg*a
def cut(name,m,feather=0):
  a=samp(img(f'up/{name}.png'),m,cv2.BORDER_REPLICATE);im=lin(a)
  al=cv2.imread(f'{name}_m.png',0) if 0 else gray(f'{name}_m.png',*img(f'up/{name}.png').shape[:2]);h,w=al.shape
  al=samp(al,m,cv2.BORDER_CONSTANT);al=ss(al,.12,.92)
  if feather:al=al*ss(m[0]/w,0.0,feather)*ss(1-m[0]/w,0.0,feather)
  return im,al[...,None]
def zmap(name,m,w,h):
  z=depth(f'{name}_z.png',h,w,3);return samp(z,(m[0]*z.shape[1]/w,m[1]*z.shape[0]/h),cv2.BORDER_REPLICATE)
def plate(t,fx,fy,zoom,cam,on,blur=0,rel=26,cool=1.,b=0.):
  w,h=3072,2048;z=depth('plate_z.png',h,w,8);m=smap(w,h,fx,fy,zoom,cam,z,rel)
  o=lin(samp(img('plate_off.png'),m));cold=grade(o,(.30,.48,.86),.25,1.1)*(cool+b*2.6)
  if on>0:
    fl=samp(gray('plate_fl.png',h,w),m)[...,None];a=lin(samp(img('plate_on.png'),m));f=flick(t);hot=a*(.72+.28*f)
    x=cold*(1-on)+hot*on
    g=cv2.GaussianBlur(cv2.resize(fl,(W//8,H//8),interpolation=cv2.INTER_AREA),(0,0),14);x=x+cv2.resize(g,(W,H))[...,None]*WARM*on*f*2.2
  else:x=cold
  if blur:x=cv2.resize(cv2.GaussianBlur(cv2.resize(x,(W//2,H//2),interpolation=cv2.INTER_AREA),(0,0),blur/2),(W,H),interpolation=cv2.INTER_LINEAR)
  return x
def stormfig(im,z,b,key=(1500,200),warm=0.):
  c=grade(im,(.62,.80,1.22),.50,1.05);s=shade(z,key);return c*(.42+.95*s+b*(1.2*s+.4))+im*warm
def lineup(t,fx,fy,zoom,cam,gold,b,on,blur,rel=34,light=None,bgk=.82):
  bg=plate(t,.5+(fx-.5)*bgk,.5+(fy-.5)*bgk,zoom*bgk**.3,(cam[0]*.35,cam[1]*.35),on,blur,b=b)
  w,h=3072,2048;z=depth('lineup_z.png',h,w,9)
  def sway(u,v):
    k=np.exp(-(((u-.90)/.075)**2+((v-.58)/.16)**2))*np.clip((u-.80)/.1,0,1);h2=np.exp(-(((u-.755)/.07)**2+((v-.11)/.07)**2))*np.clip(abs(u-.742)/.04-.6,0,1)
    return k*.0055*np.sin(2.6*t-u*34+v*9)+h2*.0016*np.sin(2.1*t+v*50),k*.0045*np.sin(3.1*t-u*40)
  m=smap(w,h,fx,fy,zoom,cam,z,rel,sway);im,al=cut('lineup',m);zs=zmap('lineup',m,w,h)
  f=stormfig(im,zs,b)
  if gold>0:
    lx,ly=light or (W/2,H*.45);s=shade(zs,(lx,ly),7);f=f*(1-.75*min(gold,1))+im*(np.array([1.12,.93,.70],f32)*(.26+.85*s))*gold
  return bg,f,al,m
def face(name,t,fx,fy,zoom,cam,feather=.13,rel=40,hair=None):
  w,h=2048,2048;z=depth(f'{name}_z.png',h,w,14)
  def sway(u,v):
    k=np.clip((.36-u)/.25,0,1)+np.clip((u-.74)/.2,0,1)*np.clip((.5-v)/.1,0,1);k=k*np.clip((.95-v)/.2,0,1)
    return k*.007*np.sin(1.9*t+v*11+u*6),k*.004*np.sin(2.4*t+u*15)
  br=lambda u,v:(0*u,.0012*np.sin(t*1.5)*np.clip((v-.55)/.3,0,1))
  m=smap(w,h,fx,fy,zoom,cam,z,rel,sway if hair else br);im,al=cut(name,m,feather);return im,al,zmap(name,m,w,h),m
def shot(t):
  i=max(k for k in range(len(S)-1) if t>=S[k] or k==0);u=(t-S[i])/(S[i+1]-S[i]);b=bolt(t);dr=np.sin(t*.5)
  if i==0:
    on=(.62*(1-ss(t,4.9,5.5)))*(1-.5*np.exp(-((t-4.5)/.13)**2))*(1-.35*np.exp(-((t-3.4)/.1)**2))
    x=plate(t,.43+.035*u,.49,2080+330*u,(-60+120*u,10*dr),on,0,60,.8,b);x=x+mist(t)*np.array([.05,.08,.15],f32)*(1+3*b)
    return x+rain(t,260,70,2.1,.42*(1+b),1)+rain(t,46,190,3.1,.30*(1+b),3,seed=400)
  if i==1:
    bg,f,al,_=lineup(t,.262-.012*u,.196,4050+230*u,(-50+95*u,8),0,b,0,7);al=al*(1-ss(_[0]/3072,.353,.366))[...,None];x=over(bg+rain(t,170,60,2.,.36,1)+mist(t)*np.array([.03,.05,.10],f32),f,al);return x+rain(t,40,200,3.2,.3,3,seed=300)
  if i in(2,3):
    n=('bhooface','peyface')[i-2];im,al,z,_=face(n,t,(.50,.50)[i-2]+(-.10 if i==2 else .10)*1,.345,1560+90*u,((-1,1)[i-2]*(-45+90*u),8),hair=i==3)
    bg=plate(t,(.62,.40)[i-2]+.01*u,.45,3300,(0,0),0,15,b=b)+rain(t,200,80,2.1,.40,1,seed=100*i)
    f=stormfig(im,z,b,((1700,150),(250,150))[i-2]);return over(bg,f,al)+rain(t,34,210,3.3,.28,3,seed=200*i)
  if i==4:
    bg,f,al,_=lineup(t,.5,.375,2150+150*u,(-55+110*u,8),0,b,0,4);bg=bg+mist(t)*np.array([.05,.08,.16],f32)
    return over(bg+rain(t,240,60,2.,.38,1),f,al)+rain(t,44,190,3.1,.28,3,seed=77)
  if i==5:
    g=ss(u,.16,1.);L=(W*.385,H*.50);bg,f,al,_=lineup(t,.46,.24,3350+260*u,(40-80*u,6),g*1.0*flick(t*.35),b,0,10,light=L)
    gl=radial(*L,380+260*g,1.3)*GOLD*g;bg=bg+gl*.80+rays(*L,t,.9,520)*GOLD*g*.38+rain(t,200,60,2.,.34*(1-.6*g),1)
    x=over(bg,f,al)+radial(*L,330,1.3)*GOLD*g*.16;return x+motes(t,120,GOLD,g*1.0,.05,att=(L[0],L[1],.35))
  if i==6:
    w,h=2244,2804;z=depth('poiclose_z.png',h,w,12);zo=2240+150*u;m=smap(w,h,.535+.01*u,.195,zo,(-38+76*u,6),z,46)
    on=ss(t,28.0,29.6);o=lin(samp(img('poiclose_off.png'),m,cv2.BORDER_REPLICATE));a=lin(samp(img('up/poiclose.png'),m,cv2.BORDER_REPLICATE));zs=samp(z,(m[0]*z.shape[1]/w,m[1]*z.shape[0]/h),cv2.BORDER_REPLICATE)
    fl=samp(gray('poiclose_fl.png',h,w),m,cv2.BORDER_REPLICATE)[...,None];lx=W/2+(.91-(.535+.01*u))*zo;ly=H/2+(.205-.195)*zo*h/w
    f=flick(t);s=shade(zs,(lx,ly),8);x=grade(o,(.50,.66,1.05),.45,1.08)*(.45+.5*s)*(1-on)+(o+(a-o)*np.clip(on*1.4-.2,0,1))*(.50+.55*s*f+.18)*on
    g=cv2.resize(cv2.GaussianBlur(cv2.resize(fl,(W//8,H//8),interpolation=cv2.INTER_AREA),(0,0),13),(W,H))[...,None]
    x=x+g*WARM*on*f*1.15+radial(lx,ly,620,1.4)*WARM*.22*on*f;sp=ss(t,27.5,28.1)*(1-ss(t,28.3,29.2));x=x+radial(lx,ly,70,1.5)*GOLD*sp*1.5
    return x+motes(t,60,WARM,.8*on,.05)
  if i==7:
    im,al,z,m=face('bhoopray',t,.5,.375,1400+90*u,(38-76*u,6));g=ss(u,.05,.75);L=(W*.53,H*.86)
    bg=plate(t,.56,.42,3000,(0,0),1.,17)*(.30+.30*g)*np.array([1.05,.85,.7],f32);s=shade(z,L,8);f=grade(im,(.55,.55,.66),.8)*(.35+.25*(1-g))+im*(np.array([1.0,.92,.78],f32)*(.34+.72*s))*g*flick(t)
    x=over(bg+radial(W*.5,H*.5,760,1.6)*WARM*.30*g,f,al);return x+radial(*L,260+60*g,1.3)*GOLD*g*.30*flick(t,2)+motes(t,70,GOLD,.9*g,.07,seed=90,att=(L[0],L[1],.15))
  if i==8:
    im,al,z,m=face('peyup',t,.56,.335,1660+190*u,(-45+90*u,-8),hair=True);g=ss(u,.05,.9);L=(W*.86,-60);s=shade(z,L,8)
    bg=plate(t,.60,.35,2900,(0,0),1.,17)*np.array([.42,.33,.27],f32)+rays(W*.86,-80,t,1.,1000)*GOLD*g*.55+radial(W*.86,-60,900,1.4)*GOLD*g*.9
    f=im*np.array([1.06,.95,.80],f32)*(.34+.22*g+.75*s*(.25+g));x=over(bg,f,al)+rays(W*.86,-80,t,1.3,900)*GOLD*g*.16+motes(t,90,GOLD,g,.06,seed=40)
    return x+ss(t,39.7,40.6)**2*np.array([1.5,1.3,.95],f32)
  if i==9:
    w,h=2048,3072;z=depth('perfull_z.png',h,w,7);q=ss(u,.04,.80);zo=1560-150*ss(u,.1,1);fy=.80-.575*q
    def gen(mm):
      a=lin(samp(img('up/perfull.png'),mm,cv2.BORDER_REPLICATE));return a
    m=smap(w,h,.5,fy,zo,(-34+68*u,0),z,40);a=gen(m);e=ss(m[0]/w,.0,.10)*ss(1-m[0]/w,.0,.10)*ss(m[1]/h,-.0,.02)
    big=cv2.resize(cv2.GaussianBlur(cv2.resize(img('up/perfull.png'),(96,144),interpolation=cv2.INTER_AREA),(0,0),7),(2048,3072),interpolation=cv2.INTER_CUBIC);mb=smap(w,h,.5,.5+(fy-.5)*.7,2700);bg=lin(samp(big,mb,cv2.BORDER_REPLICATE))*.55
    x=over(bg,a,e[...,None]);al=samp(gray('perfull_m.png',h,w),m,cv2.BORDER_CONSTANT)[...,None]
    hx,hy=W/2+(.5-.5)*zo,H/2+(.14-fy)*zo*h/w;p=.85+.15*np.sin(t*1.3)
    x=x+(rays(hx,hy+120,t,1.2,1000)*GOLD*.95+radial(hx,hy+80,520,1.5)*GOLD*.28*p)*(1-al*.93);x=x+motes(t,130,GOLD,.9,.045,seed=33)
    return x*1.04+np.array([1.5,1.3,.95],f32)*(1-ss(u,0,.16))**1.6
  if i==10:
    w,h=2244,2804;z=depth('perclose_z.png',h,w,7);zo=1985+115*u;fy=.5*1080/(zo*h/w)+.003;m=smap(w,h,.505,fy,zo,(36-72*u,5),z,46);x=lin(samp(img('up/perclose.png'),m,cv2.BORDER_REPLICATE))
    al=samp(gray('perclose_m.png',h,w),m,cv2.BORDER_CONSTANT)[...,None];hx,hy=W/2+(.50-.505)*zo,H/2+(.17-fy)*zo*h/w
    x=x+(rays(hx,hy,t,1.2,1000)*GOLD*.85+radial(hx,hy,560,1.5)*GOLD*.22)*(1-al*.95)
    jx,jy=W/2+(.553-.505)*zo,H/2+(.478-fy)*zo*h/w;x=x+radial(jx,jy,60,1.3)*np.array([1,.45,.35],f32)*.35*(.6+.4*np.sin(t*2.2))
    return x*1.03+motes(t,110,GOLD,.9,.045,seed=12)
  # closing: three saints in the lit temple, then title
  v=(t-S[11])/(S[13]-S[11]);e=ss(v,0,1);bg,f,al,m=lineup(t,.5,.345+.045*e,2400-310*e,(50-100*v,6),0,0,1,2.5)
  im,_=cut('lineup',m);s=shade(zmap('lineup',m,3072,2048),(W*.55,-80),6);f=im*(.70+.42*s)*np.array([1.05,.98,.9],f32)
  w=W*.57;x=over(bg*1.0+rays(w,-140,t,1.2,1000)*GOLD*.55,f,al)+rays(w,-140,t,1.5,800)*GOLD*.13+motes(t,110,GOLD,.9,.04,seed=60)
  x=x+np.array([1.2,1.,.7],f32)*(1-ss(t,54.6,55.3))*.9
  if t>61.8:
    k=ss(t,61.8,63.0);y=cv2.resize(cv2.GaussianBlur(cv2.resize(np.clip(x,0,2),(W//4,H//4),interpolation=cv2.INTER_AREA),(0,0),1+11*k),(W,H));x=(x*(1-k)+y*k)*(1-.68*k)
  return x
CIN=lambda s,wt:(lambda f:(f.set_variation_by_axes([wt]),f)[1])(ImageFont.truetype('cinzel.ttf',s))
COR=lambda s,wt:(lambda f:(f.set_variation_by_axes([wt]),f)[1])(ImageFont.truetype('corm.ttf',s))
@functools.lru_cache(8)
def text(lines,kind):
  L=Image.new('L',(W,H));d=ImageDraw.Draw(L)
  if kind=='sub':
    f=COR(52,600);y=H-92-(len(lines)-1)*58
    for s in lines:d.text((W/2,y),s,255,font=f,anchor='mm');y+=58
  else:
    f=CIN(92,600);s,g=lines[0],9;ws=[d.textlength(c,font=f)+g for c in s];x=(W-sum(ws))/2
    for c,wd in zip(s,ws):d.text((x,H*.45),c,255,font=f,anchor='ls');x+=wd
    d.line((W/2-210,H*.505,W/2+210,H*.505),170,2);d.text((W/2,H*.565),lines[1],255,font=COR(50,500),anchor='mm')
  a=np.asarray(L).astype(f32)/255;return a,cv2.GaussianBlur(a,(0,0),9)
SUB=[(1.2,6.3,("One night, in a great storm,","every lamp in Thirukovalur went dark.")),(6.95,10.6,("Poigai Alvar came first, looking for shelter.",)),(11.25,13.6,("Then, Bhoothathalvar.",)),(14.3,16.4,("Then, Peyalvar.",)),
(17.1,20.7,("Three strangers, in a space made for one.",)),(21.9,25.2,("And in the darkness, they felt a fourth.",)),(26.9,30.7,("Poigai lit a lamp with the world itself.",)),(31.9,35.3,("Bhoothathalvar lit a lamp with love.",)),(36.3,39.8,("And in that light, Peyalvar saw the Lord.",)),
(46.2,49.4,("\u201cI have seen Lakshmi; I have seen the golden form.\u201d",)),(55.6,60.4,("Three saints. Two lamps.","One light that never went out."))]
VG=(1-.42*np.clip((((XX-W/2)/(W/2))**2*.8+((YY-H/2)/(H/2))**2*.75-.35),0,1.3)**1.3)[...,None]
GR=np.random.default_rng(9).normal(0,1,(H+64,W+64,1)).astype(f32);GR=cv2.GaussianBlur(GR,(0,0),.7)[...,None]
def frame(n):
  t=n/FPS;x=shot(t).astype(f32)
  # dip between storm arrivals keeps cuts hard; bloom, tone, grain
  s=cv2.resize(np.clip(x,0,3),(W//4,H//4),interpolation=cv2.INTER_AREA);hi=np.clip(s-.72,0,2);bl=cv2.GaussianBlur(hi,(0,0),6)*.5+cv2.GaussianBlur(hi,(0,0),22)*.5;x=x+cv2.resize(bl,(W,H))*.55
  x=x*VG;x=np.maximum(x,0);x=np.where(x>.8,.8+.2*(1-np.exp(-(x-.8)/.2)),x);x=x+.05*(x*x*(3-2*x)-x)*4
  for a,b,l in SUB:
    if a-.1<t<b+.5:
      k=ss(t,a-.1,a+.35)*(1-ss(t,b,b+.45));m,g=text(l,'sub');x=x*(1-.62*g[...,None]**.6*k);x=x*(1-m[...,None]*k)+np.array([.99,.94,.84],f32)*m[...,None]*k
  if t>62.6:
    k=ss(t,62.7,64.0);m,g=text(('THE LAMP AT THIRUKOVALUR','Mudhal Alvars'),'t');x=x*(1-m[...,None]*k)+np.array([1.,.86,.55],f32)*m[...,None]*k+g[...,None]*WARM*k*.45
  r=RN[n%1200];ox,oy=int(r[0]*63),int(r[1]*63);x=x+GR[oy:oy+H,ox:ox+W]*.020
  x=x*ss(t,0,.5)*(1-ss(t,65.8,66.9));return (np.clip(x,0,1)*255+.5).astype(np.uint8)
if __name__=='__main__':
  if sys.argv[1]=='still':
    for s in sys.argv[2:]:cv2.imwrite(f'st_{float(s):05.1f}.jpg',frame(int(float(s)*FPS))[:,:,::-1],[1,92])
  else:
    a,b,o=int(sys.argv[2]),int(sys.argv[3]),sys.argv[4]
    p=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r',str(FPS),'-i','-','-c:v','libx264','-preset','medium','-crf','15','-pix_fmt','yuv420p','-threads','1',o],stdin=subprocess.PIPE)
    for n in range(a,b):p.stdin.write(frame(n).tobytes())
    p.stdin.close();p.wait()
