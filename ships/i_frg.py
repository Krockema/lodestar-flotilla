#!/usr/bin/env python3
"""Iskari frigate: a deep-sea squid. Four long arms with elbows carry the guns and turn around the hull. Writes a glTF (needs numpy)."""
import sys
from skin import *
import skin
def body(n,m,X,W,HU,HD,Z=None,k=1,seg=30,st=34,dx=0,c0=True,c1=True,x0=None,x1=None,pw=1):
    Z=Z or [0]*len(X);R=[]
    for x in np.linspace(X[0] if x0 is None else x0,X[-1] if x1 is None else x1,st):
        w,u,d,z=(itp(X,q,x) for q in(W,HU,HD,Z));R.append([(x+dx,w*k*copysign(abs(cos(a))**pw,cos(a)),z+(u if sin(a)>0 else d)*k*sin(a)) for a in np.linspace(0,2*pi,seg,endpoint=False)])
    add(n,m,*fix(*grid(R,cap0=c0,cap1=c1)))
def at(X,W,HU,HD,x,a,k=1,Z=None):
    w,u,d=(itp(X,q,x) for q in(W,HU,HD));z=itp(X,Z,x) if Z else 0;return np.array([x,w*k*cos(a),z+(u if sin(a)>0 else d)*k*sin(a)])
def plate(n,m,P,x0,x1,a0,a1,off=.35,nx=22,na=9,taper=True,wav=0):   # a patch of lighter skin lying on the body
    G=[]
    for i,x in enumerate(np.linspace(x0,x1,nx)):
        t=i/(nx-1);s=sin(pi*t)**.6 if taper else 1;c=(a0+a1)/2+wav*sin(t*9);h=(a1-a0)/2*max(s,.02);G.append([at(*P,x,a)*1.0+off*np.array([0,cos(a),sin(a)]) for a in np.linspace(c-h,c+h,na)])
    V,F=grid(G,closed=False);V=np.array(V);t=V[np.array(F)];nz=np.cross(t[:,1]-t[:,0],t[:,2]-t[:,0]);o=(t.mean(1)*[0,1,1]*nz).sum();return add(n,m,V,F if o>0 else np.array(F)[:,::-1])
def spots(P,L,r=.55):
    for x,a in L:
        for s in(1,-1): p=at(*P,x,a);p[1]*=s;add('spot','glow',*ell(p,(r*1.5,r,r*.8),8,5))
def fin(n,m,le,te,yz,th,ns=22,nc=9,both_=True,wave=0):   # thin blade along a curve
    G=[]
    for s in np.linspace(0,1,ns):
        l,t=le(s),te(s);y,z=yz(s);e=yz(min(1,s+.01));b=yz(max(0,s-.01));a=atan2(e[1]-b[1],e[0]-b[0]);h=th(s);C=(1-np.cos(np.linspace(0,pi,nc)))/2;f=lambda c:h*2.6*(.2969*sqrt(c)-.126*c-.3516*c*c+.2843*c**3-.1036*c**4)
        pt=lambda c,g:(l+(t-l)*c,y-g*f(c)*sin(a),z+g*f(c)*cos(a)+wave*s*sin((l+(t-l)*c)*.42))
        G.append([pt(c,1) for c in C]+[pt(c,-1) for c in C[-2:0:-1]])
    (both if both_ else add)(n,m,*fix(*grid(G)))
def edge(m,le,yz,r=.4,s0=.05,s1=.98,n='fine',wave=0): both(n,m,*tube([(le(s)+.2,yz(s)[0],yz(s)[1]+wave*s*sin(le(s)*.42)) for s in np.linspace(s0,s1,26)],[r]*26,6))
def arm(f,r0,r1,n='arm',m='hull2',st=26,sq=(1,1),suck=0,toC=None,tip=None,k=9):
    U=np.linspace(0,1,st);add(n,m,*tube([f(u) for u in U],[(r0+(r1-r0)*u**.8) for u in U],k,sq))
    if suck:
        for u in np.linspace(.2,.92,suck):
            p=np.array(f(u),float);c=np.array(toC(u) if toC else(p[0],0,0),float);d=c-p;d/=max(np.linalg.norm(d),1e-6);r=r0+(r1-r0)*u**.8;add(n+'s','glow',*ell(p+d*r*.9,(r*.5+.12,r*.36+.1,r*.36+.1),6,4))
def pod(p,L=11,r=1.6,n='pod'):   # small spindle that carries a gun
    x,y,z=p;q=[(L*.5,.15),(L*.4,r*.55),(L*.15,r),(-L*.2,r*.95),(-L*.42,r*.45),(-L*.5,.1)];V,F=fix(*grid([[(x+a,y+b*cos(t),z+b*sin(t)*.9) for t in np.linspace(0,2*pi,12,endpoint=False)] for a,b in q]));add(n,'hull',V,F);add(n+'r','accent',*tube([(x-L*.12+.5,y,z),(x-L*.12-.5,y,z)],[r*1.12]*2,14))
def eye(p,r,s=1):
    p=np.array(p,float);add('eyer','dark',*ell(p,(r*1.25,r*.7,r*1.2),14,8));add('eye','glow',*ell(p+[0,s*r*.34,0],(r*.92,r*.56,r*.88),14,8));add('eyep','dark',*ell(p+[0,s*r*.62,0],(r*.62,r*.36,r*.2),10,6))
def jet(x,r,L=5,n=16):   # smooth nozzle the light comes out of
    add('jet','hull',*fix(*grid([[(x+a,b*cos(t),b*sin(t)) for t in np.linspace(0,2*pi,n,endpoint=False)] for a,b in((L,r*.7),(L*.6,r*.95),(L*.2,r),(0,r*.92),(.3,r*.75),(L*.4,r*.55))])));add('jetg','glow',*ell((x+L*.3,0,0),(.8,r*.7,r*.7),12,6))
def D():   # deep-sea bigfin: long arms with elbows, guns far from the body
    X=[-10,-6,2,14,26,34,38];W=[4.8,5.6,5.9,5.2,3.4,1.6,.3];HU=[4.6,5.3,5.6,4.8,3.1,1.5,.3];HD=[4.4,5,5.2,4.5,2.9,1.4,.3];P=(X,W,HU,HD);body('mantle','hull2',X,W,HU,HD)
    plate('back','hull',P,-8,33,.4,pi-.4);spots(P,[(28,1),(22,.65),(16,1.1),(10,.7),(4,1.1),(-2,.7),(14,.15),(4,.15)])
    le=lambda s:itp([0,.3,.6,.85,1],[33,34,28,17,6],s);te=lambda s:itp([0,.3,.6,.85,1],[-5,-6,-5,-1,4],s);yz=lambda s:(3+19*s*(1-.18*s),.4+1.2*s+8.5*s**2.4);fin('fin','hull2',le,te,yz,lambda s:2.2*(1-s)+.4,28);edge('glow',le,yz)
    for c in(.35,.55,.75): both('vein','glow',*tube([(le(s)+(te(s)-le(s))*c,yz(s)[0],yz(s)[1]+1.05*(1-s)+.55) for s in np.linspace(.12,.84,16)],[.24*(1-.6*u) for u in np.linspace(0,1,16)],5))
    HX=[-19,-16,-12,-8];body('head','hull2',HX,[3,4.1,4.4,4],[2.9,3.8,4.1,3.8],[2.8,3.7,3.9,3.7],st=10);add('lip','accent',*tube([at(*P,-9.4,a,1.03) for a in np.linspace(0,2*pi,33)],[.4]*33,6))
    for s in(1,-1): add('eyer','dark',*ell((-12.6,s*4.05,.8),(3.1,.8,1.15),12,7));add('eye','glow',*ell((-12.6,s*4.5,.8),(2.2,.55,.42),10,6))   # sensor slits
    add('hub','hull',*tube([(x,0,0) for x in(-18,-19.4,-21.6,-23.4)],[3.2,4.1,4,2.9],20));add('hubr','glow',*tube([(-20.4,0,0),(-20.9,0,0)],[4.25]*2,24))
    for i in range(4):   # gun arms: out behind the eyes, elbow, then a long trailing half
        a=i*pi/2+pi/4
        def f(u,a=a):
            r_=15.8;r=itp([0,.1,.2,.28,.34,.42,.62,1],[3,7,12,15,15.8,15,12.6,7.5],u);x=itp([0,.1,.2,.28,.34,.42,.62,1],[-20.6,-20.2,-18.4,-17.2,-17.8,-21.6,-32,-56],u);q=a+.25*max(0,u-.34);return(x,r*cos(q),r*sin(q))
        both_=False;V=[f(u) for u in np.linspace(0,1,56)];rr=[(1.5-.55*min(1,u/.3)+1.05*exp(-((u-.33)/.06)**2))*(1-max(0,u-.4)/.6*.86) for u in np.linspace(0,1,56)]
        add('arm','hull2',*tube(V,rr,14));add('armr','accent',*tube([f(.435),f(.45)],[1.42]*2,14))
        for u in np.linspace(.5,.95,8): add('armb','glow',*ell(f(u),(1.1,.95-.72*(u-.4)/.6+.1,.95-.72*(u-.4)/.6+.1),8,5))
        for u in(.12,.17,.22): p=np.array(f(u));add('armb','glow',*ell(p+[1.05,0,0],(.3,.5,.5),6,4))
    for i in range(8):   # soft inner tendrils around the engine
        a=i*pi/4;L=17+5*(i%2)
        def f(u,a=a,L=L): return(-22-L*u,(3.3+2.6*sin(u*pi*.8))*cos(a+.7*u*u),(3.3+2.6*sin(u*pi*.8))*sin(a+.7*u*u))
        arm(f,.72,.1,'tend','hull',16,k=6)
    jet(-29,2.5,6)
    print('elbow',(-17.7,15.8))
D();skin.write(sys.argv[1] if len(sys.argv)>1 else 'models/i_frg.json')
