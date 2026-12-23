#!/bin/bash
cd "$(dirname "$0")/.."
node -e "
const h=require('fs').readFileSync('index.html','utf8');const a=h.split('<script>');new Function(a[a.length-1].split('</script>')[0]);const S=h.split('//#SIM')[1].split('//#ENDSIM')[0];require('fs').writeFileSync('tests/sim.gen.js',S);eval(S+';for(const f of [0,1,2,3])for(const c in (f>1?FST[f]:CL)){const s=slotsOf(c,f),F=stockOf(c,f),ok=F.length==s.length&&F.every((m,i)=>fits(m,s[i]))&&pwUse(F)<=lay(c,f).pw;if(c==\"sed\")continue;const hp=f==1&&(c==\"sci\"||c==\"ftr\"||c==\"frt\")||c==\"drd\"&&f==0||hpOf(c,f).length==s.length;if(!ok||!hp)console.log(\"BAD\",f,c,F.length,s.length,pwUse(F),lay(c,f).pw,hpOf(c,f).length)}')"
