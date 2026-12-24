from kit import *
def engines(P,x=-60,r=5):
    for y,z in P:
        cyl('engm','dark',(x+15,y,z),(x+9,y,z),r*.8,r*.55,14);lathe('eng','steel',(x+9,y,z),(-1,0,0),[(0,r*.5),(2,r*.6),(6,r*.86),(11,r*1.05),(11.4,r*1.0),(10.6,r*.92),(7,r*.7)],16)
        for t,q in((3,.72),(5.5,.88),(8,1)): collar('engr','copper',(x+9-t,y,z),(1,0,0),r*q+.45,r*q-.4,.6,16)
        for i in range(3): a=i*2*pi/3+.5;ram('engg',(x+13,y+r*1*cos(a),z+r*1*sin(a)),(x+4,y+r*.95*cos(a),z+r*.95*sin(a)),.42)
        cyl('engh','glow',(x+1.6,y,z),(x+1.2,y,z),r*.7,k=18)
def rack(n,c,s,ax=1): # electronics rack with boards and lights
    c=np.array(c,float);lx,ly,lz=s;q=max(3,int(lx/1.3))
    for sg in(-1,1): beam(n,'steel',c+(-lx/2,0,sg*lz/2),c+(lx/2,0,sg*lz/2),.7)
    for i in range(q):
        x=c[0]-lx/2+(i+.5)*lx/q;box(n+'b','dark' if i%3 else 'pcb',(x,c[1],c[2]),(lx/q*.55,ly,lz*.88),.1)
        if i%2==0: box(n+'l','glow' if i%4 else 'amber',(x,c[1]+ax*ly/2,c[2]+lz*(.3-.15*(i%3))),(lx/q*.4,.25,.5),.05)
def loom(pts,q=4,r=.28,w=.62): # bundle of cables running together
    for i in range(q):
        o=np.array([0,((i%2)-.5)*w,(i//2-.5)*w]);pipe('loom',('dark','red','dark','copper','cream','dark')[i%6],[np.array(p,float)+o for p in pts],r,5,2)
def radi(n,root,d,L,x0,x1,q=9): # radiator wing: header pipes and dull red panels
    root=np.array(root,float);d=nv(d);nrm=np.cross(d,(1,0,0));
    for x in(x0,x1): pipe(n+'p','steel',[(x,)+tuple(root[1:]),np.array((x,)+tuple(root[1:]))+d*L],.55,6)
    for i in range(q):
        a=np.array([0,*root[1:]])+d*(2.5+(L-3)*(i+.5)/q);h=(L-3)/q*.42
        for nm,m,xx0,xx1,t in((n,'rad',x0+.8,x1-.8,.14),(n+'e','dark',x0+.4,x0+1.4,.3),(n+'e','dark',x1-1.4,x1-.4,.3),(n+'e','dark',(x0+x1)/2-.4,(x0+x1)/2+.4,.3)):
            add(nm,m,*skin([[np.array([x,0,0])+a+d*h*u+nrm*t*v for u,v in((1,1),(-1,1),(-1,-1),(1,-1))] for x in(xx0,xx1)]))
    pipe(n+'p','steel',[(x0,)+tuple(root[1:]+d[1:]*L),(x1,)+tuple(root[1:]+d[1:]*L)],.6,6)
def arm(n,p0,dirs,m='paint'): # robot arm: list of segment vectors
    p=np.array(p0,float);r=1.7
    lathe(n,'dark',p-np.array([0,0,1]),(0,0,1),[(0,r*1.4),(1.4,r*1.4),(2,r)],12)
    for i,v in enumerate(dirs):
        q=p+np.array(v,float);w=nv(np.cross(v,(0,1,.13)));s=nv(np.cross(w,v));cyl(n+'j','steel',p-s*r*1.15,p+s*r*1.15,r,k=12);cyl(n+'jc','amber',p-s*r*1.25,p+s*r*1.25,r*.45,k=8)
        for o in(-.55,.55): beam(n,m,p+s*o*r,q+s*o*r*.8,r*.8)
        pipe(n+'h','dark',[p+w*r*.9,(p+q)/2+w*r*1.5,q+w*r*.7],.28,5);p=q;r*=.8
    e=nv(dirs[-1]);d,u,w=frame(e);cyl(n+'j','steel',p-e*.6,p+e*1.2,r*1.1,k=10)
    for a in(0,2.1,4.2):
        o=cos(a)*u+sin(a)*w;pipe(n+'g','steel',[p+e*1+o*.8,p+e*2.6+o*2,p+e*4.6+o*.7],.34,5)
    return p+e*5

A3=(pi/2,pi/2+2*pi/3,pi/2+4*pi/3)
pt=lambda x,r,a:(x,r*cos(a),r*sin(a))
def rails(x0,x1,R,s=1.2,step=5.5,AA=A3,o=.13):
    for a in AA:
        for q in(-o,o): beam('rail','frame',pt(x0,R,a+q),pt(x1,R,a+q),s)
        n=max(1,int(round((x1-x0)/step)));h=(x1-x0)/n
        for i in range(n): beam('rail','frame',pt(x0+i*h,R,a+(-o if i%2 else o)),pt(x0+i*h+h,R,a+(o if i%2 else -o)),s*.45)
def line(x0,x1,r=1.15,step=3.4,c=(0,0),k=1):
    cyl('beam','glow',(x0,)+c,(x1,)+c,r,k=8)
    for x in np.arange(x0+2,x1-1,step): collar('tube','steel',(x,)+c,(1,0,0),r*2.5,r*1.75,r*.6,12)
def magnet(x,R,odd,k=1,c=(0,0),leg=None,n=None,ring_=True):
    n=n or (8 if odd else 6)
    for q in range(n):
        a=q*2*pi/n+pi/n;m=('paint' if q==1 else 'cream') if odd else('cream' if q%3 else 'copper');r=R-2.2*k;p=np.array([x,c[0]+r*cos(a),c[1]+r*sin(a)])
        box('mag','hull' if q%2 else m,p,(5.4*k,min(6*k,2*r*sin(pi/n)*1.12),3.6*k),.7*k,(a+pi/2,0,0));cyl('mag','copper',p-(3.4*k,0,0),p+(3.4*k,0,0),1.15*k,k=6);box('magl','glow',p+np.array([0,cos(a),sin(a)])*1.95*k,(1.6*k,.7*k,.35*k),.05,(a+pi/2,0,0))
    if ring_:
        for s in(-1,1): collar('mag','copper',(x+s*3.2*k,)+c,(1,0,0),R-3.9*k,R-5.1*k,1.2*k,18)
    if leg:
        for a in A3: beam('mags','steel',pt(x,R-k,a),pt(x,leg,a),1.3*k)
def storage(n,x,R,r=2.3,q=16,k=1,teeth=False,mats=('paint','copper','dark')):
    ring(n,'hull',(x,0,0),(1,0,0),R,r,max(24,2*q),6)
    for i in range(q):
        a=i*2*pi/q;p=np.array(pt(x,R,a));box(n,mats[0] if i%4==0 else mats[1+i%2],p,(6.6*k,4.4*k,5.4*k),.6*k,(a,0,0));box(n,'glow',p+np.array([0,2.9*k*cos(a),2.9*k*sin(a)]),(3*k,.5*k,1*k),.05,(a,0,0))
        if teeth: b=a+pi/q;t=np.array(pt(x,R+r+1.6*k,b));box(n,'steel',t,(5.4*k,5.4*k,3.6*k),.5,(b,0,0));cyl(n,'copper',t-(3.3*k,0,0),t+(3.3*k,0,0),.9*k)
    for s in(-1,1): collar(n,'glow',(x+s*(r+.55),0,0),(1,0,0),R+.45*k,R-.45*k,.5,max(24,2*q))
def spokes(n,x,r0,R,q=6,dx=6,s=1.3):
    for i in range(q):
        a=i*2*pi/q+pi/q
        for e in(-dx,dx): beam(n,'frame',pt(x+e,r0,a),pt(x,R,a),s)
def caps(x0,q,R,a0,k=1,o=.2,L=4):
    for i in range(q):
        for e in(-o,o): x=x0+(L+1)*k*i;a=a0+e;cyl('cap','foil' if (i+(e>0))%3 else 'dark',pt(x,R,a),pt(x+L*k,R,a),1.75*k,k=10);cyl('cap','copper',pt(x+L*k,R,a),pt(x+(L+.7)*k,R,a),.6*k,k=5)
def emitter(x,R,q=4,k=1,ph=pi/4,n='emc',L=16):
    collar('em','steel',(x+2*k,0,0),(1,0,0),R+1.1*k,R-1.4*k,2.4*k,20)
    for i in range(q):
        a=i*2*pi/q+ph;P0=[np.array(pt(x+u*k,r,a)) for u,r in((0,R),(L/2,R*1.2),(L,R*.59))];t=np.array([0,-sin(a),cos(a)])*1.9*k;beam(n,'hull',P0[0],P0[1],3*k);beam(n,'steel',P0[1],P0[2],2.2*k);cyl(n,'copper',P0[2],pt(x+(L+2)*k,R*.44,a),1.1*k,.4*k,6);cyl(n,'dark',P0[1]-t,P0[1]+t,1.7*k,k=8)
