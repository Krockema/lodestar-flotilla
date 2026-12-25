/* Is every upgrade worth the same? Even fights between two copies of a sensible fleet; one side also gets N levels of a single upgrade. Sides swap every fight.
   node tests/upgrades.js [levels 1-3] [race 0|2|3 or all]
   SECS=55 run time, UP=e,a only these upgrades, DODGE=.1 tries another BAL.dodge, ROOT=folder of another version. "strength" is what power() says the upgrade adds, which the forecast and enemy fleets go by. */
const fs=require('fs'),path=require('path'),E=process.env,[,,L=2,RA='all']=process.argv;const h=fs.readFileSync(path.join(E.ROOT||path.join(__dirname,'..'),'index.html'),'utf8'),sim=h.split('//#SIM')[1].split('//#ENDSIM')[0];
new Function('L','RA','SECS','DODGE','UP',sim+`;if(DODGE)BAL.dodge=DODGE;
const FL={0:['lmp','drv','brk','lng','lod'],2:['sci','cmd','frg','dst'],3:['frg','frg','sci','dst','cmd']},KS=UP?UP.split(','):['none','w','a','s','e'],A={},T0=Date.now(),races=RA=='all'?[0,2,3]:[+RA];
const mk=(fa,k)=>FL[fa].map((c,i)=>({id:'p'+i,cls:c,fa,name:c,hp:null,fit:null,up:{w:0,a:0,s:0,e:0,[k]:L},xp:0}));
let i=0;while(Date.now()-T0<SECS*1e3){const k=KS[i%KS.length],fa=races[Math.floor(i/KS.length)%races.length],sw=Math.floor(i/KS.length/races.length)%2;i++;const a=mk(fa,k),b=mk(fa,'none'),B=mkBattle(sw?b:a,sw?a:b,'line','line',null);B.auto=1;while(!B.over&&B.t<400)step(B,.05);
 const o=A[k+fa]=A[k+fa]||{n:0,w:0};o.n++;o.w+=B.over?(B.over=='win')!=!!sw?1:0:.5}
for(const k of KS){let n=0,w=0;const t=races.map(f=>{const o=A[k+f]||{n:1,w:0};n+=o.n;w+=o.w;return FAC[f].n+' '+String(Math.round(o.w/o.n*100)).padStart(3)+'%  strength +'+Math.round((power(mk(f,k))/power(mk(f,'none'))-1)*100)+'%'});console.log({none:'no upgrade',w:'weapons',a:'armour',s:'shields',e:'engines'}[k].padEnd(11),'win',Math.round(w/n*100)+'% (+-'+Math.round(50/Math.sqrt(n))+')',' ',t.join('   '),'  n',n,w)}`)(+L,RA,+E.SECS||55,+E.DODGE||0,E.UP||'');
