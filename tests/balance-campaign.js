const fs=require('fs');const S=fs.readFileSync('index.html','utf8').split('//#SIM')[1].split('//#ENDSIM')[0];
eval(S+`
const th=d=>.9+d*1.15+Math.max(0,d-3)+Math.max(0,d-5)*.9+.3;
const mkf=(a,fa,l,xp)=>a.map((c,i)=>({id:'p'+i,cls:c,fa,name:c,hp:null,fit:null,up:{w:l,a:l,s:l,e:0},xp}));
const C={0:{2:['frg','frg','sci'],4:['dst','frg','frg','sci'],6:['frg','frg','sci','cmd','art'],8:['frg','frg','sci','cmd','art','art'],B:['int','int','frg','sci','cmd','car','frg']},3:{2:['frg','frg','sci'],4:['dst','frg','frg','sci'],6:['frg','frg','sci','cmd','art'],8:['frg','frg','sci','cmd','art','dst'],B:['int','int','frg','sci','cmd','car','dst']}};C[2]=C[0];
for(const fa of [0,2,3]){const o=[];for(const k of ['2','4','6','8','B']){const d=k=='B'?8:+k,l=d<4?0:d<7?1:2,xp=d<4?1:d<7?3:7,a=C[fa][k];let w=0,q=0,cl=0;const n=16;for(let i=0;i<n;i++){const E=genEnemy(k=='B'?10:th(d),d,k=='B',k=='B'?1:[1,fa==2?0:2,fa==3?0:3][i%3]),r=simOne(mkf(a,fa,l,xp),E,'line','line');w+=r.w;q+=r.l}o.push((k=='B'?'boss':'d'+d)+' '+(w/n*100).toFixed(0)+'% lost '+(q/n).toFixed(1)+' ['+crewOf(mkf(a,fa))+']')}console.log(FAC[fa].n.padEnd(8),o.join(' | '))}`);
