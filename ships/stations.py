"""Stations in the Crown style: a broken ring round a core, the opening is the blind side. Parts are separate files so each can be shot off.
Run: python3 ships/stations.py models. x is the guarded front, -x the blind side, z up."""
import sys,os
HERE=os.path.dirname(os.path.abspath(__file__));REPO=os.path.dirname(HERE)
sys.path[:0]=[HERE+'/foundry']
import kit
from kit import *
D2=pi/180
def start(): reset();kit.rng=np.random.default_rng(5)
def sub(fn,*a,**k):                       # build something on its own and hand back its meshes
    old=dict(kit.P);kit.P.clear();fn(*a,**k);r=dict(kit.P);kit.P.clear();kit.P.update(old);return r
def put(src,pre,at,yaw=0,k=1,r=None):     # place it, turned about z or freely
    for (n,m),(V,F) in src.items(): add(pre+n,m,rot(np.array(V)*k,np.zeros(3),r or (0,0,yaw))+np.array(at,float),F)
pol=lambda R,a,z=0:np.array([R*cos(a),R*sin(a),z])
UP=(0,0,1)
def vl(n,m,prof,k=16,at=(0,0,0),ph=0): lathe(n,m,at,UP,prof,k,ph)          # upright lathe, profile (height, radius)
def band(n,z,r,h=1.1,k=24,m='glow',at=(0,0)): collar(n,m,(at[0],at[1],z),UP,r+.35,r-1.5,h,k)
def plates(n,m,z,r,h,q,t=2.2,gap=.12,ph=0,skip=(),lean=0):                  # ring of armour slabs round an upright core
    w=2*r*sin(pi/q)*(1-gap)
    for i in range(q):
        if i in skip: continue
        a=i*2*pi/q+ph;box(n,m,pol(r,a,z),(t,w,h),.8,(0,lean,a))
def noise(V,s): 
    o=np.zeros(len(V));g=np.random.default_rng(s)
    for f,a in((1.2,.5),(2.3,.28),(4.6,.13),(9,.06),(17,.03)):
        for _ in range(3): d=g.normal(size=3);d/=np.linalg.norm(d);o+=a*np.sin(V@d*f*1.7+g.uniform(0,6.3))/1.7
    return o
def rock(at,R,s=1,sq=(1,1,1),q=44):
    t=np.linspace(.02,pi-.02,q//2+1);A=np.linspace(0,2*pi,q,endpoint=False);V=np.array([[(sin(b)*cos(a),sin(b)*sin(a),cos(b)) for a in A] for b in t]).reshape(-1,3)
    g=np.random.default_rng(s+90);r=1+.3*noise(V,s)
    for _ in range(11):
        c=g.normal(size=3);c/=np.linalg.norm(c);w=g.uniform(.12,.34);d=np.arccos(np.clip(V@c,-1,1))/w;r+=np.where(d<1.25,w*.42*(np.minimum(d*d,1)-1)+w*.12*np.exp(-((d-1)/.18)**2),0)
    W=(V*r[:,None]*R*np.array(sq)).reshape(len(t),q,3)+np.array(at,float);add('rock','rock',*skin(W))
# ---------- modules: docked at the origin, growing outward along +x ----------
def neck(L=9,r=5):
    cyl('neck','dark',(-3,0,0),(L,0,0),r*.8);collar('neckc','paint',(1,0,0),(1,0,0),r+1,r-1.5,2);collar('neckc','steel',(L-1,0,0),(1,0,0),r+2.2,r-1.5,2.4)
def m_cargo():
    neck();beam('fr','frame',(8,0,0),(46,0,0),4);C=['paint','cream','hull','copper','hull2','cream','hull','paint'];i=0
    for x in(16,28,40):
        for y in(-1,1):
            for z in(-1,1): box('box%d'%(i%4),C[(i*3)%8],(x,y*6.6,z*5.4),(11,10,9),.6);i+=1
        box('fr','steel',(x+6,0,0),(1.2,25,21),.3)
def m_tank():
    neck();box('tb','hull2',(13,0,0),(8,26,12),2)
    for y,z in((-7.5,4),(7.5,4),(0,-7)):
        tank('tk','hull',(16,y,z),(46,y,z),6.6,12)
        for x in(22,38): collar('tkb','copper',(x,y,z),(1,0,0),7.1,6,1.6,12)
    pipe('tp','steel',[(12,0,8),(12,0,14),(34,0,14),(34,0,4)],.9)
def m_dock():
    neck();
    for z in(-9,9): box('dk','hull',(27,0,z),(36,30,4),1.4)
    for y in(-14,14): box('dks','hull2',(27,y,0),(36,3.6,16),1)
    box('dkb','dark',(11,0,0),(4,26,15),.5);box('dkg','glow',(13.4,0,0),(.6,20,9),.05)
    for y in(-9,-3,3,9): box('dkg','glow',(28,y,6.6),(28,.7,.5),.05)
    box('dkl','paint',(45.4,0,11.4),(1,28,1),.1);box('dkl','paint',(45.4,0,-11.4),(1,28,1),.1);box('dkt','hull2',(22,8,13),(14,7,5),1)
def m_yard():                             # open shipyard: a gantry with a hull on the slip
    neck();box('yb','hull2',(12,0,0),(6,30,18),1.4)
    for y in(-14,14):
        beam('yr','frame',(12,y,8),(58,y,8),2.6);beam('yr','frame',(12,y,-9),(58,y,-9),2.6)
        for x in(22,34,46,57): beam('yr','frame',(x,y,-9),(x,y,8),1.8)
    for x in(26,50): box('yg','paint',(x,0,10.4),(4,32,3),.4);box('yt','dark',(x,4,7),(4,5,4),.5);pipe('yh','steel',[(x,4,6),(x,4,3)],.6)
    box('ysh','cream',(36,0,-2),(34,9,7),2.4,None,.45);box('ysw','frame',(27,0,-2),(13,20,2),.6);cyl('yse','dark',(17,0,-2),(20,0,-2),3)
    for x in(28,36,44): box('yl','glow',(x,-14,-6),(4,.6,1),.05);box('yl','glow',(x,14,-6),(4,.6,1),.05)
def m_lab():
    neck();cyl('lb','cream',(9,0,0),(38,0,0),9.5,k=14);
    for x in(15,24,33): collar('lbw','glow',(x,0,0),(1,0,0),9.9,8.6,1,18)
    collar('lbr','steel',(9.5,0,0),(1,0,0),11,8,2,16);vl('lm','steel',[(8,.9),(24,.5)],6,(28,0,0));put(sub(dish,9),'ld',(28,0,24),0,1,(0,-.5,.4));vl('ls','foil',[(-19,3),(-9,3.4)],8,(18,0,0));pipe('la','steel',[(38,0,0),(54,0,0)],.5)
def m_hab():
    neck();box('hs','hull2',(26,0,0),(32,8,8),1.5)
    for x in(17,36):
        for y in(-1,1):
            cyl('hd','cream',(x,y*4,0),(x,y*19,0),8,k=12);cyl('hr','hull2',(x,y*19,0),(x,y*21,0),8.6,6,12)
            for w in(9,14): collar('hw','glow',(x,y*w,0),(0,1,0),8.35,7.4,.9,12)
    box('hc','hull',(26,0,7),(10,12,5),1.2)
def m_smelt():
    neck();box('sm','hull2',(26,0,-1),(34,24,17),2.4);
    for x in(17,27,37): vl('ch','dark',[(6,5),(14,4.2),(22,3.4),(22.5,3.9),(24.5,3.9)],10,(x,-4,0));vl('chg','heat',[(24.3,2.8),(24.8,2.8)],10,(x,-4,0))
    grille('sg',(26,12.2,0),(28,1,9),'x',8,'dark','heat');pipe('sp','copper',[(14,6,7),(14,6,13),(38,6,13),(38,6,7)],1.3);box('sc','paint',(43.4,0,-1),(1.4,20,3),.2)
def m_gun(R=13):
    neck(9,6);cyl('gb','hull',(9,0,0),(16,0,0),8,11,8);vl('gt','hull2',[(-13,R*.5),(-9,R),(6,R),(9.5,R*.78)],8,(24,0,0),pi/8);plates('gp','hull',-1.5,R+1.4,12,8,3,.1,0);[box('gp2','paint',(24,0,-10),(R*1.4,3,1),.2)]
    # plates() centres on the origin, so shift them
    for k in(('gp','hull'),): V,F=kit.P[k];kit.P[k]=(V+np.array([24,0,0]),F)
def shield(L=44):                         # emitter on its own arm: an orb held by three claws
    neck(8,4);truss('sa','frame',6,L-6,3.4,3.4,max(2,int(L/11)),1.5);pipe('sac','copper',[(4,0,0),(L,0,0)],1.1)
    c=np.array([L+15,0,0]);cyl('sb','hull',(L-8,0,0),(L+2,0,0),9,7,10);lathe('orb','glow',c-(7,0,0),(1,0,0),[(7-7*cos(t),7*sin(t)) for t in np.linspace(.1,pi-.1,9)],14)
    for i in range(3):
        a=i*2*pi/3+pi/2;o=np.array([0,cos(a),sin(a)]);pts=[np.array([L,0,0])+o*6,np.array([L+6,0,0])+o*15,np.array([L+20,0,0])+o*15.5,np.array([L+30,0,0])+o*7]
        for p,q,w in zip(pts[:-1],pts[1:],(4.6,3.8,2.6)): beam('scl','hull',p,q,w)
        cyl('scc','copper',pts[1]-(2,0,0),pts[1]+(3,0,0),3.2)
    collar('scr','copper',c-(8,0,0),(1,0,0),13,11,1.6,24);collar('scr','steel',c+(4,0,0),(1,0,0),17.5,15.6,1.6,30)
def dish(R,dep=.3,q=28,m='cream'):        # bowl opening along +x
    T=np.linspace(.06,1,8);A=np.linspace(0,2*pi,q,endpoint=False);fr=[[(dep*R*t*t+o,R*t*cos(a),R*t*sin(a)) for a in A] for t in T for o in(0,)];bk=[[(dep*R*t*t-.05*R-.3,R*t*cos(a),R*t*sin(a)) for a in A] for t in T[::-1]]
    add('bowl',m,*skin(fr+bk,True));collar('bowr','steel',(dep*R,0,0),(1,0,0),R*1.03,R*.97,R*.05+.3,q)
    for t in(.45,.75): collar('bowk','hull2',(dep*R*t*t+.012*R,0,0),(1,0,0),R*t+.02*R,R*t-.02*R,.02*R,q)
    for i in range(3): a=i*2*pi/3;pipe('feed','steel',[(dep*R*.8,R*.88*cos(a),R*.88*sin(a)),(R*.82,0,0)],max(.25,R*.012),5)
    cyl('feedc','dark',(R*.74,0,0),(R*.92,0,0),R*.07,R*.05,8);cyl('feedg','glow',(R*.70,0,0),(R*.74,0,0),R*.06,k=8);cyl('hubd','hull2',(-R*.22,0,0),(0,0,0),R*.24,R*.14,10)
def solar(L=60,W=22,n=5):
    pipe('sr','steel',[(0,0,0),(L,0,0)],1);h=(L-8)/n
    for i in range(n):
        for s in(-1,1): box('sfr','frame',(8+h*(i+.5),s*(W/4+1),0),(h*.92,W/2-1,.7),.1);box('panel','panel',(8+h*(i+.5),s*(W/4+1),.45),(h*.84,W/2-2,.4),.05)
def arc_ring(n,R,z,w,h,a0,a1,q,m='hull',lit=True,b=2.5):
    s=(a1-a0)/q;L=2*R*sin(s/2)
    for i in range(q):
        a=a0+s*(i+.5);box(n+str(i%3),m if i%3 else ('hull2' if m=='hull' else m),pol(R,a,z),(w,L*.95,h),b,(0,0,a));box(n+'j','dark',pol(R,a0+s*i,z),(w*.8,4,h*.8),1,(0,0,a0+s*i))
        if lit:
            for o in(-1,1): box(n+'w','glow',pol(R+o*(w/2+.1),a,z+h*.12),(.5,L*.62,1.1),.05,(0,0,a))
    box(n+'j','dark',pol(R,a1,z),(w*.8,4,h*.8),1,(0,0,a1))
def habwheel(R,r=8,ax=UP,at=(0,0,0),q=36,spk=6):
    ring('hw_t','cream',at,ax,R,r,q,10,1.15);ring('hw_in','glass',at,ax,R-r*.42,r*.72,q,8,.8)
    for o in(-1,1): collar('hw_l','glow',np.array(at)+np.array(nv(ax))*o*r*.45,ax,R+r*.96,R+r*.7,.9,q)
    collar('hw_b','hull2',at,ax,R+r*1.08,R+r*.8,r*.5,q);d,u,w=frame(ax)
    for i in range(spk):
        a=i*2*pi/spk;o=cos(a)*u+sin(a)*w;pipe('hw_s','hull2',[np.array(at)+o*10,np.array(at)+o*(R-r*.6)],2.3);cyl('hw_s2','hull',np.array(at)+o*(R-r*2.2),np.array(at)+o*(R-r*.6),4.2,k=8);cyl('hw_p','paint',np.array(at)+o*(R+r*.6),np.array(at)+o*(R+r*1.3),3,k=8)
def dome(at,R):
    vl('dmb','hull2',[(-3,R*.7),(0,R*1.1),(2,R*1.1)],16,at);lathe('dmg','glass',np.array(at)+(0,0,1.5),UP,[(R*sin(t)*.8,R*cos(t)) for t in np.linspace(0,1.5,6)],16)
    for i in range(4): a=i*pi/4;P0=[np.array(at)+np.array([R*1.01*cos(t)*cos(a),R*1.01*cos(t)*sin(a),1.5+R*.81*sin(t)]) for t in np.linspace(0,pi,9)];pipe('dmr','steel',P0,.35,5)
# ---------- wrecks: real hulls from the game, cut and re-used by the raiders ----------
MM=dict(p=dict(hull='frame',hull2='hull',dark='dark',accent='dark',glow='dark'),f=dict(hull='frame',hull2='hull',dark='dark',accent='dark',glow='dark',rad='dark',pcb='dark',cream='hull',foil='copper'),r=dict(hull='hull',hull2='hull2',dark='dark',accent='accent',glow='glow'))
def load(f):
    J=json.load(open(f'{REPO}/models/{f}.json'));B=base64.b64decode(J['buffers'][0]['uri'].split(',')[1]);R={}
    def acc(i):
        a=J['accessors'][i];b=J['bufferViews'][a['bufferView']];c={5126:np.float32,5123:np.uint16,5125:np.uint32}[a['componentType']];k={'VEC3':3,'SCALAR':1}[a['type']]
        return np.frombuffer(B,c,a['count']*k,b.get('byteOffset',0)+a.get('byteOffset',0)).reshape(-1,k)
    def walk(i,M):
        n=J['nodes'][i];L=np.eye(4)
        if 'matrix' in n:L=np.array(n['matrix']).reshape(4,4).T
        else:
            if 'rotation' in n:x,y,z,w=n['rotation'];L[:3,:3]=[[1-2*(y*y+z*z),2*(x*y-z*w),2*(x*z+y*w)],[2*(x*y+z*w),1-2*(x*x+z*z),2*(y*z-x*w)],[2*(x*z-y*w),2*(y*z+x*w),1-2*(x*x+y*y)]]
            if 'scale' in n:L[:3,:3]=L[:3,:3]*np.array(n['scale'])
            if 'translation' in n:L[:3,3]=n['translation']
        M=M@L
        if 'mesh' in n:
            for p in J['meshes'][n['mesh']]['primitives']:
                m=J['materials'][p['material']]['name'];m=MM[f[0]].get(m,m);V=acc(p['attributes']['POSITION']).astype(float)@M[:3,:3].T+M[:3,3];V=np.c_[V[:,0],-V[:,2],V[:,1]];F=acc(p['indices']).reshape(-1,3).astype(int);k=('w'+m,m)
                if k in R:R[k]=(np.vstack([R[k][0],V]),np.vstack([R[k][1],F+len(R[k][0])]))
                else:R[k]=(V,F)
        for c in n.get('children',[]):walk(c,M)
    for i in J['scenes'][0]['nodes']:walk(i,np.eye(4))
    return R
def cut(src,x0,x1):                       # keep the hull between two frames, torn at the ends
    R={}
    for k,(V,F) in src.items():
        c=V[F].mean(1);j=3*np.sin(c[:,1]*.7)+3*np.sin(c[:,2]*.9);F2=F[(c[:,0]>x0+j)&(c[:,0]<x1+j)]
        if len(F2):u,i=np.unique(F2,return_inverse=True);W=V[u].copy();W[:,0]=np.clip(W[:,0],x0-7,x1+7);R[k]=(W,i.reshape(-1,3))
    return R
def wreck(src,pre,at,r,k=1):              # raw placement: these meshes keep their own winding
    for (n,m),(V,F) in src.items():
        W=rot(V*k,np.zeros(3),r)+np.array(at,float);key=(pre+n,m)
        if key in kit.P:V0,F0=kit.P[key];kit.P[key]=(np.vstack([V0,W]),np.vstack([F0,F+len(V0)]))
        else:kit.P[key]=(W,F)
def spike(a,b,r): lathe('spk','hull',a,np.array(b,float)-np.array(a,float),[(0,r),(np.linalg.norm(np.array(b,float)-np.array(a,float)),.1)],4)
def chain(a,b,sag=8,r=1.1): cable('chn','dark',a,b,r,sag,10)
def redcore(at,R):
    lathe('orb','glow',np.array(at)-(0,0,R),UP,[(R-R*cos(t),R*sin(t)) for t in np.linspace(.1,pi-.1,9)],14)
    for i in range(6): a=i*pi/3;b=np.array(at,float);pipe('cage','hull2',[b+pol(R*.5,a,-R*1.5),b+pol(R*1.35,a+.2,-R*.6),b+pol(R*1.35,a+.3,R*.6),b+pol(R*.5,a+.4,R*1.5)],R*.13,5)
# ---------- the cores ----------
def crown_hub(m='hull',r=30):
    vl('hub0','dark',[(-30,8),(-24,18),(-14,r*.8)],16);vl('hub1',m,[(-14,r),(-10,r+3),(6,r+3),(12,r-2)],16);vl('hub2','hull2',[(12,r*.75),(22,r*.68)],14);vl('hub3',m,[(22,r*.6),(26,r*.62),(34,r*.45),(37,r*.3)],12);plates('hpl','hull2',-2,r+3,11,14,2.4,.14)
    band('hw1',9,r+1.4);band('hw2',17,r*.73);band('hw3',28,r*.6);band('ha',-9,r+3.2,1.6,24,'paint');vl('hm','steel',[(27,1.4),(62,.5)],7,(-14,0,0));vl('hg','glow',[(-31,6),(-30,7)],12)
def crown(kind):
    start();R=96;G=42*D2;a0,a1=-pi+G,pi-G;w,h=(17,20)
    A=[0,75*D2,-75*D2]
    if kind=='fortress':
        w,h=26,34;arc_ring('rg',R,0,w,h,a0,a1,16,'hull',False,5)
        for i in range(16):
            a=a0+(a1-a0)*(i+.5)/16
            for z in(-1,1): box('rp%d'%(i%4),'hull',pol(R+12,a,z*8),(8,31,14.5),2.4,(0,z*.28,a))
            box('rl','glow',pol(R+17.4,a,0),(.8,22,1.3),.05,(0,0,a));box('mer','hull2',pol(R+4,a,20),(12,16,9),2,(0,0,a));box('mer','hull2',pol(R+2,a,-19),(12,18,7),2,(0,0,a))
        for a in(a0,a1): s=1 if a>0 else -1;box('horn','hull',pol(R+2,a+s*.09,0),(32,16,42),5,(0,0,a));box('hornp','paint',pol(R+2,a+s*.178,0),(20,1.2,24),.2,(0,0,a))
    elif kind=='research':
        arc_ring('rg',R,0,9,11,a0,a1,24,'cream');arc_ring('rh',R-15,-16,4,4,a0,a1,24,'hull2',False,.8)
        for i in range(13): a=a0+(a1-a0)*i/12;beam('rx','frame',pol(R,a,-4),pol(R-15,a,-16),1.7)
        for i in range(12): a=a0+(a1-a0)*(i+.5)/12;put(sub(dish,8.5,.3,16),'pt%d'%(i%4),pol(R,a,14),0,1,(0,-pi/2+.5,a+pi))
    else: arc_ring('rg',R,0,w,h,a0,a1,18,'cream' if kind=='colony' else 'hull')
    # hub and spokes
    if kind=='mining':
        rock((0,0,-8),56,8,(1.12,1.0,.85),52);put(sub(crown_hub),'',(0,0,48),0,.72)
        for a in A:
            s=1.6;P0=[pol(R-10,a,0),pol(76,a,10),pol(50,a,6)];beam('jaw','paint',P0[0],P0[1],9);beam('jaw','paint',P0[1],P0[2],7);cyl('jawj','steel',P0[1]-pol(6,a+pi/2),P0[1]+pol(6,a+pi/2),5.6)
            for o in(-1,1): put(sub(ram,'jr',(88,o*6,-8),(60,o*4,-4),2.2),'j%d'%o,(0,0,0),a)
        for a in(35*D2,-75*D2): beam('up','frame',pol(R-6,a,8),pol(20,a,48),4)
        vl('hotg','heat',[(33,17),(34.4,17)],16,(0,0,0));vl('hotc','dark',[(30,21),(36,19)],16)
    else:
        if kind!='research': crown_hub('cream' if kind=='colony' else 'hull',30 if kind!='fortress' else 34)
        for a in A+([25*D2,-25*D2] if kind=='fortress' else []): t=sub(truss,'sp','frame',28,R-6,6,5,5,2.2);put(t,'t',(0,0,-1),a);put(sub(cyl,'spt','hull2',(28,0,-1),(R-6,0,-1),4),'t',(0,0,0),a)
    if kind=='research':
        vl('hub0','dark',[(-34,8),(-26,20),(-14,26)],16);vl('hub1','hull',[(-14,28),(-2,30),(2,26)],18);band('hw1',-8,29.4);put(sub(dish,52,.24,40),'big',(0,0,6),0,1,(0,-pi/2,0))
    if kind=='colony':
        habwheel(60,7.5,UP,(0,0,16),40,6)
        for a in(25*D2,-25*D2,75*D2,-75*D2,125*D2,-125*D2): dome(pol(R,a,11),11)
    if kind=='fortress': plates('hp','hull',-2,37,22,10,5,.08);vl('ht','hull',[(24,24),(30,26),(38,20)],8);band('hx',27,25,1.4,8)
    ro=R+w/2 if kind!='research' else R+4.5
    if kind=='fortress': ro=R+14
    for a in A: collar('dock','steel',pol(ro,a,0),pol(1,a),9,4,3,16)
    if kind in('mining','colony'):
        for a,f in zip((38*D2,-38*D2),(m_smelt,m_cargo) if kind=='mining' else (m_hab,m_hab)): put(sub(f),'x_',pol(ro+1,a,0),a,.8)
def simplify(src,g):                     # weld points on a coarse grid, for wrecks that need no fine detail
    R={}
    for k,(V,F) in src.items():
        q,i=np.unique(np.round(V/g).astype(int),axis=0,return_inverse=True);i=i.ravel();W=np.zeros((len(q),3));np.add.at(W,i,V);W/=np.bincount(i)[:,None];F=i[F];F=F[(F[:,0]!=F[:,1])&(F[:,1]!=F[:,2])&(F[:,0]!=F[:,2])]
        F=F[np.unique(np.sort(F,1),axis=0,return_index=True)[1]]
        if len(F): R[k]=(W,F)
    return R
def den(small=False):                    # a ring of dead ships, nose to tail, round a red reactor
    start();R=62 if small else 96;c=.68 if small else 1;K=('p_brk','r_car','p_drv') if small else ('p_brk','f_dst','p_lod','r_car','f_car','p_drv');n=len(K);g=(62 if small else 44)*D2;a0=-pi+g;s=(2*pi-2*g)/n
    redcore((0,0,2),19*c);vl('crw','hull',[(-34*c,8*c),(-26*c,26*c),(-20*c,28*c)],8);vl('crw2','hull',[(24*c,28*c),(29*c,26*c),(42*c,8*c)],8)
    for i in range(8): a=i*pi/4+.2;beam('crb','hull2',pol(27*c,a,-22*c),pol(27*c,a+.15,26*c),4*c)
    for i,k in enumerate(K): a=a0+s*(i+.5);wreck(simplify(cut(load(k),-50,58),GRID.get(k,2.2)),'w%d'%i,pol(R,a,3*sin(i*2)),(.35*sin(i*1.9),.06,a+pi/2),.86*(.82 if small else 1))
    for i in range(n+1):
        a=a0+s*i;box('knot%d'%i,'hull',pol(R,a,0),(28*c,14,30*c),4,(.1,0,a));box('knotg','glow',pol(R+14.4*c,a,2),(.7,8,1.4),.05,(0,0,a))
        for o in(-1,1): spike(pol(R+10*c,a+.04*o,o*8*c),pol(R+(44+8*sin(i*2))*c,a+.06*o,o*20*c),4*c)
    for a in ((0,) if small else (a0+s,a0+3*s,a0+5*s)): beam('spk2','frame',pol(26*c,a,0),pol(R-10*c,a,0),7*c)
    for i in((1,) if small else (1,3,5)): a=a0+s*i;chain(pol(27*c,a+.3,20*c),pol(R-10*c,a+.35,10*c),12*c);chain(pol(27*c,a-.3,-18*c),pol(R-10*c,a-.35,-6*c),12*c)
    for a in ((0,) if small else (0,75*D2,-75*D2)): collar('dock','steel',pol(R+16*c,a,0),pol(1,a),9,4,3,16);beam('dockb','hull2',pol(R,a,0),pol(R+15*c,a,0),8)
GRID=dict(f_car=3.4,f_dst=3,r_car=2.4)
def part(fn,c):                          # one part on its own, moved so that its middle sits at the origin
    start();src=sub(fn);put(src,'',(-c,0,0))
# ---------- fixed layout in game axes (x front, y up, z right) ----------
def layout():
    T={};pl=lambda R,a,y:[round(R*cos(a*D2),1),y,round(-R*sin(a*D2),1),a]   # x, y, z, bearing in degrees
    for k,dock,y,top,M,S in(('min',104.5,10.4,[0,74.8,0],(25,58),(97,120)),('res',100.5,6,[96,6,0],(23,46),(92,115)),('col',104.5,10.4,[0,37.2,0],(50,100),(12,112)),('for',110,24.6,[0,38.4,0],(25.9,60.4),(94.9,112.1)),('den',112,15.4,[0,42.2,0],(45.3,90.7),(0,136)),('out',78,10.5,[0,28.8,0],(39.3,),(118,))):
        R=62 if k=='out' else 100 if k=='for' else 96;pm=lambda q:[pl(R,s*a,y) for a in q for s in((1,-1) if a else (1,))]
        g=pol(R+4,(118 if k=='out' else 138)*D2)+pol(30,166*D2);T[k]=dict(slots=[pl(dock+31,a,0) for a in((0,) if k=='out' else (0,75,-75))],gen=[round(g[0],1),0,round(-g[1],1),166],large=top,medium=pm(M),light=pm(S))
    return T
if __name__=='__main__':
    out=sys.argv[1] if len(sys.argv)>1 else REPO+'/models'
    for k,n in(('mining','min'),('research','res'),('colony','col'),('fortress','for')): crown(k);write(f'{out}/s_{n}.json')
    for n,sm in(('den',False),('out',True)): den(sm);write(f'{out}/s_{n}.json')
    for n,f,c in(('yrd',m_yard,27),('lab',m_lab,27),('gun',m_gun,24),('fue',m_tank,27),('hng',m_dock,27),('gen',lambda:shield(40),30)): part(f,c);write(f'{out}/s_{n}.json')
    for k,v in layout().items(): print(k,json.dumps(v))
