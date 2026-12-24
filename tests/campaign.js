/* Plays whole campaigns with the game's own rules and a simple, sensible bot, to check the economy, the crew and the comeback.
   node tests/campaign.js [race 0|2|3] [campaigns] [root]   race 0 Concord, 2 Iskari, 3 Foundry. SEED=n for another set. LOG=1 prints every fight. SECS caps the run, DAYS a campaign (260). ORDERS=1 focuses fire like a decent player, otherwise the fleet fights on autopilot with specials. */
const [,,FA=0,N=3,ROOT]=process.argv,run=require('./headless.js')(ROOT);
const out=run(`(()=>{let sd=${+process.env.SEED||1}*7919+${+FA}*104729;Math.random=()=>{sd|=0;sd=sd+0x6D2B79F5|0;let t=Math.imul(sd^sd>>>15,1|sd);t=t+Math.imul(t^t>>>7,61|t)^t;return((t^t>>>14)>>>0)/4294967296};
renderAll=renderAll2=renderBtCtl=drawMap=()=>{if(G)tickCrew()};save=()=>{};
/* The money book: every change of G.cr is filed under what caused it. */
let L={},poor={},steps={};const book=(o,k,key)=>{const f=o[k];o[k]=function(...a){const c=G.cr,r=f.apply(o,a),d=G.cr-c;if(d)L[key]=(L[key]||0)+d;return r}};
const LOG=${+process.env.LOG||0},T0=Date.now(),SECS=${+process.env.SECS||55}*1e3,FAR=${+FA},all=[];let C;
const est=e=>{const r=power(e)/Math.max(.1,power(G.fleet));return typeof winGuess=='function'?winGuess(e):r<.8?1:r<1.1?.7:r<1.4?.5:.2};
dialog=(t,b,B)=>{const f=B.find(x=>x.t=='Fight'),ev=B.find(x=>/^Evade/.test(x.t)),go=B.find(x=>/Engage target|Assault den|Attack outpost|dreadnought/.test(x.t));
 if(f&&ev){const w=t=='Contact'&&CON?est(CON):.6;C.met++;if(w<.45){C.ev++;return ev.fn()}return f.fn()}if(go){return}const c=B.find(x=>x.t=='Continue');c&&c.fn&&c.fn()};
const ORD=${+process.env.ORDERS||0},orders=B=>{const m=B.u.filter(u=>u.alive&&!u.side&&u.cls!='ftr'&&!ESC(u.cls)),e=B.u.filter(u=>u.alive&&u.side&&u.cls!='ftr');if(!m.length||!e.length)return;const c=centroid(m),t=e.find(u=>u.id==B.tgtF)||e.sort((a,b)=>(a.hp+a.sh+dist(a,c)*.5)-(b.hp+b.sh+dist(b,c)*.5))[0];B.tgtF=t.id;for(const u of m)if(u.cls!='brk')u.foc=t.id};let CON=null;const con0=contact;contact=(e,w,f)=>{CON=e;con0(e,w,f)};
startBattle=(enemy,ctx)=>{CON=enemy;const mine=G.fleet.slice();if(G.missions.some(m=>m.type=='escort'))mine.push({id:'frt',cls:'frt',name:'Freighter',hp:null});if(G.seed)mine.push(seedShip());
 const n0=G.fleet.length,p0=power(mine),pe=power(enemy),g=est(enemy),FI=ctx.field===undefined&&typeof rockField=='function'?rockField():ctx.field,B=mkBattle(mine,enemy,'line','line',FI);B.auto=1;let k=0;const S=s=>B.u.filter(u=>u.alive&&u.side==s&&u.cls!='ftr'&&!ESC(u.cls)).reduce((a,u)=>a+CL[u.cls].mass*(.25+.75*u.hp/u.maxHp),0),a0=S(0),b0=S(1);
 while(!B.over&&B.t<400){step(B,.1);if(ORD&&k%5==0)orders(B);if(k++%10==9&&B.retreat<0&&B.t>10&&!ctx.final&&S(0)/a0<.55*S(1)/b0)if(typeof canRetreat=='function'?canRetreat():G.prev!=null)B.retreat=6}
 if(!B.over)B.over='retreat';
 BT={mine,enemy,ctx,B,done:true,phase:'fight'};finishBattle();const lost=n0-(B.over=='lose'?0:G.fleet.length),r={d:G.day,dep:cur().depth,t:B.t,n:enemy.length,m:n0,w:B.over,lost,p0,pe,g,ti:ctx.title,wipe:!G.fleet.length,rk:!!FI};C.f.push(r);if(r.wipe)C.wd=G.day,C.wp=C.peak;
 if(LOG)C.log.push('D'+r.d+' d'+r.dep+' '+r.ti+' '+G.cr+'cr '+p0.toFixed(1)+'v'+pe.toFixed(1)+' ['+mine.map(s=>s.cls)+'] v ['+enemy.map(s=>s.cls)+'] '+r.w+' '+Math.round(r.t)+'s lost'+lost+(r.wipe?' WIPE':''));
 const nx=BT.next;BT=null;MODE='none';nx&&nx()};
for(const [k,n] of [['repair','repair'],['crep','repair'],['fuel','fuel'],['cfuel','fuel'],['hire','crew'],['buy','ships'],['kit','ships'],['up','upgrades'],['fitmod','gear']])if(ACT[k])book(ACT,k,n);
{const f0=finish;finish=(...a)=>{const c=G.cr;f0(...a);L.contracts=(L.contracts||0)+G.cr-c};const b0=finishBattle;finishBattle=()=>{const c=G.cr;b0();L.salvage=(L.salvage||0)+G.cr-c};const r0=rescue;rescue=(...a)=>{const c=G.cr;r0(...a);L.rescue=(L.rescue||0)+G.cr-c}}
const WANT={0:['lmp','drv','brk','lod','drv','lng','lmp'],2:['frg','frg','sci','cmd','dst','art','frg'],3:['frg','frg','sci','dst','cmd','dst','frg']}[FAR],REQ=['cmd','hullD','cmd','hullK','refit','cmd','hullA','refit','cmd','ew','ord'];
const repair=()=>{for(const s of G.fleet.concat(dock()).sort((a,b)=>repCost(a)-repCost(b))){const c=repCost(s);if(c&&G.cr>=c)ACT.repair(s.id)}};
const atBase=()=>{const b=cur();if(typeof relief=='function')relief();if(!b.missions||b.mday==null||G.day-b.mday>5||!b.missions.length){b.missions=genMissions(b,4);b.mday=G.day}repair();while(G.fuel<(G.cr>900?70:35)&&G.cr>=30)ACT.fuel(10);
 for(let i=0;i<12;i++){const k=REQ.find((k,i)=>(G.res[k]||0)<REQ.slice(0,i+1).filter(x=>x==k).length);if(!k||G.data<RS[k].cost(G.res[k]||0))break;ACT.research(k)}
 for(let i=0;i<8;i++){const have=G.fleet.concat(dock()).map(s=>s.cls),q=WANT.slice();for(const c of have){const j=q.indexOf(c);if(j>=0)q.splice(j,1)}for(const s of dock().slice())ACT.unbench(s.id);
  const k=q.find(c=>!CL[c].req||G.res[CL[c].req]);if(!k)break;const o={cls:k,fa:G.fa};if(i==0){poor.visits=(poor.visits||0)+1}if(G.fa==0)while(crewOf(G.fleet)+needOf(o)>G.ppl&&G.ppl<cap()&&recruits(b)&&G.cr>=HIRE)ACT.hire(1);const price=typeof kitCost=='function'?yCost(k)+kitCost(k,G.fa):CL[k].cost;if(crewNo(G.fleet.concat(o))){poor.crew=(poor.crew||0)+1;break}if(G.cr<price+80){poor.money=(poor.money||0)+1;break}ACT.buy(k)}
 for(let i=0;i<30;i++){const m=1+(G.res.refit||0),L=[];for(const s of G.fleet)for(const x of ['w','a','s'])if(s.up[x]<m&&upCost(s,x)<=G.cr-150)L.push([upCost(s,x),s.id+':'+x]);if(!L.length)break;L.sort((a,b)=>a[0]-b[0]);ACT.up(L[0][1])}
 repair();MODE='base';pickMis(b.missions)};
const pickMis=L=>{for(const m of L.filter(m=>m.type!='courier'&&(m.type!='survey'||has('sci'))&&(!m.enemy||est(m.enemy)>=.5)&&(m.type!='escort'||power(G.fleet)>9)).sort((a,b)=>b.pay/(b.hops+1)-a.pay/(a.hops+1)))if(G.missions.length<3&&!(m.type=='escort'&&G.missions.some(x=>x.type=='escort')))ACT.take(m.id)};
const jump=id=>{const a=cur(),b=sys(id),c=jumpCost(a,b);if(G.fuel<c.fuel){ACT.beacon();return}if(b.fore&&b.fore.day!=G.day)b.fore=null;G.fuel-=c.fuel;G.day+=c.days;G.prev=a.id;G.cur=id;G.sel=id;MODE='none';arrive();tickCrew()};
const go=id=>{if(G.cur==id)return true;const r=route(G.cur,id);if(!r){return false}jump(r.path[0]);return true};
const fly=i=>{const d=burnDays(G.pos,i);G.day+=d;G.pos=i;MODE='none';arriveBody();tickCrew()};
const base=()=>G.sys.filter(s=>s.type=='base'&&s.visited).sort((a,b)=>hops(G.cur,a.id)-hops(G.cur,b.id))[0];
const strong=()=>G.fleet.length>=5&&crewOf(G.fleet)>=(G.fa==0?14:13);
const turn=()=>{const s=cur(),av=G.fleet.reduce((a,x)=>a+x.hp/stats(x).maxHp,0)/G.fleet.length,b=base();C.peak=Math.max(C.peak,power(G.fleet));if(C.wd!=null&&power(G.fleet)>=.7*C.wp){C.back.push(G.day-C.wd);C.wd=null}
 if(s.type=='base'&&!atF()&&!G.missions.some(m=>m.to==s.id)){return fly(s.fb)}if(s.type=='base'&&atF()&&C.bd!=G.day){C.bd=G.day;atBase();return}
 if(s.type=='base'&&atF()&&(av<.6)){for(let i=0;i<2;i++)G.fleet.forEach(f=>{const m=stats(f).maxHp;f.hp=Math.min(m,f.hp+Math.ceil(m*.05))});G.day+=2;tickCrew();C.idle+=2;C.bd=-1;return}
 if((av<.6||G.fuel<8)&&s.type!='base'){if(!go(b.id))jump(s.links.find(l=>sys(l).visited)||s.links[0]);return}
 if(!G.end&&strong()&&av>.85){const goalT=G.fa==0?G.sys.find(s=>s.type=='lair'):G.fa==2?cradle():null;
  if(G.fa==3&&G.asm>=ASM&&(G.res.cmd||0)>=3&&s.type=='base'){C.tries++;return ACT.converge()}
  if(G.fa==2&&!G.seed&&G.ppl>=SEEDCREW&&G.day>=(G.seedDay||0)){if(G.cur==0){ACT.wake();return}return go(0)}
  if(goalT&&(G.fa==0?(G.res.cmd||0)>=3:G.seed)){const p=G.cur==goalT.id;if(p){if(G.fa==2){if(!atF())return fly(goalT.fb);C.tries++;return ACT.plant()}C.tries++;return engage('lair')}const far=i=>{const D={[goalT.id]:0},q=[goalT.id];while(q.length){const n=q.shift();if(n==i)return D[n];if(sys(n).type=='lair'&&n!=goalT.id)continue;for(const l of sys(n).links)if(D[l]==null){D[l]=D[n]+1;q.push(l)}}return 99};if(G.fuel>14)return jump(s.links.slice().sort((a,b)=>far(a)-far(b))[0])}}
 const here=G.missions.find(m=>m.to==s.id);if(here){if(here.type=='bounty'&&mAt(here,s,G.pos)){if(est(here.enemy)<.4){ACT.drop&&(G.missions=G.missions.filter(x=>x!==here));return}return engage('bounty')}const i=s.pl.findIndex((p,i)=>i!=G.pos&&mAt(here,s,i));if(i>=0)return fly(i);if(here.type=='survey'&&has('sci'))return ACT.scan();G.missions=G.missions.filter(x=>x!==here);return}
 if(s.type=='den'&&!s.done&&atF()&&strong()&&av>.8){return engage('den')}
 const p=bodyAt();if(p.poi=='outpost'&&!p.done&&G.fleet.length>3&&av>.8)return engage('outpost');
 if(p.poi=='colony'&&C.cd!=G.cur+'.'+G.pos+'.'+G.day&&G.missions.length<3){C.cd=G.cur+'.'+G.pos+'.'+G.day;MODE='col';if(!p.mis||p.mday==null||G.day-p.mday>5){p.mis=genMissions({id:s.id,pos:G.pos},2);p.mday=G.day}pickMis(p.mis);if(av<.8)ACT.crep()}
 const u=s.type=='base'?-1:s.pl.findIndex((q,i)=>!q.v&&i!=G.pos);if(u>=0&&av>.7)return fly(u);
 const ml=G.missions.map(m=>({m,r:route(G.cur,m.to)})).filter(o=>o.r).sort((a,b)=>a.r.path.length-b.r.path.length)[0];if(ml)return go(ml.m.to);
 const comfy=Math.max(1,Math.floor(power(G.fleet)/3.2)),nx=G.sys.filter(x=>x.known&&!x.visited&&x.depth<=comfy&&(x.type!='lair'||false)).map(x=>({x,r:route(G.cur,x.id)})).filter(o=>o.r).sort((a,b)=>a.r.path.length-b.r.path.length||a.x.depth-b.x.depth)[0];if(nx)return go(nx.x.id);
 if(s.type!='base'){if(!go(b.id))jump(s.links[0]);return}G.day+=3;C.idle+=3;tickCrew()};
for(let c=0;c<${+N}&&Date.now()-T0<SECS;c++){L={start:500};poor={};steps={};C={f:[],met:0,ev:0,back:[],wd:null,peak:0,idle:0,tries:0,log:[]};newGame(FAR);let k=0,trail=[];while(!G.end&&G.day<${+process.env.DAYS||260}&&k++<900&&Date.now()-T0<SECS*1.6){turn();for(let n=3;n<=G.fleet.length;n++)if(!steps[n])steps[n]=G.day;if(G.day>=(trail.length+1)*40)trail.push('D'+G.day+': '+G.fleet.length+' ships '+crewOf(G.fleet)+'/'+G.ppl+' pow'+power(G.fleet).toFixed(0)+' '+G.cr+'cr')}
 all.push({end:G.end,day:G.day,cr:G.cr,asm:G.asm,alarm:G.fa==3?alarm():0,res:G.res,trail,L,poor,steps,...C})}
return all})()`);
const all=out,md=a=>{a=a.slice().sort((x,y)=>x-y);return a.length?a[a.length>>1]:0},pc=(a,b)=>b?Math.round(a/b*100)+'%':'-';
for(const c of all){if(+process.env.LOG)console.log(c.log.join('\n'));const f=c.f;console.log((c.end?'GOAL day '+c.day:'no goal by day '+c.day).padEnd(24),'fights',f.length,'won',f.filter(x=>x.w=='win').length,'retreat',f.filter(x=>x.w=='retreat').length,'wiped',f.filter(x=>x.wipe).length,'goal tries',c.tries,'evaded',c.ev+'/'+c.met,'idle',c.idle+'d','ships lost',f.reduce((a,x)=>a+x.lost,0),'back after',c.back.join(',')||'-',FA==3?'asm '+c.asm+' alarm '+c.alarm:'','| '+c.trail.join(' | '))}
const F=all.flatMap(c=>c.f);for(const [n,q] of [['day<=20',x=>x.d<=20],['day 21-60',x=>x.d>20&&x.d<=60],['day 61-120',x=>x.d>60&&x.d<=120],['day>120',x=>x.d>120],['in rocks',x=>x.rk],['open space',x=>!x.rk],['ALL',x=>1]]){const g=F.filter(q);if(g.length)console.log(n.padEnd(11),'n',String(g.length).padStart(3),'win',pc(g.filter(x=>x.w=='win').length,g.length),'ships lost',(g.reduce((a,x)=>a+x.lost,0)/g.length).toFixed(2),'median sec',Math.round(md(g.map(x=>x.t))),'foes',(g.reduce((a,x)=>a+x.n,0)/g.length).toFixed(1),'1-2 foes',pc(g.filter(x=>x.n<3).length,g.length))}

/* Money: average per campaign, where it came from and went, and why the bot could not add the next ship when it docked. */
{const K={};for(const c of all){let r=c.cr;for(const k in c.L){K[k]=(K[k]||0)+c.L[k];r-=c.L[k]}K['finds, bounties for places']=(K['finds, bounties for places']||0)+r}const n=all.length||1,sum=f=>all.reduce((a,c)=>a+(f(c)||0),0),v=sum(c=>c.poor.visits)||1;
console.log('MONEY per campaign: '+Object.keys(K).sort((a,b)=>K[b]-K[a]).map(k=>k+' '+Math.round(K[k]/n)).join(', ')+', left '+Math.round(sum(c=>c.cr)/n)+' | per day earned '+(sum(c=>Object.values(c.L).filter(x=>x>0).reduce((a,b)=>a+b,0)-500)/sum(c=>c.day)).toFixed(1));
console.log('NEXT SHIP wanted at '+v+' dockings: no money '+pc(sum(c=>c.poor.money),v)+', no crew '+pc(sum(c=>c.poor.crew),v)+' | fleet reached '+[3,4,5].map(k=>{const d=all.map(c=>c.steps[k]).filter(Boolean);return k+' ships day '+(md(d)||'-')+' ('+d.length+'/'+n+')'}).join(', '))}
