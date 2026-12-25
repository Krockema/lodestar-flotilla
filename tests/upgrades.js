/* Does every defence have the enemy it is best against, and is none best everywhere? The same enemy fleets, as the game would send them, meet your fleet with N levels of one upgrade.
   node tests/upgrades.js [levels 1-3] [race 0|2|3 or all]
   SECS=55 run time, BAL='{"shield":0.2}' tries other numbers, K=1.1 enemy strength, UP=a,s,e only these upgrades, JSON=1 raw counts to add up over several runs, ROOT=folder of another version.
   margin: ships left, yours minus theirs, from -100 (all lost) to 100. It settles much faster than the win rate. */
const fs=require('fs'),path=require('path'),E=process.env,[,,L=2,RA='all']=process.argv;const h=fs.readFileSync(path.join(E.ROOT||path.join(__dirname,'..'),'index.html'),'utf8'),sim=h.split('//#SIM')[1].split('//#ENDSIM')[0];
new Function('L','RA','E',sim+`;Object.assign(BAL,JSON.parse(E.BAL||'{}'));
const FL={0:['lmp','drv','brk','lod'],2:['sci','frg','frg','dst'],3:['frg','frg','sci','dst']},KS=E.UP?E.UP.split(','):['none','w','a','s','e'],A={},T0=Date.now(),races=RA=='all'?[0,2,3]:[+RA],SECS=+E.SECS||55;
const mk=(fa,k)=>FL[fa].map((c,i)=>({id:'p'+i,cls:c,fa,name:c,hp:null,fit:null,up:{w:0,a:0,s:0,e:0,[k]:L},xp:0})),PAIR=races.flatMap(fa=>[0,1,2,3].filter(s=>s!=fa).map(s=>[fa,s]));
const left=(B,s)=>{let a=0,b=0;for(const u of B.u)if(u.side==s&&u.cls!='ftr'){const m=CL[u.cls].mass;b+=m;if(u.alive)a+=m*(.3+.7*u.hp/u.maxHp)}return a/b};
for(let i=0;Date.now()-T0<SECS*1e3;i++){const [fa,s]=PAIR[i%PAIR.length],b0=power(mk(fa,'none')),foes=genEnemy(b0*(+E.K||1.08),4,false,s,0,fa),ty=armsOf(s,fa);for(const k of KS){const B=mkBattle(mk(fa,k),foes,'line','line',null);B.auto=1;while(!B.over&&B.t<300)step(B,.05);
 const o=A[ty+k+fa]=A[ty+k+fa]||{ty,k,fa,n:0,w:0,m:0};o.n++;o.w+=B.over=='win';o.m+=left(B,0)-left(B,1)}}
if(E.JSON)console.log(JSON.stringify(Object.values(A)));else for(const ty of ['exp','kin','nrg']){console.log({exp:'Raiders: rockets and missiles',kin:'Foundry (and Concord against it): cannons',nrg:'Iskari (and Concord against them): energy'}[ty]);
 for(const k of KS){const q=Object.values(A).filter(o=>o.ty==ty&&o.k==k),n=q.reduce((a,o)=>a+o.n,0);console.log('  '+{none:'no upgrade',w:'weapons',a:'armour',s:'shields',e:'engines'}[k].padEnd(11),'win',String(Math.round(100*q.reduce((a,o)=>a+o.w,0)/n)).padStart(3)+'%','margin',String(Math.round(100*q.reduce((a,o)=>a+o.m,0)/n)).padStart(4),' ',q.map(o=>FAC[o.fa].n+' '+Math.round(100*o.w/o.n)+'%/'+Math.round(100*o.m/o.n)).join('  '),' n',n)}}`)(+L,RA,E);
