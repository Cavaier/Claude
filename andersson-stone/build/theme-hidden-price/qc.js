const {chromium}=require('playwright');const fs=require('fs');const H=JSON.parse(fs.readFileSync('h.json')),M=JSON.parse(fs.readFileSync('mins.json')).value;const T=216363368779;
const mode=process.argv[2];const SH=['Round','Princess','Cushion','Oval','Pear','Emerald','Heart','Radiant','Asscher','Marquise'];
const num=s=>{let t=(s||'').replace(/[^\d.,]/g,'');const m=t.match(/^(.*?)[.,](\d{2})$/);return m?Number(m[1].replace(/\D/g,''))*100+ +m[2]:Number(t.replace(/\D/g,''))*100};
(async()=>{const b=await chromium.launch();const L={SE:'/sv',DE:'/de',US:'',GB:''};
const ld=`(h)=>{const d=new DOMParser().parseFromString(h,'text/html');for(const e of d.querySelectorAll('script[type="application/ld+json"]')){try{const j=JSON.parse(e.textContent);if(j['@type']==='ProductGroup'||j['@type']==='Product')return j}catch(x){return 'BAD JSON'}}return null}`;
const mk=async(c,prev)=>{const x=await b.newContext();const p=await x.newPage();await p.goto('https://anderssonstone.com'+L[c]+'/products/solitaire-ring-1?country='+c+(prev?'&preview_theme_id='+T:''),{waitUntil:'domcontentloaded',timeout:40000});await p.waitForTimeout(2500);return p};
if(mode==='all'){await Promise.all(['SE','DE'].map(async c=>{const p=await mk(c,true),q=await mk(c,false);const cur=c==='SE'?'SEK':'EUR';let ok=0,bad=0,same=0,rings=0;const th=await p.evaluate(()=>Shopify.theme.id);
 const run=async h=>{const f=async(pg)=>pg.evaluate(async([u,s])=>{let r;for(let i=0;i<5;i++){r=await fetch(u);if(r.ok)break;await new Promise(z=>setTimeout(z,4000))}return eval(s)(await r.text())},[L[c]+'/products/'+h,ld]);
  const [n,o,js]=await Promise.all([f(p),f(q),p.evaluate(async u=>{for(let i=0;i<5;i++){const r=await fetch(u);if(r.ok)return r.json();await new Promise(z=>setTimeout(z,4000))}},L[c]+'/products/'+h+'.js')]);
  if(!n||!n.hasVariant||!js){bad++;console.log(c,h,'NO DATA',typeof n);return}rings++;
  const V=Object.fromEntries(js.variants.map(v=>[v.id,v]));for(const v of n.hasVariant){const id=v['@id'].match(/variant=(\d+)/)[1],w=V[id].price+M[cur][V[id].options[1].toLowerCase()];Math.abs(Number(v.offers.price)*100-w)<0.6&&v.offers.priceCurrency===cur?ok++:(bad++,bad<5&&console.log(c,h,v.offers,w))}
  const z=j=>JSON.stringify(j,(k,v)=>k==='price'?0:v);if(o&&z(n)===z(o))same++;else console.log(c,h,'other data differs')};
 const todo=H.rings.slice();await Promise.all([0,1,2].map(async()=>{while(todo.length)await run(todo.shift())}));console.log(c,'theme',th,'rings',rings,'variants ok',ok,'bad',bad,'rest identical to live',same);
 for(const h of H.other){const f=pg=>pg.evaluate(async([u,s])=>JSON.stringify(eval(s)(await (await fetch(u)).text())),[L[c]+'/products/'+h,ld]);console.log(c,'other',h,(await f(p))===(await f(q))?'unchanged':'DIFF')}}))}
else{const jobs=[];['SE','DE'].forEach(c=>SH.forEach((s,i)=>jobs.push([c,H.rings[(i*5+(c==='DE'?2:0))%H.rings.length],s])));jobs.push(['US',H.rings[3],'Oval'],['GB',H.rings[7],'Pear']);
 await Promise.all([0,1,2,3].map(async()=>{while(jobs.length){const[c,h,s]=jobs.shift();const x=await b.newContext();const p=await x.newPage();try{const u='https://anderssonstone.com'+L[c]+'/products/'+h;await p.goto(u+'?country='+c+'&preview_theme_id='+T,{waitUntil:'domcontentloaded',timeout:40000});
  const id=await p.evaluate(async([u,s])=>(await (await fetch(u+'.js')).json()).variants.find(v=>v.options[1]===s)?.id,[u.replace('https://anderssonstone.com',''),s]);if(!id){console.log(c,h,s,'no such shape');continue}
  await p.goto(u+'?country='+c+'&variant='+id,{waitUntil:'domcontentloaded'});await p.waitForTimeout(8000);
  const r=await p.evaluate(([s,id])=>{const j=eval(s)(document.documentElement.outerHTML);return{t:Shopify.theme.id,vis:document.querySelector('.price-item--regular')?.textContent.trim(),hid:j.hasVariant.find(v=>v['@id'].includes(id)).offers,og:document.querySelector('meta[property="og:price:amount"]').content}},[ld,String(id)]);
  const a=num(r.vis),g=Number(r.hid.price)*100;console.log(Math.abs(a-g)<=g*0.002?'OK ':'DIFF',c,h,s,'| visible',r.vis,'| hidden',r.hid.price,r.hid.priceCurrency,'| og',r.og,r.t===T?'':'WRONG THEME '+r.t)}catch(e){console.log('ERR',c,h,s,e.message.slice(0,100))}await x.close()}}))}
await b.close()})()
