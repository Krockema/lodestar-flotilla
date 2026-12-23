import subprocess,numpy as np,json,os,glob,base64,sys
from scipy.signal import butter,sosfilt,stft
SR=44100;C={}
idx={os.path.basename(f)[:-4]:f for f in glob.glob('es/sounds/**/*.wav',recursive=True)}
kit={os.path.basename(f)[:-4]:f for f in glob.glob('bk/package/audio/**/*.wav',recursive=True)}
L=json.load(open('lic.json'));used=set()
def src(n):
    if n in C: return C[n].copy()
    if n in kit: f=kit[n]
    else:
        f=idx[n]; r=L[f[3:]]; b=L.get(f[3:].replace('@3x',''),r); assert r and r[1]=='public-domain' and b[1]=='public-domain',(n,r)
    used.add(n); x=np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',f,'-ac','1','-ar',str(SR),'-f','f32le','-'],capture_output=True).stdout,np.float32).astype(float)
    a=abs(x);i=np.argmax(a>.01*a.max());x=x[max(0,i-60):];C[n]=x/abs(x).max();return C[n].copy()
def fl(x,t,f): return sosfilt(butter(2,f,t,fs=SR,output='sos'),x)
# layer: (name, level, {p pitch, t start, s source offset, l length, lp, hp, fi fade-in, fo fade-out})
def lay(l):
    n,g=l[0],l[1];o=l[2] if len(l)>2 else {};x=src(n)
    x=x[int(o.get('s',0)*SR):];p=o.get('p',1)
    if p!=1: x=np.interp(np.arange(0,len(x)-1,p),np.arange(len(x)),x)
    if 'l' in o: x=x[:int(o['l']*SR)]
    if 'lp' in o: x=fl(x,'low',o['lp'])
    if 'hp' in o: x=fl(x,'high',o['hp'])
    fi=int(o.get('fi',.001)*SR);fo=int(min(o.get('fo',.25*len(x)/SR),len(x)/SR)*SR)
    if fi: x[:fi]*=np.linspace(0,1,fi)[:len(x)]
    if fo: x[-fo:]*=np.linspace(1,0,fo)**1.6
    return np.concatenate([np.zeros(int(o.get('t',0)*SR)),x*g/ (np.sqrt(np.mean(x*x)+1e-9)*4)])
def mix(ls,drv=1.4,loud=-15,shelf=5):
    X=[lay(l) for l in ls];y=np.zeros(max(map(len,X)))
    for x in X: y[:len(x)]+=x
    y=fl(y,'high',32); y+=fl(y,'high',2200)*(10**(shelf/20)-1)      # open up the dull recordings
    y=y-.45*fl(y,'low',90)                                           # keep the sub from eating the speakers
    a=abs(y);f1=np.exp(-1/(.002*SR));f2=np.exp(-1/(.06*SR));from scipy.signal import lfilter
    fa=lfilter([1-f1],[1,-f1],a);sl=lfilter([1-f2],[1,-f2],a);y=y*np.clip((fa/(sl+1e-4))**.45,.85,2.1)      # punch: lift every attack
    w=int(.08*SR);k=lambda y:np.sqrt(max(np.convolve(y*y,np.ones(w)/w,'same').max(),1e-12))
    for _ in range(3): y*=10**(loud/20)/k(y); y=np.where(abs(y)>.55,np.sign(y)*(.55+.4*np.tanh((abs(y)-.55)/.4)),y)
    pk=abs(y).max(); y*= .94/pk if pk>.94 else 1
    e=np.nonzero(abs(y)>.0012)[0][-1]+1;y=y[:e];f=min(len(y),int(.03*SR));y[-f:]*=np.linspace(1,0,f);return y
def loop(ls,loud=-18,xf=.35):
    X=[];m=min(len(lay(l)) for l in ls)
    for l in ls: X.append(lay((l[0],l[1],{**(l[2] if len(l)>2 else {}),'fi':0,'fo':0}))[:m])
    y=sum(X);y=fl(y,'high',35);y+=fl(y,'high',1800)*.6;y=y[int(.05*SR):];n=int(xf*SR);r=np.linspace(0,1,n);b=y[:-n].copy();b[:n]=b[:n]*np.sqrt(r)+y[-n:]*np.sqrt(1-r)
    b*=10**(loud/20)/np.sqrt(np.mean(b*b));return np.tanh(b)
# machine gun: a string of dry cracks, each a little different, over a short noisy tail and the clatter of the action
def burst(n,gap,p,seed):
    r=np.random.default_rng(seed);K=['anti-missile','heavy anti-missile','pug anti-missile','quarg anti-missile'];L=[];t=0
    for i in range(n):
        q=p*r.uniform(.94,1.06);v=r.uniform(.85,1.1)*(1.15 if i==0 else 1)
        L+=[(K[1],v,{'t':t,'p':.72*q,'fo':.03}),(K[int(r.integers(0,4))],.55*v,{'t':t,'p':.9*q}),('torpedo hit',.6*v,{'t':t,'p':1.3*q,'l':.075,'hp':300,'fo':.06}),('impact-heavy-hard',.42*v,{'t':t,'p':1.25*q,'l':.05,'hp':110,'fo':.04}),('mechanical-switch-light',.16*v,{'t':t+gap*.5,'p':1.1*q})];t+=gap*r.uniform(.95,1.05)
    return L+[('missile hit',.35,{'t':t-gap,'p':1.3,'l':.3,'hp':500,'fo':.28})]
M={
 'gat':[burst(9,.062,1,11),burst(8,.066,.93,12),burst(10,.058,1.07,13),burst(9,.064,.98,14)],
 'shell':[[('heavy anti-missile',1.1,{'p':.62}),('thorax cannon',.8,{'l':.3,'hp':220,'fo':.24}),('mechanical-shutter-heavy',.35,{'t':.03,'hp':400})],[('anti-missile',1.1,{'p':.55}),('torpedo hit',.7,{'l':.28,'hp':260,'fo':.22}),('mechanical-switch-heavy',.4,{'t':.04})],[('heavy anti-missile',1.1,{'p':.52}),('missile hit',.7,{'l':.3,'hp':260,'fo':.24})]],
 'slug':[[('thorax cannon',1),('impact-deep-hard',.9),('missile hit',.35,{'t':.03,'hp':500})],[('ballistic',1),('impact-heavy-hard',.9),('explosion tiny',.5)],[('thorax cannon',1,{'p':.86}),('impact-deep-firm',.9),('heaver',.5)]],
 'pulse':[[('mod blaster',1),('impact-deep-firm',.45,{'l':.3})],[('heavy blaster',1,{'p':.85}),('inhibitor',.45,{'l':.35})],[('repeater',1,{'p':.8}),('impact-deep-firm',.4,{'l':.3})],[('pulse',1),('heavy blaster',.6,{'p':.75})]],
 'rkt':[[('swarm missile',1),('whoosh-fast-hard',.35,{'t':.02})],[('irate',1),('javelin',.45)],[('firestorm',1),('whoosh-medium-hard',.3)]],
 'msl':[[('sidewinder',1),('tracker',.7),('mechanical-latch-heavy',.4)],[('rocket',1,{'l':1.4}),('seeker',.7)],[('sidewinder',1,{'p':.86}),('coalition launch',.7)]],
 'trp':[[('torpedo',1),('mechanical-lock-heavy',.4),('impact-deep-hard',.5)],[('rocket',.8,{'p':.8}),('torpedo',.9,{'p':.88}),('impact-deep-firm',.6)]],
 'rail':[[('sjeja lance',1),('plasma discharger',.8),('cinematic-slam-big',.6)],[('piercer',1),('sjeja lance',.8,{'p':.85}),('cinematic-metal-big',.6)],[('plasma discharger',1,{'p':.9}),('nuke',.4,{'l':1.4}),('impact-heavy-hard',.9)]],
 'plasma':[[('fusion blast',1),('ionball',.5)],[('proton',1,{'p':.8}),('fusion blast',.8,{'p':.85})]],
 'laser':[[('disruptor~',1,{'l':.42,'fo':.35}),('zapper~',.5,{'l':.2,'fo':.16})],[('disruptor~',1,{'s':1.2,'p':1.12,'l':.42,'fo':.35}),('zapper~',.5,{'s':.8,'l':.2,'fo':.16})]],
 'lance':[[('dragonflame',1,{'l':2.2}),('ion torch~',.6,{'l':1.8,'fo':1.4}),('impact-deep-hard',.6)],[('fate fire',1,{'p':.75}),('ion torch~',.7,{'s':.6,'l':1.7,'fo':1.3}),('cinematic-drum-big',.4)]],
 'flak':[[('explosion tiny',1),('impact-medium-hard',.4)],[('explosion small',1,{'l':.5}),('crunch',.25,{'s':.15})],[('explosion tiny',1,{'p':1.2}),('explosion small',.5,{'t':.05,'p':1.2})]],
 'pd':[[('anti-missile',1)],[('heavy anti-missile',1)],[('quarg anti-missile',1),('impact-light-hard',.3)],[('pug anti-missile',1)]],
 'hit':[[('missile hit',1,{'l':.75}),('impact-heavy-hard',.7)],[('heaver hyperspace hit',1),('crunch',.5,{'s':.12})],[('heaver shard hit',1),('impact-medium-hard',.6),('asteroid crunch medium',.3,{'l':.6})],[('bludgeon impact',.8,{'p':.7,'l':.6}),('missile hit',.8,{'p':1.2,'l':.6})]],
 'bighit':[[('torpedo hit',1),('explosion medium',.8),('asteroid crunch medium',.4,{'t':.1,'l':1.4})],[('missile hit',1,{'p':.8}),('explosion large',.8),('asteroid crunch small',.4,{'t':.08,'l':1.5})],[('torpedo hit',1,{'p':.85}),('cinematic-metal-big',.5),('crunch',.4,{'t':.05})]],
 'shield':[[('ion impact',1,{'l':.8,'fo':.6}),('inhibitor',.6)],[('ion rain',1),('particle',.7),('inhibitor',.4,{'p':1.2})],[('ion impact',1,{'p':1.25,'l':.7,'fo':.5}),('impact-deep-firm',.35)]],
 'shdown':[[('pwave',1),('digital-power-down',.6,{'p':.7}),('ion impact',.7,{'t':.05})],[('ionball',.8,{'p':.8}),('digital-power-down',.6,{'p':.6}),('pwave',.8,{'p':.85})]],
 'boom':[[('explosion large',1),('final explosion small',.7,{'l':1.6})],[('firelight hit',.8),('explosion medium',1),('asteroid crunch small',.35,{'t':.1,'l':1.2})],[('explosion jje',.7),('missile hit',1,{'p':.75}),('explosion small',.7)],[('final explosion small',1,{'l':1.9}),('impact-deep-hard',.6)]],
 'bigboom':[[('final explosion large',1),('cinematic-thunder-massive',.6),('explosion large',.6,{'t':.45}),('asteroid crunch medium',.3,{'t':.7,'p':.7})],[('nuke',1),('final explosion medium',.9,{'t':.12}),('cinematic-metal-massive',.5),('explosion medium',.5,{'t':.6})],[('explosion nuke',.8),('final explosion large',.8,{'p':.85}),('boom-drop-strong',.4),('firestorm hit',.5,{'t':.35})]],
 'charge':[[('digital-power-up',.6,{'p':.55}),('riser-2s-strong',.35,{'l':1.9,'fo':.05}),('bass-rumble-medium',.7,{'fi':.8,'l':1.95,'fo':.1})],[('hyperdrive',.8,{'s':1,'l':1.8,'fo':.1,'fi':.3}),('riser-1s-strong',.35,{'t':.6})]],
 'emp':[[('thunderhead',.7),('pwave',1),('cinematic-thunder-big',.6),('zapper~',.35,{'t':.1,'l':1.8,'fo':1.6})],[('fusion blast',1,{'p':.75}),('nuke',.6),('disruptor~',.4,{'t':.1,'l':2,'fo':1.8})]],
 'heal':[[('heliarch attractor~',1,{'fi':.6,'fo':1.4}),('tractor beam~',.4,{'fi':.4,'fo':.6})]],
 'dome':[[('mechanical-ratchet-heavy',.6,{'p':.6}),('mechanical-slider-heavy',.5,{'p':.7}),('cinematic-metal-big',.9,{'t':.62}),('mechanical-lock-heavy',.6,{'t':.45,'p':.7}),('organ drive in',.7,{'t':.6,'l':1.8})]],
 'nova':[[('nuke',1),('sjeja lance',.8,{'p':.7}),('cinematic-slam-massive',.7),('piercer',.7)]],
 'flare':[[('typhoon',1),('explosion nuke',.8),('cinematic-slam-massive',.6)]],
 'swarm':[[('swarm missile',.8,{'t':i*.075,'p':[1,1.15,.9,1.08,.95][i%5]}) for i in range(11)]+[('firestorm',.8,{'t':.05}),('firestorm',.7,{'t':.4,'p':.85}),('rocket',.6,{'t':.15,'l':1.3})]],
 'boost':[[('afterburner~',1,{'fi':.12,'fo':1.1}),('ion torch~',.7,{'l':1.7,'fi':.1,'fo':1})],[('korath afterburner~',1,{'fi':.12,'l':1.8,'fo':1.1}),('afterburner~',.6,{'p':.85,'fi':.2,'fo':1.1})]],
 'launch':[[('human launch',1),('mechanical-latch-heavy',.4)],[('coalition launch',1),('korath launch',.7),('mechanical-lock-heavy',.3)]],
 'flares':[[('firestorm',1),('minelayer',.35),('firestorm',.6,{'t':.12,'p':1.2})],[('firestorm',1,{'p':1.1}),('mine deploy',.3,{'l':.6}),('swarm missile',.5,{'t':.1})]],
 'tick':[[('mechanical-switch-light',1)],[('mechanical-switch-light',1,{'p':.9})]],
 'ok':[[('mechanical-latch-light',1)],[('mechanical-switch-heavy',1)]],
 'buy':[[('mechanical-lock-light',1),('mechanical-slider-heavy',.3,{'l':.3})]],
 'fit':[[('mechanical-lock-heavy',1)],[('mechanical-ratchet-heavy',1,{'l':.4}),('mechanical-latch-heavy',1,{'t':.36})]],
 'order':[[('mechanical-shutter-light',1)],[('mechanical-switch-heavy',1,{'p':1.15})]],
 'dock':[[('landing',1,{'l':2.4}),('cinematic-metal-big',.4),('mechanical-lock-heavy',.4,{'t':.3})]],
 'warp':[[('jump drive',1),('hyperdrive',.5)]],
 'alarm':[[('alarm',1,{'p':.8}),('cinematic-drum-big',.5)]]}
UI={'gat':-17,'shell':-15.5,'pd':-20,'laser':-20,'flak':-17,'shield':-18,'hit':-16.5,'bigboom':-11,'nova':-11,'flare':-11,'emp':-12,'rail':-12.5,'bighit':-13,'slug':-13.5,'trp':-13.5,'boom':-13,'dome':-13.5,'warp':-14,'tick':-26,'ok':-23,'buy':-21,'fit':-20,'order':-25,'alarm':-20,'dock':-18,'heal':-19}
LP={'laser':[('disruptor~',1),('heavy laser~',.55)],'lance':[('ion torch~',1),('disruptor~',.55,{'p':.6}),('stagnation beam~',.6)],'bed':[('impulse engine~',1),('plasma huge~',.25),('ion huge~',.2)]}
if __name__=='__main__':
    out={'s':{},'l':{}};os.makedirs('mix',exist_ok=True);R=[]
    def enc(y,n,br):
        w='mix/'+n+'.wav';subprocess.run(['ffmpeg','-v','error','-y','-f','f32le','-ar',str(SR),'-ac','1','-i','-','-c:a','pcm_s16le',w],input=y.astype(np.float32).tobytes());m=w[:-3]+'mp3'
        subprocess.run(['ffmpeg','-v','error','-y','-i',w,'-c:a','libmp3lame','-b:a',br,'-ac','1','-map_metadata','-1',m]);return base64.b64encode(open(m,'rb').read()).decode()
    for k,v in M.items():
        out['s'][k]=[]
        for i,ls in enumerate(v):
            y=mix(ls,1.4,UI.get(k,-15));out['s'][k].append(enc(y,f'{k}{i}','80k'))
            f,t,Z=stft(y,SR,nperseg=min(2048,len(y)));P=(abs(Z)**2).sum(1);p=P/P.sum();R.append((k+str(i),len(y)/SR,abs(y).max(),(f*p).sum(),p[f<120].sum(),p[(f>=120)&(f<2500)].sum(),np.sort(p)[-3:].sum()))
    LP.pop('bed')
    for k,ls in LP.items():
        ls=[(n,g,o[0] if o else {}) for n,g,*o in ls]
        m=max(len(src(n)) for n,_,_ in ls)
        for n,_,_ in ls: x=src(n);C[n]=np.tile(C[n],int(np.ceil(m/len(C[n]))))[:max(m,1)]
        ls=[(n,g,{**o,'l':4.2}) for n,g,o in ls];y=loop(ls);out['l'][k]=enc(y,'loop_'+k,'80k');R.append(('~'+k,len(y)/SR,abs(y).max(),0,0,0,0))
    json.dump(out,open('../site/sounds/pack.json','w'));json.dump(sorted(used),open('used.json','w'))
    for r in R: print('%-9s %.2fs pk%.2f cen%5.0f sub%.2f mid%.2f tone%.2f'%r)
    print(os.path.getsize('../site/sounds/pack.json'),len(used))
