"""Iskari, round 2: alien warships from blades, gaps and floating segments. No eyes, no tails."""
from skin import *
import skin,sys,json
P=skin.P;V3=lambda *a:np.array(a,float)
nv=lambda v:np.array(v,float)/max(np.linalg.norm(v),1e-9)
def hard(n,mats,R,cap=True,sym=False):   # rings R[i][j]; every long face is its own sheet, so edges stay sharp
    R=np.array(R,float);a,b=R.shape[:2];C=R.mean((0,1));put=both if sym else add
    for j in range(b):
        k=(j+1)%b;G=np.stack([R[:,j],R[:,k]],1);V,F=grid(G.tolist(),closed=False);V=np.array(V);F=np.array(F);t=V[F];nn=np.cross(t[:,1]-t[:,0],t[:,2]-t[:,0]);cc=np.repeat(R.mean(1)[:-1],2,0)*.5+np.repeat(R.mean(1)[1:],2,0)*.5
        if ((t.mean(1)-cc)*nn).sum()<0: F=F[:,::-1]
        # tiny lift keeps neighbouring sheets from sharing normals
        V=V+(nv(((t.mean(1)-cc)).mean(0))*.004*(j+1));put(n+str(mats[j%len(mats)])[:5],mats[j%len(mats)],V,F)
    if cap:
        for i,s in((0,1),(a-1,-1)):
            V=np.vstack([R[i],R[i].mean(0)]);F=[(b,j,(j+1)%b) for j in range(b)];d=R[i].mean(0)-R[1 if i==0 else a-2].mean(0);t=V[np.array(F)];nn=np.cross(t[:,1]-t[:,0],t[:,2]-t[:,0]).sum(0);F=np.array(F)
            if nn@d<0:F=F[:,::-1]
            put(n+'cap','dark',V+nv(d)*.01,F)
rng=np.random.default_rng(11)
def panel(n,m,Q,h=.2,ins=.16,sym=False):   # raised plate on a quad, slightly inset
    Q=np.array(Q,float);c=Q.mean(0);N=nv(np.cross(Q[2]-Q[0],Q[3]-Q[1]));A=c+(Q-c)*(1-ins);(both if sym else add)(n,m,*fix(*grid([A-N*.05,A+N*h*.7,c+(A-c)*.94+N*h])))
def quad(Q,u0,u1,v0,v1): Q=np.array(Q,float);f=lambda u,v:(Q[0]*(1-u)+Q[1]*u)*(1-v)+(Q[3]*(1-u)+Q[2]*u)*v;return[f(u0,v0),f(u1,v0),f(u1,v1),f(u0,v1)]
def dress(n,Q,out,h,sym=False):   # one hull field: plate, vent, hatch or lights
    Q=np.array(Q,float);
    if np.cross(Q[2]-Q[0],Q[3]-Q[1])@np.array(out)<0:Q=Q[[1,0,3,2]]
    z=rng.random();size=min(np.linalg.norm(Q[1]-Q[0]),np.linalg.norm(Q[3]-Q[0]))
    if size<.9:return
    if z<.5: panel(n+'pl','hull',Q,h,.14,sym);(z<.2 and size>2) and panel(n+'pl','hull2',quad(Q,.25,.75,.25,.75),h*1.9,.1,sym)
    elif z<.75:
        panel(n+'pl','hull',Q,h*.6,.12,sym)
        for i in range(5): panel(n+'vt','dark',quad(Q,.2,.8,.17+.14*i,.24+.14*i),h*1.5,.0,sym)
    elif z<.88:
        panel(n+'pl','hull2',quad(Q,.1,.46,.12,.88),h,.06,sym);panel(n+'pl','hull',quad(Q,.54,.9,.12,.88),h,.06,sym);panel(n+'gl','glow',quad(Q,.48,.52,.2,.8),h*.7,0,sym)
def blade(n,path,wd,w,t,seg=1,gap=.03,st=10,sym=False,core=.45,m=('hull2','hull','hull','hull2','hull','hull'),edge=0,flat=.5,ph=0,lit=True):
    """flat six-sided blade swept along path(u). wd(u): direction of its width, w,t: half width and half thickness. Cut into segments that float around a lit core."""
    def ring(u,k=1,q=1):
        p=V3(*path(u));T=nv(V3(*path(min(1,u+.004)))-V3(*path(max(0,u-.004))));W=V3(*wd(u));W=nv(W-T*(W@T));N=np.cross(T,W);a,b=w(u)*k,t(u)*k*q
        return p,W,N,[p+W*x*a+N*y*b for x,y in((flat,1),(-flat,1),(-1,0),(-flat,-1),(flat,-1),(1,0))]
    put=both if sym else add;c=np.linspace(0,1,seg+1);Lb=sum(np.linalg.norm(V3(*path(u+.05))-V3(*path(u))) for u in np.arange(0,.99,.05))
    for i in range(seg):
        u0=c[i]+(gap/2 if i else 0);u1=c[i+1]-(gap/2 if i<seg-1 else 0);hard(n,('hull2','hull','hull','hull2','hull','hull'),[ring(u)[3] for u in np.linspace(u0,u1,max(2,st//seg+1))],True,sym)
        if i: 
            L=[ring(u,core)[3] for u in np.linspace(c[i]-gap*.7,c[i]+gap*.7,2)];put(n+'gap','glow' if lit else 'dark',*fix(*grid(L)))
    for i in range(seg):   # plates on both faces, rods across the gaps
        u0=c[i]+gap*.75+.004;u1=c[i+1]-gap*.75-.004;nn=max(1,int(round((u1-u0)*Lb/max(3.2*w((u0+u1)/2),1))))
        for g in(1,-1):
            for q in range(nn):
                a_,b_=u0+(u1-u0)*q/nn,u0+(u1-u0)*(q+1)/nn;A,B=ring(a_),ring(b_);f=lambda K,x,uu:K[0]+K[1]*x*flat*w(uu)+K[2]*g*t(uu)
                for x0,x1 in(((-1,1),) if w(a_)*flat<2.6 else ((-1,-.03),(.03,1))): dress(n,[f(A,x0,a_),f(B,x0,b_),f(B,x1,b_),f(A,x1,a_)],A[2]*g,.1+.05*t(a_),sym)
        if i:
            A,B=ring(c[i]-gap*1.1),ring(c[i]+gap*1.1)
            for x in(-.62,.62): put(n+'pi','hull',*tube([A[0]+A[1]*x*w(c[i]),B[0]+B[1]*x*w(c[i])],[max(.16,t(c[i])*.2)]*2,6))
    if edge:
        for g in((1,) if edge==1 else (-1,) if edge==-1 else (1,-1)):
            q=[];
            for u in np.linspace(.02,.98,st*2):
                p,W,N,_=ring(u);q.append(p+W*g*w(u)*1.0)
            put(n+'edge','glow',*tube(q,[.3 if edge else 0]*len(q),5))
    return ring
def spin(n,X,W,H,sides=8,m=('hull2','hull'),z=0,y=0,ph=None,st=None,sym=False,cap=True):   # faceted spindle through stations
    R_=None;ph=pi/sides if ph is None else ph;xs=X if st is None else np.linspace(X[0],X[-1],st);hard(n,m,[[(x,y+(itp(X,W,x))*cos(a+ph),z+(itp(X,H,x))*sin(a+ph)) for a in np.linspace(0,2*pi,sides,endpoint=False)] for x in xs],cap,sym)
    if st:
        g=lambda x,j:V3(x,y+itp(X,W,x)*cos(j*2*pi/sides+ph),z+itp(X,H,x)*sin(j*2*pi/sides+ph));L=X[-1]-X[0];k=max(2,int(L/6.5))
        for i in range(k):
            x0,x1=X[0]+L*(i+.06)/k,X[0]+L*(i+.94)/k
            for j in range(sides): Q=[g(x0,j+.06),g(x1,j+.06),g(x1,j+.94),g(x0,j+.94)];dress(n,Q,sum(Q)/4-V3((x0+x1)/2,y,z),.22,sym)
def collar(n,m,x,r,L=1.2,sides=8,z=0,y=0,k=1,sym=False): spin(n,[x-L/2,x-L*.3,x+L*.3,x+L/2],[r*.93,r,r,r*.93],[r*.93*k,r*k,r*k,r*.93*k],sides,(m,),z,y,sym=sym)
def lens(p,r,flat=1): add('core','glow',*ell(p,(r*flat,r,r),14,9))
def drive(L,n='jet'):   # flat slot engines: dark frame, light inside
    for x,y,z,w,h in L:
        f=lambda k:[(k*w*a,k*h*b) for a,b in((1,.45),(.6,1),(-.6,1),(-1,.45),(-1,-.45),(-.6,-1),(.6,-1),(1,-.45))]
        hard(n,('hull',),[[(x+a,y+q[0],z+q[1]) for q in f(k)] for a,k in((max(w,h)*2.4,.75),(max(w,h)*1.2,1),(0,.92))],True);add('jetg','glow',*fix(*grid([[(x+a,y+q[0],z+q[1]) for q in f(.72)] for a in(-.25,.3)])))
def coil(n,x,R,r=.5,m='hull'): add(n,m,*tube([(x,R*cos(b),R*sin(b)) for b in np.linspace(0,2*pi,29)],[r]*29,5))
def conduits(x0,x1,r0,r1,q,r=.22,m='dark',n='cond'):
    for i in range(q): a=i*2*pi/q+.2;add(n,m,*tube([(x0,r0*cos(a),r0*sin(a)),((x0+x1)/2,(r0+r1)*.56*cos(a),(r0+r1)*.56*sin(a)),(x1,r1*cos(a),r1*sin(a))],[r]*3,5))
def seam(n,x,W,H,s=8,m='accent',L=.7,y=0,z=0): collar(n,m,x,1,L,s) if 0 else spin(n,[x-L/2,x+L/2],[W]*2,[H]*2,s,(m,),z,y)
def strut(a,b,r=.8,m='dark',sym=True): (both if sym else add)('strut',m,*tube([a,b],[r,r*.8],6))
def pad(n,p,L,w,h,sym=True):   # gun shoe: small faceted wedge
    x,y,z=p;hard(n,('hull2','hull'),[[(x+a,y+b*c1*w,z+d*c1*h) for b,d in((1,.3),(.5,1),(-.5,1),(-1,.3),(-1,-.3),(-.5,-1),(.5,-1),(1,-.3))] for a,c1 in((-L/2,.35),(-L*.2,1),(L*.2,1),(L/2,.3))],True,sym)
c01=lambda u:max(0,min(1,u))
def inter():   # four forward-swept blades around a needle
    X=[-17,-12,-3,8,18,27];spin('body',X,[1.6,2.6,3.1,2.4,1.3,.15],[1.4,2.3,2.7,2.1,1.1,.15],6,('hull2','hull'),st=18);seam('ring',-8,3.05,2.7,6);seam('ring',9.5,2.4,2.1,6)
    for up in(1,-1):
        A=.42 if up>0 else -.42
        path=lambda u,A=A:(-10+5*u+17*u**2.4,(2+12.5*sin(u*1.45))*cos(A),(2+12.5*sin(u*1.45))*sin(A));wd=lambda u:(1,.0,0)
        blade('wing',path,wd,lambda u:4.6*(1-u)**.8+.75,lambda u:.75*(1-u)+.28,3,.05,15,True,edge=1)
        pad('pad',(12,14.4*cos(A),14.4*sin(A)),9,1,1)
    add('canopy','glow',*ell((11,0,1.75),(3,.5,.42),8,5));drive([(-20,0,0,1.8,1.5)])
    return dict(cls='int',hp=[('f',13,7,13.2),('f',13,7,-13.2),('u',2,2.6,0),('d',2,-2.6,0)],glow=[[-20,0,0,12]],orb=[])
def sci():   # needle with six sensor blades folded back around a bare core
    spin('nose',[8,16,34,52],[4.4,3.8,2,.3],[4.4,3.8,2,.3],6,st=12);spin('tail',[-34,-28,-14,-6],[2,3.6,4.2,3],[2,3.6,4.2,3],6,st=8)
    lens((1,0,0),4.4);
    for i in range(3): a=i*2*pi/3+pi/6;add('strut','dark',*tube([(-8,3.4*cos(a),3.4*sin(a)),(10,3.4*cos(a),3.4*sin(a))],[.55,.55],6))
    seam('ring',9.4,4.7,4.7,6);seam('ring',-7,3.5,3.5,6)
    for i in range(6):
        a=i*pi/3+pi/6;r=lambda u:4.6+9.6*sin(u*pi*.62);path=lambda u,a=a:(17-62*u,r(u)*cos(a),r(u)*sin(a));wd=lambda u,a=a:(0,-sin(a),cos(a))
        blade('petal',path,wd,lambda u:.7+4*sin(pi*(.06+.86*u)),lambda u:.75*(1-.5*u)+.1,4,.022,24,edge=0)
        q=[V3(*path(u))+V3(0,cos(a),sin(a))*(1.0-.35*u) for u in np.linspace(.12,.86,12)];add('petline','glow',*tube(q,[.2]*12,4))
    for x,R in((26,7.4),(36,5.4)):   # antenna hoops
        add('hoop','hull',*tube([(x,R*cos(b),R*sin(b)) for b in np.linspace(0,2*pi,37)],[.42]*37,4));[add('hoops','dark',*tube([(x,0,0),(x,R*cos(b),R*sin(b))],[.3,.3],4)) for b in(pi/2,pi/2+2.094,pi/2+4.189)]
    [coil('coil',x,R,.45) for x,R in((-3.4,5),(1,5.6),(5.4,5))];conduits(-6,9,3.6,3.8,9);drive([(-39,0,0,2.4,2.4)]);k=.866
    return dict(cls='sci',hp=[('u',-8,14.4*.0+4.0,0),('d',-8,-4,0),('u',20,3.6,0),('d',20,-3.6,0),('u',-20,4,0),('d',-20,-4,0)],glow=[[-39,0,0,17]],orb=[[1,0,0,26],[52,0,0,8]])
def art():   # tuning fork: two long rails, the shot grows between them
    for up in(1,-1):
        path=lambda u,up=up:(-34+116*u,0,up*(8.6-3.6*u**.7+1.2*sin(u*pi)));wd=lambda u:(0,1,0)
        blade('rail',path,wd,lambda u:4.6*(1-u)**.6*.75+1.1,lambda u:3*(1-u)**.7+.8,6,.018,30)
        q=[V3(*path(u))-V3(0,0,up*(3*(1-u)**.7+1)) for u in np.linspace(.3,.985,16)];add('railg','glow',*tube(q,[.34]*16,5))
        for u in(.36,.5,.64,.78): p=V3(*path(u));hard('clamp',('accent',),[[(p[0]+a,b*(4.6*(1-u)**.6*.75+1.6),p[2]+d*(3*(1-u)**.7+1.3)) for b,d in((1,.5),(.5,1),(-.5,1),(-1,.5),(-1,-.5),(-.5,-1),(.5,-1),(1,-.5))] for a in(-.6,.6)])
    spin('body',[-54,-48,-34,-20,-6,2],[3,5.4,7.4,7,4.6,2.6],[3.4,6,9.6,9,5,2.6],8,st=16);seam('ring',-26,7.7,9.8,8);seam('ring',-41,6.8,8.4,8)
    lens((6,0,0),3.1);
    for i,x in enumerate((18,30,42,54,66)): r=2.3-.28*i;add('bead','glow',*ell((x,0,0),(r*.7,r,r),10,7))
    conduits(-2,17,3.2,1.2,6,.3);coil('coil',4,3.5,.4);coil('coil',8,3.3,.4)
    for g in(1,-1):
        for x in(-12,-4): add('truss','dark',*tube([(x,0,g*5),(x+6,0,g*8.4)],[.8,.6],6))
    path=lambda u:(-16-20*u,6+17*u,-1.5-3*u);blade('fin',path,lambda u:(1,0,0),lambda u:9*(1-u)+2.6,lambda u:1.3*(1-u)+.45,3,.04,12,True,edge=1);pad('pad',(-34,23,-4.4),15,1.9,1.8)
    drive([(-60,3.2,0,2.4,3),(-60,-3.2,0,2.4,3)])
    return dict(cls='art',hp=[('f',80,0,0),('u',-33,-2.7,23),('u',-33,-2.7,-23),('u',-20,9,0),('d',-20,-9,0)],glow=[[-60,0,3.2,17],[-60,0,-3.2,17]],orb=[[6,0,0,16],[80,0,0,12]])
def bird(c,k,i):
    c=V3(*c);n='bird%d'%i;f=lambda x,y,z:c+V3(x,y,z)*k
    for s in(1,-1):
        o=V3(1,s,1);R=[[f(x,h*a,v*b)*o for a,b in((1,0),(0,1),(-1,0),(0,-1))] for x,h,v in((-9,1,.9),(-3,2,1.6),(6,1.3,1),(15,.1,.1))];add(n,'hull',*fix(*grid(R)))
        for g in(1,-1): add(n,'hull2',*fix(*grid([[f(x+q*wd,g*y,z) *o for q,z in((1,0),(0,.35),(-1,0),(0,-.35))] for x,y,wd in((-5,1.4,3.6),(-3,5.4,2.6),(3,8.4,1.4),(11,9,.3))])))
        add(n+'g','glow',*ell(f(-9.3,0,0)*o,(.5*k,.8*k,.8*k),6,4))
def ftr():
    spin('body',[-9,-6,0,7,15],[1.2,2,2.3,1.4,.12],[1,1.7,1.9,1.1,.12],6,st=10)
    blade('wing',lambda u:(-4+2*u+13*u**2.4,1.6+7.6*sin(u*1.45),.2+1.2*u),lambda u:(1,0,0),lambda u:3.4*(1-u)**.8+.5,lambda u:.5*(1-u)+.2,2,.06,10,True,edge=1);vf=lambda u:(-4-4*u,0,1.4+5*u);blade('keel',vf,lambda u:(1,0,0),lambda u:2.4*(1-u)+.6,lambda u:.35*(1-u)+.15,1,.03,6)
    add('canopy','glow',*ell((6,0,1.1),(1.8,.4,.35),8,5));seam('ring',-4.4,2.4,2,6,L=.5);drive([(-11,0,0,1.2,1)])
    return dict(cls='ftr',hp=[('f',7,-1.2,0)],glow=[[-11,0,0,8]],orb=[])
def car():   # crescent dock around a floating core
    path=lambda u:((lambda a:(-14+52*cos(a)*1.0,42*sin(a),0))(pi-(2.45)*u));
    blade('moon',path,lambda u:(lambda a:(cos(a),sin(a),0))(pi-2.45*u),lambda u:13.5*(1-u)**.62+1.6,lambda u:7.4*(1-u)**.7+1,6,.016,36,True,edge=0,flat=.62)
    for i,u in enumerate((.12,.25,.38,.51)):   # launch slots on the inner side
        a=pi-2.45*u;c=V3(*path(u));I=-V3(cos(a),sin(a),0);w=13.5*(1-u)**.62+1.6;T=V3(-sin(a),cos(a),0);p=c+I*(w-.4);h=(7.4*(1-u)**.7+1)*.42
        B=lambda s,d,k:[p+T*b*s*k+V3(0,0,1)*q*h*k+I*d for b,q in((1,.5),(.8,1),(-.8,1),(-1,.5),(-1,-.5),(-.8,-1),(.8,-1),(1,-.5))]
        hard('slot',('hull',),[B(5,-2.4,1.25),B(5,.9,1.2)],True,True);both('sloti','dark',*fix(*grid([B(5,.6,1.0),B(5,1.05,1.0)])));both('slotg','glow',*fix(*grid([[p+T*b*3.7+V3(0,0,1)*q*.42+I*d for b,q in((1,1),(-1,1),(-1,-1),(1,-1))] for d in(.9,1.25)])))
    spin('hub',[-38,-30,-14,4,14,20],[3,6,8.4,7.6,4.6,1.2],[2.6,5,6.6,6,3.6,1],8,st=16);lens((21,0,0),2.6);seam('ring',-4,8.6,6.8,8);seam('ring',8,6.9,5.5,8)
    for x,y1,x2,y2 in((-20,7,-34,30),(-6,8,-14,33),(-28,5,-52,10)): strut((x,y1,0),(x2,y2,0),1.5,'hull')
    for u in(.2,.42,.62): p=V3(*path(u));h=7.4*(1-u)**.7+1;both('plate','hull',*fix(*grid([[(p[0]+k*a*8*(1-u),p[1]+k*b*5*(1-u),h+d) for a,b in((1,.5),(.5,1),(-.5,1),(-1,.5),(-1,-.5),(-.5,-1),(.5,-1),(1,-.5))] for k,d in((1,0),(.85,.8))])))
    for i,u in enumerate((.12,.25,.38,.51)):   # fighters hanging in front of their slots
        a=pi-2.45*u;c=V3(*path(u))-V3(cos(a),sin(a),0)*(13.5*(1-u)**.62+7.4);bird(c,.42,i)
    [both('cable','dark',*tube([(x,y,.9),((x+x2)/2,(y+y2)/2,-1.4),(x2,y2,1)],[.3]*3,5)) for x,y,x2,y2 in((-17,7,-31,30),(-3,8,-11,33))];conduits(12,22,4.4,2,7,.25)
    tip=V3(*path(.93));pad('pad',(tip[0],tip[1],0),15,2.6,2)
    drive([(-73,0,0,6,2.6),(-68,15,0,4,2.2),(-68,-15,0,4,2.2)])
    q=[V3(*path(u))+V3(cos(pi-2.45*u),sin(pi-2.45*u),0)*(13.5*(1-u)**.62+1.6) for u in np.linspace(.24,.97,30)];both('moone','glow',*tube(q,[.42]*30,5))
    a7=V3(*path(.62));return dict(cls='car',hp=[('u',tip[0],1.8,tip[1]),('u',tip[0],1.8,-tip[1]),('d',tip[0],-1.8,tip[1]),('d',tip[0],-1.8,-tip[1]),('u',-14,6.5,0),('d',-14,-6.5,0),('u',-66,8.4,0)],glow=[[-73,0,0,24],[-68,0,15,16],[-68,0,-15,16]],orb=[[21,0,0,20]])
def cmd():   # three great blades turning around a spire
    spin('spire',[-46,-38,-20,-6],[4,6.6,8,5.4],[4,6.6,8,5.4],6,st=10);spin('spireb',[12,22,44,66,74],[5.4,6.6,4.4,1.5,.3],[5.4,6.6,4.4,1.5,.3],6,st=16);lens((3,0,0),7)
    for i in range(3): a=i*2*pi/3-pi/6;add('strut','dark',*tube([(-8,5*cos(a),5*sin(a)),(14,5*cos(a),5*sin(a))],[.9,.9],6))
    seam('ring',14,6.4,6.4,6);seam('ring',-8,6.4,6.4,6);seam('ring',34,5.9,5.9,6);seam('ring',-28,7.8,7.8,6)
    for i in range(3):
        a0=i*2*pi/3+pi/2
        def path(u,a0=a0): a=a0+.85*(u-.5);r=9+25*sin(pi*(.05+.72*u))-2*u;return(-34+88*u,r*cos(a),r*sin(a))
        def wd(u,a0=a0): a=a0+.85*(u-.5);return(0,-sin(a),cos(a))
        w=lambda u:1.3+7.4*sin(pi*(.12+.8*u))**1.1;t=lambda u:.7+1.9*sin(pi*(.15+.75*u))
        blade('great',path,wd,w,t,7,.014,42,edge=2)
        for u,rr in((.12,7),(.5,5)): p=V3(*path(u));add('greatst','hull',*tube([(p[0]-(6 if u<.3 else -2),rr*cos(a0+.85*(u-.5)),rr*sin(a0+.85*(u-.5))),tuple(p)],[1.5,1.1],6))
        q=[V3(*path(u))*V3(1,1,1)+nv(V3(0,*path(u)[1:]))*(t(u)+.25) for u in np.linspace(.12,.86,18)];add('greatl','accent',*tube(q,[.34]*18,4))
    for i in range(3):   # small counter-blades in front
        a=i*2*pi/3-pi/6;path=lambda u,a=a:(20+30*u,(7+7.5*sin(u*pi*.75))*cos(a),(7+7.5*sin(u*pi*.75))*sin(a));blade('minor',path,lambda u,a=a:(0,-sin(a),cos(a)),lambda u:3.4*(1-u)+.8,lambda u:.9*(1-u)+.4,3,.03,12)
    [coil('coil',x,R,.7) for x,R in((-3,8.4),(3,9.2),(9,8.4))];conduits(-8,14,5.6,5.8,10,.35);drive([(-54,0,0,4.6,4.6)]+[(-50,7.6*cos(a),7.6*sin(a),2.4,2.4) for a in(pi/2,pi/2+2.094,pi/2+4.189)])
    H=[]
    for i,u in((0,.62),(1,.62),(2,.62),(0,.34)): a=i*2*pi/3+pi/2+.85*(u-.5);r=9+25*sin(pi*(.05+.72*u))-2*u+(.7+1.9*sin(pi*(.15+.75*u)));H.append(('o',-34+88*u,r*sin(a),-r*cos(a)))
    H[3]=('u',26,6.4,0)
    for u,i in((.36,1),(.36,2)): a=i*2*pi/3+pi/2+.85*(u-.5);r=9+25*sin(pi*(.05+.72*u))-2*u+(.7+1.9*sin(pi*(.15+.75*u)));H.append(('o',-34+88*u,r*sin(a),-r*cos(a)))
    H+=[('u',-22,7.9,0),('d',-20,-7,0),('d',26,-5.6,0)]
    return dict(cls='cmd',hp=H,glow=[[-54,0,0,24]]+[[-50,7.6*sin(a),7.6*cos(a),14] for a in(pi/2,pi/2+2.094,pi/2+4.189)],orb=[[3,0,0,40],[74,0,0,10]])
if __name__=='__main__':
    M={}
    for k in ['ftr','inter','sci','art','car','cmd']: P.clear();M[k]=globals()[k]();skin.write((sys.argv[1] if len(sys.argv)>1 else '/tmp/five_')+('i_'+M[k]['cls'] if len(sys.argv)>1 else k)+'.json')
    json.dump(M,open('/tmp/five.meta','w'))
