"""Vertical 9:16 cut. Reuses film.py's engine and timing; every shot is reframed."""
_s=open('film.py').read().split("if __name__")[0]
for a,b in (('W,H,FPS,DUR=1920,1080','W,H,FPS,DUR=1080,1920'),("lx=(light[0]-XX[::4,::4])/W;ly=(light[1]-YY[::4,::4])/W","lx=(light[0]-XX[::4,::4])/1600;ly=(light[1]-YY[::4,::4])/1600"),("(hY+80).astype(f32)","(hY*.62+80).astype(f32)")):
  assert a in _s,a
  _s=_s.replace(a,b)
exec(_s)
def group(t,fx,fy,zoom,cam,b,bgp,on,blur,q=1.):
  """the three saints; q<1 uses a smaller copy of the painting for wide views"""
  bg=plate(t,*bgp,(cam[0]*.35,0),on,blur,b=b);w,h=int(3072*q),int(2048*q);z=depth('lineup_z.png',h,w,9)
  def sway(u,v):
    k=np.exp(-(((u-.90)/.075)**2+((v-.58)/.16)**2))*np.clip((u-.80)/.1,0,1);h2=np.exp(-(((u-.755)/.07)**2+((v-.11)/.07)**2))*np.clip(abs(u-.742)/.04-.6,0,1)
    return k*.0055*np.sin(2.6*t-u*34+v*9)+h2*.0016*np.sin(2.1*t+v*50),k*.0045*np.sin(3.1*t-u*40)
  m=smap(w,h,fx,fy,zoom,cam,z,30,sway);a=lin(samp(img('up/lineup.png',q),m,cv2.BORDER_REPLICATE));al=ss(samp(gray('lineup_m.png',h,w),m,cv2.BORDER_CONSTANT),.12,.92)[...,None]
  return bg,a,al,samp(z,(m[0]*z.shape[1]/w,m[1]*z.shape[0]/h),cv2.BORDER_REPLICATE),m,w
def px(u,v,fx,fy,zo,asp):return W/2+(u-fx)*zo,H/2+(v-fy)*zo*asp
def feet(x,fx,fy,zo,k):
  for u,r in((.242,.085),(.483,.11),(.752,.095)):
    cx,cy=px(u,.967,fx,fy,zo,2/3);x=x*(1-k*np.exp(-((XX-cx)/(r*zo))**2-((YY-cy)/(.018*zo))**2)[...,None])
  return x
def shot(t):
  i=max(k for k in range(len(S)-1) if t>=S[k] or k==0);u=(t-S[i])/(S[i+1]-S[i]);b=bolt(t);BL=np.array([.05,.08,.16],f32)
  if i==0:
    on=(.62*(1-ss(t,4.9,5.5)))*(1-.5*np.exp(-((t-4.5)/.13)**2))*(1-.35*np.exp(-((t-3.4)/.1)**2))
    x=plate(t,.205+.06*u,.5,2990+160*u,(-60+120*u,0),on,0,60,.9,b);x=x+mist(t)*BL*(1+3*b)
    return x+rain(t,260,80,1.7,.42*(1+b),1)+rain(t,40,220,2.4,.30*(1+b),3,seed=400)
  if i==1:
    fx,fy,zo=.25-.008*u,.365,4000+200*u;bg,a,al,z,m,w=group(t,fx,fy,zo,(-45+85*u,6),b,(.30,.46,3250),0,7)
    al=al*(1-ss(m[0]/w,.353,.366))[...,None];f=stormfig(a,z,b,(900,150));x=over(bg+rain(t,170,70,1.7,.36,1)+mist(t)*BL*.6,f,al);return x+rain(t,36,230,2.5,.3,3,seed=300)
  if i in(2,3):
    n=('bhooface','peyface')[i-2];zo=(1800,1950)[i-2]+90*u;fy=(.935-H/2/zo,.5)[i-2]
    im,al,z,_=face(n,t,(.50,.47)[i-2],fy,zo,((-1,1)[i-2]*(-40+80*u),6),hair=i==3)
    bg=plate(t,(.66,.36)[i-2]+.01*u,.48,3250,(0,0),0,15,b=b)+rain(t,200,90,1.7,.40,1,seed=100*i)
    return over(bg,stormfig(im,z,b,((950,120),(120,120))[i-2]),al)+rain(t,32,240,2.6,.28,3,seed=200*i)
  if i==4:
    fx,zo=.552,1190+70*u;fy=.967-(1640-H/2)/(zo*2/3);bg,a,al,z,m,w=group(t,fx,fy,zo,(-30+60*u,0),b,(.50,.5,3000+110*u),0,1.5,.5)
    bg=feet(bg+mist(t)*BL,fx,fy,zo,.6);return over(bg+rain(t,240,70,1.7,.36,1),stormfig(a,z,b,(900,300))*1.12,al)+rain(t,36,220,2.5,.28,3,seed=77)
  if i==5:
    g=ss(u,.16,1.);fx,fy,zo=.360,.5,2910+150*u;L=px(.372,.30,fx,fy,zo,2/3);bg,a,al,z,m,w=group(t,fx,fy,zo,(36-72*u,0),b,(.43,.5,3050),0,10)
    k=g*flick(t*.35);f=stormfig(a,z,b)*(1-.75*min(k,1))+a*(np.array([1.12,.93,.70],f32)*(.28+.85*shade(z,L,7)))*k
    bg=bg+radial(*L,380+260*g,1.3)*GOLD*g*.8+rays(*L,t,.9,560)*GOLD*g*.38+rain(t,180,70,1.7,.34*(1-.6*g),1)
    return over(bg,f,al)+radial(*L,330,1.3)*GOLD*g*.16+motes(t,120,GOLD,g,.05,att=(L[0],L[1],.35))
  if i==6:
    w,h=2244,2804;z=depth('poiclose_z.png',h,w,12);zo=1565+100*u;fx,fy=.640-.004*u,.5;m=smap(w,h,fx,fy,zo,(-30+60*u,0),z,46)
    on=ss(t,28.0,29.6);o=lin(samp(img('poiclose_off.png'),m,cv2.BORDER_REPLICATE));a=lin(samp(img('up/poiclose.png'),m,cv2.BORDER_REPLICATE));zs=samp(z,(m[0]*z.shape[1]/w,m[1]*z.shape[0]/h),cv2.BORDER_REPLICATE)
    fl=samp(gray('poiclose_fl.png',h,w),m,cv2.BORDER_REPLICATE)[...,None];lx,ly=px(.90,.205,fx,fy,zo,h/w);f=flick(t);s=shade(zs,(lx,ly),8)
    x=grade(o,(.50,.66,1.05),.45,1.08)*(.45+.5*s)*(1-on)+(o+(a-o)*np.clip(on*1.4-.2,0,1))*(.50+.55*s*f+.18)*on
    g=cv2.resize(cv2.GaussianBlur(cv2.resize(fl,(W//8,H//8),interpolation=cv2.INTER_AREA),(0,0),13),(W,H))[...,None]
    sp=ss(t,27.5,28.1)*(1-ss(t,28.3,29.2));return x+g*WARM*on*f*1.15+radial(lx,ly,620,1.4)*WARM*.2*on*f+radial(lx,ly,70,1.5)*GOLD*sp*1.5+motes(t,70,WARM,.8*on,.05)
  if i==7:
    zo=1950+110*u;fx,fy=.545,.5;im,al,z,m=face('bhoopray',t,fx,fy,zo,(34-68*u,0));g=ss(u,.05,.75);L=px(.575,.84,fx,fy,zo,1)
    bg=plate(t,.56,.48,3100,(0,0),1.,17)*(.30+.30*g)*np.array([1.05,.85,.7],f32);s=shade(z,L,8);f=grade(im,(.55,.55,.66),.8)*(.35+.25*(1-g))+im*(np.array([1.0,.92,.78],f32)*(.34+.72*s))*g*flick(t)
    x=over(bg+radial(W*.5,H*.45,820,1.6)*WARM*.30*g,f,al);return x+radial(*L,260+60*g,1.3)*GOLD*g*.30*flick(t,2)+motes(t,80,GOLD,.9*g,.07,seed=90,att=(L[0],L[1],.15))
  if i==8:
    im,al,z,m=face('peyup',t,.535,.5,1950+190*u,(-40+80*u,0),hair=True);g=ss(u,.05,.9);lx=W*.92;s=shade(z,(lx,-60),8)
    bg=plate(t,.60,.48,3050,(0,0),1.,17)*np.array([.42,.33,.27],f32)+rays(lx,-80,t,1.,1100)*GOLD*g*.55+radial(lx,-60,900,1.4)*GOLD*g*.9
    f=im*np.array([1.06,.95,.80],f32)*(.36+.24*g+.85*s*(.25+g));return over(bg,f,al)+rays(lx,-80,t,1.3,1000)*GOLD*g*.16+motes(t,90,GOLD,g,.06,seed=40)+ss(t,39.7,40.6)**2*np.array([1.5,1.3,.95],f32)
  if i==9:
    w,h=2048,3072;z=depth('perfull_z.png',h,w,7);q=ss(u,.03,.72);zo=2050*(1300/2050)**q;vis=H/(zo*1.5);f0=1-vis/2-.004;fy=f0+(.5-f0)*q**.8
    m=smap(w,h,.5,fy,zo,(-26+52*u,0),z,40);a=lin(samp(img('up/perfull.png'),m,cv2.BORDER_REPLICATE));al=samp(gray('perfull_m.png',h,w),m,cv2.BORDER_CONSTANT)[...,None]
    hx,hy=px(.5,.16,.5,fy,zo,1.5);p=.85+.15*np.sin(t*1.3);x=a+(rays(hx,hy,t,1.2,850)*GOLD*.80+radial(hx,hy,430,1.5)*GOLD*.24*p)*(1-al*.93)
    return (x+motes(t,130,GOLD,.9,.045,seed=33))*1.04+np.array([1.5,1.3,.95],f32)*(1-ss(u,0,.16))**1.6
  if i==10:
    w,h=2244,2804;z=depth('perclose_z.png',h,w,7);zo=1900+120*u;fx=.478;fy=H/2/(zo*h/w)+.003;m=smap(w,h,fx,fy,zo,(32-64*u,0),z,46);x=lin(samp(img('up/perclose.png'),m,cv2.BORDER_REPLICATE))
    al=samp(gray('perclose_m.png',h,w),m,cv2.BORDER_CONSTANT)[...,None];hx,hy=px(.50,.17,fx,fy,zo,h/w);x=x+(rays(hx,hy,t,1.2,950)*GOLD*.8+radial(hx,hy,540,1.5)*GOLD*.2)*(1-al*.95)
    x=x+radial(*px(.553,.478,fx,fy,zo,h/w),60,1.3)*np.array([1,.45,.35],f32)*.35*(.6+.4*np.sin(t*2.2));return x*1.03+motes(t,110,GOLD,.9,.045,seed=12)
  v=(t-S[11])/(S[13]-S[11]);e=ss(v);fx,zo=.552,1270-80*e;fy=.967-(1660-H/2)/(zo*2/3);bg,a,al,z,m,w=group(t,fx,fy,zo,(30-60*v,0),0,(.47,.5,3130-140*e),1,1.5,.5)
  f=a*(.74+.45*shade(z,(W*.5,500),6))*np.array([1.05,.98,.9],f32);x=over(feet(bg,fx,fy,zo,.6)+rays(W*.56,-140,t,1.2,1300)*GOLD*.55,f,al)+rays(W*.56,-140,t,1.5,1100)*GOLD*.10+motes(t,120,GOLD,.9,.04,seed=60)
  x=x+np.array([1.2,1.,.7],f32)*(1-ss(t,54.6,55.3))*.9
  if t>61.8:
    k=ss(t,61.8,63.0);y=cv2.resize(cv2.GaussianBlur(cv2.resize(np.clip(x,0,2),(W//4,H//4),interpolation=cv2.INTER_AREA),(0,0),1+11*k),(W,H));x=(x*(1-k)+y*k)*(1-.68*k)
  return x
@functools.lru_cache(8)
def text(lines,kind):
  L=Image.new('L',(W,H));d=ImageDraw.Draw(L)
  if kind=='sub':
    f=COR(66,650);y=(640 if lines[0].startswith(('Three saints','Three strangers')) else 1455)-(len(lines)-1)*37
    for s in lines:assert d.textlength(s,font=f)<880,s;d.text((W/2,y),s,255,font=f,anchor='mm');y+=74
  else:
    for s,y,z,g in(('THE LAMP AT',770,70,8),('THIRUKOVALUR',885,100,7)):
      f=CIN(z,600);ws=[d.textlength(c,font=f)+g for c in s];x=(W-sum(ws)+g)/2;assert x>70
      for c,wd in zip(s,ws):d.text((x,y),c,255,font=f,anchor='ls');x+=wd
    d.line((W/2-170,945,W/2+170,945),170,2);d.text((W/2,1010),lines[1],255,font=COR(58,500),anchor='mm')
  a=np.asarray(L).astype(f32)/255;return a,cv2.GaussianBlur(a,(0,0),10)
T={"Poigai Alvar came first, looking for shelter.":("Poigai Alvar came first,","looking for shelter."),"Three strangers, in a space made for one.":("Three strangers,","in a space made for one."),"And in the darkness, they felt a fourth.":("And in the darkness,","they felt a fourth."),"Poigai lit a lamp with the world itself.":("Poigai lit a lamp","with the world itself."),"Bhoothathalvar lit a lamp with love.":("Bhoothathalvar lit a lamp","with love."),"And in that light, Peyalvar saw the Lord.":("And in that light,","Peyalvar saw the Lord."),"One night, in a great storm,":("One night, in a great storm,","every lamp in Thirukovalur","went dark.")}
SUB=[(a,b,T.get(l[0],("\u201cI have seen Lakshmi;","I have seen the golden form.\u201d") if 'Lakshmi' in l[0] else l)) for a,b,l in SUB]
if __name__=='__main__':
  if sys.argv[1]=='still':
    for s in sys.argv[2:]:cv2.imwrite(f'v_{float(s):05.1f}.jpg',frame(int(float(s)*FPS))[:,:,::-1],[1,92])
  else:
    a,b,o=int(sys.argv[2]),int(sys.argv[3]),sys.argv[4]
    p=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r',str(FPS),'-i','-','-c:v','libx264','-preset','medium','-crf','15','-pix_fmt','yuv420p','-threads','1',o],stdin=subprocess.PIPE)
    for n in range(a,b):p.stdin.write(frame(n).tobytes())
    p.stdin.close();p.wait()
