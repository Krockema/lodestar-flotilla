#!/usr/bin/env python3
"""Iskari destroyer: a manta ray built as smooth lofted surfaces. Writes models/i_dst.json (glTF).
The game uses wing variant D; A, B and C are the other proposals (second argument).
Axes while modelling: x forward, y side, z up."""
import numpy as np,json,base64,sys
from math import *
P={}   # name -> (material, verts, faces)
def add(n,m,V,F):
    V=np.array(V,float);F=np.array(F,int)
    if n in P: m0,V0,F0=P[n];P[n]=(m0,np.vstack([V0,V]),np.vstack([F0,F+len(V0)]))
    else: P[n]=(m,V,F)
def mir(V,F): return np.array(V)*[1,-1,1],np.array(F)[:,::-1]
def both(n,m,V,F): add(n,m,V,F);add(n,m,*mir(V,F))
def grid(R,closed=True,cap0=True,cap1=True):   # rings of equal length -> skin
    R=np.array(R,float);a,b=R.shape[:2];V=R.reshape(-1,3).tolist();F=[]
    for i in range(a-1):
        for j in range(b if closed else b-1):
            k=(j+1)%b;p,q,r,s=i*b+j,i*b+k,(i+1)*b+k,(i+1)*b+j;F+=[(p,q,r),(p,r,s)]
    for on,i,fl in ((cap0,0,1),(cap1,a-1,0)):
        if on and closed:
            V.append(R[i].mean(0).tolist());c=len(V)-1
            for j in range(b):
                k=(j+1)%b;F.append((c,i*b+k,i*b+j) if fl else (c,i*b+j,i*b+k))
    return V,F
def fix(V,F):   # outward faces
    V=np.array(V,float);F=np.array(F,int);t=V[F];vol=np.einsum('ij,ij->i',t[:,0],np.cross(t[:,1],t[:,2])).sum();return V,(F if vol>0 else F[:,::-1])
def itp(X,Y,x):  # smooth curve through points
    X=np.array(X,float);Y=np.array(Y,float);o=1 if X[0]<X[-1] else -1;X=X[::o];Y=Y[::o];d=np.diff(Y)/np.diff(X);m=np.r_[d[0],[0 if d[i]*d[i+1]<=0 else 2*d[i]*d[i+1]/(d[i]+d[i+1]) for i in range(len(d)-1)],d[-1]]
    x=np.clip(x,X[0],X[-1]);i=min(np.searchsorted(X,x,'right')-1,len(X)-2);h=X[i+1]-X[i];t=(x-X[i])/h
    return (2*t**3-3*t*t+1)*Y[i]+(t**3-2*t*t+t)*h*m[i]+(-2*t**3+3*t*t)*Y[i+1]+(t**3-t*t)*h*m[i+1]
def tube(path,rad,n=10,sq=(1,1)):   # swept tube with flattened section
    path=np.array(path,float);R=[]
    for i,p in enumerate(path):
        t=path[min(i+1,len(path)-1)]-path[max(i-1,0)];t/=np.linalg.norm(t);u=np.cross([0,0,1],t);u/=np.linalg.norm(u);w=np.cross(t,u)
        R.append([p+rad[i]*(cos(a)*u*sq[0]+sin(a)*w*sq[1]) for a in np.linspace(0,2*pi,n,endpoint=False)])
    return fix(*grid(R))
def ell(c,r,n=12,m=8):
    R=[[(c[0]+r[0]*cos(t),c[1]+r[1]*sin(t)*cos(a),c[2]+r[2]*sin(t)*sin(a)) for a in np.linspace(0,2*pi,n,endpoint=False)] for t in np.linspace(.12,pi-.12,m)];return fix(*grid(R))
# ---- body: width, height and centre line along x
X=[-46,-38,-26,-10,6,20,30,36];W=[1.6,4,9,14,16,15,13.4,12.6];HU=[1.2,2.6,5.4,8.4,9,7.4,5.6,4.6];HD=[1.2,2.2,4.2,6,6.4,5.4,4.2,3.4];Z=[.6,.6,.6,.4,0,-.4,-.8,-1]
def sec(x,k=1,n=36,dx=0):
    w,u,d,z=(itp(X,q,x) for q in (W,HU,HD,Z));o=[]
    for a in np.linspace(0,2*pi,n,endpoint=False):
        c,s=cos(a),sin(a);y=w*k*copysign(abs(c)**.82,c);h=(u if s>0 else d)*k*abs(s)**1.05;o.append((x+dx+(1.6*s if x>30 else 0),y,z+copysign(h,s)))
    return o
xs=np.linspace(-46,36,40)
rings=[sec(x) for x in xs]+[sec(36,.95,dx=1.1),sec(36,.86,dx=1)]
add('body','hull2',*fix(*grid(rings,cap1=True)))
mouth=[sec(36,.87,dx=1.25),sec(36,.84,dx=-1),sec(33,.8),sec(30,.7),sec(27,.55)]
V,F=grid(mouth,cap0=False,cap1=False);add('mouth','dark',np.array(V)+[2.4,0,0],np.array(F)[:,::-1])
add('throat','glow',*ell((30.5,0,-1),(1.5,7.6,2.2)))
rim=np.array(sec(36,.93,48,dx=1.7));add('lip','accent',*tube(np.vstack([rim,rim[:1]]),[.42]*49,6))
# pale shoulders, as on the animal
for sg in (1,-1):
    G=[[(x,sg*y,itp(X,Z,x)+itp(X,HU,x)*sqrt(max(0,1-(y/itp(X,W,x))**2.3))+.34) for y in np.linspace(2.2,min(11.5,2.4+max(0,.2+9.2*sin(pi*(x+16)/44))),7)] for x in np.linspace(-15,27,24)]
    V,F=grid(G,closed=False);t=np.array(V)[np.array(F)];nz=np.cross(t[:,1]-t[:,0],t[:,2]-t[:,0])[:,2].sum();add('back','hull',V,F if nz>0 else np.array(F)[:,::-1])
# ---- wing: stations along the span; the outer part bows up into a winglet
S=np.linspace(0,1,30)
VAR=sys.argv[2] if len(sys.argv)>2 else 'D'
# le/te: leading and trailing edge along the span; arc: span length; bow: climb angle; sp: where the pod sits
K={'A':dict(arc=50,s=[0,.2,.4,.6,.78,.9,1],le=[27,19,8,-5,-18,-29,-41],te=[-28,-27,-27,-30,-37,-43,-48],bs=[0,.5,.72,.86,1],bow=[.03,.06,.3,.95,1.25],sp=.72),
 'B':dict(arc=38,s=[0,.2,.4,.6,.78,.9,1],le=[27,14,0,-14,-25,-33,-41],te=[-28,-31,-35,-39,-43,-46,-49],bs=[0,.45,.7,.86,1],bow=[.02,.02,.12,.6,1.1],sp=.86),
 'C':dict(arc=52,s=[0,.2,.4,.6,.78,.9,1],le=[27,20,11,0,-12,-22,-34],te=[-28,-26,-24,-26,-32,-38,-44],bs=[0,.18,.42,.6,.8,1],bow=[.55,.5,.1,-.35,-.6,-.75],sp=.9),
 'D':dict(arc=54,s=[0,.2,.4,.6,.78,.9,1],le=[27,20,10,-3,-17,-28,-40],te=[-28,-27,-26,-28,-35,-41,-46],bs=[0,.2,.45,.7,1],bow=[.05,.3,.75,1.15,1.35],sp=.8)}[VAR]
LE=lambda s:itp(K['s'],K['le'],s);TE=lambda s:itp(K['s'],K['te'],s);TH=lambda s:itp([0,.25,.55,.8,1],[9.5,6.4,4.2,2.6,.7],s)
arc=K['arc'];bow=lambda s:itp(K['bs'],K['bow'],s)
Y=[7.];ZC=[-.4];fine=np.linspace(0,1,400)
for a,b in zip(fine[:-1],fine[1:]): Y.append(Y[-1]+(b-a)*arc*cos(bow(a)));ZC.append(ZC[-1]+(b-a)*arc*sin(bow(a)))
at=lambda s:(np.interp(s,fine,Y),np.interp(s,fine,ZC))
def wsec(s,n=13,off=0,lo=0,hi=1,top=None):
    le,te,t=LE(s),TE(s),TH(s);y,z=at(s);a=bow(s);o=[]
    f=lambda c:t*2.6*(.2969*sqrt(c)-.126*c-.3516*c*c+.2843*c**3-.1036*c**4)*1.0
    C=lo+(hi-lo)*(1-np.cos(np.linspace(0,pi,n)))/2
    def pt(c,sg): h=sg*f(c)*(1 if sg>0 else .75)+off*sg;return (le+(te-le)*c,y-h*sin(a),z+h*cos(a))
    if top: return [pt(c,top) for c in C]
    return [pt(c,1) for c in C]+[pt(c,-1) for c in C[-2:0:-1]]
both('wing','hull2',*fix(*grid([wsec(s) for s in S])))
def patch(n,m,s0,s1,c0,c1,off,side=1,k=14):
    G=[wsec(s,9,off,c0(u) if callable(c0) else c0,c1(u) if callable(c1) else c1,side) for u,s in zip(np.linspace(0,1,k),np.linspace(s0,s1,k))]
    V,F=grid(G,closed=False);t=np.array(V)[np.array(F)];nz=np.cross(t[:,1]-t[:,0],t[:,2]-t[:,0])[:,2].sum()
    if nz*side<0: F=np.array(F)[:,::-1]
    both(n,m,V,F)
patch('wingp','hull',.16,.72,lambda u:.13+.1*u,lambda u:.62-.22*u,.3);patch('wingp','hull',.16,.6,.2,.6,.25,-1)
for c in (.3,.42,.54): patch('vein','glow',.2,.66,c,c+.018,.46)
both('winge','glow',*tube([(LE(s)+.25,)+at(s) for s in np.linspace(.12,.985,30)],[.55*(1-.5*u) for u in np.linspace(0,1,30)],6))
# ---- gun pods, carried where the wing starts to bow
sp=K['sp'];yp,zp=at(sp);px0=(LE(sp)+TE(sp))/2+15
L=[(18,.2),(15,1.4),(8,2.7),(-4,3.3),(-18,3.1),(-30,2.2),(-38,.9),(-41,.2)]
pod=lambda k,d:[[(x-15+px0,yp+r*k*cos(a),zp+r*k*sin(a)*.86) for a in np.linspace(0,2*pi,16,endpoint=False)] for x,r in d]
both('pod','hull',*fix(*grid(pod(1,L))))
for x,r in ((5,3.2),(-24,3.15)): both('podr','accent',*fix(*grid(pod(1,[(x+.7,r-.6),(x+.7,r+.3),(x-.7,r+.3),(x-.7,r-.6)]))))
both('podg','glow',*ell((px0+2.6,yp,zp),(2.2,.9,.8)))
# ---- lobes beside the mouth: short, soft, curling in and down
lb=lambda u:(27+13.5*sin(u*2.15),10.8+1.5*sin(u*pi*.8)-9.6*u**2.2,-3.2-7.2*u**1.25)
q=np.linspace(0,1,16);both('lobe','hull',*tube([lb(u) for u in q],[2.7*(1-.6*u**2.2) for u in q],12,(.62,1.3)))
both('lobee','glow',*tube([(lb(u)[0]+.9+.5*u,lb(u)[1]+.95*(1-u),lb(u)[2]-.5-1.1*u) for u in np.linspace(.2,.9,10)],[.36]*10,6))
# ---- small things
both('eyes','glow',*ell((29.5,13.2,1.2),(2,1.1,1.1)))
for i in range(5): both('gill','dark',*tube([(16-4.6*i,3.5,-5.9),(14.4-4.6*i,8,-5.3),(12-4.6*i,11.2,-3.8)],[.25,.62,.25],6))
fin=[(-27,4.4),(-34,11),(-39,12.4),(-39.5,10),(-37,2.6)]
n=len(fin);V=[(x,s*(.8 if i in(0,n-1) else .3),z) for s in(1,-1) for i,(x,z) in enumerate(fin)];F=[(0,i,i+1) for i in range(1,n-1)]+[(n,n+i+1,n+i) for i in range(1,n-1)]+[t for i in range(n) for t in((i,(i+1)%n,n+(i+1)%n),(i,n+(i+1)%n,n+i))]
add('fin','hull2',*fix(V,F))
add('tail','hull2',*tube([(-44-u*44,0,.7+2.5*u*u) for u in np.linspace(0,1,12)],[1.7*(1-u)+.22 for u in np.linspace(0,1,12)],8))
for u in (.12,.26,.4): add('tailr','accent',*tube([(-43.4-u*44,0,.7+2.5*u*u),(-44.6-u*44,0,.7+2.5*u*u)],[2.1*(1-u)+.5]*2,12))
both('vent','dark',*tube([(-24,9.4,.6),(-35,8.2,.8),(-39,7.6,.8)],[2.2,2.5,1.9],12))
# ---- write glTF: y up, z = -side
mats=['hull','hull2','dark','accent','glow'];buf=b'';J=dict(asset=dict(version='2.0'),scene=0,scenes=[dict(nodes=[])],nodes=[],meshes=[],materials=[dict(name=m,pbrMetallicRoughness={}) for m in mats],accessors=[],bufferViews=[],buffers=[])
def acc(A,typ,ct,tgt):
    global buf
    while len(buf)%4: buf+=b'\0'
    b=A.tobytes();J['bufferViews'].append(dict(buffer=0,byteOffset=len(buf),byteLength=len(b),target=tgt));buf+=b;a=dict(bufferView=len(J['bufferViews'])-1,componentType=ct,count=len(A) if typ!='SCALAR' else A.size,type=typ)
    if typ=='VEC3': a.update(min=[float(v) for v in A.min(0)],max=[float(v) for v in A.max(0)])
    J['accessors'].append(a);return len(J['accessors'])-1
tri=0
for n,(m,V,F) in P.items():
    V=np.c_[V[:,0],V[:,2],-V[:,1]].astype(np.float32);t=V[F];fn=np.cross(t[:,1]-t[:,0],t[:,2]-t[:,0]);N=np.zeros_like(V)
    key={};idm=np.array([key.setdefault(tuple(np.round(v,3)),len(key)) for v in V]);Q=np.zeros((len(key),3))
    for k in range(3): np.add.at(Q,idm[F[:,k]],fn)
    N=Q[idm];N=(N/np.maximum(np.linalg.norm(N,axis=1),1e-9)[:,None]).astype(np.float32);tri+=len(F)
    J['meshes'].append(dict(primitives=[dict(attributes=dict(POSITION=acc(V,'VEC3',5126,34962),NORMAL=acc(N,'VEC3',5126,34962)),indices=acc(F.astype(np.uint32).ravel(),'SCALAR',5125,34963),material=mats.index(m))]))
    J['nodes'].append(dict(name=n,mesh=len(J['meshes'])-1));J['scenes'][0]['nodes'].append(len(J['nodes'])-1)
J['buffers']=[dict(byteLength=len(buf),uri='data:application/octet-stream;base64,'+base64.b64encode(buf).decode())]
json.dump(J,open(sys.argv[1] if len(sys.argv)>1 else '../models/i_dst.json','w'));print('triangles',tri,'pod at y %.1f z %.1f, tip y %.1f z %.1f, pod x %.1f'%(yp,zp,*at(1),px0-24))
