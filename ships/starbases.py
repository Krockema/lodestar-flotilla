"""The starbases you dock at: two designs for each side, and a free port. x forward, y side, z up.
Run: python3 ships/starbases.py models [name ...]. In index.html, portOf() shares them out over the map and STB holds their size and lights."""
from stations import *
A3=lambda *a:np.array(a,float)
def quad(n,m,Q,h=.35):                    # thin tile on four corners
    Q=np.array(Q,float);N=nv(np.cross(Q[1]-Q[0],Q[3]-Q[0]));V=np.vstack([Q,Q+N*h]);add(n,m,V,[(0,2,1),(0,3,2),(4,5,6),(4,6,7)]+[t for i in range(4) for j in[(i+1)%4] for t in((i,j,j+4),(i,j+4,i+4))])
def cells(n,Q,nu,nv_,mats,gap=.09,h=.35):  # solar cells on a quad: small tiles in slightly different shades
    Q=np.array(Q,float);f=lambda u,v:(Q[0]*(1-u)+Q[1]*u)*(1-v)+(Q[3]*(1-u)+Q[2]*u)*v;g=gap/2
    for i in range(nu):
        for j in range(nv_): quad(n,mats[int(kit.rng.integers(len(mats)))],[f((i+a)/nu,(j+b)/nv_) for a,b in((g,g),(1-g,g),(1-g,1-g),(g,1-g))],h)
BL=('cellb0','cellb1','cellb2');VI=('cellv0','cellv1','cellv2');CU=('cellr0','cellr1','cellr2')
def wing(L=100,W=46,n=5,mats=BL,cu=3,cv=4,back='foil',fr='frame',mast='steel',miss=()):  # folding array on a lattice mast, along +x
    truss('ms',mast,0,L,1.5,1.5,int(L/7),.7,(0,0),.3);h=(L-14)/n
    for i in range(n):
        x0=14+h*i+.8;x1=14+h*(i+1)-.8
        for s in(-1,1):
            if (i,s) in miss: continue
            y0,y1=s*3.2,s*W/2;box('wf',fr,((x0+x1)/2,(y0+y1)/2,-.5),(x1-x0,abs(y1-y0),.7),.1);box('wb',back,((x0+x1)/2,(y0+y1)/2,-1.1),(x1-x0-1.4,abs(y1-y0)-1.4,.6),.1)
            q=[(x0+.7,y0+s*.7,0),(x1-.7,y0+s*.7,0),(x1-.7,y1-s*.7,0),(x0+.7,y1-s*.7,0)];cells('cl',q if s>0 else [q[3],q[2],q[1],q[0]],cu,cv,mats)
        beam('wx',mast,(x0-.8,-W/2,-.4),(x0-.8,W/2,-.4),1)
    beam('wx',mast,(L-.0,-W/2,-.4),(L,W/2,-.4),1);cyl('wj','hull2',(4,0,0),(12,0,0),3.4);collar('wjp','accent',(12.4,0,0),(1,0,0),3.9,2.6,1,12)
    for y in(-1,1): cyl('wl','glow',(L,y*W/2,-.4),(L+1.5,y*W/2,-.4),.7)
def fan(R=44,q=14,mats=BL,ring_='steel'):  # round array, facing +z
    cyl('fh','hull2',(0,0,-3),(0,0,2),5);collar('fhp','accent',(0,0,2.2),UP,4.4,3,.8,16)
    for i in range(q):
        a0,a1=i*2*pi/q+.02,(i+1)*2*pi/q-.02
        for j,(r0,r1) in enumerate(((.17,.44),(.45,.72),(.73,.99))):
            k=j+1
            for t in range(k):
                b0=a0+(a1-a0)*t/k+.008;b1=a0+(a1-a0)*(t+1)/k-.008
                for r2,r3 in((r0,(r0+r1)/2-.008),((r0+r1)/2+.004,r1-.012)): quad('fc',mats[int(kit.rng.integers(3))],[pol(R*r2,b0),pol(R*r3,b0),pol(R*r3,b1),pol(R*r2,b1)])
        beam('fr',ring_,(0,0,-.4),pol(R,i*2*pi/q,-.4),1);add('ff','foil',*skin([[pol(5,a,-1.2),pol(R*.97,a,-1.2),pol(R*.97,a,-.8),pol(5,a,-.8)] for a in(i*2*pi/q,(i+1)*2*pi/q)]))
    ring('frm',ring_,(0,0,-.3),UP,R,.9,42,6)
def blade(n,path,wd,w,t,seg=1,gap=.025,st=12,m='hull',flat=.62,edge=None,lit=None,cell=None,cr=(.12,.9),both=False,er=.8):
    """six-sided blade swept along path(u); wd(u) is the direction of its width, w and t half width and thickness"""
    def fr(u):
        p=A3(*path(u));T=nv(A3(*path(min(1,u+.004)))-A3(*path(max(0,u-.004))));W=A3(*wd(u));W=nv(W-T*(W@T));return p,W,np.cross(T,W),w(u),t(u)
    c=np.linspace(0,1,seg+1)
    for i in range(seg):
        u0=c[i]+(gap/2 if i else 0);u1=c[i+1]-(gap/2 if i<seg-1 else 0);R=[]
        for u in np.linspace(u0,u1,max(2,st//seg+1)):
            p,W,N,a,b=fr(u);R.append([p+W*x*a+N*y*b for x,y in((flat,1),(-flat,1),(-1,0),(-flat,-1),(flat,-1),(1,0))])
        add(n+str(i%3),m if i%2==0 or m!='hull' else 'hull2',*skin(R))
        if cell:
            lo,hi=max(u0+.012,cr[0]),min(u1-.012,cr[1])
            if hi-lo>.02:
                k=max(1,int(round((hi-lo)*cell[1])));U=np.linspace(lo,hi,k+1);g=.08*(hi-lo)/k
                for sg in((1,-1) if both else (1,)):
                    for a_,b_ in zip(U[:-1],U[1:]):
                        P0=[fr(a_+g),fr(b_-g)]
                        for j in range(cell[0]):
                            x0=-flat*.94+2*flat*.94*(j+.05)/cell[0];x1=-flat*.94+2*flat*.94*(j+.95)/cell[0];z=lambda f,x:f[0]+f[1]*x*f[3]+f[2]*sg*(f[4]+.15);q=[z(P0[0],x0),z(P0[1],x0),z(P0[1],x1),z(P0[0],x1)]
                            if np.cross(q[1]-q[0],q[3]-q[0])@(P0[0][2]*sg)<0:q=q[::-1]
                            quad(n+'c',cell[2][int(kit.rng.integers(3))],q)
    if seg>1: pipe(n+'core','glow',[fr(u)[0] for u in np.linspace(.02,.98,12)],max(.6,t(.5)*.5),6)
    for s,mm in((1,edge),(-1,lit)):
        if mm:
            for i in range(seg): pipe(n+'e',mm,[fr(u)[0]+fr(u)[1]*s*fr(u)[3]*1.005 for u in np.linspace(c[i]+gap/2,c[i+1]-gap/2,max(3,st//seg+1))],er,5)
def orb(at,R,m='glow',k=18): lathe('orb',m,np.array(at,float)-(0,0,R),UP,[(R-R*cos(t),R*sin(t)) for t in np.linspace(.08,pi-.08,12)],k)
def berth(L=34,m='hull',p='accent'):      # docking arm along +x with an open clamp and landing lights
    truss('ba','frame',0,L,3,3,max(2,int(L/9)),1.4);box('bb',m,(L+4,0,0),(9,20,12),2);box('bbd','dark',(L+8.8,0,0),(1.4,13,7),.3)
    for y in(-1,1): box('bc','hull2',(L+16,y*11,0),(18,3.6,8),1.2);box('bcp',p,(L+16,y*12.95,0),(15,.5,1.4),.05);box('bcg','glow',(L+16,y*9.1,2),(12,.4,.7),.05)
    collar('bk','steel',(L+9.6,0,0),(1,0,0),5.6,4.2,1,16)
# ---------- Concord ----------
def con_a():                              # today's starbase, done properly
    start()
    vl('c0','dark',[(-78,3),(-70,9),(-58,13)],14);vl('c1','cream',[(-58,15),(-54,17),(-34,17),(-30,14)],14);vl('c2','hull2',[(-30,13),(-14,13)],14);vl('c3','cream',[(-14,19),(-10,23),(12,23),(17,18)],16);vl('c4','hull2',[(17,13),(30,13)],14);vl('c5','cream',[(30,15),(33,18),(50,18),(56,12)],14);vl('c6','hull',[(56,10),(62,9),(66,5)],12)
    plates('cp','hull',0,23.5,12,12,2,.16);plates('cp','hull',-44,17.5,12,10,1.6,.2);plates('cp','hull',41,18.4,9,10,1.6,.2)
    for z,r in((8.6,23.2),(-8,23.2),(36,18.3),(47,18.3),(-37,17.3),(-51,17.3)): band('cg',z,r,1.1)
    for z,r in((14,21),(53,15.4),(-32,15.8)): band('ca',z,r,1,24,'accent')
    # living wheel, with docks between the spokes
    habwheel(78,8.5,UP,(0,0,0),48,6);arc_ring('sg',58,-26,7,8,-pi,pi,20,'hull',True,1.4)
    for i in range(6): a=i*pi/3+pi/6;beam('sgb','hull2',pol(14,a,-26),pol(56,a,-26),3.4)
    for i in range(4): put(sub(berth,24),'b%d'%(i%2),pol(61,i*pi/2+pi/4,-26),i*pi/2+pi/4)
    # two pairs of wings on one crossbeam
    for s in(-1,1): put(sub(truss,'x','frame',10,40,4,4,3,1.8),'xb',(0,0,42),s*pi/2);[put(sub(wing,112,48,6,BL,3,4),'w%d'%(s+1),(o,s*38,42),s*pi/2,1,(.12,0,s*pi/2)) for o in(-29,29)]
    for s in(-1,1): beam('xc','hull2',(-34,s*39,42),(34,s*39,42),4.4)
    vl('m0','steel',[(64,1.6),(112,.5)],8);put(sub(dish,13,.3,20),'d1',(0,0,72),0,1,(0,-.6,.6));put(sub(dish,8,.3,16),'d2',(0,0,84),0,1,(0,-.3,-2.3));vl('mg','glow',[(112,1),(114,1)],8)
    box('br','hull',(16,0,58),(20,16,6),1.6);box('brg','glow',(26.2,0,58.6),(.6,13,1.6),.05)
def con_b():                              # the Lodestar's lamp and swept blades, as a beacon
    start();orb((0,0,0),19,'lamp',22)
    for z,r,w in((-13,21,4),(13,21,4)): collar('lc','hull',(0,0,z),UP,r+6,r-6,w,28);collar('lcp','accent',(0,0,z+(2.4 if z>0 else -2.4)),UP,r+3,r-3,.8,28)
    for i in range(6): a=i*pi/3;beam('lb','hull2',pol(25,a,-13),pol(25,a,13),3)
    vl('u0','hull',[(15,22),(24,18),(32,18),(38,12)],12);vl('u1','cream',[(38,9),(58,8),(62,5)],12);vl('d0','hull',[(-46,8),(-40,14),(-26,18),(-15,22)],12);vl('d1','cream',[(-84,3),(-80,7),(-46,8)],12)
    for z,r in((28,18.3),(48,8.6),(-32,16.5),(-62,7.6)): band('bg',z,r,1.2)
    for i in range(3):                    # tall blades, amber on the leading edge
        a=i*2*pi/3+pi/6;d=pol(1,a)
        blade('bl',lambda u:tuple(d*(24+58*u**1.25)+A3(0,0,8+112*u)),lambda u:tuple(d*.9+A3(0,0,-.35)),lambda u:21*(1-.8*u)+1,lambda u:3.2*(1-.6*u),4,.03,12,'hull',.6,'accent',None,(3,17,BL),(.06,.86),True,1.3)
        blade('bs',lambda u:tuple(d*(24+30*u)+A3(0,0,-10-62*u)),lambda u:tuple(d*.9+A3(0,0,.3)),lambda u:13*(1-.75*u)+1,lambda u:2.6*(1-.6*u),2,.04,8,'hull',.6,'accent',None,None,er=1)
    a0=0
    arc_ring('dk',74,0,13,12,-pi,pi,24,'hull',True,2.4)
    for i in range(3):
        a=i*2*pi/3+pi/2+pi/3+pi/6-pi/6;t=sub(truss,'sp','frame',26,68,4,4,5,1.8);put(t,'t',(0,0,0),a)
        put(sub(berth,14),'b%d'%i,pol(80,a+.42,0),a+.42);put(sub(berth,14),'b%d'%i,pol(80,a-.42,0),a-.42)
        put(sub(truss,'fa','frame',0,30,3,3,4,1.4),'fa',pol(80,a,0),a);put(sub(fan,42,14),'f%d'%i,pol(154,a,2),0,1,(0,.38,a))
        cyl('fj','hull',pol(108,a,0),pol(116,a,0),5)
# ---------- Iskari ----------
def isk_a():                              # a flower that opens towards the star
    start();orb((0,0,8),17,'glow',20)
    for i in range(6):                    # cage of thin claws round the heart
        a=i*pi/3+pi/6;blade('cg',lambda u:tuple(pol(9+17*sin(pi*(.1+.75*u)),a+.5*u,-22+58*u)),lambda u:tuple(pol(1,a+pi/2+.5*u)),lambda u:3.4*(1-.7*u),lambda u:1.3,1,0,9,'hull2',.5)
    for i in range(7):                    # petals, cells on the inner face
        a=i*2*pi/7;blade('pt',lambda u:tuple(pol(20+96*u**.9,a+.16*u*u,-24+20*u+52*u*u)),lambda u:tuple(pol(1,a+pi/2+.16*u*u)),lambda u:31*max(0,sin(pi*(.07+.86*u)))**.75*(1-.18*u),lambda u:3.2*(1-.6*u)+.4,5,.022,15,'hull',.8,'glow',None,(6,24,VI),(.12,.93),False,.7)
        b=a+pi/7;blade('sp',lambda u:tuple(pol(24+52*u,b,-28+4*u-16*u*u)),lambda u:tuple(pol(1,b+pi/2)),lambda u:11*max(0,sin(pi*(.12+.8*u)))+.5,lambda u:2.6*(1-.6*u),2,.05,8,'hull2',.55,'accent')
        lathe('sh','glow',pol(122,a+.18,54),pol(1,a+.2,.8),[(0,.2),(5,2.2),(13,.2)],4)
    vl('s0','hull',[(-46,15),(-36,22),(-24,24),(-18,19)],7);vl('s1','hull2',[(-104,3),(-86,9),(-60,11),(-46,13)],7);vl('s2','hull',[(-150,.4),(-128,4),(-104,6)],7)
    for z,r in((-46,15.6),(-60,11.6),(-86,9.6),(-104,6.4)): band('sg',z,r,1.3,7 if 0 else 14)
    for i in range(3):                    # floating docks round the stem
        a=i*2*pi/3+.3;blade('dk',lambda u:tuple(pol(46,a+1.5*u,-84+4*sin(pi*u))),lambda u:tuple(pol(1,a+1.5*u)),lambda u:8.5*max(0,sin(pi*(.08+.84*u)))+.6,lambda u:4*max(0,sin(pi*(.1+.8*u)))+.4,3,.05,12,'hull',.55,'accent','glow');c=a+.75;beam('dkb','hull2',pol(9,c,-82),pol(38,c,-80),2.4);collar('dkc','accent',pol(54.5,c,-80),pol(1,c),4.6,3.2,1.2,14)
def isk_b():                              # two moons that never touch, round a tall needle
    start();orb((0,0,0),15,'glow',20)
    for k in(0,1):
        o=k*pi
        blade('mn',lambda u:tuple(pol(84-14*u,o+.2+2.75*u,(1 if k else -1)*(10-20*u))),lambda u:tuple(pol(1,o+.2+2.75*u,.12)),lambda u:26*max(0,sin(pi*(.05+.86*u)))**.8+.8,lambda u:6.5*max(0,sin(pi*(.06+.84*u)))**.7+.5,8,.014,32,'hull',.58,'glow','accent',None,er=1)
        for u in(.3,.5,.7): c=o+.2+2.75*u;beam('mb','hull2',pol(12,c,0),pol(62,c,0),3)
        for u in(.38,.62):
            c=o+.2+2.75*u;put(sub(berth,8,'hull','accent'),'b%d'%k,pol(102,c,0),c)
    for i in range(5):                    # sails, a crown of leaves above, cells on both faces
        a=i*2*pi/5+.3;blade('sl',lambda u:tuple(pol(13+50*sin(pi*.62*u),a+.25*u,20+100*u)),lambda u:tuple(pol(1,a+pi/2+.25*u)),lambda u:21*max(0,sin(pi*(.06+.88*u)))**.8+.4,lambda u:1.7*(1-.5*u)+.3,4,.02,14,'hull2',.82,'glow',None,(5,24,VI),(.08,.94),True,.6)
        b=a+pi/5;blade('sd',lambda u:tuple(pol(12+30*sin(pi*.6*u),b,-18-56*u)),lambda u:tuple(pol(1,b+pi/2)),lambda u:10*max(0,sin(pi*(.08+.86*u)))+.3,lambda u:1.8,2,.04,10,'hull',.6,'accent')
    vl('n0','hull',[(12,15),(20,14),(40,7),(90,3.4),(150,.4)],7);vl('n1','hull',[(-120,.4),(-70,3.6),(-34,8),(-20,14),(-12,15)],7)
    for z,r in((28,11.6),(48,6.8),(-44,7),(-60,5.2)): band('ng',z,r,1.4,14)
    for i in range(7): a=i*2*pi/7;blade('cg',lambda u:tuple(pol(13+5*sin(pi*u),a+.4*u,-16+32*u)),lambda u:tuple(pol(1,a+pi/2+.4*u)),lambda u:2.4,lambda u:1,1,0,7,'hull2',.5)
# ---------- Foundry ----------
def rack(nx=4,ny=3,mats=CU,miss=()):      # panels bolted to a scaffold, along +x
    beam('rk','frame',(0,-10*ny,0),(0,10*ny,0),2.2)
    for j in range(ny):
        y=(j-(ny-1)/2)*20;truss('rt','frame',0,nx*17+4,1.6,1.6,nx*2,.9,(y,-2.4),.35)
        for i in range(nx):
            if (i,j) in miss: continue
            c=(12+17*i,y,1.2);box('rf','steel',c,(15.6,18,1),.15);x,yy=c[0],c[1];cells('rc',[(x-7,yy-8.2,1.7),(x+7,yy-8.2,1.7),(x+7,yy+8.2,1.7),(x-7,yy+8.2,1.7)],2,5,mats,.12)
            bolts('rb','copper',(x,yy,1.6),UP,8.6,4,.5,.7,pi/4) if (i+j)%2 else None
def fou_a():                              # clockwork: gears on one axle
    start();cyl('ax','steel',(0,0,-92),(0,0,96),7,k=14)
    for z,R,T,q,m in((-4,86,13,36,'frame'),(34,56,10,26,'hull'),(62,36,8,18,'copper'),(-44,60,10,28,'copper')):
        gear('g%d'%z,m,(0,0,z),UP,R,T,q,R*.075,.72);ring('gi%d'%z,'steel',(0,0,z),UP,R*.7,2.2,32,6);collar('gg%d'%z,'glow',(0,0,z+T/2+.3),UP,R*.86,R*.84,.6,48);collar('gg%d'%z,'glow',(0,0,z-T/2-.3),UP,R*.86,R*.84,.6,48)
        for i in range(6): a=i*pi/3+z*.03;beam('gs%d'%z,'hull2',pol(8,a,z),pol(R*.72,a,z),T*.55)
        bolts('gb%d'%z,'steel',(0,0,z+T/2),UP,R*.78,18,1.1,1.4)
        cyl('gh%d'%z,'hull',(0,0,z-T*.8),(0,0,z+T*.8),R*.24,k=12)
    for a,R0,z,r,q,m in((.7,86,-4,26,11,'copper'),(.7+pi,86,-4,26,11,'copper'),(2.4,56,34,20,10,'steel'),(-.75,60,-44,22,10,'steel')):   # small gears that mesh
        p=pol(R0+r*.93,a,z);gear('m','%s'%m,p,UP,r,11,q,r*.17,.4);cyl('mh','hull2',p-(0,0,12),p+(0,0,12),r*.3);collar('mg','glow',p+(0,0,5.9),UP,r*.62,r*.56,.6,24);beam('ma','frame',p-(0,0,13),pol(10,a,z-15),4);beam('ma','frame',p+(0,0,13),pol(10,a,z+15),4)
    for i in range(8):                    # works on the big gear
        a=i*pi/4+.2;k=i%4
        if k==0: put(sub(lambda:(box('s','hull2',(0,0,7),(18,24,14),2),[vl('ch','dark',[(14,3.4),(30,2.4),(30.5,3),(33,3)],10,(0,y,0)) for y in(-7,0,7)],[vl('chg','heat',[(33,2),(33.6,2)],10,(0,y,0)) for y in(-7,0,7)])),'w%d'%i,pol(68,a,2),a)
        elif k==1: [tank('tk','cream',pol(68,a+o,3),pol(68,a+o,24),6.4,14) for o in(-.12,.1)];pipe('tp','copper',[pol(68,a-.12,24),pol(68,a-.12,29),pol(68,a+.1,29),pol(68,a+.1,24)],1)
        elif k==2: put(sub(lambda:(box('s','hull',(0,0,8),(20,22,16),2),grille('g',(10.4,0,9),(1,16,8),'y',7,'dark','glow'),box('p','pcb',(0,0,16.6),(14,16,1),.1))),'w%d'%i,pol(68,a,2),a)
        else: put(sub(lambda:(beam('c','paint',(0,0,0),(0,0,30),3.4),beam('c','paint',(-10,0,30),(26,0,30),3),pipe('h','steel',[(22,0,29),(22,0,12)],.4),box('l','copper',(22,0,9),(8,8,6),.8))),'w%d'%i,pol(66,a,2),a)
    vl('t0','hull',[(74,16),(80,20),(92,20),(98,12)],10);band('tg',86,20.6,1.6,20);vl('t1','dark',[(98,8),(112,3),(128,.8)],8);vl('b0','hull',[(-100,10),(-94,18),(-78,18),(-70,12)],10);vl('b1','heat',[(-103,7),(-100,9)],12);band('tg',-86,18.6,1.6,20)
    for s in(-1,1):
        put(sub(truss,'x','frame',14,62,4,4,5,2),'x%d'%(s+1),(0,0,86),s*pi/2);put(sub(rack,5,4,CU,((4,3),) if s>0 else ((3,0),)),'r%d'%(s+1),(0,s*58,86),s*pi/2,1,(s*.32,0,s*pi/2))
        put(sub(truss,'x','frame',14,62,4,4,5,2),'x%d'%(s+1),(0,0,-86),s*pi/2);put(sub(berth,8,'hull','paint'),'q%d'%(s+1),(0,s*60,-86),s*pi/2)
    for a in(0,pi): put(sub(berth,6,'hull','paint'),'q3',pol(86,a+.05,-4),a+.05)
def fou_b():                              # assembly line: an open yard with hulls at three stages
    start();L=118
    for z in(-24,24):
        for y in(-30,30): beam('rl','frame',(-L,y,z),(L,y,z),4.4);pipe('rp','copper',[(-L,y*1.12,z),(L,y*1.12,z)],1.2)
    for i in range(9):
        x=-L+i*2*L/8
        for y in(-30,30): beam('po','frame',(x,y,-24),(x,y,24),3.4)
        for z in(-24,24): beam('po','frame',(x,-30,z),(x,30,z),3.4)
        if i<8:
            for y in(-30,30): pipe('pd','steel',[(x,y,-24 if i%2 else 24),(x+2*L/8,y,24 if i%2 else -24)],.7)
        box('pg','glow',(x,-32,0),(2,.6,18),.05);box('pg','glow',(x,32,0),(2,.6,18),.05)
    for x,q in((-74,0),(-2,1),(72,2)):    # keel, ribs, finished hull
        box('kl','steel',(x,0,-9),(54,4,3),.6)
        if q<2: [ring('rb','copper' if q==0 else 'hull2',(x+o,0,0),(1,0,0),11-abs(o)*.16,1.1,14,5) for o in range(-24,25,8)]
        if q==1: box('hl','cream',(x-12,0,0),(28,17,14),3);box('hl','hull',(x+6,0,-4),(14,18,8),2)
        if q==2: box('hl','cream',(x,0,0),(58,18,15),4,None,.5);box('hl','hull2',(x-8,0,0),(24,34,3),1);[cyl('he','dark',(x-34,y,0),(x-28,y,0),4) for y in(-6,6)];[cyl('hg','glow',(x-35,y,0),(x-34,y,0),3) for y in(-6,6)];box('ha','copper',(x+6,0,8),(20,8,3),.8)
        box('gn','paint',(x+14,0,19),(6,60,5),.8);box('gt','dark',(x+14,6,14),(6,7,6),.8);pipe('gh','steel',[(x+14,6,11),(x+14,6,7)],.6)
        for s in(-1,1): ram('ar',(x-10,s*28,10),(x-6,s*11,3),1.7);box('sp','heat',(x-6,s*10.4,3),(1.6,1.6,1.6),.2)
    # works at both ends
    box('e0','hull',(-L-22,0,0),(40,72,56),5);plates_=[box('e0p','hull2',(-L-22,s*37,0),(30,3,38),1) for s in(-1,1)];box('e1','hull',(L+16,0,0),(28,70,54),5)
    for y in(-24,-8,8,24): vl('ch','dark',[(28,5),(52,3.8),(52.6,4.8),(56,4.8)],10,(-L-26,y,0));vl('chg','heat',[(56,3.4),(56.6,3.4)],10,(-L-26,y,0))
    for z in(-16,0,16): grille('eg',(-L-42.4,0,z),(1,52,8),'y',12,'dark','glow')
    for y in(-20,0,20): tank('tk','cream',(L+34,y,-20),(L+34,y,20),8.5,16);collar('tkb','copper',(L+34,y,0),UP,9.2,8,2,16)
    gear('gw','copper',(-L+1,0,0),(1,0,0),24,6,18,3,.5);gear('gw','copper',(L-1,0,0),(1,0,0),24,6,18,3,.5)
    for x in(-84,-28,28,84):              # solar racks along one side, so that the yard stays open
        beam('rs','frame',(x,30,24),(x,52,50),3);beam('rs','frame',(x,30,-24),(x,52,-10),3);beam('rs','frame',(x,52,50),(x,52,-10),2.4)
        put(sub(rack,4,2,CU,((3,1),) if x==28 else ()),'rf%d'%(int(x)%4),(x,46,40),0,1,(0,-.45,pi/2))
    for x in(-60,0,60):
        for s in(-1,1): put(sub(berth,10,'hull','paint'),'q%d'%(s+1),(x,s*32,-24),s*pi/2)
    truss('ms','frame',-L-30,-L-14,2,2,2,1);vl('an','steel',[(28,1.6),(84,.5)],8,(L+16,12,0));put(sub(dish,13,.3,18,'hull'),'ds',(L+16,-14,38),0,1,(0,-.5,-.5))
# ---------- free port ----------
def free_port():                          # a hollow rock with a town on it
    start();rock((0,0,-10),58,21,(1.25,1,.8),52)
    for a,z,r in((-.75,8,12),(-1.35,-6,8),(-.2,-12,7),(1.5,16,8),(2.7,4,10),(4,8,9)):   # lit tunnels
        p=pol(66 if abs(cos(a))>.6 else 56,a,z-10);d=pol(1,a,.15);collar('tn','steel',p,d,r+3,r-.5,8,20);lathe('tg','warm',p,d,[(0,r-.6),(1,r-.6)],18);[box('tl','accent',p+pol(4,a)+A3(0,0,r+3.4),(1,8,1),.1,(0,0,a))]
    for i in range(150):                  # lit windows cut into the rock
        a=kit.rng.uniform(0,2*pi);z=kit.rng.uniform(-.75,.45);c=sqrt(1-z*z);V=A3(c*cos(a),c*sin(a),z);F=kit.P[('rock','rock')][0]-A3(0,0,-10);k=int(np.argmax(F@(V)/np.linalg.norm(F,axis=1)));q=F[k];box('wn','warm',q*1.004+A3(0,0,-10),(1.6,1.1+2.4*(i%3==0),1.1),.05,(0,0,a))
    kit.rng=np.random.default_rng(9);C=['cream','hull','copper','paint','hull2','teal','rust2','hull']
    for i in range(46):                   # town of boxes on top
        a=kit.rng.uniform(0,2*pi);r=34*sqrt(kit.rng.uniform(0,1));s=kit.rng.uniform(9,16);h=kit.rng.uniform(8,15)+(34-r)*.75;z=30-r*r*.012;box('tw%d'%(i%6),C[i%8],pol(r,a,z+h/2-4),(s,s*.8,h),1,(0,0,a//(pi/4)*(pi/4)))
        for q in range(2): box('twg','warm',pol(r,a,z+h*(.45+.3*q)-3),(s+.5,s*.5,1),.05,(0,0,a//(pi/4)*(pi/4)))
    vl('tt','cream',[(40,7),(74,5),(78,10),(86,10),(90,5)],12);band('ttg',82,10.4,2.4,20,'warm');vl('tm','steel',[(90,1.2),(118,.4)],7);put(sub(dish,11,.3,18),'d',(-12,16,64),0,1,(0,-.5,2.2))
    for i,(a,m) in enumerate(((-.35,m_cargo),(.75,m_hab),(2.1,m_tank),(3.5,m_cargo),(4.6,m_dock))):
        t=sub(truss,'j','frame',40,86,3.4,3.4,5,1.7);put(t,'j%d'%i,(0,0,-8),a);put(sub(m),'jm%d'%i,pol(86,a,-8),a,.85)
    for i,a in enumerate((.2,1.35,2.75,4.05,5.3)): put(sub(berth,30,('hull','cream','copper','hull2','cream')[i],'accent'),'b%d'%i,pol(52,a,-26),a)
    # sails from everywhere: Concord blue, Foundry copper, Iskari violet
    for a,mts,L,W,z,t in((1.05,BL,84,44,36,.2),(1.05+pi,CU,74,46,34,-.15),(2.5,VI,62,34,30,.35),(2.5+pi,BL,66,36,40,-.3)):
        put(sub(truss,'y','frame',0,40,2.6,2.6,4,1.3),'y',pol(26,a,z),a);put(sub(wing,L,W,5,mts,3,4,'foil','frame','steel',((3,1),) if mts is CU else ((4,-1),) if L==66 else ()),'s%d'%(int(L)%4),pol(62,a,z),a,1,(t,0,a))
    vl('kb','hull2',[(-88,4),(-80,12),(-62,14),(-50,20)],10);band('kg',-70,13.8,1.6,20,'warm')
ALL=dict(cona=con_a,conb=con_b,iska=isk_a,iskb=isk_b,foua=fou_a,foub=fou_b,free=free_port)
if __name__=='__main__':
    out=sys.argv[1] if len(sys.argv)>1 else REPO+'/models'
    for k in sys.argv[2:] or ALL: ALL[k]();[kit.P.update({(n,'pane'):kit.P.pop((n,m))}) for n,m in list(kit.P) if m=='glass'];write(f'{out}/s_{k}.json')
