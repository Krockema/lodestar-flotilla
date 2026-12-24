"""The Foundry fleet: open particle machines. Run: python3 fleet.py <folder> [classes]. Writes f_*.json (glTF)."""
import kit
from parts import *
import sys
def ftr():
    engines(((0,0),),-8.6,2.1)
    cyl('b','hull',(-1,0,0),(5.4,0,0),1.9,1.5,8);cyl('beam','glow',(5,0,0),(12.4,0,0),.45,k=6)
    for s in(1,-1):
        beam('p','frame',(1,s*2.2,0),(8.6,s*3,0),1.1);beam('p','steel',(8.6,s*3,0),(13.8,s*1,0),.9);box('w','cream',(-1.4,s*5.2,0),(5.4,4.4,.7),.1,(0,0,-s*.45));box('w','accent',(-2.6,s*7.4,0),(3.6,.7,1.2),.1);cyl('c','foil',(-3,s*2.7,.9),(1,s*2.7,.9),.95,k=8)
    collar('r','copper',(6.6,0,0),(1,0,0),2.5,1.7,1.1,12);box('e','glow',(3.4,0,1.8),(1.4,1.2,.5),.05)
def int_():
    engines(((0,0),),-19,4.4)
    line(-3,14,.7,2.6)
    for a in A3: beam('rail','frame',pt(-6,4.6,a),pt(12,3.8,a),.9)
    magnet(-1,5.4,False,.62);magnet(5.4,4.9,False,.55)
    storage('acc',-4.6,9.4,.9,10,.5);spokes('spk',-4.6,3.8,8.6,3,2.6,.8)
    for s in(1,-1):
        beam('prong','hull',(9,s*3.4,-.6),(14,s*4.2,-.6),1.7);beam('prong','steel',(14,s*4.2,-.6),(18,s*1.7,-.6),1.2);caps(1,3,5.6,-pi/2+s*1.05,.5,.16)
        box('gp','hull2',(6,s*3,-2.4),(5,2,1.4),.3)
    box('cab','hull',(-7.6,0,5),(5,4,2.6),.6);box('cabg','glow',(-5,0,5.2),(.4,2.8,.8),.05)
def frg():   # two guns side by side
    for s in(1,-1):
        c=(s*8.6,0)
        line(-20,31,.8,3.2,c)
        for x,o in((-14,0),(-5,1),(4,0),(13,1)): magnet(x,5.6,o,.62,c,None,6)
        for z in(4.6,-4.6): beam('rail','frame',(-24,s*8.6,z),(24,s*8.6,z),1.1);beam('rail','frame',(-24,s*13.2,z*.4),(22,s*13.2,z*.4),1.1)
        for y in(6.2,11.2):
            beam('prong','hull',(21,s*y,0),(29,s*(y+(1 if y>8 else -1)),0),1.9);beam('prong','steel',(29,s*(y+(1 if y>8 else -1)),0),(36,s*(8.6+(1 if y>8 else -1)*1.2),0),1.4)
        collar('em','steel',(21,s*8.6,0),(1,0,0),4.3,3,1.6,14);rack('rk',(-6,s*14,0),(16,1.6,5),s);pipe('pp','cream',[(-22,s*12,3.6),(-10,s*13.6,4.4),(16,s*12.6,4.2),(20,s*10,3)],.5,5,fl=9)
        box('pod','hull',(-24,s*8.6,0),(8,9,9),1.2);radi('radi',(0,s*11,4),(0,s*.7,.7),10,-29,-20,5)
    for x in(-18,-8,2,12): beam('x','frame',(x,-6,3.6),(x,6,3.6),1.2);beam('x','frame',(x,-6,-3.6),(x,6,-3.6),1.2);beam('xd','steel',(x,-5,3.4),(x+9,5,3.4),.7)
    for i in range(5): cyl('cap','foil' if i%3 else 'dark',(-19+5.4*i,0,0),(-14.6+5.4*i,0,0),2.3,k=10);cyl('cap','copper',(-14.6+5.4*i,0,0),(-13.6+5.4*i,0,0),.8)
    box('gd','hull2',(20,0,2.6),(9,8,1.6),.4);box('gd','hull2',(20,0,-2.6),(9,8,1.6),.4);box('cab','paint',(-25,0,5),(7,6,4.4),.8);box('cabg','glow',(-21.4,0,5.6),(.4,4.6,1),.05)
    engines(((8.6,0),(-8.6,0)),-41,4)
def sci():   # a flying telescope: segmented mirror looking forward
    rails(-32,18,6.4,1);line(-26,50,.7,4)
    for x,o in((-20,0),(-11,1),(-2,0)): magnet(x,6.2,o,.68,(0,0),6.4)
    # mirror of plates on a cradle
    N=0
    for rr,q in((7.2,6),(14.4,12),(20.6,12)):
        for i in range(q):
            a=i*2*pi/q+(pi/12 if rr>20 else pi/6 if rr<10 else 0);x=15+rr*rr*.017;tl=.036*rr
            box('mir','foil' if (i+N)%7 else 'copper',pt(x,rr,a),(.8,6.4 if rr<20 else 5.6,6.2 if rr<20 else 8.8),.1,(a-pi/2,0,0) if 0 else (a,0,0)) if 0 else None
            d=np.array([0,cos(a),sin(a)]);t=np.array([0,-sin(a),cos(a)]);X=np.array([1.,0,0]);u=nv(d+X*tl);w=nv(np.cross(u,t));p=np.array(pt(x,rr,a));h1,h2=3.25,(3.5 if rr<10 else 3.5 if rr<20 else 5)
            add('mir','foil' if (i*5+N)%9 else 'dark',*skin([[p+u*h1*e+t*h2*f+w*g for e,f in((1,.6),(.0,1),(-1,.6),(-1,-.6),(0,-1),(1,-.6))] for g in(-.35,.35)]))
        N+=1
    for i in range(6): a=i*pi/3;beam('crad','frame',pt(6,5.5,a),pt(20,20,a),1.1);beam('crad','frame',pt(14,3,a),pt(20.6,20,a),.8)
    collar('crad','steel',(20.4,0,0),(1,0,0),21,20,1.3,24)
    for i in range(3): a=i*2*pi/3+pi/2;beam('tri','steel',pt(21,20,a),pt(48,3,a),1)
    cyl('hub','hull',(45,0,0),(51,0,0),4,3.2,10);cyl('hubg','glow',(51,0,0),(52.4,0,0),1.9,k=8)
    storage('acc',-10,15,1.2,12,.62);spokes('spk',-10,6,14,4,4,.9)
    for s in(1,-1): rack('rk',(-24,s*6.4,0),(12,2,7),s);box('gm','hull2',(1,s*10.6,0),(9,3.6,6),.6);beam('gmb','frame',(1,s*5,0),(1,s*10,0),1.6);radi('radi',(0,s*5,-5),(0,s,-.6),14,-36,-24,6)
    box('aft','hull',(-32,0,0),(8,13,12),1.2);lathe('dish2','cream',(-24,0,12),(.3,0,1),[(0,.7),(.9,2.6),(2.4,4.6),(2.7,4.6),(1.3,2.2)],12);beam('dm','frame',(-24,0,4),(-24,0,12.4),1);pipe('ant','steel',[(-31,3,5),(-31,3,24)],.25,4)
    engines(((5,0),(-5,0)),-45,3.7)
def dst():   # caged reactor between two gun decks
    cx=-14
    for s in(1,-1):
        for z in(7,-7): beam('rail','frame',(-46,s*9,z),(50,s*9,z),1.7)
        for i,x in enumerate(np.arange(-46,48,12)): beam('rail','frame',(x,s*9,-7),(x,s*9,7),1.2);(i in(1,2,3)) or beam('raild','frame',(x,s*9,-7 if i%2 else 7),(x+12,s*9,7 if i%2 else -7),.8)
        line(6,46,.8,3.4,(s*14.6,0))
        for x,o in((12,0),(23,1),(34,0)): magnet(x,5.4,o,.62,(s*14.6,0),None,6);beam('mags','steel',(x,s*9,0),(x,s*11,0),1.6)
        box('dk','hull',(20,s*14.6,5.1),(26,6,1),.2);
        for i,x in enumerate((13,24.6,36)): lathe('sph','foil' if i%2 else 'cream',(x-4,s*4.4,-1.4*(1 if i%2 else -1)),(1,0,0),[(4-4*cos(t),4*sin(t)) for t in np.linspace(.15,pi-.15,8)],12);collar('sphr','steel',(x,s*4.4,-1.4*(1 if i%2 else -1)),(1,0,0),4.4,3.9,.7,14)
        rack('rk',(-38,s*10,-1),(12,2,8),s);caps(-10,0,0,0)
        for i in range(5): cyl('cap','foil' if i%2 else 'dark',(-4+4.2*i,s*9.4,-8),(-4+4.2*i,s*14.6,-8),1.6,k=10)
        loom([(44,s*7,8.6),(14,s*7,9.6),(3,s*9,10.4),(-28,s*10,10.4),(-44,s*7,8)],4,.32,.75)
        for z in(1,-1): radi('radi',(0,s*8,z*7),(0,s*.9,z*.8),17,-50,-33,7)
    for z in(1,-1):
        box('tur','hull',(38,0,z*7.2),(20,13,2.4),.7);box('tur','hull2',(7,0,z*9.2),(12,11,2.6),.7)
    for a in np.linspace(0,pi,6)[:-1]: ring('cage','steel',(cx,0,0),(0,cos(a),sin(a)),13,.62,24,4)
    collar('cageb','copper',(cx,0,0),(1,0,0),14.4,12,2.6,28);bolts('cageb','steel',(cx+1.3,0,0),(1,0,0),13.2,14,.55,.7)
    for s in(-1,1):
        ring('coil','copper',(cx+s*5.6,0,0),(1,0,0),9.6,1.3,20,6);lathe('inj','steel',(cx+s*17,0,0),(-s,0,0),[(0,3.4),(6,3.4),(8,2),(10.6,1.1)],12);collar('inj','accent',(cx+s*14,0,0),(1,0,0),3.9,3.2,1,12)
    lathe('core','glow',(cx-5,0,0),(1,0,0),[(5-5*cos(t),5*sin(t)) for t in np.linspace(.12,pi-.12,9)],14)
    for y,z in((0,5.6),(0,-5.6),(11,0),(-11,0)): box('bow','hull',(54,y,z),(8,14 if y==0 else 7,9.6 if y==0 else 12),1.6,None,.72)
    for y in(4,-4): beam('bowb','steel',(48,y,0),(62,y*.5,0),2)
    cyl('eye','dark',(52,0,0),(58,0,0),2.6,k=10);cyl('eyeg','glow',(58,0,0),(59,0,0),1.8,k=8)
    box('aft','hull2',(-49,0,0),(8,20,16),1.4);box('cab','paint',(-40,0,10.6),(9,8,5),.9);box('cabg','glow',(-35.4,0,11.2),(.4,6,1.1),.05);engines(((-6,0),(6,0)),-66,5.3)
def art():   # the Accelerator
    rails(-46,50,10.8,1.2,5.5)
    line(-34,57,1.15,3.4)
    for i,(x,R) in enumerate(((-26,9.6),(-15,8.8),(-4,9.6),(7,8.6),(18,9.2),(29,8.2),(40,7.6))):
        magnet(x,R,i%2,1,(0,0),10.4)
        if i<6:
            for q in range(3): a=q*2*pi/3+.55;pipe('magp','cream' if q else 'copper',[pt(x,R-.6,a),pt(x,12.6,a),pt(x+11,12.6,a)],.62,5)
    storage('acc',-20,20.6);spokes('spk',-20,9,18.4)
    for a in(-pi/2,-pi/2+2*pi/3,-pi/2+4*pi/3): caps(3,7,11.4,a);loom([pt(38,12.8,a),pt(2,13.8,a),pt(-8,13.4,a),pt(-14,17,a)],3)
    emitter(45,7.8)
    for s in(1,-1): rack('rk',(-38,s*9.4,3),(10,2.4,9),s);radi('radi',(0,s*7,-7),(0,s,-.75),20,-50,-31,8)
    box('ctl','hull2',(-38,0,11.6),(12,9,5),.9);box('ctl','glow',(-31.8,0,12),(.5,6,1),.05);[cyl('ctl','accent',(-32,y,14.6),(-30.6,y,14.6),.8) for y in(-2.6,2.6)]
    pipe('ant','steel',[(-40,2,14),(-41,2,30)],.25,4);pipe('ant','steel',[(-40.6,-1,22),(-40.6,5,22)],.18,4)
    for y in(9,): box('gm','hull',(6,0,12),(9,6,1.6),.4);box('gm','hull',(26,0,12),(9,6,1.6),.4)
    box('aft','hull2',(-47.5,0,0),(8,19,17),1.4);engines(((-5.4,0),(5.4,0)),-62,5.4)
def car():   # open launch tunnel, fighters lined up inside
    W,Hh=15,12
    kit.P.clear();ftr();D={k:v for k,v in kit.P.items()};kit.P.clear()
    for i,x in enumerate(np.arange(-34,63,16)):
        C=[(W,Hh-4),(W-4,Hh),(-W+4,Hh),(-W,Hh-4),(-W,-Hh+4),(-W+4,-Hh),(W-4,-Hh),(W,-Hh+4)]
        for a,b in zip(C,C[1:]+C[:1]): beam('gan','frame' if i%3 else 'paint',(x,)+a,(x,)+b,2.2)
        for y,z in((W,0),(-W,0),(0,Hh),(0,-Hh)): box('gan','hull',(x,y,z),(5,3 if y else 8,3 if z else 8),.7);box('ganl','glow',(x,y*.88,z*.86),(3,.5 if y else 5,.5 if z else 5),.05)
    for y,z in((W-4,Hh),(-W+4,Hh),(W-4,-Hh),(-W+4,-Hh),(W,Hh-4),(W,-Hh+4),(-W,Hh-4),(-W,-Hh+4)): beam('lon','frame',(-38,y,z),(64,y,z),1.5)
    for i,x in enumerate((-22,-2,18,38)):
        for s in(1,-1):
            beam('sled','steel',(x-8,s*6.6,-6),(x+8,s*6.6,-6),1);box('sled','paint',(x-2,s*6.6,-4.6),(5,4,1.4),.3);inst(D,'dr',(x,s*6.6,-1),.92)
        cyl('ln','copper',(x-7,0,-9),(x+7,0,-9),1.2);
    for y in(-6.6,6.6): cyl('beam','glow',(-34,y,-8),(62,y,-8),.5,k=6)
    for p,v in(((-10,-4,10.4),((4,1,-5),(4,-2,-3))),((12,4,10.4),((-4,-1,-5),(-4,2,-3))),((32,-4,10.4),((4,1,-5),(4,-2,-3)))): arm('ar',p,v)
    for s in(1,-1):
        for i,x in enumerate((-26,-10)): cyl('spl','copper' if i else 'dark',(x,s*16.6,0),(x,s*20,0),5,k=14);[collar('spl','steel',(x,s*y,0),(0,1,0),5.8,1,.6,14) for y in(16.4,20.2)]
        for x in(4,9.4,14.8): tank('gt','cream' if x<12 else 'foil',(x,s*18,-8),(x,s*18,8),2.4,10)
        rack('rk',(36,s*17,0),(20,2.6,11),s);loom([(-36,s*16.6,9.4),(0,s*16.8,11),(30,s*16.8,10.6),(46,s*16.4,8)],3,.36,.8);radi('radi',(0,s*8,13),(0,s*.6,1),16,-52,-34,6)
        for z in(1,-1): beam('gate','hull',(62,s*W,z*7),(70,s*(W+3),z*8),2.6);beam('gate','steel',(70,s*(W+3),z*8),(76,s*(W-1),z*6.4),1.9)
    beam('crb','paint',(-20,-8,18),(48,-8,18),1.5);beam('crb','paint',(-20,8,18),(48,8,18),1.5);[beam('crb','frame',(x,y,12),(x,y,18),1.2) for x in(-20,14,48) for y in(-8,8)];box('crane','paint',(-4,0,18.8),(5,19,2.4),.5);box('crane','dark',(-4,1,15.4),(5,5,3),.5);box('crane','accent',(-4,0,20.4),(2,6,.8),.1)
    magnet(-47,15,1,1.25);line(-54,-36,2.6,4);box('br','hull',(-44,0,18.6),(13,12,6),1.2);box('br','glow',(-37.2,0,19.6),(.5,9,1.3),.05);box('br','hull2',(-47,0,23),(7,8,3.6),.8);pipe('ant','steel',[(-48,2,24),(-49,2,40)],.3,4)
    for s in(1,-1): beam('mags','frame',(-47,s*12,6),(-34,s*13,9),1.8);beam('mags','frame',(-47,s*12,-6),(-34,s*13,-9),1.8)
    box('aft','hull2',(-56,0,0),(8,30,17),1.6);engines(((-10,0),(10,0),(0,0)),-74,5.6)
def cmd():   # two great cog wheels of light around a core
    rails(-50,46,13,1.7,8)
    line(-40,58,1.7,5)
    for x,R,o in((-30,11.6,1),(-14,12.4,0),(34,11.6,1),(48,10,0)): magnet(x,R,o,1.2,(0,0),12.6)
    storage('wheel',10,38,3,20,1.25,True);spokes('wheel',10,17,35,5,0,2.4);collar('wheel','copper',(10,0,0),(1,0,0),18.4,15.6,5,28)
    for i in range(5): a=i*2*pi/5+pi/5;box('wheel','paint',pt(10,26,a),(5,6,5),.8,(a,0,0));box('wheel','glow',pt(12.8,26,a),(.6,3.4,2.4),.05,(a,0,0))
    storage('wheelb',-24,27,2.2,14,1,True,('copper','foil','dark'));spokes('wheelb',-24,14,25,4,0,1.8);collar('wheelb','steel',(-24,0,0),(1,0,0),15,13.4,3.4,24)
    for a in np.linspace(0,pi,5)[:-1]: ring('cage','steel',(10,0,0),(0,cos(a),sin(a)),14,.8,24,4)
    for s in(1,-1): ring('coil','copper',(10+s*6,0,0),(1,0,0),10,1.5,20,6)
    lathe('core','glow',(3.4,0,0),(1,0,0),[(6.6-6.6*cos(t),6.6*sin(t)) for t in np.linspace(.12,pi-.12,9)],14)
    for a in(-pi/2,-pi/2+2*pi/3,-pi/2+4*pi/3): caps(27,4,14.4,a,1.15);loom([pt(48,15,a),pt(30,16.6,a),pt(26,16,a)],3)
    emitter(54,10,4,1.35,pi/4,'emc',17)
    # command tower on a long neck, clear of the wheels
    beam('neck','frame',(-46,-4,10),(-50,-4,34),2);beam('neck','frame',(-46,4,10),(-50,4,34),2);[beam('neck','steel',(-46.5-.8*i,-4,14+5*i),(-46.5-.8*i,4,18+5*i),1) for i in range(4)]
    box('br','hull',(-49,0,39),(18,17,8),1.6);box('br','hull2',(-51,0,45),(11,11,5),1.2);box('br','glow',(-39.7,0,40.6),(.6,13,1.6),.05);box('br','accent',(-45.2,0,46),(.6,7,1),.05)
    for s in(1,-1): cyl('br','dark',(-47,s*9,39),(-47,s*12.4,39),2.6);lathe('dish','cream',(-47,s*13,39),(.5,s,.3),[(0,1),(1,3.4),(2.8,5.8),(3.2,5.8),(1.6,3)],12);pipe('ant','steel',[(-52,s*4,47),(-53,s*5,64-s*4)],.35,4)
    for s in(1,-1): rack('rk',(-46,s*13,0),(14,3,12),s);[radi('radi',(0,s*9,z*9),(0,s,z*.45),26,-63,-42,8) for z in(-1,)]
    box('aft','hull2',(-55,0,0),(9,25,22),1.8);engines(((-9,0),(9,0),(0,-8),(0,8)),-74,6)
    for y,z in((0,13.6),(0,-13.6)): box('gm','hull',(34,y,z),(14,10,2.4),.7)
ALL=dict(ftr=ftr,int=int_,frg=frg,sci=sci,dst=dst,art=art,car=car,cmd=cmd)
if __name__=='__main__':
    for k in sys.argv[2:] or ALL: kit.P.clear();ALL[k]();write(f'{sys.argv[1]}/f_{k}.json')
