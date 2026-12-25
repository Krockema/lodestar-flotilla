/* The starbases: who gets which one, does every model load, does the fleet keep clear of it, on desktop or phone.
   node tests/starbases.js [desktop|phone]   needs npm start in a second terminal. Pictures go to tests/shots/. */
const {chromium}=require('playwright'),fs=require('fs');const [,,DEV='desktop']=process.argv,PH=DEV=='phone',N=`tests/shots/starbase-${DEV}-`;
(async()=>{const b=await chromium.launch({args:['--use-gl=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist']}),p=await(await b.newContext({viewport:PH?{width:390,height:844}:{width:1360,height:860},hasTouch:PH})).newPage(),errs=[];p.on('pageerror',e=>errs.push(e.message+(e.stack||'').split('\n')[1]));
const T='node_modules/three/',js=f=>r=>r.fulfill({body:fs.readFileSync(T+f),contentType:'application/javascript'});await p.route('**/three.min.js',js('build/three.min.js'));await p.route('**/GLTFLoader.js',js('examples/js/loaders/GLTFLoader.js'));await p.route('**/fonts.googleapis.com/**',r=>r.abort());
const got=[];p.on('request',r=>{const m=/s_(con.|isk.|fou.|free)\.json/.exec(r.url());if(m)got.push(m[1])});
await p.addInitScript(()=>{let now=1000,q=[],id=0;performance.now=()=>now;window.requestAnimationFrame=f=>{q.push([++id,f]);return id};window.cancelAnimationFrame=i=>{q=q.filter(x=>x[0]!=i)};window.__adv=(ms,dt)=>{dt=dt||50;const e=now+ms;while(now<e-.01){now+=dt;const Q=q;q=[];for(const [,f] of Q)f(now)}}});
await p.goto('http://localhost:8765/index.html');await p.waitForTimeout(1200);
let bad=0;const ok=(t,v)=>{if(!v)bad++;console.log(v?'ok  ':'FAIL',t)},ev=(f,a)=>p.evaluate(f,a);
/* 200 maps for each side */
const st=await ev(()=>{const out=[];for(const fa of [0,2,3]){const c={},n={};let home=1,same=1,wrong=0;for(let i=0;i<200;i++){G={v:1,fa,sys:genGalaxy(),pos:0,day:1,fleet:[]};const L=G.sys.filter(s=>s.type=='base'),K=L.map(portOf);n[L.length]=(n[L.length]||0)+1;if(!STBF[fa].includes(portOf(G.sys[0])))home=0;if(L.map(portOf).join()!=K.join())same=0;for(const k of new Set(K))c[k]=(c[k]||0)+1;if(K.some(k=>!STB[k]))wrong++}out.push({fa,c,n,home,same,wrong})}return out});
for(const o of st){console.log('     side',o.fa,'maps with it, of 200:',JSON.stringify(o.c),'starbases per map:',JSON.stringify(o.n));ok('home is your own side\'s',o.home);ok('same every time',o.same&&!o.wrong)}
/* fly to each one */
await ev(()=>{newGame(0);MODE='none';closeSheet();window.__port=portOf});
for(const [i,k] of ['cona','conb','iska','iskb','foua','foub','free'].entries()){
 await ev(([k,i])=>{portOf=()=>k;const fa=k[0]=='i'?2:k=='foua'||k=='foub'?3:0;G.fleet=(fa==2?['cmd','dst','car','frg']:fa==3?['cmd','dst','car','frg']:['lod','lng','brk','lmp']).map(c=>newShip(c,fa));LV&&(LV.sig=LV.osig='');renderAll();setView('sys');__adv(200)},[k,i]);
 await p.waitForFunction(k=>GLB['s_'+k],k,{timeout:20000,polling:100});await ev(()=>__adv(400));
 const r=await ev(()=>{const T=THREE,box=o=>{const B=new T.Box3().setFromObject(o);return B};let st=null;LV.root.traverse(o=>{if(!st&&o.userData.beacon)st=o});LV.root.updateMatrixWorld(true);let R=0;const v=new T.Vector3();st.traverse(o=>{if(o.isMesh){const p=o.geometry.attributes.position;for(let i=0;i<p.count;i+=3){v.fromBufferAttribute(p,i).applyMatrix4(o.matrixWorld);R=Math.max(R,Math.hypot(v.x,v.z))}}});const near=Math.min(...LV.bob.map(m=>Math.hypot(m.position.x,m.position.z)));LV.rn.info.reset&&LV.rn.info.reset();LV.rn.render(LV.sc,LV.cam);return{R:Math.round(R),near:Math.round(near),tri:LV.rn.info.render.triangles,calls:LV.rn.info.render.calls,name:$('#lvl').textContent}});
 ok(`${k}: shown, fleet keeps clear (${r.R} of ${r.near}), ${r.tri} triangles, ${r.calls} calls, "${r.name}"`,r.R>150&&r.R<r.near);await p.screenshot({path:N+k+'.png'})}
ok('each file loaded once',got.length==7);
await ev(()=>{portOf=()=>'iska';LV.osig='';setView('orr');__adv(400)});await p.screenshot({path:N+'system.png'});
await ev(()=>{const s=cur(),i=s.pl.findIndex((q,i)=>i!=s.fb);s.pl[i].poi='colony';s.pl[i].v=1;if(s.pl[i].t=='belt')s.pl[i].t='ocean';G.pos=i;setView('sys');renderAll();__adv(400)});await p.screenshot({path:N+'colony.png'});
console.log(bad?bad+' FAILED':'all fine','| page errors',errs.length,errs.slice(0,3));await b.close();process.exit(bad||errs.length?1:0)})().catch(e=>{console.error('STOPPED',e.message.slice(0,700));process.exit(1)});
