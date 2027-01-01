CAPY={1:330,2:1560,3:330,4:330,5:330,6:1640,7:1520,8:330,9:1500,10:1600,11:1480,12:1660,13:1740,14:1560,15:1080};TY=1000
FL={12:[(.152,.315,1.),(.573,.32,1.7)]}
WATER.update({1:[(.25,.5),(1,.5),(1,.64),(.62,.66),(.3,.6)],4:[(0,.5),(.3,.62),(.7,.6),(1,.5),(1,1),(0,1)],5:[(0,.16),(1,.16),(1,.36),(.5,.37),(0,.3)],6:[(0,.52),(.38,.52),(.36,.68),(0,.72)],8:[(0,.47),(.2,.47),(.3,.72),(.6,.9),(1,1),(0,1)],
9:[(.1,.79),(.9,.79),(.9,.92),(.58,.9),(.56,.79),(.45,.79),(.45,.9),(.1,.92)],13:[(0,.82),(.36,.82),(.36,1),(0,1)],15:[(0,.16),(1,.16),(1,.36),(.5,.37),(0,.3)]})
def ripple(x,cx,cy,l,g,w=520.):
  r=np.sqrt((XX-cx)**2+((YY-cy)*2.3)**2);e=0
  for a in(0.,1.1,2.2):
    q=l-a
    if q>0:e=e+np.exp(-((r-q*230)/20)**2)*np.exp(-q*.9)
  return x+(e*g)[...,None]*GOLD if np.ndim(e) else x
def fx_(k,t,u,l,x,z,px):
  if k==1:x=fog(x,z,t,.55);return x+motes(t,46,GOLD,.7,.02,seed=3)
  if k==2:return fog(x,z,t,.4)
  if k==3:sx,sy=px(.62,-.05);return x*(.96+.05*np.sin(l))+rays(sx,sy,t,1.2,1100)*GOLD*.34*(1-.7*z)+motes(t,80,GOLD,.9,.03,seed=8)
  if k==4:
    cx,cy=px(.54,.765);x=ripple(x,cx,cy,l,.30);w=ss(l,2.7,3.3);return x*(1-.28*w)+radial(cx,cy,520,1.4)*TEAL*.16*w*(1+.3*np.sin(l*6))+motes(t,40,TEAL,.6,.03,seed=70)
  if k==5:return fog(x*(1-.18*ss(u)),z*0+.25,t,.34,TEAL*.6)+motes(t,40,GOLD,.45,.02,seed=14)
  if k==6:fx0,fy0=px(.25,.1);return fog(x,z,t,.4)+radial(*px(.47,.32),330,1.5)*GOLD*.10*ss(u,.3,.9)+rays(fx0,fy0,t,1.3,900)*GOLD*.16*ss(u,.3,.9)+motes(t,70,GOLD,.5+.5*u,.03,seed=51)
  if k==7:
    cx,cy=px(.52,.64);g=ss(l,1.7,2.1);h=rays(cx,cy,t*2.5,1.1,900)*GOLD*(.22+.5*g)
    return x*(1+.10*np.sin(l*5))+h+radial(cx,cy,300+260*g,1.3)*GOLD*(.08+.22*g)+motes(t,130,GOLD,1.,.26,seed=5)
  if k==8:
    b=x*np.clip((x[...,:1]-x[...,2:3]-.28)*3,0,1);return x+b*(.34*(flick(t)-1)*3+.12)+motes(t,55,WARM,.7,.05,seed=90)
  if k==9:
    ex,ey=px(.588,.104);p=.6+.4*np.sin(l*3);return fog(x,z,t,.62)+radial(ex,ey,26,1.3)*GOLD*.9*p+radial(ex,ey,150,1.4)*GOLD*.13*p+rays(*px(.55,.3),t,1.3,900)*TEAL*.16*(1-z)+motes(t,60,GOLD,.7,.03,seed=21)
  if k==10:
    gx,gy=px(.38,.3);d=np.exp(-((XX-px(.32 if l<1.4 else .72,0)[0])/430)**2)[...,None];return x*(.66+.44*d)+radial(gx,gy,520,1.5)*GOLD*.10*(1+.3*np.sin(l*2.3))*(1-z)+motes(t,90,WARM,.8,.10,seed=44)
  if k==11:fx0,fy0=px(.38,.24);g=ss(u,.1,.8);return x*(.72+.34*g)+radial(fx0,fy0,420,1.5)*GOLD*.20*g+rays(W*.85,-120,t,1.2,1200)*GOLD*.26*g+motes(t,80,GOLD,g,.03,seed=61)
  if k==12:
    f=0
    for n,(p,q,s) in enumerate(FL[12]):cx,cy=px(p,q);g=1. if n==0 else .35+.65*ss(l,2.3,3.0);f=f+radial(cx,cy,230,1.3)*WARM*(.26 if n==0 else .38)*g*flick(t,s)+radial(cx,cy,620,1.5)*WARM*.10*g
    return x*.94+f+motes(t,60,WARM,.8,.06,seed=27)
  if k==13:
    hx,hy=px(.507,.19);x=x*(1+.06*np.sin(l*1.5))+rays(hx,hy,t,1.2,900)*GOLD*.42*(1-.85*z)+radial(hx,hy,430,1.5)*GOLD*.08;return x+motes(t,120,GOLD,.9,.045,seed=33)+np.array([1.5,1.3,.95],f32)*(1-ss(l,0,.8))**1.8
  if k==14:sx,sy=px(.3,.12);return x+rays(sx,sy,t,1.2,1200)*GOLD*.22*(1-.8*z)+motes(t,100,GOLD,.9,.04,seed=77)+np.array([1.2,1.,.7],f32)*(1-ss(l,0,.6))**1.6*.8
  sx,sy=px(.52,.27);return x*(.97+.03*np.sin(l))+rays(sx,sy,t,1.2,1200)*GOLD*.16+motes(t,90,GOLD,.9,.035,seed=12)
