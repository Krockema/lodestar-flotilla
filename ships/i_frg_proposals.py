from skin import *
import skin,sys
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
def A():   # classic squid: mantle first, arms trailing
    X=[-9,-6,2,14,28,38,43];W=[6.9,7.5,7.6,6.7,4.4,2,.3];HU=[6.3,6.9,7,6.1,4,1.8,.3];HD=[5.9,6.4,6.4,5.6,3.6,1.7,.3];P=(X,W,HU,HD);body('mantle','hull2',X,W,HU,HD,c0=False)
    body('mouthd','dark',X,W,HU,HD,k=.86,x1=0,st=6,c1=True)
    add('lip','accent',*tube([at(*P,-9,a) for a in np.linspace(0,2*pi,33)],[.42]*33,6))
    plate('back','hull',P,-6,37,.35,pi-.35);plate('belly','hull',P,-4,26,-2.2,-.95)
    spots(P,[(33,.9),(27,1.15),(21,.75),(15,1.1),(9,.7),(3,1.15),(-3,.8),(24,.25),(12,.2),(0,.25)])
    le=lambda s:itp([0,.35,.7,1],[40,34,24,11],s);te=lambda s:itp([0,.35,.7,1],[13,10,8,7.6],s);yz=lambda s:(2.4+15.5*s,.2+5.2*s*s);fin('fin','hull2',le,te,yz,lambda s:2.3*(1-s)+.55);edge('glow',le,yz)
    for s in(1,-1): pod((9.4,s*18.2,5.6))
    HX=[-21,-18,-13,-8];body('head','hull2',HX,[3.4,4.9,5.4,4.6],[3.2,4.5,5,4.4],[3.2,4.4,4.6,4.2],st=12)
    for s in(1,-1): eye((-14.2,s*5,.6),2.9,s)
    for i in range(8):
        a=i*pi/4+pi/8;ph=.35*(i%2);f=lambda u,a=a,ph=ph:(-19-(27-3*(i%2))*u,(3.3+6.4*sin(u*pi*.72)*(1+.12*ph)-1.6*u)*cos(a+.5*u*u),(3.3+6.4*sin(u*pi*.72)-1.6*u)*sin(a+.5*u*u));arm(f,1.35,.16,suck=8)
    for s in(1,-1):
        f=lambda u:(-19-32*u,s*(2.6+13*sin(u*pi*.62)),-1.4-3*sin(u*pi)+1.5*u);arm(f,.75,.55,'tent','hull',30);e=f(1);add('club','hull',*tube([(e[0]+3-u*13,e[1]-s*2*u*u,e[2]+1.6*u) for u in np.linspace(0,1,12)],[.5+1.5*sin(pi*min(1,u*1.06))**.8 for u in np.linspace(0,1,12)],10,(1,.55)))
    jet(-26,2.7);return dict(hp=[('u',9,7.3,18.2),('u',9,7.3,-18.2),('d',9,4,18.2),('d',9,4,-18.2),('u',12,6.7,0),('d',8,-6.4,0),('u',-2,7.4,0)],glow=[[-26,0,0,17]],orb=[[-14,.6,8.4,9],[-14,.6,-8.4,9]])
def B():   # kraken: arms reach forward around a gun
    X=[-41,-38,-30,-16,-4,3];W=[1.8,2.6,4.6,7,6.6,5.2];HU=[1.7,2.4,4.2,6.4,6,4.8];HD=[1.7,2.4,4,5.8,5.4,4.4];P=(X,W,HU,HD);body('mantle','hull2',X,W,HU,HD)
    plate('back','hull',P,-37,0,.4,pi-.4);plate('belly','hull',P,-32,-3,-2.2,-.95);spots(P,[(-34,1),(-28,.6),(-23,1.1),(-17,.7),(-11,1.15),(-5,.75),(-26,.15),(-14,.2)])
    le=lambda s:itp([0,.35,.7,1],[-14,-19,-27,-38],s);te=lambda s:itp([0,.35,.7,1],[-39,-41,-43,-45],s);yz=lambda s:(2.6+14*s,.4+7.5*s**1.7);fin('fin','hull2',le,te,yz,lambda s:2.3*(1-s)+.5);edge('glow',le,yz)
    HX=[2,6,11,14];body('head','hull2',HX,[5,5.6,5.2,4.2],[4.6,5.1,4.7,3.9],[4.2,4.6,4.4,3.7],st=10);add('lip','accent',*tube([(2.6,5.6*cos(a),.2+5.1*sin(a)) for a in np.linspace(0,2*pi,33)],[.5]*33,6))
    for s in(1,-1): eye((7,s*5.2,1.2),2.8,s)
    add('beak','dark',*ell((14.4,0,0),(3,3,2.8),14,8));add('beakg','glow',*ell((16,0,0),(2.6,1.7,1.6),12,8))
    for i in range(6):
        a=i*pi/3+pi/6;f=lambda u,a=a,L=30-4*(i%2):(13+L*u,(3.4+7.4*sin(u*pi*.8)-1.9*u)*cos(a-.7*u*u),(3.4+7.4*sin(u*pi*.8)-1.9*u)*sin(a-.7*u*u));arm(f,1.6,.16,suck=9)
    for s in(1,-1):
        f=lambda u:(9+15*u,s*(4+13*sin(u*pi*.5)),-1+3.6*u*u);arm(f,1.2,.95,'tent','hull',24);e=f(1);pod((e[0]+2,e[1],e[2]),14,2)
    jet(-46,2.9,6);return dict(hp=[('u',25,4.4,17),('u',25,4.4,-17),('d',25,.8,17),('d',25,.8,-17),('u',-15,6.6,0),('d',-15,-6,0),('u',-4,6.2,0)],glow=[[-46,0,0,18]],orb=[[17,0,0,17],[7,1.2,8.4,8],[7,1.2,-8.4,8]])
def C():   # cuttlefish: flat, with a rippling skirt all along the side
    X=[-35,-30,-18,0,14,22,27];W=[2.2,5,8.4,9.2,7.6,5.8,4.4];HU=[1.4,2.8,4.6,5.2,4.6,3.9,3.2];HD=[1.2,2.2,3.4,3.8,3.4,3,2.6];P=(X,W,HU,HD);body('mantle','hull2',X,W,HU,HD,pw=.9)
    plate('back','hull',P,-33,17,.45,pi-.45,.3)
    for i in range(9): 
        x=-27+4.8*i;both('stripe','glow',*tube([at(*P,x+1.4*sin(j*1.1+i),a,1.075) for j,a in enumerate(np.linspace(.42,1.25,8))],[.12,.34,.42,.42,.4,.36,.28,.1],5))
    n=70;G=[]
    for i in range(n):
        x=20-56*i/(n-1);t=i/(n-1);w=7.4*sin(pi*min(1,t*1.02+.0))**.55+.2;b=at(*P,max(-35,x),0,.93);wv=lambda q:1.5*q*sin(x*.62+.4);G.append([(x-1.5*q,b[1]+w*q,.1+wv(q)*1.15+.9*q*q+.38*(1-q)+.07) for q in np.linspace(0,1,7)]+[(x-1.5*q,b[1]+w*q,.1+wv(q)*1.15+.9*q*q-.38*(1-q)-.07) for q in np.linspace(1,0,7)])
    both('skirt','hull2',*fix(*grid(G)));both('skirte','glow',*tube([tuple((np.array(g[6])+np.array(g[7]))/2) for g in G],[.26]*n,5))
    HX=[24,28,33,36];body('head','hull2',HX,[4.4,5.2,4.4,3],[3.4,3.9,3.3,2.3],[2.6,2.9,2.6,2],st=10);add('lip','accent',*tube([at(*P,24.6,a,1.07) for a in np.linspace(0,2*pi,33)],[.42]*33,6))
    for s in(1,-1): eye((29.6,s*4.6,1.2),2.3,s)
    for i in range(6):
        a=i*pi/3+pi/6;f=lambda u,a=a:(34+13*u,(2.5+1.2*sin(u*pi)-1.9*u)*cos(a),-.3-1.6*u*u+(1.9+.8*sin(u*pi)-1.5*u)*sin(a));arm(f,1.25,.3)
    for s in(1,-1): arm(lambda u:(30-26*u,s*(4+4.6*sin(u*pi)),-2.6-2.6*sin(u*pi*.8)),.8,.6,'tent','hull',20);pod((2.5,s*5.6,-4.7),10,1.45)
    jet(-39,2.2,5);return dict(hp=[('d',3,-6,5.6),('d',3,-6,-5.6),('u',15,4.6,0),('u',2,5.4,0),('u',-10,5.2,0),('d',12,-3.6,0),('d',-12,-3.8,0)],glow=[[-39,0,0,15]],orb=[[30,1.2,7.2,7],[30,1.2,-7.2,7]])
def D():   # deep-sea bigfin: long arms with elbows, guns far from the body
    X=[-10,-6,2,14,26,34,38];W=[4.8,5.6,5.9,5.2,3.4,1.6,.3];HU=[4.6,5.3,5.6,4.8,3.1,1.5,.3];HD=[4.4,5,5.2,4.5,2.9,1.4,.3];P=(X,W,HU,HD);body('mantle','hull2',X,W,HU,HD)
    plate('back','hull',P,-8,33,.4,pi-.4);spots(P,[(28,1),(22,.65),(16,1.1),(10,.7),(4,1.1),(-2,.7),(14,.15),(4,.15)])
    le=lambda s:itp([0,.3,.6,.85,1],[33,34,28,17,6],s);te=lambda s:itp([0,.3,.6,.85,1],[-7,-9,-8,-4,2],s);yz=lambda s:(3+19*s*(1-.18*s),.4+1.2*s+8.5*s**2.4);fin('fin','hull2',le,te,yz,lambda s:2.2*(1-s)+.4,28);edge('glow',le,yz)
    for c in(.35,.55,.75): both('vein','glow',*tube([(le(s)+(te(s)-le(s))*c,yz(s)[0],yz(s)[1]+1.05*(1-s)+.55) for s in np.linspace(.12,.84,16)],[.24*(1-.6*u) for u in np.linspace(0,1,16)],5))
    HX=[-19,-16,-12,-8];body('head','hull2',HX,[3,4.1,4.4,4],[2.9,3.8,4.1,3.8],[2.8,3.7,3.9,3.7],st=10);add('lip','accent',*tube([at(*P,-9.4,a,1.03) for a in np.linspace(0,2*pi,33)],[.4]*33,6))
    for s in(1,-1): eye((-12.6,s*4,.8),2.4,s)
    for i in range(6):
        a=i*pi/3;R=16 if i%3==0 else 13
        def f(u,a=a,R=R):
            r=itp([0,.1,.22,.34,.46,.62,1],[2.6,6.4,R-2.4,R+.4,R+.6,R-1.2,R-6],u);x=itp([0,.1,.22,.34,.46,.62,1],[-16,-13.2,-10.6,-12.4,-18.5,-28,-52],u);return(x,r*cos(a),r*sin(a))
        arm(f,1.25,.13,st=48,suck=0,k=8);e=f(.34);add('elbow','hull',*ell(e,(2.2,1.5,1.5),10,7));add('elbowr','accent',*ell((e[0]-2.2,e[1],e[2]),(.7,1.1,1.1),10,5))
        for u in(.55,.68,.81,.93): add('bead','glow',*ell(f(u),(1,.62*(1.25-u*.6),.62*(1.25-u*.6)),8,5))
    jet(-25,2.5,6);E=lambda i,R:(-15,0)
    return dict(hp=[('u',-12,1.4,16.4),('u',-12,1.4,-16.4),('u',-12,13,6.7),('u',-12,13,-6.7),('u',10,5.4,0),('d',10,-4.9,0),('u',-3,5.7,0)],glow=[[-25,0,0,16]],orb=[[-12.6,.8,6.8,8],[-12.6,.8,-6.8,8]])
if __name__=='__main__':
    out={}
    for k in sys.argv[1] if len(sys.argv)>1 else 'ABCD': P=skin.P;P.clear();out[k]=globals()[k]();skin.write(f'/tmp/i_frg_{k}.json')
    import json;json.dump(out,open('/tmp/i_frg.meta','w'))
