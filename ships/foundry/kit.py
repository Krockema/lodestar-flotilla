"""Machine parts kit for Foundry ships. x forward, y side, z up. Flat shaded, so no normals are written."""
import numpy as np,json,base64
from math import *
P={};rng=np.random.default_rng(5)
def reset(): P.clear()
def add(n,m,V,F):
    V=np.array(V,float);F=np.array(F,int);t=V[F]
    if np.einsum('ij,ij->i',t[:,0]-V.mean(0),np.cross(t[:,1]-V.mean(0),t[:,2]-V.mean(0))).sum()<0:F=F[:,::-1]
    k=(n,m)
    if k in P:V0,F0=P[k];P[k]=(np.vstack([V0,V]),np.vstack([F0,F+len(V0)]))
    else:P[k]=(V,F)
def nv(a): a=np.array(a,float);return a/np.linalg.norm(a)
def frame(d):
    d=nv(d);h=np.array([0,0,1.]) if abs(d[2])<.9 else np.array([1.,0,0]);u=nv(np.cross(h,d));return d,u,np.cross(d,u)
def skin(R,closed=False):
    R=np.array(R,float);a,b=R.shape[:2];V=R.reshape(-1,3).tolist();F=[]
    for i in range(a if closed else a-1):
        for j in range(b):
            k=(j+1)%b;i2=(i+1)%a;p,q,r,s=i*b+j,i*b+k,i2*b+k,i2*b+j;F+=[(p,q,r),(p,r,s)]
    if not closed:
        for i,fl in((0,1),(a-1,0)):
            V.append(R[i].mean(0).tolist());c=len(V)-1
            for j in range(b):
                k=(j+1)%b;F.append((c,i*b+k,i*b+j) if fl else (c,i*b+j,i*b+k))
    return V,F
BX=1.7
def rot(V,c,r):
    a,b,g=r;X=np.array([[1,0,0],[0,cos(a),-sin(a)],[0,sin(a),cos(a)]]);Y=np.array([[cos(b),0,sin(b)],[0,1,0],[-sin(b),0,cos(b)]]);Z=np.array([[cos(g),-sin(g),0],[sin(g),cos(g),0],[0,0,1]]);return (np.array(V)-c)@(Z@Y@X).T+c
def box(n,m,c,s,b=.7,r=None,tp=1,tz=None):
    """chamfered block; tp narrows the front end"""
    c=np.array(c,float);lx,ly,lz=np.array(s,float)/2
    if min(s)<BX:
        R=[[c+(x,y*(tp if x>0 else 1),z*(tp if x>0 else 1)) for y,z in((ly,lz),(-ly,lz),(-ly,-lz),(ly,-lz))] for x in(-lx,lx)];V,F=skin(R);add(n,m,rot(V,c,r) if r else V,F);return
    b=min(b,lx*.8,ly*.8,lz*.8);R=[]
    for x,i in((-lx,b),(-lx+b,0),(lx-b,0),(lx,b)):
        k=tp if x>0 else 1;kz=(tz or tp) if x>0 else 1;Y,Z=(ly-i)*k,(lz-i)*kz;R.append([c+(x,y,z) for y,z in((Y,Z-b),(Y-b,Z),(-Y+b,Z),(-Y,Z-b),(-Y,-Z+b),(-Y+b,-Z),(Y-b,-Z),(Y,-Z+b))])
    V,F=skin(R);add(n,m,rot(V,c,r) if r else V,F)
def lathe(n,m,p,d,prof,k=16,ph=0):
    d,u,w=frame(d);p=np.array(p,float);add(n,m,*skin([[p+d*t+max(r,.01)*(cos(a)*u+sin(a)*w) for a in np.linspace(0,2*pi,k,endpoint=False)+ph] for t,r in prof]))
def cyl(n,m,a,b,r,r2=None,k=14,b0=.12):
    a=np.array(a,float);b=np.array(b,float);L=np.linalg.norm(b-a);r2=r if r2 is None else r2;e=min(r,r2)*b0;k=min(k,8 if r<1.3 else 10 if r<2.3 else 12 if r<5 else k)
    if r<1.3: return lathe(n,m,a,b-a,[(0,r),(L,r2)],k)
    lathe(n,m,a,b-a,[(0,r-e),(e,r),(L-e,r2),(L,r2-e)],k)
def tank(n,m,a,b,r,k=18):
    a=np.array(a,float);b=np.array(b,float);L=np.linalg.norm(b-a);q=[(r*.5*(1-cos(t)),r*sin(t)) for t in np.linspace(.15,pi/2,5)];lathe(n,m,a,b-a,q+[(L-x,y) for x,y in q[::-1]],k)
def ring(n,m,c,d,R,r,k=28,j=8,sq=1):
    d,u,w=frame(d);c=np.array(c,float);add(n,m,*skin([[c+(R+r*cos(b))*(cos(a)*u+sin(a)*w)+r*sq*sin(b)*d for b in np.linspace(0,2*pi,j,endpoint=False)] for a in np.linspace(0,2*pi,k,endpoint=False)],True))
def collar(n,m,c,d,R,r,L,k=24): # flat band
    d,u,w=frame(d);c=np.array(c,float);add(n,m,*skin([[c+q*(cos(a)*u+sin(a)*w)+x*d for q,x in((r,-L/2),(R,-L/2),(R,L/2),(r,L/2))] for a in np.linspace(0,2*pi,k,endpoint=False)],True))
def pipe(n,m,pts,r,k=8,bend=None,fl=0):
    k=min(k,5 if r<.8 else 6);P0=[np.array(p,float) for p in pts];bend=bend or r*2.6;Q=[P0[0]]
    for a,b,c in zip(P0[:-2],P0[1:-1],P0[2:]):
        e=min(bend,np.linalg.norm(b-a)*.48,np.linalg.norm(c-b)*.48);s=b+nv(a-b)*e;t=b+nv(c-b)*e;Q+=[(1-q)**2*s+2*q*(1-q)*b+q*q*t for q in np.linspace(0,1,3 if r<.8 else 4)]
    Q.append(P0[-1]);R=[];u=None
    for i,p in enumerate(Q):
        d=nv(Q[min(i+1,len(Q)-1)]-Q[max(i-1,0)]);u=frame(d)[1] if u is None else nv(u-d*np.dot(u,d));w=np.cross(d,u);R.append([p+r*(cos(a)*u+sin(a)*w) for a in np.linspace(0,2*pi,k,endpoint=False)])
    add(n,m,*skin(R))
    if fl:
        for a,b in zip(P0[:-1],P0[1:]):
            L=np.linalg.norm(b-a);g=max(1,int(L//fl))
            for i in range(g):
                p=a+(b-a)*(i+.5)/g;cyl(n+'f','steel',p-nv(b-a)*r*.3,p+nv(b-a)*r*.3,r*1.5,k=10)
def cable(n,m,a,b,r=.3,sag=4,k=9):
    a=np.array(a,float);b=np.array(b,float);pipe(n,m,[a+(b-a)*t-np.array([0,0,sag*4*t*(1-t)]) for t in np.linspace(0,1,k)],r,5)
def bolts(n,m,c,d,R,q,r=.45,h=.6,ph=0):
    d,u,w=frame(d);c=np.array(c,float)
    for i in range(q):
        a=i*2*pi/q+ph;p=c+R*(cos(a)*u+sin(a)*w);lathe(n,m,p-d*h*.3,d,[(0,r),(h,r)],6)
def gear(n,m,c,d,R,T,q,dep,hole=.35):
    d,u,w=frame(d);c=np.array(c,float);A=[]
    for i in range(q):
        for f,r in((0,R-dep),(.22,R-dep),(.32,R),(.68,R),(.78,R-dep)): A.append(((i+f)*2*pi/q,r))
    add(n,m,*skin([[c+rr*(cos(a)*u+sin(a)*w)+x*d for rr,x in((R*hole,-T/2),(r,-T/2),(r,T/2),(R*hole,T/2))] for a,r in A],True))
def beam(n,m,a,b,s=1.2):
    a=np.array(a,float);b=np.array(b,float);d,u,w=frame(b-a);h=s/2
    if s<1.35: add(n,m,*skin([[e+u*y*h+w*z*h for y,z in((1,1),(-1,1),(-1,-1),(1,-1))] for e in(a,b)]));return
    for o,p,q in((h*.8,h,.18*s),(-h*.8,h,.18*s),(0,.14*s,h*.8)): add(n,m,*skin([[e+u*y*p+w*(o+z*q) for y,z in((1,1),(-1,1),(-1,-1),(1,-1))] for e in(a,b)]))
def truss(n,m,x0,x1,hy,hz,bays,s=1.2,c=(0,0),d=.45):
    X=np.linspace(x0,x1,bays+1);C=[(c[0]+y*hy,c[1]+z*hz) for y,z in((1,1),(-1,1),(-1,-1),(1,-1))]
    for y,z in C: beam(n,m,(x0,y,z),(x1,y,z),s)
    for i,x in enumerate(X):
        for a,b in zip(C,C[1:]+C[:1]):
            beam(n,m,(x,)+a,(x,)+b,s*.8)
            if i<bays: q=(a,b) if i%2 else (b,a);pipe(n+'d',m,[(x,)+q[0],(X[i+1],)+q[1]],d,5)
def fins(n,m,c,d,R,L,q,t=.5,k=16):
    d=nv(d);c=np.array(c,float)
    for i in range(q): p=c+d*(-L/2+L*(i+.5)/q);cyl(n,m,p-d*t/2,p+d*t/2,R,k=k,b0=.03)
def grille(n,c,s,ax='x',q=6,m='dark',lit=None):
    c=np.array(c,float);s=np.array(s,float);i='xyz'.index(ax)
    if lit: box(n+'g',lit,c,s*np.array([.94]*3),.1)
    for k in range(q): o=c.copy();o[i]+=s[i]*((k+.5)/q-.5);z=s*1.04;z[i]=s[i]/q*.42;box(n,m,o,z,.12)
def patch(n,m,c,s,r=None,b=.15,weld='steel'):
    box(n,m,c,s,b,r);c=np.array(c,float);h=np.array(s)/2;i=int(np.argmin(s));j,k=[q for q in range(3) if q!=i];V=[]
    for a,b_ in((j,k),(k,j)):
        for sg in(-1,1):
            q=int(max(3,h[a]*2/1.5))
            for t in range(q):
                p=c.copy();p[a]+=h[a]*(2*(t+.5)/q-1);p[b_]+=sg*h[b_];V.append(p)
    for p in V:
        p=rot([p],c,r)[0] if r else p;z=np.full(3,.85);z[i]=s[i]+.35;box(n+'w',weld,p,z,.2,r)
def ram(n,a,b,r=1,f=.55): # hydraulic cylinder
    a=np.array(a,float);b=np.array(b,float);m=a+(b-a)*f;cyl(n,'dark',a,m,r);cyl(n,'steel',m,b,r*.52);cyl(n,'paint',m-(b-a)*.03,m+(b-a)*.01,r*1.25)
    for p in(a,b): cyl(n,'steel',p-np.array([0,r*1.3,0]),p+np.array([0,r*1.3,0]),r*.9)
def rail(n,pts,h=2.2,m='steel'):
    P0=[np.array(p,float) for p in pts]
    for a,b in zip(P0[:-1],P0[1:]):
        for z in(h,h*.5): pipe(n,m,[a+(0,0,z),b+(0,0,z)],.12,4)
        q=max(1,int(np.linalg.norm(b-a)/3.4))
        for i in range(q+1): p=a+(b-a)*i/q;pipe(n,m,[p,p+(0,0,h)],.13,4)
def write(fn):
    MP={'rust':'copper','red':'copper','grey':'cream','amber':'accent','purple':'dark','heat':'glow'};Q={}
    for (n,m),(V,F) in P.items():
        k=(n,MP.get(m,m))
        if k in Q: V0,F0=Q[k];Q[k]=(np.vstack([V0,V]),np.vstack([F0,F+len(V0)]))
        else: Q[k]=(V,F)
    ms=sorted({k[1] for k in Q});buf=b'';J=dict(asset=dict(version='2.0'),scene=0,scenes=[dict(nodes=[])],nodes=[],meshes=[],materials=[dict(name=m,pbrMetallicRoughness={}) for m in ms],accessors=[],bufferViews=[],buffers=[]);T=0;lo=np.full(3,1e9);hi=-lo
    for (n,m),(V,F) in Q.items():
        lo=np.minimum(lo,V.min(0));hi=np.maximum(hi,V.max(0));V=np.c_[V[:,0],V[:,2],-V[:,1]].astype(np.float32);T+=len(F);ids=[]
        assert np.isfinite(V).all(),n
        sm=len(V)<65535
        for A,ty,ct,tg in((V,'VEC3',5126,34962),(F.astype(np.uint16 if sm else np.uint32).ravel(),'SCALAR',5123 if sm else 5125,34963)):
            while len(buf)%4:buf+=b'\0'
            b=A.tobytes();J['bufferViews'].append(dict(buffer=0,byteOffset=len(buf),byteLength=len(b),target=tg));buf+=b;a=dict(bufferView=len(J['bufferViews'])-1,componentType=ct,count=len(A),type=ty)
            if ty=='VEC3':a.update(min=[float(v) for v in A.min(0)],max=[float(v) for v in A.max(0)])
            J['accessors'].append(a);ids.append(len(J['accessors'])-1)
        J['meshes'].append(dict(primitives=[dict(attributes=dict(POSITION=ids[0]),indices=ids[1],material=ms.index(m))]));J['nodes'].append(dict(name=n,mesh=len(J['meshes'])-1));J['scenes'][0]['nodes'].append(len(J['nodes'])-1)
    J['buffers']=[dict(byteLength=len(buf),uri='data:application/octet-stream;base64,'+base64.b64encode(buf).decode())];json.dump(J,open(fn,'w'));print(fn,'triangles',T,'parts',len(P),'size',lo.round(),hi.round())

def inst(src,pre,at,k=1,ry=0):
    for (n,m),(V,F) in src.items(): add(pre,m,rot(np.array(V)*k,np.zeros(3),(0,0,ry))+np.array(at,float),F)
