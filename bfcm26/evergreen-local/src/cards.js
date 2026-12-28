// node cards.js <outdir> <copy.json> : renders statics (on the no-text PNGs) and transparent video text cards + logo cards
const {chromium}=require('playwright'),fs=require('fs'),path=require('path');
const [,,out,cj]=process.argv,C=JSON.parse(fs.readFileSync(cj)),R=path.join(__dirname,'../..');
const b64=f=>fs.readFileSync(f).toString('base64');
const F=`<link href="https://fonts.googleapis.com/css2?family=Figtree:wght@300;400;500;600&display=swap" rel="stylesheet"><style>*{margin:0;box-sizing:border-box}body{width:1080px;height:1920px;position:relative;overflow:hidden;font-family:Figtree;color:#141414;background:transparent}.c{position:absolute;left:0;width:1080px;display:flex;flex-direction:column;align-items:center;text-align:center}.l{font-size:22px;font-weight:500;letter-spacing:.1em;text-transform:uppercase}h1{font-weight:300;text-transform:uppercase;letter-spacing:.04em;line-height:1.14}h1 b,.t b{font-weight:400}p{font-size:27px;font-weight:300;line-height:1.6;width:720px;color:#2E2D2B}.b{display:inline-flex;align-items:center;height:80px;padding:0 48px;background:#141414;color:#fff;font-size:22px;font-weight:500;letter-spacing:.1em;text-transform:uppercase}.t{position:absolute;text-transform:uppercase}</style>`;
const bg=f=>`<img src="data:image/png;base64,${b64(path.join(R,'frame',f))}" style="position:absolute;inset:0;width:1080px;height:1920px">`;
const logo=(c,w,y,sh)=>`<img src="data:image/svg+xml;base64,${b64(path.join(R,`brand/cavaier-logo-${c}.svg`))}" style="position:absolute;left:50%;top:${y}px;width:${w}px;transform:translate(-50%,-50%);${sh?'filter:drop-shadow(0 0 14px rgba(50,30,20,.45))':''}">`;
const P={
 'W415-C2':c=>bg('W-Batch-415/no text/W Batch 415 - C2.png')+[0,362,724].map((x,i)=>`<span class="l t" style="top:650px;left:${x}px;width:356px;text-align:center">${c.f[i]}</span>`).join('')+`<div class="c" style="top:300px;gap:18px"><span class="l">${c.l}</span><h1 style="font-size:64px;letter-spacing:.03em">${c.h}</h1><p>${c.p}</p></div><div class="c" style="top:1400px"><span class="b">${c.b}</span></div>`,
 'W431-C2':c=>bg('W-Batch-431/no text/W Batch 431 - C2.png')+logo('black',110,311)+`<div class="c" style="top:362px"><span class="l">${c.l}</span><h1 style="font-size:58px;margin-top:22px">${c.h}</h1><p style="margin-top:22px">${c.p}</p><span class="b" style="margin-top:34px">${c.b}</span></div>`,
 'M470-C1':c=>bg('M-Batch-470/no text/M Batch 470 - C1.png')+`<div class="c" style="top:296px"><h1 style="font-size:52px;color:#6b6b69;text-decoration:line-through;text-decoration-thickness:3px">${c.s}</h1><h1 style="font-size:${c.hs||104}px;letter-spacing:.02em;margin-top:8px"><b>${c.h}</b></h1><p style="margin-top:14px;width:860px">${c.p}</p><span class="b" style="margin-top:24px">${c.b}</span></div><div class="c l" style="top:1420px;height:95px;flex-direction:row;justify-content:center;gap:28px;font-size:25px">${c.t.join('<i style="width:1px;height:28px;background:#9a9a98"></i>')}</div>`};
(async()=>{fs.mkdirSync(out,{recursive:true});const b=await chromium.launch(),p=await b.newPage({viewport:{width:1080,height:1920}});
const shot=async(n,h)=>{await p.setContent(F+h);await p.waitForLoadState('networkidle');await p.evaluate(()=>document.fonts.ready);await p.screenshot({path:path.join(out,n+'.png'),omitBackground:true})};
for(const k in P)await shot(k,P[k](C[k]));
const w=C['W500-C1'],m=C['M531-C2'],big=(l,h,al,x,col,y=420,wt=300)=>`<div class="t" style="top:${y}px;${al}:${x}px;text-align:${al};color:${col}"><div class="l">${l}</div><div class="h" style="font-size:${h.s||58}px;font-weight:${wt};letter-spacing:.04em;line-height:1.14;margin-top:18px">${h.t||h}</div></div>`;
await shot('w1',`<div class="t" style="left:70px;top:330px;font-size:46px;font-weight:300;letter-spacing:.04em;line-height:1.2">${w.hook}</div>`);
await shot('w2',big(w.l,w.h,'left',70,'#141414',310));
for(const i of[0,1])await shot('w'+(3+i),`<div class="t" style="right:60px;top:1440px;font-size:24px;font-weight:400;letter-spacing:.1em">${w.s[i]}</div>`);
await shot('m1',big(m.l,m.h1,'right',60,'#fff',420,400));
for(const[i,k]of[[2,'q'],[3,'a']])await shot('m'+i,`<div class="t" style="right:60px;top:450px;text-align:right;color:#fff;font-size:36px;font-weight:400;letter-spacing:.04em;line-height:1.35">${m[k]}</div>`);
await shot('m4',big(m.l,m.h2,'right',60,'#fff',420,400));
const n=C['M388-C2'],two=(a,b)=>`<div class="t" style="left:60px;top:1160px;color:#fff;letter-spacing:.04em"><div style="font-size:46px;font-weight:400">${a}</div><div style="font-size:32px;font-weight:400;margin-top:10px">${b}</div></div>`;
const hid=x=>`<span style="opacity:0">${x}</span>`;
await shot('k1',two(n.a,hid(n.b)));await shot('k2',two(hid(n.a),n.b));await shot('k3',two(n.c,hid(n.d)));await shot('k4',two(hid(n.c),n.d));
await shot('logo-low',logo('white',200,1480,1));await shot('logo-top',logo('white',200,300,1));
await b.close()})();
