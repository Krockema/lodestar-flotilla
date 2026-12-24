"""Raiders as night hunters: flat black armour shards around a red core. Straight edges only."""
import iskari as alien
from iskari import *
def slab(n,m,Q,out,h,k,sym):   # plain raised plate, ten triangles
    Q=np.array(Q,float);c=Q.mean(0);o=nv(np.cross(Q[2]-Q[0],Q[3]-Q[1]));V=np.vstack([Q-o*.05,c+(Q-c)*(1-k)+o*h]);F=[(4,5,6),(4,6,7)]
    for i in range(4): j=(i+1)%4;F+=[(i,j,4+j),(i,4+j,4+i)]
    (both if sym else add)(n,m,V,np.array(F))
def dress(n,Q,out,h,sym=False):   # one armour field: plate, vent, double hatch or light slit
    Q=np.array(Q,float)
    if np.cross(Q[2]-Q[0],Q[3]-Q[1])@np.array(out)<0:Q=Q[[1,0,3,2]]
    z=rng.random();size=min(np.linalg.norm(Q[1]-Q[0]),np.linalg.norm(Q[3]-Q[0]))
    if size<.9:return
    if z<.6: slab(n+'pl','hull',Q,out,h,.14,sym);(z<.2 and size>2) and slab(n+'pk','hull2',quad(Q,.25,.75,.25,.75),out,h*1.9,.12,sym)
    elif z<.75:
        slab(n+'pl','hull',Q,out,h*.6,.12,sym)
        for i in range(3): slab(n+'vt','dark',quad(Q,.2,.8,.2+.22*i,.32+.22*i),out,h*1.5,.05,sym)
    elif z<.88: slab(n+'pk','hull2',quad(Q,.1,.46,.12,.88),out,h,.06,sym);slab(n+'pl','hull',quad(Q,.54,.9,.12,.88),out,h,.06,sym);slab(n+'gl','glow',quad(Q,.47,.53,.2,.8),out,h*.8,0,sym)
alien.dress=dress
def face(n,m,Q,out,sym):
    Q=np.array(Q,float);c=Q.mean(0);k=len(Q);V=np.vstack([Q,c])+nv(out)*rng.random()*.006;F=np.array([(k,i,(i+1)%k) for i in range(k)]);t=V[F]
    if (np.cross(t[:,1]-t[:,0],t[:,2]-t[:,0]).sum(0))@np.array(out)<0:F=F[:,::-1]
    (both if sym else add)(n+m[:5],m,V,F)
def tiles(n,Q,out,size,sym,h=.2):
    Q=np.array(Q,float);a=max(np.linalg.norm(Q[1]-Q[0]),np.linalg.norm(Q[2]-Q[3]));b=max(np.linalg.norm(Q[3]-Q[0]),np.linalg.norm(Q[2]-Q[1]));A,B=max(1,round(a/size)),max(1,round(b/size))
    for i in range(A):
        for j in range(B): dress(n,quad(Q,(i+.04)/A,(i+.96)/A,(j+.05)/B,(j+.95)/B),out,h,sym)
def shard(n,T,th,ins=.2,sym=False,low=.6,ed=(),size=5.5,up=None,det=True,edr=.24):
    T=np.array(T,float);c=T.mean(0);N=nv(sum(np.cross(T[i]-c,T[(i+1)%len(T)]-c) for i in range(len(T))));u=V3(*(up or (0,.001,1)));N=N if N@u>0 else -N;k=len(T);q=c+(T-c)*(1-ins);U=q+N*th;L=q-N*th*low
    for j in range(k):
        i=(j+1)%k;e=(T[j]+T[i])/2-c
        face(n,'hull',[T[j],T[i],U[i],U[j]],e+N*th*2,sym);face(n,'hull',[T[j],T[i],L[i],L[j]],e-N*th*2,sym)
    for R,s in((U,1),(L,-1)):
        face(n,'hull2',R,N*s,sym)
        if det:
            for i in range((k-2)//2): tiles(n,[R[i],R[i+1],R[k-2-i],R[k-1-i]],N*s,size,sym)
    for j in ed: a,b=T[j],T[(j+1)%k];(both if sym else add)(n+'edge','accent',*tube([a+(b-a)*.04,b-(b-a)*.04],[edr]*2,4))
    return U
def mir(H): return H+[(x,-y,z) for x,y,z in H[::-1] if abs(y)>.01]   # half outline to whole
def bar(m,a,b,r,sym=False,k=4,n='bar'): (both if sym else add)(n,m,*tube([a,b],[r,r],k))
def strip(a,b,w,h,m='glow',sym=False,n='core'):   # flat light bar
    a,b=V3(*a),V3(*b);s=nv(np.cross(b-a,(0,0,1)))*w;u=V3(0,0,h);(both if sym else add)(n,m,*fix(*grid([[p+s+u,p-s+u,p-s-u,p+s-u] for p in(a,b)])))
def dart(c,k,n='bird'):
    c=V3(*c);T=lambda L:[tuple(c+V3(*p)*k) for p in L];d=dict(det=False,ins=.3)
    shard(n,T(mir([(12,0,0),(2,2.4,0),(-9,2,0)])),1.5*k,**d);
    for s in(1,-1): shard(n,T([(5,s*2.4,0),(-3,s*8,-.6),(-9,s*7,-.6),(-7,s*2.2,0)]),.6*k,**d)
    add(n+'g','glow',*ell(tuple(c+V3(-9.4,0,0)*k),(.4*k,1.3*k,.6*k),6,4))
def ftr():
    shard('hull',mir([(14,0,0),(3,2.5,.2),(-9,2.1,.3)]),1.6,size=3.4);shard('wing',[(6,2.8,0),(-2,8,-.6),(-10,9.6,-1),(-7,2.6,0)],.7,sym=True,ed=(1,),size=3,edr=.14);shard('fin',[(-4,2,1.4),(-9,2,1.4),(-12.5,4.4,4.6),(-10.5,4.2,4.4)],.25,sym=True,up=(0,1,.6),det=False);drive([(-11,0,.2,1.3,.7)])
    return dict(cls='ftr',L=27,hp=[('f',4,-1.3,0)],glow=[[-11,.2,0,7]],orb=[])
def int_():   # claw: short body, wings reaching forward past the nose
    shard('hull',mir([(13,0,0),(4,3.4,.3),(-11,3,.5),(-17,0,.5)]),2.2,size=3.6);strip((7,0,1.6),(-6,0,2.6),.24,.12)
    shard('wing',[(5,3.6,.2),(-3,12,1.6),(-15,15,2.2),(-10,3.2,.4)],1.15,sym=True,size=3.4)
    shard('claw',[(28,11.4,-1.6),(-2,12.2,1.4),(-15.4,15.4,2.2),(-2,18.4,1.6)],1.05,sym=True,ed=(3,),size=3.2,edr=.17)
    shard('fin',[(-6,2.8,-1.2),(-12,2.6,-1.2),(-20,5.4,-7.4),(-16.6,5.2,-7)],.32,sym=True,up=(0,1,-.6),ed=(2,),size=3,edr=.14)
    drive([(-18,1.3,.5,1.1,.8),(-18,-1.3,.5,1.1,.8)]);return dict(cls='int',L=45,hp=[('f',12,-.7,13.2),('f',12,-.7,-13.2),('f',10,-.8,0),('u',-7,2.7,0)],glow=[[-18,.5,1.3,9],[-18,.5,-1.3,9]],orb=[])
def frg():   # trident: dagger with two long prongs
    shard('hull',mir([(43,0,0),(14,4,.3),(-24,5,.5),(-34,0,.5)]),3.2);shard('deck',mir([(12,0,3.4),(-3,2.3,3.6),(-27,2.2,3.4)]),1.7,size=4);strip((30,0,1.5),(13,0,3.5),.25,.15)
    shard('wing',[(0,5.2,0),(4,14.6,1.6),(-9,15.6,1.6),(-24,5.4,0)],1.3,sym=True,size=4.4);bar('dark',(-9,3,0),(-3,16,1.7),.8,True)
    shard('prong',[(38,19.4,3),(6,15.4,1.8),(-18,18.4,2.2),(-2,22,3)],1.7,sym=True,ed=(3,),size=4.4);shard('keel',[(-4,0,-2.4),(-22,0,-2.4),(-37,0,-12),(-29,0,-12)],.6,up=(0,1,0),ed=(2,),size=4)
    shard('fin',[(-16,5,1.4),(-26,4.6,1.4),(-38,11,9.6),(-32,10.4,9.4)],.45,sym=True,up=(0,1,.6),size=4);drive([(-36,2,.4,1.7,1.1),(-36,-2,.4,1.7,1.1)])
    return dict(cls='frg',L=80,hp=[('u',2,4.8,0),('u',12,3.4,18.4,1),('d',10,.6,18.4,1),('u',21,2.6,0),('d',10,-2,0),('u',-19,5,0),('d',-14,-1.6,3.4,1)],glow=[[-36,.4,2,13],[-36,.4,-2,13]],orb=[])
def sci():   # open diamond with a listening core
    shard('ringf',[(46,1,0),(6,25,0),(-3,20,0),(25,1,0)],2.4,sym=True,ed=(0,),size=5);shard('ringr',[(3,25.4,0),(-34,7.4,0),(-28,2.6,0),(-4,20.4,0)],2.2,sym=True,ed=(0,),size=5)
    bar('dark',(4,22,0),(-6,23,0),1.1,True)
    add('core','glow',*fix(*grid([[(x,r*cos(a),r*sin(a)*1.15) for a in np.linspace(0,2*pi,6,endpoint=False)] for x,r in((8,.1),(1,4.6),(-6,.1))])))
    for a in range(6): b=a*pi/3+pi/6;V=lambda x,r:(x,r*cos(b),r*sin(b)*1.12);add('cage','hull',*tube([V(14,1),V(1,6.4),V(-12,1)],[.35,.6,.35],4))
    bar('hull',(24,0,0),(13,0,0),1);bar('hull',(-28,0,0),(-11,0,0),1.2)
    for g in(1,-1): shard('plateu' if g>0 else 'plated',mir([(12,0,g*7.6),(2,5,g*8.4),(-14,3.4,g*7.8)]),.9,size=3.6);bar('dark',(-7,0,g*1),(-7,0,g*7.8),.55);strip((9,0,g*8.5),(-6,0,g*9.3),.2,.12)
    shard('tail',mir([(-22,0,.3),(-28,5.4,.3),(-42,4.4,.3)]),2.6,size=4.4);shard('mast',[(-26,0,2),(-34,0,2),(-45,0,17),(-42,0,17)],.45,up=(0,1,0),ed=(2,),size=4);shard('mast',[(-28,0,-1.6),(-35,0,-1.6),(-44,0,-10),(-41,0,-10)],.4,up=(0,1,0),size=4)
    drive([(-44,2,.3,1.7,1.1),(-44,-2,.3,1.7,1.1)]);return dict(cls='sci',L=91,hp=[('u',18,2.2,13,1),('d',18,-1.3,13,1),('u',-13,2.1,16,1),('u',-29,2.6,0),('d',-29,-1.4,0),('d',-13,-1.2,16)],glow=[[-44,.3,2,14],[-44,.3,-2,14]],orb=[[1,0,0,28]])
def dst():   # anvil: two halves, red heat in the slit
    shard('half',[(64,1.6,0),(18,14,-.6),(-32,19,-1),(-46,13.5,-1),(-42,1.6,0)],6.4,ins=.24,sym=True,ed=(0,),size=7);strip((60,0,.2),(-40,0,.2),1.5,2.6);[bar('dark',(x,-2.6,z),(x,2.6,z),.7) for x in np.arange(-34,52,8.6) for z in(2.6,-2)]
    shard('deck',[(34,2.2,5.4),(6,8.4,6),(-30,9.6,6),(-37,2.2,6)],2.4,sym=True,size=5);shard('belly',[(26,2.2,-4),(2,7.4,-4.4),(-26,8,-4.4),(-32,2.2,-4.4)],1.8,sym=True,size=5)
    shard('wing',[(2,17.6,-1),(-30,34,-5),(-47,35,-5.4),(-40,18.6,-1.4)],2.1,sym=True,ed=(0,),size=6);shard('fin',[(-34,33.6,-4),(-46,34.4,-4),(-60,38,8),(-54,37.4,8)],.6,sym=True,up=(0,1,0),ed=(2,),size=4)
    shard('fin2',[(-22,9.4,8),(-34,9.4,8),(-54,16,21),(-47,15.4,21)],.7,sym=True,up=(0,1,.5),size=5);drive([(-49,s*y,-.6,2.9,1.7) for y in(5,11.6) for s in(1,-1)],'halfjet')
    return dict(cls='dst',L=129,hp=[('u',12,8.6,5.4,1),('u',-20,8.6,6.4,1),('d',-12,-6.4,5,1),('d',14,-6.2,4.6,1),('u',34,4.7,5.4,1),('d',34,-3,5.4,1),('u',-26,-1.6,27,1),('u',-33,8.7,4,1),('d',-26,-5.2,27,1),('d',-28,-6.4,4.4,1)],glow=[[-49,-.6,s*y,15] for y in(5,11.6) for s in(1,-1)],orb=[[10,2,0,26]])
def art():   # stiletto: one long barrel under three armour blades
    R=lambda p,a:(p[0],p[1]*cos(a)-p[2]*sin(a),p[1]*sin(a)+p[2]*cos(a))
    bar('dark',(-34,0,0),(80,0,0),1.7,k=8,n='gun');bar('glow',(-20,0,0),(78,0,0),.75,k=6,n='beam');[hard('ring',('hull',),[[(x+d,2.6*cos(a),2.6*sin(a)) for a in np.linspace(0,2*pi,6,endpoint=False)] for d in(-.8,.8)]) for x in np.arange(6,78,9)]
    for i in range(3):
        a=i*2*pi/3;up=R((0,0,1),a);out=lambda L:[R(p,a) for p in L]
        shard('blade',out([(76,0,2.9),(46,2.6,3.6),(2,4.4,5.2),(-6,0,5.6),(2,-4.4,5.2),(46,-2.6,3.6)]),1.2,ins=.24,low=.3,size=5,up=up);add('bladel','accent',*tube([R(p,a) for p in((60,0,4.5),(4,0,6.7))],[.2,.26],4))
        shard('fin',out([(-14,0,6),(-32,0,6),(-56,0,25),(-47,0,25)]),.9,up=R((0,1,0),a),ed=(2,),size=5)
    spin('body',[-46,-40,-22,-6,2],[4,6.6,7.6,6.2,3.4],[4,6.6,7.6,6.2,3.4],6,st=9,ph=0);collar('ring','accent',-9,6.9,.7,6);drive([(-52,0,0,4,2.4)])
    return dict(cls='art',L=128,hp=[('f',80,0,0),('u',-22,7,0),('u',12,6.6,0),('d',-20,-6.8,0),('o',14,-3.4,5.8),('o',14,-3.4,-5.8)],glow=[[-52,0,0,22]],orb=[[80,0,0,16]])
def car():   # two hulls, a launch lane of light between them
    shard('hull',[(68,10,0),(48,22,0),(-40,26,0),(-62,20,0),(-60,8.4,0),(44,7.4,0)],7.6,ins=.2,sym=True,ed=(0,1),size=8);strip((50,7.6,-1),(-54,8.6,-1),.4,2,sym=True)
    shard('top',[(30,11,7),(20,18,7.4),(-30,20,7.6),(-44,12,7.4)],2.4,sym=True,size=5.5);hard('lane',('dark',),[[(x,7.6*a,-4+.5*b) for a,b in((1,1),(-1,1),(-1,-1),(1,-1))] for x in(-54,42)])
    for x in np.arange(-48,42,7): strip((x,1.1,-3.4),(x+3.4,1.1,-3.4),.28,.14,sym=True)
    for i,x in enumerate((-38,-16,6,28)): dart((x,0,-.4),.62,f'bird{i}')
    for x in(-52,-27,-5,17): hard('arch',('hull','hull2'),[[(x+d*(1-.0),y*k,z*k2) for (y,z,k,k2) in((9,3,1,1),(5,8.6,1,1),(-5,8.6,1,1),(-9,3,1,1),(-8,2.4,1,1),(-4.4,7,1,1),(4.4,7,1,1),(8,2.4,1,1))] for d in(-1.4,1.4)])
    shard('tower',mir([(-30,0,10.2),(-37,5,10.6),(-54,4.4,10.4)]),3,size=4);strip((-31,2.6,12),(-36,4.4,12),.2,.35,sym=True);shard('sail',[(-42,0,13),(-52,0,13),(-68,0,30),(-62,0,30)],.7,up=(0,1,0),ed=(2,),size=5)
    shard('wing',[(-14,26,0),(-48,42,-3),(-62,42,-3),(-50,25.6,0)],1.7,sym=True,ed=(0,),size=6);drive([(-66,s*y,0,3.2,2.4) for y in(12,19) for s in(1,-1)])
    return dict(cls='car',L=139,hp=[('u',44,6.6,14,1),('d',44,-4,14,1),('u',6,9.8,15,1),('d',2,-5,16,1),('u',-20,9.8,16,1),('d',-30,-5,16,1),('u',-45,-1.2,33,1),('d',-45,-4,33,1)],glow=[[-66,0,s*y,17] for y in(12,19) for s in(1,-1)],orb=[])
def cmd():   # black sail: tall blades up and down, very thin from the front
    H=mir([(74,0,1),(30,8,1.6),(-34,11,2),(-48,5,2)]);shard('hull',H,6,low=.12);shard('hullb',[(x-4,y*.94,-z) for x,y,z in H],5,low=1.0);hard('slit',('glow',),[[(x,y,z) for y,z in((w,.9),(-w,.9),(-w,-.7),(w,-.7))] for x,w in((62,2),(28,7.6),(-33,10.2),(-44,5))])
    shard('sail',[(8,0,8),(-32,0,8.6),(-68,0,52),(-54,0,52)],1.5,up=(0,1,0),ed=(1,2),size=7);shard('sail2',[(-36,0,-7),(-10,0,-7),(34,0,-37),(20,0,-37)],1.4,up=(0,1,0),ed=(2,),size=6.5)
    shard('wing',[(-4,10.6,.6),(32,47,2),(19,48,2),(-36,11.6,.8)],2,sym=True,ed=(2,),size=6);shard('pod',[(30,35,2),(12,30.6,2),(-10,33,2),(4,38,2)],2.6,sym=True,size=5)
    shard('fin',[(-28,10,6),(-40,9,6),(-60,22,24),(-53,21.4,24)],.8,sym=True,up=(0,1,.6),size=5);shard('bridge',mir([(16,0,8.6),(4,3.6,9),(-18,3.4,9)]),2.2,size=3.6);strip((14.6,1,9.6),(4,3.4,10),.2,.35,sym=True)
    drive([(-51,3.4,1.6,2.9,2),(-51,-3.4,1.6,2.9,2),(-48,3.4,-3.6,2.4,1.4),(-48,-3.4,-3.6,2.4,1.4)])
    return dict(cls='cmd',L=143,hp=[('u',32,6.7,0),('d',22,-6.2,0),('d',-24,-6.6,0),('u',14,4.5,34,1),('d',14,.4,34,1),('u',-20,7.4,7,1),('d',40,-5,0),('u',-12,3,20,1),('d',-12,-1,20,1),('u',-34,7.2,6.6,1)],glow=[[-51,1.6,3.4,19],[-51,1.6,-3.4,19]],orb=[[0,0,0,34]])
def drd():   # three chevrons, one behind the other, over a burning keel
    spin('keel',[-112,-100,-60,30,96,128],[7,11,13,10,5,.6],[6,9,10.6,8,4,.6],6,st=26,ph=0);strip((108,0,5.6),(-90,0,11.4),1.1,.5);strip((104,0,-5.4),(-90,0,-11),1.1,.5)
    for i,(x,y,w,th,z) in enumerate(((140,36,34,5,0),(84,58,40,6.4,1.4),(16,84,50,7.6,2.8))):
        s=1.32;tip=lambda q,o=0:(x-s*q+o,q);y0=4.6+2*i;m=y*.56
        shard(f'chev{i}',[(*tip(y0),z),(*tip(m),z),(*tip(m+1.6,-w*.86),z),(*tip(y0+3.6,-w),z)],th,ins=.17,sym=True,ed=(0,),size=8,edr=.4)
        shard(f'chev{i}o',[(*tip(m+2),z-.4),(*tip(y),z-2),(*tip(y+1.4,-w*.52),z-2),(*tip(m+3.6,-w*.82),z-.4)],th*.78,ins=.18,sym=True,ed=(0,),size=8,edr=.4)
        strip((x-s*(m+1),m+1,z),(x-s*(m+1)-w*.8,m+1.8,z),.5,th*.25,sym=True,n=f'chev{i}g');bar('dark',(x-s*y0-w*.5,0,z),(x-s*m-w*.45,m,z),2.4,True,6)
        if i==2: shard('chev2f',[(x-s*y-4,y,z),(x-s*y-w*.5,y+.6,z),(x-s*y-w*.9,y+5,z+13+3*i),(x-s*y-w*.62,y+4.6,z+13+3*i)],.9,sym=True,up=(0,1,0),ed=(2,),size=5,edr=.3)
    shard('bridge',mir([(-34,0,14),(-48,8,15),(-84,7,14.6)]),5,size=5.4);strip((-36,3,17),(-47,7.6,17.6),.3,.6,sym=True);shard('sail',[(-62,0,19),(-88,0,18),(-124,0,58),(-110,0,58)],1.6,up=(0,1,0),ed=(1,2),size=8,edr=.4);shard('sail',[(-52,0,-10),(-84,0,-10),(-112,0,-36),(-100,0,-36)],1.4,up=(0,1,0),ed=(2,),size=8,edr=.4)
    drive([(-120,0,0,7,4.6)]+[(-112,s*13.5,2,4.4,3.2) for s in(1,-1)]);both('nac','hull',*tube([(-70,12,2),(-104,13.5,2)],[5,4.4],6))
    f=lambda i,q,o:(((140,36,34,5,0),(84,58,40,6.4,1.4),(16,84,50,7.6,2.8))[i][0]-1.32*q-o)
    return dict(cls='drd',L=264,hp=[('f',132,0,0),('u',f(0,14,16),4.9,14,1),('u',f(1,22,20),7.6,22,1),('u',f(2,32,25),10.2,32,1),('d',f(0,14,16),-3,14,1),('d',f(1,22,20),-2.6,22,1),('d',f(2,32,25),-2,32,1),('u',f(1,46,16),4.6,46,1),('u',f(2,68,20),6.6,68,1),('d',f(2,68,20),-1.6,68,1),('u',f(0,27,12),3,27,1),('u',-56,20,0),('d',-20,-10,0)],glow=[[-120,0,0,40],[-112,2,13.5,26],[-112,2,-13.5,26]],orb=[[124,0,0,24]])
if __name__=='__main__':   # python3 ships/raiders.py models
    out=sys.argv[1] if len(sys.argv)>1 else 'models'
    for k,f in dict(int=int_,frg=frg,sci=sci,dst=dst,art=art,car=car,cmd=cmd,drd=drd,ftr=ftr).items(): P.clear();f();skin.write(f'{out}/r_{k}.json')
