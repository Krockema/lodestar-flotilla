/* How much work a picture is: draw commands per frame in the system view and in a big battle, and whether old ship models leave the graphics card.
   node tests/speed.js    needs npm start in a second terminal. */
const {chromium}=require('playwright'),fs=require('fs');
(async()=>{const b=await chromium.launch({args:['--use-gl=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist']}),p=await b.newPage({viewport:{width:1360,height:800}}),errs=[];p.on('pageerror',e=>errs.push(e.message));
const T='node_modules/three/';await p.route('**/three.min.js',r=>r.fulfill({body:fs.readFileSync(T+'build/three.min.js'),contentType:'application/javascript'}));await p.route('**/GLTFLoader.js',r=>r.fulfill({body:fs.readFileSync(T+'examples/js/loaders/GLTFLoader.js'),contentType:'application/javascript'}));await p.route('**/fonts.googleapis.com/**',r=>r.abort());
/* The clock is stepped by hand, and draw commands are counted instead of drawn. */
await p.addInitScript(()=>{let now=1000,q=[],id=0;performance.now=()=>now;window.requestAnimationFrame=f=>{q.push([++id,f]);return id};window.cancelAnimationFrame=i=>{q=q.filter(x=>x[0]!=i)};window.__adv=n=>{__n=0;for(let i=0;i<n;i++){now+=16;const Q=q;q=[];for(const [,f] of Q)f(now)}return Math.round(__n/n)};window.__n=0;for(const k of ['drawElements','drawArrays','drawElementsInstanced','drawArraysInstanced'])WebGL2RenderingContext.prototype[k]=()=>{window.__n++}});
await p.goto('http://localhost:8765/index.html');await p.waitForFunction(()=>GLBF.every(s=>Object.values(s).every(n=>GLB[n])),null,{timeout:60000});
let bad=0;const ok=(t,v,x)=>{if(!v)bad++;console.log(v?'ok  ':'FAIL',t,x===undefined?'':JSON.stringify(x))},ev=f=>p.evaluate(f);
await p.click('[data-a=side][data-v="0"]');
const sys=await ev(()=>{TUT=null;G.tut='';G.day=30;G.ppl=60;G.prev=0;G.fleet=['cmd','lod','drv','brk','lmp','lng'].filter(c=>CL[c]).map(c=>newShip(c,0));renderAll();setView('sys');__adv(5);return __adv(20)});ok('system view, draw commands per frame under 550',sys<550,sys);
const geo=await ev(()=>{const g=()=>LV.rn.info.memory.geometries,f=n=>{for(let i=0;i<n;i++){LV.sig='';lvSync();__adv(2)}return g()};return[f(3),f(20)]});ok('old ship models are freed',geo[1]<=geo[0]+5,geo);
const fight=await ev(()=>{startBattle(['cmd','art','sci','frg','dst','car'].map((c,i)=>({id:'e'+i,cls:c,name:c,fa:1,hp:null,fit:null,up:{w:1,a:1,s:1,e:0},xp:2})),{title:'x',field:null});__adv(60);ACT.fight();__adv(60);return __adv(120)});ok('battle of twelve, draw commands per frame under 850',fight<850,fight);
console.log(bad?bad+' FAILED':'all fine','| page errors',errs.length,errs.slice(0,3));await b.close();process.exit(bad||errs.length?1:0)})();
