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
def tube(path,rad,n=10,sq=(1,1)):   # swept tube, frame carried along the path
    path=np.array(path,float);R=[];u=None;L=len(path);loop=np.linalg.norm(path[0]-path[-1])<1e-6
    for i,p in enumerate(path):
        t=(path[1]-path[-2]) if loop and i in(0,L-1) else path[min(i+1,L-1)]-path[max(i-1,0)];t=t/max(np.linalg.norm(t),1e-9)
        if u is None:
            u=np.cross([0,0,1],t)
            if np.linalg.norm(u)<.2: u=np.cross([1,0,0],t)
        u=u-t*np.dot(u,t);u/=np.linalg.norm(u);w=np.cross(t,u);R.append([p+rad[i]*(cos(a)*u*sq[0]+sin(a)*w*sq[1]) for a in np.linspace(0,2*pi,n,endpoint=False)])
    return fix(*grid(R))
def ell(c,r,n=12,m=8):
    R=[[(c[0]+r[0]*cos(t),c[1]+r[1]*sin(t)*cos(a),c[2]+r[2]*sin(t)*sin(a)) for a in np.linspace(0,2*pi,n,endpoint=False)] for t in np.linspace(.12,pi-.12,m)];return fix(*grid(R))

buf=b""
def write(path_):
    global buf
    buf=b""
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
    json.dump(J,open(path_,'w'));A=np.vstack([p[1] for p in P.values()]);assert np.isfinite(A).all();print(path_,'triangles',tri,A.min(0).round(),A.max(0).round())